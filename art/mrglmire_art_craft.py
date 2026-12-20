"""High-craft 3/4-perspective 16-bit pixel-art architecture, volumetric Bayer-dithered roofs,
normal-mapped flora, and detailed workshop props for Mrglmire Cove.

Eliminates flat PIL primitives and black sticker outlines in favor of:
  - True 3/4 dollhouse walls (19px tall textured north walls, arched leaded/porthole windows,
    pilasters, doorway jambs, and interior wall ambient occlusion)
  - Hand-shaded miniature interior furniture (woven tapestry rugs, braided kelp/moss sleeping
    nests with dithered quilts, woodgrained tables with bowls/vials, shelves, hearths & chests)
  - 3D Lambertian normal-mapped + 4x4 Bayer-dithered volumetric pod roofs with 3/4 front facades
  - Real CraftPix & Vilewick 16-bit RPG props harmonized with bespoke coastal/swamp workshops
"""
import math
import random
import numpy as np
from PIL import Image, ImageDraw

import pixel_style as ps
import prop_style as ups
import craftpix_assets as ca
import vilewick_props_art as vp

BAYER4 = (
    (0,  8,  2, 10),
    (12, 4, 14,  6),
    (3, 11,  1,  9),
    (15, 7, 13,  5),
)

OUTL = (30, 24, 22, 255)
SIDE, BACK, FRONT = 8, 19, 10

BARK = dict(o=(28, 20, 16), dd=(52, 36, 26), d=(78, 54, 36), b=(106, 76, 48), l=(136, 100, 66), hl=(166, 126, 86))
DRIFT = dict(o=(34, 26, 20), dd=(76, 60, 44), d=(108, 86, 62), b=(142, 116, 86), l=(174, 146, 110), hl=(206, 180, 140))
CORAL_STONE = dict(o=(28, 30, 40), mortar=(44, 48, 66), dd=(52, 58, 82), d=(74, 82, 114), b=(98, 108, 146), l=(128, 140, 178), hl=(164, 178, 214))
MOSS = dict(d=(28, 64, 34), b=(52, 102, 46), l=(84, 140, 58), hl=(122, 176, 78))
BONE = dict(o=(44, 38, 32), d=(158, 148, 128), b=(198, 188, 166), l=(228, 220, 198), hl=(248, 244, 228))
GOLD = dict(o=(64, 44, 18), d=(152, 112, 40), b=(206, 160, 60), l=(238, 198, 92), hl=(252, 232, 148))


def rgba(c, a=255):
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def shade(c, f):
    return (
        max(0, min(255, int(c[0] * f))),
        max(0, min(255, int(c[1] * f))),
        max(0, min(255, int(c[2] * f))),
    )


# ---------------------------------------------------------------------------
# 1. Textured 3/4 Wall & Floor Masonry / Timber / Bark Helpers
# ---------------------------------------------------------------------------
def draw_carved_timber(d, x0, y0, x1, y1, pal, rnd, log_h=4):
    y = y0
    while y < y1:
        hh = min(log_h, y1 - y)
        d.rectangle([x0, y, x1, y + hh - 1], fill=rgba(pal["b"]))
        d.line([(x0, y), (x1, y)], fill=rgba(pal["hl"]))
        if hh > 2:
            d.line([(x0, y + 1), (x1, y + 1)], fill=rgba(pal["l"]))
        if hh > 3:
            d.line([(x0, y + hh - 2), (x1, y + hh - 2)], fill=rgba(pal["d"]))
        d.line([(x0, y + hh - 1), (x1, y + hh - 1)], fill=rgba(pal["o"]))
        for kx in range(x0 + 5 + rnd.randint(0, 7), x1 - 3, 14):
            d.point((kx, min(y1 - 1, y + 2)), fill=rgba(pal["dd"]))
        y += log_h


def draw_gnarled_bark(d, x0, y0, x1, y1, rnd):
    d.rectangle([x0, y0, x1, y1], fill=rgba(BARK["b"]))
    x = x0
    while x < x1:
        bw = rnd.randint(4, 6)
        bx1 = min(x1, x + bw)
        c = BARK["b"] if rnd.random() < 0.55 else BARK["l"]
        d.rectangle([x, y0, bx1, y1], fill=rgba(c))
        d.line([(x, y0), (x, y1)], fill=rgba(BARK["dd"]))
        if bx1 - x >= 3:
            d.line([(x + 1, y0), (x + 1, y1)], fill=rgba(BARK["hl"] if c == BARK["l"] else BARK["l"]))
        for my in range(y0 + rnd.randint(2, 5), y1 - 2, rnd.randint(8, 13)):
            if rnd.random() < 0.45:
                d.ellipse([x, my, min(x1, x + 3), my + 2], fill=rgba(MOSS["b"]))
                d.point((x + 1, my), fill=rgba(MOSS["hl"]))
        x += bw


def draw_weathered_ashlar(d, x0, y0, x1, y1, pal, rnd, row_h=5, block_w=10):
    y = y0
    ri = 0
    tones = (pal["d"], pal["b"], pal["b"], pal["l"])
    while y < y1:
        hh = min(row_h, y1 - y)
        off = (ri % 2) * (block_w // 2)
        x = x0 - off
        while x < x1:
            bx0 = max(x0, x)
            bx1 = min(x1, x + block_w - 1)
            if bx1 > bx0:
                c = tones[rnd.randint(0, len(tones) - 1)]
                d.rectangle([bx0, y, bx1, y + hh - 1], fill=rgba(c))
                if hh >= 3:
                    d.line([(bx0, y), (bx1, y)], fill=rgba(pal["hl"] if c == pal["l"] else pal["l"]))
                d.line([(bx0, y + hh - 1), (bx1, y + hh - 1)], fill=rgba(pal["mortar"]))
                if bx1 < x1:
                    d.line([(bx1, y), (bx1, y + hh - 1)], fill=rgba(pal["mortar"]))
            x += block_w
        y += row_h
        ri += 1


# ---------------------------------------------------------------------------
# 2. Hand-Shaded 16-Bit Miniature Interior Furniture
# ---------------------------------------------------------------------------
def draw_ornate_rug(im, cx, cy, rw, rh, base_c, border_c, center_c, oval=True):
    px = im.load()
    wi, hi = im.size
    b_dd, b_d, b_m, _ = ups.ramp4(ups.mute_rgb(base_c, 0.58, 0.76))
    _, r_d, r_m, _ = ups.ramp4(ups.mute_rgb(border_c, 0.58, 0.82))
    c_m = (*ups.mute_rgb(center_c, 0.55, 0.88), 255)
    x0, y0 = cx - rw // 2, cy - rh // 2
    x1, y1 = x0 + rw - 1, y0 + rh - 1
    if oval:
        rx, ry = max(1.0, rw * 0.5), max(1.0, rh * 0.5)
        for yy in range(max(0, y0), min(hi, y1 + 1)):
            for xx in range(max(0, x0), min(wi, x1 + 1)):
                dist = math.hypot((xx - cx) / rx, (yy - cy) / ry)
                if dist <= 1.0:
                    if dist > 0.88:
                        px[xx, yy] = b_dd
                    elif dist > 0.72:
                        px[xx, yy] = r_m if (xx + yy) % 2 == 0 else r_d
                    elif dist < 0.28 and abs(xx - cx) + abs(yy - cy) <= 4:
                        px[xx, yy] = c_m
                    else:
                        px[xx, yy] = b_m if (xx + yy) % 2 == 0 else b_d
    else:
        for yy in range(max(0, y0), min(hi, y1 + 1)):
            for xx in range(max(0, x0), min(wi, x1 + 1)):
                if xx in (x0, x1) or yy in (y0, y1):
                    px[xx, yy] = b_dd
                elif xx in (x0 + 1, x1 - 1) or yy in (y0 + 1, y1 - 1):
                    px[xx, yy] = r_m if (xx + yy) % 2 == 0 else r_d
                elif abs(xx - cx) + abs(yy - cy) <= 3:
                    px[xx, yy] = c_m
                else:
                    px[xx, yy] = b_m if (xx + yy) % 2 == 0 else b_d
        for yy in range(y0 + 2, y1 - 1, 2):
            if 0 <= x0 - 1 < wi and 0 <= yy < hi:
                px[x0 - 1, yy] = r_d
            if 0 <= x1 + 1 < wi and 0 <= yy < hi:
                px[x1 + 1, yy] = r_d


def draw_kelp_nest_bed(im, cx_bed, cy_bed, quilt=(98, 152, 66), wicker=False):
    """Braided reed/kelp sleeping nest with notched rim, plump shell-linen pillow & Bayer-dithered quilt."""
    bw, bh = 20, 21
    nest = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    npx = nest.load()
    ups.soft_ground_shadow(nest, 2, 4, bw - 2, bh - 1, 85)
    q_dd, q_d, q_m, q_l = ups.ramp4(ups.mute_rgb(quilt, 0.60, 0.80))
    rim_pal = ups.WOOD_OAK if wicker else ((24, 56, 30, 255), (44, 88, 40, 255), (72, 122, 52, 255), (108, 158, 68, 255))
    cx_, cy_ = 9.5, 10.0
    for yy in range(1, bh - 1):
        for xx in range(1, bw - 1):
            dx, dy = xx - cx_, yy - cy_
            ang = math.atan2(dy, dx)
            wob = 1.0 + 0.06 * math.sin(ang * 7.0 + 0.4)
            dist = math.hypot(dx / (8.4 * wob), dy / (8.6 * wob))
            if dist <= 1.0:
                if dist > 0.72:
                    weave = int((ang + math.pi) / (math.pi / 7.0))
                    lit = (-dx * 0.6 - dy) > 0
                    if (weave + yy) % 2 == 0:
                        npx[xx, yy] = rim_pal[3] if lit else rim_pal[2]
                    else:
                        npx[xx, yy] = rim_pal[1] if lit else rim_pal[0]
                else:
                    npx[xx, yy] = rim_pal[0]
    # Plump cream pillow at top
    for yy in range(4, 9):
        for xx in range(5, 15):
            if xx in (5, 14) and yy in (4, 8):
                continue
            npx[xx, yy] = (244, 238, 222, 255) if yy == 4 else ((224, 216, 198, 255) if yy < 8 else (182, 172, 154, 255))
    # Bayer-dithered rounded quilt over lower body
    for yy in range(8, 17):
        for xx in range(4, 16):
            dist = math.hypot((xx - cx_) / 6.0, (yy - 12.2) / 4.5)
            if dist <= 1.0:
                lam = (-0.5 * (xx - cx_) / 6.0 - 0.6 * (yy - 12.2) / 4.5) + ups.bayer2(xx, yy) * 0.18
                npx[xx, yy] = q_l if lam > 0.24 else (q_m if lam > -0.20 else (q_d if lam > -0.55 else q_dd))
    nest = ups.material_outline(nest, ups.OUT_WARM, 0.42)
    im.alpha_composite(nest, (int(cx_bed - 10), int(cy_bed - 7)))


def make_mini_table(w=24, h=12, items=()):
    tbl = Image.new("RGBA", (w + 4, h + 5), (0, 0, 0, 0))
    tpx = tbl.load()
    ups.soft_ground_shadow(tbl, 2, 4, w + 2, h + 3, 75)
    for lx in (3, w - 2):
        for ly in range(h - 1, h + 3):
            tpx[lx, ly] = ups.WOOD_DARK[0]
    ups.draw_wood_box(tpx, 2, 2, w, h - 1, ups.WOOD_OAK, seed=w * 11, horizontal=True)
    for xx in range(2, w + 1):
        tpx[xx, 2] = ups.WOOD_OAK[3 if xx < w - 3 else 2]
        tpx[xx, h - 1] = ups.WOOD_DARK[1]
        tpx[xx, h] = ups.WOOD_DARK[0]
    for idx, (ix, iy, col) in enumerate(items):
        ix_ = max(3, min(w - 5, ix + 1))
        iy_ = max(2, min(h - 5, iy + 1))
        _, c_d, c_m, c_l = ups.ramp4(ups.mute_rgb(col, 0.60, 0.84))
        tpx[ix_ + 1, iy_] = c_l
        tpx[ix_, iy_ + 1] = c_m
        tpx[ix_ + 1, iy_ + 1] = (246, 234, 184, 255)
        tpx[ix_ + 2, iy_ + 1] = c_d
        tpx[ix_ + 1, iy_ + 2] = c_d
    return ups.material_outline(tbl, ups.OUT_WARM, 0.42)


def make_mini_hearth(glow=(252, 168, 54), coral=False):
    hr = Image.new("RGBA", (24, 18), (0, 0, 0, 0))
    hpx = hr.load()
    pal = ups.ramp4((92, 104, 142)) if coral else ups.STONE
    S_DD, S_D, S_M, S_L = pal
    for yy in range(2, 16):
        for xx in range(2, 22):
            if yy == 2:
                hpx[xx, yy] = S_L if xx < 17 else S_M
            elif yy % 4 == 0 or (xx + (yy // 4) * 3) % 6 == 0:
                hpx[xx, yy] = S_DD
            else:
                hpx[xx, yy] = S_M if xx < 15 else S_D
    for yy in range(6, 15):
        for xx in range(6, 18):
            if yy >= 10 or ((xx - 11.5) / 5.8) ** 2 + ((yy - 10) / 3.5) ** 2 <= 1.0:
                hpx[xx, yy] = (30, 20, 22, 255)
    for tx, th_, tw in ((9, 4, 1.3), (12, 6, 2.0), (15, 4, 1.3)):
        for dy in range(th_):
            yy = 13 - dy
            frac = dy / float(th_)
            hw = tw * (1.0 - frac * 0.8)
            for xx in range(int(tx - hw), int(tx + hw) + 1):
                if 7 <= xx <= 17 and 7 <= yy <= 13:
                    hpx[xx, yy] = (252, 244, 188, 255) if frac < 0.35 else ((*glow, 255) if frac < 0.72 else (196, 74, 34, 255))
    return ups.material_outline(hr, ups.OUT_COOL, 0.44)


def make_mini_shelf(w=26, cols=((112, 238, 224), (238, 186, 78), (218, 92, 74), (162, 236, 112))):
    sh = Image.new("RGBA", (w + 4, 16), (0, 0, 0, 0))
    spx = sh.load()
    ups.draw_wood_box(spx, 2, 2, w, 13, ups.WOOD_DARK, seed=w * 7, horizontal=True)
    for xx in range(3, w):
        spx[xx, 2] = ups.WOOD_OAK[3]
        spx[xx, 7] = ups.WOOD_OAK[2]
        spx[xx, 8] = ups.WOOD_DARK[0]
    for i, c in enumerate(cols):
        bx = 4 + i * 5
        if bx + 3 < w:
            _, c_d, c_m, c_l = ups.ramp4(ups.mute_rgb(c, 0.60, 0.82))
            for yy in range(3, 7):
                spx[bx, yy] = c_l; spx[bx + 1, yy] = c_m; spx[bx + 2, yy] = c_d
            c2 = cols[(i + 2) % len(cols)]
            _, d2, m2, l2 = ups.ramp4(ups.mute_rgb(c2, 0.60, 0.82))
            for yy in range(9, 13):
                spx[bx, yy] = l2; spx[bx + 1, yy] = m2; spx[bx + 2, yy] = d2
    return ups.material_outline(sh, ups.OUT_WARM, 0.42)


# ---------------------------------------------------------------------------
# 3. True 3/4 Open-Roof Dollhouse Buildings + 3D Volumetric Bayer-Dithered Roofs
# ---------------------------------------------------------------------------
def build_hut_interior_and_roof(spec):
    w, h = spec["w"], spec["h"]
    style = spec["style"]
    hid = spec["id"]
    rnd = random.Random((hash(hid) & 0xFFFF) + w * 17)
    door_local = spec["door_x"] - spec["x"]
    door_w = 20

    if style == "shipwreck":
        return _build_caravel_shipwreck(spec, rnd)

    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    cut = 9 if style != "chieftain" else 11

    outer_poly = [
        (cut, 0), (w - 1 - cut, 0),
        (w - 1, cut), (w - 1, h - 1 - cut // 2),
        (w - 1 - cut // 2, h - 1), (cut // 2, h - 1),
        (0, h - 1 - cut // 2), (0, cut),
    ]
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(outer_poly, fill=255)

    # 1. Textured 3/4 Wall Shell (19px tall North Back Wall + Side & Split Front Walls!)
    wall_shell = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wall_shell, "RGBA")

    if style == "mirefin":
        draw_gnarled_bark(wd, 0, 0, w - 1, h - 1, rnd)
        wd.rectangle([0, 0, w - 1, 3], fill=rgba(MOSS["b"]))
        wd.line([(0, 0), (w - 1, 0)], fill=rgba(MOSS["hl"]))
        wd.line([(0, 4), (w - 1, 4)], fill=rgba(BARK["dd"]))
        win_tint = (156, 246, 178) if hid == "hut_shaman" else (248, 212, 124)
        f_pal = [(104, 78, 52), (94, 70, 46), (112, 84, 56), (88, 64, 42)]
        rug_c = ((56, 104, 58), (156, 184, 82))
    elif style == "deepfin":
        draw_weathered_ashlar(wd, 0, 0, w - 1, h - 1, CORAL_STONE, rnd, row_h=5, block_w=10)
        wd.rectangle([0, 0, w - 1, 3], fill=rgba(CORAL_STONE["l"]))
        wd.line([(0, 0), (w - 1, 0)], fill=rgba(CORAL_STONE["hl"]))
        wd.line([(0, 4), (w - 1, 4)], fill=rgba(CORAL_STONE["dd"]))
        win_tint = (108, 246, 242)
        f_pal = [(74, 82, 118), (66, 74, 108), (82, 92, 128), (62, 68, 100)]
        rug_c = ((48, 124, 146), (124, 236, 232))
    elif style == "chieftain":
        draw_carved_timber(wd, 0, 0, w - 1, h - 1, BARK, rnd, log_h=5)
        wd.rectangle([0, 0, w - 1, 3], fill=rgba(GOLD["b"]))
        wd.line([(0, 0), (w - 1, 0)], fill=rgba(GOLD["hl"]))
        win_tint = (252, 218, 128)
        f_pal = [(142, 102, 64), (130, 92, 58), (152, 110, 70), (122, 86, 54)]
        rug_c = ((164, 56, 48), (236, 192, 82))
    else:
        draw_carved_timber(wd, 0, 0, w - 1, h - 1, DRIFT, rnd, log_h=4)
        wd.rectangle([0, 0, w - 1, 3], fill=rgba(DRIFT["l"]))
        wd.line([(0, 0), (w - 1, 0)], fill=rgba(DRIFT["hl"]))
        win_tint = (250, 216, 132)
        f_pal = [(164, 136, 100), (152, 124, 90), (174, 146, 108), (144, 116, 84)]
        rug_c = ((56, 142, 144), (236, 184, 96)) if style == "tidefin" else ((168, 64, 56), (238, 188, 78))

    # Bone / driftwood vertical rib pilasters along the 19px north wall
    for px_p in range(cut + 4, w - cut - 2, 24):
        wd.rectangle([px_p - 1, 4, px_p + 2, BACK - 1], fill=rgba(BONE["b"]), outline=rgba(BONE["o"]))
        wd.line([(px_p, 5), (px_p, BACK - 2)], fill=rgba(BONE["hl"]))

    # Arched / porthole glowing windows with 3D sills along north back wall!
    win_xs = [w // 2 - 5] if w < 110 else [w // 4 - 5, (w * 3) // 4 - 5]
    for wx in win_xs:
        wd.rounded_rectangle([wx - 1, 5, wx + 10, 16], radius=4, fill=rgba(BARK["dd"]), outline=OUTL)
        wd.rounded_rectangle([wx, 6, wx + 9, 15], radius=3, fill=rgba(win_tint))
        wd.line([(wx + 4, 6), (wx + 4, 15)], fill=rgba(BARK["d"]))
        wd.line([(wx, 10), (wx + 9, 10)], fill=rgba(BARK["d"]))
        wd.point((wx + 2, 8), fill=(255, 252, 236, 255))
        wd.rectangle([wx - 1, 15, wx + 10, 18], fill=rgba(DRIFT["d"]), outline=OUTL)
        wd.line([(wx, 15), (wx + 9, 15)], fill=rgba(MOSS["l"] if style == "mirefin" else BONE["l"]))

    im.paste(wall_shell, (0, 0), mask)

    # 2. Staggered Woodgrained Plank / Coral-Flagstone Interior Floor
    inner_poly = [
        (SIDE + 2, BACK), (w - 1 - SIDE - 2, BACK),
        (w - 1 - SIDE, BACK + 2), (w - 1 - SIDE, h - 1 - FRONT),
        (SIDE, h - 1 - FRONT), (SIDE, BACK + 2),
    ]
    fl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl, "RGBA")
    seam = shade(f_pal[3], 0.65)
    hl_c = shade(f_pal[0], 1.15)
    for i, yy in enumerate(range(BACK, h - FRONT, 4)):
        c = f_pal[i % len(f_pal)]
        y2 = min(h - FRONT, yy + 3)
        fd.rectangle([SIDE, yy, w - SIDE, y2], fill=rgba(c))
        fd.line([(SIDE, yy), (w - SIDE, yy)], fill=rgba(hl_c))
        fd.line([(SIDE, y2), (w - SIDE, y2)], fill=rgba(seam))
        off = (i * 11) % 18
        for xx in range(SIDE + off, w - SIDE, 18):
            fd.line([(xx, yy), (xx, y2)], fill=rgba(seam))
            if rnd.random() < 0.3:
                fd.point((xx + 4, min(y2, yy + 1)), fill=rgba(seam))

    in_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(in_mask).polygon(inner_poly, fill=255)
    im.paste(fl, (0, 0), in_mask)

    # Real 3/4 Interior Wall Cast-Shadow Ambient Occlusion (exact Duskhollow/Under-Canopy craft!)
    d.rectangle([SIDE, BACK, w - SIDE - 1, BACK + 4], fill=(16, 14, 18, 92))
    d.rectangle([SIDE, BACK + 4, SIDE + 3, h - FRONT - 1], fill=(16, 14, 18, 60))
    d.line([(SIDE, BACK - 1), (w - SIDE - 1, BACK - 1)], fill=OUTL)

    # 3. South Doorway Planked Threshold & Carved Timber/Bone Door Jambs
    dx0, dx1 = door_local - door_w // 2, door_local + door_w // 2
    for ty in range(h - FRONT, h, 4):
        th = min(4, h - ty)
        d.rectangle([dx0 + 2, ty, dx1 - 3, ty + th - 1], fill=rgba(f_pal[0]))
        d.line([(dx0 + 2, ty), (dx1 - 3, ty)], fill=rgba(hl_c))
        d.line([(dx0 + 2, ty + th - 1), (dx1 - 3, ty + th - 1)], fill=rgba(seam))
    # Lit top cap along south front wall segments + jambs
    d.line([(cut // 2, h - FRONT), (dx0, h - FRONT)], fill=rgba(DRIFT["hl"] if style in ("tidefin", "reefclaw") else BONE["l"]))
    d.line([(dx1, h - FRONT), (w - cut // 2 - 1, h - FRONT)], fill=rgba(DRIFT["hl"] if style in ("tidefin", "reefclaw") else BONE["l"]))
    for jx in (dx0, dx1 - 3):
        d.rectangle([jx, h - FRONT - 1, jx + 2, h - 1], fill=rgba(BONE["b"]), outline=OUTL)

    # 4. Woven Dithered Center Rug + Beds + Rich Miniature Furniture!
    cx_in, cy_in = w // 2, BACK + (h - BACK - FRONT) // 2 + 2
    draw_ornate_rug(im, cx_in, cy_in, 56 if style == "chieftain" else 34, 20,
                    rug_c[0], rug_c[1], (248, 238, 192), oval=(style != "chieftain"))

    # Sleeping nests at exact villager bed coordinates
    for bx_w, by_w, q_col in spec["beds"]:
        draw_kelp_nest_bed(im, bx_w - spec["x"], by_w - spec["y"], quilt=q_col,
                           wicker=(style in ("tidefin", "reefclaw", "chieftain")))

    # Interior hearth / shelves / tables / chests so no hut interior looks empty!
    if style == "chieftain":
        im.alpha_composite(make_mini_hearth((252, 174, 56)), (w // 2 - 12, 3))
        banq = vp.draw_banquet_table(w=52, h=14, variant=0)
        im.alpha_composite(banq, (w // 2 - banq.width // 2, cy_in - 5))
        ch_open = vp.draw_treasure_chest(open_gold=True)
        im.alpha_composite(ch_open, (w - SIDE - ch_open.width - 3, h - FRONT - ch_open.height - 1))
        # Sculpted 3D Sea-Leviathan Skull Arch crowning the south doorway!
        _draw_leviathan_skull_arch(d, door_local, h - FRONT - 6)
    else:
        if (hash(hid) & 1) == 0:
            im.alpha_composite(make_mini_shelf(22), (w // 2 - 12, 5))
        else:
            im.alpha_composite(make_mini_hearth((96, 246, 236) if style == "deepfin" else (252, 168, 54),
                                                coral=(style == "deepfin")), (w // 2 - 12, 3))
        tbl = make_mini_table(20, 10, [(3, 2, (98, 236, 232)), (11, 2, (242, 192, 82))])
        im.alpha_composite(tbl, (SIDE + 3, h - FRONT - tbl.height))
        brl = ca.get_dungeon_object("barrel", trim=True)
        im.alpha_composite(brl, (w - SIDE - brl.width - 3, h - FRONT - brl.height))

    im = ups.material_outline(im, ups.OUT_WARM, 0.44)

    # 5. Build Matching 3D Volumetric Normal-Mapped + Bayer-Dithered Pod Roof!
    rf, roff = _build_volumetric_pod_roof(w, h, style, hid, rnd)
    return im, rf, roff


def _draw_leviathan_skull_arch(d, cx, cy):
    """3D shaded bleached sea-beast skull trophy with curved tusks & recessed eye sockets."""
    d.ellipse([cx - 13, cy - 6, cx + 13, cy + 6], fill=rgba(BONE["b"]), outline=rgba(BONE["o"]))
    d.ellipse([cx - 11, cy - 5, cx + 9, cy + 2], fill=rgba(BONE["l"]))
    d.line([(cx - 7, cy - 5), (cx + 5, cy - 5)], fill=rgba(BONE["hl"]))
    for ex in (cx - 6, cx + 3):
        d.ellipse([ex, cy - 3, ex + 4, cy + 1], fill=(26, 22, 26, 255))
    for fx in (-10, -5, 5, 10):
        d.line([(cx + fx, cy + 5), (cx + fx + (-1 if fx < 0 else 1), cy + 9)], fill=rgba(BONE["hl"]), width=2)


def _build_volumetric_pod_roof(bw, bh, style, hid, rnd):
    """Grounded, full-overhang 3/4 hipped-arch finfolk roof (reed-thatch / scallop-shingle / coral-slate)
    with full-width 3/4 front wall facade, shaded north back slope, driftwood ridge beam, seated chimney,
    eaves shadow, and 100% coverage over the underlying open-roof walls (zero hanging corners!)."""
    rox, roy = -10, -16
    ox, oy = -rox, -roy  # b_im origin inside spr: (10, 16)
    sw, sh = bw + 20, bh + 20
    cx_s = ox + bw // 2
    cut = 9 if style != "chieftain" else 11

    spr = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spr, "RGBA")

    # 1. Full-Width Lower 3/4 Front Wall Facade matching b_im's exact outer width [ox .. ox+bw-1]!
    fw0, fw1 = ox, ox + bw - 1
    fy0, fy1 = oy + bh - 24, oy + bh - 1
    wall_tmp = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wall_tmp, "RGBA")
    if style == "deepfin":
        draw_weathered_ashlar(wd, fw0, fy0, fw1, fy1, CORAL_STONE, rnd, row_h=4, block_w=9)
        win_col = (108, 248, 244)
    elif style in ("tidefin", "reefclaw"):
        draw_carved_timber(wd, fw0, fy0, fw1, fy1, DRIFT, rnd, log_h=4)
        win_col = (252, 218, 122)
    elif style == "chieftain":
        draw_carved_timber(wd, fw0, fy0, fw1, fy1, BARK, rnd, log_h=5)
        win_col = (252, 218, 128)
    else:
        draw_gnarled_bark(wd, fw0, fy0, fw1, fy1, rnd)
        win_col = (146, 246, 174) if hid == "hut_shaman" else (252, 214, 118)

    # Clip lower corners to b_im's exact bottom chamfer (cut // 2) so zero corners poke out!
    c_bot = cut // 2
    w_mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(w_mask).polygon([
        (fw0, fy0), (fw1, fy0),
        (fw1, fy1 - c_bot), (fw1 - c_bot, fy1),
        (fw0 + c_bot, fy1), (fw0, fy1 - c_bot),
    ], fill=255)
    spr.paste(wall_tmp, (0, 0), w_mask)

    # Corner timber/bone posts + soft dark eaves shadow across top of front wall
    for px_post in (fw0 + 1, fw1 - 3):
        sd.rectangle([px_post, fy0 + 2, px_post + 2, fy1 - c_bot], fill=rgba(BONE["d"] if style == "deepfin" else BARK["d"]))
    eaves_base_y = oy + bh - 18
    sd.rectangle([fw0 + 1, fy0, fw1 - 1, eaves_base_y + 5], fill=(12, 14, 18, 148))

    # Arched wooden/shell front doorway + flanking glowing windows with sills!
    sd.rounded_rectangle([cx_s - 9, fy1 - 15, cx_s + 9, fy1], radius=7, fill=rgba(DRIFT["b"]), outline=OUTL)
    for dx_p in (-4, 0, 4):
        sd.line([(cx_s + dx_p, fy1 - 13), (cx_s + dx_p, fy1 - 1)], fill=rgba(BARK["d"]))
    sd.point((cx_s + 4, fy1 - 6), fill=rgba(GOLD["hl"]))
    win_offsets = [fw0 + 10, fw1 - 18] if bw < 120 else [fw0 + 12, fw0 + 34, fw1 - 42, fw1 - 20]
    for px_w in win_offsets:
        sd.rounded_rectangle([px_w, fy1 - 13, px_w + 8, fy1 - 5], radius=2, fill=rgba(win_col), outline=OUTL)
        sd.line([(px_w + 4, fy1 - 12), (px_w + 4, fy1 - 6)], fill=rgba(BARK["d"]))
        sd.point((px_w + 2, fy1 - 11), fill=(255, 252, 236, 255))
        sd.line([(px_w, fy1 - 4), (px_w + 8, fy1 - 4)], fill=rgba(DRIFT["l"]))

    # 2. 5-Tone Hue-Shifted Roof Ramps per Tribe
    ramps = {
        "mirefin":   [(30, 48, 24), (48, 76, 34), (74, 108, 44), (104, 142, 58), (138, 176, 78)],
        "chieftain": [(38, 60, 28), (62, 94, 40), (92, 130, 54), (126, 166, 72), (164, 200, 96)],
        "deepfin":   [(28, 36, 74), (44, 60, 110), (66, 90, 150), (96, 126, 188), (136, 172, 224)],
        "tidefin":   [(40, 72, 52), (64, 106, 74), (94, 142, 92), (128, 178, 112), (168, 210, 138)],
        "reefclaw":  [(74, 34, 30), (114, 54, 44), (154, 80, 60), (192, 112, 80), (228, 150, 104)],
    }[style]

    # 3. Grounded 3/4 Hipped-Arch Roof Geometry (6px side overhang, 12px top overhang, zero exposed walls!)
    px = spr.load()
    y_top = 4
    y_ridge = 15
    is_shingle = style in ("deepfin", "tidefin", "reefclaw")

    for y_c in range(y_top, eaves_base_y + 3):
        # Smooth hipped-arch width envelope: generous top ridge widening cleanly to 6px side eaves overhang!
        if y_c <= y_ridge:
            t_back = (y_c - y_top) / float(max(1, y_ridge - y_top))
            # Overhangs b_im's chamfered top wall by 6px at every row!
            inset = int(round((1.0 - math.sqrt(t_back)) * (cut - 1)))
            xl = ox - 5 + inset
            xr = ox + bw + 4 - inset
        else:
            t_front = (y_c - y_ridge) / float(max(1, eaves_base_y - y_ridge))
            flare = int(round(2.0 * math.sin(min(1.0, t_front) * math.pi * 0.65)))
            xl = ox - 5 - flare
            xr = ox + bw + 4 + flare

        for x_c in range(max(2, xl), min(sw - 2, xr + 1)):
            # Gentle 2px doorway arch & scalloped/thatched front eaves fringe
            dx_norm = (x_c - cx_s) / max(1.0, (xr - xl) * 0.5)
            door_arch = 2.0 * max(0.0, 1.0 - (abs(x_c - cx_s) / 15.0) ** 2)
            fringe = (1.2 * math.sin(x_c * 0.9)) if is_shingle else (((x_c * 7) % 3) * 0.6)
            y_eave_here = eaves_base_y - door_arch + fringe * 0.5
            if y_c > y_eave_here:
                continue

            # 3/4 Pitch & Hip Lighting (shaded north back slope above ridge, sunlit NW-biased front pitch below ridge!)
            if y_c < y_ridge:
                tb = (y_c - y_top) / float(max(1, y_ridge - y_top))
                base_l = 0.24 + 0.20 * tb - 0.14 * dx_norm
            else:
                tf = (y_c - y_ridge) / float(max(1, eaves_base_y - y_ridge))
                # Side hip darkening on left/right bevels + vertical roof curvature
                hip_bevel = max(0.0, abs(dx_norm) - 0.62) / 0.38
                hip_light = (0.12 * hip_bevel) if dx_norm < 0 else (-0.24 * hip_bevel)
                base_l = 0.84 - 0.34 * (tf ** 1.15) - 0.12 * dx_norm + hip_light

            # Course texture: overlapping 3D scallop tiles or marsh-reed thatch tiers!
            course_h = 5 if is_shingle else 6
            cy_mod = (y_c - y_ridge) % course_h
            stagger = ((y_c - y_ridge) // course_h) % 2
            if is_shingle:
                tile_x = (x_c + stagger * 4) % 8
                is_seam = (cy_mod == course_h - 1) or (tile_x == 0 and cy_mod >= 2)
                tex = -0.15 if is_seam else (0.06 if cy_mod == 0 else 0.0)
            else:
                reed_str = ((x_c * 3 + stagger * 5) % 5 == 0)
                tex = -0.11 if cy_mod == course_h - 1 else (0.06 if (cy_mod == 0 or reed_str) else 0.0)

            val = max(0.0, min(0.999, base_l + tex))
            scaled = val * (len(ramps) - 1)
            idx_lo = int(scaled)
            bayer_t = (BAYER4[y_c & 3][x_c & 3] + 0.5) / 16.0
            idx = min(len(ramps) - 1, idx_lo + (1 if (scaled - idx_lo) > bayer_t else 0))
            col = ramps[idx]
            px[x_c, y_c] = (col[0], col[1], col[2], 255)

    # 4. Carved Driftwood / Whalebone Horizontal Ridge Crest Beam & Subtle Hip Rafters!
    rx0, rx1 = ox + cut - 3, ox + bw - cut + 2
    ridge_pal = BONE if style in ("chieftain", "deepfin") else DRIFT
    sd.rectangle([rx0, y_ridge - 2, rx1, y_ridge + 1], fill=rgba(ridge_pal["b"]), outline=rgba(ridge_pal["o"]))
    sd.line([(rx0 + 1, y_ridge - 1), (rx1 - 1, y_ridge - 1)], fill=rgba(ridge_pal["hl"]))
    # Subtle lashings along ridge pole + modest carved gable-end finials
    for lx_r in range(rx0 + 8, rx1 - 6, 14):
        sd.line([(lx_r, y_ridge - 2), (lx_r, y_ridge + 1)], fill=rgba(GOLD["b"] if style == "chieftain" else BARK["d"]))
    for gx_end, sgn in ((rx0, -1), (rx1, 1)):
        sd.polygon([(gx_end, y_ridge - 1), (gx_end + sgn * 4, y_ridge - 5), (gx_end + sgn * 2, y_ridge + 1)],
                   fill=rgba(BONE["hl"] if sgn < 0 else BONE["b"]), outline=rgba(BONE["o"]))

    # Chieftain Longhouse gets a carved bone/gold doorway gable crest above the front eaves!
    if style == "chieftain":
        gy = eaves_base_y - 3
        sd.polygon([(cx_s - 13, gy + 2), (cx_s, gy - 7), (cx_s + 13, gy + 2)], fill=rgba(BONE["b"]), outline=OUTL)
        sd.line([(cx_s - 11, gy + 1), (cx_s, gy - 6)], fill=rgba(BONE["hl"]))
        sd.ellipse([cx_s - 3, gy - 3, cx_s + 3, gy + 2], fill=rgba(GOLD["hl"]), outline=OUTL)

    # 5. Properly Seated Masonry / Timber Chimney rising from the upper-right roof slope!
    chx = ox + bw - cut - 10
    chy = y_ridge - 2
    ch_pal = CORAL_STONE if style == "deepfin" else BARK
    sd.rectangle([chx, chy - 9, chx + 8, chy + 3], fill=rgba(ch_pal["b"]), outline=OUTL)
    sd.line([(chx + 1, chy - 8), (chx + 1, chy + 2)], fill=rgba(ch_pal["hl"]))
    sd.line([(chx + 7, chy - 8), (chx + 7, chy + 2)], fill=rgba(ch_pal["dd"]))
    # Dark contact shadow where chimney meets roof shingles
    sd.line([(chx, chy + 4), (chx + 9, chy + 4)], fill=(16, 14, 18, 160))
    sd.rectangle([chx - 1, chy - 11, chx + 9, chy - 9], fill=rgba(DRIFT["l"] if style != "deepfin" else CORAL_STONE["hl"]), outline=OUTL)
    sd.rectangle([chx + 2, chy - 10, chx + 6, chy - 10], fill=(28, 22, 22, 255))

    spr = ups.material_outline(spr, ups.OUT_WARM, 0.44)
    return spr, (rox, roy)


def _build_caravel_shipwreck(spec, rnd):
    """True 3/4-perspective stranded two-deck oak caravel hull with clinker strakes,
    curved bow & stern rails, cargo grate, cannons, brass portholes & billowed sail roof!"""
    w, h = spec["w"], spec["h"]
    door_local = spec["door_x"] - spec["x"]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")

    # 1. Curved 3/4 Oak Hull Footprint & Interior Planked Deck
    hull_poly = [(14, 16), (w - 28, 10), (w - 4, 34), (w - 8, h - 10), (16, h - 4), (4, 52)]
    h_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(h_mask).polygon(hull_poly, fill=255)

    fl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl, "RGBA")
    f_pal = [(138, 98, 62), (126, 88, 54), (148, 108, 68), (118, 82, 50)]
    for i, yy in enumerate(range(14, h - 8, 4)):
        c = f_pal[i % 4]
        fd.rectangle([6, yy, w - 6, yy + 3], fill=rgba(c))
        fd.line([(6, yy), (w - 6, yy)], fill=rgba(shade(c, 1.15)))
        fd.line([(6, yy + 3), (w - 6, yy + 3)], fill=rgba(shade(c, 0.65)))
        for sx in range(10 + (i * 13) % 22, w - 10, 22):
            fd.line([(sx, yy), (sx, yy + 3)], fill=rgba(shade(c, 0.65)))
    im.paste(fl, (0, 0), h_mask)

    # 2. Thick 3/4 North Bulwark Wall (y: 10..28) with Clinker Strakes, AO & Brass Portholes!
    d.polygon([(14, 16), (w - 28, 10), (w - 4, 34), (w - 14, 38), (w - 30, 24), (16, 29)],
              fill=rgba(BARK["b"]), outline=OUTL)
    d.line([(15, 17), (w - 28, 11), (w - 6, 33)], fill=rgba(DRIFT["l"]), width=2)
    d.polygon([(16, 29), (w - 30, 24), (w - 14, 38), (16, 34)], fill=(16, 12, 14, 95))
    for px_p in (36, 72, 108, 140):
        py_p = 20 - int((px_p - 36) * 0.04)
        d.ellipse([px_p - 4, py_p - 4, px_p + 4, py_p + 4], fill=rgba(GOLD["b"]), outline=OUTL)
        d.ellipse([px_p - 2, py_p - 2, px_p + 2, py_p + 2], fill=(252, 224, 128, 255))

    # 3. South Exterior Clinker-Planked Hull Face (h-14..h-4) split around Gangway Breach!
    dx0, dx1 = door_local - 13, door_local + 13
    for seg_x0, seg_x1 in ((14, dx0), (dx1, w - 10)):
        draw_carved_timber(d, seg_x0, h - 14, seg_x1, h - 4, BARK, rnd, log_h=3)
        d.line([(seg_x0, h - 14), (seg_x1, h - 14)], fill=rgba(DRIFT["l"]))
    # Gangway plank ramp
    for gy in range(h - 14, h, 3):
        d.rectangle([dx0 + 1, gy, dx1 - 2, gy + 2], fill=rgba(DRIFT["b"]), outline=rgba(BARK["dd"]))
    # Heavy bowsprit spar jutting NE
    d.line([(w - 14, 24), (w - 1, 12)], fill=rgba(BARK["l"]), width=5)
    d.line([(w - 14, 25), (w - 1, 13)], fill=rgba(BARK["dd"]), width=2)

    # 4. Cargo Hatch Grate, Broken Mast Stump, Salvage Treasure Chests, Barrels & Hammock Nests!
    d.rectangle([w // 2 - 14, 52, w // 2 + 14, 68], fill=rgba(BARK["dd"]), outline=rgba(DRIFT["b"]))
    for gx in range(w // 2 - 11, w // 2 + 12, 4):
        d.line([(gx, 53), (gx, 67)], fill=rgba(BARK["b"]))
    for gy in range(55, 67, 4):
        d.line([(w // 2 - 13, gy), (w // 2 + 13, gy)], fill=rgba(BARK["b"]))
    # Broken mast with rope collar
    d.ellipse([w // 2 - 28, 48, w // 2 - 16, 60], fill=rgba(BARK["b"]), outline=OUTL)
    d.ellipse([w // 2 - 26, 49, w // 2 - 18, 56], fill=rgba(DRIFT["l"]))

    for bx_w, by_w, q_col in spec["beds"]:
        draw_kelp_nest_bed(im, bx_w - spec["x"], by_w - spec["y"] + 4, quilt=q_col, wicker=True)

    im.alpha_composite(vp.draw_treasure_chest(open_gold=True), (20, h - 34))
    im.alpha_composite(ca.get_dungeon_object("barrel_crates_mix", trim=True), (w - 48, h - 38))
    im = ups.material_outline(im, ups.OUT_WARM, 0.44)

    # 5. Volumetric Billowed Patched-Canvas Sail Awning Roof!
    rw, rh = w + 12, h + 16
    rf = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    rpx = rf.load()
    sail_ramp = [(138, 122, 96), (168, 150, 118), (196, 178, 144), (222, 206, 172), (242, 230, 200)]
    stripe_ramp = [(118, 44, 38), (152, 58, 48), (182, 76, 62), (208, 98, 78), (228, 126, 98)]
    for yy in range(16, rh - 16):
        for xx in range(16, rw - 16):
            # Curved billowing catenary silhouette
            top_edge = 18 + 4.0 * math.sin((xx - 16) / float(rw - 32) * math.pi)
            bot_edge = rh - 18 - 3.0 * math.sin((xx - 16) / float(rw - 32) * math.pi * 2.0)
            if yy < top_edge or yy > bot_edge:
                continue
            billow = 0.55 + 0.35 * math.sin((xx - 16) / 26.0) * math.cos((yy - 40) / 28.0) - (yy - top_edge) * 0.004
            val = max(0.0, min(0.999, billow))
            rmp = stripe_ramp if ((xx + (yy // 8)) // 12) % 2 == 1 else sail_ramp
            scaled = val * 4.0
            ilo = int(scaled)
            b_t = (BAYER4[yy & 3][xx & 3] + 0.5) / 16.0
            col = rmp[min(4, ilo + (1 if (scaled - ilo) > b_t else 0))]
            rpx[xx, yy] = (*col, 255)
    rd = ImageDraw.Draw(rf, "RGBA")
    # Yardarm timber spars across top & bottom of sail awning
    rd.line([(12, 18), (rw - 14, 14)], fill=rgba(BARK["b"]), width=4)
    rd.line([(12, 17), (rw - 14, 13)], fill=rgba(DRIFT["l"]), width=1)
    rd.line([(14, rh - 18), (rw - 14, rh - 20)], fill=rgba(BARK["b"]), width=4)
    rf = ups.material_outline(rf, ups.OUT_WARM, 0.44)
    return im, rf, (-6, -12)


# ---------------------------------------------------------------------------
# 4. Volumetric 3/4 Flora, Bioluminescent Mushrooms & High-Craft Outdoor Props!
# ---------------------------------------------------------------------------
def make_volumetric_glow_mushrooms(seed=1, big=True):
    """3D normal-mapped + Bayer-dithered bioluminescent Mycena mushrooms with 3/4 fluted gills!"""
    rng = random.Random(seed)
    w, h = (38, 36) if big else (26, 26)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, h - 8, w - 4, h - 1, 90)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")

    cyan_ramp = [(20, 88, 96), (34, 136, 142), (56, 186, 184), (96, 232, 222), (178, 252, 244)]
    lime_ramp = [(30, 86, 36), (52, 134, 48), (82, 184, 64), (132, 232, 88), (204, 252, 156)]
    specs = [(-8, 4, 8.5, 6.0, cyan_ramp), (8, 6, 7.0, 5.0, lime_ramp), (0, -3, 10.5, 7.2, cyan_ramp if seed % 2 == 0 else lime_ramp)] if big \
        else [(0, 1, 8.0, 5.6, cyan_ramp if seed % 2 else lime_ramp)]

    # Sort back-to-front by y
    for dx, dy, rx, ry, rmp in sorted(specs, key=lambda s: s[1]):
        cx, cy = w // 2 + dx, h // 2 + dy - 3
        # Curved 3D cylinder-shaded stalk
        st_bot = h - 4
        for sy in range(int(cy + 2), st_bot + 1):
            t = (sy - cy) / max(1.0, float(st_bot - cy))
            sw_x = int(round(cx + math.sin(t * 2.2 + dx) * 1.5))
            px[sw_x - 1, sy] = (188, 236, 224, 255)
            px[sw_x, sy] = (146, 198, 186, 255)
            px[sw_x + 1, sy] = (88, 134, 128, 255)
        # Visible 3/4 fluted gill underside rim
        for gx in range(int(cx - rx + 1), int(cx + rx)):
            gy = int(cy + ry * 0.45)
            if 1 <= gx < w - 1 and 1 <= gy < h - 1:
                px[gx, gy] = (212, 250, 240, 255) if (gx % 2 == 0) else (96, 168, 164, 255)
        # 3D normal-mapped + Bayer-dithered glowing cap!
        for yy in range(max(1, int(cy - ry - 1)), min(h - 2, int(cy + ry * 0.52) + 1)):
            for xx in range(max(1, int(cx - rx - 1)), min(w - 2, int(cx + rx + 2))):
                nx = (xx - cx) / rx
                ny = (yy - cy) / ry
                r2 = nx * nx + ny * ny
                if r2 <= 1.0:
                    nz = math.sqrt(max(0.02, 1.0 - r2))
                    rib = 0.10 * math.sin(math.atan2(ny, nx) * 14.0)
                    val = max(0.0, min(0.999, (-0.48 * nx - 0.55 * ny + 0.68 * nz) + rib))
                    sc = val * 4.0
                    ilo = int(sc)
                    bt = (BAYER4[yy & 3][xx & 3] + 0.5) / 16.0
                    col = rmp[min(4, ilo + (1 if (sc - ilo) > bt else 0))]
                    px[xx, yy] = (*col, 255)
    # Moss tufts at base
    for mx in (w // 2 - 6, w // 2, w // 2 + 5):
        d.ellipse([mx - 3, h - 6, mx + 3, h - 3], fill=rgba(MOSS["b"]))
        d.point((mx - 1, h - 5), fill=rgba(MOSS["hl"]))
    return ups.material_outline(im, ups.OUT_COOL, 0.42)


def make_bog_cypress(seed=1, sunlit=False, r=14, deep=False):
    """True SpriteCook weeping swamp cypress combining ps.draw_gnarled_trunk + ps.make_organic_willow_tile!"""
    if deep:
        ramp = [(18, 38, 22), (30, 60, 32), (48, 86, 40), (72, 114, 50), (102, 144, 64)] if not sunlit else \
               [(24, 48, 26), (38, 72, 34), (60, 100, 46), (86, 130, 56), (118, 160, 72)]
    else:
        ramp = [(24, 48, 28), (38, 74, 38), (60, 104, 48), (88, 136, 60), (122, 168, 76)] if not sunlit else \
               [(32, 60, 32), (48, 88, 42), (74, 120, 54), (104, 152, 66), (138, 184, 84)]
    crown, ox, oy = ps.make_organic_willow_tile(r, ramp, (20, 28, 20), (46, 68, 40), seed=seed)
    im = Image.new("RGBA", crown.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    ps.draw_gnarled_trunk(d, ox, oy - 2, max(12, r), [(48, 34, 24), (78, 56, 38), (112, 82, 56)],
                          [MOSS["d"], MOSS["b"], MOSS["l"]], (MOSS["d"], MOSS["b"], MOSS["l"]), seed=seed)
    im.alpha_composite(crown, (0, 0))
    return im


def make_mangrove_arch_tree(seed=1, sunlit=False):
    """3D cylinder-shaded aerial prop-roots arching over boardwalks + lush 5-tone pixel leaf crown."""
    np_rng = np.random.default_rng(seed)
    rng = random.Random(seed)
    im = Image.new("RGBA", (96, 88), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")

    # 3D Cylinder-shaded arching aerial prop-roots (lit NW edge, mid core, dark SE underside!)
    root_specs = [(10, 83, -6), (20, 84, -4), (32, 82, -2), (64, 82, 2), (76, 84, 4), (86, 83, 6)]
    for rx_end, ry_end, bend in root_specs:
        p0, p1, p2 = (48 + bend // 2, 36), ((48 + rx_end) // 2 + bend, 54), (rx_end, ry_end)
        pts = [
            (
                int(round((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0])),
                int(round((1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1])),
            )
            for t in np.linspace(0, 1, 18)
        ]
        d.line(pts, fill=rgba(BARK["dd"]), width=4)
        d.line([(p[0] - 1, p[1] - 1) for p in pts], fill=rgba(BARK["b"]), width=2)
        d.line([(p[0] - 1, p[1] - 1) for p in pts[:12]], fill=rgba(BARK["l"]), width=1)
        # Water ripple & moss at root foot
        d.line([(rx_end - 3, ry_end + 1), (rx_end + 3, ry_end + 1)], fill=(176, 226, 216, 150))

    # Gnarled central trunk
    ps.draw_gnarled_trunk(d, 48, 48, 16, [BARK["d"], BARK["b"], BARK["l"]],
                          [MOSS["d"], MOSS["b"], MOSS["l"]], (MOSS["d"], MOSS["b"], MOSS["l"]), seed=seed)

    arr = np.asarray(im).copy()
    ramp = [(24, 54, 36), (40, 84, 48), (64, 118, 62), (96, 152, 78), (134, 186, 96)] if not sunlit else \
           [(32, 66, 40), (50, 100, 54), (78, 136, 68), (112, 170, 84), (150, 204, 104)]
    for cx, cy, rx, ry, lb in [
        (48, 25, 28, 14, -0.18), (24, 28, 17, 11, -0.22), (72, 28, 17, 11, -0.08),
        (36, 18, 18, 11, 0.22), (60, 19, 17, 10, 0.14), (47, 13, 16, 9, 0.44),
    ]:
        ps.draw_leaf_cluster(arr, cx, cy, rx, ry, ramp, np_rng, light_bias=lb)
    im2 = Image.fromarray(arr, "RGBA")
    d2 = ImageDraw.Draw(im2, "RGBA")
    for mx in range(18, 78, 6):
        mh = rng.randint(6, 15)
        d2.line([(mx, 32), (mx, 32 + mh)], fill=rgba(MOSS["b"], 220), width=1)
        if mx % 12 == 0:
            d2.point((mx, 32 + mh - 2), fill=rgba(MOSS["hl"]))
    return ps.add_selective_outline(im2, (20, 30, 22), (48, 72, 44))


def make_coastal_palm(seed=1, lean=1):
    """Volumetric 3/4 tropical coconut palm with cylinder-shaded ringed trunk & layered pixel-leaf fronds."""
    rng = random.Random(seed)
    im = Image.new("RGBA", (74, 78), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 24, 66, 50, 75, 85)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")

    # 1. 3D Cylinder-shaded curved ringed trunk
    tx0, ty0 = 36, 70
    top_x, top_y = tx0, ty0 - 44
    for dy in range(45):
        t = dy / 44.0
        yy = ty0 - dy
        cx = tx0 + lean * (11.0 * math.sin(t * 1.38))
        half_w = 3.2 * (1.0 - t * 0.45)
        is_ring = (dy % 4 == 0)
        for xx in range(int(cx - half_w - 1), int(cx + half_w + 2)):
            nx = (xx - cx) / max(1.0, half_w)
            if abs(nx) <= 1.0:
                if is_ring:
                    col = BARK["dd"] if nx > 0 else BARK["d"]
                else:
                    col = DRIFT["hl"] if nx < -0.35 else (DRIFT["b"] if nx < 0.25 else (BARK["b"] if nx < 0.68 else BARK["dd"]))
                px[xx, yy] = (*col, 255)
        if dy == 44:
            top_x, top_y = int(round(cx)), yy

    # 2. Lush Layered 5-Tone Pixel-Art Palm Frond Plumes (dark under-crown plumes + sunlit upper plumes!)
    p_ramp = [(26, 62, 30), (44, 98, 42), (74, 138, 54), (112, 176, 70), (158, 214, 94)]

    def _draw_frond_plume(ang, flen, base_tone, droop=9.5, y_bias=0):
        perp_x, perp_y = -math.sin(ang), math.cos(ang) * 0.65
        for s in range(1, flen + 1):
            ft = s / float(flen)
            cx_f = top_x + math.cos(ang) * s
            cy_f = top_y + y_bias + math.sin(ang) * s * 0.60 + (ft * ft) * droop
            fan_w = int(round(4.6 * math.sin(ft * math.pi)))
            # Draw lush transverse + drooping leaflet fan on both sides of the spine!
            for side in (-1, 1):
                for w_i in range(1, fan_w + 1):
                    lx = int(round(cx_f + perp_x * side * w_i))
                    ly = int(round(cy_f + perp_y * side * w_i + w_i * 0.55))
                    if 2 <= lx < 72 and 2 <= ly < 75:
                        t_idx = max(0, min(4, base_tone - (1 if w_i >= 3 else 0) + (1 if side < 0 and w_i == 1 else 0)))
                        px[lx, ly] = (*p_ramp[t_idx], 255)
                        if (s + w_i) % 2 == 0 and ly + 1 < 75:
                            px[lx, ly + 1] = (*p_ramp[max(0, t_idx - 1)], 255)
            # Central frond midrib spine
            ix, iy = int(round(cx_f)), int(round(cy_f))
            if 2 <= ix < 72 and 2 <= iy < 75:
                px[ix, iy] = (*p_ramp[min(4, base_tone + 1)], 255)

    for ang in (-2.80, -1.95, -1.05, -0.18, 0.48, 2.50):
        _draw_frond_plume(ang, rng.randint(19, 24), base_tone=1, droop=10.5, y_bias=1)
    # Coconuts nestled under top fronds
    for ox, oy in ((-3, 3), (2, 3), (0, 5)):
        d.ellipse([top_x + ox - 2, top_y + oy - 2, top_x + ox + 2, top_y + oy + 2], fill=rgba(BARK["d"]))
        px[top_x + ox - 1, top_y + oy - 1] = (*DRIFT["l"], 255)
    for ang in (-2.48, -2.05, -1.48, -0.58, 0.14, 0.80, 2.88):
        lit = 3 if math.cos(ang) < 0.25 else 2
        _draw_frond_plume(ang, rng.randint(21, 26), base_tone=lit, droop=9.0, y_bias=-2)
    return ups.material_outline(im, ups.OUT_WARM, 0.42)


def make_oracle_conch_monument():
    """3D stepped coral-ashlar altar pedestal + normal-mapped helical pearlescent spiral conch!"""
    w, h = 54, 50
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, 28, w - 4, h - 2, 110)
    d = ImageDraw.Draw(im, "RGBA")
    px = im.load()

    # 1. Two-tier 3/4 Coral-Stone Ashlar Octagonal Pedestal (visible 7px vertical front stone blocks!)
    for tier_y, rx, ry, th in ((35, 22, 9, 7), (30, 17, 7, 5)):
        # Vertical 3/4 front masonry blocks
        for yy in range(tier_y, tier_y + th):
            for xx in range(w // 2 - rx, w // 2 + rx + 1):
                nx = (xx - w // 2) / float(rx)
                ell_bot = tier_y + int(round(ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
                if ell_bot <= yy <= ell_bot + th:
                    is_mortar = ((xx + (yy // 3) * 4) % 7 == 0) or (yy == ell_bot + th // 2)
                    c = CORAL_STONE["dd"] if is_mortar else (CORAL_STONE["l"] if nx < -0.25 else (CORAL_STONE["b"] if nx < 0.35 else CORAL_STONE["d"]))
                    if 1 <= xx < w - 1 and 1 <= yy < h - 1:
                        px[xx, yy] = (*c, 255)
        # Top stone slab face
        d.ellipse([w // 2 - rx, tier_y - ry, w // 2 + rx, tier_y + ry], fill=rgba(CORAL_STONE["l"]), outline=rgba(CORAL_STONE["o"]))
        d.ellipse([w // 2 - rx + 2, tier_y - ry + 1, w // 2 + rx - 2, tier_y + ry - 1], fill=rgba(CORAL_STONE["hl"]))

    # 2. Normal-mapped Helical 3D Pearlescent Spiral Conch Shell!
    nacre_ramp = [(92, 118, 158), (132, 162, 202), (174, 204, 236), (214, 236, 252), (248, 252, 255)]
    cx_s = w // 2
    for yy in range(4, 32):
        t = (yy - 4) / 27.0  # 0 at spire tip, 1 at wide base
        half_w = 1.2 + (t ** 1.15) * 12.5
        whorl = math.sin(t * 21.0)
        bulge = 1.0 + 0.14 * whorl
        hw = half_w * bulge
        for xx in range(int(cx_s - hw - 1), int(cx_s + hw + 2)):
            nx = (xx - (cx_s - 1.0 * math.sin(t * 9.0))) / max(1.0, hw)
            if abs(nx) <= 1.0:
                nz = math.sqrt(max(0.04, 1.0 - nx * nx))
                ny = -0.35 * whorl
                val = max(0.0, min(0.999, -0.52 * nx - 0.45 * ny + 0.72 * nz))
                sc = val * 4.0
                ilo = int(sc)
                bt = (BAYER4[yy & 3][xx & 3] + 0.5) / 16.0
                col = nacre_ramp[min(4, ilo + (1 if (sc - ilo) > bt else 0))]
                px[xx, yy] = (*col, 255)

    # Glowing bioluminescent cyan aperture chamber on front-right whorl!
    d.ellipse([cx_s, 17, cx_s + 10, 30], fill=(28, 118, 146, 255))
    d.ellipse([cx_s + 2, 19, cx_s + 9, 28], fill=(72, 228, 238, 255))
    d.ellipse([cx_s + 4, 21, cx_s + 7, 26], fill=(198, 255, 252, 255))
    return ups.material_outline(im, ups.OUT_COOL, 0.44)


def make_shell_gong():
    """3/4-perspective carved driftwood & whalebone A-frame with normal-mapped golden nacre gong & mallet!"""
    w, h = 34, 38
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, 28, w - 4, h - 1, 90)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")

    # Back braced feet + 3D cylinder-shaded side posts + carved whalebone crossbeam
    ups.draw_wood_box(px, 4, 30, 10, 33, ups.WOOD_DARK, seed=3, horizontal=True)
    ups.draw_wood_box(px, w - 11, 30, w - 5, 33, ups.WOOD_DARK, seed=5, horizontal=True)
    ups.draw_wood_box(px, 6, 6, 8, 32, ups.WOOD_OAK, seed=7, horizontal=False)
    ups.draw_wood_box(px, w - 9, 6, w - 7, 32, ups.WOOD_OAK, seed=9, horizontal=False)
    for xx in range(3, w - 3):
        px[xx, 5] = (*BONE["hl"], 255)
        px[xx, 6] = (*BONE["b"], 255)
        px[xx, 7] = (*BONE["d"], 255)
    # Braided hanging cords
    for rx in (13, 20):
        for ry in range(8, 13):
            px[rx, ry] = ups.PARCHMENT[2]

    # Normal-mapped + Bayer-dithered Hammered Golden Shell-Gong Disc with raised boss
    g_ramp = [(108, 74, 26), (156, 114, 38), (204, 158, 56), (238, 198, 88), (255, 238, 156)]
    cx_g, cy_g, gr = 16.5, 19.5, 7.6
    for yy in range(11, 29):
        for xx in range(8, 26):
            nx = (xx - cx_g) / gr
            ny = (yy - cy_g) / gr
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                boss = r2 < 0.18
                rim = r2 > 0.76
                nz = math.sqrt(max(0.05, 1.0 - r2))
                val = (-0.52 * nx - 0.55 * ny + 0.65 * nz) + (0.20 if boss else (-0.12 if rim else 0.0))
                sc = max(0.0, min(0.999, val)) * 4.0
                ilo = int(sc)
                bt = (BAYER4[yy & 3][xx & 3] + 0.5) / 16.0
                px[xx, yy] = (*g_ramp[min(4, ilo + (1 if (sc - ilo) > bt else 0))], 255)
    # Hanging leather-wrapped striker mallet on right post
    d.line([(w - 6, 13), (w - 4, 21)], fill=ups.WOOD_OAK[2], width=1)
    d.ellipse([w - 6, 20, w - 2, 24], fill=(184, 72, 56, 255))
    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def make_herb_potion_shelf():
    """3/4-perspective woodgrained swamp apothecary rack with glowing glass vials, jars & hanging kelp."""
    w, h = 42, 28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 3, 20, w - 3, h - 1, 85)
    px = im.load()

    # Backboard & 3D side uprights + two overhanging shelf planks
    ups.draw_wood_box(px, 4, 4, w - 5, 23, ups.WOOD_DARK, seed=31, horizontal=False)
    for sy in (4, 13, 21):
        ups.draw_wood_box(px, 3, sy, w - 4, sy + 2, ups.WOOD_OAK, seed=sy * 3, horizontal=True)
        for xx in range(3, w - 3):
            px[xx, sy] = ups.WOOD_OAK[3]

    # Glowing apothecary bottles on upper shelf + spore jars & mortar on lower shelf
    bottle_cols = [(98, 246, 164), (246, 186, 68), (88, 232, 246), (224, 92, 152), (152, 244, 92)]
    for i, bc in enumerate(bottle_cols):
        bx = 7 + i * 6
        _, bd, bm, bl = ups.ramp4(ups.mute_rgb(bc, 0.62, 0.88))
        px[bx + 1, 7] = ups.PARCHMENT[2]  # cork
        for yy in range(8, 13):
            px[bx, yy] = bl; px[bx + 1, yy] = bm; px[bx + 2, yy] = bd
        px[bx, 9] = (252, 255, 244, 255)  # specular glass glint
        # Lower shelf jars / dried moss bundles
        _, jd, jm, jl = ups.ramp4(ups.mute_rgb(bottle_cols[(i + 2) % 5], 0.55, 0.78))
        for yy in range(16, 21):
            px[bx, yy] = jl; px[bx + 1, yy] = jm; px[bx + 2, yy] = jd
    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def make_swamp_alchemy_cauldron():
    """Adapts Vilewick's 3D Bayer-dithered Grand Cauldron (scaled cleanly to deck size)."""
    big = vp.draw_grand_cauldron()
    return big.resize((38, 36), Image.NEAREST)


def make_smokehouse_kiln():
    """Adapts Vilewick's 3D masonry Brick Oven into a warm coastal coral-stone Fish Smokehouse Kiln!"""
    ov = vp.draw_brick_oven()
    return ca.tint_image(ov, r_mul=1.06, g_mul=1.02, b_mul=0.94, sat=0.88, bright=1.06)


def make_clam_market_stall(awning_rgb=(208, 92, 72), seed=1):
    """True 3/4-perspective woodgrained market stall with 3D scalloped cloth awning,
    cast awning shadow, woodgrained counter front, CraftPix crates & open pearl clams!"""
    w, h = 58, 46
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, 34, w - 4, h - 2, 95)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")

    # 1. Back support posts
    for px_p in (8, w - 10):
        ups.draw_wood_box(px, px_p, 10, px_p + 2, 36, ups.WOOD_DARK, seed=seed + px_p, horizontal=False)

    # 2. Woodgrained 3/4 Counter Front & Planked Tabletop
    ups.draw_wood_box(px, 6, 26, w - 7, 39, ups.WOOD_OAK, seed=seed * 7, horizontal=True)
    ups.draw_wood_box(px, 4, 22, w - 5, 26, ups.WOOD_OAK, seed=seed * 11, horizontal=True)
    for xx in range(4, w - 4):
        px[xx, 22] = ups.WOOD_OAK[3]
        px[xx, 27] = ups.WOOD_DARK[0]  # overhang shadow under counter lip!

    # 3. 3D Shaded Merchandise on Counter (iridescent open pearl clam, glazed amphorae, gold coins)
    # Open giant clam shell
    _, sh_d, sh_m, sh_l = ups.ramp4((224, 148, 162))
    d.ellipse([10, 17, 23, 24], fill=sh_d)
    d.ellipse([11, 16, 22, 22], fill=sh_m)
    d.ellipse([15, 18, 19, 22], fill=(248, 252, 255, 255))
    px[16, 19] = (255, 255, 255, 255)
    # Sea-glass bottle & golden shipwreck goblet
    _, gl_d, gl_m, gl_l = ups.ramp4((72, 198, 196))
    for yy in range(17, 24):
        px[29, yy] = gl_l; px[30, yy] = gl_m; px[31, yy] = gl_d
    px[30, 16] = ups.WOOD_OAK[2]
    for yy in range(18, 24):
        px[39, yy] = ups.GOLD[3]; px[40, yy] = ups.GOLD[2]; px[41, yy] = ups.GOLD[1]
    px[38, 18] = ups.GOLD[3]; px[42, 18] = ups.GOLD[1]

    # Front support posts (in front of counter ends)
    for px_p in (6, w - 8):
        ups.draw_wood_box(px, px_p, 13, px_p + 2, 40, ups.WOOD_OAK, seed=seed + 30 + px_p, horizontal=False)

    # 4. Sloped 3/4 Striped Sailcloth Awning with Scalloped Valance & Drop-Shadow!
    aw_dd, aw_d, aw_m, aw_l = ups.ramp4(ups.mute_rgb(awning_rgb, 0.62, 0.84))
    cr_dd, cr_d, cr_m, cr_l = ups.PARCHMENT
    for yy in range(3, 16):
        t = (yy - 3) / 12.0
        x_left = int(round(8 - t * 5))
        x_right = int(round((w - 9) + t * 5))
        for xx in range(x_left, x_right + 1):
            stripe = (((xx - x_left) // 6) % 2 == 0)
            c_set = (aw_dd, aw_d, aw_m, aw_l) if stripe else (cr_dd, cr_d, cr_m, cr_l)
            if yy < 6:
                col = c_set[3]
            elif yy < 12:
                col = c_set[2] if ((xx + yy) % 3 != 0) else c_set[1]
            else:
                # Hanging 3px scalloped fringe valance!
                scallop = ((xx - x_left) % 6)
                if yy == 15 and scallop in (0, 5):
                    continue
                col = c_set[1] if yy == 13 else c_set[0]
            px[xx, yy] = col

    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def make_fish_drying_rack():
    """3/4-perspective A-frame timber rack with hanging 3D shaded silver & coral reef-fish."""
    w, h = 56, 34
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, 24, w - 4, h - 2, 85)
    d = ImageDraw.Draw(im, "RGBA")
    px = im.load()

    # Back A-frame legs (darker) + Front A-frame legs (lit) + top ridge beam
    d.line([(9, 27), (13, 6)], fill=ups.WOOD_DARK[1], width=2)
    d.line([(w - 10, 27), (w - 14, 6)], fill=ups.WOOD_DARK[1], width=2)
    ups.draw_wood_box(px, 7, 6, w - 8, 8, ups.WOOD_OAK, seed=19, horizontal=True)
    d.line([(5, 30), (11, 7)], fill=ups.WOOD_OAK[2], width=3)
    d.line([(5, 29), (10, 7)], fill=ups.WOOD_OAK[3], width=1)
    d.line([(w - 6, 30), (w - 12, 7)], fill=ups.WOOD_OAK[2], width=3)

    fish_tints = [(84, 168, 204), (212, 92, 72), (96, 184, 162), (224, 166, 68), (88, 158, 198)]
    for i, fc in enumerate(fish_tints):
        fx = 14 + i * 7
        _, fd_, fm, fl = ups.ramp4(ups.mute_rgb(fc, 0.60, 0.84))
        px[fx, 9] = ups.PARCHMENT[2]; px[fx, 10] = ups.PARCHMENT[1]
        for dy in range(11, 21):
            hw = 2 if 13 <= dy <= 18 else 1
            for dx in range(-hw, hw + 1):
                px[fx + dx, dy] = fl if dx < 0 else (fm if dx == 0 else fd_)
        px[fx, 13] = (24, 22, 26, 255)  # fish eye
        # Forked tail
        px[fx - 1, 21] = fm; px[fx + 1, 21] = fd_
        px[fx - 2, 22] = fl; px[fx + 2, 22] = fd_
    return ups.material_outline(im, ups.OUT_WARM, 0.42)


def make_plankwright_bench():
    """3/4-perspective woodgrained carpenter workbench with trestle legs, stacked planks, vise & steel saw!"""
    w, h = 48, 28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, 18, w - 4, h - 1, 88)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")

    # Back & front angled sawhorse trestle legs with cross-braces
    for lx in (9, w - 11):
        ups.draw_wood_box(px, lx - 1, 14, lx + 1, 24, ups.WOOD_DARK, seed=lx, horizontal=False)
        ups.draw_wood_box(px, lx - 3, 15, lx - 1, 25, ups.WOOD_OAK, seed=lx + 5, horizontal=False)
    # Thick 3/4 woodgrained plank tabletop + stacked fresh boards
    ups.draw_wood_box(px, 4, 9, w - 5, 15, ups.WOOD_OAK, seed=71, horizontal=True)
    for xx in range(4, w - 4):
        px[xx, 9] = ups.WOOD_OAK[3]
        px[xx, 15] = ups.WOOD_DARK[0]
    ups.draw_wood_box(px, 7, 6, 25, 9, ups.WOOD_OAK, seed=77, horizontal=True)
    # Iron bench vise on left end + gleaming steel hand-saw resting diagonally across bench
    for yy in range(8, 14):
        px[4, yy] = ups.IRON[2]; px[5, yy] = ups.IRON[0]
    d.polygon([(27, 4), (35, 5), (32, 16), (28, 15)], fill=ups.IRON[3])
    d.line([(32, 15), (35, 5)], fill=ups.IRON[1], width=1)
    ups.draw_wood_box(px, 28, 2, 33, 5, ups.WOOD_DARK, seed=83, horizontal=True)
    # Curled golden wood shavings scattered on deck below bench
    for sx, sy in ((16, 23), (22, 24), (29, 23), (34, 24)):
        px[sx, sy] = ups.PARCHMENT[3]; px[sx + 1, sy] = ups.WOOD_OAK[2]
    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def make_net_loft_pavilion():
    """3/4-perspective raised timber deck pavilion with 4 posts, sloped Bayer-dithered palm-thatch
    gable roof, cast shadow, woodgrained weaving table & CraftPix basket crates!"""
    w, h = 82, 60
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, 34, w - 4, h - 2, 95)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")

    # 1. Raised 3/4 Driftwood Deck Platform (with 4px south fascia thickness!)
    ups.draw_wood_box(px, 5, 32, w - 6, 51, ups.WOOD_OAK, seed=41, horizontal=True)
    ups.draw_wood_box(px, 5, 52, w - 6, 55, ups.WOOD_DARK, seed=42, horizontal=True)
    # Interior awning shadow on deck
    d.rectangle([8, 34, w - 9, 44], fill=(18, 16, 20, 70))

    # 2. Net-stretching frame table & supply barrel on deck
    tbl = make_mini_table(32, 11, [(5, 3, (88, 206, 198)), (15, 3, (238, 162, 128)), (23, 3, (244, 216, 112))])
    im.alpha_composite(tbl, (12, 34))
    brl = ca.get_dungeon_object("barrel", trim=True)
    im.alpha_composite(brl, (w - 24, 33))

    # 3. 4 Heavy Timber Corner Support Posts
    for px_p, py_top, py_bot in ((8, 16, 50), (w - 11, 16, 50), (6, 20, 54), (w - 9, 20, 54)):
        ups.draw_wood_box(px, px_p, py_top, px_p + 2, py_bot, ups.WOOD_DARK if py_bot == 50 else ups.WOOD_OAK,
                          seed=px_p, horizontal=False)

    # 4. 3D Sloped Layered Palm-Thatch Canopy Roof with Bayer shading & thatch fringe!
    th_ramp = [(54, 72, 34), (78, 104, 46), (108, 138, 60), (142, 174, 78), (178, 208, 104)]
    for yy in range(4, 23):
        t = (yy - 4) / 18.0
        xl = int(round(12 - t * 9))
        xr = int(round((w - 13) + t * 9))
        for xx in range(xl, xr + 1):
            if yy == 22 and ((xx + seed_bit(xx)) % 3 == 0):
                continue
            course = ((yy - 4) % 5) / 5.0
            val = max(0.0, min(0.999, 0.85 - t * 0.48 - ((xx - xl) / max(1.0, float(xr - xl))) * 0.18 + (0.08 if course < 0.3 else -0.06)))
            sc = val * 4.0
            ilo = int(sc)
            bt = (BAYER4[yy & 3][xx & 3] + 0.5) / 16.0
            px[xx, yy] = (*th_ramp[min(4, ilo + (1 if (sc - ilo) > bt else 0))], 255)
    # Ridge pole
    ups.draw_wood_box(px, 11, 3, w - 12, 5, ups.WOOD_OAK, seed=99, horizontal=True)
    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def seed_bit(x):
    return (x * 7) & 1


def make_canoe_slipway_craft():
    """3/4-perspective carved dugout canoe hull on timber sawhorse trestles with interior ribs & paddles."""
    w, h = 58, 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 6, 19, w - 6, h - 2, 90)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")

    for tx in (16, 40):
        ups.draw_wood_box(px, tx - 2, 17, tx + 2, 25, ups.WOOD_DARK, seed=tx, horizontal=False)

    # Curved 3D cylinder-shaded dugout log hull
    for yy in range(8, 20):
        ty = (yy - 8) / 11.0
        taper = 1.0 - 0.35 * ((ty - 0.35) ** 2)
        xl = int(round(29 - 23 * taper))
        xr = int(round(29 + 23 * taper))
        for xx in range(xl, xr + 1):
            nx = (xx - 29.0) / 23.0
            # Hollowed interior cavity on upper half!
            if 10 <= yy <= 14 and abs(nx) < 0.72:
                rib = ((xx - 12) % 6 == 0)
                px[xx, yy] = ups.WOOD_OAK[1] if rib else ups.WOOD_DARK[0]
            else:
                px[xx, yy] = ups.WOOD_OAK[3] if yy <= 9 else (ups.WOOD_OAK[2] if ty < 0.55 else (ups.WOOD_OAK[1] if ty < 0.82 else ups.WOOD_DARK[0]))

    # Carved bone prow horns + leaning wooden paddles
    d.line([(6, 11), (3, 7)], fill=rgba(BONE["hl"]), width=2)
    d.line([(52, 11), (55, 7)], fill=rgba(BONE["b"]), width=2)
    d.line([(45, 26), (51, 5)], fill=ups.WOOD_OAK[3], width=2)
    d.ellipse([49, 3, 53, 8], fill=ups.WOOD_OAK[2])
    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def make_shipwreck_galley_bar():
    """3/4 woodgrained tavern counter built from salvaged ship planks, brewing keg & brass helm wheel!"""
    w, h = 64, 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, 26, w - 4, h - 2, 95)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")

    # Woodgrained bar front + thick overhanging bar top
    ups.draw_wood_box(px, 6, 18, w - 16, 34, ups.WOOD_DARK, seed=51, horizontal=True)
    ups.draw_wood_box(px, 4, 14, w - 14, 18, ups.WOOD_OAK, seed=52, horizontal=True)
    for xx in range(4, w - 13):
        px[xx, 14] = ups.WOOD_OAK[3]
        px[xx, 19] = (24, 16, 14, 255)
    # Tapped brewing keg beside the bar!
    keg = vp.draw_brewing_keg()
    im.alpha_composite(keg, (w - keg.width - 2, 36 - keg.height))
    # Brass ship's helm wheel + foaming cider tankards
    d.ellipse([10, 3, 23, 16], outline=rgba(GOLD["b"]), width=2)
    d.ellipse([14, 7, 19, 12], fill=rgba(GOLD["hl"]))
    for sp_ang in (0, 0.78, 1.57, 2.35):
        d.line([(16 - int(math.cos(sp_ang) * 7), 9 - int(math.sin(sp_ang) * 7)),
                (16 + int(math.cos(sp_ang) * 7), 9 + int(math.sin(sp_ang) * 7))], fill=rgba(GOLD["l"]))
    for mx in (28, 36, 43):
        px[mx, 11] = (250, 246, 232, 255); px[mx + 1, 11] = (250, 246, 232, 255)
        for my in range(12, 15):
            px[mx, my] = ups.GOLD[3]; px[mx + 1, my] = ups.GOLD[1]
    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def make_tribal_totem_pole(style="bog"):
    """3D cylinder-shaded carved finfolk totem pillar with gill wings, shell offerings & glowing eyes."""
    w, h = 24, 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, 32, w - 4, h - 1, 90)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")

    w_pal = ups.WOOD_DARK if style == "bog" else ups.WOOD_OAK
    fin_c = (118, 224, 84) if style == "bog" else (218, 92, 68)
    _, f_d, f_m, f_l = ups.ramp4(fin_c)

    # Flared carved gill fins
    d.polygon([(8, 14), (2, 10), (2, 20), (8, 19)], fill=f_m)
    d.line([(8, 14), (2, 10)], fill=f_l)
    d.polygon([(15, 14), (21, 10), (21, 20), (15, 19)], fill=f_d)

    # Cylinder-shaded totem shaft with carved horizontal relief grooves
    for yy in range(6, 35):
        groove = (yy in (15, 23, 30))
        for xx in range(8, 16):
            nx = (xx - 11.5) / 4.0
            if groove:
                px[xx, yy] = w_pal[0]
            else:
                px[xx, yy] = w_pal[3] if nx < -0.35 else (w_pal[2] if nx < 0.25 else (w_pal[1] if nx < 0.65 else w_pal[0]))

    # Sculpted amphibian brow, fang ridge & glowing amber eyes
    for xx in (9, 10):
        px[xx, 9] = (255, 232, 96, 255); px[xx, 10] = (238, 146, 48, 255)
    for xx in (13, 14):
        px[xx, 9] = (255, 232, 96, 255); px[xx, 10] = (238, 146, 48, 255)
    px[9, 13] = (*BONE["hl"], 255); px[11, 13] = (*BONE["hl"], 255); px[14, 13] = (*BONE["b"], 255)
    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def make_lantern_post(style="bog"):
    """3D shaded timber hook-post with hanging glowing pearl/fungus glass lantern cage."""
    im = Image.new("RGBA", (16, 28), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 3, 22, 11, 27, 75)
    px = im.load()
    w_pal = ups.WOOD_DARK if style == "bog" else ups.WOOD_OAK
    for yy in range(6, 25):
        px[5, yy] = w_pal[3]; px[6, yy] = w_pal[2]; px[7, yy] = w_pal[0]
    for xx in range(5, 13):
        px[xx, 6] = w_pal[3]; px[xx, 7] = w_pal[1]
    px[11, 8] = ups.IRON[1]
    glow = (96, 248, 238) if style == "cyan" else ((158, 248, 104) if style == "bog" else (255, 214, 104))
    _, g_d, g_m, g_l = ups.ramp4(glow)
    for yy in range(9, 15):
        for xx in range(9, 14):
            if yy in (9, 14):
                px[xx, yy] = ups.IRON[1]
            else:
                px[xx, yy] = (255, 252, 236, 255) if (xx == 11 and yy == 11) else (g_l if xx <= 11 else g_m)
    return ups.material_outline(im, ups.OUT_WARM, 0.42)


def make_driftwood_fence_segment(w_px=48):
    im = Image.new("RGBA", (w_px, 18), (0, 0, 0, 0))
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")
    posts = list(range(5, w_px - 4, 12))
    for i in range(len(posts) - 1):
        d.line([(posts[i], 9), (posts[i + 1], 11)], fill=ups.PARCHMENT[1], width=2)
        d.line([(posts[i], 8), (posts[i + 1], 10)], fill=ups.PARCHMENT[3], width=1)
    for p in posts:
        ups.soft_ground_shadow(im, p - 2, 13, p + 4, 17, 70)
        for yy in range(4, 15):
            px[p - 1, yy] = ups.WOOD_OAK[3]; px[p, yy] = ups.WOOD_OAK[2]; px[p + 1, yy] = ups.WOOD_DARK[1]
        px[p, 3] = ups.WOOD_OAK[3]
    return ups.material_outline(im, ups.OUT_WARM, 0.42)


def make_fishbone_signpost():
    im = Image.new("RGBA", (20, 26), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 6, 20, 14, 25, 75)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")
    for yy in range(5, 23):
        px[9, yy] = ups.WOOD_OAK[3]; px[10, yy] = ups.WOOD_OAK[1]
    d.line([(3, 10), (16, 10)], fill=rgba(BONE["hl"]), width=2)
    d.line([(3, 11), (16, 11)], fill=rgba(BONE["d"]), width=1)
    for rx in (6, 9, 12):
        d.line([(rx, 7), (rx, 13)], fill=rgba(BONE["l"]), width=1)
    d.polygon([(14, 10), (17, 7), (17, 13)], fill=rgba(BONE["hl"]))
    return ups.material_outline(im, ups.OUT_WARM, 0.42)


def make_chowder_firepot():
    """3/4 tripod driftwood cooking frame with hanging bubbling copper chowder pot over embers."""
    w, h = 28, 28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 4, 19, w - 4, h - 1, 90)
    d = ImageDraw.Draw(im, "RGBA")
    px = im.load()
    # Stone hearth ring & glowing embers
    d.ellipse([6, 19, 22, 25], fill=(72, 68, 66, 255))
    d.ellipse([8, 20, 20, 24], fill=(238, 104, 38, 255))
    d.ellipse([11, 21, 17, 23], fill=(255, 222, 108, 255))
    # Tripod poles (back pole first, then pot, then front poles)
    d.line([(14, 4), (14, 21)], fill=ups.WOOD_DARK[1], width=1)
    # 3D Hammered copper/iron kettle + golden clam chowder
    d.ellipse([8, 12, 20, 21], fill=(56, 52, 56, 255))
    d.ellipse([9, 12, 18, 19], fill=(92, 86, 90, 255))
    d.ellipse([9, 11, 19, 15], fill=(238, 186, 86, 255))
    px[12, 12] = (255, 244, 192, 255); px[15, 13] = (218, 102, 72, 255)
    d.line([(5, 23), (14, 3)], fill=ups.WOOD_OAK[2], width=2)
    d.line([(23, 23), (14, 3)], fill=ups.WOOD_OAK[1], width=2)
    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def make_harpoon_weapon_rack():
    """3/4 driftwood rack holding 4 bone-tipped reef harpoons, coral tridents & coiled rope."""
    w, h = 28, 26
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 3, 19, w - 3, h - 1, 85)
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")
    ups.draw_wood_box(px, 4, 19, w - 5, 22, ups.WOOD_DARK, seed=12, horizontal=True)
    ups.draw_wood_box(px, 5, 8, 7, 21, ups.WOOD_OAK, seed=13, horizontal=False)
    ups.draw_wood_box(px, w - 8, 8, w - 6, 21, ups.WOOD_OAK, seed=14, horizontal=False)
    ups.draw_wood_box(px, 4, 12, w - 5, 14, ups.WOOD_OAK, seed=15, horizontal=True)
    for idx, sx in enumerate((9, 13, 17, 20)):
        for yy in range(6, 21):
            px[sx, yy] = ups.WOOD_OAK[3 if idx % 2 == 0 else 2]
        # Bone harpoon barb or coral trident prongs
        tip_c = (96, 238, 232, 255) if idx == 2 else (*BONE["hl"], 255)
        px[sx, 4] = tip_c; px[sx, 5] = tip_c
        px[sx - 1, 5] = tip_c; px[sx + 1, 5] = (*BONE["b"], 255)
    # Coiled hemp line at base
    d.ellipse([18, 17, 25, 23], fill=ups.PARCHMENT[1])
    d.ellipse([19, 17, 24, 21], fill=ups.PARCHMENT[2])
    return ups.material_outline(im, ups.OUT_WARM, 0.42)


def make_wicker_fish_baskets(seed=1):
    """Two woven 3/4 reed baskets overflowing with gleaming silver reef-fish & pink clams."""
    w, h = 28, 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 2, 12, w - 2, h - 1, 82)
    d = ImageDraw.Draw(im, "RGBA")
    px = im.load()
    for bx, by, rw, is_clam in ((9, 11, 6, False), (19, 13, 5, (seed % 2 == 1))):
        for yy in range(by, by + 6):
            for xx in range(bx - rw, bx + rw + 1):
                lit = (xx < bx)
                weave = ((xx + yy) % 2 == 0)
                px[xx, yy] = (ups.WOOD_OAK[3] if weave else ups.WOOD_OAK[2]) if lit else (ups.WOOD_OAK[1] if weave else ups.WOOD_DARK[1])
        d.ellipse([bx - rw, by - 3, bx + rw, by + 2], fill=ups.WOOD_DARK[0])
        if is_clam:
            for ox in (-3, 0, 2):
                d.ellipse([bx + ox - 2, by - 3, bx + ox + 2, by + 1], fill=(232, 132, 146, 255))
                px[bx + ox, by - 2] = (250, 248, 244, 255)
        else:
            for ox, fc in ((-3, (96, 184, 214, 255)), (0, (142, 214, 228, 255)), (3, (82, 162, 196, 255))):
                d.ellipse([bx + ox - 2, by - 4, bx + ox + 2, by + 1], fill=fc)
                px[bx + ox - 1, by - 3] = (242, 252, 255, 255)
    return ups.material_outline(im, ups.OUT_WARM, 0.42)


def make_pearl_sorting_table():
    """Outdoor 3/4 driftwood sorting bench topped with open pearl oysters, coral scales & shells."""
    tbl = make_mini_table(28, 12, [(4, 2, (238, 146, 162)), (11, 2, (98, 238, 232)), (19, 2, (248, 206, 86))])
    return tbl


def make_stacked_timber_pile():
    """3/4 pyramid of seasoned swamp-cypress logs & cut boardwalk planks lashed with rope."""
    w, h = 32, 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 3, 12, w - 3, h - 1, 88)
    d = ImageDraw.Draw(im, "RGBA")
    px = im.load()
    for row_logs, ly in (((6, 12, 18), 12), ((9, 15), 8)):
        for lx in row_logs:
            ups.draw_wood_box(px, lx, ly, lx + 11, ly + 4, ups.WOOD_OAK, seed=lx + ly, horizontal=True)
            # Cut log end-grain rings on left face
            d.ellipse([lx - 2, ly, lx + 2, ly + 4], fill=rgba(DRIFT["l"]))
            px[lx, ly + 2] = (*BARK["d"], 255)
    # Hemp rope binding straps
    for rx in (11, 21):
        d.line([(rx, 8), (rx, 16)], fill=ups.PARCHMENT[2], width=1)
    return ups.material_outline(im, ups.OUT_WARM, 0.42)


def make_driftwood_bench():
    """Cozy 3/4 woodgrained plank bench on log blocks."""
    w, h = 26, 14
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ups.soft_ground_shadow(im, 3, 8, w - 3, h - 1, 78)
    px = im.load()
    ups.draw_wood_box(px, 4, 7, 7, 11, ups.WOOD_DARK, seed=3, horizontal=False)
    ups.draw_wood_box(px, w - 8, 7, w - 5, 11, ups.WOOD_DARK, seed=4, horizontal=False)
    ups.draw_wood_box(px, 3, 4, w - 4, 8, ups.WOOD_OAK, seed=5, horizontal=True)
    for xx in range(3, w - 3):
        px[xx, 4] = ups.WOOD_OAK[3]
    return ups.material_outline(im, ups.OUT_WARM, 0.42)
