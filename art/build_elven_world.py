"""Imladris Glade (Elven Valley) - Hand-Textured Forest Rivendell World Art Pipeline.

Crafted with rich, weathered pixel-art structure and deep woodland harmony:
- NO artificial retaining wall across the top: dense undulating autumn-beech, mallorn,
  weeping-willow, and cedar woods flow organically from the north, with two localized
  mossy boulder-and-fern waterfall grottos where the cascades tumble into emerald pools.
- Warm, weathered Rivendell half-timbered architecture: staggered mossy sandstone ashlar
  masonry interlaced with carved dark-walnut & golden-cedar arches, climbing ivy & autumn
  vines, cozy lantern-warm interiors, rich wood plank & mosaic floors, and textured
  moss-dappled flared roofs.
- Organic S-curving forest river crossed by 3 perpendicular arched timber footbridges
  and soft mossy stepping-stone woodland trails (zero trails through buildings).
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import pixel_style as ps
import prop_style as eps
from depth_layers import DepthBank, OffsetDraw, save_snow_trail_mask

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'app', 'assets')
QML_OUT = os.path.join(ROOT, 'desktop_widget')
W, H = 1536, 864
random.seed(41)

ELVEN_THEMES = {
    'glade': {
        'grass_ramp': np.array([
            [22, 46, 38], [32, 64, 42], [46, 86, 46],
            [66, 108, 52], [90, 130, 58], [118, 152, 68],
        ], dtype=np.uint8),
        'blade_dark': (28, 56, 38),
        'blade_mid': (54, 92, 48),
        'blade_hi': (106, 142, 62),
        'trail': dict(dirt_d=(102, 76, 54), dirt_b=(132, 102, 72), dirt_l=(158, 128, 92), edge=(72, 54, 38)),
        'water': dict(
            abyss=(16, 46, 60), deep=(24, 68, 86), mid=(38, 98, 114),
            shallow=(56, 122, 112), shelf=(74, 126, 98),
            sky_lo=(74, 148, 162), sky_hi=(112, 184, 194), sky_peak=(154, 212, 218),
            foam=(198, 236, 232), bank_mud=(46, 38, 30), bank_wet=(30, 50, 38), back_refl=(14, 34, 44),
        ),
        'ramps': {
            'gold': [(82, 48, 22), (124, 76, 28), (168, 112, 38), (206, 156, 54), (234, 198, 96)],
            'copper': [(70, 32, 24), (108, 50, 30), (148, 74, 38), (184, 108, 50), (218, 148, 78)],
            'mallorn': [(26, 62, 42), (44, 92, 50), (78, 126, 60), (132, 164, 70), (188, 202, 104)],
            'emerald': [(16, 40, 34), (26, 64, 42), (42, 92, 50), (68, 122, 60), (106, 154, 76)],
            'willow': [(20, 52, 42), (34, 78, 52), (56, 108, 66), (88, 142, 82), (130, 178, 106)],
            'cedar': [(12, 30, 32), (20, 48, 44), (32, 72, 54), (54, 98, 68), (84, 128, 84)],
        },
        'stone': dict(o=(24, 28, 32), dd=(48, 54, 58), d=(72, 78, 80), b=(102, 106, 104), l=(134, 136, 128), hl=(168, 168, 154)),
        'moss': [(38, 72, 42), (66, 108, 50), (102, 142, 62)],
        'forest_vignette': 0.34,
        'out_dark': (14, 26, 24),
        'out_lit': (30, 52, 36),
    },
    'sunlit': {
        'grass_ramp': np.array([
            [30, 68, 44], [44, 92, 50], [62, 114, 56],
            [84, 138, 62], [110, 162, 72], [140, 188, 86],
        ], dtype=np.uint8),
        'blade_dark': (38, 78, 44),
        'blade_mid': (70, 122, 56),
        'blade_hi': (122, 170, 76),
        'trail': dict(dirt_d=(122, 92, 66), dirt_b=(154, 122, 88), dirt_l=(180, 148, 110), edge=(88, 66, 48)),
        'water': dict(
            abyss=(14, 56, 80), deep=(22, 84, 112), mid=(36, 118, 144),
            shallow=(56, 146, 144), shelf=(78, 152, 122),
            sky_lo=(74, 168, 192), sky_hi=(118, 204, 218), sky_peak=(166, 230, 238),
            foam=(214, 248, 244), bank_mud=(58, 48, 36), bank_wet=(38, 72, 44), back_refl=(14, 42, 60),
        ),
        'ramps': {
            'gold': [(92, 54, 24), (140, 86, 32), (188, 128, 40), (226, 174, 60), (250, 216, 108)],
            'copper': [(78, 36, 28), (122, 56, 34), (166, 82, 42), (202, 118, 56), (234, 160, 88)],
            'mallorn': [(32, 78, 50), (54, 112, 62), (96, 150, 74), (158, 192, 84), (218, 228, 126)],
            'emerald': [(18, 56, 42), (30, 86, 52), (48, 118, 64), (78, 152, 78), (122, 188, 100)],
            'willow': [(24, 70, 52), (40, 102, 66), (64, 138, 82), (102, 174, 104), (150, 212, 136)],
            'cedar': [(14, 38, 38), (24, 62, 50), (38, 90, 62), (62, 120, 76), (94, 150, 96)],
        },
        'stone': dict(o=(30, 32, 38), dd=(58, 64, 70), d=(86, 90, 94), b=(118, 120, 118), l=(150, 150, 144), hl=(184, 182, 170)),
        'moss': [(46, 94, 48), (78, 132, 58), (118, 168, 72)],
        'forest_vignette': 0.22,
        'out_dark': (16, 34, 30),
        'out_lit': (36, 68, 44),
    },
}

# --------------------------------------------------------------------------
# Warm Forest-Rivendell Palette (earthy weathered sandstone, carved cedar & moss)
# --------------------------------------------------------------------------
GRASS = dict(
    dd=(18, 56, 38),
    d=(28, 78, 46),
    b=(40, 102, 54),
    l=(60, 126, 64),
    ll=(94, 154, 74),
)
TRAIL = dict(
    edge=(44, 68, 42),
    dirt_d=(102, 82, 58),
    dirt_b=(132, 108, 78),
    dirt_l=(158, 134, 98),
    stone_d=(146, 138, 122),
    stone_b=(178, 168, 148),
    stone_l=(206, 196, 174),
)
ROCK = dict(
    o=(32, 30, 34),
    dd=(58, 60, 62),
    d=(86, 86, 84),
    b=(116, 114, 106),
    l=(148, 144, 132),
    moss=(48, 108, 56),
    moss_l=(82, 146, 70),
)
WATER = dict(
    deep=(14, 74, 96),
    b=(22, 108, 128),
    l=(46, 144, 156),
    ll=(106, 196, 202),
    foam=(232, 250, 248),
)
# Rich carved walnut/cedar timber framing (gives warm character & structure!)
TIMBER = dict(
    o=(42, 26, 24),
    dd=(76, 48, 34),
    d=(104, 68, 44),
    b=(138, 96, 62),
    l=(172, 128, 84),
    hl=(204, 164, 112),
)
# Warm weathered Rivendell sandstone-ochre masonry (NO sterile bright white/grey!)
SANDSTONE = dict(
    o=(44, 34, 34),
    mortar=(98, 88, 76),
    d=(132, 120, 102),
    b=(162, 150, 128),
    l=(188, 176, 152),
    hl=(212, 200, 174),
)
# Weathered dark slate-sandstone for the Silver-Forge smithy
FORGESTONE = dict(
    o=(34, 32, 38),
    mortar=(64, 64, 72),
    d=(88, 90, 98),
    b=(114, 116, 124),
    l=(142, 144, 150),
    hl=(170, 170, 174),
)
GOLD = dict(
    o=(68, 44, 20),
    d=(156, 112, 38),
    b=(204, 160, 62),
    l=(234, 198, 96),
    hl=(252, 232, 154),
)
TEAL = dict(
    o=(20, 42, 46),
    d=(36, 86, 86),
    b=(56, 120, 114),
    l=(90, 158, 144),
    hl=(140, 198, 180),
)
IVY = dict(d=(24, 68, 40), b=(42, 106, 54), l=(74, 148, 68), hl=(118, 182, 86))
FLOOR_WOOD = [(174, 130, 88), (184, 140, 96), (166, 122, 82), (192, 148, 102)]
FLOOR_WOOD_HL = (206, 164, 116)
FLOOR_SEAM = (118, 82, 54)
FLOOR_STONE = [(154, 144, 126), (164, 154, 136), (146, 136, 118), (172, 162, 142)]
FLOOR_FORGE = [(104, 104, 112), (112, 112, 120), (96, 98, 106), (118, 118, 126)]
OUTL = (36, 26, 30)

# Lush Rivendell Forest Canopy Ramps
LEAF_GOLD = [(92, 54, 24), (140, 86, 32), (188, 128, 40), (226, 174, 60), (250, 216, 108)]
LEAF_COPPER = [(78, 36, 28), (122, 56, 34), (166, 82, 42), (202, 118, 56), (234, 160, 88)]
LEAF_MALLORN = [(32, 78, 50), (54, 112, 62), (96, 150, 74), (158, 192, 84), (218, 228, 126)]
LEAF_EMERALD = [(16, 56, 42), (26, 84, 52), (42, 116, 64), (70, 148, 78), (114, 184, 98)]
LEAF_WILLOW = [(22, 70, 52), (36, 100, 66), (58, 134, 82), (94, 168, 102), (142, 204, 132)]
CEDAR = [(12, 42, 38), (20, 64, 50), (32, 88, 62), (52, 116, 76)]
SILVER_BARK = [(108, 110, 114), (162, 164, 166), (208, 208, 204)]
WARM_BARK = [(52, 32, 28), (84, 52, 38), (118, 76, 52)]


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def value_noise(w, h, cell, seed):
    r = np.random.default_rng(seed)
    gw, gh = w // cell + 3, h // cell + 3
    g = (r.random((gh, gw)) * 255).astype(np.uint8)
    im = Image.fromarray(g).resize((gw * cell, gh * cell), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32)[:h, :w] / 255.0


def erode(mask_img, n=1):
    for _ in range(n):
        mask_img = mask_img.filter(ImageFilter.MinFilter(3))
    return mask_img


def dilate(mask_img, n=1):
    for _ in range(n):
        mask_img = mask_img.filter(ImageFilter.MaxFilter(3))
    return mask_img


def add_outline(img, color=OUTL, alpha_thresh=10):
    a = img.split()[3].point(lambda v: 255 if v > alpha_thresh else 0)
    ring = Image.eval(dilate(a), lambda v: v)
    ring_np = (np.asarray(ring) > 0) & (np.asarray(a) == 0)
    arr = np.asarray(img).copy()
    arr[ring_np] = rgba(color)
    return Image.fromarray(arr)


def sphere(d, cx, cy, r, ramp):
    def e(x, y, rr, c):
        d.ellipse([round(x - rr), round(y - rr), round(x + rr), round(y + rr)], fill=rgba(c))
    e(cx, cy, r, ramp[0])
    e(cx - r * 0.10, cy - r * 0.12, r * 0.88, ramp[1])
    e(cx - r * 0.24, cy - r * 0.30, r * 0.62, ramp[2])
    e(cx - r * 0.34, cy - r * 0.44, r * 0.36, ramp[3])
    if r >= 5 and len(ramp) > 4:
        e(cx - r * 0.42, cy - r * 0.52, max(1.0, r * 0.16), ramp[4])


def paste_with_shadow(base, sprite, x, y, off=(2, 3), strength=0.66):
    a = np.asarray(sprite.split()[3]) > 20
    barr = np.asarray(base).copy()
    h, w = a.shape
    sx, sy = x + off[0], y + off[1]
    y0, y1 = max(0, -sy), min(h, barr.shape[0] - sy)
    x0, x1 = max(0, -sx), min(w, barr.shape[1] - sx)
    if y1 > y0 and x1 > x0:
        sub_a = a[y0:y1, x0:x1]
        sub_b = barr[sy + y0:sy + y1, sx + x0:sx + x1]
        m = sub_a & (sub_b[:, :, 3] > 0)
        sub_b[m, :3] = (sub_b[m, :3] * strength).astype(np.uint8)
    out = Image.fromarray(barr)
    out.alpha_composite(sprite, (x, y))
    return out


def spr(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def place(base, sprite, x, y, shadow=True):
    if shadow:
        return paste_with_shadow(base, sprite, x, y, (1, 2), 0.72)
    base.alpha_composite(sprite, (x, y))
    return base


def quad_curve(p0, p1, p2, steps=20):
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((int(round(x)), int(round(y))))
    return pts


# --------------------------------------------------------------------------
# Warm Hand-Crafted Woodland Elven Furniture Sprites
# --------------------------------------------------------------------------
def elven_bed(silk_col, w=18, h=26):
    im, d = spr(w, h)
    q_d, q_b, q_l = shade(silk_col, 0.72), silk_col, shade(silk_col, 1.22)
    d.rounded_rectangle([0, 1, w - 1, 6], radius=2, fill=rgba(TIMBER['d']))
    d.arc([2, -1, w - 3, 7], 180, 360, fill=rgba(GOLD['l']))
    d.rectangle([1, 6, w - 2, h - 4], fill=rgba((232, 224, 206)))
    d.rounded_rectangle([3, 7, w - 4, 11], radius=2, fill=rgba((246, 240, 226)))
    d.rectangle([1, 12, w - 2, h - 4], fill=rgba(q_b))
    d.rectangle([1, 12, w - 2, 13], fill=rgba(GOLD['hl']))
    d.line([(1, 14), (w - 2, 14)], fill=rgba(q_l))
    d.line([(w - 3, 15), (w - 3, h - 5)], fill=rgba(q_d))
    for yy in range(16, h - 5, 4):
        for xx in range(4, w - 4, 4):
            d.point((xx, yy), fill=rgba(q_d))
    d.rectangle([1, h - 4, w - 2, h - 2], fill=rgba(q_d))
    d.rectangle([0, h - 2, w - 1, h - 1], fill=rgba(TIMBER['dd']))
    return add_outline(im, OUTL)


def elven_table(w, h, items=()):
    im, d = spr(w, h + 4)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=3, fill=rgba(TIMBER['l']))
    d.line([(2, 0), (w - 3, 0)], fill=rgba(TIMBER['hl']))
    for yy in range(3, h - 1, 4):
        d.line([(2, yy), (w - 3, yy)], fill=rgba(TIMBER['b']))
    d.rectangle([2, h, w - 3, h + 1], fill=rgba(TIMBER['d']))
    d.rectangle([2, h + 2, 3, h + 3], fill=rgba(TIMBER['o']))
    d.rectangle([w - 4, h + 2, w - 3, h + 3], fill=rgba(TIMBER['o']))
    for kind, x, y in items:
        if kind == 'scroll':
            d.rectangle([x, y, x + 8, y + 5], fill=rgba((242, 232, 204)))
            d.line([(x + 2, y + 2), (x + 6, y + 2)], fill=rgba((116, 98, 120)))
            d.line([(x + 2, y + 4), (x + 5, y + 4)], fill=rgba((116, 98, 120)))
        elif kind == 'chalice':
            d.rectangle([x, y, x + 2, y + 3], fill=rgba(GOLD['l']))
            d.point((x + 1, y), fill=rgba(GOLD['hl']))
        elif kind == 'lembas':
            d.ellipse([x, y, x + 7, y + 5], fill=rgba((62, 130, 66)))
            d.rectangle([x + 2, y + 1, x + 5, y + 3], fill=rgba((234, 192, 102)))
        elif kind == 'vial':
            d.rectangle([x, y + 1, x + 3, y + 4], fill=rgba((104, 214, 208)))
            d.point((x + 1, y + 1), fill=rgba((228, 252, 252)))
        elif kind == 'candle':
            d.rectangle([x, y + 2, x + 1, y + 4], fill=rgba((244, 236, 218)))
            d.point((x, y + 1), fill=rgba((255, 220, 108)))
            d.point((x + 1, y), fill=rgba((255, 248, 204)))
        elif kind == 'gem':
            d.point((x + 1, y + 3), fill=rgba(FORGESTONE['d'])); d.point((x + 2, y + 3), fill=rgba(FORGESTONE['d']))
            d.line([(x + 2, y), (x + 2, y + 2)], fill=rgba((188, 234, 246)))
            d.line([(x + 1, y + 1), (x + 1, y + 2)], fill=rgba((96, 184, 208)))
            d.line([(x + 3, y + 1), (x + 3, y + 2)], fill=rgba((62, 134, 162)))
        elif kind == 'flower':
            d.ellipse([x, y + 1, x + 4, y + 5], fill=rgba((54, 126, 68)))
            d.point((x + 2, y + 1), fill=rgba((250, 246, 234)))
            d.point((x + 1, y + 3), fill=rgba((246, 210, 88)))
    return add_outline(im, OUTL)


def elven_rug(w, h, base, border, oval=True):
    im, d = spr(w, h)
    if oval:
        d.ellipse([0, 0, w - 1, h - 1], fill=rgba(border))
        d.ellipse([2, 2, w - 3, h - 3], fill=rgba(base))
        d.ellipse([5, 4, w - 6, h - 5], outline=rgba(GOLD['l']))
        cx, cy = w // 2, h // 2
        d.polygon([(cx, cy - 4), (cx + 5, cy), (cx, cy + 4), (cx - 5, cy)], fill=rgba(GOLD['hl']))
    else:
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=4, fill=rgba(border))
        d.rounded_rectangle([2, 2, w - 3, h - 3], radius=3, fill=rgba(base))
        d.rounded_rectangle([4, 4, w - 5, h - 5], radius=2, outline=rgba(GOLD['l']))
    return im


def elven_bookshelf(w=26, h=15):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(TIMBER['dd']))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(TIMBER['l']))
    cols = [(52, 118, 122), (76, 86, 152), (176, 134, 52), (128, 66, 98), (58, 134, 86), (212, 196, 164)]
    for sy in (2, 8):
        x, i = 2, sy
        while x < w - 3:
            bw = 2 + (i % 2)
            c = cols[i % len(cols)]
            d.rectangle([x, sy, x + bw - 1, sy + 4], fill=rgba(c))
            x += bw + 1; i += 1
        d.line([(1, sy + 5), (w - 2, sy + 5)], fill=rgba(TIMBER['b']))
    return add_outline(im, OUTL)


def elven_brazier(blue_flame=False):
    im, d = spr(12, 14)
    d.rectangle([4, 9, 7, 13], fill=rgba(TIMBER['d']))
    d.ellipse([1, 4, 10, 9], fill=rgba(GOLD['b']), outline=rgba(GOLD['d']))
    if blue_flame:
        d.ellipse([3, 2, 8, 7], fill=rgba((86, 204, 246)))
        d.point((5, 3), fill=rgba((244, 254, 255)))
    else:
        d.ellipse([3, 2, 8, 7], fill=rgba((246, 144, 46)))
        d.point((5, 3), fill=rgba((255, 246, 198)))
    return add_outline(im, OUTL)


def elven_hearth(w=20, h=20):
    im, d = spr(w, h)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=3, fill=rgba(SANDSTONE['b']))
    for yy in range(4, h - 2, 5):
        d.line([(1, yy), (w - 2, yy)], fill=rgba(SANDSTONE['mortar']))
    d.line([(2, 0), (w - 3, 0)], fill=rgba(SANDSTONE['hl']))
    d.rounded_rectangle([4, 7, w - 5, h - 2], radius=4, fill=rgba((38, 26, 28)))
    d.ellipse([6, 12, w - 7, h - 2], fill=rgba((240, 122, 36)))
    d.ellipse([7, 14, w - 8, h - 2], fill=rgba((254, 198, 78)))
    d.point((w // 2, 15), fill=rgba((255, 248, 206)))
    return add_outline(im, OUTL)


def elven_harp():
    im, d = spr(13, 17)
    d.line([(3, 2), (3, 14)], fill=rgba(GOLD['l']), width=2)
    d.arc([2, 1, 12, 11], 250, 45, fill=rgba(GOLD['hl']), width=2)
    d.line([(4, 13), (10, 8)], fill=rgba(GOLD['b']), width=2)
    for sx in (5, 7, 9):
        d.line([(sx, 4), (sx, 11 - (sx - 5) // 2)], fill=rgba((246, 242, 224)))
    return add_outline(im, OUTL)


def elven_plant(glow=False):
    im, d = spr(11, 13)
    d.rectangle([3, 8, 7, 11], fill=rgba(TIMBER['b']))
    d.line([(2, 8), (8, 8)], fill=rgba(TIMBER['hl']))
    sphere(d, 5, 5, 4, LEAF_MALLORN)
    if glow:
        d.point((4, 3), fill=rgba((252, 250, 236)))
        d.point((7, 4), fill=rgba((252, 222, 108)))
    return add_outline(im, OUTL)


def elven_stool():
    im, d = spr(8, 8)
    d.ellipse([0, 0, 7, 5], fill=rgba(TIMBER['l']))
    d.ellipse([1, 1, 6, 4], fill=rgba(TEAL['b']))
    d.point((1, 6), fill=rgba(TIMBER['d'])); d.point((6, 6), fill=rgba(TIMBER['d']))
    return add_outline(im, OUTL)


def elven_loom():
    im, d = spr(20, 18)
    d.rectangle([2, 1, 4, 16], fill=rgba(TIMBER['b']))
    d.rectangle([15, 1, 17, 16], fill=rgba(TIMBER['b']))
    d.rectangle([1, 2, 18, 4], fill=rgba(GOLD['l']))
    d.rectangle([5, 5, 14, 13], fill=rgba(TEAL['b']))
    for yy in (6, 9, 12):
        d.line([(5, yy), (14, yy)], fill=rgba(GOLD['hl']))
    return add_outline(im, OUTL)


# --------------------------------------------------------------------------
# Richly Textured Weathered Rivendell Half-Timbered & Mossy Sandstone Halls
# --------------------------------------------------------------------------
BACK, SIDE, FRONT = 22, 8, 10


def _draw_weathered_ashlar(d, x0, y0, x1, y1, pal, rnd, row_h=5, block_w=11):
    """Paints hand-textured staggered stone masonry with per-stone variation,
    weathered mortar joints, highlight bevels, and subtle mossy crevices."""
    y = y0
    ri = 0
    tones = (pal['d'], pal['b'], pal['b'], pal['l'])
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
                # Upper highlight edge & lower mortar seam
                if hh >= 3:
                    d.line([(bx0, y), (bx1, y)], fill=rgba(pal['hl'] if c == pal['l'] else pal['l']))
                d.line([(bx0, y + hh - 1), (bx1, y + hh - 1)], fill=rgba(pal['mortar']))
                if bx1 < x1:
                    d.line([(bx1, y), (bx1, y + hh - 1)], fill=rgba(pal['mortar']))
                # Occasional tiny lichen / moss fleck in stone corner
                if rnd.random() < 0.14 and hh >= 3:
                    d.point((bx0 + 1, y + hh - 2), fill=rgba(IVY['b']))
            x += block_w
        y += row_h
        ri += 1


def _draw_carved_timber_wall(d, x0, y0, x1, y1, rnd, log_h=5):
    """Paints rich carved cedar-and-walnut horizontal timber courses with wood grain & knots."""
    y = y0
    while y < y1:
        hh = min(log_h, y1 - y)
        d.rectangle([x0, y, x1, y + hh - 1], fill=rgba(TIMBER['b']))
        d.line([(x0, y), (x1, y)], fill=rgba(TIMBER['hl']))
        if hh > 2:
            d.line([(x0, y + 1), (x1, y + 1)], fill=rgba(TIMBER['l']))
        if hh > 3:
            d.line([(x0, y + hh - 2), (x1, y + hh - 2)], fill=rgba(TIMBER['d']))
        d.line([(x0, y + hh - 1), (x1, y + hh - 1)], fill=rgba(TIMBER['o']))
        for kx in range(x0 + 6 + rnd.randint(0, 8), x1 - 4, 18):
            d.point((kx, y + 2), fill=rgba(TIMBER['dd']))
        y += log_h


def woodland_elven_hall(w, h, door_x=None, shape='chamfer', floor_style='wood', wall_mode='timber', seed=1):
    """Builds a warm, richly textured Rivendell pavilion with weathered sandstone masonry
    or carved cedar timber, dark walnut half-timbered pilasters, arched amber/teal leaded
    windows, mossy foundation stones, creeping emerald & gold vines, and cozy shadowed floors."""
    rnd = random.Random(seed * 131 + w * 17 + h)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if door_x is None:
        door_x = w // 2
    door_w = 20
    cut = 13 if shape == 'octagon' else 8

    outer_poly = [
        (cut, 0), (w - 1 - cut, 0),
        (w - 1, cut), (w - 1, h - 1 - cut),
        (w - 1 - cut, h - 1), (cut, h - 1),
        (0, h - 1 - cut), (0, cut),
    ]
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).polygon(outer_poly, fill=255)
    inner_poly = [
        (SIDE + 3, BACK), (w - 1 - SIDE - 3, BACK),
        (w - 1 - SIDE, BACK + 3), (w - 1 - SIDE, h - 1 - FRONT - 3),
        (w - 1 - SIDE - 3, h - 1 - FRONT), (SIDE + 3, h - 1 - FRONT),
        (SIDE, h - 1 - FRONT - 3), (SIDE, BACK + 3),
    ]

    # 1. Weathered Wall Shell (Staggered Mossy Sandstone, Dark Forge Slate, or Carved Cedar Timber!)
    if wall_mode == 'sandstone':
        _draw_weathered_ashlar(d, 0, 0, w - 1, h - 1, SANDSTONE, rnd, row_h=5, block_w=11)
        # Carved dark-walnut top frieze beam & cornice trim
        d.rectangle([0, 0, w - 1, 3], fill=rgba(TIMBER['d']))
        d.line([(0, 0), (w - 1, 0)], fill=rgba(TIMBER['hl']))
        d.line([(0, 4), (w - 1, 4)], fill=rgba(GOLD['b']))
    elif wall_mode == 'forge_stone':
        _draw_weathered_ashlar(d, 0, 0, w - 1, h - 1, FORGESTONE, rnd, row_h=5, block_w=10)
        d.rectangle([0, 0, w - 1, 3], fill=rgba(TIMBER['dd']))
        d.line([(0, 0), (w - 1, 0)], fill=rgba(FORGESTONE['hl']))
        d.line([(0, 4), (w - 1, 4)], fill=rgba(GOLD['d']))
    else:
        _draw_carved_timber_wall(d, 0, 0, w - 1, h - 1, rnd, log_h=5)
        d.line([(0, 4), (w - 1, 4)], fill=rgba(GOLD['b']))

    # Structural dark-walnut half-timbered pilasters along back wall & side walls!
    for px in range(cut + 2, w - cut - 2, 28):
        d.rectangle([px - 1, 3, px + 2, BACK - 1], fill=rgba(TIMBER['d']), outline=rgba(TIMBER['o']))
        d.line([(px, 4), (px, BACK - 2)], fill=rgba(TIMBER['l']))
    for sx_w in (0, w - SIDE):
        d.rectangle([sx_w, cut, sx_w + SIDE - 1, h - cut], fill=rgba(TIMBER['d'] if wall_mode == 'timber' else SANDSTONE['d']))
        for py in range(cut + 4, h - cut - 4, 12):
            d.rectangle([sx_w + 1, py, sx_w + SIDE - 2, py + 3], fill=rgba(TIMBER['b']))
            d.line([(sx_w + 1, py), (sx_w + SIDE - 2, py)], fill=rgba(TIMBER['hl']))

    # Arched leaded stained-glass windows with warm walnut arches & mossy flower-boxes!
    n_win = max(2, (w - 36) // 34)
    step_w = (w - 36) // n_win
    win_tint = (146, 204, 214) if wall_mode == 'forge_stone' else (238, 206, 134)
    for wi in range(n_win):
        wx = 18 + wi * step_w + step_w // 2 - 5
        d.rounded_rectangle([wx - 1, 5, wx + 11, 17], radius=5, fill=rgba(TIMBER['dd']), outline=rgba(OUTL))
        d.rounded_rectangle([wx, 6, wx + 10, 16], radius=4, fill=rgba(win_tint), outline=rgba(TIMBER['b']))
        d.line([(wx + 5, 7), (wx + 5, 15)], fill=rgba(TIMBER['d']))
        d.line([(wx + 1, 11), (wx + 9, 11)], fill=rgba(TIMBER['d']))
        d.point((wx + 3, 8), fill=rgba((255, 250, 224)))
        # Leafy hanging flower-box beneath every window
        d.rectangle([wx - 1, 16, wx + 11, 19], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        d.line([(wx, 16), (wx + 10, 16)], fill=rgba(IVY['l']))
        d.point((wx + 2, 16), fill=rgba((252, 246, 226)))
        d.point((wx + 8, 16), fill=rgba((250, 212, 86)))

    # 2. Cozy Richly Textured Interior Floor (Warm Cedar Planks or Weathered Mosaic Flagstones!)
    fl = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    if floor_style in ('stone', 'forge'):
        f_tones = FLOOR_FORGE if floor_style == 'forge' else FLOOR_STONE
        f_seam = FORGESTONE['mortar'] if floor_style == 'forge' else SANDSTONE['mortar']
        for y in range(BACK, h - FRONT, 7):
            ri = (y - BACK) // 7
            off = (ri % 2) * 4
            for x in range(SIDE - off, w - SIDE, 9):
                c = f_tones[rnd.randint(0, len(f_tones) - 1)]
                fd.rectangle([x, y, x + 8, y + 6], fill=rgba(c))
                fd.line([(x, y), (x + 8, y)], fill=rgba(shade(c, 1.12)))
                fd.line([(x, y + 6), (x + 8, y + 6)], fill=rgba(f_seam))
                fd.line([(x + 8, y), (x + 8, y + 6)], fill=rgba(f_seam))
        # Subtle warm carved border framing the room
        fd.rectangle([SIDE + 3, BACK + 3, w - SIDE - 4, h - FRONT - 4], outline=rgba(TIMBER['b']))
    else:
        for i, y in enumerate(range(BACK, h - FRONT, 4)):
            c = FLOOR_WOOD[i % len(FLOOR_WOOD)]
            y2 = min(h - FRONT, y + 3)
            fd.rectangle([SIDE, y, w - SIDE, y2], fill=rgba(c))
            fd.line([(SIDE, y), (w - SIDE, y)], fill=rgba(FLOOR_WOOD_HL))
            fd.line([(SIDE, y2), (w - SIDE, y2)], fill=rgba(FLOOR_SEAM))
            off = (i * 11) % 18
            for x in range(SIDE + off, w - SIDE, 18):
                fd.line([(x, y), (x, y2)], fill=rgba(FLOOR_SEAM))
                if rnd.random() < 0.25:
                    fd.point((x + 5, y + 1), fill=rgba(FLOOR_SEAM))

    in_mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(in_mask).polygon(inner_poly, fill=255)
    im.paste(fl, (0, 0), in_mask)

    # Cozy interior depth shadows under back & side walls
    d.rectangle([SIDE + 3, BACK, w - SIDE - 4, BACK + 3], fill=(32, 22, 20, 82))
    d.rectangle([SIDE, BACK + 3, SIDE + 3, h - FRONT - 3], fill=(32, 22, 20, 52))

    # 3. South Front Wall with Warm Timber Archway & Mossy Threshold Steps
    dl, dr = door_x - door_w // 2, door_x + door_w // 2
    d.rectangle([dl, h - FRONT - 1, dr, h - 1], fill=rgba(TRAIL['stone_b']))
    d.line([(dl, h - FRONT), (dr, h - FRONT)], fill=rgba(TIMBER['d']))
    d.line([(dl, h - FRONT + 3), (dr, h - FRONT + 3)], fill=rgba(SANDSTONE['mortar']))
    # Carved cedar-and-gold doorway columns
    for cx_p in (dl - 3, dr + 1):
        d.rectangle([cx_p, h - FRONT - 3, cx_p + 2, h - 1], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
        d.point((cx_p + 1, h - FRONT - 2), fill=rgba(GOLD['hl']))

    # 4. Clip cleanly to organic chamfered silhouette & add rich dark outline
    clipped = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    clipped.paste(im, (0, 0), mask)
    cd = ImageDraw.Draw(clipped)
    cd.polygon(outer_poly, outline=rgba(OUTL))
    cd.line([(dl + 1, h - 1), (dr - 1, h - 1)], fill=rgba(TRAIL['stone_b']))

    # 5. Lush Climbing Emerald Ivy, Autumn Golden Vines & Mossy Corner Bases (gives true forest character!)
    vine_anchors = [
        (cut + 1, 2), (w - cut - 4, 2),
        (3, cut + 6), (w - 5, cut + 8),
        (3, h - cut - 8), (w - 5, h - cut - 8),
        (cut + 3, h - 5), (w - cut - 6, h - 5),
        (dl - 5, h - 5), (dr + 4, h - 5),
    ]
    for vi, (vx, vy) in enumerate(vine_anchors):
        for k in range(6):
            dx = rnd.randint(-4, 4)
            dy = rnd.randint(-3, 4)
            col = IVY['l'] if k % 2 == 0 else IVY['b']
            cd.ellipse([vx + dx - 2, vy + dy - 1, vx + dx + 2, vy + dy + 2], fill=rgba(col), outline=rgba(IVY['d']))
        # Occasional golden autumn leaf or tiny white star-blossom on the vines
        if vi % 3 == 0:
            cd.point((vx, vy), fill=rgba((244, 198, 72)))
        elif vi % 2 == 0:
            cd.point((vx, vy), fill=rgba((250, 244, 224)))

    # Corner carved walnut & gold brackets on top chamfered corners
    for fx, fy in ((cut, 1), (w - 1 - cut, 1)):
        cd.rectangle([fx - 2, fy, fx + 2, fy + 3], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        cd.point((fx, fy + 1), fill=rgba(GOLD['hl']))

    return clipped


# --------------------------------------------------------------------------
# 15 Characterful Forest Rivendell Pavilions (aligned identically to ElvenData.js!)
# --------------------------------------------------------------------------
# key: ((cx, cy), (w, h), roof_style, shape, wall_mode, has_dormer, has_spire)
ELVEN_BUILDINGS = {
    'grand_hall':     ((886, 344), (236, 116), 'verdigris',   'chamfer', 'sandstone',   True,  True),
    'healing':        ((290, 218), (102, 76), 'moss_teal',   'octagon', 'sandstone',   True,  False),
    'nw_villa':       ((460, 198), (90,  70), 'autumn',      'chamfer', 'timber',      False, False),
    'ne_villa':       ((845, 208), (90,  70), 'autumn',      'chamfer', 'timber',      False, False),
    'hall_of_lore':   ((1235, 224), (134, 82), 'twilight',   'chamfer', 'sandstone',   True,  True),
    'observatory':    ((1385, 365), (88,  82), 'observatory','octagon', 'sandstone',   False, True),
    'steed_pavilion': ((185, 375), (86,  66), 'autumn',      'chamfer', 'timber',      False, False),
    'silver_forge':   ((485, 415), (104, 76), 'twilight',    'chamfer', 'forge_stone', True,  False),
    'ranger_lodge':   ((235, 565), (106, 76), 'moss_teal',   'chamfer', 'timber',      False, False),
    'fern_cottage':   ((205, 718), (88,  68), 'moss_teal',   'octagon', 'timber',      False, False),
    'lembas_bakery':  ((440, 700), (98,  74), 'autumn',      'chamfer', 'timber',      True,  False),
    'weaver_atelier': ((1155, 390), (104, 76), 'moss_teal',  'chamfer', 'timber',      True,  False),
    'house_of_song':  ((1320, 565), (102, 76), 'verdigris',  'octagon', 'sandstone',   True,  True),
    'conservatory':   ((975, 695), (114, 76), 'glass',       'octagon', 'sandstone',   False, False),
    'willow_villa':   ((1325, 718), (90,  70), 'twilight',   'chamfer', 'timber',      False, False),
}


def build_elven_buildings():
    sprites = {}

    # 1. Grand Hall of Imladris (majestic 236x116 Rivendell Great Hall with feast tables, hearth, harps & alcoves!)
    im = woodland_elven_hall(236, 116, door_x=118, shape='chamfer', floor_style='wood', wall_mode='sandstone', seed=1)
    # Grand royal teal & gold woven carpet spanning the great hall nave
    im = place(im, elven_rug(166, 44, TEAL['b'], GOLD['b'], oval=True), 35, 42, shadow=False)
    im = place(im, elven_rug(84, 22, TEAL['d'], GOLD['hl'], oval=True), 76, 53, shadow=False)
    # Central monumental hearth flanked by tall ancient scroll bookshelves & glowing golden braziers
    im = place(im, elven_hearth(26, 22), 105, 13)
    im = place(im, elven_bookshelf(28, 15), 62, 16)
    im = place(im, elven_bookshelf(28, 15), 146, 16)
    im = place(im, elven_brazier(), 46, 24)
    im = place(im, elven_brazier(), 178, 24)
    # Quiet royal west & east silken bedchamber alcoves for Lady Silmariel (west) and Young Lirien (east)!
    im = place(im, elven_bed((64, 134, 138), 18, 26), 15, 28)
    im = place(im, elven_bed((168, 118, 174), 16, 24), 203, 28)
    # Three grand feast tables laden with lembas, golden chalices, candelabra & flowers!
    im = place(im, elven_table(42, 14, [('lembas', 4, 2), ('chalice', 14, 2), ('candle', 23, 2), ('flower', 32, 2)]), 42, 50)
    im = place(im, elven_table(42, 14, [('flower', 4, 2), ('candle', 14, 2), ('chalice', 23, 2), ('lembas', 32, 2)]), 97, 50)
    im = place(im, elven_table(42, 14, [('lembas', 4, 2), ('candle', 14, 2), ('flower', 23, 2), ('chalice', 32, 2)]), 152, 50)
    # Carved wooden banquet stools lining the feast tables
    for sx in (48, 68, 103, 123, 158, 178):
        im = place(im, elven_stool(), sx, 68)
    for sx in (58, 113, 168):
        im = place(im, elven_stool(), sx, 40)
    # Twin gilded Elven harps & glowing moonflower planters framing the hall
    im = place(im, elven_harp(), 188, 22)
    im = place(im, elven_harp(), 35, 22)
    im = place(im, elven_plant(glow=True), 16, 76)
    im = place(im, elven_plant(glow=True), 208, 76)
    im = place(im, elven_plant(glow=True), 94, 82)
    im = place(im, elven_plant(glow=True), 132, 82)
    sprites['grand_hall'] = im

    # 2. House of Healing (warm mossy sandstone & herb apothecary)
    im = woodland_elven_hall(102, 76, door_x=51, shape='octagon', floor_style='stone', wall_mode='sandstone', seed=2)
    im = place(im, elven_rug(48, 24, (64, 132, 100), GOLD['l'], oval=True), 27, 34, shadow=False)
    im = place(im, elven_bed((82, 152, 122), 17, 24), 14, 24)
    im = place(im, elven_bookshelf(24, 14), 39, 15)
    im = place(im, elven_table(26, 13, [('vial', 3, 2), ('vial', 10, 3), ('flower', 17, 2)]), 62, 28)
    im = place(im, ps.load_oga_exp1_prop('flask_round'), 69, 20, shadow=False)
    im = place(im, elven_plant(glow=True), 78, 48)
    sprites['healing'] = im

    # 3. NW Silver-Birch Family Home
    im = woodland_elven_hall(90, 70, door_x=45, shape='chamfer', floor_style='wood', wall_mode='timber', seed=3)
    im = place(im, elven_rug(38, 22, (62, 108, 128), GOLD['b'], oval=True), 26, 32, shadow=False)
    im = place(im, elven_bed((62, 114, 146), 17, 24), 12, 22)
    im = place(im, elven_bed((164, 122, 74), 15, 22), 63, 23)
    im = place(im, elven_hearth(18, 18), 36, 13)
    im = place(im, elven_table(20, 11, [('candle', 3, 2), ('lembas', 9, 2)]), 35, 40)
    sprites['nw_villa'] = im

    # 4. NE Autumn-Bough Family Home
    im = woodland_elven_hall(90, 70, door_x=45, shape='chamfer', floor_style='wood', wall_mode='timber', seed=4)
    im = place(im, elven_rug(38, 22, (118, 78, 122), GOLD['l'], oval=True), 26, 32, shadow=False)
    im = place(im, elven_bed((118, 86, 144), 17, 24), 12, 22)
    im = place(im, elven_bed((88, 138, 92), 15, 22), 63, 23)
    im = place(im, elven_bookshelf(24, 14), 33, 15)
    im = place(im, elven_table(20, 11, [('scroll', 3, 2), ('candle', 14, 2)]), 35, 40)
    sprites['ne_villa'] = im

    # 5. Hall of Lore & Starlight Scriptorium
    im = woodland_elven_hall(134, 82, door_x=67, shape='chamfer', floor_style='wood', wall_mode='sandstone', seed=5)
    im = place(im, elven_rug(76, 30, (64, 78, 132), GOLD['l'], oval=False), 29, 34, shadow=False)
    im = place(im, elven_bookshelf(28, 15), 16, 16)
    im = place(im, elven_bookshelf(28, 15), 53, 16)
    im = place(im, elven_bookshelf(28, 15), 90, 16)
    im = place(im, elven_table(32, 13, [('scroll', 3, 2), ('candle', 15, 2), ('scroll', 20, 2)]), 26, 40)
    im = place(im, ps.load_oga_exp1_prop('book_open'), 34, 39, shadow=False)
    im = place(im, elven_table(32, 13, [('scroll', 3, 2), ('gem', 16, 2), ('candle', 24, 2)]), 76, 40)
    im = place(im, ps.load_oga_exp1_prop('book_open'), 84, 39, shadow=False)
    im = place(im, elven_brazier(blue_flame=True), 14, 54)
    im = place(im, elven_brazier(blue_flame=True), 108, 54)
    sprites['hall_of_lore'] = im

    # 6. Astral Observatory Tower (Weathered Sandstone & Celestial Astrolabe)
    im = woodland_elven_hall(88, 82, door_x=44, shape='octagon', floor_style='stone', wall_mode='sandstone', seed=6)
    d = ImageDraw.Draw(im)
    d.ellipse([22, 32, 66, 62], outline=rgba((96, 178, 224)), width=2)
    d.ellipse([30, 38, 58, 56], outline=rgba(GOLD['hl']), width=1)
    im = place(im, elven_bed((56, 68, 124), 16, 23), 13, 24)
    im = place(im, elven_bookshelf(22, 14), 33, 16)
    t_im, td = spr(16, 16)
    td.line([(8, 7), (4, 14)], fill=rgba(GOLD['d']))
    td.line([(8, 7), (12, 14)], fill=rgba(GOLD['d']))
    td.line([(2, 10), (14, 3)], fill=rgba(GOLD['l']), width=3)
    td.point((14, 3), fill=rgba((164, 236, 255)))
    im = place(im, add_outline(t_im, OUTL), 59, 28)
    sprites['observatory'] = im

    # 7. Elven Steed Shelter
    im = woodland_elven_hall(86, 66, door_x=43, shape='chamfer', floor_style='wood', wall_mode='timber', seed=7)
    im = place(im, elven_bed((72, 118, 84), 16, 23), 12, 22)
    im = place(im, elven_table(22, 11, [('chalice', 3, 2), ('lembas', 10, 2)]), 50, 26)
    sprites['steed_pavilion'] = im

    # 8. Starfire Silver-Forge (Weathered Slate-Stone Smithy — rich contrast & character!)
    im = woodland_elven_hall(104, 76, door_x=52, shape='chamfer', floor_style='forge', wall_mode='forge_stone', seed=8)
    fg, fd = spr(22, 20)
    fpx = fg.load()
    S_DD, S_D, S_M, S_L = eps.STONE
    for y in range(2, 18):
        for x in range(2, 20):
            if y % 4 == 0 or (x + (y // 4) * 3) % 6 == 0:
                fpx[x, y] = S_DD
            else:
                fpx[x, y] = S_L if (y < 6 and x < 14) else (S_M if x < 15 else S_D)
    for y in range(7, 17):
        for x in range(5, 17):
            if y >= 11 or ((x - 10.5) / 5.5) ** 2 + ((y - 11) / 3.8) ** 2 <= 1.0:
                fpx[x, y] = (28, 34, 52, 255)
    # Organic licking starfire blue-white flame tongues
    for tx, th_, tw in ((8, 5, 1.5), (11, 7, 2.2), (14, 5, 1.4)):
        for dy in range(th_):
            yy = 16 - dy
            frac = dy / float(th_)
            hw = tw * (1.0 - frac * 0.8)
            for xx in range(int(tx - hw), int(tx + hw) + 1):
                if 6 <= xx <= 15 and 8 <= yy <= 16:
                    fpx[xx, yy] = (232, 250, 255, 255) if frac < 0.35 else ((124, 212, 242, 255) if frac < 0.72 else (68, 136, 188, 255))
    im = place(im, eps.material_outline(fg, eps.OUT_COOL, 0.44), 14, 19)
    # Sculpted horned silver-steel anvil on oak block
    an, ad = spr(14, 11)
    apx = an.load()
    for y in range(6, 10):
        for x in range(4, 10):
            apx[x, y] = eps.WOOD_DARK[2 if x < 7 else 1]
    for x in range(2, 13):
        apx[x, 3] = (212, 222, 236, 255) if x < 10 else (164, 178, 198, 255)
    for x in range(3, 12):
        apx[x, 4] = (156, 168, 188, 255) if x < 10 else (112, 124, 144, 255)
    for x in range(5, 10):
        apx[x, 5] = (104, 116, 136, 255)
    im = place(im, eps.material_outline(an, eps.OUT_COOL, 0.42), 44, 36)
    im = place(im, elven_table(28, 13, [('gem', 3, 2), ('gem', 11, 3), ('candle', 21, 2)]), 62, 26)
    sprites['silver_forge'] = im

    # 9. Sylvan Ranger & Fletcher Lodge
    im = woodland_elven_hall(106, 76, door_x=53, shape='chamfer', floor_style='wood', wall_mode='timber', seed=9)
    im = place(im, elven_rug(48, 24, (48, 104, 68), GOLD['b'], oval=True), 29, 34, shadow=False)
    im = place(im, elven_bed((46, 108, 72), 17, 24), 12, 23)
    im = place(im, elven_bed((138, 78, 56), 17, 24), 77, 23)
    im = place(im, elven_table(30, 12, [('scroll', 3, 2), ('candle', 21, 2)]), 38, 25)
    sprites['ranger_lodge'] = im

    # 10. Vanya's Fern Hollow
    im = woodland_elven_hall(88, 68, door_x=44, shape='octagon', floor_style='wood', wall_mode='timber', seed=10)
    im = place(im, elven_rug(36, 20, (74, 118, 146), GOLD['hl'], oval=True), 26, 32, shadow=False)
    im = place(im, elven_bed((84, 126, 168), 16, 23), 14, 22)
    im = place(im, elven_table(22, 11, [('candle', 3, 2), ('vial', 10, 2), ('candle', 16, 2)]), 50, 26)
    sprites['fern_cottage'] = im

    # 11. Lembas Bakery
    im = woodland_elven_hall(98, 74, door_x=49, shape='chamfer', floor_style='wood', wall_mode='timber', seed=11)
    im = place(im, elven_hearth(22, 20), 14, 15)
    im = place(im, elven_bed((196, 148, 68), 17, 24), 68, 22)
    im = place(im, elven_table(28, 13, [('lembas', 3, 2), ('lembas', 11, 2), ('chalice', 21, 2)]), 36, 38)
    sprites['lembas_bakery'] = im

    # 12. Silvan Weavers Atelier
    im = woodland_elven_hall(104, 76, door_x=52, shape='chamfer', floor_style='wood', wall_mode='timber', seed=12)
    im = place(im, elven_rug(50, 24, TEAL['b'], GOLD['hl'], oval=True), 27, 34, shadow=False)
    im = place(im, elven_loom(), 16, 24)
    im = place(im, elven_loom(), 68, 24)
    im = place(im, elven_table(22, 11, [('flower', 3, 2), ('candle', 14, 2)]), 41, 24)
    sprites['weaver_atelier'] = im

    # 13. House of Song
    im = woodland_elven_hall(102, 76, door_x=51, shape='octagon', floor_style='wood', wall_mode='sandstone', seed=13)
    im = place(im, elven_rug(48, 24, (132, 58, 76), GOLD['hl'], oval=True), 27, 34, shadow=False)
    im = place(im, elven_bed((142, 62, 82), 16, 23), 14, 22)
    im = place(im, elven_harp(), 44, 23)
    im = place(im, elven_harp(), 68, 24)
    im = place(im, elven_brazier(), 16, 50)
    sprites['house_of_song'] = im

    # 14. Botanical Glasshouse Conservatory (warm mossy sandstone base + lush indoor garden beds)
    im = woodland_elven_hall(114, 76, door_x=57, shape='octagon', floor_style='stone', wall_mode='sandstone', seed=14)
    d = ImageDraw.Draw(im)
    for bx in (15, 73):
        d.rounded_rectangle([bx, 26, bx + 26, 42], radius=3, fill=rgba((48, 108, 56)), outline=rgba(TIMBER['d']))
        for fx in range(bx + 4, bx + 23, 6):
            d.point((fx, 31), fill=rgba((252, 250, 236)))
            d.point((fx + 2, 37), fill=rgba((252, 214, 96)))
    im = place(im, elven_table(24, 11, [('vial', 3, 2), ('flower', 10, 2), ('flower', 17, 2)]), 45, 25)
    im = place(im, elven_plant(glow=True), 18, 50)
    im = place(im, elven_plant(glow=True), 86, 50)
    sprites['conservatory'] = im

    # 15. Willow Family Home
    im = woodland_elven_hall(90, 70, door_x=45, shape='chamfer', floor_style='wood', wall_mode='timber', seed=15)
    im = place(im, elven_rug(38, 22, (74, 134, 94), GOLD['l'], oval=True), 26, 32, shadow=False)
    im = place(im, elven_bed((78, 142, 98), 17, 24), 12, 22)
    im = place(im, elven_bed((208, 134, 148), 15, 22), 63, 23)
    im = place(im, elven_hearth(18, 18), 36, 13)
    sprites['willow_villa'] = im

    return sprites


def draw_woodland_elven_bridge(d, bx0, by0, bx1, by1):
    """Graceful arched warm-birch & mossy-stone horizontal Elven footbridge."""
    mid_x = (bx0 + bx1) // 2
    d.rectangle([bx0 + 4, by1 + 1, bx1 - 4, by1 + 6], fill=rgba(WATER['deep']))
    for ax0, ax1 in ((bx0 - 4, bx0 + 5), (bx1 - 5, bx1 + 4)):
        d.rounded_rectangle([ax0, by0 - 1, ax1, by1 + 2], radius=2, fill=rgba(ROCK['b']), outline=rgba(OUTL))
        d.rectangle([ax0 + 1, by0, ax1 - 1, by0 + 3], fill=rgba(ROCK['moss_l']))
    d.rectangle([bx0 + 3, by1 - 4, bx1 - 3, by1 + 2], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    d.chord([bx0 + 8, by1 - 2, bx1 - 8, by1 + 9], 180, 360, fill=rgba(WATER['deep']), outline=rgba(TIMBER['o']))
    d.rectangle([mid_x - 2, by1 - 5, mid_x + 2, by1 - 1], fill=rgba(GOLD['l']), outline=rgba(OUTL))
    d.rounded_rectangle([bx0 + 2, by0 + 3, bx1 - 2, by1 - 4], radius=2, fill=rgba(TIMBER['l']), outline=rgba(TIMBER['o']))
    for sx in range(bx0 + 6, bx1 - 4, 5):
        d.line([(sx, by0 + 4), (sx, by1 - 5)], fill=rgba(TIMBER['d']))
        d.point((sx + 2, by0 + 6), fill=rgba(TIMBER['hl']))
    for py in (by0 - 1, by1 - 5):
        d.rectangle([bx0 + 2, py, bx1 - 2, py + 4], fill=rgba(TIMBER['hl']), outline=rgba(TIMBER['o']))
        d.line([(bx0 + 3, py + 1), (bx1 - 3, py + 1)], fill=rgba(SANDSTONE['hl']))
        d.line([(bx0 + 3, py + 3), (bx1 - 3, py + 3)], fill=rgba(GOLD['b']))
        for pb_x in (bx0, bx1 - 4):
            d.rectangle([pb_x, py - 3, pb_x + 4, py + 4], fill=rgba(SANDSTONE['hl']), outline=rgba(OUTL))
            d.point((pb_x + 2, py - 2), fill=rgba((254, 242, 168)))


def draw_star_lantern(d, x, y):
    d.ellipse([x - 3, y + 1, x + 4, y + 4], fill=rgba(GRASS['dd']))
    d.rectangle([x - 1, y - 13, x + 1, y + 2], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    d.line([(x, y - 12), (x, y + 1)], fill=rgba(TIMBER['hl']))
    d.arc([x - 4, y - 18, x + 4, y - 10], 180, 360, fill=rgba(GOLD['l']))
    d.ellipse([x - 2, y - 17, x + 2, y - 12], fill=rgba((254, 240, 174)), outline=rgba(GOLD['d']))
    d.point((x, y - 15), fill=rgba((255, 254, 242)))


def draw_fern(d, x, y):
    for ang in (-145, -110, -70, -35, 20, 160):
        lx = x + int(6 * math.cos(math.radians(ang)))
        ly = y + int(4 * math.sin(math.radians(ang)))
        d.line([(x, y), (lx, ly)], fill=rgba(IVY['b']), width=1)
        d.point((lx, ly), fill=rgba(IVY['hl']))
    d.point((x, y), fill=rgba(IVY['d']))


def draw_mossy_boulder(d, x, y, r=5):
    d.ellipse([x - r, y - r + 2, x + r + 1, y + r + 2], fill=rgba(GRASS['dd']))
    d.ellipse([x - r, y - r, x + r, y + r - 1], fill=rgba(ROCK['b']), outline=rgba(OUTL))
    d.ellipse([x - r + 1, y - r + 1, x + r - 2, y], fill=rgba(ROCK['l']))
    d.ellipse([x - r + 1, y - r, x + r // 2, y - 1], fill=rgba(ROCK['moss_l']))


def _composite_clipped(dst, src, x, y):
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    cw = min(src.width - sx0, dst.width - dx0)
    ch = min(src.height - sy0, dst.height - dy0)
    if cw > 0 and ch > 0:
        dst.alpha_composite(src, (dx0, dy0), (sx0, sy0, sx0 + cw, sy0 + ch))


def draw_elven_tree(ground_im, canopy_im, x, base_y, r, kind, shadow_d=None, theme=None, depth=None):
    th = theme or ELVEN_THEMES['glade']
    gd = ImageDraw.Draw(ground_im)
    seed = abs(x * 37 + base_y * 19 + r * 7)
    blade_cols = (th['blade_dark'], th['blade_mid'], th['blade_hi'])
    ramps = th['ramps']

    if kind == 'cedar':
        def _draw_cedar_tr(td):
            td.rectangle([x - 2, base_y - 6, x + 2, base_y + 1], fill=rgba(WARM_BARK[0]))
            td.line([(x - 1, base_y - 6), (x - 1, base_y)], fill=rgba(WARM_BARK[1]))
        if depth is not None:
            with depth.capture_region(x - 4, base_y - 8, x + 4, base_y + 3, base_y=base_y, snow=False) as (_im, od):
                _draw_cedar_tr(od)
        else:
            _draw_cedar_tr(gd)
        tile, ox, oy = ps.make_organic_pine_tile(r, ramps['cedar'], th['out_dark'], th['out_lit'], seed, tiers=5, trunk_h=6)
        _composite_clipped(canopy_im, tile, x - ox, base_y - oy)
        if depth is not None:
            depth.add_sprite(tile, x - ox, base_y - oy, base_y=base_y, channel='world', snow='canopy')
        return

    bark = SILVER_BARK if kind in ('mallorn', 'gold', 'willow') else WARM_BARK
    bark_cols = (shade(bark[0], 0.72), bark[0], bark[1], bark[2])
    if depth is not None:
        with depth.capture_region(x - 10, base_y - int(r * 0.95) - 6, x + 10, base_y + 4, base_y=base_y, snow=False) as (_im, od):
            ps.draw_gnarled_trunk(od, x, base_y, r, bark_cols, th['moss'], blade_cols, seed, trunk_ratio=0.72)
    else:
        ps.draw_gnarled_trunk(gd, x, base_y, r, bark_cols, th['moss'], blade_cols, seed, trunk_ratio=0.72)

    ramp = ramps.get(kind, ramps['emerald'])
    if kind == 'willow':
        tile, ox, oy = ps.make_organic_willow_tile(r, ramp, th['out_dark'], th['out_lit'], seed)
    else:
        tile, ox, oy = ps.make_organic_oak_tile(r, ramp, bark_cols, th['out_dark'], th['out_lit'], seed, trunk_ratio=0.74)
    _composite_clipped(canopy_im, tile, x - ox, base_y - oy)
    if depth is not None:
        depth.add_sprite(tile, x - ox, base_y - oy, base_y=base_y, channel='world', snow='canopy')


def build_elven_world(theme_name='glade', suffix=''):
    depth = DepthBank(W, H)
    th = ELVEN_THEMES[theme_name]
    WCOL = th['water']
    T_TR = th['trail']
    blade_cols = (th['blade_dark'], th['blade_mid'], th['blade_hi'])
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(109)

    # 1. Stepped Mossy Woodland Meadow Ground with Forest-Edge Shadow Pools
    n1 = value_noise(W, H, 64, 17)
    n2 = value_noise(W, H, 22, 29)
    n3 = value_noise(W, H, 7, 43)
    gn = 0.54 * n1 + 0.31 * n2 + 0.15 * n3
    yy_g, xx_g = np.mgrid[0:H, 0:W]
    edge_l = np.clip((xx_g - 20) / 86.0, 0.0, 1.0)
    edge_r = np.clip((W - 20 - xx_g) / 86.0, 0.0, 1.0)
    edge_t = np.clip((yy_g - 24) / 96.0, 0.0, 1.0)
    edge_b = np.clip((H - 24 - yy_g) / 84.0, 0.0, 1.0)
    forest_light = np.minimum(np.minimum(edge_l, edge_r), np.minimum(edge_t, edge_b))
    tuft_noise = value_noise(W, H, 3, 61)
    fcols = [(248, 244, 224), (242, 206, 86), (146, 188, 236), (206, 152, 54)]
    g_rgb, _idx = ps.build_stepped_turf(
        W, H, gn, forest_light, th['grass_ramp'], tuft_noise, th['forest_vignette'],
        th['blade_dark'], th['blade_mid'], th['blade_hi'], fcols, rng,
        clump_count=980, flower_count=200, flower_y_min=86,
    )
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[:, :, :3] = g_rgb
    arr[:, :, 3] = 255
    # Fallen golden Mallorn leaves scattered across the woodland floor
    for _ in range(380):
        tx = int(rng.integers(24, W - 24))
        ty = int(rng.integers(24, H - 24))
        arr[ty, tx, :3] = (196, 146, 52) if rng.random() < 0.65 else (164, 92, 44)
    ground = Image.fromarray(arr)

    # 2. Soft Mossy Woodland Stepping-Stone Trails (ZERO paths through any building!)
    trail_curves = [
        [(626, 0), (626, 130), (626, 224)],
        [(540, 224), (626, 224)],
        quad_curve((540, 224), (500, 252), (460, 250), 12),
        quad_curve((460, 250), (375, 276), (290, 274), 14),
        quad_curve((290, 274), (240, 315), (235, 424), 14),
        [(185, 424), (235, 424)],
        [(235, 424), (330, 424)],
        quad_curve((330, 424), (360, 476), (485, 470), 14),
        quad_curve((485, 470), (568, 472), (622, 418), 14),
        [(622, 418), (684, 418)],
        quad_curve((485, 470), (470, 540), (455, 616), 14),
        quad_curve((455, 616), (345, 634), (235, 618), 14),
        quad_curve((235, 618), (132, 636), (130, 718), 12),
        quad_curve((130, 718), (128, 768), (160, 770), 8),
        [(160, 770), (205, 770)],
        quad_curve((205, 770), (322, 778), (440, 754), 14),
        quad_curve((440, 754), (545, 738), (545, 618), 16),
        quad_curve((455, 616), (510, 616), (545, 618), 10),
        quad_curve((545, 618), (565, 582), (594, 582), 10),
        [(594, 582), (656, 582)],
        quad_curve((626, 224), (735, 268), (845, 260), 16),
        quad_curve((845, 260), (965, 268), (1095, 242), 16),
        quad_curve((1095, 242), (1165, 280), (1235, 282), 14),
        quad_curve((684, 418), (788, 422), (895, 412), 14),
        quad_curve((895, 412), (875, 464), (845, 505), 12),
        quad_curve((684, 418), (755, 495), (845, 505), 14),
        quad_curve((845, 505), (758, 578), (656, 582), 14),
        quad_curve((895, 412), (1025, 456), (1155, 444), 16),
        quad_curve((1155, 444), (1275, 446), (1385, 422), 14),
        quad_curve((1235, 282), (1338, 326), (1308, 434), 14),
        quad_curve((1155, 444), (1158, 520), (1160, 586), 12),
        quad_curve((1160, 586), (1240, 624), (1320, 620), 12),
        quad_curve((1320, 620), (1410, 695), (1380, 772), 14),
        [(1325, 770), (1380, 772)],
        quad_curve((656, 582), (795, 616), (868, 666), 14),
        quad_curve((868, 666), (882, 752), (975, 750), 14),
        quad_curve((845, 505), (980, 560), (1160, 586), 16),
        [(1066, 568), (1066, 544)],
        quad_curve((975, 750), (1150, 782), (1325, 770), 16),
        # Southern woodland road descending from Imladris Glade to The Under-Canopy!
        [(1142, 770), (1142, 864)],
        # Doorstep connectors for Imladris's 3 Resident Mycelin Mushroom Cottages!
        [(976, 232), (976, 258)], [(320, 744), (320, 770)], [(1272, 416), (1272, 440)],
        [(895, 390), (895, 412)], [(290, 254), (290, 274)], [(460, 232), (460, 250)],
        [(845, 242), (845, 260)], [(1235, 264), (1235, 282)], [(1385, 404), (1385, 422)],
        [(185, 406), (185, 424)], [(485, 452), (485, 470)], [(235, 602), (235, 618)],
        [(205, 750), (205, 770)], [(440, 736), (440, 754)], [(1155, 426), (1155, 444)],
        [(1320, 602), (1320, 620)], [(975, 732), (975, 750)], [(1325, 752), (1325, 770)],
    ]

    pm = Image.new('L', (W, H), 0)
    pd = ImageDraw.Draw(pm)
    for poly in trail_curves:
        for i in range(len(poly) - 1):
            pd.line([poly[i], poly[i + 1]], fill=255, width=15)
            x, y = poly[i]
            pd.ellipse([x - 7, y - 7, x + 7, y + 7], fill=255)
        lx, ly = poly[-1]
        pd.ellipse([lx - 7, ly - 7, lx + 7, ly + 7], fill=255)
    pd.ellipse([845 - 38, 505 - 32, 845 + 38, 505 + 32], fill=255)

    bld_excl = np.zeros((H, W), dtype=bool)
    for (bcx, bcy), (bw, bh), _, _, _, _, _ in ELVEN_BUILDINGS.values():
        x0, y0 = max(0, int(bcx - bw / 2) - 2), max(0, int(bcy - bh / 2) - 2)
        x1, y1 = min(W, int(bcx + bw / 2) + 2), min(H, int(bcy + bh / 2) - 4)
        bld_excl[y0:y1, x0:x1] = True

    pmb = np.asarray(pm.filter(ImageFilter.GaussianBlur(2.0)), np.float32) / 255.0
    p_noise = value_noise(W, H, 7, 53)
    path_mask = ((pmb + (p_noise - 0.5) * 0.34) > 0.52) & ~bld_excl
    path_img = Image.fromarray((path_mask * 255).astype(np.uint8))
    inner_p = np.asarray(erode(path_img, 2)) > 0
    rim_p = path_mask & ~inner_p

    arr = np.asarray(ground).copy()
    p_elven = dict(
        rim=T_TR['edge'], d=T_TR['dirt_d'], b=T_TR['dirt_b'],
        l=T_TR['dirt_l'], ll=tuple(min(255, int(v * 1.12)) for v in T_TR['dirt_l']),
    )
    ps.paint_crafted_dirt_road(
        arr, path_mask, p_elven, th['blade_dark'], th['blade_mid'], th['blade_hi'],
        th['stone'], rng, cobble_count=320,
    )
    ground = Image.fromarray(arr)
    d = ImageDraw.Draw(ground, 'RGBA')

    # 3. Natural S-Curving Forest River + Localized Mossy Waterfall Grottos + Swan Lagoon
    water_mask = Image.new('L', (W, H), 0)
    wd = ImageDraw.Draw(water_mask)

    river_pts = (
        [(568, -6), (568, 104), (568, 164), (572, 200), (572, 250)] +
        quad_curve((572, 250), (650, 315), (654, 385), 14) +
        [(654, 385), (654, 452)] +
        quad_curve((654, 452), (650, 516), (625, 555), 12) +
        [(625, 555), (625, 616)] +
        quad_curve((625, 616), (636, 650), (680, 682), 8) +
        [(710, 745), (710, 872)]
    )
    for i in range(len(river_pts) - 1):
        wd.line([river_pts[i], river_pts[i + 1]], fill=255, width=26)
        rx, ry = river_pts[i]
        wd.ellipse([rx - 13, ry - 13, rx + 13, ry + 13], fill=255)

    wd.ellipse([534, 134, 604, 194], fill=255)    # Upper Misty Plunge Pool
    wd.ellipse([592, 646, 784, 758], fill=255)    # Swan Lagoon west lobe
    wd.ellipse([660, 658, 810, 756], fill=255)    # Swan Lagoon east lobe
    wd.line([(1095, -6), (1095, 164)], fill=255, width=16)
    wd.ellipse([1060, 146, 1130, 202], fill=255)  # Sacred Mirror Pool Grotto

    shore_jitter = value_noise(W, H, 5, 97)
    wm_blur = np.asarray(water_mask.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255.0
    wm = (wm_blur + (shore_jitter - 0.5) * 0.30) > 0.48

    wn = value_noise(W, H, 26, 73)
    wn_fine = value_noise(W, H, 7, 89)
    wm_img_tmp = Image.fromarray((wm * 255).astype(np.uint8))
    eb3 = np.asarray(erode(wm_img_tmp, 3)) > 0
    eb5 = np.asarray(erode(wm_img_tmp, 5)) > 0
    eb9 = np.asarray(erode(wm_img_tmp, 9)) > 0
    eb13 = np.asarray(erode(wm_img_tmp, 13)) > 0

    in_swan = wm & (yy_g > 642) & (yy_g < 764) & (xx_g > 586) & (xx_g < 816)
    in_plunge = wm & (yy_g > 130) & (yy_g < 200) & (xx_g > 528) & (xx_g < 610)
    in_mirror = wm & (yy_g > 142) & (yy_g < 206) & (xx_g > 1054) & (xx_g < 1136)
    in_river = wm & ~in_swan & ~in_plunge & ~in_mirror

    # Smooth bank-to-center river channel + gentle longitudinal flow (keep sky-mirror sheen strictly on Lagoon & Pools!)
    r_ys = np.array([p[1] for p in river_pts], dtype=np.float32)
    r_xs = np.array([p[0] for p in river_pts], dtype=np.float32)
    river_cx_arr = np.where(xx_g > 960, 1095.0, np.interp(np.arange(H, dtype=np.float32), r_ys, r_xs)[:, None])

    deep_m = (eb5 & in_swan & (yy_g < 706 + (wn - 0.5) * 26)) | (eb5 & (in_plunge | in_mirror) & (yy_g < 166)) | (eb5 & in_river & (wn < 0.72))
    abyss_m = (eb13 & (yy_g < 692 + (wn - 0.5) * 20))
    sky_m1 = (in_swan & eb3 & (yy_g > 688 + (wn - 0.5) * 18)) | (in_plunge & eb3 & (yy_g > 160)) | (in_mirror & eb3 & (yy_g > 164))
    sky_m2 = (in_swan & eb5 & (yy_g > 704 + (wn - 0.5) * 16) & (yy_g < 748)) | (in_mirror & eb5 & (yy_g > 170))

    elven_refls = [
        # Reflected Mallorn & golden trees framing Swan Lagoon north/west/east banks
        (628, 668, 28, 18, (24, 54, 48)), (695, 664, 34, 16, (32, 60, 44)), (764, 672, 26, 18, (24, 52, 48)),
        (612, 704, 18, 22, (22, 48, 46)), (792, 712, 18, 22, (26, 52, 46)),
        # Plunge pool & mirror pool north grotto shadows
        (568, 154, 24, 14, (20, 46, 50)), (1095, 160, 22, 12, (22, 50, 56)),
        # Footbridge underside shadows on the Elven river
        (572, 236, 16, 10, (20, 44, 48)), (654, 430, 16, 10, (20, 44, 48)), (625, 594, 16, 10, (20, 44, 48)),
    ]
    elven_pads = [
        (636, 694, 5, True), (656, 734, 5, False), (766, 686, 5, True), (780, 728, 5, True),
        (686, 668, 4, False), (736, 742, 5, True), (620, 718, 4, False), (712, 754, 4, False),
        (588, 174, 4, True), (1076, 182, 4, True), (1112, 168, 4, False),
        (618, 304, 4, False), (652, 476, 4, True), (626, 540, 4, False),
    ]
    elven_glints = (
        (682, 706), (724, 718), (654, 712), (748, 702),
        (572, 172), (1088, 184),
    )

    arr, _ebands = ps.apply_six_layer_water(
        np.asarray(ground), wm, WCOL, wn, wn_fine,
        sky_mask_1=sky_m1, sky_mask_2=sky_m2,
        deep_mask=deep_m, abyss_mask=abyss_m,
        refl_blobs=elven_refls, pad_list=elven_pads, moss_cols=th['moss'],
        glints=elven_glints, skip_refl_rects=((768, 702, 806, 720),),
    )
    arr = ps.paint_smooth_river_flow(arr, in_river, river_cx_arr, WCOL, wn, wn_fine)
    ground = Image.fromarray(arr)
    d = ImageDraw.Draw(ground, 'RGBA')

    # Localized Organic Mossy Boulder-Grotto Waterfalls (NO ugly cross-map wall!)
    def draw_mossy_grotto_waterfall(wx, wy0, wy1, ww):
        # Asymmetric layered mossy boulders & ferns framing the waterfall cascade
        for side in (-1, 1):
            asym = (3 if side > 0 else -1) + (wx % 3)
            bx = wx + side * (ww // 2 + 8 + (2 if side > 0 else 0))
            draw_mossy_boulder(d, bx + side * 6, wy0 + 3 + asym, 12 if side < 0 else 10)
            draw_mossy_boulder(d, bx - side, wy0 + 17 - (asym // 2), 9 if side < 0 else 11)
            draw_mossy_boulder(d, bx + side * (5 if side > 0 else 3), wy1 - 12 + (2 if side < 0 else -2), 11)
            draw_mossy_boulder(d, bx - side * 2, wy1 - 1, 8 if side < 0 else 9)
            draw_fern(d, bx + side * 11, wy0 + 18 + asym)
            draw_fern(d, bx + side * 7, wy1 + 5 - asym)
        # Cascading white-cyan water veil tumbling over mossy ledge stones
        d.rectangle([wx - ww // 2, wy0, wx + ww // 2, wy1], fill=rgba(WATER['ll']))
        for sx in range(wx - ww // 2 + 2, wx + ww // 2 - 1, 3):
            d.line([(sx, wy0), (sx, wy1)], fill=rgba(WATER['foam']))
        d.ellipse([wx - ww // 2 - 3, wy0 - 3, wx + ww // 2 + 3, wy0 + 4], fill=rgba(WATER['foam']))
        d.ellipse([wx - ww // 2 - 8, wy1 - 5, wx + ww // 2 + 8, wy1 + 7], fill=rgba(WATER['foam']), outline=rgba(WATER['ll']))

    draw_mossy_grotto_waterfall(568, 96, 144, 24)
    draw_mossy_grotto_waterfall(1095, 102, 148, 16)

    # Sacred Mirror Pool mossy stone rim, glowing lotus & starlight reflection (1095, 174)
    d.ellipse([1060, 146, 1130, 202], outline=rgba(SANDSTONE['d']), width=4)
    d.ellipse([1062, 148, 1128, 200], outline=rgba(SANDSTONE['hl']), width=2)
    for ang_m in range(0, 360, 45):
        rx_m = 1095 + int(34 * math.cos(math.radians(ang_m)))
        ry_m = 174 + int(27 * math.sin(math.radians(ang_m)))
        d.ellipse([rx_m - 3, ry_m - 2, rx_m + 3, ry_m + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
        if ang_m % 90 == 0:
            d.point((rx_m, ry_m - 1), fill=rgba((246, 250, 255)))
    d.polygon([(1095, 165), (1097, 172), (1104, 174), (1097, 176), (1095, 183), (1093, 176), (1086, 174), (1093, 172)],
              fill=rgba((232, 252, 255)))
    # Lush cattails & mossy shore boulders framing Bruinen River & Swan Lagoon shores
    for i_er, (rx_r, ry_r) in enumerate((
        (536, 176), (602, 274), (664, 344), (618, 472), (666, 514),
        (596, 678), (610, 744), (792, 666), (796, 742), (674, 792), (734, 804),
    )):
        ps.draw_cattail_clump(d, rx_r, ry_r, 4, blade_cols, WCOL['back_refl'], seed=500 + i_er)
    for i_eb, (bx_e, by_e, br_e, in_w) in enumerate((
        (596, 658, 5, True), (642, 654, 4, True), (772, 668, 5, True), (798, 736, 5, False),
        (606, 742, 5, True), (682, 760, 4, False), (642, 356, 4, False), (610, 526, 4, False),
    )):
        ps.draw_mossy_boulder(
            ground, bx_e, by_e, br_e, th['stone'], th['moss'], blade_cols,
            th['grass_ramp'][0], seed=600 + i_eb, in_water=in_w, water_col=WCOL['back_refl'],
        )
    d = ImageDraw.Draw(ground, 'RGBA')

    # Swan Lagoon East Timber Jetty (x=770..804, y=704..718 — live animated VillageSkiff docks right beside it!)
    d.rectangle([770, 704, 804, 718], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    for px_j in range(774, 803, 5):
        d.line([(px_j, 705), (px_j, 717)], fill=rgba(TIMBER['d']))
        d.line([(px_j + 1, 705), (px_j + 1, 717)], fill=rgba(TIMBER['hl']))
    for jx, jy in ((769, 702), (769, 715), (801, 702), (801, 715)):
        d.rectangle([jx, jy, jx + 3, jy + 4], fill=rgba(TIMBER['dd']), outline=rgba(OUTL))
        d.point((jx + 1, jy + 1), fill=rgba(GOLD['hl']))

    # 4. Draw the 3 Arched Timber Footbridges (strictly perpendicular across straight river runs!)
    draw_woodland_elven_bridge(d, 542, 211, 602, 237)
    draw_woodland_elven_bridge(d, 624, 405, 684, 431)
    draw_woodland_elven_bridge(d, 595, 569, 655, 595)

    # 5. Woodland Landmarks (Handcrafted pixel-art assemblies with Y-sorting, shading & grounded shadows!)
    def _draw_elven_bench(bx, by, orient="horiz", length=18):
        """Hand-crafted 3/4-perspective carved walnut & tufted-teal Elven bench with arched legs,
        armrests, contact shadow, and Y-sorted depth registration."""
        bw, bh = length + 10, 18
        bim = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bim, "RGBA")
        ox, oy = bw // 2, bh // 2 + 2
        if orient == "horiz":
            hl = length // 2
            eps.soft_ground_shadow(bim, ox - hl - 1, oy + 1, ox + hl + 1, oy + 5, 76)
            # Arched dark-walnut front & back legs
            for lx in (ox - hl + 1, ox + hl - 2):
                bd.rectangle([lx, oy - 1, lx + 1, oy + 3], fill=rgba(TIMBER['dd']))
                bd.point((lx, oy), fill=rgba(TIMBER['b']))
            # Carved wooden backrest rail (subtle 3/4 rear lip)
            bd.rectangle([ox - hl, oy - 6, ox + hl, oy - 4], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
            bd.line([(ox - hl + 1, oy - 5), (ox + hl - 1, oy - 5)], fill=rgba(TIMBER['hl']))
            # Bench frame + gold armrest caps
            bd.rectangle([ox - hl - 1, oy - 3, ox + hl + 1, oy + 1], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
            bd.rectangle([ox - hl - 1, oy - 5, ox - hl + 1, oy], fill=rgba(TIMBER['hl']), outline=rgba(OUTL))
            bd.rectangle([ox + hl - 1, oy - 5, ox + hl + 1, oy], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
            # Tufted sage/teal cushion with shadow crease & gold piping
            bd.rectangle([ox - hl + 2, oy - 3, ox + hl - 2, oy], fill=rgba(TEAL['b']))
            bd.line([(ox - hl + 2, oy - 3), (ox + hl - 2, oy - 3)], fill=rgba(TEAL['l']))
            bd.line([(ox - hl + 2, oy), (ox + hl - 2, oy)], fill=rgba(TEAL['d']))
            for tx in range(ox - hl + 5, ox + hl - 3, 4):
                bd.point((tx, oy - 2), fill=rgba(GOLD['hl']))
                bd.point((tx, oy - 1), fill=rgba(TEAL['d']))
        elif orient in ("diag_l", "diag_r"):
            s = -1 if orient == "diag_l" else 1
            eps.soft_ground_shadow(bim, ox - 8, oy, ox + 8, oy + 5, 74)
            # Angled 3/4 bench facing inward toward the ring center
            for step in range(-5, 6):
                px = ox + step
                py = oy - 1 + int(step * s * 0.42)
                bd.rectangle([px - 1, py - 2, px + 1, py + 1], fill=rgba(TIMBER['b']))
                bd.point((px, py - 3), fill=rgba(TIMBER['hl']))
                bd.point((px, py - 1), fill=rgba(TEAL['l'] if (step % 2 == 0) else TEAL['b']))
                bd.point((px, py), fill=rgba(TEAL['d']))
            # Front/back arched legs
            bd.rectangle([ox - 5, oy - 1 + int(-5 * s * 0.42), ox - 4, oy + 3 + int(-5 * s * 0.42)], fill=rgba(TIMBER['dd']))
            bd.rectangle([ox + 4, oy - 1 + int(5 * s * 0.42), ox + 5, oy + 3 + int(5 * s * 0.42)], fill=rgba(TIMBER['dd']))
            bd.point((ox, oy - 1), fill=rgba(GOLD['hl']))
        else:  # "vert"
            eps.soft_ground_shadow(bim, ox - 4, oy - 5, ox + 5, oy + 6, 74)
            bd.rectangle([ox - 3, oy - 6, ox + 3, oy + 5], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
            bd.line([(ox - 2, oy - 5), (ox - 2, oy + 4)], fill=rgba(TIMBER['hl']))
            bd.rectangle([ox - 1, oy - 4, ox + 2, oy + 3], fill=rgba(TEAL['b']))
            bd.line([(ox, oy - 4), (ox, oy + 3)], fill=rgba(TEAL['l']))
            bd.point((ox, oy - 1), fill=rgba(GOLD['hl']))
            bd.point((ox, oy + 2), fill=rgba(GOLD['hl']))
        bim = eps.material_outline(bim, eps.OUT_WARM, 0.36)
        px0, py0 = bx - bw // 2, by - bh // 2 - 2
        ground.alpha_composite(bim, (px0, py0))
        depth.add_sprite(bim, px0, py0, base_y=by + 3, channel="world", snow=False)

    # 5a. Council Ring of Imladris (Per-pixel weathered sandstone radial slabs + moss + dithered gold Star of Earendil!)
    cx, cy = 845, 505
    ring_w, ring_h = 84, 68
    ring_im = Image.new("RGBA", (ring_w, ring_h), (0, 0, 0, 0))
    rpx = ring_im.load()
    rcx, rcy = ring_w // 2, ring_h // 2
    crnd = random.Random(845505)
    for yy in range(ring_h):
        for xx in range(ring_w):
            dx, dy = xx - rcx, yy - rcy
            d_outer = math.hypot(dx / 38.0, dy / 30.0)
            d_inner = math.hypot(dx / 27.5, dy / 22.0)
            if d_outer > 1.03:
                continue
            ang = math.atan2(dy * 1.25, dx)
            jitter = 0.03 * math.sin(ang * 7.0) + 0.02 * math.cos(ang * 13.0)
            if d_outer > 1.0 + jitter:
                continue
            h_val = ((xx * 37 + yy * 73) ^ (xx * 13)) & 15
            if d_inner > 1.0:
                # Outer weathered mossy gravel & curbstones
                if d_outer > 0.93:
                    col = IVY['d'] if (h_val < 6) else (SANDSTONE['d'] if dy > 0 else SANDSTONE['b'])
                else:
                    col = TRAIL['dirt_l'] if (h_val > 5) else TRAIL['dirt_b']
                    if h_val == 0:
                        col = IVY['b']
            else:
                # Inner dressed sandstone radial slabs with mortar crevices & NW bevel!
                sector = int(((ang + math.pi) / (2.0 * math.pi)) * 8.0) % 8
                radial_seam = abs(((ang + math.pi) % (math.pi / 4.0)) - (math.pi / 8.0)) > (math.pi / 8.0 - 0.045)
                ring_seam = abs(d_inner - 0.56) < 0.045 or d_inner > 0.93
                if ring_seam or (radial_seam and d_inner > 0.36):
                    col = SANDSTONE['mortar'] if (h_val > 2) else IVY['d']
                else:
                    # Subtle per-slab tone variation + sunlit NW rim
                    lit = (-dx * 0.5 - dy * 0.7) > 0
                    if d_inner > 0.87:
                        col = SANDSTONE['hl'] if lit else SANDSTONE['d']
                    elif (sector + (0 if d_inner < 0.56 else 1)) % 2 == 0:
                        col = TRAIL['stone_l'] if (h_val > 4) else TRAIL['stone_b']
                    else:
                        col = TRAIL['stone_b'] if (h_val > 3) else SANDSTONE['b']
            rpx[xx, yy] = (*col, 255)
    # Dithered 8-pointed Star of Earendil inlaid in weathered gold & pearl-stone
    rd = ImageDraw.Draw(ring_im, "RGBA")
    rd.polygon([(rcx, rcy - 12), (rcx + 3, rcy - 4), (rcx + 13, rcy), (rcx + 3, rcy + 4),
                (rcx, rcy + 12), (rcx - 3, rcy + 4), (rcx - 13, rcy), (rcx - 3, rcy - 4)],
               fill=rgba(GOLD['b']), outline=rgba(GOLD['o']))
    rd.line([(rcx, rcy - 10), (rcx, rcy + 10)], fill=rgba(GOLD['hl']))
    rd.line([(rcx - 11, rcy), (rcx + 11, rcy)], fill=rgba(GOLD['hl']))
    rd.ellipse([rcx - 3, rcy - 3, rcx + 3, rcy + 3], fill=rgba((228, 248, 255)), outline=rgba(GOLD['o']))
    rd.point((rcx - 1, rcy - 1), fill=rgba((255, 255, 255)))
    ground.alpha_composite(ring_im, (cx - rcx, cy - rcy))

    # Directional Y-sorted carved Elven council benches facing the Star of Earendil!
    for deg, orient in (
        (210, "diag_l"), (250, "horiz"), (290, "horiz"), (330, "diag_r"),
        (30, "diag_l"), (90, "horiz"), (150, "diag_r"),
    ):
        bx = cx + int(30 * math.cos(math.radians(deg)))
        by = cy + int(24 * math.sin(math.radians(deg)))
        _draw_elven_bench(bx, by, orient=orient, length=16)

    # Four Y-sorted carved sandstone floral urns with grounded shadows & pixel leaf clusters
    for ux, uy in ((cx - 35, cy - 16), (cx + 35, cy - 16), (cx - 35, cy + 16), (cx + 35, cy + 16)):
        uim = Image.new("RGBA", (14, 16), (0, 0, 0, 0))
        ud = ImageDraw.Draw(uim, "RGBA")
        eps.soft_ground_shadow(uim, 2, 10, 11, 14, 72)
        # Pedestal & fluted bowl
        ud.rectangle([4, 10, 9, 12], fill=rgba(SANDSTONE['d']), outline=rgba(OUTL))
        ud.polygon([(3, 6), (10, 6), (9, 10), (4, 10)], fill=rgba(SANDSTONE['b']), outline=rgba(OUTL))
        ud.line([(4, 7), (4, 9)], fill=rgba(SANDSTONE['hl']))
        # Leafy blossom crown
        for lx_u, ly_u, lc_u in [(4, 4, IVY['d']), (9, 4, IVY['d']), (6, 3, IVY['b']), (7, 4, IVY['l']), (5, 5, IVY['b']), (8, 5, IVY['l'])]:
            ud.rectangle([lx_u, ly_u, lx_u + 1, ly_u + 1], fill=rgba(lc_u))
        ud.point((5, 3), fill=rgba((252, 248, 224)))
        ud.point((8, 4), fill=rgba((252, 218, 92)))
        uim = eps.material_outline(uim, eps.OUT_WARM, 0.35)
        ground.alpha_composite(uim, (ux - 7, uy - 10))
        depth.add_sprite(uim, ux - 7, uy - 10, base_y=uy + 3, channel="world", snow=False)

    # 5b. Children's Silver-Birch Swing (Y-sorted bark-textured birch A-frame, ropes & mossy seat!)
    swim = Image.new("RGBA", (36, 34), (0, 0, 0, 0))
    sd = ImageDraw.Draw(swim, "RGBA")
    eps.soft_ground_shadow(swim, 3, 25, 32, 31, 74)
    # Bark-textured angled silver-birch A-frame posts
    for step_y in range(24):
        frac = step_y / 23.0
        lx = int(round(11 - frac * 5))
        rx = int(round(24 + frac * 5))
        sy = 5 + step_y
        sd.rectangle([lx - 1, sy, lx + 1, sy], fill=rgba((232, 228, 216) if (step_y % 3 != 0) else (164, 156, 142)))
        sd.point((lx - 1, sy), fill=rgba(OUTL))
        sd.point((lx + 1, sy), fill=rgba((136, 128, 114)))
        sd.rectangle([rx - 1, sy, rx + 1, sy], fill=rgba((224, 218, 206) if (step_y % 4 != 0) else (154, 146, 132)))
        sd.point((rx + 1, sy), fill=rgba(OUTL))
    # Carved crossbar with gilded end-caps & vine wrap
    sd.rectangle([8, 4, 27, 7], fill=rgba(TIMBER['hl']), outline=rgba(OUTL))
    sd.line([(9, 5), (26, 5)], fill=rgba((246, 238, 216)))
    sd.point((8, 5), fill=rgba(GOLD['hl'])); sd.point((27, 5), fill=rgba(GOLD['hl']))
    sd.rectangle([10, 4, 12, 7], fill=rgba(IVY['b'])); sd.point((11, 4), fill=rgba(IVY['hl']))
    # Woven hemp ropes & shaded oak seat plank
    sd.line([(14, 8), (14, 22)], fill=rgba(SANDSTONE['l']))
    sd.line([(21, 8), (21, 22)], fill=rgba(SANDSTONE['l']))
    sd.rectangle([12, 22, 23, 25], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    sd.line([(13, 23), (22, 23)], fill=rgba(TIMBER['hl']))
    # Base wildflower tufts
    for fx_s in (5, 29):
        sd.rectangle([fx_s - 2, 27, fx_s + 2, 29], fill=rgba(IVY['b']))
        sd.point((fx_s, 27), fill=rgba((252, 246, 210)))
    swim = eps.material_outline(swim, eps.OUT_WARM, 0.35)
    ground.alpha_composite(swim, (736, 471))
    depth.add_sprite(swim, 736, 471, base_y=500, channel="world", snow=False)

    # 5c. Athelas & Moonflower Raised Woodland Herb Beds (Beveled timber frame + furrowed soil + organic pixel herbs!)
    eps.soft_ground_shadow(ground, 146, 194, 224, 259, 64)
    d.rectangle([147, 193, 221, 255], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    d.line([(148, 194), (220, 194)], fill=rgba(TIMBER['hl']))
    d.line([(148, 194), (148, 254)], fill=rgba(TIMBER['l']))
    d.line([(148, 254), (220, 254)], fill=rgba(TIMBER['dd']))
    # Rich furrowed soil interior with clod dithering
    d.rectangle([151, 197, 217, 251], fill=rgba((52, 38, 28)), outline=rgba(TIMBER['dd']))
    hrnd = random.Random(148194)
    for sy_soil in range(199, 250, 2):
        for sx_soil in range(153, 216, 2):
            sv = hrnd.random()
            if sv < 0.25:
                d.point((sx_soil, sy_soil), fill=rgba((68, 52, 38)))
            elif sv > 0.80:
                d.point((sx_soil, sy_soil), fill=rgba((38, 28, 20)))
    # Carved sandstone corner finials
    for sx_h, sy_h in ((146, 192), (218, 192), (146, 252), (218, 252)):
        d.rectangle([sx_h, sy_h, sx_h + 4, sy_h + 4], fill=rgba(SANDSTONE['l']), outline=rgba(OUTL))
        d.point((sx_h + 1, sy_h + 1), fill=rgba(SANDSTONE['hl']))
    # Organic multi-pixel herb tufts (irregular leaf clusters instead of uniform ovals!)
    for r_idx, row_y in enumerate(range(202, 248, 12)):
        d.line([(153, row_y + 4), (215, row_y + 4)], fill=rgba((38, 26, 18)))
        for hx in range(157, 214, 9):
            jx = hx + hrnd.randint(-1, 1)
            jy = row_y + hrnd.randint(-1, 1)
            leaf_m = IVY['b'] if r_idx % 2 == 0 else (56, 146, 98)
            leaf_l = IVY['l'] if r_idx % 2 == 0 else (84, 178, 122)
            # Dark base shadow + irregular leafy crown
            d.rectangle([jx - 3, jy + 1, jx + 3, jy + 4], fill=rgba(IVY['d']))
            d.rectangle([jx - 3, jy - 1, jx + 2, jy + 2], fill=rgba(leaf_m))
            d.rectangle([jx - 1, jy - 2, jx + 3, jy + 1], fill=rgba(leaf_l))
            blossom = (244, 252, 255) if r_idx == 0 else ((146, 236, 246) if r_idx == 1 else ((252, 218, 92) if r_idx == 2 else (216, 178, 244)))
            d.point((jx - 1, jy - 1), fill=rgba(blossom))
            d.point((jx + 2, jy + 1), fill=rgba(blossom))
    # Shaded wicker herb basket & copper watering can beside the herb beds
    eps.soft_ground_shadow(ground, 223, 236, 235, 243, 64)
    d.rectangle([224, 233, 233, 240], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    d.line([(225, 235), (232, 235)], fill=rgba(TIMBER['d']))
    d.line([(225, 238), (232, 238)], fill=rgba(TIMBER['d']))
    d.rectangle([225, 231, 232, 234], fill=rgba(IVY['l']))
    d.point((227, 231), fill=rgba((244, 252, 255)))
    eps.soft_ground_shadow(ground, 224, 249, 234, 253, 64)
    d.rectangle([225, 244, 232, 251], fill=rgba((186, 114, 66)), outline=rgba(OUTL))
    d.line([(226, 245), (226, 250)], fill=rgba((232, 168, 112)))
    d.line([(232, 247), (236, 244)], fill=rgba((214, 148, 92)), width=1)
    d.point((236, 243), fill=rgba((240, 188, 134)))

    # 5d. White-Steed Sunlit Paddock (natural textured grass + worn hoof-dirt + shingled hay shelter + bales!)
    prnd = random.Random(515)
    # Organic hoof-worn dirt patches near the gate & watering trough (NO flat green fill!)
    for wx_p, wy_p, wr_p in ((331, 405, 16), (284, 369, 14), (376, 382, 12)):
        for _ in range(wr_p * 5):
            px_d = int(wx_p + prnd.gauss(0, wr_p * 0.45))
            py_d = int(wy_p + prnd.gauss(0, wr_p * 0.35))
            if 258 <= px_d <= 408 and 346 <= py_d <= 410:
                d.point((px_d, py_d), fill=rgba(TRAIL['dirt_b'] if prnd.random() < 0.55 else TRAIL['dirt_d']))
    # Natural meadow grass tufts & tiny white clover blossoms scattered across the real textured grass
    for _ in range(44):
        gx_t = prnd.randint(260, 406)
        gy_t = prnd.randint(348, 408)
        d.line([(gx_t, gy_t), (gx_t - 1, gy_t - 2)], fill=rgba(GRASS['ll']))
        d.line([(gx_t + 2, gy_t), (gx_t + 2, gy_t - 2)], fill=rgba(GRASS['l']))
        if prnd.random() < 0.28:
            d.point((gx_t + 1, gy_t - 2), fill=rgba((248, 246, 224)))
    # Fence rails & posts with south gate opening
    d.rectangle([254, 342, 412, 414], outline=rgba(TIMBER['hl']), width=2)
    d.rectangle([253, 341, 413, 415], outline=rgba(TIMBER['o']), width=1)
    d.rectangle([318, 412, 344, 417], fill=rgba(GRASS['b']))
    for fx in range(254, 413, 18):
        d.rectangle([fx - 1, 339, fx + 1, 346], fill=rgba(TIMBER['hl']), outline=rgba(OUTL))
        if not (316 <= fx <= 346):
            d.rectangle([fx - 1, 411, fx + 1, 418], fill=rgba(TIMBER['hl']), outline=rgba(OUTL))
    for gx_p in (315, 344):
        d.rectangle([gx_p, 409, gx_p + 4, 419], fill=rgba(SANDSTONE['l']), outline=rgba(OUTL))
        d.point((gx_p + 1, 410), fill=rgba(GOLD['hl']))
    # Two-Stall Open-Roof Elven Steed Stable inside the NE corner of the paddock (x: 332..408, y: 342..386)
    st_im = Image.new('RGBA', (78, 46), (0, 0, 0, 0))
    std = ImageDraw.Draw(st_im)
    # Warm timber plank floor across both stalls
    std.rectangle([4, 8, 73, 43], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
    for py_s in range(10, 42, 4):
        std.line([(5, py_s), (72, py_s)], fill=rgba(TIMBER['b']))
        std.line([(5, py_s + 2), (72, py_s + 2)], fill=rgba(TIMBER['dd']))
    # Soft golden straw bedding in West Stall (Asfaloth: x=352, y=376) & East Stall (Rochallor: x=388, y=376)
    for st_x0, st_x1 in ((7, 36), (41, 70)):
        std.rounded_rectangle([st_x0, 16, st_x1, 41], radius=3, fill=rgba((188, 152, 66)))
        for _ in range(28):
            sx_h = prnd.randint(st_x0 + 2, st_x1 - 3)
            sy_h = prnd.randint(18, 39)
            std.line([(sx_h, sy_h), (sx_h + prnd.randint(-2, 3), sy_h + prnd.randint(-1, 1))],
                     fill=rgba((232, 202, 108) if prnd.random() < 0.55 else (154, 118, 46)))
    # North back wall & east/west timber walls with mossy sandstone trim
    std.rectangle([1, 1, 76, 10], fill=rgba(SANDSTONE['d']), outline=rgba(OUTL))
    std.rectangle([2, 2, 75, 8], fill=rgba(TIMBER['b']), outline=rgba(TIMBER['o']))
    std.line([(3, 3), (74, 3)], fill=rgba(GOLD['l']))
    std.rectangle([1, 1, 5, 44], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    std.rectangle([72, 1, 76, 44], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    # Center timber stall partition dividing the two stalls
    std.rectangle([37, 9, 40, 42], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    std.line([(38, 10), (38, 41)], fill=rgba(TIMBER['hl']))
    # Two wooden hay mangers brimming with golden hay along the north wall
    for mx0, mx1 in ((10, 32), (45, 67)):
        std.rounded_rectangle([mx0, 10, mx1, 16], radius=2, fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        std.rectangle([mx0 + 2, 11, mx1 - 2, 14], fill=rgba((216, 178, 76)))
        std.line([(mx0 + 3, 12), (mx1 - 3, 12)], fill=rgba((248, 224, 128)))
    # Carved front entrance posts along the open south front (leaving both stalls wide open!)
    for pfx in (1, 37, 72):
        std.rectangle([pfx, 40, pfx + 4, 45], fill=rgba(SANDSTONE['l']), outline=rgba(OUTL))
        std.point((pfx + 1, 41), fill=rgba(GOLD['hl']))
    ground = paste_with_shadow(ground, st_im, 331, 341, off=(2, 3), strength=0.45)
    d = ImageDraw.Draw(ground, 'RGBA')
    # Neat spare straw hay bales tucked beside the west side of the stable (stall fronts stay wide open!)
    for hbx, hby in ((316, 346), (316, 356)):
        d.rounded_rectangle([hbx, hby, hbx + 12, hby + 8], radius=2, fill=rgba((204, 166, 68)), outline=rgba(OUTL))
        d.line([(hbx + 1, hby + 1), (hbx + 11, hby + 1)], fill=rgba((246, 222, 128)))
        d.line([(hbx + 1, hby + 4), (hbx + 11, hby + 4)], fill=rgba((178, 138, 52)))
        d.line([(hbx + 4, hby), (hbx + 4, hby + 8)], fill=rgba(TIMBER['d']))
        d.line([(hbx + 8, hby), (hbx + 8, hby + 8)], fill=rgba(TIMBER['d']))
    # Water trough with water sheen + wooden bucket
    d.rounded_rectangle([268, 353, 300, 367], radius=3, fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    d.rectangle([271, 356, 297, 364], fill=rgba(WATER['l']))
    d.line([(273, 358), (288, 358)], fill=rgba(WATER['foam']))
    d.ellipse([303, 356, 311, 364], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
    d.ellipse([304, 357, 310, 361], fill=rgba(WATER['ll']))

    # 5e. Hand-Carved Mossy Star-Water Quenching Basin, Horned Anvil & Mithril Rack (x=374..436, y=422..460)
    gpx = ground.load()
    qcx, qcy = 395, 442
    for yy in range(424, 460):
        for xx in range(374, 416):
            dx, dy = xx - qcx, yy - qcy
            d_o = math.hypot(dx / 19.0, dy / 15.5)
            d_i = math.hypot(dx / 13.0, dy / 10.5)
            if d_o <= 1.0:
                ang = math.atan2(dy / 0.80, dx)
                if d_o > 0.94:
                    gpx[xx, yy] = (46, 52, 54, 255)
                elif d_i > 1.0:
                    seg = int((ang + math.pi) / (math.pi / 6.0))
                    seg_n = int((math.atan2((dy + 1) / 0.80, dx + 1) + math.pi) / (math.pi / 6.0))
                    if seg != seg_n:
                        gpx[xx, yy] = (52, 56, 60, 255)
                    else:
                        lit = (-dx * 0.6 - dy) > 0
                        b_ = 114 if lit else 86
                        gpx[xx, yy] = (b_, b_ + 4, b_ + 8, 255)
                else:
                    # Deep-to-shallow rippled star-water
                    if d_i > 0.82:
                        gpx[xx, yy] = (42, 108, 134, 255)
                    elif d_i > 0.45:
                        gpx[xx, yy] = (64, 152, 178, 255) if (xx + yy) % 3 else (52, 134, 162, 255)
                    else:
                        gpx[xx, yy] = (104, 192, 212, 255) if (xx + yy) % 2 == 0 else (84, 174, 198, 255)
    d.line([(388, 438), (393, 438)], fill=rgba((214, 246, 252)))
    d.line([(396, 444), (401, 444)], fill=rgba((186, 232, 244)))
    draw_mossy_boulder(d, 376, 432, 4)
    draw_mossy_boulder(d, 414, 448, 4)
    # Sculpted horned silver anvil on grained oak stump + mithril ingot rack
    an_o = Image.new("RGBA", (18, 16), (0, 0, 0, 0))
    apx_o = an_o.load()
    eps.draw_wood_box(apx_o, 4, 8, 13, 14, eps.WOOD_OAK, seed=420, horizontal=False)
    for x in range(2, 16):
        apx_o[x, 4] = (212, 224, 238, 255) if x < 12 else (164, 178, 198, 255)
    for x in range(4, 15):
        apx_o[x, 5] = (154, 168, 188, 255) if x < 12 else (112, 124, 144, 255)
    for x in range(6, 12):
        apx_o[x, 6] = (106, 118, 138, 255); apx_o[x, 7] = (86, 96, 114, 255)
    ground.alpha_composite(eps.material_outline(an_o, eps.OUT_COOL, 0.42), (414, 429))
    rk = Image.new("RGBA", (18, 12), (0, 0, 0, 0))
    rpx = rk.load()
    eps.draw_wood_box(rpx, 2, 2, 15, 9, eps.WOOD_DARK, seed=422, horizontal=True)
    for ix_f in (4, 8, 12):
        for iy_f in (4, 5, 6, 7):
            rpx[ix_f, iy_f] = (196, 236, 246, 255) if iy_f == 4 else ((146, 196, 218, 255) if iy_f < 7 else (92, 134, 158, 255))
            rpx[ix_f + 1, iy_f] = (146, 196, 218, 255) if iy_f < 7 else (78, 114, 138, 255)
    ground.alpha_composite(eps.material_outline(rk, eps.OUT_WARM, 0.42), (414, 447))

    # 5f. Forest Archery Glade (natural dappled grass + worn archer's footing + stone markers + tripod targets!)
    # Worn mossy-dirt footing along the shooting line (NO flat green rectangle!)
    for _ in range(90):
        ax_d = int(prnd.gauss(326, 5.5))
        ay_d = prnd.randint(550, 596)
        if 316 <= ax_d <= 338:
            d.point((ax_d, ay_d), fill=rgba(TRAIL['dirt_b'] if prnd.random() < 0.55 else TRAIL['dirt_d']))
    # Low weathered stone yardage markers along the natural meadow range
    for mx_a in (352, 378, 402):
        for my_a in (549, 597):
            d.rectangle([mx_a, my_a, mx_a + 4, my_a + 2], fill=rgba(SANDSTONE['b']), outline=rgba(SANDSTONE['d']))
    # Shooting line stones & carved wooden shooting stand + quiver rack
    for sy_st in range(551, 597, 6):
        d.rectangle([323, sy_st, 327, sy_st + 4], fill=rgba(SANDSTONE['l']), outline=rgba(SANDSTONE['d']))
    d.rectangle([318, 566, 324, 582], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    d.line([(319, 568), (323, 568)], fill=rgba(GOLD['hl']))
    # Arrow quiver barrel beside shooter
    d.ellipse([329, 548, 337, 556], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
    for qx in (331, 333, 335):
        d.point((qx, 547), fill=rgba((248, 250, 255)))
    # Twin tripod straw targets with crisp concentric teal & gold bullseyes
    for ty in (560, 586):
        d.line([(416, ty + 6), (424, ty + 11)], fill=rgba(TIMBER['dd']), width=2)
        d.line([(416, ty - 6), (424, ty - 10)], fill=rgba(TIMBER['dd']), width=2)
        d.rectangle([415, ty - 8, 423, ty + 8], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        d.ellipse([409, ty - 8, 421, ty + 8], fill=rgba((238, 224, 178)), outline=rgba(OUTL))
        d.ellipse([411, ty - 6, 419, ty + 6], fill=rgba(TEAL['b']))
        d.ellipse([413, ty - 3, 418, ty + 3], fill=rgba(GOLD['hl']))
        d.point((415, ty), fill=rgba((255, 255, 240)))

    # 5g. Hanging Silvan Cloak Trellis & Flagstone Dye Yard (x=1028..1106, y=368..424)
    d.rounded_rectangle([1028, 370, 1106, 422], radius=5, fill=rgba(TRAIL['dirt_l']), outline=rgba(TRAIL['edge']))
    for flx in range(1036, 1102, 14):
        for fly in (384, 404):
            d.rounded_rectangle([flx, fly, flx + 10, fly + 8], radius=2, fill=rgba(TRAIL['stone_b']), outline=rgba(TRAIL['edge']))
    for dx_r, cloth_c, cloth_hl in (
        (1032, TEAL['b'], TEAL['hl']),
        (1056, (108, 152, 94), (154, 198, 134)),
        (1080, (132, 102, 168), (182, 154, 214)),
    ):
        d.rectangle([dx_r, 374, dx_r + 2, 394], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        d.rectangle([dx_r + 16, 374, dx_r + 18, 394], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        d.rectangle([dx_r - 1, 373, dx_r + 19, 377], fill=rgba(TIMBER['hl']), outline=rgba(OUTL))
        d.rectangle([dx_r + 2, 377, dx_r + 16, 392], fill=rgba(cloth_c), outline=rgba(OUTL))
        d.line([(dx_r + 5, 378), (dx_r + 5, 390)], fill=rgba(cloth_hl))
        d.line([(dx_r + 11, 378), (dx_r + 11, 390)], fill=rgba(shade(cloth_c, 0.78)))
        d.line([(dx_r + 3, 389), (dx_r + 15, 389)], fill=rgba(GOLD['hl']))
    for vi, (vx, vc) in enumerate(((1036, TEAL['b']), (1060, (118, 84, 152)), (1084, (196, 154, 62)))):
        vt = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
        vpx = vt.load()
        v_dd, v_d, v_m, v_l = eps.ramp4(eps.mute_rgb(vc, 0.56, 0.78))
        eps.soft_ground_shadow(vt, 2, 12, 17, 18, 75)
        # Coopered wooden vat body & iron hoop
        for y in range(8, 16):
            for x in range(3, 16):
                if y == 15 and x in (3, 15):
                    continue
                vpx[x, y] = eps.IRON[1] if y == 12 else (eps.WOOD_OAK[2 if x < 10 else 1] if x % 3 else eps.WOOD_DARK[0])
        # Rim & swirling dithered dye
        for y in range(4, 12):
            for x in range(3, 16):
                dist = math.hypot((x - 9.0) / 6.2, (y - 7.5) / 3.8)
                if dist <= 1.0:
                    if dist > 0.72:
                        vpx[x, y] = eps.WOOD_OAK[3 if y < 7 else 1]
                    else:
                        vpx[x, y] = v_l if (dist < 0.35 or (x + y) % 3 == 0) else v_m
        # Angled wooden stir paddle
        for i in range(6):
            vpx[11 + i, 3 + i] = eps.WOOD_OAK[3]; vpx[11 + i, 4 + i] = eps.WOOD_OAK[1]
        ground.alpha_composite(eps.material_outline(vt, eps.OUT_WARM, 0.42), (vx - 2, 400))

    # 5h. Grand Curved Birch Acoustic Song-Shell Arbor (Y-sorted 3/4-perspective carved pavilion + stage dais!)
    # Stepped weathered sandstone stage platform on ground (tucked cleanly west of the N-S road at (1066, 514))
    eps.soft_ground_shadow(ground, 1040, 506, 1094, 532, 72)
    d.ellipse([1042, 505, 1090, 529], fill=rgba(SANDSTONE['d']), outline=rgba(OUTL))
    d.ellipse([1045, 503, 1087, 525], fill=rgba(TRAIL['stone_l']), outline=rgba(GOLD['b']), width=1)
    d.polygon([(1066, 508), (1068, 513), (1073, 514), (1068, 515), (1066, 520), (1064, 515), (1059, 514), (1064, 513)], fill=rgba(GOLD['hl']))
    # Y-sorted carved birch acoustic vault shell (per-pixel curved shading + acoustic timber ribs + ivy!)
    sh_w, sh_h = 70, 44
    shim = Image.new("RGBA", (sh_w, sh_h), (0, 0, 0, 0))
    shpx = shim.load()
    scx, scy = sh_w // 2, 34
    for yy in range(4, 35):
        for xx in range(3, sh_w - 3):
            dx, dy = xx - scx, yy - scy
            if dy > 0:
                continue
            r_o = math.hypot(dx / 30.0, dy / 28.0)
            r_i = math.hypot(dx / 24.0, (dy + 2) / 21.0)
            if r_o <= 1.0:
                if r_i > 1.0:
                    # Outer carved birch arch rim with sunlit NW bevel
                    lit = (-dx * 0.55 - dy * 0.8) > 0
                    shpx[xx, yy] = (*TIMBER['hl'], 255) if (lit and (xx + yy) % 2 == 0) else ((*TIMBER['l'], 255) if lit else (*TIMBER['b'], 255))
                else:
                    # Concave acoustic golden-oak interior with radial ribs & deep upper recess shading
                    ang_r = math.atan2(-dy, dx)
                    is_rib = abs(((ang_r) % (math.pi / 6.0)) - (math.pi / 12.0)) > (math.pi / 12.0 - 0.05)
                    depth_s = max(0.0, min(1.0, -dy / 22.0))
                    if is_rib:
                        shpx[xx, yy] = (*TIMBER['d'], 255) if depth_s > 0.55 else (*GOLD['d'], 255)
                    elif depth_s > 0.62:
                        shpx[xx, yy] = (*TIMBER['dd'], 255)
                    elif depth_s > 0.34:
                        shpx[xx, yy] = (*GOLD['b'], 255) if (xx + yy) % 2 == 0 else (*GOLD['d'], 255)
                    else:
                        shpx[xx, yy] = (*GOLD['l'], 255)
    shd = ImageDraw.Draw(shim, "RGBA")
    # Flanking carved wooden pillars grounding the arch onto the stage
    for px_a in (6, sh_w - 11):
        shd.rectangle([px_a, 24, px_a + 4, 38], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        shd.line([(px_a + 1, 25), (px_a + 1, 37)], fill=rgba(TIMBER['hl']))
    # Gilded harp stand centered on the stage front
    shd.line([(scx - 2, 34), (scx - 2, 26)], fill=rgba(GOLD['hl']))
    shd.line([(scx - 2, 26), (scx + 3, 29)], fill=rgba(GOLD['l']))
    shd.line([(scx + 3, 29), (scx - 2, 34)], fill=rgba(GOLD['b']))
    # Draped pixel-leaf ivy garlands & golden blossoms along the shell crest
    for ix_s, iy_s in ((8, 25), (sh_w - 10, 25), (16, 12), (sh_w - 18, 12), (scx, 6)):
        shd.rectangle([ix_s - 3, iy_s - 2, ix_s + 3, iy_s + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
        shd.point((ix_s - 1, iy_s - 1), fill=rgba(IVY['hl']))
        shd.point((ix_s + 1, iy_s), fill=rgba((252, 228, 108)))
    shim = eps.material_outline(shim, eps.OUT_WARM, 0.38)
    ground.alpha_composite(shim, (1066 - scx, 476))
    depth.add_sprite(shim, 1066 - scx, 476, base_y=514, channel="world", snow=False)

    # Directional Y-sorted amphitheater benches facing the Song-Shell stage!
    for b_ang, orient in ((34, "diag_l"), (68, "horiz"), (112, "horiz"), (146, "diag_r")):
        bx = 1066 + int(31 * math.cos(math.radians(b_ang)))
        by = 522 + int(23 * math.sin(math.radians(b_ang)))
        _draw_elven_bench(bx, by, orient=orient, length=16)

    # 5i. Golden Orchard & Niphredil Blossom Glade (natural textured grass + weathered stone wall + mulched fruit beds!)
    # Low weathered ashlar sandstone garden wall around orchard (individual blocks + mossy caps — NO flat green fill!)
    for wx_o in range(1062, 1234, 10):
        for wy_o in (659, 747):
            if 1138 <= wx_o <= 1158 and wy_o == 659:
                continue  # North garden entrance opening
            bcol = SANDSTONE['b'] if (wx_o // 10) % 2 == 0 else SANDSTONE['l']
            d.rectangle([wx_o, wy_o, wx_o + 9, wy_o + 4], fill=rgba(bcol), outline=rgba(SANDSTONE['o']))
            d.line([(wx_o + 1, wy_o + 1), (wx_o + 8, wy_o + 1)], fill=rgba(SANDSTONE['hl']))
            if prnd.random() < 0.25:
                d.point((wx_o + 3, wy_o + 1), fill=rgba(IVY['l']))
    for wy_o in range(663, 746, 9):
        for wx_o in (1060, 1231):
            bcol = SANDSTONE['b'] if (wy_o // 9) % 2 == 0 else SANDSTONE['d']
            d.rectangle([wx_o, wy_o, wx_o + 4, wy_o + 8], fill=rgba(bcol), outline=rgba(SANDSTONE['o']))
            d.point((wx_o + 1, wy_o + 1), fill=rgba(SANDSTONE['hl']))
    # Central carved stone sundial / birdbath on stepping-stone pad
    d.ellipse([1136, 695, 1160, 715], fill=rgba(TRAIL['stone_b']), outline=rgba(SANDSTONE['d']))
    # Hand-carved mossy sandstone garden well-basin with rippled water
    gw = Image.new('RGBA', (22, 20), (0, 0, 0, 0))
    gwpx = gw.load()
    eps.soft_ground_shadow(gw, 2, 4, 19, 18, 70)
    for yy in range(2, 17):
        for xx in range(2, 20):
            dx, dy = xx - 10.5, yy - 9.0
            d_o = math.hypot(dx / 8.2, dy / 6.8)
            d_i = math.hypot(dx / 5.0, dy / 4.0)
            if d_o <= 1.0:
                if d_i > 1.0:
                    lit = (-dx * 0.6 - dy) > 0
                    gwpx[xx, yy] = (*SANDSTONE['hl'], 255) if (lit and (xx + yy) % 2 == 0) else ((*SANDSTONE['b'], 255) if lit else (*SANDSTONE['d'], 255))
                else:
                    gwpx[xx, yy] = (54, 134, 158, 255) if d_i > 0.7 else ((96, 184, 202, 255) if (xx + yy) % 2 == 0 else (76, 162, 184, 255))
    gwpx[9, 8] = (224, 248, 252, 255); gwpx[10, 8] = (224, 248, 252, 255)
    gw = eps.material_outline(gw, eps.OUT_WARM, 0.42)
    ground.alpha_composite(gw, (1137, 696))
    d.point((1148, 704), fill=rgba(GOLD['hl']))
    for row_y in range(673, 741, 18):
        for fx in range(1075, 1225, 22):
            if 1132 <= fx <= 1164 and 690 <= row_y <= 718:
                continue
            # Pixel-clustered fruit bush sprite with grounded mulch shadow & Y-sorting
            bim = Image.new("RGBA", (18, 16), (0, 0, 0, 0))
            bpx = bim.load()
            eps.soft_ground_shadow(bim, 2, 9, 15, 14, 70)
            for by_i in range(2, 13):
                for bx_i in range(2, 16):
                    # Three overlapping organic leaf lobes
                    d1 = math.hypot((bx_i - 6.5) / 4.6, (by_i - 7.5) / 4.0)
                    d2 = math.hypot((bx_i - 11.2) / 4.4, (by_i - 7.8) / 3.8)
                    d3 = math.hypot((bx_i - 8.8) / 4.2, (by_i - 5.4) / 3.6)
                    md = min(d1, d2, d3)
                    if md <= 1.0:
                        lit = (by_i < 7 and bx_i < 11)
                        if md > 0.80 and by_i > 7:
                            bpx[bx_i, by_i] = (*IVY['d'], 255)
                        elif lit and ((bx_i + by_i) % 2 == 0):
                            bpx[bx_i, by_i] = (*IVY['hl'], 255)
                        elif lit or md < 0.55:
                            bpx[bx_i, by_i] = (*IVY['l'], 255)
                        else:
                            bpx[bx_i, by_i] = (*IVY['b'], 255)
            # Golden pears & white niphredil blossoms nestled in the foliage
            fc = (252, 218, 72) if (fx + row_y) % 2 == 0 else (244, 250, 255)
            fc_sh = (224, 174, 48) if (fx + row_y) % 2 == 0 else (206, 224, 236)
            for px_f, py_f in ((6, 6), (11, 7), (8, 4)):
                bpx[px_f, py_f] = (*fc, 255)
                bpx[px_f + 1, py_f] = (*fc, 255)
                bpx[px_f, py_f + 1] = (*fc_sh, 255)
            bim = eps.material_outline(bim, eps.OUT_WARM, 0.36)
            ground.alpha_composite(bim, (fx - 9, row_y - 8))
            depth.add_sprite(bim, fx - 9, row_y - 8, base_y=row_y + 4, channel="world", snow=False)
    # Woven-pixel overflowing golden-pear harvest baskets beside the orchard wall
    for hbx_o, hby_o in ((1069, 738), (1083, 740), (1220, 738)):
        eps.soft_ground_shadow(ground, hbx_o - 6, hby_o, hbx_o + 6, hby_o + 5, 68)
        d.rectangle([hbx_o - 5, hby_o - 2, hbx_o + 5, hby_o + 4], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        d.line([(hbx_o - 4, hby_o), (hbx_o + 4, hby_o)], fill=rgba(TIMBER['d']))
        d.line([(hbx_o - 4, hby_o + 2), (hbx_o + 4, hby_o + 2)], fill=rgba(TIMBER['dd']))
        for px_p, py_p in ((hbx_o - 3, hby_o - 3), (hbx_o, hby_o - 4), (hbx_o + 2, hby_o - 3)):
            d.rectangle([px_p, py_p, px_p + 2, py_p + 2], fill=rgba((244, 198, 56)), outline=rgba((148, 104, 26)))
            d.point((px_p, py_p), fill=rgba((255, 242, 148)))

    # 5j. Village-Wide Outdoor Elven Storytelling Micro-Props!
    # Carved Elven directional signpost at the central crossroads near Bridge 2 (x=714, y=424)
    d.ellipse([710, 434, 719, 439], fill=rgba(GRASS['dd']))
    with depth.capture_region(698, 412, 728, 439, base_y=436, snow=False) as (_im, od):
        od.rectangle([713, 416, 716, 436], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        od.polygon([(706, 418), (722, 418), (725, 421), (722, 423), (706, 423)], fill=rgba(TIMBER['hl']), outline=rgba(OUTL))
        od.polygon([(704, 424), (720, 424), (720, 429), (704, 429), (701, 426)], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
        od.point((714, 415), fill=rgba(GOLD['hl']))
    # Mossy stone well / spring basin in the West Terraces (x=298, y=488)
    with depth.capture_region(280, 464, 316, 505, base_y=501, snow=False) as (_im, od):
        od.ellipse([286, 482, 310, 502], fill=rgba(SANDSTONE['d']), outline=rgba(OUTL))
        od.ellipse([288, 483, 308, 499], fill=rgba(SANDSTONE['l']), outline=rgba(OUTL))
        od.ellipse([292, 486, 304, 495], fill=rgba(WATER['b']))
        od.line([(289, 488), (289, 474)], fill=rgba(TIMBER['d']), width=2)
        od.line([(307, 488), (307, 474)], fill=rgba(TIMBER['d']), width=2)
        od.polygon([(284, 476), (298, 468), (312, 476)], fill=rgba(TEAL['b']), outline=rgba(OUTL))
        od.line([(287, 475), (309, 475)], fill=rgba(GOLD['hl']))
    # Outdoor tea benches & firewood stacks beside Bakery, Ranger Lodge & Grand Hall terrace
    for btx, bty in ((786, 416), (986, 416), (1174, 272)):
        _draw_elven_bench(btx, bty, orient="horiz", length=20)
    # Stacked firewood logs & cooling bread crate by Lembas Bakery (x=378, y=724)
    for wly in (720, 724, 728):
        d.rounded_rectangle([372, wly, 386, wly + 4], radius=1, fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        d.line([(374, wly + 1), (384, wly + 1)], fill=rgba(TIMBER['hl']))
    d.rectangle([488, 720, 500, 730], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    d.ellipse([490, 722, 498, 728], fill=rgba((234, 192, 108)))

    # Handcrafted 3/4-Perspective Architectural Forest Waygate Builder (North Rivendell Gate & South Canopy Gate!)
    def draw_elven_waygate(base_im, cx, cy, style='rivendell', seed=71):
        sw, sh = 88, 66
        spr = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(spr)
        grnd = random.Random(seed)
        mx = sw // 2
        pl, pr = mx - 24, mx + 24
        base_y = sh - 8
        beam_y = 26

        # 1. Grounded Mossy Ashlar Stone Plinths & Carved Timber/Stone Gate Piers
        for px_c in (pl, pr):
            # Wide stepped sandstone plinth
            sd.rounded_rectangle([px_c - 8, base_y - 8, px_c + 8, base_y + 2], radius=2, fill=rgba(SANDSTONE['d']), outline=rgba(OUTL))
            sd.rectangle([px_c - 7, base_y - 7, px_c + 7, base_y - 2], fill=rgba(SANDSTONE['b']))
            sd.line([(px_c - 6, base_y - 7), (px_c + 6, base_y - 7)], fill=rgba(SANDSTONE['hl']))
            sd.line([(px_c, base_y - 7), (px_c, base_y + 1)], fill=rgba(SANDSTONE['mortar']))
            # Tall carved vertical gate pillar (sandstone ashlar for Rivendell, mossy oak-and-stone for Canopy!)
            if style == 'rivendell':
                _draw_weathered_ashlar(sd, px_c - 5, beam_y + 2, px_c + 5, base_y - 7, SANDSTONE, grnd, row_h=5, block_w=5)
                sd.rectangle([px_c - 5, beam_y + 2, px_c + 5, base_y - 7], outline=rgba(OUTL))
                # Gold vertical inlay trim & carved walnut capital
                sd.line([(px_c, beam_y + 5), (px_c, base_y - 10)], fill=rgba(GOLD['b']))
                sd.rectangle([px_c - 6, beam_y, px_c + 6, beam_y + 4], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                sd.line([(px_c - 5, beam_y + 1), (px_c + 5, beam_y + 1)], fill=rgba(GOLD['hl']))
            else:
                sd.rectangle([px_c - 5, beam_y + 2, px_c + 5, base_y - 7], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                sd.line([(px_c - 3, beam_y + 3), (px_c - 3, base_y - 8)], fill=rgba(TIMBER['hl']))
                sd.line([(px_c + 2, beam_y + 3), (px_c + 2, base_y - 8)], fill=rgba(TIMBER['dd']))
                # Iron/gold strap band & flared wooden corbel
                sd.rectangle([px_c - 6, beam_y, px_c + 6, beam_y + 4], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
                sd.line([(px_c - 5, beam_y + 1), (px_c + 5, beam_y + 1)], fill=rgba(TIMBER['hl']))

        # 2. Carved Timber Crossbeam Lintel & Curved Corner Knee-Braces (clean 3/4 gateway geometry!)
        sd.rectangle([pl - 8, beam_y - 4, pr + 8, beam_y + 2], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        sd.line([(pl - 7, beam_y - 3), (pr + 7, beam_y - 3)], fill=rgba(TIMBER['hl']))
        sd.line([(pl - 7, beam_y + 1), (pr + 7, beam_y + 1)], fill=rgba(TIMBER['dd']))
        # Diagonal knee-braces supporting the overhead crossbeam
        sd.polygon([(pl + 5, beam_y + 2), (pl + 13, beam_y + 2), (pl + 5, beam_y + 10)], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        sd.polygon([(pr - 5, beam_y + 2), (pr - 13, beam_y + 2), (pr - 5, beam_y + 10)], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        # Twin glowing warm golden lanterns suspended cleanly beneath the lintel!
        for lx_g in (pl + 11, pr - 11):
            sd.line([(lx_g, beam_y + 2), (lx_g, beam_y + 6)], fill=rgba(OUTL))
            sd.ellipse([lx_g - 3, beam_y + 5, lx_g + 3, beam_y + 11], fill=rgba((254, 224, 128)), outline=rgba(GOLD['o']))
            sd.point((lx_g - 1, beam_y + 7), fill=rgba((255, 255, 244)))

        # 3. Shingled Pitched 3/4-View Gatehouse Roof Hood (matches Imladris Glade's pavilion roofs!)
        if style == 'rivendell':
            rpal = dict(o=(20, 44, 44), d=(36, 86, 82), b=(52, 118, 110), l=(80, 152, 142), hl=(124, 190, 178))
        else:
            rpal = dict(o=(42, 24, 18), d=(104, 58, 34), b=(142, 84, 46), l=(178, 116, 66), hl=(216, 156, 98))
        rx0, rx1 = pl - 12, pr + 12
        ry0, ry1 = 6, beam_y - 2
        ridge_y = ry0 + 7
        sd.polygon([(rx0 + 8, ry0), (rx1 - 8, ry0), (rx1 - 3, ridge_y), (rx1 + 2, ry1), (rx0 - 2, ry1), (rx0 + 3, ridge_y)],
                   fill=rgba(rpal['b']), outline=rgba(rpal['o']))
        sd.polygon([(rx0 + 8, ry0), (rx1 - 8, ry0), (rx1 - 3, ridge_y), (rx0 + 3, ridge_y)],
                   fill=rgba(rpal['d']), outline=rgba(rpal['o']))
        # Individual scalloped pixel shingles across sunlit south roof slope
        sy, row_i = ridge_y + 2, 0
        while sy < ry1 - 2:
            sh_r = min(4, ry1 - 2 - sy)
            sx = rx0 + 3 + (row_i % 2) * 3
            while sx < rx1 - 6:
                rv = grnd.random()
                col = rpal['hl'] if rv < 0.25 else (rpal['l'] if rv < 0.72 else rpal['b'])
                sd.rounded_rectangle([sx, sy, sx + 5, sy + sh_r], radius=1, fill=rgba(col), outline=rgba(rpal['d']))
                if grnd.random() < 0.14:
                    sd.point((sx + 2, sy + 1), fill=rgba(IVY['l']))
                sx += 6
            sy += 4
            row_i += 1
        # Golden carved ridge beam with upturned Elven gable tips + central emblem finial!
        sd.rectangle([rx0 + 5, ridge_y - 2, rx1 - 5, ridge_y + 1], fill=rgba(GOLD['b']), outline=rgba(GOLD['o']))
        sd.polygon([(rx0 + 5, ridge_y), (rx0 - 3, ridge_y - 6), (rx0 + 9, ridge_y - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))
        sd.polygon([(rx1 - 5, ridge_y), (rx1 + 3, ridge_y - 6), (rx1 - 9, ridge_y - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))
        if style == 'rivendell':
            sd.line([(mx, ridge_y - 9), (mx, ridge_y - 2)], fill=rgba(GOLD['hl']), width=2)
            sd.point((mx, ridge_y - 10), fill=rgba((255, 252, 224)))
        else:
            # Tiny mossy crest & woodland mushrooms sprouting naturally at the mossy gate bases!
            for mx_m in (mx - 8, mx, mx + 8):
                sd.ellipse([mx_m - 4, ridge_y - 3, mx_m + 4, ridge_y + 1], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
                sd.point((mx_m - 1, ridge_y - 2), fill=rgba(IVY['hl']))
            for msx, mcol in ((pl - 10, (196, 54, 46)), (pr + 10, (72, 178, 180))):
                sd.rectangle([msx - 1, base_y - 3, msx + 1, base_y + 2], fill=rgba((232, 222, 196)), outline=rgba(OUTL))
                sd.ellipse([msx - 4, base_y - 7, msx + 4, base_y - 2], fill=rgba(mcol), outline=rgba(OUTL))
                sd.point((msx - 1, base_y - 6), fill=rgba((252, 250, 238)))

        # 4. Lush Climbing Emerald Ivy hugging pillar bases & eaves
        for ivx, ivy in ((pl - 6, base_y - 2), (pr + 6, base_y - 2), (pl - 5, beam_y + 6), (pr + 5, beam_y + 6)):
            sd.ellipse([ivx - 4, ivy - 2, ivx + 4, ivy + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
            sd.point((ivx - 1, ivy - 1), fill=rgba(IVY['hl']))

        # Put waygate shadow on ground (z: 0) and waygate structure on depth so travelers walk UNDER the arch!
        sh_im = Image.new('RGBA', base_im.size, (0, 0, 0, 0))
        a_ch = spr.split()[3]
        sh_sil = Image.new('RGBA', spr.size, (14, 28, 22, 88))
        sh_sil.putalpha(a_ch.point(lambda v: int(v * 0.36)))
        sh_im.alpha_composite(sh_sil, (max(0, cx - sw // 2 + 3), max(0, cy - sh // 2 + 4)))
        base_im = Image.alpha_composite(base_im, sh_im)
        depth.add_sprite(spr, cx - sw // 2, cy - sh // 2, base_y=cy - sh // 2 + base_y, channel='world', snow=False)
        return base_im

    # Northern Rivendell Stone-and-Verdigris Waygate (Arrival Trail from Widgetwick)
    ground = draw_elven_waygate(ground, 626, 62, style='rivendell', seed=71)
    d = ImageDraw.Draw(ground, 'RGBA')

    # Forest Floor Details: Ferns, Mossy Boulders, Wildflowers & Lanterns
    for _ in range(110):
        fx, fy = int(rng.integers(75, W - 75)), int(rng.integers(95, H - 70))
        if not wm[fy, fx] and not path_mask[fy, fx] and not bld_excl[fy, fx]:
            draw_fern(d, fx, fy)
    for _ in range(38):
        bx, by = int(rng.integers(75, W - 75)), int(rng.integers(95, H - 70))
        if not wm[by, bx] and not path_mask[by, bx] and not bld_excl[by, bx]:
            draw_mossy_boulder(d, bx, by, int(rng.integers(3, 6)))
    for _ in range(340):
        fx, fy = int(rng.integers(60, W - 60)), int(rng.integers(90, H - 60))
        if not wm[fy, fx] and not path_mask[fy, fx] and not bld_excl[fy, fx]:
            fc = (252, 250, 242) if rng.random() < 0.55 else ((250, 218, 94) if rng.random() < 0.7 else (154, 198, 248))
            d.point((fx, fy), fill=rgba(fc))

    elven_lamps = [
        (608, 134), (534, 212), (610, 212), (376, 266), (226, 336),
        (348, 434), (614, 404), (692, 404), (558, 466), (586, 568),
        (662, 568), (344, 622), (496, 744), (748, 254), (968, 256),
        (1154, 268), (1052, 210), (794, 496), (896, 496), (1036, 446),
        (1258, 436), (1120, 584), (1250, 616), (886, 706), (1142, 770),
    ]
    for lx, ly in elven_lamps:
        d.ellipse([lx - 3, ly + 1, lx + 4, ly + 4], fill=rgba(GRASS['dd']))
        with depth.capture_region(lx - 6, ly - 20, lx + 6, ly + 5, base_y=ly + 2, snow=False) as (_im, od):
            od.rectangle([lx - 1, ly - 13, lx + 1, ly + 2], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
            od.line([(lx, ly - 12), (lx, ly + 1)], fill=rgba(TIMBER['hl']))
            od.arc([lx - 4, ly - 18, lx + 4, ly - 10], 180, 360, fill=rgba(GOLD['l']))
            od.ellipse([lx - 2, ly - 17, lx + 2, ly - 12], fill=rgba((254, 240, 174)), outline=rgba(GOLD['d']))
            od.point((lx, ly - 15), fill=rgba((255, 254, 242)))

    # Southern Mossy Cedar & Stone Trail Gatehouse marking the road to The Under-Canopy!
    ground = draw_elven_waygate(ground, 1142, 804, style='canopy', seed=72)

    # 6. Composite all 15 Richly Textured Elven Pavilions (with frayed woodland dirt apron, crisp shadow & corner foliage!)
    elven_dirt = {'b': T_TR['dirt_b'], 'l': T_TR['dirt_l'], 'd': T_TR['dirt_d'], 'edge': T_TR['edge']}
    elven_rocks = (ROCK['d'], ROCK['b'], ROCK['l'])
    elven_flowers = [(252, 250, 242), (250, 218, 94), (154, 198, 248)]
    sprites = build_elven_buildings()
    for idx_e, key in enumerate(ELVEN_BUILDINGS):
        (cx, cy), (bw, bh), _, _, _, _, _ = ELVEN_BUILDINGS[key]
        x0 = int(round(cx - bw / 2.0))
        y0 = int(round(cy - bh / 2.0))
        ps.paint_building_dirt_apron(
            ground, x0, y0, bw, bh,
            dirt_tones=elven_dirt, blade_cols=blade_cols,
            seed=x0 * 13 + y0 * 7 + idx_e, water_mask=wm,
            pad_x=6, pad_top=3, pad_bot=7,
        )
        ps.stamp_hard_pixel_shadow(ground, sprites[key], x0, y0, off=(4, 5), shadow_col=(12, 26, 22, 118))
        ground.alpha_composite(sprites[key], (x0, y0))
        depth.add_building_walls(
            sprites[key], x0, y0,
            door_ranges=[(bw // 2 - 18, bw // 2 + 18)],
            back_h=13, front_h=8,
        )
        ps.draw_building_grounding_clumps(
            ground, x0, y0, bw, bh,
            blade_cols=blade_cols, moss_cols=th['moss'],
            rock_cols=elven_rocks, flower_cols=elven_flowers,
            seed=x0 * 17 + y0 * 11 + idx_e, door_half=18, depth=depth,
        )

    # 6b. Three High-Craft Mycelin Mossy-Hollow Cottages (matching Imladris Pavilion pixel-art fidelity!)
    def mycelin_hollow_cottage(kind, quilt_col, win_col, rug_col, seed):
        w, h = 62, 58
        cut = 9
        BACK, FRONT, SIDE = 16, 8, 7
        rnd = random.Random(seed)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)

        outer_poly = [
            (cut, 0), (w - 1 - cut, 0),
            (w - 1, cut), (w - 1, h - 1 - cut),
            (w - 1 - cut, h - 1), (cut, h - 1),
            (0, h - 1 - cut), (0, cut),
        ]
        inner_poly = [
            (SIDE + 4, BACK), (w - 1 - SIDE - 4, BACK),
            (w - 1 - SIDE, BACK + 4), (w - 1 - SIDE, h - 1 - FRONT - 3),
            (w - 1 - SIDE - 4, h - 1 - FRONT), (SIDE + 4, h - 1 - FRONT),
            (SIDE, h - 1 - FRONT - 3), (SIDE, BACK + 4),
        ]
        mask = Image.new('L', (w, h), 0)
        ImageDraw.Draw(mask).polygon(outer_poly, fill=255)

        # 1. Weathered gnarled-timber & mossy river-stone exterior walls
        d.rectangle([0, 0, w - 1, h - 1], fill=rgba(TIMBER['d']))
        for y_b in range(0, h, 3):
            b_tone = TIMBER['b'] if (y_b // 3) % 2 == 0 else TIMBER['d']
            d.line([(0, y_b), (w - 1, y_b)], fill=rgba(b_tone))
            d.line([(0, y_b + 1), (w - 1, y_b + 1)], fill=rgba(shade(b_tone, 0.88)))
            for bx in range(rnd.randint(4, 11), w - 3, rnd.randint(9, 14)):
                d.point((bx, y_b), fill=rgba(TIMBER['dd']))
        # Warm sunlit top-left timber crown & shaded south-east base
        d.line([(cut, 1), (w - 1 - cut, 1)], fill=rgba(TIMBER['hl']))
        d.line([(cut, 2), (w - 1 - cut, 2)], fill=rgba(TIMBER['l']))
        d.rectangle([0, h - FRONT, w - 1, h - 1], fill=rgba(TIMBER['dd']))
        # Mossy stone corner buttress footings (blending with Elven sandstone!)
        for sx_c, sy_c in ((4, h - 10), (w - 11, h - 10), (5, 3), (w - 11, 3)):
            d.rounded_rectangle([sx_c, sy_c, sx_c + 6, sy_c + 5], radius=2, fill=rgba(SANDSTONE['b']), outline=rgba(OUTL))
            d.line([(sx_c + 1, sy_c + 1), (sx_c + 5, sy_c + 1)], fill=rgba(SANDSTONE['hl']))

        # 2. Arched leaded mullioned windows with leafy flower-boxes (matching Elven pavilions!)
        for wx in (13, w - 24):
            d.rounded_rectangle([wx - 1, 4, wx + 10, 15], radius=4, fill=rgba(TIMBER['dd']), outline=rgba(OUTL))
            d.rounded_rectangle([wx, 5, wx + 9, 14], radius=3, fill=rgba(win_col), outline=rgba(TIMBER['b']))
            d.line([(wx + 4, 6), (wx + 4, 13)], fill=rgba(TIMBER['d']))
            d.line([(wx + 1, 9), (wx + 8, 9)], fill=rgba(TIMBER['d']))
            d.point((wx + 2, 7), fill=rgba((255, 252, 232)))
            # Leafy window flower-box
            d.rectangle([wx - 1, 14, wx + 10, 17], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
            d.line([(wx, 14), (wx + 9, 14)], fill=rgba(IVY['l']))
            d.point((wx + 2, 14), fill=rgba((252, 246, 224)))
            d.point((wx + 7, 14), fill=rgba(quilt_col))

        # 3. Cozy planked cedar interior floor (exact same grain & shadows as Elven halls!)
        fl = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fl)
        for i, py in enumerate(range(BACK, h - FRONT, 4)):
            c = FLOOR_WOOD[i % len(FLOOR_WOOD)]
            py2 = min(h - FRONT, py + 3)
            fd.rectangle([SIDE, py, w - SIDE, py2], fill=rgba(c))
            fd.line([(SIDE, py), (w - SIDE, py)], fill=rgba(FLOOR_WOOD_HL))
            fd.line([(SIDE, py2), (w - SIDE, py2)], fill=rgba(FLOOR_SEAM))
            off = (i * 9) % 15
            for px in range(SIDE + off, w - SIDE, 15):
                fd.line([(px, py), (px, py2)], fill=rgba(FLOOR_SEAM))
        in_mask = Image.new('L', (w, h), 0)
        ImageDraw.Draw(in_mask).polygon(inner_poly, fill=255)
        im.paste(fl, (0, 0), in_mask)
        # Interior depth shadows under back & left walls
        d.rectangle([SIDE + 3, BACK, w - SIDE - 4, BACK + 3], fill=(28, 18, 16, 84))
        d.rectangle([SIDE, BACK + 3, SIDE + 3, h - FRONT - 3], fill=(28, 18, 16, 54))

        # 4. Richly detailed interior furnishings matching Elven furniture craftsmanship!
        im = place(im, elven_rug(28, 18, rug_col, GOLD['b'], oval=True), w // 2 - 14, 28, shadow=False)
        d = ImageDraw.Draw(im)
        # Sculpted braided-root & fern moss-nest bed on left
        bx, by = 10, 20
        d.ellipse([bx, by, bx + 17, by + 16], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        d.arc([bx + 1, by + 1, bx + 16, by + 15], 190, 340, fill=rgba(TIMBER['hl']))
        d.ellipse([bx + 2, by + 2, bx + 15, by + 14], fill=rgba(IVY['d']), outline=rgba(OUTL))
        d.ellipse([bx + 3, by + 3, bx + 14, by + 13], fill=rgba(IVY['l']))
        # Draped patterned quilt + stitched pillow
        d.chord([bx + 3, by + 4, bx + 14, by + 14], 0, 180, fill=rgba(quilt_col), outline=rgba(OUTL))
        d.line([(bx + 4, by + 9), (bx + 13, by + 9)], fill=rgba(shade(quilt_col, 1.24)))
        d.line([(bx + 5, by + 11), (bx + 12, by + 11)], fill=rgba(shade(quilt_col, 0.78)))
        d.rounded_rectangle([bx + 5, by + 3, bx + 12, by + 7], radius=2, fill=rgba((248, 242, 224)), outline=rgba(TIMBER['d']))
        d.line([(bx + 6, by + 4), (bx + 11, by + 4)], fill=rgba((255, 255, 246)))
        # Job-specific crafted worktable on right + glowing plant/accent
        if kind == 'dewdrop':
            tbl_items = [('vial', 3, 2), ('vial', 9, 3), ('flower', 14, 2)]
        elif kind == 'biscuit':
            tbl_items = [('lembas', 3, 2), ('candle', 10, 2), ('lembas', 13, 2)]
        else:
            tbl_items = [('chalice', 3, 2), ('flower', 9, 2), ('vial', 14, 2)]
        im = place(im, elven_table(20, 11, tbl_items), w - 29, 21)
        im = place(im, elven_plant(glow=(kind == 'dewdrop')), w - 21, 35)
        d = ImageDraw.Draw(im)

        # 5. Weathered cobblestone doorway threshold + carved walnut & gold posts
        dl, dr = w // 2 - 8, w // 2 + 8
        d.rectangle([dl, h - FRONT - 1, dr, h - 1], fill=rgba(TRAIL['stone_b']))
        d.line([(dl, h - FRONT), (dr, h - FRONT)], fill=rgba(TIMBER['d']))
        d.line([(dl, h - FRONT + 3), (dr, h - FRONT + 3)], fill=rgba(SANDSTONE['mortar']))
        for cx_p in (dl - 3, dr + 1):
            d.rectangle([cx_p, h - FRONT - 3, cx_p + 2, h - 1], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
            d.point((cx_p + 1, h - FRONT - 2), fill=rgba(GOLD['hl']))

        # 6. Clip cleanly to chamfered silhouette & add dark pixel-art outline
        clipped = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        clipped.paste(im, (0, 0), mask)
        cd = ImageDraw.Draw(clipped)
        cd.polygon(outer_poly, outline=rgba(OUTL))
        cd.line([(dl + 1, h - 1), (dr - 1, h - 1)], fill=rgba(TRAIL['stone_b']))

        # 7. Lush climbing emerald ivy, moss clusters & tiny companion shelf-shrooms on corners!
        vine_anchors = [
            (cut + 1, 2), (w - cut - 4, 2),
            (3, cut + 6), (w - 5, cut + 7),
            (3, h - cut - 7), (w - 5, h - cut - 7),
            (dl - 5, h - 5), (dr + 4, h - 5),
        ]
        for vi, (vx, vy) in enumerate(vine_anchors):
            for k in range(5):
                dx = rnd.randint(-3, 3)
                dy = rnd.randint(-2, 3)
                col = IVY['l'] if k % 2 == 0 else IVY['b']
                cd.ellipse([vx + dx - 2, vy + dy - 1, vx + dx + 2, vy + dy + 2], fill=rgba(col), outline=rgba(IVY['d']))
            if vi % 3 == 0:
                cd.point((vx, vy), fill=rgba((244, 198, 72)))
            elif vi % 2 == 0:
                cd.point((vx, vy), fill=rgba((250, 244, 224)))
        # Two tiny decorative companion mushrooms sprouting by the mossy doorway corners
        for mx_s, my_s in ((dl - 7, h - 4), (dr + 5, h - 4)):
            cd.rectangle([mx_s, my_s, mx_s + 2, my_s + 2], fill=rgba((232, 222, 198)))
            cd.ellipse([mx_s - 2, my_s - 3, mx_s + 4, my_s + 1], fill=rgba(quilt_col), outline=rgba(OUTL))
            cd.point((mx_s, my_s - 2), fill=rgba((252, 250, 240)))
        return clipped

    elven_mycelin_homes = [
        ('dewdrop', 976, 208, (64, 178, 182), (144, 232, 234), (48, 114, 110), 401),   # NE between NE Villa & Mirror Pool
        ('biscuit', 320, 720, (214, 152, 46), (248, 214, 128), (138, 88, 42), 402),    # SW between Fern Cottage & Lembas Bakery
        ('clover',  1272, 392, (186, 152, 198), (242, 220, 148), (108, 82, 124), 403), # East between Weaver's Atelier & Observatory
    ]
    for _mkey, mcx, mcy, mq_col, mw_col, mrug_col, mseed in elven_mycelin_homes:
        m_spr = mycelin_hollow_cottage(_mkey, mq_col, mw_col, mrug_col, mseed)
        mx0, my0 = mcx - m_spr.width // 2, mcy - m_spr.height // 2
        ps.paint_building_dirt_apron(
            ground, mx0, my0, m_spr.width, m_spr.height,
            dirt_tones=elven_dirt, blade_cols=blade_cols,
            seed=mseed * 13 + mcx, water_mask=wm,
            pad_x=5, pad_top=3, pad_bot=6,
        )
        ps.stamp_hard_pixel_shadow(ground, m_spr, mx0, my0, off=(4, 5), shadow_col=(12, 26, 22, 118))
        ground.alpha_composite(m_spr, (mx0, my0))
        depth.add_building_walls(
            m_spr, mx0, my0,
            door_ranges=[(m_spr.width // 2 - 12, m_spr.width // 2 + 12)],
            back_h=12, front_h=7,
        )
        ps.draw_building_grounding_clumps(
            ground, mx0, my0, m_spr.width, m_spr.height,
            blade_cols=blade_cols, moss_cols=th['moss'],
            rock_cols=elven_rocks, flower_cols=elven_flowers,
            seed=mseed * 29 + mcy, door_half=12, depth=depth,
        )

    # 7. Dense Organic Ancient Forest Canopy (trees grow cleanly on forest ground — NEVER on a rock wall!)
    canopy = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    trees = []
    trnd = random.Random(212)

    def pick_kind():
        r = trnd.random()
        if r < 0.28: return 'cedar'
        if r < 0.54: return 'gold'
        if r < 0.70: return 'copper'
        if r < 0.86: return 'mallorn'
        return 'emerald'

    for y in range(-8, H + 18, 17):
        for x in range(-10, W + 16, 20):
            tx = x + trnd.randint(-7, 7)
            ty = y + trnd.randint(-6, 6)
            wave_l = 98 + int(32 * math.sin(ty * 0.014) + 18 * math.cos(ty * 0.031))
            wave_r = W - (98 + int(32 * math.cos(ty * 0.013) + 18 * math.sin(ty * 0.029)))
            wave_t = 114 + int(28 * math.sin(tx * 0.011) + 14 * math.cos(tx * 0.025))
            wave_b = H - (72 + int(24 * math.sin(tx * 0.015) + 14 * math.cos(tx * 0.028)))
            in_rim = (tx < wave_l) or (tx > wave_r) or (ty < wave_t) or (ty > wave_b)
            in_grove = (not in_rim) and (gn[max(0, min(H - 1, ty)), max(0, min(W - 1, tx))] < 0.45) and (trnd.random() < 0.44)
            if in_rim or in_grove:
                trees.append((tx, ty, trnd.randint(12, 17), pick_kind()))

    willows = [
        (520, 166, 15, 'willow'), (606, 180, 14, 'willow'),
        (612, 294, 14, 'willow'), (688, 356, 14, 'willow'),
        (610, 490, 14, 'willow'), (584, 658, 15, 'willow'),
        (808, 672, 15, 'willow'), (602, 754, 14, 'willow'),
        (798, 756, 14, 'willow'), (1048, 182, 14, 'willow'),
        (1138, 184, 14, 'willow'),
    ]
    trees.extend(willows)

    blocked = [
        (526, -10, 672, 244),    # North Waterfall Grotto + Plunge Pool + Arrival Gate & Trail + Bridge 1
        (1044, -10, 1146, 224),  # East Waterfall Grotto + Mirror Pool
        (676, 754, 744, 880),    # South River Outflow
        (146, 190, 226, 260),
        (250, 338, 418, 422),
        (370, 422, 434, 466),
        (312, 542, 432, 608),
        (1028, 368, 1106, 424),
        (1020, 466, 1114, 562),
        (802, 466, 888, 546),
        (736, 472, 774, 506),
        (1058, 658, 1238, 754),
        (536, 206, 608, 244),
        (618, 400, 690, 438),
        (588, 564, 662, 602),
        (1092, 760, 1192, 876),  # South Forest Road & Waygate to The Under-Canopy
        (936, 170, 1016, 256),   # Resident Mycelin Cottage: Dewdrop
        (280, 682, 360, 768),    # Resident Mycelin Cottage: Biscuit
        (1232, 354, 1312, 440),  # Resident Mycelin Cottage: Clover
        (276, 462, 322, 510),    # West Terraces Stone Well
        (744, 694, 814, 744),    # Swan Lagoon Jetty & Swan-Skiff
        (700, 408, 732, 444),    # Central Crossroads Signpost
    ]
    for (bcx, bcy), (bw, bh), _, _, _, _, _ in ELVEN_BUILDINGS.values():
        blocked.append((bcx - bw / 2 - 11, bcy - bh / 2 - 10, bcx + bw / 2 + 11, bcy + bh / 2 + 16))

    def tree_clear(tx, ty, kind):
        if kind == 'willow':
            return True
        for x0, y0, x1, y1 in blocked:
            if x0 <= tx <= x1 and y0 <= ty <= y1:
                return False
        if 0 <= tx < W and 0 <= ty < H:
            if wm[ty, tx] or path_mask[ty, tx]:
                return False
            for dx, dy in ((-11, 0), (11, 0), (0, -11), (0, 11)):
                nx, ny = tx + dx, ty + dy
                if 0 <= nx < W and 0 <= ny < H and (wm[ny, nx] or path_mask[ny, nx]):
                    return False
        return True

    filtered = []
    for t in trees:
        if not tree_clear(t[0], t[1], t[3]):
            continue
        if t[3] != 'willow':
            too_close = False
            for o in filtered:
                if (o[0] - t[0]) ** 2 + (o[1] - t[1]) ** 2 < 17 * 17:
                    too_close = True
                    break
            if too_close:
                continue
        filtered.append(t)

    filtered.sort(key=lambda t: t[1])
    # First alpha-composite soft translucent forest tree shadows cleanly onto opaque ground
    tree_shadows = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd_t = ImageDraw.Draw(tree_shadows)
    for tx, ty, tr, tkind in filtered:
        sd_t.ellipse([tx - tr - 3, ty - 4, tx + tr + 3, ty + 5], fill=(10, 32, 22, 88))
    ground.alpha_composite(tree_shadows)
    # Then draw crisp gnarled tree trunks & clustered pixel crowns into Y-sorted depth layers
    for tx, ty, tr, tkind in filtered:
        draw_elven_tree(ground, canopy, tx, ty, tr, tkind, shadow_d=None, theme=th, depth=depth)

    ground.save(os.path.join(OUT, f'elven_composite_base{suffix}.png'))
    canopy.save(os.path.join(OUT, f'elven_canopy{suffix}.png'))
    print(f'Saved weathered forest Elven world [{theme_name}] ({len(filtered)} trees!)')

    if suffix == '':
        build_elven_roofs(depth=depth)
        depth.export('elven', OUT, QML_OUT, 'ElvenDepthData.js', variant='glade', emit_snow=True, snow_style='village')
        build_elven_snow_overlays()
        build_elven_swan_skiff_sheet()
    else:
        depth.export('elven', OUT, QML_OUT, 'ElvenDepthData.js', variant='sunlit', emit_snow=False)


def build_elven_swan_skiff_sheet():
    """Generate 96x96 (3x4 of 32x24) animated Ivory Swan-Skiff sprite sheet with real Calenon sprite seated inside!"""
    sheet = Image.new('RGBA', (96, 96), (0, 0, 0, 0))
    char_path = os.path.join(OUT, 'elven_calenon.png')
    char_sheet = Image.open(char_path).convert('RGBA') if os.path.exists(char_path) else None

    for row in range(4):
        for col in range(3):
            fr = Image.new('RGBA', (32, 24), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fr)
            bob = 1 if col == 1 else 0
            facing_left = (row == 1)
            # Soft turquoise water ripple ring beneath hull
            rip_dx = (col - 1)
            fd.arc([2 + rip_dx, 15 + bob, 29 + rip_dx, 22 + bob], 0, 180, fill=rgba((184, 242, 248), 210), width=1)
            # Back inner rim of the carved ivory swan-skiff
            fd.rectangle([6, 12 + bob, 25, 16 + bob], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
            fd.line([(7, 13 + bob), (24, 13 + bob)], fill=rgba(TIMBER['l']))

            # Composite real Elven character sprite (Calenon) seated cleanly inside the skiff!
            if row > 0 and char_sheet is not None:
                c_row = 1 if row == 1 else (2 if row == 2 else 0)
                bust = char_sheet.crop((16, c_row * 20, 32, c_row * 20 + 13))
                fr.alpha_composite(bust, (8, 1 + bob))
                fd = ImageDraw.Draw(fr)

            # Front 3/4 shaded Ivory & Gold Swan-Skiff Hull overlapping passenger's waist (exact prop_lake_skiff craft!)
            hull_poly = [(3, 13 + bob), (28, 13 + bob), (25, 19 + bob), (6, 19 + bob)]
            fd.polygon(hull_poly, fill=rgba((232, 228, 214)), outline=rgba(OUTL))
            # Sunlit upper strake, golden trim stripe & shaded lower keel
            fd.line([(5, 14 + bob), (26, 14 + bob)], fill=rgba((252, 250, 242)))
            fd.line([(5, 16 + bob), (26, 16 + bob)], fill=rgba(GOLD['b']))
            fd.line([(6, 18 + bob), (25, 18 + bob)], fill=rgba((166, 160, 144)))
            # Carved upturned golden-crowned swan-neck prow
            if facing_left or row == 0:
                fd.polygon([(1, 10 + bob), (4, 9 + bob), (5, 14 + bob), (3, 15 + bob)], fill=rgba((248, 246, 236)), outline=rgba(OUTL))
                fd.point((2, 10 + bob), fill=rgba(GOLD['hl']))
            else:
                fd.polygon([(30, 10 + bob), (27, 9 + bob), (26, 14 + bob), (28, 15 + bob)], fill=rgba((248, 246, 236)), outline=rgba(OUTL))
                fd.point((29, 10 + bob), fill=rgba(GOLD['hl']))

            # Crisp 3px outlined sweeping wooden oar (rows 1 & 2) or bamboo rod + bobber (row 3)
            if row in (1, 2):
                oar_dx = (col - 1) * 3 * (-1 if row == 1 else 1)
                ox0, oy0 = 16, 13 + bob
                ox1, oy1 = 16 + oar_dx, 21 + bob
                fd.line([(ox0, oy0), (ox1, oy1)], fill=rgba(OUTL), width=3)
                fd.line([(ox0, oy0), (ox1, oy1)], fill=rgba(TIMBER['hl']), width=1)
            elif row == 3:
                tip_y = 6 + (1 if col == 1 else (0 if col == 0 else -1))
                fd.line([(18, 12 + bob), (28, tip_y)], fill=rgba(OUTL), width=3)
                fd.line([(18, 12 + bob), (28, tip_y)], fill=rgba(GOLD['hl']), width=1)
                fd.line([(28, tip_y), (28, 19 + bob)], fill=rgba((224, 246, 255)), width=1)
                fd.rectangle([27, 19 + bob, 29, 21 + bob], fill=rgba((232, 62, 54)), outline=rgba(OUTL))

            sheet.paste(fr, (col * 32, row * 24))
    sheet.save(os.path.join(OUT, 'elven_swan_skiff.png'))
    print('Saved animated elven_swan_skiff.png (96x96) with Calenon!')


def build_elven_roofs(depth=None):
    """Hand-textured moss-dappled Rivendell woodland roofs + weathered sandstone Observatory spire."""
    roofs = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    rnd = random.Random(311)

    def _emit_roof(x0_r, y0_r, x1_r, y1_r, base_y, draw_fn):
        rx_a = max(0, int(x0_r))
        ry_a = max(0, int(y0_r))
        rx_b = min(W, int(x1_r))
        ry_b = min(H, int(y1_r))
        spr_r = Image.new('RGBA', (max(1, rx_b - rx_a), max(1, ry_b - ry_a)), (0, 0, 0, 0))
        od = OffsetDraw(spr_r, rx_a, ry_a)
        draw_fn(od)
        roofs.alpha_composite(spr_r, (rx_a, ry_a))
        if depth is not None:
            depth.add_sprite(spr_r, rx_a, ry_a, base_y=base_y, channel='roof', snow='roof')

    PALETTES = {
        'verdigris': dict(o=(18, 38, 38), d=(34, 78, 74), b=(52, 110, 100), l=(80, 144, 128), hl=(124, 184, 162)),
        'moss_teal': dict(o=(20, 40, 32), d=(40, 82, 60), b=(58, 112, 78), l=(86, 144, 102), hl=(128, 182, 130)),
        'autumn':    dict(o=(46, 26, 20), d=(106, 62, 34), b=(142, 88, 46), l=(180, 124, 64), hl=(218, 168, 96)),
        'twilight':  dict(o=(22, 24, 42), d=(42, 54, 88), b=(62, 78, 118), l=(88, 110, 156), hl=(130, 152, 194)),
    }

    for idx, (key, ((cx, cy), (bw, bh), style, shape, _, has_dormer, has_spire)) in enumerate(ELVEN_BUILDINGS.items()):
        x0 = int(round(cx - bw / 2.0))
        y0 = int(round(cy - bh / 2.0))
        b_south = y0 + bh - 1

        if style == 'glass':
            rx0, rx1 = x0 - 2, x0 + bw + 2
            ry0, ry1 = y0 - 8, y0 + bh - 10
            def _draw_glass(d):
                d.ellipse([rx0 + 2, ry1 - 4, rx1 - 2, ry1 + 4], fill=(18, 30, 28, 95))
                d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=20, fill=(116, 186, 178, 178), outline=rgba(TIMBER['d']))
                d.rounded_rectangle([rx0 + 4, ry0 + 4, rx1 - 4, ry1 - 4], radius=16, fill=(158, 214, 206, 128), outline=rgba(GOLD['b']))
                for gx in range(rx0 + 18, rx1 - 12, 16):
                    d.line([(gx, ry0 + 3), (gx, ry1 - 3)], fill=rgba(TIMBER['b']), width=2)
                for ix, iy in ((rx0 + 6, ry1 - 6), (rx1 - 8, ry1 - 8), (rx0 + 18, ry0 + 6)):
                    d.ellipse([ix - 4, iy - 3, ix + 4, iy + 3], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
                d.ellipse([cx - 12, ry0 - 6, cx + 12, ry0 + 10], fill=(186, 232, 224, 195), outline=rgba(GOLD['b']))
                d.line([(cx, ry0 - 12), (cx, ry0 - 5)], fill=rgba(GOLD['hl']), width=2)
            _emit_roof(rx0 - 6, ry0 - 16, rx1 + 6, ry1 + 8, base_y=b_south, draw_fn=_draw_glass)
            continue

        if style == 'observatory':
            def _draw_obs(d):
                _draw_weathered_ashlar(d, x0 + 6, y0 + 36, x0 + bw - 6, y0 + bh - 1, SANDSTONE, rnd, row_h=5, block_w=10)
                d.rectangle([x0 + 6, y0 + 36, x0 + bw - 6, y0 + bh - 1], outline=rgba(OUTL))
                d.polygon([(x0 - 4, y0 + 42), (x0 + 10, y0 + 14), (x0 + bw - 10, y0 + 14), (x0 + bw + 4, y0 + 42)],
                          fill=rgba((44, 96, 90)), outline=rgba(OUTL))
                d.polygon([(x0 - 2, y0 + 41), (x0 + 12, y0 + 15), (cx, y0 + 15), (cx, y0 + 41)], fill=rgba((70, 134, 124)))
                d.line([(x0 - 2, y0 + 42), (x0 + bw + 2, y0 + 42)], fill=rgba(GOLD['b']))
                d.rounded_rectangle([cx - 9, y0 + bh - 22, cx + 9, y0 + bh], radius=6, fill=rgba(TIMBER['d']), outline=rgba(OUTL))
                for lw_x in (x0 + 12, x0 + bw - 18):
                    d.rounded_rectangle([lw_x, y0 + 52, lw_x + 6, y0 + 64], radius=3, fill=rgba((246, 212, 126)), outline=rgba(TIMBER['o']))
                for iv_x, iv_y in ((x0 + 10, y0 + 45), (x0 + bw - 12, y0 + 48), (x0 + 12, y0 + 72), (x0 + bw - 14, y0 + 74)):
                    d.ellipse([iv_x - 4, iv_y - 3, iv_x + 4, iv_y + 3], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
                _draw_weathered_ashlar(d, cx - 22, y0 - 6, cx + 22, y0 + 26, SANDSTONE, rnd, row_h=5, block_w=9)
                d.rectangle([cx - 22, y0 - 6, cx + 22, y0 + 26], outline=rgba(OUTL))
                d.rectangle([cx - 26, y0 - 9, cx + 26, y0 - 5], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                for wx_o in (cx - 14, cx - 3, cx + 8):
                    d.rounded_rectangle([wx_o, y0 + 4, wx_o + 6, y0 + 18], radius=3, fill=rgba((158, 224, 248)), outline=rgba(TIMBER['o']))
                d.chord([cx - 26, y0 - 38, cx + 26, y0 + 10], 180, 360, fill=rgba((48, 110, 104)), outline=rgba(OUTL))
                d.chord([cx - 24, y0 - 36, cx + 8, y0 + 8], 180, 290, fill=rgba((86, 160, 150)))
                d.arc([cx - 15, y0 - 36, cx + 15, y0 + 6], 180, 360, fill=rgba(GOLD['l']))
                d.line([(cx, y0 - 50), (cx, y0 - 37)], fill=rgba(GOLD['hl']), width=2)
                d.ellipse([cx - 5, y0 - 51, cx + 5, y0 - 41], outline=rgba(GOLD['hl']))
            _emit_roof(x0 - 8, y0 - 56, x0 + bw + 8, y0 + bh + 4, base_y=b_south, draw_fn=_draw_obs)
            continue

        pal = PALETTES.get(style, PALETTES['verdigris'])
        rx0, rx1 = max(0, x0 - 6), min(W - 1, x0 + bw + 6)
        ry0, ry1 = max(0, y0 - 6), min(H - 1, y0 + bh - 11)
        rh = ry1 - ry0 + 1
        ridge_y = ry0 + max(10, int(rh * 0.38))

        if shape == 'octagon':
            def _draw_oct(d):
                d.ellipse([rx0 + 2, ry1 - 3, rx1 - 2, ry1 + 5], fill=(18, 22, 26, 105))
                d.polygon([(rx0 + 10, ry0 + 12), (cx, ry0 - 6), (rx1 - 10, ry0 + 12), (rx1, ry1), (rx0, ry1)],
                          fill=rgba(pal['b']), outline=rgba(pal['o']))
                d.chord([rx0, ry0 - 8, rx1, ry1 + (ry1 - ry0)], 180, 360, fill=rgba(pal['b']), outline=rgba(pal['o']))
                d.chord([rx0 + 3, ry0 - 6, cx + 14, ry1 + (ry1 - ry0) - 4], 180, 305, fill=rgba(pal['l']))
                for sy_c in range(ry0 + 16, ry1 - 3, 6):
                    d.line([(rx0 + 5, sy_c), (rx1 - 5, sy_c)], fill=rgba(pal['d']))
                    for sx_c in range(rx0 + 10 + (sy_c % 5), rx1 - 8, 8):
                        if rnd.random() < 0.25:
                            d.rectangle([sx_c, sy_c - 4, sx_c + 4, sy_c - 1], fill=rgba(pal['hl']))
                        elif rnd.random() < 0.14:
                            d.point((sx_c + 1, sy_c - 2), fill=rgba(IVY['l']))
                for gx in range(rx0 + 14, rx1 - 10, 14):
                    d.line([(cx, ry0 - 6), (gx, ry1 - 2)], fill=rgba(pal['d']))
                d.rectangle([rx0, ry1 - 3, rx1, ry1], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                d.line([(rx0 + 2, ry1 - 2), (rx1 - 2, ry1 - 2)], fill=rgba(GOLD['b']))
                d.line([(cx, ry0 - 16), (cx, ry0 - 6)], fill=rgba(GOLD['hl']), width=2)
                d.point((cx, ry0 - 17), fill=rgba((255, 250, 210)))
            _emit_roof(rx0 - 4, ry0 - 22, rx1 + 4, ry1 + 8, base_y=b_south, draw_fn=_draw_oct)
            continue

        def _draw_gable(d):
            # 1. Visible 3/4-View Carved White-Sandstone & Silver-Timber Elven Front Facade!
            facade_h = 22 if bw >= 160 else 18
            eave_y = b_south - facade_h
            bx0, bx1 = x0, x0 + bw - 1
            _draw_weathered_ashlar(d, bx0, eave_y, bx1, b_south, SANDSTONE, rnd, row_h=5, block_w=11)
            d.rectangle([bx0, eave_y, bx1, b_south], outline=rgba(OUTL))
            # Carved marble plinth & slender timber-and-gold pilasters
            d.rectangle([bx0, b_south - 3, bx1, b_south], fill=rgba(SANDSTONE['d']), outline=rgba(OUTL))
            for px_e in (bx0, bx1 - 3):
                d.rectangle([px_e, eave_y, px_e + 3, b_south], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                d.line([(px_e + 1, eave_y + 1), (px_e + 1, b_south - 1)], fill=rgba(GOLD['l']))
            # Soft eave overhang shadow onto white sandstone facade
            d.rectangle([bx0 + 1, eave_y, bx1 - 1, eave_y + 4], fill=(18, 26, 28, 130))
            # Tall Pointed-Arch Elven Ivory & Gold Doorway!
            dcx = int(cx)
            dw_h = 10 if bw >= 160 else 7
            dh_v = min(facade_h - 3, 17 if bw >= 160 else 14)
            d.rounded_rectangle([dcx - dw_h - 2, b_south - dh_v - 2, dcx + dw_h + 2, b_south], radius=dw_h, fill=rgba(GOLD['b']), outline=rgba(OUTL))
            d.rounded_rectangle([dcx - dw_h, b_south - dh_v, dcx + dw_h, b_south], radius=dw_h - 1, fill=rgba(TIMBER['b']), outline=rgba(OUTL))
            d.line([(dcx, b_south - dh_v + 1), (dcx, b_south - 1)], fill=rgba(GOLD['hl']))
            # Flanking Graceful Arched Glowing Elven Windows!
            def draw_ewin(wx_c, wy_c, ww=8, wh=10):
                wx0, wy0 = wx_c - ww // 2, wy_c - wh // 2
                d.rounded_rectangle([wx0 - 1, wy0 - 1, wx0 + ww + 1, wy0 + wh + 1], radius=4, fill=rgba(GOLD['d']), outline=rgba(OUTL))
                d.rounded_rectangle([wx0, wy0, wx0 + ww, wy0 + wh], radius=3, fill=rgba((252, 224, 128)))
                d.line([(wx_c, wy0 + 1), (wx_c, wy0 + wh - 1)], fill=rgba(TIMBER['d']))
                d.point((wx0 + 2, wy0 + 2), fill=rgba((255, 252, 232)))
            wy_e = eave_y + facade_h // 2 + 1
            if bw >= 160:
                for wx_m in (bx0 + 28, bx0 + 58, bx0 + 88, bx1 - 88, bx1 - 58, bx1 - 28):
                    draw_ewin(wx_m, wy_e, ww=9, wh=11)
            elif bw >= 76:
                lw = dcx - dw_h - 5 - (bx0 + 5)
                if lw >= 12:
                    draw_ewin(bx0 + 5 + lw // 2, wy_e, ww=8, wh=9)
                    draw_ewin(bx1 - 5 - lw // 2, wy_e, ww=8, wh=9)
            # Climbing ivy tendrils hugging the stone plinth
            for ix_e in (bx0 + 10, bx1 - 12):
                d.ellipse([ix_e - 4, b_south - 4, ix_e + 4, b_south + 1], fill=rgba(IVY['b']), outline=rgba(IVY['d']))

            # 2. Properly Angled 3/4-View Swept-Eave Elven Hip Roof (shaded North slope, bright leaf-shingle South slope!)
            e_top = y0 - 8
            e_bot = eave_y + 2
            e_ridge = e_top + max(10, int((e_bot - e_top) * 0.34))
            hip_in = min(15, max(8, bw // 9))
            ex0, ex1 = bx0 - 6, bx1 + 6
            hx0, hx1 = ex0 + hip_in, ex1 - hip_in

            d.polygon([(ex0 + 2, e_top + 4), (hx0, e_top), (hx1, e_top), (ex1 - 2, e_top + 4), (ex1, e_ridge), (ex0, e_ridge)],
                      fill=rgba(pal['d']), outline=rgba(pal['o']))
            d.polygon([(ex0, e_bot), (hx0, e_ridge), (hx0, e_top), (ex0 + 2, e_top + 4)], fill=rgba(pal['l']), outline=rgba(pal['o']))
            d.polygon([(ex1, e_bot), (hx1, e_ridge), (hx1, e_top), (ex1 - 2, e_top + 4)], fill=rgba(pal['d']), outline=rgba(pal['o']))
            d.polygon([(hx0, e_ridge), (hx1, e_ridge), (ex1, e_bot), (ex0, e_bot)], fill=rgba(pal['b']), outline=rgba(pal['o']))

            for row_i, ny_s in enumerate(range(e_top + 2, e_ridge - 1, 5)):
                t_n = (ny_s - e_top) / max(1.0, float(e_ridge - e_top))
                lx0 = int(hx0 - t_n * hip_in + 2)
                lx1 = int(hx1 + t_n * hip_in - 2)
                if lx1 > lx0:
                    d.line([(lx0, ny_s), (lx1, ny_s)], fill=rgba(pal['o']))
                    for nx_s in range(lx0 + (row_i % 2) * 4, lx1 - 2, 8):
                        d.line([(nx_s, ny_s), (nx_s, min(e_ridge - 1, ny_s + 4))], fill=rgba(pal['b']))

            for row_i, sy in enumerate(range(e_ridge + 2, e_bot - 1, 5)):
                t_s = (sy - e_ridge) / max(1.0, float(e_bot - e_ridge))
                lx0 = int(hx0 - t_s * hip_in + 2)
                lx1 = int(hx1 + t_s * hip_in - 2)
                sh = min(5, e_bot - 1 - sy)
                if sh <= 0 or lx1 <= lx0:
                    continue
                for sx in range(lx0 + (row_i % 2) * 3, lx1 - 3, 7):
                    rv = rnd.random()
                    col = pal['hl'] if rv < 0.24 else (pal['l'] if rv < 0.74 else pal['b'])
                    d.rounded_rectangle([sx, sy, min(lx1, sx + 6), sy + sh], radius=2, fill=rgba(col), outline=rgba(pal['d']))
                    if rnd.random() < 0.09:
                        d.point((sx + 2, sy + 2), fill=rgba(IVY['l']))

            # Gold-trimmed angled hip ridges + upturned golden swan-wing crest + timber eave!
            d.line([(hx0, e_ridge), (ex0, e_bot)], fill=rgba(pal['o']), width=4)
            d.line([(hx0, e_ridge), (ex0, e_bot)], fill=rgba(GOLD['l']), width=2)
            d.line([(hx1, e_ridge), (ex1, e_bot)], fill=rgba(pal['o']), width=4)
            d.line([(hx1, e_ridge), (ex1, e_bot)], fill=rgba(GOLD['d']), width=2)
            d.rectangle([ex0, e_bot - 2, ex1, e_bot + 1], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
            d.line([(ex0 + 1, e_bot - 1), (ex1 - 1, e_bot - 1)], fill=rgba(GOLD['l']))
            d.rectangle([hx0, e_ridge - 2, hx1, e_ridge + 1], fill=rgba(GOLD['b']), outline=rgba(GOLD['o']))
            d.polygon([(hx0, e_ridge), (hx0 - 8, e_ridge - 6), (hx0 + 4, e_ridge - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))
            d.polygon([(hx1, e_ridge), (hx1 + 8, e_ridge - 6), (hx1 - 4, e_ridge - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))

            if has_dormer and (ex1 - ex0) >= 90:
                dm_xs = [cx - 36, cx + 36] if (ex1 - ex0) >= 148 else [cx]
                for dmx in dm_xs:
                    dmy = e_ridge + 4
                    d.rounded_rectangle([dmx - 6, dmy + 3, dmx + 6, dmy + 14], radius=5, fill=rgba(TIMBER['l']), outline=rgba(OUTL))
                    d.rounded_rectangle([dmx - 4, dmy + 5, dmx + 4, dmy + 12], radius=3, fill=rgba((254, 224, 134)), outline=rgba(TIMBER['d']))
                    d.polygon([(dmx - 8, dmy + 5), (dmx, dmy - 4), (dmx + 8, dmy + 5)], fill=rgba(pal['l']), outline=rgba(pal['o']))

            if has_spire:
                sp_y = e_ridge - 2
                d.polygon([(cx - 9, sp_y), (cx, sp_y - 20), (cx + 9, sp_y)], fill=rgba(pal['l']), outline=rgba(pal['o']))
                d.line([(cx, sp_y - 27), (cx, sp_y - 20)], fill=rgba(GOLD['hl']), width=2)
        _emit_roof(x0 - 14, y0 - 34, x0 + bw + 14, b_south + 4, base_y=b_south, draw_fn=_draw_gable)

    # Shingled Verdigris Pitched Roof over the Two-Stall Paddock Stable (x: 331..409, y: 341..386)
    def _draw_paddock_stable_roof(d):
        pal = PALETTES['verdigris']
        sx0, sy0, sx1, sy1 = 328, 333, 412, 381
        s_ridge = 348
        # Soft overhang shadow
        d.rectangle([sx0 + 3, sy1 - 2, sx1 - 3, sy1 + 3], fill=(18, 26, 28, 110))
        # Shaded north slope
        d.polygon([(sx0 + 4, s_ridge), (sx1 - 4, s_ridge), (sx1 - 1, sy0 + 2), (sx0 + 1, sy0 + 2)],
                  fill=rgba(pal['d']), outline=rgba(pal['o']))
        # Sunlit south shingled slope
        d.polygon([(sx0, sy1), (sx1, sy1), (sx1 - 4, s_ridge), (sx0 + 4, s_ridge)],
                  fill=rgba(pal['b']), outline=rgba(pal['o']))
        for r_i, sy_r in enumerate(range(s_ridge + 3, sy1 - 3, 5)):
            t_r = (sy_r - s_ridge) / max(1.0, float(sy1 - s_ridge))
            row_x0 = int(sx0 + 4 * (1.0 - t_r)) + 2
            row_x1 = int(sx1 - 4 * (1.0 - t_r)) - 2
            for sx_r in range(row_x0 + (r_i % 2) * 3, row_x1 - 4, 7):
                scol = pal['hl'] if rnd.random() < 0.22 else (pal['l'] if rnd.random() < 0.65 else pal['b'])
                d.rounded_rectangle([sx_r, sy_r, sx_r + 5, sy_r + 3], radius=1, fill=rgba(scol), outline=rgba(pal['o']))
        # Golden ridge beam & timber eave fascia
        d.rectangle([sx0 + 3, s_ridge - 2, sx1 - 3, s_ridge + 1], fill=rgba(GOLD['b']), outline=rgba(GOLD['o']))
        d.line([(sx0 + 4, s_ridge - 1), (sx1 - 4, s_ridge - 1)], fill=rgba(GOLD['hl']))
        d.rectangle([sx0, sy1 - 2, sx1, sy1 + 1], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        d.line([(sx0 + 1, sy1 - 1), (sx1 - 1, sy1 - 1)], fill=rgba(GOLD['l']))
    _emit_roof(324, 329, 416, 386, base_y=386, draw_fn=_draw_paddock_stable_roof)

    # High-Craft Pixel-Shaded Botanical Mushroom-Cap Roofs (3D Bayer-dithered lighting + fluted gills + front cottage facade!)
    BAYER4 = (
        (0, 8, 2, 10),
        (12, 4, 14, 6),
        (3, 11, 1, 9),
        (15, 7, 13, 5),
    )

    def draw_crafted_mushroom_roof(mcx, mcy, ramp, mkind, win_col, seed):
        sw, sh = 86, 78
        cx_s, cy_s = sw // 2, 34
        spr = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(spr)
        srnd = random.Random(seed)

        # 1. Lower 3/4-view mossy-bark cottage facade & round hobbit/mycelin timber doorway (visible below cap eaves!)
        fw0, fw1 = cx_s - 25, cx_s + 25
        fy0, fy1 = cy_s + 10, cy_s + 28
        sd.rounded_rectangle([fw0, fy0, fw1, fy1], radius=6, fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        for y_f in range(fy0 + 2, fy1 - 2, 3):
            sd.line([(fw0 + 2, y_f), (fw1 - 2, y_f)], fill=rgba(TIMBER['b']))
            sd.line([(fw0 + 2, y_f + 1), (fw1 - 2, y_f + 1)], fill=rgba(TIMBER['dd']))
        # Soft cast shadow from the overhanging mushroom cap onto the upper front wall
        sd.rectangle([fw0 + 2, fy0 + 1, fw1 - 2, fy0 + 6], fill=(18, 14, 16, 135))
        # Arched round wooden doorway with planks & warm brass handle
        sd.rounded_rectangle([cx_s - 7, fy1 - 14, cx_s + 7, fy1], radius=6, fill=rgba(TIMBER['l']), outline=rgba(OUTL))
        for dx_p in (-3, 0, 3):
            sd.line([(cx_s + dx_p, fy1 - 12), (cx_s + dx_p, fy1 - 1)], fill=rgba(TIMBER['d']))
        sd.point((cx_s + 4, fy1 - 6), fill=rgba(GOLD['hl']))
        # Flanking tiny warm glowing porthole windows on facade
        for px_w in (fw0 + 6, fw1 - 12):
            sd.ellipse([px_w, fy1 - 12, px_w + 6, fy1 - 6], fill=rgba(win_col), outline=rgba(OUTL))
            sd.point((px_w + 2, fy1 - 10), fill=rgba((255, 252, 236)))
        # Corner mossy stone footings + ivy clusters framing the front doorway
        for ivx, ivy in ((fw0 + 3, fy1 - 3), (fw1 - 4, fy1 - 3), (cx_s - 10, fy1 - 2), (cx_s + 10, fy1 - 2)):
            sd.ellipse([ivx - 4, ivy - 2, ivx + 4, ivy + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
            sd.point((ivx - 1, ivy - 1), fill=rgba(IVY['hl']))

        # 2. Fluted Radial Gill Underside (shaded cream-ochre ridges radiating from center stalk!)
        px = spr.load()
        gill_rx, gill_ry = 31.0, 9.5
        gill_cy = cy_s + 10.5
        for py_g in range(int(gill_cy - gill_ry - 1), int(gill_cy + gill_ry + 2)):
            for px_g in range(int(cx_s - gill_rx - 1), int(cx_s + gill_rx + 2)):
                dx = (px_g - cx_s) / gill_rx
                dy = (py_g - gill_cy) / gill_ry
                r2 = dx * dx + dy * dy
                if r2 <= 1.0 and dy >= -0.15:
                    ang = math.atan2(dy * 1.4 + 0.35, dx)
                    rib = math.sin(ang * 24.0)
                    # Deep ambient occlusion shadow near the inner stalk & upper overhang
                    ao = 0.72 + 0.28 * min(1.0, math.sqrt(r2))
                    if rib > 0.15:
                        gc = (int(228 * ao), int(208 * ao), int(168 * ao), 255)
                    elif rib > -0.35:
                        gc = (int(196 * ao), int(172 * ao), int(134 * ao), 255)
                    else:
                        gc = (int(138 * ao), int(112 * ao), int(84 * ao), 255)
                    px[px_g, py_g] = gc
                elif r2 <= 1.12 and dy >= 0.0:
                    px[px_g, py_g] = rgba(OUTL)

        # 3. 3D Sculpted Mushroom Cap Dome (pixel-by-pixel lighting + Bayer 4x4 dithering + organic undulating brim!)
        cap_rx = 36.5 if mkind != 'chanterelle' else 37.5
        cap_ry = 26.5 if mkind != 'chanterelle' else 25.0
        cap_cy = cy_s - 4.0
        cap_mask = np.zeros((sh, sw), dtype=bool)
        lx, ly, lz = -0.52, -0.58, 0.63

        # Pre-defined spots for Clover's woodland toadstool (each spot has 3D shade + shadow edge)
        spots = [
            (-14.0, -7.0, 4.4, 3.2),
            (4.0, -12.0, 4.8, 3.3),
            (17.5, -3.5, 4.2, 3.0),
            (-22.0, 2.0, 3.5, 2.6),
            (-3.0, 1.5, 4.0, 2.8),
            (11.0, 5.5, 3.4, 2.5),
        ]

        for y_c in range(2, sh - 2):
            for x_c in range(2, sw - 2):
                dx_raw = x_c - cx_s
                dy_raw = y_c - cap_cy
                ang = math.atan2(dy_raw, dx_raw)
                # Subtle organic botanical brim undulation (more sculpted ripples on chanterelle!)
                if mkind == 'chanterelle':
                    wave = 1.0 + 0.065 * math.sin(ang * 7.0 + 0.5) + 0.03 * math.cos(ang * 3.0)
                elif mkind == 'mycena':
                    wave = 1.0 + 0.03 * math.sin(ang * 10.0)
                else:
                    wave = 1.0 + 0.025 * math.sin(ang * 5.0 + 1.1)

                # Taper the crown gently into a bell/dome silhouette instead of a rigid oval
                top_pinch = 1.0 - 0.14 * max(0.0, -dy_raw / cap_ry) ** 2
                nx = dx_raw / (cap_rx * wave * top_pinch)
                ny = dy_raw / (cap_ry * (0.86 if dy_raw > 0 else 1.0) * wave)
                r2 = nx * nx + ny * ny
                if r2 > 1.0:
                    continue
                # Slight upward arch along the front lower brim so fluted gills peek gracefully underneath
                if dy_raw > 11.0 and abs(dx_raw) < 28 and (dy_raw > 14.0 - 2.6 * math.cos(dx_raw / 28.0 * math.pi * 0.5)):
                    continue

                cap_mask[y_c, x_c] = True
                nz = math.sqrt(max(0.02, 1.0 - r2))

                # Species surface normal perturbations (radial ribs on Mycena, undulating folds on Chanterelle)
                rib_mod = 0.0
                if mkind == 'mycena':
                    rib_mod = 0.11 * math.sin(ang * 18.0) * (0.35 + 0.65 * math.sqrt(r2))
                elif mkind == 'chanterelle':
                    # Gentle central dimple + ruffled golden folds toward the outer rim
                    fold = math.sin(ang * 7.0 + 0.5) * max(0.0, math.sqrt(r2) - 0.35)
                    rib_mod = 0.16 * fold - (0.14 if r2 < 0.16 else 0.0)

                ndotl = max(0.0, nx * lx + ny * ly + nz * lz) + rib_mod
                # Rim darkening along the lower edge for crisp volume
                rim_ao = 1.0 - 0.32 * max(0.0, ny) ** 1.5
                val = max(0.0, min(0.999, ndotl * rim_ao))

                # Quantize cleanly through 5-step pixel-art ramp with Bayer 4x4 ordered dithering!
                scaled = val * (len(ramp) - 1)
                idx_lo = int(scaled)
                frac = scaled - idx_lo
                bayer_t = (BAYER4[y_c & 3][x_c & 3] + 0.5) / 16.0
                idx = min(len(ramp) - 1, idx_lo + (1 if frac > bayer_t else 0))
                col = ramp[idx]

                # Raised cream velum spots on Clover's toadstool cap (with tiny shadow underneath!)
                if mkind == 'puffball':
                    for spx, spy, srx, sry in spots:
                        sdx = (dx_raw - spx) / srx
                        sdy = (dy_raw - spy) / sry
                        sr2 = sdx * sdx + sdy * sdy
                        if sr2 <= 1.0:
                            if sdx + sdy < -0.25:
                                col = (254, 250, 240)
                            elif sdy > 0.45:
                                col = (212, 200, 192)
                            else:
                                col = (242, 234, 220)
                            break
                        elif sr2 <= 1.45 and sdy > 0.3:
                            col = ramp[max(0, idx - 1)]

                px[x_c, y_c] = (col[0], col[1], col[2], 255)

        # 4. Crisp 1px dark outline around the organic cap silhouette
        for y_c in range(1, sh - 1):
            for x_c in range(1, sw - 1):
                if not cap_mask[y_c, x_c]:
                    if (cap_mask[y_c - 1, x_c] or cap_mask[y_c + 1, x_c] or
                            cap_mask[y_c, x_c - 1] or cap_mask[y_c, x_c + 1]):
                        px[x_c, y_c] = rgba(OUTL)

        # 5. Botanical crowning accents (blends with Elven roofs' mossy charm!)
        if mkind == 'mycena':
            # Moss tuft + tiny golden lantern-bud finial on crown + baby cyan sprout on right eave
            for mx_m, my_m in ((cx_s + 14, cy_s - 10), (cx_s + 18, cy_s - 7), (cx_s + 11, cy_s - 8)):
                sd.ellipse([mx_m - 3, my_m - 2, mx_m + 3, my_m + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
            sd.point((cx_s + 13, cy_s - 11), fill=rgba(IVY['hl']))
            sd.line([(cx_s, cy_s - 30), (cx_s, cy_s - 34)], fill=rgba(GOLD['hl']), width=1)
            sd.point((cx_s, cy_s - 35), fill=rgba((255, 252, 224)))
        elif mkind == 'chanterelle':
            # Tiny brass-collared cottage hearth chimney on the shaded right slope!
            sd.rectangle([cx_s + 15, cy_s - 26, cx_s + 21, cy_s - 15], fill=rgba(SANDSTONE['d']), outline=rgba(OUTL))
            sd.line([(cx_s + 16, cy_s - 25), (cx_s + 16, cy_s - 16)], fill=rgba(SANDSTONE['l']))
            sd.rectangle([cx_s + 14, cy_s - 28, cx_s + 22, cy_s - 25], fill=rgba(GOLD['b']), outline=rgba(OUTL))
            sd.line([(cx_s + 15, cy_s - 27), (cx_s + 21, cy_s - 27)], fill=rgba(GOLD['hl']))
        else:
            # Creeping emerald ivy & golden autumn leaves hugging the lower-right cap eave
            for ivx, ivy in ((cx_s + 18, cy_s - 4), (cx_s + 23, cy_s + 1), (cx_s + 14, cy_s - 1)):
                sd.ellipse([ivx - 3, ivy - 2, ivx + 3, ivy + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
                sd.point((ivx - 1, ivy - 1), fill=rgba(IVY['hl']))
            sd.point((cx_s + 21, cy_s - 2), fill=rgba((246, 202, 78)))

        roofs.alpha_composite(spr, (mcx - cx_s, mcy - cy_s - 1))
        if depth is not None:
            depth.add_sprite(spr, mcx - cx_s, mcy - cy_s - 1, base_y=mcy + 28, channel='roof', snow='roof')

    mycelin_roofs = [
        (976, 208, [(28, 76, 82), (46, 118, 122), (76, 162, 162), (126, 206, 202), (186, 238, 232)], 'mycena', (144, 232, 234), 501),
        (320, 720, [(92, 54, 20), (146, 88, 30), (196, 130, 44), (228, 172, 68), (248, 214, 124)], 'chanterelle', (248, 214, 128), 502),
        (1272, 392, [(74, 58, 82), (118, 96, 126), (162, 138, 168), (204, 186, 206), (238, 228, 236)], 'puffball', (242, 220, 148), 503),
    ]
    for mcx, mcy, ramp, mkind, wcol, rseed in mycelin_roofs:
        draw_crafted_mushroom_roof(mcx, mcy, ramp, mkind, wcol, rseed)

    roofs.save(os.path.join(OUT, 'elven_roofs.png'))
    print('Saved weathered elven_roofs.png')


def build_elven_snow_overlays():
    base = Image.open(os.path.join(OUT, 'elven_composite_base.png')).convert('RGBA')
    roofs = Image.open(os.path.join(OUT, 'elven_roofs.png')).convert('RGBA')
    canopy = Image.open(os.path.join(OUT, 'elven_canopy.png')).convert('RGBA')

    barr = np.asarray(base)
    r_ch, g_ch, b_ch = barr[:, :, 0].astype(np.int16), barr[:, :, 1].astype(np.int16), barr[:, :, 2].astype(np.int16)
    n_drift = 0.65 * value_noise(W, H, 54, 83) + 0.35 * value_noise(W, H, 18, 97)

    snow_g = np.zeros((H, W, 4), dtype=np.uint8)
    is_grass = (g_ch > r_ch + 8) & (g_ch > b_ch + 6) & (g_ch > 48)
    indoor_mask = np.zeros((H, W), dtype=bool)
    for (cx, cy), (bw, bh), _, _, _, _, _ in ELVEN_BUILDINGS.values():
        x0, y0 = max(0, int(cx - bw / 2)), max(0, int(cy - bh / 2))
        indoor_mask[y0:min(H, y0 + bh), x0:min(W, x0 + bw)] = True
    for mcx, mcy in ((976, 208), (320, 720), (1272, 392)):
        indoor_mask[max(0, mcy - 28):min(H, mcy + 28), max(0, mcx - 30):min(W, mcx + 30)] = True
    gs = is_grass & ~indoor_mask
    snow_g[gs] = (224, 238, 250, 205)
    snow_g[gs & (n_drift > 0.56)] = (244, 250, 255, 222)
    snow_g[gs & (n_drift < 0.36)] = (192, 214, 238, 195)
    snow_g_im = Image.fromarray(snow_g)
    snow_g_im.save(os.path.join(OUT, 'elven_snow_ground.png'))
    save_snow_trail_mask(snow_g_im, os.path.join(OUT, 'elven_snow_trail_mask.png'), thresh=160, exclude_rects=[
        (1058, 658, 1238, 754),
    ])

    rarr = np.asarray(roofs)
    roof_solid = rarr[:, :, 3] > 180
    top_d = np.zeros((H, W), dtype=np.int16)
    for y in range(H):
        top_d[y] = np.where(roof_solid[y], 1, 0) if y == 0 else np.where(roof_solid[y], np.minimum(top_d[y - 1] + 1, 100), 0)
    bot_d = np.zeros((H, W), dtype=np.int16)
    for y in range(H - 1, -1, -1):
        bot_d[y] = np.where(roof_solid[y], 1, 0) if y == H - 1 else np.where(roof_solid[y], np.minimum(bot_d[y + 1] + 1, 100), 0)
    n_fine = value_noise(W, H, 8, 131)
    snow_r = np.zeros((H, W, 4), dtype=np.uint8)
    heavy = roof_solid & (top_d >= 1) & (top_d <= 8) & ((top_d <= 4) | (n_fine > 0.30))
    shingle_frost = roof_solid & (top_d > 8) & (top_d <= 24) & ((top_d % 4) <= 1) & (n_fine > 0.46)
    eave_lip = roof_solid & (bot_d >= 1) & (bot_d <= 3) & (n_fine > 0.38)
    snow_r[shingle_frost] = (224, 238, 250, 125)
    snow_r[eave_lip] = (232, 244, 255, 178)
    snow_r[heavy] = (242, 248, 255, 220)
    Image.fromarray(snow_r).save(os.path.join(OUT, 'elven_snow_roofs.png'))

    carr = np.asarray(canopy)
    ca = carr[:, :, 3] > 180
    lum = (carr[:, :, 0].astype(np.int16) + carr[:, :, 1].astype(np.int16) + carr[:, :, 2].astype(np.int16)) // 3
    snow_c = np.zeros((H, W, 4), dtype=np.uint8)
    snow_c[ca & (lum > 116)] = (242, 248, 255, 215)
    snow_c[ca & (lum > 86) & (lum <= 116) & (n_drift > 0.48)] = (206, 228, 246, 155)
    Image.fromarray(snow_c).save(os.path.join(OUT, 'elven_snow_canopy.png'))
    print('Elven snow overlays saved.')


if __name__ == '__main__':
    build_elven_world('glade', '')
    build_elven_world('sunlit', '_sunlit')
