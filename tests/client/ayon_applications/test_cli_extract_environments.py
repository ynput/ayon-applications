"""Tests for the 'extractenvironments' CLI command.

Farm integrations call the command without '--launch-type' for jobs that
launch the DCC, so the default must be the farm render launch type.

Needs 'click' and 'ayon_core' importable, e.g.:
    PYTHONPATH="client;<ayon-core>/client" python -m pytest tests/client
"""
from __future__ import annotations

import json
from unittest import mock

import pytest

click = pytest.importorskip("click")
pytest.importorskip("ayon_core")

from click.testing import CliRunner  # noqa: E402

from ayon_applications import LaunchTypes  # noqa: E402
from ayon_applications.addon import ApplicationsAddon  # noqa: E402

CONTEXT_ARGS = [
    "--project", "test",
    "--folder", "/film/sh020",
    "--task", "animation",
    "--app", "maya/2026",
    "--envgroup", "farm",
]


def _invoke(tmp_path_factory, *extra_args):
    addon = ApplicationsAddon(mock.Mock(), {})
    group = click.Group("addon")
    addon.cli(group)
    output_json_path = tmp_path_factory.mktemp("env") / "env.json"
    with mock.patch.object(
        addon,
        "get_app_environments_for_context",
        return_value={"KEY": "value"},
    ) as get_env:
        result = CliRunner().invoke(
            group,
            [
                "applications",
                "extractenvironments",
                str(output_json_path),
                *CONTEXT_ARGS,
                *extra_args,
            ],
        )
    return result, get_env, output_json_path


@pytest.mark.parametrize(
    "extra_args, expected_launch_type",
    [
        ([], LaunchTypes.farm_render),
        (["--launch-type", "farm-render"], LaunchTypes.farm_render),
        (["--launch-type", "farm-publish"], LaunchTypes.farm_publish),
    ],
)
def test_launch_type(tmp_path_factory, extra_args, expected_launch_type):
    result, get_env, output_json_path = _invoke(
        tmp_path_factory, *extra_args
    )

    assert result.exit_code == 0, result.output
    get_env.assert_called_once_with(
        "test",
        "/film/sh020",
        "animation",
        "maya/2026",
        env_group="farm",
        launch_type=expected_launch_type,
    )
    assert json.loads(output_json_path.read_text()) == {"KEY": "value"}


def test_invalid_launch_type(tmp_path_factory):
    result, get_env, output_json_path = _invoke(
        tmp_path_factory, "--launch-type", "farm_render"
    )

    assert result.exit_code == 2
    assert "Invalid value for '--launch-type'" in result.output
    get_env.assert_not_called()
    assert not output_json_path.exists()
