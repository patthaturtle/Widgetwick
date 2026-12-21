#!/usr/bin/env python3
"""Generates a Qt Resource Collection (.qrc) bundling all runtime PNG assets
from app/assets/ plus the 4 OpenGameArt runtime sprites from app/addons/.

Compiled via `rcc --binary --no-compress` into a single `assets.rcc` binary pack
so distributed builds contain zero loose/extractable third-party PNGs."""

import argparse
import os
import sys
import xml.sax.saxutils as saxutils

RUNTIME_ADDONS = [
    "OGA_Emotes/emote_bubbles_16x16.png",
    "OGA_Campfire/campfire_16x16.png",
    "OGA_Winter_Birds/winter_birds.png",
    "OGA_Butterfly/PNG/16x32/butterfly.png",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app-dir", required=True, help="Path to repo app/ directory")
    ap.add_argument("--output", required=True, help="Output .qrc file path")
    args = ap.parse_args()

    app_dir = os.path.abspath(args.app_dir)
    assets_dir = os.path.join(app_dir, "assets")
    addons_dir = os.path.join(app_dir, "addons")
    out_path = os.path.abspath(args.output)
    out_dir = os.path.dirname(out_path)
    os.makedirs(out_dir, exist_ok=True)

    if not os.path.isdir(assets_dir):
        print(f"ERROR: assets directory not found: {assets_dir}", file=sys.stderr)
        sys.exit(1)

    entries = []

    # 1. Collect all runtime PNGs and UI fonts from app/assets/ (skip Godot .import & build metadata)
    for root, dirs, files in os.walk(assets_dir):
        dirs.sort()
        for fn in sorted(files):
            if not fn.lower().endswith((".png", ".ttf", ".otf")):
                continue
            full = os.path.join(root, fn)
            rel_from_assets = os.path.relpath(full, assets_dir).replace("\\", "/")
            alias = f"assets/{rel_from_assets}"
            rel_from_qrc = os.path.relpath(full, out_dir).replace("\\", "/")
            entries.append((alias, rel_from_qrc))

    # 2. Collect ONLY the 4 runtime OpenGameArt PNGs from app/addons/
    for rel in RUNTIME_ADDONS:
        full = os.path.join(addons_dir, *rel.split("/"))
        if not os.path.isfile(full):
            print(f"ERROR: required runtime addon missing: {full}", file=sys.stderr)
            sys.exit(1)
        alias = f"addons/{rel}"
        rel_from_qrc = os.path.relpath(full, out_dir).replace("\\", "/")
        entries.append((alias, rel_from_qrc))

    lines = [
        '<!DOCTYPE RCC>',
        '<RCC version="1.0">',
        '  <qresource prefix="/widgetwick">',
    ]
    for alias, path in entries:
        a_esc = saxutils.quoteattr(alias)
        p_esc = saxutils.escape(path)
        lines.append(f'    <file alias={a_esc}>{p_esc}</file>')
    lines.append('  </qresource>')
    lines.append('</RCC>')
    lines.append('')

    content = "\n".join(lines)
    # Only rewrite if changed so incremental builds stay fast
    if os.path.exists(out_path):
        with open(out_path, "r", encoding="utf-8") as fh:
            if fh.read() == content:
                print(f"QRC unchanged ({len(entries)} assets): {out_path}")
                return

    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print(f"Generated QRC with {len(entries)} runtime assets: {out_path}")


if __name__ == "__main__":
    main()
