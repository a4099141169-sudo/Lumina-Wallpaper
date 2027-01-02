"""pywebview JS <-> Python bridge and central application coordinator."""

from __future__ import annotations

import base64
import io
import json
import mimetypes
import os
import threading
import time
from pathlib import Path
from typing import Any

from PIL import Image

from core.asset_server import LocalAssetServer
from core.input_engine import GlobalInputListener
from core.save_manager import SaveManager, normalize_target_fps
from core.simulation_engine import SimulationEngine
from core.updater import (
    check_latest_release,
    download_and_stage_update,
    launch_updater_trampoline,
    read_local_version,
)
from win32.occlusion_detector import OcclusionDetector
from win32.startup_helper import is_startup_enabled, set_startup_enabled
from win32.tray_manager import TrayManager
from win32.wallpaper_window import WallpaperWindowController, get_virtual_screen_layout


def _encode_asset_data_uri(full_path: Path, category: str) -> str:
    """Load an image in-memory, auto-trim transparent padding & cap size for low VRAM.

    Never mutates the original file on disk.
    """
    ext = full_path.suffix.lower()
    if ext == ".svg":
        raw = full_path.read_bytes()
        return f"data:image/svg+xml;base64,{base64.b64encode(raw).decode('ascii')}"

    if ext == ".webp":
        raw = full_path.read_bytes()
        return f"data:image/webp;base64,{base64.b64encode(raw).decode('ascii')}"

    if ext == ".png":
        with Image.open(full_path) as raw_img:
            if category in ("fish", "pet", "decor", "event", "item"):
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
                max_edge = 256 if category == "item" else 512
                if max(rw, rh) > max_edge:
                    scale = max_edge / float(max(rw, rh))
                    rgba = rgba.resize(
                        (max(1, int(round(rw * scale))), max(1, int(round(rh * scale)))),
                        Image.Resampling.LANCZOS,
                    )
                buf = io.BytesIO()
                rgba.save(buf, format="PNG", optimize=True)
                return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"

            # Tank background: keep full opacity, cap width to 2560px for crisp 2K cover
            img = raw_img.convert("RGBA")
            tw, th = img.size
            if tw > 2560:
                scale = 2560.0 / float(tw)
                img = img.resize(
                    (2560, max(1, int(round(th * scale)))),
                    Image.Resampling.LANCZOS,
                )
            buf = io.BytesIO()
            img.save(buf, format="PNG", optimize=True)
            return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"

    raw = full_path.read_bytes()
    mime, _ = mimetypes.guess_type(str(full_path))
    return f"data:{mime or 'image/png'};base64,{base64.b64encode(raw).decode('ascii')}"


def save_snapshot_png(
    data_url: str,
    output_dir: Path | None = None,
) -> tuple[bool, Path | None, str]:
    """Safely validate and save a canvas PNG snapshot to Pictures/LuminaWallpaperTank."""
    prefix = "data:image/png;base64,"
    raw_url = str(data_url or "")
    if not raw_url.startswith(prefix):
        return False, None, "截圖格式無效"
    b64_part = raw_url[len(prefix):]
    if len(b64_part) > 35_000_000:
        return False, None, "截圖檔案過大"
    try:
        img_bytes = base64.b64decode(b64_part, validate=True)
    except Exception:
        return False, None, "截圖資料解碼失敗"
    if len(img_bytes) > 25_000_000 or not img_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return False, None, "PNG 驗證失敗"

    target_dir = (
        Path(output_dir)
        if output_dir is not None
        else (Path.home() / "Pictures" / "LuminaWallpaperTank")
    )
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        dest = target_dir / f"Lumina_{stamp}.png"
        counter = 1
        while dest.exists():
            dest = target_dir / f"Lumina_{stamp}_{counter}.png"
            counter += 1
        tmp = target_dir / f".snap_{os.getpid()}_{threading.get_ident()}.tmp"
        tmp.write_bytes(img_bytes)
        os.replace(tmp, dest)
        return True, dest, f"已儲存桌布截圖：{dest.name}"
    except Exception:
        return False, None, "儲存截圖失敗"


def export_diagnostics_to_dir(
    base_dir: Path,
    output_dir: Path | None = None,
) -> tuple[bool, bool, Path | None, str]:
    """Run read-only project diagnostics and atomically export a timestamped report."""
    from tools.diagnose_project import run_diagnostics

    ok_all, lines = run_diagnostics(Path(base_dir))
    target_dir = (
        Path(output_dir)
        if output_dir is not None
        else (Path(os.environ.get("APPDATA") or Path.home()) / "LuminaWallpaperTank" / "backups")
    )
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        dest = target_dir / f"Lumina_Diagnostics_{stamp}.txt"
        counter = 1
        while dest.exists():
            dest = target_dir / f"Lumina_Diagnostics_{stamp}_{counter}.txt"
            counter += 1
        body = "=== Lumina Wallpaper Tank Diagnostics ===\n" + "\n".join(f"  {ln}" for ln in lines) + "\n"
        tmp = target_dir / f".diag_{os.getpid()}_{threading.get_ident()}.tmp"
        tmp.write_text(body, encoding="utf-8")
        os.replace(tmp, dest)
        status = "PASS" if ok_all else "FAIL"
        return True, ok_all, dest, f"診斷報告已匯出：{dest.name}（{status}）"
    except Exception:
        return False, False, None, "匯出診斷報告失敗"


class AppCoordinator:
    """Coordinates Win32 wallpaper, occlusion throttling, input, simulation, tray & saves."""

    def __init__(
        self,
        base_dir: Path,
        layout: dict[str, Any],
        asset_base_url: str = "",
        asset_server: LocalAssetServer | None = None,
    ) -> None:
        self.base_dir = Path(base_dir)
        self.asset_base_url = asset_base_url.rstrip("/")
        self.asset_server = asset_server
        self.layout = layout
        self.vx = int(layout.get("vx", 0))
        self.vy = int(layout.get("vy", 0))
        self.width = int(layout.get("vw", 1920))
        self.height = int(layout.get("vh", 1080))
        self.safe_bottom = int(layout.get("safeBottom", 64))
        self.safe_right = int(layout.get("safeRight", 26))
        self.manifest_path = self.base_dir / "assets" / "assets_manifest.json"
        self.save_mgr = SaveManager(self.base_dir / "save.json")

        self._sim_lock = threading.RLock()
        loaded, source = self.save_mgr.load()
        self.load_source = source
        self.sim = SimulationEngine(self.base_dir, loaded)

        self.wallpaper = WallpaperWindowController(self.width, self.height, self.vx, self.vy)
        self.occlusion = OcclusionDetector(
            self.width,
            self.height,
            self.wallpaper.get_hwnd,
            monitors=layout.get("monitors"),
        )

        self._interactive = False
        self._revealed = False
        self._revealed_at = 0.0
        self._post_reveal_nudged = False
        self._boot_mounted_at = 0.0
        self._occluded = False
        self._last_hover_push_ts = 0.0
        self._mode_lock = threading.Lock()
        self._stop_event = threading.Event()
        self._shutdown_done = threading.Event()
        self._loop_thread: threading.Thread | None = None

        self.window: Any = None
        self.input_listener: GlobalInputListener | None = None
        self.tray: TrayManager | None = None
        self.pending_update: dict[str, Any] | None = None
        self._update_prompt_auto_interactive = False
        self._update_prompt_dismissed = False
        self._update_lock = threading.Lock()
        self.update_state: dict[str, Any] = {
            "status": "idle",  # "idle" | "available" | "downloading" | "ready" | "error"
            "progress": 0,
            "message": "",
            "remote_version": "",
            "local_version": read_local_version(self.base_dir),
            "payload_dir": "",
            "changelog": "",
            "download_url": "",
            "sha256": "",
        }

    def get_update_status(self) -> dict[str, Any]:
        with self._update_lock:
            return dict(self.update_state)

    def attach(self, window: Any, input_listener: GlobalInputListener, tray: TrayManager) -> None:
        self.window = window
        self.input_listener = input_listener
        self.tray = tray

    def is_interactive(self) -> bool:
        with self._mode_lock:
            return self._interactive

    def get_configured_target_fps(self) -> int:
        with self._sim_lock:
            raw = (self.sim.state.get("settings") or {}).get("target_fps", 60)
        return normalize_target_fps(raw)

    def compute_effective_fps(self, occluded: bool) -> int:
        return 5 if occluded else self.get_configured_target_fps()

    def sync_occlusion_fps(self, now_occ: bool | None = None) -> int:
        occ = self.occlusion.is_occluded() if now_occ is None else bool(now_occ)
        fps = self.compute_effective_fps(occ)
        if occ != self._occluded:
            self._occluded = occ
            self._eval_js(
                "if (window.LuminaBridge && window.LuminaBridge.setTargetFps) "
                f"{{ window.LuminaBridge.setTargetFps({fps}); }}"
            )
        return fps

    def _eval_js(self, script: str) -> None:
        if self.window is None:
            return
        try:
            self.window.evaluate_js(script)
        except Exception:
            pass

    def set_mode(self, interactive: bool, show_toast: bool = True) -> bool:
        target = bool(interactive)
        with self._mode_lock:
            self._interactive = target
            self._revealed = True
        self.wallpaper.apply_mode(target)
        if self.tray is not None:
            self.tray.update()
        js_i = "true" if target else "false"
        js_t = "true" if show_toast else "false"
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.setInteractionMode) "
            f"{{ window.LuminaBridge.setInteractionMode({js_i}, {js_t}); }}"
        )
        return target

    def prepare_hidden_wallpaper(self) -> None:
        """Mount into wallpaper host while keeping the window hidden until frame 1 renders."""
        with self._mode_lock:
            self._interactive = False
            self._revealed = False
            self._revealed_at = 0.0
            self._post_reveal_nudged = False
            self._boot_mounted_at = time.monotonic()
        self.wallpaper.apply_mode(False, show=False)
        if self.tray is not None:
            self.tray.update()

    def reveal_wallpaper(self, show_toast: bool = True) -> bool:
        """Reveal the already-mounted wallpaper window once the first real frame is painted."""
        with self._mode_lock:
            if self._revealed:
                return True
            self._revealed = True
            self._revealed_at = time.monotonic()
            self._post_reveal_nudged = False
            target = self._interactive
        self.wallpaper.apply_mode(target, show=True)
        if self.tray is not None:
            self.tray.update()
        js_i = "true" if target else "false"
        js_t = "true" if show_toast else "false"
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.kickRender) "
            "{ window.LuminaBridge.kickRender(); } "
            "if (window.LuminaBridge && window.LuminaBridge.setInteractionMode) "
            f"{{ window.LuminaBridge.setInteractionMode({js_i}, {js_t}); }}"
        )
        return True

    def toggle_mode(self) -> bool:
        return self.set_mode(not self.is_interactive(), show_toast=True)

    def handle_global_mouse_for_interactive(
        self,
        kind: str,
        x: int,
        y: int,
        wheel_delta: int = 0,
    ) -> None:
        if not self.is_interactive():
            return
        self.wallpaper.forward_mouse_event(kind, x, y, wheel_delta)

    def scan_asset_manifest(self) -> dict[str, str]:
        """Return fast loopback HTTP URLs (or base64 URIs in headless tests) for every real PNG."""
        result: dict[str, str] = {}
        assets_root = self.base_dir / "assets"
        cat_dirs = {
            "tank": "tanks",
            "fish": "fish",
            "pet": "pets",
            "decor": "decor",
            "event": "events",
            "item": "items",
            "ui": "ui",
        }

        def _url_for(rel_path: Path, category: str) -> str:
            if self.asset_base_url:
                subdir = cat_dirs.get(category, rel_path.parent.name)
                mtime = int(rel_path.stat().st_mtime_ns)
                return f"{self.asset_base_url}/opt-asset/{subdir}/{rel_path.name}?v={mtime}"
            return _encode_asset_data_uri(rel_path, category)

        # 1) Manifest-listed entries (prefers newer file when both .png and .webp exist)
        chosen_mtime: dict[str, int] = {}
        if self.manifest_path.is_file():
            try:
                manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
                for entry in manifest.get("assets", []):
                    rel = entry.get("path", "")
                    aid = entry.get("id", "")
                    category = entry.get("category", "fish")
                    if not rel or not aid:
                        continue
                    full = self.base_dir / rel
                    alt_webp = full.with_suffix(".webp") if full.suffix.lower() == ".png" else None
                    candidates = [p for p in (full, alt_webp) if p is not None and p.is_file()]
                    if not candidates:
                        continue
                    picked = max(candidates, key=lambda p: p.stat().st_mtime_ns)
                    try:
                        mtime_ns = int(picked.stat().st_mtime_ns)
                        result[aid] = _url_for(picked, category)
                        chosen_mtime[aid] = mtime_ns
                    except Exception:
                        continue
            except Exception:
                pass

        # 2) Auto-discover PNG/WebP placed directly in assets/{tanks,fish,pets,decor,events,items,ui}/
        for cat_key, subdir in cat_dirs.items():
            folder = assets_root / subdir
            if not folder.is_dir():
                continue
            files = sorted(
                (p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in (".png", ".webp")),
                key=lambda p: p.name,
            )
            for full in files:
                aid = full.stem
                try:
                    mtime_ns = int(full.stat().st_mtime_ns)
                    if aid in chosen_mtime and mtime_ns <= chosen_mtime[aid]:
                        continue
                    result[aid] = _url_for(full, cat_key)
                    chosen_mtime[aid] = mtime_ns
                except Exception:
                    continue
        return result

    def rescan_assets_to_ui(self) -> None:
        manifest = self.scan_asset_manifest()
        payload = json.dumps(manifest, ensure_ascii=False)
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.reloadAssets) "
            f"{{ window.LuminaBridge.reloadAssets({payload}); }}"
        )

    def switch_tank_from_tray(self, tank_id: str) -> bool:
        with self._sim_lock:
            ok, _msg = self.sim.switch_tank(tank_id)
            if ok:
                self.save_mgr.save(self.sim.state)
            snap_obj = self.sim.build_snapshot(include_catalogs=False)
        if ok:
            snap = json.dumps(snap_obj, ensure_ascii=False)
            self._eval_js(
                "if (window.LuminaBridge && window.LuminaBridge.syncFullState) "
                f"{{ window.LuminaBridge.syncFullState({snap}); }}"
            )
            if self.tray is not None:
                self.tray.update()
        return ok

    def get_tank_menu_items(self) -> list[dict[str, Any]]:
        with self._sim_lock:
            unlocked = set(self.sim.state.get("unlocked_tanks", ["tank01_reef"]))
            active = self.sim.state.get("active_tank", "tank01_reef")
            return [
                {
                    "id": t["id"],
                    "name": t["name"],
                    "active": t["id"] == active,
                }
                for t in self.sim.tanks_list
                if t["id"] in unlocked
            ]

    def save_now(self) -> bool:
        with self._sim_lock:
            ok = self.save_mgr.save(self.sim.state)
            if ok:
                self.save_mgr.backup_to_appdata(self.sim.state)
        msg = "已手動存檔！" if ok else "存檔失敗，請稍後再試"
        safe_msg = json.dumps(msg, ensure_ascii=False)
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.showToast) "
            f"{{ window.LuminaBridge.showToast({safe_msg}); }}"
        )
        return ok

    def collect_all_from_tray(self) -> dict[str, Any]:
        with self._sim_lock:
            res = self.sim.collect_all_drops()
            if res.get("ok"):
                self.save_mgr.save(self.sim.state)
            snap_obj = self.sim.build_snapshot(include_catalogs=False)
        snap = json.dumps(snap_obj, ensure_ascii=False)
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.syncFullState) "
            f"{{ window.LuminaBridge.syncFullState({snap}); }}"
        )
        safe_msg = json.dumps(res.get("msg", ""), ensure_ascii=False)
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.showToast) "
            f"{{ window.LuminaBridge.showToast({safe_msg}); }}"
        )
        if self.tray is not None:
            self.tray.update()
        return res

    def is_clock_enabled(self) -> bool:
        with self._sim_lock:
            return bool((self.sim.state.get("settings") or {}).get("desktop_clock", False))

    def toggle_clock_from_tray(self) -> bool:
        with self._sim_lock:
            cur = bool((self.sim.state.get("settings") or {}).get("desktop_clock", False))
            next_val = not cur
            self.sim.update_settings({"desktop_clock": next_val})
            self.save_mgr.save(self.sim.state)
            snap_obj = self.sim.build_snapshot(include_catalogs=False)
        snap = json.dumps(snap_obj, ensure_ascii=False)
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.syncFullState) "
            f"{{ window.LuminaBridge.syncFullState({snap}); }}"
        )
        msg = "桌面微光時鐘：已開啟" if next_val else "桌面微光時鐘：已關閉"
        safe_msg = json.dumps(msg, ensure_ascii=False)
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.showToast) "
            f"{{ window.LuminaBridge.showToast({safe_msg}); }}"
        )
        if self.tray is not None:
            self.tray.update()
        return next_val

    def reset_save(self) -> bool:
        with self._sim_lock:
            self.save_mgr.reset()
            self.sim = SimulationEngine(self.base_dir, None)
            self.save_mgr.save(self.sim.state)
            snap_obj = self.sim.build_snapshot(include_catalogs=False)
        snap = json.dumps(snap_obj, ensure_ascii=False)
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.syncFullState) "
            f"{{ window.LuminaBridge.syncFullState({snap}); }}"
        )
        return True

    def _check_updates_on_startup(self) -> None:
        try:
            res = check_latest_release(base_dir=self.base_dir, timeout_sec=3.0)
            if res.get("available"):
                self.pending_update = res
                self._update_prompt_dismissed = False
                with self._update_lock:
                    if self.update_state.get("status") in ("idle", "available", "error"):
                        self.update_state.update({
                            "status": "available",
                            "progress": 0,
                            "message": str(res.get("message") or ""),
                            "remote_version": str(res.get("remote_version") or ""),
                            "local_version": str(res.get("local_version") or read_local_version(self.base_dir)),
                            "changelog": str(res.get("changelog") or ""),
                            "download_url": str(res.get("download_url") or ""),
                            "sha256": str(res.get("sha256") or ""),
                            "payload_dir": "",
                        })
                if not self.is_interactive():
                    self._update_prompt_auto_interactive = True
                    self.set_mode(True, show_toast=False)
                payload = json.dumps(res, ensure_ascii=False)
                self._eval_js(
                    "if (window.LuminaBridge && window.LuminaBridge.onUpdateAvailable) "
                    f"{{ window.LuminaBridge.onUpdateAvailable({payload}); }}"
                )
        except Exception:
            pass

    def start_background_loop(self) -> None:
        if self._loop_thread is not None:
            return
        self._stop_event.clear()
        self._loop_thread = threading.Thread(
            target=self._run_loop,
            name="LuminaCoreLoop",
            daemon=True,
        )
        self._loop_thread.start()
        threading.Thread(
            target=self._check_updates_on_startup,
            name="LuminaUpdateCheck",
            daemon=True,
        ).start()

    def get_env_payload(self) -> dict[str, Any]:
        return {
            "interactive": self.is_interactive(),
            "safeBottom": self.safe_bottom,
            "safeRight": self.safe_right,
            "screenWidth": self.width,
            "screenHeight": self.height,
            "primary": self.layout.get("primary"),
            "monitors": self.layout.get("monitors", []),
        }

    def _check_monitor_hotplug(self) -> None:
        new_layout = get_virtual_screen_layout()
        sig_old = (self.vx, self.vy, self.width, self.height, len(self.layout.get("monitors", [])))
        sig_new = (
            int(new_layout["vx"]),
            int(new_layout["vy"]),
            int(new_layout["vw"]),
            int(new_layout["vh"]),
            len(new_layout.get("monitors", [])),
        )
        if sig_new == sig_old:
            return
        self.layout = new_layout
        self.vx, self.vy, self.width, self.height = sig_new[:4]
        self.safe_bottom = int(new_layout["safeBottom"])
        self.safe_right = int(new_layout.get("safeRight", 26))
        self.wallpaper.update_bounds(self.vx, self.vy, self.width, self.height)
        self.occlusion.update_monitors(new_layout.get("monitors", []))
        self.wallpaper.apply_mode(self.is_interactive())
        env_json = json.dumps(self.get_env_payload(), ensure_ascii=False)
        self._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.setScreenLayout) "
            f"{{ window.LuminaBridge.setScreenLayout({env_json}); }}"
        )

    def _run_loop(self) -> None:
        prev_mono = time.monotonic()
        sim_accum = 0.0
        save_accum = 0.0
        backup_accum = 0.0
        occ_accum = 0.0
        z_accum = 0.0
        last_backup_date = time.strftime("%Y-%m-%d")
        try:
            self.save_mgr.prune_tiered_backups()
        except Exception:
            pass
        while not self._stop_event.wait(0.025 if self.is_interactive() else 0.1):
            now_mono = time.monotonic()
            dt = max(0.001, min(0.5, now_mono - prev_mono))
            prev_mono = now_mono
            sim_accum += dt
            save_accum += dt
            backup_accum += dt
            occ_accum += dt
            z_accum += dt

            js_scripts: list[str] = []

            if not self._revealed and self._boot_mounted_at > 0.0 and (now_mono - self._boot_mounted_at) >= 3.0:
                self.reveal_wallpaper(show_toast=True)
            elif (
                self._revealed
                and not self._post_reveal_nudged
                and self._revealed_at > 0.0
                and (now_mono - self._revealed_at) >= 0.30
            ):
                self._post_reveal_nudged = True
                self.wallpaper.nudge_compositor()
                js_scripts.append(
                    "if (window.LuminaBridge && window.LuminaBridge.kickRender) "
                    "{ window.LuminaBridge.kickRender(); }"
                )

            # 1) Drain global input queue, Alt+H toggle, Esc/Tab hotkeys & non-blocking interactive mouse queue
            toggle = False
            esc_pressed = False
            tab_pressed = False
            events: list[tuple[str, float, float, str]] = []
            mouse_items: list[tuple[str, int, int, int]] = []
            if self.input_listener is not None:
                toggle, events = self.input_listener.drain()
                if hasattr(self.input_listener, "drain_escape"):
                    esc_pressed = bool(self.input_listener.drain_escape())
                if hasattr(self.input_listener, "drain_tab"):
                    tab_pressed = bool(self.input_listener.drain_tab())
                mouse_items = self.input_listener.drain_interactive_mouse()
            if toggle:
                self.toggle_mode()
            if esc_pressed and self.is_interactive():
                js_scripts.append(
                    "if (window.LuminaBridge && window.LuminaBridge.onNativeEscape) "
                    "{ window.LuminaBridge.onNativeEscape(); }"
                )
            if tab_pressed and self.is_interactive():
                js_scripts.append(
                    "if (window.LuminaBridge && window.LuminaBridge.onNativeTab) "
                    "{ window.LuminaBridge.onNativeTab(); }"
                )

            if mouse_items:
                last_move: tuple[int, int] | None = None
                if self.is_interactive():
                    for kind, sx, sy, wdelta in mouse_items:
                        if kind == "move":
                            last_move = (sx, sy)
                            continue
                        ok, rx, ry = self.wallpaper.map_interactive_point(sx, sy)
                        if ok:
                            js_scripts.append(
                                "if (window.LuminaBridge && window.LuminaBridge.onNativeMouse) "
                                f"{{ window.LuminaBridge.onNativeMouse({json.dumps(kind)}, {rx:.6f}, {ry:.6f}, {int(wdelta)}); }}"
                            )
                    if last_move is not None:
                        ok, rx, ry = self.wallpaper.map_interactive_point(last_move[0], last_move[1])
                        if ok:
                            js_scripts.append(
                                "if (window.LuminaBridge && window.LuminaBridge.onNativeMouse) "
                                f'{{ window.LuminaBridge.onNativeMouse("move", {rx:.6f}, {ry:.6f}, 0); }}'
                            )
                else:
                    # Passthrough mode: forward throttled hover coords (~12 Hz) for shy garden eels
                    for kind, sx, sy, _wdelta in mouse_items:
                        if kind == "move":
                            last_move = (sx, sy)
                    if last_move is not None and (now_mono - self._last_hover_push_ts) >= 0.08:
                        self._last_hover_push_ts = now_mono
                        ok, rx, ry = self.wallpaper.map_interactive_point(last_move[0], last_move[1])
                        if ok:
                            js_scripts.append(
                                "if (window.LuminaBridge && window.LuminaBridge.onPointerHover) "
                                f"{{ window.LuminaBridge.onPointerHover({rx:.6f}, {ry:.6f}); }}"
                            )

            # 2) Thread-safe simulation updates under _sim_lock (never call _eval_js inside lock)
            auto_rotated = False
            rotated_snap: str | None = None
            should_sim = bool(events) or sim_accum >= 0.1
            if should_sim:
                step_dt = sim_accum
                sim_accum = 0.0
                with self._sim_lock:
                    emitted: list[dict[str, Any]] = []
                    last_delta = None
                    if events:
                        for ev_type, ts, val, sid in events:
                            res = self.sim.apply_input_event(ev_type, ts, val, sid)
                            last_delta = res["delta"]
                            emitted.extend(res["events"])

                    tick_events = self.sim.tick(step_dt)
                    if tick_events:
                        emitted.extend(tick_events)
                        if any(e.get("type") == "tank_auto_rotated" for e in tick_events):
                            auto_rotated = True
                            rotated_snap = json.dumps(
                                self.sim.build_snapshot(include_catalogs=False),
                                ensure_ascii=False,
                            )

                    if emitted or (last_delta and last_delta.get("accepted")):
                        payload_obj: dict[str, Any] = {
                            "events": emitted,
                            "feed_bar": round(self.sim.input_proc.feed_bar, 1),
                            "fever_remaining": round(self.sim.input_proc.fever_remaining, 1),
                            "water_quality": round(self.sim.state["water_quality"], 1),
                            "algae_level": round(self.sim.state["algae_level"], 1),
                        }
                        if last_delta is not None:
                            payload_obj["delta"] = last_delta
                            payload_obj["combo"] = self.sim.input_proc.combo
                            payload_obj["deep_current_remaining"] = round(
                                self.sim.input_proc.deep_current_remaining, 1
                            )
                        payload = json.dumps(payload_obj, ensure_ascii=False)
                        js_scripts.append(
                            "if (window.LuminaBridge && window.LuminaBridge.onEngineEvents) "
                            f"{{ window.LuminaBridge.onEngineEvents({payload}); }}"
                        )

                    if save_accum >= 60.0:
                        save_accum = 0.0
                        self.save_mgr.save(self.sim.state)

                    cur_date = time.strftime("%Y-%m-%d")
                    if cur_date != last_backup_date:
                        last_backup_date = cur_date
                        try:
                            self.save_mgr.prune_tiered_backups()
                        except Exception:
                            pass

                    if backup_accum >= 300.0:
                        backup_accum = 0.0
                        self.save_mgr.save(self.sim.state)
                        self.save_mgr.backup_to_appdata(self.sim.state)

            if auto_rotated and rotated_snap is not None:
                js_scripts.append(
                    "if (window.LuminaBridge && window.LuminaBridge.syncFullState) "
                    f"{{ window.LuminaBridge.syncFullState({rotated_snap}); }}"
                )
                if self.tray is not None:
                    self.tray.update()

            for script in js_scripts:
                self._eval_js(script)

            # 3) Periodically reinforce HWND_BOTTOM / Z-order & monitor hot-plug (~2.0s)
            if z_accum >= 2.0:
                z_accum = 0.0
                self.wallpaper.keep_at_bottom()
                self._check_monitor_hotplug()

            # 4) Occlusion detection (~1.0s): configured target_fps <-> 5 FPS
            if occ_accum >= 1.0:
                occ_accum = 0.0
                self.sync_occlusion_fps()

    def shutdown(self) -> None:
        if self._shutdown_done.is_set():
            return
        self._shutdown_done.set()
        self._stop_event.set()

        # Persist state atomically FIRST before tearing down hooks, tray, or window
        try:
            with self._sim_lock:
                self.save_mgr.save(self.sim.state)
                self.save_mgr.backup_to_appdata(self.sim.state)
        except Exception:
            pass
        if self.input_listener is not None:
            self.input_listener.stop()
        if self.tray is not None:
            self.tray.stop()
        if self.asset_server is not None:
            self.asset_server.stop()
        try:
            self.wallpaper.detach()
        except Exception:
            pass
        if self.window is not None:
            try:
                self.window.destroy()
            except Exception:
                pass
        try:
            self.wallpaper.refresh_desktop_wallpaper()
        except Exception:
            pass


class BridgeApi:
    """Thread-safe RPC wrapper exposed to pywebview JavaScript."""

    def __init__(self, coordinator: AppCoordinator) -> None:
        self._c = coordinator

    def get_bootstrap(self) -> dict[str, Any]:
        with self._c._sim_lock:
            snap = self._c.sim.build_snapshot()
        return {
            "snapshot": snap,
            "assets": self._c.scan_asset_manifest(),
            "env": self._c.get_env_payload(),
        }

    def get_snapshot(self) -> dict[str, Any]:
        with self._c._sim_lock:
            return self._c.sim.build_snapshot(include_catalogs=False)

    def scan_assets(self) -> dict[str, str]:
        return self._c.scan_asset_manifest()

    def set_mode(self, interactive: bool) -> bool:
        return self._c.set_mode(interactive, show_toast=True)

    def toggle_mode(self) -> bool:
        return self._c.toggle_mode()

    def notify_first_frame_ready(self) -> bool:
        return self._c.reveal_wallpaper(show_toast=True)

    def feed_fish(self, fish_uid: str, golden: bool = False) -> dict[str, Any]:
        with self._c._sim_lock:
            res = self._c.sim.feed_fish(fish_uid, golden)
            if res.get("ok"):
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"result": res, "snapshot": snap}

    def collect_drop(self, drop_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, payload = self._c.sim.collect_drop(drop_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "payload": payload, "snapshot": snap}

    def buy_fish(self, species_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, fish = self._c.sim.buy_fish(species_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "fish": fish, "auto_sold": bool(ok and fish is None), "snapshot": snap}

    def buy_pet(self, pet_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.buy_pet(pet_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def toggle_equip_pet(self, pet_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.toggle_equip_pet(pet_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def buy_decor(self, decor_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.buy_decor(decor_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def toggle_equip_decor(self, decor_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.toggle_equip_decor(decor_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def place_decor(
        self,
        decor_id: str,
        x_norm: float | None = None,
        y_norm: float | None = None,
        monitor_index: int = 0,
    ) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, inst = self._c.sim.place_decor_instance(
                decor_id,
                x_norm,
                y_norm,
                monitor_index=int(monitor_index or 0),
            )
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "instance": inst, "snapshot": snap}

    def move_decor(
        self,
        uid: str,
        x_norm: float,
        y_norm: float,
        monitor_index: int | None = None,
    ) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.move_decor_instance(
                str(uid),
                float(x_norm),
                float(y_norm),
                monitor_index=int(monitor_index) if monitor_index is not None else None,
            )
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def transform_decor(
        self,
        uid: str,
        scale: float | None = None,
        flip_x: bool | None = None,
    ) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.transform_decor_instance(
                str(uid),
                float(scale) if scale is not None else None,
                bool(flip_x) if flip_x is not None else None,
            )
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def remove_decor(self, uid: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.remove_decor_instance(str(uid))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def claim_order(self, order_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, lv_events = self._c.sim.claim_order(order_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "level_events": lv_events, "snapshot": snap}

    def clean_algae_step(self) -> dict[str, Any]:
        with self._c._sim_lock:
            res = self._c.sim.clean_algae_step()
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": True, "result": res, "snapshot": snap}

    def unlock_tank(self, tank_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.unlock_tank(tank_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        if ok and self._c.tray is not None:
            self._c.tray.update()
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def switch_tank(self, tank_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.switch_tank(tank_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        if ok and self._c.tray is not None:
            self._c.tray.update()
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def cycle_tank(self, step: int = 1) -> dict[str, Any]:
        with self._c._sim_lock:
            unlocked_set = set(self._c.sim.state.get("unlocked_tanks") or ["tank01_reef"])
            unlocked = [tid for tid in self._c.sim.tanks_by_id if tid in unlocked_set]
            if not unlocked:
                unlocked = ["tank01_reef"]
            if len(unlocked) <= 1:
                snap = self._c.sim.build_snapshot(include_catalogs=False)
                return {
                    "ok": False,
                    "tank_id": unlocked[0],
                    "msg": "目前僅解鎖 1 座水箱（解鎖更多水箱後即可用 Tab 快速切換）",
                    "snapshot": snap,
                }
            cur_tid = str(self._c.sim.state.get("active_tank") or unlocked[0])
            cur_idx = unlocked.index(cur_tid) if cur_tid in unlocked else 0
            delta = 1 if int(step) >= 0 else -1
            next_idx = (cur_idx + delta) % len(unlocked)
            next_tid = unlocked[next_idx]
            ok, msg = self._c.sim.switch_tank(next_tid)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
                tname = str(self._c.sim.tanks_by_id.get(next_tid, {}).get("name") or next_tid)
                msg = f"已切換至：{tname}（{next_idx + 1}/{len(unlocked)}）"
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        if ok and self._c.tray is not None:
            self._c.tray.update()
        return {"ok": ok, "tank_id": next_tid if ok else cur_tid, "msg": msg, "snapshot": snap}

    def rename_fish(self, fish_uid: str, nickname: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.rename_fish(fish_uid, nickname)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def start_fusion(self, recipe_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.start_fusion(recipe_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def claim_fusion(self, pod_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, fish = self._c.sim.claim_fusion(pod_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "fish": fish, "snapshot": snap}

    def sell_fish(self, fish_uid: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, payout = self._c.sim.sell_fish(fish_uid)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "payout": payout, "snapshot": snap}

    def sell_fish_batch(self, fish_uids: list[str]) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, payout = self._c.sim.sell_fish_batch(list(fish_uids or []))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "payout": payout, "snapshot": snap}

    def release_fish(self, fish_uid: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.release_fish_for_astral(fish_uid)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def ascend_fish(self, fish_uid: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.ascend_fish_to_astral(fish_uid)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def transfer_fish(self, fish_uid: str, target_tank_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.transfer_fish(fish_uid, target_tank_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def evolve_fish(self, fish_uid: str, target_species_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.evolve_fish(fish_uid, target_species_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def collect_all_drops(self) -> dict[str, Any]:
        with self._c._sim_lock:
            res = self._c.sim.collect_all_drops()
            if res.get("ok"):
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {**res, "snapshot": snap}

    def trigger_pet_skill(self, pet_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, emitted = self._c.sim.trigger_pet_active_skill(pet_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "events": emitted, "snapshot": snap}

    def upgrade_talent(self, talent_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.upgrade_talent(talent_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def respec_talents(self) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.respec_talents()
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def store_fish_in_reserve(self, fish_uid: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.store_fish_in_reserve(str(fish_uid))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def store_fish_batch_in_reserve(self, fish_uids: list[str]) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, moved_uids = self._c.sim.store_fish_batch_in_reserve(list(fish_uids or []))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {
            "ok": ok,
            "msg": msg,
            "moved_uids": moved_uids,
            "moved_count": len(moved_uids),
            "snapshot": snap,
        }

    def retrieve_fish_from_reserve(
        self,
        fish_uid: str,
        target_tank_id: str | None = None,
    ) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.retrieve_fish_from_reserve(
                str(fish_uid),
                str(target_tank_id) if target_tank_id else None,
            )
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def expand_reserve_pool(self) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.expand_reserve_pool()
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def upgrade_fish_workshop(self, fish_uid: str, mode: str = "star") -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, detail = self._c.sim.upgrade_fish_workshop(str(fish_uid), str(mode or "star"))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "detail": detail, "snapshot": snap}

    def get_pavilion_fusion_recipes(self, pavilion: str, search: str = "") -> dict[str, Any]:
        with self._c._sim_lock:
            recipes = self._c.sim.get_pavilion_fusion_recipes(str(pavilion), search=str(search or ""))
        return {"ok": True, "recipes": recipes}

    def start_pavilion_fusion(self, species_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.start_pavilion_fusion(str(species_id))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def claim_v51_welcome_gift(self) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.claim_v51_welcome_gift()
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def update_settings(self, patch: dict[str, Any]) -> dict[str, Any]:
        with self._c._sim_lock:
            settings = self._c.sim.update_settings(patch)
            self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        if isinstance(patch, dict) and "target_fps" in patch and not self._c._occluded:
            fps = normalize_target_fps(settings.get("target_fps", 60))
            self._c._eval_js(
                "if (window.LuminaBridge && window.LuminaBridge.setTargetFps) "
                f"{{ window.LuminaBridge.setTargetFps({fps}); }}"
            )
        return {"ok": True, "settings": settings, "snapshot": snap}

    def click_event(self, event_uid: str) -> dict[str, Any]:
        with self._c._sim_lock:
            done, msg, payload = self._c.sim.click_random_event(event_uid)
            if done:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"done": done, "msg": msg, "payload": payload, "snapshot": snap}

    def dismiss_offline_summary(self) -> dict[str, Any]:
        with self._c._sim_lock:
            self._c.sim.dismiss_offline_summary()
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": True, "snapshot": snap}

    def switch_tank_from_tray(self, tank_id: str) -> bool:
        return self._c.switch_tank_from_tray(tank_id)

    def get_tank_menu_items(self) -> list[dict[str, Any]]:
        return self._c.get_tank_menu_items()

    def start_dynamic_fusion(self, items: list[str]) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.start_dynamic_fusion(list(items or []))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def claim_weekly_order(self, order_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, lv_events = self._c.sim.claim_weekly_order(order_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "level_events": lv_events, "snapshot": snap}

    def claim_codex_milestone(self, threshold: int) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, lv_events = self._c.sim.claim_codex_milestone(int(threshold))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "level_events": lv_events, "snapshot": snap}

    def claim_achievement(self, ach_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, lv_events = self._c.sim.claim_achievement(str(ach_id))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "level_events": lv_events, "snapshot": snap}

    def save_tank_snapshot(self, data_url: str) -> dict[str, Any]:
        ok, dest, msg = save_snapshot_png(data_url)
        return {"ok": ok, "path": str(dest) if dest else "", "msg": msg}

    def save_decor_preset(self, slot: int) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.save_decor_preset(int(slot))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def apply_decor_preset(self, slot: int) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.apply_decor_preset(int(slot))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def upgrade_food_quality(self) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.upgrade_food_quality()
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def use_time_spring(self, fish_uid: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg, events = self._c.sim.use_time_spring(fish_uid)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "events": events, "snapshot": snap}

    def expand_tank(self, tank_id: str, kind: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.expand_tank_capacity(str(tank_id), str(kind))
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def export_diagnostics_report(self) -> dict[str, Any]:
        ok, overall_pass, dest, msg = export_diagnostics_to_dir(self._c.base_dir)
        return {
            "ok": ok,
            "overall_pass": overall_pass,
            "path": str(dest) if dest else "",
            "msg": msg,
        }

    def open_snapshots_folder(self) -> dict[str, Any]:
        target = Path.home() / "Pictures" / "LuminaWallpaperTank"
        try:
            target.mkdir(parents=True, exist_ok=True)
            if hasattr(os, "startfile"):
                os.startfile(str(target))
            return {"ok": True, "path": str(target), "msg": "已開啟截圖資料夾"}
        except Exception:
            return {"ok": False, "path": str(target), "msg": "無法開啟截圖資料夾"}

    def open_backups_folder(self) -> dict[str, Any]:
        target = Path(os.environ.get("APPDATA") or Path.home()) / "LuminaWallpaperTank" / "backups"
        try:
            target.mkdir(parents=True, exist_ok=True)
            if hasattr(os, "startfile"):
                os.startfile(str(target))
            return {"ok": True, "path": str(target), "msg": "已開啟備份資料夾"}
        except Exception:
            return {"ok": False, "path": str(target), "msg": "無法開啟備份資料夾"}

    def upgrade_pet(self, pet_id: str) -> dict[str, Any]:
        with self._c._sim_lock:
            ok, msg = self._c.sim.upgrade_pet(pet_id)
            if ok:
                self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        return {"ok": ok, "msg": msg, "snapshot": snap}

    def get_app_info(self) -> dict[str, Any]:
        pending = (
            self._c.pending_update
            if (self._c.pending_update and not self._c._update_prompt_dismissed)
            else None
        )
        return {
            "version": read_local_version(self._c.base_dir),
            "startup_enabled": is_startup_enabled(),
            "pending_update": pending,
            "update_state": self._c.get_update_status(),
        }

    def get_update_status(self) -> dict[str, Any]:
        return self._c.get_update_status()

    def dismiss_update_prompt(self) -> dict[str, Any]:
        self._c._update_prompt_dismissed = True
        if self._c._update_prompt_auto_interactive:
            self._c._update_prompt_auto_interactive = False
            self._c.set_mode(False, show_toast=False)
        return {"ok": True}

    def set_startup_enabled(self, enabled: bool) -> dict[str, Any]:
        target = bool(enabled)
        ok = set_startup_enabled(target, self._c.base_dir)
        with self._c._sim_lock:
            self._c.sim.update_settings({"startup_enabled": target if ok else is_startup_enabled()})
            self._c.save_mgr.save(self._c.sim.state)
            snap = self._c.sim.build_snapshot(include_catalogs=False)
        msg = ("已開啟開機自動啟動" if target else "已關閉開機自動啟動") if ok else "設定開機啟動失敗（需 Windows 權限）"
        return {"ok": ok, "startup_enabled": is_startup_enabled(), "msg": msg, "snapshot": snap}

    def check_updates(self) -> dict[str, Any]:
        cur = self._c.get_update_status()
        if cur.get("status") == "ready" and cur.get("payload_dir") and Path(str(cur["payload_dir"])).is_dir():
            return {
                "available": True,
                "offline": False,
                "status": "ready",
                "progress": 100,
                "local_version": cur.get("local_version") or read_local_version(self._c.base_dir),
                "remote_version": cur.get("remote_version") or "",
                "changelog": cur.get("changelog") or "",
                "download_url": cur.get("download_url") or "",
                "sha256": cur.get("sha256") or "",
                "message": cur.get("message") or f"新版本 v{cur.get('remote_version')} 已下載完成！請重新啟動遊戲套用更新",
            }
        if cur.get("status") == "downloading":
            return {
                "available": True,
                "offline": False,
                "status": "downloading",
                "progress": int(cur.get("progress") or 0),
                "local_version": cur.get("local_version") or read_local_version(self._c.base_dir),
                "remote_version": cur.get("remote_version") or "",
                "changelog": cur.get("changelog") or "",
                "download_url": cur.get("download_url") or "",
                "sha256": cur.get("sha256") or "",
                "message": cur.get("message") or f"正在背景下載 v{cur.get('remote_version')}（{int(cur.get('progress') or 0)}%）",
            }
        res = check_latest_release(base_dir=self._c.base_dir, timeout_sec=3.0)
        if res.get("available"):
            self._c.pending_update = res
            with self._c._update_lock:
                if self._c.update_state.get("status") in ("idle", "available", "error"):
                    self._c.update_state.update({
                        "status": "available",
                        "progress": 0,
                        "message": str(res.get("message") or ""),
                        "remote_version": str(res.get("remote_version") or ""),
                        "local_version": str(res.get("local_version") or read_local_version(self._c.base_dir)),
                        "changelog": str(res.get("changelog") or ""),
                        "download_url": str(res.get("download_url") or ""),
                        "sha256": str(res.get("sha256") or ""),
                        "payload_dir": "",
                    })
        return res

    def start_background_update(self) -> dict[str, Any]:
        with self._c._update_lock:
            cur_status = self._c.update_state.get("status")
            cur_remote = str(self._c.update_state.get("remote_version") or "")
            cur_payload = str(self._c.update_state.get("payload_dir") or "")
            if cur_status == "downloading":
                return {
                    "ok": True,
                    "already_running": True,
                    "status": "downloading",
                    "progress": int(self._c.update_state.get("progress") or 0),
                    "remote_version": cur_remote,
                    "message": "正在背景下載更新中，可繼續安心遊玩",
                }
            if cur_status == "ready" and cur_payload and Path(cur_payload).is_dir():
                ready_snapshot = dict(self._c.update_state)
            else:
                ready_snapshot = None

        if ready_snapshot is not None:
            r_json = json.dumps(ready_snapshot, ensure_ascii=False)
            self._c._eval_js(
                "if (window.LuminaBridge && window.LuminaBridge.onUpdateReady) "
                f"{{ window.LuminaBridge.onUpdateReady({r_json}); }}"
            )
            return {
                "ok": True,
                "status": "ready",
                "remote_version": str(ready_snapshot.get("remote_version") or ""),
                "message": f"新版本 v{ready_snapshot.get('remote_version')} 已下載完成！請重新啟動遊戲套用更新",
            }

        info = self._c.pending_update or check_latest_release(base_dir=self._c.base_dir, timeout_sec=3.0)
        if not info.get("available"):
            return {"ok": False, "status": "idle", "message": info.get("message") or "目前已是最新版本"}

        dl_url = str(info.get("download_url") or "")
        expected_sha = str(info.get("sha256") or "")
        remote_ver = str(info.get("remote_version") or "")
        local_ver = str(info.get("local_version") or read_local_version(self._c.base_dir))
        init_msg = f"正在背景下載 v{remote_ver}，您可以繼續遊玩！"

        with self._c._update_lock:
            self._c.update_state.update({
                "status": "downloading",
                "progress": 4,
                "message": init_msg,
                "remote_version": remote_ver,
                "local_version": local_ver,
                "payload_dir": "",
                "changelog": str(info.get("changelog") or ""),
                "download_url": dl_url,
                "sha256": expected_sha,
            })

        self._c._update_prompt_dismissed = True
        if self._c._update_prompt_auto_interactive:
            self._c._update_prompt_auto_interactive = False
            self._c.set_mode(False, show_toast=False)

        init_json = json.dumps(init_msg, ensure_ascii=False)
        self._c._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.onUpdateProgress) "
            f"{{ window.LuminaBridge.onUpdateProgress(4, {init_json}); }}"
        )

        def _push_progress(pct: int, text: str) -> None:
            clamped = max(0, min(99, int(pct)))
            msg_str = str(text)
            with self._c._update_lock:
                if self._c.update_state.get("status") == "downloading":
                    self._c.update_state["progress"] = clamped
                    self._c.update_state["message"] = msg_str
            t_json = json.dumps(msg_str, ensure_ascii=False)
            self._c._eval_js(
                "if (window.LuminaBridge && window.LuminaBridge.onUpdateProgress) "
                f"{{ window.LuminaBridge.onUpdateProgress({clamped}, {t_json}); }}"
            )

        def _worker() -> None:
            try:
                staged = download_and_stage_update(dl_url, expected_sha, on_progress=_push_progress)
            except Exception:
                staged = {
                    "ok": False,
                    "reason": "unexpected_error",
                    "message": "背景下載發生未預期錯誤，可稍後重試",
                }
            if staged.get("ok"):
                ready_msg = f"新版本 v{remote_ver} 下載與校驗完成！請重新啟動遊戲套用更新"
                with self._c._update_lock:
                    self._c.update_state.update({
                        "status": "ready",
                        "progress": 100,
                        "message": ready_msg,
                        "payload_dir": str(staged.get("payload_dir") or ""),
                    })
                    ready_snap = dict(self._c.update_state)
                m_json = json.dumps(ready_msg, ensure_ascii=False)
                r_json = json.dumps(ready_snap, ensure_ascii=False)
                self._c._eval_js(
                    "if (window.LuminaBridge && window.LuminaBridge.onUpdateProgress) "
                    f"{{ window.LuminaBridge.onUpdateProgress(100, {m_json}); }}"
                )
                self._c._eval_js(
                    "if (window.LuminaBridge && window.LuminaBridge.onUpdateReady) "
                    f"{{ window.LuminaBridge.onUpdateReady({r_json}); }}"
                )
            else:
                err_msg = str(staged.get("message") or "下載更新檔失敗，請稍後再試")
                with self._c._update_lock:
                    self._c.update_state.update({
                        "status": "error",
                        "progress": 0,
                        "message": err_msg,
                        "payload_dir": "",
                    })
                    err_snap = dict(self._c.update_state)
                e_json = json.dumps(err_snap, ensure_ascii=False)
                self._c._eval_js(
                    "if (window.LuminaBridge && window.LuminaBridge.onUpdateError) "
                    f"{{ window.LuminaBridge.onUpdateError({e_json}); }}"
                )

        threading.Thread(
            target=_worker,
            name="LuminaBgUpdateDownload",
            daemon=True,
        ).start()
        return {
            "ok": True,
            "status": "downloading",
            "remote_version": remote_ver,
            "message": f"已開始在背景下載 v{remote_ver}，您可以繼續輕鬆遊玩！",
        }

    def install_staged_update(self) -> dict[str, Any]:
        with self._c._update_lock:
            status = self._c.update_state.get("status")
            payload_dir = str(self._c.update_state.get("payload_dir") or "")
            remote_ver = str(self._c.update_state.get("remote_version") or "")
        if status != "ready" or not payload_dir or not Path(payload_dir).is_dir():
            return {
                "ok": False,
                "reason": "not_ready",
                "message": "更新檔尚未下載完成，請先背景下載",
            }
        with self._c._sim_lock:
            self._c.save_mgr.save(self._c.sim.state)
            self._c.save_mgr.backup_to_appdata(self._c.sim.state)
        launched = launch_updater_trampoline(
            base_dir=self._c.base_dir,
            payload_dir=Path(payload_dir),
            pid=os.getpid(),
        )
        if not launched:
            return {"ok": False, "reason": "launch_failed", "message": "無法啟動更新腳本"}

        def _finish_and_exit() -> None:
            time.sleep(0.45)
            try:
                self._c.shutdown()
            except Exception:
                pass
            time.sleep(0.25)
            os._exit(0)

        threading.Thread(
            target=_finish_and_exit,
            name="LuminaUpdateExit",
            daemon=True,
        ).start()
        return {
            "ok": True,
            "remote_version": remote_ver,
            "message": f"已完成安全存檔，正在重新啟動進入 v{remote_ver}...",
        }

    def apply_update(self) -> dict[str, Any]:
        cur = self._c.get_update_status()
        if cur.get("status") == "ready" and cur.get("payload_dir") and Path(str(cur["payload_dir"])).is_dir():
            return self.install_staged_update()
        return self.start_background_update()

    def rescan_assets(self) -> dict[str, Any]:
        manifest = self._c.scan_asset_manifest()
        payload = json.dumps(manifest, ensure_ascii=False)
        self._c._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.reloadAssets) "
            f"{{ window.LuminaBridge.reloadAssets({payload}); }}"
        )
        return {"ok": True, "count": len(manifest), "msg": f"已重新掃描 {len(manifest)} 張實圖素材"}

    def backup_save_now(self) -> dict[str, Any]:
        with self._c._sim_lock:
            if self._c.sim.state is not None:
                ok, dest = self._c.save_mgr.backup_to_appdata(self._c.sim.state)
            else:
                ok, dest = False, None
        msg = f"已備份至 AppData：{dest.name}" if (ok and dest) else "備份至 AppData 失敗"
        return {"ok": bool(ok), "path": str(dest) if dest else "", "msg": msg}

    def save_now(self) -> dict[str, Any]:
        ok = self._c.save_now()
        return {"ok": ok, "msg": "已儲存進度！" if ok else "存檔失敗"}

    def reset_save(self) -> bool:
        return self._c.reset_save()
