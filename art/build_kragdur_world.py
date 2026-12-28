"""Kragdûr (Kraghearth) - Flagship Hand-Textured All-Stone Dwarven Mining Village (1536x864).

Every non-asset element is hand-textured with multi-tone pixel-art shading, bevels,
grain, rivets, and proper Z-depth layering:
- Sculpted stepped 16-bit Beor granite mountain cliffs (chiseled angular rock pillars,
  lit bevels, shadowed crevices, moss-topped alpine ridges — ZERO wavy zebra camo!)
- Richly carved Northside Mine Portals:
  - NW Deep-Shaft Windlass Hoist (concentric stone-ring shaft, wood-grained X-braced
    A-frame crane, coiled rope drum, crank, ore bucket, runic stone coal-brazier)
  - West Twin Iron & Coal Adits (recessed rocky mouths, beveled 3D timber shoring with
    knee-braces & receding tunnel ribs, iron rails passing UNDER an elevated Y-sorted
    timber ore-loading gantry so the live minecart rolls cleanly UNDERNEATH the gantry!)
  - Center Grand Gold & Silver Vault-Gate (stepped keystone arch voussoirs, fluted guard
    pilasters, iron-banded paneled oak double doors with gold knockers)
  - Foaming Cliff Waterfall + Stone-and-Timber Waterwheel Stamp-Mill drawn ABOVE the
    water so the spoked wet wheel churns white spray cleanly over the plunge pool!
  - East Crystal & Gemstone Vein (jagged crystalline cavern arch, glowing multi-faceted
    cyan & amethyst spires, stocked gem-sorting benches)
- Perfectly centered 3/4-view arched stone bridges (`cx = creek_x(by)`)
- Smoothly flared river mouth into Widgetwick Lake (ZERO flat white half-circle blob!)
- Connected South Widgetwick Lake Ore-Shipping Pier: Harbor Master's Stone Depot sits cleanly
  on land beside a solid timber approach gangway linking the lakeside avenue directly onto
  the wide planked Ore-Shipping Quay with loading crane, crates, and water reflections.
- Logical road network with ZERO dead-end stubs, ZERO tree-blocked lanes, and Ore Trade
  Wagon parked cleanly off the road in the Foundry/Plaza pull-off!
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import pixel_style as ps
import prop_style as kps
import craftpix_assets as ca
from depth_layers import DepthBank, save_snow_trail_mask

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "app", "assets")
QML_OUT = os.path.join(ROOT, "desktop_widget")
W, H = 1536, 864
BACK, SIDE, FRONT = 20, 8, 10

KRAG_THEMES = {
    "glade": {
        "grass_ramp": np.array([
            [22, 44, 36], [32, 62, 42], [44, 80, 48],
            [60, 100, 54], [82, 122, 62], [108, 146, 72],
        ], dtype=np.uint8),
        "blade_dark": (26, 52, 38),
        "blade_mid": (52, 92, 50),
        "blade_hi": (98, 138, 66),
        "path": dict(rim=(42, 48, 58), d=(66, 74, 86), b=(92, 100, 112), l=(120, 128, 140), ll=(148, 156, 168)),
        "water": dict(
            abyss=(14, 38, 58), deep=(22, 58, 84), mid=(36, 88, 116),
            shallow=(54, 114, 120), shelf=(72, 122, 104),
            sky_lo=(72, 134, 160), sky_hi=(110, 174, 194), sky_peak=(152, 208, 222),
            foam=(210, 238, 244), bank_mud=(48, 42, 36), bank_wet=(32, 54, 42), back_refl=(12, 30, 44),
        ),
        "pine": [(12, 28, 32), (20, 46, 44), (34, 70, 54), (56, 98, 68), (86, 128, 84)],
        "spruce": [(14, 34, 30), (24, 56, 42), (40, 82, 56), (66, 112, 74), (102, 144, 92)],
        "stone": dict(o=(22, 24, 32), mortar=(44, 48, 58), dd=(52, 58, 70), d=(74, 82, 94), b=(102, 110, 124), l=(134, 142, 154), hl=(168, 176, 188)),
        "moss": [(38, 72, 44), (66, 108, 52), (104, 142, 64)],
        "forest_vignette": 0.30,
        "out_dark": (12, 22, 26),
        "out_lit": (28, 48, 38),
    },
    "sunlit": {
        "grass_ramp": np.array([
            [32, 70, 44], [46, 94, 50], [64, 118, 56],
            [86, 140, 66], [112, 164, 78], [142, 188, 92],
        ], dtype=np.uint8),
        "blade_dark": (36, 74, 46),
        "blade_mid": (70, 120, 58),
        "blade_hi": (122, 170, 80),
        "path": dict(rim=(56, 62, 72), d=(84, 92, 104), b=(114, 122, 134), l=(140, 148, 160), ll=(168, 176, 188)),
        "water": dict(
            abyss=(16, 50, 76), deep=(24, 74, 106), mid=(38, 106, 136),
            shallow=(58, 132, 136), shelf=(76, 138, 116),
            sky_lo=(76, 154, 182), sky_hi=(118, 192, 212), sky_peak=(162, 222, 234),
            foam=(220, 246, 250), bank_mud=(60, 50, 40), bank_wet=(40, 70, 48), back_refl=(16, 40, 60),
        ),
        "pine": [(14, 36, 36), (24, 60, 50), (40, 90, 62), (66, 120, 76), (102, 154, 96)],
        "spruce": [(16, 42, 36), (30, 70, 52), (48, 100, 68), (78, 132, 86), (116, 168, 108)],
        "stone": dict(o=(26, 28, 36), mortar=(54, 58, 70), dd=(62, 68, 80), d=(86, 94, 106), b=(114, 122, 134), l=(146, 154, 166), hl=(180, 186, 196)),
        "moss": [(46, 90, 48), (76, 128, 60), (118, 164, 78)],
        "forest_vignette": 0.20,
        "out_dark": (16, 30, 32),
        "out_lit": (36, 64, 46),
    },
}

STONE = dict(o=(24, 26, 34), mortar=(46, 50, 60), dd=(52, 58, 70), d=(76, 82, 94), b=(106, 112, 124), l=(138, 144, 154), hl=(174, 180, 188))
WOOD = dict(o=(36, 20, 20), dd=(64, 38, 28), d=(92, 54, 36), b=(128, 78, 50), l=(164, 108, 68), hl=(200, 142, 92))
LOG = dict(o=(34, 18, 22), d=(62, 34, 30), b=(90, 52, 40), l=(122, 74, 52), hl=(156, 102, 68))
END = dict(o=(58, 34, 26), d=(152, 104, 68), b=(196, 148, 100), l=(228, 188, 138))
EARTH = dict(rim=(48, 38, 30), d=(70, 54, 40), b=(92, 72, 54), l=(114, 90, 68))
FLOOR = [(146, 94, 60), (154, 100, 64), (138, 88, 56), (160, 108, 70)]
FLOOR_HL = (182, 128, 84)
FLOOR_SEAM = (90, 52, 34)
BRASS = dict(o=(64, 42, 18), d=(156, 110, 32), b=(214, 166, 54), l=(248, 214, 98))
ROOF_SLATE = [(38, 46, 62), (56, 66, 86), (78, 90, 114), (112, 126, 150)]
TRUNK = [(44, 26, 24), (74, 44, 34), (104, 66, 48)]
OUTL = (26, 18, 24)


def rgba(c, a=255):
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def value_noise(w, h, cell, seed):
    r = np.random.default_rng(seed)
    gw, gh = w // cell + 3, h // cell + 3
    g = (r.random((gh, gw)) * 255).astype(np.uint8)
    im = Image.fromarray(g).resize((gw * cell, gh * cell), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32)[:h, :w] / 255.0


BAYER4 = np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5],
], dtype=np.float32) / 16.0


def erode(mask_img, n=1):
    for _ in range(n):
        mask_img = mask_img.filter(ImageFilter.MinFilter(3))
    return mask_img


def spr(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def add_outline(img, color=OUTL, alpha_thresh=10):
    a = img.split()[3].point(lambda v: 255 if v > alpha_thresh else 0)
    ring = a.filter(ImageFilter.MaxFilter(3))
    ring_np = (np.asarray(ring) > 0) & (np.asarray(a) == 0)
    arr = np.asarray(img).copy()
    arr[ring_np] = rgba(color)
    return Image.fromarray(arr)


def paste_with_shadow(base, sprite, x, y, off=(2, 2), strength=0.64):
    x, y = int(x), int(y)
    a = np.asarray(sprite.split()[3]) > 20
    barr = np.asarray(base).copy()
    sh, sw = a.shape
    sx, sy = x + off[0], y + off[1]
    ty0, ty1 = max(0, sy), min(barr.shape[0], sy + sh)
    tx0, tx1 = max(0, sx), min(barr.shape[1], sx + sw)
    if ty1 > ty0 and tx1 > tx0:
        sub_a = a[ty0 - sy:ty1 - sy, tx0 - sx:tx1 - sx]
        sub_b = barr[ty0:ty1, tx0:tx1]
        mask = sub_a & (sub_b[:, :, 3] > 0)
        sub_b[mask, :3] = (sub_b[mask, :3].astype(np.float32) * strength).astype(np.uint8)
        barr[ty0:ty1, tx0:tx1] = sub_b
    out = Image.fromarray(barr)
    out.alpha_composite(sprite, (x, y))
    return out


def place(base, sprite, x, y, shadow=True):
    if shadow:
        return paste_with_shadow(base, sprite, x, y, (1, 2), 0.70)
    base.alpha_composite(sprite, (int(x), int(y)))
    return base


def _composite_clipped(dst, src, x, y):
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    cw = min(src.width - sx0, dst.width - dx0)
    ch = min(src.height - sy0, dst.height - dy0)
    if cw > 0 and ch > 0:
        dst.alpha_composite(src, (dx0, dy0), (sx0, sy0, sx0 + cw, sy0 + ch))


def oga_prop(name):
    if not hasattr(oga_prop, "_sheet"):
        p = os.path.join(ROOT, "app", "addons", "OGA_Baseline_Indoor", "tilesetformattedupdate1.png")
        im = Image.open(p).convert("RGBA")
        arr = np.asarray(im).copy()
        mag = (arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255)
        arr[mag, 3] = 0
        oga_prop._sheet = Image.fromarray(arr)
    boxes = {
        "rug_emerald":    (0, 3, 48, 31),
        "rug_crimson":    (48, 1, 96, 33),
        "chair_up":       (3, 48, 14, 65),
        "chair_down":     (18, 43, 29, 65),
        "chair_left":     (35, 43, 46, 65),
        "chair_right":    (50, 43, 61, 65),
        "round_table":    (71, 44, 90, 65),
        "armor_stand":    (48, 76, 64, 97),
        "red_bed":        (64, 69, 80, 97),
        "bookshelf":      (54, 100, 74, 127),
        "wall_axe":       (1, 117, 15, 127),
        "wall_sword":     (16, 118, 34, 125),
        "knotwork_table": (81, 123, 111, 144),
        "torch_wall":     (102, 85, 106, 95),
    }
    return oga_prop._sheet.crop(boxes[name])


def creek_x(y):
    """Smooth, gently meandering mountain creek centerline so bridges sit 100% dead-center!"""
    if y < 306:
        t = max(0.0, (y - 232.0) / 74.0)
        return 842.0 * (1.0 - t) + 768.0 * t
    t = (y - 306.0) / 398.0
    return 766.0 + 10.0 * math.sin(t * math.pi * 2.0)


# --------------------------------------------------------------------------
# 1. Stepped Bayer-Dithered Turf & Organic Earth Patches
# --------------------------------------------------------------------------
def build_ground(th):
    n1 = value_noise(W, H, 64, 17)
    n2 = value_noise(W, H, 22, 31)
    n3 = value_noise(W, H, 8, 53)
    n = 0.56 * n1 + 0.30 * n2 + 0.14 * n3
    yy_g, xx_g = np.mgrid[0:H, 0:W]
    edge_l = np.clip((xx_g - 24) / 84.0, 0.0, 1.0)
    edge_r = np.clip((W - 24 - xx_g) / 84.0, 0.0, 1.0)
    edge_b = np.where((xx_g < 450) | (xx_g > 1030), np.clip((H - 24 - yy_g) / 78.0, 0.0, 1.0), 1.0)
    edge_t = np.clip((yy_g - 130) / 80.0, 0.0, 1.0)
    forest_light = np.minimum(np.minimum(edge_l, edge_r), np.minimum(edge_t, edge_b))
    tuft_noise = value_noise(W, H, 3, 77)
    rng = np.random.default_rng(19)
    fcols = [(228, 206, 132), (168, 222, 238), (218, 176, 228), (236, 232, 204)]
    g, _idx = ps.build_stepped_turf(
        W, H, n, forest_light, th["grass_ramp"], tuft_noise, th["forest_vignette"],
        th["blade_dark"], th["blade_mid"], th["blade_hi"], fcols, rng,
        clump_count=1040, flower_count=150, flower_y_min=158,
    )
    return Image.fromarray(g).convert("RGBA")


def paint_organic_earth_patch(ground, rect, seed=55):
    x0, y0, x1, y1 = rect
    pm = Image.new("L", (W, H), 0)
    pd = ImageDraw.Draw(pm)
    pd.rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=12, fill=255)
    pmb = np.asarray(pm.filter(ImageFilter.GaussianBlur(3.2)), np.float32) / 255.0
    en = value_noise(W, H, 7, seed)
    mask = (pmb + (en - 0.5) * 0.38) > 0.5
    m_img = Image.fromarray((mask * 255).astype(np.uint8))
    inner = np.asarray(erode(m_img)) > 0
    rim = mask & ~inner
    arr = np.asarray(ground).copy()
    pn = value_noise(W, H, 10, seed + 13)
    arr[mask] = rgba(EARTH["b"])
    arr[mask & (pn > 0.65)] = rgba(EARTH["l"])
    arr[mask & (pn < 0.30)] = rgba(EARTH["d"])
    arr[rim] = rgba(EARTH["rim"])
    return Image.fromarray(arr)


# --------------------------------------------------------------------------
# 2. All-Stone Ashlar Building Shell & Hand-Textured Props
# --------------------------------------------------------------------------
def ashlar_rows(d, x0, y0, x1, y1, row_h=5, block_w=12, seed=7, st=STONE):
    rnd = random.Random(seed)
    tones = (st["d"], st["b"], st["b"], st["l"])
    y = y0
    ri = 0
    while y < y1:
        hh = min(row_h, y1 - y)
        off = (ri % 2) * (block_w // 2)
        x = x0 - off
        while x < x1:
            bx0, bx1 = max(x0, x), min(x1, x + block_w - 1)
            if bx1 >= bx0:
                c = tones[rnd.randint(0, len(tones) - 1)]
                d.rectangle([bx0, y, bx1, y + hh - 1], fill=rgba(c))
                if hh >= 3:
                    d.line([(bx0, y), (bx1, y)], fill=rgba(st["hl"] if c == st["l"] else st["l"]))
                d.line([(bx0, y + hh - 1), (bx1, y + hh - 1)], fill=rgba(st["mortar"]))
                if bx1 < x1:
                    d.line([(bx1, y), (bx1, y + hh - 1)], fill=rgba(st["mortar"]))
            x += block_w
        y += row_h
        ri += 1


def draw_staggered_plank_floor(d, x0, y0, x1, y1, seed=11):
    rnd = random.Random(seed)
    fy = y0
    row = 0
    while fy < y1:
        rh = min(6, y1 - fy)
        seam_off = (row * 11) % 24
        x = x0 - seam_off
        while x < x1:
            pw = rnd.choice((20, 24, 28))
            c = rnd.choice(FLOOR)
            rx0, rx1 = max(x0, x), min(x1 - 1, x + pw - 1)
            if rx1 >= rx0:
                d.rectangle([rx0, fy, rx1, fy + rh - 1], fill=rgba(c))
                d.line([(rx0, fy), (rx1, fy)], fill=rgba(FLOOR_HL))
                if x + pw < x1:
                    d.line([(x + pw - 1, fy), (x + pw - 1, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
                if rx0 + 2 <= rx1 and fy + 3 < y1:
                    d.point((rx0 + 2, fy + 3), fill=rgba(FLOOR_SEAM))
            x += pw
        d.line([(x0, fy + rh - 1), (x1 - 1, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
        fy += rh
        row += 1


def build_stone_hall(w, h, door_x=None, door_w=24, stone_floor=False, seed=1, brass_rivets=True):
    if door_x is None:
        door_x = w // 2 - door_w // 2
    im, d = spr(w, h)
    if stone_floor:
        rnd = random.Random(seed * 17 + w)
        d.rectangle([SIDE, BACK, w - SIDE - 1, h - FRONT - 1], fill=rgba(STONE["d"]))
        tones = ((78, 84, 96), (88, 94, 106), (72, 78, 90), (96, 102, 114))
        for fy in range(BACK, h - FRONT, 9):
            off = 6 if ((fy // 9) % 2) else 0
            for fx in range(SIDE - off, w - SIDE, 13):
                rx0, rx1 = max(SIDE, fx), min(w - SIDE - 1, fx + 12)
                ry1 = min(h - FRONT - 1, fy + 8)
                if rx1 > rx0:
                    t = rnd.choice(tones)
                    d.rectangle([rx0, fy, rx1, ry1], fill=rgba(t), outline=rgba(STONE["mortar"]))
                    d.line([(rx0 + 1, fy + 1), (rx1 - 1, fy + 1)], fill=rgba(shade(t, 1.14)))
    else:
        draw_staggered_plank_floor(d, SIDE, BACK, w - SIDE, h - FRONT, seed=seed * 31 + w * 7 + h)

    arr = np.asarray(im).copy()
    arr[BACK:min(h - FRONT, BACK + 4), SIDE:w - SIDE, :3] = (
        arr[BACK:min(h - FRONT, BACK + 4), SIDE:w - SIDE, :3] * 0.72
    ).astype(np.uint8)
    arr[BACK:h - FRONT, SIDE:min(w - SIDE, SIDE + 3), :3] = (
        arr[BACK:h - FRONT, SIDE:min(w - SIDE, SIDE + 3), :3] * 0.80
    ).astype(np.uint8)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)

    d.rectangle([0, 0, w - 1, 3], fill=rgba(STONE["hl"]), outline=rgba(STONE["o"]))
    ashlar_rows(d, 0, 4, w - 1, BACK, row_h=5, block_w=12, seed=seed)
    d.line([(0, BACK - 1), (w - 1, BACK - 1)], fill=rgba(STONE["o"]))
    for x0 in (0, w - SIDE):
        ashlar_rows(d, x0, 0, x0 + SIDE - 1, h - 1, row_h=7, block_w=SIDE, seed=seed + x0)
        d.line([(x0, 0), (x0, h - 1)], fill=rgba(STONE["o"]))
        d.line([(x0 + SIDE - 1, 0), (x0 + SIDE - 1, h - 1)], fill=rgba(STONE["o"]))
        d.line([(x0 + 1, 0), (x0 + 1, h - 1)], fill=rgba(STONE["hl"]))
    for fx0, fx1 in [(0, door_x - 1), (door_x + door_w, w - 1)]:
        if fx1 > fx0:
            d.rectangle([fx0, h - FRONT, fx1, h - FRONT + 2], fill=rgba(STONE["hl"]), outline=rgba(STONE["o"]))
            ashlar_rows(d, fx0, h - FRONT + 3, fx1, h - 1, row_h=4, block_w=10, seed=seed + fx0)
            d.line([(fx0, h - 1), (fx1, h - 1)], fill=rgba(STONE["o"]))
    d.rectangle([door_x, h - FRONT, door_x + door_w - 1, h - 1], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.line([(door_x + 1, h - FRONT + 1), (door_x + door_w - 2, h - FRONT + 1)], fill=rgba(WOOD["hl"]))
    d.rectangle([door_x - 2, h - FRONT - 1, door_x, h - 1], fill=rgba(STONE["dd"]), outline=rgba(OUTL))
    d.rectangle([door_x + door_w - 1, h - FRONT - 1, door_x + door_w + 1, h - 1], fill=rgba(STONE["dd"]), outline=rgba(OUTL))

    for cx, cy in [(3, 3), (w - 4, 3), (3, h - 5), (w - 4, h - 5)]:
        d.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], fill=rgba(STONE["b"]), outline=rgba(STONE["o"]))
        d.rectangle([cx - 2, cy - 2, cx + 1, cy + 1], fill=rgba(STONE["hl"]))
        if brass_rivets:
            d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=rgba(BRASS["b"]))
            d.point((cx - 1, cy - 1), fill=rgba(BRASS["l"]))
    return im


def build_goblin_shack(w=50, h=50, beds=3, seed=1):
    im, d = spr(w, h)
    draw_staggered_plank_floor(d, 5, 12, w - 5, h - 7, seed=seed * 23)
    ashlar_rows(d, 0, 0, w - 1, 12, row_h=4, block_w=8, seed=seed)
    d.rectangle([0, 0, w - 1, 2], fill=rgba(WOOD["l"]), outline=rgba(OUTL))
    for sx in (0, w - 5):
        d.rectangle([sx, 0, sx + 4, h - 1], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
        d.line([(sx + 1, 1), (sx + 1, h - 2)], fill=rgba(WOOD["hl"]))
    dw = 14
    dx = w // 2 - dw // 2
    for fx0, fx1 in [(0, dx - 1), (dx + dw, w - 1)]:
        d.rectangle([fx0, h - 7, fx1, h - 1], fill=rgba(STONE["b"]), outline=rgba(OUTL))
        d.line([(fx0 + 1, h - 6), (fx1 - 1, h - 6)], fill=rgba(STONE["hl"]))
    d.rectangle([dx, h - 7, dx + dw - 1, h - 1], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
    d.rectangle([w // 2 - 5, 4, w // 2 + 5, 13], fill=rgba(STONE["dd"]), outline=rgba(OUTL))
    d.rectangle([w // 2 - 3, 8, w // 2 + 3, 12], fill=rgba((246, 134, 42)))
    d.point((w // 2, 10), fill=rgba((255, 226, 112)))
    # Up to 3 cozy goblin cots per burrow (fitting 12 Goblin workers in the SW Goblin District!)
    if beds >= 1:
        im = place(im, spr_bed((84, 134, 72), 13, 16), 6, 14, shadow=False)
    if beds >= 2:
        im = place(im, spr_bed((158, 92, 54), 13, 16), w - 19, 14, shadow=False)
    if beds >= 3:
        im = place(im, spr_bed((112, 86, 152), 13, 13), 6, 30, shadow=False)
    d = ImageDraw.Draw(im)
    d.ellipse([w // 2 - 2, 31, w // 2 + 12, 40], fill=rgba((136, 78, 52)), outline=rgba(OUTL))
    d.ellipse([w // 2 + 1, 33, w // 2 + 9, 38], fill=rgba((188, 142, 68)))
    return im


def build_roof_for(w, h, tone_idx=0, door_x=None, is_goblin=False, is_meadhall=False, is_foundry=False, is_stables=False, seed=1):
    """Authentic 3/4-view RPG Pitched/Hip Roofs matching Duskhollow & Under-Canopy craft!
    - Correct 3/4 lighting: shaded receding North slope (~34%), bright sunlit South front slope (~66%)!
    - Visible 3/4-view dressed-stone front facade beneath overhanging eaves with eave drop-shadow,
      arched iron-banded oak door at exact door_x, and warm glowing mullioned windows!
    - Angled trapezoidal hip/gable roof slopes, staggered hand-shaded slate shingles, gilded brass
      ridge crest, and proud 3D stone chimneys rising above the ridge with cast shadows!
    - Cozy mossy-turf & rough-timber arched-door burrow roofs for the SW Goblin District!"""
    rnd = random.Random(seed * 37 + w * 13 + h * 7 + tone_idx)
    if door_x is None:
        door_x = w // 2

    if is_goblin:
        pad_x, pad_top, pad_bot = 6, 14, 2
        rw, rh = w + pad_x * 2, h + pad_top + pad_bot
        im, d = spr(rw, rh)
        bx0, bx1 = pad_x, pad_x + w - 1
        by_bot = pad_top + h - 1
        eave_y = by_bot - 16
        # 1. Lower 3/4-view rough-stone & timber Goblin Burrow facade (y = eave_y .. by_bot)
        d.rectangle([bx0, eave_y, bx1, by_bot], fill=rgba(STONE["b"]), outline=rgba(OUTL))
        ashlar_rows(d, bx0 + 1, eave_y + 1, bx1 - 1, by_bot - 1, row_h=4, block_w=8, seed=seed + 5)
        # Corner timber posts
        for px_g in (bx0, bx1 - 3):
            d.rectangle([px_g, eave_y, px_g + 3, by_bot], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
            d.line([(px_g + 1, eave_y + 1), (px_g + 1, by_bot - 1)], fill=rgba(WOOD["hl"]))
        # Eave shadow band on facade
        d.rectangle([bx0 + 1, eave_y, bx1 - 1, eave_y + 3], fill=rgba((14, 18, 22), 145))
        # Arched round wooden goblin door with iron strap hinge!
        dcx = pad_x + door_x
        d.rounded_rectangle([dcx - 7, by_bot - 12, dcx + 7, by_bot], radius=6, fill=rgba(WOOD["b"]), outline=rgba(OUTL))
        d.rounded_rectangle([dcx - 5, by_bot - 10, dcx + 5, by_bot - 1], radius=4, fill=rgba(WOOD["l"]))
        d.line([(dcx, by_bot - 10), (dcx, by_bot - 1)], fill=rgba(WOOD["d"]))
        d.line([(dcx - 5, by_bot - 6), (dcx + 1, by_bot - 6)], fill=rgba((58, 66, 78)), width=2)
        d.point((dcx + 3, by_bot - 5), fill=rgba(BRASS["l"]))
        # Glowing round porthole window beside door
        wx_p = bx0 + 6 if (dcx - bx0) > 16 else bx1 - 14
        d.ellipse([wx_p, by_bot - 11, wx_p + 7, by_bot - 4], fill=rgba((252, 208, 108)), outline=rgba(OUTL))
        d.line([(wx_p + 3, by_bot - 10), (wx_p + 3, by_bot - 5)], fill=rgba(WOOD["o"]))
        d.point((wx_p + 2, by_bot - 9), fill=rgba((255, 250, 222)))
        # 2. Angled 3/4-view Pitched Mossy-Timber & Turf Burrow Roof (receding dark top, sunlit mossy front!)
        top_y = pad_top - 4
        ridge_y = top_y + int((eave_y - top_y) * 0.36)
        inset = 8
        # North shaded slope (darker mossy-slate turf)
        d.polygon([(bx0 - 3 + inset, top_y), (bx1 + 3 - inset, top_y), (bx1 + 4, ridge_y), (bx0 - 4, ridge_y)],
                  fill=rgba((42, 68, 44)), outline=rgba(OUTL))
        # South sunlit pitched slope (lush mossy alpine turf + timber shingle patches!)
        d.polygon([(bx0 - 4, ridge_y), (bx1 + 4, ridge_y), (bx1 + 5, eave_y + 2), (bx0 - 5, eave_y + 2)],
                  fill=rgba((66, 106, 56)), outline=rgba(OUTL))
        # Layered organic mossy turf scallops & weathered wood-shake texture on sunlit south slope
        for sy in range(ridge_y + 3, eave_y + 1, 5):
            off = ((sy // 5) % 2) * 4
            for sx in range(bx0 - 2 + off, bx1 + 2, 8):
                mc = (84, 128, 64) if rnd.random() < 0.55 else ((60, 96, 52) if rnd.random() < 0.7 else (106, 82, 54))
                d.rounded_rectangle([sx, sy, min(bx1 + 3, sx + 7), min(eave_y + 1, sy + 4)], radius=2, fill=rgba(mc), outline=rgba((32, 48, 30)))
                d.point((sx + 2, sy + 1), fill=rgba((118, 162, 82)))
        # North slope darker turf stripes
        for sy in range(top_y + 2, ridge_y - 1, 4):
            d.line([(bx0 + inset - 2, sy), (bx1 - inset + 2, sy)], fill=rgba((30, 50, 34)))
        # Rough oak ridge log & sloping timber gable bargeboards
        d.line([(bx0 - 3 + inset, top_y), (bx0 - 5, eave_y + 2)], fill=rgba(WOOD["b"]), width=3)
        d.line([(bx1 + 3 - inset, top_y), (bx1 + 5, eave_y + 2)], fill=rgba(WOOD["b"]), width=3)
        d.rectangle([bx0 - 4, ridge_y - 2, bx1 + 4, ridge_y + 2], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
        d.line([(bx0 - 3, ridge_y - 1), (bx1 + 3, ridge_y - 1)], fill=rgba(WOOD["hl"]))
        # Hanging eave moss tufts & tiny glowing red/gold cave mushrooms!
        for mx_e in range(bx0 - 1, bx1, 11):
            d.ellipse([mx_e, eave_y, mx_e + 6, eave_y + 4], fill=rgba((78, 122, 58)), outline=rgba((28, 44, 26)))
        # Crooked stone/copper goblin chimney rising proudly above ridge!
        chx = bx1 - 14
        d.rectangle([chx + 2, top_y + 4, chx + 11, top_y + 10], fill=rgba((14, 18, 22), 115))
        d.rectangle([chx, top_y - 8, chx + 9, top_y + 6], fill=rgba(STONE["b"]), outline=rgba(OUTL))
        d.rectangle([chx + 1, top_y - 7, chx + 4, top_y + 5], fill=rgba(STONE["hl"]))
        d.rectangle([chx - 1, top_y - 9, chx + 10, top_y - 6], fill=rgba((158, 92, 52)), outline=rgba(OUTL))
        return im, -pad_x, -pad_top

    # ── DWARVEN ALL-STONE 3/4-VIEW HIP/GABLE SLATE ROOFS & STONE FACADES ──
    pad_x, pad_top, pad_bot = 7, 16, 2
    rw, rh = w + pad_x * 2, h + pad_top + pad_bot
    im, d = spr(rw, rh)
    bx0, bx1 = pad_x, pad_x + w - 1
    by_bot = pad_top + h - 1
    facade_h = 26 if is_meadhall else (18 if is_stables else 22)
    eave_y = by_bot - facade_h

    # Palette ramps: (north_deep, north_mid, south_mid, south_lit, south_hi)
    if tone_idx % 3 == 1:
        # Warm charcoal-plum dwarven slate (Mead Hall, Toolsmith, etc.)
        c_nd, c_nm, c_sm, c_sl, c_sh = (42, 38, 50), (58, 52, 68), (82, 74, 94), (104, 94, 116), (134, 122, 146)
    elif tone_idx % 3 == 2:
        # Alpine blue-teal verdigris slate (Bakery, Assay, Brewery, etc.)
        c_nd, c_nm, c_sm, c_sl, c_sh = (34, 48, 54), (48, 68, 74), (68, 94, 102), (88, 118, 124), (118, 148, 152)
    else:
        # Classic Kragdûr blue-steel granite slate
        c_nd, c_nm, c_sm, c_sl, c_sh = (42, 48, 60), (58, 66, 82), (80, 90, 108), (102, 114, 134), (132, 146, 166)

    # 1. Lower 3/4-View Dressed Ashlar Stone Front Facade (y = eave_y .. by_bot)
    d.rectangle([bx0, eave_y, bx1, by_bot], fill=rgba(STONE["b"]), outline=rgba(OUTL), width=1)
    ashlar_rows(d, bx0 + 1, eave_y + 1, bx1 - 1, by_bot - 1, row_h=5, block_w=11, seed=seed + w)
    # Carved granite base plinth & corner quoins
    d.rectangle([bx0, by_bot - 3, bx1, by_bot], fill=rgba(STONE["d"]), outline=rgba(OUTL))
    for qx in (bx0, bx1 - 5):
        for qy in range(eave_y + 2, by_bot - 4, 6):
            d.rectangle([qx, qy, qx + 5, min(by_bot - 3, qy + 4)], fill=rgba(STONE["l"]), outline=rgba(OUTL))
            d.line([(qx + 1, qy + 1), (qx + 4, qy + 1)], fill=rgba(STONE["hl"]))
    # Deep eave drop-shadow cast from overhanging slate roof onto front stone wall!
    d.rectangle([bx0 + 1, eave_y, bx1 - 1, eave_y + 5], fill=rgba((12, 16, 24), 145))

    # Recessed Arched Iron-Banded Dwarven Oak Front Doorway at EXACT door_x!
    dcx = pad_x + door_x
    dw_h = 13 if is_meadhall else (12 if is_stables else 9)
    dh_v = 19 if is_meadhall else (15 if is_stables else 16)
    # Stone voussoir arch surround
    d.rounded_rectangle([dcx - dw_h - 3, by_bot - dh_v - 3, dcx + dw_h + 3, by_bot], radius=dw_h, fill=rgba(STONE["l"]), outline=rgba(OUTL))
    d.rounded_rectangle([dcx - dw_h, by_bot - dh_v, dcx + dw_h, by_bot], radius=dw_h - 2, fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    for lx_p in range(dcx - dw_h + 3, dcx + dw_h - 1, 4):
        d.line([(lx_p, by_bot - dh_v + 2), (lx_p, by_bot - 1)], fill=rgba(WOOD["d"]))
    # Center seam + iron strap hinges + brass ring handle(s)
    d.line([(dcx, by_bot - dh_v + 1), (dcx, by_bot - 1)], fill=rgba(OUTL))
    for hy_p in (by_bot - dh_v + 7, by_bot - 5):
        d.line([(dcx - dw_h + 1, hy_p), (dcx - 1, hy_p)], fill=rgba((46, 52, 64)), width=2)
        d.line([(dcx + 1, hy_p), (dcx + dw_h - 1, hy_p)], fill=rgba((46, 52, 64)), width=2)
    d.point((dcx - 3, by_bot - 8), fill=rgba(BRASS["l"]))
    d.point((dcx + 3, by_bot - 8), fill=rgba(BRASS["l"]))

    # Warm Glowing Mullioned Windows flanking the doorway!
    def draw_window(wx_c, wy_c, ww=12, wh=10, forge=False):
        wx0, wy0 = wx_c - ww // 2, wy_c - wh // 2
        d.rectangle([wx0 - 1, wy0 - 1, wx0 + ww + 1, wy0 + wh + 2], fill=rgba(STONE["dd"]), outline=rgba(OUTL))
        glass_bg = (248, 126, 36) if forge else (248, 198, 78)
        glass_hi = (255, 214, 96) if forge else (255, 240, 152)
        d.rectangle([wx0, wy0, wx0 + ww, wy0 + wh], fill=rgba(glass_bg))
        d.rectangle([wx0 + 1, wy0 + 1, wx0 + ww - 2, wy0 + wh - 2], fill=rgba(glass_hi))
        d.line([(wx_c, wy0), (wx_c, wy0 + wh)], fill=rgba(STONE["o"]))
        d.line([(wx0, wy_c), (wx0 + ww, wy_c)], fill=rgba(STONE["o"]))
        # Carved projecting stone windowsill
        d.rectangle([wx0 - 2, wy0 + wh, wx0 + ww + 2, wy0 + wh + 2], fill=rgba(STONE["hl"]), outline=rgba(OUTL))

    wy_mid = eave_y + facade_h // 2 + 2
    if is_meadhall:
        # Grand row of 6 glowing tavern banquet windows across the 368px Mead Hall facade!
        for wx_m in (bx0 + 34, bx0 + 82, bx0 + 132, bx0 + 236, bx0 + 286, bx0 + 334):
            draw_window(wx_m, wy_mid, ww=16, wh=12, forge=False)
    elif is_foundry:
        for wx_f in (bx0 + 32, bx0 + 58, bx1 - 58, bx1 - 32):
            draw_window(wx_f, wy_mid, ww=14, wh=11, forge=True)
    elif not is_stables and w >= 88:
        # Symmetrical glowing windows left & right of doorway
        left_w = dcx - dw_h - 6 - (bx0 + 8)
        right_w = (bx1 - 8) - (dcx + dw_h + 6)
        if left_w >= 14:
            draw_window(bx0 + 8 + left_w // 2, wy_mid, ww=12, wh=10)
        if right_w >= 14:
            draw_window(dcx + dw_h + 6 + right_w // 2, wy_mid, ww=12, wh=10)
    elif is_stables:
        for wx_s in (bx0 + 26, bx1 - 26):
            draw_window(wx_s, wy_mid, ww=12, wh=9)

    # 2. Properly Angled 3/4-View Trapezoidal Hip-Roof (DARKER receding North slope + BRIGHT sunlit South slope!)
    roof_top = pad_top - 4
    roof_h = eave_y - roof_top + 2
    ridge_y = roof_top + max(10, int(roof_h * 0.34))
    hip_in = min(16, max(8, w // 9))
    ex0, ex1 = bx0 - 5, bx1 + 5
    rx0, rx1 = ex0 + hip_in, ex1 - hip_in

    # Base roof silhouette outline
    # North receding slope (top-back, shaded darker)
    north_poly = [(rx0, roof_top), (rx1, roof_top), (rx1, ridge_y), (rx0, ridge_y)]
    # South sunlit main slope (front-facing toward viewer — wider & brighter!)
    south_poly = [(rx0, ridge_y), (rx1, ridge_y), (ex1, eave_y + 2), (ex0, eave_y + 2)]
    # West & East angled triangular hip slopes (giving true 3D pitched roof angle!)
    west_hip = [(ex0, eave_y + 2), (rx0, ridge_y), (rx0, roof_top), (ex0 + 2, roof_top + 4)]
    east_hip = [(ex1, eave_y + 2), (rx1, ridge_y), (rx1, roof_top), (ex1 - 2, roof_top + 4)]

    # Draw shaded North back slope first
    d.polygon([(ex0 + 2, roof_top + 4), (rx0, roof_top), (rx1, roof_top), (ex1 - 2, roof_top + 4), (ex1, ridge_y), (ex0, ridge_y)],
              fill=rgba(c_nd), outline=rgba(OUTL))
    # Draw angled West & East hip flanks
    d.polygon(west_hip, fill=rgba(c_sl), outline=rgba(OUTL))
    d.polygon(east_hip, fill=rgba(c_nm), outline=rgba(OUTL))
    # Draw bright sunlit South front slope!
    d.polygon(south_poly, fill=rgba(c_sm), outline=rgba(OUTL))

    # Staggered hand-textured slate shingles across North (shaded) & South (sunlit) slopes!
    # North slope shingles (clipped inside trapezoid)
    for row_i, sy in enumerate(range(roof_top + 2, ridge_y - 1, 5)):
        t_n = (sy - roof_top) / max(1.0, float(ridge_y - roof_top))
        lx0 = int(rx0 - t_n * hip_in + 2)
        lx1 = int(rx1 + t_n * hip_in - 2)
        sh_h = min(5, ridge_y - sy - 1)
        if sh_h <= 0 or lx1 <= lx0:
            continue
        off = (row_i % 2) * 4
        for sx in range(lx0 - off, lx1, 8):
            bx_a, bx_b = max(lx0, sx), min(lx1, sx + 7)
            if bx_b > bx_a:
                col = c_nd if rnd.random() < 0.62 else c_nm
                d.rectangle([bx_a, sy, bx_b, sy + sh_h - 1], fill=rgba(col))
                d.line([(bx_a, sy + sh_h - 1), (bx_b, sy + sh_h - 1)], fill=rgba(OUTL))
                d.line([(bx_b, sy), (bx_b, sy + sh_h - 1)], fill=rgba(OUTL))

    # Sunlit South front slope shingles (rich individual slate tiles with sunlit top bevels & moss flecks!)
    for row_i, sy in enumerate(range(ridge_y + 2, eave_y + 1, 5)):
        t_s = (sy - ridge_y) / max(1.0, float(eave_y + 2 - ridge_y))
        lx0 = int(rx0 - t_s * hip_in + 2)
        lx1 = int(rx1 + t_s * hip_in - 2)
        sh_h = min(5, eave_y + 2 - sy)
        if sh_h <= 0 or lx1 <= lx0:
            continue
        off = (row_i % 2) * 4
        for sx in range(lx0 - off, lx1, 8):
            bx_a, bx_b = max(lx0, sx), min(lx1, sx + 7)
            if bx_b > bx_a:
                rv = rnd.random()
                col = c_sl if rv < 0.56 else (c_sm if rv < 0.88 else c_sh)
                d.rectangle([bx_a, sy, bx_b, sy + sh_h - 1], fill=rgba(col))
                d.line([(bx_a + 1, sy), (bx_b - 1, sy)], fill=rgba(c_sh))
                d.line([(bx_a, sy + sh_h - 1), (bx_b, sy + sh_h - 1)], fill=rgba(OUTL))
                d.line([(bx_b, sy), (bx_b, sy + sh_h - 1)], fill=rgba(OUTL))
                if rv > 0.92 and (bx_b - bx_a) >= 4:
                    d.point((bx_a + 2, sy + 1), fill=rgba((58, 96, 56)))

    # Angled diagonal hip-ridge timber & stone trim beams (crisp 3D pitched roof edges!)
    d.line([(rx0, ridge_y), (ex0, eave_y + 2)], fill=rgba(OUTL), width=4)
    d.line([(rx0, ridge_y), (ex0, eave_y + 2)], fill=rgba(STONE["l"]), width=2)
    d.line([(rx1, ridge_y), (ex1, eave_y + 2)], fill=rgba(OUTL), width=4)
    d.line([(rx1, ridge_y), (ex1, eave_y + 2)], fill=rgba(STONE["d"]), width=2)
    # Crisp sunlit timber & slate front eave fascia beam
    d.rectangle([ex0, eave_y, ex1, eave_y + 3], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.line([(ex0 + 1, eave_y + 1), (ex1 - 1, eave_y + 1)], fill=rgba(WOOD["hl"]))
    # Gilded Dwarven Brass & Carved-Stone Ridge Crest Beam!
    d.rectangle([rx0 - 1, ridge_y - 2, rx1 + 1, ridge_y + 2], fill=rgba(BRASS["d"]), outline=rgba(OUTL))
    d.line([(rx0, ridge_y - 1), (rx1, ridge_y - 1)], fill=rgba(BRASS["l"]))
    # Carved bronze ridge finials at left & right hip peaks!
    for fx_r in (rx0, rx1):
        d.rectangle([fx_r - 2, ridge_y - 4, fx_r + 2, ridge_y + 1], fill=rgba(BRASS["b"]), outline=rgba(OUTL))
        d.point((fx_r, ridge_y - 3), fill=rgba(BRASS["l"]))

    # 3. Proud 3D Stone Chimney(s) rising ABOVE the roofline with cast shadow & dark flue!
    chimneys = [rx0 + 46, rx1 - 56] if is_foundry else ([rx0 + 68, rx1 - 68] if is_meadhall else [rx1 - 18])
    for chx in chimneys:
        cw_c = 14 if is_foundry else 12
        ch_top = roof_top - (9 if is_foundry else 6)
        ch_bot = roof_top + 11
        # Cast shadow on roof slope
        d.rectangle([chx + 3, ch_bot - 3, chx + cw_c + 4, ch_bot + 2], fill=rgba((12, 16, 24), 125))
        d.rectangle([chx, ch_top, chx + cw_c, ch_bot], fill=rgba(STONE["b"]), outline=rgba(OUTL), width=1)
        d.rectangle([chx + 1, ch_top + 1, chx + 5, ch_bot - 1], fill=rgba(STONE["l"]))
        d.line([(chx + 1, ch_top + 5), (chx + cw_c - 1, ch_top + 5)], fill=rgba(STONE["mortar"]))
        d.line([(chx + 1, ch_top + 10), (chx + cw_c - 1, ch_top + 10)], fill=rgba(STONE["mortar"]))
        d.rectangle([chx - 1, ch_top - 2, chx + cw_c + 1, ch_top + 2], fill=rgba(STONE["hl"]), outline=rgba(OUTL))
        d.rectangle([chx + 2, ch_top - 1, chx + cw_c - 2, ch_top + 1], fill=rgba((24, 20, 24)))
    return im, -pad_x, -pad_top


# --------------------------------------------------------------------------
# 3. Hand-Textured Furniture & Industrial Props
# --------------------------------------------------------------------------
def spr_hearth(w=26, h=22, lit=True):
    """Weathered dwarven stone hearth with soot, charred logs & organic licking flames."""
    im, d = spr(w, h)
    ashlar_rows(d, 1, 1, w - 2, h - 2, row_h=5, block_w=8, seed=w * 3)
    px = im.load()
    rng = random.Random(w * 17 + h)
    for y in range(2, h - 2):
        for x in range(2, w - 2):
            r, g, b, a_ = px[x, y]
            if a_ and rng.random() < 0.14:
                px[x, y] = (max(20, r - 10), max(20, g - 10), max(22, b - 8), 255)
    # Stone mantel ledge
    for y in range(2, 6):
        for x in range(2, w - 2):
            px[x, y] = kps.STONE[3 if y == 2 else (2 if y < 5 else 1)]
    # Arched recessed firebox
    cx = w * 0.5
    rx = max(4.0, (w - 11) * 0.5)
    for y in range(8, h - 2):
        for x in range(5, w - 5):
            dx = (x - cx) / rx
            if y >= 12 or dx * dx + ((y - 12) / 4.2) ** 2 <= 1.0:
                px[x, y] = (32, 20, 22, 255) if y < h - 5 else (48, 28, 22, 255)
    if lit:
        # Charred logs & organic asymmetric licking flame tongues
        for x in range(7, w - 7):
            px[x, h - 4] = kps.WOOD_DARK[0] if (x % 3) else kps.WOOD_DARK[1]
        for tx, th_, tw in ((cx - 2.5, h - 14, 2.0), (cx, h - 12, 2.6), (cx + 2.5, h - 15, 1.8)):
            th_ = max(4, int(th_))
            for dy in range(th_):
                yy = h - 4 - dy
                frac = dy / float(th_)
                sway = math.sin(frac * 3.8 + tx) * 0.8
                hw = tw * (1.0 - frac * 0.85)
                for xx in range(int(tx + sway - hw), int(tx + sway + hw) + 1):
                    if 6 <= xx <= w - 7 and 9 <= yy <= h - 4:
                        px[xx, yy] = (252, 232, 152, 255) if frac < 0.35 else ((244, 162, 54, 255) if frac < 0.72 else (208, 76, 28, 255))
    return kps.material_outline(im, kps.OUT_COOL, 0.44)


def spr_bed(quilt=(136, 56, 62), bw=18, bh=25):
    """Woodgrained dwarven timber bed with folded pillow & stitched quilt texture."""
    im, d = spr(bw, bh)
    px = im.load()
    hb = 4 if bh < 18 else 5
    kps.draw_wood_box(px, 2, 2, bw - 3, bh - 3, kps.WOOD_DARK, seed=bw * 5 + bh, horizontal=True)
    for x in range(2, bw - 2):
        px[x, 2] = kps.WOOD_OAK[3 if x < bw - 5 else 2]
    p0 = hb + 1
    p1 = max(p0 + 1, min(11, bh - 7))
    # Shaded linen pillow
    for y in range(p0, p1 + 1):
        for x in range(3, bw - 3):
            if (x in (3, bw - 4) and y in (p0, p1)):
                continue
            px[x, y] = (238, 232, 218, 255) if y == p0 else ((218, 210, 194, 255) if y < p1 else (178, 168, 152, 255))
    q0 = max(p1 + 1, min(bh - 4, p1 + 2))
    for x in range(3, bw - 3):
        px[x, p1 + 1] = (212, 202, 184, 255)
    q_dd, q_d, q_m, q_l = kps.ramp4(kps.mute_rgb(quilt, 0.56, 0.78))
    for y in range(q0, bh - 3):
        for x in range(3, bw - 3):
            if y == q0:
                px[x, y] = q_l
            elif y == bh - 4:
                px[x, y] = q_dd
            elif (x + y) % 4 == 0:
                px[x, y] = q_d
            else:
                px[x, y] = q_m if x < bw - 6 else q_d
    return kps.material_outline(im, kps.OUT_WARM, 0.42)


def spr_rug(w, h, base_col, border_col, oval=False):
    """Woven dwarven tapestry rug with subtle fabric grain & fringe (no harsh black border)."""
    im, d = spr(w, h)
    px = im.load()
    b_dd, b_d, b_m, b_l = kps.ramp4(kps.mute_rgb(base_col, 0.55, 0.72))
    r_dd, r_d, r_m, r_l = kps.ramp4(kps.mute_rgb(border_col, 0.58, 0.80))
    cx, cy = (w - 1) * 0.5, (h - 1) * 0.5
    if oval:
        for y in range(h):
            for x in range(w):
                dist = math.hypot((x - cx) / max(1.0, w * 0.48), (y - cy) / max(1.0, h * 0.48))
                if dist <= 1.0:
                    if dist > 0.88:
                        px[x, y] = b_dd
                    elif dist > 0.74:
                        px[x, y] = r_m if (x + y) % 2 == 0 else r_d
                    elif dist < 0.42:
                        px[x, y] = b_l if (x + y) % 3 else b_m
                    else:
                        px[x, y] = b_m if (x + y) % 2 == 0 else b_d
    else:
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if x in (1, w - 2) or y in (1, h - 2):
                    px[x, y] = b_dd
                elif x in (2, w - 3) or y in (2, h - 3):
                    px[x, y] = r_m if (x + y) % 2 == 0 else r_d
                elif abs(x - cx) / 5.0 + abs(y - cy) / 3.5 <= 1.0:
                    px[x, y] = r_l if (x + y) % 2 == 0 else r_m
                else:
                    px[x, y] = b_m if (x + y) % 2 == 0 else b_d
        # Tassel fringe on left & right short ends
        for y in range(2, h - 2, 2):
            px[0, y] = r_d; px[w - 1, y] = r_d
    return im


def spr_chest(w=15, h=11):
    im, d = spr(w, h)
    d.rectangle([1, 2, w - 2, h - 2], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.rectangle([1, 1, w - 2, 4], fill=rgba(WOOD["l"]), outline=rgba(OUTL))
    d.line([(2, 5), (w - 3, 5)], fill=rgba(WOOD["o"]))
    d.rectangle([w // 2 - 1, 4, w // 2 + 1, 7], fill=rgba(BRASS["l"]), outline=rgba(OUTL))
    return kps.soften_black_outlines(im, kps.OUT_WARM, seed=11)


def spr_stool():
    im, d = spr(10, 10)
    d.line([(2, 5), (2, 8)], fill=rgba(WOOD["d"]), width=2)
    d.line([(7, 5), (7, 8)], fill=rgba(WOOD["d"]), width=2)
    d.ellipse([1, 1, 8, 6], fill=rgba(WOOD["l"]), outline=rgba(OUTL))
    d.line([(3, 2), (6, 2)], fill=rgba(WOOD["hl"]))
    return kps.soften_black_outlines(im, kps.OUT_WARM, seed=12)


def spr_wardrobe(w=20, h=22):
    im, d = spr(w, h)
    d.rectangle([1, 1, w - 2, h - 2], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.rectangle([2, 2, w - 3, 4], fill=rgba(WOOD["hl"]))
    d.line([(w // 2, 5), (w // 2, h - 3)], fill=rgba(WOOD["o"]))
    d.rectangle([3, 6, w // 2 - 2, h - 4], fill=rgba(WOOD["d"]), outline=rgba(WOOD["l"]))
    d.rectangle([w // 2 + 2, 6, w - 4, h - 4], fill=rgba(WOOD["d"]), outline=rgba(WOOD["l"]))
    d.point((w // 2 - 2, h // 2), fill=rgba(BRASS["l"]))
    d.point((w // 2 + 2, h // 2), fill=rgba(BRASS["l"]))
    return kps.soften_black_outlines(im, kps.OUT_WARM, seed=13)


def spr_table(w=42, h=12, items=()):
    """Weathered plank-grained oak trestle table with delicate, properly scaled pixel-art items."""
    im, d = spr(w, h + 4)
    px = im.load()
    # Trestle legs with shadow & horizontal stretcher bar
    for lx in (3, 4, w - 5, w - 4):
        for ly in range(h, h + 3):
            px[lx, ly] = kps.WOOD_DARK[1 if lx in (3, w - 5) else 0]
    for sx in range(5, w - 5):
        px[sx, h + 1] = kps.WOOD_DARK[0]
    # Plank-grained oak tabletop with beveled top highlight & shadowed front apron
    kps.draw_wood_box(px, 2, 2, w - 3, h - 1, kps.WOOD_OAK, seed=w * 11 + len(items) * 7, horizontal=True)
    for x in range(2, w - 2):
        px[x, 2] = kps.WOOD_OAK[3 if x < w - 6 else 2]
        px[x, h - 1] = kps.WOOD_DARK[1]
        px[x, h] = kps.WOOD_DARK[0]
    # Delicate, properly scaled tabletop items (no harsh black-outlined cartoon blobs!)
    for idx, (kind, ix, iy) in enumerate(items):
        ix = max(3, min(w - 9, ix))
        iy = max(2, min(h - 5, iy))
        if kind == "gem":
            # Clustered raw crystal specimen sprig (cyan or amethyst alternating)
            c_d, c_m, c_l = ((44, 134, 152, 255), (88, 198, 212, 255), (204, 244, 248, 255)) if idx % 2 == 0 else ((98, 56, 136, 255), (156, 102, 198, 255), (226, 196, 246, 255))
            # Tiny rock base + 3 angled crystal points
            px[ix + 1, iy + 3] = kps.STONE[1]; px[ix + 2, iy + 3] = kps.STONE[0]; px[ix + 3, iy + 3] = kps.STONE[1]
            px[ix + 2, iy] = c_l; px[ix + 2, iy + 1] = c_m; px[ix + 2, iy + 2] = c_d
            px[ix + 1, iy + 1] = c_l; px[ix + 1, iy + 2] = c_m
            px[ix + 3, iy + 1] = c_m; px[ix + 3, iy + 2] = c_d
            px[ix + 4, iy + 2] = c_d
        elif kind in ("gold", "iron", "copper"):
            ramp = kps.GOLD if kind == "gold" else (kps.IRON if kind == "iron" else kps.COPPER)
            # Two small beveled miniature ingots stacked slightly off-center
            for dx in range(5):
                px[ix + dx, iy + 3] = ramp[0]
                px[ix + dx, iy + 2] = ramp[2] if dx < 4 else ramp[1]
                if 1 <= dx <= 3:
                    px[ix + dx, iy + 1] = ramp[3] if dx < 3 else ramp[2]
            # Tiny second ingot behind/angled
            for dx in range(1, 5):
                px[ix + dx, iy] = ramp[3] if dx < 3 else ramp[2]
        elif kind == "mug":
            for dy in range(4):
                px[ix + 1, iy + dy] = kps.WOOD_OAK[2] if dy > 0 else (238, 232, 214, 255)
                px[ix + 2, iy + dy] = kps.WOOD_OAK[1] if dy > 0 else (218, 210, 192, 255)
                px[ix + 3, iy + dy] = kps.WOOD_DARK[0] if dy > 0 else (238, 232, 214, 255)
            px[ix + 4, iy + 1] = kps.WOOD_DARK[1]; px[ix + 4, iy + 2] = kps.WOOD_DARK[1]
        elif kind == "bread":
            for dx in range(6):
                px[ix + dx, iy + 2] = (182, 122, 56, 255)
                px[ix + dx, iy + 3] = (128, 78, 36, 255)
            for dx in range(1, 5):
                px[ix + dx, iy + 1] = (224, 174, 96, 255) if dx != 3 else (156, 98, 44, 255)
        elif kind == "lantern":
            px[ix + 1, iy] = kps.IRON[2]; px[ix + 2, iy] = kps.IRON[1]
            px[ix + 1, iy + 1] = (248, 224, 128, 255); px[ix + 2, iy + 1] = (232, 174, 64, 255)
            px[ix + 1, iy + 2] = (232, 174, 64, 255); px[ix + 2, iy + 2] = (186, 118, 42, 255)
            px[ix + 1, iy + 3] = kps.IRON[1]; px[ix + 2, iy + 3] = kps.IRON[0]
        elif kind == "candle":
            px[ix + 1, iy] = (250, 216, 108, 255)
            px[ix + 1, iy + 1] = (232, 224, 202, 255); px[ix + 1, iy + 2] = (206, 196, 174, 255)
            px[ix, iy + 3] = kps.GOLD[1]; px[ix + 1, iy + 3] = kps.GOLD[2]; px[ix + 2, iy + 3] = kps.GOLD[0]
    return kps.material_outline(im, kps.OUT_WARM, 0.42)


def spr_anvil(hot_billet=True):
    """22x18 forged-iron horn anvil on a grained oak stump with optional glowing billet."""
    im, d = spr(22, 18)
    px = im.load()
    # Weathered oak chopping block base
    for y in range(7, 16):
        for x in range(5, 17):
            if y == 15 and x in (5, 16):
                continue
            col = kps.WOOD_DARK[2 if x < 11 else 1]
            if x in (8, 12) and y > 8:
                col = kps.WOOD_DARK[0]
            px[x, y] = col
    for x in range(6, 16):
        px[x, 7] = kps.WOOD_OAK[3 if x < 12 else 2]
    # Iron waist & heavy stepped base
    for y in range(7, 11):
        for x in range(7, 15):
            px[x, y] = kps.IRON[1 if x < 12 else 0]
    # Anvil body + tapering horn (left) and heel (right)
    for x in range(2, 20):
        px[x, 5] = kps.IRON[3 if x < 15 else 2]
    for x in range(4, 19):
        px[x, 6] = kps.IRON[2 if x < 14 else 1]
    for x in range(6, 17):
        px[x, 7] = kps.IRON[1]
    px[2, 6] = kps.IRON[2]; px[3, 6] = kps.IRON[2]
    px[7, 5] = (158, 166, 182, 255); px[11, 5] = (158, 166, 182, 255)  # hammer sheen
    if hot_billet:
        for x in range(8, 14):
            px[x, 3] = (252, 212, 114, 255) if 9 <= x <= 12 else (228, 116, 42, 255)
            px[x, 4] = (232, 128, 44, 255) if x < 13 else (164, 58, 28, 255)
    return kps.material_outline(im, kps.OUT_COOL, 0.42)


def spr_blast_furnace():
    """52x38 weathered dwarven stone-and-iron blast furnace with organic licking flame & soot."""
    im, d = spr(52, 38)
    ashlar_rows(d, 4, 4, 47, 35, row_h=6, block_w=10, seed=42)
    px = im.load()
    rng = random.Random(420)
    # Darken stones around flue & hearth with realistic soot + warm bounce near arch
    for y in range(4, 36):
        for x in range(4, 48):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if y < 14:
                px[x, y] = (max(24, r - 18), max(24, g - 18), max(28, b - 14), 255)
            if rng.random() < 0.14:
                px[x, y] = (max(20, r - 10), max(20, g - 10), max(22, b - 8), 255)
    # Stepped iron-bound mantle & riveted chimney flue
    for y in range(2, 7):
        for x in range(3, 49):
            px[x, y] = kps.STONE[3 if y == 2 else (2 if y < 5 else 1)]
    for y in range(1, 10):
        for x in range(17, 35):
            px[x, y] = kps.IRON[2 if x < 24 else (1 if x < 32 else 0)]
    for rx in (19, 25, 31):
        px[rx, 3] = kps.IRON[3]; px[rx, 7] = kps.IRON[3]
    for y in range(2, 6):
        for x in range(20, 32):
            px[x, y] = (26, 24, 28, 255)
    # Recessed arched firebox with warm firelight glow on the stone voussoirs
    cx_f = 25.5
    for y in range(13, 35):
        for x in range(11, 41):
            dx = x - cx_f
            in_arch = (y >= 20 and abs(dx) <= 13) or (y < 20 and math.hypot(dx / 13.0, (y - 20) / 7.0) <= 1.0)
            on_rim = (not in_arch) and ((y >= 19 and abs(dx) <= 15) or (y < 20 and math.hypot(dx / 15.0, (y - 20) / 9.0) <= 1.0))
            if in_arch:
                px[x, y] = (34, 18, 20, 255)
            elif on_rim:
                px[x, y] = (86, 62, 54, 255) if y > 22 else (72, 58, 58, 255)
    # Glowing coal bed & organic asymmetric pixel-cluster flame (no geometric triangle!)
    for y in range(29, 34):
        for x in range(14, 38):
            dist = abs(x - cx_f) / 12.0
            if dist < 1.0:
                px[x, y] = (212, 74, 26, 255) if (x + y) % 3 else (128, 36, 20, 255)
                if dist < 0.55 and y >= 31:
                    px[x, y] = (248, 152, 42, 255)
    # 3 licking flame tongues
    for tx, th_, tw in ((21, 10, 3.2), (26, 14, 4.4), (31, 9, 3.0)):
        for dy in range(th_):
            yy = 32 - dy
            frac = dy / float(th_)
            sway = math.sin(frac * 4.2 + tx) * 1.3
            hw = tw * (1.0 - frac * 0.85)
            for xx in range(int(tx + sway - hw), int(tx + sway + hw) + 1):
                if 13 <= xx <= 38 and 15 <= yy <= 33:
                    if frac < 0.35 and abs(xx - (tx + sway)) < hw * 0.5:
                        px[xx, yy] = (252, 236, 168, 255)
                    elif frac < 0.68:
                        px[xx, yy] = (248, 174, 56, 255)
                    else:
                        px[xx, yy] = (224, 92, 32, 255)
    return kps.material_outline(im, kps.OUT_COOL, 0.44)


def spr_barrel(w=12, h=14):
    im, d = spr(w, h)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=3, fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.line([(2, 4), (w - 3, 4)], fill=rgba((62, 68, 78)))
    d.line([(2, h - 5), (w - 3, h - 5)], fill=rgba((62, 68, 78)))
    d.ellipse([2, 2, w - 3, 5], fill=rgba(WOOD["hl"]))
    return kps.soften_black_outlines(im, kps.OUT_WARM, seed=w * 7 + h)


def spr_ore_crate(ore_col=(168, 178, 194)):
    """16x16 plank-grained ore crate with iron corners and faceted ore chunks."""
    im, d = spr(16, 16)
    px = im.load()
    kps.draw_wood_box(px, 2, 6, 13, 14, kps.WOOD_OAK, seed=sum(ore_col), horizontal=True)
    # Iron corner straps
    for sx in (2, 13):
        for sy in (6, 7, 13, 14):
            px[sx, sy] = kps.IRON[1]
    # Irregular faceted ore chunks mounded at top
    o_dd, o_d, o_m, o_l = kps.ramp4(ore_col)
    for cx_o, cy_o in [(4, 4), (7, 3), (10, 4), (6, 5), (9, 5), (11, 5)]:
        px[cx_o, cy_o] = o_l; px[cx_o + 1, cy_o] = o_m
        px[cx_o, cy_o + 1] = o_m; px[cx_o + 1, cy_o + 1] = o_d
    return kps.material_outline(im, kps.OUT_WARM, 0.42)


def spr_log_stack(w=46, h=18):
    im, d = spr(w, h)
    for ly, inset in ((10, 0), (5, 5), (0, 10)):
        lx0, lx1 = inset, w - 1 - inset
        d.rectangle([lx0, ly, lx1 - 5, ly + 6], fill=rgba(LOG["b"]), outline=rgba(LOG["o"]))
        d.line([(lx0 + 1, ly + 1), (lx1 - 6, ly + 1)], fill=rgba(LOG["hl"]))
        d.line([(lx0 + 1, ly + 5), (lx1 - 6, ly + 5)], fill=rgba(LOG["d"]))
        d.ellipse([lx1 - 7, ly, lx1, ly + 6], fill=rgba(END["b"]), outline=rgba(END["o"]))
        d.point((lx1 - 4, ly + 3), fill=rgba(END["d"]))
    return add_outline(im)


def spr_sawhorse_beam():
    im, d = spr(48, 18)
    for sx in (8, 36):
        d.line([(sx, 6), (sx - 4, 16)], fill=rgba(WOOD["d"]), width=2)
        d.line([(sx + 2, 6), (sx + 6, 16)], fill=rgba(WOOD["b"]), width=2)
        d.rectangle([sx - 3, 5, sx + 5, 7], fill=rgba(WOOD["l"]))
    d.rectangle([2, 2, 45, 7], fill=rgba(WOOD["hl"]), outline=rgba(WOOD["o"]))
    d.line([(3, 3), (44, 3)], fill=rgba(END["l"]))
    d.line([(3, 6), (44, 6)], fill=rgba(WOOD["b"]))
    return add_outline(im)


def spr_chopping_stump():
    im, d = spr(18, 16)
    d.ellipse([2, 9, 15, 15], fill=rgba(LOG["d"]))
    d.rectangle([3, 5, 14, 12], fill=rgba(LOG["b"]))
    d.line([(4, 6), (4, 11)], fill=rgba(LOG["l"]))
    d.ellipse([2, 2, 15, 8], fill=rgba(END["b"]), outline=rgba(END["o"]))
    d.ellipse([5, 3, 12, 6], outline=rgba(END["d"]))
    d.polygon([(7, 0), (12, 1), (11, 5), (7, 4)], fill=rgba((204, 216, 230)), outline=rgba(STONE["o"]))
    d.line([(12, 2), (16, 6)], fill=rgba(WOOD["l"]), width=2)
    return add_outline(im)


def spr_crystal_cluster(col_m=(72, 212, 234), col_l=(186, 250, 255), big=True):
    """3D multi-faceted hexagonal crystal cluster rooted in a mossy basalt rock base."""
    w, h = (38, 38) if big else (26, 26)
    im, d = spr(w, h)
    col_d = shade(col_m, 0.50)
    col_dd = shade(col_m, 0.32)
    cx = w // 2
    # Natural mossy rock root tucked tightly at crystal base (no flat rectangular pedestal!)
    kps.soft_ground_shadow(im, 5, h - 7, w - 5, h - 2, 85)
    d.ellipse([7, h - 9, w - 7, h - 3], fill=rgba((52, 56, 64)))
    d.ellipse([9, h - 8, w - 9, h - 4], fill=rgba((68, 74, 82)))

    def _draw_prism(bx, by, tx, ty, hw):
        # 5-point hexagonal crystal prism (left shoulder -> tip -> right shoulder -> base)
        dx, dy = tx - bx, ty - by
        ln = max(1.0, math.hypot(dx, dy))
        px_n, py_n = -dy / ln, dx / ln
        sl = (int(bx + dx * 0.68 + px_n * hw), int(by + dy * 0.68 + py_n * hw))
        sr = (int(bx + dx * 0.68 - px_n * hw), int(by + dy * 0.68 - py_n * hw))
        bl = (int(bx + px_n * (hw * 0.85)), int(by + py_n * (hw * 0.85)))
        br = (int(bx - px_n * (hw * 0.85)), int(by - py_n * (hw * 0.85)))
        mid_b = (int(bx + dx * 0.08), int(by + dy * 0.08))
        mid_s = (int(bx + dx * 0.65), int(by + dy * 0.65))
        d.polygon([bl, sl, (tx, ty), sr, br], fill=rgba(col_m), outline=rgba(OUTL))
        # Sunlit left-front facet
        d.polygon([bl, sl, (tx, ty), mid_s, mid_b], fill=rgba(col_l))
        # Deep shadowed right-back facet
        d.polygon([mid_b, mid_s, (tx, ty), sr, br], fill=rgba(col_d))
        # Dark root occlusion
        d.line([bl, br], fill=rgba(col_dd), width=2)
        # Bright crystalline bevel ridge & specular tip glint
        d.line([sl, (tx, ty)], fill=rgba((246, 254, 255)))
        d.line([mid_s, (tx, ty)], fill=rgba((232, 250, 255)))
        d.point((tx, ty + 1), fill=rgba((255, 255, 255)))

    if big:
        _draw_prism(cx - 7, h - 7, cx - 15, h - 22, 3.6)
        _draw_prism(cx + 8, h - 7, cx + 15, h - 20, 3.4)
        _draw_prism(cx - 1, h - 6, cx - 3, 4, 4.8)
        _draw_prism(cx + 4, h - 6, cx + 9, 10, 3.8)
        _draw_prism(cx - 5, h - 5, cx - 9, 15, 2.8)
    else:
        _draw_prism(cx - 4, h - 5, cx - 9, h - 15, 2.8)
        _draw_prism(cx + 1, h - 5, cx + 2, 4, 3.6)
        _draw_prism(cx + 5, h - 5, cx + 9, 11, 2.4)
    # Moss tufts & tiny stone chips hugging crystal roots
    for mx_r in (cx - 8, cx + 1, cx + 7):
        if 4 < mx_r < w - 5:
            d.rectangle([mx_r, h - 6, mx_r + 2, h - 5], fill=rgba((64, 104, 54)))
    return kps.soften_black_outlines(im, kps.OUT_COOL, seed=w)


def spr_ore_wagon():
    """50x32 weathered timber ore wagon with spoked iron-rimmed wheels & shaded coal/ore heap."""
    im, d = spr(50, 32)
    px = im.load()
    rng = random.Random(5032)
    # Shaded coal & glinting ore mound heaped inside bed
    for y in range(2, 11):
        t = (y - 2) / 8.0
        hw = int(8 + t * 11)
        for x in range(23 - hw, 24 + hw):
            if 5 <= x <= 42:
                v = (x + y * 3) % 7
                c = kps.IRON[1] if v < 3 else (kps.IRON[0] if v < 5 else kps.IRON[2])
                if rng.random() < 0.08:
                    c = kps.GOLD[2] if (x % 2 == 0) else (104, 186, 198, 255)
                px[x, y] = c
    # Plank-grained oak wagon bed + iron straps
    kps.draw_wood_box(px, 5, 10, 42, 22, kps.WOOD_OAK, seed=50, horizontal=True)
    for ix in (10, 23, 37):
        for y in range(10, 23):
            px[ix, y] = kps.IRON[1]; px[ix + 1, y] = kps.IRON[0]
    # Hitch tongue on right
    for x in range(43, 49):
        px[x, 17] = kps.WOOD_OAK[2]; px[x, 18] = kps.WOOD_DARK[0]
    # Spoked iron-rimmed wooden wheels
    for wx in (12, 35):
        wy = 25
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                dist = math.hypot(dx, dy)
                if 4.0 <= dist <= 5.4:
                    px[wx + dx, wy + dy] = kps.IRON[2 if (-dx - dy) > 0 else 0]
                elif 2.0 <= dist < 4.0:
                    if abs(dx) <= 1 or abs(dy) <= 1:
                        px[wx + dx, wy + dy] = kps.WOOD_OAK[2 if (-dx - dy) > 0 else 1]
                elif dist < 2.0:
                    px[wx + dx, wy + dy] = kps.GOLD[2] if dist < 1.0 else kps.IRON[1]
    return kps.material_outline(im, kps.OUT_WARM, 0.42)


def spr_carved_stone_block(w=28, h=18, runic=False):
    """Hand-chiseled 3D granite block / carved runic tablet for SE Masonry Yard."""
    im, d = spr(w, h)
    # 3D top face (lit) + front face (mid/shaded)
    d.rectangle([1, 1, w - 2, 7], fill=rgba(STONE["hl"]), outline=rgba(OUTL))
    d.rectangle([1, 7, w - 2, h - 2], fill=rgba(STONE["b"]), outline=rgba(OUTL))
    d.rectangle([w - 7, 7, w - 2, h - 2], fill=rgba(STONE["d"]))
    d.line([(2, 2), (w - 3, 2)], fill=rgba((206, 212, 222)))
    d.line([(2, 8), (w - 3, 8)], fill=rgba(STONE["l"]))
    # Subtle chisel marks or glowing Dwarven rune
    if runic:
        cx = w // 2
        d.line([(cx - 4, 10), (cx, 15), (cx + 4, 10)], fill=rgba(STONE["o"]))
        d.line([(cx, 9), (cx, 15)], fill=rgba(BRASS["b"]))
        d.point((cx - 5, 12), fill=rgba(STONE["o"]))
        d.point((cx + 5, 12), fill=rgba(STONE["o"]))
    else:
        for sx in range(5, w - 5, 6):
            d.point((sx, 11), fill=rgba(STONE["mortar"]))
            d.point((sx + 2, 14), fill=rgba(STONE["l"]))
    return im


def spr_ore_mound(w=34, h=20, ore_cols=((166, 178, 196), (242, 198, 72), (118, 130, 148))):
    """Hand-crafted 16-bit pile of individually faceted rock, coal, iron & gold ore chunks
    (layered back-to-front with crisp top-left facets, dark crevices & mineral glints — ZERO black goo!)."""
    im, d = spr(w, h)
    cx, by = w // 2, h - 2
    rnd = random.Random(w * 37 + h * 13 + int(ore_cols[0][0]))

    # Subtle irregular gravel/dust contact shadow under the rock heap
    d.ellipse([2, by - 4, w - 3, by + 1], fill=rgba((22, 26, 32), 145))

    # Build 3 depth-sorted rows of individually faceted polygonal ore boulders (top/back -> mid -> front base)
    stone_tones = [
        ((54, 60, 72), (82, 90, 104), (116, 126, 140)),   # Dark ironstone / anthracite
        ((68, 74, 86), (102, 110, 124), (140, 148, 162)), # Cold Beor granite rubble
        ((46, 52, 62), (72, 78, 92), (104, 112, 126)),    # Coal-seam slate chunk
    ]
    rows = [
        # (y_center, count, x_inset, r_min, r_max)
        (by - 11, 3, 9, 3.2, 4.4),
        (by - 7,  5, 6, 3.4, 4.8),
        (by - 3,  6, 4, 3.6, 5.0),
    ]
    chunk_idx = 0
    for ry, cnt, inset, rmin, rmax in rows:
        span = max(4, (w - 2 * inset))
        for i in range(cnt):
            frac = (i + 0.5) / float(cnt)
            rx = int(inset + frac * span + rnd.uniform(-1.6, 1.6))
            cy = int(ry + rnd.uniform(-1.2, 1.2))
            rw = rnd.uniform(rmin, rmax)
            rh = rnd.uniform(rmin * 0.72, rmax * 0.82)
            # 6-point angular chiseled boulder polygon
            pts = [
                (int(rx - rw), int(cy + rh * 0.25)),
                (int(rx - rw * 0.65), int(cy - rh * 0.85)),
                (int(rx + rw * 0.15), int(cy - rh)),
                (int(rx + rw * 0.95), int(cy - rh * 0.35)),
                (int(rx + rw * 0.80), int(cy + rh * 0.75)),
                (int(rx - rw * 0.35), int(cy + rh * 0.85)),
            ]
            # Mix raw rocky chunks with metallic ore-vein boulders (~40% shimmering mineral chunks)
            is_ore = ((chunk_idx + i) % 3 == 1)
            if is_ore:
                oc = ore_cols[chunk_idx % len(ore_cols)]
                c_sh = shade(oc, 0.52)
                c_mid = oc
                c_hi = shade(oc, 1.26)
            else:
                c_sh, c_mid, c_hi = stone_tones[(chunk_idx + i) % len(stone_tones)]
            d.polygon(pts, fill=rgba(c_mid), outline=rgba(OUTL))
            # Top-left sunlit bevel facet
            d.polygon([pts[0], pts[1], pts[2], (rx, cy)], fill=rgba(c_hi))
            # Bottom-right shadowed facet
            d.polygon([(rx, cy), pts[3], pts[4], pts[5]], fill=rgba(c_sh))
            # Crisp 1px specular ridge highlight
            d.point((pts[1][0] + 1, pts[1][1] + 1), fill=rgba((246, 250, 255) if is_ore else c_hi))
            chunk_idx += 1

    # Loose pebble chips scattered right at the foot of the pile
    for px_c in (3, w - 5, cx - 7, cx + 6):
        d.rectangle([px_c, by - 1, px_c + 1, by], fill=rgba(STONE["b"]))
    return im


def draw_split_rail_fence(d, x0, y0, x1, y1, gate_gaps_bottom=(), depth=None):
    for ry, gaps in ((y0, ()), (y1, gate_gaps_bottom)):
        posts = list(range(x0, x1 + 1, 14))
        if (x1 - x0) % 14 != 0:
            posts.append(x1)
        for g0, g1 in gaps:
            posts.extend([g0, g1])
        def _draw_row(td, _ry=ry, _gaps=gaps, _posts=posts):
            for xx in range(x0, x1 + 1):
                if any(g0 <= xx <= g1 for g0, g1 in _gaps):
                    continue
                td.point((xx, _ry + 2), fill=rgba(WOOD["hl"]))
                td.point((xx, _ry + 3), fill=rgba(WOOD["l"]))
                td.point((xx, _ry + 4), fill=rgba(WOOD["d"]))
                td.point((xx, _ry + 7), fill=rgba(WOOD["l"]))
                td.point((xx, _ry + 8), fill=rgba(WOOD["b"]))
                td.point((xx, _ry + 9), fill=rgba(WOOD["o"]))
            for px_f in sorted(set(_posts)):
                if any(g0 < px_f < g1 for g0, g1 in _gaps):
                    continue
                td.rectangle([px_f, _ry - 1, px_f + 3, _ry + 10], fill=rgba(WOOD["b"]), outline=rgba(WOOD["o"]))
                td.rectangle([px_f + 1, _ry, px_f + 2, _ry + 1], fill=rgba(END["b"]))
        if depth is not None:
            with depth.capture_region(x0 - 2, ry - 3, x1 + 6, ry + 12, base_y=ry + 10, snow=False) as (_im, od):
                _draw_row(od)
        else:
            _draw_row(d)
    for vx in (x0, x1):
        def _draw_v(td, _vx=vx, sy0=y0, sy1=y1):
            for yy in range(sy0, sy1 + 1):
                td.point((_vx, yy), fill=rgba(WOOD["o"]))
                td.point((_vx + 1, yy), fill=rgba(WOOD["l"]))
                td.point((_vx + 2, yy), fill=rgba(WOOD["b"]))
                td.point((_vx + 3, yy), fill=rgba(WOOD["o"]))
            for py_f in range(y0, y1 + 1, 14):
                if sy0 <= py_f <= sy1:
                    td.rectangle([_vx, py_f - 1, _vx + 3, py_f + 6], fill=rgba(WOOD["b"]), outline=rgba(WOOD["o"]))
                    td.rectangle([_vx + 1, py_f, _vx + 2, py_f + 1], fill=rgba(END["b"]))
        if depth is not None:
            for sy0 in range(y0, y1 + 1, 16):
                sy1 = min(y1, sy0 + 15)
                with depth.capture_region(vx - 2, sy0 - 2, vx + 6, sy1 + 8, base_y=sy1 + 2, snow=False) as (_im, od):
                    _draw_v(od, vx, sy0, sy1)
        else:
            _draw_v(d, vx, y0, y1)


# --------------------------------------------------------------------------
# 4. Bespoke Stone Buildings (OGA-Rich & Hand-Detailed)
# --------------------------------------------------------------------------
def build_foundry():
    im = build_stone_hall(170, 106, door_x=73, door_w=24, stone_floor=True, seed=101)
    im = place(im, spr_blast_furnace(), 59, 8, shadow=False)
    im = place(im, oga_prop("armor_stand"), 16, 22)
    im = place(im, oga_prop("wall_axe"), 36, 6, shadow=False)
    im = place(im, oga_prop("wall_sword"), 118, 7, shadow=False)
    im = place(im, oga_prop("torch_wall"), 148, 6, shadow=False)
    im = place(im, spr_anvil(hot_billet=True), 22, 58)
    im = place(im, spr_anvil(hot_billet=False), 74, 62)
    im = place(im, spr_anvil(hot_billet=True), 124, 58)
    im = place(im, spr_ore_crate((242, 196, 68)), 138, 24)
    im = place(im, spr_barrel(), 140, 78)
    im = place(im, spr_chest(), 14, 80)
    return im


def build_toolshop():
    im = build_stone_hall(124, 94, door_x=50, door_w=24, stone_floor=True, seed=102)
    im = place(im, spr_rug(36, 18, (86, 98, 114), (168, 182, 198), oval=True), 44, 56, shadow=False)
    im = place(im, spr_wardrobe(20, 20), 52, 2)
    im = place(im, oga_prop("wall_axe"), 20, 6, shadow=False)
    im = place(im, oga_prop("wall_axe"), 88, 6, shadow=False)
    im = place(im, spr_table(38, 12, [("iron", 4, 2), ("copper", 16, 2), ("lantern", 30, 2)]), 14, 28)
    im = place(im, spr_table(38, 12, [("iron", 6, 2), ("gold", 22, 2)]), 72, 28)
    im = place(im, oga_prop("chair_up"), 26, 42)
    im = place(im, spr_ore_crate((168, 178, 194)), 14, 64)
    im = place(im, spr_chest(), 94, 66)
    return im


def build_bakery():
    im = build_stone_hall(102, 92, door_x=39, door_w=24, stone_floor=False, seed=103)
    im = place(im, oga_prop("rug_crimson"), 26, 48, shadow=False)
    im = place(im, spr_hearth(34, 24, lit=True), 34, 6, shadow=False)
    im = place(im, oga_prop("torch_wall"), 18, 6, shadow=False)
    im = place(im, spr_table(36, 12, [("bread", 4, 2), ("bread", 16, 2), ("mug", 28, 2)]), 14, 38)
    im = place(im, ps.load_oga_exp1_prop("plate_stack"), 64, 34, shadow=False)
    im = place(im, spr_barrel(), 76, 52)
    im = place(im, spr_ore_crate((224, 168, 86)), 74, 24)
    im = place(im, spr_stool(), 24, 56)
    return im


def build_council():
    im = build_stone_hall(150, 112, door_x=63, door_w=24, stone_floor=False, seed=104)
    im = place(im, oga_prop("rug_crimson"), 30, 44, shadow=False)
    im = place(im, oga_prop("rug_crimson"), 74, 44, shadow=False)
    im = place(im, spr_hearth(30, 22, lit=True), 60, 6, shadow=False)
    im = place(im, oga_prop("bookshelf"), 12, 1, shadow=False)
    im = place(im, oga_prop("bookshelf"), 118, 1, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("banner_red"), 40, 4, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("banner_red"), 98, 4, shadow=False)
    im = place(im, oga_prop("knotwork_table"), 45, 50)
    im = place(im, oga_prop("knotwork_table"), 75, 50)
    im = place(im, ps.load_oga_exp1_prop("book_open"), 68, 52, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("candlestick"), 50, 46, shadow=False)
    for cx in (50, 74, 92):
        im = place(im, oga_prop("chair_down"), cx, 32)
        im = place(im, oga_prop("chair_up"), cx, 72)
    im = place(im, ps.load_oga_exp1_prop("amphora"), 14, 62)
    im = place(im, ps.load_oga_exp1_prop("plant_fern"), 122, 62)
    im = place(im, spr_chest(), 14, 84)
    im = place(im, spr_chest(), 120, 84)
    d = ImageDraw.Draw(im)
    d.polygon([(58, 14), (75, 0), (92, 14)], fill=rgba(STONE["b"]), outline=rgba(OUTL))
    d.ellipse([70, 4, 80, 14], fill=rgba((238, 232, 214)), outline=rgba(OUTL))
    d.line([(75, 9), (75, 6)], fill=rgba(OUTL))
    d.line([(75, 9), (78, 9)], fill=rgba(OUTL))
    return im


def build_assay():
    im = build_stone_hall(144, 112, door_x=60, door_w=24, stone_floor=True, seed=105)
    im = place(im, oga_prop("rug_emerald"), 48, 52, shadow=False)
    im = place(im, spr_hearth(26, 20, lit=True), 59, 6, shadow=False)
    im = place(im, oga_prop("bookshelf"), 12, 1, shadow=False)
    im = place(im, oga_prop("bookshelf"), 112, 1, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("banner_green"), 42, 4, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("banner_green"), 92, 4, shadow=False)
    im = place(im, spr_table(42, 12, [("gem", 5, 2), ("gold", 18, 2), ("lantern", 32, 2)]), 18, 34)
    im = place(im, spr_table(42, 12, [("gem", 5, 2), ("iron", 18, 2), ("candle", 32, 1)]), 84, 34)
    im = place(im, oga_prop("chair_up"), 32, 48)
    im = place(im, oga_prop("chair_up"), 98, 48)
    im = place(im, spr_ore_crate((96, 224, 242)), 14, 74)
    im = place(im, spr_ore_crate((242, 196, 68)), 114, 74)
    im = place(im, spr_chest(), 114, 90)
    return im


def build_meadhall():
    """Grand 368x132 Dwarven Mead & Feasting Hall:
    - West Innkeeper Quarters (Thorv & Hvedra's beds)
    - Twin roaring stone hearths, wall battle-axes & golden clan banners
    - Long oak ale bar counter with stout kegs, mead barrels & bottles
    - Two grand long banqueting tables + two cozy round drinking tables + hearth skald stage!"""
    im = build_stone_hall(368, 132, door_x=184, door_w=30, stone_floor=False, seed=106)
    d = ImageDraw.Draw(im)
    # Carved stone partition wall separating West Innkeeper Quarters (x=0..74) from the Grand Hall
    d.rectangle([72, BACK, 76, 94], fill=rgba(STONE["d"]), outline=rgba(OUTL))
    d.line([(73, BACK + 1), (73, 93)], fill=rgba(STONE["hl"]))
    im = place(im, spr_rug(46, 26, (96, 52, 46), (218, 178, 78), oval=True), 15, 70, shadow=False)
    im = place(im, spr_bed((148, 62, 54)), 14, 28)
    im = place(im, spr_bed((74, 104, 134)), 44, 28)
    im = place(im, spr_bed((164, 112, 56), 16, 23), 14, 62)  # Extra Miners' Guest Bunk in West Quarters!
    im = place(im, spr_chest(), 14, 102)

    # Rich woven crimson & emerald Dwarven feasting carpets across the hall floor
    im = place(im, oga_prop("rug_crimson"), 88, 62, shadow=False)
    im = place(im, oga_prop("rug_emerald"), 154, 62, shadow=False)
    im = place(im, oga_prop("rug_crimson"), 220, 62, shadow=False)
    im = place(im, oga_prop("rug_emerald"), 286, 62, shadow=False)

    # Twin roaring stone hearths + clan banners + crossed wall battle-axes on back wall!
    im = place(im, spr_hearth(40, 24, lit=True), 166, 5, shadow=False)
    im = place(im, spr_hearth(34, 22, lit=True), 296, 6, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("banner_red"), 86, 4, shadow=False)
    im = place(im, oga_prop("wall_axe"), 108, 7, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("banner_green"), 142, 4, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("banner_red"), 216, 4, shadow=False)
    im = place(im, oga_prop("wall_axe"), 246, 7, shadow=False)
    im = place(im, oga_prop("wall_axe"), 270, 7, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("banner_green"), 338, 4, shadow=False)

    # Ale Cellar Kegs behind the long oak bar counter (x=82..154)
    for kx in (84, 98, 112, 126, 140):
        im = place(im, spr_barrel(), kx, 22)
    # Long 110px Dwarven Oak Ale Bar Counter loaded with tankards, stew & glowing bottles!
    im = place(im, spr_table(110, 12, [
        ("mug", 6, 2), ("mug", 20, 2), ("bread", 36, 2), ("mug", 54, 2),
        ("lantern", 70, 2), ("mug", 86, 2), ("mug", 98, 2),
    ]), 82, 40)
    im = place(im, ps.load_oga_exp1_prop("bottle_red"), 102, 32, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("bottle_green"), 110, 32, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("bottle_red"), 136, 32, shadow=False)
    for stx in (92, 114, 136, 158, 178):
        im = place(im, spr_stool(), stx, 54)

    # Cozy West Drinking Round Tables (left of grand entrance aisle)
    im = place(im, oga_prop("round_table"), 98, 82)
    im = place(im, oga_prop("chair_left"), 87, 83)
    im = place(im, oga_prop("chair_right"), 117, 83)
    im = place(im, ps.load_oga_exp1_prop("bowl_stew"), 102, 84, shadow=False)

    im = place(im, oga_prop("round_table"), 148, 82)
    im = place(im, oga_prop("chair_left"), 137, 83)
    im = place(im, oga_prop("chair_right"), 167, 83)
    im = place(im, ps.load_oga_exp1_prop("candlestick"), 154, 78, shadow=False)

    # Two Grand Long Dwarven Banqueting Tables (east wing, seats 16+ ale-loving dwarves!)
    im = place(im, spr_table(68, 13, [
        ("mug", 6, 2), ("bread", 18, 2), ("mug", 34, 2), ("lantern", 48, 2), ("mug", 58, 2),
    ]), 206, 48)
    for cx in (212, 232, 252):
        im = place(im, oga_prop("chair_down"), cx, 34)
        im = place(im, oga_prop("chair_up"), cx, 63)

    im = place(im, spr_table(68, 13, [
        ("mug", 6, 2), ("mug", 20, 2), ("bread", 36, 2), ("mug", 54, 2),
    ]), 284, 48)
    for cx in (290, 310, 330):
        im = place(im, oga_prop("chair_down"), cx, 34)
        im = place(im, oga_prop("chair_up"), cx, 63)

    im = place(im, spr_table(68, 13, [
        ("bread", 8, 2), ("mug", 24, 2), ("lantern", 38, 2), ("mug", 54, 2),
    ]), 206, 86)
    for cx in (212, 232, 252):
        im = place(im, spr_stool(), cx + 2, 102)

    im = place(im, spr_table(68, 13, [
        ("mug", 8, 2), ("bread", 22, 2), ("mug", 38, 2), ("mug", 54, 2),
    ]), 284, 86)
    for cx in (290, 310, 330):
        im = place(im, spr_stool(), cx + 2, 102)

    # Extra stout barrels & potted greenery framing the far east wall
    im = place(im, spr_barrel(), 342, 26)
    im = place(im, ps.load_oga_exp1_prop("plant_flowers"), 342, 102)
    return im


def build_brewery():
    im = build_stone_hall(112, 78, door_x=44, door_w=24, stone_floor=True, seed=107)
    d = ImageDraw.Draw(im)
    # 3D Hammered-copper mash tuns with brass pipes & froth highlights
    d.line([(32, 34), (78, 34)], fill=rgba(BRASS["d"]), width=4)
    d.line([(32, 33), (78, 33)], fill=rgba(BRASS["l"]), width=1)
    for cx in (32, 78):
        d.ellipse([cx - 14, 24, cx + 14, 50], fill=rgba((118, 62, 32)), outline=rgba(OUTL))
        d.ellipse([cx - 12, 24, cx + 12, 46], fill=rgba((188, 106, 52)), outline=rgba(OUTL))
        d.ellipse([cx - 9, 27, cx + 9, 42], fill=rgba((226, 152, 68)), outline=rgba((136, 72, 34)))
        d.ellipse([cx - 6, 29, cx + 5, 38], fill=rgba((246, 206, 108)))
        d.point((cx - 3, 31), fill=rgba((255, 248, 214)))
    im = place(im, spr_barrel(), 12, 50)
    im = place(im, spr_barrel(), 86, 50)
    im = place(im, ps.load_oga_exp1_prop("bottle_red"), 50, 22, shadow=False)
    im = place(im, ps.load_oga_exp1_prop("bottle_green"), 58, 22, shadow=False)
    return im


def build_masonry():
    im = build_stone_hall(112, 90, door_x=44, door_w=24, stone_floor=True, seed=108)
    im = place(im, spr_hearth(24, 20, lit=True), 44, 6, shadow=False)
    im = place(im, oga_prop("wall_axe"), 18, 6, shadow=False)
    im = place(im, spr_table(36, 12, [("iron", 4, 2), ("candle", 24, 1)]), 14, 34)
    im = place(im, spr_ore_crate((158, 166, 178)), 80, 38)
    im = place(im, spr_barrel(), 14, 60)
    im = place(im, spr_chest(), 82, 62)
    return im


def build_harbor_depot():
    im = build_stone_hall(80, 64, door_x=28, door_w=22, stone_floor=True, seed=109)
    im = place(im, spr_ore_crate((242, 196, 68)), 10, 22)
    im = place(im, spr_ore_crate((168, 178, 194)), 54, 22)
    im = place(im, spr_barrel(), 10, 40)
    im = place(im, spr_chest(), 54, 42)
    return im


def build_stone_cottage(w, h, q1, q2, rug_b, rug_bd, variant=0, beds=2, q3=None):
    im = build_stone_hall(w, h, door_x=w // 2 - 11, door_w=22, stone_floor=(variant % 4 == 3), seed=200 + variant)
    if w >= 106 and variant % 2 == 0:
        im = place(im, oga_prop("rug_crimson" if variant % 4 == 0 else "rug_emerald"), w // 2 - 24, 34, shadow=False)
    else:
        rw, rh = min(40, w - 50), min(22, h - 46)
        im = place(im, spr_rug(rw, rh, rug_b, rug_bd, oval=(variant % 3 == 1)), w // 2 - rw // 2, 38, shadow=False)
    im = place(im, spr_hearth(24, 18, lit=True), w // 2 - 12, 6, shadow=False)
    if variant % 3 == 0:
        im = place(im, oga_prop("wall_axe"), 14, 6, shadow=False)
    elif variant % 3 == 1:
        im = place(im, ps.load_oga_exp1_prop("banner_red"), 16, 4, shadow=False)
    else:
        im = place(im, ps.load_oga_exp1_prop("banner_green"), w - 28, 4, shadow=False)
    im = place(im, spr_bed(q1), 12, 24)
    im = place(im, spr_bed(q2), w - 30, 24)
    if beds >= 3:
        im = place(im, spr_bed(q3 or (98, 166, 188), 14, 21), w - 26, h - 34)
    else:
        im = place(im, ps.load_oga_exp1_prop("plant_fern" if variant % 2 == 0 else "amphora"), w - 24, h - 28)
    t_items = [("candle", 4, 1), ("mug", 12, 2)] if (variant % 2 == 0) else [("bread", 3, 2), ("lantern", 13, 2)]
    im = place(im, spr_table(22, 10, t_items), w // 2 - 11, 34)
    im = place(im, spr_stool(), w // 2 - 5, 48)
    im = place(im, spr_chest(), 12, h - 23)
    return im


# --------------------------------------------------------------------------
# 5. Master-Textured Bayer-Dithered Craggy Beor Granite Cliffs (ZERO Flat Slabs!)
# --------------------------------------------------------------------------
def _paint_rock_mass(img, mask, st, moss_cols, seed=300, turf_mask=None, wet_mask=None, strata_scale=1.0):
    """Paints authentic 16-bit Bayer-dithered sculpted granite rock texture inside `mask`
    with 3D directional lighting, angular ridge facets, strata fractures, mineral grit,
    crevice occlusion, and overhanging alpine moss/turf caps."""
    arr = np.asarray(img, dtype=np.uint8).copy()
    mh, mw = mask.shape
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return img

    # Multi-scale organic rock heightfield (broad crags + sharp angular ridges + fine grit)
    n_broad = value_noise(mw, mh, 34, seed + 1)
    n_med = value_noise(mw, mh, 14, seed + 2)
    n_fine = value_noise(mw, mh, 5, seed + 3)
    n_grit = value_noise(mw, mh, 2, seed + 4)

    # Ridge-noise creates natural chiseled granite crag peaks & diagonal rock fractures!
    ridge1 = 1.0 - np.abs(n_broad * 2.0 - 1.0)
    ridge2 = 1.0 - np.abs(n_med * 2.0 - 1.0)
    hfield = ridge1 * 0.52 + ridge2 * 0.30 + n_fine * 0.14 + n_grit * 0.04

    # Finite-difference 3D surface normals for crisp top-left 16-bit sunlight bevels
    gx = np.zeros_like(hfield)
    gy = np.zeros_like(hfield)
    gx[:, 1:-1] = (hfield[:, 2:] - hfield[:, :-2]) * 6.5
    gy[1:-1, :] = (hfield[2:, :] - hfield[:-2, :]) * 6.5
    nz = np.ones_like(hfield) * 0.72
    inv_len = 1.0 / np.sqrt(gx * gx + gy * gy + nz * nz)
    nx, ny, nz = -gx * inv_len, -gy * inv_len, nz * inv_len

    # Top-left directional sunlight (-0.58, -0.52, 0.63)
    lit = np.clip(nx * -0.58 + ny * -0.52 + nz * 0.63, 0.0, 1.0)
    # Add chiseled crag contrast & fine mineral grain speckle
    lit = lit * 0.86 + (ridge2 - 0.5) * 0.24 + (n_grit - 0.5) * 0.14

    # Stepped horizontal & slightly diagonal granite strata ledges/fissures
    yy_a, xx_a = np.mgrid[0:mh, 0:mw]
    strata_y = (yy_a * strata_scale + n_broad * 14.0 + n_med * 5.0)
    strata_phase = strata_y % 16.0
    crack_dark = (strata_phase < 1.8) & (n_fine > 0.22)
    ledge_hl = (strata_phase >= 1.8) & (strata_phase < 3.4) & (n_fine > 0.30)
    # Vertical angular fracture fissures separating rock buttresses
    vert_fiss = ((xx_a + n_broad * 22.0 + n_med * 7.0) % 28.0 < 1.7) & (n_fine > 0.28)
    lit = np.where(crack_dark | vert_fiss, lit - 0.32, lit)
    lit = np.where(ledge_hl, lit + 0.16, lit)

    # Darken rock gently near the bottom base (natural ground contact AO)
    if wet_mask is not None:
        lit = np.where(wet_mask, lit * 0.68, lit)

    # 6-tone cold Beor granite ramp (deep shadow -> crisp sunlit feldspar highlight)
    rock_ramp = np.array([
        st["o"],
        st["mortar"],
        st["dd"],
        st["d"],
        st["b"],
        st["l"],
        st["hl"],
    ], dtype=np.uint8)
    # Lush 4-tone alpine moss/turf ramp
    moss_ramp = np.array([
        shade(moss_cols[0], 0.72),
        moss_cols[0],
        moss_cols[1],
        moss_cols[2],
    ], dtype=np.uint8)

    bayer = BAYER4[yy_a & 3, xx_a & 3]

    # Paint rock pixels with Bayer 4x4 ordered dithering
    lit_c = np.clip(lit, 0.0, 0.999)
    sc = lit_c * (len(rock_ramp) - 1)
    lo = np.floor(sc).astype(np.int32)
    idx = np.clip(lo + ((sc - lo) > bayer).astype(np.int32), 0, len(rock_ramp) - 1)

    # Subtle weathered lichen/moss specks tucked inside rock crevices
    lichen = mask & (n_fine > 0.70) & (n_med < 0.42) & (lit_c > 0.24) & (lit_c < 0.62)
    arr[mask, :3] = rock_ramp[idx[mask]]
    arr[mask, 3] = 255

    if np.any(lichen):
        ml_sc = np.clip((lit_c[lichen] - 0.15) * 3.2, 0.0, 2.99)
        ml_idx = np.clip(np.floor(ml_sc).astype(np.int32), 0, len(moss_ramp) - 1)
        arr[lichen, :3] = moss_ramp[ml_idx]

    # Overhanging alpine moss/turf ledges with crisp 1px dark overhang lip shadow
    if turf_mask is not None:
        tm = mask & turf_mask
        if np.any(tm):
            # 2px cast shadow right underneath overhanging moss turf!
            tm_shift1 = np.zeros_like(tm)
            tm_shift2 = np.zeros_like(tm)
            tm_shift1[1:, :] = tm[:-1, :]
            tm_shift2[2:, :] = tm[:-2, :]
            under_lip = mask & (~tm) & (tm_shift1 | tm_shift2)
            arr[under_lip, :3] = st["o"]

            mlit = np.clip(lit_c * 0.78 + 0.18 + (n_grit - 0.5) * 0.16, 0.0, 0.999)
            msc = mlit * (len(moss_ramp) - 1)
            mlo = np.floor(msc).astype(np.int32)
            midx = np.clip(mlo + ((msc - mlo) > bayer).astype(np.int32), 0, len(moss_ramp) - 1)
            arr[tm, :3] = moss_ramp[midx[tm]]
            arr[tm, 3] = 255

    # Crisp 1px dark pixel-art silhouette outline along exposed bottom/side cliff contours
    padded = np.pad(mask, 1, mode="constant", constant_values=False)
    border = mask & ~(padded[:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, :-2] & padded[1:-1, 2:])
    # Keep top screen edge & outer screen borders un-stroked
    border[0, :] = False
    border[:, 0] = False
    border[:, -1] = False
    arr[border, :3] = st["o"]

    return Image.fromarray(arr)


def _mountain_foot_y(x1d, n_foot):
    """Spacious, forward-sweeping horseshoe mountain massif with broad, organic NW & NE flanks:
    - Main northern massif at y ~ 190..202 for grand subterranean caverns
    - Expanded sweeping NW shoulder (x=0..275 -> curving naturally down to y ~ 406 above West Entry Road!)
    - Broad sweeping NE shoulder (x=1220..1536 -> curving naturally down to y ~ 400 into the east ridge)"""
    base_y = (
        190.0
        + 7.0 * np.sin(x1d / 74.0)
        + 4.2 * np.cos(x1d / 29.0 + 0.65)
        + (n_foot[184, :] - 0.5) * 15.0
    )
    # Expanded, natural organic NW mountain flank sweeping broadly down the left side!
    t_l = np.clip((275.0 - x1d) / 275.0, 0.0, 1.0)
    corner_l = 216.0 * (t_l ** 2.25) + 9.0 * np.sin(t_l * math.pi * 2.5) * t_l
    # Broad, natural organic NE mountain flank curving smoothly down into the east cliff border
    t_r = np.clip((x1d - 1220.0) / 316.0, 0.0, 1.0)
    corner_r = 210.0 * (t_r ** 2.20) + 9.0 * np.sin(t_r * math.pi * 2.5 + 0.5) * t_r
    # Recessed waterfall canyon gorge dips gently north
    gorge_dist = np.abs(x1d - 850.0)
    gorge_dip = np.clip((36.0 - gorge_dist) / 36.0, 0.0, 1.0) * 18.0
    return base_y + corner_l + corner_r - gorge_dip


def draw_beor_cliffs(ground, th):
    """Authentic 16-bit Bayer-dithered sculpted mountain cliffs advanced forward with broad,
    organic sweeping NW & NE shoulders merging seamlessly into the east/west rocky flanks."""
    st = th["stone"]
    blade_cols = (th["blade_dark"], th["blade_mid"], th["blade_hi"])
    rng = random.Random(314)
    yy_g, xx_g = np.mgrid[0:H, 0:W]

    n_foot = value_noise(W, H, 18, 301)
    n_step = value_noise(W, H, 26, 302)
    n_turf = value_noise(W, H, 10, 303)

    x1d = np.arange(W, dtype=np.float32)
    foot_y = _mountain_foot_y(x1d, n_foot)
    cliff_north = yy_g < foot_y[None, :]

    # Seamless West & East rocky mountain flanks unified into ONE organic horseshoe silhouette!
    y1d = np.arange(H, dtype=np.float32)
    nw_taper = np.clip((425.0 - y1d) / 140.0, 0.0, 1.0)
    ne_taper = np.clip((455.0 - y1d) / 160.0, 0.0, 1.0)
    west_w = 22.0 + 16.0 * (nw_taper ** 1.6) + 7.5 * np.sin(y1d / 38.0) + (n_foot[:, 20] - 0.5) * 12.0
    east_w = 24.0 + 18.0 * (ne_taper ** 1.6) + 8.5 * np.cos(y1d / 41.0 + 0.8) + (n_foot[:, W - 20] - 0.5) * 14.0
    west_open = (yy_g >= 422) & (yy_g <= 486)  # Clean West Duskhollow Entry Road passage (Ave 2 at y=452)
    side_mask = (
        ((xx_g < west_w[:, None]) & (yy_g >= 260) & (yy_g < H - 14) & (~west_open))
        | ((xx_g > (W - east_w[:, None])) & (yy_g >= 240) & (yy_g < H - 14))
    )
    full_cliff_mask = cliff_north | side_mask

    # Soft organic contact shadow hugging the entire undulating mountain foot contour
    sh_arr = np.zeros((H, W, 4), dtype=np.uint8)
    dist_below = yy_g - foot_y[None, :]
    in_sh = (dist_below >= -1.0) & (dist_below < 12.0) & (~side_mask)
    sh_alpha = np.clip((1.0 - dist_below / 12.0) * 94.0, 0.0, 94.0).astype(np.uint8)
    sh_arr[in_sh] = np.stack([
        np.full(np.sum(in_sh), 12, dtype=np.uint8),
        np.full(np.sum(in_sh), 18, dtype=np.uint8),
        np.full(np.sum(in_sh), 24, dtype=np.uint8),
        sh_alpha[in_sh],
    ], axis=-1)
    ground = Image.alpha_composite(ground, Image.fromarray(sh_arr))

    # Multi-tiered natural scalloped alpine turf terraces across the taller massif & sweeping corners!
    ridge1_y = 32.0 + 10.0 * np.sin(x1d / 48.0) + (n_step[32, :] - 0.5) * 18.0
    ridge2_y = 92.0 + 11.0 * np.cos(x1d / 56.0 + 1.1) + (n_step[92, :] - 0.5) * 20.0
    ridge3_y = 148.0 + 9.0 * np.sin(x1d / 42.0 + 2.2) + (n_step[148, :] - 0.5) * 18.0
    ridge_corner = foot_y - 46.0 + (n_step[180, :] - 0.5) * 18.0
    turf_band1 = (yy_g >= ridge1_y[None, :] - 10.0) & (yy_g < ridge1_y[None, :] + (n_turf - 0.34) * 13.0)
    turf_band2 = (yy_g >= ridge2_y[None, :] - 8.0) & (yy_g < ridge2_y[None, :] + (n_turf - 0.40) * 11.0) & (n_step > 0.40)
    turf_band3 = (yy_g >= ridge3_y[None, :] - 7.0) & (yy_g < ridge3_y[None, :] + (n_turf - 0.44) * 10.0) & (n_step > 0.46)
    turf_corner = (yy_g >= ridge_corner[None, :] - 9.0) & (yy_g < ridge_corner[None, :] + (n_turf - 0.36) * 13.0) & ((xx_g < 260) | (xx_g > 1230))
    side_turf = side_mask & (((yy_g + n_step * 18.0) % 44.0) < 12.0) & (n_turf > 0.34)
    not_gorge = np.abs(xx_g - 850) > 28
    turf_all = ((turf_band1 | turf_band2 | turf_band3 | turf_corner) & cliff_north & not_gorge) | side_turf
    wet_gorge = (np.abs(xx_g - 850) <= 32) & cliff_north

    # Paint the entire unified horseshoe mountain massif with Bayer-dithered textured granite!
    ground = _paint_rock_mass(ground, full_cliff_mask, st, th["moss"], seed=314, turf_mask=turf_all, wet_mask=wet_gorge)

    d = ImageDraw.Draw(ground, "RGBA")
    for rx in range(2, W - 2, 2):
        if abs(rx - 850) < 28:
            continue
        for ry_arr, thresh in [(ridge1_y, 0.0), (ridge2_y, 0.40), (ridge3_y, 0.46)]:
            ryv = int(ry_arr[rx])
            if 6 < ryv < int(foot_y[rx]) - 8 and n_step[ryv, rx] > thresh:
                d.point((rx, ryv + 2), fill=rgba(st["o"], 185))

    # Scattered cliff-foot gravel scree & natural mossy boulders hugging the undulating foothills & corners!
    for px_g in range(18, W - 18, 9):
        if 812 <= px_g <= 888 or px_g < 48 or px_g > 1470:
            continue
        fy = int(foot_y[px_g])
        if rng.random() < 0.65:
            pcol = st["b"] if rng.random() < 0.5 else st["d"]
            py_g = fy + rng.randint(1, 7)
            if py_g < H - 4:
                d.rectangle([px_g, py_g, px_g + rng.randint(1, 2), py_g + rng.randint(0, 1)], fill=rgba(pcol))
    for bx in range(56, 1468, 40):
        if 806 <= bx <= 894 or 214 <= bx <= 386 or 654 <= bx <= 792 or 1184 <= bx <= 1308 or 118 <= bx <= 232:
            continue
        by = int(foot_y[bx]) + rng.randint(0, 7)
        if by < 395:
            ps.draw_mossy_boulder(ground, bx, by, rng.randint(5, 9), st, th["moss"], blade_cols, (14, 22, 24), seed=bx * 7)
    return ground, cliff_north


def build_mountain_interior(th, cliff_mask):
    """Master-crafted Spacious 16-bit Toggleable Mountain Cutaway Interior (`kragdur_mountain_interior.png`)!
    - West & NW Side: Authentic rough-hewn natural caves expanding deep into the enlarged left mountain shoulder
      (zero brick masonry walls!), timber-shored mine tunnels, underground rail haulage feeding Adits 1 & 2,
      and a cozy natural-walled miners' break cove in the sweeping NW cavern!
    - Center: Grand Dwarf-Hewn 6-Pillar Gold Treasury Hall with dressed ashlar stone, flagstones, royal carpet & Gold Hoard Dais!
    - Waterfall Spring Gorge: Deep glowing turquoise subterranean river + carved granite underground bridge!
    - East & NE Side: Expansive natural rough-hewn Crystal Geode Cave (underground lake removed!) bursting with
      dense, overlapping cyan & amethyst crystal patches—especially thick along the upper north end & NE sanctuary!
    """
    st = th["stone"]
    wt = th["water"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    yy_g, xx_g = np.mgrid[0:H, 0:W]

    # 1. Fill the exact rounded mountain cutaway footprint with dark chiseled subterranean bedrock!
    n_bed = value_noise(W, H, 10, seed=511)
    n_grit = value_noise(W, H, 3, seed=512)
    n_cave = value_noise(W, H, 14, seed=519)
    bayer = BAYER4[yy_g & 3, xx_g & 3]
    bed_ramp = np.array([(18, 20, 28), (28, 32, 42), (40, 45, 58), (56, 62, 76)], dtype=np.uint8)
    bv = np.clip(n_bed * 0.65 + n_grit * 0.35, 0.0, 0.999) * (len(bed_ramp) - 1)
    blo = np.floor(bv).astype(np.int32)
    bidx = np.clip(blo + ((bv - blo) > bayer).astype(np.int32), 0, len(bed_ramp) - 1)
    arr[cliff_mask, :3] = bed_ramp[bidx[cliff_mask]]
    arr[cliff_mask, 3] = 255

    # Crisp beveled cutaway rock rim along the exposed southern & curving corner mountain cross-section!
    cm_img = Image.fromarray((cliff_mask * 255).astype(np.uint8))
    inner2 = np.asarray(erode(cm_img, 2)) > 0
    inner5 = np.asarray(erode(cm_img, 5)) > 0
    rim_out = cliff_mask & (~inner2)
    rim_hl = inner2 & (~inner5)
    arr[rim_out, :3] = (14, 15, 22)
    arr[rim_hl, :3] = st["d"]
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im, "RGBA")

    def carve_dressed_hall(x0, y0, x1, y1, floor_col=(56, 60, 72), seed=31, radius=10):
        """Carves the CENTER grand dwarf-hewn dressed-stone Vault Hall (ashlar masonry + flagstones)."""
        d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=rgba(floor_col), outline=rgba((14, 16, 22)), width=2)
        d.rounded_rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 20], radius=max(2, radius // 2), fill=rgba(st["dd"]), outline=rgba((16, 18, 26)))
        ashlar_rows(d, x0 + 5, y0 + 4, x1 - 5, y0 + 19, row_h=5, block_w=12, seed=seed)
        d.rectangle([x0 + 4, y0 + 21, x1 - 4, y0 + 26], fill=rgba((16, 18, 26), 155))
        for row_i, fy in enumerate(range(y0 + 27, y1 - 6, 9)):
            off = 7 if row_i % 2 else 0
            for bx in range(x0 + 6 + off, x1 - 8, 15):
                tcol = shade(floor_col, 1.08 if ((bx + fy) % 3 == 0) else 0.94)
                d.rectangle([bx, fy, min(x1 - 5, bx + 13), min(y1 - 5, fy + 7)], fill=rgba(tcol), outline=rgba((28, 32, 42)))

    def carve_natural_cave(im_cur, poly_pts, floor_col=(44, 48, 60), rock_tint=(56, 62, 76), seed=21):
        """Carves a truly organic, rough-hewn NATURAL CAVE with jagged rock-displaced perimeter,
        craggy stepped cave-wall cliff band (ZERO brick masonry!), cast depth shadows, and rocky floor grit!"""
        mask_c = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask_c).polygon(poly_pts, fill=255)
        # Organic rocky edge perturbation using multi-octave noise so cave walls look carved by nature & pickaxes!
        mb = np.asarray(mask_c.filter(ImageFilter.GaussianBlur(3.2)), dtype=np.float32) / 255.0
        mc = (mb + (n_cave - 0.5) * 0.42 + (n_grit - 0.5) * 0.14) > 0.48
        # Compute vertical distance from northern cave roof edge to paint a craggy sloped cave wall!
        mc_u8 = (mc * 255).astype(np.uint8)
        mc_img = Image.fromarray(mc_u8)
        mc_in2 = np.asarray(erode(mc_img, 2)) > 0
        mc_in5 = np.asarray(erode(mc_img, 5)) > 0
        # Shift mask down by 16px & 22px to find the natural rugged north cave wall & ambient cast shadow!
        shifted16 = np.zeros_like(mc)
        shifted16[16:, :] = mc[:-16, :]
        shifted23 = np.zeros_like(mc)
        shifted23[23:, :] = mc[:-23, :]
        north_wall = mc_in2 & (~shifted16)
        north_sh = mc_in2 & shifted16 & (~shifted23)
        rim_dark = mc & (~mc_in2)
        rim_ledge = mc_in2 & (~mc_in5) & (~north_wall)

        im_a = np.asarray(im_cur, dtype=np.uint8).copy()
        # 1. Textured dithered cave floor
        floor_ramp = np.array([
            shade(floor_col, 0.82), floor_col, shade(floor_col, 1.12), shade(floor_col, 1.24)
        ], dtype=np.uint8)
        fv = np.clip(n_bed * 0.55 + n_grit * 0.45, 0.0, 0.999) * (len(floor_ramp) - 1)
        flo = np.floor(fv).astype(np.int32)
        fidx = np.clip(flo + ((fv - flo) > bayer).astype(np.int32), 0, len(floor_ramp) - 1)
        im_a[mc_in2, :3] = floor_ramp[fidx[mc_in2]]
        im_a[mc_in2, 3] = 255

        # 2. Rugged stepped natural cave-rock north wall (layered horizontal rock strata, NO bricks!)
        wall_ramp = np.array([
            shade(rock_tint, 0.52), shade(rock_tint, 0.72), rock_tint, shade(rock_tint, 1.22)
        ], dtype=np.uint8)
        strata = np.sin(yy_g * 0.65 + n_cave * 5.0) * 0.5 + 0.5
        wv = np.clip(strata * 0.58 + n_grit * 0.42, 0.0, 0.999) * (len(wall_ramp) - 1)
        wlo = np.floor(wv).astype(np.int32)
        widx = np.clip(wlo + ((wv - wlo) > bayer).astype(np.int32), 0, len(wall_ramp) - 1)
        im_a[north_wall, :3] = wall_ramp[widx[north_wall]]

        # 3. Soft dark ambient occlusion shadow beneath the rocky north cave overhang & rocky rim
        im_a[north_sh, :3] = (im_a[north_sh, :3].astype(np.float32) * 0.68).astype(np.uint8)
        im_a[rim_ledge, :3] = (im_a[rim_ledge, :3].astype(np.float32) * 0.78).astype(np.uint8)
        im_a[rim_dark, :3] = (14, 15, 22)
        im_a[rim_dark, 3] = 255

        # 4. Scattered cave pebbles & tiny rock chips on floor
        out_im = Image.fromarray(im_a)
        dn = ImageDraw.Draw(out_im, "RGBA")
        xs = [p[0] for p in poly_pts]
        ys = [p[1] for p in poly_pts]
        rng_c = random.Random(seed * 53)
        for _ in range(max(55, (max(xs) - min(xs)) * (max(ys) - min(ys)) // 125)):
            rx = rng_c.randint(max(2, min(xs)), min(W - 4, max(xs)))
            ry = rng_c.randint(max(2, min(ys)), min(H - 4, max(ys)))
            if mc_in5[ry, rx] and not north_wall[ry, rx]:
                c_p = shade(floor_col, rng_c.choice([0.74, 0.86, 1.18, 1.30]))
                dn.rectangle([rx, ry, rx + rng_c.randint(1, 3), ry + rng_c.randint(1, 2)], fill=rgba(c_p))
        return out_im, mc_in2

    def draw_timber_beam(d_cur, x0, y0, x1, y1):
        d_cur.rectangle([x0, y0, x1, y1], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
        d_cur.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=rgba(WOOD["hl"]))

    def draw_vein_seam(d_cur, vx, vy, col_b, col_l):
        for ox, oy in [(0, 0), (4, -2), (8, 1), (3, 3), (11, -1), (6, 4)]:
            d_cur.rectangle([vx + ox, vy + oy, vx + ox + 2, vy + oy + 2], fill=rgba(col_b), outline=rgba((18, 20, 28)))
            d_cur.point((vx + ox, vy + oy), fill=rgba(col_l))

    def draw_wall_lantern(d_cur, lx, ly, col=(255, 224, 112)):
        d_cur.rectangle([lx - 2, ly - 3, lx + 2, ly + 3], fill=rgba(BRASS["b"]), outline=rgba(OUTL))
        d_cur.rectangle([lx - 1, ly - 2, lx + 1, ly + 2], fill=rgba(col))

    def paint_crystal_patch(im_cur, cx, cy, col_m, col_l, count=4, spread_x=28, spread_y=12, seed=1):
        """Paints a lush, dense multi-cluster crystal reef: smooth radial bioluminescent glow (zero hard ovals!),
        glowing floor shards, and 3-6 overlapping large + small hexagonal crystal spires!"""
        rng_p = random.Random(seed)
        # Smooth radial-gradient bioluminescent floor glow (clamped >= 0 BEFORE squaring -> ZERO hard oval edges!)
        rx_g = spread_x + 18.0
        ry_g = spread_y + 16.0
        x0_g, x1_g = max(0, int(cx - rx_g - 2)), min(W, int(cx + rx_g + 4))
        y0_g, y1_g = max(0, int(cy - ry_g - 2)), min(H, int(cy + ry_g + 6))
        if x1_g > x0_g and y1_g > y0_g:
            gy_l, gx_l = np.mgrid[y0_g:y1_g, x0_g:x1_g]
            dist_g = np.hypot((gx_l - cx) / max(1.0, rx_g), (gy_l - (cy + 4)) / max(1.0, ry_g))
            fall_g = np.maximum(0.0, 1.0 - dist_g)
            a_g = np.clip((fall_g * fall_g) * 52.0, 0.0, 52.0).astype(np.uint8)
            patch_g = np.zeros((y1_g - y0_g, x1_g - x0_g, 4), dtype=np.uint8)
            patch_g[:, :, 0] = col_m[0]
            patch_g[:, :, 1] = col_m[1]
            patch_g[:, :, 2] = col_m[2]
            patch_g[:, :, 3] = a_g
            im_cur.alpha_composite(Image.fromarray(patch_g), (x0_g, y0_g))
        # Generate sorted cluster positions (back-to-front so taller spires layer organically!)
        pts = []
        for i in range(count):
            t = (i / max(1, count - 1)) - 0.5 if count > 1 else 0.0
            ox = int(t * spread_x * 1.85 + rng_p.randint(-5, 5))
            oy = int(rng_p.randint(-spread_y, spread_y))
            is_big = (i % 2 == 0) or (count <= 3)
            pts.append((cy + oy, cx + ox, is_big))
        pts.sort()
        for py, px, is_big in pts:
            cm_v = (
                max(0, min(255, col_m[0] + rng_p.randint(-12, 12))),
                max(0, min(255, col_m[1] + rng_p.randint(-12, 12))),
                max(0, min(255, col_m[2] + rng_p.randint(-10, 10))),
            )
            spr_c = spr_crystal_cluster(cm_v, col_l, big=is_big)
            im_cur = place(im_cur, spr_c, px - spr_c.width // 2, py - spr_c.height // 2)
        # Tiny sparkling fallen crystal shards around the patch perimeter
        d_sh = ImageDraw.Draw(im_cur, "RGBA")
        for _ in range(count * 3):
            sx = cx + rng_p.randint(-spread_x - 8, spread_x + 8)
            sy = cy + rng_p.randint(-spread_y - 2, spread_y + 16)
            if 2 <= sx < W - 3 and 2 <= sy < H - 3:
                d_sh.rectangle([sx, sy, sx + 1, sy + 1], fill=rgba(col_l, 220))
        return im_cur

    # ── 1 & 2. WEST & EXPANDED NW NATURAL MINE CAVE SYSTEM (Organic cave rock, ZERO stone brick walls!) ──
    # Extends cleanly to the WEST MAP EDGE (x=0) so the underground minecart rails run straight out of the map!
    west_cave_poly = [
        (14, 22), (186, 20), (194, 62), (214, 62), (222, 22), (558, 22), (576, 40),
        (574, 80), (602, 80), (602, 134), (574, 134), (574, 168), (552, 184),
        (360, 184), (354, 206), (318, 206), (314, 184),
        (272, 184), (268, 206), (238, 206), (234, 182), (218, 182), (212, 138), (194, 138),
        (188, 180), (150, 188), (114, 212), (96, 260), (88, 316), (62, 350), (22, 362), (10, 342),
        (10, 136), (0, 136), (0, 92), (10, 92), (10, 38),
    ]
    im, _mc_w = carve_natural_cave(im, west_cave_poly, floor_col=(46, 50, 62), rock_tint=(64, 70, 84), seed=21)
    d = ImageDraw.Draw(im, "RGBA")

    # Cave detail helpers: stalagmites/boulders, ore wheelbarrow, tool rack, warm break-brazier & timber stack!
    def draw_cave_boulder(d_cur, bx, by, r=6, col_base=(58, 64, 78)):
        d_cur.ellipse([bx - r - 1, by - r // 2 + 2, bx + r + 2, by + r // 2 + 3], fill=rgba((14, 16, 22), 145))
        d_cur.polygon([
            (bx - r, by + 2), (bx - r + 2, by - r + 2), (bx, by - r - 1),
            (bx + r - 2, by - r + 3), (bx + r, by + 2), (bx + r - 2, by + 4), (bx - r + 2, by + 4),
        ], fill=rgba(col_base), outline=rgba(OUTL))
        d_cur.polygon([(bx - r + 2, by - r + 2), (bx, by - r), (bx - 1, by + 1), (bx - r + 2, by + 2)], fill=rgba(shade(col_base, 1.28)))
        d_cur.point((bx - 1, by - r + 2), fill=rgba(shade(col_base, 1.48)))

    def draw_cave_puddle(d_cur, px, py, rx=12, ry=5):
        d_cur.ellipse([px - rx, py - ry, px + rx, py + ry], fill=rgba((28, 56, 74), 155), outline=rgba((18, 32, 46), 140))
        d_cur.ellipse([px - rx + 3, py - ry + 1, px + rx - 4, py + ry - 2], fill=rgba((52, 108, 132), 145))
        d_cur.line([(px - rx // 2, py - 1), (px - 1, py - 1)], fill=rgba((148, 222, 240), 170))

    def draw_wheelbarrow(d_cur, wx, wy, ore_c=(172, 184, 204)):
        d_cur.ellipse([wx - 2, wy + 8, wx + 22, wy + 13], fill=rgba((14, 16, 22), 130))
        d_cur.line([(wx, wy + 5), (wx + 20, wy + 9)], fill=rgba(WOOD["b"]), width=2)
        d_cur.polygon([(wx + 4, wy + 2), (wx + 17, wy + 2), (wx + 15, wy + 9), (wx + 6, wy + 9)], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
        d_cur.polygon([(wx + 6, wy + 2), (wx + 11, wy - 2), (wx + 16, wy + 2)], fill=rgba(ore_c), outline=rgba(OUTL))
        d_cur.ellipse([wx + 17, wy + 6, wx + 23, wy + 12], fill=rgba(STONE["dd"]), outline=rgba(OUTL))
        d_cur.point((wx + 20, wy + 9), fill=rgba(STONE["hl"]))

    def draw_tool_rack(d_cur, rx, ry):
        d_cur.rectangle([rx, ry, rx + 22, ry + 11], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
        d_cur.line([(rx + 1, ry + 2), (rx + 21, ry + 2)], fill=rgba(WOOD["hl"]))
        # 3 leaning steel pickaxes & shovels!
        for tx_p in (rx + 4, rx + 11, rx + 18):
            d_cur.line([(tx_p, ry - 4), (tx_p, ry + 10)], fill=rgba(WOOD["l"]), width=2)
            d_cur.line([(tx_p - 3, ry - 4), (tx_p + 3, ry - 4)], fill=rgba(STONE["hl"]), width=2)

    def draw_cave_brazier(d_cur, bx, by):
        d_cur.ellipse([bx - 8, by - 4, bx + 8, by + 6], fill=rgba((14, 16, 22), 145))
        d_cur.ellipse([bx - 7, by - 5, bx + 7, by + 4], fill=rgba((42, 46, 58)), outline=rgba(OUTL))
        d_cur.ellipse([bx - 5, by - 3, bx + 5, by + 2], fill=rgba((224, 78, 22)))
        d_cur.polygon([(bx - 4, by), (bx, by - 8), (bx + 4, by)], fill=rgba((252, 164, 38)))
        d_cur.polygon([(bx - 2, by), (bx, by - 5), (bx + 2, by)], fill=rgba((255, 242, 152)))

    # Subtle dripping groundwater cave puddles & natural stalagmites in West Mine Cave
    draw_cave_puddle(d, 76, 156, 14, 5)
    draw_cave_puddle(d, 362, 166, 11, 4)
    for bx_s, by_s, br_s in [(18, 160, 7), (168, 164, 6), (222, 86, 6), (558, 174, 7), (78, 326, 7), (16, 336, 6)]:
        draw_cave_boulder(d, bx_s, by_s, br_s, (62, 68, 82))

    # Heavy oak mine-shaft timber shoring posts along the natural West cave ceiling & south gallery
    for tx_b in (232, 304, 388, 466, 538):
        draw_timber_beam(d, tx_b, 28, tx_b + 6, 58)
        draw_timber_beam(d, tx_b, 148, tx_b + 6, 176)
        draw_wall_lantern(d, tx_b + 3, 35)
    # Leaning wooden CraftPix Dungeon mine inspection ladders along the rough rock face
    for lx_m in (164, 364):
        lad = ca.get_dungeon_object("ladder_tall", trim=True)
        im.alpha_composite(lad, (lx_m, 26))
    d = ImageDraw.Draw(im, "RGBA")
    # Sparkling iron, coal, copper & gold ore veins embedded directly in the raw cave walls!
    draw_vein_seam(d, 44, 30, (168, 182, 202), (236, 244, 255))
    draw_vein_seam(d, 126, 30, (214, 132, 66), (255, 208, 138))
    draw_vein_seam(d, 248, 30, (168, 182, 202), (236, 244, 255))
    draw_vein_seam(d, 330, 30, (176, 190, 208), (242, 248, 255))
    draw_vein_seam(d, 414, 30, (218, 134, 68), (255, 210, 136))
    draw_vein_seam(d, 494, 30, (242, 196, 68), (255, 246, 178))
    draw_wall_lantern(d, 28, 36)
    draw_wall_lantern(d, 104, 36)
    draw_wall_lantern(d, 172, 36)
    draw_wall_lantern(d, 56, 176)
    draw_wall_lantern(d, 48, 266)

    # CONTINUOUS UNDERGROUND MINECART HAULAGE LINE: runs cleanly ALL THE WAY OUT THE LEFT MAP EDGE (x=0)
    # straight through the NW Cave & West Iron Gallery to a crafted bumper-stop at x=538!
    for rx_t in range(2, 536, 7):
        d.rectangle([rx_t - 1, 107, rx_t + 1, 121], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.line([(0, 110), (538, 110)], fill=rgba((184, 196, 214)), width=2)
    d.line([(0, 117), (538, 117)], fill=rgba((184, 196, 214)), width=2)
    # Dark framed West-Edge Tunnel Portal arch where the rails exit off the left edge of the map (x=0..14)!
    d.rectangle([0, 94, 10, 134], fill=rgba((12, 13, 18), 195))
    d.rectangle([8, 92, 13, 136], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.line([(9, 93), (9, 135)], fill=rgba(WOOD["hl"]))
    # Crafted Oak & Iron Railroad Bumper-Stop at the right end of the gallery track (x=536..544)!
    d.rectangle([536, 104, 543, 124], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.rectangle([538, 106, 542, 122], fill=rgba(STONE["dd"]))
    d.line([(537, 105), (537, 123)], fill=rgba(WOOD["hl"]))
    d.line([(532, 108), (537, 112)], fill=rgba(WOOD["d"]), width=2)
    d.line([(532, 120), (537, 116)], fill=rgba(WOOD["d"]), width=2)
    # Vertical rail spurs descending straight out West Adit 1 (x=254) and Adit 2 (x=336) down to y=200!
    for ax_r in (254, 336):
        for ry_t in range(118, 198, 7):
            d.rectangle([ax_r - 6, ry_t - 1, ax_r + 6, ry_t + 1], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
        d.line([(ax_r - 3, 114), (ax_r - 3, 200)], fill=rgba((184, 196, 214)), width=2)
        d.line([(ax_r + 3, 114), (ax_r + 3, 200)], fill=rgba((184, 196, 214)), width=2)
    d.ellipse([245, 105, 263, 123], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
    d.ellipse([327, 105, 345, 123], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
    # CraftPix Dungeon iron rail-switch levers beside the underground turntables + deep-shaft hatch
    im.alpha_composite(ca.get_dungeon_door("lever_right", trim=True), (266, 124))
    im.alpha_composite(ca.get_dungeon_door("lever_left", trim=True), (348, 124))
    im.alpha_composite(ca.get_dungeon_object("trapdoor", trim=True, scale=0.85), (72, 62))
    d = ImageDraw.Draw(im, "RGBA")

    # ── SUBTERRANEAN MINERS' BREAK & TOOL-CRIB COVE (Expanded NW Cave — ZERO BEDS! Pure authentic break & gear area!) ──
    # Floor shadow for live animated CraftPix Dungeon brazier (rendered live in KragdurScene.qml, zero static flame behind it!)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([48, 214, 68, 224], fill=rgba((14, 16, 22), 145))
    draw_tool_rack(d, 20, 186)     # Pickaxe & shovel rack along west rock wall
    draw_wheelbarrow(d, 106, 134, (242, 196, 68))
    draw_wheelbarrow(d, 358, 138, (172, 184, 204))
    draw_tool_rack(d, 514, 48)     # Second pickaxe rack in West Iron Gallery (clear of upper gold pile!)
    # Cozy miners' break table with ale mugs, warm bread & stools + stout kegs & CraftPix dungeon crates/barrels!
    im = place(im, spr_table(40, 13, [("mug", 4, 2), ("bread", 14, 2), ("mug", 24, 2), ("lantern", 32, 2)]), 20, 242)
    im = place(im, spr_stool(), 24, 258)
    im = place(im, spr_stool(), 44, 258)
    im = place(im, spr_stool(), 28, 230)
    im = place(im, spr_log_stack(36, 16), 20, 286)  # Spare mine-shoring timber beams!
    ca.paste_bottom_center(im, ca.get_dungeon_object("barrel_crate_sack", trim=True), 34, 330)
    ca.paste_bottom_center(im, ca.get_dungeon_object("sacks_cluster_a", trim=True), 64, 324)
    # NW Hoist Workshop props (above & below the continuous west-exiting rail line!)
    im = place(im, spr_ore_mound(36, 18), 32, 134)
    im = place(im, spr_ore_mound(34, 18, ((214, 126, 64), (168, 178, 194), (242, 196, 68))), 134, 134)
    ca.paste_bottom_center(im, ca.get_dungeon_object("crates_pair", trim=True, scale=0.8), 86, 158)
    im = place(im, spr_anvil(), 146, 68)
    ca.paste_bottom_center(im, ca.get_dungeon_object("chest_closed", trim=True), 36, 82)
    # West Iron & Gold Mine Cave props (CraftPix Dungeon gold piles, chests, barrels & crates!)
    # Floor shadow for live animated CraftPix Dungeon brazier at (446, 166)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([436, 154, 456, 164], fill=rgba((14, 16, 22), 145))
    ca.paste_bottom_center(im, ca.get_dungeon_object("gold_pile_big", trim=True), 478, 84)
    im = place(im, spr_ore_mound(36, 20), 396, 146)
    ca.paste_bottom_center(im, ca.get_dungeon_object("gold_pile_dual", trim=True), 494, 168)
    ca.paste_bottom_center(im, ca.get_dungeon_object("sacks_cluster_b", trim=True), 226, 168)
    ca.paste_bottom_center(im, ca.get_dungeon_object("crates_tall", trim=True, scale=0.8), 448, 84)
    ca.paste_bottom_center(im, ca.get_dungeon_object("barrel_crate_sm", trim=True, scale=0.85), 524, 172)
    im = place(im, spr_table(36, 12, [("iron", 4, 2), ("gold", 16, 2), ("lantern", 26, 2)]), 398, 62)
    ca.paste_bottom_center(im, ca.get_dungeon_object("barrel", trim=True), 556, 168)
    ca.paste_bottom_center(im, ca.get_dungeon_object("barrel_crates_mix", trim=True, scale=0.8), 554, 86)

    # ── 3. CENTER GRAND DWARVEN ROYAL HALL & TREASURY (Finished dressed-stone vaulted hall — ZERO raw ore/mining!) ──
    d = ImageDraw.Draw(im, "RGBA")
    carve_dressed_hall(592, 22, 810, 188, floor_col=(56, 60, 72), seed=31, radius=10)
    # Open grand Vault-Gate passage south at x=698..750
    d.rectangle([698, 172, 750, 206], fill=rgba((56, 60, 72)))
    # Open west tunnel entry from West Mine Cave & east entry onto the Subterranean Waterfall Bridge
    d.rectangle([580, 82, 604, 132], fill=rgba((56, 60, 72)))
    d.rectangle([800, 92, 814, 116], fill=rgba((56, 60, 72)))
    # Raised Carved Stone Vault Dais & Royal Gold Bullion Pedestal at North End!
    d.rounded_rectangle([684, 48, 764, 78], radius=4, fill=rgba(st["l"]), outline=rgba(OUTL), width=2)
    d.rectangle([690, 53, 758, 73], fill=rgba(st["b"]), outline=rgba(BRASS["b"]))
    # Neatly stacked finished gleaming gold bullion ingot pyramid on the Royal Dais (no raw rock ore!)
    for row_g, (gx0, gy_g, cnt_g) in enumerate([(712, 64, 4), (715, 59, 3), (718, 54, 2)]):
        for ig in range(cnt_g):
            ix = gx0 + ig * 6
            d.rectangle([ix, gy_g, ix + 5, gy_g + 4], fill=rgba((242, 194, 58)), outline=rgba(OUTL))
            d.line([(ix + 1, gy_g + 1), (ix + 4, gy_g + 1)], fill=rgba((255, 242, 152)))
    # Royal crimson & gold Dwarven carpet runner leading straight from Vault-Gate up to the Dais!
    d.rectangle([710, 74, 738, 196], fill=rgba((136, 42, 48)), outline=rgba(BRASS["b"]))
    d.line([(714, 76), (714, 194)], fill=rgba(BRASS["l"]))
    d.line([(734, 76), (734, 194)], fill=rgba(BRASS["l"]))
    # Ornate Crimson & Gold Dwarven Clan Tapestry Banners on the clean dressed-ashlar North wall!
    for bnx in (618, 724, 774):
        d.rectangle([bnx - 6, 25, bnx + 6, 39], fill=rgba((146, 38, 46)), outline=rgba(OUTL))
        d.polygon([(bnx - 6, 39), (bnx, 44), (bnx + 6, 39)], fill=rgba((146, 38, 46)), outline=rgba(OUTL))
        d.line([(bnx - 4, 27), (bnx + 4, 27)], fill=rgba(BRASS["l"]))
        d.rectangle([bnx - 2, 31, bnx + 2, 35], fill=rgba((246, 206, 78)))
    # 3D Standing Beveled Granite Treasury Pillars (with floor shadow, fluted shaft & carved brass-trimmed capital!)
    for px_c in (656, 688, 760, 792):
        for py_c in (66, 114, 158):
            if px_c in (688, 760) and py_c == 66:
                continue
            d.ellipse([px_c - 8, py_c + 4, px_c + 9, py_c + 12], fill=rgba((14, 16, 22), 140))
            d.rectangle([px_c - 6, py_c - 12, px_c + 6, py_c + 8], fill=rgba(st["b"]), outline=rgba(OUTL))
            d.line([(px_c - 4, py_c - 10), (px_c - 4, py_c + 6)], fill=rgba(st["hl"]), width=2)
            d.line([(px_c + 4, py_c - 10), (px_c + 4, py_c + 6)], fill=rgba(st["dd"]), width=2)
            d.rectangle([px_c - 7, py_c - 14, px_c + 7, py_c - 10], fill=rgba(st["hl"]), outline=rgba(OUTL))
            d.rectangle([px_c - 7, py_c + 5, px_c + 7, py_c + 9], fill=rgba(st["d"]), outline=rgba(OUTL))
            d.point((px_c, py_c - 12), fill=rgba(BRASS["l"]))
    # Floor shadows for twin live animated CraftPix Dungeon Standing Fire Braziers framing the royal carpet!
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([692, 114, 712, 124], fill=rgba((14, 16, 22), 145))
    d.ellipse([736, 114, 756, 124], fill=rgba((14, 16, 22), 145))
    # Mounted CraftPix Dungeon Dwarven shields on the north dressed-stone treasury wall!
    for sh_x in (664, 748):
        ca.paste_bottom_center(im, ca.get_dungeon_object("shield_a", trim=True), sh_x, 42)
    d = ImageDraw.Draw(im, "RGBA")
    draw_wall_lantern(d, 642, 33, (255, 232, 128))
    draw_wall_lantern(d, 694, 33, (255, 232, 128))
    draw_wall_lantern(d, 754, 33, (255, 232, 128))
    draw_wall_lantern(d, 792, 33, (255, 232, 128))
    # CraftPix Dungeon gilded treasury chests & overflowing gold piles (neatly clear of every stone pillar!)
    ca.paste_bottom_center(im, ca.get_dungeon_object("chest_open_gold", trim=True, scale=0.9), 700, 72)
    ca.paste_bottom_center(im, ca.get_dungeon_object("chest_open_gold", trim=True, scale=0.9), 748, 72)
    ca.paste_bottom_center(im, ca.get_dungeon_object("chest_gold_1", trim=True, scale=0.9), 614, 76)
    ca.paste_bottom_center(im, ca.get_dungeon_object("chest_closed", trim=True, scale=0.9), 638, 76)
    ca.paste_bottom_center(im, ca.get_dungeon_object("chest_gold_2", trim=True, scale=0.9), 778, 76)
    im = place(im, spr_table(36, 12, [("gold", 5, 2), ("gem", 17, 2), ("lantern", 27, 2)]), 604, 146)
    ca.paste_bottom_center(im, ca.get_dungeon_object("chest_gold_1", trim=True, scale=0.9), 778, 166)
    ca.paste_bottom_center(im, ca.get_dungeon_object("gold_pile_med", trim=True), 696, 94)
    ca.paste_bottom_center(im, ca.get_dungeon_object("gold_pile_med", trim=True), 752, 94)

    # ── 4. SUBTERRANEAN WATERFALL GORGE & CARVED DWARVEN STONE ARCH BRIDGE (BEHIND the live waterfall curtain!) ──
    # Aligned cleanly to the surface waterfall centerline (x=851 -> chasm x=816..886)!
    # Live translucent waterfall curtain renders at z=242 in KragdurScene.qml STRICTLY IN FRONT OF both
    # this detailed bridge (z=145) AND villagers walking across it (z=174)!
    d = ImageDraw.Draw(im, "RGBA")
    # Dark wet basalt canyon chasm & shadowed subterranean plunge walls behind the waterfall
    d.rectangle([816, 0, 886, 202], fill=rgba((16, 22, 32)), outline=rgba((12, 14, 20)), width=2)
    for cy_g in range(4, 198, 10):
        # Craggy wet dark-slate canyon side ledges framing the chasm
        d.rectangle([818, cy_g, 830 + (cy_g % 4), cy_g + 8], fill=rgba((28, 38, 52)), outline=rgba((14, 18, 26)))
        d.rectangle([872 - (cy_g % 4), cy_g, 884, cy_g + 8], fill=rgba((24, 34, 46)), outline=rgba((14, 18, 26)))
    # Deep shadowed watery gorge channel behind the live translucent waterfall veil
    d.rectangle([831, 0, 871, 202], fill=rgba((18, 54, 78)))
    d.rectangle([837, 0, 865, 202], fill=rgba((24, 74, 102)))

    # Master-Detailed Carved Dwarven Arched Granite Bridge (x=804..910, y=86..128)
    # 1) Arched stone underside & masonry keystone voussoirs curving into canyon abutments
    d.rectangle([806, 118, 908, 125], fill=rgba(st["dd"]), outline=rgba(OUTL))
    d.pieslice([826, 118, 888, 142], 180, 360, fill=rgba((14, 22, 34)), outline=rgba(OUTL))
    for vx_a in range(818, 898, 8):
        d.line([(vx_a, 119), (vx_a, 124)], fill=rgba(OUTL))
    # Keystone accent at center of arch underside
    d.rectangle([853, 117, 861, 124], fill=rgba(st["l"]), outline=rgba(OUTL))
    # 2) Beveled wet-granite flagstone bridge deck (y=93..114) with staggered stone paving & damp spray zone!
    d.rectangle([804, 93, 910, 114], fill=rgba(st["b"]), outline=rgba(OUTL))
    for row_i, by_f in enumerate(range(94, 113, 5)):
        off_f = 5 if (row_i % 2) else 0
        for bx_f in range(806 + off_f, 906, 10):
            wet = (832 <= bx_f <= 872)
            base_fc = shade(st["b"], 0.84 if wet else (1.06 if ((bx_f + by_f) % 3 == 0) else 0.96))
            if wet:
                base_fc = (max(0, base_fc[0] - 12), base_fc[1], min(255, base_fc[2] + 12))
            d.rectangle([bx_f, by_f, min(908, bx_f + 8), min(113, by_f + 4)], fill=rgba(base_fc), outline=rgba(st["mortar"]))
    # Subtle curb cast shadow just inside the North parapet
    d.rectangle([806, 93, 908, 96], fill=rgba((14, 18, 26), 115))
    # 3) Carved 3D North (y=86..93) & South (y=114..121) Dwarven Ashlar Parapet Railings!
    for py0_r, py1_r in [(86, 93), (114, 121)]:
        d.rectangle([804, py0_r, 910, py1_r], fill=rgba(st["d"]), outline=rgba(OUTL))
        d.line([(805, py0_r + 1), (909, py0_r + 1)], fill=rgba(st["hl"]))
        d.line([(805, py1_r - 1), (909, py1_r - 1)], fill=rgba(st["dd"]))
        for sx_r in range(816, 902, 10):
            d.line([(sx_r, py0_r + 1), (sx_r, py1_r - 1)], fill=rgba(st["mortar"]))
        # 5 Chunky Carved Dwarven Baluster Pillars with gold-bronze runic cap studs!
        for bpx in (812, 832, 856, 880, 900):
            d.rectangle([bpx - 4, py0_r - 2, bpx + 4, py1_r + 1], fill=rgba(st["l"]), outline=rgba(OUTL))
            d.line([(bpx - 3, py0_r - 1), (bpx + 3, py0_r - 1)], fill=rgba(st["hl"]))
            d.rectangle([bpx - 2, py0_r + 1, bpx + 2, py0_r + 3], fill=rgba(BRASS["b"]))
            d.point((bpx, py0_r + 1), fill=rgba(BRASS["l"]))
    # 4) Warm glowing brass Dwarven bridge lanterns perched on the two stone abutment piers!
    for blx in (812, 900):
        d.rectangle([blx - 2, 81, blx + 2, 87], fill=rgba(BRASS["b"]), outline=rgba(OUTL))
        d.rectangle([blx - 1, 82, blx + 1, 86], fill=rgba((255, 232, 128)))

    # ── 5. EAST NATURAL CRYSTAL GEODE CAVE & MASSIVE SWEEPING NE CRYSTAL SANCTUARY! ──
    # Underground lake & wooden bridge REMOVED! Pure rough-hewn organic basalt geode cave (ZERO brick walls!),
    # dropping cleanly down to y=184 now that home_01 moved inside the village, and sweeping organically into NE!
    east_cave_poly = [
        (916, 20), (1492, 20), (1514, 38), (1522, 152), (1524, 274),
        (1514, 340), (1486, 344), (1446, 294), (1402, 242), (1358, 206),
        (1308, 184), (1270, 184), (1268, 208), (1222, 208), (1220, 184),
        (1060, 184), (968, 182), (914, 166), (906, 126), (906, 36),
    ]
    im, _mc_e = carve_natural_cave(im, east_cave_poly, floor_col=(36, 38, 54), rock_tint=(54, 58, 78), seed=41)
    d = ImageDraw.Draw(im, "RGBA")
    # Textured tunnel join east of the Underground Waterfall Bridge abutment (909..922 -> keeps bridge posts 100% crisp!)
    for ty_e in range(93, 115, 2):
        for tx_e in range(909, 922, 2):
            c_e = shade((36, 38, 54), 0.92 if ((tx_e + ty_e) % 4 == 0) else 1.06)
            d.rectangle([tx_e, ty_e, tx_e + 1, ty_e + 1], fill=rgba(c_e))

    # Sparkling cyan & amethyst mineral seams & glowing crystal lanterns along the upper natural cave wall
    for vx, vy, cb, cl in [
        (942, 28, (82, 224, 244), (204, 254, 255)), (1026, 26, (72, 214, 236), (196, 250, 255)),
        (1118, 28, (186, 108, 244), (238, 198, 255)), (1204, 26, (82, 224, 244), (204, 254, 255)),
        (1302, 28, (186, 108, 244), (238, 198, 255)), (1396, 26, (82, 224, 244), (204, 254, 255)),
        (1468, 30, (186, 108, 244), (238, 198, 255)),
    ]:
        draw_vein_seam(d, vx, vy, cb, cl)
    draw_wall_lantern(d, 930, 38, (132, 244, 255))
    draw_wall_lantern(d, 1082, 36, (132, 244, 255))
    draw_wall_lantern(d, 1244, 34, (226, 168, 255))
    draw_wall_lantern(d, 1368, 36, (226, 168, 255))
    draw_wall_lantern(d, 1486, 148, (226, 168, 255))
    draw_wall_lantern(d, 1496, 258, (132, 244, 255))

    # DENSE, LUSH MULTI-CLUSTER CRYSTAL PATCHES — especially thick along the UPPER NORTH END of the map
    # and cascading naturally across the East Geode Cave & sweeping NE Sanctuary!
    crystal_patches = [
        # Upper north crystal reef wall (dense overlapping cyan & violet crystal beds along y=46..72!)
        (966,  52, (64, 212, 232),  (186, 250, 255), 5, 36, 11, 701),
        (1042, 50, (82, 224, 238),  (204, 254, 255), 5, 34, 10, 702),
        (1134, 52, (172, 92, 228),  (232, 184, 255), 5, 36, 11, 703),
        (1214, 54, (64, 212, 232),  (186, 250, 255), 4, 28, 10, 704),
        (1308, 52, (172, 92, 228),  (232, 184, 255), 5, 38, 12, 705),
        (1396, 52, (72, 218, 238),  (196, 252, 255), 5, 34, 11, 706),
        (1468, 58, (166, 86, 224),  (228, 178, 255), 5, 32, 14, 707),
        # Mid-cave crystal outcrops & floor beds (replacing the old underground lake with glowing crystal reefs!)
        (992,  134, (64, 212, 232), (186, 250, 255), 4, 30, 10, 708),
        (1108, 142, (172, 92, 228), (232, 184, 255), 4, 32, 10, 709),
        (1178, 118, (82, 224, 238), (204, 254, 255), 3, 22, 8,  710),
        (1352, 124, (172, 92, 228), (232, 184, 255), 3, 24, 8,  711),
        # Cascading sweeping NE Corner Crystal Sanctuary reefs!
        (1476, 134, (72, 218, 238), (196, 252, 255), 4, 26, 14, 712),
        (1426, 186, (172, 92, 228), (232, 184, 255), 4, 26, 12, 713),
        (1478, 232, (166, 86, 224), (228, 178, 255), 4, 24, 14, 714),
        (1494, 294, (64, 212, 232), (186, 250, 255), 4, 22, 14, 715),
    ]
    for cx_p, cy_p, cm_p, cl_p, cnt_p, sx_p, sy_p, sd_p in crystal_patches:
        im = paint_crystal_patch(im, cx_p, cy_p, cm_p, cl_p, count=cnt_p, spread_x=sx_p, spread_y=sy_p, seed=sd_p)

    # Crystal miner workbenches, glowing crystal wheelbarrows, pickaxe rack, mineral puddles & stalagmites!
    d = ImageDraw.Draw(im, "RGBA")
    draw_cave_puddle(d, 1020, 152, 16, 6)
    draw_cave_puddle(d, 1344, 156, 13, 5)
    for bx_e, by_e, br_e in [(934, 152, 7), (1142, 92, 6), (1216, 154, 6), (1382, 148, 7), (1442, 266, 7), (1502, 198, 6)]:
        draw_cave_boulder(d, bx_e, by_e, br_e, (52, 56, 76))
    draw_wheelbarrow(d, 1110, 96, (96, 224, 242))
    draw_wheelbarrow(d, 1364, 92, (188, 112, 242))
    draw_tool_rack(d, 1234, 78)
    # Floor shadow for live animated CraftPix Dungeon brazier at (1272, 164)
    d.ellipse([1262, 152, 1282, 162], fill=rgba((14, 16, 22), 145))
    im = place(im, spr_table(38, 12, [("gem", 4, 2), ("gem", 15, 2), ("lantern", 26, 2)]), 1044, 104)
    ca.paste_bottom_center(im, ca.get_dungeon_object("crates_pair", trim=True, scale=0.8), 1098, 122)
    im = place(im, spr_table(38, 12, [("gem", 4, 2), ("gem", 15, 2), ("lantern", 26, 2)]), 1284, 124)
    ca.paste_bottom_center(im, ca.get_dungeon_object("chest_gold_1", trim=True, scale=0.85), 1344, 140)
    ca.paste_bottom_center(im, ca.get_dungeon_object("sacks_cluster_a", trim=True), 1442, 236)

    # Mask strictly inside `cliff_mask` (keeping open portal throats, west rail exit & foreground silhouettes clear!)
    im_arr = np.asarray(im, dtype=np.uint8).copy()
    keep_mask = cliff_mask.copy()
    keep_mask[90:138, 0:18] = True  # Keep West-Edge Rail Exit Tunnel cleanly open!
    fg_mask_im = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(fg_mask_im)
    # Millhouse silhouette (shifted +54px: body 889..957, 174..232; chimney 944..958, 147..176; roof peak 923, 148)
    md.rectangle([889, 174, 957, 232], fill=255)
    md.rectangle([944, 147, 958, 176], fill=255)
    md.polygon([(883, 177), (923, 148), (963, 177)], fill=255)
    md.rectangle([921, 145, 926, 152], fill=255)
    # NW Basalt Runic Brazier & Windlass Hoist shifted (+76, +54) cleanly east of the enlarged NW mountain shoulder!
    # Original Brazier (46..84, 130..194) -> +76, +54 -> (122..160, 184..248)
    # Original Hoist (78..154, 104..200) -> +76, +54 -> (154..230, 158..254)
    md.polygon([(122, 248), (126, 215), (141, 188), (156, 215), (160, 248)], fill=255)
    md.polygon([(164, 176), (192, 156), (220, 176), (230, 256), (156, 256)], fill=255)
    keep_mask[np.asarray(fg_mask_im) > 0] = False
    # Allow the 4 mine portal transition throats to blend cleanly down to y=206
    for px0, px1 in [(236, 272), (316, 356), (696, 752), (1218, 1272)]:
        keep_mask[166:206, px0:px1] = True
    im_arr[~keep_mask, 3] = 0
    return Image.fromarray(im_arr)


# --------------------------------------------------------------------------
# 6. Master-Detailed Northside Mines, Vault-Gate, Windlass Hoist & Crystal Cavern
# --------------------------------------------------------------------------
def _build_craggy_mine_mound(w, h, st, moss_cols, seed=600, crystal_tint=None):
    """Builds a hand-sculpted Bayer-dithered rocky cliff mound (Under-Canopy craft!)
    so every mine portal & cavern merges organically into living mountain rock!"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cn = value_noise(w, h, 7, seed=seed)
    cg = value_noise(w, h, 3, seed=seed + 19)
    rock_ramp = [st["o"], st["mortar"], st["dd"], st["d"], st["b"], st["l"], st["hl"]]
    moss_ramp = [shade(moss_cols[0], 0.75), moss_cols[0], moss_cols[1], moss_cols[2]]
    mask = np.zeros((h, w), dtype=bool)
    cmx, cmy = w * 0.5, h * 0.64
    rx, ry = w * 0.45, h * 0.56
    for y in range(2, h - 2):
        for x in range(2, w - 2):
            dx = (x - cmx) / rx
            dy = (y - cmy) / ry
            ang = math.atan2(dy, dx)
            crag = 0.09 * math.sin(ang * 5.0 + seed * 0.1) + 0.06 * math.cos(ang * 9.0) + (cn[y, x] - 0.5) * 0.18
            r2 = dx * dx + dy * dy
            if r2 > (1.0 + crag) ** 2 or y > h - 4:
                continue
            mask[y, x] = True
            nz = math.sqrt(max(0.03, 1.0 - min(0.97, r2)))
            lit = max(0.0, dx * -0.52 + dy * -0.58 + nz * 0.64) + (cn[y, x] - 0.5) * 0.28 + (cg[y, x] - 0.5) * 0.14
            if (y + int(cn[y, x] * 5)) % 8 == 0 and dy > -0.25:
                lit -= 0.24
            lit = max(0.0, min(0.999, lit))
            is_moss = (dy < -0.26 + 0.16 * math.sin(x * 0.22 + seed) + (cn[y, x] - 0.5) * 0.24)
            ramp = moss_ramp if is_moss else rock_ramp
            sc = lit * (len(ramp) - 1)
            lo = int(sc)
            bt = BAYER4[y & 3, x & 3]
            col = ramp[min(len(ramp) - 1, lo + (1 if (sc - lo) > bt else 0))]
            if crystal_tint is not None and not is_moss and cg[y, x] > 0.84 and dy > -0.15:
                col = crystal_tint
            px[x, y] = (int(col[0]), int(col[1]), int(col[2]), 255)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if not mask[y, x] and (mask[y - 1, x] or mask[y + 1, x] or mask[y, x - 1] or mask[y, x + 1]):
                px[x, y] = rgba(st["o"])
    return im


def draw_northside_mines(ground, depth, th):
    st = th["stone"]
    moss_cols = th["moss"]
    DY_M = 54
    # Draw Section A (NW Hoist & Runic Brazier) onto a clean overlay shifted (+14, +54) so it nestles
    # organically into the sweeping NW mountain cove, and Sections B/D/E shifted (0, +54)!
    layer_a = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer_a, "RGBA")

    # ── A. NW DEEP-SHAFT TIMBER WINDLASS HOIST & CARVED BASALT RUNIC BRAZIER ──
    # 1. Irregular beveled granite shaft coping stones + mossy cracks + receding wooden cribbing rings!
    cx_s, cy_s = 116, 173
    # Soft circular ground shadow & gravel apron around shaft collar
    d.ellipse([78, 146, 154, 200], fill=rgba((42, 48, 42), 140))
    d.ellipse([82, 149, 150, 197], fill=rgba(st["dd"]), outline=rgba(OUTL), width=2)
    # 16 individually beveled radial coping blocks around the shaft rim
    for i_st in range(16):
        a0 = math.radians(i_st * 22.5)
        a1 = math.radians((i_st + 1) * 22.5)
        p_out0 = (cx_s + int(math.cos(a0) * 32), cy_s + int(math.sin(a0) * 22))
        p_out1 = (cx_s + int(math.cos(a1) * 32), cy_s + int(math.sin(a1) * 22))
        p_in1 = (cx_s + int(math.cos(a1) * 21), cy_s + int(math.sin(a1) * 14))
        p_in0 = (cx_s + int(math.cos(a0) * 21), cy_s + int(math.sin(a0) * 14))
        # Sunlit top-left coping blocks brighter, bottom-right blocks shaded!
        ang_mid = (a0 + a1) * 0.5
        sun = -math.cos(ang_mid) * 0.5 - math.sin(ang_mid) * 0.5
        bcol = st["hl"] if sun > 0.35 else (st["l"] if sun > -0.1 else (st["b"] if sun > -0.45 else st["d"]))
        d.polygon([p_out0, p_out1, p_in1, p_in0], fill=rgba(bcol), outline=rgba(st["mortar"]))
    # Tiny moss tufts tucked into coping stone joints
    for mx_s, my_s in [(88, 166), (104, 192), (138, 186), (144, 164)]:
        d.rectangle([mx_s, my_s, mx_s + 2, my_s + 1], fill=rgba(moss_cols[1]))
    # Deep mine shaft interior with receding timber cribbing rings & vertical ladder vanishing down!
    d.ellipse([95, 159, 137, 187], fill=rgba((30, 26, 30)), outline=rgba(OUTL), width=2)
    d.ellipse([97, 162, 135, 186], fill=rgba((52, 36, 28)), outline=rgba(WOOD["o"]))   # Timber cribbing ring 1
    d.ellipse([99, 164, 133, 185], fill=rgba((20, 18, 24)), outline=rgba(OUTL))
    d.ellipse([102, 168, 130, 184], fill=rgba((34, 24, 20)), outline=rgba(WOOD["o"]))  # Timber cribbing ring 2
    d.ellipse([104, 170, 128, 183], fill=rgba((8, 9, 14)))                             # Pitch-black deep shaft abyss
    # Wooden access ladder descending into right edge of shaft
    for lx_l in (125, 130):
        d.line([(lx_l, 163), (lx_l - 2, 179)], fill=rgba(WOOD["d"]), width=1)
    for ly_l in (166, 170, 174):
        d.line([(125, ly_l), (130, ly_l)], fill=rgba(WOOD["l"]), width=1)

    # 2. Crafted Wood-Grained A-Frame Windlass with Pitched Slate Canopy, Iron Gear, Crank & Brimming Ore Bucket!
    # Rear diagonal timber braces
    d.line([(92, 172), (103, 120)], fill=rgba(WOOD["o"]), width=6)
    d.line([(92, 172), (103, 120)], fill=rgba(WOOD["d"]), width=3)
    d.line([(140, 172), (129, 120)], fill=rgba(WOOD["o"]), width=6)
    d.line([(140, 172), (129, 120)], fill=rgba(WOOD["d"]), width=3)
    # Front tapered heavy oak A-frame legs with grain highlights & stone foot-sockets
    for (ax0, ay0, ax1, ay1) in [(89, 177, 100, 118), (143, 177, 132, 118)]:
        d.line([(ax0, ay0), (ax1, ay1)], fill=rgba(WOOD["o"]), width=7)
        d.line([(ax0, ay0), (ax1, ay1)], fill=rgba(WOOD["b"]), width=4)
        d.line([(ax0 - 1, ay0), (ax1 - 1, ay1)], fill=rgba(WOOD["hl"]), width=1)
        d.rectangle([ax0 - 3, ay0 - 2, ax0 + 3, ay0 + 2], fill=rgba(st["d"]), outline=rgba(OUTL))
    # Cross-brace timber beam + bolted iron corner brackets
    d.rectangle([94, 144, 138, 149], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.line([(95, 145), (137, 145)], fill=rgba(WOOD["hl"]))
    for gx_b in (95, 133):
        d.rectangle([gx_b, 143, gx_b + 4, 150], fill=rgba(st["dd"]), outline=rgba(OUTL))
        d.point((gx_b + 2, 145), fill=rgba(BRASS["l"]))
    # Finely wound hemp-rope windlass drum + spoked iron ratchet gear + S-curved hand crank!
    d.line([(98, 131), (135, 131)], fill=rgba(st["dd"]), width=3)  # Iron axle rod
    d.rounded_rectangle([104, 124, 127, 138], radius=2, fill=rgba((186, 148, 92)), outline=rgba(OUTL))
    for rx_r in range(106, 126, 2):
        d.line([(rx_r, 125), (rx_r, 137)], fill=rgba((142, 106, 60) if (rx_r % 4 == 0) else (216, 182, 122)))
    # Spoked iron ratchet wheel on right side of drum + curved wooden-grip crank handle
    d.ellipse([126, 125, 134, 137], fill=rgba(st["d"]), outline=rgba(OUTL))
    d.ellipse([128, 128, 132, 134], fill=rgba(st["hl"]))
    d.line([(134, 131), (141, 131), (141, 123)], fill=rgba(st["l"]), width=2)
    d.rectangle([140, 120, 145, 124], fill=rgba(WOOD["hl"]), outline=rgba(OUTL))
    # Pitched mini slate-shingle weather canopy roof over the windlass drum (non-blocky & authentic!)
    d.polygon([(88, 122), (116, 104), (144, 122)], fill=rgba(ROOF_SLATE[0]), outline=rgba(OUTL), width=2)
    d.polygon([(91, 121), (116, 106), (116, 121)], fill=rgba(ROOF_SLATE[2]))
    for r_y, r_hw in [(117, 22), (112, 14)]:
        d.line([(116 - r_hw, r_y), (116 + r_hw, r_y)], fill=rgba(OUTL))
        d.line([(116 - r_hw + 1, r_y - 1), (116, r_y - 1)], fill=rgba(ROOF_SLATE[3]))
    d.line([(90, 121), (142, 121)], fill=rgba(WOOD["hl"]), width=2)
    # Taut braided rope descending to a tapered iron-banded oak ore bucket brimming with gold & iron ore!
    d.line([(116, 138), (116, 152)], fill=rgba((214, 184, 126)), width=2)
    d.line([(115, 138), (115, 152)], fill=rgba((136, 98, 56)), width=1)
    # Iron bail handle arch above bucket
    d.arc([107, 148, 125, 160], 180, 360, fill=rgba(st["hl"]), width=2)
    # Tapered stave-built wooden ore bucket with 2 riveted iron hoops
    d.polygon([(106, 155), (126, 155), (123, 170), (109, 170)], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    for sx_b in (110, 114, 118, 122):
        d.line([(sx_b, 156), (sx_b, 169)], fill=rgba(WOOD["d"]))
    d.line([(107, 158), (125, 158)], fill=rgba(st["dd"]), width=2)
    d.line([(108, 166), (124, 166)], fill=rgba(st["dd"]), width=2)
    d.point((111, 158), fill=rgba(st["hl"]))
    d.point((121, 158), fill=rgba(st["hl"]))
    # Faceted ore chunks (gold, silver-iron, quartz) heaped overflowing in the bucket!
    for ox_b, oy_b, oc_b in [
        (110, 152, (164, 176, 194)), (114, 150, (242, 196, 68)),
        (118, 151, (186, 198, 214)), (113, 153, (216, 128, 62)), (119, 153, (246, 212, 92)),
    ]:
        d.rectangle([ox_b, oy_b, ox_b + 3, oy_b + 2], fill=rgba(oc_b), outline=rgba(OUTL))
        d.point((ox_b, oy_b), fill=rgba(shade(oc_b, 1.28)))
    # Leaning Dwarven pickaxe beside the shaft collar
    d.line([(146, 168), (154, 182)], fill=rgba(WOOD["b"]), width=2)
    d.arc([142, 164, 152, 172], 190, 350, fill=rgba(st["hl"]), width=2)

    # 3. Hand-Crafted Weathered Granite Runic Brazier (replaces flat grey trapezoid & 4 orange squares!)
    braz = Image.new("RGBA", (42, 54), (0, 0, 0, 0))
    bpx = braz.load()
    _brng = random.Random(2370)
    S_DD, S_D, S_M, S_L = kps.STONE
    I_DD, I_D, I_M, I_L = kps.IRON
    # Stepped weathered stone plinth & tapered masonry pillar
    for y in range(20, 48):
        hw = 17 if y >= 43 else (14 if y >= 24 else 16)
        for x in range(21 - hw, 21 + hw):
            if y in (24, 31, 38, 43) or (y >= 24 and (x + (y // 7) * 5) % 11 == 0):
                bpx[x, y] = S_DD
            else:
                c = S_L if x < 14 else (S_M if x < 28 else S_D)
                if _brng.random() < 0.14:
                    c = S_D
                bpx[x, y] = c
    # Subtle chiseled recessed dwarven rune inlaid with tarnished gold
    for ry in range(28, 40):
        bpx[20, ry] = S_DD; bpx[21, ry] = kps.GOLD[2]
    for dx in (1, 2, 3):
        bpx[21 - dx, 33 - dx] = kps.GOLD[2]; bpx[21 + dx, 33 - dx] = kps.GOLD[1]
        bpx[21 - dx, 35 + dx] = kps.GOLD[1]; bpx[21 + dx, 35 + dx] = kps.GOLD[0]
    # Riveted wrought-iron fire bowl
    for y in range(12, 21):
        hw = int(14 - (y - 12) * 0.45)
        for x in range(21 - hw, 21 + hw):
            bpx[x, y] = I_L if x < 14 else (I_M if x < 26 else I_D)
    for rx in (11, 17, 23, 29):
        bpx[rx, 15] = I_L; bpx[rx, 16] = I_DD
    # Dithered glowing ember coal heap
    for y in range(8, 15):
        for x in range(9, 33):
            dist = math.hypot((x - 20.5) / 12.0, (y - 11.5) / 3.6)
            if dist <= 1.0:
                if dist < 0.45:
                    bpx[x, y] = (246, 178, 62, 255) if (x + y) % 2 == 0 else (228, 102, 30, 255)
                elif dist < 0.78:
                    bpx[x, y] = (188, 64, 24, 255) if _brng.random() < 0.65 else (92, 34, 22, 255)
                else:
                    bpx[x, y] = (48, 32, 28, 255)
    braz = kps.material_outline(braz, kps.OUT_COOL, 0.44)
    layer_a.alpha_composite(braz, (44, 144))
    ca.paste_bottom_center(layer_a, ca.get_dungeon_object("barrel_crate_sack", trim=True, scale=0.85), 44, 206)
    ca.paste_bottom_center(layer_a, ca.get_dungeon_object("sacks_cluster_a", trim=True, scale=0.85), 148, 198)
    _composite_clipped(ground, layer_a, 76, DY_M)
    # Reconsidered 3D Depth: Y-sort tall NW Basalt Brazier (base_y=248) & NW Windlass Hoist A-frame/canopy (base_y=244)!
    depth.add_sprite(layer_a.crop((44, 128, 86, 196)), 44 + 76, 128 + DY_M, base_y=248, channel="world", snow=False)
    depth.add_sprite(layer_a.crop((86, 102, 148, 168)), 86 + 76, 102 + DY_M, base_y=244, channel="world", snow=False)

    # ── B. WEST TWIN IRON & COAL MINE ADITS (Deeply Carved Granite Cliff Portals + Weathered Timber Bents + Warm Lantern Glow!) ──
    layer_b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for idx_m, (mx, mw) in enumerate([(254, 44), (336, 52)]):
        my = 96
        hw = mw // 2
        # 1. Sculpted Bayer-dithered mossy rock hillock + heavier overhanging granite brow anchoring portal into cliff!
        mound_w, mound_h = mw + 54, 86
        mound = _build_craggy_mine_mound(mound_w, mound_h, st, moss_cols, seed=610 + idx_m * 37)
        layer_b.alpha_composite(mound, (mx - mound_w // 2, my - 24))
        d = ImageDraw.Draw(layer_b, "RGBA")

        # 2. Deep ambient-occlusion cliff-seam shadow & spilled coal/iron scree apron
        d.ellipse([mx - hw - 14, my + 46, mx + hw + 14, my + 63], fill=rgba((28, 26, 30), 155))
        d.ellipse([mx - hw - 10, my + 48, mx + hw + 10, my + 60], fill=rgba((48, 45, 44), 195))
        # Scattered crushed ore / coal scree pebbles spilling from mine mouth
        scr_rnd = random.Random(901 + idx_m * 29)
        for _ in range(22):
            sx_s = mx + scr_rnd.randint(-hw - 9, hw + 9)
            sy_s = my + scr_rnd.randint(50, 60)
            sc_c = (32, 34, 40) if idx_m == 1 else (74, 66, 62)
            d.rectangle([sx_s, sy_s, sx_s + 1, sy_s + 1], fill=rgba(sc_c, 220))
            if scr_rnd.random() < 0.35:
                d.point((sx_s, sy_s), fill=rgba((148, 138, 128), 210))

        # 2b. Flanking dry-stone retaining cheek-walls anchoring timber frame into raw mountain rock
        for side_s in (-1, 1):
            wx0 = (mx - hw - 12) if side_s < 0 else (mx + hw + 3)
            for row_i, wy_r in enumerate(range(my + 20, my + 54, 6)):
                bw = 9 if (row_i % 2 == 0) else 7
                bx0 = wx0 + (0 if side_s < 0 else (9 - bw))
                col_r = st["d"] if (row_i % 2 == 0) else st["b"]
                d.rectangle([bx0, wy_r, bx0 + bw, wy_r + 5], fill=rgba(col_r), outline=rgba(OUTL))
                d.line([(bx0 + 1, wy_r + 1), (bx0 + bw - 1, wy_r + 1)], fill=rgba(st["l"]))

        # 3. Vaulted dark tunnel opening with 3 receding stepped timber arch ribs & deep rock overhang shadow!
        d.pieslice([mx - hw - 2, my + 4, mx + hw + 2, my + 54], 180, 360, fill=rgba((22, 18, 24)), outline=rgba(OUTL))
        d.rectangle([mx - hw - 2, my + 29, mx + hw + 2, my + 55], fill=rgba((22, 18, 24)))
        # Inner receding timber rib 1
        d.pieslice([mx - hw + 4, my + 11, mx + hw - 4, my + 52], 180, 360, fill=rgba((15, 13, 18)), outline=rgba(WOOD["dd"]), width=2)
        d.rectangle([mx - hw + 4, my + 31, mx + hw - 4, my + 54], fill=rgba((15, 13, 18)))
        d.line([(mx - hw + 4, my + 30), (mx - hw + 4, my + 53)], fill=rgba(WOOD["dd"]), width=2)
        d.line([(mx + hw - 4, my + 30), (mx + hw - 4, my + 53)], fill=rgba(WOOD["dd"]), width=2)
        # Inner receding timber rib 2 -> pitch-black mine depth
        d.pieslice([mx - hw + 9, my + 18, mx + hw - 9, my + 50], 180, 360, fill=rgba((7, 7, 11)), outline=rgba((38, 26, 20)))
        d.rectangle([mx - hw + 9, my + 34, mx + hw - 9, my + 52], fill=rgba((7, 7, 11)))
        # Packed-gravel tunnel floor threshold with opaque warm-lit gravel center
        d.rectangle([mx - hw + 2, my + 48, mx + hw - 2, my + 55], fill=rgba((58, 52, 48)))
        d.ellipse([mx - 10, my + 48, mx + 10, my + 55], fill=rgba((86, 70, 52)))

        # 4. Heavy hand-beveled oak portal uprights, stacked cross-beam header, iron gusset plates & spare pit-props!
        for side_s, px_post in [(-1, mx - hw - 4), (1, mx + hw - 2)]:
            # Cast shadow behind timber post
            d.rectangle([px_post + (2 if side_s > 0 else -2), my + 12, px_post + 6 + (2 if side_s > 0 else -2), my + 56], fill=rgba((16, 14, 18), 110))
            d.rectangle([px_post, my + 10, px_post + 6, my + 55], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
            d.line([(px_post + 1, my + 11), (px_post + 1, my + 54)], fill=rgba(WOOD["hl"]))
            d.line([(px_post + 3, my + 11), (px_post + 3, my + 54)], fill=rgba(WOOD["d"]))
            d.line([(px_post + 5, my + 11), (px_post + 5, my + 54)], fill=rgba(WOOD["dd"]))
            # Wood grain knots & horizontal weathering notches
            for gy_k in (my + 18, my + 27, my + 44):
                d.line([(px_post + 1, gy_k), (px_post + 4, gy_k)], fill=rgba(WOOD["dd"]))
            # Riveted iron binding collars (top & mid)
            for cy_i in (my + 15, my + 35):
                d.rectangle([px_post - 1, cy_i, px_post + 7, cy_i + 4], fill=rgba((52, 58, 68)), outline=rgba(OUTL))
                d.point((px_post + 1, cy_i + 1), fill=rgba(st["hl"]))
                d.point((px_post + 5, cy_i + 1), fill=rgba(st["hl"]))
        # Heavy squared oak cap-beam + angled roof-beam overhang (replaces flat cartoon horseshoe!)
        d.rectangle([mx - hw - 9, my + 4, mx + hw + 9, my + 12], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
        d.line([(mx - hw - 8, my + 5), (mx + hw + 8, my + 5)], fill=rgba(WOOD["hl"]))
        d.line([(mx - hw - 8, my + 10), (mx + hw + 8, my + 10)], fill=rgba(WOOD["dd"]))
        # Overhanging rocky cliff ledges resting directly on top of the timber cap-beam (true integration!)
        for rx_o, ry_o, rw_o, rh_o in [
            (mx - hw - 7, my - 2, 16, 7), (mx - 6, my - 4, 18, 9), (mx + hw - 7, my - 1, 15, 7)
        ]:
            d.rectangle([rx_o, ry_o, rx_o + rw_o, ry_o + rh_o], fill=rgba(st["d"]), outline=rgba(OUTL))
            d.line([(rx_o + 1, ry_o + 1), (rx_o + rw_o - 2, ry_o + 1)], fill=rgba(st["l"]))
            d.line([(rx_o + 1, ry_o + rh_o - 1), (rx_o + rw_o - 1, ry_o + rh_o - 1)], fill=rgba(st["dd"]))
        # Bolted iron corner gusset plates + diagonal knee-braces
        d.polygon([(mx - hw + 2, my + 12), (mx - hw + 12, my + 12), (mx - hw + 2, my + 22)], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
        d.polygon([(mx + hw - 2, my + 12), (mx + hw - 12, my + 12), (mx + hw - 2, my + 22)], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
        for gx_b in (mx - hw - 4, mx + hw - 2):
            d.rectangle([gx_b, my + 5, gx_b + 6, my + 11], fill=rgba((54, 60, 70)), outline=rgba(OUTL))
            d.point((gx_b + 2, my + 7), fill=rgba(st["hl"]))
            d.point((gx_b + 4, my + 9), fill=rgba(st["hl"]))
        # Small iron-trimmed mine placard (ore grade: Iron / Coal) mounted on top beam
        d.rectangle([mx - 9, my + 3, mx + 9, my + 10], fill=rgba((46, 36, 30)), outline=rgba(OUTL))
        d.line([(mx - 7, my + 6), (mx + 7, my + 6)], fill=rgba(BRASS["l"] if idx_m == 0 else (186, 198, 212)))
        # Hanging brass mine-lantern beneath center of lintel (soft amber glow composited cleanly below!)
        d.line([(mx, my + 10), (mx, my + 14)], fill=rgba(OUTL))
        d.rectangle([mx - 3, my + 14, mx + 3, my + 21], fill=rgba(BRASS["b"]), outline=rgba(OUTL))
        d.rectangle([mx - 2, my + 15, mx + 2, my + 19], fill=rgba((255, 244, 152)))
        d.point((mx, my + 16), fill=rgba((255, 255, 236)))
        # Hanging alpine moss clusters clinging to rock overhang & base stones
        for vx_m, vy_m in [(mx - hw - 6, my + 4), (mx + hw + 4, my + 5), (mx - hw - 10, my + 50), (mx + hw + 8, my + 51)]:
            d.rectangle([vx_m - 3, vy_m - 1, vx_m + 3, vy_m + 2], fill=rgba(moss_cols[1]), outline=rgba(moss_cols[0]))
            d.point((vx_m - 1, vy_m - 1), fill=rgba(moss_cols[2]))
            d.point((vx_m + 1, vy_m), fill=rgba(moss_cols[2]))

    # Smooth Frenet-normal curved minecart railroad (constant parallel steel gauge + perpendicular oak ties!)
    def _sample_track(p_start, p_curve0, p_ctrl, p_curve1, p_end=None):
        pts = []
        # Straight exit segment from inside tunnel
        n_s = max(4, int(math.hypot(p_curve0[0] - p_start[0], p_curve0[1] - p_start[1]) / 2.0))
        for i in range(n_s):
            t = i / float(n_s)
            pts.append((p_start[0] + (p_curve0[0] - p_start[0]) * t, p_start[1] + (p_curve0[1] - p_start[1]) * t))
        # Smooth quadratic Bezier bend
        n_c = 36
        for i in range(n_c + 1):
            t = i / float(n_c)
            u = 1.0 - t
            bx = u * u * p_curve0[0] + 2 * u * t * p_ctrl[0] + t * t * p_curve1[0]
            by = u * u * p_curve0[1] + 2 * u * t * p_ctrl[1] + t * t * p_curve1[1]
            pts.append((bx, by))
        # Optional straight run east under the gantry
        if p_end is not None:
            n_e = max(6, int(math.hypot(p_end[0] - p_curve1[0], p_end[1] - p_curve1[1]) / 3.0))
            for i in range(1, n_e + 1):
                t = i / float(n_e)
                pts.append((p_curve1[0] + (p_end[0] - p_curve1[0]) * t, p_curve1[1] + (p_end[1] - p_curve1[1]) * t))
        return pts

    def _draw_curved_rail(pts):
        # Compute per-vertex smooth unit normals perpendicular to track tangent
        normals = []
        for i in range(len(pts)):
            p_prev = pts[max(0, i - 1)]
            p_next = pts[min(len(pts) - 1, i + 1)]
            tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
            ln = max(1e-5, math.hypot(tx, ty))
            normals.append((-ty / ln, tx / ln))
        # 1. Subtle compacted gravel ballast bed under track
        for i in range(len(pts) - 1):
            d.line([(int(pts[i][0]), int(pts[i][1])), (int(pts[i + 1][0]), int(pts[i + 1][1]))], fill=rgba((52, 54, 58), 110), width=12)
        # 2. Perpendicular oak railroad crossties spaced evenly by arc length (~6.5px)
        acc = 0.0
        next_tie = 3.0
        for i in range(1, len(pts)):
            acc += math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
            if acc >= next_tie:
                next_tie += 6.5
                px_t, py_t = pts[i]
                nx, ny = normals[i]
                p0 = (int(round(px_t - nx * 5.8)), int(round(py_t - ny * 5.8)))
                p1 = (int(round(px_t + nx * 5.8)), int(round(py_t + ny * 5.8)))
                d.line([p0, p1], fill=rgba(WOOD["o"]), width=4)
                d.line([p0, p1], fill=rgba(WOOD["b"]), width=2)
        # 3. Parallel iron rails (exact constant +/- 3.0px gauge around the entire curve!)
        for side_r in (-3.1, 3.1):
            r_sh = [(int(round(pts[i][0] + normals[i][0] * side_r)), int(round(pts[i][1] + normals[i][1] * side_r + 1))) for i in range(len(pts))]
            r_top = [(int(round(pts[i][0] + normals[i][0] * side_r)), int(round(pts[i][1] + normals[i][1] * side_r))) for i in range(len(pts))]
            d.line(r_sh, fill=rgba((42, 48, 58)), width=2)
            d.line(r_top, fill=rgba((184, 196, 214)), width=1)

    # Branch line from Adit 2 drawn first so Main line from Adit 1 cleanly overlays the turnout switch!
    branch_pts = _sample_track((336, 144), (336, 156), (336, 190), (404, 190))
    main_pts = _sample_track((254, 144), (254, 158), (254, 190), (316, 190), (570, 190))
    _draw_curved_rail(branch_pts)
    _draw_curved_rail(main_pts)
    # CraftPix Dungeon rail-switch lever, barrels & mining crates beside the West Twin Adits!
    ca.paste_bottom_center(layer_b, ca.get_dungeon_door("lever_right", trim=True), 374, 178)
    ca.paste_bottom_center(layer_b, ca.get_dungeon_object("barrel_crates_mix", trim=True, scale=0.8), 392, 166)
    ca.paste_bottom_center(layer_b, ca.get_dungeon_object("sacks_cluster_b", trim=True, scale=0.8), 214, 164)
    layer_b = place(layer_b, spr_ore_mound(32, 18), 282, 154)
    _composite_clipped(ground, layer_b, 0, DY_M)
    # Reconsidered 3D Depth: Y-sort West Adit 1 & 2 overhead timber lintels & lanterns (base_y=208) so miners walk UNDER!
    depth.add_sprite(layer_b.crop((220, 86, 374, 134)), 220, 86 + DY_M, base_y=208, channel="world", snow=False)

    # ── C. ELEVATED TIMBER ORE-LOADING GANTRY (Y-SORTED ABOVE THE MINECART SO CART PASSES UNDERNEATH!) ──
    sh_g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh_g).rectangle([422, 176 + DY_M, 570, 204 + DY_M], fill=(12, 18, 22, 118))
    ground = Image.alpha_composite(ground, sh_g)
    d = ImageDraw.Draw(ground, "RGBA")
    for px_r in (426, 472, 518, 560):
        d.rectangle([px_r, 172 + DY_M, px_r + 5, 185 + DY_M], fill=rgba(WOOD["dd"]), outline=rgba(OUTL))

    with depth.capture_region(414, 126 + DY_M, 576, 208 + DY_M, base_y=206 + DY_M, snow=True) as (gim, od):
        for px_f in (426, 472, 518, 560):
            od.rectangle([px_f, 176 + DY_M, px_f + 5, 206 + DY_M], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
            od.line([(px_f + 1, 177 + DY_M), (px_f + 1, 205 + DY_M)], fill=rgba(WOOD["hl"]))
        for px_f in (426, 472, 518):
            od.line([(px_f + 5, 183 + DY_M), (px_f + 13, 176 + DY_M)], fill=rgba(WOOD["d"]), width=2)
            od.line([(px_f + 46, 183 + DY_M), (px_f + 38, 176 + DY_M)], fill=rgba(WOOD["d"]), width=2)
        od.line([(548, 176 + DY_M), (548, 205 + DY_M)], fill=rgba(WOOD["d"]), width=2)
        od.line([(556, 176 + DY_M), (556, 205 + DY_M)], fill=rgba(WOOD["d"]), width=2)
        for ly in range(180 + DY_M, 204 + DY_M, 5):
            od.line([(548, ly), (556, ly)], fill=rgba(WOOD["l"]), width=1)
        od.rectangle([418, 142 + DY_M, 568, 177 + DY_M], fill=rgba(WOOD["b"]), outline=rgba(OUTL), width=2)
        for gx in range(424, 566, 7):
            od.line([(gx, 144 + DY_M), (gx, 175 + DY_M)], fill=rgba(WOOD["d"]))
            od.point((gx + 2, 147 + DY_M), fill=rgba(WOOD["dd"]))
            od.point((gx + 2, 172 + DY_M), fill=rgba(WOOD["dd"]))
        od.line([(420, 144 + DY_M), (566, 144 + DY_M)], fill=rgba(WOOD["hl"]))
        od.line([(420, 175 + DY_M), (566, 175 + DY_M)], fill=rgba(WOOD["dd"]))
        od.rectangle([418, 136 + DY_M, 568, 142 + DY_M], fill=rgba(WOOD["l"]), outline=rgba(OUTL))
        for cx_h in (454, 524):
            od.rectangle([cx_h - 12, 166 + DY_M, cx_h + 12, 176 + DY_M], fill=rgba(st["dd"]), outline=rgba(OUTL))
            od.line([(cx_h - 10, 168 + DY_M), (cx_h + 10, 168 + DY_M)], fill=rgba(BRASS["b"]))
        m1 = spr_ore_mound(34, 18)
        m2 = spr_ore_mound(34, 18, ((242, 198, 72), (172, 184, 204), (214, 126, 64)))
        gim.alpha_composite(m1, (438 - 414, 142 - 126))
        gim.alpha_composite(m2, (508 - 414, 142 - 126))

    # ── D. CENTER GRAND VAULT-GATE & E. EAST CRYSTAL CAVERN (shifted cleanly +54px forward!) ──
    layer_de = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh_left = _build_craggy_mine_mound(64, 96, st, moss_cols, seed=710)
    sh_right = _build_craggy_mine_mound(64, 96, st, moss_cols, seed=721)
    layer_de.alpha_composite(sh_left, (624, 72))
    layer_de.alpha_composite(sh_right, (760, 72))
    d = ImageDraw.Draw(layer_de, "RGBA")

    # 1b. Angled stone retaining wing-walls & deep cliff-seam ambient occlusion anchoring the fortress into granite!
    d.polygon([(644, 164), (664, 118), (664, 164)], fill=rgba(st["d"]), outline=rgba(OUTL))
    d.polygon([(804, 164), (784, 118), (784, 164)], fill=rgba(st["d"]), outline=rgba(OUTL))
    d.line([(646, 162), (663, 122)], fill=rgba(st["l"]))
    d.line([(802, 162), (785, 122)], fill=rgba(st["dd"]))
    # Deep AO cast shadow halo behind pediment & flanking buttresses
    d.rectangle([658, 62, 790, 166], fill=rgba((14, 15, 22), 115))

    # 2. Stepped geometric Dwarven pediment & carved stone crown (weathered ashlar + shadow courses!)
    d.polygon([
        (666, 68), (674, 54), (692, 54), (702, 42), (746, 42), (756, 54), (774, 54), (782, 68),
    ], fill=rgba(st["b"]), outline=rgba(OUTL), width=2)
    # Beveled granite highlights, weathering cracks & shadow courses on pediment
    d.line([(675, 55), (692, 55), (703, 44), (745, 44)], fill=rgba(st["hl"]), width=2)
    d.polygon([(704, 46), (744, 46), (751, 58), (697, 58)], fill=rgba(st["d"]), outline=rgba(st["mortar"]))
    d.line([(682, 56), (684, 65)], fill=rgba(st["dd"]))
    d.line([(764, 56), (762, 65)], fill=rgba(st["dd"]))
    # Carved Dwarven Hammer & Seven-Star Relief Crest in the pediment center!
    d.rectangle([722, 48, 726, 63], fill=rgba(BRASS["b"]), outline=rgba(OUTL))  # Hammer haft
    d.polygon([(715, 48), (733, 48), (731, 54), (717, 54)], fill=rgba(BRASS["l"]), outline=rgba(OUTL))  # Hammer head
    for sx_c, sy_c in [(708, 52), (712, 56), (736, 56), (740, 52)]:
        d.point((sx_c, sy_c), fill=rgba((252, 224, 118)))
    # Pixel-clustered alpine moss drips softening the top crown corners
    for mx_g, my_g in [(676, 54), (700, 44), (746, 45), (768, 55)]:
        d.rectangle([mx_g - 4, my_g - 2, mx_g + 4, my_g + 2], fill=rgba(moss_cols[1]), outline=rgba(moss_cols[0]))
        d.rectangle([mx_g - 2, my_g + 2, mx_g + 1, my_g + 4], fill=rgba(moss_cols[0]))
        d.point((mx_g - 2, my_g - 1), fill=rgba(moss_cols[2]))

    # 3. Main recessed dressed-stone fortress portal wall with weathered ashlar masonry
    d.rectangle([668, 66, 780, 162], fill=rgba(st["b"]), outline=rgba(OUTL), width=2)
    ashlar_rows(d, 670, 68, 778, 160, row_h=6, block_w=12, seed=77)
    # Recessed runic gold-and-basalt frieze band beneath cornice + deep cornice drop shadow
    d.rectangle([670, 68, 778, 78], fill=rgba(st["dd"]), outline=rgba(OUTL))
    d.rectangle([670, 79, 778, 82], fill=rgba((18, 18, 26), 130))
    for rx_f in range(684, 766, 10):
        d.polygon([(rx_f, 70), (rx_f + 3, 73), (rx_f, 76), (rx_f - 3, 73)], fill=rgba(BRASS["b"]))
        d.point((rx_f, 72), fill=rgba((255, 232, 134)))

    # 4. Stepped battered guard buttresses with carved capitals, recessed rune-niches & torch rim-light!
    for side_g, px_p in [(-1, 662), (1, 764)]:
        # Grounded plinth shadow
        d.rectangle([px_p - 4, 162, px_p + 26, 167], fill=rgba((14, 14, 20), 135))
        # Tapered battered stone tower buttress (wider at foot!)
        d.polygon([
            (px_p + 2, 66), (px_p + 20, 66), (px_p + 22, 163), (px_p, 163)
        ], fill=rgba(st["b"]), outline=rgba(OUTL), width=2)
        ashlar_rows(d, px_p + 3, 72, px_p + 19, 158, row_h=7, block_w=9, seed=px_p)
        # Beveled light & shadow vertical chamfers
        d.line([(px_p + 3, 68), (px_p + 2, 161)], fill=rgba(st["hl"]), width=2)
        d.line([(px_p + 19, 68), (px_p + 20, 161)], fill=rgba(st["dd"]), width=2)
        # Carved stone capital & stepped foot plinth
        d.rectangle([px_p, 64, px_p + 22, 71], fill=rgba(st["hl"]), outline=rgba(OUTL))
        d.rectangle([px_p, 72, px_p + 22, 74], fill=rgba((18, 18, 26), 125))
        d.rectangle([px_p - 2, 157, px_p + 24, 164], fill=rgba(st["d"]), outline=rgba(OUTL))
        # Faint glowing carved Dwarven rune niche on lower buttress
        rx_n = px_p + 8
        d.rectangle([rx_n, 134, rx_n + 6, 149], fill=rgba((28, 30, 40)), outline=rgba(st["dd"]))
        d.line([(rx_n + 3, 137), (rx_n + 3, 146)], fill=rgba((104, 224, 236), 190))
        d.point((rx_n + 2, 140), fill=rgba((186, 248, 255), 210))
        d.point((rx_n + 4, 143), fill=rgba((186, 248, 255), 210))
        # Embossed bronze mount backing behind CraftPix shield (torch glow composited cleanly!)
        sx_sh = px_p + 11
        d.polygon([(sx_sh - 5, 92), (sx_sh + 5, 92), (sx_sh + 4, 102), (sx_sh, 107), (sx_sh - 4, 102)],
                  fill=rgba(BRASS["d"]), outline=rgba(OUTL))

    # 5. Deeply recessed multi-ring carved voussoir stone archway & keystone!
    d.pieslice([686, 84, 762, 160], 180, 360, fill=rgba(st["l"]), outline=rgba(OUTL), width=2)
    for ang_v in range(195, 355, 18):
        rad = math.radians(ang_v)
        d.line([(724 + int(math.cos(rad) * 27), 122 + int(math.sin(rad) * 27)),
                (724 + int(math.cos(rad) * 38), 122 + int(math.sin(rad) * 38))], fill=rgba(st["o"]))
    # Sculpted bevelled central keystone with golden rune rivet
    d.polygon([(718, 81), (730, 81), (728, 95), (720, 95)], fill=rgba(st["hl"]), outline=rgba(OUTL))
    d.rectangle([723, 86, 725, 90], fill=rgba(BRASS["l"]))
    # Deep shadow recess inside the stone arch casting onto the double vault doors
    d.pieslice([693, 91, 755, 153], 180, 360, fill=rgba((16, 14, 20)))
    d.rectangle([693, 122, 755, 160], fill=rgba((16, 14, 20)))

    # 6. Richly Planked Iron-Banded Dwarven Oak Double Vault Doors
    d.pieslice([696, 95, 752, 151], 180, 360, fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.rectangle([696, 123, 752, 160], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    for lx_d in range(701, 750, 5):
        d.line([(lx_d, 100), (lx_d, 159)], fill=rgba(WOOD["dd"]))
        d.line([(lx_d + 1, 102), (lx_d + 1, 158)], fill=rgba(WOOD["l"] if (lx_d % 10 == 1) else WOOD["b"]))
    # Shadowed top arch band on doors (cast by stone overhang!)
    d.arc([697, 96, 751, 150], 195, 345, fill=rgba((18, 12, 16), 190), width=5)
    # Center iron astragal seam
    d.rectangle([722, 95, 726, 160], fill=rgba(st["dd"]), outline=rgba(OUTL))
    # Forged wrought-iron strap hinges with bright steel rivets
    for hy_d in (114, 134, 150):
        d.rectangle([697, hy_d, 721, hy_d + 3], fill=rgba((44, 50, 62)), outline=rgba(OUTL))
        d.rectangle([727, hy_d, 751, hy_d + 3], fill=rgba((44, 50, 62)), outline=rgba(OUTL))
        for rv_x in (701, 710, 717, 731, 738, 747):
            d.point((rv_x, hy_d + 1), fill=rgba(st["hl"]))
    # Ornate bronze lion-head ring knockers
    for kx_d in (714, 734):
        d.ellipse([kx_d - 4, 122, kx_d + 4, 130], fill=rgba(BRASS["d"]), outline=rgba(OUTL))
        d.ellipse([kx_d - 3, 126, kx_d + 3, 133], outline=rgba(BRASS["l"]), width=2)
    # Weathered two-tier granite entrance steps with cheek-walls & grounded shadow
    d.rectangle([680, 168, 768, 172], fill=rgba((18, 16, 22), 125))
    d.rectangle([688, 159, 760, 164], fill=rgba(st["l"]), outline=rgba(OUTL))
    d.line([(689, 160), (759, 160)], fill=rgba(st["hl"]))
    d.rectangle([682, 164, 766, 169], fill=rgba(st["b"]), outline=rgba(OUTL))
    d.line([(683, 165), (765, 165)], fill=rgba(st["l"]))
    # CraftPix Dungeon Dwarven shields & gilded vault-side chests + crates framing the Grand Vault-Gate!
    ca.paste_bottom_center(layer_de, ca.get_dungeon_object("shield_b", trim=True), 673, 108)
    ca.paste_bottom_center(layer_de, ca.get_dungeon_object("shield_b", trim=True), 775, 108)
    ca.paste_bottom_center(layer_de, ca.get_dungeon_object("chest_gold_1", trim=True, scale=0.85), 648, 168)
    ca.paste_bottom_center(layer_de, ca.get_dungeon_object("crates_pair", trim=True, scale=0.8), 798, 168)

    # ── E. EAST CRYSTAL & GEMSTONE GEODE CAVERN (Fractured Basalt Arch + Varied Wet Stalactites + Colored Rim Bounce!) ──
    # 1. Sculpted craggy Bayer-dithered dark-granite cavern hillock studded with crystalline flecks!
    cav_mound = _build_craggy_mine_mound(126, 98, st, moss_cols, seed=822, crystal_tint=(124, 214, 242))
    layer_de.alpha_composite(cav_mound, (1182, 70))
    d = ImageDraw.Draw(layer_de, "RGBA")

    # 2. Irregular fractured basalt cave lip with stepped strata & organic jagged depth!
    # Outer fractured dark basalt overhang rim
    d.polygon([
        (1204, 163), (1201, 144), (1205, 126), (1212, 110), (1224, 98), (1237, 94),
        (1253, 95), (1266, 102), (1276, 114), (1283, 130), (1286, 148), (1283, 163),
    ], fill=rgba((36, 36, 48)), outline=rgba(OUTL), width=2)
    # Recessed shadowy inner cavern arch
    d.polygon([
        (1210, 162), (1209, 136), (1216, 117), (1229, 104), (1245, 101),
        (1260, 106), (1271, 119), (1278, 138), (1276, 162),
    ], fill=rgba((18, 18, 28)))
    # Deep abyssal interior core
    d.polygon([
        (1220, 162), (1221, 138), (1230, 120), (1245, 116), (1259, 122), (1267, 139), (1266, 162),
    ], fill=rgba((7, 8, 15)))
    # Fractured rock rim highlights bathed in bounced cyan (west) & amethyst (east) crystal light!
    d.line([(1206, 128), (1213, 111), (1224, 99)], fill=rgba((96, 206, 224), 190), width=2)
    d.line([(1266, 103), (1276, 116), (1282, 133)], fill=rgba((188, 126, 236), 190), width=2)
    # Natural varied wet basalt stalactites (different widths, angles, and damp cyan/violet specular glints!)
    for stx, sty, stw, stlen, glint in [
        (1222, 104, 3, 11, (124, 228, 244)),
        (1231, 101, 2, 7, (140, 236, 248)),
        (1239, 100, 4, 16, (156, 228, 246)),
        (1248, 101, 2, 9, (186, 178, 244)),
        (1257, 104, 3, 14, (206, 148, 248)),
        (1266, 111, 2, 8, (224, 166, 252)),
    ]:
        d.polygon([(stx - stw, sty), (stx + stw, sty), (stx + (1 if stw > 2 else 0), sty + stlen)],
                  fill=rgba(st["d"]), outline=rgba((24, 24, 34)))
        d.line([(stx - max(1, stw - 1), sty + 1), (stx, sty + stlen - 2)], fill=rgba(st["l"]))
        d.point((stx, sty + stlen - 1), fill=rgba(glint))
    # Faceted mini crystal clusters embedded inside the cavern walls (angled prisms, not lone square dots!)
    for gx_c, gy_c, gc_d, gc_l in [
        (1214, 144, (58, 194, 218), (178, 248, 255)),
        (1226, 134, (64, 206, 232), (192, 252, 255)),
        (1262, 136, (162, 84, 224), (232, 184, 255)),
        (1271, 145, (176, 98, 236), (242, 204, 255)),
    ]:
        d.polygon([(gx_c - 2, gy_c + 4), (gx_c, gy_c - 3), (gx_c + 2, gy_c + 4)], fill=rgba(gc_d))
        d.line([(gx_c, gy_c - 3), (gx_c - 1, gy_c + 3)], fill=rgba(gc_l))
        d.point((gx_c, gy_c - 2), fill=rgba((250, 254, 255)))
    # Gravelly stone threshold floor with subtle opaque cyan & amethyst tinted cobbles
    d.polygon([(1210, 158), (1278, 158), (1283, 166), (1205, 166)], fill=rgba((52, 52, 64)))
    d.polygon([(1212, 159), (1244, 159), (1242, 165), (1208, 165)], fill=rgba((54, 78, 88)))
    d.polygon([(1246, 159), (1276, 159), (1280, 165), (1248, 165)], fill=rgba((74, 58, 92)))

    # 3. Subtle localized radial-gradient bioluminescent crystal glow (clamped >= 0 BEFORE squaring!)
    glow_arr = np.zeros((H, W, 4), dtype=np.uint8)
    yy_l, xx_l = np.mgrid[0:H, 0:W]
    for gx0, gy0, grad, gcol in [
        (1176, 144, 46.0, (72, 224, 242)),
        (1234, 142, 34.0, (68, 214, 236)),
        (1262, 144, 34.0, (172, 102, 240)),
        (1322, 150, 50.0, (176, 102, 242)),
    ]:
        dist = np.hypot((xx_l - gx0) * 0.85, (yy_l - gy0) * 1.1)
        falloff = np.maximum(0.0, 1.0 - dist / grad)
        a_g = np.clip((falloff * falloff) * 48.0, 0.0, 48.0).astype(np.uint8)
        m_g = a_g > 2
        glow_arr[m_g, 0] = gcol[0]
        glow_arr[m_g, 1] = gcol[1]
        glow_arr[m_g, 2] = gcol[2]
        glow_arr[m_g, 3] = np.maximum(glow_arr[m_g, 3], a_g[m_g])
    layer_de = Image.alpha_composite(layer_de, Image.fromarray(glow_arr))

    # 4. Rich 3D multi-faceted hexagonal crystal clusters framing the geode cavern (Y-sorted in depth!)
    _composite_clipped(ground, layer_de, 0, DY_M)
    # Reconsidered 3D Depth: Y-sort Center Vault-Gate upper arch/pediment & East Crystal Cavern brow (base_y=216) so miners walk UNDER!
    depth.add_sprite(layer_de.crop((656, 38, 792, 136)), 656, 38 + DY_M, base_y=216, channel="world", snow=False)
    depth.add_sprite(layer_de.crop((1198, 88, 1292, 136)), 1198, 88 + DY_M, base_y=216, channel="world", snow=False)
    for cx, cy, col_m, col_l, big in [
        (1174, 108, (64, 212, 232), (186, 250, 255), True),
        (1142, 126, (82, 224, 238), (204, 254, 255), True),
        (1280, 108, (64, 212, 232), (186, 250, 255), True),
        (1312, 118, (172, 92, 228), (232, 184, 255), True),
        (1344, 134, (162, 82, 218), (224, 174, 255), True),
        (1372, 152, (92, 216, 236), (192, 248, 255), False),
    ]:
        sc_im = spr_crystal_cluster(col_m, col_l, big=big)
        ground = paste_with_shadow(ground, sc_im, cx, cy + DY_M, off=(2, 2), strength=0.48)
        depth.add_sprite(sc_im, cx, cy + DY_M, base_y=cy + DY_M + sc_im.height - 4, channel="world", snow=False)
    for sp_t, tx, ty in [
        (spr_table(38, 12, [("gem", 4, 2), ("gem", 15, 2), ("gold", 26, 2)]), 1138, 174 + DY_M),
        (spr_ore_crate((96, 224, 242)), 1182, 174 + DY_M),
        (spr_table(38, 12, [("gem", 4, 2), ("copper", 16, 2), ("lantern", 28, 2)]), 1298, 174 + DY_M),
        (spr_ore_crate((188, 112, 242)), 1342, 174 + DY_M),
    ]:
        ground = paste_with_shadow(ground, sp_t, tx, ty, off=(2, 2), strength=0.52)
        depth.add_sprite(sp_t, tx, ty, base_y=ty + sp_t.height - 2, channel="world", snow=False)
    return ground


def draw_waterfall_and_stamp_mill(ground, th, depth=None):
    """Organic multi-tiered mountain waterfall tumbling cleanly through the sculpted granite
    gorge with wet shadow walls, dithered spray mist, timber mill-flume chute, and wet
    spoked Waterwheel sitting cleanly ABOVE the plunge pool!"""
    wt = th["water"]
    st = th["stone"]
    moss_cols = th["moss"]
    blade_cols = (th["blade_dark"], th["blade_mid"], th["blade_hi"])

    # 1. Organic Multi-Tiered Cascade (rendered taller down the advanced cliff face y=0..220!)
    DY_M = 54
    wf_x0, wf_x1 = 816, 886
    wf_h = 230
    wf_im = Image.new("RGBA", (wf_x1 - wf_x0, wf_h), (0, 0, 0, 0))
    wpx = wf_im.load()
    wn_w = value_noise(wf_x1 - wf_x0, wf_h, 6, seed=905)
    wn_s = value_noise(wf_x1 - wf_x0, wf_h, 3, seed=906)
    cx_w = (wf_x1 - wf_x0) * 0.5  # local x=35 -> world x=851

    # Soft wet-rock canyon walls framing the cascade seamlessly against the sculpted granite cliff
    for y in range(0, 220):
        t_y = y / 219.0
        half_w = 14.5 + 9.0 * t_y + 2.2 * math.sin(y * 0.10 + 0.5)
        for lx in range(0, wf_x1 - wf_x0):
            dx = lx - cx_w
            edge_jit = (wn_w[y, lx] - 0.5) * 3.4
            dist_edge = abs(dx) - (half_w + edge_jit)
            # Dark glistening wet-slate shadow margin right beside the waterfall on the cliff rock!
            if 0.0 < dist_edge <= 4.5 and y < 204:
                al_wet = int((1.0 - dist_edge / 4.5) * 145)
                wpx[lx, y] = (14, 24, 34, al_wet)
                continue
            if dist_edge > 0.0:
                continue
            nd = abs(dx) / max(1.0, half_w)
            sway = math.sin(y * 0.075) * 1.6
            rib = math.sin((dx + sway) * 0.78) * 0.5 + 0.5
            rib2 = math.sin((dx - sway * 0.6) * 1.35 + y * 0.14) * 0.5 + 0.5
            surge = math.sin(y * 0.24 + dx * 0.30 + wn_w[y, lx] * 4.5) * 0.5 + 0.5
            # Natural step turbulence at 3 cliff shelves (y~56, y~116, y~168) & churning plunge base (y~212)
            shelf_burst = (
                math.exp(-((y - 56) ** 2) / 56.0) * 0.40
                + math.exp(-((y - 116) ** 2) / 60.0) * 0.38
                + math.exp(-((y - 168) ** 2) / 64.0) * 0.42
                + math.exp(-((y - 212) ** 2) / 145.0) * 0.68
            )
            foam_v = rib * 0.36 + rib2 * 0.22 + surge * 0.26 + wn_s[y, lx] * 0.24 + shelf_burst - nd * 0.42
            bt = BAYER4[y & 3, lx & 3]
            if nd > 0.87:
                col = wt["deep"] if (foam_v < 0.58) else wt["mid"]
            elif foam_v > 0.86 + (bt - 0.5) * 0.18:
                col = (242, 252, 255)
            elif foam_v > 0.66 + (bt - 0.5) * 0.18:
                col = wt["foam"]
            elif foam_v > 0.44 + (bt - 0.5) * 0.18:
                col = wt["sky_hi"]
            elif foam_v > 0.24 + (bt - 0.5) * 0.18:
                col = wt["mid"]
            else:
                col = wt["deep"]
            alpha_w = 248 if y < 210 else int(248 * max(0.0, 1.0 - (y - 210) / 11.0))
            if alpha_w > 12:
                wpx[lx, y] = (col[0], col[1], col[2], alpha_w)

    ground.alpha_composite(wf_im, (wf_x0, 0))

    # 2. Natural asymmetric mossy rocks at the plunge-pool bank & canyon foot (shifted +54px!)
    for ib, (bx, by, br, in_w) in enumerate([
        (824, 152 + DY_M, 7, False), (815, 162 + DY_M, 5, True), (878, 150 + DY_M, 6, False),
        (831, 56, 4, False), (869, 114, 5, False), (830, 164, 4, False),
    ]):
        ps.draw_mossy_boulder(ground, bx, by, br, st, moss_cols, blade_cols, (12, 22, 28), seed=940 + ib, in_water=in_w, water_col=wt["back_refl"])

    # 3. Soft Bayer-Dithered Plunge Mist, Flume, Stamp-Millhouse & Waterwheel (cleanly shifted +54px!)
    mill_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mist_im = Image.new("RGBA", (86, 36), (0, 0, 0, 0))
    mpx = mist_im.load()
    mn = value_noise(86, 36, 5, seed=977)
    for my in range(36):
        for mx_i in range(86):
            d1 = math.hypot((mx_i - 43) / 24.0, (my - 14) / 8.5)
            d2 = math.hypot((mx_i - 30) / 14.0, (my - 16) / 6.5)
            d3 = math.hypot((mx_i - 56) / 14.0, (my - 16) / 6.5)
            d_min = min(d1, d2, d3)
            v = max(0.0, 1.0 - d_min) + (mn[my, mx_i] - 0.5) * 0.32
            if v > 0.18:
                bt = BAYER4[my & 3, mx_i & 3]
                if v > 0.62 + (bt - 0.5) * 0.22:
                    mpx[mx_i, my] = (242, 252, 255, 225)
                elif v > 0.36 + (bt - 0.5) * 0.22:
                    mpx[mx_i, my] = (wt["foam"][0], wt["foam"][1], wt["foam"][2], 185)
                elif v > 0.22 + (bt - 0.5) * 0.22:
                    mpx[mx_i, my] = (wt["sky_peak"][0], wt["sky_peak"][1], wt["sky_peak"][2], 120)
    mill_layer.alpha_composite(mist_im, (808, 146))

    d = ImageDraw.Draw(mill_layer, "RGBA")
    # Crisp flying spray pixels & subtle broken ripple arcs
    for dx_s, dy_s in [(828, 151), (836, 148), (850, 149), (864, 147), (871, 152), (840, 169), (860, 168)]:
        d.point((dx_s, dy_s), fill=rgba((246, 254, 255), 220))
    d.arc([818, 156, 882, 180], 24, 68, fill=rgba(wt["foam"], 135), width=1)
    d.arc([818, 156, 882, 180], 112, 156, fill=rgba(wt["foam"], 135), width=1)
    d.arc([810, 162, 890, 190], 42, 138, fill=rgba(wt["sky_peak"], 95), width=1)

    # 4. Timber Mill-Flume Chute channeling a sparkling side-stream from the falls onto the Waterwheel!
    d.polygon([(862, 126), (894, 134), (894, 141), (862, 134)], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.line([(863, 128), (893, 135)], fill=rgba(wt["sky_hi"]), width=2)
    d.line([(864, 128), (892, 135)], fill=rgba(wt["foam"]), width=1)
    d.line([(878, 137), (878, 156)], fill=rgba(WOOD["d"]), width=2)  # Timber flume support prop

    # 5. Detailed 3/4-View Stone-and-Timber Stamp-Millhouse (890..958, 100..176)
    d.rectangle([890, 120, 956, 176], fill=rgba(WOOD["b"]), outline=rgba(OUTL), width=2)
    ashlar_rows(d, 891, 148, 955, 175, row_h=6, block_w=10, seed=88)
    for lx in range(896, 954, 6):
        d.line([(lx, 122), (lx, 147)], fill=rgba(WOOD["d"]))
        if lx % 12 == 0:
            d.line([(lx + 1, 123), (lx + 1, 146)], fill=rgba(WOOD["l"]))
    d.rectangle([890, 146, 956, 150], fill=rgba(WOOD["dd"]), outline=rgba(OUTL))
    # Stone chimney + warm glowing mullioned window
    d.rectangle([946, 96, 956, 122], fill=rgba(st["b"]), outline=rgba(OUTL))
    d.line([(947, 102), (955, 102)], fill=rgba(st["mortar"]))
    d.line([(947, 108), (955, 108)], fill=rgba(st["mortar"]))
    d.rectangle([945, 94, 957, 98], fill=rgba(st["hl"]), outline=rgba(OUTL))
    d.rectangle([926, 128, 942, 142], fill=rgba((252, 204, 88)), outline=rgba(OUTL))
    d.rectangle([928, 130, 940, 140], fill=rgba((255, 236, 142)))
    d.line([(934, 128), (934, 142)], fill=rgba(WOOD["o"]))
    d.line([(926, 135), (942, 135)], fill=rgba(WOOD["o"]))
    # Stepped shingled slate gable roof with brass finial & mossy eaves
    d.polygon([(884, 122), (923, 96), (962, 122)], fill=rgba(ROOF_SLATE[0]), outline=rgba(OUTL), width=2)
    d.polygon([(887, 121), (923, 99), (923, 121)], fill=rgba(ROOF_SLATE[2]))
    for ry, hw in [(117, 32), (112, 24), (107, 16), (102, 8)]:
        d.line([(923 - hw, ry), (923 + hw, ry)], fill=rgba(OUTL))
        d.line([(923 - hw + 1, ry - 1), (923, ry - 1)], fill=rgba(ROOF_SLATE[3]))
    d.line([(923, 92), (923, 98)], fill=rgba(BRASS["l"]), width=2)

    # 6. Wet Spoked Timber Waterwheel sitting cleanly ABOVE the plunge pool (866..920, 132..186)!
    cx, cy = 892, 159
    d.ellipse([cx - 24, cy + 18, cx + 22, cy + 30], fill=rgba((14, 30, 44), 145))
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=rgba(WOOD["dd"]), outline=rgba(OUTL), width=2)
    d.ellipse([cx - 23, cy - 23, cx + 23, cy + 23], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=rgba((26, 48, 66)), outline=rgba(OUTL))
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        x_in, y_in = cx + int(math.cos(rad) * 5), cy + int(math.sin(rad) * 5)
        x_out, y_out = cx + int(math.cos(rad) * 24), cy + int(math.sin(rad) * 24)
        col = WOOD["hl"] if (180 <= ang <= 330) else WOOD["l"]
        d.line([(x_in, y_in), (x_out, y_out)], fill=rgba(col), width=2)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=rgba(st["d"]), outline=rgba(OUTL))
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=rgba(BRASS["l"]))
    # Falling water splash streaming off flume onto wheel buckets + foam spray below paddles!
    for wy_sp in range(138, 152, 3):
        d.line([(890, wy_sp), (893, wy_sp + 2)], fill=rgba(wt["foam"], 215))
    d.line([(cx - 18, cy + 24), (cx + 16, cy + 24)], fill=rgba(wt["foam"], 230), width=2)
    for sx, sy in [(cx - 14, cy + 20), (cx - 4, cy + 22), (cx + 8, cy + 21), (cx + 18, cy + 23), (cx - 18, cy + 15)]:
        d.rectangle([sx, sy, sx + 2, sy + 1], fill=rgba((244, 252, 255), 220))
    # Soften harsh black outlines & add subtle weathered grain across the stamp-millhouse & waterwheel
    mill_crop = mill_layer.crop((860, 90, 966, 192))
    mill_crop = kps.soften_black_outlines(mill_crop, kps.OUT_WARM, seed=892)
    mill_layer.paste(mill_crop, (860, 90))
    _composite_clipped(ground, mill_layer, 0, DY_M)
    # Reconsidered 3D Depth: Y-sort Stamp-Millhouse (base_y=230) so it stands proudly in front of mountain cutaway!
    if depth is not None:
        depth.add_sprite(mill_layer.crop((882, 90, 964, 178)), 882, 90 + DY_M, base_y=230, channel="world", snow=False)
    return ground


# --------------------------------------------------------------------------
# 7. Water Engine (Exact Widgetwick/Duskhollow Organic Layered Lake — ZERO Rectangles!), Bridges & Pier
# --------------------------------------------------------------------------
def draw_water_network(ground, th):
    WCOL = th["water"]
    blade_cols = (th["blade_dark"], th["blade_mid"], th["blade_hi"])
    water_mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(water_mask)
    # 1. Waterfall plunge pool (shifted +54px forward with the mountain!)
    md.ellipse([802, 206, 916, 268], fill=255)
    # 2. Central mountain stream
    for y in range(224, 718, 3):
        cx = creek_x(y)
        r = 21 if y < 290 else 18
        md.ellipse([cx - r, y - r, cx + r, y + r], fill=255)
    # 3. Smoothly flared river delta mouth joining Widgetwick Lake!
    mx = int(round(creek_x(698)))
    md.polygon([
        (mx - 19, 672), (mx + 19, 672),
        (mx + 28, 696), (mx + 48, 722),
        (mx - 48, 722), (mx - 28, 696),
    ], fill=255)
    # 4. Northern Shore of Widgetwick Lake (exact organic wide curving bay mirroring Widgetwick's lake!)
    lx0, lx1 = 468, 1018
    lake_pts = [(lx0, H + 4)]
    for x in range(lx0, lx1 + 1, 4):
        corner = 0.0
        if x - lx0 < 56:
            tc = (56.0 - (x - lx0)) / 56.0
            corner = 64.0 * (1.0 - (1.0 - tc * tc) ** 0.5)
        if lx1 - x < 56:
            tc = (56.0 - (lx1 - x)) / 56.0
            corner = 64.0 * (1.0 - (1.0 - tc * tc) ** 0.5)
        # Gentle organic shoreline bay dipping slightly around the Harbor Depot on land (x=870..950)
        harbor_dip = 14.0 * math.exp(-((x - 910.0) / 56.0) ** 2)
        yb = 716.0 + 3.2 * math.sin(x / 22.0) + 1.8 * math.sin(x / 8.5) + corner + harbor_dip
        lake_pts.append((x, int(yb)))
    lake_pts.append((lx1, H + 4))
    md.polygon(lake_pts, fill=255)

    lmb = np.asarray(water_mask.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255.0
    shore_noise = value_noise(W, H, 5, 99)
    lm = (lmb + (shore_noise - 0.5) * 0.32) > 0.48
    # Keep bottom open-lake horizon cleanly flooded to the screen edge (matches Widgetwick's top edge!)
    lm[H - 12:H, lx0 + 8:lx1 - 8] = True
    lm_img = Image.fromarray((lm * 255).astype(np.uint8))

    yy_g, xx_g = np.mgrid[0:H, 0:W]
    wn = value_noise(W, H, 32, 33)
    wn_fine = value_noise(W, H, 8, 55)
    b3 = np.asarray(erode(lm_img, 3)) > 0
    b4 = np.asarray(erode(lm_img, 4)) > 0
    b6 = np.asarray(erode(lm_img, 6)) > 0
    b8 = np.asarray(erode(lm_img, 8)) > 0
    b10 = np.asarray(erode(lm_img, 10)) > 0
    b16 = np.asarray(erode(lm_img, 16)) > 0

    in_lake = lm & (yy_g >= 712)
    in_creek = lm & (yy_g >= 200) & (yy_g < 718)
    creek_cx_arr = np.array([creek_x(y) for y in range(H)], dtype=np.float32)[:, None]

    # Smooth 4-band terraced alpine fjord progression proportioned across the WHOLE lake (y=714..1056):
    #   1. Northern shore bank shadow & shallows (y ~ 714..734) — river flows smoothly into bay without cutoff!
    #   2. Sunlit sky-mirror cove (`sky_m2` inner highlight -> `sky_m1` soft sheen y ~ 724..818, wrapping past pier!)
    #   3. Rich cerulean `mid` terrace (y ~ 808..844) flowing into `deep` alpine blue (y ~ 838..930)
    #   4. Deep navy `abyss` open-fjord horizon begins gracefully further south (y ~ 926..1056 in south_ext!)
    sky_bot = 816.0 + 14.0 * np.sin((xx_g - 480.0) / 62.0) + (wn - 0.5) * 24.0
    # Smooth curved north sky-sheen lip dips slightly at the river mouth (x~mx) so river current blends seamlessly!
    mouth_dip = 16.0 * np.exp(-((xx_g - float(mx)) / 36.0) ** 2)
    sky_top = 724.0 + mouth_dip + (wn - 0.5) * 10.0

    deep_m = (b8 & in_lake & (yy_g > 834.0 + 12.0 * np.sin((xx_g - 510.0) / 64.0) + (wn - 0.5) * 20.0)) | (b4 & in_creek & (wn < 0.72))
    abyss_m = np.zeros_like(lm, dtype=bool)
    sky_m1 = in_lake & b4 & (yy_g > sky_top) & (yy_g < sky_bot)
    # Inner bright cerulean highlight stays softly nestled inside the sunlit cove away from shaded east/west banks
    side_taper = np.clip((xx_g - 492.0) / 40.0, 0.0, 1.0) * np.clip((994.0 - xx_g) / 40.0, 0.0, 1.0)
    sky_m2 = in_lake & b6 & (side_taper > 0.45) & (yy_g > sky_top + 6.0) & (yy_g < sky_bot - 18.0)

    b1x, b2x, b3x = int(round(creek_x(224))), int(round(creek_x(434))), int(round(creek_x(634)))
    refls = [
        # Subtle curved shoreline bank reflections tucked flush against the shaded West & East edges (NO floating blobs!)
        (476, 808, 18, 34, (18, 42, 48)), (488, 772, 18, 22, (22, 46, 50)),
        (1004, 814, 18, 34, (18, 42, 48)), (992, 778, 18, 22, (22, 46, 50)),
        # Bridge underside shadows on creek
        (b1x, 240, 26, 10, (12, 24, 38)),
        (b2x, 450, 24, 10, (12, 24, 38)),
        (b3x, 650, 24, 10, (12, 24, 38)),
    ]
    pads = [
        (506, 774, 5, True), (522, 758, 5, False), (546, 746, 4, True),
        (586, 738, 5, False), (622, 748, 4, False), (664, 736, 5, True),
        (920, 762, 5, True), (948, 776, 6, False), (976, 804, 5, True),
        (748, 518, 4, False), (784, 326, 4, True),
    ]
    glints = (
        (574, 770), (624, 788), (666, 762), (904, 782), (942, 812),
        (748, 832), (618, 824), (768, 336), (764, 534), (mx - 6, 712), (mx + 8, 718),
    )

    arr, _bands = ps.apply_six_layer_water(
        np.asarray(ground), lm, WCOL, wn, wn_fine,
        sky_mask_1=sky_m1, sky_mask_2=sky_m2,
        deep_mask=deep_m, abyss_mask=abyss_m,
        refl_blobs=refls, pad_list=pads, moss_cols=th["moss"],
        glints=glints, skip_refl_rects=((696, 744, 882, 808), (824, 696, 868, 750)),
    )
    arr = ps.paint_smooth_river_flow(arr, in_creek, creek_cx_arr, WCOL, wn, wn_fine)
    out = Image.fromarray(arr)

    # Organic shoreline boulders & cattails matching Widgetwick/Duskhollow lake banks
    for i_b, (bx, by, br, in_w) in enumerate([
        (494, 778, 6, True), (544, 734, 5, True), (626, 720, 5, False),
        (mx - 34, 712, 5, True), (mx + 34, 714, 5, True),
        (954, 762, 6, True), (996, 818, 5, True),
        (744, 314, 4, False), (794, 512, 5, False), (744, 588, 4, False),
    ]):
        ps.draw_mossy_boulder(out, bx, by, br, th["stone"], th["moss"], blade_cols, th["grass_ramp"][0], seed=800 + i_b, in_water=in_w, water_col=WCOL["back_refl"])
    d = ImageDraw.Draw(out, "RGBA")
    for i_r, (rx, ry) in enumerate([(506, 756), (534, 734), (mx - 42, 710), (964, 766), (996, 810), (742, 370), (792, 558)]):
        ps.draw_cattail_clump(d, rx, ry, 4, blade_cols, WCOL["back_refl"], seed=860 + i_r)
    # Subtle 1px current-ripple dashes where the stream enters Widgetwick Lake
    for rx, ry, rw in [(mx - 12, 704, 10), (mx + 2, 710, 12), (mx - 8, 717, 16), (mx - 4, 724, 10)]:
        d.line([(rx, ry), (rx + rw, ry)], fill=rgba(WCOL["foam"], 165), width=1)
    return out


def draw_stone_bridge(ground, depth, cy, width=58, height=30, left_ext=0, right_ext=0):
    """3/4-view arched granite stone bridge placed EXACTLY on `creek_x(cy)` with optional
    asymmetric bank extensions (`left_ext`, `right_ext`) so abutments seat firmly on dry land!"""
    cx = int(round(creek_x(cy)))
    d = ImageDraw.Draw(ground, "RGBA")
    x0, y0 = cx - width // 2 - left_ext, cy - height // 2
    x1, y1 = cx + width // 2 + right_ext, cy + height // 2
    # Visible dark stone arch underside dipping over the creek water
    d.rectangle([x0 + 4, y1, x1 - 4, y1 + 5], fill=rgba(STONE["dd"]), outline=rgba(OUTL))
    d.pieslice([cx - 14, y1 - 2, cx + 14, y1 + 10], 180, 360, fill=rgba((14, 28, 42)))
    # Bank masonry abutments anchored solidly on dry grass
    d.rectangle([x0 - 4, y0 - 2, x0 + 4, y1 + 3], fill=rgba(STONE["d"]), outline=rgba(OUTL))
    d.rectangle([x1 - 4, y0 - 2, x1 + 4, y1 + 3], fill=rgba(STONE["d"]), outline=rgba(OUTL))
    # Individual dressed granite flagstones on deck
    d.rectangle([x0, y0, x1, y1], fill=rgba(STONE["b"]), outline=rgba(OUTL), width=2)
    for row_i, fy in enumerate(range(y0 + 3, y1 - 3, 6)):
        off = 4 if row_i % 2 else 0
        for bx in range(x0 + 3 + off, x1 - 5, 9):
            tone = STONE["l"] if ((bx + fy) % 3 == 0) else STONE["b"]
            d.rectangle([bx, fy, min(x1 - 2, bx + 8), min(y1 - 2, fy + 5)], fill=rgba(tone), outline=rgba(STONE["mortar"]))
    # North granite parapet + stepped corner & center bollards
    mid_b = (x0 + x1) // 2
    d.rectangle([x0 - 2, y0 - 4, x1 + 2, y0 + 3], fill=rgba(STONE["hl"]), outline=rgba(OUTL))
    for px_b in (x0 - 2, mid_b - 2, x1 - 3):
        d.rectangle([px_b, y0 - 7, px_b + 5, y0 + 3], fill=rgba(STONE["l"]), outline=rgba(OUTL))
        d.line([(px_b + 1, y0 - 6), (px_b + 4, y0 - 6)], fill=rgba(STONE["hl"]))
    # South parapet Y-sorted in depth
    with depth.capture_region(x0 - 5, y1 - 8, x1 + 6, y1 + 6, base_y=y1 + 3, snow=True) as (_im, od):
        od.rectangle([x0 - 2, y1 - 4, x1 + 2, y1 + 3], fill=rgba(STONE["b"]), outline=rgba(OUTL))
        od.line([(x0 - 1, y1 - 3), (x1 + 1, y1 - 3)], fill=rgba(STONE["hl"]))
        for px_b in (x0 - 2, mid_b - 2, x1 - 3):
            od.rectangle([px_b, y1 - 7, px_b + 5, y1 + 3], fill=rgba(STONE["l"]), outline=rgba(OUTL))


def draw_connected_ore_pier(ground, depth):
    """Properly MAINLAND-CONNECTED Dwarven Ore-Shipping Pier on the Northern Shore of Widgetwick Lake:
    - Solid timber approach gangway (x=824..868, y=696..748) connects the stone lakeside road
      and Harbor Master's Depot (on solid land at y=654..718) straight onto the wide Ore Quay!
    - Includes wooden dock crane arm, stacked ore crates, coal heap, mooring bollards & reflections!
    """
    gx0, gy0, gx1, gy1 = 824, 696, 868, 748   # Mainland-to-Pier Approach Gangway!
    x0, y0, x1, y1 = 696, 744, 882, 806       # Wide Ore-Shipping Quay Deck

    # Shimmering pixel-shifted pier reflection in Widgetwick Lake
    refl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(refl)
    for py_r in range(y1 + 2, y1 + 28):
        sh = int(round(math.sin(py_r * 0.85) * 1.6))
        al = int(155 * max(0.0, 1.0 - (py_r - y1 - 2) / 26.0))
        rd.line([(x0 + 4 + sh, py_r), (x1 - 4 + sh, py_r)], fill=(18, 28, 42, al))
    ground = Image.alpha_composite(ground, refl)
    d = ImageDraw.Draw(ground, "RGBA")

    # 1. Stone shoreline abutment anchoring the gangway cleanly to mainland turf/road!
    d.rectangle([gx0 - 4, gy0 - 6, gx1 + 4, gy0 + 6], fill=rgba(STONE["b"]), outline=rgba(OUTL))
    d.line([(gx0 - 2, gy0 - 4), (gx1 + 2, gy0 - 4)], fill=rgba(STONE["hl"]))

    # 2. Timber Approach Gangway (with horizontal planks & side rail posts!)
    d.rectangle([gx0, gy0, gx1, gy1], fill=rgba(WOOD["b"]), outline=rgba(OUTL), width=2)
    for gy in range(gy0 + 5, gy1, 6):
        d.line([(gx0 + 2, gy), (gx1 - 2, gy)], fill=rgba(WOOD["d"]))
        d.line([(gx0 + 2, gy + 1), (gx1 - 2, gy + 1)], fill=rgba(WOOD["l"]))
    for px_r in (gx0, gx1 - 4):
        d.rectangle([px_r, gy0, px_r + 4, gy1], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
        for ry in range(gy0 + 4, gy1, 14):
            d.rectangle([px_r - 1, ry, px_r + 5, ry + 5], fill=rgba(WOOD["l"]), outline=rgba(OUTL))

    # 3. Heavy Granite & Iron-Banded Quay Pilings
    for px_p in range(x0 + 8, x1, 24):
        d.rectangle([px_p, y1 - 2, px_p + 7, y1 + 12], fill=rgba(STONE["dd"]), outline=rgba(OUTL))
        d.line([(px_p + 1, y1), (px_p + 1, y1 + 10)], fill=rgba(STONE["b"]))
        d.line([(px_p - 2, y1 + 11), (px_p + 9, y1 + 11)], fill=rgba((206, 236, 242), 185))

    # 4. Wide Planked Timber Ore Quay Deck (seamlessly joined to the approach gangway!)
    d.rectangle([x0, y0, x1, y1], fill=rgba(WOOD["b"]), outline=rgba(OUTL), width=2)
    for lx in range(x0 + 7, x1 - 2, 7):
        d.line([(lx, y0 + 2), (lx, y1 - 2)], fill=rgba(WOOD["d"]))
        d.point((lx + 2, y0 + 5), fill=rgba(WOOD["dd"]))
        d.point((lx + 2, y1 - 6), fill=rgba(WOOD["dd"]))
    # Remove top seam line across the gangway connection so it reads as ONE continuous pier!
    d.rectangle([gx0 + 3, y0 - 2, gx1 - 3, y0 + 4], fill=rgba(WOOD["b"]))
    d.line([(x0 + 2, y0 + 2), (gx0, y0 + 2)], fill=rgba(WOOD["hl"]))
    d.line([(gx1, y0 + 2), (x1 - 2, y0 + 2)], fill=rgba(WOOD["hl"]))
    d.line([(x0 + 2, y1 - 2), (x1 - 2, y1 - 2)], fill=rgba(WOOD["dd"]))
    # Iron corner straps & mooring bollards + coiled rope
    for bx in (x0 + 6, x0 + 60, x0 + 116, x1 - 12):
        d.rectangle([bx, y1 - 8, bx + 6, y1 - 2], fill=rgba(STONE["dd"]), outline=rgba(OUTL))
        d.point((bx + 2, y1 - 6), fill=rgba(STONE["hl"]))
    d.ellipse([x1 - 26, y1 - 16, x1 - 14, y1 - 6], outline=rgba((202, 170, 114)), width=2)

    # Stacked Ore Cargo & Coal Mound
    ground = place(ground, spr_ore_crate((242, 196, 68)), 712, 752)
    ground = place(ground, spr_ore_crate((168, 178, 194)), 732, 752)
    ground = place(ground, spr_ore_crate((96, 224, 242)), 712, 772)
    ground = place(ground, spr_barrel(), 754, 754)
    ground = place(ground, spr_barrel(), 768, 754)
    ground = place(ground, spr_ore_mound(40, 22), 780, 768)

    # Timber Dockside Loading Crane Arm + Crafted Dwarven Iron Pier Lantern (Y-sorted!)
    draw_iron_lantern(d, 705, 750, depth=depth)
    with depth.capture_region(848, 750, 886, 804, base_y=800, snow=False) as (_im, od):
        od.rectangle([866, 764, 872, 798], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
        od.line([(868, 766), (852, 756)], fill=rgba(WOOD["o"]), width=5)
        od.line([(868, 766), (852, 756)], fill=rgba(WOOD["l"]), width=3)
        od.line([(854, 758), (854, 776)], fill=rgba((204, 172, 112)), width=1)
        od.rectangle([850, 774, 858, 782], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    return ground


def draw_ore_trade_plaza(ground, depth, th):
    px0, py0, px1, py1 = 402, 290, 556, 436
    cx, cy = (px0 + px1) // 2, (py0 + py1) // 2
    paver_tones = ((98, 106, 118), (90, 98, 110), (108, 116, 128), (84, 92, 104), (96, 104, 116))
    ps.draw_crafted_plaza(
        ground, px0, py0, px1, py1, paver_tones,
        mortar_col=(42, 48, 58), moss_cols=th["moss"],
        blade_cols=(th["blade_dark"], th["blade_mid"], th["blade_hi"]),
        center_xy=(cx, cy), center_r=19, warm_glow=True, seed=19,
    )
    # Hand-crafted rough-hewn dwarven hearth fire pit (replaces 9 identical grey ovals!)
    _frng = random.Random(2997)
    gpx = ground.load()
    for yy in range(cy - 18, cy + 19):
        for xx in range(cx - 24, cx + 25):
            dx, dy = xx - cx, yy - cy
            d_o = math.hypot(dx / 21.5, dy / 15.0)
            d_i = math.hypot(dx / 13.0, dy / 8.8)
            if d_o <= 1.0:
                ang = math.atan2(dy / 0.70, dx)
                if d_o > 0.94:
                    gpx[xx, yy] = (38, 40, 46, 255)
                elif d_i > 1.0:
                    # Irregular radial hearth stones with mortar gaps & warm inner firelight bounce
                    seg = int((ang + math.pi) / (math.pi / 6.5))
                    seg_n = int((math.atan2((dy + 1) / 0.70, dx + 1) + math.pi) / (math.pi / 6.5))
                    if seg != seg_n:
                        gpx[xx, yy] = (40, 40, 46, 255)
                    else:
                        lit = (-dx * 0.6 - dy) > 0
                        base = 114 if lit else 86
                        base += ((seg * 7) % 15) - 7
                        if d_i < 1.18:
                            # Warm firelight glow on inner stone rim
                            gpx[xx, yy] = (min(255, base + 42), min(255, base + 12), max(0, base - 14), 255)
                        else:
                            gpx[xx, yy] = (base, base + 2, base + 6, 255)
                else:
                    # Ash bed & glowing dithered ember core
                    if d_i < 0.45:
                        gpx[xx, yy] = (232, 114, 34, 255) if (xx + yy) % 2 == 0 else (188, 64, 22, 255)
                    elif d_i < 0.75:
                        gpx[xx, yy] = (116, 40, 22, 255) if _frng.random() < 0.55 else (56, 30, 24, 255)
                    else:
                        gpx[xx, yy] = (46, 38, 36, 255) if _frng.random() < 0.7 else (72, 62, 58, 255)
    d = ImageDraw.Draw(ground, "RGBA")
    # Charred crossed timber logs with bark highlights
    d.line([(cx - 10, cy + 3), (cx + 9, cy - 3)], fill=rgba((52, 34, 26)), width=2)
    d.line([(cx - 9, cy - 3), (cx + 10, cy + 3)], fill=rgba((68, 44, 30)), width=2)
    for ex, ey, ec in [(cx - 3, cy, (248, 178, 62)), (cx + 2, cy - 1, (244, 146, 44)), (cx, cy + 2, (252, 212, 104)), (cx + 5, cy + 1, (214, 82, 28))]:
        d.point((ex, ey), fill=rgba(ec))

    for sx, sy, c1, items in [
        (px0 + 8,  py0 + 8,  (56, 126, 78),  [("iron", 4, 2), ("gold", 16, 2), ("lantern", 30, 2)]),
        (px1 - 56, py0 + 8,  (124, 68, 148), [("gem", 5, 2), ("gem", 17, 2), ("gold", 28, 2)]),
        (px0 + 8,  py1 - 38, (176, 62, 48),  [("copper", 4, 2), ("iron", 16, 2), ("bread", 28, 2)]),
        (px1 - 56, py1 - 38, (54, 98, 146),  [("gold", 4, 2), ("gem", 18, 2), ("mug", 30, 2)]),
    ]:
        tbl = spr_table(42, 10, items)
        sh_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh_im).rounded_rectangle([sx + 2, sy + 18, sx + 47, sy + 29], radius=2, fill=(12, 18, 26, 95))
        ground = Image.alpha_composite(ground, sh_im)
        with depth.capture_region(sx - 2, sy - 2, sx + 50, sy + 30, base_y=sy + 26, snow=False) as (sim, od):
            sim.alpha_composite(tbl, (4, 17))
            od.rectangle([sx + 2, sy + 14, sx + 4, sy + 26], fill=rgba(WOOD["d"]), outline=rgba(WOOD["o"]))
            od.rectangle([sx + 43, sy + 14, sx + 45, sy + 26], fill=rgba(WOOD["d"]), outline=rgba(WOOD["o"]))
            od.line([(sx + 2, sy + 17), (sx + 45, sy + 17)], fill=rgba((26, 18, 20)))
            for i in range(0, 48, 8):
                c = c1 if ((i // 8) % 2 == 0) else (232, 218, 190)
                cd = shade(c, 0.74)
                od.rectangle([sx + i, sy, sx + i + 7, sy + 11], fill=rgba(c), outline=rgba(WOOD["o"]))
                od.line([(sx + i + 1, sy + 1), (sx + i + 6, sy + 1)], fill=rgba(shade(c, 1.18)))
                od.ellipse([sx + i, sy + 9, sx + i + 7, sy + 16], fill=rgba(cd), outline=rgba(WOOD["o"]))
                od.line([(sx + i + 1, sy + 10), (sx + i + 6, sy + 10)], fill=rgba(c))
    return ground


def draw_mushroom_garden(ground):
    """Terraced Alpine Mushroom & Root-Crop Garden powered by CraftPix Farm Plants & Supplies."""
    d = ImageDraw.Draw(ground, "RGBA")
    srnd = random.Random(304)
    for gx0, gy0, gx1, gy1 in [(932, 334, 1028, 376), (932, 384, 1028, 426)]:
        d.rounded_rectangle([gx0 - 2, gy0 - 2, gx1 + 2, gy1 + 2], radius=3, fill=rgba((38, 22, 18)))
        d.rectangle([gx0, gy0, gx1, gy1], fill=rgba((62, 38, 26)))
        for yy in range(gy0 + 2, gy1 - 2, 8):
            d.line([(gx0 + 1, yy + 5), (gx1 - 1, yy + 5)], fill=rgba((38, 22, 18)))
            d.rectangle([gx0 + 1, yy + 1, gx1 - 1, yy + 4], fill=rgba((86, 52, 36)))
            d.line([(gx0 + 2, yy + 1), (gx1 - 2, yy + 1)], fill=rgba((108, 66, 44)))
        d.rectangle([gx0 - 1, gy0 - 1, gx1 + 1, gy1 + 1], outline=rgba(WOOD["d"]), width=2)
        d.line([(gx0, gy0 - 1), (gx1, gy0 - 1)], fill=rgba(WOOD["l"]))

    # Upper bed: CraftPix brown & white cave mushrooms
    sh_brn = ca.get_plant("shroom_brown_full", on_grass=False, scale=0.95)
    sh_brn_m = ca.get_plant("shroom_brown_mid", on_grass=False, scale=0.95)
    sh_wht = ca.get_plant("shroom_white_full", on_grass=False, scale=0.95)
    sh_wht_m = ca.get_plant("shroom_white_mid", on_grass=False, scale=0.95)
    for ri, my in enumerate((348, 362, 374)):
        for ci, mx in enumerate(range(944, 1022, 16)):
            sp = (sh_brn if (ci + ri) % 3 != 0 else sh_brn_m) if ri < 2 else (sh_wht if ci % 2 == 0 else sh_wht_m)
            ca.paste_bottom_center(ground, sp, mx + srnd.choice((-1, 0, 1)), my)

    # Lower bed: CraftPix alpine root crops & hearty cabbages/cauliflower
    caul = ca.get_plant("cauliflower_ripe", on_grass=False, scale=0.72)
    cabb = ca.get_plant("cabbage_leafy", on_grass=False, scale=0.72)
    carr = ca.get_plant("carrot_ripe", on_grass=False, scale=0.82)
    radi = ca.get_plant("radish_ripe", on_grass=False, scale=0.82)
    for ci, mx in enumerate(range(944, 1020, 18)):
        ca.paste_bottom_center(ground, caul if ci % 2 == 0 else cabb, mx, 400)
    for ci, mx in enumerate(range(942, 1022, 13)):
        ca.paste_bottom_center(ground, carr if ci % 2 == 0 else radi, mx, 422)

    # Harvest mushroom crate tucked neatly beside the garden
    ca.paste_bottom_center(ground, ca.get_supply("crate_shroom_brn", scale=0.72), 1034, 376)
    ca.paste_bottom_center(ground, ca.get_supply("crate_shroom_wht", scale=0.72), 1034, 424)
    return ground


def draw_cobblestone_roads(ground, th):
    """100% Logical, Snug Road Network:
    - Every building sits snug right beside its main avenue (short 8-18px doorstep aprons, ZERO long spurs!)
    - Every avenue ends cleanly at a landmark, bridge, pier gangway, or village exit!
    """
    pm = Image.new("L", (W, H), 0)
    pd = ImageDraw.Draw(pm)

    def road(pts, width=20):
        for i in range(len(pts) - 1):
            pd.line([pts[i], pts[i + 1]], fill=255, width=width)
        for p in pts:
            r = width // 2
            pd.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)

    # 1. Three Main East-West Avenues (cleanly bounded between connected vertical spines!)
    road([(148, 274), (1244, 274)], 20)   # Avenue 1: NW Hoist -> West Mines -> Bridge 1 -> East Crystal Spine
    road([(0,   452), (1340, 452)], 22)   # Avenue 2: West Duskhollow Road -> Foundry -> Plaza -> Bridge 2 -> Council -> Assay
    road([(92,  634), (1370, 634)], 20)   # Avenue 3: Home 02 -> Mead Hall -> Bridge 3 -> Pier Road -> Stables Gate -> Masonry

    # 2. Connected North-South Spines
    road([(148, 274), (148, 634)], 18)    # Upper West Spine (connects Ave 1, 2, 3)
    road([(176, 634), (176, 840)], 16)    # SW Goblin-District Divider Street (connects Ave 3 to Goblin District & Brewery!)
    road([(384, 274), (384, 452)], 18)    # Foundry-Plaza Connector
    road([(568, 274), (568, 634)], 18)    # Central-West Spine
    road([(1046, 274), (1046, 864)], 20)  # East-Center Spine (exits South to Widgetwick/Under-Canopy)
    road([(1244, 216), (1244, 634)], 20)  # East Crystal Vein -> Council/Assay -> Stables Spine
    road([(434, 634), (434, 864)], 20)    # SW Lakeside Road (exits South to Widgetwick!)

    # 3. Connected Pier & Harbor Approach Road (Ave 3 -> Harbor Depot Door & Ore Pier Gangway!)
    road([(846, 634), (846, 702)], 20)    # Straight wide cobblestone approach onto the Pier Timber Gangway!
    road([(846, 702), (908, 702)], 16)    # Connects right into Harbor Master's Stone Depot doorstep!

    # 4. Connected Southern Residential & SW Goblin District Feeder Lanes
    road([(76,  742), (434, 742)], 16)    # SW Upper Feeder (Goblin Shacks 1 & 2, Home 01, Home 08)
    road([(76,  840), (434, 840)], 16)    # SW Lower Feeder (Goblin Shacks 3 & 4, Brewery, Home 10)
    road([(1046, 742), (1370, 742)], 16)  # SE Upper Feeder (Home 11, Home 12, Masonry Shop)
    road([(1046, 840), (1245, 840)], 16)  # SE Lower Feeder (Home 07, Home 13)

    # 5. Short, Snug Doorway Threshold Aprons (8-22px — ZERO long awkward single-building spurs!)
    for sx, sy0, sy1 in [
        (192, 248, 274), (724, 222, 274),
        (250, 426, 452), (642, 426, 452), (865, 426, 452), (1137, 426, 452), (1340, 426, 452),
        (92, 610, 634), (365, 612, 634), (641, 610, 634), (859, 610, 634), (977, 610, 634), (1119, 610, 634),
        (1347, 614, 634),  # Stables Paddock Gate right beside Avenue 3!
        (1370, 634, 658),  # Masonry Shop north approach
        # SW Goblin District (4 burrows!) + SW Dwarven Homes & Brewery
        (77, 728, 742), (137, 728, 742), (245, 734, 742), (362, 734, 742),
        (77, 822, 840), (137, 822, 840), (246, 830, 840), (365, 830, 840),
        # SE Residential 2x2 + Masonry
        (1115, 734, 742), (1245, 734, 742), (1370, 734, 756),
        (1114, 830, 840), (1245, 830, 840),
    ]:
        road([(sx, sy0), (sx, sy1)], 14)

    pmb = np.asarray(pm.filter(ImageFilter.GaussianBlur(2.0)), np.float32) / 255.0
    edge_noise = value_noise(W, H, 6, 9)
    path = (pmb + (edge_noise - 0.5) * 0.30) > 0.50
    arr = np.asarray(ground).copy()
    ps.paint_crafted_cobble_road(
        arr, path, th["path"],
        th["blade_dark"], th["blade_mid"], th["blade_hi"],
        th["moss"], np.random.default_rng(19),
    )
    return Image.fromarray(arr), path


def draw_iron_lantern(d, lx, ly, depth=None):
    """Hand-crafted 16-bit Dwarven wrought-iron & brass street lamppost with stepped plinth,
    fluted iron shaft, curved bracket arm, tapered glass lantern housing & peaked cap!"""
    with depth.capture_region(lx - 9, ly - 30, lx + 11, ly + 5, base_y=ly, snow=False) as (_im, od):
        # Soft ground shadow beneath iron plinth
        od.ellipse([lx - 5, ly - 2, lx + 6, ly + 3], fill=rgba((14, 20, 26), 125))
        # Stepped basalt & dark-iron base plinth
        od.rectangle([lx - 3, ly - 3, lx + 3, ly + 1], fill=rgba(STONE["dd"]), outline=rgba(OUTL))
        od.line([(lx - 2, ly - 2), (lx + 2, ly - 2)], fill=rgba(STONE["l"]))
        od.rectangle([lx - 2, ly - 6, lx + 2, ly - 3], fill=rgba((50, 56, 68)), outline=rgba(OUTL))
        # Shaded wrought-iron vertical post (3px wide with crisp metallic highlight edge)
        od.rectangle([lx - 1, ly - 22, lx + 1, ly - 6], fill=rgba((44, 50, 62)), outline=rgba(OUTL))
        od.line([(lx - 1, ly - 21), (lx - 1, ly - 7)], fill=rgba((96, 106, 124)))
        # Small decorative wrought-iron crossbar / scroll below lantern collar
        od.line([(lx - 4, ly - 15), (lx + 4, ly - 15)], fill=rgba((44, 50, 62)), width=1)
        od.point((lx - 4, ly - 16), fill=rgba((86, 96, 114)))
        od.point((lx + 4, ly - 16), fill=rgba((86, 96, 114)))
        # Brass mounting cup beneath lantern
        od.rectangle([lx - 2, ly - 18, lx + 2, ly - 16], fill=rgba(BRASS["d"]), outline=rgba(OUTL))
        # Tapered chamfered brass-and-glass lantern housing (wider top -> narrower base!)
        od.polygon([
            (lx - 3, ly - 17), (lx - 4, ly - 24), (lx + 4, ly - 24), (lx + 3, ly - 17)
        ], fill=rgba(BRASS["b"]), outline=rgba(OUTL))
        # Glowing warm glass core with iron center mullion & bright white filament spark!
        od.polygon([
            (lx - 2, ly - 18), (lx - 3, ly - 23), (lx + 3, ly - 23), (lx + 2, ly - 18)
        ], fill=rgba((255, 224, 112)))
        od.rectangle([lx - 1, ly - 22, lx + 1, ly - 19], fill=rgba((255, 248, 198)))
        od.point((lx, ly - 21), fill=rgba((255, 255, 244)))
        # Peaked wrought-iron lantern hood cap & tiny brass spire finial
        od.polygon([(lx - 5, ly - 24), (lx, ly - 28), (lx + 5, ly - 24)], fill=rgba((48, 54, 66)), outline=rgba(OUTL))
        od.line([(lx - 3, ly - 25), (lx, ly - 27)], fill=rgba((116, 126, 144)))
        od.point((lx, ly - 29), fill=rgba(BRASS["l"]))


def draw_volumetric_conifer(base_img, canopy_img, cx, cy, scale=1.0, spruce=False, th=None, depth=None):
    pal = th["spruce"] if spruce else th["pine"]
    r = max(11, int(15 * scale))
    seed = abs(cx * 31 + cy * 17 + (11 if spruce else 3))
    blade_cols = (th["blade_dark"], th["blade_mid"], th["blade_hi"])
    with depth.capture_region(cx - 5, cy - 10, cx + 6, cy + 3, base_y=cy, snow=False) as (_im, od):
        od.rectangle([cx - 2, cy - 8, cx + 2, cy + 1], fill=rgba(TRUNK[1]), outline=rgba(TRUNK[0]))
        od.line([(cx - 1, cy - 7), (cx - 1, cy)], fill=rgba(TRUNK[2]))
        for gx, gc in ((cx - 3, blade_cols[1]), (cx, blade_cols[2]), (cx + 3, blade_cols[0])):
            if 0 <= gx < base_img.width and 0 <= cy + 1 < base_img.height:
                od.point((gx, cy + 1), fill=rgba(blade_cols[0]))
                od.point((gx, cy), fill=rgba(gc))
    tile, ox, oy = ps.make_organic_pine_tile(r, pal, th["out_dark"], th["out_lit"], seed, tiers=5, trunk_h=6)
    _composite_clipped(canopy_img, tile, cx - ox, cy - oy)
    depth.add_sprite(tile, cx - ox, cy - oy, base_y=cy, channel="world", snow="canopy")


def stamp_building(ground, roofs, b_im, x, y, depth, th, path_mask, roof_idx=0,
                   door_x=None, is_goblin=False, is_meadhall=False, is_foundry=False, is_stables=False):
    ground = paste_with_shadow(ground, b_im, x, y, off=(3, 4), strength=0.58)
    ps.ground_building_foundation(ground, x, y, b_im.width, b_im.height, path_mask,
                                  th["blade_dark"], th["blade_mid"], th["blade_hi"])
    ps.draw_building_grounding_clumps(
        ground, x, y, b_im.width, b_im.height,
        blade_cols=(th["blade_dark"], th["blade_mid"], th["blade_hi"]),
        moss_cols=th["moss"],
        rock_cols=(th["stone"]["d"], th["stone"]["b"], th["stone"]["l"]),
        flower_cols=[(234, 212, 134), (176, 224, 240)],
        seed=x * 7 + y * 13,
    )
    rf, rox, roy = build_roof_for(
        b_im.width, b_im.height, tone_idx=roof_idx, door_x=door_x,
        is_goblin=is_goblin, is_meadhall=is_meadhall, is_foundry=is_foundry, is_stables=is_stables,
        seed=x * 11 + y * 5,
    )
    roofs.alpha_composite(rf, (x + rox, y + roy))
    depth.add_sprite(rf, x + rox, y + roy, base_y=y + b_im.height - 2, channel="roof", snow=True)
    return ground


def place_depth(ground, depth, spr_im, x, y, base_y=None):
    """Places a tall/solid outdoor prop with ground drop shadow AND Y-sorted depth sprite!"""
    ground = paste_with_shadow(ground, spr_im, x, y, off=(2, 2), strength=0.52)
    by = (y + spr_im.height - 2) if base_y is None else base_y
    depth.add_sprite(spr_im, x, y, base_y=by, channel="world", snow=False)
    return ground


# --------------------------------------------------------------------------
# 8. Master World Builder
# --------------------------------------------------------------------------
def build_kragdur_world(theme_name="glade", suffix=""):
    th = KRAG_THEMES[theme_name]
    depth = DepthBank(W, H)
    os.makedirs(OUT, exist_ok=True)

    # 1. Lush Bayer-Dithered Alpine Turf
    ground = build_ground(th)
    canopy = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    roofs = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 2. Organic Packed-Earth Workyards (Stables Paddock, Timber Yard, Masonry Yard, SW Goblin District!)
    ground = paint_organic_earth_patch(ground, (1270, 536, 1424, 616), seed=61)
    ground = paint_organic_earth_patch(ground, (820, 466, 926, 524), seed=73)
    ground = paint_organic_earth_patch(ground, (1310, 754, 1428, 840), seed=89)
    ground = paint_organic_earth_patch(ground, (46, 668, 168, 828), seed=94)

    # 3. Logical Connected Cobblestone Road Network
    ground, path_mask = draw_cobblestone_roads(ground, th)

    # 4. Rounded Horseshoe Sculpted Granite Cliffs + Toggleable Mountain Interior Cutaway!
    ground, cliff_mask = draw_beor_cliffs(ground, th)
    mountain_interior = build_mountain_interior(th, cliff_mask)

    # 5. Northside Mines, Portals, Hoist & Y-Sorted Elevated Gantry
    ground = draw_northside_mines(ground, depth, th)

    # 6. SpriteCook 6-Layer Water (Plunge Pool, Central Creek, Smooth Flared River Mouth & Widgetwick Lake!)
    ground = draw_water_network(ground, th)

    # 7. Foaming Waterfall & Wet Spoked Waterwheel Stamp-Mill (DRAWN AFTER WATER SO WHEEL IS ABOVE WATER!)
    ground = draw_waterfall_and_stamp_mill(ground, th, depth=depth)

    # 8. Three Perfectly Centered 3/4-View Arched Stone Bridges (Bridge 1 extended +20px East to anchor solidly on dry bank!)
    draw_stone_bridge(ground, depth, 274, width=62, height=30, left_ext=2, right_ext=20)
    draw_stone_bridge(ground, depth, 452, width=56, height=30)
    draw_stone_bridge(ground, depth, 634, width=56, height=30)

    # 9. Mainland-Connected Widgetwick Lake Ore-Shipping Pier & Land-Based Harbor Master's Depot
    ground = draw_connected_ore_pier(ground, depth)
    ground = stamp_building(ground, roofs, build_harbor_depot(), 870, 650, depth, th, path_mask, roof_idx=0, door_x=40)

    # 10. All-Stone Civic & Industrial Halls (3/4-view angled roofs + Y-sorted outdoor crates & barrels!)
    ground = stamp_building(ground, roofs, build_foundry(),   166, 320, depth, th, path_mask, roof_idx=0, door_x=85, is_foundry=True)
    ground = place_depth(ground, depth, spr_ore_crate((168, 178, 194)), 342, 344)
    ground = place_depth(ground, depth, spr_ore_crate((242, 196, 68)),  342, 366)
    ground = place_depth(ground, depth, spr_ore_crate((214, 126, 64)),  342, 388)

    ground = draw_ore_trade_plaza(ground, depth, th)
    ground = stamp_building(ground, roofs, build_toolshop(),  580, 332, depth, th, path_mask, roof_idx=1, door_x=62)
    ground = stamp_building(ground, roofs, build_bakery(),    814, 334, depth, th, path_mask, roof_idx=2, door_x=51)
    ground = draw_mushroom_garden(ground)
    ground = stamp_building(ground, roofs, build_council(),  1062, 314, depth, th, path_mask, roof_idx=0, door_x=75)
    ground = stamp_building(ground, roofs, build_assay(),    1268, 314, depth, th, path_mask, roof_idx=2, door_x=72)
    # Grand 368x132 Dwarven Mead & Feasting Hall (with Y-sorted outdoor stout kegs beside east wall!)
    ground = stamp_building(ground, roofs, build_meadhall(),  166, 480, depth, th, path_mask, roof_idx=1, door_x=199, is_meadhall=True)
    ground = place_depth(ground, depth, spr_barrel(), 538, 566)
    ground = place_depth(ground, depth, spr_barrel(), 538, 584)

    # East Mountain Mule & Sheep Stables (gate sits right beside Avenue 3!)
    barn = build_stone_hall(158, 62, door_x=66, door_w=26, stone_floor=True, seed=140)
    bd = ImageDraw.Draw(barn)
    for sx in (14, 62, 110):
        bd.rectangle([sx, 22, sx + 34, 48], fill=rgba((212, 174, 78)), outline=rgba(WOOD["o"]))
        for hy in range(25, 46, 5):
            bd.line([(sx + 2, hy), (sx + 32, hy)], fill=rgba((176, 136, 52)))
    ground = stamp_building(ground, roofs, barn, 1268, 474, depth, th, path_mask, roof_idx=1, door_x=79, is_stables=True)
    d = ImageDraw.Draw(ground, "RGBA")
    draw_split_rail_fence(d, 1270, 536, 1422, 614, gate_gaps_bottom=[(1332, 1362)], depth=depth)
    d.rectangle([1384, 542, 1412, 554], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
    d.rectangle([1386, 544, 1410, 552], fill=rgba(th["water"]["mid"]))

    ground = stamp_building(ground, roofs, build_brewery(),   190, 756, depth, th, path_mask, roof_idx=2, door_x=56)
    ground = stamp_building(ground, roofs, build_masonry(),  1314, 658, depth, th, path_mask, roof_idx=0, door_x=56)

    # Hand-Chiseled SE Stonecutter's Masonry Yard (Y-sorted 3D beveled granite slabs!)
    for bx, by, bw, bh, ru in [
        (1320, 768, 28, 18, False), (1356, 764, 32, 20, True),
        (1394, 774, 24, 16, False), (1328, 800, 34, 20, True), (1372, 806, 26, 18, False),
    ]:
        ground = place_depth(ground, depth, spr_carved_stone_block(bw, bh, runic=ru), bx, by)
    ground = place_depth(ground, depth, spr_chopping_stump(), 1400, 800)

    # Textured Outdoor Timber & Cooperage Yard (Y-sorted props!)
    ground = place_depth(ground, depth, spr_sawhorse_beam(), 830, 472)
    ground = place_depth(ground, depth, spr_chopping_stump(), 888, 472)
    ground = place_depth(ground, depth, spr_log_stack(46, 18), 832, 500)
    ground = place_depth(ground, depth, spr_barrel(), 886, 498)
    ground = place_depth(ground, depth, spr_barrel(), 902, 502)

    # Ore Trade Wagon (Y-sorted so villagers walk properly BEHIND it on Avenue 2 and IN FRONT south of it!)
    ground = place_depth(ground, depth, spr_ore_wagon(), 592, 478, base_y=508)

    # 11. 12 VARIED ALL-STONE DWARVEN CLAN COTTAGES (6 cottages upgraded to 3 beds so ALL Dwarven miners sleep in village!)
    cottages = [
        (192,  656, 106, 78, (148, 62, 58),  (68, 98, 134),  (98, 52, 58),  (212, 174, 86), 3, (96, 164, 186)),
        (46,   532, 92,  78, (82, 114, 76),  (138, 86, 54),  (64, 92, 68),  (196, 174, 98), 2, None),
        (924,  526, 106, 84, (64, 92, 128),  (148, 64, 58),  (54, 74, 108), (222, 182, 78), 3, (176, 126, 62)),
        (584,  526, 114, 84, (168, 72, 48),  (86, 98, 116),  (118, 54, 44), (228, 186, 76), 3, (158, 118, 66)),
        (806,  526, 106, 84, (62, 108, 122), (156, 78, 52),  (48, 86, 98),  (104, 214, 232),3, (168, 64, 74)),
        (1062, 526, 114, 84, (132, 48, 62),  (52, 114, 86),  (98, 42, 54),  (228, 188, 76), 3, (74, 144, 118)),
        (1062, 756, 104, 78, (124, 52, 58),  (146, 68, 64),  (96, 44, 48),  (216, 176, 86), 3, (176, 134, 62)),
        (310,  656, 104, 78, (98, 66, 124),  (136, 92, 58),  (78, 54, 98),  (218, 184, 96), 3, (84, 138, 118)),
        (312,  756, 106, 78, (56, 98, 132),  (62, 112, 128), (48, 82, 112), (218, 184, 88), 3, (88, 138, 168)),
        (1062, 656, 106, 78, (78, 112, 68),  (148, 108, 62), (62, 92, 58),  (204, 184, 96), 3, (158, 92, 64)),
        (1192, 656, 106, 78, (94, 102, 116), (118, 96, 84),  (74, 82, 96),  (212, 182, 92), 3, (112, 86, 148)),
        (1192, 756, 106, 78, (162, 92, 66),  (174, 124, 68), (118, 68, 48), (228, 196, 104),3, (68, 122, 146)),
    ]
    for ci, (cx, cy, cw, ch, q1, q2, rb, rbd, nb, q3) in enumerate(cottages):
        cot = build_stone_cottage(cw, ch, q1, q2, rb, rbd, variant=ci, beds=nb, q3=q3)
        ground = stamp_building(ground, roofs, cot, cx, cy, depth, th, path_mask, roof_idx=ci % 3, door_x=cw // 2)

    # 12. SW GOBLIN DISTRICT — ALL 4 GOBLIN BURROWS upgraded to 3 cots each (= 12 Goblin workers!) + mossy turf roofs!
    gob_shacks = [
        (52,  678, 50, 50, 3),
        (112, 678, 50, 50, 3),
        (52,  772, 50, 50, 3),
        (112, 772, 50, 50, 3),
    ]
    for gi, (gx, gy, gw, gh, gb) in enumerate(gob_shacks):
        sh = build_goblin_shack(gw, gh, beds=gb, seed=500 + gi)
        ground = stamp_building(ground, roofs, sh, gx, gy, depth, th, path_mask, roof_idx=2, door_x=gw // 2, is_goblin=True)
    # Y-sorted Goblin District flair: scrap-tinker crates, glowing crystal basket & stout kegs!
    ground = place_depth(ground, depth, spr_ore_crate((96, 224, 242)), 54, 658)
    ground = place_depth(ground, depth, spr_barrel(), 102, 658)
    ground = place_depth(ground, depth, spr_ore_crate((214, 126, 64)), 148, 658)
    ground = place_depth(ground, depth, spr_barrel(), 102, 754)
    ground = place_depth(ground, depth, spr_ore_crate((188, 112, 242)), 54, 754)

    # 13. Hand-Crafted Wrought-Iron & Brass Street Lampposts
    d = ImageDraw.Draw(ground, "RGBA")
    for lx, ly in [
        (140, 264), (376, 264), (562, 264), (724, 264), (960, 264), (1120, 264), (1236, 264),
        (140, 442), (376, 442), (562, 442), (724, 442), (806, 442), (1038, 442), (1236, 442),
        (140, 624), (426, 624), (562, 624), (724, 624), (806, 624), (1038, 624), (1236, 624),
        (170, 740), (426, 740), (1038, 740), (836, 694),
    ]:
        draw_iron_lantern(d, lx, ly, depth=depth)

    # 13b. Lush Alpine Undergrowth: Mossy Boulders, Heather Bushes, Ferns, Wildflowers & Reeds
    g_arr0 = np.asarray(ground)
    r0 = g_arr0[:, :, 0].astype(np.int16)
    g0 = g_arr0[:, :, 1].astype(np.int16)
    b0 = g_arr0[:, :, 2].astype(np.int16)
    is_open_grass = (g0 > r0 + 8) & (g0 >= b0 - 4) & (g0 > 24) & (b0 < 98)
    # Keep mine entrances, stables dirt pen, crystal cave, and fjord pier strictly clear
    for ex0, ey0, ex1, ey1 in [
        (110, 140, 620, 260),    # West Mines & Ore Hoist
        (640, 80, 960, 260),     # Grand Gate & Waterfall/Mill
        (1140, 130, 1380, 260),  # Crystal Cave
        (1260, 520, 1440, 636),  # Stables Paddock
        (450, 690, 1030, 864),   # Southern Fjord & Pier
        (920, 326, 1044, 424),   # Mushroom & Root-Crop Garden
    ]:
        is_open_grass[max(0, ey0):min(H, ey1), max(0, ex0):min(W, ex1)] = False

    def grass_clear(cx, cy, pad=10):
        x0, y0 = max(0, cx - pad), max(0, cy - pad)
        x1, y1 = min(W, cx + pad + 1), min(H, cy + pad + 1)
        if x1 <= x0 or y1 <= y0:
            return False
        return bool(is_open_grass[y0:y1, x0:x1].all())

    urg = random.Random(9091)
    blade_cols = [th["blade_dark"], th["blade_mid"], th["blade_hi"]]
    bush_ramp = th["spruce"][:4]
    bush_ramp_alt = th["pine"][:4]
    alpine_oak_ramp = (
        [(18, 42, 32), (30, 68, 46), (48, 96, 60), (74, 128, 78), (110, 160, 100)]
        if theme_name == "glade" else
        [(24, 56, 38), (42, 88, 54), (66, 124, 72), (98, 158, 92), (136, 192, 118)]
    )
    willow_ramp = (
        [(18, 46, 38), (32, 74, 54), (52, 106, 72), (78, 138, 92), (114, 170, 116)]
        if theme_name == "glade" else
        [(24, 60, 48), (44, 96, 68), (68, 132, 88), (100, 166, 110), (138, 198, 136)]
    )
    trunk_cols = [(44, 30, 26), (68, 48, 38), (94, 68, 52)]
    alpine_flowers = [(238, 218, 136), (176, 224, 244), (196, 160, 232), (242, 242, 236)]

    # Scattered mossy alpine boulders on grassy ledges & village margins
    for _ in range(95):
        bx = urg.randint(24, W - 24)
        by = urg.randint(180, H - 22)
        if grass_clear(bx, by, pad=10):
            ps.draw_mossy_boulder(
                ground, bx, by, urg.randint(5, 8), th["stone"], th["moss"],
                blade_cols, (12, 20, 24), seed=bx * 19 + by
            )
            is_open_grass[max(0, by - 9):min(H, by + 9), max(0, bx - 9):min(W, bx + 9)] = False

    # Alpine ferns & wildflowers across green meadows and cliff toes
    gd_u = ImageDraw.Draw(ground, "RGBA")
    for _ in range(280):
        fx = urg.randint(16, W - 16)
        fy = urg.randint(170, H - 16)
        if grass_clear(fx, fy, pad=5):
            if urg.random() < 0.56:
                ps._draw_fern_clump(gd_u, fx, fy, blade_cols)
            else:
                ps._draw_flower_clump(gd_u, fx, fy, blade_cols, alpine_flowers, urg)

    # Lush alpine shrubs & mountain berry bushes in clear green pockets
    bush_spots = []
    for _ in range(260):
        bx = urg.randint(20, W - 20)
        by = urg.randint(184, H - 20)
        if not grass_clear(bx, by, pad=9):
            continue
        if any((bx - ox) ** 2 + (by - oy) ** 2 < 24 ** 2 for ox, oy in bush_spots):
            continue
        bush_spots.append((bx, by))
        ramp_b = bush_ramp if urg.random() < 0.62 else bush_ramp_alt
        ps.draw_organic_bush(
            ground, bx, by, ramp_b, th["out_dark"], th["out_lit"],
            (10, 18, 22), seed=bx * 29 + by, berries=(urg.random() < 0.34)
        )
        if len(bush_spots) >= 68:
            break

    # Extra cattails & reeds framing the southern fjord banks
    for rx, ry in [(478, 742), (466, 788), (474, 836), (1006, 746), (1018, 794), (1012, 838)]:
        ps.draw_cattail_clump(gd_u, rx, ry, 5, blade_cols, th["water"]["back_refl"], seed=rx * 7 + ry)

    # 14. Volumetric Alpine Conifer + Mountain Oak + River Willow Forest
    trees = []  # (ty, tx, sc, kind)
    trng = random.Random(909)
    # Lush alpine conifers perched across the expanded NW & sweeping NE mountain shoulders (auto-hidden when cutaway is ON!)
    for tx in range(14, 260, 24):
        trees.append((trng.randint(42, 146), tx, trng.uniform(0.95, 1.28), "spruce" if trng.random() < 0.45 else "pine"))
    for tx in range(1332, W - 10, 24):
        trees.append((trng.randint(42, 152), tx, trng.uniform(0.95, 1.28), "spruce" if trng.random() < 0.45 else "pine"))
    for tx, ty in [
        (78, 224), (46, 272), (24, 336), (104, 184),
        (1446, 214), (1482, 268), (1500, 326),
    ]:
        trees.append((ty, tx, trng.uniform(0.88, 1.14), "spruce" if trng.random() < 0.5 else "pine"))
    for ty in range(92, H - 20, 28):
        if 412 <= ty <= 486:
            continue
        if not (520 <= ty <= 616) and not (670 <= ty <= 838):
            k_l = "oak" if trng.random() < 0.22 else ("spruce" if trng.random() < 0.5 else "pine")
            trees.append((ty, trng.randint(12, 38), trng.uniform(0.90, 1.20), k_l))
        k_r = "oak" if trng.random() < 0.22 else ("spruce" if trng.random() < 0.5 else "pine")
        trees.append((ty, trng.randint(W - 48, W - 12), trng.uniform(0.92, 1.22), k_r))
    # Southern border pines placed cleanly OUTSIDE the SW Goblin District & bottom lanes!
    for tx in (24, 42, 434, 456, 1268, 1308, 1352, 1396, 1442, 1486):
        trees.append((H - trng.randint(8, 18), tx, trng.uniform(0.86, 1.08), "spruce" if trng.random() < 0.5 else "pine"))
    # Riverbank & fjord willows in clear green pockets
    for wx, wy in [(722, 344), (722, 540), (806, 540), (452, 728), (1026, 728)]:
        if grass_clear(wx, wy, pad=8):
            trees.append((wy, wx, trng.uniform(0.90, 1.06), "willow"))
    # Lush alpine accent trees tucked into open green pockets across the valley
    for tx, ty in [
        (98, 356), (252, 304), (642, 314), (866, 316), (1024, 240), (1076, 232), (1138, 298), (1340, 298),
        (92, 496), (684, 496), (978, 496), (1120, 496), (1448, 434), (1454, 636),
        (94, 404), (394, 298), (602, 236), (1006, 296), (1412, 296), (1458, 366),
        (610, 566), (702, 608), (826, 610), (1006, 608), (1208, 606), (1452, 526),
        (1456, 718), (1456, 798),
    ]:
        if grass_clear(tx, ty, pad=9):
            roll = trng.random()
            kind = "oak" if roll < 0.34 else ("spruce" if roll < 0.68 else "pine")
            trees.append((ty, tx, trng.uniform(0.82, 1.04), kind))

    trees.sort()
    tree_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tsd = ImageDraw.Draw(tree_sh)
    for ty, tx, sc, kind in trees:
        rs = int((19 if kind in ("oak", "willow") else 16) * sc)
        tsd.ellipse([tx - rs, ty - 4, tx + rs + 3, ty + 7], fill=(10, 18, 22, 108))
    ground = Image.alpha_composite(ground, tree_sh)
    for ty, tx, sc, kind in trees:
        if kind == "oak":
            r_o = max(12, int(16 * sc))
            tile, ox, oy = ps.make_organic_oak_tile(r_o, alpine_oak_ramp, trunk_cols, th["out_dark"], th["out_lit"], seed=tx * 31 + ty * 17)
            canopy.alpha_composite(tile, (tx - ox, ty - oy))
            depth.add_sprite(tile, tx - ox, ty - oy, base_y=ty, channel="world", snow="canopy")
        elif kind == "willow":
            r_w = max(13, int(16 * sc))
            tile, ox, oy = ps.make_organic_willow_tile(r_w, willow_ramp, th["out_dark"], th["out_lit"], seed=tx * 29 + ty * 13)
            canopy.alpha_composite(tile, (tx - ox, ty - oy))
            depth.add_sprite(tile, tx - ox, ty - oy, base_y=ty, channel="world", snow="canopy")
        else:
            draw_volumetric_conifer(ground, canopy, tx, ty, sc, spruce=(kind == "spruce"), th=th, depth=depth)

    # Save assets
    ground.save(os.path.join(OUT, f"kragdur_composite_base{suffix}.png"))
    canopy.save(os.path.join(OUT, f"kragdur_canopy{suffix}.png"))
    mountain_interior.save(os.path.join(OUT, f"kragdur_mountain_interior{suffix}.png"))
    if suffix == "":
        roofs.save(os.path.join(OUT, "kragdur_roofs.png"))
        depth.export("kragdur", OUT, QML_OUT, "KragdurDepthData.js", variant="glade", emit_snow=True, snow_style="village")

        # Full composite preview (Closed Mountain Face) + Cutaway Preview (Opened Mountain Interior!)
        full_prev = ground.copy()
        cart_im = Image.open(os.path.join(OUT, "krag_minecart.png")).convert("RGBA")
        barge_im = Image.open(os.path.join(OUT, "krag_ore_barge.png")).convert("RGBA")
        draw_list = [(it["base_y"], it["x"], it["y"], it["img"]) for it in depth._world_items]
        draw_list.append((244, 512, 230, cart_im))
        draw_list.append((820, 756, 814, barge_im))
        draw_list.sort(key=lambda t: t[0])
        for _z, dx, dy, im_d in draw_list:
            _composite_clipped(full_prev, im_d, dx, dy)
        prev_dir = "/home/turtyl/.gemini/antigravity/brain/7ec3260c-c4ba-499e-b596-b10986727f9c/scratch"
        os.makedirs(prev_dir, exist_ok=True)
        full_prev.save(os.path.join(prev_dir, "kragdur_live_full_preview.png"))

        # Opened Mountain Cutaway Preview (hiding mountain-top trees, overlaying mountain_interior!)
        open_prev = ground.copy()
        open_prev.alpha_composite(mountain_interior, (0, 0))
        for z_it, dx, dy, im_d in draw_list:
            cx_it = dx + im_d.width // 2
            if 0 <= cx_it < W and 0 <= z_it < H and cliff_mask[min(H - 1, max(0, int(z_it) - 4)), cx_it]:
                continue
            _composite_clipped(open_prev, im_d, dx, dy)
        open_prev.save(os.path.join(prev_dir, "kragdur_mountain_open_preview.png"))

        # Seasonal Alpine Snow Blanket + Pixel-Exact Snow Trail Mask
        barr = np.asarray(ground)
        rc, gc, bc = barr[:, :, 0].astype(np.int16), barr[:, :, 1].astype(np.int16), barr[:, :, 2].astype(np.int16)
        is_grass = (gc > rc + 7) & (gc >= bc - 6) & (gc > 18) & (bc < 94)
        indoor = np.zeros((H, W), dtype=bool)
        indoor[cliff_mask] = True
        for bx0, by0, bx1, by1 in [
            (402, 290, 556, 436), (932, 334, 1028, 426),
            (166, 320, 336, 426), (580, 332, 704, 426), (814, 334, 916, 426),
            (1062, 314, 1212, 426), (1268, 314, 1412, 426), (166, 480, 534, 612),
            (1268, 474, 1426, 536), (190, 756, 302, 834), (1314, 658, 1426, 748),
            (870, 650, 950, 714),
        ]:
            indoor[max(0, by0):min(H, by1), max(0, bx0):min(W, bx1)] = True
        for cx, cy, cw, ch, *_ in cottages:
            indoor[max(0, cy):min(H, cy + ch), max(0, cx):min(W, cx + cw)] = True
        for gx, gy, gw, gh, _ in gob_shacks:
            indoor[max(0, gy):min(H, gy + gh), max(0, gx):min(W, gx + gw)] = True

        n_drift = 0.65 * value_noise(W, H, 54, 83) + 0.35 * value_noise(W, H, 18, 97)
        gs = is_grass & (~indoor)
        snow_g = np.zeros((H, W, 4), dtype=np.uint8)
        snow_g[gs] = (224, 236, 248, 215)
        snow_g[gs & (n_drift > 0.56)] = (242, 248, 255, 228)
        snow_g[gs & (n_drift < 0.36)] = (194, 214, 236, 205)
        snow_im = Image.fromarray(snow_g, "RGBA")
        snow_im.save(os.path.join(OUT, "kragdur_snow_ground.png"))
        save_snow_trail_mask(snow_im, os.path.join(OUT, "kragdur_snow_trail_mask.png"), thresh=160)

        # Directional alpine snowdrifts on roofs (ridge cap + shingle-row frost + eave lip, NO cow-print blobs!)
        rarr = np.asarray(roofs)
        ra = rarr[:, :, 3]
        rr, rg, rb = rarr[:, :, 0].astype(np.int16), rarr[:, :, 1].astype(np.int16), rarr[:, :, 2].astype(np.int16)
        is_glow_win = ((rr > 220) & (rg > 175) & (rb < 140)) | ((rb > 215) & (rg > 195))
        roof_solid = ra > 180
        top_depth = np.zeros((H, W), dtype=np.int16)
        for y in range(H):
            top_depth[y] = np.where(roof_solid[y], 1 if y == 0 else np.minimum(top_depth[y - 1] + 1, 100), 0)
        bot_depth = np.zeros((H, W), dtype=np.int16)
        for y in range(H - 1, -1, -1):
            bot_depth[y] = np.where(roof_solid[y], 1 if y == H - 1 else np.minimum(bot_depth[y + 1] + 1, 100), 0)
        n_fine = value_noise(W, H, 8, 131)
        snow_r = np.zeros((H, W, 4), dtype=np.uint8)
        ridge_cap = roof_solid & ~is_glow_win & (top_depth >= 1) & (top_depth <= 7) & ((top_depth <= 4) | (n_fine > 0.30))
        shingle_frost = roof_solid & ~is_glow_win & (top_depth > 7) & (bot_depth > 3) & ((top_depth % 4) <= 1) & (n_fine > 0.44)
        eave_lip = roof_solid & ~is_glow_win & (bot_depth >= 1) & (bot_depth <= 3) & (n_fine > 0.34)
        snow_r[shingle_frost] = (224, 236, 250, 128)
        snow_r[eave_lip] = (232, 242, 252, 185)
        snow_r[ridge_cap] = (242, 248, 255, 224)
        snow_r[ridge_cap & (top_depth >= 5)] = (208, 226, 246, 196)
        Image.fromarray(snow_r, "RGBA").save(os.path.join(OUT, "kragdur_snow_roofs.png"))

        carr = np.asarray(canopy)
        ca = carr[:, :, 3] > 180
        clum = 0.299 * carr[:, :, 0] + 0.587 * carr[:, :, 1] + 0.114 * carr[:, :, 2]
        snow_c = np.zeros((H, W, 4), dtype=np.uint8)
        snow_c[ca & (clum > 98)] = (242, 248, 255, 225)
        snow_c[ca & (clum > 70) & (clum <= 98) & (n_drift > 0.46)] = (208, 226, 244, 165)
        Image.fromarray(snow_c, "RGBA").save(os.path.join(OUT, "kragdur_snow_canopy.png"))
        print("Saved Kragdur snow ground, snow roofs, snow canopy, trail mask & full composite preview.")
    else:
        # Warm golden-hour directional lift on sunlit granite/roof highlights
        s_arr = np.asarray(ground).astype(np.float32)
        lum = 0.299 * s_arr[:, :, 0] + 0.587 * s_arr[:, :, 1] + 0.114 * s_arr[:, :, 2]
        hi = np.clip((lum - 42.0) / 140.0, 0.0, 1.0)
        s_arr[:, :, 0] = np.clip(s_arr[:, :, 0] + hi * 22.0, 0, 255)
        s_arr[:, :, 1] = np.clip(s_arr[:, :, 1] + hi * 11.0, 0, 255)
        s_arr[:, :, 2] = np.clip(s_arr[:, :, 2] - hi * 10.0, 0, 255)
        Image.fromarray(s_arr.astype(np.uint8), "RGBA").save(os.path.join(OUT, f"kragdur_composite_base{suffix}.png"))
        depth.export("kragdur", OUT, QML_OUT, "KragdurDepthData.js", variant="sunlit", emit_snow=False)
    print(f"Built Kragdur [{theme_name}] world art in {OUT}!")


if __name__ == "__main__":
    build_kragdur_world("glade", "")
    build_kragdur_world("sunlit", "_sunlit")
