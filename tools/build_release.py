"""One-click release packager for Lumina Wallpaper Tank (portable Win64 ZIP + optional PyInstaller).

Produces:
  - dist/LuminaWallpaperTank-v{version}-win64.zip
  - dist/version.json (with SHA-256 checksum, download URL, changelog, published_at)

Strictly excludes player saves, configs, secrets, dev tests, caches, and personal local paths.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.updater import GITHUB_RELEASE_REPO, read_local_version, resolve_release_repo

EXCLUDED_DIRS = frozenset({
    ".git",
    ".github",
    ".pytest_cache",
    "__pycache__",
    "dist",
    "build",
    "_internal",
    "tests",
    "art_backup",
    "decor_work",
    "ui_blueprints",
    "node_modules",
    ".venv",
    "venv",
    ".mypy_cache",
    ".ruff_cache",
})

EXCLUDED_FILE_PATTERNS = (
    "save.json",
    "config.json",
    "update_config.json",
    "*.bak",
    "*.tmp",
    "*.pyc",
    "*.pyo",
    ".env",
    ".env.*",
    "Lumina_v0.1_assets.zip",
    "Lumina_50_art.zip",
    "Lumina_3x3_colored.zip",
    "Lumina_UI_v5.1.zip",
    "ART_PROGRESS.md",
    "RELEASE_NOTES_TEMPLATE.md",
    "*.log",
    "*.spec",
    "LuminaWallpaperTank.exe",
    "《微光深海桌布*藍圖.md",
    "LuminaWallpaperTank-*.zip",
)

FORBIDDEN_ARCHIVE_PATTERNS = (
    "save.json",
    "config.json",
    "*.bak",
    "*.tmp",
    ".env",
    ".env.*",
    "*.pyc",
    "__pycache__/*",
    ".git/*",
    "tests/*",
)

_LOCAL_FILE_URI_RE = re.compile(r"file:///[a-zA-Z]:/[^)\s\"']*/([^/)\s\"']+)")


def _is_excluded_file(filename: str) -> bool:
    low = filename.lower()
    for pat in EXCLUDED_FILE_PATTERNS:
        if fnmatch.fnmatch(low, pat.lower()):
            return True
    return False


def _sanitize_markdown_paths(text: str) -> str:
    """Replace personal absolute file:/// links with clean relative basenames."""
    return _LOCAL_FILE_URI_RE.sub(lambda m: m.group(1), text)


def _extract_latest_changelog(base_dir: Path, version: str) -> str:
    cp = base_dir / "CHANGELOG.md"
    if not cp.is_file():
        return f"Lumina Wallpaper Tank v{version} 正式發行版本。"
    raw = cp.read_text(encoding="utf-8")
    sections = re.split(r"(?=^##\s+)", raw, flags=re.MULTILINE)
    target_major = ".".join(version.split(".")[:2])
    chosen = ""
    for sec in reversed(sections):
        head = sec.splitlines()[0].strip() if sec.splitlines() else ""
        if f"v{version}" in head or f"v{target_major}" in head:
            chosen = sec.strip()
            break
    if not chosen and len(sections) > 1:
        chosen = sections[-1].strip()
    return _sanitize_markdown_paths(chosen)[:1400]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def _audit_archive(zip_path: Path) -> list[str]:
    violations: list[str] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            violations.append(f"ZIP_CORRUPT: {bad}")
        for info in zf.infolist():
            if info.is_dir():
                continue
            arc = info.filename.replace("\\", "/")
            # Strip optional single top-level wrapper folder for pattern matching
            rel = arc.split("/", 1)[1] if "/" in arc else arc
            name = rel.rsplit("/", 1)[-1]
            for pat in FORBIDDEN_ARCHIVE_PATTERNS:
                if fnmatch.fnmatch(rel.lower(), pat.lower()) or fnmatch.fnmatch(name.lower(), pat.lower()):
                    violations.append(f"FORBIDDEN_ENTRY: {arc} (matched {pat})")
                    break
            if rel.lower().endswith(".md"):
                md_text = zf.read(info).decode("utf-8", errors="ignore")
                if re.search(r"file:///[a-zA-Z]:/", md_text):
                    violations.append(f"LOCAL_PATH_LEAK: {arc}")
    return violations


def _run_preflight_checks(base_dir: Path) -> None:
    print("[build_release] Running pytest suite...")
    r_test = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=str(base_dir))
    if r_test.returncode != 0:
        raise RuntimeError(f"pytest failed with exit code {r_test.returncode}")

    print("[build_release] Running diagnose_project.py...")
    r_diag = subprocess.run([sys.executable, "tools/diagnose_project.py"], cwd=str(base_dir))
    if r_diag.returncode != 0:
        raise RuntimeError(f"diagnose_project.py failed with exit code {r_diag.returncode}")


_WEBP_ASSET_CATS = frozenset({"fish", "pets", "decor", "events", "items", "ui", "tanks"})


def _copy_optimized_assets(
    src_assets: Path,
    dst_assets: Path,
    use_webp: bool = True,
    webp_quality: int = 90,
) -> dict[str, int]:
    """Copy assets/ into a release bundle, optionally slimming PNGs to pre-trimmed WebP.

    Never mutates src_assets. Keeps original master PNGs safe in the dev workspace.
    """
    from PIL import Image

    src_root = Path(src_assets).resolve()
    dst_root = Path(dst_assets).resolve()
    if dst_root.exists():
        shutil.rmtree(dst_root)
    dst_root.mkdir(parents=True, exist_ok=True)

    stats = {"copied": 0, "converted": 0, "src_bytes": 0, "dst_bytes": 0}
    for item in sorted(src_root.rglob("*")):
        if not item.is_file():
            continue
        rel = item.relative_to(src_root)
        stats["src_bytes"] += item.stat().st_size
        cat = rel.parts[0] if len(rel.parts) >= 2 else ""
        if use_webp and item.suffix.lower() == ".png" and cat in _WEBP_ASSET_CATS:
            out_path = (dst_root / rel).with_suffix(".webp")
            out_path.parent.mkdir(parents=True, exist_ok=True)
            is_bg = cat == "tanks" or (cat == "ui" and item.stem == "talent_chart_bg")
            with Image.open(item) as raw_img:
                if not is_bg:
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
                    max_edge = 256 if cat in ("items", "ui") else 512
                    if max(rw, rh) > max_edge:
                        scale = max_edge / float(max(rw, rh))
                        rgba = rgba.resize(
                            (max(1, int(round(rw * scale))), max(1, int(round(rh * scale)))),
                            Image.Resampling.LANCZOS,
                        )
                    rgba.save(out_path, format="WEBP", quality=webp_quality, method=4)
                else:
                    img = raw_img.convert("RGBA" if cat == "ui" else "RGB")
                    tw, th = img.size
                    if tw > 2560:
                        scale = 2560.0 / float(tw)
                        img = img.resize(
                            (2560, max(1, int(round(th * scale)))),
                            Image.Resampling.LANCZOS,
                        )
                    img.save(out_path, format="WEBP", quality=webp_quality, method=4)
            stats["converted"] += 1
            stats["dst_bytes"] += out_path.stat().st_size
        else:
            out_path = dst_root / rel
            out_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, out_path)
            stats["copied"] += 1
            stats["dst_bytes"] += out_path.stat().st_size
    return stats


def _build_pyinstaller_bundle(base_dir: Path, out_dir: Path, version: str, use_webp: bool = True) -> Path | None:
    if importlib.util.find_spec("PyInstaller") is None:
        print(
            "[build_release] PyInstaller 未安裝。若要封裝 .exe，請先執行：\n"
            "  pip install pyinstaller\n"
            "本次將自動中止 --exe 模式（可移除 --exe 產出可攜式 win64 ZIP）。"
        )
        return None
    icon_path = base_dir / "assets" / "app_icon.ico"
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onedir",
        "--noconsole",
        "--name",
        "LuminaWallpaperTank",
        "--distpath",
        str(out_dir / "pyinstaller_dist"),
        "--workpath",
        str(out_dir / "pyinstaller_build"),
        "--specpath",
        str(out_dir / "pyinstaller_build"),
        "--collect-all",
        "webview",
        "--hidden-import",
        "pynput.keyboard._win32",
        "--hidden-import",
        "pynput.mouse._win32",
        "--hidden-import",
        "pystray._win32",
        "--hidden-import",
        "PIL.Image",
        "--hidden-import",
        "PIL.ImageTk",
    ]
    if icon_path.is_file():
        cmd.extend(["--icon", str(icon_path)])
    cmd.append(str(base_dir / "main.py"))
    res = subprocess.run(cmd, cwd=str(base_dir))
    if res.returncode != 0:
        raise RuntimeError(f"PyInstaller failed with exit code {res.returncode}")

    bundle_dir = out_dir / "pyinstaller_dist" / "LuminaWallpaperTank"
    # Embed .NET Framework config beside the EXE so downloaded ZIPs / OneDrive
    # paths can load Python.Runtime.dll without requiring manual Unblock-File.
    exe_config_xml = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<configuration>\n"
        "  <runtime>\n"
        '    <loadFromRemoteSources enabled="true"/>\n'
        "  </runtime>\n"
        "</configuration>\n"
    )
    (bundle_dir / "LuminaWallpaperTank.exe.config").write_text(exe_config_xml, encoding="utf-8")

    # Copy runtime assets & docs directly beside LuminaWallpaperTank.exe so
    # BASE_DIR resolves cleanly and updater_trampoline.bat patches in place.
    for dirname in ("frontend", "data", "assets"):
        src = base_dir / dirname
        dst = bundle_dir / dirname
        if src.is_dir():
            if dirname == "assets":
                st = _copy_optimized_assets(src, dst, use_webp=use_webp)
                if use_webp and st["converted"] > 0:
                    src_mb = st["src_bytes"] / (1024 * 1024)
                    dst_mb = st["dst_bytes"] / (1024 * 1024)
                    print(
                        f"[build_release] Assets optimized to WebP: {st['converted']} converted, "
                        f"{st['copied']} copied ({src_mb:.1f} MB -> {dst_mb:.1f} MB)"
                    )
            else:
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst)
    tools_dst = bundle_dir / "tools"
    tools_dst.mkdir(parents=True, exist_ok=True)
    tramp_src = base_dir / "tools" / "updater_trampoline.bat"
    if tramp_src.is_file():
        shutil.copy2(tramp_src, tools_dst / "updater_trampoline.bat")
    for fname in ("version.txt", "README.md", "FAQ.md", "CHANGELOG.md"):
        src = base_dir / fname
        if src.is_file():
            dst = bundle_dir / fname
            if p_is_md := src.suffix.lower() == ".md":
                dst.write_text(_sanitize_markdown_paths(src.read_text(encoding="utf-8", errors="ignore")), encoding="utf-8")
            else:
                shutil.copy2(src, dst)
    return bundle_dir


def build_release(
    base_dir: Path = BASE_DIR,
    output_dir: Path | None = None,
    repo: str | None = None,
    skip_tests: bool = False,
    build_exe: bool = False,
    use_webp: bool = True,
) -> dict[str, Any]:
    root = Path(base_dir).resolve()
    version = read_local_version(root)
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"Invalid SemVer in version.txt: {version!r} (expected X.Y.Z)")

    if not skip_tests:
        _run_preflight_checks(root)

    out_dir = Path(output_dir).resolve() if output_dir is not None else (root / "dist")
    out_dir.mkdir(parents=True, exist_ok=True)
    resolved_repo = resolve_release_repo(base_dir=root, repo=repo)

    package_type = "portable-win64"
    asset_name = f"LuminaWallpaperTank-v{version}-win64.zip"
    zip_path = out_dir / asset_name
    if zip_path.exists():
        zip_path.unlink()

    if build_exe:
        exe_dir = _build_pyinstaller_bundle(root, out_dir, version, use_webp=use_webp)
        if exe_dir is None:
            return {"ok": False, "reason": "pyinstaller_missing"}
        source_root = exe_dir
        package_type = "pyinstaller-win64"
    else:
        source_root = root

    wrapper = "LuminaWallpaperTank"
    file_count = 0
    active_excluded_dirs = EXCLUDED_DIRS - {"_internal"} if build_exe else EXCLUDED_DIRS
    active_excluded_pats = (
        tuple(pat for pat in EXCLUDED_FILE_PATTERNS if pat != "LuminaWallpaperTank.exe")
        if build_exe
        else EXCLUDED_FILE_PATTERNS
    )

    def _skip_file(name: str) -> bool:
        low = name.lower()
        return any(fnmatch.fnmatch(low, pat.lower()) for pat in active_excluded_pats)

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(source_root.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(source_root)
            if any(part in active_excluded_dirs for part in rel.parts[:-1]):
                continue
            if _skip_file(p.name):
                continue
            arcname = f"{wrapper}/{rel.as_posix()}"
            if p.suffix.lower() == ".md":
                sanitized = _sanitize_markdown_paths(p.read_text(encoding="utf-8", errors="ignore"))
                zf.writestr(arcname, sanitized.encode("utf-8"))
            else:
                zf.write(p, arcname)
            file_count += 1

    violations = _audit_archive(zip_path)
    if violations:
        zip_path.unlink(missing_ok=True)
        raise RuntimeError(f"Release archive failed safety audit: {violations}")

    sha256_hex = _sha256_file(zip_path)
    size_bytes = zip_path.stat().st_size
    download_url = f"https://github.com/{resolved_repo}/releases/download/v{version}/{asset_name}"
    version_meta = {
        "version": version,
        "package_type": package_type,
        "asset_name": asset_name,
        "download_url": download_url,
        "sha256": sha256_hex,
        "size_bytes": size_bytes,
        "changelog": _extract_latest_changelog(root, version),
        "published_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
    }
    meta_path = out_dir / "version.json"
    meta_path.write_text(json.dumps(version_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "ok": True,
        "version": version,
        "package_type": package_type,
        "zip_path": str(zip_path),
        "version_json_path": str(meta_path),
        "file_count": file_count,
        "size_bytes": size_bytes,
        "sha256": sha256_hex,
        "repo": resolved_repo,
        "audit_violations": [],
    }


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    parser = argparse.ArgumentParser(description="Build Lumina Wallpaper Tank release artifacts.")
    parser.add_argument("--skip-tests", action="store_true", help="Skip pytest & diagnostics preflight.")
    parser.add_argument("--exe", action="store_true", help="Build PyInstaller onedir bundle (requires pyinstaller).")
    parser.add_argument("--raw-png", action="store_true", help="Keep original PNGs instead of slimming to WebP in release bundle.")
    parser.add_argument("--repo", default=None, help=f"GitHub owner/repo override (default: {GITHUB_RELEASE_REPO}).")
    parser.add_argument("--out", default=None, help="Output directory (default: dist/).")
    args = parser.parse_args()

    res = build_release(
        base_dir=BASE_DIR,
        output_dir=Path(args.out) if args.out else None,
        repo=args.repo,
        skip_tests=args.skip_tests,
        build_exe=args.exe,
        use_webp=not args.raw_png,
    )
    if not res.get("ok"):
        return 1
    mb = res["size_bytes"] / (1024 * 1024)
    print("=== Lumina Release Build Complete ===")
    print(f"  Version:      v{res['version']} ({res['package_type']})")
    print(f"  Archive:      {res['zip_path']} ({mb:.2f} MB, {res['file_count']} files)")
    print(f"  Manifest:     {res['version_json_path']}")
    print(f"  SHA-256:      {res['sha256']}")
    print(f"  Safety audit: PASS (0 forbidden entries, 0 local path leaks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
