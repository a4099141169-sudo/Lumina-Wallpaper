"""Lightweight read-only local HTTP server for instant frontend & lazy-optimized PNG assets.

Binds strictly to 127.0.0.1:0 (ephemeral port). Trims transparent padding (alpha >= 16,
4% border) and caps sprite max edge to 512px (or 2560px width for tanks) on first request,
caching optimized PNG bytes in memory keyed by (relative_path, mtime_ns).
"""

from __future__ import annotations

import hashlib
import io
import mimetypes
import os
import tempfile
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from PIL import Image

ALLOWED_ASSET_CATS = {"fish", "pets", "decor", "tanks", "events", "items", "ui"}
CACHE_VERSION = "v4"


class LocalAssetServer:
    """Serves /frontend/* and /opt-asset/<category>/<filename> over loopback HTTP."""

    def __init__(self, base_dir: Path, cache_dir: Path | None = None) -> None:
        self.base_dir = Path(base_dir).resolve()
        self.frontend_dir = (self.base_dir / "frontend").resolve()
        self.assets_dir = (self.base_dir / "assets").resolve()
        if cache_dir is not None:
            self.cache_dir = Path(cache_dir).resolve()
        else:
            default_base = Path(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir())
            self.cache_dir = (default_base / "LuminaWallpaperTank" / "asset_cache").resolve()
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        self._cache: dict[tuple[str, int, int, str, str], bytes] = {}
        self._inflight_locks: dict[str, threading.Lock] = {}
        self._cache_lock = threading.Lock()
        self._server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.port: int = 0

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}" if self.port else ""

    def _optimize_png(self, full_path: Path, category: str) -> bytes:
        stat = full_path.stat()
        key = (str(full_path), int(stat.st_mtime_ns), int(stat.st_size), category, CACHE_VERSION)
        digest = hashlib.sha1(
            f"{key[0]}|{key[1]}|{key[2]}|{key[3]}|{key[4]}".encode("utf-8")
        ).hexdigest()
        disk_path = self.cache_dir / f"{digest}.png"

        with self._cache_lock:
            cached = self._cache.get(key)
            if cached is not None:
                return cached

        if disk_path.is_file():
            try:
                data = disk_path.read_bytes()
                if data:
                    with self._cache_lock:
                        if len(self._cache) > 256:
                            self._cache.clear()
                        self._cache[key] = data
                    return data
            except Exception:
                pass

        with self._cache_lock:
            file_lock = self._inflight_locks.setdefault(digest, threading.Lock())

        with file_lock:
            with self._cache_lock:
                cached = self._cache.get(key)
            if cached is not None:
                return cached

            if disk_path.is_file():
                try:
                    data = disk_path.read_bytes()
                    if data:
                        with self._cache_lock:
                            if len(self._cache) > 256:
                                self._cache.clear()
                            self._cache[key] = data
                        return data
                except Exception:
                    pass

            with Image.open(full_path) as raw_img:
                is_bg = category == "tanks" or (category == "ui" and full_path.stem == "talent_chart_bg")
                if not is_bg and category in ("fish", "pets", "decor", "events", "items", "ui"):
                    rgba = raw_img.convert("RGBA")
                    alpha = rgba.getchannel("A")
                    bbox = alpha.point(lambda a: 255 if a >= 16 else 0).getbbox()
                    if bbox is not None:
                        cropped = rgba.crop(bbox)
                        cw, ch = cropped.size
                        pad = max(4, int(round(max(cw, ch) * 0.04)))
                        padded = Image.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
                        padded.paste(cropped, (pad, pad))
                        rgba = padded

                    rw, rh = rgba.size
                    max_edge = 256 if category in ("items", "ui") else 512
                    if max(rw, rh) > max_edge:
                        scale = max_edge / float(max(rw, rh))
                        rgba = rgba.resize(
                            (max(1, int(round(rw * scale))), max(1, int(round(rh * scale)))),
                            Image.Resampling.LANCZOS,
                        )
                    buf = io.BytesIO()
                    rgba.save(buf, format="PNG", optimize=False, compress_level=1)
                    data = buf.getvalue()
                else:
                    img = raw_img.convert("RGBA" if category == "ui" else "RGB")
                    tw, th = img.size
                    if tw > 2560:
                        scale = 2560.0 / float(tw)
                        img = img.resize(
                            (2560, max(1, int(round(th * scale)))),
                            Image.Resampling.LANCZOS,
                        )
                    buf = io.BytesIO()
                    img.save(buf, format="PNG", optimize=False, compress_level=1)
                    data = buf.getvalue()

            try:
                self.cache_dir.mkdir(parents=True, exist_ok=True)
                tmp_path = self.cache_dir / f".{digest}.{threading.get_ident()}.tmp"
                tmp_path.write_bytes(data)
                os.replace(tmp_path, disk_path)
            except Exception:
                pass

            with self._cache_lock:
                # Keep memory bounded if huge DLC packs are loaded
                if len(self._cache) > 256:
                    self._cache.clear()
                self._cache[key] = data
            return data

    def _safe_resolve(self, root: Path, rel: str) -> Path | None:
        cleaned = urllib.parse.unquote(rel).lstrip("/\\")
        if not cleaned or ".." in Path(cleaned).parts:
            return None
        candidate = (root / cleaned).resolve()
        try:
            candidate.relative_to(root)
        except ValueError:
            return None
        return candidate if candidate.is_file() else None

    def start(self) -> int:
        if self._server is not None:
            return self.port
        owner = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, _format: str, *_args: Any) -> None:
                return

            def do_GET(self) -> None:
                parsed = urllib.parse.urlsplit(self.path)
                req_path = parsed.path

                if req_path.startswith("/frontend/"):
                    rel = req_path[len("/frontend/"):]
                    target = owner._safe_resolve(owner.frontend_dir, rel)
                    if target is None:
                        self.send_response(404)
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    data = target.read_bytes()
                    mime, _ = mimetypes.guess_type(str(target))
                    if target.suffix.lower() == ".js":
                        mime = "application/javascript; charset=utf-8"
                    elif target.suffix.lower() == ".css":
                        mime = "text/css; charset=utf-8"
                    elif target.suffix.lower() == ".html":
                        mime = "text/html; charset=utf-8"
                    self.send_response(200)
                    self.send_header("Content-Type", mime or "application/octet-stream")
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                    return

                if req_path.startswith("/opt-asset/"):
                    rest = req_path[len("/opt-asset/"):]
                    parts = rest.split("/", 1)
                    if len(parts) != 2 or parts[0] not in ALLOWED_ASSET_CATS:
                        self.send_response(404)
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    cat, fname = parts
                    target = owner._safe_resolve(owner.assets_dir / cat, fname)
                    if target is None:
                        self.send_response(404)
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    try:
                        ext = target.suffix.lower()
                        if ext == ".webp":
                            data = target.read_bytes()
                            mime = "image/webp"
                        elif ext == ".png":
                            data = owner._optimize_png(target, cat)
                            mime = "image/png"
                        else:
                            data = target.read_bytes()
                            mime, _ = mimetypes.guess_type(str(target))
                        self.send_response(200)
                        self.send_header("Content-Type", mime or "image/png")
                        self.send_header("Cache-Control", "public, max-age=31536000, immutable")
                        self.send_header("Content-Length", str(len(data)))
                        self.end_headers()
                        self.wfile.write(data)
                    except Exception:
                        self.send_response(500)
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                    return

                self.send_response(404)
                self.send_header("Content-Length", "0")
                self.end_headers()

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = int(self._server.server_address[1])
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            name="LuminaAssetServer",
            daemon=True,
        )
        self._thread.start()
        return self.port

    def stop(self) -> None:
        srv = self._server
        self._server = None
        if srv is not None:
            try:
                srv.shutdown()
                srv.server_close()
            except Exception:
                pass
