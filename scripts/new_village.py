#!/usr/bin/env python3
"""Scaffold a new Widgetwick village using the 'Shared Chassis + Signature Biome Plugin' pattern.

Usage:
    python3 scripts/new_village.py frostspire "Frostspire"

Creates:
  1. desktop_widget/<Pascal>Data.js    (villagers, lights, deliveries, lamplight route, landmarks)
  2. desktop_widget/<Pascal>Feature.qml (dedicated sandbox for THIS village's signature unique mechanic!)
  3. desktop_widget/<Pascal>Scene.qml   (thin 15-line GenericVillageScene wiring the Data + Feature plugin)
  4. art/build_<id>_world.py            (skeleton using pixel_style.py + village_art_kit.py)
And prints the exact 2 lines to register the realm in VillageConfig.js & qmldir.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DW = os.path.join(ROOT, "desktop_widget")
ART = os.path.join(ROOT, "art")


def main():
    if len(sys.argv) < 3:
        print("Usage: python3 scripts/new_village.py <realm_id> \"<Display Name>\"")
        sys.exit(1)

    realm_id = re.sub(r"[^a-z0-9_]", "", sys.argv[1].lower())
    label = sys.argv[2].strip()
    pascal = "".join(w.capitalize() for w in re.split(r"[^a-zA-Z0-9]+", realm_id) if w)

    data_path = os.path.join(DW, f"{pascal}Data.js")
    feature_path = os.path.join(DW, f"{pascal}Feature.qml")
    scene_path = os.path.join(DW, f"{pascal}Scene.qml")
    art_path = os.path.join(ART, f"build_{realm_id}_world.py")

    for p in (data_path, feature_path, scene_path, art_path):
        if os.path.exists(p):
            print(f"Refusing to overwrite existing file: {p}")
            sys.exit(1)

    with open(data_path, "w", encoding="utf-8") as f:
        f.write(f"""// {pascal}Data.js — Biome data for {label}
.pragma library
.import "VillageConfig.js" as Config

var VILLAGERS = [
    {{
        id: "{realm_id}_guide",
        name: "Guide",
        role: "Realm Keeper",
        sprite: Config.assetUrl("villager_vagrant.png"),
        home: {{ x: 768, y: 432 }},
        bed: {{ x: 768, y: 416 }},
        hall: {{ x: 768, y: 448, dir: 0 }},
        workSpots: [{{ x: 768, y: 448, dir: 0 }}, {{ x: 720, y: 448, dir: 2 }}],
        thoughts: ["Welcome to {label}!"]
    }}
];

var LIGHT_SOURCES = [
    {{ id: "{realm_id}_plaza", x: 768, y: 432, r: 34, type: "hearth", tint: "forge" }},
    {{ id: "{realm_id}_l1",    x: 680, y: 420, r: 20, type: "lamp",   tint: "gold"  }},
    {{ id: "{realm_id}_l2",    x: 856, y: 420, r: 20, type: "lamp",   tint: "gold"  }}
];

var SHADOW_CASTERS = [];
var FIREFLY_SPOTS = [{{ x: 700, y: 480 }}, {{ x: 840, y: 480 }}];
var FESTIVAL_STRINGS = [{{ x0: 680, y0: 420, x1: 856, y1: 420, sag: 8, count: 4 }}];
var LAMPLIGHTER_ID = "{realm_id}_guide";
var LAMPLIGHT_ROUTE = [{{ x: 680, y: 420, dir: 2 }}, {{ x: 856, y: 420, dir: 1 }}];
var DELIVERY_ERRANDS = [];
var HOME_LIGHT_MAP = ({{}});
var LANDMARKS = [
    {{ x: 736, y: 400, w: 64, h: 64, isBell: true, title: "{label} Hearth", role: "Landmark", text: "The heart of {label}." }}
];
var BELL_CONFIG = ({{
    title: "{label} Bell",
    role: "Realm Signal",
    x: 768, y: 420,
    lines: ["🔔 The {label} chime rings out across the valley!"]
}});
var LATRINES = [];
var VISITOR_ENTRY = ({{ x: 768, y: 840 }});
var VISITOR_SPOTS = [{{ x: 768, y: 452, dir: 3 }}];

function getPath(a, b) {{
    return [{{ x: b.x, y: b.y }}];
}}

function getDialogue(idA, idB, ctx) {{
    return [
        {{ speakerId: idA, text: "Fine weather here in {label}!" }},
        {{ speakerId: idB, text: "Indeed—nothing quite like this corner of the Known Lands." }}
    ];
}}
""")

    with open(feature_path, "w", encoding="utf-8") as f:
        f.write(f"""import QtQuick
import "VillageConfig.js" as Config

// Signature bespoke feature plugin for {label}.
// Put ONLY what makes {label} uniquely unforgettable here:
// custom animated landmarks, bespoke creatures, weather/shader effects, or desktop integrations!
Item {{
    id: featureRoot
    property var scene: null
    anchors.fill: parent
    z: 20

    // Example: add custom Canvas effects, unique animated props, shaders, or custom timers here.
    // To spawn dynamic Y-sorted entities behind trees/houses, parent them to `scene.worldLayer`.
}}
""")

    with open(scene_path, "w", encoding="utf-8") as f:
        f.write(f"""import QtQuick
import "{pascal}Data.js" as RealmData
import "{pascal}DepthData.js" as DepthData

// {label} — Shared BaseVillageScene chassis + bespoke {pascal}Feature plugin.
GenericVillageScene {{
    id: root
    biomeId: "{realm_id}"
    dataModule: RealmData
    depthData: DepthData
    biomePlugin: Component {{ {pascal}Feature {{ scene: root }} }}
    // Add Y-sorted bespoke entities (creatures, vehicles, props) directly to `biomeWorldEntities: [ ... ]`
}}
""")

    with open(art_path, "w", encoding="utf-8") as f:
        f.write(f"""\"\"\"Pixel-art world generator for {label} ({realm_id}).
Uses shared pixel_style.py + village_art_kit.py for cohesive visual craft while
giving {label} its own unique palette, architecture, flora, and landmarks.
\"\"\"
import os
import numpy as np
from PIL import Image
import pixel_style as ps
from depth_layers import DepthBank
from village_art_kit import WORLD_W, WORLD_H, SOUTH_EXT_H, export_standard_snow_layers

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "app", "assets")
QML_OUT = os.path.join(ROOT, "desktop_widget")


def build_world(theme_name="glade", suffix=""):
    ground = Image.new("RGBA", (WORLD_W, WORLD_H), (48, 72, 54, 255))
    roofs = Image.new("RGBA", (WORLD_W, WORLD_H), (0, 0, 0, 0))
    canopy = Image.new("RGBA", (WORLD_W, WORLD_H), (0, 0, 0, 0))
    south = Image.new("RGBA", (WORLD_W, SOUTH_EXT_H), (42, 64, 48, 255))
    depth = DepthBank(WORLD_W, WORLD_H)

    # TODO: Paint {label}'s bespoke terrain, architecture, flora & signature landmarks here!

    ground.save(os.path.join(OUT, f"{realm_id}_composite_base{{suffix}}.png"))
    canopy.save(os.path.join(OUT, f"{realm_id}_canopy{{suffix}}.png"))
    south.save(os.path.join(OUT, f"{realm_id}_south_ext{{suffix}}.png"))
    if suffix == "":
        roofs.save(os.path.join(OUT, f"{realm_id}_roofs.png"))
        south.save(os.path.join(OUT, f"{realm_id}_south_ext_snow.png"))
        depth.export("{realm_id}", OUT, QML_OUT, "{pascal}DepthData.js", variant="glade", emit_snow=True)
        snow_mask = np.ones((WORLD_H, WORLD_W), dtype=bool)
        export_standard_snow_layers("{realm_id}", OUT, ground, roofs, canopy, snow_mask)
    else:
        depth.export("{realm_id}", OUT, QML_OUT, "{pascal}DepthData.js", variant="sunlit", emit_snow=False)


if __name__ == "__main__":
    build_world("glade", "")
    build_world("sunlit", "_sunlit")
""")

    print(f"Scaffolded new village '{label}' ({realm_id}):")
    print(f"  - {data_path}")
    print(f"  - {feature_path}  <-- put your village's signature unique mechanic here!")
    print(f"  - {scene_path}")
    print(f"  - {art_path}")
    print("\nNext steps:")
    print(f"  1. Register '{realm_id}' in desktop_widget/VillageConfig.js (REALMS & LIGHTING_PROFILES)")
    print(f"  2. Add '{pascal}Scene 1.0 {pascal}Scene.qml' & '{pascal}Feature 1.0 {pascal}Feature.qml' to desktop_widget/qmldir")
    print(f"  3. Add a map pin for '{realm_id}' in desktop_widget/VillageWorldMapModal.qml")
    print(f"  4. Paint '{label}' onto app/assets/klara_known_lands_map.png, then run:")
    print(f"       python3 scripts/sync_world_map.py --mark-painted {realm_id}")
    print(f"  5. Run: python3 scripts/audit_villages.py --runtime")


if __name__ == "__main__":
    main()
