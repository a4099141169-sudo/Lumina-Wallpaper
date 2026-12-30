"""v5.7 tests: Zero-friction double-click .exe (Zone.Identifier unblock + .NET remote config)."""

from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from pathlib import Path

from main import _ensure_netfx_remote_sources_config, _unblock_runtime_dlls

ROOT = Path(__file__).resolve().parent.parent


def test_unblock_runtime_dlls_removes_zone_identifier_ads(tmp_path: Path) -> None:
    dll_dir = tmp_path / "_internal" / "pythonnet" / "runtime"
    dll_dir.mkdir(parents=True)
    dll_path = dll_dir / "Python.Runtime.dll"
    payload = b"MZ-FAKE-DLL-CONTENT"
    dll_path.write_bytes(payload)

    if os.name != "nt":
        return

    ads_path = f"{dll_path}:Zone.Identifier"
    with open(ads_path, "w", encoding="utf-8") as fh:
        fh.write("[ZoneTransfer]\nZoneId=3\n")
    assert os.path.exists(ads_path)

    removed = _unblock_runtime_dlls(tmp_path)
    assert removed >= 1
    assert not os.path.exists(ads_path)
    assert dll_path.read_bytes() == payload


def test_ensure_netfx_remote_sources_config(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.delenv("PYTHONNET_NETFX_CONFIG_FILE", raising=False)
    cache_dir = tmp_path / "cache"
    cfg_path = _ensure_netfx_remote_sources_config(tmp_path, cache_dir)
    assert cfg_path.is_file()
    assert os.environ.get("PYTHONNET_NETFX_CONFIG_FILE") == str(cfg_path)
    tree = ET.parse(cfg_path)
    node = tree.getroot().find("./runtime/loadFromRemoteSources")
    assert node is not None and node.attrib.get("enabled") == "true"

    # Prefer LuminaWallpaperTank.exe.config beside exe when present
    monkeypatch.delenv("PYTHONNET_NETFX_CONFIG_FILE", raising=False)
    exe_cfg = tmp_path / "LuminaWallpaperTank.exe.config"
    exe_cfg.write_text(cfg_path.read_text(encoding="utf-8"), encoding="utf-8")
    chosen = _ensure_netfx_remote_sources_config(tmp_path, cache_dir)
    assert chosen == exe_cfg
    assert os.environ.get("PYTHONNET_NETFX_CONFIG_FILE") == str(exe_cfg)


def test_build_release_embeds_exe_config() -> None:
    src = (ROOT / "tools" / "build_release.py").read_text(encoding="utf-8")
    assert "LuminaWallpaperTank.exe.config" in src
    assert 'loadFromRemoteSources enabled="true"' in src
