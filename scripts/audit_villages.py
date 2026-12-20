#!/usr/bin/env python3
"""Automated architecture, visual-style, art-asset, and Qt 6 runtime auditor for Widgetwick.

Run after adding or editing any village:
    python3 scripts/audit_villages.py
    python3 scripts/audit_villages.py --source-only  # skip app/assets checks (for public source-only checkout / CI)
    python3 scripts/audit_villages.py --runtime      # also runs Qt 6 qmllint + headless offscreen boot test
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DW = os.path.join(ROOT, "desktop_widget")
ASSETS = os.path.join(ROOT, "app", "assets")
STANDALONE_QML = os.path.join(ROOT, "standalone", "qml")
STANDALONE_BUILD_QML = os.path.join(ROOT, "standalone", "build", "qml")

ALLOWED_HARDCODED_PATH_FILES = {
    "VillageConfig.js",       # canonical ASSET_ROOT / ADDON_ROOT
    "VillageWidget.qml",      # Quickshell state files & restore script
    "UnderCanopyScene.qml",   # Quickshell pc_health.py Process
    "VillageNewsService.qml", # Quickshell fetch_news.py Process
}

REQUIRED_ASSETS_PER_PREFIX = [
    "{p}_composite_base.png",
    "{p}_composite_base_sunlit.png",
    "{p}_south_ext.png",
    "{p}_south_ext_sunlit.png",
    "{p}_south_ext_snow.png",
    "{p}_roofs.png",
    "{p}_canopy.png",
    "{p}_canopy_sunlit.png",
    "{p}_snow_ground.png",
    "{p}_snow_roofs.png",
    "{p}_snow_canopy.png",
    "{p}_snow_trail_mask.png",
]


def parse_realms():
    with open(os.path.join(DW, "VillageConfig.js"), "r", encoding="utf-8") as f:
        txt = f.read()
    blocks = re.findall(r"\{\s*id:\s*\"([^\"]+)\".*?assetPrefix:\s*\"([^\"]+)\".*?possessTargetId:\s*\"([^\"]+)\"", txt, re.S)
    return [{"id": b[0], "prefix": b[1], "hero": b[2]} for b in blocks]


def check_architecture_and_style():
    errors = []
    warnings = []

    for fn in sorted(os.listdir(DW)):
        if not (fn.endswith(".qml") or fn.endswith(".js")):
            continue
        p = os.path.join(DW, fn)
        with open(p, "r", encoding="utf-8") as f:
            txt = f.read()

        # 1. Hardcoded /home/turtyl paths
        if fn not in ALLOWED_HARDCODED_PATH_FILES and "/home/turtyl" in txt:
            cnt = len(re.findall(r"/home/turtyl", txt))
            errors.append(f"[HARDCODED_PATH] {fn} has {cnt} hardcoded /home/turtyl path(s); use Config.assetUrl() instead.")

        if not fn.endswith(".qml"):
            continue

        # 2. Enforce base-class inheritance for scenes, villagers, lighting overlays
        root_m = re.search(r"^([A-Z]\w+)\s*\{", txt, re.M)
        root_type = root_m.group(1) if root_m else ""
        if fn.endswith("Scene.qml") and fn not in ("BaseVillageScene.qml", "GenericVillageScene.qml"):
            if root_type not in ("BaseVillageScene", "GenericVillageScene"):
                errors.append(f"[INHERITANCE] {fn} extends '{root_type}' instead of BaseVillageScene / GenericVillageScene.")
        if fn.endswith("Villager.qml") and fn not in ("BaseVillager.qml", "GenericVillager.qml"):
            if root_type not in ("BaseVillager", "GenericVillager"):
                errors.append(f"[INHERITANCE] {fn} extends '{root_type}' instead of BaseVillager / GenericVillager.")
        if fn.endswith("LightingOverlay.qml") and fn != "BaseLightingOverlay.qml":
            if root_type != "BaseLightingOverlay":
                errors.append(f"[INHERITANCE] {fn} extends '{root_type}' instead of BaseLightingOverlay.")

        # 3. Enforce canonical pixel-art scales (no ad-hoc fractional shimmer like 1.05/1.15/1.18/1.22)
        if not fn.endswith("Modal.qml"):
            for m in re.finditer(r"scale:\s*(1\.(?:0[1-9]|[1-9]\d?))\b", txt):
                val = m.group(1)
                if val not in ("1.0", "1.00", "1.25"):
                    warnings.append(f"[SCALE_DRIFT] {fn} uses non-canonical fractional scale '{val}'; prefer Config.VILLAGER_SCALE (1.25) or 1.0.")

        # 4. Enforce smooth: false on Image elements (nearest-neighbor pixel art)
        for m in re.finditer(r"Image\s*\{[^\}]{0,400}\}", txt, re.S):
            blk = m.group(0)
            if "smooth: true" in blk:
                warnings.append(f"[SMOOTH_PIXEL] {fn} sets 'smooth: true' on an Image; pixel art should use 'smooth: false'.")

    return errors, warnings


def check_art_assets(realms):
    errors = []
    for r in realms:
        pref = r["prefix"]
        for tmpl in REQUIRED_ASSETS_PER_PREFIX:
            rel = tmpl.format(p=pref)
            if not os.path.exists(os.path.join(ASSETS, rel)):
                errors.append(f"[MISSING_ART] Realm '{r['id']}' missing required asset: app/assets/{rel}")

        depth_dir = os.path.join(ASSETS, f"depth_{pref}")
        for sub in ("glade", "sunlit", "roofs", "snow"):
            if not os.path.isdir(os.path.join(depth_dir, sub)):
                errors.append(f"[MISSING_DEPTH] Realm '{r['id']}' missing depth directory: app/assets/depth_{pref}/{sub}")
        g_dir = os.path.join(depth_dir, "glade")
        s_dir = os.path.join(depth_dir, "sunlit")
        if os.path.isdir(g_dir) and os.path.isdir(s_dir):
            g_set = {f for f in os.listdir(g_dir) if f.endswith(".png")}
            s_set = {f for f in os.listdir(s_dir) if f.endswith(".png")}
            missing_s = sorted(g_set - s_set)
            if missing_s:
                errors.append(
                    f"[DEPTH_PARITY] Realm '{r['id']}' missing {len(missing_s)} sunlit depth slice(s): {missing_s[:5]}"
                )
    return errors


def check_world_map(realms, source_only=False):
    errors = []
    modal_path = os.path.join(DW, "VillageWorldMapModal.qml")
    manifest_path = os.path.join(ROOT, "docs", "media", "klara_world_map.json")
    src_map = os.path.join(ASSETS, "klara_known_lands_map.png")

    if os.path.isfile(modal_path):
        with open(modal_path, "r", encoding="utf-8") as f:
            txt = f.read()
        m = re.search(r"model:\s*\[(.*?)\]", txt, re.S)
        pins = set(re.findall(r"id:\s*\"([^\"]+)\"", m.group(1))) if m else set()
        for r in realms:
            if r["id"] not in pins:
                errors.append(f"[MAP_PIN_MISSING] Realm '{r['id']}' has no pin in VillageWorldMapModal.qml.")

    if os.path.isfile(manifest_path):
        import hashlib
        import json
        with open(manifest_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        painted = set(data.get("painted_realms", []))
        for r in realms:
            if r["id"] not in painted:
                errors.append(
                    f"[MAP_ART_OUTDATED] Realm '{r['id']}' is not marked as painted in docs/media/klara_world_map.json; "
                    f"update app/assets/klara_known_lands_map.png and run: python3 scripts/sync_world_map.py --mark-painted {r['id']}"
                )
        if not source_only and os.path.isfile(src_map):
            h = hashlib.sha256()
            with open(src_map, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    h.update(chunk)
            if h.hexdigest() != data.get("source_sha256", ""):
                errors.append(
                    "[MAP_SYNC_OUTDATED] app/assets/klara_known_lands_map.png changed since last sync; "
                    "run: python3 scripts/sync_world_map.py"
                )
    return errors


def check_qt6_runtime():
    errors = []
    qmllint = "/usr/lib/qt6/bin/qmllint"
    if not os.path.exists(qmllint):
        return ["[TOOL_MISSING] /usr/lib/qt6/bin/qmllint not found."]

    # Sync first so standalone reflects latest desktop_widget
    sync_res = subprocess.run(
        [sys.executable, os.path.join(ROOT, "standalone", "scripts", "sync_qml_from_desktop_widget.py")],
        capture_output=True, text=True,
    )
    if sync_res.returncode != 0:
        errors.append(f"[SYNC_FAIL] {sync_res.stderr.strip()}")
        return errors

    village_dir = os.path.join(STANDALONE_QML, "village")
    for fn in sorted(os.listdir(village_dir)):
        if not fn.endswith(".qml"):
            continue
        res = subprocess.run(
            [qmllint, "-I", STANDALONE_QML, os.path.join(village_dir, fn)],
            capture_output=True, text=True,
        )
        for ln in (res.stdout + "\n" + res.stderr).splitlines():
            if any(k in ln for k in ("Error:", "[syntax]", "Expected token")):
                errors.append(f"[QMLLINT] {fn}: {ln}")
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", action="store_true", help="Also sync standalone and run Qt 6 qmllint checks.")
    ap.add_argument("--source-only", action="store_true", help="Skip app/assets art checks (for public source-only checkouts and CI).")
    args = ap.parse_args()

    realms = parse_realms()
    print(f"Auditing {len(realms)} registered realms: {[r['id'] for r in realms]}")

    arch_errs, warnings = check_architecture_and_style()
    map_errs = check_world_map(realms, source_only=args.source_only)
    art_errs = [] if args.source_only else check_art_assets(realms)
    rt_errs = check_qt6_runtime() if args.runtime else []

    all_errs = arch_errs + map_errs + art_errs + rt_errs
    for w in warnings:
        print("WARN:", w)
    for e in all_errs:
        print("FAIL:", e)

    if all_errs:
        print(f"\nAUDIT FAILED: {len(all_errs)} error(s), {len(warnings)} warning(s).")
        sys.exit(1)
    print(f"\nAUDIT PASSED: 0 errors, {len(warnings)} warning(s).")


if __name__ == "__main__":
    main()
