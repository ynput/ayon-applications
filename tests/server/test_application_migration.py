"""Application settings migration regressions for the AYON backend."""

import unittest
from copy import deepcopy
from importlib.util import find_spec

if find_spec("ayon_server") is None:
    raise unittest.SkipTest("These tests require the AYON backend")

from server.addon import ApplicationsAddon

from ayon_server.settings.overrides import apply_overrides


class ApplicationMigrationTests(unittest.IsolatedAsyncioTestCase):
    async def test_migrates_legacy_pureref_and_keeps_other_applications(self):
        addon = ApplicationsAddon.__new__(ApplicationsAddon)
        legacy_variant = {
            "name": "2-0-0",
            "executables": {"windows": ["D:/Apps/PureRef/PureRef.exe"]},
        }
        overrides = {
            "applications": {
                "additional_apps": [
                    {
                        "name": "pureref",
                        "host_name": "pureref",
                        "variants": [legacy_variant],
                    },
                    {"name": "custom_app"},
                ],
            },
        }
        original = deepcopy(overrides)

        migrated = await addon.convert_settings_overrides("1.3.2", overrides)
        defaults = await addon.get_default_settings()
        settings = apply_overrides(defaults, migrated)

        self.assertEqual(overrides, original)
        self.assertEqual(
            [app.name for app in settings.applications.additional_apps],
            ["custom_app"],
        )
        self.assertEqual(settings.applications.pureref.host_name, "pureref")
        variant, = settings.applications.pureref.variants
        self.assertEqual(variant.name, "2-0-0")
        self.assertEqual(
            variant.executables.windows, ["D:/Apps/PureRef/PureRef.exe"]
        )

    async def test_multiple_collisions_keep_builtin_settings(self):
        addon = ApplicationsAddon.__new__(ApplicationsAddon)
        overrides = {
            "applications": {
                "katana": {
                    "enabled": False,
                    "variants": [{"name": "shared", "label": "Built-in"}],
                },
                "additional_apps": [
                    {
                        "name": "katana",
                        "enabled": True,
                        "variants": [
                            {"name": "shared", "label": "Legacy"},
                            {"name": "legacy-only"},
                        ],
                    },
                    {
                        "name": "pureref",
                        "variants": [{"name": "legacy-pureref"}],
                    },
                ],
            },
        }

        migrated = await addon.convert_settings_overrides("1.3.2", overrides)
        defaults = await addon.get_default_settings()
        settings = apply_overrides(defaults, migrated)

        self.assertEqual(settings.applications.additional_apps, [])
        pureref = settings.applications.pureref
        self.assertEqual(
            [variant.name for variant in pureref.variants], ["legacy-pureref"]
        )
        self.assertFalse(settings.applications.katana.enabled)
        variants = settings.applications.katana.variants
        self.assertEqual(
            {variant.name: variant.label for variant in variants},
            {"shared": "Built-in", "legacy-only": ""},
        )
