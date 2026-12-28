"""Builds all 20 Rivendell Elven villagers (8 male, 8 female, 4 children),
their custom 32x32 craft-action spritesheets, luminous silver-white Elven steeds,
gliding white swans, and woodland white deer in crisp Super Retro World pixel art.
"""
import colorsys
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from art.build_characters import (
    _compact_child_sheet,
    add_1px_outline,
    make_horse_sheet,
    make_transplanted_action_sheet,
    make_custom_station_sheet,
    HEAD_OFFSETS_HOE,
    HEAD_OFFSETS_SHOVEL,
    HEAD_OFFSETS_WATER,
    mod_baker_peel,
)

OUT_DIR = os.path.join(ROOT, 'app', 'assets')
CHARA_DIR = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'Characters')
CHARA_NUDE = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'CharaNude.png')


def _is_srw_skin(r, g, b):
    return (r > 185 and 115 < g < 225 and 80 < b < 195 and (r - b) > 35 and (r - g) < 80)


def _is_srw_outline_or_eye(r, g, b):
    if r < 52 and g < 48 and b < 58:
        return True
    if r > 235 and g > 235 and b > 235:
        return True
    return False


def _recolor_srw_pixel(r, g, b, target_rgb):
    _, _, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    th, ts, tv = colorsys.rgb_to_hsv(target_rgb[0] / 255.0, target_rgb[1] / 255.0, target_rgb[2] / 255.0)
    # Raise shadow floor slightly so dark skin tones retain warm undertones & crisp contrast
    new_v = max(0.22, min(0.98, tv * (0.54 + 0.70 * v)))
    new_s = max(0.0, min(1.0, ts * (1.06 - 0.16 * v)))
    nr, ng, nb = colorsys.hsv_to_rgb(th, new_s, new_v)
    return int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), 255


def _ramp(rgb):
    r, g, b = rgb
    d = (max(0, int(r * 0.68)), max(0, int(g * 0.68)), max(0, int(b * 0.72)), 255)
    m = (r, g, b, 255)
    l = (min(255, int(r * 1.24 + 14)), min(255, int(g * 1.24 + 14)), min(255, int(b * 1.20 + 12)), 255)
    return d, m, l


def make_elven_sheet(
    hair_rgb,
    tunic_rgb,
    trim_rgb=(238, 206, 108),
    eye_rgb=(74, 152, 186),
    boot_rgb=(78, 62, 52),
    gender='male',      # 'male' | 'female' | 'child_boy' | 'child_girl'
    headpiece='none',   # 'none' | 'gold_circlet' | 'silver_diadem' | 'hood' | 'flowers' | 'hairpin'
    gown=False,
    apron_rgb=None,
    cloak_rgb=None,
    src_file=None,
    skin_rgb=None,
):
    """Creates a 48x80 (3 cols x 4 rows of 16x20) Widgetwick-aligned authentic SRW Elven villager
    built on SuperRetroWorld_Farming human/elf bases with hue-shifted Rivendell hair & tunic
    palettes, pointed elven ears, and delicate circlets/diadems/flowers/hoods."""
    is_female = gender in ('female', 'child_girl')
    is_child = gender in ('child_boy', 'child_girl')

    if src_file is None:
        src_file = 'chara_6.png' if is_female else 'chara_1.png'

    sheet = Image.open(os.path.join(CHARA_DIR, src_file)).convert('RGBA')
    arr = np.asarray(sheet).copy()

    for y in range(arr.shape[0]):
        cy = y % 20
        row = y // 20
        for x in range(arr.shape[1]):
            r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
            if a == 0 or _is_srw_outline_or_eye(r, g, b):
                continue
            if _is_srw_skin(r, g, b):
                if skin_rgb is not None:
                    arr[y, x] = _recolor_srw_pixel(r, g, b, skin_rgb)
                continue
            cx = x % 16
            if row == 0 and cy in (8, 9) and cx in (5, 6, 9, 10):
                continue
            if row == 1 and cy in (8, 9) and cx in (4, 5, 6):
                continue
            if row == 2 and cy in (8, 9) and cx in (9, 10, 11):
                continue
            if cy <= 11:
                arr[y, x] = _recolor_srw_pixel(r, g, b, hair_rgb)
            else:
                arr[y, x] = _recolor_srw_pixel(r, g, b, tunic_rgb)

    out = Image.fromarray(arr)
    d = ImageDraw.Draw(out)

    OUT = (38, 24, 32, 255)
    base_skin = skin_rgb if skin_rgb is not None else (242, 206, 174)
    SKIN = (*base_skin, 255)
    SKIN_D = (max(0, base_skin[0] - 36), max(0, base_skin[1] - 48), max(0, base_skin[2] - 46), 255)
    TRIM = (*trim_rgb, 255)
    GOLD_HI = (254, 238, 154, 255)
    SILV_HI = (240, 246, 252, 255)
    T_D, T_B, T_L = _ramp(tunic_rgb)
    APRON = (*apron_rgb, 255) if apron_rgb else None
    has_native_ears = src_file in ('chara_1.png', 'chara_21.png', 'chara_25.png', 'chara_29.png', 'chara_31.png')

    for row in range(4):
        for col in range(3):
            ox, oy = col * 16, row * 20
            bob = 1 if col in (0, 2) else 0

            if not has_native_ears and headpiece != 'hood':
                ey = oy + 7 + bob
                if row in (0, 3):
                    d.point((ox + 1, ey), fill=SKIN)
                    d.point((ox + 2, ey + 1), fill=SKIN_D)
                    d.point((ox + 0, ey), fill=OUT)
                    d.point((ox + 1, ey - 1), fill=OUT)
                    d.point((ox + 1, ey + 1), fill=OUT)
                    d.point((ox + 14, ey), fill=SKIN)
                    d.point((ox + 13, ey + 1), fill=SKIN_D)
                    d.point((ox + 15, ey), fill=OUT)
                    d.point((ox + 14, ey - 1), fill=OUT)
                    d.point((ox + 14, ey + 1), fill=OUT)
                elif row == 1:
                    d.point((ox + 11, ey), fill=SKIN)
                    d.point((ox + 12, ey), fill=OUT)
                elif row == 2:
                    d.point((ox + 4, ey), fill=SKIN)
                    d.point((ox + 3, ey), fill=OUT)

            cy = oy + 4 + bob
            if headpiece == 'gold_circlet':
                if row == 0:
                    d.line([(ox + 5, cy), (ox + 10, cy)], fill=TRIM)
                    d.point((ox + 7, cy), fill=GOLD_HI)
                    d.point((ox + 8, cy), fill=GOLD_HI)
                elif row == 1:
                    d.line([(ox + 4, cy), (ox + 9, cy)], fill=TRIM)
                    d.point((ox + 5, cy), fill=GOLD_HI)
                elif row == 2:
                    d.line([(ox + 6, cy), (ox + 11, cy)], fill=TRIM)
                    d.point((ox + 10, cy), fill=GOLD_HI)
                else:
                    d.line([(ox + 5, cy), (ox + 10, cy)], fill=TRIM)
            elif headpiece == 'silver_diadem':
                if row == 0:
                    d.line([(ox + 5, cy), (ox + 10, cy)], fill=SILV_HI)
                    d.point((ox + 7, cy), fill=(164, 238, 252, 255))
                    d.point((ox + 8, cy), fill=SILV_HI)
                elif row == 1:
                    d.line([(ox + 4, cy), (ox + 9, cy)], fill=SILV_HI)
                    d.point((ox + 5, cy), fill=(164, 238, 252, 255))
                elif row == 2:
                    d.line([(ox + 6, cy), (ox + 11, cy)], fill=SILV_HI)
                    d.point((ox + 10, cy), fill=(164, 238, 252, 255))
                else:
                    d.line([(ox + 5, cy), (ox + 10, cy)], fill=SILV_HI)
            elif headpiece == 'flowers':
                if row == 0:
                    d.point((ox + 5, cy), fill=(82, 166, 86, 255))
                    d.point((ox + 6, cy - 1), fill=(252, 250, 242, 255))
                    d.point((ox + 8, cy), fill=(250, 218, 92, 255))
                    d.point((ox + 10, cy - 1), fill=(246, 178, 198, 255))
                elif row in (1, 2):
                    fx = ox + (5 if row == 1 else 10)
                    d.point((fx, cy), fill=(82, 166, 86, 255))
                    d.point((fx + (1 if row == 1 else -1), cy - 1), fill=(246, 178, 198, 255))
            elif headpiece == 'hairpin':
                if row == 0:
                    d.point((ox + 10, cy), fill=SILV_HI)
                    d.point((ox + 11, cy - 1), fill=(164, 238, 252, 255))
            elif headpiece == 'hood':
                d.line([(ox + 4, oy + 2 + bob), (ox + 11, oy + 2 + bob)], fill=T_B)
                d.line([(ox + 5, oy + 1 + bob), (ox + 10, oy + 1 + bob)], fill=T_L)

            if APRON is not None and row == 0:
                d.rectangle([ox + 6, oy + 13 + bob, ox + 9, oy + 16 + bob], fill=APRON)

    return _compact_child_sheet(out) if is_child else out


def mod_starfire_hammer(cell_im, row, col):
    """Recolors tool into a silver mithril-smith hammer with luminous blue-white starfire sparks."""
    arr = np.asarray(cell_im).copy()
    steel_pts = [
        (x, y) for y in range(32) for x in range(32)
        if arr[y, x, 3] > 0 and (int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2])) in ((206, 217, 234), (139, 155, 180))
    ]
    for sx, sy in steel_pts:
        arr[sy, sx] = (214, 228, 246, 255)
    if col == 2 and steel_pts:
        cx = sum(p[0] for p in steel_pts) // len(steel_pts)
        cy = sum(p[1] for p in steel_pts) // len(steel_pts)
        for ox, oy, sc in ((-2, -2, (132, 226, 255, 255)), (2, -3, (238, 250, 255, 255)), (0, -1, (254, 234, 134, 255))):
            if 0 <= cx + ox < 32 and 0 <= cy + oy < 32:
                arr[cy + oy, cx + ox] = sc
    return Image.fromarray(arr)


def draw_single_swan_frame(frame, direction):
    """Draws a single 24x24 5-tone volumetric Royal White Swan frame in authentic SRW pixel-art style:
    pearlescent sunlit plumage, arched S-curved swan neck, black facial lore mask, coral-orange
    bill with dark tip, layered busking wing feathers, upturned tail plume, and shimmering water wake."""
    im = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    px = im.load()

    OUT = (30, 34, 48, 255)
    W_HI = (255, 254, 250, 255)  # sunlit ivory crest
    W_L  = (244, 247, 252, 255)  # pure snow white
    W_M  = (216, 226, 238, 255)  # soft pearl shadow
    W_D  = (176, 192, 212, 255)  # cool sky-blue feather shadow
    W_SH = (132, 152, 178, 255)  # deep underside & wing crease
    BILL_HI = (252, 168, 64, 255)
    BILL_D  = (216, 108, 34, 255)
    MASK    = (28, 24, 30, 255)
    EYE_HI  = (255, 255, 255, 255)

    bob = 1 if frame == 1 else 0
    wing_lift = -1 if frame == 2 else 0

    def p(x, y, c):
        yy = y + bob
        if 0 <= x < 24 and 0 <= yy < 24:
            px[x, yy] = c

    if direction in (1, 2):  # Side profile (2=Right, 1=Left mirrored)
        flip = (direction == 1)

        def sp(x, y, c):
            p(23 - x if flip else x, y, c)

        # 1. Buoyant pearlescent hull body & upturned tail plume (x=3..17, y=13..18)
        for yy in range(13, 19):
            x0 = 4 if yy == 13 else (3 if yy <= 15 else (4 if yy == 16 else (5 if yy == 17 else 7)))
            x1 = 17 if yy <= 15 else (18 if yy == 16 else (17 if yy == 17 else 16))
            for xx in range(x0, x1):
                if yy == 13:
                    col = W_HI if xx < 13 else W_L
                elif yy <= 15:
                    col = W_L if xx > 8 else W_M
                elif yy == 16:
                    col = W_M if xx > 7 else W_D
                elif yy == 17:
                    col = W_D
                else:
                    col = W_SH
                sp(xx, yy, col)
        # Sculpted upturned swan tail feathers
        sp(2, 12, W_HI); sp(3, 12, W_L); sp(4, 12, W_M)
        sp(1, 11, W_HI); sp(2, 11, W_L)
        sp(3, 13, W_L); sp(4, 14, W_M)

        # 2. Layered arched "busking" swan wing (gracefully raised over back!)
        for yy in range(10 + wing_lift, 16 + wing_lift):
            wx0 = 6 if yy <= 12 + wing_lift else 5
            wx1 = 14 if yy <= 11 + wing_lift else (15 if yy <= 13 + wing_lift else 14)
            for xx in range(wx0, wx1):
                if yy == 10 + wing_lift:
                    col = W_HI if xx < 12 else W_L
                elif yy == 11 + wing_lift:
                    col = W_HI if xx in (7, 8, 9) else W_L
                elif yy == 12 + wing_lift:
                    col = W_L if xx < 12 else W_M
                elif yy == 13 + wing_lift:
                    col = W_M if xx % 2 == 0 else W_L  # scalloped feather tips
                elif yy == 14 + wing_lift:
                    col = W_D if xx < 12 else W_M
                else:
                    col = W_SH
                sp(xx, yy, col)
        # Subtle primary wing feather crease lines
        sp(7, 13 + wing_lift, W_D); sp(9, 14 + wing_lift, W_D); sp(11, 14 + wing_lift, W_D)

        # 3. Graceful S-curved swan neck rising from sunlit breast (x=14..18, y=5..15)
        neck_pts = [
            (15, 14, W_HI), (16, 14, W_L), (17, 14, W_M),
            (16, 13, W_HI), (17, 13, W_L), (18, 13, W_M),
            (16, 12, W_HI), (17, 12, W_L), (18, 12, W_D),
            (16, 11, W_HI), (17, 11, W_L),
            (15, 10, W_HI), (16, 10, W_L), (17, 10, W_M),
            (15, 9,  W_HI), (16, 9,  W_L),
            (15, 8,  W_HI), (16, 8,  W_L), (17, 8, W_M),
            (16, 7,  W_HI), (17, 7,  W_L),
        ]
        for nx, ny, nc in neck_pts:
            sp(nx, ny, nc)

        # 4. Sculpted regal swan head, black lore mask, bright coral bill & specular eye
        for hx, hy, hc in (
            (16, 5, W_HI), (17, 5, W_HI), (18, 5, W_L),
            (16, 6, W_L),  (17, 6, W_HI), (18, 6, W_L), (19, 6, MASK),
            (17, 7, W_M),  (18, 7, W_M),  (19, 7, MASK),
        ):
            sp(hx, hy, hc)
        # Glossy dark eye with 1px glint + coral-orange bill with dark tip
        sp(18, 6, MASK); sp(17, 5, EYE_HI)
        sp(20, 6, BILL_HI); sp(21, 7, BILL_HI); sp(20, 7, BILL_D); sp(22, 7, MASK)

    elif direction == 0:  # Facing Down (Front 3/4 view gliding toward viewer)
        # Broad sculpted pearlescent breast & ruffled wings flanking both sides
        for yy in range(11, 19):
            hw = 5 if yy in (11, 18) else (6 if yy in (12, 17) else 7)
            for xx in range(12 - hw, 12 + hw):
                dist_c = abs(xx - 11.5)
                if yy <= 12:
                    col = W_HI if dist_c < 3 else W_L
                elif yy <= 15:
                    col = W_HI if dist_c < 2.2 else (W_L if dist_c < 4.5 else W_M)
                elif yy == 16:
                    col = W_M if dist_c < 4 else W_D
                else:
                    col = W_D if yy == 17 else W_SH
                p(xx, yy, col)
        # Raised scalloped wings framing left & right shoulders
        for side in (-1, 1):
            wx = 12 + side * 6 - (1 if side < 0 else 0)
            p(wx, 10 + wing_lift, W_HI); p(wx, 11 + wing_lift, W_L)
            p(wx - side, 9 + wing_lift, W_HI); p(wx - side, 10 + wing_lift, W_L)
            p(wx, 12 + wing_lift, W_M); p(wx, 13 + wing_lift, W_D)
        # Graceful arched neck & centered regal swan head
        for yy in range(5, 13):
            p(11, yy, W_HI); p(12, yy, W_L)
            if yy in (5, 6, 7):
                p(10, yy, W_L); p(13, yy, W_M)
        p(10, 6, MASK); p(13, 6, MASK)
        p(11, 7, MASK); p(12, 7, MASK)
        p(11, 8, BILL_HI); p(12, 8, BILL_HI); p(11, 9, BILL_D); p(12, 9, MASK)

    else:  # Facing Up (Rear 3/4 view — sculpted twin busking wings & tail plume)
        for yy in range(11, 19):
            hw = 5 if yy in (11, 18) else (6 if yy in (12, 17) else 7)
            for xx in range(12 - hw, 12 + hw):
                dist_c = abs(xx - 11.5)
                if yy <= 13:
                    col = W_HI if dist_c < 3.5 else W_L
                elif yy <= 16:
                    col = W_L if dist_c < 2.5 else (W_M if dist_c < 5 else W_D)
                else:
                    col = W_D if yy == 17 else W_SH
                p(xx, yy, col)
        # Twin wing ridges + pointed center tail plume
        for yy in range(10 + wing_lift, 16 + wing_lift):
            p(7, yy, W_HI if yy < 13 else W_M); p(8, yy, W_L)
            p(15, yy, W_L); p(16, yy, W_M if yy < 13 else W_D)
        p(11, 15, W_HI); p(12, 15, W_L); p(11, 16, W_L); p(12, 16, W_M)
        # Gracefully arched neck tapering to rounded swan head crest (distinct silhouette!)
        for yy in range(6, 11):
            p(11, yy, W_HI if yy < 9 else W_L); p(12, yy, W_L if yy < 9 else W_M)
        p(10, 5, W_L); p(11, 5, W_HI); p(12, 5, W_HI); p(13, 5, W_M)
        p(11, 4, W_HI); p(12, 4, W_L)

    outlined = add_1px_outline(im, OUT)

    # Composite gentle translucent turquoise-and-foam water wake ripples around waterline
    wake = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wake)
    r_expand = 1 if frame == 2 else 0
    wd.ellipse([2 - r_expand, 16 + bob, 21 + r_expand, 22 + bob], outline=(184, 238, 242, 175))
    wd.ellipse([5, 18 + bob, 18, 21 + bob], outline=(238, 252, 252, 200))
    wake.alpha_composite(outlined)
    return wake


def make_elven_swan_sheet():
    """Creates a 72x96 (3 cols x 4 rows of 24x24) 5-tone volumetric Royal White Swan sheet."""
    sheet = Image.new('RGBA', (72, 96), (0, 0, 0, 0))
    for d_idx in range(4):
        for f_idx in range(3):
            sheet.alpha_composite(draw_single_swan_frame(f_idx, d_idx), (f_idx * 24, d_idx * 24))
    return sheet


def draw_single_hart_frame(frame, direction):
    """Draws a single 24x24 5-tone volumetric White Woodland Hart (Royal White Stag) frame
    matching make_horse_sheet's anatomical craftsmanship: slender deer barrel, luminous
    alabaster-silver musculature, white throat ruff, alert leaf ears, dark specular eye,
    bobbed white deer tail, delicate cloven hooves, and majestic branching golden-ivory antlers."""
    im = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    px = im.load()

    OUT   = (34, 26, 34, 255)
    C_HI  = (255, 253, 246, 255)  # sunlit ivory-white
    C_L   = (240, 236, 226, 255)  # luminous alabaster
    C_M   = (212, 206, 196, 255)  # soft silver-cream midtone
    C_D   = (174, 168, 160, 255)  # cool woodland shadow
    C_SH  = (132, 126, 124, 255)  # deep underside & far limbs
    ANT_HI = (242, 212, 134, 255) # gilded ivory antler highlight
    ANT_M  = (204, 166, 92, 255)  # warm stag antler midtone
    ANT_D  = (146, 110, 56, 255)  # antler base shadow
    HOOF  = (46, 38, 42, 255)
    NOSE  = (38, 28, 34, 255)
    EYE_P = (22, 18, 24, 255)
    EYE_W = (255, 255, 255, 255)

    step = -1 if frame == 1 else (1 if frame == 2 else 0)
    bob = -1 if frame in (1, 2) else 0

    def p(x, y, c):
        yy = y + bob
        if 0 <= x < 24 and 0 <= yy < 24:
            px[x, yy] = c

    if direction in (1, 2):  # Side profile (2=Right, 1=Left mirrored)
        flip = (direction == 1)

        def hp(x, y, c):
            p(23 - x if flip else x, y, c)

        # 1. Far legs (slender deer limbs, darker for depth)
        for (lx, s_off) in ((7, -step), (14, step)):
            for ly in range(15, 21):
                hp(lx + s_off, ly, C_D if ly < 18 else C_SH)
            hp(lx + s_off, 21, HOOF)

        # 2. Cute bobbed fluffy white deer tail tuft (high on rump!)
        t_wag = -1 if frame == 1 else 0
        hp(5, 11 + t_wag, C_HI); hp(4, 11 + t_wag, C_HI)
        hp(4, 12 + t_wag, C_L);  hp(5, 12 + t_wag, C_M)

        # 3. Slender athletic deer ribcage, graceful chest & tucked waist (x=6..16, y=10..15)
        for yy in range(10, 16):
            for xx in range(6, 16):
                if yy == 10 and xx in (6, 15): continue
                if yy == 15 and xx in (6, 9, 10, 11, 15): continue  # tucked slender deer belly!
                if yy == 10:
                    col = C_HI if 8 <= xx <= 13 else C_L
                elif yy == 11:
                    col = C_HI if xx <= 12 else C_L
                elif yy == 12:
                    col = C_L if xx <= 13 else C_M
                elif yy == 13:
                    col = C_M if xx <= 13 else C_D
                elif yy == 14:
                    col = C_HI if xx in (9, 10, 11, 12) else C_D  # pale snowy underside
                else:
                    col = C_SH
                hp(xx, yy, col)
        # Soft snowy throat ruff at chest front
        hp(15, 11, C_HI); hp(16, 11, C_HI); hp(16, 12, C_L); hp(15, 12, C_HI)

        # 4. Slender proud stag neck (taller & more graceful than a horse!)
        for nx, ny, nc in (
            (14, 10, C_L), (15, 10, C_HI), (16, 10, C_L),
            (14, 9,  C_L), (15, 9,  C_HI), (16, 9,  C_M),
            (15, 8,  C_HI),(16, 8,  C_L),  (17, 8,  C_M),
            (15, 7,  C_HI),(16, 7,  C_L),
        ):
            hp(nx, ny, nc)

        # 5. Delicate sculpted stag head, alert ear & dark nose
        for hx, hy, hc in (
            (16, 5, C_HI), (17, 5, C_L),  (18, 5, C_L),
            (16, 6, C_L),  (17, 6, C_M),  (18, 6, C_HI), (19, 6, C_L), (20, 6, C_L),
            (18, 7, C_D),  (19, 7, C_M),  (20, 7, C_L),  (21, 7, NOSE),
            (19, 8, C_SH), (20, 8, C_D),
        ):
            hp(hx, hy, hc)
        # Alert leaf-shaped deer ear sweeping slightly back
        hp(15, 4, C_L); hp(14, 4, C_D); hp(15, 5, C_M)
        # Gentle expressive eye with white glint
        hp(18, 6, EYE_P); hp(17, 5, EYE_W)

        # 6. MAJESTIC BRANCHING GOLDEN-IVORY ROYAL ANTLERS (sweeping crown!)
        for ax, ay, ac in (
            (17, 4, ANT_D), (16, 3, ANT_M), (17, 3, ANT_HI),
            (15, 2, ANT_M), (16, 2, ANT_HI), (18, 2, ANT_HI), (19, 3, ANT_M),
            (14, 1, ANT_HI),(16, 1, ANT_HI), (18, 1, ANT_HI), (20, 2, ANT_HI),
            (13, 2, ANT_M),
        ):
            hp(ax, ay, ac)

        # 7. Near slender deer legs (delicate tapering cannon bone & cloven hoof)
        for (lx_top, s_off) in ((6, step), (14, -step)):
            hp(lx_top, 14, C_L); hp(lx_top + 1, 14, C_M)
            hp(lx_top + s_off, 15, C_L); hp(lx_top + 1 + s_off, 15, C_D)
            for ly in range(16, 21):
                hp(lx_top + s_off, ly, C_HI if ly < 18 else C_M)
            hp(lx_top + s_off, 21, HOOF)

    elif direction == 0:  # Facing Down (Regal front 3/4 view with symmetrical antler rack!)
        # Slender sculpted chest & white ruff
        for yy in range(10, 16):
            x0, x1 = (9, 15) if yy in (10, 15) else (8, 16)
            for xx in range(x0, x1):
                col = C_HI if (10 <= xx <= 13 and yy <= 13) else (C_L if yy <= 12 else (C_M if yy <= 14 else C_D))
                p(xx, yy, col)
        # 4 slender front legs with clean gap
        l_off = 1 if step > 0 else 0
        r_off = 1 if step < 0 else 0
        for lx, dy_l in ((9, l_off), (14, r_off)):
            for ly in range(15, 21 + dy_l):
                p(lx, ly, C_HI if ly < 18 else C_M)
            p(lx, 21 + dy_l, HOOF)
        for lx, dy_l in ((10, r_off), (13, l_off)):
            for ly in range(15, 20 + dy_l):
                p(lx, ly, C_D)
            p(lx, 20 + dy_l, HOOF)
        # Graceful slender neck & sculpted face
        for yy in range(5, 11):
            for xx in range(10, 14):
                p(xx, yy, C_HI if xx in (11, 12) else C_L)
        p(10, 9, C_M); p(13, 9, C_M); p(11, 10, NOSE); p(12, 10, NOSE)
        # Eyes & leaf ears
        p(10, 7, EYE_P); p(13, 7, EYE_P); p(10, 6, EYE_W); p(13, 6, EYE_W)
        p(8, 5, C_D); p(9, 5, C_L); p(14, 5, C_L); p(15, 5, C_D)
        # Wide symmetrical royal antler crown!
        for ax, ay, ac in (
            (10, 4, ANT_D), (9, 3, ANT_M), (8, 2, ANT_HI), (7, 1, ANT_HI), (9, 1, ANT_HI), (6, 2, ANT_M),
            (13, 4, ANT_D), (14, 3, ANT_M), (15, 2, ANT_HI), (16, 1, ANT_HI), (14, 1, ANT_HI), (17, 2, ANT_M),
        ):
            p(ax, ay, ac)

    else:  # Facing Up (Rear 3/4 view with white bobbed tail & towering antlers ahead!)
        # Symmetrical antler crown rising above head
        for ax, ay, ac in (
            (10, 4, ANT_D), (9, 3, ANT_M), (8, 2, ANT_HI), (7, 1, ANT_HI), (9, 1, ANT_HI),
            (13, 4, ANT_D), (14, 3, ANT_M), (15, 2, ANT_HI), (16, 1, ANT_HI), (14, 1, ANT_HI),
        ):
            p(ax, ay, ac)
        p(8, 5, C_D); p(9, 5, C_L); p(14, 5, C_L); p(15, 5, C_D)
        for yy in range(5, 10):
            p(10, yy, C_L); p(11, yy, C_HI); p(12, yy, C_L); p(13, yy, C_M)
        # Sculpted hindquarters
        for yy in range(10, 16):
            x0, x1 = (9, 15) if yy in (10, 15) else (8, 16)
            for xx in range(x0, x1):
                col = C_HI if (xx < 12 and yy <= 12) else (C_L if yy <= 13 else (C_M if yy == 14 else C_D))
                p(xx, yy, col)
        # Fluffy bobbed white deer tail centered on rump
        p(11, 11, C_HI); p(12, 11, C_HI); p(11, 12, C_HI); p(12, 12, C_L); p(11, 13, C_M)
        l_off = 1 if step > 0 else 0
        r_off = 1 if step < 0 else 0
        for lx, dy_l in ((9, l_off), (14, r_off)):
            for ly in range(15, 21 + dy_l):
                p(lx, ly, C_L if ly < 18 else C_D)
            p(lx, 21 + dy_l, HOOF)

    return add_1px_outline(im, OUT)


def make_elven_deer_sheet():
    """Creates a 72x96 (3 cols x 4 rows of 24x24) 5-tone volumetric White Woodland Hart sheet."""
    sheet = Image.new('RGBA', (72, 96), (0, 0, 0, 0))
    for d_idx in range(4):
        for f_idx in range(3):
            sheet.alpha_composite(draw_single_hart_frame(f_idx, d_idx), (f_idx * 24, d_idx * 24))
    return sheet


# --------------------------------------------------------------------------
# Ancient Forest Ents (32x36 cells -> 96x144 3x4 sheets) — 3 Distinct Variants!
# --------------------------------------------------------------------------
def draw_single_ent_frame(frame, direction, bark_ramp, leaf_ramp, beard_ramp, eye_col, birch_stripes=False, blossoms=False):
    """Draws a towering 32x36 hand-pixelled Middle-earth Ent (Treebeard / Forest Shepherd):
    tapered gnarled trunk with bark ridges, clear air-gapped curved branch-arms with sprouting
    twig fingers, heavy root-legs in organic stride, clear expressive ancient face with arched
    mossy brows & luminous eyes, ragged hanging moss-vine beard, and protruding tree-branch crown."""
    im = Image.new('RGBA', (32, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    px = im.load()

    OUT = (28, 20, 22, 255)
    B_HI, B_L, B_M, B_D, B_SH = [(*c, 255) for c in bark_ramp]
    L_SH, L_D, L_M, L_L, L_HI = [(*c, 255) for c in leaf_ramp]
    M_D, M_M, M_L = [(*c, 255) for c in beard_ramp]
    EYE_C = (*eye_col, 255)
    EYE_HI = (255, 252, 226, 255)
    BROW = (24, 16, 18, 255)

    step = -1 if frame == 1 else (1 if frame == 2 else 0)
    bob = -1 if frame in (1, 2) else 0

    def p(x, y, c):
        yy = y + bob
        if 0 <= x < 32 and 0 <= yy < 36:
            px[x, yy] = c

    def leaf_puff(cx, cy, r):
        def e(x, y, rr, col):
            d.ellipse([round(x - rr), round(y + bob - rr), round(x + rr), round(y + bob + rr)], fill=col)
        e(cx, cy, r, L_SH)
        e(cx - r * 0.12, cy - r * 0.12, r * 0.85, L_D)
        e(cx - r * 0.24, cy - r * 0.26, r * 0.60, L_M)
        e(cx - r * 0.34, cy - r * 0.38, r * 0.34, L_L)
        if r >= 4:
            e(cx - r * 0.42, cy - r * 0.46, max(1.0, r * 0.16), L_HI)

    if direction == 0:  # Facing Down (Wise ancient Treebeard silhouette!)
        # 1. Sturdy wide-set gnarled root-legs lifting in heavy forest stride (y=26..34)
        l_lift = -2 if step > 0 else 0
        r_lift = -2 if step < 0 else 0
        for (lx0, lx1, lift) in ((10, 13, l_lift), (18, 21, r_lift)):
            for yy in range(25, 34 + lift):
                for xx in range(lx0, lx1 + 1):
                    col = B_HI if xx == lx0 else (B_L if xx == lx0 + 1 else (B_M if xx == lx0 + 2 else B_D))
                    if (yy + xx) % 5 == 0:
                        col = B_SH
                    p(xx, yy, col)
            # Flared grasping root-toes
            p(lx0 - 1, 33 + lift, B_L); p(lx0 - 2, 34 + lift, B_M)
            p(lx1 + 1, 33 + lift, B_D); p(lx1 + 2, 34 + lift, B_SH)
            p(lx0 + 1, 34 + lift, B_L); p(lx0 + 2, 34 + lift, B_D)

        # 2. Organic hourglass gnarled trunk: broad shoulders (y=12..16), narrower twisted waist (y=19..23), flared hips!
        for yy in range(11, 27):
            if yy <= 15: half_w = 6
            elif yy <= 18: half_w = 5
            elif yy <= 23: half_w = 4
            else: half_w = 5
            for xx in range(16 - half_w, 16 + half_w):
                dx = xx - 16
                if dx <= -3: col = B_HI if yy % 3 != 0 else B_L
                elif dx < 0: col = B_L if (xx + yy) % 4 != 0 else B_M
                elif dx < 2: col = B_M if (xx + yy) % 3 != 0 else B_D
                else: col = B_D if dx < 4 else B_SH
                if birch_stripes and yy % 4 == 0 and abs(dx) < 3 and (xx % 2 == 0):
                    col = B_SH
                p(xx, yy, col)
        # Twisted bark grain fissures
        for fy in range(16, 25):
            if fy % 2 == 0: p(13, fy, B_SH)
            if fy % 3 == 0: p(18, fy, B_SH)

        # 3. Expressive Gnarled Branch-Arms arcing OUT from shoulders with clear air-gap & leaf-sprouting twigs!
        for side, sw in ((-1, step), (1, -step)):
            # Shoulder bough reaching outward
            sx = 9 if side < 0 else 22
            for dx_b in range(3):
                bx = sx + side * dx_b
                by = 14 + (1 if dx_b == 2 else 0)
                p(bx, by, B_HI if side < 0 else B_M)
                p(bx, by + 1, B_L if side < 0 else B_D)
                p(bx, by + 2, B_D)
            # Bent gnarled forearm hanging down with space beside waist!
            ex = sx + side * 3
            for dy_a in range(10):
                ay = 16 + dy_a
                ax = ex + (side if dy_a in (2, 3, 4) else 0) + (sw if dy_a >= 6 else 0)
                p(ax, ay, B_L if side < 0 else B_M)
                p(ax + side, ay, B_M if side < 0 else B_D)
                if dy_a == 4:
                    p(ax + side * 2, ay, L_M); p(ax + side * 2, ay - 1, L_L)  # elbow sprout!
            # Spreading gnarled twig fingers
            hx = ex + sw
            p(hx - 1, 26, B_L); p(hx, 27, B_M); p(hx + 1, 26, B_D); p(hx + side * 2, 27, B_SH)

        # 4. CLEAR, WISE ANCIENT ENT FACE (y=12..17) — unobstructed by canopy!
        # Thick overhanging mossy wooden brows
        for xx in range(11, 21):
            p(xx, 12, M_M if xx % 2 == 0 else M_L)
            p(xx, 13, BROW)
            p(xx, 14, BROW)
            p(xx, 15, BROW)
        # Luminous deep-set Ent eyes (2px bright glowing pupils!)
        p(12, 14, EYE_C); p(13, 14, EYE_HI); p(13, 15, EYE_C)
        p(18, 14, EYE_HI); p(19, 14, EYE_C); p(18, 15, EYE_C)
        # Sculpted knotted wooden nose bridge between eyes
        p(15, 13, B_L); p(16, 13, B_M)
        p(15, 14, B_HI); p(16, 14, B_L)
        p(15, 15, B_L); p(16, 15, B_M)
        p(15, 16, B_M); p(16, 16, B_D)

        # 5. Flowing Ragged Hanging Moss-Vine Ent Beard (organic vertical strands, NOT a flat diamond!)
        beard_strands = [
            (12, 17, 22), (13, 17, 24), (14, 17, 26), (15, 17, 25),
            (16, 17, 27), (17, 17, 25), (18, 17, 23), (19, 17, 21),
        ]
        for bx, by0, by1 in beard_strands:
            for yy in range(by0, by1):
                c_b = M_L if (yy < by0 + 3 and bx < 16) else (M_M if yy < by1 - 2 else M_D)
                p(bx, yy, c_b)

        # 6. Crooked Antler-Like Upper Tree Branches & Raised Volumetric Living Canopy (y=1..11)
        d.line([(11, 11 + bob), (4, 5 + bob)], fill=B_M, width=2)
        d.line([(20, 11 + bob), (27, 5 + bob)], fill=B_D, width=2)
        d.line([(16, 10 + bob), (16, 2 + bob)], fill=B_L, width=2)
        # Protruding twig tips visible outside foliage
        p(3, 4, B_L); p(2, 3, B_D); p(28, 4, B_D); p(29, 3, B_SH); p(16, 1, B_L)
        for cx, cy, cr in ((9, 7, 5), (22, 7, 5), (16, 5, 6), (12, 9, 3), (20, 9, 3)):
            leaf_puff(cx, cy, cr)
        # Moss tufts perched on shoulders
        leaf_puff(9, 13, 2.5); leaf_puff(22, 13, 2.5)
        if blossoms:
            for bx, by in ((10, 5), (16, 3), (22, 6), (13, 8)):
                p(bx, by, (252, 250, 236, 255))

    elif direction in (1, 2):  # Side profile (2=Right, 1=Left mirrored — classic stooped Treebeard gait!)
        flip = (direction == 1)

        def sp(x, y, c):
            p(31 - x if flip else x, y, c)

        # 1. Far root-leg stepping opposite & far branch-arm swinging forward
        lx_far = 16 - step * 3
        for yy in range(25, 34):
            sp(lx_far, yy, B_SH); sp(lx_far + 1, yy, B_D); sp(lx_far + 2, yy, B_SH)
        sp(lx_far + 3, 34, B_SH)
        # Far arm swinging out in front of chest
        for dy in range(10):
            ax = 21 - step * 2 + (1 if dy >= 5 else 0)
            sp(ax, 16 + dy, B_D); sp(ax + 1, 16 + dy, B_SH)

        # 2. Gently stooped organic tree-trunk torso (narrower waist, mossy hunched back!)
        for yy in range(11, 27):
            lean = 2 if yy < 16 else (1 if yy < 21 else 0)
            x0_t = 11 + lean if yy < 17 else (12 + lean if yy < 23 else 11)
            x1_t = 20 + lean if yy < 18 else (18 + lean if yy < 23 else 19)
            for xx in range(x0_t, x1_t):
                dx = xx - x0_t
                col = B_HI if dx <= 1 else (B_L if dx <= 3 else (B_M if dx <= 5 else (B_D if dx <= 6 else B_SH)))
                if birch_stripes and yy % 4 == 0 and dx in (2, 4):
                    col = B_SH
                sp(xx, yy, col)

        # 3. Near gnarled root-leg striding clearly forward/back
        lx_near = 14 + step * 3
        for yy in range(25, 34):
            sp(lx_near, yy, B_HI); sp(lx_near + 1, yy, B_L); sp(lx_near + 2, yy, B_M); sp(lx_near + 3, yy, B_D)
        sp(lx_near - 1, 34, B_L); sp(lx_near + 4, 34, B_D)

        # 4. Near bent branch-arm swinging with elbow crook & twig hand
        for dy in range(11):
            ax = 13 + step * 2 - (1 if dy in (3, 4, 5) else 0) + (1 if dy >= 7 else 0)
            sp(ax, 15 + dy, B_HI); sp(ax + 1, 15 + dy, B_L); sp(ax + 2, 15 + dy, B_D)
        sp(14 + step * 2, 26, B_L); sp(16 + step * 2, 27, B_M); sp(13 + step * 2, 27, B_D)

        # 5. Wise side-profile Ent face: mossy brow, luminous eye, knotted nose & flowing ragged beard!
        for xx in range(19, 23):
            sp(xx, 12, M_L)
            sp(xx, 13, BROW); sp(xx, 14, BROW); sp(xx, 15, BROW)
        sp(20, 14, EYE_HI); sp(21, 14, EYE_C); sp(21, 15, EYE_C)
        sp(23, 14, B_L); sp(24, 15, B_M); sp(23, 15, B_L)  # proud wooden nose!
        for bx, by1 in ((20, 26), (21, 25), (22, 23)):
            for yy in range(17, by1):
                sp(bx, yy, M_L if yy < 20 else (M_M if yy < by1 - 2 else M_D))

        # 6. Branching boughs & raised volumetric canopy crown
        cx_l = (lambda x: 31 - x) if flip else (lambda x: x)
        d.line([(cx_l(14), 11 + bob), (cx_l(7), 5 + bob)], fill=B_M, width=2)
        d.line([(cx_l(19), 11 + bob), (cx_l(25), 5 + bob)], fill=B_L, width=2)
        sp(6, 4, B_D); sp(26, 4, B_L)
        for cx, cy, cr in ((12, 7, 5), (17, 5, 6), (22, 8, 4), (15, 10, 3)):
            leaf_puff(cx_l(cx), cy, cr)
        leaf_puff(cx_l(11), 14, 3)  # mossy hunchback shoulder
        if blossoms:
            for bx, by in ((12, 5), (17, 4), (21, 7)):
                sp(bx, by, (252, 250, 236, 255))

    else:  # Facing Up (Rear view — gnarled mossy bark back, open branch arms & full canopy!)
        l_lift = -2 if step > 0 else 0
        r_lift = -2 if step < 0 else 0
        for (lx0, lx1, lift) in ((10, 13, l_lift), (18, 21, r_lift)):
            for yy in range(25, 34 + lift):
                for xx in range(lx0, lx1 + 1):
                    p(xx, yy, B_L if xx == lx0 else (B_M if xx <= lx0 + 2 else B_D))
            p(lx0 - 1, 33 + lift, B_M); p(lx1 + 1, 33 + lift, B_D)
        for yy in range(12, 27):
            half_w = 6 if yy <= 16 else (4 if yy <= 23 else 5)
            for xx in range(16 - half_w, 16 + half_w):
                dx = xx - 16
                col = B_L if dx < -2 else (B_M if dx < 2 else (B_D if dx < 4 else B_SH))
                if (xx + yy) % 6 == 0: col = B_D
                p(xx, yy, col)
        for side, sw in ((-1, step), (1, -step)):
            sx = 9 if side < 0 else 22
            for dx_b in range(3):
                p(sx + side * dx_b, 14 + (1 if dx_b == 2 else 0), B_M)
                p(sx + side * dx_b, 15 + (1 if dx_b == 2 else 0), B_D)
            ex = sx + side * 3
            for dy_a in range(10):
                ax = ex + (side if dy_a in (2, 3, 4) else 0) + (sw if dy_a >= 6 else 0)
                p(ax, 16 + dy_a, B_M); p(ax + side, 16 + dy_a, B_D)
        d.line([(11, 11 + bob), (4, 5 + bob)], fill=B_M, width=2)
        d.line([(20, 11 + bob), (27, 5 + bob)], fill=B_D, width=2)
        for cx, cy, cr in ((10, 7, 5), (22, 7, 5), (16, 5, 6), (13, 11, 4), (19, 11, 4), (16, 14, 4)):
            leaf_puff(cx, cy, cr)
        if blossoms:
            for bx, by in ((11, 6), (16, 4), (21, 8), (16, 12)):
                p(bx, by, (252, 250, 236, 255))

    return add_1px_outline(im, OUT)


def draw_single_juvenile_ent_frame(frame, direction, bark_ramp, leaf_ramp, eye_col):
    """Draws a beardless 32x36 juvenile / sapling Ent (Bregalad / Quickbeam vibe):
    shorter & slimmer upright sapling stature (feet at y=34, crown at y=6), smooth young bark,
    clean beardless wooden chin with gentle smile, bright curious eyes beneath thin leaf-brows,
    agile twig-arms with fresh elbow leaf-sprouts, and a perky forked sapling crown."""
    im = Image.new('RGBA', (32, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    px = im.load()

    OUT = (28, 20, 22, 255)
    B_HI, B_L, B_M, B_D, B_SH = [(*c, 255) for c in bark_ramp]
    L_SH, L_D, L_M, L_L, L_HI = [(*c, 255) for c in leaf_ramp]
    EYE_C = (*eye_col, 255)
    EYE_HI = (255, 254, 236, 255)
    BROW = (26, 18, 20, 255)

    step = -1 if frame == 1 else (1 if frame == 2 else 0)
    bob = -1 if frame in (1, 2) else 0

    def p(x, y, c):
        yy = y + bob
        if 0 <= x < 32 and 0 <= yy < 36:
            px[x, yy] = c

    def leaf_puff(cx, cy, r):
        def e(x, y, rr, col):
            d.ellipse([round(x - rr), round(y + bob - rr), round(x + rr), round(y + bob + rr)], fill=col)
        e(cx, cy, r, L_SH)
        e(cx - r * 0.12, cy - r * 0.12, r * 0.84, L_D)
        e(cx - r * 0.24, cy - r * 0.26, r * 0.62, L_M)
        e(cx - r * 0.34, cy - r * 0.36, r * 0.38, L_L)
        if r >= 3.5:
            e(cx - r * 0.40, cy - r * 0.44, max(1.0, r * 0.18), L_HI)

    if direction == 0:  # Facing Down — youthful, beardless, bright-eyed sapling Ent!
        # 1. Nimble root-legs (y=27..34)
        l_lift = -2 if step > 0 else 0
        r_lift = -2 if step < 0 else 0
        for (lx0, lx1, lift) in ((11, 13, l_lift), (18, 20, r_lift)):
            for yy in range(27, 34 + lift):
                for xx in range(lx0, lx1 + 1):
                    col = B_HI if xx == lx0 else (B_L if xx == lx0 + 1 else B_M)
                    if (yy + xx) % 7 == 0:
                        col = B_D
                    p(xx, yy, col)
            p(lx0 - 1, 34 + lift, B_L); p(lx0, 34 + lift, B_HI)
            p(lx1, 34 + lift, B_M); p(lx1 + 1, 34 + lift, B_D)

        # 2. Slim upright young sapling trunk: rounded head (y=15..21), slender waist (y=22..25), hips (y=26..27)
        for yy in range(15, 28):
            if yy <= 20: half_w = 5
            elif yy == 21: half_w = 4
            elif yy <= 25: half_w = 3
            else: half_w = 4
            for xx in range(16 - half_w, 16 + half_w):
                dx = xx - 16
                if dx <= -3: col = B_HI
                elif dx < 0: col = B_HI if yy % 4 == 0 else B_L
                elif dx < 2: col = B_L if (xx + yy) % 4 == 0 else B_M
                else: col = B_D if dx < 4 else B_SH
                p(xx, yy, col)
        # Subtle young bark dimple & fresh hip sprout
        p(14, 24, B_D); p(18, 25, L_M); p(19, 24, L_L)

        # 3. Agile curved young branch-arms with clear air-gap & fresh leaf sprouts!
        for side, sw in ((-1, step), (1, -step)):
            sx = 11 if side < 0 else 20
            for dx_b in range(3):
                bx = sx + side * dx_b
                by = 19 + (1 if dx_b == 2 else 0)
                p(bx, by, B_HI if side < 0 else B_L)
                p(bx, by + 1, B_L if side < 0 else B_M)
            ex = sx + side * 3
            for dy_a in range(7):
                ay = 21 + dy_a
                ax = ex + (side if dy_a in (1, 2, 3) else 0) + (sw if dy_a >= 5 else 0)
                p(ax, ay, B_L if side < 0 else B_M)
                p(ax + side, ay, B_M if side < 0 else B_D)
                if dy_a == 2:
                    p(ax + side * 2, ay, L_L); p(ax + side * 2, ay - 1, L_HI)
            hx = ex + sw
            p(hx - 1, 28, B_L); p(hx, 29, B_M); p(hx + 1, 28, B_D)

        # 4. CLEAN BEARDLESS YOUTHFUL FACE (y=15..21) — bright curious eyes & gentle wooden smile!
        # Thin fresh leaf-brows (no heavy elderly moss shelf)
        for xx in (12, 13, 14, 17, 18, 19):
            p(xx, 15, L_L if xx in (13, 18) else L_M)
        # Eye sockets & big bright glowing eyes
        for xx in (12, 13, 14, 17, 18, 19):
            p(xx, 16, BROW); p(xx, 17, BROW)
        p(12, 16, EYE_HI); p(13, 16, EYE_C); p(12, 17, EYE_C); p(13, 17, EYE_C)
        p(18, 16, EYE_HI); p(19, 16, EYE_C); p(18, 17, EYE_C); p(19, 17, EYE_C)
        # Cute small wooden nose
        p(15, 17, B_HI); p(16, 17, B_L)
        p(15, 18, B_L); p(16, 18, B_M)
        # Smooth beardless cheeks, gentle smile & clean rounded wooden chin!
        p(14, 19, B_HI); p(15, 19, B_L); p(16, 19, B_L); p(17, 19, B_M)
        p(14, 20, B_L); p(15, 20, B_SH); p(16, 20, B_SH); p(17, 20, B_M)  # gentle smile!
        p(14, 21, B_L); p(15, 21, B_L); p(16, 21, B_M); p(17, 21, B_D)    # clean beardless chin!

        # 5. Perky Forked Young Sapling Twigs & Fresh Vibrant Leaf Crown (y=6..15)
        d.line([(12, 15 + bob), (7, 9 + bob)], fill=B_L, width=2)
        d.line([(19, 15 + bob), (24, 9 + bob)], fill=B_M, width=2)
        d.line([(16, 14 + bob), (16, 7 + bob)], fill=B_L, width=2)
        p(6, 8, B_L); p(25, 8, B_D); p(16, 6, B_HI)
        for cx, cy, cr in ((10, 11, 3.8), (21, 11, 3.8), (16, 9, 4.6), (13, 13, 2.4), (19, 13, 2.4)):
            leaf_puff(cx, cy, cr)
        # Tiny bright young sprout tips
        p(8, 8, L_HI); p(23, 8, L_HI); p(15, 6, L_L)

    elif direction in (1, 2):  # Side profile — upright eager sapling gait, completely beardless!
        flip = (direction == 1)

        def sp(x, y, c):
            p(31 - x if flip else x, y, c)

        # 1. Far root-leg & far young branch-arm
        lx_far = 15 - step * 2
        for yy in range(26, 34):
            sp(lx_far, yy, B_SH); sp(lx_far + 1, yy, B_D)
        sp(lx_far + 2, 34, B_SH)
        for dy in range(8):
            ax = 20 - step * 2 + (1 if dy >= 4 else 0)
            sp(ax, 20 + dy, B_D); sp(ax + 1, 20 + dy, B_SH)

        # 2. Upright slender sapling trunk (no elderly hunchback!)
        for yy in range(15, 28):
            lean = 1 if yy < 19 else 0
            x0_t = 12 + lean if yy <= 21 else (13 if yy <= 25 else 12)
            x1_t = 20 + lean if yy <= 20 else (18 if yy <= 25 else 19)
            for xx in range(x0_t, x1_t):
                dx = xx - x0_t
                col = B_HI if dx <= 1 else (B_L if dx <= 3 else (B_M if dx <= 5 else B_D))
                sp(xx, yy, col)

        # 3. Near nimble root-leg
        lx_near = 14 + step * 2
        for yy in range(26, 34):
            sp(lx_near, yy, B_HI); sp(lx_near + 1, yy, B_L); sp(lx_near + 2, yy, B_M)
        sp(lx_near - 1, 34, B_L); sp(lx_near + 3, 34, B_D)

        # 4. Near agile young branch-arm with elbow sprout
        for dy in range(9):
            ax = 14 + step * 2 - (1 if dy in (2, 3, 4) else 0) + (1 if dy >= 6 else 0)
            sp(ax, 19 + dy, B_HI); sp(ax + 1, 19 + dy, B_L)
            if dy == 3:
                sp(ax - 1, 19 + dy, L_L); sp(ax - 2, 18 + dy, L_HI)
        sp(14 + step * 2, 28, B_L); sp(16 + step * 2, 29, B_M)

        # 5. Clean Beardless Side-Profile Face: leaf-brow, bright eye, cute nose, smooth chin!
        for xx in (18, 19, 20):
            sp(xx, 15, L_L)
            sp(xx, 16, BROW); sp(xx, 17, BROW)
        sp(19, 16, EYE_HI); sp(20, 16, EYE_C); sp(19, 17, EYE_C); sp(20, 17, EYE_C)
        sp(21, 17, B_HI); sp(22, 18, B_L); sp(21, 18, B_L)  # cute wooden nose
        # Clean smooth beardless jaw & tiny smile!
        sp(18, 19, B_L); sp(19, 19, B_L); sp(20, 19, B_M)
        sp(18, 20, B_L); sp(19, 20, B_SH); sp(20, 20, B_M)
        sp(18, 21, B_L); sp(19, 21, B_M)

        # 6. Perky forked twigs & fresh sapling crown
        cx_l = (lambda x: 31 - x) if flip else (lambda x: x)
        d.line([(cx_l(15), 15 + bob), (cx_l(10), 9 + bob)], fill=B_L, width=2)
        d.line([(cx_l(18), 15 + bob), (cx_l(22), 9 + bob)], fill=B_L, width=2)
        sp(9, 8, B_M); sp(23, 8, B_HI)
        for cx, cy, cr in ((13, 11, 3.8), (17, 9, 4.6), (20, 11, 3.2)):
            leaf_puff(cx_l(cx), cy, cr)
        sp(11, 8, L_HI); sp(21, 8, L_HI)

    else:  # Facing Up (Rear view — slim upright sapling back & fresh leafy crown!)
        l_lift = -2 if step > 0 else 0
        r_lift = -2 if step < 0 else 0
        for (lx0, lx1, lift) in ((11, 13, l_lift), (18, 20, r_lift)):
            for yy in range(27, 34 + lift):
                for xx in range(lx0, lx1 + 1):
                    p(xx, yy, B_L if xx == lx0 else (B_M if xx == lx0 + 1 else B_D))
            p(lx0 - 1, 34 + lift, B_M); p(lx1 + 1, 34 + lift, B_D)
        for yy in range(15, 28):
            half_w = 5 if yy <= 20 else (3 if yy <= 25 else 4)
            for xx in range(16 - half_w, 16 + half_w):
                dx = xx - 16
                col = B_L if dx < -1 else (B_M if dx < 2 else B_D)
                p(xx, yy, col)
        for side, sw in ((-1, step), (1, -step)):
            sx = 11 if side < 0 else 20
            for dx_b in range(3):
                p(sx + side * dx_b, 19 + (1 if dx_b == 2 else 0), B_M)
                p(sx + side * dx_b, 20 + (1 if dx_b == 2 else 0), B_D)
            ex = sx + side * 3
            for dy_a in range(7):
                ax = ex + (side if dy_a in (1, 2, 3) else 0) + (sw if dy_a >= 5 else 0)
                p(ax, 21 + dy_a, B_M); p(ax + side, 21 + dy_a, B_D)
                if dy_a == 2:
                    p(ax + side * 2, 21 + dy_a, L_M)
        d.line([(12, 15 + bob), (7, 9 + bob)], fill=B_M, width=2)
        d.line([(19, 15 + bob), (24, 9 + bob)], fill=B_D, width=2)
        for cx, cy, cr in ((10, 11, 3.8), (21, 11, 3.8), (16, 9, 4.6), (14, 14, 3.2), (18, 14, 3.2)):
            leaf_puff(cx, cy, cr)

    return add_1px_outline(im, OUT)


def make_ent_sheet(variant='elder_oak'):
    """Creates a 96x144 (3 cols x 4 rows of 32x36) Forest Ent spritesheet (adult & beardless juvenile)."""
    if variant == 'oak_young':
        # Brighter, smoother young oak sapling bark & vibrant fresh spring-emerald canopy!
        bark = [(154, 112, 78), (124, 86, 58), (96, 66, 44), (70, 46, 32), (46, 30, 22)]
        leaf = [(24, 72, 46), (38, 108, 56), (62, 148, 72), (104, 188, 92), (162, 224, 122)]
        eye = (254, 212, 92)
        sheet = Image.new('RGBA', (96, 144), (0, 0, 0, 0))
        for d_idx in range(4):
            for f_idx in range(3):
                sheet.alpha_composite(
                    draw_single_juvenile_ent_frame(f_idx, d_idx, bark, leaf, eye),
                    (f_idx * 32, d_idx * 36),
                )
        return sheet

    if variant == 'beech_young':
        # Supple golden-russet beech sapling bark & luminous sunlit autumn-gold foliage!
        bark = [(178, 142, 106), (148, 114, 82), (118, 88, 62), (88, 64, 46), (58, 42, 32)]
        leaf = [(106, 58, 26), (158, 94, 36), (208, 144, 48), (242, 192, 76), (255, 236, 142)]
        eye = (168, 250, 134)
        sheet = Image.new('RGBA', (96, 144), (0, 0, 0, 0))
        for d_idx in range(4):
            for f_idx in range(3):
                sheet.alpha_composite(
                    draw_single_juvenile_ent_frame(f_idx, d_idx, bark, leaf, eye),
                    (f_idx * 32, d_idx * 36),
                )
        return sheet

    if variant == 'autumn_beech':
        bark = [(158, 124, 92), (128, 96, 68), (98, 72, 50), (72, 52, 38), (48, 34, 28)]
        leaf = [(86, 46, 24), (136, 78, 32), (188, 124, 42), (228, 174, 62), (252, 222, 118)]
        beard = [(52, 84, 46), (86, 124, 60), (134, 166, 78)]
        eye = (152, 242, 116)
        birch, blos = False, False
    elif variant == 'silver_mallorn':
        bark = [(232, 230, 224), (202, 200, 196), (164, 164, 164), (124, 126, 130), (86, 88, 94)]
        leaf = [(32, 80, 52), (56, 116, 64), (102, 156, 78), (166, 202, 92), (232, 238, 138)]
        beard = [(56, 108, 76), (92, 148, 98), (146, 194, 128)]
        eye = (134, 236, 252)
        birch, blos = True, True
    else:  # elder_oak (Fangorn Treebeard classic!)
        bark = [(134, 92, 62), (104, 68, 44), (78, 50, 34), (56, 36, 26), (38, 24, 20)]
        leaf = [(18, 58, 42), (30, 88, 52), (48, 124, 66), (82, 162, 82), (134, 202, 108)]
        beard = [(54, 92, 56), (92, 134, 78), (144, 178, 112)]
        eye = (252, 198, 72)
        birch, blos = False, False

    sheet = Image.new('RGBA', (96, 144), (0, 0, 0, 0))
    for d_idx in range(4):
        for f_idx in range(3):
            sheet.alpha_composite(
                draw_single_ent_frame(f_idx, d_idx, bark, leaf, beard, eye, birch, blos),
                (f_idx * 32, d_idx * 36),
            )
    return sheet


def build_all_elven_characters():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---- 8 ELVEN MEN ----
    specs = {
        'elven_aelindor': dict(
            hair_rgb=(92, 98, 116), tunic_rgb=(36, 98, 108), trim_rgb=(242, 206, 96),
            eye_rgb=(96, 178, 204), boot_rgb=(54, 46, 56), gender='male',
            headpiece='gold_circlet', cloak_rgb=(28, 72, 86), src_file='chara_1.png',
            skin_rgb=(242, 206, 174),
        ),
        'elven_thalorien': dict(
            hair_rgb=(176, 88, 52), tunic_rgb=(66, 78, 102), trim_rgb=(214, 224, 238),
            eye_rgb=(112, 168, 208), boot_rgb=(52, 44, 46), gender='male',
            apron_rgb=(188, 198, 212), src_file='chara_4.png',
            skin_rgb=(196, 146, 106),
        ),
        'elven_caelumir': dict(
            hair_rgb=(88, 56, 38), tunic_rgb=(42, 106, 68), trim_rgb=(224, 188, 92),
            eye_rgb=(84, 156, 96), boot_rgb=(68, 48, 36), gender='male',
            headpiece='hood', cloak_rgb=(32, 84, 54), src_file='chara_0.png',
            skin_rgb=(212, 172, 134),
        ),
        'elven_orophin': dict(
            hair_rgb=(216, 222, 236), tunic_rgb=(52, 68, 134), trim_rgb=(236, 216, 126),
            eye_rgb=(132, 196, 246), boot_rgb=(44, 46, 74), gender='male',
            headpiece='silver_diadem', gown=True, cloak_rgb=(38, 50, 104), src_file='chara_18.png',
            skin_rgb=(246, 218, 196),
        ),
        'elven_lindirion': dict(
            hair_rgb=(236, 196, 92), tunic_rgb=(142, 54, 74), trim_rgb=(244, 212, 102),
            eye_rgb=(82, 154, 172), boot_rgb=(68, 40, 44), gender='male',
            headpiece='gold_circlet', src_file='chara_12.png',
            skin_rgb=(232, 194, 162),
        ),
        'elven_fingolwen': dict(
            hair_rgb=(212, 218, 228), tunic_rgb=(104, 134, 108), trim_rgb=(234, 202, 108),
            eye_rgb=(92, 146, 122), boot_rgb=(68, 54, 42), gender='male',
            headpiece='silver_diadem', gown=True, src_file='chara_10.png',
            skin_rgb=(138, 94, 68),
        ),
        'elven_belegorn': dict(
            hair_rgb=(228, 204, 134), tunic_rgb=(92, 118, 68), trim_rgb=(218, 176, 86),
            eye_rgb=(88, 152, 188), boot_rgb=(78, 56, 38), gender='male',
            cloak_rgb=(216, 214, 204), src_file='chara_14.png',
            skin_rgb=(198, 152, 112),
        ),
        'elven_calenon': dict(
            hair_rgb=(188, 122, 56), tunic_rgb=(76, 134, 78), trim_rgb=(240, 226, 176),
            eye_rgb=(78, 154, 104), boot_rgb=(74, 54, 40), gender='male',
            apron_rgb=(232, 222, 192), src_file='chara_13.png',
            skin_rgb=(124, 80, 56),
        ),

        # ---- 8 ELVEN WOMEN ----
        'elven_silmariel': dict(
            hair_rgb=(236, 226, 178), tunic_rgb=(142, 196, 190), trim_rgb=(246, 224, 136),
            eye_rgb=(98, 176, 214), boot_rgb=(162, 168, 174), gender='female',
            headpiece='silver_diadem', gown=True, src_file='chara_6.png',
            skin_rgb=(246, 216, 194),
        ),
        'elven_elanor': dict(
            hair_rgb=(44, 42, 56), tunic_rgb=(54, 136, 98), trim_rgb=(234, 240, 244),
            eye_rgb=(78, 174, 146), boot_rgb=(64, 58, 62), gender='female',
            headpiece='hairpin', gown=True, src_file='chara_2.png',
            skin_rgb=(166, 118, 86),
        ),
        'elven_miriel': dict(
            hair_rgb=(234, 208, 142), tunic_rgb=(58, 142, 148), trim_rgb=(244, 208, 104),
            eye_rgb=(88, 166, 196), boot_rgb=(76, 62, 58), gender='female',
            headpiece='gold_circlet', gown=True, src_file='chara_15.png',
            skin_rgb=(224, 184, 148),
        ),
        'elven_idril': dict(
            hair_rgb=(132, 82, 52), tunic_rgb=(196, 142, 58), trim_rgb=(248, 240, 216),
            eye_rgb=(112, 148, 86), boot_rgb=(82, 56, 42), gender='female',
            gown=True, apron_rgb=(248, 244, 232), src_file='chara_6.png',
            skin_rgb=(192, 142, 104),
        ),
        'elven_taurielis': dict(
            hair_rgb=(192, 74, 42), tunic_rgb=(48, 114, 74), trim_rgb=(218, 176, 78),
            eye_rgb=(74, 168, 96), boot_rgb=(68, 46, 36), gender='female',
            headpiece='hairpin', src_file='chara_5.png',
            skin_rgb=(142, 96, 68),
        ),
        'elven_nimloth': dict(
            hair_rgb=(196, 198, 212), tunic_rgb=(112, 74, 138), trim_rgb=(232, 236, 246),
            eye_rgb=(138, 122, 198), boot_rgb=(62, 48, 72), gender='female',
            headpiece='silver_diadem', gown=True, src_file='chara_2.png',
            skin_rgb=(242, 212, 188),
        ),
        'elven_aredhel': dict(
            hair_rgb=(228, 192, 108), tunic_rgb=(136, 122, 178), trim_rgb=(242, 232, 182),
            eye_rgb=(96, 162, 142), boot_rgb=(78, 66, 72), gender='female',
            headpiece='flowers', gown=True, src_file='chara_15.png',
            skin_rgb=(118, 78, 56),
        ),
        'elven_vanya': dict(
            hair_rgb=(232, 236, 246), tunic_rgb=(62, 98, 154), trim_rgb=(246, 232, 148),
            eye_rgb=(116, 192, 244), boot_rgb=(54, 62, 84), gender='female',
            headpiece='silver_diadem', cloak_rgb=(46, 72, 122), src_file='chara_6.png',
            skin_rgb=(208, 168, 132),
        ),

        # ---- 4 ELVEN CHILDREN (2 Boys, 2 Girls — compact child stature!) ----
        'elven_faelar': dict(
            hair_rgb=(188, 92, 52), tunic_rgb=(56, 136, 86), trim_rgb=(242, 206, 98),
            eye_rgb=(88, 164, 124), boot_rgb=(74, 54, 40), gender='child_boy',
            src_file='chara_16.png',
            skin_rgb=(238, 202, 174),
        ),
        'elven_lirien': dict(
            hair_rgb=(238, 224, 168), tunic_rgb=(118, 192, 196), trim_rgb=(248, 232, 152),
            eye_rgb=(96, 178, 214), boot_rgb=(122, 112, 106), gender='child_girl',
            headpiece='flowers', gown=True, src_file='chara_5.png',
            skin_rgb=(194, 148, 112),
        ),
        'elven_tinnu': dict(
            hair_rgb=(104, 68, 44), tunic_rgb=(184, 142, 58), trim_rgb=(88, 146, 82),
            eye_rgb=(88, 152, 104), boot_rgb=(72, 50, 36), gender='child_boy',
            src_file='chara_14.png',
            skin_rgb=(148, 102, 74),
        ),
        'elven_elowen': dict(
            hair_rgb=(230, 196, 112), tunic_rgb=(204, 128, 146), trim_rgb=(248, 238, 198),
            eye_rgb=(92, 164, 138), boot_rgb=(86, 64, 66), gender='child_girl',
            headpiece='flowers', gown=True, src_file='chara_2.png',
            skin_rgb=(124, 82, 58),
        ),
    }

    built_sheets = {}
    for name, kw in specs.items():
        sheet = make_elven_sheet(**kw)
        sheet.save(os.path.join(OUT_DIR, f'{name}.png'))
        built_sheets[name] = sheet

    # ---- CUSTOM 32x32 ELVEN WORK ACTION SHEETS ----
    make_custom_station_sheet(built_sheets['elven_lindirion'], 'lute').save(
        os.path.join(OUT_DIR, 'elven_lindirion_harp.png')
    )
    make_custom_station_sheet(built_sheets['elven_caelumir'], 'bow').save(
        os.path.join(OUT_DIR, 'elven_caelumir_bow.png')
    )
    make_custom_station_sheet(built_sheets['elven_taurielis'], 'bow').save(
        os.path.join(OUT_DIR, 'elven_taurielis_bow.png')
    )
    make_custom_station_sheet(built_sheets['elven_elanor'], 'herbs').save(
        os.path.join(OUT_DIR, 'elven_elanor_herbs.png')
    )
    make_custom_station_sheet(built_sheets['elven_miriel'], 'loom').save(
        os.path.join(OUT_DIR, 'elven_miriel_loom.png')
    )
    make_custom_station_sheet(built_sheets['elven_vanya'], 'lamp_pole').save(
        os.path.join(OUT_DIR, 'elven_vanya_lamp.png')
    )
    make_transplanted_action_sheet(
        'farm_hoe_01_32x32.png', built_sheets['elven_thalorien'], HEAD_OFFSETS_HOE,
        tunic_base=(84, 98, 126), tunic_dark=(52, 62, 82),
        tool_modifier=mod_starfire_hammer,
        skin_rgb=specs['elven_thalorien']['skin_rgb'],
    ).save(os.path.join(OUT_DIR, 'elven_thalorien_forge.png'))
    make_transplanted_action_sheet(
        'farm_shovel_01_32x32.png', built_sheets['elven_idril'], HEAD_OFFSETS_SHOVEL,
        tunic_base=(196, 142, 58), tunic_dark=(142, 98, 42),
        tool_modifier=mod_baker_peel,
        skin_rgb=specs['elven_idril']['skin_rgb'],
    ).save(os.path.join(OUT_DIR, 'elven_idril_bake.png'))
    make_transplanted_action_sheet(
        'farm_watering_01_32x32.png', built_sheets['elven_aredhel'], HEAD_OFFSETS_WATER,
        tunic_base=(136, 122, 178), tunic_dark=(96, 84, 134),
        skin_rgb=specs['elven_aredhel']['skin_rgb'],
    ).save(os.path.join(OUT_DIR, 'elven_aredhel_water.png'))
    make_transplanted_action_sheet(
        'farm_watering_01_32x32.png', built_sheets['elven_calenon'], HEAD_OFFSETS_WATER,
        tunic_base=(76, 134, 78), tunic_dark=(48, 92, 54),
        skin_rgb=specs['elven_calenon']['skin_rgb'],
    ).save(os.path.join(OUT_DIR, 'elven_calenon_water.png'))

    # ---- ELVEN STEEDS, WHITE SWANS & WOODLAND DEER ----
    elven_coat = [(252, 252, 255), (236, 240, 248), (208, 216, 230), (174, 184, 202), (132, 142, 162)]
    elven_mane = [(255, 255, 255), (232, 238, 248), (186, 196, 214)]
    make_horse_sheet(
        coat_ramp=elven_coat,
        mane_ramp=elven_mane,
        saddle_col=(74, 152, 148),  # Seafoam-teal Rivendell saddle cloth!
        blaze=False,
    ).save(os.path.join(OUT_DIR, 'elven_steed_white.png'))

    make_elven_swan_sheet().save(os.path.join(OUT_DIR, 'elven_swan.png'))
    make_elven_deer_sheet().save(os.path.join(OUT_DIR, 'elven_deer.png'))

    # ---- ANCIENT & JUVENILE FOREST ENTS (3 Elder + 2 Beardless Juvenile variants!) ----
    make_ent_sheet('elder_oak').save(os.path.join(OUT_DIR, 'elven_ent_oak.png'))
    make_ent_sheet('oak_young').save(os.path.join(OUT_DIR, 'elven_ent_oak_young.png'))
    make_ent_sheet('autumn_beech').save(os.path.join(OUT_DIR, 'elven_ent_beech.png'))
    make_ent_sheet('beech_young').save(os.path.join(OUT_DIR, 'elven_ent_beech_young.png'))
    make_ent_sheet('silver_mallorn').save(os.path.join(OUT_DIR, 'elven_ent_mallorn.png'))

    print('All 20 Elven villagers, 10 action sheets, steed, volumetric swan, royal white hart & 5 Ent variants built!')


if __name__ == '__main__':
    build_all_elven_characters()
