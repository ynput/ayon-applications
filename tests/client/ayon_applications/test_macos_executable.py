"""Tests for resolving macOS app bundle executables from settings.

'defs.py' is loaded directly from its file with a stub 'ayon_core' so
AYON does not have to be installed.

Run with: python -m pytest tests/client/ayon_applications
"""
from __future__ import annotations

import importlib.util
import json
import os
import plistlib
import sys
import types
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFS_PY = REPO_ROOT / "client" / "ayon_applications" / "defs.py"
APPLICATIONS_JSON = REPO_ROOT / "server" / "applications.json"


def get_terminal_darwin_executables() -> list[str]:
    with open(APPLICATIONS_JSON, "r", encoding="utf-8") as stream:
        data = json.load(stream)
    return [
        executable
        for variant in data["applications"]["terminal"]["variants"]
        for executable in variant["executables"]["darwin"]
    ]


@pytest.fixture
def defs_module(monkeypatch):
    """Load 'defs.py' with a stub 'ayon_core.lib' on fake macOS."""
    ayon_core = types.ModuleType("ayon_core")
    ayon_core_lib = types.ModuleType("ayon_core.lib")
    ayon_core_lib.find_executable = lambda executable: None
    ayon_core.lib = ayon_core_lib
    monkeypatch.setitem(sys.modules, "ayon_core", ayon_core)
    monkeypatch.setitem(sys.modules, "ayon_core.lib", ayon_core_lib)

    name = "_ayon_applications_defs_under_test"
    spec = importlib.util.spec_from_file_location(name, DEFS_PY)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, module)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module.platform, "system", lambda: "Darwin")
    return module


def make_bundle(bundle_path: str, executable_name: str) -> str:
    contents_dir = os.path.join(bundle_path, "Contents")
    macos_dir = os.path.join(contents_dir, "MacOS")
    os.makedirs(macos_dir, exist_ok=True)
    with open(os.path.join(contents_dir, "Info.plist"), "wb") as stream:
        plistlib.dump(
            {"CFBundleExecutable": executable_name},
            stream,
            fmt=plistlib.FMT_BINARY,
        )
    executable_path = os.path.join(macos_dir, executable_name)
    Path(executable_path).touch()
    return executable_path


def test_terminal_darwin_defaults_are_bundle_paths():
    executables = get_terminal_darwin_executables()
    assert executables
    for executable in executables:
        assert executable.startswith("/")
        assert executable.endswith(".app")


@pytest.mark.parametrize("executable", get_terminal_darwin_executables())
def test_terminal_darwin_default_resolves(defs_module, tmp_path, executable):
    bundle_path = str(tmp_path) + executable
    expected = make_bundle(bundle_path, "Terminal")

    app_executable = defs_module.ApplicationExecutable(bundle_path)

    assert app_executable.executable_path == expected
    assert app_executable.exists()
