"""Builds all 16 Purely Goblin Folk (child-sized small green goblins — scrappy,
mischievous, cozy-chaotic tinkerers & scavengers), 6 custom 32x32 craft-action
spritesheets, and 2 iconic companion critters (Scruffy Pack-Boar & Glitter-Winged
Cave-Bat) in crisp Super Retro World pixel art.
"""
import os
import sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from art.build_characters import add_1px_outline

OUT_DIR = os.path.join(ROOT, 'app', 'assets')


def _ramp(rgb):
    """Returns a 3-tone (dark, base, light) RGBA color ramp."""
    r, g, b = rgb
    d = (max(0, int(r * 0.68)), max(0, int(g * 0.68)), max(0, int(b * 0.72)), 255)
    m = (r, g, b, 255)
    l = (min(255, int(r * 1.22 + 14)), min(255, int(g * 1.22 + 14)), min(255, int(b * 1.18 + 12)), 255)
    return d, m, l


def _make_cell_canvas():
    return Image.new('RGBA', (16, 20), (0, 0, 0, 0))


def make_goblin_sheet(
    skin_rgb=(126, 166, 86),
    eye_rgb=(234, 164, 48),
    head_style='goggles',   # 'goggles' | 'hood' | 'wild_hair' | 'bandana' | 'pot_helm' | 'elder_tufts'
    head_rgb=(132, 92, 62), # hair / hood / bandana / pot color
    tunic_rgb=(122, 90, 58),
    trim_rgb=(212, 168, 76),
    boot_rgb=None,          # None = bare green goblin feet, else chunky leather boots
    apron_rgb=None,
    cape_rgb=None,
    neckerchief_rgb=None,
    has_earring=False,
    has_vials=False,        # glowing emerald & amber alchemy flasks on belt!
    has_satchel=False,
    has_spectacles=False,
    tiny_gob=False,         # extra-tiny goblet child!
):
    """Creates a crisp 48x80 (3 cols x 4 rows of 16x20) SRW-compatible child-sized
    Small Green Goblin spritesheet with long horizontal pointed goblin ears, prominent
    goblin nose, cheeky fang grin, scrappy patchwork gear, and NO cat/mushroom traits."""
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    OUT = (34, 24, 28, 255)

    S_D, S_B, S_L = _ramp(skin_rgb)
    EAR_IN = (min(255, S_L[0] + 24), min(255, S_L[1] + 4), min(255, S_L[2] + 8), 255)
    NOSE_HI = (min(255, S_L[0] + 34), min(255, S_L[1] + 8), min(255, S_L[2] + 6), 255)  # warm rosy-olive nose!
    NOSE_D = (max(0, S_D[0] - 10), max(0, S_D[1] - 18), max(0, S_D[2] - 12), 255)
    GRIN = (48, 56, 36, 255)
    FANG = (252, 250, 236, 255)
    GOLD = (244, 204, 78, 255)

    EYE_B = (*eye_rgb, 255)
    EYE_GLINT = (254, 254, 246, 255)
    PUPIL = (28, 22, 26, 255)

    H_D, H_B, H_L = _ramp(head_rgb)
    T_D, T_B, T_L = _ramp(tunic_rgb)
    TRIM = (*trim_rgb, 255)
    APRON = (*apron_rgb, 255) if apron_rgb else None
    APRON_D = _ramp(apron_rgb)[0] if apron_rgb else None
    NECK = (*neckerchief_rgb, 255) if neckerchief_rgb else None
    CAPE_D, CAPE_B, CAPE_L = _ramp(cape_rgb) if cape_rgb else (None, None, None)
    BOOT_D, BOOT_B, BOOT_L = _ramp(boot_rgb) if boot_rgb else (S_D, S_B, S_L)

    for row in range(4):
        for col in range(3):
            cell = _make_cell_canvas()
            px = cell.load()
            bob = 1 if col in (0, 2) else 0
            extra_y = 1 if tiny_gob else 0
            # Strictly child-sized stature (same compact footprint as Child Elf / Mycelin / Felyne!)
            y_head = 6 + bob + extra_y
            y_body = 14 + (1 if tiny_gob else 0)
            flip_x = (row == 2)

            def p(x, y, c):
                xx = 15 - x if flip_x else x
                if 1 <= xx <= 14 and 1 <= y <= 18:
                    px[xx, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            # ------------------------------------------------------------------
            # 1. COMPACT CHILD-SIZED BODY, PATCHWORK GEAR & BOOTS/BARE FEET
            # ------------------------------------------------------------------
            if row in (0, 3):  # Front & Back
                rect(5, y_body, 10, 16, T_B)
                rect(5, y_body, 6, 16, T_L)
                rect(9, y_body, 10, 16, T_D)
                # Chunky belt & brass buckle
                rect(5, 16, 10, 16, (82, 54, 36, 255))
                if row == 0:
                    p(7, 16, TRIM); p(8, 16, TRIM)

                # Nimble green goblin arms
                arm_l = 15 + (1 if col == 0 else 0)
                arm_r = 15 + (1 if col == 2 else 0)
                p(4, arm_l - 1, T_L if cape_rgb is None else CAPE_B)
                p(4, arm_l, S_B); p(4, arm_l + 1, S_L)
                p(11, arm_r - 1, T_D if cape_rgb is None else CAPE_D)
                p(11, arm_r, S_B); p(11, arm_r + 1, S_D)

                if row == 0:
                    if APRON:
                        rect(6, y_body + 1, 9, 17, APRON)
                        p(6, 17, APRON_D); p(9, 17, APRON_D)
                        # Cute little contrasting patchwork stitch square!
                        p(8, 15, (112, 134, 152, 255))
                    if has_satchel:
                        p(5, y_body, (124, 78, 44, 255))
                        p(6, y_body + 1, (152, 98, 54, 255))
                        p(9, 16, (176, 122, 62, 255))
                        # Shiny colorful buttons peeking from loot pouch!
                        p(10, 16, (236, 86, 78, 255)); p(10, 17, (88, 184, 232, 255))
                    if has_vials:
                        # Glowing emerald & warm amber alchemy flasks on belt!
                        p(5, 16, (64, 234, 126, 255)); p(6, 17, (132, 254, 172, 255))
                        p(9, 16, (246, 174, 48, 255)); p(10, 17, (254, 224, 96, 255))
                    if cape_rgb:
                        rect(4, y_body, 11, y_body + 1, CAPE_B)
                        p(5, y_body, CAPE_L); p(10, y_body + 1, CAPE_D)
                        p(7, y_body, TRIM); p(8, y_body, TRIM)
                    if NECK:
                        rect(6, y_body, 9, y_body, NECK)
                else:
                    if cape_rgb:
                        rect(4, y_body, 11, 16, CAPE_B)
                        rect(5, y_body, 7, 15, CAPE_L)
                        rect(9, y_body + 1, 11, 16, CAPE_D)
                    elif head_style == 'hood':
                        rect(5, y_body, 10, y_body + 1, H_D)

                # Short nimble legs & boots/green toes planted at y=18
                if col == 0:
                    p(5, 17, BOOT_B); p(6, 17, BOOT_L); p(5, 18, BOOT_D); p(6, 18, BOOT_B)
                    p(9, 17, BOOT_D); p(10, 17, BOOT_D)
                elif col == 1:
                    p(5, 17, BOOT_L); p(6, 17, BOOT_B); p(5, 18, BOOT_D); p(6, 18, BOOT_B)
                    p(9, 17, BOOT_B); p(10, 17, BOOT_D); p(9, 18, BOOT_B); p(10, 18, BOOT_D)
                else:
                    p(5, 17, BOOT_D); p(6, 17, BOOT_D)
                    p(9, 17, BOOT_L); p(10, 17, BOOT_B); p(9, 18, BOOT_B); p(10, 18, BOOT_D)

            else:  # Side views (Left = row 1, Right = row 2 via flip_x)
                rect(5, y_body, 10, 16, T_B)
                rect(5, y_body, 7, 16, T_L)
                rect(9, y_body, 10, 16, T_D)
                rect(5, 16, 10, 16, (82, 54, 36, 255))
                p(6, 16, TRIM)
                if APRON:
                    rect(5, y_body + 1, 7, 17, APRON)
                if cape_rgb:
                    rect(5, y_body, 10, y_body + 1, CAPE_B)
                    p(6, y_body, CAPE_L); p(10, y_body + 1, CAPE_D)
                if has_vials:
                    p(6, 16, (64, 234, 126, 255)); p(8, 16, (246, 174, 48, 255))
                if has_satchel:
                    p(9, 16, (164, 108, 56, 255)); p(10, 16, (236, 86, 78, 255))

                arm_x = 6 if col == 0 else (7 if col == 1 else 8)
                p(arm_x, 15, T_L); p(arm_x, 16, S_B)

                if col == 0:
                    p(5, 17, BOOT_L); p(5, 18, BOOT_B); p(6, 18, BOOT_D)
                    p(9, 17, BOOT_D); p(10, 18, BOOT_D)
                elif col == 1:
                    p(6, 17, BOOT_L); p(7, 17, BOOT_B); p(8, 17, BOOT_D)
                    p(6, 18, BOOT_B); p(7, 18, BOOT_B); p(8, 18, BOOT_D)
                else:
                    p(4, 18, BOOT_B); p(5, 17, BOOT_B)
                    p(8, 17, BOOT_L); p(9, 18, BOOT_B); p(10, 18, BOOT_D)

            # ------------------------------------------------------------------
            # 2. GREEN GOBLIN HEAD, LONG POINTED EARS, NOSE & CHEEKY FANG GRIN
            # ------------------------------------------------------------------
            if row == 0:  # Facing down
                rect(4, y_head + 1, 11, y_head + 6, S_B)
                rect(5, y_head + 0, 10, y_head + 3, S_L)
                rect(5, y_head + 7, 10, y_head + 7, S_B)
                p(4, y_head + 6, S_D); p(11, y_head + 6, S_D)

                # Long pointed goblin ears flaring outward & slightly upward!
                p(3, y_head + 3, S_B); p(2, y_head + 2, S_L); p(1, y_head + 2, S_L)
                p(3, y_head + 4, EAR_IN); p(2, y_head + 3, S_D)
                p(12, y_head + 3, S_B); p(13, y_head + 2, S_L); p(14, y_head + 2, S_L)
                p(12, y_head + 4, EAR_IN); p(13, y_head + 3, S_D)
                if has_earring:
                    p(2, y_head + 4, GOLD)

                # Big bright mischievous goblin eyes!
                p(5, y_head + 3, EYE_GLINT); p(6, y_head + 3, PUPIL)
                p(5, y_head + 4, EYE_B);     p(6, y_head + 4, PUPIL)
                p(9, y_head + 3, PUPIL);     p(10, y_head + 3, EYE_GLINT)
                p(9, y_head + 4, PUPIL);     p(10, y_head + 4, EYE_B)

                # Prominent rosy-olive goblin nose + cheeky grin with tiny white fang!
                p(7, y_head + 4, NOSE_HI); p(8, y_head + 4, NOSE_HI)
                p(7, y_head + 5, NOSE_D);  p(8, y_head + 5, NOSE_HI)
                p(6, y_head + 6, GRIN); p(7, y_head + 6, GRIN); p(8, y_head + 6, GRIN); p(9, y_head + 6, FANG)

                if has_spectacles:
                    SPEC = (242, 210, 102, 255)
                    p(4, y_head + 3, SPEC); p(7, y_head + 3, SPEC)
                    p(8, y_head + 3, SPEC); p(11, y_head + 3, SPEC)

            elif row in (1, 2):  # Side profile (Left, or Right via flip_x)
                rect(4, y_head + 1, 10, y_head + 6, S_B)
                rect(5, y_head + 0, 9, y_head + 3, S_L)
                rect(9, y_head + 2, 10, y_head + 6, S_D)
                rect(5, y_head + 7, 9, y_head + 7, S_B)
                # Cute hooked/button goblin nose poking forward!
                p(3, y_head + 4, NOSE_HI); p(3, y_head + 5, NOSE_D)
                p(4, y_head + 6, GRIN); p(5, y_head + 6, FANG)
                # Expressive side eye
                p(4, y_head + 3, PUPIL); p(5, y_head + 3, EYE_GLINT)
                p(4, y_head + 4, PUPIL); p(5, y_head + 4, EYE_B)
                # Long swept-back pointed goblin ear!
                p(9, y_head + 3, S_B); p(10, y_head + 3, S_L)
                p(11, y_head + 2, S_L); p(12, y_head + 2, S_L); p(13, y_head + 2, S_L)
                p(9, y_head + 4, EAR_IN); p(10, y_head + 4, S_D); p(11, y_head + 3, S_D)
                if has_earring:
                    p(11, y_head + 4, GOLD)

            else:  # Facing up (back of goblin head + flaring pointed ears!)
                rect(4, y_head + 1, 11, y_head + 7, S_B)
                rect(5, y_head + 0, 10, y_head + 4, S_L)
                rect(10, y_head + 2, 11, y_head + 7, S_D)
                # Long pointed goblin ears clearly visible from behind
                p(3, y_head + 3, S_B); p(2, y_head + 2, S_L); p(1, y_head + 2, S_L); p(3, y_head + 4, S_D)
                p(12, y_head + 3, S_B); p(13, y_head + 2, S_L); p(14, y_head + 2, S_L); p(12, y_head + 4, S_D)
                if has_earring:
                    p(2, y_head + 4, GOLD)

            # ------------------------------------------------------------------
            # 3. GOBLIN HEADGEAR / WILD HAIR / GOGGLES / HOOD / POT-HELM
            # ------------------------------------------------------------------
            if head_style == 'goggles':
                BRASS = (224, 178, 76, 255)
                BRASS_D = (146, 102, 42, 255)
                LENS = (176, 242, 248, 255)
                STRAP = (88, 54, 36, 255)
                if row == 0:
                    rect(4, y_head + 1, 11, y_head + 1, STRAP)
                    p(5, y_head + 0, BRASS); p(6, y_head + 0, BRASS)
                    p(9, y_head + 0, BRASS); p(10, y_head + 0, BRASS)
                    p(5, y_head + 1, BRASS); p(6, y_head + 1, LENS); p(7, y_head + 1, BRASS_D)
                    p(8, y_head + 1, BRASS_D); p(9, y_head + 1, LENS); p(10, y_head + 1, BRASS)
                elif row in (1, 2):
                    rect(4, y_head + 1, 10, y_head + 1, STRAP)
                    p(4, y_head + 0, BRASS); p(5, y_head + 0, BRASS)
                    p(4, y_head + 1, BRASS); p(5, y_head + 1, LENS); p(6, y_head + 1, BRASS_D)
                else:
                    rect(4, y_head + 1, 11, y_head + 1, STRAP)

            elif head_style == 'hood':
                # Stitched patchwork scout hood with long ears poking straight out!
                rect(5, y_head - 2, 10, y_head - 1, H_L)
                p(9, y_head - 2, H_B); p(10, y_head - 2, H_D)
                rect(4, y_head + 0, 11, y_head + 1, H_B)
                p(5, y_head + 0, H_L); p(6, y_head + 0, H_L); p(7, y_head - 1, TRIM)  # stitch!
                if row == 0:
                    p(4, y_head + 2, H_D); p(11, y_head + 2, H_D)
                    p(4, y_head + 5, H_D); p(11, y_head + 5, H_D)
                    p(4, y_head + 6, H_D); p(11, y_head + 6, H_D)
                elif row in (1, 2):
                    rect(7, y_head + 0, 11, y_head + 6, H_B)
                    rect(9, y_head + 1, 11, y_head + 6, H_D)
                    p(11, y_head + 0, H_D)
                    # Re-draw sweeping ear cleanly poking out through the hood!
                    p(9, y_head + 3, S_B); p(10, y_head + 3, S_L)
                    p(11, y_head + 2, S_L); p(12, y_head + 2, S_L); p(13, y_head + 2, S_L)
                    p(9, y_head + 4, EAR_IN); p(10, y_head + 4, S_D)
                else:
                    rect(4, y_head + 0, 11, y_head + 7, H_B)
                    rect(5, y_head + 0, 8, y_head + 4, H_L)
                    rect(10, y_head + 1, 11, y_head + 7, H_D)

            elif head_style == 'wild_hair':
                # Tousled spiky wild goblin hair tufts!
                p(5, y_head - 2, H_L); p(7, y_head - 2, H_B); p(9, y_head - 2, H_L); p(11, y_head - 1, H_D)
                rect(4, y_head - 1, 11, y_head + 1, H_B)
                p(5, y_head - 1, H_L); p(6, y_head - 1, H_L); p(9, y_head - 1, H_L)
                p(4, y_head + 1, H_D); p(11, y_head + 1, H_D)
                if row == 0:
                    p(6, y_head + 2, H_D); p(9, y_head + 2, H_D)
                elif row in (1, 2):
                    rect(8, y_head + 0, 11, y_head + 3, H_B)
                    p(11, y_head - 1, H_D); p(11, y_head + 1, H_D)
                else:
                    rect(4, y_head + 0, 11, y_head + 4, H_B)
                    rect(5, y_head + 0, 8, y_head + 2, H_L)
                    rect(10, y_head + 1, 11, y_head + 4, H_D)

            elif head_style == 'bandana':
                # Knotted scrappy patchwork cook/pirate bandana!
                rect(5, y_head - 1, 10, y_head + 0, H_L)
                rect(4, y_head + 0, 11, y_head + 1, H_B)
                p(5, y_head + 0, H_L); p(8, y_head + 0, TRIM)  # cute patch stitch!
                p(10, y_head + 1, H_D); p(11, y_head + 1, H_D)
                if row == 0:
                    # Little knotted bandana tail peeking by left ear
                    p(3, y_head + 1, H_D)
                elif row in (1, 2):
                    rect(4, y_head + 0, 10, y_head + 1, H_B)
                    p(11, y_head + 1, H_B); p(12, y_head + 1, H_D); p(12, y_head + 2, H_D)
                else:
                    rect(4, y_head + 0, 11, y_head + 3, H_B)
                    p(7, y_head + 3, H_D); p(9, y_head + 4, H_B); p(8, y_head + 4, H_D)

            elif head_style == 'pot_helm':
                # Crooked salvaged iron/copper cooking pot worn as a helmet!
                rect(5, y_head - 2, 10, y_head - 1, H_L)
                rect(4, y_head - 1, 11, y_head + 1, H_B)
                p(5, y_head - 1, H_L); p(6, y_head - 1, H_L); p(10, y_head + 0, H_D); p(11, y_head + 0, H_D)
                rect(3, y_head + 1, 12, y_head + 1, H_D)  # pot rim!
                p(12, y_head + 0, TRIM)  # little brass pot handle loop!

            elif head_style == 'elder_tufts':
                # Balding sage elder crown with wispy silver-white side/back tufts!
                if row == 0:
                    p(4, y_head + 1, H_L); p(3, y_head + 1, H_B)
                    p(11, y_head + 1, H_L); p(12, y_head + 1, H_B)
                elif row in (1, 2):
                    p(8, y_head + 1, H_L); p(9, y_head + 1, H_B); p(10, y_head + 1, H_L)
                    p(9, y_head + 2, H_B); p(10, y_head + 2, H_D)
                else:
                    rect(4, y_head + 2, 11, y_head + 3, H_B)
                    p(5, y_head + 2, H_L); p(8, y_head + 2, H_L)

            cell = add_1px_outline(cell, OUT)
            out.alpha_composite(cell, (col * 16, row * 20))

    return out


def make_goblin_action_sheet(walk_sheet, action_kind):
    """Builds a 96x128 (3 cols x 4 rows of 32x32) custom Goblin work-action sheet:
      - 'wrench'  : Cog turning an oversized iron wrench with golden sparks
      - 'flask'   : Fizz holding a bubbling emerald alchemy flask + rising bubbles
      - 'skillet' : Skillet cooking with a heavy iron frying pan + steam
      - 'lantern' : Pippin holding up a warm brass salvage lantern
      - 'hammer'  : Clank pounding metal with a heavy forging hammer + orange sparks
      - 'fish'    : Twig casting a crooked salvage fishing pole
    """
    out = Image.new('RGBA', (96, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    OUT = (34, 24, 28, 255)

    for row in range(4):
        for col in range(3):
            ox, oy = col * 32, row * 32
            src_col = 1 if col == 0 else (0 if col == 1 else 2)
            cell = walk_sheet.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20))
            bob = 1 if col == 1 else 0
            bx, by = ox + 8, oy + 6 + bob
            out.alpha_composite(cell, (bx, by))
            shift = 0 if col == 0 else (1 if col == 1 else -1)

            if action_kind == 'wrench':
                STEEL = (192, 206, 218, 255)
                STEEL_D = (118, 132, 148, 255)
                SPARK = (254, 224, 96, 255)
                if row == 1:
                    wx, wy = bx - 3, by + 12 + shift * 2
                    d.line([(bx + 4, by + 15), (wx, wy)], fill=OUT, width=3)
                    d.line([(bx + 4, by + 15), (wx, wy)], fill=STEEL)
                    d.rectangle([wx - 2, wy - 1, wx, wy + 1], fill=STEEL_D, outline=OUT)
                else:
                    wx, wy = bx + 16, by + 12 + shift * 2
                    d.line([(bx + 11, by + 15), (wx, wy)], fill=OUT, width=3)
                    d.line([(bx + 11, by + 15), (wx, wy)], fill=STEEL)
                    d.rectangle([wx, wy - 1, wx + 2, wy + 1], fill=STEEL_D, outline=OUT)
                if col == 2:
                    d.point((wx - 1, wy - 3), fill=SPARK)
                    d.point((wx + 2, wy - 2), fill=(255, 250, 204, 255))

            elif action_kind == 'flask':
                GLASS = (212, 248, 228, 255)
                BREW = (64, 228, 118, 255)
                BUB = (176, 255, 198, 255)
                fx = bx + 13 if row in (0, 2, 3) else bx - 2
                fy = by + 13 + shift
                d.rectangle([fx - 2, fy, fx + 2, fy + 4], fill=BREW, outline=OUT)
                d.rectangle([fx - 1, fy - 2, fx + 1, fy], fill=GLASS, outline=OUT)
                d.point((fx - 1, fy + 1), fill=BUB)
                d.point((fx - 1 + col, fy - 4 - col), fill=BUB)
                d.point((fx + 2 - col, fy - 6), fill=BREW)

            elif action_kind == 'skillet':
                IRON = (76, 80, 92, 255)
                IRON_L = (128, 134, 148, 255)
                STEAM = (248, 244, 224, 220)
                if row == 1:
                    px_c, py_c = bx - 2, by + 14 + shift
                    d.line([(bx + 4, by + 15), (px_c + 1, py_c)], fill=OUT, width=3)
                    d.line([(bx + 4, by + 15), (px_c + 1, py_c)], fill=IRON_L)
                    d.ellipse([px_c - 3, py_c - 2, px_c + 2, py_c + 2], fill=IRON, outline=OUT)
                    d.point((px_c - 1, py_c - 1), fill=IRON_L)
                else:
                    px_c, py_c = bx + 15, by + 14 + shift
                    d.line([(bx + 10, by + 15), (px_c - 1, py_c)], fill=OUT, width=3)
                    d.line([(bx + 10, by + 15), (px_c - 1, py_c)], fill=IRON_L)
                    d.ellipse([px_c - 2, py_c - 2, px_c + 3, py_c + 2], fill=IRON, outline=OUT)
                    d.point((px_c, py_c - 1), fill=IRON_L)
                if col != 0:
                    d.point((px_c, py_c - 4 - col), fill=STEAM)
                    d.point((px_c + 1, py_c - 3), fill=(254, 212, 102, 255))

            elif action_kind == 'lantern':
                BRASS = (186, 138, 62, 255)
                FLAME = (254, 224, 108, 255)
                HALO = (254, 204, 86, 95)
                lx = bx + 14 if row in (0, 2, 3) else bx - 3
                ly = by + 13 + (1 if col == 1 else 0)
                d.ellipse([lx - 3, ly - 2, lx + 3, ly + 4], fill=HALO)
                d.line([(lx, ly - 3), (lx, ly - 2)], fill=OUT)
                d.rectangle([lx - 1, ly - 1, lx + 1, ly + 3], fill=FLAME, outline=OUT)
                d.line([(lx - 1, ly - 1), (lx + 1, ly - 1)], fill=BRASS)
                d.line([(lx - 1, ly + 3), (lx + 1, ly + 3)], fill=BRASS)
                d.point((lx, ly + 1), fill=(255, 254, 236, 255))

            elif action_kind == 'hammer':
                HANDLE = (158, 100, 52, 255)
                IRON = (164, 176, 192, 255)
                SPARK = (254, 176, 56, 255)
                if row == 1:
                    hx, hy = bx - 3, by + 11 + shift * 2
                    d.line([(bx + 4, by + 15), (hx, hy)], fill=OUT, width=3)
                    d.line([(bx + 4, by + 15), (hx, hy)], fill=HANDLE)
                    d.rectangle([hx - 2, hy - 2, hx + 1, hy + 1], fill=IRON, outline=OUT)
                else:
                    hx, hy = bx + 16, by + 11 + shift * 2
                    d.line([(bx + 11, by + 15), (hx, hy)], fill=OUT, width=3)
                    d.line([(bx + 11, by + 15), (hx, hy)], fill=HANDLE)
                    d.rectangle([hx - 1, hy - 2, hx + 2, hy + 1], fill=IRON, outline=OUT)
                if col == 2:
                    d.point((hx, hy - 4), fill=(255, 246, 184, 255))
                    d.point((hx + (2 if row != 1 else -2), hy - 3), fill=SPARK)

            elif action_kind == 'fish':
                ROD = (186, 134, 72, 255)
                dip = 0 if col == 0 else (2 if col == 1 else -2)
                if row == 0:
                    d.line([(bx + 11, by + 14), (bx + 15, by + 23 + max(0, dip))], fill=OUT, width=3)
                    d.line([(bx + 11, by + 14), (bx + 15, by + 23 + max(0, dip))], fill=ROD)
                elif row == 1:
                    d.line([(bx + 3, by + 14), (ox + 1, by + 8 + dip)], fill=OUT, width=3)
                    d.line([(bx + 3, by + 14), (ox + 1, by + 8 + dip)], fill=ROD)
                elif row == 2:
                    d.line([(bx + 12, by + 14), (ox + 30, by + 8 + dip)], fill=OUT, width=3)
                    d.line([(bx + 12, by + 14), (ox + 30, by + 8 + dip)], fill=ROD)
                else:
                    d.line([(bx + 12, by + 12), (bx + 15, oy + 2 + max(0, dip))], fill=OUT, width=3)
                    d.line([(bx + 12, by + 12), (bx + 15, oy + 2 + max(0, dip))], fill=ROD)

    return out


def make_pack_boar_sheet():
    """Builds a 72x96 (3 cols x 4 rows of 24x24) volumetric 5-tone Scruffy Pack-Boar
    sheet (col 0 = idle, cols 1-2 = 4-hoof animated trot matching VillageHorse.qml)."""
    out = Image.new('RGBA', (72, 96), (0, 0, 0, 0))
    OUT = (32, 22, 24, 255)
    B_SH, B_D, B_B, B_L, B_HI = (68, 42, 28, 255), (102, 66, 44, 255), (138, 94, 62, 255), (176, 126, 84, 255), (208, 158, 110, 255)
    MANE = (54, 34, 24, 255)
    SNOUT, SNOUT_D = (186, 134, 114, 255), (124, 82, 68, 255)
    TUSK = (252, 246, 226, 255)
    HOOF = (46, 36, 36, 255)
    BAG1, BAG2, BAG3 = (196, 72, 54, 255), (228, 184, 72, 255), (74, 142, 96, 255)
    EYE = (26, 20, 22, 255)

    for row in range(4):
        for col in range(3):
            cell = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
            px = cell.load()
            bob = 1 if col == 1 else 0
            flip_x = (row == 2)

            def p(x, y, c):
                xx = 23 - x if flip_x else x
                if 1 <= xx <= 22 and 1 <= y <= 22:
                    px[xx, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            if row in (1, 2):  # Side trotting profile
                rect(6, 10 + bob, 17, 16 + bob, B_B)
                rect(7, 9 + bob, 16, 12 + bob, B_L)
                p(8, 10 + bob, B_HI); p(9, 10 + bob, B_HI)
                rect(7, 15 + bob, 17, 16 + bob, B_D)
                rect(8, 16 + bob, 16, 16 + bob, B_SH)
                rect(8, 8 + bob, 14, 9 + bob, MANE)  # bristly spine mane
                # Quilted patchwork goblin saddlebag with brass clasp
                rect(10, 10 + bob, 15, 14 + bob, BAG1)
                rect(11, 11 + bob, 14, 13 + bob, BAG2)
                p(12, 12 + bob, BAG3); p(13, 12 + bob, BAG3)
                # Sculpted boar head, ear, snout & gleaming upward curved tusk
                rect(4, 10 + bob, 8, 15 + bob, B_B)
                rect(5, 10 + bob, 7, 12 + bob, B_L)
                p(7, 8 + bob, B_L); p(8, 8 + bob, MANE)
                p(3, 13 + bob, SNOUT); p(3, 14 + bob, SNOUT_D)
                p(4, 14 + bob, TUSK); p(3, 12 + bob, TUSK)
                p(6, 11 + bob, EYE)
                p(18, 11 + bob, B_D); p(19, 12 + bob, MANE)
                if col == 0:
                    p(6, 17, B_B); p(6, 18, HOOF); p(8, 17, B_D); p(8, 18, HOOF)
                    p(14, 17, B_D); p(14, 18, HOOF); p(16, 17, B_B); p(16, 18, HOOF)
                elif col == 1:
                    p(5, 17, B_L); p(5, 18, HOOF); p(8, 17, B_D)
                    p(13, 17, B_D); p(13, 18, HOOF); p(16, 17, B_B); p(17, 18, HOOF)
                else:
                    p(7, 17, B_L); p(7, 18, HOOF); p(9, 17, B_D); p(9, 18, HOOF)
                    p(14, 17, B_B); p(14, 18, HOOF); p(16, 17, B_D)

            elif row == 0:  # Front view
                rect(8, 9 + bob, 15, 16 + bob, B_B)
                rect(9, 8 + bob, 14, 9 + bob, MANE)
                rect(9, 10 + bob, 14, 13 + bob, B_L); p(10, 10 + bob, B_HI); p(11, 10 + bob, B_HI)
                rect(9, 15 + bob, 14, 16 + bob, B_D)
                p(8, 8 + bob, B_L); p(15, 8 + bob, B_L)
                p(8, 12 + bob, BAG1); p(15, 12 + bob, BAG1)
                p(8, 13 + bob, BAG2); p(15, 13 + bob, BAG2)
                p(9, 11 + bob, EYE); p(14, 11 + bob, EYE)
                rect(10, 13 + bob, 13, 14 + bob, SNOUT); p(11, 14 + bob, SNOUT_D); p(12, 14 + bob, SNOUT_D)
                p(9, 13 + bob, TUSK); p(14, 13 + bob, TUSK); p(9, 12 + bob, TUSK); p(14, 12 + bob, TUSK)
                p(9, 17 + (0 if col != 1 else -1), B_D); p(9, 18 + (0 if col != 1 else -1), HOOF)
                p(14, 17 + (0 if col != 2 else -1), B_D); p(14, 18 + (0 if col != 2 else -1), HOOF)

            else:  # Back view
                rect(8, 9 + bob, 15, 16 + bob, B_B)
                rect(9, 8 + bob, 14, 9 + bob, MANE)
                rect(8, 10 + bob, 15, 13 + bob, BAG1)
                rect(10, 11 + bob, 13, 12 + bob, BAG2)
                rect(9, 15 + bob, 14, 16 + bob, B_SH)
                tx = 11 + (0 if col == 0 else (-1 if col == 1 else 1))
                p(tx, 14 + bob, MANE); p(tx + 1, 14 + bob, B_D)
                p(9, 17 + (0 if col != 1 else -1), HOOF); p(14, 17 + (0 if col != 2 else -1), HOOF)

            cell = add_1px_outline(cell, OUT)
            out.alpha_composite(cell, (col * 24, row * 24))
    return out


def make_cave_bat_sheet():
    """Builds a 48x80 (3 cols x 4 rows of 16x20 — EXACT VillageWildlife.qml format!)
    4-directional swooping Glitter-Winged Cave-Bat sheet with ZERO frame doubling!"""
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    OUT = (28, 20, 34, 255)
    W_D, W_B, W_L = (58, 48, 82, 255), (94, 80, 128, 255), (144, 126, 182, 255)
    EYE = (254, 210, 68, 255)
    GOLD = (248, 214, 84, 255)

    for row in range(4):
        for col in range(3):
            cell = Image.new('RGBA', (16, 20), (0, 0, 0, 0))
            px = cell.load()
            flip_x = (row == 2)

            def p(x, y, c):
                xx = 15 - x if flip_x else x
                if 1 <= xx <= 14 and 1 <= y <= 18:
                    px[xx, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            if row in (0, 3):  # Down / Up flight
                rect(6, 7, 9, 12, W_B)
                p(7, 7, W_L); p(8, 7, W_L)
                p(6, 5, W_L); p(6, 6, W_B); p(9, 5, W_L); p(9, 6, W_B)  # pointed bat ears
                if row == 0:
                    p(7, 8, EYE); p(8, 8, EYE)
                p(7, 13, GOLD); p(8, 13, GOLD)  # shiny gold button!
                if col == 0:  # tucked glide
                    rect(4, 8, 5, 11, W_B); p(4, 12, W_D)
                    rect(10, 8, 11, 11, W_B); p(11, 12, W_D)
                elif col == 1:  # high scalloped wing upstroke!
                    for dx in range(1, 6):
                        wy = 8 - (dx // 2)
                        p(6 - dx, wy, W_L); p(6 - dx, wy + 1, W_B)
                        if dx % 2 == 1: p(6 - dx, wy + 2, W_D)
                        p(9 + dx, wy, W_L); p(9 + dx, wy + 1, W_B)
                        if dx % 2 == 1: p(9 + dx, wy + 2, W_D)
                else:  # swept-down wing beat!
                    for dx in range(1, 5):
                        wy = 8 + (dx // 2)
                        p(6 - dx, wy, W_L); p(6 - dx, wy + 1, W_B); p(6 - dx, wy + 2, W_D)
                        p(9 + dx, wy, W_L); p(9 + dx, wy + 1, W_B); p(9 + dx, wy + 2, W_D)

            else:  # Side profile swooping Left (or Right mirrored!)
                rect(5, 8, 10, 11, W_B)
                p(5, 7, W_L); p(6, 6, W_L); p(6, 7, W_B)  # pointy ear
                p(5, 9, EYE)
                p(8, 12, GOLD); p(9, 12, GOLD)
                if col == 0:
                    rect(7, 8, 11, 11, W_D); p(8, 8, W_L)
                elif col == 1:
                    rect(7, 5, 11, 8, W_B); rect(8, 4, 11, 6, W_L); p(12, 6, W_D)
                else:
                    rect(7, 10, 11, 14, W_B); p(8, 14, W_D); p(10, 14, W_D)

            cell = add_1px_outline(cell, OUT)
            out.alpha_composite(cell, (col * 16, row * 20))
    return out


def build_all_goblin_characters():
    """Generates all 16 child-sized Goblin villagers, 6 work-action sheets,
    and 2 companion critter sheets into app/assets/."""
    os.makedirs(OUT_DIR, exist_ok=True)

    specs = {
        'goblin_cog': dict(
            skin_rgb=(128, 166, 84), eye_rgb=(234, 164, 48),
            head_style='goggles', tunic_rgb=(132, 94, 58), trim_rgb=(218, 174, 76),
            boot_rgb=(112, 74, 46), has_earring=True,
        ),
        'goblin_pippin': dict(
            skin_rgb=(142, 184, 96), eye_rgb=(242, 174, 52),
            head_style='hood', head_rgb=(128, 92, 62),
            tunic_rgb=(104, 138, 72), trim_rgb=(212, 172, 82),
            boot_rgb=(98, 128, 66), has_satchel=True,
        ),
        'goblin_fizz': dict(
            skin_rgb=(98, 146, 68), eye_rgb=(244, 186, 54),
            head_style='wild_hair', head_rgb=(54, 58, 48),
            tunic_rgb=(112, 84, 62), trim_rgb=(214, 174, 78),
            apron_rgb=(156, 124, 96), has_vials=True,
        ),
        'goblin_skillet': dict(
            skin_rgb=(134, 178, 98), eye_rgb=(118, 212, 92),
            head_style='bandana', head_rgb=(204, 68, 56),
            tunic_rgb=(118, 96, 76), trim_rgb=(224, 198, 134),
            apron_rgb=(236, 224, 196),
        ),
        'goblin_grumble': dict(
            skin_rgb=(122, 158, 94), eye_rgb=(236, 188, 64),
            head_style='elder_tufts', head_rgb=(224, 226, 218),
            tunic_rgb=(104, 78, 108), trim_rgb=(234, 198, 92),
            cape_rgb=(118, 86, 72), has_spectacles=True,
        ),
        'goblin_clank': dict(
            skin_rgb=(116, 156, 78), eye_rgb=(238, 148, 52),
            head_style='pot_helm', head_rgb=(124, 134, 148),
            tunic_rgb=(94, 74, 62), trim_rgb=(218, 168, 72),
            apron_rgb=(124, 86, 58), boot_rgb=(78, 56, 44),
        ),
        'goblin_twig': dict(
            skin_rgb=(138, 176, 88), eye_rgb=(232, 178, 56),
            head_style='hood', head_rgb=(82, 124, 78),
            tunic_rgb=(88, 114, 92), trim_rgb=(204, 174, 96),
            boot_rgb=(92, 68, 48),
        ),
        'goblin_spark': dict(
            skin_rgb=(124, 162, 82), eye_rgb=(248, 198, 64),
            head_style='goggles', tunic_rgb=(162, 112, 58), trim_rgb=(234, 194, 82),
            boot_rgb=(104, 70, 44), has_satchel=True,
        ),
        'goblin_brine': dict(
            skin_rgb=(112, 162, 108), eye_rgb=(238, 192, 68),
            head_style='bandana', head_rgb=(68, 144, 148),
            tunic_rgb=(96, 118, 86), trim_rgb=(218, 192, 108),
            apron_rgb=(214, 198, 166), has_vials=True,
        ),
        'goblin_nib': dict(
            skin_rgb=(132, 170, 94), eye_rgb=(236, 176, 58),
            head_style='wild_hair', head_rgb=(146, 78, 48),
            tunic_rgb=(82, 88, 122), trim_rgb=(228, 196, 98),
            has_spectacles=True, has_satchel=True,
        ),
        'goblin_rattle': dict(
            skin_rgb=(118, 158, 84), eye_rgb=(242, 162, 54),
            head_style='wild_hair', head_rgb=(64, 58, 62),
            tunic_rgb=(126, 88, 54), trim_rgb=(218, 174, 76),
            boot_rgb=(94, 64, 42), has_earring=True,
        ),
        'goblin_mossy': dict(
            skin_rgb=(102, 152, 74), eye_rgb=(224, 186, 58),
            head_style='hood', head_rgb=(156, 94, 58),
            tunic_rgb=(88, 128, 76), trim_rgb=(216, 188, 96),
        ),
        'goblin_kettle': dict(
            skin_rgb=(146, 184, 86), eye_rgb=(236, 166, 54),
            head_style='pot_helm', head_rgb=(176, 114, 68),
            tunic_rgb=(132, 92, 62), trim_rgb=(234, 196, 104),
            apron_rgb=(238, 226, 198), neckerchief_rgb=(206, 66, 58),
        ),
        'goblin_jinx': dict(
            skin_rgb=(108, 156, 104), eye_rgb=(246, 204, 62),
            head_style='wild_hair', head_rgb=(48, 46, 58),
            tunic_rgb=(68, 74, 98), trim_rgb=(228, 186, 82),
            cape_rgb=(58, 66, 92), boot_rgb=(68, 54, 48), has_earring=True,
        ),
        'goblin_crumb': dict(
            skin_rgb=(136, 176, 96), eye_rgb=(106, 204, 114),
            head_style='bandana', head_rgb=(212, 162, 62),
            tunic_rgb=(128, 86, 94), trim_rgb=(236, 212, 134),
            apron_rgb=(224, 212, 186),
        ),
        'goblin_sprout': dict(
            skin_rgb=(152, 194, 98), eye_rgb=(244, 186, 58),
            head_style='hood', head_rgb=(162, 106, 62),
            tunic_rgb=(96, 142, 78), trim_rgb=(244, 212, 88),
            tiny_gob=True,
        ),
    }

    built = {}
    for name, kw in specs.items():
        sheet = make_goblin_sheet(**kw)
        sheet.save(os.path.join(OUT_DIR, f'{name}.png'))
        built[name] = sheet

    # ---- 6 CUSTOM 32x32 WORK-ACTION SHEETS ----
    make_goblin_action_sheet(built['goblin_cog'], 'wrench').save(
        os.path.join(OUT_DIR, 'goblin_cog_wrench.png')
    )
    make_goblin_action_sheet(built['goblin_fizz'], 'flask').save(
        os.path.join(OUT_DIR, 'goblin_fizz_flask.png')
    )
    make_goblin_action_sheet(built['goblin_skillet'], 'skillet').save(
        os.path.join(OUT_DIR, 'goblin_skillet_pan.png')
    )
    make_goblin_action_sheet(built['goblin_pippin'], 'lantern').save(
        os.path.join(OUT_DIR, 'goblin_pippin_lantern.png')
    )
    make_goblin_action_sheet(built['goblin_clank'], 'hammer').save(
        os.path.join(OUT_DIR, 'goblin_clank_hammer.png')
    )
    make_goblin_action_sheet(built['goblin_twig'], 'fish').save(
        os.path.join(OUT_DIR, 'goblin_twig_fish.png')
    )

    # ---- 2 COMPANION CRITTER SHEETS ----
    make_pack_boar_sheet().save(os.path.join(OUT_DIR, 'goblin_boar.png'))
    make_cave_bat_sheet().save(os.path.join(OUT_DIR, 'goblin_bat.png'))

    print('All 16 Goblin villagers, 6 craft-action sheets, Pack-Boar & Cave-Bat built!')


if __name__ == '__main__':
    build_all_goblin_characters()
