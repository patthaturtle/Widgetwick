"""Builds all 38 Kragdûr (Dwarven Mining Village) character spritesheets,
32x32 craft-action spritesheets, livestock (Feldûnost Mountain Goat & Pack-Mule),
and animated mining vehicles (Iron Minecart & Widgetwick Lake Ore Barge) in authentic
Super Retro World pixel art.

Outputs (app/assets):
  - 32 Dwarven walk sheets (48x80 = 3x4 of 16x20): krag_<id>.png
    Hand-pixelled short, broad-shouldered, non-pill-shaped silhouettes with
    flared helmets/hair, stepped shoulders, forked/tapered beards, ornate twin
    braids, cinched belts, and clearly separated cuffed boots.
  - 6 Goblin Miner & Assistant walk sheets (48x80): krag_<id>.png
    Built via build_goblin_characters.make_goblin_sheet for 100% Under-Canopy parity.
  - 38 Work-action sheets (96x128 = 3x4 of 32x32): krag_<id>_action.png
  - Livestock: krag_goat.png (48x80), krag_mule.png (72x96)
  - Vehicles: krag_minecart.png (48x16), krag_ore_barge.png (64x36)
"""
import os
import sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from art.character_style import hue_ramp3, selective_outline
from art.build_goblin_characters import make_goblin_sheet

OUT_DIR = os.path.join(ROOT, "app", "assets")
OUT = (28, 18, 22, 255)


def ramp3(rgb):
    return hue_ramp3(rgb)


def rect(px, x0, y0, x1, y1, col, flip=False, w=16, h=20):
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            tx = (w - 1 - xx) if flip else xx
            if 1 <= tx <= w - 2 and 1 <= yy <= h - 2:
                px[tx, yy] = col


def pt(px, x, y, col, flip=False, w=16, h=20):
    tx = (w - 1 - x) if flip else x
    if 1 <= tx <= w - 2 and 1 <= y <= h - 2:
        px[tx, y] = col


# ---------------------------------------------------------------------------
# 1. Hand-Pixelled Non-Pill-Shaped Dwarven Walk Sheet Builder (48x80)
# ---------------------------------------------------------------------------
def make_dwarf_walk_sheet(
    kind="male",           # "male" | "female" | "child_m" | "child_f"
    hair_rgb=(126, 68, 36),
    tunic_rgb=(64, 88, 124),
    trim_rgb=(232, 186, 66),
    skin_rgb=(234, 184, 146),
    eye_rgb=(48, 72, 98),
    headgear="none",       # "miner_helm" | "horned_helm" | "fur_cap" | "goggles" | "braid_band" | "brass_cap" | "crystal_clips" | "none"
    apron_rgb=None,
    cloak_rgb=None,
    beard_style="spade",   # "spade" | "forked" | "braid" | "wide"
):
    """Sculpts a crisp 48x80 (3x4 of 16x20) non-pill-shaped Dwarf spritesheet with:
    - Clear head -> neck -> broad shoulder -> cinched waist -> separated boots silhouette
    - Flared headgear, swinging elbows, tapered/forked beards, outward-curving braids
    - Dynamic side profile with helmet brim, jutting beard/braid, and striding boots.
    """
    out = Image.new("RGBA", (48, 80), (0, 0, 0, 0))

    S_D, S_M, S_L = ramp3(skin_rgb)
    NOSE = (min(255, S_M[0] + 10), max(0, S_M[1] - 20), max(0, S_M[2] - 18), 255)
    BLUSH = (min(255, S_M[0] + 14), max(0, S_M[1] - 28), max(0, S_M[2] - 22), 255)
    H_D, H_M, H_L = ramp3(hair_rgb)
    T_D, T_M, T_L = ramp3(tunic_rgb)
    TR_D, TR_M, TR_L = ramp3(trim_rgb)
    AP_D, AP_M, AP_L = ramp3(apron_rgb) if apron_rgb else (None, None, None)
    CL_D, CL_M, CL_L = ramp3(cloak_rgb) if cloak_rgb else (None, None, None)

    PANT_D = (58, 44, 44, 255)
    PANT_M = (86, 68, 60, 255)
    BOOT_D = (52, 34, 28, 255)
    BOOT_M = (88, 58, 42, 255)
    BOOT_L = (122, 84, 62, 255)
    BELT = (58, 38, 28, 255)
    HELM_D = (78, 88, 106, 255)
    HELM_M = (128, 140, 158, 255)
    HELM_L = (194, 206, 224, 255)
    HORN = (232, 222, 198, 255)
    FUR_M = (198, 186, 168, 255)
    FUR_L = (234, 226, 212, 255)
    LAMP = (255, 240, 126, 255)
    GEM = (92, 224, 242, 255)
    PUPIL = (26, 20, 24, 255)
    IRIS = (*eye_rgb, 255)
    GLINT = (254, 254, 250, 255)

    is_child = kind in ("child_m", "child_f")
    is_male = kind == "male"
    is_female = kind == "female"

    for row in range(4):
        flip = (row == 2)
        for col in range(3):
            cell = Image.new("RGBA", (16, 20), (0, 0, 0, 0))
            px = cell.load()
            bob = 1 if col in (0, 2) else 0
            # Short stocky dwarven stature: adults y0=4, children y0=6
            y0 = (6 if is_child else 4) + bob

            # --- 1. CLEARLY SEPARATED HEAVY BOOTS (Breaks pill bottom!) ---
            if row in (0, 3):
                ly = 17 if col == 0 else 18
                ry = 17 if col == 2 else 18
                if is_child:
                    # Separated little boots with 2px center gap (x=4..5 & x=10..11)
                    rect(px, 4, ly - 1, 6, ly, BOOT_D)
                    pt(px, 5, ly - 1, BOOT_M)
                    rect(px, 9, ry - 1, 11, ry, BOOT_D)
                    pt(px, 10, ry - 1, BOOT_M)
                else:
                    # Wide planted stance with clean 2px gap between boots (x=3..6 & x=9..12)
                    rect(px, 4, ly - 1, 6, ly, BOOT_D)
                    rect(px, 5, ly - 1, 5, ly - 1, BOOT_L)
                    pt(px, 3, ly, BOOT_D)
                    rect(px, 9, ry - 1, 11, ry, BOOT_D)
                    rect(px, 10, ry - 1, 10, ry - 1, BOOT_L)
                    pt(px, 12, ry, BOOT_D)
            else:
                # Clear striding boot separation on side view
                if col == 0:
                    rect(px, 3, 17, 6, 18, BOOT_M, flip)
                    pt(px, 4, 17, BOOT_L, flip)
                    rect(px, 9, 17, 12, 18, BOOT_D, flip)
                elif col == 2:
                    rect(px, 4, 17, 6, 18, BOOT_D, flip)
                    rect(px, 9, 17, 12, 18, BOOT_M, flip)
                    pt(px, 10, 17, BOOT_L, flip)
                else:
                    rect(px, 5, 17, 7, 18, BOOT_M, flip)
                    rect(px, 8, 17, 10, 18, BOOT_D, flip)

            # --- 2. HOURGLASS TORSO: shoulders+arms -> narrow waist -> hem -> split legs ---
            ty = y0 + (6 if is_child else 7)
            if row in (0, 3):
                if cloak_rgb and row == 3:
                    rect(px, 3, ty + 1, 12, 15, CL_M)
                    rect(px, 3, ty + 1, 5, 14, CL_L)
                    rect(px, 10, ty + 2, 12, 15, CL_D)
                if is_child:
                    rect(px, 4, ty, 11, ty + 3, T_M)
                    rect(px, 4, ty, 6, ty + 2, T_L)
                    rect(px, 10, ty, 11, ty + 3, T_D)
                    rect(px, 5, 15, 10, 15, BELT)
                    rect(px, 7, 15, 8, 15, TR_L)
                    rect(px, 4, 16, 11, 16, T_D)
                    ay_l = ty + (0 if col == 2 else 1)
                    ay_r = ty + (0 if col == 0 else 1)
                    rect(px, 2, ay_l, 3, ay_l + 1, T_L)
                    pt(px, 2, ay_l + 2, S_M)
                    rect(px, 12, ay_r, 13, ay_r + 1, T_D)
                    pt(px, 13, ay_r + 2, S_D)
                else:
                    # Body (8 wide) with a darker rim on each side so the arms read as separate limbs
                    rect(px, 4, ty, 11, 13, T_M)
                    rect(px, 4, ty, 6, 12, T_L)
                    rect(px, 9, ty + 1, 11, 13, T_D)
                    # Shoulder caps (trim pads) just wider than the body, then arms hanging beside it
                    rect(px, 2, ty, 3, ty + 1, T_L)
                    rect(px, 12, ty, 13, ty + 1, T_D)
                    pt(px, 2, ty, TR_L); pt(px, 13, ty, TR_M)
                    ay_l = 1 if col == 0 else (-1 if col == 2 else 0)
                    ay_r = -ay_l
                    rect(px, 2, ty + 2, 2, ty + 4 + ay_l, T_M)
                    rect(px, 3, ty + 2, 3, ty + 4 + ay_l, T_D)       # sleeve seam shadow
                    rect(px, 2, ty + 5 + ay_l, 3, ty + 5 + ay_l, S_M)  # fist
                    rect(px, 12, ty + 2, 12, ty + 4 + ay_r, T_D)
                    rect(px, 13, ty + 2, 13, ty + 4 + ay_r, T_M)
                    rect(px, 12, ty + 5 + ay_r, 13, ty + 5 + ay_r, S_D)
                    # Belt with buckle, then hem
                    rect(px, 4, 14, 11, 14, BELT)
                    rect(px, 7, 14, 8, 14, TR_L)
                    if is_female:
                        rect(px, 3, 15, 12, 15, T_D)
                        rect(px, 4, 15, 11, 15, T_M)
                        rect(px, 3, 15, 12, 15, TR_M)
                        rect(px, 5, 15, 10, 15, T_L)
                    else:
                        rect(px, 4, 15, 11, 15, T_D)
                        rect(px, 5, 15, 10, 15, T_M)
                    if apron_rgb and row == 0:
                        rect(px, 5, ty + 1, 10, 15, AP_M)
                        rect(px, 5, ty + 1, 6, 14, AP_L)
                        rect(px, 9, ty + 2, 10, 15, AP_D)
                    # Visible trouser legs with a clear gap between them
                    rect(px, 4, 16, 6, 16, PANT_M); pt(px, 4, 16, PANT_D)
                    rect(px, 9, 16, 11, 16, PANT_M); pt(px, 11, 16, PANT_D)
            else:
                x_l = 5
                x_r = 10
                if is_child:
                    x_l, x_r = 5, 10
                rect(px, x_l, ty, x_r, 13, T_M, flip)
                rect(px, x_l, ty, x_l + 1, 12, T_L, flip)
                rect(px, x_r - 1, ty + 1, x_r, 13, T_D, flip)
                rect(px, x_l, 13, x_r, 13, BELT, flip)
                pt(px, x_l + 1, 13, TR_L, flip)
                rect(px, x_l - 1, 14, x_r + 1, 14, T_D, flip)
                rect(px, x_l, 14, x_r, 14, T_M, flip)
                rect(px, x_l - 1, 15, x_r + 1, 15, T_D, flip)
                rect(px, x_l, 15, x_r, 15, T_M, flip)
                if cloak_rgb:
                    rect(px, x_r, ty + 1, x_r + 2, 15, CL_M, flip)
                    pt(px, x_r + 1, ty + 1, CL_L, flip)
                elif is_male:
                    rect(px, x_r, ty + 1, x_r + 1, ty + 4, BOOT_M, flip)
                    pt(px, x_r + 1, ty + 1, TR_M, flip)
                if apron_rgb:
                    rect(px, x_l, ty + 1, x_l + 3, 15, AP_M, flip)
                ax = 7 + (-2 if col == 0 else (1 if col == 2 else 0))
                rect(px, ax, ty + 1, ax + 1, ty + 3, T_L, flip)
                pt(px, ax, ty + 1, TR_M, flip)
                rect(px, ax, ty + 4, ax + 1, ty + 4, S_M, flip)
                # trouser row above the striding boots
                if col == 0:
                    rect(px, 4, 16, 5, 16, PANT_M, flip); rect(px, 10, 16, 11, 16, PANT_D, flip)
                elif col == 2:
                    rect(px, 5, 16, 6, 16, PANT_D, flip); rect(px, 10, 16, 11, 16, PANT_M, flip)
                else:
                    rect(px, 6, 16, 7, 16, PANT_M, flip); rect(px, 8, 16, 9, 16, PANT_D, flip)

            # --- 3. HEAD & FACE (Slightly narrower jaw so shoulders pop wider!) ---
            hy = y0
            if row == 0:
                rect(px, 4, hy + 2, 11, hy + 6, S_M)
                rect(px, 5, hy + 2, 6, hy + 5, S_L)
                rect(px, 10, hy + 3, 11, hy + 6, S_D)
                # Subtle ears peeking out (breaks straight pill sides!)
                pt(px, 3, hy + 4, S_D)
                pt(px, 12, hy + 4, S_D)
                ey = hy + 4 if not is_child else hy + 4
                pt(px, 5, ey, GLINT)
                pt(px, 6, ey, PUPIL)
                pt(px, 5, ey + 1, IRIS)
                pt(px, 6, ey + 1, PUPIL)
                pt(px, 9, ey, PUPIL)
                pt(px, 10, ey, GLINT)
                pt(px, 9, ey + 1, PUPIL)
                pt(px, 10, ey + 1, IRIS)
                if is_male:
                    rect(px, 7, ey + 1, 8, ey + 1, NOSE)
                    rect(px, 4, ey - 1, 6, ey - 1, H_D)
                    rect(px, 9, ey - 1, 11, ey - 1, H_D)
                else:
                    pt(px, 4, ey + 1, BLUSH)
                    pt(px, 11, ey + 1, BLUSH)
            elif row in (1, 2):
                rect(px, 4, hy + 2, 10, hy + 6, S_M, flip)
                rect(px, 4, hy + 2, 6, hy + 5, S_L, flip)
                rect(px, 9, hy + 2, 10, hy + 6, S_D, flip)
                ey = hy + 4
                pt(px, 5, ey, GLINT, flip)
                pt(px, 6, ey, PUPIL, flip)
                pt(px, 5, ey + 1, IRIS, flip)
                pt(px, 6, ey + 1, PUPIL, flip)
                if is_male:
                    pt(px, 3, ey + 1, NOSE, flip)
                    rect(px, 4, ey - 1, 6, ey - 1, H_D, flip)
                else:
                    pt(px, 4, ey + 1, BLUSH, flip)
            else:
                rect(px, 4, hy + 2, 11, hy + 6, H_M)
                rect(px, 5, hy + 2, 7, hy + 4, H_L)
                rect(px, 9, hy + 3, 11, hy + 6, H_D)

            # --- 4. SCULPTED HAIR, DYNAMIC BEARDS & FLARED BRAIDS ---
            if is_male:
                # Spiky/rugged short hair crown (never smooth pill top!)
                if row == 0:
                    rect(px, 5, hy, 10, hy, H_L)
                    pt(px, 6, hy - 1, H_L)
                    pt(px, 9, hy - 1, H_M)
                    rect(px, 4, hy + 1, 11, hy + 2, H_M)
                    rect(px, 4, hy + 2, 4, hy + 3, H_D)
                    rect(px, 11, hy + 2, 11, hy + 3, H_D)
                elif row in (1, 2):
                    rect(px, 5, hy, 10, hy, H_L, flip)
                    pt(px, 6, hy - 1, H_L, flip)
                    rect(px, 4, hy + 1, 11, hy + 2, H_M, flip)
                    rect(px, 8, hy + 2, 11, hy + 5, H_M, flip)
                    rect(px, 10, hy + 3, 12, hy + 5, H_D, flip)  # rugged nape tuft
                else:
                    rect(px, 5, hy, 10, hy, H_L)
                    pt(px, 6, hy - 1, H_L)
                    pt(px, 9, hy - 1, H_M)
                    rect(px, 4, hy + 1, 11, hy + 6, H_M)
                    rect(px, 4, hy + 5, 11, hy + 6, H_D)

                # Beard sits on the chin and tapers: never wider than the face, ends above the belt,
                # so shoulders, arms and tunic stay visible on both sides (breaks the pill block).
                by = hy + 6
                if row == 0:
                    rect(px, 4, by, 11, by, H_L)                    # moustache line across the lip
                    if beard_style == "forked":
                        rect(px, 5, by + 1, 10, by + 1, H_M)
                        rect(px, 5, by + 2, 6, by + 3, H_M)
                        rect(px, 9, by + 2, 10, by + 3, H_M)
                        pt(px, 5, by + 3, H_D); pt(px, 10, by + 3, H_D)
                        rect(px, 5, by + 2, 6, by + 2, TR_L); rect(px, 9, by + 2, 10, by + 2, TR_L)
                    elif beard_style == "braid":
                        rect(px, 6, by + 1, 9, by + 1, H_M)
                        rect(px, 7, by + 2, 8, by + 3, H_D)
                        pt(px, 7, by + 2, TR_L); pt(px, 8, by + 3, TR_M)
                    elif beard_style == "wide":
                        rect(px, 4, by + 1, 11, by + 2, H_M)
                        rect(px, 5, by + 3, 10, by + 3, H_D)
                        pt(px, 7, by + 2, TR_L); pt(px, 8, by + 2, TR_L)
                    else:  # "spade"
                        rect(px, 5, by + 1, 10, by + 1, H_M)
                        rect(px, 6, by + 2, 9, by + 2, H_M)
                        rect(px, 7, by + 3, 8, by + 3, H_D)
                        pt(px, 7, by + 1, TR_L)
                elif row in (1, 2):
                    rect(px, 2, by, 6, by, H_L, flip)
                    rect(px, 3, by + 1, 7, by + 1, H_M, flip)
                    rect(px, 4, by + 2, 7, by + 2, H_M, flip)
                    rect(px, 5, by + 3, 6, by + 3, H_D, flip)
                    pt(px, 4, by + 2, TR_L, flip)

            elif is_female:
                if row == 0:
                    rect(px, 5, hy, 10, hy, H_L)
                    rect(px, 4, hy + 1, 11, hy + 2, H_M)
                    pt(px, 4, hy + 3, H_M)
                    pt(px, 11, hy + 3, H_M)
                    # Outward-flaring twin braids sweeping over shoulders (breaks pill!)
                    for side_x, out_x in ((3, 2), (12, 13)):
                        rect(px, side_x, hy + 2, side_x, hy + 6, H_M)
                        pt(px, side_x, hy + 3, H_L)
                        pt(px, side_x, hy + 5, TR_L)
                        rect(px, out_x, hy + 6, out_x, hy + 9, H_M)
                        pt(px, out_x, hy + 8, TR_L)
                        pt(px, out_x, hy + 9, H_D)
                elif row in (1, 2):
                    rect(px, 5, hy, 10, hy, H_L, flip)
                    rect(px, 4, hy + 1, 11, hy + 2, H_M, flip)
                    rect(px, 8, hy + 2, 11, hy + 6, H_M, flip)
                    # Flowing rear braid arcing outward behind back!
                    rect(px, 10, hy + 5, 12, hy + 8, H_M, flip)
                    rect(px, 11, hy + 8, 12, hy + 10, H_D, flip)
                    pt(px, 11, hy + 7, TR_L, flip)
                    pt(px, 12, hy + 9, TR_M, flip)
                else:
                    rect(px, 5, hy, 10, hy, H_L)
                    rect(px, 4, hy + 1, 11, hy + 6, H_M)
                    for bx, ox in ((4, 3), (11, 12)):
                        rect(px, bx, hy + 5, bx, hy + 8, H_M)
                        rect(px, ox, hy + 8, ox, hy + 11, H_D)
                        pt(px, bx, hy + 7, TR_L)
                        pt(px, ox, hy + 10, TR_M)

            elif kind == "child_m":
                if row == 0:
                    rect(px, 5, hy, 10, hy, H_L)
                    rect(px, 4, hy + 1, 11, hy + 2, H_M)
                    pt(px, 3, hy + 2, H_M)  # messy tuft
                    pt(px, 12, hy + 2, H_D)
                elif row in (1, 2):
                    rect(px, 5, hy, 10, hy, H_L, flip)
                    rect(px, 4, hy + 1, 11, hy + 2, H_M, flip)
                    rect(px, 8, hy + 2, 11, hy + 5, H_M, flip)
                    pt(px, 12, hy + 3, H_D, flip)
                else:
                    rect(px, 5, hy, 10, hy, H_L)
                    rect(px, 4, hy + 1, 11, hy + 5, H_M)

            elif kind == "child_f":
                if row == 0:
                    rect(px, 5, hy, 10, hy, H_L)
                    rect(px, 4, hy + 1, 11, hy + 2, H_M)
                    # Bouncy outward side pigtails!
                    for side_x, out_x in ((3, 2), (12, 13)):
                        rect(px, side_x, hy + 2, side_x, hy + 4, H_M)
                        rect(px, out_x, hy + 4, out_x, hy + 6, H_M)
                        pt(px, out_x, hy + 4, H_L)
                        pt(px, out_x, hy + 6, H_D)
                elif row in (1, 2):
                    rect(px, 5, hy, 10, hy, H_L, flip)
                    rect(px, 4, hy + 1, 11, hy + 2, H_M, flip)
                    rect(px, 8, hy + 2, 11, hy + 5, H_M, flip)
                    rect(px, 11, hy + 4, 12, hy + 7, H_D, flip)
                else:
                    rect(px, 5, hy, 10, hy, H_L)
                    rect(px, 4, hy + 1, 11, hy + 6, H_M)
                    pt(px, 2, hy + 4, H_M)
                    pt(px, 13, hy + 4, H_M)

            # --- 5. FLARED HEADGEAR (Wider brims, horns, goggles — breaks capsule silhouette!) ---
            if headgear == "miner_helm":
                rect(px, 5, hy - 2, 10, hy - 2, HELM_L, flip)
                rect(px, 4, hy - 1, 11, hy + 1, HELM_M, flip)
                rect(px, 5, hy - 1, 8, hy, HELM_L, flip)
                rect(px, 10, hy, 11, hy + 1, HELM_D, flip)
                # Protruding wide brass-rimmed helmet visor/brim (x=2..13)!
                rect(px, 2, hy + 1, 13, hy + 2, TR_D, flip)
                rect(px, 3, hy + 1, 12, hy + 1, TR_L, flip)
                if row == 0:
                    rect(px, 7, hy - 1, 8, hy + 1, LAMP)
                elif row in (1, 2):
                    rect(px, 2, hy - 1, 4, hy + 1, LAMP, flip)
            elif headgear == "horned_helm":
                rect(px, 5, hy - 2, 10, hy - 2, HELM_L, flip)
                rect(px, 4, hy - 1, 11, hy + 1, HELM_M, flip)
                rect(px, 3, hy + 1, 12, hy + 1, TR_M, flip)
                # Curved iron-capped horns flaring outward at x=1..2 and x=13..14!
                if row in (0, 3):
                    rect(px, 2, hy, 3, hy + 1, HORN)
                    pt(px, 1, hy - 1, HORN)
                    rect(px, 12, hy, 13, hy + 1, HORN)
                    pt(px, 14, hy - 1, HORN)
                else:
                    rect(px, 7, hy - 1, 8, hy, HORN, flip)
                    pt(px, 7, hy - 2, HORN, flip)
            elif headgear == "fur_cap":
                rect(px, 4, hy - 1, 11, hy, T_M, flip)
                rect(px, 3, hy + 1, 12, hy + 2, FUR_M, flip)
                rect(px, 4, hy + 1, 11, hy + 1, FUR_L, flip)
            elif headgear == "goggles":
                if row == 0:
                    rect(px, 3, hy + 1, 12, hy + 1, TR_D)
                    rect(px, 5, hy, 6, hy + 1, GEM)
                    rect(px, 9, hy, 10, hy + 1, GEM)
                    pt(px, 5, hy, GLINT)
                    pt(px, 9, hy, GLINT)
                elif row in (1, 2):
                    rect(px, 4, hy + 1, 11, hy + 1, TR_D, flip)
                    rect(px, 4, hy, 5, hy + 1, GEM, flip)
                else:
                    rect(px, 4, hy + 1, 11, hy + 1, TR_D)
            elif headgear == "braid_band":
                rect(px, 4, hy + 1, 11, hy + 1, TR_M, flip)
                rect(px, 7, hy + 1, 8, hy + 1, TR_L, flip)
            elif headgear == "brass_cap":
                # Oversized tilted brass miner cap with protruding brim!
                rect(px, 5, hy - 2, 10, hy - 2, TR_L, flip)
                rect(px, 4, hy - 1, 11, hy, TR_M, flip)
                rect(px, 2, hy + 1, 13, hy + 1, TR_D, flip)
                rect(px, 3, hy + 1, 11, hy + 1, TR_L, flip)
                if row == 0:
                    rect(px, 7, hy - 1, 8, hy, LAMP)
                elif row in (1, 2):
                    rect(px, 2, hy - 1, 4, hy, LAMP, flip)
            elif headgear == "crystal_clips":
                if row == 0:
                    pt(px, 3, hy + 3, GEM)
                    pt(px, 12, hy + 3, GEM)
                elif row in (1, 2):
                    pt(px, 9, hy + 3, GEM, flip)
                else:
                    pt(px, 3, hy + 3, GEM)
                    pt(px, 12, hy + 3, GEM)

            cell = selective_outline(cell)
            out.paste(cell, (col * 16, row * 20))

    return out


# ---------------------------------------------------------------------------
# 2. 32x32 Craft-Action Spritesheet Builder (96x128 = 3x4 of 32x32)
# ---------------------------------------------------------------------------
def _draw_tool(d, tool, ox, oy, row, col):
    """Draws crisp hand-pixelled 1px-outlined tools in a 32x32 action cell."""
    WOOD = (128, 82, 46, 255)
    WOOD_L = (168, 114, 68, 255)
    IRON_D = (84, 92, 108, 255)
    IRON_M = (142, 154, 174, 255)
    IRON_L = (212, 222, 236, 255)
    GOLD = (238, 192, 68, 255)
    GLOW = (255, 224, 112, 255)
    GEM = (96, 228, 246, 255)
    FOAM = (248, 244, 232, 255)
    EMBER = (255, 136, 48, 255)

    # Swing offset by frame col (0 = windup, 1 = mid, 2 = strike)
    swing = (-2, 0, 2)[col]
    # Anchor position beside character based on facing row
    if row == 0:      # Down
        tx, ty = ox + 21, oy + 16 + swing
    elif row == 1:    # Left
        tx, ty = ox + 6 - (2 if col == 2 else 0), oy + 15 + swing
    elif row == 2:    # Right
        tx, ty = ox + 24 + (2 if col == 2 else 0), oy + 15 + swing
    else:             # Up
        tx, ty = ox + 21, oy + 10 + swing

    if tool == "pickaxe":
        # Wooden haft + curved steel pickaxe head + spark on strike!
        d.line([(tx, ty + 4), (tx, ty - 5)], fill=OUT, width=3)
        d.line([(tx, ty + 4), (tx, ty - 5)], fill=WOOD, width=1)
        d.rectangle([tx - 4, ty - 6, tx + 4, ty - 4], fill=IRON_M, outline=OUT)
        d.line([(tx - 3, ty - 5), (tx + 3, ty - 5)], fill=IRON_L)
        if col == 2:
            d.point((tx + 5, ty - 4), fill=GLOW)
            d.point((tx - 5, ty - 3), fill=EMBER)
    elif tool == "hammer":
        d.line([(tx, ty + 4), (tx, ty - 4)], fill=OUT, width=3)
        d.line([(tx, ty + 4), (tx, ty - 4)], fill=WOOD_L, width=1)
        d.rectangle([tx - 3, ty - 7, tx + 3, ty - 3], fill=IRON_D, outline=OUT)
        d.rectangle([tx - 2, ty - 6, tx + 2, ty - 5], fill=IRON_L)
        if col == 2:
            d.point((tx + 4, ty - 4), fill=EMBER)
            d.point((tx - 4, ty - 5), fill=GLOW)
    elif tool == "chisel":
        d.line([(tx - 1, ty + 3), (tx - 1, ty - 4)], fill=OUT, width=3)
        d.line([(tx - 1, ty + 3), (tx - 1, ty - 4)], fill=IRON_L, width=1)
        d.rectangle([tx + 1, ty - 3, tx + 4, ty], fill=WOOD_L, outline=OUT)
        if col == 2:
            d.point((tx - 3, ty - 3), fill=IRON_L)
    elif tool == "gem":
        d.polygon([(tx, ty - 4), (tx + 3, ty), (tx, ty + 3), (tx - 3, ty)], fill=GEM, outline=OUT)
        d.point((tx - 1, ty - 1), fill=FOAM)
        if col != 1:
            d.point((tx + 4, ty - 3), fill=GLOW)
    elif tool == "mug":
        d.rectangle([tx - 2, ty - 3, tx + 2, ty + 3], fill=WOOD_L, outline=OUT)
        d.line([(tx - 1, ty - 3), (tx + 1, ty - 3)], fill=FOAM)
        d.line([(tx - 1, ty), (tx + 1, ty)], fill=GOLD)
    elif tool == "lantern":
        d.rectangle([tx - 2, ty - 3, tx + 2, ty + 3], fill=GOLD, outline=OUT)
        d.rectangle([tx - 1, ty - 2, tx + 1, ty + 2], fill=GLOW)
        if col != 1:
            d.point((tx, ty - 5), fill=GLOW)
    elif tool == "wrench":
        d.line([(tx - 2, ty + 3), (tx + 2, ty - 3)], fill=OUT, width=3)
        d.line([(tx - 2, ty + 3), (tx + 2, ty - 3)], fill=GOLD, width=1)
        d.rectangle([tx + 1, ty - 5, tx + 4, ty - 2], fill=IRON_L, outline=OUT)
    elif tool == "bellows":
        d.polygon([(tx - 3, ty - 2), (tx + 3, ty - 3), (tx + 3, ty + 2), (tx - 3, ty + 1)], fill=WOOD, outline=OUT)
        if col == 2:
            d.point((tx - 5, ty - 1), fill=EMBER)
            d.point((tx - 4, ty), fill=GLOW)
    elif tool == "crate":
        d.rectangle([tx - 3, ty - 2, tx + 3, ty + 3], fill=WOOD, outline=OUT)
        d.line([(tx - 2, ty), (tx + 2, ty)], fill=WOOD_L)
        d.rectangle([tx - 2, ty - 3, tx + 2, ty - 2], fill=IRON_M, outline=OUT)
    elif tool == "peel":
        d.line([(tx, ty + 4), (tx, ty - 4)], fill=OUT, width=3)
        d.line([(tx, ty + 4), (tx, ty - 4)], fill=WOOD_L, width=1)
        d.rectangle([tx - 3, ty - 6, tx + 3, ty - 3], fill=WOOD_L, outline=OUT)
        d.rectangle([tx - 2, ty - 5, tx + 2, ty - 4], fill=(224, 168, 86, 255))
    elif tool == "cittern":
        d.ellipse([tx - 3, ty - 2, tx + 3, ty + 4], fill=WOOD_L, outline=OUT)
        d.line([(tx, ty - 2), (tx, ty - 6)], fill=WOOD, width=2)
        if col != 1:
            d.point((tx + 4, ty - 5), fill=GLOW)
    else:  # "bucket" / "scales"
        d.rectangle([tx - 2, ty - 2, tx + 2, ty + 3], fill=IRON_D, outline=OUT)
        d.line([(tx - 1, ty - 2), (tx + 1, ty - 2)], fill=GOLD)


def make_action_sheet(walk_sheet, tool="pickaxe"):
    """Builds a 96x128 (3x4 of 32x32) craft-action spritesheet from a 48x80 walk sheet."""
    out = Image.new("RGBA", (96, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(out, "RGBA")
    for row in range(4):
        for col in range(3):
            # Use idle col=1 or step col=0/2 for lively body bob during action
            src_col = 1 if col == 1 else (0 if col == 0 else 2)
            cell = walk_sheet.crop((src_col * 16, row * 20, src_col * 16 + 16, row * 20 + 20))
            ox, oy = col * 32, row * 32
            dy = 1 if col == 2 else 0
            out.alpha_composite(cell, (ox + 8, oy + 7 + dy))
            _draw_tool(d, tool, ox, oy, row, col)
    return out


# ---------------------------------------------------------------------------
# 3. Livestock (Feldûnost Mountain Goat 48x80 & Pack-Mule 72x96) + Vehicles
# ---------------------------------------------------------------------------
def make_mountain_goat_sheet():
    """Shaggy Feldûnost-inspired white/cream alpine mountain goat with curved dark horns (48x80)."""
    out = Image.new("RGBA", (48, 80), (0, 0, 0, 0))
    W_D = (182, 178, 170, 255)
    W_M = (224, 220, 212, 255)
    W_L = (248, 246, 240, 255)
    HORN = (94, 82, 74, 255)
    HORN_L = (138, 124, 110, 255)
    HOOF = (56, 48, 46, 255)
    NOSE = (82, 68, 66, 255)
    EYE = (28, 24, 26, 255)

    for row in range(4):
        flip = (row == 2)
        for col in range(3):
            cell = Image.new("RGBA", (16, 20), (0, 0, 0, 0))
            px = cell.load()
            bob = 1 if col == 1 else 0
            if row in (0, 3):
                # Fluffy shaggy body
                rect(px, 4, 8 + bob, 11, 14 + bob, W_M)
                rect(px, 5, 7 + bob, 10, 11 + bob, W_L)
                rect(px, 4, 13 + bob, 11, 14 + bob, W_D)
                # Legs
                ly = 17 if col == 0 else 18
                ry = 17 if col == 2 else 18
                rect(px, 5, 15, 6, ly, HOOF)
                rect(px, 9, 15, 10, ry, HOOF)
                if row == 0:
                    # Head + little goat beard + sweeping horns
                    rect(px, 5, 10 + bob, 10, 14 + bob, W_L)
                    pt(px, 6, 12 + bob, EYE)
                    pt(px, 9, 12 + bob, EYE)
                    rect(px, 7, 13 + bob, 8, 14 + bob, NOSE)
                    rect(px, 7, 15 + bob, 8, 15 + bob, W_D)  # goat chin beard
                    # Curved horns
                    rect(px, 4, 7 + bob, 5, 9 + bob, HORN)
                    pt(px, 3, 7 + bob, HORN_L)
                    rect(px, 10, 7 + bob, 11, 9 + bob, HORN)
                    pt(px, 12, 7 + bob, HORN_L)
                else:
                    rect(px, 7, 12 + bob, 8, 13 + bob, W_L)  # fluffy tail
                    pt(px, 4, 7 + bob, HORN)
                    pt(px, 11, 7 + bob, HORN)
            else:
                # Side profile shaggy goat
                rect(px, 4, 9 + bob, 12, 14 + bob, W_M, flip)
                rect(px, 5, 8 + bob, 11, 11 + bob, W_L, flip)
                rect(px, 4, 13 + bob, 12, 14 + bob, W_D, flip)
                # Tail
                pt(px, 13, 10 + bob, W_L, flip)
                # Head facing left (before flip)
                rect(px, 2, 7 + bob, 5, 11 + bob, W_L, flip)
                pt(px, 3, 9 + bob, EYE, flip)
                pt(px, 2, 10 + bob, NOSE, flip)
                pt(px, 3, 12 + bob, W_D, flip)  # chin tuft
                # Sweeping arched horn
                rect(px, 4, 5 + bob, 6, 6 + bob, HORN, flip)
                pt(px, 7, 6 + bob, HORN_L, flip)
                # Striding legs
                l1 = 17 if col == 0 else 18
                l2 = 17 if col == 2 else 18
                rect(px, 5, 15, 6, l1, HOOF, flip)
                rect(px, 10, 15, 11, l2, HOOF, flip)

            cell = selective_outline(cell)
            out.paste(cell, (col * 16, row * 20))
    return out


def make_pack_mule_sheet():
    """Sturdy brown dwarven mountain pack-mule with leather ore-panniers (72x96 = 3x4 of 24x24)."""
    out = Image.new("RGBA", (72, 96), (0, 0, 0, 0))
    B_D = (84, 56, 38, 255)
    B_M = (126, 86, 58, 255)
    B_L = (164, 118, 82, 255)
    MANE = (52, 34, 24, 255)
    PACK_D = (74, 48, 32, 255)
    PACK_M = (114, 74, 46, 255)
    GOLD = (224, 178, 66, 255)
    HOOF = (38, 28, 26, 255)
    EYE = (24, 20, 22, 255)

    for row in range(4):
        flip = (row == 2)
        for col in range(3):
            cell = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
            px = cell.load()
            bob = 1 if col == 1 else 0
            if row in (0, 3):
                rect(px, 7, 8 + bob, 16, 16 + bob, B_M, w=24, h=24)
                rect(px, 8, 7 + bob, 15, 12 + bob, B_L, w=24, h=24)
                # Side ore-panniers
                rect(px, 5, 10 + bob, 7, 15 + bob, PACK_M, w=24, h=24)
                rect(px, 16, 10 + bob, 18, 15 + bob, PACK_M, w=24, h=24)
                pt(px, 6, 12 + bob, GOLD, w=24, h=24)
                pt(px, 17, 12 + bob, GOLD, w=24, h=24)
                # Legs
                ly = 20 if col == 0 else 21
                ry = 20 if col == 2 else 21
                rect(px, 8, 17, 9, ly, B_D, w=24, h=24)
                rect(px, 8, ly, 9, ly + 1, HOOF, w=24, h=24)
                rect(px, 14, 17, 15, ry, B_D, w=24, h=24)
                rect(px, 14, ry, 15, ry + 1, HOOF, w=24, h=24)
                if row == 0:
                    rect(px, 9, 10 + bob, 14, 16 + bob, B_L, w=24, h=24)
                    pt(px, 10, 12 + bob, EYE, w=24, h=24)
                    pt(px, 13, 12 + bob, EYE, w=24, h=24)
                    # Long mule ears!
                    rect(px, 8, 5 + bob, 9, 9 + bob, B_D, w=24, h=24)
                    rect(px, 14, 5 + bob, 15, 9 + bob, B_D, w=24, h=24)
                else:
                    rect(px, 11, 12 + bob, 12, 18 + bob, MANE, w=24, h=24)
                    rect(px, 8, 5 + bob, 9, 8 + bob, B_D, w=24, h=24)
                    rect(px, 14, 5 + bob, 15, 8 + bob, B_D, w=24, h=24)
            else:
                # Side profile pack-mule
                rect(px, 7, 10 + bob, 18, 16 + bob, B_M, flip, w=24, h=24)
                rect(px, 8, 9 + bob, 17, 12 + bob, B_L, flip, w=24, h=24)
                # Ore saddlebag pannier
                rect(px, 10, 10 + bob, 15, 15 + bob, PACK_M, flip, w=24, h=24)
                rect(px, 10, 14 + bob, 15, 15 + bob, PACK_D, flip, w=24, h=24)
                rect(px, 12, 11 + bob, 13, 12 + bob, GOLD, flip, w=24, h=24)
                # Neck & head
                rect(px, 4, 7 + bob, 8, 12 + bob, B_M, flip, w=24, h=24)
                rect(px, 2, 7 + bob, 6, 10 + bob, B_L, flip, w=24, h=24)
                pt(px, 4, 8 + bob, EYE, flip, w=24, h=24)
                # Tall mule ears & mane
                rect(px, 6, 4 + bob, 7, 7 + bob, B_D, flip, w=24, h=24)
                rect(px, 8, 7 + bob, 9, 10 + bob, MANE, flip, w=24, h=24)
                # Tail
                rect(px, 19, 11 + bob, 20, 16 + bob, MANE, flip, w=24, h=24)
                # 4 striding legs
                s1 = -1 if col == 0 else (1 if col == 2 else 0)
                rect(px, 8 + s1, 17, 9 + s1, 21, B_D, flip, w=24, h=24)
                rect(px, 8 + s1, 21, 9 + s1, 21, HOOF, flip, w=24, h=24)
                rect(px, 16 - s1, 17, 17 - s1, 21, B_D, flip, w=24, h=24)
                rect(px, 16 - s1, 21, 17 - s1, 21, HOOF, flip, w=24, h=24)

            cell = selective_outline(cell)
            out.paste(cell, (col * 24, row * 24))
    return out


def make_minecart_sprite():
    """Crisp iron minecart overflowing with gleaming gold/iron ore chunks (28x20)."""
    im = Image.new("RGBA", (28, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Glowing ore mound
    d.polygon([(5, 8), (9, 3), (15, 2), (21, 4), (23, 8)], fill=(86, 94, 108, 255), outline=OUT)
    for ox, oy, col in [
        (10, 4, (242, 196, 68, 255)), (15, 4, (242, 196, 68, 255)),
        (13, 6, (182, 194, 210, 255)), (18, 6, (242, 196, 68, 255)),
        (8, 6, (132, 144, 162, 255)), (16, 3, (255, 236, 146, 255)),
    ]:
        d.rectangle([ox, oy, ox + 2, oy + 1], fill=col)
    # Iron cart body
    d.polygon([(3, 7), (25, 7), (23, 15), (5, 15)], fill=(76, 84, 98, 255), outline=OUT)
    d.line([(4, 8), (24, 8)], fill=(154, 166, 184, 255))
    d.line([(10, 8), (10, 14)], fill=(52, 58, 70, 255))
    d.line([(18, 8), (18, 14)], fill=(52, 58, 70, 255))
    # Iron wheels
    for wx in (8, 20):
        d.ellipse([wx - 3, 13, wx + 3, 19], fill=(56, 60, 70, 255), outline=OUT)
        d.point((wx, 16), fill=(184, 192, 206, 255))
    return im


def make_ore_barge_sprite():
    """Heavy Dwarven timber-and-iron Ore Trade Barge for Widgetwick Lake (68x36)."""
    im = Image.new("RGBA", (68, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Hull outer timber
    d.polygon([(4, 18), (12, 10), (56, 10), (64, 18), (56, 28), (12, 28)], fill=(96, 58, 36, 255), outline=OUT)
    # Deck planks
    d.polygon([(8, 18), (14, 12), (54, 12), (60, 18), (54, 24), (14, 24)], fill=(142, 94, 58, 255), outline=(62, 36, 24, 255))
    for lx in range(16, 54, 6):
        d.line([(lx, 13), (lx, 23)], fill=(112, 70, 42, 255))
    # Iron bow & stern bands
    d.rectangle([10, 12, 13, 24], fill=(104, 114, 130, 255), outline=OUT)
    d.rectangle([55, 12, 58, 24], fill=(104, 114, 130, 255), outline=OUT)
    # Loaded ore crates & gold/iron ingots amidships!
    d.rectangle([18, 13, 28, 22], fill=(124, 78, 46, 255), outline=OUT)
    d.rectangle([20, 14, 26, 17], fill=(168, 178, 194, 255))  # iron ingots
    d.rectangle([31, 13, 42, 22], fill=(66, 72, 84, 255), outline=OUT)
    for gx, gy in [(33, 15), (37, 14), (35, 18), (39, 17)]:
        d.rectangle([gx, gy, gx + 2, gy + 1], fill=(244, 198, 68, 255))  # gold ore
    d.rectangle([45, 14, 52, 21], fill=(116, 72, 44, 255), outline=OUT)
    d.rectangle([47, 15, 50, 18], fill=(92, 224, 242, 255))  # sapphire crate
    # Warm bow brass lantern
    d.rectangle([6, 16, 9, 20], fill=(238, 192, 68, 255), outline=OUT)
    d.rectangle([7, 17, 8, 19], fill=(255, 244, 148, 255))
    return im


# ---------------------------------------------------------------------------
# 4. Complete 38-Resident Roster Specification (Eragon-Inspired Knurla + Goblins)
# ---------------------------------------------------------------------------
DWARF_SPECS = [
    # ── 12 MALE DWARVES (varied skin ramps across highlands & deep-stone clans) ──
    dict(id="orik",     kind="male", skin=(234, 184, 146), hair=(126, 68, 36),  tunic=(64, 88, 124),  trim=(232, 186, 66),  eye=(54, 72, 92),   headgear="miner_helm",  beard="spade",  tool="pickaxe"),
    dict(id="hrothgar", kind="male", skin=(194, 138, 96),  hair=(194, 78, 32),  tunic=(74, 66, 70),   trim=(238, 192, 68),  eye=(142, 74, 34),  headgear="none",        beard="forked", apron=(112, 68, 42), tool="hammer"),
    dict(id="gannel",   kind="male", skin=(206, 166, 122), hair=(168, 166, 172),tunic=(96, 102, 114), trim=(226, 182, 72),  eye=(62, 82, 104),  headgear="none",        beard="wide",   apron=(132, 124, 114), tool="chisel"),
    dict(id="undin",    kind="male", skin=(142, 94, 66),   hair=(158, 108, 46), tunic=(138, 72, 52),  trim=(242, 202, 76),  eye=(88, 62, 38),   headgear="miner_helm",  beard="braid",  tool="pickaxe"),
    dict(id="dondar",   kind="male", skin=(242, 204, 178), hair=(92, 58, 38),   tunic=(86, 104, 74),  trim=(224, 176, 64),  eye=(66, 84, 58),   headgear="fur_cap",     beard="spade",  tool="bucket"),
    dict(id="korgan",   kind="male", skin=(166, 164, 174), hair=(74, 54, 48),   tunic=(62, 96, 112),  trim=(104, 218, 236), eye=(52, 124, 144), headgear="miner_helm",  beard="forked", tool="pickaxe"),
    dict(id="havard",   kind="male", skin=(234, 184, 146), hair=(206, 208, 216),tunic=(136, 46, 58),  trim=(242, 198, 74),  eye=(68, 86, 116),  headgear="fur_cap",     beard="wide",   cloak=(108, 36, 46), tool="lantern"),
    dict(id="thorv",    kind="male", skin=(194, 138, 96),  hair=(146, 84, 44),  tunic=(164, 112, 56), trim=(234, 192, 74),  eye=(94, 62, 36),   headgear="none",        beard="wide",   apron=(88, 56, 40), tool="mug"),
    dict(id="nado",     kind="male", skin=(116, 74, 52),   hair=(112, 86, 64),  tunic=(56, 98, 128),  trim=(232, 186, 72),  eye=(48, 88, 122),  headgear="fur_cap",     beard="braid",  tool="crate"),
    dict(id="vermund",  kind="male", skin=(206, 166, 122), hair=(82, 72, 76),   tunic=(124, 52, 56),  trim=(224, 184, 78),  eye=(96, 52, 48),   headgear="horned_helm", beard="forked", cloak=(72, 44, 48), tool="lantern"),
    dict(id="thorgir",  kind="male", skin=(242, 204, 178), hair=(142, 92, 48),  tunic=(82, 112, 68),  trim=(218, 174, 74),  eye=(72, 92, 54),   headgear="fur_cap",     beard="spade",  tool="bucket"),
    dict(id="brevik",   kind="male", skin=(142, 94, 66),   hair=(186, 134, 58), tunic=(98, 66, 124),  trim=(238, 196, 82),  eye=(76, 62, 116),  headgear="none",        beard="braid",  cloak=(78, 52, 102), tool="cittern"),

    # ── 12 FEMALE DWARVES ──
    dict(id="iorunn",   kind="female", skin=(206, 166, 122), hair=(168, 62, 38),  tunic=(46, 116, 86),  trim=(234, 190, 68), eye=(46, 124, 94),  headgear="goggles",     apron=(104, 68, 44), tool="gem"),
    dict(id="hvedra",   kind="female", skin=(234, 184, 146), hair=(132, 82, 46),  tunic=(176, 118, 56), trim=(228, 184, 78), eye=(72, 102, 134), headgear="braid_band",  apron=(82, 54, 42),  tool="mug"),
    dict(id="valka",    kind="female", skin=(166, 164, 174), hair=(196, 88, 44),  tunic=(58, 104, 128), trim=(104, 224, 240),eye=(52, 136, 162), headgear="goggles",     apron=(88, 62, 48),  tool="gem"),
    dict(id="sigrun",   kind="female", skin=(242, 204, 178), hair=(188, 146, 68), tunic=(78, 94, 118),  trim=(232, 188, 72), eye=(56, 88, 116),  headgear="goggles",     apron=(96, 64, 44),  tool="wrench"),
    dict(id="aldis",    kind="female", skin=(142, 94, 66),   hair=(152, 66, 42),  tunic=(118, 56, 52),  trim=(238, 186, 66), eye=(128, 68, 44),  headgear="braid_band",  apron=(72, 54, 48),  tool="hammer"),
    dict(id="morran",   kind="female", skin=(194, 138, 96),  hair=(94, 62, 46),   tunic=(84, 96, 108),  trim=(228, 182, 68), eye=(64, 78, 96),   headgear="goggles",     apron=(102, 68, 46), tool="wrench"),
    dict(id="helva",    kind="female", skin=(116, 74, 52),   hair=(174, 112, 52), tunic=(128, 76, 54),  trim=(236, 192, 74), eye=(88, 68, 44),   headgear="miner_helm",  tool="lantern"),
    dict(id="runa",     kind="female", skin=(234, 184, 146), hair=(146, 98, 56),  tunic=(166, 92, 68),  trim=(238, 206, 118),eye=(78, 106, 74),  headgear="braid_band",  apron=(224, 214, 194), tool="peel"),
    dict(id="gerd",     kind="female", skin=(166, 164, 174), hair=(204, 162, 76), tunic=(134, 54, 62),  trim=(224, 188, 86), eye=(58, 96, 128),  headgear="horned_helm", cloak=(96, 42, 48), tool="pickaxe"),
    dict(id="dis",      kind="female", skin=(194, 138, 96),  hair=(108, 74, 52),  tunic=(54, 102, 134), trim=(236, 194, 76), eye=(48, 108, 136), headgear="braid_band",  tool="crate"),
    dict(id="brenna",   kind="female", skin=(206, 166, 122), hair=(164, 78, 46),  tunic=(118, 84, 56),  trim=(232, 186, 68), eye=(84, 64, 46),   headgear="fur_cap",     tool="crate"),
    dict(id="keldra",   kind="female", skin=(242, 204, 178), hair=(182, 178, 186),tunic=(88, 96, 112),  trim=(226, 184, 76), eye=(64, 86, 108),  headgear="braid_band",  apron=(128, 122, 116), tool="chisel"),

    # ── 8 DWARVEN CHILDREN ──
    dict(id="orin",     kind="child_m", skin=(194, 138, 96),  hair=(98, 60, 38),  tunic=(166, 116, 58), trim=(234, 190, 68), eye=(66, 98, 138),  headgear="brass_cap",     tool="bucket"),
    dict(id="borik",    kind="child_m", skin=(234, 184, 146), hair=(192, 146, 64),tunic=(96, 72, 62),   trim=(232, 186, 68), eye=(84, 66, 46),   headgear="braid_band",    tool="hammer"),
    dict(id="kaeld",    kind="child_m", skin=(142, 94, 66),   hair=(136, 74, 44), tunic=(68, 96, 124),  trim=(228, 184, 66), eye=(56, 86, 118),  headgear="brass_cap",     tool="bucket"),
    dict(id="torg",     kind="child_m", skin=(206, 166, 122), hair=(112, 78, 52), tunic=(58, 104, 128), trim=(232, 188, 74), eye=(54, 96, 124),  headgear="fur_cap",       tool="crate"),
    dict(id="kelda",    kind="child_f", skin=(242, 204, 178), hair=(212, 102, 42),tunic=(156, 54, 64),  trim=(236, 196, 84), eye=(48, 146, 166), headgear="crystal_clips", tool="gem"),
    dict(id="vira",     kind="child_f", skin=(166, 164, 174), hair=(162, 74, 44), tunic=(54, 118, 94),  trim=(234, 192, 76), eye=(48, 126, 104), headgear="crystal_clips", tool="gem"),
    dict(id="nissa",    kind="child_f", skin=(194, 138, 96),  hair=(148, 96, 54), tunic=(172, 108, 62), trim=(238, 206, 114),eye=(76, 108, 72),  headgear="braid_band",    tool="bucket"),
    dict(id="thri",     kind="child_f", skin=(116, 74, 52),   hair=(186, 142, 68),tunic=(86, 118, 74),  trim=(232, 194, 88), eye=(68, 102, 64),  headgear="braid_band",    tool="bucket"),

    # ── 6 DEDICATED DEEP-MOUNTAIN DWARVEN MINERS (eliminates all 6 dwarf clones!) ──
    dict(id="bofur",    kind="male", skin=(206, 166, 122), hair=(108, 66, 42),  tunic=(98, 112, 72),  trim=(228, 184, 72),  eye=(72, 96, 62),   headgear="fur_cap",     beard="braid",  tool="pickaxe"),
    dict(id="rurik",    kind="male", skin=(142, 94, 66),   hair=(64, 52, 48),   tunic=(76, 86, 118),  trim=(232, 188, 68),  eye=(56, 84, 118),  headgear="miner_helm",  beard="wide",   tool="pickaxe"),
    dict(id="thrain",   kind="male", skin=(234, 184, 146), hair=(178, 124, 52), tunic=(152, 104, 46), trim=(248, 212, 92),  eye=(108, 78, 42),  headgear="miner_helm",  beard="spade",  tool="pickaxe"),
    dict(id="balin",    kind="male", skin=(166, 164, 174), hair=(218, 222, 232),tunic=(84, 62, 58),   trim=(228, 192, 86),  eye=(98, 132, 158), headgear="horned_helm", beard="forked", cloak=(66, 46, 48), tool="lantern"),
    dict(id="dori",     kind="male", skin=(194, 138, 96),  hair=(88, 72, 62),   tunic=(48, 108, 122), trim=(112, 232, 248), eye=(64, 158, 186), headgear="goggles",     beard="braid",  tool="gem"),
    dict(id="nori",     kind="male", skin=(116, 74, 52),   hair=(138, 86, 146), tunic=(98, 68, 128),  trim=(218, 156, 244), eye=(142, 98, 186), headgear="fur_cap",     beard="spade",  tool="gem"),
]

GOBLIN_SPECS = [
    dict(id="gob_clank",   tool="pickaxe", kwargs=dict(
        skin_rgb=(118, 162, 82), eye_rgb=(242, 184, 52), head_style="pot_helm", head_rgb=(112, 122, 138),
        tunic_rgb=(92, 74, 58), trim_rgb=(228, 184, 68), boot_rgb=(72, 48, 34), apron_rgb=(116, 78, 48), has_earring=True
    )),
    dict(id="gob_ratchet", tool="wrench", kwargs=dict(
        skin_rgb=(148, 174, 86), eye_rgb=(234, 152, 44), head_style="goggles", head_rgb=(142, 92, 54),
        tunic_rgb=(68, 96, 114), trim_rgb=(236, 194, 72), boot_rgb=(66, 46, 36), has_satchel=True
    )),
    dict(id="gob_sparkle", tool="gem", kwargs=dict(
        skin_rgb=(94, 162, 148), eye_rgb=(104, 218, 238), head_style="hood", head_rgb=(118, 82, 54),
        tunic_rgb=(96, 82, 62), trim_rgb=(104, 224, 240), boot_rgb=(68, 46, 34), has_satchel=True
    )),
    dict(id="gob_soot",    tool="bellows", kwargs=dict(
        skin_rgb=(106, 132, 98), eye_rgb=(248, 148, 44), head_style="bandana", head_rgb=(168, 56, 48),
        tunic_rgb=(76, 68, 66), trim_rgb=(232, 176, 62), boot_rgb=(58, 42, 36), apron_rgb=(96, 62, 44), neckerchief_rgb=(176, 58, 48)
    )),
    dict(id="gob_wick",    tool="lantern", kwargs=dict(
        skin_rgb=(132, 168, 96), eye_rgb=(244, 198, 56), head_style="goggles", head_rgb=(118, 92, 68),
        tunic_rgb=(72, 98, 82), trim_rgb=(236, 198, 78), boot_rgb=(66, 48, 36), has_vials=True, has_spectacles=True
    )),
    dict(id="gob_barnacle",tool="crate", kwargs=dict(
        skin_rgb=(104, 148, 118), eye_rgb=(238, 174, 48), head_style="bandana", head_rgb=(58, 98, 134),
        tunic_rgb=(112, 82, 56), trim_rgb=(228, 186, 72), boot_rgb=(64, 46, 36), has_earring=True
    )),
    # ── 6 DEDICATED SW GOBLIN DISTRICT WORKERS (including rust-scaled Kobold Fizz!) ──
    dict(id="gob_nib",     tool="pickaxe", kwargs=dict(
        skin_rgb=(138, 164, 78), eye_rgb=(252, 212, 64), head_style="pot_helm", head_rgb=(96, 108, 122),
        tunic_rgb=(118, 74, 54), trim_rgb=(232, 192, 72), boot_rgb=(68, 46, 32), has_satchel=True
    )),
    dict(id="gob_glim",    tool="gem", kwargs=dict(
        skin_rgb=(92, 164, 152), eye_rgb=(128, 244, 255), head_style="bandana", head_rgb=(66, 122, 148),
        tunic_rgb=(72, 94, 104), trim_rgb=(116, 234, 248), boot_rgb=(58, 44, 38), has_earring=True
    )),
    dict(id="gob_brik",    tool="wrench", kwargs=dict(
        skin_rgb=(162, 154, 84), eye_rgb=(246, 168, 52), head_style="pot_helm", head_rgb=(134, 112, 78),
        tunic_rgb=(84, 96, 62), trim_rgb=(228, 186, 68), boot_rgb=(64, 44, 32), apron_rgb=(104, 74, 48)
    )),
    dict(id="gob_fizz",    tool="gem", kwargs=dict(
        skin_rgb=(182, 92, 72), eye_rgb=(255, 224, 92), head_style="goggles", head_rgb=(138, 86, 48),
        tunic_rgb=(84, 62, 98), trim_rgb=(116, 236, 252), boot_rgb=(58, 42, 36), has_satchel=True, has_vials=True
    )),
    dict(id="gob_grub",    tool="bellows", kwargs=dict(
        skin_rgb=(110, 122, 114), eye_rgb=(248, 142, 46), head_style="hood", head_rgb=(68, 62, 66),
        tunic_rgb=(64, 58, 60), trim_rgb=(238, 178, 68), boot_rgb=(48, 38, 34), apron_rgb=(86, 56, 42)
    )),
    dict(id="gob_tink",    tool="crate", kwargs=dict(
        skin_rgb=(182, 148, 78), eye_rgb=(234, 198, 58), head_style="bandana", head_rgb=(146, 66, 54),
        tunic_rgb=(68, 92, 118), trim_rgb=(236, 196, 76), boot_rgb=(64, 44, 34), has_satchel=True
    )),
]


def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    built_preview = []

    for sp in DWARF_SPECS:
        walk = make_dwarf_walk_sheet(
            kind=sp["kind"],
            hair_rgb=sp["hair"],
            tunic_rgb=sp["tunic"],
            trim_rgb=sp["trim"],
            skin_rgb=sp.get("skin", (234, 184, 146)),
            eye_rgb=sp["eye"],
            headgear=sp.get("headgear", "none"),
            apron_rgb=sp.get("apron"),
            cloak_rgb=sp.get("cloak"),
            beard_style=sp.get("beard", "spade"),
        )
        walk.save(os.path.join(OUT_DIR, f"krag_{sp['id']}.png"))
        act = make_action_sheet(walk, tool=sp["tool"])
        act.save(os.path.join(OUT_DIR, f"krag_{sp['id']}_action.png"))
        if sp["id"] in ("orik", "hrothgar", "vermund", "havard", "iorunn", "hvedra", "orin", "kelda"):
            built_preview.append((sp["id"], walk))

    for gsp in GOBLIN_SPECS:
        walk = make_goblin_sheet(**gsp["kwargs"])
        walk.save(os.path.join(OUT_DIR, f"krag_{gsp['id']}.png"))
        act = make_action_sheet(walk, tool=gsp["tool"])
        act.save(os.path.join(OUT_DIR, f"krag_{gsp['id']}_action.png"))
        if gsp["id"] in ("gob_clank", "gob_ratchet"):
            built_preview.append((gsp["id"], walk))

    # Livestock & Vehicles
    goat = make_mountain_goat_sheet()
    goat.save(os.path.join(OUT_DIR, "krag_goat.png"))
    mule = make_pack_mule_sheet()
    mule.save(os.path.join(OUT_DIR, "krag_mule.png"))
    make_minecart_sprite().save(os.path.join(OUT_DIR, "krag_minecart.png"))
    make_ore_barge_sprite().save(os.path.join(OUT_DIR, "krag_ore_barge.png"))

    print(f"Built {len(DWARF_SPECS)} Dwarves + {len(GOBLIN_SPECS)} Goblins (walk + 32x32 action) + Goat/Mule/Minecart/OreBarge in {OUT_DIR}!")

    # Also save a crisp 5x contact sheet in brain scratch for immediate visual verification
    preview_path = os.path.join(ROOT, "build", "kragdur_sprites_verify.png")
    os.makedirs(os.path.dirname(preview_path), exist_ok=True)
    sc = 5
    cw, ch = 48 * sc, 80 * sc
    pad = 18
    cols = 5
    rows = 2
    board = Image.new("RGBA", (cols * (cw + pad) + pad, rows * (ch + 36) + 46), (240, 233, 218, 255))
    dr = ImageDraw.Draw(board)
    dr.rectangle([0, 0, board.width - 1, 32], fill=(44, 34, 30, 255))
    dr.text((14, 9), "KRAGDUR NON-PILL-SHAPED DWARVES & GOBLIN MINERS (LIVE GAME ASSETS @ 5x)", fill=(244, 224, 178, 255))
    for i, (label, sh) in enumerate(built_preview[:10]):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = 42 + r * (ch + 36) + 18
        dr.rounded_rectangle([x - 5, y - 20, x + cw + 5, y + ch + 5], radius=6, fill=(228, 219, 202, 255), outline=(140, 114, 84, 255), width=2)
        dr.text((x + 6, y - 15), label, fill=(42, 28, 24, 255))
        board.alpha_composite(sh.resize((cw, ch), Image.NEAREST), (x, y))
    board.save(preview_path)
    print("Saved visual verification contact sheet:", preview_path)


if __name__ == "__main__":
    build_all()
