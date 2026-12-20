#!/usr/bin/env python3
"""Syncs Klara's in-app world map (app/assets/klara_known_lands_map.png) to the
README preview (docs/media/klara_world_map.png) and tracks which realms are
painted into the artwork.

Usage:
    python3 scripts/sync_world_map.py                  # sync README PNG from app/assets PNG
    python3 scripts/sync_world_map.py --mark-painted <realm_id> [<realm_id> ...]
    python3 scripts/sync_world_map.py --check          # verify pins, painted realms, and sync hash
"""
import argparse
import hashlib
import json
import os
import re
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_MAP = os.path.join(ROOT, "app", "assets", "klara_known_lands_map.png")
DST_MAP = os.path.join(ROOT, "docs", "media", "klara_world_map.png")
MANIFEST = os.path.join(ROOT, "docs", "media", "klara_world_map.json")
CONFIG_JS = os.path.join(ROOT, "desktop_widget", "VillageConfig.js")
MODAL_QML = os.path.join(ROOT, "desktop_widget", "VillageWorldMapModal.qml")

README_SIZE = (768, 432)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_registered_realms():
    with open(CONFIG_JS, "r", encoding="utf-8") as f:
        txt = f.read()
    blocks = re.findall(
        r"\{\s*id:\s*\"([^\"]+)\".*?assetPrefix:\s*\"([^\"]+)\".*?possessTargetId:\s*\"([^\"]+)\"",
        txt,
        re.S,
    )
    return [b[0] for b in blocks]


def parse_map_pins():
    with open(MODAL_QML, "r", encoding="utf-8") as f:
        txt = f.read()
    # Extract the model array inside Repeater
    m = re.search(r"model:\s*\[(.*?)\]", txt, re.S)
    if not m:
        return []
    return re.findall(r"id:\s*\"([^\"]+)\"", m.group(1))


def load_manifest():
    if os.path.isfile(MANIFEST):
        with open(MANIFEST, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"painted_realms": [], "source_sha256": ""}


def save_manifest(data):
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def sync_readme_map(mark_realms=None):
    if not os.path.isfile(SRC_MAP):
        print(f"ERROR: Source map not found: {SRC_MAP}", file=sys.stderr)
        sys.exit(1)

    with Image.open(SRC_MAP) as im:
        rgb = im.convert("RGB")
        if rgb.size != README_SIZE:
            rgb = rgb.resize(README_SIZE, Image.Resampling.LANCZOS)
        os.makedirs(os.path.dirname(DST_MAP), exist_ok=True)
        rgb.save(DST_MAP, format="PNG", optimize=True)

    data = load_manifest()
    painted = list(data.get("painted_realms", []))
    if mark_realms:
        for rid in mark_realms:
            if rid not in painted:
                painted.append(rid)
    data["painted_realms"] = painted
    data["source_sha256"] = sha256_file(SRC_MAP)
    save_manifest(data)

    print(f"Synced {os.path.relpath(DST_MAP, ROOT)} ({README_SIZE[0]}x{README_SIZE[1]}) from app/assets/klara_known_lands_map.png")
    print(f"Manifest updated: {len(painted)} painted realm(s) -> {painted}")


def check_map(require_source=True):
    errors = []
    realms = parse_registered_realms()
    pins = set(parse_map_pins())
    data = load_manifest()
    painted = set(data.get("painted_realms", []))

    for rid in realms:
        if rid not in pins:
            errors.append(f"[MAP_PIN_MISSING] Realm '{rid}' has no pin in desktop_widget/VillageWorldMapModal.qml.")
        if rid not in painted:
            errors.append(
                f"[MAP_ART_OUTDATED] Realm '{rid}' is not marked as painted in docs/media/klara_world_map.json. "
                f"Update app/assets/klara_known_lands_map.png and run: python3 scripts/sync_world_map.py --mark-painted {rid}"
            )

    if require_source and os.path.isfile(SRC_MAP):
        cur_hash = sha256_file(SRC_MAP)
        if cur_hash != data.get("source_sha256", ""):
            errors.append(
                "[MAP_SYNC_OUTDATED] app/assets/klara_known_lands_map.png changed since last sync. "
                "Run: python3 scripts/sync_world_map.py"
            )

    return errors


def main():
    ap = argparse.ArgumentParser(description="Sync and validate Klara's world map.")
    ap.add_argument("--mark-painted", nargs="+", metavar="REALM_ID", help="Mark realm ID(s) as painted into the map artwork.")
    ap.add_argument("--check", action="store_true", help="Validate pins, painted realms, and sync hash without writing files.")
    ap.add_argument("--source-only", action="store_true", help="Skip app/assets hash check when running --check.")
    args = ap.parse_args()

    if args.check:
        errs = check_map(require_source=not args.source_only)
        for e in errs:
            print("FAIL:", e)
        if errs:
            sys.exit(1)
        print("World map check PASSED.")
        return

    sync_readme_map(mark_realms=args.mark_painted)


if __name__ == "__main__":
    main()
