"""Tests for the CLI commands of the applications addon.

Needs 'ayon_core' importable, e.g. with 'PYTHONPATH' set to the 'client'
folders of this repository and of ayon-core.

Run with: python -m pytest tests/client/ayon_applications
"""
from __future__ import annotations

from unittest import mock

import pytest

pytest.importorskip("ayon_core")

from ayon_applications.addon import ApplicationsAddon  # noqa: E402


@pytest.mark.parametrize("value, expected", [("1", True), ("0", False)])
def test_cli_launch_use_last_workfile(value: str, expected: bool) -> None:
    addon = mock.Mock(spec=ApplicationsAddon)

    ApplicationsAddon._cli_launch_context_names(
        addon,
        "test",
        "/film/sh020",
        "comp",
        "maya/2026",
        use_last_workfile=value,
    )

    addon.launch_application.assert_called_once_with(
        "maya/2026",
        "test",
        "/film/sh020",
        "comp",
        workfile_path=None,
        use_last_workfile=expected,
    )
