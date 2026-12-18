HOST_TO_EXT_MAPPING = {
    "aftereffects": {".aep"},
    "blender": {".blend"},
    "celaction": {".scn"},
    "cinema4d": {".c4d"},
    "equalizer": {".3de"},
    "flame": {".otoc"},
    "fusion": {".comp"},
    "hiero": {".hrox"},
    "houdini": {".hip", ".hiplc", ".hipnc"},
    "katana": {".katana"},
    "maya": {".ma", ".mb"},
    "max": {".max"},
    "marvelousdesigner": {".zprj"},
    "mochapro": {".mocha"},
    "motionbuilder": {".fbx"},
    "nuke": {".nk"},
    "photoshop": {".psd", ".psb"},
    "premiere": {".prproj"},
    "resolve": {".drp"},
    "silhouette": {".sfx"},
    "substancedesigner": {".sbs", ".sbsar", ".sbsasm"},
    "substancepainter": {".spp", ".toc"},
    "tvpaint": {".tvpp"},
    "zbrush": {".zpr"},
}
EXT_TO_HOST_MAPPING = {}
for host_name, extensions in HOST_TO_EXT_MAPPING.items():
    for extension in extensions:
        EXT_TO_HOST_MAPPING[extension] = host_name

INFO_BY_GROUP_NAME = {
    "adsk_3dsmax": {
        "label": "3ds Max",
        "icon": "3dsmax.png",
    },
    "aftereffects": {
        "label": "After Effects",
        "icon": "aftereffects.png",
    },
    "blender": {
        "label": "Blender",
        "icon": "blender.png",
    },
    "celaction": {
        "label": "Celaction 2D",
        "icon": "celaction.png",
    },
    "cinema4d": {
        "label": "Cinema4D",
        "icon": "cinema4d.png",
    },
    "clo": {
        "label": "CLO",
        "icon": "clo.png",
    },
    "equalizer": {
        "label": "3DEqualizer",
        "icon": "3de4.png",
    },
    "flame": {
        "label": "Flame",
        "icon": "flame.png",
    },
    "flameassist": {
        "label": "Flame Assist",
        "icon": "flameassist.png",
    },
    "flare": {
        "label": "Flare",
        "icon": "flare.png",
    },
    "fusion": {
        "label": "Fusion",
        "icon": "fusion.png",
    },
    "gaffer": {
        "label": "Gaffer",
        "icon": "gaffer.png",
    },
    "harmony": {
        "label": "Harmony",
        "icon": "harmony.png",
    },
    "hiero": {
        "label": "Hiero",
        "icon": "hiero.png",
    },
    "houdini": {
        "label": "Houdini",
        "icon": "houdini.png",
    },
    "katana": {
        "label": "Katana",
        "icon": "katana.png",
    },
    "loki": {
        "label": "Loki",
        "icon": "loki.png",
    },
    "maya": {
        "label": "Maya",
        "icon": "maya.png",
    },
    "marmoset": {
        "label": "Marmoset Toolbag",
        "icon": "marmoset.png",
    },
    "marvelousdesigner": {
        "label": "Marvelous Designer",
        "icon": "marvelousdesigner.png",
    },
    "mochapro": {
        "label": "Mocha Pro",
        "icon": "mochapro.png",
    },
    "motionbuilder": {
        "label": "Motion Builder",
        "icon": "motionbuilder.png",
    },
    "nuke": {
        "label": "Nuke",
        "icon": "nuke.png",
    },
    "nukeassist": {
        "label": "Nuke Assist",
        "icon": "nuke.png",
    },
    "nukestudio": {
        "label": "Nuke Studio",
        "icon": "nukestudio.png",
    },
    "nukex": {
        "label": "Nuke X",
        "icon": "nukex.png",
    },
    "openrv": {
        "label": "OpenRV",
        "icon": "openrv.png",
    },
    "photoshop": {
        "label": "Photoshop",
        "icon": "photoshop.png",
    },
    "premiere": {
        "label": "Premiere",
        "icon": "premiere.png",
    },
    "pureref": {
        "label": "PureRef",
        "icon": "PureRef.png",
    },
    "resolve": {
        "label": "Resolve",
        "icon": "resolve.png",
    },
    "silhouette": {
        "label": "Silhouette",
        "icon": "silhouette.png",
    },
    "substancepainter": {
        "label": "Substance Painter",
        "icon": "substancepainter.png",
    },
    "substancedesigner": {
        "label": "Substance Designer",
        "icon": "substancedesigner.png",
    },
    "speedtree": {
        "label": "Speedtree",
        "icon": "speedtree.png",
    },
    "terminal": {
        "label": "Terminal",
        "icon": "terminal.png",
    },
    "tvpaint": {
        "label": "TVPaint",
        "icon": "tvpaint.png",
    },
    "unreal": {
        "label": "Unreal Editor",
        "icon": "ue4.png",
    },
    "wrap": {
        "label": "Wrap",
        "icon": "wrap.png",
    },
    "zbrush": {
        "label": "Zbrush",
        "icon": "zbrush.png",
    },
}


LABELS_BY_GROUP_NAME = {
    k: v["label"]
    for k, v in INFO_BY_GROUP_NAME.items()
}


ICONS_BY_GROUP_NAME = {
    k: v["icon"]
    for k, v in INFO_BY_GROUP_NAME.items()
}
