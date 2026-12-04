"""Tests for application and tool environment preparation.

Skipped when 'ayon_core' is not importable. Run with:
    PYTHONPATH=<ayon-core>/client python -m pytest tests/client
"""
from __future__ import annotations

import importlib
import logging
from pathlib import Path
from types import SimpleNamespace

import pytest

CLIENT_DIR = Path(__file__).resolve().parents[3] / "client"
ROOT_ENVS = {
    "AYON_PROJECT_ROOT_WORK": "P:/projects/work",
    "AYON_PROJECT_ROOT_PUBLISH": "P:/projects/publish",
}


class FakeAnatomy:
    def __init__(self, error: Exception | None = None) -> None:
        self._error = error

    def root_environments(self) -> dict[str, str]:
        if self._error is not None:
            raise self._error
        return dict(ROOT_ENVS)


@pytest.fixture
def utils_module(monkeypatch):
    pytest.importorskip("ayon_core")
    monkeypatch.syspath_prepend(str(CLIENT_DIR))
    return importlib.import_module("ayon_applications.utils")


@pytest.fixture
def make_data(utils_module, monkeypatch):
    """Launch data of an app using one tool, with given anatomy."""
    tool = SimpleNamespace(
        name="prefs",
        full_name="studio/prefs",
        group=SimpleNamespace(name="studio", environment={}),
        environment={
            "MAYA_APP_DIR": "{AYON_PROJECT_ROOT_WORK}/config/maya",
        },
        is_valid_for_app=lambda app: True,
    )
    app = SimpleNamespace(
        full_name="maya/2026",
        host_name=None,
        group=SimpleNamespace(environment={}),
        environment={
            "OCIO": "{AYON_PROJECT_ROOT_PUBLISH}/ocio/config.ocio",
        },
        manager=SimpleNamespace(tools={tool.full_name: tool}),
    )
    monkeypatch.setattr(
        utils_module,
        "get_tools_for_context",
        lambda *args, **kwargs: [tool.full_name],
    )

    def _make(anatomy: FakeAnatomy) -> dict:
        return {
            "app": app,
            "anatomy": anatomy,
            "env": {"PATH": "C:/bin"},
            "log": logging.getLogger(__name__),
            "addons_manager": SimpleNamespace(get_enabled_addons=lambda: []),
        }
    return _make


def test_app_and_tool_environments_resolve_project_roots(
    utils_module, make_data
):
    data = make_data(FakeAnatomy())

    utils_module.prepare_app_environments(data)

    env = data["env"]
    assert env["MAYA_APP_DIR"] == "P:/projects/work/config/maya"
    assert env["OCIO"] == "P:/projects/publish/ocio/config.ocio"
    for key, value in ROOT_ENVS.items():
        assert env[key] == value
    assert env["PATH"] == "C:/bin"
    assert env["AYON_APP_TOOLS"] == "studio/prefs"


def test_unresolvable_root_keeps_placeholders(utils_module, make_data):
    from ayon_core.pipeline.anatomy import RootMissingEnv

    message = "Root \"work\" requires environment variable/s PROJECTS"
    data = make_data(FakeAnatomy(RootMissingEnv(message)))

    utils_module.prepare_app_environments(data)

    env = data["env"]
    assert env["MAYA_APP_DIR"] == "{AYON_PROJECT_ROOT_WORK}/config/maya"
    assert "AYON_PROJECT_ROOT_WORK" not in env
    assert env["AYON_APP_TOOLS"] == "studio/prefs"
