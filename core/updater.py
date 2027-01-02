"""Non-blocking auto-updater, SHA-256 staging, and content hot-patch helper."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Callable

# ==============================================================================
# 更新設定集中管理區（請將下方 GITHUB_RELEASE_REPO 改為你的公開 Release 倉庫）
# 即使主程式原始碼放在 Private Repo，只要建立一個公開的 Release Repo 並放上
# version.json 與 .zip 發行檔，玩家端即可免 Token 自動檢查與下載更新。
# 亦可透過根目錄 config.json 的 "update_repo" 欄位覆蓋此預設值。
# ==============================================================================
GITHUB_RELEASE_REPO = "a4099141169-sudo/Lumina-Wallpaper"
DEFAULT_REPO = GITHUB_RELEASE_REPO
UPDATE_CHECK_TIMEOUT_SEC = 3.0
UPDATE_DOWNLOAD_TIMEOUT_SEC = 180.0

_PLACEHOLDER_REPOS = frozenset({
    "",
    "YOUR_GITHUB_OWNER/LuminaWallpaperTank-Releases",
    "LuminaWallpaperTank/LuminaWallpaperTank",
})

PROTECTED_USER_FILENAMES = frozenset({"save.json", "config.json", ".env"})
PROTECTED_USER_SUFFIXES = (".bak", ".tmp")


def read_local_version(base_dir: Path) -> str:
    vpath = Path(base_dir) / "version.txt"
    if not vpath.is_file():
        return "0.1.0"
    raw = vpath.read_text(encoding="utf-8").strip().lstrip("vV")
    return raw or "0.1.0"


def resolve_release_repo(base_dir: Path | None = None, repo: str | None = None) -> str:
    """Resolve owner/repo from explicit arg, optional config.json, or centralized constant."""
    if repo is not None and str(repo).strip():
        return str(repo).strip()
    if base_dir is not None:
        for cfg_name, key in (("config.json", "update_repo"), ("update_config.json", "github_repo")):
            cfg_path = Path(base_dir) / cfg_name
            if not cfg_path.is_file():
                continue
            try:
                doc = json.loads(cfg_path.read_text(encoding="utf-8"))
                val = str(doc.get(key) or "").strip() if isinstance(doc, dict) else ""
                if val:
                    return val
            except Exception:
                continue
    return GITHUB_RELEASE_REPO


def is_repo_configured(repo: str) -> bool:
    """Return False when repo is still a placeholder or invalid owner/repo string."""
    cleaned = str(repo or "").strip()
    if cleaned in _PLACEHOLDER_REPOS or "YOUR_GITHUB_OWNER" in cleaned:
        return False
    parts = cleaned.split("/")
    return len(parts) == 2 and all(bool(p.strip()) for p in parts)


def _parse_semver(ver: str) -> tuple[int, ...]:
    cleaned = str(ver or "0.0.0").strip().lstrip("vV")
    cleaned = cleaned.split("-", 1)[0].split("+", 1)[0]
    nums = [int(p) for p in re.findall(r"\d+", cleaned)]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums[:3])


def compare_semver(local_v: str, remote_v: str) -> int:
    """Return -1 if local < remote, 0 if equal, 1 if local > remote."""
    a = _parse_semver(local_v)
    b = _parse_semver(remote_v)
    if a < b:
        return -1
    if a > b:
        return 1
    return 0


def verify_sha256(file_path: Path, expected_hex: str) -> bool:
    p = Path(file_path)
    want = str(expected_hex or "").strip().lower()
    if not p.is_file() or len(want) != 64:
        return False
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower() == want


def is_protected_user_relpath(rel_posix: str) -> bool:
    """Guard player-owned save/config/secret files from ever being overwritten."""
    norm = str(rel_posix or "").replace("\\", "/").lstrip("/")
    if not norm:
        return False
    name = norm.rsplit("/", 1)[-1].lower()
    if name in PROTECTED_USER_FILENAMES or name.startswith(".env."):
        return True
    return any(name.endswith(sfx) for sfx in PROTECTED_USER_SUFFIXES)


def _parse_version_json_payload(data: dict[str, Any], local_ver: str, repo: str) -> dict[str, Any]:
    remote_ver = str(data.get("version") or data.get("tag_name") or "").strip().lstrip("vV")
    if not remote_ver:
        return {
            "available": False,
            "offline": False,
            "local_version": local_ver,
            "remote_version": local_ver,
            "repo": repo,
            "message": "目前版本已是最新",
        }
    has_update = compare_semver(local_ver, remote_ver) < 0
    return {
        "available": has_update,
        "offline": False,
        "unconfigured": False,
        "local_version": local_ver,
        "remote_version": remote_ver,
        "download_url": str(data.get("download_url") or data.get("html_url") or ""),
        "sha256": str(data.get("sha256") or "").strip().lower(),
        "published_at": str(data.get("published_at") or ""),
        "changelog": str(data.get("changelog") or data.get("body") or "")[:1400],
        "repo": repo,
        "message": f"發現新版本 v{remote_ver}" if has_update else f"已是最新版本 v{local_ver}",
    }


def _http_get_json(url: str, local_ver: str, timeout_sec: float) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json, application/json",
            "User-Agent": f"LuminaWallpaperTank/{local_ver}",
        },
    )
    timeout = max(0.5, min(5.0, float(timeout_sec)))
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        if getattr(resp, "status", 200) != 200:
            raise urllib.error.HTTPError(url, resp.status, "HTTP error", resp.headers, None)
        return json.loads(resp.read().decode("utf-8"))


def check_latest_release(
    base_dir: Path | None = None,
    repo: str | None = None,
    timeout_sec: float = UPDATE_CHECK_TIMEOUT_SEC,
    version_json_url: str | None = None,
) -> dict[str, Any]:
    """Check latest public GitHub Release (prefers version.json asset) with strict timeout.

    Works without any API token for public release repositories. Returns silently on
    unconfigured placeholder repos, offline mode, or timeout so startup never blocks.
    """
    local_ver = read_local_version(base_dir) if base_dir is not None else "0.1.0"
    resolved_repo = resolve_release_repo(base_dir=base_dir, repo=repo)

    if not version_json_url and not is_repo_configured(resolved_repo):
        return {
            "available": False,
            "offline": False,
            "unconfigured": True,
            "local_version": local_ver,
            "remote_version": local_ver,
            "repo": resolved_repo,
            "message": f"尚未設定更新倉庫（目前版本 v{local_ver}）",
        }

    primary_url = (
        str(version_json_url).strip()
        if version_json_url
        else f"https://github.com/{resolved_repo}/releases/latest/download/version.json"
    )
    try:
        data = _http_get_json(primary_url, local_ver, timeout_sec)
        if isinstance(data, dict):
            return _parse_version_json_payload(data, local_ver, resolved_repo)
    except urllib.error.HTTPError as exc:
        if version_json_url or exc.code != 404:
            return {
                "available": False,
                "offline": True,
                "local_version": local_ver,
                "remote_version": local_ver,
                "repo": resolved_repo,
                "message": f"暫時無法連線至更新伺服器（目前版本 v{local_ver}）",
            }
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return {
            "available": False,
            "offline": True,
            "local_version": local_ver,
            "remote_version": local_ver,
            "repo": resolved_repo,
            "message": f"離線模式（目前版本 v{local_ver}）",
        }

    # Fallback: GitHub Releases latest API (supports public release repo without Token)
    api_url = f"https://api.github.com/repos/{resolved_repo}/releases/latest"
    try:
        release = _http_get_json(api_url, local_ver, timeout_sec)
        assets = release.get("assets") or []
        v_asset_url = ""
        zip_asset_url = ""
        for ast in assets:
            if not isinstance(ast, dict):
                continue
            aname = str(ast.get("name") or "").lower()
            dl = str(ast.get("browser_download_url") or "")
            if aname == "version.json" and dl:
                v_asset_url = dl
            elif aname.endswith(".zip") and dl and not zip_asset_url:
                zip_asset_url = dl
        if v_asset_url:
            vj = _http_get_json(v_asset_url, local_ver, timeout_sec)
            if isinstance(vj, dict):
                parsed = _parse_version_json_payload(vj, local_ver, resolved_repo)
                if not parsed.get("download_url") and zip_asset_url:
                    parsed["download_url"] = zip_asset_url
                return parsed
        merged = dict(release)
        merged["download_url"] = zip_asset_url or str(release.get("html_url") or "")
        return _parse_version_json_payload(merged, local_ver, resolved_repo)
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return {
            "available": False,
            "offline": True,
            "local_version": local_ver,
            "remote_version": local_ver,
            "repo": resolved_repo,
            "message": f"離線模式（目前版本 v{local_ver}）",
        }


def _is_allowed_download_url(url: str) -> bool:
    low = str(url or "").strip().lower()
    return (
        low.startswith("https://")
        or low.startswith("http://127.0.0.1")
        or low.startswith("http://localhost")
        or low.startswith("file://")
    )


def download_and_stage_update(
    download_url: str,
    expected_sha256: str,
    staging_root: Path | None = None,
    timeout_sec: float = UPDATE_DOWNLOAD_TIMEOUT_SEC,
    on_progress: Callable[[int, str], None] | None = None,
) -> dict[str, Any]:
    """Download ZIP, verify SHA-256 strictly, and extract safely without player files."""
    def _emit(pct: int, text: str) -> None:
        if on_progress is None:
            return
        try:
            on_progress(max(0, min(100, int(pct))), str(text))
        except Exception:
            pass

    want_sha = str(expected_sha256 or "").strip().lower()
    if len(want_sha) != 64 or not re.fullmatch(r"[0-9a-f]{64}", want_sha):
        return {
            "ok": False,
            "reason": "missing_sha256",
            "message": "更新資訊缺少有效的 SHA-256 校驗碼，已拒絕下載",
        }
    if not _is_allowed_download_url(download_url):
        return {
            "ok": False,
            "reason": "unsafe_url",
            "message": "更新下載網址不符合安全規範（僅允許 HTTPS 或本機測試位址）",
        }

    root = Path(staging_root) if staging_root is not None else (Path(tempfile.gettempdir()) / "lumina_update")
    payload_dir = root / "payload"
    zip_path = root / "update_package.zip"
    root.mkdir(parents=True, exist_ok=True)
    if payload_dir.exists():
        shutil.rmtree(payload_dir, ignore_errors=True)
    payload_dir.mkdir(parents=True, exist_ok=True)

    _emit(4, "正在連線至 GitHub 下載更新包...")
    try:
        req = urllib.request.Request(
            download_url,
            headers={"User-Agent": "LuminaWallpaperTank-Updater"},
        )
        with urllib.request.urlopen(req, timeout=max(3.0, float(timeout_sec))) as resp:
            raw_len = resp.headers.get("Content-Length") if resp.headers else None
            total_bytes = int(raw_len) if (raw_len and str(raw_len).isdigit()) else 0
            downloaded = 0
            last_pct = 4
            chunk_size = 262144
            with zip_path.open("wb") as out:
                while True:
                    chunk = resp.read(chunk_size)
                    if not chunk:
                        break
                    out.write(chunk)
                    downloaded += len(chunk)
                    dl_mb = downloaded / (1024 * 1024)
                    if total_bytes > 0:
                        tot_mb = total_bytes / (1024 * 1024)
                        pct = 5 + int((downloaded / float(total_bytes)) * 79.0)
                        pct = max(5, min(84, pct))
                        if pct >= last_pct + 2 or downloaded >= total_bytes:
                            last_pct = pct
                            _emit(pct, f"正在下載更新包... {dl_mb:.1f} / {tot_mb:.1f} MB")
                    else:
                        pct = min(82, 5 + int(dl_mb * 0.25))
                        if pct >= last_pct + 3:
                            last_pct = pct
                            _emit(pct, f"正在下載更新包... {dl_mb:.1f} MB")
    except Exception:
        zip_path.unlink(missing_ok=True)
        return {
            "ok": False,
            "reason": "download_failed",
            "message": "下載更新檔失敗，請稍後再試",
        }

    _emit(88, "正在進行 SHA-256 安全校驗...")
    if not verify_sha256(zip_path, want_sha):
        zip_path.unlink(missing_ok=True)
        return {
            "ok": False,
            "reason": "sha256_mismatch",
            "message": "更新檔 SHA-256 校驗失敗，已中止更新",
        }

    _emit(94, "校驗通過！正在安全解壓縮更新檔...")
    # Safely extract ZIP (Zip-Slip guard + strip single top wrapper + skip protected files)
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            if zf.testzip() is not None:
                raise zipfile.BadZipFile("ZIP integrity check failed")
            file_infos = [info for info in zf.infolist() if not info.is_dir()]
            tops = {
                info.filename.replace("\\", "/").split("/", 1)[0]
                for info in file_infos
                if "/" in info.filename.replace("\\", "/")
            }
            has_root_files = any("/" not in info.filename.replace("\\", "/") for info in file_infos)
            strip_prefix = f"{next(iter(tops))}/" if (len(tops) == 1 and not has_root_files) else ""
            payload_resolved = payload_dir.resolve()
            extracted = 0
            for info in file_infos:
                raw_name = info.filename.replace("\\", "/")
                rel = raw_name[len(strip_prefix):] if (strip_prefix and raw_name.startswith(strip_prefix)) else raw_name
                rel = rel.lstrip("/")
                if not rel or ".." in Path(rel).parts or is_protected_user_relpath(rel):
                    continue
                dest = (payload_dir / rel).resolve()
                if payload_resolved not in dest.parents:
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info) as src, dest.open("wb") as out:
                    shutil.copyfileobj(src, out)
                extracted += 1
    except Exception:
        shutil.rmtree(payload_dir, ignore_errors=True)
        zip_path.unlink(missing_ok=True)
        return {
            "ok": False,
            "reason": "extract_failed",
            "message": "解壓更新檔失敗，已中止更新",
        }

    _emit(99, "準備套用更新並自動重啟...")

    return {
        "ok": True,
        "payload_dir": str(payload_dir),
        "zip_path": str(zip_path),
        "sha256": want_sha,
        "extracted_count": extracted,
        "message": "更新檔校驗通過，準備套用更新",
    }


def launch_updater_trampoline(
    base_dir: Path,
    payload_dir: Path,
    pid: int | None = None,
    no_relaunch: bool = False,
) -> bool:
    """Spawn updater trampoline silently (CREATE_NO_WINDOW) from outside base_dir."""
    staged_bat = Path(payload_dir) / "tools" / "updater_trampoline.bat"
    local_bat = Path(base_dir) / "tools" / "updater_trampoline.bat"
    src_bat = staged_bat if staged_bat.is_file() else local_bat
    if not src_bat.is_file():
        return False

    run_dir = Path(payload_dir).resolve().parent
    run_dir.mkdir(parents=True, exist_ok=True)
    temp_bat = run_dir / "updater_trampoline_run.bat"
    try:
        shutil.copy2(src_bat, temp_bat)
    except Exception:
        temp_bat = src_bat

    wait_pid = str(int(pid if pid is not None else os.getpid()))
    relaunch_flag = "no_relaunch" if no_relaunch else "relaunch"
    args = ["cmd.exe", "/c", str(temp_bat), str(payload_dir), str(base_dir), wait_pid, relaunch_flag]
    creationflags = 0
    startupinfo = None
    if os.name == "nt":
        creationflags = (
            getattr(subprocess, "CREATE_NO_WINDOW", 0)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        )
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = 0  # SW_HIDE
    try:
        subprocess.Popen(
            args,
            cwd=str(run_dir),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creationflags,
            startupinfo=startupinfo,
            close_fds=True,
        )
        return True
    except Exception:
        return False


def diff_content_manifest(
    local_manifest_path: Path,
    remote_manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    """Return incremental new/updated pack or asset entries for v1.x+ hot-patching."""
    local_map: dict[str, dict[str, Any]] = {}
    lp = Path(local_manifest_path)
    if lp.is_file():
        try:
            local_doc = json.loads(lp.read_text(encoding="utf-8"))
            for item in local_doc.get("assets", []):
                key = str(item.get("id") or item.get("path") or "")
                if key:
                    local_map[key] = item
        except Exception:
            pass

    pending: list[dict[str, Any]] = []
    for rem in (remote_manifest or {}).get("assets", []):
        if not isinstance(rem, dict):
            continue
        key = str(rem.get("id") or rem.get("path") or "")
        if not key:
            continue
        loc = local_map.get(key)
        if loc is None:
            pending.append(rem)
            continue
        rem_sha = str(rem.get("sha256") or "").lower()
        loc_sha = str(loc.get("sha256") or "").lower()
        if rem_sha and rem_sha != loc_sha:
            pending.append(rem)
        elif str(rem.get("version") or "") != str(loc.get("version") or ""):
            if rem.get("version"):
                pending.append(rem)
    return pending
