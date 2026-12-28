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
        draw_organic_reef_wall(wd, 0, 0, w - 1, h - 1, rnd)
        wd.rectangle([0, 0, w - 1, 3], fill=rgba(REEF_PAL["l"]))
        wd.line([(0, 0), (w - 1, 0)], fill=rgba(REEF_PAL["hl"]))
        wd.line([(0, 4), (w - 1, 4)], fill=rgba(REEF_PAL["dd"]))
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


def _hash2(x, y, seed=0):
    n = (int(x) * 374761393 + int(y) * 668265263 + int(seed) * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def _blend_px(im, x, y, col_rgba):
    w, h = im.size
    if not (0 <= x < w and 0 <= y < h):
        return
    px = im.load()
    sr, sg, sb, sa = col_rgba
    dr, dg, db, da = px[x, y]
    a = sa / 255.0
    inv = 1.0 - a
    px[x, y] = (
        int(sr * a + dr * inv),
        int(sg * a + dg * inv),
        int(sb * a + db * inv),
        min(255, int(sa + da * inv)),
    )


def _stamp_with_shadow(base_im, draw_fn, dx=1, dy=2, shadow_alpha=115):
    """Render an overlay onto a temp layer, drop a soft tinted contact shadow onto base_im, then composite."""
    ov = Image.new("RGBA", base_im.size, (0, 0, 0, 0))
    draw_fn(ov)
    sh = Image.new("RGBA", base_im.size, (0, 0, 0, 0))
    sp = ov.load()
    shp = sh.load()
    w, h = ov.size
    for yy in range(h):
        ty = yy + dy
        if not (0 <= ty < h):
            continue
        for xx in range(w):
            tx = xx + dx
            if 0 <= tx < w and sp[xx, yy][3] > 24:
                shp[tx, ty] = (16, 14, 22, int(sp[xx, yy][3] * (shadow_alpha / 255.0)))
    base_im.alpha_composite(sh)
    base_im.alpha_composite(ov)


def _draw_curved_rib(im, x0, y0, x1, y1, bow_x, pal, thick=3, lash_step=7, lash_col=(186, 148, 92)):
    """Draws a sculpted 3D rib arch that curves with the roof dome, with rim light, underside shade,
    lashings, and a soft contact shadow cast onto the shingles beneath it."""
    def _paint(ov):
        px = ov.load()
        w, h = ov.size
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for i in range(steps + 1):
            t = i / float(steps)
            bx = x0 + (x1 - x0) * t + math.sin(t * math.pi) * bow_x
            by = y0 + (y1 - y0) * t
            ix, iy = int(round(bx)), int(round(by))
            is_lash = (i % (lash_step * 2) in (0, 1)) and (0.12 < t < 0.88)
            for ox in range(thick):
                tx = ix + ox - thick // 2
                if 0 <= tx < w and 0 <= iy < h:
                    if is_lash:
                        c = lash_col if ox == 0 else (max(0, lash_col[0] - 58), max(0, lash_col[1] - 52), max(0, lash_col[2] - 42))
                    else:
                        c = pal["hl"] if ox == 0 else (pal["b"] if ox < thick - 1 else pal["d"])
                    px[tx, iy] = rgba(c)
    _stamp_with_shadow(im, _paint, dx=1, dy=1, shadow_alpha=120)


def _draw_round_shield(im, cx, cy, r, base_c, hi_c, dk_c, boss_c=(244, 236, 212)):
    """Detailed riveted wooden buckler shield with vertical plank seams, bronze boss, rim studs & cast shadow."""
    def _paint(ov):
        d = ImageDraw.Draw(ov, "RGBA")
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(dk_c), outline=(34, 24, 20, 255))
        d.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], fill=rgba(base_c))
        d.line([(cx - r + 3, cy - r + 2), (cx - r + 3, cy + r - 2)], fill=rgba(dk_c), width=1)
        d.line([(cx + r - 3, cy - r + 2), (cx + r - 3, cy + r - 2)], fill=rgba(dk_c), width=1)
        d.arc([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], start=185, end=330, fill=rgba(hi_c), width=1)
        for rx_r, ry_r in ((cx, cy - r + 1), (cx, cy + r - 1), (cx - r + 1, cy), (cx + r - 1, cy)):
            d.point((rx_r, ry_r), fill=(214, 198, 168, 255))
        d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=rgba(boss_c), outline=(66, 56, 46, 255))
        d.point((cx - 1, cy - 1), fill=(255, 252, 240, 255))
    _stamp_with_shadow(im, _paint, dx=1, dy=2, shadow_alpha=130)


def _draw_tiny_glow_shroom(im, px_x, px_y, cap_c, hi_c, stem_c=(186, 214, 178), r=3):
    """Shaded bioluminescent shelf mushroom with gill shadow, soft glow spill, and cast shadow."""
    for dy in range(-r - 3, r + 4):
        for dx in range(-r - 3, r + 4):
            d2 = dx * dx + dy * dy
            if d2 <= (r + 3) ** 2:
                al = int(46 * (1.0 - d2 / float((r + 3) ** 2)))
                if al > 2:
                    _blend_px(im, px_x + dx, px_y + dy, (cap_c[0], cap_c[1], cap_c[2], al))

    def _paint(ov):
        d = ImageDraw.Draw(ov, "RGBA")
        d.line([(px_x, px_y), (px_x, px_y + r + 1)], fill=rgba(stem_c), width=1)
        d.point((px_x + 1, px_y + 1), fill=(116, 138, 114, 255))
        d.ellipse([px_x - r, px_y - r, px_x + r, px_y + 1], fill=rgba(cap_c), outline=(28, 42, 34, 255))
        d.line([(px_x - r + 1, px_y), (px_x + r - 1, px_y)], fill=(max(0, cap_c[0] - 50), max(0, cap_c[1] - 50), max(0, cap_c[2] - 32), 255))
        d.point((px_x - 1, px_y - r + 1), fill=rgba(hi_c))
        if r >= 3:
            d.point((px_x + 1, px_y - r + 2), fill=rgba(hi_c))
    _stamp_with_shadow(im, _paint, dx=1, dy=1, shadow_alpha=120)


def _draw_tiny_starfish(im, cx, cy, col=(238, 112, 82)):
    def _paint(ov):
        d = ImageDraw.Draw(ov, "RGBA")
        dk = (max(0, col[0] - 62), max(0, col[1] - 48), max(0, col[2] - 38), 255)
        hi = (min(255, col[0] + 44), min(255, col[1] + 54), min(255, col[2] + 48), 255)
        for dx, dy in ((0, -3), (0, -2), (0, -1), (-3, 0), (-2, 0), (-1, 0), (1, 0), (2, 0), (3, 0),
                       (-1, 1), (-2, 2), (1, 1), (2, 2)):
            c = hi if (dx <= 0 and dy <= 0 and (abs(dx) + abs(dy) <= 2)) else (dk if (dx > 1 or dy > 1) else rgba(col))
            d.point((cx + dx, cy + dy), fill=c)
        d.point((cx, cy), fill=(252, 212, 178, 255))
    _stamp_with_shadow(im, _paint, dx=1, dy=1, shadow_alpha=115)


def _draw_smoke_vent_hood(im, chx, chy, style):
    """Detailed coastal woven-twig, coral-stone, or riveted-iron smoke hood seated with contact shadow."""
    def _paint(ov):
        sd = ImageDraw.Draw(ov, "RGBA")
        if style == "deepfin":
            sd.rectangle([chx, chy - 8, chx + 7, chy + 3], fill=rgba(CORAL_STONE["b"]), outline=OUTL)
            sd.line([(chx + 1, chy - 7), (chx + 1, chy + 2)], fill=rgba(CORAL_STONE["hl"]))
            sd.line([(chx + 6, chy - 7), (chx + 6, chy + 2)], fill=rgba(CORAL_STONE["dd"]))
            sd.line([(chx + 1, chy - 4), (chx + 6, chy - 4)], fill=rgba(CORAL_STONE["mortar"]))
            sd.line([(chx + 1, chy - 1), (chx + 6, chy - 1)], fill=rgba(CORAL_STONE["mortar"]))
            sd.rectangle([chx - 1, chy - 10, chx + 8, chy - 8], fill=rgba(CORAL_STONE["hl"]), outline=OUTL)
            sd.rectangle([chx + 2, chy - 9, chx + 5, chy - 9], fill=(92, 238, 242, 255))
        elif style == "reefclaw":
            sd.ellipse([chx - 1, chy + 1, chx + 8, chy + 5], fill=(42, 36, 36, 255))
            sd.rectangle([chx + 1, chy - 8, chx + 6, chy + 3], fill=(66, 64, 70, 255), outline=(26, 24, 28, 255))
            sd.line([(chx + 2, chy - 7), (chx + 2, chy + 2)], fill=(128, 124, 134, 255))
            sd.line([(chx + 5, chy - 7), (chx + 5, chy + 2)], fill=(38, 36, 42, 255))
            sd.line([(chx + 1, chy - 3), (chx + 6, chy - 3)], fill=(104, 74, 58, 255))
            sd.polygon([(chx - 2, chy - 9), (chx + 3, chy - 14), (chx + 9, chy - 9)], fill=(112, 74, 56, 255), outline=(34, 26, 24, 255))
            sd.line([(chx - 1, chy - 9), (chx + 3, chy - 13)], fill=(176, 124, 92, 255))
        elif style == "tidefin":
            sd.rectangle([chx, chy - 6, chx + 7, chy + 3], fill=rgba(DRIFT["b"]), outline=rgba(DRIFT["o"]))
            sd.line([(chx + 1, chy - 5), (chx + 1, chy + 2)], fill=rgba(DRIFT["hl"]))
            sd.line([(chx + 1, chy - 2), (chx + 6, chy - 2)], fill=rgba(DRIFT["dd"]))
            sd.polygon([(chx - 2, chy - 6), (chx + 3, chy - 11), (chx + 9, chy - 6)], fill=rgba(BONE["l"]), outline=rgba(BONE["o"]))
            sd.line([(chx - 1, chy - 6), (chx + 3, chy - 10)], fill=rgba(BONE["hl"]))
        else:
            sd.polygon([(chx, chy + 3), (chx + 1, chy - 7), (chx + 7, chy - 7), (chx + 8, chy + 3)],
                       fill=rgba(BARK["b"]), outline=rgba(BARK["o"]))
            sd.line([(chx + 1, chy + 2), (chx + 2, chy - 6)], fill=rgba(BARK["hl"]))
            sd.line([(chx + 6, chy + 2), (chx + 6, chy - 6)], fill=rgba(BARK["dd"]))
            sd.line([(chx, chy - 1), (chx + 8, chy - 1)], fill=(208, 168, 108, 255))
            sd.line([(chx + 1, chy + 1), (chx + 7, chy + 1)], fill=(142, 104, 58, 255))
            sd.rectangle([chx - 1, chy - 9, chx + 9, chy - 7], fill=rgba(DRIFT["l"]), outline=rgba(DRIFT["o"]))
            sd.rectangle([chx + 2, chy - 8, chx + 6, chy - 8], fill=(32, 24, 22, 255))
    for sy in range(chy + 2, chy + 6):
        for sx in range(chx - 1, chx + 9):
            _blend_px(im, sx, sy, (24, 20, 22, 58))
    _stamp_with_shadow(im, _paint, dx=2, dy=2, shadow_alpha=128)


def _draw_detailed_skull_gable(im, cx, cy):
    """Sculpted bleached leviathan skull + timber gable mount + curved tusks + contact shadow."""
    def _paint(d_im):
        d = ImageDraw.Draw(d_im, "RGBA")
        d.polygon([(cx - 19, cy + 7), (cx, cy - 10), (cx + 19, cy + 7)], fill=rgba(BARK["d"]), outline=OUTL)
        d.line([(cx - 17, cy + 6), (cx, cy - 8)], fill=rgba(DRIFT["l"]), width=1)
        d.line([(cx + 17, cy + 6), (cx, cy - 8)], fill=rgba(BARK["dd"]), width=1)
        d.ellipse([cx - 12, cy - 6, cx + 12, cy + 6], fill=rgba(BONE["d"]), outline=rgba(BONE["o"]))
        d.ellipse([cx - 11, cy - 5, cx + 10, cy + 4], fill=rgba(BONE["b"]))
        d.ellipse([cx - 9, cy - 4, cx + 7, cy + 1], fill=rgba(BONE["l"]))
        d.line([(cx - 6, cy - 4), (cx + 4, cy - 4)], fill=rgba(BONE["hl"]), width=1)
        for ex in (cx - 7, cx + 3):
            d.ellipse([ex, cy - 2, ex + 4, cy + 2], fill=(22, 18, 22, 255))
            d.point((ex + 1, cy - 1), fill=(58, 52, 58, 255))
        d.polygon([(cx - 2, cy + 1), (cx, cy - 1), (cx + 2, cy + 1)], fill=(28, 22, 26, 255))
        for fx, sgn in ((-10, -1), (-5, -1), (5, 1), (10, 1)):
            d.line([(cx + fx, cy + 4), (cx + fx + sgn * 2, cy + 9)], fill=rgba(BONE["o"]), width=3)
            d.line([(cx + fx, cy + 4), (cx + fx + sgn * 2, cy + 9)], fill=rgba(BONE["hl"]), width=1)
    _stamp_with_shadow(im, _paint, dx=1, dy=3, shadow_alpha=145)


REEF_PAL = dict(
    o=(22, 28, 34), mortar=(36, 48, 54),
    dd=(42, 58, 64), d=(62, 84, 90),
    b=(88, 114, 116), l=(118, 146, 144), hl=(158, 182, 174),
)


def draw_organic_reef_wall(d, x0, y0, x1, y1, rnd):
    """Organic sea-worn reef-coral cobble masonry with moss crevices & barnacles (no cut bricks!)."""
    d.rectangle([x0, y0, x1, y1], fill=rgba(REEF_PAL["d"]))
    for _ in range(int(max(1, (x1 - x0) * (y1 - y0)) / 16)):
        rx = rnd.randint(x0, x1)
        ry = rnd.randint(y0, y1)
        rw = rnd.randint(3, 6)
        rh = rnd.randint(2, 4)
        c = REEF_PAL[rnd.choice(["dd", "d", "b", "b", "l"])]
        d.ellipse([rx - rw, ry - rh, rx + rw, ry + rh], fill=rgba(c), outline=rgba(REEF_PAL["o"]))
        d.point((rx - 1, ry - 1), fill=rgba(REEF_PAL["hl"]))
    for _ in range(max(10, (x1 - x0) // 3)):
        mx = rnd.randint(x0 + 2, max(x0 + 2, x1 - 2))
        my = rnd.randint(y0 + 1, max(y0 + 1, y1 - 1))
        d.ellipse([mx - 1, my - 1, mx + 2, my + 1], fill=rgba(MOSS["b"]))
        d.point((mx, my - 1), fill=rgba(MOSS["hl"]))
    for _ in range(12):
        bx = rnd.randint(x0 + 2, max(x0 + 2, x1 - 2))
        by = rnd.randint(y0 + 2, max(y0 + 2, y1 - 2))
        d.point((bx, by), fill=(228, 224, 206, 255))


def _build_deepfin_grotto_roof(bw, bh, hid, rnd):
    """Deepfin Mossy Reef-Stone Grotto roof: organic craggy boulder dome covering 100% of
    all four wall corners (incl. back corners!), ZERO front windows, mossy stone arch door,
    hanging sea-glass lantern, Bayer-dithered strata/moss, glow-shrooms & coral sprigs."""
    rox, roy = -10, -16
    ox, oy = -rox, -roy
    sw, sh = bw + 20, bh + 20
    cx_s = ox + bw // 2
    flip_var = (rnd.random() < 0.5)
    seed_i = sum(ord(ch) for ch in hid)
    c_bot = 4

    spr = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    fw0, fw1 = ox, ox + bw - 1
    fy0, fy1 = oy + bh - 24, oy + bh - 1
    eaves_base_y = oy + bh - 18

    # 1. 3/4 South Reef-Coral Wall Facade (ZERO FRONT WINDOWS!)
    wall_tmp = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wall_tmp, "RGBA")
    draw_organic_reef_wall(wd, fw0, fy0, fw1, fy1, rnd)
    w_mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(w_mask).polygon([
        (fw0, fy0), (fw1, fy0), (fw1, fy1 - c_bot), (fw1 - c_bot, fy1),
        (fw0 + c_bot, fy1), (fw0, fy1 - c_bot),
    ], fill=255)
    spr.paste(wall_tmp, (0, 0), w_mask)

    sd = ImageDraw.Draw(spr, "RGBA")
    sd.rectangle([fw0 + 1, fy0, fw1 - 1, eaves_base_y + 6], fill=(10, 14, 18, 160))

    # Rough mossy reef-stone arch framing weathered driftwood doorway
    sd.rounded_rectangle([cx_s - 12, fy1 - 17, cx_s + 12, fy1], radius=9, fill=rgba(REEF_PAL["b"]), outline=rgba(REEF_PAL["o"]))
    sd.arc([cx_s - 11, fy1 - 16, cx_s + 11, fy1 - 2], 195, 345, fill=rgba(REEF_PAL["hl"]), width=1)
    sd.point((cx_s - 10, fy1 - 10), fill=rgba(MOSS["hl"]))
    sd.point((cx_s + 9, fy1 - 11), fill=rgba(MOSS["b"]))
    sd.rounded_rectangle([cx_s - 9, fy1 - 14, cx_s + 9, fy1], radius=7, fill=rgba(DRIFT["b"]), outline=OUTL)
    for dx_p in (-4, 0, 4):
        sd.line([(cx_s + dx_p, fy1 - 12), (cx_s + dx_p, fy1 - 1)], fill=rgba(BARK["d"]))
    sd.point((cx_s + 4, fy1 - 6), fill=rgba(GOLD["hl"]))

    # Single tiny hanging sea-glass lantern beside the door frame (NO windows)
    lx = cx_s + (16 if flip_var else -16)
    ly = fy1 - 11
    sd.line([(lx, eaves_base_y + 1), (lx, ly)], fill=(26, 32, 40, 255))
    sd.rectangle([lx - 2, ly, lx + 2, ly + 4], fill=(44, 164, 188, 255), outline=(22, 28, 36, 255))
    sd.rectangle([lx - 1, ly + 1, lx + 1, ly + 3], fill=(176, 255, 252, 255))

    # 2. Full-Coverage Craggy Reef-Stone Boulder Roof (100% coverage of all back corners!)
    rock_ramp = [(32, 48, 56), (48, 70, 76), (68, 96, 100), (96, 128, 126), (138, 166, 158)]
    moss_ramp = [(26, 52, 26), (42, 82, 34), (64, 118, 44), (96, 156, 60), (136, 192, 86)]
    px = spr.load()

    rcx = cx_s
    rcy = oy + 24
    rx_b = bw * 0.5 + 7.5
    ry_b = 29.0
    eaves_y = eaves_base_y + 1

    for y_c in range(2, min(sh - 2, eaves_y + 5)):
        for x_c in range(2, sw - 2):
            nx = (x_c - rcx) / rx_b
            ny = (y_c - rcy) / ry_b
            ang = math.atan2(ny, nx)
            wob = 1.0 + 0.042 * math.sin(ang * 5.0 + 0.7 + (seed_i % 5) * 0.4) + 0.028 * math.cos(ang * 8.0 - 0.5)
            # Fuller boxy-round upper shoulders (p=3.2) guarantee zero back-corner leaks!
            if y_c < rcy:
                dist = (abs(nx / wob) ** 3.25 + abs(ny / wob) ** 2.70) ** (1.0 / 2.95)
            else:
                dist = (abs(nx / wob) ** 2.90 + abs(ny / wob) ** 2.35) ** (1.0 / 2.60)
            if dist > 1.0:
                continue

            door_arch = 3.0 * max(0.0, 1.0 - (abs(x_c - cx_s) / 15.0) ** 2)
            eave_wave = (_hash2(x_c // 3, 2, seed_i + 17) - 0.5) * 3.0 + math.sin(x_c * 0.35 + seed_i) * 1.1
            if y_c > eaves_y - door_arch + eave_wave:
                continue

            nz = math.sqrt(max(0.04, 1.0 - min(0.96, dist * dist)))
            macro_n = _hash2(x_c // 8, y_c // 6, seed_i + 41)
            mid_n = _hash2(x_c // 4, y_c // 3, seed_i + 83)
            fine_n = _hash2(x_c // 2, y_c // 2, seed_i + 19)

            strata = math.sin((y_c * 0.52 + x_c * 0.14) + macro_n * 2.4)
            ridge_val = -0.24 if strata < -0.78 else (0.10 if strata > 0.65 else 0.0)
            crag = math.sin(x_c * 0.32 - y_c * 0.22 + mid_n * 1.8)
            crag_val = -0.18 if (crag > 0.88 and y_c > 12) else 0.0

            light = 0.54 * nz - 0.26 * nx - 0.28 * ny + 0.36 + (mid_n - 0.5) * 0.18 + (fine_n - 0.5) * 0.08 + ridge_val + crag_val
            if y_c > eaves_y - door_arch + eave_wave - 2.4:
                light -= 0.20

            moss_score = _hash2(x_c // 6, y_c // 5, seed_i + 91) * 0.60 + _hash2(x_c // 3, y_c // 3, seed_i + 47) * 0.40
            use_moss = (moss_score > 0.50 and ny < 0.38) or (moss_score > 0.62)
            ramp = moss_ramp if use_moss else rock_ramp
            if use_moss:
                light += 0.04

            sc_l = max(0.0, min(0.999, light)) * (len(ramp) - 1)
            ilo = int(sc_l)
            bt = (BAYER4[y_c & 3][x_c & 3] + 0.5) / 16.0
            idx = min(len(ramp) - 1, ilo + (1 if (sc_l - ilo) > bt else 0))
            c = ramp[idx]
            px[x_c, y_c] = (c[0], c[1], c[2], 255)

    # 3. Natural stone-lipped glowing cyan tide-pool oculus at crown
    oc_y = oy + 10
    def _draw_grotto_oculus(ov):
        od = ImageDraw.Draw(ov, "RGBA")
        od.ellipse([cx_s - 11, oc_y - 6, cx_s + 11, oc_y + 6], fill=(42, 62, 68, 255), outline=(22, 30, 36, 255))
        od.arc([cx_s - 10, oc_y - 5, cx_s + 10, oc_y + 5], 190, 330, fill=(142, 174, 166, 255))
        od.ellipse([cx_s - 8, oc_y - 4, cx_s + 8, oc_y + 4], fill=(28, 152, 186, 255))
        od.ellipse([cx_s - 5, oc_y - 2, cx_s + 5, oc_y + 2], fill=(116, 248, 244, 255))
        od.point((cx_s - 2, oc_y - 1), fill=(242, 255, 255, 255))
        od.point((cx_s - 1, oc_y - 1), fill=(242, 255, 255, 255))
        od.point((cx_s + 8, oc_y - 3), fill=rgba(MOSS["hl"]))
        od.point((cx_s + 9, oc_y - 2), fill=rgba(MOSS["b"]))
    _stamp_with_shadow(spr, _draw_grotto_oculus, dx=0, dy=2, shadow_alpha=125)

    # Hanging sea-moss tendrils along south rim (skipping door arch)
    for vx in range(fw0 + 6, fw1 - 5, 8):
        if abs(vx - cx_s) < 12:
            continue
        vlen = rnd.randint(5, 10)
        for vi in range(vlen):
            swv = int(round(math.sin(vi * 0.7) * 1.1))
            col = MOSS["hl"] if vi % 2 == 0 else MOSS["b"]
            _blend_px(spr, vx + swv, eaves_y - 1 + vi, rgba(col))
            if vi in (2, 5):
                _blend_px(spr, vx + swv + 1, eaves_y - 1 + vi, rgba(MOSS["l"]))

    # Glowing cyan tide-mushrooms, branching coral sprigs & tiny barnacles
    sh_s = -1 if flip_var else 1
    _draw_tiny_glow_shroom(spr, cx_s + sh_s * 26, eaves_y - 9, (78, 242, 226), (198, 255, 250), r=3)
    _draw_tiny_glow_shroom(spr, cx_s + sh_s * 20, eaves_y - 5, (78, 242, 226), (198, 255, 250), r=2)
    _draw_tiny_glow_shroom(spr, cx_s - sh_s * 24, eaves_y - 12, (112, 248, 236), (218, 255, 252), r=2)
    _draw_tiny_glow_shroom(spr, cx_s - sh_s * 29, eaves_y - 8, (78, 242, 226), (198, 255, 250), r=2)

    rd = ImageDraw.Draw(spr, "RGBA")
    for px_c, py_c in ((cx_s + 22, oy + 10), (cx_s - 24, oy + 12), (cx_s + 32, oy + 28)):
        rd.line([(px_c, py_c + 2), (px_c, py_c - 3)], fill=(216, 92, 92, 255), width=2)
        rd.line([(px_c, py_c), (px_c - 3, py_c - 2)], fill=(246, 154, 138, 255))
        rd.line([(px_c, py_c - 1), (px_c + 3, py_c - 3)], fill=(246, 154, 138, 255))
    for bx, by in ((fw0 + 12, eaves_y - 4), (fw0 + 14, eaves_y - 3), (fw1 - 14, eaves_y - 5), (fw1 - 12, eaves_y - 3), (cx_s + 14, oy + 18)):
        rd.point((bx, by), fill=(228, 224, 206, 255))
        rd.point((bx + 1, by), fill=(154, 152, 138, 255))

    return ups.material_outline(spr, ups.OUT_WARM, 0.44), (rox, roy)


def _build_volumetric_pod_roof(bw, bh, style, hid, rnd):
    """Per-tribe sculpted 3/4 coastal-swamp roofs with real surface materiality, curved 3D ribs,
    overlapping courses, cloth drape folds, and grounded contact shadows under every prop."""
    if style == "deepfin":
        return _build_deepfin_grotto_roof(bw, bh, hid, rnd)
    rox, roy = -10, -16
    ox, oy = -rox, -roy
    sw, sh = bw + 20, bh + 20
    cx_s = ox + bw // 2
    cut = 9 if style != "chieftain" else 11
    flip_var = (rnd.random() < 0.5)
    seed_i = sum(ord(ch) for ch in hid)

    spr = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spr, "RGBA")

    # 1. Full-Width Lower 3/4 Front Wall Facade matching b_im's exact outer width [ox .. ox+bw-1]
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

    c_bot = cut // 2
    w_mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(w_mask).polygon([
        (fw0, fy0), (fw1, fy0),
        (fw1, fy1 - c_bot), (fw1 - c_bot, fy1),
        (fw0 + c_bot, fy1), (fw0, fy1 - c_bot),
    ], fill=255)
    spr.paste(wall_tmp, (0, 0), w_mask)

    for px_post in (fw0 + 1, fw1 - 3):
        sd.rectangle([px_post, fy0 + 2, px_post + 2, fy1 - c_bot], fill=rgba(BONE["d"] if style == "deepfin" else BARK["d"]))
    eaves_base_y = oy + bh - 18
    sd.rectangle([fw0 + 1, fy0, fw1 - 1, eaves_base_y + 6], fill=(10, 12, 16, 158))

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

    # 2. Rich Hue-Shifted Per-Tribe Ramps
    ramps = {
        "mirefin":   [(24, 42, 20), (44, 70, 28), (70, 104, 38), (108, 144, 52), (154, 188, 76)],
        "chieftain": [(32, 50, 24), (56, 86, 34), (88, 126, 48), (130, 168, 66), (180, 210, 94)],
        "deepfin":   [(18, 28, 60), (30, 52, 98), (44, 86, 148), (68, 134, 196), (120, 202, 236)],
        "tidefin":   [(84, 72, 42), (124, 108, 62), (168, 148, 86), (208, 188, 118), (242, 224, 160)],
        "reefclaw":  [(60, 26, 24), (98, 44, 36), (140, 68, 48), (182, 100, 66), (222, 142, 94)],
    }[style]
    moss_ramp = [(22, 48, 24), (36, 76, 32), (58, 112, 42), (88, 150, 58), (128, 186, 82)]
    shell_ramp = [(48, 96, 98), (78, 142, 140), (118, 186, 178), (164, 220, 210), (214, 246, 236)]
    sail_ramp = [(126, 110, 84), (156, 140, 108), (188, 172, 138), (218, 204, 170), (244, 232, 202)]

    px = spr.load()
    y_top = 4 if style != "chieftain" else 3
    y_ridge = 15 if style != "chieftain" else 14

    def _roof_bounds(yc):
        if style == "deepfin":
            t_all = (yc - y_top) / float(max(1, eaves_base_y - y_top))
            dome_w = math.sin(min(1.0, t_all ** 0.72) * math.pi * 0.52)
            inset = int(round((1.0 - dome_w) * 20))
            return ox - 5 + inset, ox + bw + 4 - inset
        if style == "tidefin":
            t_all = (yc - y_top) / float(max(1, eaves_base_y - y_top))
            curve = math.sqrt(min(1.0, t_all * 1.12))
            inset = int(round((1.0 - curve) * 18))
            return ox - 6 + inset, ox + bw + 5 - inset
        if style == "chieftain":
            if yc <= y_ridge:
                t_back = (yc - y_top) / float(max(1, y_ridge - y_top))
                inset = int(round((1.0 - math.sqrt(t_back)) * (cut + 3)))
                return ox - 6 + inset, ox + bw + 5 - inset
            t_front = (yc - y_ridge) / float(max(1, eaves_base_y - y_ridge))
            flare = int(round(3.5 * (t_front ** 1.25)))
            return ox - 6 - flare, ox + bw + 5 + flare
        if style == "mirefin":
            t_all = (yc - y_top) / float(max(1, eaves_base_y - y_top))
            dome = math.sin(min(1.0, t_all ** 0.78) * math.pi * 0.56)
            inset = int(round((1.0 - dome) * 19))
            return ox - 5 + inset, ox + bw + 4 - inset
        if yc <= y_ridge:
            t_back = (yc - y_top) / float(max(1, y_ridge - y_top))
            inset = int(round((1.0 - t_back) * (cut + 4)))
            return ox - 5 + inset, ox + bw + 4 - inset
        t_front = (yc - y_ridge) / float(max(1, eaves_base_y - y_ridge))
        flare = int(round(2.5 * t_front))
        return ox - 5 - flare, ox + bw + 4 + flare

    def _sail_mask(x_c, y_c, dx_norm):
        if style != "reefclaw":
            return False
        sx_edge = (cx_s - 6) if not flip_var else (cx_s + 6)
        side_ok = (x_c >= sx_edge + (y_c - y_ridge) // 3) if not flip_var else (x_c <= sx_edge - (y_c - y_ridge) // 3)
        return side_ok and (y_c >= y_ridge + 2) and (y_c <= eaves_base_y - 4) and (abs(dx_norm) < 0.78)

    # 3. Sculpted Roof Surface Shading (true overlapping courses, individual tile variation, cloth folds!)
    for y_c in range(y_top, eaves_base_y + 4):
        xl, xr = _roof_bounds(y_c)
        for x_c in range(max(2, xl), min(sw - 2, xr + 1)):
            dx_norm = (x_c - cx_s) / max(1.0, (xr - xl) * 0.5)
            saddle = (-2.6 * (dx_norm ** 2)) if style == "chieftain" else 0.0
            door_arch = (3.2 if style == "chieftain" else 2.6) * max(0.0, 1.0 - (abs(x_c - cx_s) / 16.0) ** 2)
            if style == "tidefin":
                fringe = 2.0 * abs(math.sin((x_c - cx_s) * 0.34)) - 0.8
            elif style == "deepfin":
                fringe = 1.8 * abs(math.sin((x_c - cx_s) * 0.42)) - 0.6
            elif style == "mirefin":
                fringe = (_hash2(x_c // 2, 1, seed_i) * 3.6 - 1.2)
            else:
                fringe = (_hash2(x_c, 3, seed_i) * 2.2 - 0.8)
            y_eave_here = eaves_base_y - door_arch + fringe
            if y_c > y_eave_here:
                continue

            eff_ridge = y_ridge + saddle
            if style in ("deepfin", "tidefin", "mirefin"):
                t_v = (y_c - y_top) / float(max(1, eaves_base_y - y_top))
                nz = math.sqrt(max(0.08, 1.0 - 0.58 * (dx_norm ** 2)))
                base_l = 0.88 - 0.38 * (t_v ** 1.08) - 0.22 * dx_norm + 0.14 * nz
                if y_c < eff_ridge - 3:
                    base_l -= 0.18
            elif y_c < eff_ridge:
                tb = (y_c - y_top) / float(max(1, eff_ridge - y_top))
                base_l = 0.28 + 0.24 * tb - 0.16 * dx_norm
            else:
                tf = (y_c - eff_ridge) / float(max(1, eaves_base_y - eff_ridge))
                hip_bevel = max(0.0, abs(dx_norm) - 0.60) / 0.40
                hip_light = (0.14 * hip_bevel) if dx_norm < 0 else (-0.24 * hip_bevel)
                base_l = 0.88 - 0.36 * (tf ** 1.15) - 0.14 * dx_norm + hip_light

            active_ramp = ramps
            tex = 0.0
            if style == "deepfin":
                course_h = 6
                row = (y_c - y_top) // course_h
                cy_mod = (y_c - y_top) % course_h
                stagger = (row % 2) * 4
                tx = (x_c + stagger) % 8
                tile_id = (x_c + stagger) // 8
                jitter = (_hash2(tile_id, row, seed_i) - 0.5) * 0.20
                ux = (tx - 3.5) / 3.5
                edge_y = course_h - 1 - int(round(ux * ux * 2.0))
                if cy_mod == edge_y:
                    tex = -0.26
                elif cy_mod == edge_y + 1:
                    tex = -0.32
                elif cy_mod == 0:
                    tex = 0.14 + jitter
                else:
                    tex = jitter - (0.08 if tx == 0 else 0.0)
            elif style == "tidefin":
                band = (y_c - y_top) // 8
                cy_mod = (y_c - y_top) % 8
                if band >= 2 and (band % 2 == 1):
                    active_ramp = shell_ramp
                    stagger = (band % 2) * 4
                    tx = (x_c + stagger) % 9
                    tile_id = (x_c + stagger) // 9
                    jitter = (_hash2(tile_id, band, seed_i) - 0.5) * 0.14
                    ux = (tx - 4.0) / 4.0
                    edge_y = 7 - int(round(ux * ux * 2.2))
                    flute = 0.09 * math.cos(ux * math.pi * 2.0)
                    tex = -0.22 if cy_mod >= edge_y else (0.11 + jitter + flute)
                else:
                    reed_n = _hash2(x_c, band, seed_i + 7)
                    tex = -0.24 if cy_mod == 7 else (0.10 if cy_mod == 0 else (reed_n - 0.5) * 0.16)
            elif style == "reefclaw":
                if _sail_mask(x_c, y_c, dx_norm):
                    active_ramp = sail_ramp
                    pleat = math.sin((x_c * 0.42 - y_c * 0.28) + (1.2 if flip_var else 0.0))
                    weave = 0.05 if ((x_c + y_c) % 2 == 0) else -0.04
                    tex = 0.16 * pleat + weave
                else:
                    course_h = 6
                    row = (y_c - y_top) // course_h
                    cy_mod = (y_c - y_top) % course_h
                    stagger = (row % 2) * 4
                    tx = (x_c + stagger) % 9
                    tile_id = (x_c + stagger) // 9
                    jitter = (_hash2(tile_id, row, seed_i) - 0.5) * 0.24
                    if cy_mod == course_h - 1:
                        tex = -0.28
                    elif tx == 0:
                        tex = -0.22
                    elif cy_mod == 0:
                        tex = 0.11 + jitter
                    else:
                        tex = jitter + (_hash2(x_c, y_c, seed_i) - 0.5) * 0.08
                    if _sail_mask(x_c - 1, y_c - 1, dx_norm) or _sail_mask(x_c + 1, y_c - 1, dx_norm):
                        tex -= 0.24
            else:
                course_h = 8 if style == "chieftain" else 7
                row = (y_c - y_top) // course_h
                cy_mod = (y_c - y_top) % course_h
                stagger = (row % 2) * 3
                bundle_n = _hash2(x_c + stagger, row, seed_i + 19)
                grain_n = _hash2((x_c + stagger) // 2, row, seed_i + 3)
                wave_e = int(round((grain_n - 0.5) * 2.0))
                if cy_mod >= course_h - 1 + min(0, wave_e):
                    tex = -0.30
                elif cy_mod == 0:
                    tex = 0.12 + (bundle_n - 0.5) * 0.10
                else:
                    tex = (bundle_n - 0.5) * 0.18 + (0.09 if ((x_c + stagger) % 4 == 0) else -0.05)
                if style == "mirefin":
                    m_macro = _hash2(x_c // 7, (y_c - y_top) // 6, seed_i + 91)
                    m_micro = _hash2(x_c // 3, (y_c - y_top) // 3, seed_i + 47)
                    if (m_macro * 0.65 + m_micro * 0.35) > 0.62 and y_c < eaves_base_y - 2:
                        active_ramp = moss_ramp
                        tex += 0.04

            if y_eave_here - y_c < 2.2:
                base_l -= 0.18

            val = max(0.0, min(0.999, base_l + tex))
            scaled = val * (len(active_ramp) - 1)
            idx_lo = int(scaled)
            bayer_t = (BAYER4[y_c & 3][x_c & 3] + 0.5) / 16.0
            idx = min(len(active_ramp) - 1, idx_lo + (1 if (scaled - idx_lo) > bayer_t else 0))
            col = active_ramp[idx]
            px[x_c, y_c] = (col[0], col[1], col[2], 255)

    # 4. Sculpted Curved Ribs, Contact-Shadowed Props & Tribe-Specific Craft!
    rx0, rx1 = ox + cut - 1, ox + bw - cut

    if style == "mirefin":
        for rib_off, bow in ((-22, -4), (0, 0), (22, 4)):
            rx_mid = cx_s + rib_off
            if fw0 + 6 < rx_mid < fw1 - 6:
                _draw_curved_rib(spr, rx_mid, y_ridge - 3, rx_mid + (bow // 2), eaves_base_y - 2, bow, DRIFT, thick=3, lash_step=6)
        def _draw_mire_ridge(ov):
            od = ImageDraw.Draw(ov, "RGBA")
            od.rounded_rectangle([rx0 + 2, y_ridge - 5, rx1 - 2, y_ridge - 1], radius=2, fill=rgba(DRIFT["b"]), outline=rgba(DRIFT["o"]))
            od.line([(rx0 + 4, y_ridge - 4), (rx1 - 4, y_ridge - 4)], fill=rgba(DRIFT["hl"]))
            for lx_r in range(rx0 + 9, rx1 - 7, 13):
                od.line([(lx_r, y_ridge - 5), (lx_r, y_ridge - 1)], fill=(198, 162, 102, 255), width=1)
        _stamp_with_shadow(spr, _draw_mire_ridge, dx=0, dy=2, shadow_alpha=125)
        for vx in (fw0 + 10, fw1 - 12, cx_s - 19, cx_s + 19):
            if rnd.random() < 0.78:
                vlen = rnd.randint(6, 11)
                for vy_i in range(vlen):
                    sw_v = int(round(math.sin(vy_i * 0.6) * 1.1))
                    _blend_px(spr, vx + sw_v, eaves_base_y - 1 + vy_i, rgba(MOSS["b"] if vy_i % 2 else MOSS["hl"]))
                    if vy_i in (3, 6):
                        _blend_px(spr, vx + sw_v + 1, eaves_base_y - 1 + vy_i, rgba(MOSS["l"]))
        sh_side = -1 if flip_var else 1
        cap_c = (78, 242, 226) if hid == "hut_shaman" else (142, 232, 92)
        hi_c = (196, 255, 248) if hid == "hut_shaman" else (218, 252, 168)
        _draw_tiny_glow_shroom(spr, cx_s + sh_side * 24, eaves_base_y - 6, cap_c, hi_c, r=3)
        _draw_tiny_glow_shroom(spr, cx_s + sh_side * 19, eaves_base_y - 3, cap_c, hi_c, r=2)
        if hid == "hut_shaman":
            _draw_tiny_glow_shroom(spr, cx_s - sh_side * 24, eaves_base_y - 5, (92, 248, 236), (210, 255, 252), r=3)
            _draw_tiny_glow_shroom(spr, cx_s - sh_side * 18, eaves_base_y - 2, (152, 255, 118), (224, 255, 188), r=2)
        _draw_smoke_vent_hood(spr, ox + bw - cut - 12, y_ridge - 1, style)

    elif style == "chieftain":
        for rx_ra in range(ox + 12, ox + bw - 10, 20):
            dx_r = (rx_ra - cx_s) / 60.0
            _draw_curved_rib(spr, rx_ra, y_ridge + 1, rx_ra + int(dx_r * 4), eaves_base_y - 2, dx_r * 3.0, BARK, thick=3, lash_step=8, lash_col=(224, 178, 72))
        def _draw_chief_ridge(ov):
            od = ImageDraw.Draw(ov, "RGBA")
            pts_r = [(rx0 - 6, y_ridge - 6), (cx_s - 28, y_ridge - 2), (cx_s, y_ridge - 1), (cx_s + 28, y_ridge - 2), (rx1 + 6, y_ridge - 6)]
            od.line(pts_r, fill=rgba(BONE["o"]), width=5)
            od.line(pts_r, fill=rgba(BONE["b"]), width=3)
            od.line([(p[0], p[1] - 1) for p in pts_r], fill=rgba(BONE["hl"]), width=1)
            for lx_r in range(rx0 + 4, rx1 - 2, 14):
                od.line([(lx_r, y_ridge - 3), (lx_r, y_ridge + 1)], fill=rgba(GOLD["hl"]), width=2)
            for gx_end, sgn in ((rx0 - 6, -1), (rx1 + 6, 1)):
                od.polygon([(gx_end, y_ridge - 4), (gx_end + sgn * 9, y_ridge - 13), (gx_end + sgn * 4, y_ridge - 2)],
                           fill=rgba(BONE["l"]), outline=rgba(BONE["o"]))
                od.line([(gx_end + sgn * 2, y_ridge - 6), (gx_end + sgn * 8, y_ridge - 12)], fill=rgba(BONE["hl"]))
        _stamp_with_shadow(spr, _draw_chief_ridge, dx=0, dy=2, shadow_alpha=135)
        for bx_b in range(ox + 8, ox + bw - 8, 11):
            if abs(bx_b - cx_s) < 20:
                continue
            bc = (232, 82, 58) if ((bx_b // 11) % 2 == 0) else (106, 236, 228)
            sd = ImageDraw.Draw(spr, "RGBA")
            sd.line([(bx_b, eaves_base_y - 1), (bx_b, eaves_base_y + 3)], fill=rgba(BONE["d"]), width=1)
            sd.ellipse([bx_b - 1, eaves_base_y + 2, bx_b + 1, eaves_base_y + 4], fill=rgba(bc))
        _draw_detailed_skull_gable(spr, cx_s, eaves_base_y - 7)
        _draw_round_shield(spr, cx_s - 34, eaves_base_y - 11, 5, (198, 72, 52), (242, 134, 96), (132, 42, 34))
        _draw_round_shield(spr, cx_s + 34, eaves_base_y - 11, 5, (52, 152, 156), (116, 212, 206), (32, 92, 102))
        _draw_smoke_vent_hood(spr, ox + 14, y_ridge - 1, style)
        _draw_smoke_vent_hood(spr, ox + bw - 22, y_ridge - 1, style)

    elif style == "deepfin":
        oc_y = y_top + 11
        for ang_dx, bow in ((-28, -6), (-14, -3), (14, 3), (28, 6)):
            _draw_curved_rib(spr, cx_s, oc_y + 1, cx_s + ang_dx, eaves_base_y - 2, bow, BONE, thick=3, lash_step=9, lash_col=(92, 198, 224))
        for dy in range(-10, 11):
            for dx in range(-14, 15):
                d2 = (dx / 14.0) ** 2 + (dy / 10.0) ** 2
                if d2 <= 1.0:
                    _blend_px(spr, cx_s + dx, oc_y + dy, (78, 238, 246, int(54 * (1.0 - d2))))
        def _draw_oculus(ov):
            od = ImageDraw.Draw(ov, "RGBA")
            od.ellipse([cx_s - 10, oc_y - 6, cx_s + 10, oc_y + 6], fill=rgba(CORAL_STONE["d"]), outline=rgba(CORAL_STONE["o"]))
            od.ellipse([cx_s - 8, oc_y - 4, cx_s + 8, oc_y + 4], fill=rgba(CORAL_STONE["hl"]))
            od.ellipse([cx_s - 6, oc_y - 3, cx_s + 6, oc_y + 3], fill=(28, 156, 192, 255))
            od.ellipse([cx_s - 4, oc_y - 2, cx_s + 4, oc_y + 2], fill=(116, 248, 246, 255))
            od.point((cx_s - 2, oc_y - 1), fill=(242, 255, 255, 255))
            od.point((cx_s - 1, oc_y - 1), fill=(242, 255, 255, 255))
            od.line([(cx_s, oc_y - 3), (cx_s, oc_y + 3)], fill=(38, 52, 78, 190), width=1)
        _stamp_with_shadow(spr, _draw_oculus, dx=0, dy=2, shadow_alpha=125)
        sd = ImageDraw.Draw(spr, "RGBA")
        sd.line([(cx_s - 14, eaves_base_y - 1), (cx_s - 14, eaves_base_y + 2)], fill=rgba(CORAL_STONE["o"]), width=1)
        sd.rectangle([cx_s - 16, eaves_base_y + 2, cx_s - 12, eaves_base_y + 6], fill=(48, 174, 198, 255), outline=(28, 34, 48, 255))
        sd.rectangle([cx_s - 15, eaves_base_y + 3, cx_s - 13, eaves_base_y + 5], fill=(164, 252, 250, 255))
        _draw_smoke_vent_hood(spr, ox + bw - cut - 12, y_ridge - 1, style)

    elif style == "tidefin":
        def _draw_scallop_crest(ov):
            od = ImageDraw.Draw(ov, "RGBA")
            od.ellipse([cx_s - 12, y_top + 1, cx_s + 12, y_top + 11], fill=(198, 98, 86, 255), outline=(86, 42, 38, 255))
            od.ellipse([cx_s - 10, y_top + 2, cx_s + 10, y_top + 9], fill=(232, 136, 120, 255))
            for ray_x in (-8, -5, -2, 1, 4, 7):
                od.line([(cx_s, y_top + 10), (cx_s + ray_x, y_top + 2)], fill=(252, 214, 194, 255), width=1)
                od.line([(cx_s + 1, y_top + 10), (cx_s + ray_x + 1, y_top + 3)], fill=(158, 72, 64, 185), width=1)
            od.ellipse([cx_s - 4, y_top + 8, cx_s + 4, y_top + 11], fill=(214, 178, 134, 255), outline=(86, 56, 38, 255))
        _stamp_with_shadow(spr, _draw_scallop_crest, dx=1, dy=2, shadow_alpha=125)
        _draw_tiny_starfish(spr, (cx_s + 22) if not flip_var else (cx_s - 22), y_ridge + 8, (238, 112, 82))
        _draw_smoke_vent_hood(spr, ox + bw - cut - 12 if not flip_var else ox + cut + 4, y_ridge - 1, style)

    else:
        def _draw_reef_ridge(ov):
            od = ImageDraw.Draw(ov, "RGBA")
            od.rounded_rectangle([rx0 - 2, y_ridge - 2, rx1 + 2, y_ridge + 1], radius=1, fill=rgba(DRIFT["b"]), outline=rgba(DRIFT["o"]))
            od.line([(rx0 - 1, y_ridge - 1), (rx1 + 1, y_ridge - 1)], fill=rgba(DRIFT["hl"]))
            for lx_r in range(rx0 + 6, rx1 - 4, 15):
                od.line([(lx_r, y_ridge - 2), (lx_r, y_ridge + 1)], fill=(186, 72, 54, 255), width=1)
        _stamp_with_shadow(spr, _draw_reef_ridge, dx=0, dy=2, shadow_alpha=125)
        sx_edge = (cx_s - 6) if not flip_var else (cx_s + 6)
        od = ImageDraw.Draw(spr, "RGBA")
        for sy_st in range(y_ridge + 3, eaves_base_y - 4, 4):
            sx_st = (sx_edge + (sy_st - y_ridge) // 3) if not flip_var else (sx_edge - (sy_st - y_ridge) // 3)
            od.point((sx_st, sy_st), fill=(218, 184, 128, 255))
            od.point((sx_st + 1, sy_st), fill=(102, 66, 38, 255))
        gx_top = (sx_edge + 1) if not flip_var else (sx_edge - 1)
        gx_bot = (sx_edge + (eaves_base_y - 4 - y_ridge) // 3) if not flip_var else (sx_edge - (eaves_base_y - 4 - y_ridge) // 3)
        for gpx, gpy in ((gx_top, y_ridge + 2), (gx_bot, eaves_base_y - 4)):
            od.rectangle([gpx - 1, gpy - 1, gpx + 1, gpy + 1], fill=(218, 178, 72, 255), outline=(86, 58, 24, 255))
        od.line([(gx_top, y_ridge + 1), (gx_top - (3 if not flip_var else -3), y_ridge - 1)], fill=(198, 162, 102, 255), width=1)
        def _draw_harpoons(ov):
            hd = ImageDraw.Draw(ov, "RGBA")
            gy = eaves_base_y - 5
            hd.line([(cx_s - 12, gy + 4), (cx_s + 12, gy - 5)], fill=rgba(DRIFT["o"]), width=3)
            hd.line([(cx_s - 12, gy + 4), (cx_s + 12, gy - 5)], fill=rgba(DRIFT["l"]), width=1)
            hd.line([(cx_s + 12, gy + 4), (cx_s - 12, gy - 5)], fill=rgba(DRIFT["o"]), width=3)
            hd.line([(cx_s + 12, gy + 4), (cx_s - 12, gy - 5)], fill=rgba(DRIFT["l"]), width=1)
            hd.polygon([(cx_s + 11, gy - 5), (cx_s + 15, gy - 7), (cx_s + 12, gy - 2)], fill=rgba(BONE["hl"]), outline=rgba(BONE["o"]))
            hd.polygon([(cx_s - 11, gy - 5), (cx_s - 15, gy - 7), (cx_s - 12, gy - 2)], fill=rgba(BONE["hl"]), outline=rgba(BONE["o"]))
            hd.rectangle([cx_s - 2, gy - 2, cx_s + 2, gy + 1], fill=(198, 74, 54, 255))
        _stamp_with_shadow(spr, _draw_harpoons, dx=1, dy=2, shadow_alpha=135)
        sh_x = (cx_s - 22) if not flip_var else (cx_s + 22)
        _draw_round_shield(spr, sh_x, y_ridge + 9, 5, (198, 72, 52), (242, 134, 96), (132, 42, 34))
        _draw_smoke_vent_hood(spr, ox + bw - cut - 12 if not flip_var else ox + cut + 4, y_ridge - 1, style)

    spr = ups.material_outline(spr, ups.OUT_WARM, 0.44)
    if style == "tidefin":
        net_ov = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        nd = ImageDraw.Draw(net_ov, "RGBA")
        nx0 = (ox + 10) if not flip_var else (cx_s + 6)
        nx1 = (cx_s - 4) if not flip_var else (ox + bw - 10)
        for gy_n in range(y_top + 11, eaves_base_y - 4, 6):
            for gx_n in range(nx0, nx1, 7):
                sag = int(round(math.sin((gx_n - nx0) / max(1.0, nx1 - nx0) * math.pi) * 2.0))
                nd.line([(gx_n, gy_n + sag), (gx_n + 5, gy_n + sag + 4)], fill=(26, 78, 86, 82), width=1)
                nd.line([(gx_n, gy_n + sag - 1), (gx_n + 5, gy_n + sag + 3)], fill=(48, 148, 152, 155), width=1)
                nd.line([(gx_n + 5, gy_n + sag - 1), (gx_n, gy_n + sag + 3)], fill=(102, 206, 200, 145), width=1)
                nd.point((gx_n, gy_n + sag - 1), fill=(186, 242, 238, 165))
        for fx_n in range(nx0 + 2, nx1, 9):
            nd.ellipse([fx_n - 1, eaves_base_y - 5, fx_n + 1, eaves_base_y - 3], fill=(228, 96, 70, 248))
            nd.point((fx_n - 1, eaves_base_y - 5), fill=(252, 178, 142, 248))
        spr.alpha_composite(net_ov)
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


def make_seastack_watchtower():
    """High-craft 3/4-perspective Offshore Sea-Stack Watchtower (92x96 px).
    - Stepped circular coral-stone ashlar plinth anchored into the sea-stack rock
    - Battered driftwood timber tower frame with diagonal X-bracing, coral rope lashings & shield crest
    - Side wooden climbing ladder, supply barrel/coil & spare harpoons at the base
    - Projecting timber crow's-nest lookout deck with fascia, picket/rope parapet & brass lookout horn
    - Forged iron signal beacon brazier blazing cleanly beneath an open-air canopy
    - 3D Bayer-dithered palm-thatch + patched sailcloth roof, hanging shell-lantern, bone finial
      and fluttering coral-red swallowtail watch pennant!"""
    w, h = 92, 96
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    d = ImageDraw.Draw(im, "RGBA")
    cx = w // 2  # 46

    def _safe_px(x, y, col):
        if 1 <= x < w - 1 and 1 <= y < h - 1:
            px[int(x), int(y)] = col

    def _thick_beam(x0, y0, x1, y1, width, c_hi, c_mid, c_sh):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / float(steps)
            bx = int(round(x0 + (x1 - x0) * t))
            by = int(round(y0 + (y1 - y0) * t))
            for ox in range(width):
                col = c_hi if ox == 0 else (c_sh if ox == width - 1 else c_mid)
                _safe_px(bx + ox, by, col)

    def _rope_wrap(x0, y0, x1, y1, col_hi=(222, 186, 126, 255), col_mid=(176, 134, 78, 255), col_sh=(116, 82, 46, 255)):
        d.rectangle([x0, y0, x1, y1], fill=col_mid)
        d.line([(x0, y0), (x1, y0)], fill=col_hi)
        d.line([(x0, y1), (x1, y1)], fill=col_sh)

    # 1. Ground cast shadow falling SE on sea-stack slab
    ups.soft_ground_shadow(im, 14, 72, 82, 93, 120)

    # 2. Stepped circular Coral-Stone Ashlar Plinth (y: 70..91, clean rounded bottom ellipse)
    for tier_y, rx, ry, th in ((77, 29, 9, 7), (72, 24, 7, 5)):
        for yy in range(tier_y, tier_y + th + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                nx = (xx - cx) / float(rx)
                ell_bot = tier_y + int(round(ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
                if ell_bot <= yy <= ell_bot + th:
                    row_i = (yy - ell_bot) // 3
                    mortar = (yy == ell_bot + 3) or (yy == ell_bot + 6) or ((xx + row_i * 5) % 8 == 0)
                    if mortar:
                        c = CORAL_STONE["dd"]
                    else:
                        c = CORAL_STONE["l"] if nx < -0.32 else (CORAL_STONE["b"] if nx < 0.28 else CORAL_STONE["d"])
                    # Mossy sea-spray specks along lower stone edge
                    if yy >= ell_bot + th - 2 and ((xx * 13 + yy * 7) % 9 == 0):
                        c = MOSS["b"]
                    _safe_px(xx, yy, (*c, 255))
        d.ellipse([cx - rx, tier_y - ry, cx + rx, tier_y + ry],
                  fill=rgba(CORAL_STONE["b"]), outline=rgba(CORAL_STONE["o"]))
        d.ellipse([cx - rx + 2, tier_y - ry + 1, cx + rx - 2, tier_y + ry - 1],
                  fill=rgba(CORAL_STONE["l"]))
        # Stone top joint cracks
        for jx in (-12, -3, 8, 16):
            d.line([(cx + jx, tier_y - ry + 2), (cx + jx + 2, tier_y + ry - 2)], fill=rgba(CORAL_STONE["mortar"]))

    # Dark ambient shadow under the tower frame onto the plinth top
    d.ellipse([cx - 21, 70, cx + 21, 80], fill=(18, 22, 30, 105))

    # 3. Back structural tower legs (darker depth plane)
    _thick_beam(cx - 17, 74, cx - 13, 46, 4, ups.WOOD_DARK[2], ups.WOOD_DARK[1], ups.WOOD_DARK[0])
    _thick_beam(cx + 13, 74, cx + 10, 46, 4, ups.WOOD_DARK[2], ups.WOOD_DARK[1], ups.WOOD_DARK[0])
    # Horizontal mid tie-beam (back)
    ups.draw_wood_box(px, cx - 16, 61, cx + 16, 64, ups.WOOD_DARK, seed=201, horizontal=True)

    # 4. Rear diagonal X-bracing (darker oak behind front legs)
    _thick_beam(cx - 15, 73, cx + 13, 49, 2, ups.WOOD_DARK[2], ups.WOOD_DARK[1], ups.WOOD_DARK[0])
    _thick_beam(cx + 13, 73, cx - 15, 49, 2, ups.WOOD_DARK[2], ups.WOOD_DARK[1], ups.WOOD_DARK[0])

    # 5. Ground-level coastal clutter: supply barrel, coiled kelp rope & spare harpoons
    # Wooden barrel tucked inside back-right leg
    d.rectangle([cx + 4, 67, cx + 12, 77], fill=(118, 82, 48, 255))
    d.line([(cx + 5, 68), (cx + 5, 76)], fill=(156, 114, 70, 255))
    d.line([(cx + 11, 68), (cx + 11, 76)], fill=(76, 50, 30, 255))
    d.line([(cx + 4, 70), (cx + 12, 70)], fill=(66, 70, 78, 255))
    d.line([(cx + 4, 74), (cx + 12, 74)], fill=(66, 70, 78, 255))
    d.ellipse([cx + 4, 66, cx + 12, 69], fill=(144, 104, 62, 255), outline=(48, 34, 22, 255))
    # Coiled rope near center-left
    d.ellipse([cx - 10, 73, cx - 1, 79], fill=(156, 122, 74, 255), outline=(66, 48, 28, 255))
    d.ellipse([cx - 8, 74, cx - 3, 78], fill=(198, 162, 104, 255))
    d.point((cx - 6, 76), fill=(76, 56, 32, 255))
    # Leaning bone-tipped harpoon spears on right side
    for hx0, hy0, hx1, hy1 in ((cx + 22, 79, cx + 18, 56), (cx + 25, 81, cx + 22, 59)):
        d.line([(hx0, hy0), (hx1, hy1)], fill=(134, 96, 58, 255), width=1)
        d.line([(hx1, hy1), (hx1 - 1, hy1 - 3)], fill=rgba(BONE["hl"]), width=1)

    # 6. Front battered driftwood corner legs (foreground light & shadow)
    _thick_beam(cx - 21, 80, cx - 16, 47, 4, ups.WOOD_OAK[3], ups.WOOD_OAK[2], ups.WOOD_DARK[1])
    _thick_beam(cx + 17, 80, cx + 13, 47, 4, ups.WOOD_OAK[3], ups.WOOD_OAK[2], ups.WOOD_DARK[1])

    # Front horizontal sill & mid cross-beams
    ups.draw_wood_box(px, cx - 22, 76, cx + 21, 79, ups.WOOD_OAK, seed=202, horizontal=True)
    ups.draw_wood_box(px, cx - 19, 60, cx + 19, 63, ups.WOOD_OAK, seed=203, horizontal=True)

    # Front diagonal X-bracing beams
    _thick_beam(cx - 19, 75, cx + 15, 50, 2, ups.WOOD_OAK[3], ups.WOOD_OAK[2], ups.WOOD_DARK[1])
    _thick_beam(cx + 15, 75, cx - 19, 50, 2, ups.WOOD_OAK[3], ups.WOOD_OAK[2], ups.WOOD_DARK[1])

    # Coral-red & hemp rope lashings wrapping every major timber joint
    for rx, ry in ((cx - 21, 75), (cx + 16, 75), (cx - 19, 59), (cx + 14, 59), (cx - 17, 47), (cx + 12, 47)):
        _rope_wrap(rx, ry, rx + 5, ry + 3)
    # Coral cord accent wrapping the X-cross center
    d.rectangle([cx - 3, 60, cx + 2, 64], fill=(186, 72, 54, 255))
    d.line([(cx - 3, 60), (cx + 2, 60)], fill=(232, 128, 92, 255))
    # Small hanging carved bone/shell lookout shield crest on center beam
    d.ellipse([cx - 5, 58, cx + 5, 68], fill=(64, 152, 158, 255), outline=(44, 34, 28, 255))
    d.ellipse([cx - 3, 60, cx + 3, 66], fill=(116, 212, 206, 255))
    d.point((cx, 62), fill=(246, 238, 214, 255))
    d.point((cx - 1, 63), fill=(246, 238, 214, 255))
    d.point((cx + 1, 63), fill=(246, 238, 214, 255))

    # 7. Wooden climbing ladder leaning up the south-left face (y: 48..84)
    lx0, lx1 = cx - 12, cx - 5
    for ly_r in range(52, 83, 5):
        d.line([(lx0, ly_r), (lx1, ly_r)], fill=ups.WOOD_OAK[3], width=1)
        d.line([(lx0, ly_r + 1), (lx1, ly_r + 1)], fill=ups.WOOD_DARK[1], width=1)
    d.line([(lx0, 48), (lx0 - 1, 84)], fill=ups.WOOD_OAK[2], width=2)
    d.line([(lx1, 48), (lx1 - 1, 84)], fill=ups.WOOD_DARK[1], width=2)
    d.line([(lx0, 48), (lx0 - 1, 84)], fill=ups.WOOD_OAK[3], width=1)

    # 8. Tall Flagstaff rising behind the right deck corner (for fluttering watch pennant)
    d.rectangle([cx + 22, 2, cx + 24, 48], fill=(108, 80, 50, 255))
    d.line([(cx + 22, 2), (cx + 22, 48)], fill=(166, 130, 86, 255))
    # Bleached finial tip
    d.rectangle([cx + 22, 1, cx + 24, 3], fill=rgba(BONE["l"]))
    # Fluttering coral-red & cream swallowtail coastal pennant!
    flag_pts = [
        (cx + 24, 4), (cx + 39, 7), (cx + 34, 10), (cx + 40, 14), (cx + 24, 15)
    ]
    d.polygon(flag_pts, fill=(214, 72, 54, 255))
    d.line([(cx + 25, 5), (cx + 37, 8)], fill=(246, 132, 96, 255))
    d.line([(cx + 25, 9), (cx + 34, 10)], fill=(246, 232, 198, 255))
    d.line([(cx + 25, 10), (cx + 34, 11)], fill=(246, 232, 198, 255))
    d.line([(cx + 25, 14), (cx + 38, 14)], fill=(142, 42, 36, 255))

    # 9. Elevated Lookout Crow's-Nest Balcony Deck (x: 16..76, y: 40..51)
    # Notched floor joists projecting underneath deck
    for jx in range(18, 76, 8):
        d.rectangle([jx, 47, jx + 3, 52], fill=(82, 58, 38, 255))
        d.point((jx, 51), fill=(52, 36, 24, 255))
    # Deck plank floor top + 4px dark south fascia edge
    ups.draw_wood_box(px, 16, 39, 76, 46, ups.WOOD_OAK, seed=204, horizontal=True)
    ups.draw_wood_box(px, 16, 47, 76, 50, ups.WOOD_DARK, seed=205, horizontal=True)
    # Ambient shadow inside the lookout under canopy
    d.rectangle([19, 39, 73, 44], fill=(20, 22, 28, 82))

    # Side & back picket parapet railings + rope rail
    for rx_p in (18, 26, 34, 58, 66, 73):
        ups.draw_wood_box(px, rx_p, 33, rx_p + 2, 42, ups.WOOD_OAK, seed=210 + rx_p, horizontal=False)
    d.line([(18, 35), (36, 35)], fill=(214, 182, 126, 255), width=2)
    d.line([(18, 35), (36, 35)], fill=(138, 102, 60, 255), width=1)
    d.line([(56, 35), (75, 35)], fill=(214, 182, 126, 255), width=2)
    d.line([(56, 35), (75, 35)], fill=(138, 102, 60, 255), width=1)
    # Front rounded riveted wooden buckler shields guarding the parapet wings
    for sx_c, sc_b, sc_l, sc_d in (
        (25, (198, 72, 52), (242, 134, 96), (132, 42, 34)),
        (66, (52, 148, 152), (116, 212, 206), (32, 92, 102)),
    ):
        d.ellipse([sx_c - 5, 34, sx_c + 5, 44], fill=rgba(sc_d), outline=(42, 30, 24, 255))
        d.ellipse([sx_c - 4, 35, sx_c + 4, 43], fill=rgba(sc_b))
        d.arc([sx_c - 4, 35, sx_c + 4, 43], start=185, end=330, fill=rgba(sc_l), width=1)
        # Iron boss & rim rivets
        d.ellipse([sx_c - 1, 38, sx_c + 1, 40], fill=rgba(BONE["hl"]), outline=(76, 68, 58, 255))
        for rx_r, ry_r in ((sx_c, 36), (sx_c, 42), (sx_c - 3, 39), (sx_c + 3, 39)):
            d.point((rx_r, ry_r), fill=rgba(BONE["l"]))

    # Mounted brass/bone lookout spyglass resting on left rail!
    d.line([(29, 34), (24, 31)], fill=(208, 166, 68, 255), width=2)
    d.point((24, 31), fill=(248, 232, 158, 255))
    d.point((29, 34), fill=(138, 98, 34, 255))

    # 10. Forged Iron Signal Beacon Brazier & Blazing Fire on the Lookout Deck (center x=46, y=28..44)
    # Dark ambient depth behind flame under the canopy
    d.ellipse([cx - 12, 25, cx + 12, 40], fill=(22, 20, 26, 95))
    # Iron tripod legs sitting firmly on deck planks
    d.line([(cx - 6, 44), (cx - 3, 40)], fill=(66, 68, 78, 255), width=1)
    d.line([(cx + 6, 44), (cx + 3, 40)], fill=(42, 44, 52, 255), width=1)
    d.line([(cx, 45), (cx, 40)], fill=(78, 80, 92, 255), width=1)
    # Sculpted dark iron bowl with metallic rim highlight & shadow
    d.ellipse([cx - 8, 35, cx + 8, 42], fill=(42, 44, 52, 255), outline=(22, 22, 28, 255))
    d.ellipse([cx - 7, 36, cx + 7, 41], fill=(56, 58, 68, 255))
    d.arc([cx - 8, 35, cx + 8, 42], start=180, end=360, fill=(104, 108, 122, 255), width=1)
    # Warm ember glow peeking between forged iron cage bars
    d.ellipse([cx - 6, 33, cx + 6, 38], fill=(216, 72, 28, 255))
    for bx_bar in (cx - 5, cx - 2, cx + 2, cx + 5):
        d.line([(bx_bar, 34), (bx_bar, 40)], fill=(30, 30, 38, 255), width=1)
    # Curling layered flame tongues
    d.polygon([(cx - 5, 36), (cx - 2, 26), (cx + 1, 31), (cx + 3, 24), (cx + 6, 36)], fill=(238, 108, 34, 255))
    d.polygon([(cx - 3, 36), (cx - 1, 28), (cx + 2, 32), (cx + 3, 27), (cx + 4, 36)], fill=(252, 198, 62, 255))
    d.ellipse([cx - 2, 32, cx + 2, 36], fill=(255, 248, 188, 255))
    # Subtle ember sparks rising near canopy beam
    d.point((cx - 3, 25), fill=(255, 206, 92, 255))
    d.point((cx + 5, 27), fill=(246, 138, 56, 255))

    # 11. Four Canopy Corner Posts supporting the Lookout Roof (y: 20..44)
    for px_p, is_front in ((20, False), (69, False), (18, True), (71, True)):
        pal = ups.WOOD_OAK if is_front else ups.WOOD_DARK
        ups.draw_wood_box(px, px_p, 21, px_p + 2, 44 if is_front else 40, pal, seed=220 + px_p, horizontal=False)
        _rope_wrap(px_p, 22, px_p + 3, 24)

    # 12. 3D Sloped Layered Palm-Thatch + Patched Sailcloth Watch-Canopy Roof (y: 8..25)
    th_ramp = [(46, 72, 42), (70, 102, 54), (98, 134, 68), (132, 170, 84), (172, 206, 112)]
    sail_ramp = [(134, 118, 92), (164, 148, 116), (194, 178, 144), (222, 208, 174), (244, 232, 202)]
    for yy in range(8, 25):
        t = (yy - 8) / 16.0
        xl = int(round(36 - t * 26))
        xr = int(round(56 + t * 26))
        for xx in range(xl, xr + 1):
            # Uneven thatched eave fringe along bottom row
            if yy == 24 and ((xx * 5 + 3) % 3 == 0):
                continue
            if yy == 23 and ((xx * 7 + 1) % 6 == 0):
                continue
            # Salvaged caravel sailcloth patch draped diagonally across the right roof slope!
            in_sail = (xx >= cx + 4 + (12 - yy) // 3) and (yy >= 11) and (yy <= 21) and (xx <= xr - 3)
            course = ((yy - 8) % 4) / 4.0
            norm_x = (xx - xl) / max(1.0, float(xr - xl))
            val = max(0.0, min(0.999, 0.86 - t * 0.44 - norm_x * 0.24 + (0.08 if course < 0.35 else -0.06)))
            sc = val * 4.0
            ilo = int(sc)
            bt = (BAYER4[yy & 3][xx & 3] + 0.5) / 16.0
            ramp = sail_ramp if in_sail else th_ramp
            _safe_px(xx, yy, (*ramp[min(4, ilo + (1 if (sc - ilo) > bt else 0))], 255))
    # Rope stitch accents fastening the salvaged sail patch
    for sy_st in (13, 17, 20):
        sx_st = cx + 4 + (12 - sy_st) // 3
        _safe_px(sx_st, sy_st, (112, 74, 42, 255))
        _safe_px(sx_st + 1, sy_st, (214, 182, 126, 255))

    # Ridge beam & crossed bleached fishbone/whalebone gable finial with rope lashing!
    ups.draw_wood_box(px, 34, 7, 58, 9, ups.WOOD_OAK, seed=240, horizontal=True)
    d.line([(cx - 5, 3), (cx + 1, 8)], fill=rgba(BONE["hl"]), width=2)
    d.line([(cx + 5, 3), (cx - 1, 8)], fill=rgba(BONE["l"]), width=2)
    d.point((cx - 5, 3), fill=rgba(BONE["hl"]))
    d.point((cx + 5, 3), fill=rgba(BONE["hl"]))
    d.rectangle([cx - 1, 5, cx + 1, 7], fill=(186, 72, 54, 255))

    # 13. Hanging glowing cyan Pearl Shell-Lantern on the front-left eave
    d.line([(23, 24), (23, 26)], fill=(64, 52, 40, 255), width=1)
    d.rectangle([21, 26, 25, 30], fill=(42, 152, 168, 255), outline=(36, 30, 28, 255))
    d.rectangle([22, 27, 24, 29], fill=(138, 248, 244, 255))
    d.point((23, 27), fill=(236, 255, 254, 255))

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
