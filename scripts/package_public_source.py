#!/usr/bin/env python3
"""Exports a clean, license-compliant source-only copy of Widgetwick into
dist/public-source/ ready to push to a public GitHub repository.

Excludes:
  - Raw commercial asset packs (app/addons/SuperRetroWorld_Farming, art/craftpix)
  - Loose derived PNGs (app/assets) — distributed only inside compiled assets.rcc on Releases
  - Copyrighted reference screenshots (reference/)
  - Legacy root prototype scripts, Godot leftovers, build dirs, and local state files
"""

import os
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "dist", "public-source")

TOP_FILES = [
    "README.md",
    "ARCHITECTURE.md",
    "AGENTS.md",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    ".gitignore",
]

DIRS_TO_COPY = [
    ".github",
    "docs",
    "licenses",
    "scripts",
    "desktop_widget",
    "standalone",
]

SKIP_DIR_NAMES = {"build", "build-win", "dist", "__pycache__", ".git"}
SKIP_FILE_NAMES = {".last_realm", ".last_palette", ".village_state.json", ".DS_Store", "Thumbs.db", "release.yml", "build-macos.yml"}
SKIP_EXTS = {".pyc", ".pyo", ".rcc", ".zip", ".log", ".import", ".psd", ".aseprite", ".xcf"}


def copy_filtered(src_dir, dst_dir):
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIR_NAMES]
        rel = os.path.relpath(root, src_dir)
        target_dir = dst_dir if rel == "." else os.path.join(dst_dir, rel)
        os.makedirs(target_dir, exist_ok=True)
        for fn in sorted(files):
            if fn in SKIP_FILE_NAMES:
                continue
            if os.path.splitext(fn)[1].lower() in SKIP_EXTS:
                continue
            shutil.copy2(os.path.join(root, fn), os.path.join(target_dir, fn))


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)

    for fn in TOP_FILES:
        src = os.path.join(ROOT, fn)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(OUT, fn))

    for d in DIRS_TO_COPY:
        src = os.path.join(ROOT, d)
        if os.path.isdir(src):
            copy_filtered(src, os.path.join(OUT, d))

    # Copy only Python art generator scripts from art/ (never art/craftpix/)
    art_out = os.path.join(OUT, "art")
    os.makedirs(art_out, exist_ok=True)
    for fn in sorted(os.listdir(os.path.join(ROOT, "art"))):
        if fn.endswith(".py"):
            shutil.copy2(os.path.join(ROOT, "art", fn), os.path.join(art_out, fn))

    # Swap in the public edition icon (Twilight Cottage) while keeping the dev
    # edition icon (Village Lantern) active in the private dev repository.
    pub_icons_src = os.path.join(ROOT, "standalone", "resources", "public")
    if os.path.isdir(pub_icons_src):
        pub_png = os.path.join(pub_icons_src, "widgetwick_icon.png")
        pub_ico = os.path.join(pub_icons_src, "widgetwick.ico")
        if os.path.isfile(pub_png):
            shutil.copy2(pub_png, os.path.join(OUT, "standalone", "resources", "widgetwick_icon.png"))
            shutil.copy2(pub_png, os.path.join(OUT, "docs", "media", "widgetwick_icon.png"))
        if os.path.isfile(pub_ico):
            shutil.copy2(pub_ico, os.path.join(OUT, "standalone", "resources", "widgetwick.ico"))
        pub_icons_out = os.path.join(OUT, "standalone", "resources", "public")
        if os.path.isdir(pub_icons_out):
            shutil.rmtree(pub_icons_out)

    # Safety check: verify zero SuperRetroWorld or CraftPix files made it in
    leaks = []
    for root, dirs, files in os.walk(OUT):
        for name in dirs + files:
            low = name.lower()
            if "superretroworld" in low or low == "craftpix":
                leaks.append(os.path.join(root, name))
    if leaks:
        print("ERROR: third-party asset leak detected:", leaks, file=sys.stderr)
        sys.exit(1)

    total_files = sum(len(fs) for _, _, fs in os.walk(OUT))
    print(f"Exported clean public source tree ({total_files} files) -> {OUT}")


if __name__ == "__main__":
    main()
