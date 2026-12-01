import os
import json
from pathlib import Path

from pydantic import validator

from ayon_server.addons import BaseServerAddon
from ayon_server.settings import (
    BaseSettingsModel,
    SettingsField,
    ensure_unique_names,
    task_types_enum,
)
from ayon_server.exceptions import BadRequestException

CURRENT_DIR = Path(os.path.abspath(__file__)).parent
CUSTOM_ICONS_DIR = CURRENT_DIR.parent.parent / "custom_icons"

DEFAULT_APP_GROUPS = {
    "maya",
    "adsk_3dsmax",
    "flame",
    "flameassist",
    "flare",
    "gaffer",
    "katana",
    "nuke",
    "nukeassist",
    "nukex",
    "nukestudio",
    "hiero",
    "mari",
    "fusion",
    "resolve",
    "houdini",
    "blender",
    "harmony",
    "tvpaint",
    "photoshop",
    "aftereffects",
    "premiere",
    "celaction",
    "substancepainter",
    "substancedesigner",
    "speedtree",
    "unreal",
    "wrap",
    "openrv",
    "zbrush",
    "equalizer",
    "motionbuilder",
    "cinema4d",
    "silhouette",
    "terminal",
    "premiere",
    "mochapro",
    "marmoset",
    "loki",
    "marvelousdesigner",
    "clo",
    "pureref",
}


async def applications_enum(
    project_name: str | None = None,
    addon: BaseServerAddon = None,
    settings_variant: str = None,
):
    if project_name is None:
        settings = await addon.get_studio_settings(variant=settings_variant)
    else:
        settings = await addon.get_project_settings(
            project_name=project_name, variant=settings_variant
        )

    apps_settings = settings.applications
    apps_fields = apps_settings.__fields__
    apps_groups = set(apps_fields.keys())
    apps_groups.discard("additional_apps")
    all_variants_by_group_label = {}
    for group_name in apps_groups:
        app_group = getattr(apps_settings, group_name)
        # Skip disabled group
        if not app_group.enabled:
            continue

        # Skip group without variants
        app_variants = list(app_group.variants)
        if not app_variants:
            continue

        app_field = apps_fields[group_name]
        group_label = app_field.field_info.title

        app_variants = list(app_group.variants)
        app_variants.sort(key=lambda x: x.label or x.name, reverse=True)
        enum_variants = all_variants_by_group_label.setdefault(
            group_label, []
        )
        enum_variants.extend([
            {
                "label": f"{group_label} {variant.label or variant.name}",
                "value": f"{group_name}/{variant.name}",
            }
            for variant in app_variants
        ])

    for additional_app in apps_settings.additional_apps:
        group_name = additional_app.name
        if not additional_app.enabled or not group_name:
            continue

        app_variants = list(additional_app.variants)
        if not app_variants:
            continue

        group_label = additional_app.label
        if not group_label:
            group_label = group_name

        app_variants.sort(key=lambda x: x.label or x.name, reverse=True)
        enum_variants = all_variants_by_group_label.setdefault(
            group_label, []
        )
        enum_variants.extend([
            {
                "label": f"{group_label} {variant.label or variant.name}",
                "value": f"{group_name}/{variant.name}",
            }
            for variant in app_variants
        ])

    all_variants = []
    for key, value in sorted(all_variants_by_group_label.items()):
        all_variants.extend(value)
    return all_variants


async def tools_enum(
    project_name: str | None = None,
    addon: BaseServerAddon = None,
    settings_variant: str = None,
):
    if project_name is None:
        settings = await addon.get_studio_settings(variant=settings_variant)
    else:
        settings = await addon.get_project_settings(
            project_name=project_name, variant=settings_variant
        )

    enum_variants = []
    for tool_group in settings.tool_groups:
        group_name = tool_group.name
        group_label = tool_group.label or group_name
        enum_variants.extend([
            {
                "label": f"{group_label} {variant.label or variant.name}",
                "value": f"{group_name}/{variant.name}",
            }
            for variant in tool_group.variants
        ])
    return enum_variants


def validate_json_dict(value):
    if not value.strip():
        return "{}"
    try:
        converted_value = json.loads(value)
        success = isinstance(converted_value, dict)
    except json.JSONDecodeError as exc:
        print(exc)
        success = False

    if not success:
        raise BadRequestException(
            "Environment's can't be parsed as json object"
        )
    return value


class MultiplatformStrList(BaseSettingsModel):
    windows: list[str] = SettingsField(default_factory=list, title="Windows")
    linux: list[str] = SettingsField(default_factory=list, title="Linux")
    darwin: list[str] = SettingsField(default_factory=list, title="MacOS")


class AppVariant(BaseSettingsModel):
    name: str = SettingsField("", title="Name")
    label: str = SettingsField(
        "",
        section="UI Options",
        title="Label",
        placeholder="'Name' value is used",
        description="Use variant name if empty",
    )
    group_label: str = SettingsField(
        "",
        title="Group label",
        placeholder="Override group label for this variant",
        description="Override group label used for UI purposes.",
    )
    show_grouped: bool = SettingsField(
        default=True,
        title="Group in UI",
        description="Variant will be grouped by group label in UI.",
    )

    executables: MultiplatformStrList = SettingsField(
        default_factory=MultiplatformStrList,
        section="Launch Options",
        title="Executables",
    )
    arguments: MultiplatformStrList = SettingsField(
        default_factory=MultiplatformStrList, title="Arguments"
    )
    environment: str = SettingsField(
        default="{}",
        title="Environment",
        widget="textarea",
        syntax="json",
    )
    redirect_output: bool = SettingsField(
        default=True, title="Redirect output to Process Monitor",
        description=(
            "Redirects stdout and stderr to AYON Process Monitor."
            " If disabled, output will be lost unless application"
            " supports its own logging."
        )
    )

    @validator("name")
    def validate_name(cls, value):
        if not value:
            raise BadRequestException("Application variant is empty")

        if "/" in value:
            raise BadRequestException(
                f"Application variant '{value}' can't contain '/'"
            )
        return value

    @validator("environment")
    def validate_json(cls, value):
        return validate_json_dict(value)


class AppGroup(BaseSettingsModel):
    enabled: bool = SettingsField(True)
    host_name: str = SettingsField("", title="Host name")
    environment: str = SettingsField(
        default="{}",
        title="Environment",
        widget="textarea",
        syntax="json",
    )

    variants: list[AppVariant] = SettingsField(
        default_factory=list,
        title="Variants",
        description="Different variants of the applications",
        section="Variants",
    )

    @validator("variants")
    def validate_unique_name(cls, value):
        ensure_unique_names(value)
        return value

    @validator("environment")
    def validate_json(cls, value):
        return validate_json_dict(value)


def custom_icons_enum():
    icons = []
    if CUSTOM_ICONS_DIR.exists():
        icons = [
            {"value": child.name, "label": child.name}
            for child in CUSTOM_ICONS_DIR.iterdir()
            if child.is_file()
        ]
    # Make sure there is no icon item
    icons.insert(0, {
        "value": "",
        "label": "< No icon >"
    })
    return icons


class AdditionalAppGroup(BaseSettingsModel):
    enabled: bool = SettingsField(True)
    name: str = SettingsField("", title="Name")
    label: str = SettingsField("", title="Label")
    host_name: str = SettingsField("", title="Host name")
    icon: str = SettingsField(
        "", title="Icon", enum_resolver=custom_icons_enum
    )
    environment: str = SettingsField(
        default="{}",
        title="Environment",
        widget="textarea",
        syntax="json",
    )

    variants: list[AppVariant] = SettingsField(
        default_factory=list,
        title="Variants",
        description="Different variants of the applications",
        section="Variants",
    )

    @validator("name")
    def validate_name(cls, value):
        if not value:
            raise BadRequestException("Application group name is empty")

        if "/" in value:
            raise BadRequestException(
                f"Application group ({value}) can't contain '/'"
            )
        return value

    @validator("variants")
    def validate_unique_name(cls, value):
        ensure_unique_names(value)
        return value

    @validator("environment")
    def validate_json(cls, value):
        return validate_json_dict(value)


class ToolVariantModel(BaseSettingsModel):
    name: str = SettingsField("", title="Name")
    label: str = SettingsField("", title="Label")
    host_names: list[str] = SettingsField(default_factory=list, title="Hosts")
    # TODO use applications enum if possible
    app_variants: list[str] = SettingsField(
        default_factory=list,
        title="Applications",
        enum_resolver=applications_enum,
    )
    environment: str = SettingsField(
        default="{}",
        title="Environments",
        widget="textarea",
        syntax="json",
    )

    @validator("name")
    def validate_name(cls, value):
        if not value:
            raise BadRequestException("Tool variant is empty")

        if "/" in value:
            raise BadRequestException(
                f"Tool variant ({value}) can't contain '/'"
            )
        return value

    @validator("environment")
    def validate_json(cls, value):
        return validate_json_dict(value)


class ToolGroupModel(BaseSettingsModel):
    name: str = SettingsField("", title="Name")
    label: str = SettingsField("", title="Label")
    environment: str = SettingsField(
        default="{}",
        title="Environments",
        widget="textarea",
        syntax="json",
    )
    variants: list[ToolVariantModel] = SettingsField(default_factory=list)

    @validator("name")
    def validate_name(cls, value):
        if not value:
            raise BadRequestException("Tool group name is empty")

        if "/" in value:
            raise BadRequestException(
                f"Tool group ({value}) can't contain '/'"
            )
        return value

    @validator("environment")
    def validate_json(cls, value):
        return validate_json_dict(value)

    @validator("variants")
    def validate_unique_name(cls, value):
        ensure_unique_names(value)
        return value


class ApplicationsSettings(BaseSettingsModel):
    """Applications settings"""

    maya: AppGroup = SettingsField(
        default_factory=AppGroup, title="Maya")
    adsk_3dsmax: AppGroup = SettingsField(
        default_factory=AppGroup, title="3ds Max")
    flame: AppGroup = SettingsField(
        default_factory=AppGroup, title="Flame")
    flameassist: AppGroup = SettingsField(
        default_factory=AppGroup, title="Flame Assist")
    flare: AppGroup = SettingsField(
        default_factory=AppGroup, title="Flare")
    gaffer: AppGroup = SettingsField(
        default_factory=AppGroup, title="Gaffer")
    katana: AppGroup = SettingsField(
        default_factory=AppGroup, title="Katana")
    nuke: AppGroup = SettingsField(
        default_factory=AppGroup, title="Nuke")
    nukeassist: AppGroup = SettingsField(
        default_factory=AppGroup, title="Nuke Assist")
    nukex: AppGroup = SettingsField(
        default_factory=AppGroup, title="Nuke X")
    nukestudio: AppGroup = SettingsField(
        default_factory=AppGroup, title="Nuke Studio")
    hiero: AppGroup = SettingsField(
        default_factory=AppGroup, title="Hiero")
    mari: AppGroup = SettingsField(
        default_factory=AppGroup, title="Mari")
    fusion: AppGroup = SettingsField(
        default_factory=AppGroup, title="Fusion")
    resolve: AppGroup = SettingsField(
        default_factory=AppGroup, title="Resolve")
    houdini: AppGroup = SettingsField(
        default_factory=AppGroup, title="Houdini")
    blender: AppGroup = SettingsField(
        default_factory=AppGroup, title="Blender")
    harmony: AppGroup = SettingsField(
        default_factory=AppGroup, title="Harmony")
    tvpaint: AppGroup = SettingsField(
        default_factory=AppGroup, title="TVPaint")
    photoshop: AppGroup = SettingsField(
        default_factory=AppGroup, title="Photoshop")
    aftereffects: AppGroup = SettingsField(
        default_factory=AppGroup, title="After Effects")
    premiere: AppGroup = SettingsField(
        default_factory=AppGroup, title="Premiere")
    celaction: AppGroup = SettingsField(
        default_factory=AppGroup, title="Celaction 2D")
    substancepainter: AppGroup = SettingsField(
        default_factory=AppGroup, title="Substance Painter")
    substancedesigner: AppGroup = SettingsField(
        default_factory=AppGroup, title="Substance Designer")
    speedtree: AppGroup = SettingsField(
        default_factory=AppGroup, title="Speedtree")
    unreal: AppGroup = SettingsField(
        default_factory=AppGroup, title="Unreal Editor")
    wrap: AppGroup = SettingsField(
        default_factory=AppGroup, title="Wrap")
    openrv: AppGroup = SettingsField(
        default_factory=AppGroup, title="OpenRV")
    marvelousdesigner: AppGroup = SettingsField(
        default_factory=AppGroup, title="Marvelous Designer")
    clo: AppGroup = SettingsField(
        default_factory=AppGroup, title="CLO")
    zbrush: AppGroup = SettingsField(
        default_factory=AppGroup, title="Zbrush")
    equalizer: AppGroup = SettingsField(
        default_factory=AppGroup, title="3DEqualizer")
    motionbuilder: AppGroup = SettingsField(
        default_factory=AppGroup, title="Motion Builder")
    cinema4d: AppGroup = SettingsField(
        default_factory=AppGroup, title="Cinema4D")
    mochapro: AppGroup = SettingsField(
        default_factory=AppGroup, title="Mocha Pro")
    silhouette: AppGroup = SettingsField(
        default_factory=AppGroup, title="BorisFX Silhouette")
    pureref: AppGroup = SettingsField(
        default_factory=AppGroup, title="PureRef")
    marmoset: AppGroup = SettingsField(
        default_factory=AppGroup, title="Marmoset Toolbag")
    loki: AppGroup = SettingsField(
        default_factory=AppGroup, title="ShapeFX Loki")
    terminal: AppGroup = SettingsField(
        default_factory=AppGroup,
        title="Terminal",
        description="Terminal application")
    additional_apps: list[AdditionalAppGroup] = SettingsField(
        default_factory=list, title="Additional Applications")

    @validator("additional_apps")
    def validate_unique_name(cls, value):
        ensure_unique_names(value)
        for item in value:
            if item.name in DEFAULT_APP_GROUPS:
                raise BadRequestException(f"Duplicate name '{item.name}'")
        return value


def _get_allow_type():
    return [
        {"label": "All applications", "value": "all_applications"},
        {"label": "Selected", "value": "applications"},
    ]


class ProjectApplicationsProfile(BaseSettingsModel):
    _layout = "expanded"
    task_types: list[str] = SettingsField(
        default_factory=list,
        title="Task Types",
        description="Filter by task types",
        enum_resolver=task_types_enum,
    )
    allow_type: str = SettingsField(
        "applications",
        title="Allow",
        enum_resolver=_get_allow_type,
        conditional_enum=True,
    )
    applications: list[str] = SettingsField(
        default_factory=list,
        title="Applications",
        description="Applications available for filtered context",
        widget="sortable_multiselect",
        enum_resolver=applications_enum,
    )


class ProjectToolsProfile(BaseSettingsModel):
    _layout = "expanded"
    folder_paths: list[str] = SettingsField(
        default_factory=list,
        title="Folder paths",
        description="Filter by folder paths. Regex is supported.",
    )
    task_types: list[str] = SettingsField(
        default_factory=list,
        title="Task Types",
        description="Filter by task types",
        enum_resolver=task_types_enum,
    )
    task_names: list[str] = SettingsField(
        default_factory=list,
        title="Task Names",
        description="Filter by task names.",
    )
    tools: list[str] = SettingsField(
        default_factory=list,
        title="Tools",
        description="Tools used for filtered context",
        enum_resolver=tools_enum,
    )


class ProjectApplicationsModel(BaseSettingsModel):
    profiles: list[ProjectApplicationsProfile] = SettingsField(
        default_factory=list,
        title="Profiles",
    )


class ProjectToolsModel(BaseSettingsModel):
    profiles: list[ProjectToolsProfile] = SettingsField(
        default_factory=list,
        title="Profiles",
    )


class ApplicationsAddonSettings(BaseSettingsModel):
    only_available: bool = SettingsField(
        True,
        title="Show only available applications",
        description=(
            "Enable to show only applications for which the executable"
            " paths are found on the running machine. Works only for"
            " the Launcher tool, other tools and integrations are not"
            " affected."
        )
    )
    applications: ApplicationsSettings = SettingsField(
        default_factory=ApplicationsSettings,
        title="Applications Definitions",
        description=(
            "Configure application executable paths, environments "
            "and launch arguments."
        ),
        scope=["studio"],
        section="Definitions"
    )
    tool_groups: list[ToolGroupModel] = SettingsField(
        default_factory=list,
        title="Tools Definitions",
        description=(
            "Configure tools and plugins that are added into the environment "
            "of launched applications"
        ),
        scope=["studio"]
    )
    project_applications: ProjectApplicationsModel = SettingsField(
        title="Applications Filters",
        description=(
            "Enabling this feature will disable using 'applications'"
            " attribute on project. Attribute based applications will"
            " be deprecated in future versions of applications addon."
        ),
        default_factory=ProjectApplicationsModel,
        section="Filters"
    )
    project_tools: ProjectToolsModel = SettingsField(
        title="Tool Filters",
        description=(
            "Enabling this feature will disable using 'tools'"
            " attribute on folders and tasks. Attribute based tools will"
            " be deprecated in future versions of applications addon."
        ),
        default_factory=ProjectToolsModel,
    )

    @validator("tool_groups")
    def validate_unique_name(cls, value):
        ensure_unique_names(value)
        return value


def _get_applications_defaults():
    apps_file = CURRENT_DIR / "applications.json"
    applications_defaults = json.loads(apps_file.read_text(encoding="utf-8"))
    return applications_defaults


def _get_tools_defaults():
    tools_file = CURRENT_DIR / "tools.json"
    tools_defaults = json.loads(tools_file.read_text(encoding="utf-8"))
    return tools_defaults


DEFAULT_VALUES = {
    "only_available": True,
    "project_applications": {
        "profiles": [
            {
                "task_types": [],
                "allow_type": "all_applications",
                "applications": [],
            },
        ],
    }
}
DEFAULT_VALUES.update(_get_applications_defaults())
DEFAULT_VALUES.update(_get_tools_defaults())
