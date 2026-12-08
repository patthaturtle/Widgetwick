"""Builds all 16 Mycelin (Caplin) villagers — a child-sized woodland race blending
Monster Hunter Palico feline charm, Mushroom Folk living caps, and Small Green Goblin
ears & scrappy craftiness — plus 6 custom 32x32 craft-action spritesheets and 2 iconic
companion critter sheets (Dappled Moss-Snail & Glowing Lantern-Moth) in crisp Super
Retro World pixel art.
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


def _draw_cap(px, morph, row, y0, cap_rgb, spot_rgb, gill_rgb, flip_x=False, has_goggles=False):
    """Draws one of 6 sculpted living mushroom cap silhouettes inside a 16x20 cell.
    Anchored at child-sized proportions (crown stays well below adult human/elf height).
    """
    C_D, C_B, C_L = _ramp(cap_rgb)
    C_HI = (min(255, C_L[0] + 22), min(255, C_L[1] + 22), min(255, C_L[2] + 20), 255)
    SPOT = (*spot_rgb, 255)
    GILL = (*gill_rgb, 255)
    GILL_D = (max(0, gill_rgb[0] - 34), max(0, gill_rgb[1] - 32), max(0, gill_rgb[2] - 28), 255)

    def p(x, y, c):
        xx = 15 - x if flip_x else x
        if 1 <= xx <= 14 and 1 <= y <= 18:
            px[xx, y] = c

    def hline(x0, x1, y, c):
        for xx in range(x0, x1 + 1):
            p(xx, y, c)

    sx = -1 if row in (1, 2) else 0

    if morph == 'amanita':
        # Wide classic redcap toadstool dome with cream spots & pale gill rim
        hline(5 + sx, 10 + sx, y0 + 0, C_L)
        hline(3 + sx, 12 + sx, y0 + 1, C_B)
        hline(4 + sx, 8 + sx, y0 + 1, C_L)
        hline(2 + sx, 13 + sx, y0 + 2, C_B)
        hline(3 + sx, 6 + sx, y0 + 2, C_L)
        hline(11 + sx, 13 + sx, y0 + 2, C_D)
        hline(2 + sx, 13 + sx, y0 + 3, C_D)
        hline(3 + sx, 11 + sx, y0 + 3, C_B)
        hline(3 + sx, 12 + sx, y0 + 4, GILL)
        p(3 + sx, y0 + 4, GILL_D); p(12 + sx, y0 + 4, GILL_D)
        if row == 3:
            # Fuller overhanging cap on back view
            hline(2 + sx, 13 + sx, y0 + 4, C_D)
            hline(3 + sx, 12 + sx, y0 + 4, C_B)
            hline(3 + sx, 12 + sx, y0 + 5, C_D)
            hline(4 + sx, 11 + sx, y0 + 6, GILL_D)
        # Iconic cream spots!
        p(6 + sx, y0 + 0, SPOT); p(7 + sx, y0 + 0, SPOT)
        p(4 + sx, y0 + 2, SPOT); p(10 + sx, y0 + 1, SPOT); p(11 + sx, y0 + 2, SPOT)
        p(7 + sx, y0 + 2, SPOT)

    elif morph == 'mycena':
        # Luminous translucent glowing bell-cap
        hline(6 + sx, 9 + sx, y0 - 1, C_HI)
        hline(5 + sx, 10 + sx, y0 + 0, C_L)
        p(6 + sx, y0 + 0, C_HI); p(7 + sx, y0 + 0, C_HI)
        hline(4 + sx, 11 + sx, y0 + 1, C_B)
        hline(5 + sx, 8 + sx, y0 + 1, C_L)
        hline(3 + sx, 12 + sx, y0 + 2, C_B)
        hline(4 + sx, 7 + sx, y0 + 2, C_L)
        hline(11 + sx, 12 + sx, y0 + 2, C_D)
        hline(2 + sx, 13 + sx, y0 + 3, C_B)
        p(2 + sx, y0 + 3, C_L); p(12 + sx, y0 + 3, C_D); p(13 + sx, y0 + 3, C_D)
        hline(3 + sx, 12 + sx, y0 + 4, GILL)
        p(5 + sx, y0 + 4, C_HI); p(10 + sx, y0 + 4, GILL_D)
        if row == 3:
            hline(3 + sx, 12 + sx, y0 + 4, C_B)
            hline(3 + sx, 12 + sx, y0 + 5, C_D)
            hline(4 + sx, 11 + sx, y0 + 6, GILL)

    elif morph == 'chanterelle':
        # Flared wavy golden funnel-cap with pleated gill flutes
        p(3 + sx, y0 - 1, C_HI); p(4 + sx, y0 - 1, C_L)
        p(7 + sx, y0 - 1, C_HI); p(8 + sx, y0 - 1, C_L)
        p(11 + sx, y0 - 1, C_L); p(12 + sx, y0 - 1, C_B)
        hline(2 + sx, 13 + sx, y0 + 0, C_L)
        p(2 + sx, y0 + 0, C_HI); p(5 + sx, y0 + 0, C_HI); p(13 + sx, y0 + 0, C_B)
        hline(2 + sx, 13 + sx, y0 + 1, C_B)
        hline(3 + sx, 11 + sx, y0 + 1, C_L)
        for xx in range(3 + sx, 13 + sx):
            p(xx, y0 + 2, C_D if xx % 2 == 0 else C_L)
        hline(4 + sx, 11 + sx, y0 + 3, GILL)
        for xx in range(4 + sx, 12 + sx):
            if xx % 2 == 0:
                p(xx, y0 + 3, GILL_D)
        hline(4 + sx, 11 + sx, y0 + 4, GILL)
        if row == 3:
            hline(3 + sx, 12 + sx, y0 + 4, C_B)
            hline(4 + sx, 11 + sx, y0 + 5, C_D)
            hline(4 + sx, 11 + sx, y0 + 6, GILL_D)

    elif morph == 'morel':
        # Sculpted honeycomb-pitted warm-umber conical cap (kept strictly child-sized!)
        hline(6 + sx, 9 + sx, y0 - 1, C_L)
        hline(4 + sx, 11 + sx, y0 + 0, C_B)
        hline(4 + sx, 11 + sx, y0 + 1, C_B)
        hline(3 + sx, 12 + sx, y0 + 2, C_B)
        hline(3 + sx, 12 + sx, y0 + 3, C_D)
        hline(4 + sx, 11 + sx, y0 + 4, GILL_D)
        for yy in range(y0 - 1, y0 + 4):
            x_min = 6 + sx if yy == y0 - 1 else (4 + sx if yy <= y0 + 1 else 3 + sx)
            x_max = 9 + sx if yy == y0 - 1 else (11 + sx if yy <= y0 + 1 else 12 + sx)
            for xx in range(x_min, x_max + 1):
                if (xx + yy) % 2 == 0:
                    p(xx, yy, SPOT)
                elif xx <= 7 + sx and yy <= y0 + 1:
                    p(xx, yy, C_L)
        if row == 3:
            hline(3 + sx, 12 + sx, y0 + 4, C_D)
            hline(4 + sx, 11 + sx, y0 + 5, SPOT)
            hline(4 + sx, 11 + sx, y0 + 6, GILL_D)

    elif morph == 'puffball':
        # Plump bouncy ivory-cream dome with soft lilac blush & spore dots
        hline(5 + sx, 10 + sx, y0 + 0, C_HI)
        hline(4 + sx, 11 + sx, y0 + 1, C_L)
        p(5 + sx, y0 + 1, C_HI); p(6 + sx, y0 + 1, C_HI)
        hline(3 + sx, 12 + sx, y0 + 2, C_B)
        hline(4 + sx, 8 + sx, y0 + 2, C_L)
        hline(3 + sx, 12 + sx, y0 + 3, C_B)
        hline(10 + sx, 12 + sx, y0 + 3, C_D)
        hline(4 + sx, 11 + sx, y0 + 4, GILL)
        p(4 + sx, y0 + 4, GILL_D); p(11 + sx, y0 + 4, GILL_D)
        p(5 + sx, y0 + 2, SPOT); p(9 + sx, y0 + 1, SPOT); p(11 + sx, y0 + 2, SPOT)
        if row == 3:
            hline(3 + sx, 12 + sx, y0 + 4, C_B)
            hline(4 + sx, 11 + sx, y0 + 5, C_D)
            hline(4 + sx, 11 + sx, y0 + 6, GILL_D)

    elif morph == 'inkcap':
        # Sleek twilight-indigo bell with dark-violet scalloped inky rim (child-sized!)
        hline(6 + sx, 9 + sx, y0 - 1, C_L)
        hline(4 + sx, 11 + sx, y0 + 0, C_B)
        hline(5 + sx, 7 + sx, y0 + 0, C_L)
        hline(4 + sx, 11 + sx, y0 + 1, C_B)
        p(10 + sx, y0 + 1, C_D); p(11 + sx, y0 + 1, C_D)
        hline(3 + sx, 12 + sx, y0 + 2, C_B)
        p(4 + sx, y0 + 2, C_L); p(11 + sx, y0 + 2, C_D); p(12 + sx, y0 + 2, C_D)
        hline(3 + sx, 12 + sx, y0 + 3, SPOT)
        for xx in range(3 + sx, 13 + sx):
            p(xx, y0 + 4, SPOT if xx % 2 == 1 else GILL)
        if row == 3:
            hline(3 + sx, 12 + sx, y0 + 4, SPOT)
            hline(3 + sx, 12 + sx, y0 + 5, SPOT)
            hline(4 + sx, 11 + sx, y0 + 6, GILL_D)

    # Optional brass tinkerer goggles resting cleanly on the cap brow
    if has_goggles and row != 3:
        BRASS = (218, 172, 74, 255)
        BRASS_D = (146, 102, 42, 255)
        LENS = (176, 240, 246, 255)
        STRAP = (88, 54, 36, 255)
        gy = y0 + 3
        if row == 0:
            hline(3, 12, gy, STRAP)
            p(5, gy, BRASS); p(6, gy, LENS); p(7, gy, BRASS_D)
            p(8, gy, BRASS_D); p(9, gy, LENS); p(10, gy, BRASS)
            p(5, gy - 1, BRASS); p(6, gy - 1, BRASS)
            p(9, gy - 1, BRASS); p(10, gy - 1, BRASS)
        else:
            hline(4 + sx, 11 + sx, gy, STRAP)
            p(4 + sx, gy, BRASS); p(5 + sx, gy, LENS); p(6 + sx, gy, BRASS_D)
            p(4 + sx, gy - 1, BRASS); p(5 + sx, gy - 1, BRASS)


def make_mycelin_sheet(
    cap_morph='amanita',
    cap_rgb=(210, 56, 48),
    spot_rgb=(248, 238, 212),
    gill_rgb=(240, 224, 188),
    skin_rgb=(132, 168, 104),
    eye_rgb=(232, 168, 48),
    tunic_rgb=(134, 96, 62),
    trim_rgb=(218, 174, 84),
    boot_rgb=None,          # None = mossy barefoot paws, else leather boot RGB
    apron_rgb=None,
    neckerchief_rgb=None,
    leaf_cloak_rgb=None,
    has_goggles=False,
    has_vials=False,
    has_spectacles=False,
    has_satchel=False,
    tiny_sprout=False,      # Extra-tiny child sproutling (1px shorter still!)
):
    """Creates a crisp 48x80 (3 cols x 4 rows of 16x20) SRW-compatible Mycelin
    villager spritesheet with unmistakable child-sized stature, living mushroom cap,
    pointed horizontal goblin-cat ears, sparkling Palico feline eyes/muzzle, and
    an animated moss-tufted cat tail."""
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))

    OUT = (34, 24, 28, 255)
    S_D, S_B, S_L = _ramp(skin_rgb)
    EAR_IN = (min(255, S_L[0] + 22), min(255, S_L[1] + 6), min(255, S_L[2] + 10), 255)
    TUFT = (min(255, S_L[0] + 26), min(255, S_L[1] + 28), min(255, S_L[2] + 16), 255)
    BLUSH = (min(255, S_B[0] + 48), max(0, S_B[1] - 8), max(0, S_B[2] - 10), 255)
    MUZZLE = (min(255, S_L[0] + 24), min(255, S_L[1] + 24), min(255, S_L[2] + 14), 255)
    NOSE = (92, 74, 62, 255)  # soft warm cat-nose (never harsh black!)
    PAW_D = (max(0, S_D[0] - 20), max(0, S_D[1] - 18), max(0, S_D[2] - 16), 255)

    EYE_B = (*eye_rgb, 255)
    EYE_GLINT = (254, 254, 246, 255)  # crisp sparkling specular catchlight!
    PUPIL = (28, 22, 26, 255)

    T_D, T_B, T_L = _ramp(tunic_rgb)
    TRIM = (*trim_rgb, 255)
    APRON = (*apron_rgb, 255) if apron_rgb else None
    APRON_D = _ramp(apron_rgb)[0] if apron_rgb else None
    NECK = (*neckerchief_rgb, 255) if neckerchief_rgb else None
    NECK_D = _ramp(neckerchief_rgb)[0] if neckerchief_rgb else None
    CLOAK_D, CLOAK_B, CLOAK_L = _ramp(leaf_cloak_rgb) if leaf_cloak_rgb else (None, None, None)
    BOOT_D, BOOT_B, BOOT_L = _ramp(boot_rgb) if boot_rgb else (PAW_D, S_D, S_B)

    for row in range(4):
        for col in range(3):
            cell = _make_cell_canvas()
            px = cell.load()
            bob = 1 if col in (0, 2) else 0
            extra_y = 1 if tiny_sprout else 0
            # Lower head/cap anchor by +1px overall so ALL morphs stay unmistakably child-sized!
            y_head = 9 + bob + extra_y
            y_cap = 5 + bob + extra_y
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
            # 1. FLUFFY MOSS-TUFTED CAT TAIL (drawn behind body on front/side)
            # ------------------------------------------------------------------
            tail_wag = -1 if col == 0 else (0 if col == 1 else 1)
            if row == 0:
                p(12, 16 + (0 if col == 1 else -1), S_D)
                p(13, 15 + (0 if col == 2 else -1), S_B)
                p(13, 14 + (0 if col == 2 else -1), TUFT)
            elif row in (1, 2):
                p(10, 16, S_D)
                p(11, 16, S_B); p(12, 16, S_D)
                p(12, 15, S_B); p(13, 15 + min(0, tail_wag), S_L)
                p(13, 14 + tail_wag, TUFT); p(12, 14 + tail_wag, S_L)

            # ------------------------------------------------------------------
            # 2. COMPACT CHILD-SIZED BODY, PAWS & CLOTHING (y = 15..18)
            # ------------------------------------------------------------------
            y_body = 15
            if row in (0, 3):  # Front & Back
                rect(5, y_body, 10, 16, T_B)
                rect(5, y_body, 6, 16, T_L)
                rect(9, y_body, 10, 16, T_D)
                rect(5, 16, 10, 16, TRIM)

                # Short arms with little green mossy paws
                arm_l = 15 + (1 if col == 0 else 0)
                arm_r = 15 + (1 if col == 2 else 0)
                p(4, arm_l, T_L if leaf_cloak_rgb is None else CLOAK_B)
                p(4, arm_l + 1, S_L)
                p(11, arm_r, T_D if leaf_cloak_rgb is None else CLOAK_D)
                p(11, arm_r + 1, S_D)

                if row == 0:
                    if APRON:
                        rect(6, y_body, 9, 17, APRON)
                        p(6, 17, APRON_D); p(9, 17, APRON_D)
                    if has_satchel:
                        p(5, y_body, (124, 78, 44, 255))
                        p(6, y_body + 1, (152, 98, 54, 255))
                        p(9, 16, (176, 122, 62, 255)); p(10, 17, (132, 84, 44, 255))
                    if has_vials:
                        p(6, 16, (112, 242, 244, 255))
                        p(8, 16, (176, 254, 250, 255))
                        p(9, 16, (108, 224, 232, 255))
                    if leaf_cloak_rgb:
                        rect(4, y_body, 11, y_body + 1, CLOAK_B)
                        p(5, y_body, CLOAK_L); p(6, y_body, CLOAK_L)
                        p(10, y_body + 1, CLOAK_D); p(11, y_body + 1, CLOAK_D)
                        p(7, y_body, TRIM); p(8, y_body, TRIM)
                    if NECK:
                        rect(6, y_body, 9, y_body, NECK)
                        p(7, y_body + 1, NECK_D); p(8, y_body + 1, NECK)
                else:
                    if leaf_cloak_rgb:
                        rect(4, y_body, 11, 16, CLOAK_B)
                        rect(5, y_body, 7, 15, CLOAK_L)
                        rect(9, y_body + 1, 11, 16, CLOAK_D)
                    elif NECK:
                        rect(6, y_body, 9, y_body, NECK_D)

                # Short bouncy legs & boots / mossy paws (planted cleanly at y=18!)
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
                rect(5, 16, 10, 16, TRIM)
                if APRON:
                    rect(5, y_body, 7, 17, APRON)
                if leaf_cloak_rgb:
                    rect(5, y_body, 10, y_body + 1, CLOAK_B)
                    p(6, y_body, CLOAK_L); p(10, y_body + 1, CLOAK_D)
                if NECK:
                    rect(5, y_body, 8, y_body, NECK)
                if has_vials:
                    p(6, 16, (124, 246, 246, 255)); p(8, 16, (112, 226, 234, 255))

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
            # 3. GREEN GOBLIN-CAT HEAD, POINTED EARS & SPARKLING PALICO FACE
            # ------------------------------------------------------------------
            if row == 0:  # Facing down
                rect(4, y_head + 1, 11, y_head + 4, S_B)
                rect(5, y_head + 5, 10, y_head + 5, S_B)
                rect(4, y_head + 1, 11, y_head + 1, S_D)
                rect(5, y_head + 2, 10, y_head + 3, S_L)
                p(4, y_head + 4, S_D); p(11, y_head + 4, S_D)
                # Warm rosy-moss cheeks
                p(4, y_head + 3, BLUSH); p(11, y_head + 3, BLUSH)

                # Tapered horizontal pointed goblin-cat ears with pale moss tufts!
                p(3, y_head + 2, S_B); p(2, y_head + 2, S_L); p(1, y_head + 2, TUFT)
                p(3, y_head + 3, EAR_IN); p(2, y_head + 3, S_D)
                p(12, y_head + 2, S_B); p(13, y_head + 2, S_L); p(14, y_head + 2, TUFT)
                p(12, y_head + 3, EAR_IN); p(13, y_head + 3, S_D)

                # Sparkling Palico cat eyes (white catchlight + bright colored iris + slit pupil!)
                p(5, y_head + 2, EYE_GLINT); p(6, y_head + 2, PUPIL)
                p(5, y_head + 3, EYE_B);     p(6, y_head + 3, PUPIL)
                p(9, y_head + 2, PUPIL);     p(10, y_head + 2, EYE_GLINT)
                p(9, y_head + 3, PUPIL);     p(10, y_head + 3, EYE_B)

                # Soft Palico `:3` muzzle & warm tiny nose (never harsh dark bar!)
                p(6, y_head + 4, MUZZLE); p(9, y_head + 4, MUZZLE)
                p(7, y_head + 4, NOSE);   p(8, y_head + 4, NOSE)
                p(7, y_head + 5, MUZZLE); p(8, y_head + 5, MUZZLE)

                if has_spectacles:
                    SPEC = (242, 210, 102, 255)
                    p(4, y_head + 2, SPEC); p(7, y_head + 2, SPEC)
                    p(8, y_head + 2, SPEC); p(11, y_head + 2, SPEC)

            elif row in (1, 2):  # Side profile (Left, or Right via flip_x)
                rect(4, y_head + 1, 10, y_head + 4, S_B)
                rect(5, y_head + 5, 9, y_head + 5, S_B)
                rect(4, y_head + 1, 10, y_head + 1, S_D)
                rect(4, y_head + 2, 7, y_head + 4, S_L)
                rect(9, y_head + 2, 10, y_head + 4, S_D)
                # Crisp cute Palico feline snout poking 1px forward!
                p(3, y_head + 3, S_L); p(3, y_head + 4, MUZZLE)
                p(4, y_head + 4, MUZZLE)
                # Sparkling side cat eye
                p(4, y_head + 2, PUPIL); p(5, y_head + 2, EYE_GLINT)
                p(4, y_head + 3, PUPIL); p(5, y_head + 3, EYE_B)
                # Long pointed goblin-cat ear sweeping backward horizontally!
                p(9, y_head + 2, S_B); p(10, y_head + 2, S_L)
                p(11, y_head + 2, S_L); p(12, y_head + 2, TUFT); p(13, y_head + 2, TUFT)
                p(9, y_head + 3, EAR_IN); p(10, y_head + 3, S_D)

            else:  # Facing up (cozy back overhang + sharply tapered ears + wagging tail!)
                rect(5, y_head + 2, 10, y_head + 5, S_B)
                rect(6, y_head + 3, 9, y_head + 4, S_L)
                p(10, y_head + 3, S_D); p(10, y_head + 4, S_D)
                # Crisp tapered pointed goblin ears visible from behind
                p(3, y_head + 2, S_B); p(2, y_head + 2, S_L); p(1, y_head + 2, TUFT)
                p(3, y_head + 3, S_D)
                p(12, y_head + 2, S_B); p(13, y_head + 2, S_L); p(14, y_head + 2, TUFT)
                p(12, y_head + 3, S_D)
                # Curling fluffy tail centered on lower back, wagging left/center/right!
                tx = 7 + tail_wag
                p(tx, 17, S_D); p(tx + 1, 17, S_B)
                p(tx, 16, S_B); p(tx + 1, 16, S_L)
                p(tx + (1 if tail_wag >= 0 else 0), 15, TUFT)

            # ------------------------------------------------------------------
            # 4. LIVING MUSHROOM CAP CROWN (drawn over top of head!)
            # ------------------------------------------------------------------
            _draw_cap(
                px, cap_morph, row, y_cap,
                cap_rgb=cap_rgb, spot_rgb=spot_rgb, gill_rgb=gill_rgb,
                flip_x=flip_x, has_goggles=has_goggles,
            )

            # Crisp 1px dark SRW outline around the whole character silhouette
            cell = add_1px_outline(cell, OUT)
            out.alpha_composite(cell, (col * 16, row * 20))

    return out


def make_mycelin_action_sheet(walk_sheet, action_kind):
    """Builds a 96x128 (3 cols x 4 rows of 32x32) custom Mycelin craft-action sheet
    directly from the villager's 48x80 walk sheet with articulated oversized tools:
      - 'ladle'   : Pip-Mew stirring with an oversized Palico wooden soup ladle + steam
      - 'alchemy' : Glimmer swirling a glowing cyan spore-flask + luminous motes
      - 'tinker'  : Sprocket tapping a brass wrench with golden sparks
      - 'lantern' : Nibble holding up a warm glowing foraging lantern
      - 'fish'    : Lichen casting a bamboo/reed fishing pole
      - 'water'   : Puffkin pouring water from an acorn-shaped watering can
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

            if action_kind == 'ladle':
                WOOD_D = (128, 76, 38, 255)
                WOOD_L = (204, 142, 78, 255)
                BOWL = (172, 108, 56, 255)
                STEAM = (248, 244, 224, 220)
                if row == 0:
                    lx = bx + 13 + shift
                    d.line([(lx, by + 7), (lx, by + 18)], fill=OUT, width=3)
                    d.line([(lx, by + 7), (lx, by + 17)], fill=WOOD_L)
                    d.ellipse([lx - 2, by + 4, lx + 2, by + 8], fill=BOWL, outline=OUT)
                    d.point((lx - 1, by + 5), fill=(232, 178, 112, 255))
                    if col != 0:
                        d.point((lx - 1, by + 2 - col), fill=STEAM)
                        d.point((lx + 1, by + 1), fill=STEAM)
                elif row == 1:
                    lx = bx - 2 + shift
                    d.line([(bx + 4, by + 15), (lx, by + 8)], fill=OUT, width=3)
                    d.line([(bx + 4, by + 15), (lx, by + 8)], fill=WOOD_L)
                    d.ellipse([lx - 2, by + 5, lx + 2, by + 9], fill=BOWL, outline=OUT)
                    d.point((lx, by + 3 - col), fill=STEAM)
                elif row == 2:
                    lx = bx + 17 - shift
                    d.line([(bx + 11, by + 15), (lx, by + 8)], fill=OUT, width=3)
                    d.line([(bx + 11, by + 15), (lx, by + 8)], fill=WOOD_L)
                    d.ellipse([lx - 2, by + 5, lx + 2, by + 9], fill=BOWL, outline=OUT)
                    d.point((lx, by + 3 - col), fill=STEAM)
                else:
                    lx = bx + 13 + shift
                    d.line([(lx, by + 6), (lx, by + 16)], fill=OUT, width=3)
                    d.line([(lx, by + 6), (lx, by + 15)], fill=WOOD_D)
                    d.ellipse([lx - 2, by + 3, lx + 2, by + 7], fill=BOWL, outline=OUT)

            elif action_kind == 'alchemy':
                GLASS = (196, 246, 250, 255)
                GLOW = (74, 232, 236, 255)
                GLOW_HI = (196, 255, 252, 255)
                fx = bx + 13 if row in (0, 2, 3) else bx - 2
                fy = by + 13 + shift
                d.rectangle([fx - 2, fy, fx + 2, fy + 4], fill=GLOW, outline=OUT)
                d.rectangle([fx - 1, fy - 2, fx + 1, fy], fill=GLASS, outline=OUT)
                d.point((fx - 1, fy + 1), fill=GLOW_HI)
                d.point((fx - 1 + col, fy - 4 - col), fill=GLOW_HI)
                d.point((fx + 2 - col, fy - 6), fill=GLOW)

            elif action_kind == 'tinker':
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

            elif action_kind == 'lantern':
                BRASS = (186, 138, 62, 255)
                FLAME = (254, 224, 108, 255)
                HALO = (254, 204, 86, 95)
                lx = bx + 14 if row in (0, 2, 3) else bx - 3
                ly = by + 13 + (1 if col == 1 else 0)
                # Warm glow halo + sleek hanging brass lantern
                d.ellipse([lx - 3, ly - 2, lx + 3, ly + 4], fill=HALO)
                d.line([(lx, ly - 3), (lx, ly - 2)], fill=OUT)
                d.rectangle([lx - 1, ly - 1, lx + 1, ly + 3], fill=FLAME, outline=OUT)
                d.line([(lx - 1, ly - 1), (lx + 1, ly - 1)], fill=BRASS)
                d.line([(lx - 1, ly + 3), (lx + 1, ly + 3)], fill=BRASS)
                d.point((lx, ly + 1), fill=(255, 254, 236, 255))

            elif action_kind == 'fish':
                ROD_L = (212, 164, 88, 255)
                dip = 0 if col == 0 else (2 if col == 1 else -2)
                if row == 0:
                    d.line([(bx + 11, by + 14), (bx + 15, by + 23 + max(0, dip))], fill=OUT, width=3)
                    d.line([(bx + 11, by + 14), (bx + 15, by + 23 + max(0, dip))], fill=ROD_L)
                elif row == 1:
                    d.line([(bx + 3, by + 14), (ox + 1, by + 8 + dip)], fill=OUT, width=3)
                    d.line([(bx + 3, by + 14), (ox + 1, by + 8 + dip)], fill=ROD_L)
                elif row == 2:
                    d.line([(bx + 12, by + 14), (ox + 30, by + 8 + dip)], fill=OUT, width=3)
                    d.line([(bx + 12, by + 14), (ox + 30, by + 8 + dip)], fill=ROD_L)
                else:
                    d.line([(bx + 12, by + 12), (bx + 15, oy + 2 + max(0, dip))], fill=OUT, width=3)
                    d.line([(bx + 12, by + 12), (bx + 15, oy + 2 + max(0, dip))], fill=ROD_L)

            elif action_kind == 'water':
                CAN = (176, 118, 62, 255)
                CAN_D = (118, 74, 38, 255)
                DROP = (114, 214, 252, 255)
                cx = bx + 13 if row in (0, 2, 3) else bx - 3
                cy = by + 14 + shift
                d.rectangle([cx - 2, cy, cx + 2, cy + 3], fill=CAN, outline=OUT)
                d.line([(cx - 1, cy), (cx + 1, cy)], fill=CAN_D)
                if col != 0:
                    dx = cx + 4 if row in (0, 2, 3) else cx - 4
                    d.point((dx, cy + 2), fill=DROP)
                    d.point((dx + (1 if row != 1 else -1), cy + 4), fill=DROP)
                    d.point((dx, cy + 5), fill=(214, 246, 255, 255))

    return out


def make_moss_snail_sheet():
    """Builds a 72x96 (3 cols x 4 rows of 24x24) volumetric 5-tone Dappled Moss-Snail
    spritesheet (col 0 = idle, cols 1-2 = smooth undulating glide matching VillageHorse.qml)."""
    out = Image.new('RGBA', (72, 96), (0, 0, 0, 0))
    OUT = (30, 24, 26, 255)
    B_SH, B_D, B_B, B_L, B_HI = (112, 128, 92, 255), (140, 158, 114, 255), (172, 190, 142, 255), (206, 222, 174, 255), (232, 242, 206, 255)
    S_SH, S_D, S_B, S_L, S_HI = (92, 52, 28, 255), (134, 78, 42, 255), (174, 112, 60, 255), (212, 152, 88, 255), (242, 194, 128, 255)
    MOSS_D, MOSS_B, MOSS_L = (44, 96, 48, 255), (78, 144, 68, 255), (126, 192, 96, 255)
    SPORE = (132, 248, 246, 255)
    EYE = (26, 20, 24, 255)

    for row in range(4):
        for col in range(3):
            cell = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
            px = cell.load()
            ext = 1 if col == 1 else (-1 if col == 2 else 0)
            flip_x = (row == 2)

            def p(x, y, c):
                xx = 23 - x if flip_x else x
                if 1 <= xx <= 22 and 1 <= y <= 22:
                    px[xx, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            if row in (1, 2):  # Side gliding profile (Left, or Right mirrored)
                # Sculpted undulating muscular foot
                rect(4 - max(0, ext), 17, 19 + max(0, ext), 19, B_B)
                rect(5, 17, 18, 17, B_L)
                rect(4 - max(0, ext), 19, 19 + max(0, ext), 19, B_SH)
                p(19 + max(0, ext), 18, B_D); p(20 + max(0, ext), 19, B_SH)  # tapered tail tip
                # Rounded head & neck curving up cleanly
                rect(4, 13, 8, 17, B_B)
                rect(4, 13, 6, 16, B_L)
                p(4, 14, B_HI); p(7, 16, B_D)
                # Swaying eye-stalks
                sy1 = 10 + (1 if col == 2 else 0)
                sy2 = 10 + (1 if col == 1 else 0)
                p(4, sy1 + 2, B_L); p(3, sy1 + 1, B_B); p(3, sy1, EYE)
                p(6, sy2 + 2, B_B); p(6, sy2 + 1, B_D); p(6, sy2, EYE)
                # Volumetric 5-tone spiral shell (rounded dome x=8..18, y=7..16)
                rect(10, 7, 15, 7, S_L)
                rect(9, 8, 17, 15, S_B)
                rect(8, 10, 18, 15, S_B)
                rect(9, 15, 17, 16, S_D)
                rect(15, 10, 18, 15, S_D)
                rect(16, 12, 18, 15, S_SH)
                rect(10, 8, 14, 11, S_L)
                p(11, 9, S_HI); p(12, 9, S_HI); p(11, 10, S_HI)
                # Crisp coiled whorl spiral
                for sx, sy in ((13, 12), (14, 12), (14, 13), (12, 13), (11, 12), (12, 10), (14, 10), (15, 11)):
                    p(sx, sy, S_SH)
                # Lush moss cap & tiny glowing dew-spore atop shell
                rect(10, 7, 15, 8, MOSS_B)
                p(11, 7, MOSS_L); p(12, 7, MOSS_L); p(15, 8, MOSS_D)
                p(13, 7, SPORE)

            elif row == 0:  # Front rounded view
                # Rounded shell rising behind
                rect(9, 6, 14, 6, MOSS_B); p(10, 6, MOSS_L); p(12, 6, SPORE)
                rect(8, 7, 15, 8, MOSS_B); p(9, 7, MOSS_L); p(14, 8, MOSS_D)
                rect(7, 9, 16, 14, S_B)
                rect(8, 9, 12, 12, S_L); p(9, 10, S_HI); p(10, 10, S_HI)
                rect(14, 9, 16, 14, S_D); rect(15, 11, 16, 14, S_SH)
                # Plump front head & gliding foot
                rect(8, 14, 15, 18 + max(0, ext), B_B)
                rect(9, 14, 13, 17, B_L); p(10, 15, B_HI)
                rect(8, 18 + max(0, ext), 15, 18 + max(0, ext), B_SH)
                p(11, 16, B_D); p(12, 16, B_D)
                # Graceful outward eye-stalks
                sy1 = 10 + (1 if col == 2 else 0)
                sy2 = 10 + (1 if col == 1 else 0)
                p(8, 13, B_L); p(7, sy1 + 1, B_B); p(6, sy1, EYE)
                p(15, 13, B_L); p(16, sy2 + 1, B_B); p(17, sy2, EYE)

            else:  # Back rounded view
                rect(9, 16, 14, 19 - max(0, ext), B_D); rect(10, 18, 13, 19 - max(0, ext), B_SH)
                rect(9, 6, 14, 6, MOSS_B); p(11, 6, MOSS_L); p(12, 6, SPORE)
                rect(8, 7, 15, 8, MOSS_B); p(10, 7, MOSS_L)
                rect(7, 9, 16, 15, S_B)
                rect(8, 9, 12, 12, S_L); p(9, 10, S_HI)
                rect(14, 10, 16, 15, S_D); rect(8, 15, 15, 16, S_SH)
                for sx, sy in ((11, 12), (12, 12), (12, 13), (10, 13)):
                    p(sx, sy, S_SH)

            cell = add_1px_outline(cell, OUT)
            out.alpha_composite(cell, (col * 24, row * 24))
    return out


def make_lantern_moth_sheet():
    """Builds a 48x64 (3 cols x 4 rows of 16x16) Glowing Lantern-Moth critter sheet
    with scalloped bioluminescent forewings & hindwings and golden eye-spots."""
    out = Image.new('RGBA', (48, 64), (0, 0, 0, 0))
    OUT = (30, 38, 46, 255)
    WING_D = (52, 156, 174, 255)
    WING_B = (106, 224, 232, 255)
    WING_L = (212, 252, 248, 255)
    GOLD = (252, 222, 114, 255)
    BODY = (242, 234, 210, 255)

    for row in range(4):
        for col in range(3):
            cell = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
            px = cell.load()
            flap = -1 if col == 0 else (0 if col == 1 else 1)

            def p(x, y, c):
                if 1 <= x <= 14 and 1 <= y <= 14:
                    px[x, y] = c

            # Fluffy cream body + golden feathered antennae
            for yy in range(5, 11):
                p(7, yy, BODY); p(8, yy, BODY)
            p(6, 4, GOLD); p(9, 4, GOLD)
            p(7, 10, GOLD); p(8, 10, GOLD)

            # Broad scalloped forewings + smaller hindwings!
            w_span = 5 if col == 1 else (4 if col == 0 else 3)
            for dx in range(1, w_span + 1):
                y_top = 5 + flap + (1 if dx == w_span else 0)
                p(7 - dx, y_top, WING_L if dx <= 2 else WING_B)
                p(7 - dx, y_top + 1, WING_B if dx <= 3 else WING_D)
                p(7 - dx, y_top + 2, WING_B if dx <= 2 else WING_D)
                p(8 + dx, y_top, WING_L if dx <= 2 else WING_B)
                p(8 + dx, y_top + 1, WING_B if dx <= 3 else WING_D)
                p(8 + dx, y_top + 2, WING_B if dx <= 2 else WING_D)
                if dx <= w_span - 1:
                    # Scalloped hindwing lobe
                    p(7 - dx, y_top + 3, WING_D)
                    p(8 + dx, y_top + 3, WING_D)
            if w_span >= 4:
                p(4, 6 + flap, GOLD); p(11, 6 + flap, GOLD)

            cell = add_1px_outline(cell, OUT)
            out.alpha_composite(cell, (col * 16, row * 16))
    return out


def build_all_mycelin_characters():
    """Generates all 16 child-sized Mycelin villagers, 6 work-action sheets,
    and 2 companion critter sheets into app/assets/."""
    os.makedirs(OUT_DIR, exist_ok=True)

    AMANITA = dict(cap_morph='amanita', cap_rgb=(212, 54, 46), spot_rgb=(250, 240, 214), gill_rgb=(242, 226, 190))
    AMANITA_CORAL = dict(cap_morph='amanita', cap_rgb=(224, 82, 58), spot_rgb=(252, 242, 218), gill_rgb=(244, 228, 194))
    MYCENA = dict(cap_morph='mycena', cap_rgb=(98, 214, 218), spot_rgb=(216, 254, 252), gill_rgb=(176, 244, 242))
    MYCENA_MINT = dict(cap_morph='mycena', cap_rgb=(94, 216, 178), spot_rgb=(218, 254, 240), gill_rgb=(178, 246, 224))
    CHANTERELLE = dict(cap_morph='chanterelle', cap_rgb=(238, 176, 48), spot_rgb=(254, 224, 120), gill_rgb=(248, 206, 98))
    MOREL = dict(cap_morph='morel', cap_rgb=(178, 134, 82), spot_rgb=(96, 62, 34), gill_rgb=(214, 186, 144))
    PUFFBALL = dict(cap_morph='puffball', cap_rgb=(238, 228, 218), spot_rgb=(188, 152, 198), gill_rgb=(218, 204, 198))
    INKCAP = dict(cap_morph='inkcap', cap_rgb=(104, 108, 156), spot_rgb=(48, 38, 72), gill_rgb=(172, 170, 202))

    specs = {
        'mycelin_bramble': dict(
            **AMANITA, skin_rgb=(126, 162, 102), eye_rgb=(238, 174, 52),
            tunic_rgb=(112, 82, 54), trim_rgb=(224, 186, 96),
            leaf_cloak_rgb=(168, 98, 48), boot_rgb=(96, 64, 42), has_spectacles=True,
        ),
        'mycelin_pipmew': dict(
            **CHANTERELLE, skin_rgb=(142, 178, 98), eye_rgb=(228, 158, 44),
            tunic_rgb=(146, 104, 64), trim_rgb=(218, 166, 78),
            apron_rgb=(246, 238, 218), neckerchief_rgb=(228, 114, 46),
        ),
        'mycelin_glimmer': dict(
            **MYCENA, skin_rgb=(116, 158, 114), eye_rgb=(88, 216, 204),
            tunic_rgb=(96, 74, 108), trim_rgb=(156, 126, 168),
            apron_rgb=(156, 112, 128), has_vials=True,
        ),
        'mycelin_sprocket': dict(
            **MOREL, skin_rgb=(120, 156, 86), eye_rgb=(218, 134, 54),
            tunic_rgb=(118, 86, 56), trim_rgb=(212, 164, 72),
            boot_rgb=(124, 82, 48), has_goggles=True,
        ),
        'mycelin_clover': dict(
            **PUFFBALL, skin_rgb=(146, 182, 126), eye_rgb=(82, 192, 118),
            tunic_rgb=(78, 136, 134), trim_rgb=(234, 216, 148),
            apron_rgb=(244, 236, 224),
        ),
        'mycelin_nibble': dict(
            **AMANITA, skin_rgb=(136, 172, 108), eye_rgb=(232, 162, 46),
            tunic_rgb=(124, 92, 58), trim_rgb=(206, 156, 78),
            leaf_cloak_rgb=(176, 112, 54), boot_rgb=(106, 70, 44), has_satchel=True,
        ),
        'mycelin_inky': dict(
            **INKCAP, skin_rgb=(126, 152, 124), eye_rgb=(244, 204, 74),
            tunic_rgb=(66, 74, 112), trim_rgb=(224, 198, 118),
            has_spectacles=True, has_satchel=True,
        ),
        'mycelin_dewdrop': dict(
            **MYCENA_MINT, skin_rgb=(122, 166, 112), eye_rgb=(98, 224, 178),
            tunic_rgb=(76, 118, 86), trim_rgb=(212, 196, 118),
            neckerchief_rgb=(94, 188, 196), has_vials=True,
        ),
        'mycelin_biscuit': dict(
            **CHANTERELLE, skin_rgb=(148, 180, 104), eye_rgb=(216, 144, 52),
            tunic_rgb=(162, 104, 68), trim_rgb=(244, 226, 182),
            apron_rgb=(250, 244, 228),
        ),
        'mycelin_toadstool': dict(
            **MOREL, skin_rgb=(112, 148, 84), eye_rgb=(224, 158, 56),
            tunic_rgb=(104, 76, 52), trim_rgb=(166, 192, 102),
            boot_rgb=(92, 62, 40), has_satchel=True,
        ),
        'mycelin_puffkin': dict(
            **PUFFBALL, skin_rgb=(140, 176, 118), eye_rgb=(96, 204, 126),
            tunic_rgb=(88, 134, 82), trim_rgb=(238, 206, 112),
            neckerchief_rgb=(218, 134, 168),
        ),
        'mycelin_scuttle': dict(
            **AMANITA_CORAL, skin_rgb=(124, 160, 94), eye_rgb=(238, 176, 54),
            tunic_rgb=(128, 92, 58), trim_rgb=(216, 172, 74),
            boot_rgb=(98, 66, 42), has_goggles=True,
        ),
        'mycelin_mochi': dict(
            **PUFFBALL, skin_rgb=(150, 184, 128), eye_rgb=(232, 152, 86),
            tunic_rgb=(164, 106, 118), trim_rgb=(246, 232, 194),
            apron_rgb=(248, 242, 230), neckerchief_rgb=(216, 86, 98),
        ),
        'mycelin_lichen': dict(
            **INKCAP, skin_rgb=(118, 148, 116), eye_rgb=(236, 196, 78),
            tunic_rgb=(74, 106, 104), trim_rgb=(196, 172, 102),
            leaf_cloak_rgb=(84, 126, 88), boot_rgb=(78, 62, 48),
        ),
        'mycelin_fern': dict(
            **MYCENA, skin_rgb=(114, 154, 104), eye_rgb=(108, 232, 224),
            tunic_rgb=(64, 96, 78), trim_rgb=(228, 204, 108),
            leaf_cloak_rgb=(58, 114, 86), has_vials=True,
        ),
        'mycelin_peapod': dict(
            **CHANTERELLE, skin_rgb=(152, 188, 106), eye_rgb=(242, 178, 56),
            tunic_rgb=(98, 148, 86), trim_rgb=(248, 218, 94),
            neckerchief_rgb=(226, 84, 72), tiny_sprout=True,
        ),
    }

    built = {}
    for name, kw in specs.items():
        sheet = make_mycelin_sheet(**kw)
        sheet.save(os.path.join(OUT_DIR, f'{name}.png'))
        built[name] = sheet

    # ---- 6 CUSTOM 32x32 WORK-ACTION SHEETS ----
    make_mycelin_action_sheet(built['mycelin_pipmew'], 'ladle').save(
        os.path.join(OUT_DIR, 'mycelin_pipmew_ladle.png')
    )
    make_mycelin_action_sheet(built['mycelin_glimmer'], 'alchemy').save(
        os.path.join(OUT_DIR, 'mycelin_glimmer_alchemy.png')
    )
    make_mycelin_action_sheet(built['mycelin_sprocket'], 'tinker').save(
        os.path.join(OUT_DIR, 'mycelin_sprocket_tinker.png')
    )
    make_mycelin_action_sheet(built['mycelin_nibble'], 'lantern').save(
        os.path.join(OUT_DIR, 'mycelin_nibble_lantern.png')
    )
    make_mycelin_action_sheet(built['mycelin_lichen'], 'fish').save(
        os.path.join(OUT_DIR, 'mycelin_lichen_fish.png')
    )
    make_mycelin_action_sheet(built['mycelin_puffkin'], 'water').save(
        os.path.join(OUT_DIR, 'mycelin_puffkin_water.png')
    )

    # ---- 2 COMPANION CRITTER SHEETS ----
    make_moss_snail_sheet().save(os.path.join(OUT_DIR, 'mycelin_snail.png'))
    make_lantern_moth_sheet().save(os.path.join(OUT_DIR, 'mycelin_moth.png'))

    print('All 16 Mycelin villagers, 6 craft-action sheets, Moss-Snail & Lantern-Moth built!')


if __name__ == '__main__':
    build_all_mycelin_characters()
