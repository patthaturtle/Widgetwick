"""Widgetwick - world art pipeline.

Generates every environment asset procedurally with a designed, hue-shifted
palette (cool shadows / warm highlights), 3/4-view volumes and drop shadows.

Outputs (app/assets):
  village_reference_map.png   ground layer (grass, paths, lake, pier, plaza, farms, trunks, shadows)
  village_canopy.png          tree crowns drawn ABOVE villagers (they walk behind trees)
  house_*.png / building_*.png / prop_*.png   open-roof buildings & props
  nav_extra_obstacles.json    trunk / forest rects for the A* grid
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import pixel_style as ps
import craftpix_assets as ca
from depth_layers import DepthBank, save_snow_trail_mask

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'app', 'assets')
QML_OUT = os.path.join(ROOT, 'desktop_widget')
W, H = 1536, 864
random.seed(11)

# --------------------------------------------------------------------------
# Selectable World Art Style Palettes ('glade' default | 'sunlit' optional)
# --------------------------------------------------------------------------
STYLE_THEMES = {
    'glade': {
        'grass_ramp': np.array([
            [27, 50, 41], [40, 72, 46], [56, 94, 48],
            [76, 114, 52], [102, 138, 58], [128, 158, 68],
        ], dtype=np.uint8),
        'grass_blade_dark': (34, 62, 42),
        'grass_blade_mid': (64, 104, 50),
        'grass_blade_hi': (118, 152, 64),
        'path': dict(rim=(86, 58, 42), d=(122, 86, 58), b=(152, 114, 76), l=(176, 136, 94), ll=(196, 158, 114)),
        'water': dict(
            abyss=(19, 44, 58), deep=(28, 64, 82), mid=(42, 92, 110),
            shallow=(60, 114, 108), shelf=(76, 118, 92),
            sky_lo=(76, 136, 154), sky_hi=(112, 172, 186), sky_peak=(146, 200, 210),
            foam=(186, 224, 220), bank_mud=(48, 40, 32), bank_wet=(34, 52, 38), back_refl=(18, 36, 46),
        ),
        'oak_ramps': [
            [(22, 40, 34), (36, 64, 40), (60, 94, 44), (96, 128, 52), (144, 162, 68)],
            [(17, 35, 34), (28, 56, 42), (45, 82, 48), (72, 110, 56), (108, 142, 68)],
            [(26, 42, 34), (46, 68, 38), (76, 98, 44), (118, 126, 50), (168, 154, 70)],
        ],
        'pine_ramp': [(14, 30, 32), (22, 48, 44), (34, 72, 54), (56, 98, 66), (86, 124, 78)],
        'willow_ramp': [(24, 52, 42), (40, 78, 52), (66, 108, 62), (100, 138, 72), (142, 172, 90)],
        'trunk': [(38, 24, 24), (66, 42, 32), (96, 62, 42), (124, 84, 54)],
        'stone': dict(o=(26, 28, 34), dd=(52, 56, 62), d=(76, 80, 84), b=(104, 108, 108), l=(136, 138, 132), hl=(168, 168, 154)),
        'moss': [(44, 78, 44), (72, 112, 50), (108, 144, 60)],
        'shadow_mul': np.array([0.54, 0.60, 0.70], dtype=np.float32),
        'forest_vignette': 0.34,
        'out_dark': (15, 26, 26),
        'out_lit': (32, 54, 36),
    },
    'sunlit': {
        'grass_ramp': np.array([
            [38, 82, 48], [52, 108, 52], [70, 130, 56],
            [92, 152, 64], [118, 174, 74], [148, 198, 88],
        ], dtype=np.uint8),
        'grass_blade_dark': (42, 84, 46),
        'grass_blade_mid': (76, 130, 58),
        'grass_blade_hi': (128, 176, 76),
        'path': dict(rim=(112, 74, 50), d=(148, 100, 66), b=(178, 128, 84), l=(200, 152, 104), ll=(220, 176, 126)),
        'water': dict(
            abyss=(16, 54, 78), deep=(24, 78, 106), mid=(38, 108, 134),
            shallow=(58, 134, 134), shelf=(78, 138, 112),
            sky_lo=(74, 154, 178), sky_hi=(116, 190, 206), sky_peak=(158, 218, 228),
            foam=(206, 240, 236), bank_mud=(62, 50, 38), bank_wet=(42, 74, 46), back_refl=(16, 44, 62),
        ),
        'oak_ramps': [
            [(24, 56, 40), (40, 86, 46), (66, 120, 54), (104, 154, 64), (154, 192, 84)],
            [(20, 48, 42), (34, 76, 50), (54, 106, 58), (84, 138, 66), (124, 172, 82)],
            [(28, 56, 40), (50, 88, 44), (84, 122, 52), (126, 154, 62), (174, 184, 84)],
        ],
        'pine_ramp': [(14, 38, 38), (24, 62, 50), (38, 90, 60), (62, 118, 72), (94, 146, 86)],
        'willow_ramp': [(28, 68, 48), (48, 100, 60), (76, 134, 72), (114, 166, 86), (158, 202, 108)],
        'trunk': [(44, 26, 26), (76, 48, 36), (108, 70, 46), (138, 94, 60)],
        'stone': dict(o=(34, 32, 40), dd=(64, 66, 74), d=(90, 92, 98), b=(118, 120, 122), l=(150, 150, 146), hl=(182, 180, 170)),
        'moss': [(52, 98, 48), (82, 134, 58), (122, 168, 72)],
        'shadow_mul': np.array([0.62, 0.68, 0.78], dtype=np.float32),
        'forest_vignette': 0.24,
        'out_dark': (18, 36, 32),
        'out_lit': (38, 72, 44),
    },
}

# --------------------------------------------------------------------------
# Palette (hue shifted ramps)
# --------------------------------------------------------------------------
GRASS = dict(dd=(30, 88, 50), d=(42, 112, 52), b=(58, 136, 54), l=(80, 156, 60), ll=(118, 184, 74))
PATH = dict(rim=(140, 84, 58), d=(176, 110, 70), b=(202, 136, 84), l=(220, 160, 104), ll=(234, 184, 128))
WATER = dict(deep=(12, 92, 124), b=(18, 120, 150), l=(38, 148, 172), ll=(92, 192, 204), foam=(214, 244, 236))
LEAF = [(30, 84, 52), (44, 114, 56), (66, 142, 60), (102, 172, 70), (156, 208, 100)]  # dark→hl
LEAF_OUT = (18, 48, 40)
PINE = [(16, 52, 46), (26, 76, 54), (40, 102, 62), (66, 130, 72)]
PINE_OUT = (10, 32, 32)
TRUNK = [(58, 32, 30), (92, 52, 38), (124, 76, 48)]
LOG = dict(o=(44, 20, 24), d=(72, 32, 30), b=(102, 48, 36), l=(134, 68, 46), hl=(166, 96, 60))
END = dict(o=(70, 38, 30), d=(170, 112, 72), b=(212, 158, 106), l=(236, 196, 140))
WOOD = dict(o=(46, 24, 24), d=(98, 56, 38), b=(138, 84, 52), l=(172, 112, 70), hl=(204, 146, 92))
FLOOR = [(176, 100, 64), (184, 108, 68), (170, 96, 62), (190, 116, 74)]
FLOOR_HL = (206, 136, 88)
FLOOR_SEAM = (122, 64, 44)
STONE = dict(o=(46, 42, 52), d=(84, 82, 96), b=(112, 110, 122), l=(142, 140, 150), hl=(172, 170, 176))
OUTL = (38, 22, 26)


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# --------------------------------------------------------------------------
# Generic helpers
# --------------------------------------------------------------------------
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


def add_outline(img, color, alpha_thresh=10):
    """1px outline around opaque pixels of an RGBA sprite (outside only)."""
    a = img.split()[3].point(lambda v: 255 if v > alpha_thresh else 0)
    ring = Image.eval(dilate(a), lambda v: v)
    ring_np = (np.asarray(ring) > 0) & (np.asarray(a) == 0)
    arr = np.asarray(img).copy()
    arr[ring_np] = rgba(color)
    return Image.fromarray(arr)


def sphere(d, cx, cy, r, ramp):
    """Pixel-shaded sphere lit from the upper left (crescent technique)."""
    def e(x, y, rr, c):
        d.ellipse([round(x - rr), round(y - rr), round(x + rr), round(y + rr)], fill=rgba(c))
    e(cx, cy, r, ramp[0])
    e(cx - r * 0.10, cy - r * 0.12, r * 0.88, ramp[1])
    e(cx - r * 0.24, cy - r * 0.30, r * 0.62, ramp[2])
    e(cx - r * 0.34, cy - r * 0.44, r * 0.36, ramp[3])
    if r >= 5:
        e(cx - r * 0.42, cy - r * 0.52, max(1.0, r * 0.14), ramp[4])


def paste_with_shadow(base, sprite, x, y, off=(2, 2), strength=0.62):
    """Paste a sprite and darken whatever lies beneath its offset silhouette."""
    a = np.asarray(sprite.split()[3]) > 20
    barr = np.asarray(base).copy()
    h, w = a.shape
    sx, sy = x + off[0], y + off[1]
    for yy in range(h):
        ty = sy + yy
        if ty < 0 or ty >= barr.shape[0]:
            continue
        row = a[yy]
        for xx in np.nonzero(row)[0]:
            tx = sx + xx
            if 0 <= tx < barr.shape[1] and barr[ty, tx, 3] > 0:
                barr[ty, tx, :3] = (barr[ty, tx, :3] * strength).astype(np.uint8)
    out = Image.fromarray(barr)
    out.alpha_composite(sprite, (x, y))
    return out


# --------------------------------------------------------------------------
# Furniture & props (small RGBA sprites, outlined, 3/4 view)
# --------------------------------------------------------------------------
def spr(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def bed(quilt, w=20, h=30):
    im, d = spr(w, h)
    q_d, q_b, q_l = shade(quilt, 0.7), quilt, shade(quilt, 1.22)
    # headboard (wood face)
    d.rectangle([0, 0, w - 1, 5], fill=rgba(WOOD['b']))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD['hl']))
    d.line([(0, 5), (w - 1, 5)], fill=rgba(WOOD['d']))
    d.point((2, 2), fill=rgba(WOOD['hl'])); d.point((w - 3, 2), fill=rgba(WOOD['hl']))
    # mattress / pillow
    d.rectangle([1, 6, w - 2, h - 4], fill=rgba((226, 220, 212)))
    d.rectangle([3, 7, w - 4, 11], fill=rgba((244, 240, 232)))
    d.line([(3, 11), (w - 4, 11)], fill=rgba((196, 188, 184)))
    # quilt with folded sheet
    d.rectangle([1, 13, w - 2, h - 4], fill=rgba(q_b))
    d.rectangle([1, 13, w - 2, 14], fill=rgba((238, 232, 222)))
    d.line([(1, 15), (w - 2, 15)], fill=rgba(q_l))
    d.line([(w - 3, 16), (w - 3, h - 5)], fill=rgba(q_d))      # side shade
    for yy in range(18, h - 5, 4):                               # quilting stitch
        for xx in range(4, w - 4, 4):
            d.point((xx, yy), fill=rgba(q_d))
    # front face of bed + footboard
    d.rectangle([1, h - 4, w - 2, h - 2], fill=rgba(q_d))
    d.rectangle([0, h - 2, w - 1, h - 1], fill=rgba(WOOD['d']))
    return add_outline(im, OUTL)


def wardrobe(w=24, h=28):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(WOOD['b']))
    d.rectangle([0, 0, w - 1, 3], fill=rgba(WOOD['l']))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD['hl']))
    d.line([(0, 4), (w - 1, 4)], fill=rgba(WOOD['d']))
    half = w // 2
    for x0, x1 in ((2, half - 1), (half + 1, w - 3)):
        d.rectangle([x0, 6, x1, h - 4], fill=rgba(WOOD['b']), outline=rgba(WOOD['d']))
        d.line([(x0 + 1, 7), (x0 + 1, h - 5)], fill=rgba(WOOD['l']))
    d.rectangle([half - 2, h // 2, half - 1, h // 2 + 1], fill=rgba((240, 200, 90)))
    d.rectangle([half + 1, h // 2, half + 2, h // 2 + 1], fill=rgba((240, 200, 90)))
    d.rectangle([0, h - 2, w - 1, h - 1], fill=rgba(WOOD['d']))
    return add_outline(im, OUTL)


def table(w, h, items=()):
    im, d = spr(w, h + 5)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(WOOD['l']))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD['hl']))
    for yy in range(3, h - 1, 4):
        d.line([(1, yy), (w - 2, yy)], fill=rgba(WOOD['b']))
    d.rectangle([0, h, w - 1, h + 2], fill=rgba(WOOD['d']))           # apron
    d.rectangle([1, h + 3, 2, h + 4], fill=rgba(WOOD['o']))           # legs
    d.rectangle([w - 3, h + 3, w - 2, h + 4], fill=rgba(WOOD['o']))
    for kind, x, y in items:
        if kind == 'bread':
            d.ellipse([x, y, x + 7, y + 4], fill=rgba((214, 150, 72)))
            d.line([(x + 2, y + 1), (x + 5, y + 1)], fill=rgba((244, 200, 120)))
            d.line([(x + 1, y + 4), (x + 6, y + 4)], fill=rgba((150, 90, 44)))
        elif kind == 'mug':
            d.rectangle([x, y, x + 3, y + 4], fill=rgba((214, 210, 200)))
            d.line([(x, y), (x + 3, y)], fill=rgba((150, 104, 70)))
            d.point((x + 4, y + 2), fill=rgba((214, 210, 200)))
        elif kind == 'apples':
            d.ellipse([x, y, x + 9, y + 6], fill=rgba((150, 104, 66)))
            for ax, ay, c in ((x + 2, y + 1, (200, 52, 48)), (x + 5, y + 1, (214, 70, 54)), (x + 3, y + 3, (120, 170, 60))):
                d.rectangle([ax, ay, ax + 2, ay + 2], fill=rgba(c))
                d.point((ax, ay), fill=rgba((250, 190, 170)))
        elif kind == 'candle':
            d.rectangle([x, y + 2, x + 1, y + 5], fill=rgba((240, 232, 210)))
            d.point((x, y + 1), fill=rgba((255, 214, 90)))
            d.point((x + 1, y), fill=rgba((255, 244, 180)))
        elif kind == 'scroll':
            d.rectangle([x, y, x + 10, y + 6], fill=rgba((240, 230, 200)))
            d.line([(x + 2, y + 2), (x + 8, y + 2)], fill=rgba((120, 100, 90)))
            d.line([(x + 2, y + 4), (x + 6, y + 4)], fill=rgba((120, 100, 90)))
            d.line([(x + 11, y - 3), (x + 9, y + 2)], fill=rgba((250, 250, 250)))
        elif kind == 'lantern':
            d.rectangle([x, y, x + 3, y + 4], fill=rgba((255, 214, 100)))
            d.point((x + 1, y + 1), fill=rgba((255, 250, 210)))
            d.line([(x, y - 1), (x + 3, y - 1)], fill=rgba(WOOD['o']))
    return add_outline(im, OUTL)


def stool(w=8, h=6):
    im, d = spr(w, h + 2)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(WOOD['l']))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD['hl']))
    d.rectangle([0, h - 2, w - 1, h - 1], fill=rgba(WOOD['d']))
    d.point((1, h), fill=rgba(WOOD['o'])); d.point((w - 2, h), fill=rgba(WOOD['o']))
    return add_outline(im, OUTL)


def chest(w=16, h=12):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, 4], fill=rgba(WOOD['l']))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD['hl']))
    d.rectangle([0, 5, w - 1, h - 1], fill=rgba(WOOD['b']))
    d.line([(0, 5), (w - 1, 5)], fill=rgba(WOOD['o']))
    for x in (2, w - 3):
        d.line([(x, 0), (x, h - 1)], fill=rgba((90, 86, 96)))
    d.rectangle([w // 2 - 1, 4, w // 2, 7], fill=rgba((240, 200, 90)))
    return add_outline(im, OUTL)


def rug(w, h, base, border, oval=False):
    im, d = spr(w, h)
    if oval:
        d.ellipse([0, 0, w - 1, h - 1], fill=rgba(border))
        d.ellipse([2, 2, w - 3, h - 3], fill=rgba(base))
        d.ellipse([5, 4, w - 6, h - 5], outline=rgba(shade(base, 1.25)))
        d.ellipse([w // 2 - 3, h // 2 - 2, w // 2 + 3, h // 2 + 2], fill=rgba(border))
    else:
        d.rectangle([0, 0, w - 1, h - 1], fill=rgba(border))
        d.rectangle([2, 2, w - 3, h - 3], fill=rgba(base))
        d.rectangle([4, 4, w - 5, h - 5], outline=rgba(shade(border, 0.85)))
        cx, cy = w // 2, h // 2
        d.polygon([(cx, cy - 5), (cx + 7, cy), (cx, cy + 5), (cx - 7, cy)], fill=rgba(border))
        d.polygon([(cx, cy - 2), (cx + 3, cy), (cx, cy + 2), (cx - 3, cy)], fill=rgba(base))
        for x in range(1, w - 1, 2):
            d.point((x, 0), fill=rgba((238, 222, 184))); d.point((x, h - 1), fill=rgba((238, 222, 184)))
    return im


def hearth(w=18, h=22):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(STONE['b']))
    for yy in range(0, h, 4):
        d.line([(0, yy), (w - 1, yy)], fill=rgba(STONE['d']))
        off = 0 if (yy // 4) % 2 == 0 else 3
        for xx in range(off, w, 6):
            d.line([(xx, yy), (xx, yy + 3)], fill=rgba(STONE['d']))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(STONE['hl']))
    d.rectangle([4, 9, w - 5, h - 3], fill=rgba((40, 26, 26)))
    d.rectangle([5, 13, w - 6, h - 3], fill=rgba((232, 104, 36)))
    d.rectangle([6, 15, w - 7, h - 3], fill=rgba((252, 184, 70)))
    d.point((w // 2, 16), fill=rgba((255, 244, 190)))
    d.line([(5, h - 3), (w - 6, h - 3)], fill=rgba((96, 52, 34)))
    return add_outline(im, OUTL)


def bookshelf(w=26, h=16):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(WOOD['d']))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD['l']))
    cols = [(170, 54, 50), (54, 92, 160), (60, 130, 72), (220, 176, 70), (140, 84, 170), (200, 120, 60)]
    for shelf_y in (2, 9):
        x = 2
        i = shelf_y
        while x < w - 3:
            bw = 2 + (i % 2)
            c = cols[i % len(cols)]
            d.rectangle([x, shelf_y, x + bw - 1, shelf_y + 5], fill=rgba(c))
            d.point((x, shelf_y), fill=rgba(shade(c, 1.3)))
            x += bw + 1
            i += 1
        d.line([(1, shelf_y + 6), (w - 2, shelf_y + 6)], fill=rgba(WOOD['b']))
    return add_outline(im, OUTL)


def barrel(w=12, h=14):
    im, d = spr(w, h)
    d.ellipse([0, 0, w - 1, 5], fill=rgba(WOOD['l']))
    d.rectangle([0, 3, w - 1, h - 3], fill=rgba(WOOD['b']))
    d.ellipse([0, h - 6, w - 1, h - 1], fill=rgba(WOOD['b']))
    d.rectangle([1, 3, 3, h - 3], fill=rgba(WOOD['l']))
    d.rectangle([w - 3, 3, w - 2, h - 3], fill=rgba(WOOD['d']))
    for yy in (5, h - 5):
        d.line([(0, yy), (w - 1, yy)], fill=rgba((80, 78, 88)))
    d.ellipse([2, 1, w - 3, 4], fill=rgba(WOOD['b']))
    return add_outline(im, OUTL)


def crate(w=12, h=12):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, 3], fill=rgba(WOOD['hl']))
    d.rectangle([0, 4, w - 1, h - 1], fill=rgba(WOOD['l']))
    d.rectangle([0, 4, w - 1, h - 1], outline=rgba(WOOD['d']))
    d.line([(1, 5), (w - 2, h - 2)], fill=rgba(WOOD['d']))
    d.line([(0, 3), (w - 1, 3)], fill=rgba(WOOD['d']))
    return add_outline(im, OUTL)


def potted_plant():
    im, d = spr(10, 12)
    d.rectangle([2, 7, 7, 11], fill=rgba((170, 92, 60)))
    d.line([(2, 7), (7, 7)], fill=rgba((204, 124, 80)))
    sphere(d, 5, 4, 4, LEAF)
    return add_outline(im, OUTL)


def place(base, sprite, x, y, shadow=True):
    if shadow:
        return paste_with_shadow(base, sprite, x, y, (1, 2), 0.7)
    base.alpha_composite(sprite, (x, y))
    return base


# --------------------------------------------------------------------------
# Open-roof log cabin (3/4 view)
# --------------------------------------------------------------------------
BACK, SIDE, FRONT = 22, 8, 10


def log_rows(d, x0, y0, x1, y1, log_h=5, lit=True):
    y = y0
    row_i = 0
    while y < y1:
        hh = min(log_h, y1 - y)
        d.rectangle([x0, y, x1, y + hh - 1], fill=rgba(LOG['b']))
        d.line([(x0, y), (x1, y)], fill=rgba(LOG['hl'] if lit else LOG['l']))
        if hh > 2:
            d.line([(x0, y + 1), (x1, y + 1)], fill=rgba(LOG['l']))
        if hh > 3:
            d.line([(x0, y + hh - 2), (x1, y + hh - 2)], fill=rgba(LOG['d']))
        d.line([(x0, y + hh - 1), (x1, y + hh - 1)], fill=rgba(LOG['o']))
        # Staggered vertical timber splice joints & organic bark grain streaks
        splice_off = 14 + (row_i * 19 + y * 3) % 23
        for jx in range(x0 + splice_off, x1 - 5, 31):
            d.line([(jx, y + 1), (jx, y + hh - 1)], fill=rgba(LOG['o']))
            if jx + 1 < x1:
                d.line([(jx + 1, y + 1), (jx + 1, y + hh - 2)], fill=rgba(LOG['d']))
        for kx in range(x0 + 6 + (y * 7) % 13, x1 - 4, 17):
            d.point((kx, y + min(2, hh - 1)), fill=rgba(LOG['d']))
            if kx + 2 < x1 and (kx + y) % 3 == 0:
                d.line([(kx + 1, y + 1), (kx + 2, y + 1)], fill=rgba(LOG['hl'] if lit else LOG['l']))
        y += log_h
        row_i += 1


def end_grain(d, cx, cy, r=4):
    # Weathered bark collar + concentric timber growth rings (softer & richer than flat tan discs!)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(LOG['d']), outline=rgba(LOG['o']))
    if r >= 3:
        d.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], fill=rgba(END['d']))
        d.ellipse([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2], fill=rgba(END['b']))
        d.point((cx - 1, cy - 1), fill=rgba(END['l']))
        d.point((cx, cy), fill=rgba(END['o']))
    else:
        d.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], fill=rgba(END['b']))
        d.point((cx, cy), fill=rgba(END['d']))


def cabin(w, h, door_x, door_w=24):
    im, d = spr(w, h)
    # floor planks (staggered seams, per plank tone)
    rnd = random.Random(w * 31 + h)
    fy = BACK
    row = 0
    while fy < h - FRONT:
        rh = 6
        seam_off = (row * 11) % 26
        x = SIDE - seam_off
        while x < w - SIDE:
            pw = rnd.choice((22, 26, 30))
            c = rnd.choice(FLOOR)
            rx0, rx1 = max(SIDE, x), min(w - SIDE - 1, x + pw - 1)
            if rx1 >= rx0:
                d.rectangle([rx0, fy, rx1, fy + rh - 1], fill=rgba(c))
                d.line([(rx0, fy), (rx1, fy)], fill=rgba(FLOOR_HL))
                if x + pw < w - SIDE:
                    d.line([(x + pw - 1, fy), (x + pw - 1, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
                if rx0 + 2 <= rx1:
                    d.point((rx0 + 2, fy + 3), fill=rgba(FLOOR_SEAM))
            x += pw
        d.line([(SIDE, fy + rh - 1), (w - SIDE - 1, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
        fy += rh
        row += 1
    arr = np.asarray(im).copy()
    # ambient occlusion: back wall casts down, left wall casts right
    arr[BACK:BACK + 4, SIDE:w - SIDE, :3] = (arr[BACK:BACK + 4, SIDE:w - SIDE, :3] * 0.72).astype(np.uint8)
    arr[BACK:h - FRONT, SIDE:SIDE + 3, :3] = (arr[BACK:h - FRONT, SIDE:SIDE + 3, :3] * 0.8).astype(np.uint8)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)

    # back wall: cap + interior log face
    d.rectangle([0, 0, w - 1, 2], fill=rgba(LOG['hl']))
    d.line([(0, 3), (w - 1, 3)], fill=rgba(LOG['o']))
    log_rows(d, 0, 4, w - 1, BACK)
    # side walls (top of stacked logs)
    for x0 in (0, w - SIDE):
        d.rectangle([x0, 0, x0 + SIDE - 1, h - 1], fill=rgba(LOG['b']))
        d.line([(x0 + 1, 0), (x0 + 1, h - 1)], fill=rgba(LOG['hl']))
        d.line([(x0 + 2, 0), (x0 + 2, h - 1)], fill=rgba(LOG['l']))
        d.line([(x0 + SIDE - 2, 0), (x0 + SIDE - 2, h - 1)], fill=rgba(LOG['d']))
        d.line([(x0, 0), (x0, h - 1)], fill=rgba(LOG['o']))
        d.line([(x0 + SIDE - 1, 0), (x0 + SIDE - 1, h - 1)], fill=rgba(LOG['o']))
    # front wall: cap + exterior face, with doorway
    for x0, x1 in ((0, door_x - 1), (door_x + door_w, w - 1)):
        d.rectangle([x0, h - FRONT, x1, h - FRONT + 2], fill=rgba(LOG['hl']))
        d.line([(x0, h - FRONT + 3), (x1, h - FRONT + 3)], fill=rgba(LOG['o']))
        log_rows(d, x0, h - FRONT + 4, x1, h, log_h=3)
    # open doorway threshold (floor planks continuing through the entrance + timber jambs)
    for ty in range(h - FRONT, h, 5):
        th = min(5, h - ty)
        d.rectangle([door_x + 2, ty, door_x + door_w - 3, ty + th - 1], fill=rgba(FLOOR[0]))
        d.line([(door_x + 2, ty), (door_x + door_w - 3, ty)], fill=rgba(FLOOR_HL))
        d.line([(door_x + 2, ty + th - 1), (door_x + door_w - 3, ty + th - 1)], fill=rgba(FLOOR_SEAM))
    for jx in (door_x, door_x + door_w - 3):
        d.rectangle([jx, h - FRONT - 1, jx + 2, h - 1], fill=rgba(LOG['l']), outline=rgba(LOG['o']))
    # corner posts (end grain) + subtle mossy weather specks on damp north/base timber
    for cx, cy in ((4, 4), (w - 5, 4), (4, h - 6), (w - 5, h - 6)):
        end_grain(d, cx, cy)
    for mx in range(12, w - 12, 19):
        if (mx + w) % 3 == 0:
            d.point((mx, 1), fill=rgba((58, 92, 46)))
            d.point((mx + 1, 2), fill=rgba((42, 72, 40)))
    return im


def oga_prop(name):
    """Loads a crisp 16x16-scale interior prop from the OpenGameArt Baseline Indoor RPG Tileset
    (CC-BY / OGA-BY by Redshrike), keying out the magenta (255,0,255) background cleanly."""
    if not hasattr(oga_prop, '_sheet'):
        p = os.path.join(ROOT, 'app', 'addons', 'OGA_Baseline_Indoor', 'tilesetformattedupdate1.png')
        im = Image.open(p).convert('RGBA')
        arr = np.asarray(im).copy()
        mag = (arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255)
        arr[mag, 3] = 0
        oga_prop._sheet = Image.fromarray(arr)
    boxes = {
        'rug_emerald':    (0, 3, 48, 31),
        'rug_crimson':    (48, 1, 96, 33),
        'chair_up':       (3, 48, 14, 65),
        'chair_down':     (18, 43, 29, 65),
        'chair_left':     (35, 43, 46, 65),
        'chair_right':    (50, 43, 61, 65),
        'round_table':    (71, 44, 90, 65),
        'armor_stand':    (48, 76, 64, 97),
        'red_bed':        (64, 69, 80, 97),
        'bookshelf':      (54, 100, 74, 127),
        'wall_axe':       (1, 117, 15, 127),
        'wall_sword':     (16, 118, 34, 125),
        'knotwork_table': (81, 123, 111, 144),
        'torch_wall':     (102, 85, 106, 95),
    }
    return oga_prop._sheet.crop(boxes[name])


def build_cabins():
    # 1. Top-left (80x100 at (84, 74)): Innkeeper Leif's Quarters (normal 1-person room joined to Tavern's west wall)
    c = cabin(80, 100, 32, 18)
    cd = ImageDraw.Draw(c)
    for fy in range(BACK, 100 - FRONT, 6):
        rh = min(6, 100 - FRONT - fy)
        cd.rectangle([72, fy, 75, fy + rh - 1], fill=rgba(FLOOR[0]))
        cd.line([(72, fy), (75, fy)], fill=rgba(FLOOR_HL))
        cd.line([(72, fy + rh - 1), (75, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
    for y0, y1 in ((0, 41), (70, 99)):
        cd.rectangle([76, y0, 79, y1], fill=rgba(LOG['b']))
        cd.line([(76, y0), (76, y1)], fill=rgba(LOG['o']))
        cd.line([(77, y0), (77, y1)], fill=rgba(LOG['hl']))
        cd.line([(78, y0), (78, y1)], fill=rgba(LOG['l']))
    for ty in range(42, 70, 6):
        th = min(6, 70 - ty)
        cd.rectangle([72, ty, 79, ty + th - 1], fill=rgba(FLOOR[0]))
        cd.line([(72, ty), (79, ty)], fill=rgba(FLOOR_HL))
        cd.line([(72, ty + th - 1), (79, ty + th - 1)], fill=rgba(FLOOR_SEAM))
    for jy in (40, 70):
        cd.rectangle([75, jy, 79, jy + 2], fill=rgba(LOG['l']))
        cd.line([(75, jy), (79, jy)], fill=rgba(LOG['o']))
        cd.line([(75, jy + 2), (79, jy + 2)], fill=rgba(LOG['o']))
    c = place(c, rug(28, 18, (70, 112, 80), (44, 74, 56), oval=True), 18, 52, shadow=False)
    c = place(c, hearth(18, 24), 10, 6)
    c = place(c, wardrobe(18, 24), 30, 6)
    c = place(c, bed((52, 98, 168)), 49, 18)
    c = place(c, bed((188, 72, 68), 16, 22), 53, 56)  # Pippa's cozy child cot
    c = place(c, table(18, 12, [('bread', 3, 3), ('mug', 11, 3)]), 22, 56)
    c = place(c, stool(), 12, 59)
    c = place(c, barrel(10, 12), 12, 72)
    c.save(os.path.join(OUT, 'house_cabin_top_left.png'))

    # 2. Scout Ragnar's Cabin (88x80 at (1316, 326), joined flush to Grand Outskirt Stables' west wall at x=1360)
    c = cabin(88, 80, 32)
    cd = ImageDraw.Draw(c)
    for fy in range(BACK, 80 - FRONT, 6):
        rh = min(6, 80 - FRONT - fy)
        cd.rectangle([80, fy, 83, fy + rh - 1], fill=rgba(FLOOR[0]))
        cd.line([(80, fy), (83, fy)], fill=rgba(FLOOR_HL))
        cd.line([(80, fy + rh - 1), (83, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
    for y0, y1 in ((0, 31), (56, 79)):
        cd.rectangle([84, y0, 87, y1], fill=rgba(LOG['b']))
        cd.line([(84, y0), (84, y1)], fill=rgba(LOG['o']))
        cd.line([(85, y0), (85, y1)], fill=rgba(LOG['hl']))
        cd.line([(86, y0), (86, y1)], fill=rgba(LOG['l']))
    for ty in range(32, 56, 6):
        th = min(6, 56 - ty)
        cd.rectangle([80, ty, 87, ty + th - 1], fill=rgba(FLOOR[0]))
        cd.line([(80, ty), (87, ty)], fill=rgba(FLOOR_HL))
        cd.line([(80, ty + th - 1), (87, ty + th - 1)], fill=rgba(FLOOR_SEAM))
    c = place(c, rug(28, 18, (150, 48, 50), (214, 176, 82)), 30, 38, shadow=False)
    c = place(c, bed((172, 52, 60)), 12, 20)
    c = place(c, wardrobe(22, 24), 36, 5)
    c = place(c, table(22, 12, [('candle', 4, -1), ('mug', 13, 3)]), 58, 22)
    c = place(c, stool(8, 5), 64, 36)
    c = place(c, chest(), 12, 52)
    c.save(os.path.join(OUT, 'house_cabin_bot_left.png'))

    # 3. Center cabin (92x76 at (430, 168)): fisherman Gunnar
    c = cabin(92, 76, 34)
    c = place(c, rug(28, 18, (176, 152, 100), (120, 98, 62), oval=True), 32, 38, shadow=False)
    c = place(c, bed((166, 60, 52)), 10, 22)
    c = place(c, chest(), 62, 22)
    c = place(c, table(18, 10, [('lantern', 7, 3)]), 62, 42)
    c = place(c, crate(), 38, 22)
    c.save(os.path.join(OUT, 'house_cabin_center.png'))

    # 4. East Lumberjack cabin (104x82 at (842, 276)): Lumberjack Thorold
    c = cabin(104, 82, 40)
    c = place(c, rug(34, 20, (74, 114, 72), (148, 122, 78)), 34, 42, shadow=False)
    c = place(c, bed((92, 112, 60)), 10, 22)
    c = place(c, hearth(18, 24), 40, 4)
    c = place(c, table(26, 14, [('bread', 4, 3), ('mug', 16, 3)]), 66, 24)
    c = place(c, stool(10, 6), 74, 42)
    c = place(c, barrel(10, 12), 82, 54)
    c = place(c, crate(), 12, 54)
    c.save(os.path.join(OUT, 'house_cabin_right.png'))

    # 5. West cottage (88x76 at (88, 226)): herbalist Arnheid
    c = cabin(88, 76, 32)
    c = place(c, rug(28, 16, (76, 124, 88), (132, 176, 118), oval=True), 30, 38, shadow=False)
    c = place(c, bed((78, 134, 84)), 10, 22)
    c = place(c, bookshelf(24, 16), 34, 6)
    c = place(c, table(22, 12, [('bread', 3, 3), ('mug', 14, 3)]), 52, 22)
    c = place(c, stool(8, 5), 50, 36)
    c = place(c, bed((102, 152, 74), 16, 22), 62, 39)  # Milo's cozy child cot
    c = place(c, potted_plant(), 34, 24)
    c = place(c, barrel(10, 12), 12, 50)
    c.save(os.path.join(OUT, 'house_cabin_west.png'))

    # 6. NEW BUILDING #1: Lakeside Bakery & Mill (96x76 at (566, 168))
    c = cabin(96, 76, 36)
    c = place(c, rug(32, 18, (194, 142, 78), (138, 88, 48), oval=True), 32, 40, shadow=False)
    c = place(c, hearth(20, 24), 10, 4)  # Stone bread oven
    c = place(c, bed((204, 138, 66)), 66, 22)
    c = place(c, bed((68, 122, 174), 16, 22), 10, 39)  # Toby's cozy child cot
    c = place(c, table(32, 12, [('bread', 3, 3), ('bread', 13, 3), ('apples', 22, 2)]), 28, 24)
    c = place(c, barrel(10, 12), 76, 50)
    c = place(c, crate(10, 10), 28, 50)
    c.save(os.path.join(OUT, 'house_bakery.png'))

    # 7. Boatwright & Carpenter's Workshop (96x76 at (800, 168)): Sigurd
    c = cabin(96, 76, 36)
    c = place(c, rug(30, 18, (64, 112, 138), (124, 168, 192)), 33, 40, shadow=False)
    c = place(c, bed((68, 116, 148)), 10, 22)
    c = place(c, wardrobe(22, 24), 38, 5)
    c = place(c, table(26, 14, [('scroll', 4, 3), ('lantern', 18, 2)]), 58, 24)
    # Interior carpenter's joinery bench & stacked timber planks
    jb, jbd = spr(22, 10)
    jbd.rectangle([1, 1, 20, 6], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    jbd.line([(2, 2), (19, 2)], fill=rgba(WOOD['hl']))
    jbd.rectangle([2, 7, 4, 9], fill=rgba(WOOD['d']))
    jbd.rectangle([17, 7, 19, 9], fill=rgba(WOOD['d']))
    jbd.rectangle([5, 2, 12, 4], fill=rgba((232, 182, 112)), outline=rgba(WOOD['d']))
    c = place(c, jb, 62, 44)
    c = place(c, barrel(10, 12), 12, 50)
    c.save(os.path.join(OUT, 'house_carpenter.png'))

    # 8. NEW BUILDING #3: Blacksmith & Forge (92x80 at (342, 376))
    c = cabin(92, 80, 34)
    c = place(c, rug(28, 18, (118, 56, 52), (176, 112, 70)), 32, 42, shadow=False)
    c = place(c, hearth(20, 24), 10, 4)  # Glowing stone forge
    c = place(c, oga_prop('armor_stand'), 36, 4)  # Masterwork suit of plate armor on display
    c = place(c, oga_prop('wall_sword'), 56, 7, shadow=False)  # Mounted forged broadsword
    c = place(c, oga_prop('wall_axe'), 75, 6, shadow=False)    # Mounted battleaxe
    c = place(c, bed((164, 58, 52), w=20, h=28), 62, 22)
    # Sculpted horned wrought-iron anvil on heavy oak stump
    anv, ad = spr(18, 14)
    ad.ellipse([2, 9, 15, 13], fill=rgba(LOG['d']))
    ad.rectangle([4, 6, 13, 12], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    ad.line([(5, 7), (5, 11)], fill=rgba(WOOD['hl']))
    ad.polygon([(1, 4), (4, 2), (13, 2), (16, 4), (13, 6), (4, 6)], fill=rgba(STONE['b']), outline=rgba(STONE['o']))
    ad.line([(4, 3), (12, 3)], fill=rgba(STONE['hl']))
    ad.rectangle([6, 3, 10, 4], fill=rgba((255, 146, 48)))  # Glowing hot iron bar on anvil
    c = place(c, anv, 32, 26)
    c = place(c, barrel(10, 12), 12, 32)  # Quenching barrel
    c = place(c, table(22, 12, [('lantern', 4, 2), ('mug', 14, 3)]), 10, 50)
    c = place(c, crate(10, 10), 68, 54)
    c.save(os.path.join(OUT, 'house_forge.png'))

    # 9. NEW BUILDING #4: Weaver & Tailor's Cottage (104x82 at (842, 386))
    c = cabin(104, 82, 40)
    c = place(c, oga_prop('rug_crimson'), 28, 36, shadow=False)
    c = place(c, bed((156, 76, 132)), 10, 22)
    c = place(c, oga_prop('bookshelf'), 38, 2)
    c = place(c, wardrobe(22, 24), 70, 5)
    # Interior upright timber loom with indigo & crimson warp threads
    lm_s, lmd = spr(20, 18)
    lmd.rectangle([1, 2, 3, 16], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    lmd.rectangle([16, 2, 18, 16], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    lmd.rectangle([1, 1, 18, 4], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    lmd.rectangle([4, 4, 15, 13], fill=rgba((236, 226, 206)))
    lmd.rectangle([4, 5, 15, 8], fill=rgba((74, 108, 188)))
    lmd.rectangle([4, 9, 15, 11], fill=rgba((188, 62, 84)))
    lmd.rectangle([2, 13, 17, 15], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    c = place(c, lm_s, 36, 22)
    c = place(c, table(26, 14, [('scroll', 4, 3), ('candle', 18, 1)]), 66, 32)
    c = place(c, stool(8, 5), 64, 50)
    c = place(c, bed((198, 102, 146), 16, 22), 78, 46)  # Nora's cozy child cot
    c = place(c, potted_plant(), 12, 54)
    c.save(os.path.join(OUT, 'house_weaver.png'))

    # 10. Scout Ragnar's Horse Stable & Grand Outskirt Stables
    from build_characters import draw_single_horse_frame

    c = cabin(64, 80, 20)
    cd = ImageDraw.Draw(c)
    for fy in range(BACK, 80 - FRONT, 6):
        rh = min(6, 80 - FRONT - fy)
        cd.rectangle([56, fy, 59, fy + rh - 1], fill=rgba(FLOOR[0]))
        cd.line([(56, fy), (59, fy)], fill=rgba(FLOOR_HL))
        cd.line([(56, fy + rh - 1), (59, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
    cd.rectangle([60, 0, 63, 79], fill=rgba(LOG['b']))
    cd.line([(60, 0), (60, 79)], fill=rgba(LOG['o']))
    cd.line([(61, 0), (61, 79)], fill=rgba(LOG['hl']))
    cd.rounded_rectangle([9, 19, 55, 55], radius=4, fill=rgba((204, 158, 62)), outline=rgba((158, 114, 42)))
    cd.rounded_rectangle([11, 21, 53, 53], radius=3, fill=rgba((224, 182, 78)))
    cd.rectangle([9, 6, 37, 17], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    cd.rectangle([11, 8, 35, 15], fill=rgba((232, 190, 82)))
    cd.rectangle([40, 7, 55, 17], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    cd.rectangle([42, 9, 53, 15], fill=rgba(WATER['b']))
    c = place(c, hay_bale(14, 10), 9, 56)
    stormhoof_spr = draw_single_horse_frame(
        0, 2,
        [(228, 148, 86), (196, 114, 62), (164, 84, 42), (126, 58, 28), (88, 38, 22)],
        [(92, 58, 42), (62, 38, 28), (38, 22, 20)],
        saddle_col=(196, 142, 74), blaze=True
    )
    c = place(c, stormhoof_spr, 22, 26)
    c.save(os.path.join(OUT, 'house_stable.png'))

    # 10b. Grand Outskirt Stables (128x80 at (1424, 326)) joined to Scout Ragnar's Cabin, with 3 volumetric horse stalls
    c = cabin(128, 80, 52)
    cd = ImageDraw.Draw(c)
    for fy in range(BACK, 80 - FRONT, 6):
        rh = min(6, 80 - FRONT - fy)
        cd.rectangle([4, fy, 7, fy + rh - 1], fill=rgba(FLOOR[0]))
        cd.line([(4, fy), (7, fy)], fill=rgba(FLOOR_HL))
        cd.line([(4, fy + rh - 1), (7, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
    for y0, y1 in ((0, 31), (56, 79)):
        cd.rectangle([0, y0, 3, y1], fill=rgba(LOG['b']))
        cd.line([(2, y0), (2, y1)], fill=rgba(LOG['d']))
        cd.line([(3, y0), (3, y1)], fill=rgba(LOG['o']))
    for ty in range(32, 56, 6):
        th = min(6, 56 - ty)
        cd.rectangle([0, ty, 7, ty + th - 1], fill=rgba(FLOOR[0]))
        cd.line([(0, ty), (7, ty)], fill=rgba(FLOOR_HL))
        cd.line([(0, ty + th - 1), (7, ty + th - 1)], fill=rgba(FLOOR_SEAM))
    # 3 distinct stall straw beds with textured golden stalks and timber curbs
    stall_ranges = ((10, 42), (48, 80), (86, 117))
    sr_rng = random.Random(91)
    for sx0, sx1 in stall_ranges:
        cd.rounded_rectangle([sx0, 20, sx1, 53], radius=3, fill=rgba((182, 134, 46)), outline=rgba((122, 82, 30)))
        cd.rounded_rectangle([sx0 + 2, 22, sx1 - 2, 51], radius=2, fill=rgba((218, 174, 68)))
        cd.rounded_rectangle([sx0 + 4, 24, sx1 - 4, 48], radius=2, fill=rgba((236, 196, 86)))
        for _ in range(14):
            wx = sr_rng.randint(sx0 + 3, sx1 - 6)
            wy = sr_rng.randint(23, 49)
            cd.line([(wx, wy), (wx + 3, wy + sr_rng.choice((-1, 1)))], fill=rgba((252, 228, 124)))
            cd.point((wx + 1, wy + 1), fill=rgba((168, 118, 38)))
        # Volumetric 3/4-view wooden hay manger at north wall of each stall
        mx0, mx1 = sx0 + 3, sx1 - 9
        cd.rectangle([mx0, 5, mx1, 17], fill=rgba(WOOD['d']), outline=rgba(OUTL))
        cd.rectangle([mx0 + 1, 6, mx1 - 1, 9], fill=rgba(WOOD['l']))
        cd.rectangle([mx0 + 2, 8, mx1 - 2, 14], fill=rgba((228, 184, 72)))
        for hx in range(mx0 + 3, mx1 - 2, 3):
            cd.line([(hx, 7), (hx + 1, 13)], fill=rgba((252, 224, 118)))
            cd.line([(hx, 14), (hx, 17)], fill=rgba(WOOD['b']))
        # Individual oak water bucket beside each manger
        bx_s = sx1 - 7
        cd.ellipse([bx_s, 9, bx_s + 6, 16], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        cd.ellipse([bx_s + 1, 10, bx_s + 5, 14], fill=rgba(WATER['b']))
        cd.point((bx_s + 2, 11), fill=rgba(WATER['ll']))
    # 3D timber partition walls between stalls with end-grain posts
    for div_x in (43, 81):
        cd.rectangle([div_x, 6, div_x + 4, 53], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        cd.line([(div_x + 1, 7), (div_x + 1, 52)], fill=rgba(WOOD['hl']))
        cd.line([(div_x + 3, 7), (div_x + 3, 52)], fill=rgba(WOOD['d']))
        end_grain(cd, div_x + 2, 51, 2)
    # Stone-rimmed communal water trough & stacked hay bales in lower aisle
    cd.rectangle([100, 55, 117, 66], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    cd.rectangle([101, 56, 116, 58], fill=rgba(WOOD['l']))
    cd.rectangle([102, 58, 115, 64], fill=rgba(WATER['b']))
    cd.line([(103, 59), (112, 59)], fill=rgba(WATER['ll']))
    c = place(c, hay_bale(14, 10), 10, 56)
    c = place(c, hay_bale(14, 10), 25, 57)
    c.save(os.path.join(OUT, 'house_outskirt_stables.png'))


    # 11. Village Town Hall & Library (124x88 at (996, 383)): Community reading & candlelight study hall
    c = cabin(124, 88, 50)
    c = place(c, oga_prop('rug_emerald'), 38, 38, shadow=False)
    c = place(c, hearth(18, 24), 12, 5)
    c = place(c, oga_prop('bookshelf'), 38, 2)
    c = place(c, oga_prop('bookshelf'), 68, 2)
    c = place(c, oga_prop('torch_wall'), 94, 7, shadow=False)
    c = place(c, ps.load_oga_exp1_prop('plant_flowers'), 98, 16)
    c = place(c, oga_prop('knotwork_table'), 47, 42)
    c = place(c, ps.load_oga_exp1_prop('book_open'), 55, 44, shadow=False)
    c = place(c, ps.load_oga_exp1_prop('candlestick'), 49, 38, shadow=False)
    c = place(c, oga_prop('chair_down'), 48, 28)
    c = place(c, oga_prop('chair_down'), 66, 28)
    c = place(c, oga_prop('chair_up'), 48, 60)
    c = place(c, oga_prop('chair_up'), 66, 60)
    c.save(os.path.join(OUT, 'house_lodge.png'))

    # 12. Tove's Apiary Cottage (88x76 at (1060, 168))
    c = cabin(88, 76, 32)
    c = place(c, rug(28, 16, (176, 134, 54), (222, 188, 92), oval=True), 30, 38, shadow=False)
    c = place(c, bed((196, 154, 64)), 10, 22)
    c = place(c, hearth(18, 24), 34, 4)
    c = place(c, table(22, 12, [('candle', 4, -1), ('mug', 14, 3)]), 54, 24)
    c = place(c, stool(8, 5), 60, 38)
    c = place(c, barrel(10, 12), 12, 50)
    c.save(os.path.join(OUT, 'house_apiary.png'))

    # 13. Klara's Cartography Studio (96x76 at (1260, 168))
    c = cabin(96, 76, 36)
    c = place(c, oga_prop('rug_emerald'), 24, 34, shadow=False)
    c = place(c, bed((88, 136, 128)), 10, 22)
    c = place(c, oga_prop('bookshelf'), 36, 2)
    c = place(c, ps.load_oga_exp1_prop('banner_blue'), 66, 4, shadow=False)
    c = place(c, table(26, 14, [('scroll', 4, 3), ('lantern', 18, 2)]), 60, 24)
    c = place(c, ps.load_oga_exp1_prop('book_open'), 63, 22, shadow=False)
    c = place(c, oga_prop('chair_up'), 68, 38)
    c = place(c, chest(14, 10), 12, 52)
    c.save(os.path.join(OUT, 'house_cartographer.png'))

    # 14. Bram's Woodcarving Workshop (92x76 at (1160, 320))
    c = cabin(92, 76, 34)
    c = place(c, rug(28, 18, (124, 84, 54), (176, 134, 86)), 32, 40, shadow=False)
    c = place(c, bed((158, 92, 68)), 10, 22)
    c = place(c, wardrobe(22, 24), 34, 5)
    c = place(c, table(24, 12, [('lantern', 4, 2), ('scroll', 14, 3)]), 58, 24)
    c = place(c, stool(8, 5), 66, 38)
    c = place(c, crate(), 68, 50)
    c = place(c, barrel(10, 12), 12, 50)
    c.save(os.path.join(OUT, 'house_carver.png'))

    # 15. Ingrid's Merchant Cottage (92x76 at (200, 600))
    c = cabin(92, 76, 34)
    c = place(c, rug(30, 18, (152, 68, 56), (212, 166, 78)), 31, 40, shadow=False)
    c = place(c, bed((166, 92, 62)), 10, 22)
    c = place(c, bookshelf(24, 16), 34, 5)
    c = place(c, table(24, 12, [('apples', 4, 2), ('candle', 16, -1)]), 58, 24)
    c = place(c, crate(), 68, 50)
    c = place(c, barrel(10, 12), 12, 50)
    c.save(os.path.join(OUT, 'house_merchant.png'))

    # 16. Malik's Craftsman Cottage (92x76 at (420, 600))
    c = cabin(92, 76, 34)
    c = place(c, rug(28, 18, (64, 118, 72), (146, 178, 92)), 32, 40, shadow=False)
    c = place(c, bed((64, 122, 68)), 10, 22)
    c = place(c, wardrobe(22, 24), 34, 5)
    c = place(c, table(24, 12, [('lantern', 5, 2), ('mug', 16, 3)]), 58, 24)
    c = place(c, stool(8, 5), 66, 38)
    c = place(c, chest(14, 10), 66, 52)
    c.save(os.path.join(OUT, 'house_craftsman.png'))

    # 17. Soren's Bard Cottage (88x76 at (640, 600))
    c = cabin(88, 76, 32)
    c = place(c, rug(28, 16, (92, 78, 142), (176, 148, 206), oval=True), 30, 38, shadow=False)
    c = place(c, bed((72, 118, 152)), 10, 22)
    c = place(c, bookshelf(24, 16), 34, 5)
    c = place(c, table(20, 12, [('candle', 4, -1), ('mug', 12, 3)]), 58, 24)
    c = place(c, stool(8, 5), 62, 38)
    c = place(c, potted_plant(), 64, 50)
    c.save(os.path.join(OUT, 'house_bard.png'))

    # 18. Fox Family Tinker & Silk-Dye Farmhouse (112x80 at (892, 598): Reynard, Faye & Kit)
    c = cabin(112, 80, 46)
    c = place(c, rug(30, 16, (152, 74, 88), (222, 178, 92), oval=True), 41, 46, shadow=False)
    # Parents' double bed (NW) & Kit's cozy child cot across the room (SE)
    c = place(c, bed((156, 68, 86), w=28, h=28), 10, 22)
    c = place(c, hearth(18, 24), 52, 4)
    c = place(c, barrel(10, 12), 40, 24)
    # Reynard's Brass Tinker Workbench (NE), Faye's Silk Dye Table (SW) & Kit's cot (SE)
    c = place(c, table(24, 12, [('lantern', 4, 2), ('scroll', 14, 3)]), 78, 20)
    c = place(c, stool(8, 5), 86, 34)
    c = place(c, table(24, 12, [('potion', 4, 2), ('potion', 14, 2)]), 10, 56)
    c = place(c, bed((86, 138, 76), w=16, h=22), 86, 46)
    c.save(os.path.join(OUT, 'house_farmhouse.png'))

    # 18b. Otter Family Lakeside Boathouse & Net Workshop (104x76 at (570, 168): Otto, Mina & Kip)
    c = cabin(104, 76, 42)
    c = place(c, rug(28, 16, (66, 118, 146), (224, 194, 112), oval=True), 38, 44, shadow=False)
    # Parents' double bed (NW) & Kip's cozy child cot across the room (SE)
    c = place(c, bed((68, 118, 156), w=28, h=28), 10, 22)
    c = place(c, hearth(18, 24), 52, 4)
    c = place(c, crate(), 40, 22)
    # Mina's Net-Weaving Table (NE), Otto's Oar/Tackle Bench (SW) & Kip's cot (SE)
    c = place(c, table(20, 12, [('lantern', 3, 2), ('scroll', 11, 3)]), 74, 20)
    c = place(c, stool(8, 5), 80, 34)
    c = place(c, table(20, 12, [('mug', 3, 3), ('bread', 11, 3)]), 10, 52)
    c = place(c, bed((212, 168, 68), w=16, h=22), 78, 42)
    c.save(os.path.join(OUT, 'house_otter.png'))

    # 18c. Halvar & Fenn's Forester & Clockmaker Lodge (104x76 at (910, 730))
    c = cabin(104, 76, 42)
    c = place(c, rug(28, 16, (72, 114, 78), (186, 156, 92), oval=True), 38, 44, shadow=False)
    # Halvar's Forester bed (west) & Fenn's Clockmaker bed (east)
    c = place(c, bed((68, 118, 76), w=20, h=28), 10, 22)
    c = place(c, bed((78, 102, 138), w=20, h=28), 74, 22)
    c = place(c, hearth(18, 24), 43, 4)
    # Fenn's Clockmaker Workbench (center) & Halvar's Trail Crate (west)
    c = place(c, table(24, 12, [('lantern', 4, 2), ('scroll', 14, 3)]), 40, 32)
    c = place(c, stool(8, 5), 48, 46)
    c = place(c, crate(), 12, 52)
    c = place(c, barrel(10, 12), 80, 52)
    c.save(os.path.join(OUT, 'house_halvar_fenn.png'))

    # 19. Maren's Orchard Cottage (88x76 at (1160, 584))
    c = cabin(88, 76, 32)
    c = place(c, rug(28, 16, (148, 86, 66), (206, 152, 82), oval=True), 30, 38, shadow=False)
    c = place(c, bed((172, 74, 64)), 10, 22)
    c = place(c, bookshelf(24, 16), 34, 5)
    c = place(c, table(22, 12, [('apples', 4, 2), ('candle', 14, -1)]), 56, 24)
    c = place(c, stool(8, 5), 62, 38)
    c = place(c, barrel(10, 12), 12, 50)
    c.save(os.path.join(OUT, 'house_orchard.png'))

    # 20. Rowan's Potter's Kiln & Studio (92x76 at (1340, 560))
    c = cabin(92, 76, 34)
    c = place(c, rug(28, 18, (132, 76, 56), (186, 124, 78)), 32, 40, shadow=False)
    c = place(c, bed((112, 102, 138)), 10, 22)
    c = place(c, hearth(18, 24), 34, 4)  # Pottery kiln
    c = place(c, table(24, 12, [('mug', 4, 3), ('lantern', 14, 2)]), 58, 24)
    c = place(c, stool(8, 5), 66, 38)
    c = place(c, crate(), 68, 50)
    c.save(os.path.join(OUT, 'house_potter.png'))

    # 21. Alden's Shepherd's Cottage (88x76, relocated to (200, 600))
    c = cabin(88, 76, 32)
    c = place(c, rug(28, 16, (84, 118, 86), (154, 178, 122), oval=True), 30, 38, shadow=False)
    c = place(c, bed((102, 134, 96)), 10, 22)
    c = place(c, hearth(18, 24), 34, 4)
    c = place(c, table(20, 12, [('bread', 3, 3), ('mug', 12, 3)]), 56, 24)
    c = place(c, stool(8, 5), 62, 38)
    c = place(c, barrel(10, 12), 12, 50)
    c.save(os.path.join(OUT, 'house_shepherd.png'))

    # 21b. Warm Sheep & Pig Livestock Barn (100x80 at (158, 730) right across from South Pasture!)
    c = cabin(100, 80, 36)
    bd = ImageDraw.Draw(c)
    # Wide east-facing barn entrance opening directly toward Shepherd's Lane & South Pasture Gate!
    bd.rectangle([89, 28, 99, 54], fill=rgba(WOOD['l']))
    bd.line([(90, 28), (99, 28)], fill=rgba(OUTL))
    bd.line([(90, 54), (99, 54)], fill=rgba(OUTL))
    # Thick golden straw bedding bays (north sheep bay & south sheep/piglet bay)
    straw_boxes = [(10, 20, 44, 44), (48, 20, 84, 44), (10, 48, 44, 68), (48, 48, 84, 68)]
    srng = random.Random(7301)
    for sx0, sy0, sx1, sy1 in straw_boxes:
        bd.rectangle([sx0, sy0, sx1, sy1], fill=rgba((206, 168, 78)), outline=rgba((136, 102, 42)))
        for _ in range(36):
            px = srng.randint(sx0 + 2, sx1 - 4)
            py = srng.randint(sy0 + 2, sy1 - 2)
            col = (232, 198, 102) if srng.random() < 0.55 else (178, 138, 56)
            bd.line([(px, py), (px + srng.randint(2, 5), py + srng.randint(-1, 1))], fill=rgba(col))
    # Wooden hay mangers along north wall & warm hanging brass barn lantern
    bd.rectangle([14, 10, 40, 18], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    bd.rectangle([16, 12, 38, 16], fill=rgba((224, 188, 86)))
    bd.rectangle([52, 10, 78, 18], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    bd.rectangle([54, 12, 76, 16], fill=rgba((224, 188, 86)))
    # Warm glowing lantern mounted on center post
    bd.rectangle([45, 42, 51, 49], fill=rgba((255, 214, 112)), outline=rgba(OUTL))
    bd.point((48, 45), fill=rgba((255, 248, 214)))
    c = place(c, barrel(10, 12), 10, 62)
    c.save(os.path.join(OUT, 'house_livestock_barn.png'))

    # 21c. Cozy Warm Poultry Coop for Chickens & Turkey (58x44 at (832, 274) on Farm Lawn!)
    c = cabin(58, 44, 22)
    cd = ImageDraw.Draw(c)
    # Cozy straw nesting boxes along north & west walls
    for nx0, ny0, nx1, ny1 in [(8, 16, 20, 26), (22, 16, 34, 26), (36, 16, 48, 26)]:
        cd.rectangle([nx0, ny0, nx1, ny1], fill=rgba((214, 176, 82)), outline=rgba((132, 98, 42)))
        cd.ellipse([nx0 + 2, ny0 + 2, nx1 - 2, ny1 - 2], fill=rgba((236, 204, 110)))
    # Wooden roosting bar across south-west & warm amber coop lamp
    cd.line([(10, 31), (46, 31)], fill=rgba(WOOD['l']), width=2)
    cd.line([(10, 32), (46, 32)], fill=rgba(OUTL), width=1)
    cd.rectangle([26, 8, 32, 14], fill=rgba((255, 214, 112)), outline=rgba(OUTL))
    c.save(os.path.join(OUT, 'house_poultry_coop.png'))

    # 22. Oskar's Windmill Cottage (92x76 at (1020, 730))
    c = cabin(92, 76, 34)
    c = place(c, rug(28, 18, (172, 134, 68), (118, 86, 46)), 32, 40, shadow=False)
    c = place(c, bed((192, 146, 72)), 10, 22)
    c = place(c, hearth(18, 24), 34, 4)
    c = place(c, table(24, 12, [('bread', 4, 3), ('lantern', 14, 2)]), 58, 24)
    c = place(c, stool(8, 5), 66, 38)
    c = place(c, barrel(10, 12), 12, 50)
    c = place(c, crate(), 68, 50)
    c.save(os.path.join(OUT, 'house_windmill.png'))

    # 23. Aldric's Arcane Mage's Tower (96x84 carved stone masonry interior at (1340, 696))
    c = Image.new('RGBA', (96, 84), (0, 0, 0, 0))
    td = ImageDraw.Draw(c)
    # Stone outer walls (8px thick carved blue-slate ashlar masonry)
    td.rectangle([0, 0, 95, 83], fill=rgba((82, 88, 108)), outline=rgba(OUTL))
    for sy_t in range(4, 82, 6):
        td.line([(1, sy_t), (94, sy_t)], fill=rgba((58, 62, 80)))
    for sx_t in range(8, 92, 12):
        td.line([(sx_t, 1), (sx_t, 82)], fill=rgba((58, 62, 80)))
    # Corner stone buttress turrets
    for cx_t, cy_t in ((0, 0), (86, 0), (0, 74), (86, 74)):
        td.rectangle([cx_t, cy_t, cx_t + 9, cy_t + 9], fill=rgba((106, 114, 136)), outline=rgba(OUTL))
        td.rectangle([cx_t + 2, cy_t + 2, cx_t + 7, cy_t + 7], fill=rgba((136, 144, 168)))
    # Cool arcane flagstone floor interior (x=8..87, y=20..75)
    td.rectangle([8, 20, 87, 75], fill=rgba((116, 118, 134)), outline=rgba((52, 54, 68)))
    for fy_t in range(26, 74, 8):
        td.line([(9, fy_t), (86, fy_t)], fill=rgba((94, 96, 112)))
    for fx_t in range(18, 86, 12):
        td.line([(fx_t, 21), (fx_t, 74)], fill=rgba((94, 96, 112)))
    # North interior recessed masonry wall (y=8..20)
    td.rectangle([8, 8, 87, 20], fill=rgba((64, 68, 86)), outline=rgba((42, 44, 58)))
    td.line([(9, 14), (86, 14)], fill=rgba((48, 50, 66)))
    # Arched southern doorway (x=38..58, y=74..83)
    td.rectangle([38, 74, 58, 83], fill=rgba((116, 118, 134)))
    td.rectangle([37, 74, 38, 83], fill=rgba(OUTL))
    td.rectangle([58, 74, 59, 83], fill=rgba(OUTL))
    # Glowing inlaid Arcane Rune Circle in center of tower floor
    td.ellipse([33, 38, 63, 62], outline=rgba((158, 112, 236)), width=2)
    td.ellipse([38, 42, 58, 58], outline=rgba((246, 204, 88)), width=1)
    td.polygon([(48, 40), (57, 50), (48, 60), (39, 50)], outline=rgba((188, 148, 248)))
    td.ellipse([46, 48, 50, 52], fill=rgba((146, 228, 255)))
    # Furnishings: Indigo Wizard Bed (west), Arcane Bookshelves (north), Alchemy & Crystal Workbench (east)
    c = place(c, bed((86, 58, 128), w=20, h=28), 10, 24)
    c = place(c, ps.load_oga_exp1_prop('banner_blue'), 12, 4, shadow=False)
    c = place(c, bookshelf(24, 16), 34, 4)
    c = place(c, bookshelf(24, 16), 60, 4)
    c = place(c, table(22, 14, [('potion', 3, 2), ('scroll', 12, 3)]), 64, 28)
    c = place(c, ps.load_oga_exp1_prop('flask_round'), 64, 21, shadow=False)
    # Glowing arcane crystal orb on the workbench
    td = ImageDraw.Draw(c)
    td.ellipse([72, 25, 78, 31], fill=rgba((142, 224, 255)), outline=rgba((54, 42, 96)))
    td.point((74, 27), fill=rgba((248, 252, 255)))
    c = place(c, stool(8, 5), 71, 44)
    c = place(c, chest(14, 10), 12, 56)
    c = place(c, barrel(10, 12), 72, 56)
    c.save(os.path.join(OUT, 'house_mage_tower.png'))

    # 24. Henrik's Cobbler Workshop (92x76 relocated to (634, 730))
    c = cabin(92, 76, 34)
    c = place(c, rug(28, 18, (112, 72, 48), (168, 116, 74)), 32, 40, shadow=False)
    c = place(c, bed((146, 86, 56)), 10, 22)
    c = place(c, wardrobe(22, 24), 34, 5)
    c = place(c, table(24, 12, [('lantern', 4, 2), ('mug', 15, 3)]), 58, 24)
    c = place(c, stool(8, 5), 66, 38)
    c = place(c, chest(14, 10), 66, 52)
    c = place(c, crate(), 12, 50)
    c.save(os.path.join(OUT, 'house_cobbler.png'))

    # 25. Vera's Chronicler Cottage (88x76 at (800, 730))
    c = cabin(88, 76, 32)
    c = place(c, oga_prop('rug_crimson'), 20, 34, shadow=False)
    c = place(c, bed((158, 60, 66)), 10, 22)
    c = place(c, oga_prop('bookshelf'), 34, 2)
    c = place(c, ps.load_oga_exp1_prop('banner_red'), 60, 4, shadow=False)
    c = place(c, table(22, 12, [('scroll', 4, 3), ('candle', 15, -1)]), 56, 24)
    c = place(c, ps.load_oga_exp1_prop('book_open'), 58, 22, shadow=False)
    c = place(c, oga_prop('chair_up'), 61, 36)
    c = place(c, ps.load_oga_exp1_prop('plant_fern'), 62, 42)
    c.save(os.path.join(OUT, 'house_chronicler.png'))

    # 26. Bryn's Lavender Cottage (88x76 at (1420, 456))
    c = cabin(88, 76, 32)
    c = place(c, rug(28, 16, (108, 78, 146), (168, 134, 206), oval=True), 30, 38, shadow=False)
    c = place(c, bed((148, 108, 186)), 10, 22)
    c = place(c, hearth(18, 24), 34, 4)
    c = place(c, table(22, 12, [('candle', 4, -1), ('mug', 13, 3)]), 56, 24)
    c = place(c, ps.load_oga_exp1_prop('cup_tea'), 63, 22, shadow=False)
    c = place(c, stool(8, 5), 62, 38)
    c = place(c, ps.load_oga_exp1_prop('plant_flowers'), 60, 42)
    c.save(os.path.join(OUT, 'house_lavender.png'))

    # 27. Village One-Room Schoolhouse (100x80 at (154, 442)): Chalkboard, teacher lectern, 4 student desks & corner stove
    c = cabin(100, 80, 38)
    c = place(c, rug(48, 22, (62, 108, 86), (214, 184, 114)), 26, 36, shadow=False)
    cd = ImageDraw.Draw(c)
    # Framed slate chalkboard on back wall (x: 34..68, y: 4..18) with chalk scribbles & tray
    cd.rectangle([34, 4, 68, 17], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    cd.rectangle([36, 6, 66, 15], fill=rgba((38, 52, 48)))
    # Tiny chalk letters, sum & star doodle on the chalkboard
    for cx_ch, cy_ch in ((39, 8), (40, 8), (42, 8), (44, 8), (45, 8), (39, 10), (41, 10), (43, 10),
                        (49, 8), (50, 9), (51, 8), (53, 9), (55, 8), (56, 8), (59, 9), (60, 8), (61, 9), (60, 10)):
        cd.point((cx_ch, cy_ch), fill=rgba((238, 240, 232)))
    # Wooden chalk ledge with white chalk stick & felt eraser
    cd.rectangle([35, 16, 67, 18], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    cd.rectangle([40, 16, 44, 17], fill=rgba((246, 246, 240)))
    cd.rectangle([58, 15, 62, 17], fill=rgba((184, 92, 74)))
    # Corner stove/hearth (left back) & bookshelf (right back)
    c = place(c, hearth(16, 22), 10, 4)
    c = place(c, bookshelf(20, 16), 72, 4)
    # Teacher's oak lectern/desk (center-front of chalkboard) with open book & red apple
    c = place(c, table(24, 10, [('scroll', 4, 2), ('apples', 16, 2)]), 38, 22)
    # 4 Student Wooden Desks + Benches (2x2 neat classroom rows for Toby, Pippa, Milo & Nora!)
    for dx_s, dy_s in ((18, 37), (60, 37), (18, 52), (60, 52)):
        # Desk top with inkpot & miniature slate
        desk, dd = spr(22, 10)
        dd.rectangle([0, 1, 21, 7], fill=rgba(WOOD['l']), outline=rgba(OUTL))
        dd.line([(1, 2), (20, 2)], fill=rgba(WOOD['hl']))
        dd.rectangle([2, 7, 4, 9], fill=rgba(WOOD['d']), outline=rgba(OUTL))
        dd.rectangle([17, 7, 19, 9], fill=rgba(WOOD['d']), outline=rgba(OUTL))
        # Mini slate & inkwell on desk
        dd.rectangle([4, 3, 10, 6], fill=rgba((52, 64, 68)), outline=rgba(WOOD['d']))
        dd.line([(5, 4), (9, 4)], fill=rgba((224, 228, 220)))
        dd.rectangle([15, 3, 17, 5], fill=rgba((38, 46, 64)))
        c = place(c, desk, dx_s, dy_s)
        # Student bench tucked right behind desk
        bench, bd = spr(18, 5)
        bd.rectangle([0, 0, 17, 3], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        bd.line([(1, 1), (16, 1)], fill=rgba(WOOD['hl']))
        c = place(c, bench, dx_s + 2, dy_s + 9, shadow=False)
    c.save(os.path.join(OUT, 'house_schoolhouse.png'))


# --------------------------------------------------------------------------
# Tavern (212x100 at (230, 74)) - Open-roof village tavern with hearth, ale bar & 3 feast tables (18 stools)
# --------------------------------------------------------------------------
def build_tavern():
    c = cabin(212, 100, 94)
    # Turn the left wall (x=0..7) into the right half of the single shared 8px partition wall with Innkeeper's Quarters
    cd = ImageDraw.Draw(c)
    for fy in range(BACK, 100 - FRONT, 6):
        rh = min(6, 100 - FRONT - fy)
        cd.rectangle([4, fy, 7, fy + rh - 1], fill=rgba(FLOOR[0]))
        cd.line([(4, fy), (7, fy)], fill=rgba(FLOOR_HL))
        cd.line([(4, fy + rh - 1), (7, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
    for y0, y1 in ((0, 41), (70, 99)):
        cd.rectangle([0, y0, 3, y1], fill=rgba(LOG['b']))
        cd.line([(2, y0), (2, y1)], fill=rgba(LOG['d']))
        cd.line([(3, y0), (3, y1)], fill=rgba(LOG['o']))
    for ty in range(42, 70, 6):
        th = min(6, 70 - ty)
        cd.rectangle([0, ty, 7, ty + th - 1], fill=rgba(FLOOR[0]))
        cd.line([(0, ty), (7, ty)], fill=rgba(FLOOR_HL))
        cd.line([(0, ty + th - 1), (7, ty + th - 1)], fill=rgba(FLOOR_SEAM))
    for jy in (40, 70):
        cd.rectangle([0, jy, 4, jy + 2], fill=rgba(LOG['l']))
        cd.line([(0, jy), (4, jy)], fill=rgba(LOG['o']))
        cd.line([(0, jy + 2), (4, jy + 2)], fill=rgba(LOG['o']))
    # Ornate crimson & emerald woven carpets beneath the tavern feast tables
    c = place(c, oga_prop('rug_emerald'), 12, 43, shadow=False)
    c = place(c, oga_prop('rug_crimson'), 82, 41, shadow=False)
    c = place(c, oga_prop('rug_emerald'), 150, 43, shadow=False)
    # Stone hearth on back-left wall + trophy wall weapons & torches
    c = place(c, hearth(18, 24), 14, 4)
    c = place(c, oga_prop('torch_wall'), 38, 7, shadow=False)
    c = place(c, ps.load_oga_exp1_prop('banner_red'), 122, 4, shadow=False)
    c = place(c, oga_prop('wall_sword'), 140, 7, shadow=False)
    c = place(c, oga_prop('wall_axe'), 164, 6, shadow=False)
    c = place(c, oga_prop('torch_wall'), 180, 7, shadow=False)
    # Ale barrels and leather-bound bottle/book shelf behind the bar counter on north wall
    c = place(c, barrel(10, 12), 50, 6)
    c = place(c, barrel(10, 12), 66, 6)
    c = place(c, barrel(10, 12), 82, 6)
    c = place(c, oga_prop('bookshelf'), 102, 1)
    c = place(c, barrel(10, 12), 188, 6)
    c = place(c, barrel(10, 12), 188, 22)
    # Barkeep bar counter (96x9) with mugs, wine bottles, stacked plates & lantern
    bar_im = table(96, 9, [('mug', 10, 2), ('mug', 32, 2), ('lantern', 50, 1), ('mug', 76, 2)])
    c = place(c, bar_im, 48, 23)
    c = place(c, ps.load_oga_exp1_prop('bottle_red'), 67, 13, shadow=False)
    c = place(c, ps.load_oga_exp1_prop('bottle_green'), 75, 13, shadow=False)
    c = place(c, ps.load_oga_exp1_prop('plate_stack'), 124, 18, shadow=False)
    # West communal feast table (48x14) + 6 stools (3 top, 3 bottom)
    t_west = table(48, 14, [('mug', 6, 3), ('bread', 18, 3), ('lantern', 29, 2), ('mug', 39, 4)])
    c = place(c, t_west, 12, 50)
    c = place(c, ps.load_oga_exp1_prop('bowl_stew'), 28, 50, shadow=False)
    for sx in (14, 32, 50):
        c = place(c, stool(8, 5), sx, 42)
        c = place(c, stool(8, 5), sx, 66)
    # Center communal feast table (48x14) + 6 stools (3 top, 3 bottom)
    t_center = table(48, 14, [('bread', 6, 3), ('lantern', 20, 2), ('mug', 32, 3), ('mug', 41, 4)])
    c = place(c, t_center, 82, 50)
    c = place(c, ps.load_oga_exp1_prop('bowl_porridge'), 112, 50, shadow=False)
    for sx in (84, 102, 120):
        c = place(c, stool(8, 5), sx, 42)
        c = place(c, stool(8, 5), sx, 66)
    # East communal feast table (48x14) + 6 stools (3 top, 3 bottom)
    t_east = table(48, 14, [('mug', 6, 4), ('lantern', 18, 2), ('bread', 28, 3), ('mug', 40, 3)])
    c = place(c, t_east, 150, 50)
    c = place(c, ps.load_oga_exp1_prop('plate_single'), 175, 50, shadow=False)
    c = place(c, ps.load_oga_exp1_prop('amphora'), 156, 20)
    for sx in (152, 170, 188):
        c = place(c, stool(8, 5), sx, 42)
        c = place(c, stool(8, 5), sx, 66)
    c.save(os.path.join(OUT, 'building_tavern.png'))


# --------------------------------------------------------------------------
# Barn / Farm Shed (80x80) - Open-roof cutaway matching the log cabins
# --------------------------------------------------------------------------
def hay_bale(w=14, h=10):
    im, d = spr(w, h)
    d.rectangle([1, 1, w - 2, h - 2], fill=rgba((218, 174, 68)))
    d.rectangle([1, 1, w - 2, 3], fill=rgba((244, 208, 98)))
    d.rectangle([1, h - 4, w - 2, h - 2], fill=rgba((172, 128, 44)))
    for tx in (4, w - 5):
        d.line([(tx, 1), (tx, h - 2)], fill=rgba((132, 86, 38)))
    for sx in range(2, w - 2, 3):
        d.point((sx, 2), fill=rgba((255, 232, 138)))
        d.point((sx, h - 3), fill=rgba((142, 98, 34)))
    return add_outline(im, OUTL)


def build_barn():
    w, h = 80, 80
    door_x, door_w = 28, 24
    RED = dict(o=(44, 16, 22), d=(96, 28, 32), b=(136, 42, 42), l=(168, 62, 54), hl=(196, 88, 70))
    im, d = spr(w, h)

    # Interior barn plank floor
    rnd = random.Random(777)
    fy = BACK
    row = 0
    while fy < h - FRONT:
        rh = 6
        seam_off = (row * 11) % 24
        x = SIDE - seam_off
        while x < w - SIDE:
            pw = rnd.choice((20, 24, 28))
            c = rnd.choice(FLOOR)
            rx0, rx1 = max(SIDE, x), min(w - SIDE - 1, x + pw - 1)
            if rx1 >= rx0:
                d.rectangle([rx0, fy, rx1, fy + rh - 1], fill=rgba(c))
                d.line([(rx0, fy), (rx1, fy)], fill=rgba(FLOOR_HL))
                if x + pw < w - SIDE:
                    d.line([(x + pw - 1, fy), (x + pw - 1, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
            x += pw
        d.line([(SIDE, fy + rh - 1), (w - SIDE - 1, fy + rh - 1)], fill=rgba(FLOOR_SEAM))
        fy += rh
        row += 1

    # Ambient occlusion under north and west barn walls
    arr = np.asarray(im).copy()
    arr[BACK:BACK + 4, SIDE:w - SIDE, :3] = (arr[BACK:BACK + 4, SIDE:w - SIDE, :3] * 0.72).astype(np.uint8)
    arr[BACK:h - FRONT, SIDE:SIDE + 3, :3] = (arr[BACK:h - FRONT, SIDE:SIDE + 3, :3] * 0.80).astype(np.uint8)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)

    # Back wall (barn-red painted timber planks)
    d.rectangle([0, 0, w - 1, 2], fill=rgba(RED['hl']))
    d.line([(0, 3), (w - 1, 3)], fill=rgba(RED['o']))
    for yy in range(4, BACK, 5):
        hh = min(5, BACK - yy)
        d.rectangle([0, yy, w - 1, yy + hh - 1], fill=rgba(RED['b']))
        d.line([(0, yy), (w - 1, yy)], fill=rgba(RED['hl']))
        if hh > 2:
            d.line([(0, yy + 1), (w - 1, yy + 1)], fill=rgba(RED['l']))
        if hh > 3:
            d.line([(0, yy + hh - 2), (w - 1, yy + hh - 2)], fill=rgba(RED['d']))
        d.line([(0, yy + hh - 1), (w - 1, yy + hh - 1)], fill=rgba(RED['o']))

    # Side walls (barn-red top caps)
    for x0 in (0, w - SIDE):
        d.rectangle([x0, 0, x0 + SIDE - 1, h - 1], fill=rgba(RED['b']))
        d.line([(x0 + 1, 0), (x0 + 1, h - 1)], fill=rgba(RED['hl']))
        d.line([(x0 + 2, 0), (x0 + 2, h - 1)], fill=rgba(RED['l']))
        d.line([(x0 + SIDE - 2, 0), (x0 + SIDE - 2, h - 1)], fill=rgba(RED['d']))
        d.line([(x0, 0), (x0, h - 1)], fill=rgba(RED['o']))
        d.line([(x0 + SIDE - 1, 0), (x0 + SIDE - 1, h - 1)], fill=rgba(RED['o']))

    # Front wall with wide open central barn doorway
    for x0, x1 in ((0, door_x - 1), (door_x + door_w, w - 1)):
        d.rectangle([x0, h - FRONT, x1, h - FRONT + 2], fill=rgba(RED['hl']))
        d.line([(x0, h - FRONT + 3), (x1, h - FRONT + 3)], fill=rgba(RED['o']))
        for yy in range(h - FRONT + 4, h, 3):
            hh = min(3, h - yy)
            d.rectangle([x0, yy, x1, yy + hh - 1], fill=rgba(RED['b']))
            d.line([(x0, yy), (x1, yy)], fill=rgba(RED['l']))
            d.line([(x0, yy + hh - 1), (x1, yy + hh - 1)], fill=rgba(RED['o']))

    # Open barn doorway threshold planks + sturdy white-oak timber jambs
    for ty in range(h - FRONT, h, 5):
        th = min(5, h - ty)
        d.rectangle([door_x + 2, ty, door_x + door_w - 3, ty + th - 1], fill=rgba(FLOOR[0]))
        d.line([(door_x + 2, ty), (door_x + door_w - 3, ty)], fill=rgba(FLOOR_HL))
        d.line([(door_x + 2, ty + th - 1), (door_x + door_w - 3, ty + th - 1)], fill=rgba(FLOOR_SEAM))
    for jx in (door_x, door_x + door_w - 3):
        d.rectangle([jx, h - FRONT - 1, jx + 2, h - 1], fill=rgba(END['b']), outline=rgba(RED['o']))

    # 4 corner timber posts
    for cx, cy in ((4, 4), (w - 5, 4), (4, h - 6), (w - 5, h - 6)):
        end_grain(d, cx, cy)

    # Scattered golden straw wisps on the barn floor
    for sx, sy in ((44, 38), (48, 40), (54, 36), (38, 44), (50, 46)):
        d.line([(sx, sy), (sx + 3, sy + 1)], fill=rgba((224, 184, 78)))

    # Interior props: Two farmhand beds on opposite sides of the back wall (Einar left, Thorfinn right)
    # with stacked hay bales in the center, and barrel & crate at bottom-right
    im = place(im, bed((156, 98, 52)), 9, 22)
    im = place(im, hay_bale(14, 10), 33, 22)
    im = place(im, hay_bale(14, 10), 33, 30)
    im = place(im, bed((124, 108, 72)), 52, 22)
    im = place(im, barrel(10, 12), 58, 52)
    im = place(im, crate(10, 10), 10, 54)
    im.save(os.path.join(OUT, 'building_red_barn.png'))


# --------------------------------------------------------------------------
# Small props: fountain, market stall, tent
# --------------------------------------------------------------------------
def build_props():
    # fountain 36x36 (hand-chiseled weathered mossy sandstone & 6-layer shimmering basin!)
    WSTONE = dict(o=(42, 34, 30), dd=(88, 74, 58), d=(118, 98, 76), b=(150, 128, 102), l=(182, 160, 130), hl=(216, 198, 168))
    FWAT = dict(deep=(22, 54, 72), mid=(38, 88, 108), sky=(88, 156, 174), foam=(204, 240, 236))
    im, d = spr(36, 36)
    # Stone plinth & outer carved drum with radial joint notches
    d.ellipse([1, 9, 34, 34], fill=rgba(WSTONE['dd']))
    d.ellipse([2, 8, 33, 32], fill=rgba(WSTONE['d']))
    d.ellipse([1, 6, 34, 30], fill=rgba(WSTONE['b']))
    d.arc([1, 6, 34, 30], 185, 340, fill=rgba(WSTONE['hl']), width=2)
    d.arc([2, 7, 33, 31], 20, 165, fill=rgba(WSTONE['dd']), width=1)
    # Coping stone seam ticks & subtle moss tufts on damp outer rim
    for deg in (30, 90, 150, 210, 270, 330):
        rad = math.radians(deg)
        d.line([(17 + int(13 * math.cos(rad)), 18 + int(10 * math.sin(rad))),
                (17 + int(16 * math.cos(rad)), 18 + int(12 * math.sin(rad)))], fill=rgba(WSTONE['dd']))
    for mx, my in ((5, 24), (6, 25), (29, 25), (14, 32)):
        d.point((mx, my), fill=rgba((58, 96, 46)))
        d.point((mx + 1, my), fill=rgba((86, 124, 56)))
    # Layered water basin: deep undercut north rim -> mid -> sky-light south mirror -> lapping glints
    d.ellipse([4, 9, 31, 27], fill=rgba(FWAT['deep']))
    d.ellipse([5, 11, 30, 26], fill=rgba(FWAT['mid']))
    d.ellipse([7, 15, 28, 25], fill=rgba(FWAT['sky']))
    # Dark reflected pedestal shadow in water
    d.ellipse([13, 18, 22, 23], fill=rgba(FWAT['deep']))
    # Sculpted central pedestal & tiered bowl
    d.rectangle([15, 8, 20, 20], fill=rgba(WSTONE['b']))
    d.rectangle([15, 8, 16, 20], fill=rgba(WSTONE['hl']))
    d.line([(20, 9), (20, 20)], fill=rgba(WSTONE['dd']))
    d.ellipse([11, 4, 24, 11], fill=rgba(WSTONE['l']), outline=rgba(WSTONE['dd']))
    d.arc([11, 4, 24, 11], 190, 340, fill=rgba(WSTONE['hl']))
    d.ellipse([13, 5, 22, 9], fill=rgba(FWAT['sky']))
    d.point((15, 6), fill=rgba(FWAT['foam']))
    for x_f, y_f in ((9, 18), (11, 22), (25, 19), (23, 23)):
        d.point((x_f, y_f), fill=rgba(FWAT['foam']))
    im = add_outline(im, WSTONE['o'])
    im.save(os.path.join(OUT, 'prop_fountain.png'))

    # 3 distinct market stalls (44x34 each: rich shaded awning overhang, weathered plank skirt & crisp wares)
    def make_market_stall(stripe_a, stripe_a_dark, stripe_b, stripe_b_dark, goods_kind):
        im, d = spr(44, 34)
        # Shaded rear stall interior recess & sturdy oak corner posts
        d.rectangle([5, 11, 38, 19], fill=rgba((46, 30, 26)))
        d.rectangle([4, 10, 6, 31], fill=rgba(WOOD['d']))
        d.line([(4, 10), (4, 31)], fill=rgba(WOOD['l']))
        d.rectangle([37, 10, 39, 31], fill=rgba(WOOD['d']))
        d.line([(39, 10), (39, 31)], fill=rgba(WOOD['o']))
        # Weathered plank skirt & beveled wooden counter
        d.rectangle([3, 19, 40, 32], fill=rgba(WOOD['b']))
        d.rectangle([3, 16, 40, 20], fill=rgba(WOOD['l']))
        d.line([(3, 16), (40, 16)], fill=rgba(WOOD['hl']))
        d.line([(3, 20), (40, 20)], fill=rgba(WOOD['o']))
        d.line([(4, 21), (39, 21)], fill=rgba(WOOD['d']))  # counter lip cast shadow!
        for xx in range(8, 40, 5):
            d.line([(xx, 21), (xx, 32)], fill=rgba(WOOD['d']))
            d.point((xx + 1, 23), fill=rgba(WOOD['l']))
        d.line([(3, 31), (40, 31)], fill=rgba(WOOD['d']))
        d.line([(3, 32), (40, 32)], fill=rgba(WOOD['o']))

        if goods_kind == 'produce':
            # Wicker berry & apple baskets + golden honey jars + mini pumpkin
            d.ellipse([6, 14, 13, 19], fill=rgba((158, 106, 56)), outline=rgba(WOOD['o']))
            for ax, ay, ac in ((7, 14, (214, 48, 44)), (10, 14, (232, 68, 52)), (8, 16, (124, 182, 58))):
                d.rectangle([ax, ay, ax + 2, ay + 2], fill=rgba(ac))
            for jx in (16, 21, 26):
                d.rectangle([jx, 13, jx + 3, 18], fill=rgba((240, 180, 48)), outline=rgba(OUTL))
                d.line([(jx + 1, 13), (jx + 2, 13)], fill=rgba(WOOD['d']))
                d.point((jx + 1, 15), fill=rgba((255, 244, 178)))
            d.ellipse([31, 13, 38, 19], fill=rgba((218, 98, 28)), outline=rgba(OUTL))
            d.point((33, 14), fill=rgba((248, 152, 52)))
            d.line([(34, 12), (34, 13)], fill=rgba((58, 122, 48)))
        elif goods_kind == 'bakery_fish':
            d.ellipse([5, 14, 13, 19], fill=rgba((212, 144, 62)), outline=rgba(WOOD['o']))
            d.line([(7, 15), (11, 15)], fill=rgba((248, 208, 128)))
            d.ellipse([14, 14, 21, 19], fill=rgba((240, 190, 68)), outline=rgba(WOOD['o']))
            d.line([(15, 15), (19, 15)], fill=rgba((255, 232, 138)))
            d.ellipse([23, 15, 38, 19], fill=rgba((58, 114, 52)), outline=rgba((30, 58, 32)))
            d.polygon([(25, 16), (34, 14), (37, 17), (31, 18)], fill=rgba((156, 194, 214)))
            d.line([(27, 15), (33, 15)], fill=rgba((218, 240, 252)))
            d.point((34, 15), fill=rgba((30, 30, 40)))
        else:
            d.rectangle([6, 13, 14, 18], fill=rgba((68, 104, 184)), outline=rgba(OUTL))
            d.line([(7, 14), (13, 14)], fill=rgba((132, 168, 236)))
            d.rectangle([15, 14, 22, 19], fill=rgba((184, 54, 76)), outline=rgba(OUTL))
            d.line([(16, 16), (21, 16)], fill=rgba((244, 204, 92)))
            for px_g, pc in ((25, (204, 108, 66)), (31, (76, 146, 168))):
                d.ellipse([px_g, 13, px_g + 4, 19], fill=rgba(pc), outline=rgba(OUTL))
                d.point((px_g + 1, 15), fill=rgba(shade(pc, 1.3)))

        # Awning valance drop shadow cast across rear goods
        d.line([(3, 14), (40, 14)], fill=rgba((32, 20, 20)))

        # Pitched striped canvas awning with folded fabric ribs, ridge highlight & scalloped valance
        for i in range(7):
            sx = 1 + i * 6
            even = (i % 2 == 0)
            top = stripe_a if even else stripe_b
            dark = stripe_a_dark if even else stripe_b_dark
            d.rectangle([sx, 1, sx + 5, 8], fill=rgba(top))
            d.line([(sx, 1), (sx + 5, 1)], fill=rgba(shade(top, 1.18)))
            d.line([(sx, 2), (sx + 5, 2)], fill=rgba(shade(top, 1.08)))
            d.line([(sx + 5, 1), (sx + 5, 8)], fill=rgba(shade(top, 0.88)))
            d.rectangle([sx, 9, sx + 5, 11], fill=rgba(dark))
            d.ellipse([sx, 9, sx + 5, 14], fill=rgba(dark))
            d.line([(sx + 1, 9), (sx + 4, 9)], fill=rgba(top))
        return add_outline(im, OUTL)

    make_market_stall((212, 60, 60), (160, 40, 46), (244, 238, 228), (206, 196, 188), 'produce').save(
        os.path.join(OUT, 'prop_market_stall.png')
    )
    make_market_stall((58, 108, 184), (38, 74, 134), (244, 238, 228), (206, 196, 188), 'bakery_fish').save(
        os.path.join(OUT, 'prop_market_stall_blue.png')
    )
    make_market_stall((58, 138, 76), (38, 96, 52), (242, 202, 86), (188, 146, 52), 'crafts').save(
        os.path.join(OUT, 'prop_market_stall_green.png')
    )

    # tent 48x40
    im, d = spr(48, 40)
    d.polygon([(24, 3), (3, 36), (24, 36)], fill=rgba((226, 204, 164)))
    d.polygon([(24, 3), (45, 36), (24, 36)], fill=rgba((184, 156, 118)))
    d.line([(24, 3), (3, 36)], fill=rgba((244, 228, 192)))
    for k in range(1, 4):
        y = 3 + k * 8
        d.line([(24 - k * 5, y), (24, y)], fill=rgba((204, 180, 140)))
        d.line([(24, y), (24 + k * 5, y)], fill=rgba((160, 132, 98)))
    d.polygon([(24, 16), (16, 36), (32, 36)], fill=rgba((70, 50, 40)))
    d.polygon([(24, 16), (19, 36), (24, 36)], fill=rgba((48, 34, 30)))
    d.line([(24, 0), (24, 4)], fill=rgba(WOOD['d']), width=2)
    d.line([(3, 36), (0, 38)], fill=rgba((150, 130, 100)))
    d.line([(45, 36), (47, 38)], fill=rgba((150, 130, 100)))
    im = add_outline(im, (70, 54, 40))
    im.save(os.path.join(OUT, 'prop_tent.png'))


# --------------------------------------------------------------------------
# Ground + canopy
# --------------------------------------------------------------------------
BUILDINGS = {  # centre, size  (must match main.tscn)
    'c1': ((84, 74), (80, 100)),
    'tavern': ((230, 74), (212, 100)),
    'c_west': ((88, 226), (88, 76)),
    'stall': ((180, 152), (44, 34)),
    'stall_ne': ((312, 152), (44, 34)),
    'stall_sw': ((180, 248), (44, 34)),
    'fountain': ((248, 201), (36, 36)),
    'c3': ((430, 168), (92, 76)),
    'c_bakery': ((390, 502), (96, 76)),
    'c_carpenter': ((800, 168), (96, 76)),
    'c_lodge': ((996, 383), (124, 88)),
    'c_apiary': ((1060, 168), (88, 76)),
    'c_cartographer': ((1260, 168), (96, 76)),
    'c_carver': ((1150, 389), (92, 76)),
    'c_merchant': ((686, 502), (92, 76)),
    'c_craftsman': ((420, 600), (92, 76)),
    'c_bard': ((640, 600), (88, 76)),
    'c_farmhouse': ((892, 598), (112, 80)),
    'c_otter': ((570, 168), (104, 76)),
    'c_halvar_fenn': ((910, 730), (104, 76)),
    'c_orchard': ((1160, 584), (80, 80)),
    'c_potter': ((1340, 560), (92, 76)),
    'c_shepherd': ((200, 600), (88, 76)),
    'c_livestock_barn': ((158, 730), (100, 80)),
    'c_poultry_coop': ((832, 274), (58, 44)),
    'c_windmill': ((1020, 730), (92, 76)),
    'c_cobbler': ((634, 730), (92, 76)),
    'c_mage_tower': ((1340, 696), (96, 84)),
    'c_chronicler': ((800, 730), (88, 76)),
    'c_outskirt_stables': ((1424, 326), (128, 80)),
    'c2': ((1316, 326), (88, 80)),
    'c_forge': ((342, 376), (92, 80)),
    'barn': ((446, 376), (80, 80)),
    'c4': ((1420, 168), (104, 82)),
    'c_weaver': ((842, 386), (104, 82)),
    'c_schoolhouse': ((200, 386), (100, 80)),
}

BFILE_MAP = {
    'c1': 'house_cabin_top_left.png',
    'tavern': 'building_tavern.png',
    'c_west': 'house_cabin_west.png',
    'stall': 'prop_market_stall.png',
    'stall_ne': 'prop_market_stall_blue.png',
    'stall_sw': 'prop_market_stall_green.png',
    'fountain': 'prop_fountain.png',
    'c3': 'house_cabin_center.png',
    'c_bakery': 'house_bakery.png',
    'c_carpenter': 'house_carpenter.png',
    'c_lodge': 'house_lodge.png',
    'c_apiary': 'house_apiary.png',
    'c_cartographer': 'house_cartographer.png',
    'c_carver': 'house_carver.png',
    'c_merchant': 'house_merchant.png',
    'c_craftsman': 'house_craftsman.png',
    'c_bard': 'house_bard.png',
    'c_farmhouse': 'house_farmhouse.png',
    'c_otter': 'house_otter.png',
    'c_halvar_fenn': 'house_halvar_fenn.png',
    'c_orchard': 'building_red_barn.png',
    'c_potter': 'house_potter.png',
    'c_shepherd': 'house_shepherd.png',
    'c_livestock_barn': 'house_livestock_barn.png',
    'c_poultry_coop': 'house_poultry_coop.png',
    'c_windmill': 'house_windmill.png',
    'c_cobbler': 'house_cobbler.png',
    'c_mage_tower': 'house_mage_tower.png',
    'c_chronicler': 'house_chronicler.png',
    'c_outskirt_stables': 'house_outskirt_stables.png',
    'c2': 'house_cabin_bot_left.png',
    'c_forge': 'house_forge.png',
    'barn': 'building_red_barn.png',
    'c4': 'house_cabin_right.png',
    'c_weaver': 'house_weaver.png',
    'c_schoolhouse': 'house_schoolhouse.png',
}


def build_ground_and_canopy(theme_name='glade', suffix='', depth=None):
    th = STYLE_THEMES[theme_name]
    P = th['path']
    WCOL = th['water']
    # ---- organic stepped pixel-art turf with forest-edge shadow pools ----
    n1 = value_noise(W, H, 68, 11)
    n2 = value_noise(W, H, 24, 23)
    n3 = value_noise(W, H, 9, 37)
    n = 0.56 * n1 + 0.30 * n2 + 0.14 * n3

    yy_g, xx_g = np.mgrid[0:H, 0:W]
    edge_left = np.clip((xx_g - 16) / 68.0, 0.0, 1.0)
    edge_right = np.clip((W - 18 - xx_g) / 68.0, 0.0, 1.0)
    edge_bot = np.clip((H - 28 - yy_g) / 76.0, 0.0, 1.0)
    edge_tr = np.where(xx_g > 820, np.clip((yy_g - 42) / 76.0, 0.0, 1.0), 1.0)
    forest_light = np.minimum(np.minimum(edge_left, edge_right), np.minimum(edge_bot, edge_tr))

    rng = np.random.default_rng(17)
    tuft_noise = value_noise(W, H, 3, 71)
    fcols = [(236, 232, 206), (236, 198, 86), (118, 152, 208), (218, 134, 146)]
    g, _idx = ps.build_stepped_turf(
        W, H, n, forest_light, th['grass_ramp'], tuft_noise, th['forest_vignette'],
        th['grass_blade_dark'], th['grass_blade_mid'], th['grass_blade_hi'],
        fcols, rng, clump_count=950, flower_count=180, flower_y_min=126,
    )

    ground = Image.fromarray(g).convert('RGBA')
    d = ImageDraw.Draw(ground)

    # ---- dirt paths (logical, walkable street network; zero roads through buildings or unbridged water) ----
    roads = [
        # 1. North-West Terrace connecting Innkeeper Quarters (84, 122) & Tavern (230, 122) directly into Fountain Plaza
        ((84, 122), (84, 140)),
        ((84, 140), (230, 140)),
        ((230, 122), (230, 152)),
        # 2. South Plaza Link & Herbalist Lane (y=282) + Campfire Clearing spur (136, 290)
        ((230, 254), (230, 282)),
        ((88, 262), (88, 282)),
        ((88, 282), (272, 282)),
        ((136, 282), (136, 290)),
        # 3. Central Lakeside Avenue (y=222) & doorsteps for Center (430), Bakery (566), Pier (701), Carpenter & Shipyard (800, 880)
        ((272, 222), (1420, 222)),
        ((430, 204), (430, 222)),
        ((566, 204), (566, 222)),
        ((701, 222), (701, 128)),
        ((800, 204), (800, 222)),
        ((880, 202), (880, 222)),
        # 4. East Lakeside doorsteps: Apiary Cottage (1060), Apiary Gate (1146), Cartographer (1260), Chopping Yard (1350), Lumberjack (1420)
        ((1060, 204), (1060, 222)),
        ((1146, 198), (1146, 222)),
        ((1260, 204), (1260, 222)),
        ((1350, 184), (1350, 222)),
        ((1420, 207), (1420, 222)),
        # 5. Primary North-South Avenues: Mid-West (x=272), East (x=762), Garden Lane (x=966), Far-East (x=1260)
        ((272, 222), (272, 660)),
        ((762, 222), (762, 660)),
        ((966, 442), (966, 660)),
        ((1260, 222), (1260, 784)),
        # 6. Outdoor Blacksmith Forge Yard spur off Mid-West Avenue
        ((272, 316), (306, 316)),
        # 7. South Avenue (y=442) & doorsteps for Forge (342), Barn (446), Farm Gates (542, 628), Weaver (842), Town Hall (996), Carver (1150)
        ((272, 442), (1260, 442)),
        ((342, 414), (342, 442)),
        ((446, 414), (446, 442)),
        ((542, 414), (542, 442)),
        ((628, 414), (628, 442)),
        ((842, 425), (842, 442)),
        ((996, 425), (996, 442)),
        ((1150, 425), (1150, 442)),
        # 8. East Outskirt Highway (y=372) past Scout Cabin (1316), Grand Stables (1424) & Paddock Gate spur (x=1352)
        ((1260, 372), (1536, 372)),
        ((1316, 364), (1316, 372)),
        ((1424, 364), (1424, 372)),
        ((1260, 256), (1364, 256)),
        # 9. Lavender Meadow & Berry Orchard Gate Spurs off Garden Lane (x=966)
        ((946, 510), (966, 510)),
        ((966, 510), (986, 510)),
        ((1056, 546), (1056, 566)),
        # 10. South Meadow Lane (y=660 west of Garden Lane x=966) & Orchard Lane (y=632 east of x=966, clear above the Monumental Windmill!)
        ((200, 660), (966, 660)),
        ((966, 632), (1260, 632)),
        ((200, 636), (200, 660)),
        ((420, 636), (420, 660)),
        ((640, 636), (640, 660)),
        ((720, 622), (720, 660)),
        ((800, 660), (800, 678)),
        ((892, 636), (892, 660)),
        # Otter Family Creekside Lane connecting (390, 540) to West Avenue (272, 552)
        ((390, 540), (390, 552)),
        ((272, 552), (390, 552)),
        ((1160, 622), (1160, 632)),
        ((1260, 608), (1340, 608)),
        ((1340, 596), (1340, 608)),
        # 11. South-West Shepherd's Lane (x=224) serving Livestock Barn (158, 730) & Pasture West Gate (248, 730)
        ((224, 660), (224, 778)),
        ((160, 778), (224, 778)),
        ((160, 766), (160, 778)),
        ((206, 730), (252, 730)),
        # 11b. Ingrid's relocated Merchant Cottage doorstep lane above Soren's stage ((686, 502) -> Central Ave x=760)
        ((686, 538), (686, 550)),
        ((686, 550), (760, 550)),
        # 12. South-East Bottom Avenue (y=784) east of Creek serving Lamplighter (640), Chronicler (800), Windmill Cottage (1020), Grand Windmill (1136), Cobbler (1340)
        ((720, 660), (720, 784)),
        ((640, 784), (1260, 784)),
        ((640, 766), (640, 784)),
        ((800, 766), (800, 784)),
        ((910, 766), (910, 784)),
        ((1020, 766), (1020, 784)),
        ((1136, 760), (1136, 784)),
        ((1260, 748), (1340, 748)),
        ((1340, 736), (1340, 748)),
        # 13. Village Schoolhouse Lane (connects Schoolhouse door at (200, 426) to West Avenue (272, 442), clear above sheep grazing meadow y>=464)
        ((200, 426), (200, 442)),
        ((200, 442), (272, 442)),
        # 14. South Forest Trail beside the River / South Pond leading to Imladris Glade (Elven Village)
        ((640, 784), (618, 804)),
        ((618, 804), (616, 864)),
        # 15. West Highland Road extending South Meadow Lane (y=660) west to Duskhollow Village (clear between Merchant & Shepherd!)
        ((0, 660), (200, 660)),
    ]
    pm = Image.new('L', (W, H), 0)
    pd = ImageDraw.Draw(pm)
    for (x1, y1), (x2, y2) in roads:
        pd.line([(x1, y1), (x2, y2)], fill=255, width=19)
        for x, y in ((x1, y1), (x2, y2)):
            pd.ellipse([x - 9, y - 9, x + 9, y + 9], fill=255)
    # organic edge: blur + noise threshold -> handcrafted dirt trail with worn center & inset flagstones
    pmb = np.asarray(pm.filter(ImageFilter.GaussianBlur(2.0)), np.float32) / 255.0
    edge_noise = value_noise(W, H, 5, 9)
    path = (pmb + (edge_noise - 0.5) * 0.34) > 0.50
    arr = np.asarray(ground).copy()
    ps.paint_crafted_dirt_road(
        arr, path, P, th['grass_blade_dark'], th['grass_blade_mid'], th['grass_blade_hi'],
        th['stone'], rng, cobble_count=260,
    )
    ground = Image.fromarray(arr)
    d = ImageDraw.Draw(ground)

    # ---- warm hand-chiseled sandstone & mossy flagstone market plaza ----
    px0, py0, px1, py1 = 152, 142, 344, 266
    srnd = random.Random(3)
    paver_tones = (
        (178, 142, 102), (168, 132, 94), (186, 150, 108),
        (162, 126, 88), (174, 138, 98),
    )
    ps.draw_crafted_plaza(
        ground, px0, py0, px1, py1, paver_tones,
        mortar_col=(98, 72, 50), moss_cols=th['moss'],
        blade_cols=(th['grass_blade_dark'], th['grass_blade_mid'], th['grass_blade_hi']),
        center_xy=(248, 204), center_r=20, warm_glow=False, seed=3,
    )
    d = ImageDraw.Draw(ground)

    # ---- authentic farm plots (lush crops & billowing golden wheat) -------
    def draw_soil_bed(x0, y0, x1, y1):
        # 1. Soft dark loam foundation
        d.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], radius=3, fill=rgba((42, 22, 16)))
        d.rectangle([x0, y0, x1, y1], fill=rgba((70, 38, 26)))

        # 2. Rich undulating horizontal furrows
        for yy in range(y0 + 2, y1 - 2, 8):
            d.line([(x0 + 1, yy + 5), (x1 - 1, yy + 5)], fill=rgba((42, 22, 16)))
            d.rectangle([x0 + 1, yy + 1, x1 - 1, yy + 4], fill=rgba((92, 52, 34)))
            d.line([(x0 + 2, yy + 1), (x1 - 2, yy + 1)], fill=rgba((118, 68, 44)))
            for xx in range(x0 + 2, x1 - 2):
                r = srnd.random()
                if r < 0.10:
                    d.point((xx, yy + 2), fill=rgba((140, 84, 54)))
                elif r < 0.18:
                    d.point((xx, yy + 3), fill=rgba((118, 68, 44)))
                elif r < 0.25:
                    d.point((xx, yy + 4), fill=rgba((42, 22, 16)))

        # 3. Weathered rustic timber boundary beams
        d.line([(x0 - 1, y0 - 1), (x1 + 1, y0 - 1)], fill=rgba((112, 64, 42)), width=2)
        d.line([(x0, y0 - 2), (x1, y0 - 2)], fill=rgba((156, 96, 62)))
        d.line([(x0, y0), (x1, y0)], fill=rgba((54, 28, 22)))
        d.line([(x0 - 1, y0), (x0 - 1, y1)], fill=rgba((96, 54, 36)), width=2)
        d.line([(x1 + 1, y0), (x1 + 1, y1)], fill=rgba((76, 42, 28)), width=2)
        d.line([(x0 - 1, y1 + 1), (x1 + 1, y1 + 1)], fill=rgba((84, 46, 32)), width=2)
        d.line([(x0, y1), (x1, y1)], fill=rgba((124, 74, 48)))
        d.line([(x0 - 2, y1 + 2), (x1 + 2, y1 + 2)], fill=rgba((40, 20, 16), 200))

        # Corner posts
        for px, py in [(x0 - 1, y0 - 1), (x1 + 1, y0 - 1), (x0 - 1, y1 + 1), (x1 + 1, y1 + 1)]:
            d.rectangle([px - 1, py - 2, px + 1, py + 2], fill=rgba((108, 62, 40)))
            d.point((px, py - 2), fill=rgba((168, 112, 74)))
            d.point((px - 1, py + 3), fill=rgba((36, 18, 14)))
            d.point((px + 1, py + 3), fill=rgba((36, 18, 14)))

        # Encroaching grass blades
        for gx, gy in [(x0 - 2, y0 + 12), (x0 - 2, y1 - 10), (x1 + 2, y0 + 18), (x1 + 2, y1 - 14), (x0 + 20, y0 - 3), (x1 - 24, y1 + 3)]:
            d.point((gx, gy), fill=rgba((66, 136, 56)))
            d.point((gx, gy - 1), fill=rgba((102, 172, 70)))

    # West Plot: Lush Market Garden (x: 508..576, y: 336..416) — CraftPix Farm Plants!
    draw_soil_bed(508, 336, 576, 416)

    p_pump_r = ca.get_plant("pumpkin_ripe", on_grass=False, scale=0.72)
    p_pump_y = ca.get_plant("pumpkin_young", on_grass=False, scale=0.72)
    p_caul   = ca.get_plant("cauliflower_ripe", on_grass=False, scale=0.68)
    p_cabb   = ca.get_plant("cabbage_leafy", on_grass=False, scale=0.68)
    p_chili  = ca.get_plant("chili_ripe", on_grass=False, scale=0.68)
    p_carr   = ca.get_plant("carrot_ripe", on_grass=False, scale=0.78)
    p_radi   = ca.get_plant("radish_ripe", on_grass=False, scale=0.78)

    # Row 1: Ripe Pumpkins
    for i, px in enumerate((519, 535, 551, 566)):
        ca.paste_bottom_center(ground, p_pump_r if i != 2 else p_pump_y, px, 353)
    # Row 2: Cauliflowers & Cabbages
    for i, cx in enumerate((518, 534, 550, 565)):
        ca.paste_bottom_center(ground, p_caul if i % 2 == 0 else p_cabb, cx, 372)
    # Row 3: Staked Red Chili Peppers
    for i, bx in enumerate((518, 533, 549, 565)):
        ca.paste_bottom_center(ground, p_chili, bx, 392)
    # Row 4: Carrots & Radishes
    for i, rx in enumerate(range(515, 572, 11)):
        ca.paste_bottom_center(ground, p_carr if i % 2 == 0 else p_radi, rx, 413)
    d = ImageDraw.Draw(ground)

    # East Plot: Expanded Billowing Golden Wheat (x: 594..730, y: 264..416)
    draw_soil_bed(594, 264, 730, 416)

    for yy in range(267, 415, 4):
        row_idx = (yy - 267) // 4
        x_start = 598 + (2 if row_idx % 2 == 1 else 0)
        for wx in range(x_start, 726, 4):
            tilt = srnd.choice((-1, 0, 1))
            h_var = srnd.choice((0, 1, 2))
            d.point((wx, yy + 1), fill=rgba((42, 22, 16)))
            top_x = wx + tilt
            top_y = yy - 2 - h_var
            d.line([(wx, yy), (top_x, top_y + 1)], fill=rgba((154, 116, 38)))
            d.point((top_x - 1, top_y), fill=rgba((168, 108, 32)))
            d.point((top_x - 1, top_y - 1), fill=rgba((168, 108, 32)))
            d.point((top_x, top_y), fill=rgba((214, 156, 46)))
            d.point((top_x, top_y - 1), fill=rgba((214, 156, 46)))
            d.point((top_x, top_y - 2), fill=rgba((242, 196, 78)))
            d.point((top_x + 1, top_y), fill=rgba((214, 156, 46)))
            d.point((top_x + 1, top_y - 1), fill=rgba((242, 196, 78)))
            d.point((top_x, top_y - 3), fill=rgba((255, 234, 138)))
            if tilt <= 0:
                d.point((top_x - 1, top_y - 4), fill=rgba((255, 234, 138)))
            if tilt >= 0:
                d.point((top_x + 1, top_y - 4), fill=rgba((255, 234, 138)))

    # Wheat sheaves bundled near south entrance
    def draw_sheaf(bx, by):
        d.ellipse([bx - 4, by + 1, bx + 4, by + 4], fill=rgba((36, 18, 14), 200))
        d.polygon([(bx - 3, by - 6), (bx + 3, by - 6), (bx + 4, by + 1), (bx - 4, by + 1)], fill=rgba((214, 156, 46)))
        d.polygon([(bx - 2, by - 5), (bx + 2, by - 5), (bx + 3, by), (bx - 3, by)], fill=rgba((242, 196, 78)))
        d.line([(bx - 3, by - 2), (bx + 3, by - 2)], fill=rgba((96, 54, 32)))
        d.point((bx, by - 2), fill=rgba((162, 102, 58)))
        for ox, oy in [(-3, -7), (-1, -8), (1, -8), (3, -7)]:
            d.point((bx + ox, by + oy), fill=rgba((255, 234, 138)))

    draw_sheaf(602, 412)
    draw_sheaf(609, 413)
    # CraftPix grain sacks & harvest crates beside the wheat field south corner
    ca.paste_bottom_center(ground, ca.get_supply("sack_grain", scale=0.78), 722, 416)
    ca.paste_bottom_center(ground, ca.get_supply("crate_pumpkin", scale=0.68), 584, 416)
    d = ImageDraw.Draw(ground)

    # East Berry & Orchard Field (x: 986..1126, y: 476..544) east of Garden Lane (x=966) — CraftPix Crops!
    draw_soil_bed(986, 476, 1126, 544)
    p_grape = ca.get_plant("grape_ripe", on_grass=False, scale=0.66)
    p_bean  = ca.get_plant("bean_ripe", on_grass=False, scale=0.66)
    p_squa  = ca.get_plant("squash_ripe", on_grass=False, scale=0.72)
    p_pum2  = ca.get_plant("pumpkin_ripe", on_grass=False, scale=0.72)
    # Row 1: Ripe Grape Trellises
    for bx in range(998, 1120, 17):
        ca.paste_bottom_center(ground, p_grape, bx, 498)
    # Row 2: Climbing Bean & Chili Stakes
    for i, bx in enumerate(range(998, 1120, 17)):
        ca.paste_bottom_center(ground, p_bean if i % 2 == 0 else p_chili, bx, 520)
    # Row 3: Sunlit Orchard Squash & Pumpkins
    for i, bx in enumerate(range(999, 1120, 18)):
        ca.paste_bottom_center(ground, p_squa if i % 2 == 0 else p_pum2, bx, 541)
    ca.paste_bottom_center(ground, ca.get_supply("crate_berries", scale=0.68), 1134, 542)

    # East Sunlit Garden & Herb Field (x: 790..946, y: 476..544) west of Garden Lane (x=966) — CraftPix Crops!
    draw_soil_bed(790, 476, 946, 544)
    p_sunf  = ca.get_plant("sunflower_ripe", on_grass=False, scale=0.68)
    p_spin  = ca.get_plant("spinach_ripe", on_grass=False, scale=0.76)
    # Row 1: Golden Sunflowers
    for hx in range(802, 940, 17):
        ca.paste_bottom_center(ground, p_sunf, hx, 499)
    # Row 2: Cauliflowers & Leafy Spinach
    for i, hx in enumerate(range(802, 940, 17)):
        ca.paste_bottom_center(ground, p_caul if i % 2 == 0 else p_spin, hx, 521)
    # Row 3: Carrots & Radishes
    for i, hx in enumerate(range(800, 942, 13)):
        ca.paste_bottom_center(ground, p_carr if i % 2 == 0 else p_radi, hx, 542)
    ca.paste_bottom_center(ground, ca.get_supply("crate_cauliflower", scale=0.68), 954, 542)
    d = ImageDraw.Draw(ground)

    # ---- lake & creek (SpriteCook 6-layer water) ----------------------------
    lake = Image.new('L', (W, H), 0)
    ld = ImageDraw.Draw(lake)
    lx0, lx1 = 348, 826
    pts = [(lx0, -2)]
    for x in range(lx0, lx1 + 1, 2):
        corner = 0
        if x - lx0 < 26:
            tc = (26 - (x - lx0)) / 26.0
            corner = 26 * (1 - (1 - tc * tc) ** 0.5)
        if lx1 - x < 26:
            tc = (26 - (lx1 - x)) / 26.0
            corner = 26 * (1 - (1 - tc * tc) ** 0.5)
        yb = 123 + 2.4 * np.sin(x / 19.0) + 1.4 * np.sin(x / 7.3) - corner
        pts.append((x, int(yb)))
    pts.append((lx1, -2))
    ld.polygon(pts, fill=255)
    # Winding creek/river flowing south out of the Lake (497, 122) down to forest-edge South Pond (568, 825)
    river_pts = [
        (497, 118), (496, 172), (498, 232), (495, 300), (497, 375),
        (496, 450), (508, 515), (536, 570), (562, 622), (567, 685), (568, 755), (568, 816)
    ]
    for i_r in range(len(river_pts) - 1):
        ld.line([river_pts[i_r], river_pts[i_r + 1]], fill=255, width=16)
        rx_r, ry_r = river_pts[i_r]
        ld.ellipse([rx_r - 8, ry_r - 8, rx_r + 8, ry_r + 8], fill=255)
    ld.ellipse([538, 796, 598, 858], fill=255)  # South Pond (half-tucked into bottom forest)

    # Organic creeping waterline edge
    shore_jitter = value_noise(W, H, 5, 99)
    lake_blur = np.asarray(lake.filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255.0
    lm = (lake_blur + (shore_jitter - 0.5) * 0.34) > 0.48
    lm[0:10, lx0 + 4:lx1 - 4] = True

    wn = value_noise(W, H, 32, 33)
    wn_fine = value_noise(W, H, 8, 55)
    in_lake = lm & (yy_g < 128)
    sky_curve = 58 + 14 * np.sin((xx_g - 380) / 54.0) + (wn - 0.5) * 26
    wm_img_tmp = Image.fromarray((lm * 255).astype(np.uint8))
    b2 = np.asarray(erode(wm_img_tmp, 2)) > 0
    b3 = np.asarray(erode(wm_img_tmp, 3)) > 0
    b4 = np.asarray(erode(wm_img_tmp, 4)) > 0
    b6 = np.asarray(erode(wm_img_tmp, 6)) > 0
    b8 = np.asarray(erode(wm_img_tmp, 8)) > 0
    b10 = np.asarray(erode(wm_img_tmp, 10)) > 0
    b16 = np.asarray(erode(wm_img_tmp, 16)) > 0

    # Smooth bank-to-center creek channel + gentle longitudinal flow (keep sky-mirror sheen strictly on Lake & South Pond!)
    creek_cx_arr = np.interp(
        np.arange(H, dtype=np.float32),
        np.array([p[1] for p in river_pts], dtype=np.float32),
        np.array([p[0] for p in river_pts], dtype=np.float32),
    )[:, None]
    in_creek = lm & (yy_g >= 124) & (yy_g < 798)
    deep_mask = (b10 & (yy_g < 74 + (wn - 0.5) * 34)) | (b4 & in_creek & (wn < 0.72)) | (b6 & (yy_g >= 798))
    abyss_mask = (b16 & (yy_g < 44 + (wn - 0.5) * 24)) | (b8 & (yy_g > 798))
    sky_m1 = (in_lake & b4 & (yy_g > sky_curve) & (yy_g < 118)) | (lm & (yy_g > 816) & (yy_g < 852) & b3)
    sky_m2 = (in_lake & b6 & (yy_g > sky_curve + 14) & (yy_g < 112) & (xx_g > 395) & (xx_g < 790)) | (lm & (yy_g > 824) & (yy_g < 848) & b4)

    refl_trees = [
        (364, 58, 22, 34, (32, 54, 52)), (376, 86, 26, 20, (28, 52, 48)), (398, 98, 18, 14, (34, 62, 56)),
        (430, 14, 42, 24, (22, 46, 50)), (500, 10, 48, 28, (20, 44, 50)), (580, 12, 52, 26, (22, 48, 52)),
        (660, 10, 44, 22, (20, 44, 50)), (745, 16, 46, 26, (24, 50, 52)),
        (804, 44, 24, 34, (24, 48, 48)), (796, 84, 22, 22, (26, 52, 48)),
        # Bridge underside shadows on creek
        (498, 232, 12, 10, (22, 42, 46)), (496, 452, 12, 10, (22, 42, 46)), (566, 670, 12, 10, (22, 42, 46)),
    ]
    lily_pads = [
        (368, 96, 5, True), (382, 108, 6, False), (396, 98, 4, False), (412, 110, 5, True),
        (438, 102, 4, False), (620, 106, 5, False), (634, 98, 4, True),
        (782, 108, 6, True), (798, 98, 5, False), (808, 110, 4, False),
        (497, 316, 4, False), (528, 558, 4, True), (566, 738, 4, False),
        (556, 822, 5, True), (578, 834, 5, False), (566, 844, 4, False),
    ]
    glints = ((462, 74), (528, 66), (590, 82), (618, 54), (758, 76), (562, 832))
    skip_pier_rects = ((649, 41, 745, 87), (683, 85, 719, 130))

    arr, _wbands = ps.apply_six_layer_water(
        np.asarray(ground), lm, WCOL, wn, wn_fine,
        sky_mask_1=sky_m1, sky_mask_2=sky_m2,
        deep_mask=deep_mask, abyss_mask=abyss_mask,
        refl_blobs=refl_trees, pad_list=lily_pads, moss_cols=th['moss'],
        glints=glints, skip_refl_rects=skip_pier_rects,
    )
    arr = ps.paint_smooth_river_flow(arr, in_creek, creek_cx_arr, WCOL, wn, wn_fine)
    ground = Image.fromarray(arr)
    d = ImageDraw.Draw(ground)

    # ---- pier ---------------------------------------------------------------
    PX0, PX1, PY0, PY1 = 650, 744, 42, 86
    RX0, RX1, RY1 = 684, 718, 130
    plank = (152, 98, 60)
    # Pixel-shifted pier & piling reflections in water
    pier_refl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    prd = ImageDraw.Draw(pier_refl)
    for py_r in range(88, 113):
        shift = int(round(math.sin(py_r * 0.85) * 1.6))
        fade = max(0.0, 1.0 - (py_r - 88) / 26.0)
        al = int(155 * fade)
        if py_r < 103:
            prd.line([(652 + shift, py_r), (742 + shift, py_r)], fill=(38, 44, 52, al))
        for px_p in (652, 682, 711, 741):
            prd.line([(px_p + shift, py_r), (px_p + 2 + shift, py_r)], fill=(28, 34, 42, int(al * 1.15)))
    ground = Image.alpha_composite(ground, pier_refl)
    d = ImageDraw.Draw(ground)
    # posts in water (drawn before deck)
    for x in (PX0 + 1, PX0 + 31, PX1 - 34, PX1 - 4):
        d.rectangle([x, PY1 + 2, x + 3, PY1 + 9], fill=rgba(WOOD['d']))
        d.line([(x, PY1 + 2), (x, PY1 + 9)], fill=rgba(WOOD['b']))
        d.line([(x - 2, PY1 + 10), (x + 5, PY1 + 10)], fill=rgba(WCOL['foam']))
    for x in (RX0 + 1, RX1 - 4):
        d.line([(x - 2, RY1 - 6), (x + 5, RY1 - 6)], fill=rgba(WCOL['foam']))

    def deck(x0, y0, x1, y1):
        yy = y0
        k = 0
        while yy <= y1:
            d.rectangle([x0, yy, x1, yy + 3], fill=rgba(plank))
            d.line([(x0, yy), (x1, yy)], fill=rgba((186, 128, 80)))
            d.line([(x0, yy + 3), (x1, yy + 3)], fill=rgba((96, 58, 40)))
            for sx in range(x0 + 6 + (k * 9) % 20, x1, 20):
                d.line([(sx, yy), (sx, yy + 3)], fill=rgba((110, 66, 44)))
                d.point((sx + 2, yy + 1), fill=rgba((70, 40, 30)))
            yy += 4
            k += 1
    deck(PX0, PY0, PX1, PY1 - 3)
    deck(RX0, PY1 - 3, RX1, RY1 - 1)
    # front beam face of platform
    d.rectangle([PX0, PY1, RX0 - 1, PY1 + 2], fill=rgba(WOOD['d']))
    d.rectangle([RX1 + 1, PY1, PX1, PY1 + 2], fill=rgba(WOOD['d']))
    d.rectangle([PX0 - 1, PY0 - 1, PX1 + 1, PY1 + 2], outline=rgba(WOOD['o']))
    d.line([(RX0 - 1, PY1 + 3), (RX0 - 1, RY1)], fill=rgba(WOOD['o']))
    d.line([(RX1 + 1, PY1 + 3), (RX1 + 1, RY1)], fill=rgba(WOOD['o']))
    # railing posts with end-grain tops
    for x in range(PX0 + 2, PX1, 16):
        d.rectangle([x, PY0 - 6, x + 3, PY0 + 1], fill=rgba(WOOD['b']))
        d.rectangle([x, PY0 - 6, x + 3, PY0 - 4], fill=rgba(END['b']))
        d.point((x + 1, PY0 - 5), fill=rgba(END['l']))
    d.line([(PX0, PY0 - 3), (PX1, PY0 - 3)], fill=rgba(WOOD['l']))
    d.line([(PX0, PY0 - 2), (PX1, PY0 - 2)], fill=rgba(WOOD['d']))
    # lantern post
    lx, ly = PX0 + 6, PY0 + 2
    d.rectangle([lx, ly - 16, lx + 1, ly + 8], fill=rgba(WOOD['o']))
    d.line([(lx, ly - 16), (lx + 6, ly - 16)], fill=rgba(WOOD['o']))
    d.rectangle([lx + 4, ly - 14, lx + 8, ly - 8], fill=rgba((255, 208, 92)))
    d.rectangle([lx + 4, ly - 14, lx + 8, ly - 8], outline=rgba((52, 34, 30)))
    d.point((lx + 6, ly - 11), fill=rgba((255, 248, 214)))
    # props on deck
    ground = place(ground, barrel(), PX1 - 18, PY0 + 4)
    ground = place(ground, barrel(), PX1 - 30, PY0 + 2)
    ground = place(ground, crate(), PX1 - 16, PY0 + 20)
    d = ImageDraw.Draw(ground)
    d.ellipse([PX0 + 4, PY1 - 12, PX0 + 15, PY1 - 6], fill=rgba((196, 160, 104)), outline=rgba((120, 90, 56)))
    d.ellipse([PX0 + 7, PY1 - 10, PX0 + 12, PY1 - 8], outline=rgba((150, 116, 70)))
    # fish basket
    d.rectangle([PX0 + 20, PY1 - 12, PX0 + 28, PY1 - 6], fill=rgba((176, 130, 70)), outline=rgba(OUTL))
    d.point((PX0 + 23, PY1 - 12), fill=rgba((170, 200, 214))); d.point((PX0 + 25, PY1 - 13), fill=rgba((170, 200, 214)))

    # ---- plausible, multi-sided enclosed fences with weathered timber & grass-tucked posts -----
    f_shadow = tuple(th['grass_ramp'][0])
    def fence_h(x0, x1, y, gate_gaps=()):
        """Draws a horizontal 3/4-view weathered split-rail timber fence with gate openings."""
        # Ground shadow stays flat on ground (z: 0)
        for xx in range(x0, x1 + 1):
            if not any(g0 <= xx <= g1 for g0, g1 in gate_gaps):
                d.point((xx, y + 14), fill=rgba(f_shadow))
        post_xs = list(range(x0, x1 + 1, 10))
        if (x1 - x0) % 10 != 0:
            post_xs.append(x1)
        for g0, g1 in gate_gaps:
            post_xs.extend([g0, g1])
        def _draw_fh(td):
            for xx in range(x0, x1 + 1):
                if not any(g0 <= xx <= g1 for g0, g1 in gate_gaps):
                    td.point((xx, y + 4), fill=rgba(WOOD['hl'] if (xx % 7 != 0) else WOOD['l']))
                    td.point((xx, y + 5), fill=rgba(WOOD['l'] if (xx % 5 != 0) else WOOD['b']))
                    td.point((xx, y + 6), fill=rgba(WOOD['d']))
                    td.point((xx, y + 9), fill=rgba(WOOD['l'] if (xx % 6 != 0) else WOOD['b']))
                    td.point((xx, y + 10), fill=rgba(WOOD['b']))
                    td.point((xx, y + 11), fill=rgba(WOOD['o']))
            for px_f in sorted(set(post_xs)):
                if any(g0 < px_f < g1 for g0, g1 in gate_gaps):
                    continue
                is_gate_post = any(px_f in (g0, g1) for g0, g1 in gate_gaps)
                pw = 4 if is_gate_post else 3
                h_jit = -1 if is_gate_post else ((px_f // 10) % 2)
                td.rectangle([px_f, y + h_jit, px_f + pw, y + 13], fill=rgba(WOOD['b']), outline=rgba(WOOD['o']))
                td.line([(px_f + 1, y + h_jit + 1), (px_f + 1, y + 12)], fill=rgba(WOOD['l']))
                td.rectangle([px_f + 1, y + h_jit, px_f + pw - 1, y + h_jit + 2], fill=rgba(END['d']))
                td.point((px_f + 1, y + h_jit), fill=rgba(END['l']))
                td.point((px_f, y + 13), fill=rgba(th['grass_blade_dark']))
                td.point((px_f + pw, y + 13), fill=rgba(th['grass_blade_mid']))
        if depth is not None:
            with depth.capture_region(x0 - 2, y - 3, x1 + 7, y + 15, base_y=y + 13, snow=False) as (_im, od):
                _draw_fh(od)
        else:
            _draw_fh(d)

    def fence_v(x, y0, y1, gate_gaps=()):
        """Draws a vertical 3/4-view weathered split-rail timber fence connecting north-south."""
        for yy in range(y0, y1 + 1):
            if not any(g0 <= yy <= g1 for g0, g1 in gate_gaps):
                d.point((x + 4, yy), fill=rgba(f_shadow))
        post_ys = list(range(y0, y1 + 1, 12))
        if (y1 - y0) % 12 != 0:
            post_ys.append(y1)
        for g0, g1 in gate_gaps:
            post_ys.extend([g0, g1])
        post_set = sorted(set(post_ys))
        def _draw_fv_slice(td, sy0, sy1):
            for yy in range(sy0, sy1 + 1):
                if not any(g0 <= yy <= g1 for g0, g1 in gate_gaps):
                    td.point((x, yy), fill=rgba(WOOD['o']))
                    td.point((x + 1, yy), fill=rgba(WOOD['l'] if (yy % 6 != 0) else WOOD['b']))
                    td.point((x + 2, yy), fill=rgba(WOOD['b']))
                    td.point((x + 3, yy), fill=rgba(WOOD['o']))
            for py_f in post_set:
                if py_f < sy0 or py_f > sy1:
                    continue
                if any(g0 < py_f < g1 for g0, g1 in gate_gaps):
                    continue
                is_gate_post = any(py_f in (g0, g1) for g0, g1 in gate_gaps)
                td.rectangle([x - 1, py_f - 2, x + 3, py_f + (4 if is_gate_post else 3)], fill=rgba(WOOD['b']), outline=rgba(WOOD['o']))
                td.rectangle([x, py_f - 1, x + 2, py_f + 1], fill=rgba(END['d']))
                td.point((x, py_f - 1), fill=rgba(END['l']))
                td.point((x + 3, py_f + 3), fill=rgba(th['grass_blade_dark']))
        if depth is not None:
            for sy0 in range(y0, y1 + 1, 16):
                sy1 = min(y1, sy0 + 15)
                with depth.capture_region(x - 2, sy0 - 3, x + 6, sy1 + 6, base_y=sy1 + 2, snow=False) as (_im, od):
                    _draw_fv_slice(od, sy0, sy1)
        else:
            _draw_fv_slice(d, y0, y1)

    # 1. Main Farm Plots 3-sided fence (bounded naturally on west by Creek; 2 south gates at x=542 and x=628)
    fence_h(508, 590, 322)
    fence_v(590, 250, 326)
    fence_h(590, 734, 250)
    fence_v(734, 250, 422)
    fence_h(508, 734, 418, gate_gaps=[(534, 550), (620, 636)])

    # 2. Tove's Apiary Garden 3-sided enclosure (attached to east wall of Apiary Cottage x=1104, south gate at x=1146)
    fence_h(1104, 1192, 138)
    fence_v(1192, 138, 202)
    fence_h(1104, 1192, 198, gate_gaps=[(1138, 1154)])

    # 3. Grand Outskirt Stables Enclosed Horse Paddock (x: 1364..1484, y: 218..286, attached to north wall of Stables)
    for _ in range(28):
        cx_pd = int(srnd.randint(1372, 1476))
        cy_pd = int(srnd.randint(232, 278))
        d.ellipse([cx_pd - 3, cy_pd - 1, cx_pd + 3, cy_pd + 2], fill=rgba((48, 116, 50)))
        d.point((cx_pd, cy_pd - 1), fill=rgba((96, 172, 68)))
    fence_h(1364, 1484, 214)
    fence_v(1484, 214, 286)
    fence_v(1364, 214, 286, gate_gaps=[(248, 266)])
    # Paddock 3D oak water trough & covered hay rack inside the horse paddock
    d.rectangle([1452, 232, 1478, 244], fill=rgba(GRASS['dd']))
    d.rectangle([1452, 228, 1476, 241], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([1453, 229, 1475, 232], fill=rgba(WOOD['l']))
    d.rectangle([1454, 231, 1474, 237], fill=rgba(WATER['b']))
    d.line([(1456, 232), (1470, 232)], fill=rgba(WATER['ll']))
    d.line([(1454, 239), (1474, 239)], fill=rgba(WOOD['b']))
    ground = place(ground, hay_bale(14, 10), 1376, 228)
    ground = place(ground, hay_bale(14, 10), 1391, 229)
    d = ImageDraw.Draw(ground)

    # ---- building drop shadows on ground (silhouette-matched) --------------
    arr = np.asarray(ground).copy()
    sh = np.zeros((H, W), bool)
    for name, ((cx, cy), _) in BUILDINGS.items():
        if name not in BFILE_MAP:
            continue
        bimg = Image.open(os.path.join(OUT, BFILE_MAP[name])).convert('RGBA')
        bw, bh = bimg.size
        ba = np.asarray(bimg)[:, :, 3] > 20
        x0, y0 = cx - bw // 2 + 4, cy - bh // 2 + 4
        sy0, sx0 = max(0, y0), max(0, x0)
        sy1, sx1 = min(H, y0 + bh), min(W, x0 + bw)
        sh[sy0:sy1, sx0:sx1] |= ba[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0]
    arr[sh, :3] = (arr[sh, :3] * np.array([0.66, 0.70, 0.78])).astype(np.uint8)
    ground = Image.fromarray(arr)
    d = ImageDraw.Draw(ground)

    # ---- small outdoor details ---------------------------------------------
    def woodpile(x, y):
        for row, n in enumerate((4, 3, 2)):
            for i in range(n):
                cx = x + i * 5 + row * 2
                cy = y - row * 4
                end_grain(d, cx, cy, 2)
    woodpile(46, 134); woodpile(250, 404); woodpile(480, 196); woodpile(1476, 196); woodpile(1344, 140)

    # Lumberjack chopping yard in upper-right pine clearing (around x=1344, y=176)
    stump_x, stump_y = 1344, 176
    d.ellipse([stump_x - 7, stump_y + 1, stump_x + 7, stump_y + 7], fill=rgba(GRASS['dd']))
    d.rectangle([stump_x - 5, stump_y - 3, stump_x + 5, stump_y + 5], fill=rgba(LOG['b']), outline=rgba(LOG['o']))
    d.line([(stump_x - 4, stump_y - 2), (stump_x - 4, stump_y + 4)], fill=rgba(LOG['hl']))
    d.ellipse([stump_x - 5, stump_y - 6, stump_x + 5, stump_y - 1], fill=rgba(END['b']), outline=rgba(END['o']))
    d.ellipse([stump_x - 3, stump_y - 5, stump_x + 3, stump_y - 2], outline=rgba(END['d']))
    # Upright billet being split on the stump
    d.rectangle([stump_x - 2, stump_y - 10, stump_x + 2, stump_y - 4], fill=rgba(LOG['l']), outline=rgba(LOG['o']))
    d.line([(stump_x - 1, stump_y - 10), (stump_x + 1, stump_y - 10)], fill=rgba(END['l']))
    # Scattered golden woodchips around the chopping block
    for wcx, wcy in ((1336, 178), (1339, 182), (1350, 181), (1352, 173), (1337, 171), (1347, 183)):
        d.line([(wcx, wcy), (wcx + 2, wcy)], fill=rgba(END['l']))
        d.point((wcx + 1, wcy + 1), fill=rgba(END['d']))
    # Felled timber logs stacked near the pine edge
    for lx_log, ly_log in ((1332, 152), (1334, 157), (1332, 192)):
        d.rectangle([lx_log, ly_log, lx_log + 16, ly_log + 4], fill=rgba(LOG['b']), outline=rgba(LOG['o']))
        d.line([(lx_log + 1, ly_log + 1), (lx_log + 15, ly_log + 1)], fill=rgba(LOG['hl']))
        end_grain(d, lx_log + 16, ly_log + 2, 2)
    # campfire ring with charred ash bed, faceted ring stones & bark-textured hewn log seats
    cx, cy = 136, 304
    d.ellipse([cx - 11, cy - 6, cx + 11, cy + 7], fill=rgba(f_shadow))
    d.ellipse([cx - 8, cy - 4, cx + 8, cy + 5], fill=rgba((58, 52, 48)))
    for i_cf, a in enumerate(range(0, 360, 40)):
        rx = cx + int(8 * np.cos(np.radians(a))); ry = cy + int(5 * np.sin(np.radians(a)))
        sc_f = th['stone']['l'] if i_cf % 2 == 0 else th['stone']['b']
        d.ellipse([rx - 2, ry - 2, rx + 2, ry + 1], fill=rgba(sc_f), outline=rgba(th['stone']['o']))
        d.point((rx - 1, ry - 1), fill=rgba(th['stone']['hl']))
    d.line([(cx - 4, cy - 1), (cx + 4, cy + 2)], fill=rgba(WOOD['d']), width=2)
    d.line([(cx - 4, cy + 2), (cx + 4, cy - 1)], fill=rgba(WOOD['d']), width=2)
    # Glowing ember bed (live animated CraftPix flame renders cleanly on top in VillageScene.qml!)
    d.ellipse([cx - 3, cy - 2, cx + 3, cy + 2], fill=rgba((186, 56, 20)))
    d.ellipse([cx - 2, cy - 1, cx + 2, cy + 1], fill=rgba((242, 124, 32)))
    for sx, sy in ((118, 312), (146, 312), (114, 294), (150, 294), (131, 286), (131, 320)):
        d.rectangle([sx + 1, sy + 2, sx + 11, sy + 6], fill=rgba(f_shadow))
        d.rectangle([sx, sy, sx + 10, sy + 4], fill=rgba(LOG['b']), outline=rgba(LOG['o']))
        d.line([(sx + 1, sy + 1), (sx + 9, sy + 1)], fill=rgba(LOG['hl']))
        d.line([(sx + 1, sy + 3), (sx + 9, sy + 3)], fill=rgba(LOG['d']))
        end_grain(d, sx + 10, sy + 2, 2)
    # Mossy faceted boulders & cattail shoreline clumps (like the SpriteCook pond shore!)
    blade_cols = (th['grass_blade_dark'], th['grass_blade_mid'], th['grass_blade_hi'])
    shore_rocks = [
        (356, 114, 6, True), (424, 120, 5, False), (476, 124, 4, False),
        (618, 120, 5, True), (758, 118, 6, True), (818, 108, 5, True),
        (484, 162, 4, False), (508, 274, 5, False), (485, 384, 5, False),
        (542, 608, 5, False), (578, 718, 5, False), (552, 766, 4, False),
        (546, 804, 6, True), (588, 808, 5, True),
        (602, 460, 4, False), (736, 468, 6, False),
        (380, 462, 4, False), (112, 326, 4, False), (470, 260, 4, False),
    ]
    for i_rk, (rkx, rky, rkr, in_w) in enumerate(shore_rocks):
        ps.draw_mossy_boulder(
            ground, rkx, rky, rkr, th['stone'], th['moss'], blade_cols,
            th['grass_ramp'][0], seed=200 + i_rk, in_water=in_w, water_col=WCOL['back_refl'],
        )
    d = ImageDraw.Draw(ground)
    for i_rd, (rdx, rdy, rdc) in enumerate((
        (352, 118, 5), (366, 122, 4), (446, 122, 4), (636, 118, 4),
        (748, 120, 5), (814, 118, 5), (822, 104, 4),
        (487, 150, 4), (506, 282, 4), (487, 356, 4),
        (556, 742, 4), (578, 756, 4), (538, 816, 5), (594, 822, 5),
    )):
        ps.draw_cattail_clump(d, rdx, rdy, rdc, blade_cols, WCOL['back_refl'], seed=400 + i_rd)
    # lamp posts beside roads (aligned cleanly to road junctions, zero floating lamps in empty grass)
    lamps = [
        (164, 142), (352, 206), (510, 192), (724, 206), (256, 296), (288, 426), (746, 426),
        (1020, 206), (1214, 206), (924, 426), (1088, 426), (290, 646), (502, 646), (740, 646), (952, 646),
        (1208, 618), (1296, 594), (1380, 358), (210, 754), (688, 768), (786, 768), (1006, 768), (1286, 734)
    ]

    # ---- 3 Arched 3/4-View Masonry Stone Parapet Bridges over the connected River ---
    for bx0, by0, bx1, by1 in (
        (481, 209, 515, 235),
        (481, 429, 515, 455),
        (547, 647, 587, 673),
    ):
        mid_x = (bx0 + bx1) // 2
        # Dark pixel-shifted arched water shadow & reflected masonry beneath bridge span
        br_refl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        brd = ImageDraw.Draw(br_refl)
        for ry_b in range(by1 + 2, min(H, by1 + 14)):
            row_sh = int(round(math.sin(ry_b * 0.9) * 1.4))
            al_b = int(165 * (1.0 - (ry_b - by1 - 2) / 13.0))
            brd.line([(bx0 + 3 + row_sh, ry_b), (bx1 - 3 + row_sh, ry_b)], fill=(22, 34, 46, al_b))
        ground = Image.alpha_composite(ground, br_refl)
        d = ImageDraw.Draw(ground)
        # Heavy battered stone riverbank abutments & buttress piers
        for ax0, ax1 in ((bx0 - 3, bx0 + 3), (bx1 - 3, bx1 + 3)):
            d.rectangle([ax0, by0, ax1, by1 + 2], fill=rgba(STONE['d']), outline=rgba(STONE['o']))
            d.rectangle([ax0 + 1, by0 + 1, ax1 - 1, by0 + 5], fill=rgba(STONE['hl']))
        # 3D South Masonry Arch Face below road deck (arched stone voussoirs + dark keystone shadow)
        d.rectangle([bx0 + 1, by1 - 4, bx1 - 1, by1 + 2], fill=rgba(STONE['b']), outline=rgba(OUTL))
        d.chord([bx0 + 6, by1 - 2, bx1 - 6, by1 + 8], 180, 360, fill=rgba(WCOL['back_refl']), outline=rgba(STONE['o']))
        # Carved central keystone at crown of arch
        d.rectangle([mid_x - 2, by1 - 5, mid_x + 2, by1 - 1], fill=rgba(STONE['hl']), outline=rgba(STONE['o']))
        # Warm weathered flagstone arched carriageway deck with varied stone tones & mortar
        d.rounded_rectangle([bx0, by0 + 3, bx1, by1 - 4], radius=2, fill=rgba((168, 158, 140)), outline=rgba(STONE['o']))
        for idx_p, sx_p in enumerate(range(bx0 + 4, bx1 - 3, 5)):
            lift = 1 if abs(sx_p - mid_x) < (bx1 - bx0) * 0.25 else 0
            ptone = (178, 168, 150) if idx_p % 2 == 0 else (160, 150, 134)
            d.rectangle([sx_p - 3, by0 + 4 - lift, sx_p - 1, by1 - 5], fill=rgba(ptone))
            d.line([(sx_p, by0 + 4 - lift), (sx_p, by1 - 5)], fill=rgba(STONE['d']))
            d.point((sx_p - 2, by0 + 5 - lift), fill=rgba((206, 198, 182)))
            d.point((sx_p - 2, by1 - 6), fill=rgba((126, 118, 108)))
        # Curved North & South 3/4 Stone Parapet Walls with chamfered coping stones, moss flecks & bollards
        for py_w, is_north in ((by0 - 1, True), (by1 - 5, False)):
            d.rectangle([bx0 + 1, py_w, bx1 - 1, py_w + 4], fill=rgba(STONE['b']), outline=rgba(STONE['o']))
            d.line([(bx0 + 2, py_w + 1), (bx1 - 2, py_w + 1)], fill=rgba(STONE['hl']))
            d.line([(bx0 + 2, py_w + 3), (bx1 - 2, py_w + 3)], fill=rgba(STONE['d']))
            for jx in range(bx0 + 6, bx1 - 4, 6):
                d.line([(jx, py_w + 1), (jx, py_w + 3)], fill=rgba(STONE['o']))
            # Moss tufts tucked onto bridge corner parapets
            d.point((bx0 + 4, py_w + 1), fill=rgba(th['moss'][1]))
            d.point((bx1 - 5, py_w + 2), fill=rgba(th['moss'][0]))
            d.rectangle([mid_x - 2, py_w - 1, mid_x + 2, py_w + 3], fill=rgba(STONE['hl']), outline=rgba(STONE['o']))
            for pb_x in (bx0 - 1, bx1 - 3):
                d.rectangle([pb_x, py_w - 2, pb_x + 4, py_w + 4], fill=rgba(STONE['l']), outline=rgba(STONE['o']))
                d.rectangle([pb_x + 1, py_w - 1, pb_x + 3, py_w], fill=rgba(STONE['hl']))

    # Natural Creek Stepping-Stone Ford (504, 505) & Riverside Wooden Laundry Jetty (552, 704)
    for fs_x, fs_y in ((499, 504), (504, 506), (509, 504), (514, 506)):
        d.ellipse([fs_x - 3, fs_y - 2, fs_x + 3, fs_y + 2], fill=rgba(STONE['b']), outline=rgba(STONE['o']))
        d.point((fs_x - 1, fs_y - 1), fill=rgba(STONE['hl']))
        d.point((fs_x + 2, fs_y + 2), fill=rgba(WATER['foam']))
    # Mossy riverside boulders & cattail reeds along the creek banks
    for br_x, br_y in ((486, 268), (508, 304), (484, 386), (542, 608), (578, 718), (554, 766)):
        d.ellipse([br_x - 4, br_y - 2, br_x + 5, br_y + 3], fill=rgba(STONE['d']), outline=rgba(STONE['o']))
        d.ellipse([br_x - 3, br_y - 2, br_x + 3, br_y + 1], fill=rgba(STONE['l']))
        d.point((br_x - 1, br_y - 1), fill=rgba((86, 146, 62)))  # green moss cap
    # Delicate pale Elven waystones framing the South Forest Trail beside the River/South Pond
    for wx_e, wy_e in ((602, 814), (630, 826)):
        d.ellipse([wx_e - 3, wy_e - 4, wx_e + 3, wy_e + 3], fill=rgba((216, 214, 206)), outline=rgba(STONE['o']))
        d.point((wx_e, wy_e - 2), fill=rgba((146, 234, 232)))  # subtle silver-teal rune glint
        d.point((wx_e - 1, wy_e + 1), fill=rgba((86, 146, 62)))
    for cr_x, cr_y in ((487, 152), (506, 282), (487, 356), (556, 742), (577, 756)):
        for k_r in range(3):
            d.line([(cr_x + k_r * 2, cr_y), (cr_x + k_r * 2 + (k_r - 1), cr_y - 6)], fill=rgba((68, 118, 52)))
        d.rectangle([cr_x + 2, cr_y - 8, cr_x + 3, cr_y - 6], fill=rgba((116, 74, 44)))
    # Weathered Wooden Riverside Laundry/Washing Jetty & Wicker Linen Basket on West Creek Bank (548..564, 698..710)
    d.rectangle([548, 700, 563, 709], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    for jy in (701, 704, 707):
        d.line([(549, jy), (562, jy)], fill=rgba(WOOD['l']))
    d.line([(563, 701), (563, 708)], fill=rgba(WATER['foam']))
    d.ellipse([549, 695, 557, 702], fill=rgba((178, 126, 70)), outline=rgba(OUTL))
    d.ellipse([550, 695, 556, 699], fill=rgba((244, 240, 228)))  # folded white linen in basket

    # ---- Scout Ragnar's 3/4-View Archery & Training Range (South of East Highway, x: 1318..1448, y: 416..466) ---
    # Safe downrange orientation firing east into a timber-and-earth backstop berm against the forest edge.
    # Let Widgetwick's organic stepped woodland grass flow naturally through the range instead of a flat rectangle:
    # add only subtle beaten-earth archer footing at the shooting line, small worn scuffs beneath the rack
    # and target stands, crisp grass tufts, and a couple stray arrows in the turf.
    ar_rng = random.Random(421)
    gr_r = th['grass_ramp']
    # 1. Soft worn-dirt archer's footing along the shooting line (x~1336..1343, y~422..462)
    for fy in range(422, 463):
        wob = int(round(1.2 * math.sin(fy * 0.25) + 0.7 * math.cos(fy * 0.51)))
        for fx in range(1337 + wob, 1343 + wob):
            dist_c = abs(fx - (1339.8 + wob))
            end_fade = min(1.0, min(fy - 421, 463 - fy) / 5.0)
            p_dirt = max(0.0, (1.0 - dist_c / 3.8)) * end_fade
            r_v = ar_rng.random()
            if r_v < p_dirt * 0.62:
                d_col = P['b'] if r_v < p_dirt * 0.30 else (P['d'] if r_v < p_dirt * 0.50 else P['l'])
                d.point((fx, fy), fill=rgba(d_col))
            elif r_v < p_dirt * 0.78:
                d.point((fx, fy), fill=rgba(P['rim']))
    # Small worn dirt scuffs directly beneath the bow rack and in front of each target stand
    for scx, scy, srx, sry in ((1326, 432, 6, 3), (1424, 436, 7, 4), (1424, 458, 7, 4)):
        for sy_s in range(scy - sry, scy + sry + 1):
            for sx_s in range(scx - srx, scx + srx + 1):
                dd = ((sx_s - scx) / float(srx)) ** 2 + ((sy_s - scy) / float(sry)) ** 2
                if dd < 1.0 and ar_rng.random() < (1.0 - dd) * 0.60:
                    d.point((sx_s, sy_s), fill=rgba(P['d'] if dd > 0.45 else P['b']))
    # 2. Shooting line taut hemp rope & oak corner pegs at x=1340
    for ly_r in range(424, 460):
        if ly_r % 3 != 2:
            d.point((1340, ly_r), fill=rgba((210, 194, 148)))
            if ly_r % 2 == 0:
                d.point((1341, ly_r), fill=rgba((142, 124, 88)))
    d.rectangle([1338, 420, 1342, 424], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.point((1339, 421), fill=rgba(WOOD['l']))
    d.rectangle([1338, 460, 1342, 464], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.point((1339, 461), fill=rgba(WOOD['l']))
    # 3. Natural meadow grass tufts framing the range borders & backstop base
    for tx_g, ty_g in (
        (1322, 436), (1332, 421), (1333, 456), (1348, 422), (1358, 462), (1374, 421),
        (1386, 442), (1396, 461), (1408, 423), (1416, 444), (1434, 421), (1435, 442), (1434, 463),
    ):
        d.point((tx_g, ty_g), fill=rgba(th['grass_blade_dark']))
        d.point((tx_g, ty_g - 1), fill=rgba(th['grass_blade_mid']))
        d.point((tx_g + 1, ty_g - 1), fill=rgba(th['grass_blade_hi']))
        if ar_rng.random() < 0.6:
            d.point((tx_g - 1, ty_g - 2), fill=rgba(th['grass_blade_hi']))
    # Wooden Bow & Quiver Weapon Rack at (1320..1332, 418..432)
    d.rectangle([1321, 420, 1331, 432], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.line([(1322, 422), (1330, 422)], fill=rgba(WOOD['hl']))
    d.arc([1322, 423, 1326, 431], 270, 90, fill=rgba((224, 174, 96)))  # strung ash bow
    d.rectangle([1327, 424, 1330, 431], fill=rgba((126, 74, 42)), outline=rgba(OUTL))  # leather quiver
    d.point((1328, 423), fill=rgba((244, 238, 226)))  # white arrow fletching
    # Heavy Stacked Timber-Log Safety Backstop Berm behind targets (x: 1438..1447, y: 420..464)
    d.rectangle([1439, 420, 1446, 464], fill=rgba(LOG['b']), outline=rgba(OUTL))
    d.line([(1440, 421), (1440, 463)], fill=rgba(LOG['hl']))
    for by_l in range(425, 464, 6):
        d.line([(1440, by_l), (1445, by_l)], fill=rgba(LOG['d']))
    # Stray arrows stuck in the turf near the targets
    for ax, ay in ((1412, 438), (1415, 459)):
        d.line([(ax, ay), (ax + 4, ay + 1)], fill=rgba(WOOD['l']))
        d.point((ax - 1, ay), fill=rgba((244, 238, 226)))
    # Two 3/4-View Woven Straw-Bale Archery Targets on A-Frame Oak Easels at (1426, 431) & (1426, 453)
    for tx_a, ty_a in ((1426, 431), (1426, 453)):
        d.ellipse([tx_a - 6, ty_a + 4, tx_a + 6, ty_a + 9], fill=rgba(tuple(int(c) for c in gr_r[0])))
        # Oak A-frame easel legs
        d.line([(tx_a - 4, ty_a + 7), (tx_a, ty_a - 5)], fill=rgba(WOOD['d']), width=2)
        d.line([(tx_a + 4, ty_a + 7), (tx_a, ty_a - 5)], fill=rgba(WOOD['d']), width=2)
        # Cylindrical straw bale thickness (right shadow side) + front target face
        d.ellipse([tx_a - 4, ty_a - 6, tx_a + 6, ty_a + 5], fill=rgba((198, 154, 64)), outline=rgba(OUTL))
        d.ellipse([tx_a - 6, ty_a - 6, tx_a + 4, ty_a + 5], fill=rgba((246, 242, 232)), outline=rgba(OUTL))
        d.ellipse([tx_a - 4, ty_a - 4, tx_a + 2, ty_a + 3], fill=rgba((214, 52, 46)))
        d.ellipse([tx_a - 2, ty_a - 2, tx_a, ty_a + 1], fill=rgba((248, 212, 68)))

    # ---- Monumental 3-Story Village Windmill Tower & Attached Grinding Yard (1136, 734) ---
    # Scaled as a true towering 3-story structure (118px tall: y=648..766, 64px wide stone base + 26px grinding deck)
    wx, wy = 1136, 734
    d.ellipse([wx - 44, wy + 18, wx + 38, wy + 39], fill=rgba(GRASS['dd']))
    # 1. Attached Outdoor Millhouse Grinding Deck & Grain Hopper Platform on West Flank (wx-50..wx-24, wy-2..wy+28)
    d.rectangle([wx - 50, wy + 4, wx - 22, wy + 28], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([wx - 49, wy + 5, wx - 23, wy + 23], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    for py_dk in range(wy + 8, wy + 23, 4):
        d.line([(wx - 48, py_dk), (wx - 24, py_dk)], fill=rgba(WOOD['b']))
    # Large Carved Circular Stone Millstone Pair (20x15px) on the Grinding Deck
    d.ellipse([wx - 47, wy + 9, wx - 27, wy + 23], fill=rgba(STONE['d']), outline=rgba(OUTL))
    d.ellipse([wx - 47, wy + 7, wx - 27, wy + 20], fill=rgba(STONE['hl']), outline=rgba(STONE['o']))
    d.ellipse([wx - 44, wy + 9, wx - 30, wy + 18], outline=rgba(STONE['b']))
    d.ellipse([wx - 39, wy + 12, wx - 35, wy + 15], fill=rgba(WOOD['o']))
    # Timber Grain Hopper & Slanted Chute feeding from 2nd-story mill wall into millstone eye
    d.polygon([(wx - 24, wy - 8), (wx - 38, wy + 8), (wx - 34, wy + 11), (wx - 22, wy - 3)], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.line([(wx - 24, wy - 7), (wx - 37, wy + 8)], fill=rgba(WOOD['hl']))
    # 2. Wide Stepped Cobblestone Octagonal Foundation Plinth (66px wide: wx-33..wx+33, wy+20..wy+34)
    d.ellipse([wx - 33, wy + 21, wx + 33, wy + 35], fill=rgba(STONE['d']), outline=rgba(OUTL))
    d.ellipse([wx - 31, wy + 18, wx + 31, wy + 32], fill=rgba(STONE['b']), outline=rgba(STONE['o']))
    # 3. 3-Story Tapering Cylindrical/Octagonal Stone & Timber Tower Body (y: wy-58..wy+28 = 86px masonry shaft)
    # 1st Story Battered Stone Base (wy-8..wy+28, hw: 24 -> 30) + 2nd/3rd Story Upper Tower (wy-58..wy-8, hw: 18 -> 24)
    for yy_t in range(wy - 58, wy + 28):
        if yy_t < wy - 8:
            t_frac = (yy_t - (wy - 58)) / 50.0
            hw = int(round(18 + t_frac * 6.0))
        else:
            t_frac = (yy_t - (wy - 8)) / 36.0
            hw = int(round(24 + t_frac * 6.0))
        for xx_t in range(wx - hw, wx + hw + 1):
            x_rel = (xx_t - wx) / float(max(1, hw))
            # Volumetric cylindrical shading (warm sunlit left, midtone center, cool shadow right)
            if yy_t >= wy - 8:
                # 1st Story: Heavy dressed fieldstone masonry base (slightly darker/warmer stone)
                if x_rel < -0.35:
                    c_st = (218, 208, 188)
                elif x_rel < 0.15:
                    c_st = (194, 182, 164)
                elif x_rel < 0.58:
                    c_st = (162, 150, 136)
                else:
                    c_st = (128, 118, 108)
            else:
                # 2nd & 3rd Stories: Limewashed upper stone & half-timbered mill shaft
                if x_rel < -0.35:
                    c_st = (240, 232, 214)
                elif x_rel < 0.15:
                    c_st = (218, 208, 188)
                elif x_rel < 0.58:
                    c_st = (186, 176, 158)
                else:
                    c_st = (148, 138, 126)
            row_m = (yy_t - (wy - 58)) // 6
            if (yy_t - (wy - 58)) % 6 == 0 or ((xx_t + row_m * 5) % 9 == 0 and abs(x_rel) < 0.88):
                c_st = shade(c_st, 0.82)
            d.point((xx_t, yy_t), fill=rgba(c_st))
    # Crisp outer silhouette & battered stone buttresses on 1st story
    d.polygon([
        (wx - 30, wy + 27), (wx - 24, wy - 8), (wx - 18, wy - 58),
        (wx + 18, wy - 58), (wx + 24, wy - 8), (wx + 30, wy + 27)
    ], outline=rgba(OUTL))
    # Heavy diagonal & vertical half-timber framing beams on 2nd & 3rd stories
    for tx_b in (-12, 0, 12):
        d.line([(wx + tx_b, wy - 56), (wx + int(tx_b * 1.25), wy - 10)], fill=rgba(WOOD['d']), width=2)
    for by_band, bhw in ((wy - 34, 21), (wy - 10, 24), (wy + 12, 27)):
        d.rectangle([wx - bhw, by_band, wx + bhw, by_band + 3], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        d.line([(wx - bhw + 1, by_band + 1), (wx, by_band + 1)], fill=rgba(WOOD['hl']))
    # 4. Cantilevered 2nd-Story Timber Stage / Balcony Gallery around Mid-Tower (wy-10..wy-4, width 62px)
    d.rectangle([wx - 31, wy - 8, wx + 31, wy - 4], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.line([(wx - 30, wy - 7), (wx + 30, wy - 7)], fill=rgba(WOOD['hl']))
    # Diagonal timber support struts beneath balcony gallery & post-and-rail balustrade above
    for sx_br in (-26, -16, -6, 6, 16, 26):
        d.line([(wx + sx_br, wy - 4), (wx + int(sx_br * 0.82), wy + 4)], fill=rgba(WOOD['d']), width=2)
        d.rectangle([wx + sx_br - 1, wy - 14, wx + sx_br + 1, wy - 8], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.line([(wx - 30, wy - 13), (wx + 30, wy - 13)], fill=rgba(WOOD['hl']))
    d.line([(wx - 30, wy - 12), (wx + 30, wy - 12)], fill=rgba(WOOD['d']))
    # 5. Grand Double-Leaf Arched Cargo Doorway (1st Floor), Sack-Hoist Dormer (2nd Floor) & Lookout Window (3rd Floor)
    d.rounded_rectangle([wx - 10, wy + 5, wx + 10, wy + 29], radius=6, fill=rgba(STONE['l']), outline=rgba(OUTL))
    d.rounded_rectangle([wx - 8, wy + 7, wx + 8, wy + 29], radius=5, fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rounded_rectangle([wx - 6, wy + 9, wx + 6, wy + 28], radius=4, fill=rgba(WOOD['b']))
    d.line([(wx, wy + 9), (wx, wy + 28)], fill=rgba(WOOD['o']), width=2)
    d.line([(wx - 6, wy + 17), (wx + 6, wy + 17)], fill=rgba(STONE['d']))  # Iron strap hinges
    d.point((wx - 2, wy + 20), fill=rgba((240, 200, 90)))
    d.point((wx + 2, wy + 20), fill=rgba((240, 200, 90)))
    # 2nd-Floor Grain Hoist Window & Protruding Oak Hoist Beam with Pulley Rope
    d.rounded_rectangle([wx - 5, wy - 30, wx + 5, wy - 16], radius=2, fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([wx - 3, wy - 28, wx + 3, wy - 18], fill=rgba((54, 78, 112)))
    d.line([(wx, wy - 28), (wx, wy - 18)], fill=rgba(WOOD['l']))
    d.rectangle([wx - 2, wy - 32, wx + 2, wy - 29], fill=rgba(WOOD['hl']), outline=rgba(OUTL))
    # 3rd-Floor Miller's Lookout Window
    d.rounded_rectangle([wx - 5, wy - 50, wx + 5, wy - 39], radius=2, fill=rgba((54, 78, 112)), outline=rgba(OUTL))
    d.line([(wx, wy - 49), (wx, wy - 40)], fill=rgba(WOOD['l']))
    d.line([(wx - 4, wy - 45), (wx + 4, wy - 45)], fill=rgba(WOOD['l']))
    # 6. Monumental 3D Domed Boat-Shaped Shingled Smock Cap (wy-80..wy-56, 44px wide)
    d.ellipse([wx - 22, wy - 60, wx + 22, wy - 53], fill=rgba(OUTL))
    d.polygon([
        (wx - 22, wy - 57), (wx + 22, wy - 57),
        (wx + 18, wy - 68), (wx + 10, wy - 76), (wx, wy - 81),
        (wx - 10, wy - 76), (wx - 18, wy - 68)
    ], fill=rgba((136, 56, 42)), outline=rgba(OUTL))
    d.polygon([
        (wx - 20, wy - 58), (wx + 3, wy - 58),
        (wx + 1, wy - 79), (wx - 9, wy - 75), (wx - 16, wy - 67)
    ], fill=rgba((176, 80, 58)))
    d.polygon([
        (wx - 18, wy - 59), (wx - 5, wy - 59),
        (wx - 2, wy - 77), (wx - 9, wy - 74), (wx - 15, wy - 67)
    ], fill=rgba((208, 106, 76)))
    for ry_s, hw_w in ((-62, 18), (-67, 15), (-72, 11), (-76, 6)):
        d.line([(wx - hw_w, wy + ry_s), (wx + hw_w, wy + ry_s)], fill=rgba((102, 40, 32)))
    # Weathervane finial at y = wy-86 (y=642) & heavy projecting oak wind-shaft hub at (1136, 672)
    d.line([(wx, wy - 81), (wx, wy - 87)], fill=rgba((232, 198, 92)), width=2)
    d.line([(wx - 3, wy - 85), (wx + 4, wy - 85)], fill=rgba((232, 198, 92)))
    d.ellipse([wx - 5, wy - 61, wx + 5, wy - 51], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.ellipse([wx - 3, wy - 59, wx + 3, wy - 53], fill=rgba(WOOD['hl']), outline=rgba(OUTL))
    # Plump tied burlap flour sacks & oak grain barrel stacked beside the eastern foundation
    ground = place(ground, barrel(10, 12), wx + 26, wy + 12)
    d = ImageDraw.Draw(ground)
    for fsx, fsy in ((wx + 18, wy + 22), (wx + 25, wy + 25), (wx + 32, wy + 24), (wx - 20, wy + 24)):
        d.ellipse([fsx - 4, fsy - 5, fsx + 4, fsy + 3], fill=rgba((232, 218, 188)), outline=rgba(OUTL))
        d.line([(fsx - 2, fsy - 3), (fsx + 2, fsy - 3)], fill=rgba((248, 240, 220)))
        d.line([(fsx - 2, fsy - 4), (fsx + 2, fsy - 4)], fill=rgba((168, 82, 54)))

    # ---- Carved Stone Wayfarer Shrine & Belfry (800, 678) ------------------
    shx, shy = 800, 678
    d.ellipse([shx - 14, shy + 4, shx + 14, shy + 13], fill=rgba(GRASS['dd']))
    def _draw_shrine(td):
        td.rectangle([shx - 11, shy + 4, shx + 11, shy + 9], fill=rgba(STONE['d']), outline=rgba(OUTL))
        td.rectangle([shx - 10, shy + 3, shx + 10, shy + 6], fill=rgba(STONE['l']))
        td.rectangle([shx - 9, shy - 1, shx + 9, shy + 4], fill=rgba(STONE['b']), outline=rgba(OUTL))
        td.line([(shx - 8, shy), (shx + 8, shy)], fill=rgba(STONE['hl']))
        td.rectangle([shx - 7, shy - 15, shx + 7, shy - 1], fill=rgba(STONE['d']), outline=rgba(OUTL))
        td.rectangle([shx - 7, shy - 15, shx - 4, shy - 1], fill=rgba(STONE['l']), outline=rgba(OUTL))
        td.rectangle([shx + 4, shy - 15, shx + 7, shy - 1], fill=rgba(STONE['b']), outline=rgba(OUTL))
        td.rounded_rectangle([shx - 3, shy - 13, shx + 3, shy - 1], radius=2, fill=rgba((42, 36, 48)))
        td.line([(shx - 5, shy - 13), (shx + 5, shy - 13)], fill=rgba(WOOD['d']), width=2)
        td.polygon([(shx - 3, shy - 7), (shx + 3, shy - 7), (shx + 2, shy - 12), (shx - 2, shy - 12)], fill=rgba((232, 186, 68)), outline=rgba(OUTL))
        td.line([(shx - 1, shy - 11), (shx - 1, shy - 8)], fill=rgba((255, 236, 148)))
        td.point((shx, shy - 6), fill=rgba((168, 122, 38)))
        td.rectangle([shx - 1, shy - 3, shx + 1, shy - 1], fill=rgba((246, 238, 214)))
        td.point((shx, shy - 4), fill=rgba((255, 204, 74)))
        td.polygon([(shx - 11, shy - 14), (shx + 11, shy - 14), (shx + 8, shy - 20), (shx, shy - 25), (shx - 8, shy - 20)], fill=rgba((86, 98, 122)), outline=rgba(OUTL))
        td.polygon([(shx - 10, shy - 15), (shx, shy - 15), (shx, shy - 24), (shx - 7, shy - 20)], fill=rgba((124, 138, 166)))
        td.line([(shx, shy - 25), (shx, shy - 28)], fill=rgba((244, 208, 92)))
    if depth is not None:
        with depth.capture_region(shx - 14, shy - 30, shx + 14, shy + 11, base_y=shy + 9, snow=False) as (_im, od):
            _draw_shrine(od)
    else:
        _draw_shrine(d)

    # ---- Roofed Plaza Notice Board (326, 248) & Wooden Merchant Cargo Handcart (298, 250) tucked in SE corner clear of roads ---
    nbx, nby = 326, 248
    d.ellipse([nbx - 10, nby + 3, nbx + 11, nby + 8], fill=rgba((112, 78, 54)))
    def _draw_notice_board(td):
        for px_n in (nbx - 7, nbx + 5):
            td.rectangle([px_n - 1, nby + 2, px_n + 3, nby + 6], fill=rgba(STONE['b']), outline=rgba(OUTL))
            td.rectangle([px_n, nby - 12, px_n + 2, nby + 3], fill=rgba(WOOD['d']), outline=rgba(OUTL))
            td.line([(px_n, nby - 11), (px_n, nby + 2)], fill=rgba(WOOD['l']))
        td.rectangle([nbx - 8, nby - 13, nbx + 8, nby - 1], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        td.rectangle([nbx - 6, nby - 11, nbx + 6, nby - 3], fill=rgba((132, 82, 48)))
        td.rectangle([nbx - 5, nby - 10, nbx - 1, nby - 4], fill=rgba((246, 236, 208)))
        td.point((nbx - 2, nby - 5), fill=rgba((204, 48, 44)))
        td.rectangle([nbx + 1, nby - 10, nbx + 5, nby - 5], fill=rgba((238, 222, 184)))
        td.point((nbx + 3, nby - 9), fill=rgba((58, 108, 168)))
        td.polygon([(nbx - 10, nby - 12), (nbx + 10, nby - 12), (nbx + 7, nby - 17), (nbx - 7, nby - 17)], fill=rgba((152, 72, 50)), outline=rgba(OUTL))
        td.line([(nbx - 6, nby - 16), (nbx + 6, nby - 16)], fill=rgba((196, 102, 72)))
    if depth is not None:
        with depth.capture_region(nbx - 12, nby - 19, nbx + 12, nby + 8, base_y=nby + 6, snow=False) as (_im, od):
            _draw_notice_board(od)
    else:
        _draw_notice_board(d)
    # Two-Wheeled Wooden Merchant Handcart loaded with grain sacks & berry crate (290..308, 242..256)
    d.ellipse([290, 251, 308, 257], fill=rgba((112, 78, 54)))
    def _draw_handcart(td):
        td.rectangle([291, 244, 306, 253], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        td.line([(292, 245), (305, 245)], fill=rgba(WOOD['hl']))
        td.line([(287, 249), (291, 249)], fill=rgba(WOOD['d']), width=2)
        td.ellipse([294, 251, 301, 257], fill=rgba(WOOD['d']), outline=rgba(OUTL))
        td.point((297, 254), fill=rgba(STONE['l']))
        td.ellipse([293, 240, 299, 247], fill=rgba((232, 218, 188)), outline=rgba(OUTL))
        td.rectangle([300, 241, 305, 247], fill=rgba(WOOD['l']), outline=rgba(OUTL))
        td.point((302, 242), fill=rgba((214, 48, 44))); td.point((303, 242), fill=rgba((124, 182, 58)))
    if depth is not None:
        with depth.capture_region(285, 238, 310, 260, base_y=256, snow=False) as (_im, od):
            _draw_handcart(od)
    else:
        _draw_handcart(d)

    # ---- South Shepherd's Pasture (x: 248..534, y: 696..766) with 4-sided fence, West Gate & 3D Structures ---
    for _ in range(42):
        cx_p = int(srnd.randint(258, 524))
        cy_p = int(srnd.randint(704, 758))
        d.ellipse([cx_p - 3, cy_p - 1, cx_p + 3, cy_p + 2], fill=rgba((46, 114, 48)))
        d.point((cx_p - 1, cy_p - 1), fill=rgba((96, 172, 68)))
        if srnd.random() < 0.45:
            d.point((cx_p + 1, cy_p - 1), fill=rgba(srnd.choice([(244, 240, 226), (248, 214, 96)])))
    fence_h(248, 534, 692)
    fence_h(248, 534, 762)
    fence_v(534, 692, 766)
    fence_v(248, 692, 766, gate_gaps=[(720, 740)])
    # 1. Volumetric 3/4-View Oak & Iron-Banded Water Trough (266..298, 710..726)
    d.rectangle([266, 715, 300, 727], fill=rgba(GRASS['dd']))
    d.rectangle([266, 710, 298, 724], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([267, 711, 297, 719], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.rectangle([269, 712, 295, 717], fill=rgba(WATER['b']))
    d.line([(271, 713), (288, 713)], fill=rgba(WATER['ll']))
    d.line([(274, 715), (293, 715)], fill=rgba(WATER['l']))
    for ib_x in (270, 293):
        d.line([(ib_x, 710), (ib_x, 724)], fill=rgba(STONE['d']))
    # 2. Pitched-Roof Timber Sheep Shelter & Hay Feeder Lean-To (368..416, 698..722)
    d.rectangle([368, 708, 418, 723], fill=rgba(GRASS['dd']))
    # Golden straw bedding & hay rack inside shelter
    d.rounded_rectangle([371, 709, 413, 721], radius=2, fill=rgba((218, 174, 68)), outline=rgba((158, 114, 42)))
    d.rectangle([374, 705, 410, 712], fill=rgba((242, 204, 92)), outline=rgba(WOOD['d']))
    # 4 corner timber posts & Shingled pitched lean-to roof with sunlit planks
    def _draw_sheep_shelter(td):
        for sp_x in (370, 412):
            td.rectangle([sp_x, 700, sp_x + 2, 721], fill=rgba(WOOD['d']), outline=rgba(OUTL))
        td.polygon([(366, 705), (418, 705), (414, 695), (370, 695)], fill=rgba((156, 86, 52)), outline=rgba(OUTL))
        td.line([(370, 696), (413, 696)], fill=rgba((198, 124, 78)))
        td.line([(368, 700), (415, 700)], fill=rgba((122, 62, 38)))
    if depth is not None:
        with depth.capture_region(364, 693, 421, 723, base_y=720, snow=False) as (_im, od):
            _draw_sheep_shelter(od)
    else:
        _draw_sheep_shelter(d)
    # 3. Alden's Fleece Washing Tub & Wool-Drying Frame + 3D Hay Bales (466..522, 710..736)
    d.ellipse([468, 714, 482, 725], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.ellipse([470, 715, 480, 721], fill=rgba(WATER['l']))
    d.ellipse([472, 716, 478, 720], fill=rgba((248, 244, 232)))  # Washed fleece lock in tub
    ground = place(ground, hay_bale(14, 10), 490, 710)
    ground = place(ground, hay_bale(14, 10), 506, 712)
    ground = place(ground, hay_bale(14, 10), 498, 722)
    d = ImageDraw.Draw(ground)

    # ---- Volumetric 3/4-View Circular Stone Well with Winch & Pitched Roof (520, 678) ---
    wx_w, wy_w = 520, 678
    d.ellipse([wx_w - 15, wy_w + 1, wx_w + 16, wy_w + 13], fill=rgba(GRASS['dd']))
    def _draw_well(td):
        td.rectangle([wx_w - 11, wy_w - 2, wx_w + 11, wy_w + 7], fill=rgba(STONE['b']))
        td.ellipse([wx_w - 11, wy_w + 2, wx_w + 11, wy_w + 10], fill=rgba(STONE['d']), outline=rgba(OUTL))
        for sy_w in (wy_w, wy_w + 4):
            for sx_w in range(wx_w - 9, wx_w + 8, 5):
                c_cob = STONE['l'] if sx_w < wx_w else STONE['d']
                td.rectangle([sx_w, sy_w, sx_w + 3, sy_w + 2], fill=rgba(c_cob), outline=rgba(STONE['o']))
        td.line([(wx_w - 11, wy_w - 2), (wx_w - 11, wy_w + 6)], fill=rgba(OUTL))
        td.line([(wx_w + 11, wy_w - 2), (wx_w + 11, wy_w + 6)], fill=rgba(OUTL))
        td.ellipse([wx_w - 12, wy_w - 6, wx_w + 12, wy_w + 4], fill=rgba(STONE['l']), outline=rgba(OUTL))
        td.arc([wx_w - 12, wy_w - 6, wx_w + 12, wy_w + 4], 180, 340, fill=rgba(STONE['hl']))
        td.ellipse([wx_w - 8, wy_w - 4, wx_w + 8, wy_w + 2], fill=rgba(WATER['deep']), outline=rgba(STONE['o']))
        td.line([(wx_w - 4, wy_w - 2), (wx_w + 2, wy_w - 2)], fill=rgba(WATER['l']))
        for px_w in (wx_w - 10, wx_w + 8):
            td.rectangle([px_w, wy_w - 19, px_w + 2, wy_w - 1], fill=rgba(WOOD['d']), outline=rgba(OUTL))
            td.line([(px_w, wy_w - 18), (px_w, wy_w - 2)], fill=rgba(WOOD['l']))
        td.rectangle([wx_w - 8, wy_w - 13, wx_w + 8, wy_w - 11], fill=rgba((196, 162, 108)), outline=rgba(OUTL))
        td.rectangle([wx_w - 2, wy_w - 9, wx_w + 2, wy_w - 4], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        td.polygon([(wx_w - 14, wy_w - 18), (wx_w + 14, wy_w - 18), (wx_w + 10, wy_w - 26), (wx_w - 10, wy_w - 26)], fill=rgba((148, 68, 48)), outline=rgba(OUTL))
        td.polygon([(wx_w - 13, wy_w - 19), (wx_w, wy_w - 19), (wx_w, wy_w - 25), (wx_w - 9, wy_w - 25)], fill=rgba((182, 88, 64)))
        td.line([(wx_w - 10, wy_w - 26), (wx_w + 10, wy_w - 26)], fill=rgba(WOOD['hl']))
    if depth is not None:
        with depth.capture_region(wx_w - 16, wy_w - 28, wx_w + 16, wy_w + 12, base_y=wy_w + 10, snow=False) as (_im, od):
            _draw_well(od)
    else:
        _draw_well(d)

    # ---- Tove's Volumetric Apiary Hives (Domed Straw Skeps & Tiered Honey Supers + Bottling Table) ---
    for idx_h, (bx, by) in enumerate(((1124, 158), (1148, 158), (1124, 182), (1148, 182))):
        d.ellipse([bx - 7, by + 4, bx + 8, by + 10], fill=rgba(GRASS['dd']))
        # Raised timber stand with legs & landing board
        d.rectangle([bx - 6, by + 3, bx + 6, by + 6], fill=rgba(WOOD['d']), outline=rgba(OUTL))
        d.line([(bx - 5, by + 4), (bx + 5, by + 4)], fill=rgba(WOOD['l']))
        if idx_h % 2 == 0:
            # Classic domed woven-straw skep beehive with coiled rope rings
            for sy_sk, hw_sk in ((2, 5), (0, 5), (-2, 4), (-4, 4), (-6, 3), (-8, 2)):
                d.rectangle([bx - hw_sk, by + sy_sk, bx + hw_sk, by + sy_sk + 1], fill=rgba((224, 172, 64)), outline=rgba(OUTL))
                d.line([(bx - hw_sk + 1, by + sy_sk), (bx, by + sy_sk)], fill=rgba((248, 206, 98)))
            d.rectangle([bx - 2, by + 1, bx + 1, by + 3], fill=rgba((38, 22, 18)))  # Dark bee entrance arch
        else:
            # Volumetric 3/4-view 2-tier painted wooden Langstroth honey super box
            d.rectangle([bx - 5, by - 6, bx + 5, by + 3], fill=rgba((236, 224, 196)), outline=rgba(OUTL))
            d.rectangle([bx - 4, by - 5, bx + 1, by + 2], fill=rgba((250, 244, 224)))
            d.line([(bx - 5, by - 1), (bx + 5, by - 1)], fill=rgba(WOOD['d']))
            d.rectangle([bx - 2, by + 2, bx + 2, by + 3], fill=rgba((38, 22, 18)))
            d.polygon([(bx - 6, by - 6), (bx + 6, by - 6), (bx + 4, by - 10), (bx - 4, by - 10)], fill=rgba((168, 92, 48)), outline=rgba(OUTL))
            d.line([(bx - 3, by - 9), (bx + 3, by - 9)], fill=rgba((208, 128, 72)))
    # Apiary Honey Extractor Barrel & Golden Honey-Jar Table (1168, 158..184)
    ground = place(ground, barrel(10, 12), 1170, 152)
    d = ImageDraw.Draw(ground)
    d.rectangle([1166, 172, 1184, 184], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.rectangle([1167, 173, 1183, 176], fill=rgba(WOOD['l']))
    for jx_h in (1169, 1174, 1179):
        d.rectangle([jx_h, 170, jx_h + 3, 175], fill=rgba((248, 192, 54)), outline=rgba(OUTL))
        d.point((jx_h + 1, 171), fill=rgba((255, 242, 168)))
    for fx, fy in ((1114, 152), (1136, 170), (1160, 188), (1182, 190)):
        d.point((fx, fy), fill=rgba((248, 214, 96)))
        d.point((fx + 2, fy + 1), fill=rgba((244, 240, 226)))
        d.point((fx - 1, fy + 2), fill=rgba((228, 134, 152)))

    # ---- Soren's 3/4-View Amphitheater Bard Stage (696..744, 584..624) -----
    d.rounded_rectangle([694, 589, 746, 626], radius=4, fill=rgba(GRASS['dd']))
    # 3D Vertical Timber Front Fascia / Skirt & Stone Corner Footings
    d.rounded_rectangle([696, 612, 744, 621], radius=2, fill=rgba(WOOD['d']), outline=rgba(OUTL))
    for fx_st in range(700, 742, 4):
        d.line([(fx_st, 613), (fx_st, 620)], fill=rgba(WOOD['o']))
    for st_x in (696, 741):
        d.rectangle([st_x, 618, st_x + 3, 622], fill=rgba(STONE['b']), outline=rgba(OUTL))
    # Raised Cambered Timber Stage Deck (696..744, 586..614)
    d.rounded_rectangle([696, 586, 744, 614], radius=3, fill=rgba((166, 108, 66)), outline=rgba(OUTL))
    for sy_p in range(590, 613, 4):
        d.line([(698, sy_p), (742, sy_p)], fill=rgba((112, 68, 44)))
        d.line([(698, sy_p + 1), (742, sy_p + 1)], fill=rgba((198, 138, 88)))
    d.line([(698, 587), (742, 587)], fill=rgba(WOOD['hl']))
    # 3-Step Front Wooden Staircase leading down to South Meadow Lane spur (714..726, 613..624)
    for st_i in range(3):
        sy_st = 614 + st_i * 3
        d.rectangle([714, sy_st, 726, sy_st + 3], fill=rgba(WOOD['l'] if st_i % 2 == 0 else WOOD['b']), outline=rgba(OUTL))
    # Carved Back Stage Pillars & Festive Crimson-and-Gold Pennant Bunting Arch
    for px_s in (698, 740):
        d.rectangle([px_s, 574, px_s + 3, 590], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        d.line([(px_s + 1, 575), (px_s + 1, 589)], fill=rgba(WOOD['hl']))
        d.point((px_s + 1, 573), fill=rgba((244, 204, 88)))
    d.line([(700, 576), (720, 580), (740, 576)], fill=rgba(WOOD['d']))
    for bx_bn in range(703, 738, 5):
        by_bn = 577 + (2 if 712 <= bx_bn <= 728 else 1)
        b_col = (214, 58, 54) if ((bx_bn // 5) % 2 == 0) else (244, 198, 74)
        d.polygon([(bx_bn, by_bn), (bx_bn + 3, by_bn), (bx_bn + 1, by_bn + 3)], fill=rgba(b_col))
    # Sculpted Wooden Music Stand with Open Sheet Music & Resting Lute Prop on Stage
    d.line([(732, 594), (732, 603)], fill=rgba(WOOD['o']), width=2)
    d.rectangle([729, 590, 736, 595], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([730, 591, 735, 594], fill=rgba((246, 238, 214)))
    # Two Wooden Audience Benches flanking the stage approach
    for ab_x in (696, 730):
        d.rectangle([ab_x, 628, ab_x + 14, 633], fill=rgba(WOOD['l']), outline=rgba(OUTL))
        d.line([(ab_x + 1, 629), (ab_x + 13, 629)], fill=rgba(WOOD['hl']))

    # =========================================================================
    # TASK 3: VISIBLE OUTDOOR WORKING STRUCTURES FOR VILLAGE ARTISANS
    # =========================================================================
    # 1. Blacksmith Hakon's Outdoor Forge Yard (hand-laid soot-weathered stone cobbles!)
    forge_tones = ((108, 104, 102), (96, 94, 94), (118, 114, 110), (88, 86, 88))
    ps.draw_crafted_plaza(
        ground, 292, 296, 378, 333, forge_tones,
        mortar_col=(56, 52, 52), moss_cols=th['moss'],
        blade_cols=blade_cols, center_xy=(306, 308), center_r=0, warm_glow=True, seed=19,
    )
    d = ImageDraw.Draw(ground)
    # Outdoor Domed Ashlar Stone Blast Forge (296..314, 294..316) with soot crown & white-hot coal bed
    d.rectangle([296, 298, 314, 316], fill=rgba(th['stone']['d']), outline=rgba(OUTL))
    d.line([(297, 303), (313, 303)], fill=rgba(th['stone']['dd']))
    d.line([(297, 310), (313, 310)], fill=rgba(th['stone']['dd']))
    d.polygon([(296, 298), (314, 298), (311, 290), (299, 290)], fill=rgba(th['stone']['b']), outline=rgba(OUTL))
    d.line([(298, 296), (301, 291)], fill=rgba(th['stone']['hl']))
    d.ellipse([300, 303, 310, 312], fill=rgba((42, 22, 20)), outline=rgba(OUTL))
    d.ellipse([302, 305, 308, 310], fill=rgba((244, 118, 36)))
    d.ellipse([303, 306, 307, 309], fill=rgba((255, 224, 104)))
    # Hinged Leather-and-Oak Double Bellows (315..325, 302..312)
    d.polygon([(315, 307), (324, 302), (325, 311), (315, 309)], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.line([(317, 307), (323, 305)], fill=rgba(WOOD['hl']))
    # Horned Wrought-Iron Anvil on Oak Stump (330..344, 308..322)
    d.ellipse([331, 317, 343, 323], fill=rgba((38, 34, 34)))
    d.rectangle([333, 313, 341, 321], fill=rgba(LOG['b']), outline=rgba(OUTL))
    d.line([(334, 314), (334, 320)], fill=rgba(LOG['hl']))
    d.polygon([(329, 311), (333, 309), (341, 309), (345, 311), (341, 313), (333, 313)], fill=rgba(th['stone']['l']), outline=rgba(OUTL))
    d.line([(333, 310), (341, 310)], fill=rgba(th['stone']['hl']))
    d.rectangle([335, 310, 339, 311], fill=rgba((255, 136, 38)))  # Glowing iron bar on outdoor anvil
    # Water-Filled Quenching Barrel (349..359, 306..319) & Timber Weapon/Tool Rack (362..375, 298..316)
    d.ellipse([349, 312, 360, 321], fill=rgba((38, 34, 34)))
    d.ellipse([349, 308, 359, 319], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.line([(350, 314), (358, 314)], fill=rgba((66, 68, 78)))  # iron hoop
    d.ellipse([350, 307, 358, 313], fill=rgba(WCOL['mid']), outline=rgba(OUTL))
    d.point((352, 309), fill=rgba(WCOL['foam']))
    d.rectangle([362, 298, 375, 314], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.line([(363, 302), (374, 302)], fill=rgba(WOOD['l']))
    for tx_r in (365, 369, 372):
        d.line([(tx_r, 300), (tx_r, 312)], fill=rgba((186, 198, 214)))

    # 2. Boatwright Sigurd's Shipyard: Clinker Skiff Hull on Stocks & Sawbuck (x: 854..912, y: 154..202)
    d.ellipse([856, 170, 910, 184], fill=rgba(GRASS['dd']))
    # Heavy oak keel blocks / stocks supporting the boat hull
    for kx_s in (864, 882, 898):
        d.rectangle([kx_s, 174, kx_s + 4, 181], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    # 3/4-view Wooden Skiff Hull under construction (curved lapstrake planks & exposed oak ribs)
    d.polygon([(856, 168), (866, 160), (898, 160), (908, 168), (898, 177), (866, 177)], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.polygon([(860, 168), (868, 162), (896, 162), (904, 168), (896, 173), (868, 173)], fill=rgba(WOOD['d']))
    d.line([(862, 168), (902, 168)], fill=rgba(WOOD['l']))  # Keelson beam
    for rx_b in range(868, 898, 5):
        d.line([(rx_b, 162), (rx_b, 174)], fill=rgba(WOOD['hl']))  # Exposed boat ribs
    # Timber Sawbuck & Joinery Planing Bench (866..896, 188..200) + Golden Wood Shavings
    d.rectangle([868, 188, 894, 198], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.line([(869, 189), (893, 189)], fill=rgba(WOOD['hl']))
    d.rectangle([872, 185, 890, 189], fill=rgba((238, 194, 118)), outline=rgba(OUTL))
    for sh_x, sh_y in ((864, 198), (874, 201), (886, 200), (896, 197)):
        d.point((sh_x, sh_y), fill=rgba((248, 214, 132)))

    # 3. Baker Astrid's Outdoor Bread Cooling Rack & Flour Table (x: 444..462, y: 504..534, beside relocated Bakery)
    d.rectangle([443, 506, 463, 534], fill=rgba(GRASS['dd']))
    d.rectangle([444, 504, 462, 532], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.rectangle([445, 505, 461, 508], fill=rgba(WOOD['hl']))
    for ry_br in (510, 517, 524):
        d.line([(446, ry_br + 4), (460, ry_br + 4)], fill=rgba(WOOD['d']))
        for lx_br in (447, 454):
            d.ellipse([lx_br, ry_br, lx_br + 5, ry_br + 3], fill=rgba((224, 156, 68)), outline=rgba(OUTL))
            d.point((lx_br + 2, ry_br + 1), fill=rgba((250, 208, 124)))

    # 4. Herbalist Arnheid's Hanging Herb-Drying Racks & Simmering Cauldron (x: 52..126, y: 160..184)
    d.rectangle([54, 164, 90, 182], fill=rgba(GRASS['dd']))
    d.rectangle([56, 160, 88, 180], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.line([(57, 162), (87, 162)], fill=rgba(WOOD['hl']))
    d.line([(57, 170), (87, 170)], fill=rgba(WOOD['l']))
    for hx_hb, h_col in ((60, (148, 92, 204)), (66, (76, 156, 78)), (72, (238, 192, 68)), (78, (204, 68, 78)), (83, (148, 92, 204))):
        d.line([(hx_hb, 163), (hx_hb, 168)], fill=rgba(h_col), width=2)
        d.line([(hx_hb, 171), (hx_hb, 176)], fill=rgba(h_col), width=2)
    # Simmering Iron Herbal Cauldron on Stone Fire-Ring (104, 172)
    d.ellipse([98, 170, 114, 182], fill=rgba(STONE['b']), outline=rgba(OUTL))
    d.ellipse([100, 166, 112, 178], fill=rgba((46, 44, 54)), outline=rgba(OUTL))
    d.ellipse([102, 167, 110, 173], fill=rgba((86, 188, 104)))
    d.point((105, 169), fill=rgba((184, 246, 168)))

    # 5. Weaver Freya's Dye Vats & Tapestry Drying Frame (with cast shadows & framed legs!)
    d.rectangle([900, 391, 927, 396], fill=rgba(f_shadow))
    d.rectangle([898, 370, 926, 392], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.line([(899, 371), (925, 371)], fill=rgba(WOOD['hl']))
    d.rectangle([899, 391, 901, 395], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([923, 391, 925, 395], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([902, 374, 922, 389], fill=rgba((168, 58, 82)), outline=rgba(OUTL))
    d.rectangle([902, 378, 922, 383], fill=rgba((68, 104, 184)))
    d.line([(904, 380), (920, 380)], fill=rgba((244, 204, 92)))
    for vx_d, dye_c, dye_hi in ((900, (54, 88, 176), (118, 158, 238)), (914, (176, 48, 68), (238, 112, 132))):
        d.ellipse([vx_d + 1, 408, vx_d + 12, 417], fill=rgba(f_shadow))
        d.ellipse([vx_d, 400, vx_d + 11, 414], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        d.line([(vx_d + 1, 408), (vx_d + 10, 408)], fill=rgba((168, 112, 68)))  # copper hoop
        d.ellipse([vx_d + 1, 399, vx_d + 10, 407], fill=rgba(dye_c), outline=rgba(OUTL))
        d.point((vx_d + 4, 402), fill=rgba(dye_hi))

    # 6. Woodcarver Bram's Carving Yard & Decoy Bench (3/4 table legs, shaded apron & wood shavings!)
    d.rectangle([1204, 399, 1232, 405], fill=rgba(f_shadow))
    d.rectangle([1202, 382, 1230, 396], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.line([(1203, 383), (1229, 383)], fill=rgba(WOOD['hl']))
    d.line([(1203, 389), (1229, 389)], fill=rgba(WOOD['b']))  # plank seam
    d.rectangle([1202, 396, 1230, 399], fill=rgba(WOOD['d']), outline=rgba(OUTL))  # shaded apron
    for lx_c in (1203, 1227):
        d.rectangle([lx_c, 399, lx_c + 2, 403], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.ellipse([1206, 385, 1212, 390], fill=rgba((214, 152, 82)), outline=rgba(OUTL))
    d.point((1208, 386), fill=rgba((246, 206, 136)))
    d.ellipse([1218, 386, 1225, 391], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.ellipse([1209, 410, 1221, 417], fill=rgba(f_shadow))
    end_grain(d, 1214, 410, 5)
    for wc_x, wc_y in ((1206, 412), (1221, 413), (1212, 417)):
        d.line([(wc_x, wc_y), (wc_x + 2, wc_y)], fill=rgba(END['l']))

    # 7. Craftsman Malik's Outdoor Joinery Vise Bench (3/4 legs, shaded front & lumber stack!)
    d.rectangle([474, 608, 500, 614], fill=rgba(f_shadow))
    d.rectangle([472, 592, 498, 606], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.line([(473, 593), (497, 593)], fill=rgba(WOOD['hl']))
    d.rectangle([472, 606, 498, 609], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    for lx_m in (473, 495):
        d.rectangle([lx_m, 609, lx_m + 2, 613], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([477, 595, 491, 603], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.line([(479, 598), (489, 598)], fill=rgba((240, 200, 90)))
    d.rectangle([475, 620, 498, 625], fill=rgba(f_shadow))
    d.rectangle([474, 614, 496, 622], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.line([(475, 615), (495, 615)], fill=rgba(END['l']))
    d.line([(475, 618), (495, 618)], fill=rgba(WOOD['d']))

    # 8. Orchardist Maren's Screw Cider Press & Fruit Sorting Crates (grounded shadow + slatted barrel!)
    d.ellipse([1034, 569, 1084, 585], fill=rgba(f_shadow))
    d.rectangle([1044, 554, 1047, 578], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.line([(1045, 555), (1045, 577)], fill=rgba(WOOD['l']))
    d.rectangle([1065, 554, 1068, 578], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([1042, 552, 1070, 556], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.line([(1043, 553), (1069, 553)], fill=rgba(WOOD['hl']))
    d.line([(1056, 556), (1056, 564)], fill=rgba(th['stone']['l']), width=2)
    d.rectangle([1049, 563, 1063, 576], fill=rgba((186, 114, 58)), outline=rgba(OUTL))
    for sl_x in range(1051, 1062, 3):
        d.line([(sl_x, 564), (sl_x, 575)], fill=rgba(WOOD['d']))
    d.line([(1050, 566), (1062, 566)], fill=rgba((70, 72, 82)))  # iron barrel band
    d.line([(1050, 573), (1062, 573)], fill=rgba((70, 72, 82)))
    d.ellipse([1051, 576, 1061, 583], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.ellipse([1052, 577, 1060, 581], fill=rgba((232, 168, 54)))
    for cr_x, fr_c in ((1032, (214, 48, 42)), (1072, (84, 108, 214))):
        d.rectangle([cr_x + 1, 574, cr_x + 11, 579], fill=rgba(f_shadow))
        d.rectangle([cr_x, 566, cr_x + 10, 576], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        d.line([(cr_x + 1, 567), (cr_x + 9, 567)], fill=rgba(WOOD['hl']))
        for fx_c in range(cr_x + 2, cr_x + 9, 3):
            for fy_c in (568, 571):
                d.rectangle([fx_c, fy_c, fx_c + 2, fy_c + 2], fill=rgba(fr_c))
                d.point((fx_c, fy_c), fill=rgba(shade(fr_c, 1.35)))

    # 9. Potter Rowan's Beehive Dome Brick Kiln, Kick-Wheel & Drying Rack (x: 1392..1444, y: 532..594)
    kx_p, ky_p = 1418, 552
    d.ellipse([kx_p - 16, ky_p + 2, kx_p + 16, ky_p + 15], fill=rgba(GRASS['dd']))
    # 3/4-View Domed Brick Kiln Body
    d.ellipse([kx_p - 13, ky_p - 8, kx_p + 13, ky_p + 12], fill=rgba((168, 84, 56)), outline=rgba(OUTL))
    d.ellipse([kx_p - 11, ky_p - 14, kx_p + 11, ky_p + 6], fill=rgba((192, 102, 68)), outline=rgba(OUTL))
    d.ellipse([kx_p - 8, ky_p - 18, kx_p + 8, ky_p - 2], fill=rgba((214, 124, 82)))
    for ky_ring in (ky_p - 10, ky_p - 4, ky_p + 2):
        d.arc([kx_p - 12, ky_ring - 4, kx_p + 12, ky_ring + 4], 10, 170, fill=rgba((122, 56, 38)))
    # Top brick chimney flue & arched glowing kiln firebox at base
    d.rectangle([kx_p - 3, ky_p - 22, kx_p + 3, ky_p - 16], fill=rgba((136, 64, 44)), outline=rgba(OUTL))
    d.rounded_rectangle([kx_p - 5, ky_p + 1, kx_p + 5, ky_p + 12], radius=3, fill=rgba((48, 24, 20)), outline=rgba(OUTL))
    d.rounded_rectangle([kx_p - 3, ky_p + 4, kx_p + 3, ky_p + 11], radius=2, fill=rgba((248, 128, 38)))
    d.rectangle([kx_p - 2, ky_p + 6, kx_p + 2, ky_p + 10], fill=rgba((255, 224, 98)))
    # Wooden Kick-Wheel Bench (1394..1410, 572..588) & Glazed Pottery Drying Rack (1422..1442, 572..588)
    d.rectangle([1394, 574, 1410, 588], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.ellipse([1397, 575, 1407, 583], fill=rgba(STONE['l']), outline=rgba(OUTL))
    d.ellipse([1400, 574, 1404, 580], fill=rgba((204, 114, 72)), outline=rgba(OUTL))
    d.rectangle([1422, 572, 1442, 588], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    for px_pot, pot_c in ((1425, (204, 112, 68)), (1431, (74, 138, 168)), (1437, (224, 168, 64))):
        d.ellipse([px_pot, 574, px_pot + 4, 581], fill=rgba(pot_c), outline=rgba(OUTL))

    # 10. Cobbler Henrik's Timber Hide-Stretching Frame & Stitching Bench (relocated beside Cobbler at x: 684..706, y: 700..744)
    d.rectangle([685, 700, 705, 722], fill=rgba(WOOD['d']), outline=rgba(OUTL))
    d.rectangle([687, 702, 703, 720], fill=rgba((72, 98, 54)))
    d.polygon([(689, 704), (701, 704), (702, 711), (700, 718), (690, 718), (688, 711)], fill=rgba((206, 148, 86)), outline=rgba(OUTL))
    d.line([(691, 707), (699, 707)], fill=rgba((234, 182, 118)))
    d.rectangle([685, 728, 705, 740], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.rectangle([688, 726, 693, 731], fill=rgba((138, 76, 44)), outline=rgba(OUTL))
    d.rectangle([696, 726, 701, 731], fill=rgba((138, 76, 44)), outline=rgba(OUTL))

    # 10b. Mage's Tower Outdoor Arcane Crystal Pedestal & Standing Rune Stone (x: 1396..1426, y: 686..726)
    d.ellipse([1396, 706, 1424, 722], fill=rgba(GRASS['dd']))
    d.ellipse([1398, 704, 1422, 720], fill=rgba((96, 102, 122)), outline=rgba(OUTL))
    d.ellipse([1401, 706, 1419, 718], outline=rgba((168, 122, 244)))
    # Faceted glowing arcane crystal spire on stone plinth
    d.polygon([(1410, 686), (1416, 700), (1413, 712), (1407, 712), (1404, 700)], fill=rgba((126, 98, 224)), outline=rgba(OUTL))
    d.polygon([(1410, 687), (1413, 700), (1410, 711), (1407, 700)], fill=rgba((164, 224, 255)))
    d.point((1410, 692), fill=rgba((250, 252, 255)))

    # 11. Volumetric 3/4-View Creek Watermill House, Elevated Sluice Flume & Wheel Pit (x: 470..536, y: 542..588)
    # Ground shadow & stone millrace foundation along West Creek Bank
    d.ellipse([468, 574, 534, 589], fill=rgba(GRASS['dd']))
    # 11a. Masonry Stone & Half-Timber Gear-House on West Bank (x: 472..506, y: 548..582)
    d.rectangle([472, 558, 506, 582], fill=rgba(STONE['b']), outline=rgba(OUTL))
    # Ashlar stone block courses & mortar highlights
    for sy_m in range(560, 580, 4):
        d.line([(473, sy_m), (505, sy_m)], fill=rgba(STONE['d']))
        for sx_m in range(476 + (sy_m % 8), 504, 8):
            d.line([(sx_m, sy_m), (sx_m, sy_m + 3)], fill=rgba(STONE['d']))
            d.point((sx_m + 1, sy_m + 1), fill=rgba(STONE['hl']))
    # Arched stone tailrace culvert opening at base of gear-house
    d.rounded_rectangle([477, 572, 487, 582], radius=3, fill=rgba((38, 28, 24)), outline=rgba(OUTL))
    d.line([(479, 580), (485, 580)], fill=rgba(WATER['l']))
    # Timber-framed upper gable & pitched cedar-shingle roof over gear-house (y: 542..560)
    d.polygon([(470, 558), (489, 543), (508, 558)], fill=rgba(LOG['b']), outline=rgba(OUTL))
    d.polygon([(472, 557), (489, 544), (489, 557)], fill=rgba(LOG['l']))
    d.line([(472, 557), (489, 544)], fill=rgba(LOG['hl']))
    for ry_s in (549, 553, 556):
        w_span = int((ry_s - 543) * 1.2)
        d.line([(489 - w_span, ry_s), (489 + w_span, ry_s)], fill=rgba(LOG['d']))
    # Visible brass drive-pulley & leather belt on south wall linking to Malik's Joinery
    d.ellipse([491, 563, 499, 571], fill=rgba((198, 152, 68)), outline=rgba(OUTL))
    d.point((495, 567), fill=rgba((244, 214, 118)))

    # 11b. Elevated Timber Aqueduct Sluice Flume on Trestle Posts (x: 498..532, y: 545..562)
    for tx_p in (502, 514):
        d.rectangle([tx_p, 552, tx_p + 3, 576], fill=rgba(WOOD['d']), outline=rgba(OUTL))
        d.line([(tx_p + 1, 553), (tx_p + 1, 575)], fill=rgba(WOOD['b']))
    # 3/4-View Wooden Flume Trough carrying rushing creek water over top of wheel
    d.rectangle([496, 546, 530, 553], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.line([(497, 547), (529, 547)], fill=rgba(WOOD['hl']))
    d.rectangle([498, 548, 529, 551], fill=rgba(WATER['b']))
    d.line([(499, 549), (528, 549)], fill=rgba(WATER['ll']))
    d.line([(504, 550), (526, 550)], fill=rgba(WATER['foam']))
    # Iron Sluice Gate Frame & Handwheel at (504, 543..553)
    d.rectangle([503, 543, 507, 553], fill=rgba((74, 78, 90)), outline=rgba(OUTL))
    d.ellipse([502, 539, 508, 545], outline=rgba((186, 62, 52)))

    # 11c. Heavy Timber A-Frame Wheel Bearings straddling the wheel pit (wheel center at 518, 566)
    # Far stone cheek wall behind wheel
    d.rectangle([508, 556, 528, 576], fill=rgba(STONE['d']), outline=rgba(OUTL))
    # Near heavy oak bearing beam & iron pillow-block journal at (506..522, 564..570)
    d.rectangle([504, 565, 520, 569], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.line([(505, 566), (519, 566)], fill=rgba(WOOD['hl']))

    # ---- Wooden Schoolhouse Swing Set (beside Schoolhouse: x=110..142, y=374..412, clear above sheep meadow) ----
    # Ground shadow & worn dirt patch under swing
    d.ellipse([112, 400, 140, 410], fill=rgba(PATH['b']))
    d.ellipse([116, 402, 136, 408], fill=rgba(PATH['l']))
    # Two timber A-frame side supports + crossbar
    for sx_a in (114, 138):
        d.line([(sx_a, 378), (sx_a - 4, 404)], fill=rgba(OUTL), width=4)
        d.line([(sx_a, 378), (sx_a + 4, 404)], fill=rgba(OUTL), width=4)
        d.line([(sx_a, 378), (sx_a - 4, 404)], fill=rgba(WOOD['b']), width=2)
        d.line([(sx_a, 378), (sx_a + 4, 404)], fill=rgba(WOOD['l']), width=2)
    d.rectangle([112, 376, 140, 380], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    d.line([(113, 377), (139, 377)], fill=rgba(WOOD['hl']))
    # Hemp swing ropes & wooden seat plank
    for rx_sw in (122, 130):
        d.line([(rx_sw, 380), (rx_sw, 398)], fill=rgba((186, 158, 108)), width=1)
    d.rectangle([120, 397, 132, 400], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    d.line([(121, 398), (131, 398)], fill=rgba(WOOD['hl']))

    # ---- Compact Villager-Scale Weaver's Clothesline T-Posts & Wicker Basket (north of Weaver Cottage: x=882..938, y=304..320) ----
    for px_cl, py_cl in ((882, 304), (934, 304), (886, 320), (938, 320)):
        # Ground shadow
        d.ellipse([px_cl - 3, py_cl + 1, px_cl + 4, py_cl + 4], fill=rgba(GRASS['dd']))
        # Compact weathered oak post (10px tall) + T-crossbar
        d.rectangle([px_cl - 1, py_cl - 9, px_cl + 1, py_cl + 2], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        d.line([(px_cl, py_cl - 8), (px_cl, py_cl + 1)], fill=rgba(WOOD['hl']))
        d.rectangle([px_cl - 2, py_cl - 9, px_cl + 2, py_cl - 7], fill=rgba(WOOD['l']), outline=rgba(OUTL))
    # Compact wicker laundry basket beside west post (870, 312)
    d.ellipse([869, 316, 879, 319], fill=rgba(GRASS['dd']))
    d.rectangle([870, 312, 878, 317], fill=rgba((168, 122, 66)), outline=rgba(OUTL))
    d.line([(871, 314), (877, 314)], fill=rgba((122, 84, 44)))
    d.ellipse([871, 310, 875, 313], fill=rgba((242, 236, 224)), outline=rgba(OUTL))
    d.ellipse([874, 310, 878, 313], fill=rgba((118, 158, 198)), outline=rgba(OUTL))

    for lx2, ly2 in lamps:
        d.ellipse([lx2 - 3, ly2 + 10, lx2 + 5, ly2 + 13], fill=rgba(GRASS['dd']))
        def _draw_lamp(td, _lx=lx2, _ly=ly2):
            td.rectangle([_lx, _ly - 4, _lx + 1, _ly + 11], fill=rgba((44, 40, 50)))
            td.rectangle([_lx - 2, _ly - 9, _lx + 3, _ly - 4], fill=rgba((255, 214, 104)))
            td.rectangle([_lx - 2, _ly - 9, _lx + 3, _ly - 4], outline=rgba((40, 34, 40)))
            td.line([(_lx - 3, _ly - 10), (_lx + 4, _ly - 10)], fill=rgba((40, 34, 40)))
            td.point((_lx, _ly - 7), fill=rgba((255, 250, 220)))
        if depth is not None:
            with depth.capture_region(lx2 - 5, ly2 - 12, lx2 + 7, ly2 + 13, base_y=ly2 + 11, snow=False) as (_im, od):
                _draw_lamp(od)
        else:
            _draw_lamp(d)
    # charming authentic scarecrow on wheat field
    sx, sy = 650, 350
    d.ellipse([sx - 6, sy + 5, sx + 8, sy + 9], fill=rgba((32, 16, 12), 190))
    def _draw_scarecrow(td):
        td.line([(sx, sy - 14), (sx, sy + 6)], fill=rgba((54, 28, 22)), width=2)
        td.line([(sx, sy - 14), (sx, sy + 6)], fill=rgba((116, 64, 40)), width=1)
        td.line([(sx - 8, sy - 4), (sx + 8, sy - 4)], fill=rgba((54, 28, 22)), width=2)
        for ox, oy in [(-8, -4), (-9, -3), (-9, -5), (8, -4), (9, -3), (9, -5)]:
            td.point((sx + ox, sy + oy), fill=rgba((244, 204, 94)))
        td.rectangle([sx - 4, sy - 7, sx + 4, sy + 2], fill=rgba((154, 48, 34)), outline=rgba(OUTL))
        td.line([(sx - 3, sy - 6), (sx + 3, sy - 6)], fill=rgba((192, 72, 52)))
        td.rectangle([sx - 3, sy - 2, sx - 1, sy], fill=rgba((128, 76, 46)))
        td.point((sx + 1, sy - 3), fill=rgba((234, 198, 122)))
        td.point((sx - 2, sy + 3), fill=rgba((242, 198, 86)))
        td.point((sx, sy + 3), fill=rgba((218, 162, 52)))
        td.point((sx + 2, sy + 3), fill=rgba((242, 198, 86)))
        td.ellipse([sx - 4, sy - 14, sx + 4, sy - 7], fill=rgba((212, 182, 134)), outline=rgba(OUTL))
        td.ellipse([sx - 3, sy - 13, sx + 3, sy - 8], fill=rgba((234, 208, 164)))
        td.point((sx - 2, sy - 10), fill=rgba((44, 26, 20)))
        td.point((sx + 2, sy - 10), fill=rgba((44, 26, 20)))
        td.line([(sx - 2, sy - 8), (sx + 2, sy - 8)], fill=rgba((44, 26, 20)))
        td.point((sx - 1, sy - 7), fill=rgba((44, 26, 20)))
        td.point((sx, sy - 7), fill=rgba((44, 26, 20)))
        td.point((sx + 1, sy - 7), fill=rgba((44, 26, 20)))
        td.ellipse([sx - 8, sy - 15, sx + 8, sy - 11], fill=rgba((182, 128, 42)), outline=rgba(OUTL))
        td.ellipse([sx - 7, sy - 15, sx + 7, sy - 12], fill=rgba((234, 186, 76)))
        td.polygon([(sx - 4, sy - 14), (sx + 4, sy - 14), (sx + 2, sy - 20), (sx - 3, sy - 19)], fill=rgba((214, 158, 54)), outline=rgba(OUTL))
        td.polygon([(sx - 3, sy - 14), (sx + 3, sy - 14), (sx + 1, sy - 19), (sx - 2, sy - 19)], fill=rgba((244, 204, 94)))
        td.line([(sx - 3, sy - 14), (sx + 3, sy - 14)], fill=rgba((34, 92, 108)))
    if depth is not None:
        with depth.capture_region(sx - 11, sy - 22, sx + 12, sy + 8, base_y=sy + 6, snow=False) as (_im, od):
            _draw_scarecrow(od)
    else:
        _draw_scarecrow(d)

    # ---- trees: trunks/shadows on ground, crowns on canopy ----------------
    canopy = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    trees = []  # (x, base_y, r, kind)
    trnd = random.Random(42)

    def add_forest(x0, x1, y0, y1, step=22, rmin=12, rmax=16):
        y = y0
        while y <= y1:
            x = x0 + trnd.randint(-6, 6)
            while x <= x1:
                trees.append((x + trnd.randint(-5, 5), y + trnd.randint(-4, 4), trnd.randint(rmin, rmax), 'oak'))
                x += step + trnd.randint(-3, 3)
            y += step - 6
    add_forest(-6, 30, 10, 864)                 # left
    add_forest(-6, 1550, 816, 880)              # bottom
    add_forest(1496, 1550, 10, 864)             # right
    add_forest(-6, 52, 16, 30, 26)              # top-left corner pocket
    add_forest(840, 1490, 12, 68, 22)           # top-right beyond lake
    # Reference oak clusters & standalone trees (carefully placed in open meadows between buildings & roads)
    standalone = [
        # Grove between Tavern/Plaza and Center Cabin
        (348, 150, 13), (364, 168, 14), (350, 190, 13),
        # Oaks between Center Cabin and Bakery
        (497, 158, 13), (497, 184, 13),
        # Grove between Bakery and Pier walkway
        (644, 156, 14), (668, 172, 13), (648, 190, 13),
        # Grove north of farmland (between Lakeside Ave y=222 and Farm Plots y=336)
        (516, 258, 13), (548, 254, 14), (582, 260, 13), (614, 256, 14),
        (534, 284, 14), (568, 288, 14), (602, 286, 13),
        # Other accent oaks (including open Village Green & Town Hall north park)
        (56, 304, 13), (302, 266, 13), (398, 272, 14), (452, 286, 13), (520, 466, 12), (700, 466, 12),
        # East District & South Meadow accent oaks (clear of all houses, workyards & fields)
        (960, 146, 14), (1196, 126, 13), (860, 286, 14), (996, 284, 14), (1120, 288, 13), (1440, 412, 13),
        (1216, 486, 14),
        (106, 580, 13), (316, 574, 13), (534, 574, 14), (796, 574, 13),
        (764, 736, 14), (1212, 726, 14)
    ]
    for x, y, r in standalone:
        trees.append((x, y, r, 'oak'))
    # Upper-right pine forest surrounding Thorold's Lumberjack Cabin & chopping clearing
    pines = [
        (1328, 84), (1350, 82), (1372, 86), (1394, 82), (1416, 84), (1438, 82), (1460, 86), (1482, 84),
        (1338, 106), (1362, 104), (1388, 104), (1414, 104), (1440, 104), (1466, 106), (1486, 110),
        (1484, 140), (1486, 166), (1484, 192), (1486, 218),
    ]
    for x, y in pines:
        trees.append((x, y, 13, 'pine'))

    # Guarantee zero trees overlap any building, farm/berry/lavender field, apiary, paddock, or workyard
    blocked_zones = []
    for (bcx, bcy), (bw, bh) in BUILDINGS.values():
        blocked_zones.append((bcx - bw / 2 - 12, bcy - bh / 2 - 12, bcx + bw / 2 + 12, bcy + bh / 2 + 12))
    # Exclude Widgetwick's 3 miniature Felyne paw-cottages so no tree trunks/canopies clip into them
    for _fcx, _fcy in ((326, 608), (960, 178), (1210, 730)):
        blocked_zones.append((_fcx - 36, _fcy - 38, _fcx + 36, _fcy + 36))
    blocked_zones.extend([
        (156, 134, 304, 266),   # Expanded Multi-Stall Market Plaza
        (504, 246, 740, 426),   # Main farm plots & expanded wheat field
        (784, 470, 954, 550),   # East Lavender & Herb Meadow
        (978, 470, 1134, 588),  # East Berry & Orchard Field + Cider Press
        (240, 688, 544, 796),   # South Shepherd's Pasture
        (1100, 134, 1198, 206), # Tove's Apiary Yard
        (690, 570, 750, 636),   # Soren's Amphitheater Bard Stage
        (482, 120, 598, 822),   # Connected River & northern visible half of South Pond
        (1080, 636, 1188, 768), # Monumental 3-Story Windmill Tower & Grinding Deck
        (784, 650, 816, 692),   # Village Stone Shrine & Belfry
        (1260, 210, 1550, 418), # Outskirt Stables Horse Paddock & East Highway
        (1312, 408, 1458, 474), # Scout Ragnar's Archery Training Range (South of East Highway)
        (286, 286, 384, 336),   # Outdoor Blacksmith Forge Yard
        (850, 150, 916, 206),   # Boatwright Shipyard
        (1388, 526, 1450, 600), # Potter's Beehive Dome Kiln & Wheel Yard
        (1388, 678, 1436, 738), # Cobbler's Hide-Stretching Yard
        (590, 784, 644, 892),   # South Forest Trail beside South Pond leading to Elven Village
        (-10, 628, 148, 694),   # West Highland Road leading from South Meadow Lane (y=660) to Duskhollow Village
    ])
    def _is_clear(tx, ty):
        for x0, y0, x1, y1 in blocked_zones:
            if x0 <= tx <= x1 and y0 <= ty <= y1:
                return False
        for (rx1, ry1), (rx2, ry2) in roads:
            dx, dy = rx2 - rx1, ry2 - ry1
            l2 = dx * dx + dy * dy
            if l2 == 0:
                d2 = (tx - rx1) ** 2 + (ty - ry1) ** 2
            else:
                proj = max(0.0, min(1.0, ((tx - rx1) * dx + (ty - ry1) * dy) / float(l2)))
                px, py = rx1 + proj * dx, ry1 + proj * dy
                d2 = (tx - px) ** 2 + (ty - py) ** 2
            if d2 <= 18.0 ** 2:
                return False
        return True
    trees = [t for t in trees if _is_clear(t[0], t[1])]
    # Dedicated Fruit-Bearing Apple Orchard Grove around Maren's Berry Field & East Orchard Barn
    apple_orchard = [
        (1002, 466, 13, 'apple'), (1052, 466, 13, 'apple'), (1104, 466, 13, 'apple'),
        (1002, 578, 12, 'apple'), (1094, 578, 13, 'apple'), (1096, 614, 12, 'apple')
    ]
    # Graceful Weeping Willow Trees draping along the creek banks
    creek_willows = [
        (474, 278, 13, 'willow'), (518, 326, 12, 'willow'), (540, 728, 13, 'willow')
    ]
    trees.extend(apple_orchard)
    trees.extend(creek_willows)
    trees.sort(key=lambda t: t[1])

    nav_rects = []
    for (x, y, r) in standalone:
        nav_rects.append([x - 5, y - 6, 10, 8])
    for (x, y) in pines:
        nav_rects.append([x - 5, y - 6, 10, 8])
    nav_rects.append([836, 0, 90, 76])

    arr = np.asarray(ground).copy()
    smul = th['shadow_mul']
    for (x, y, r, kind) in trees:
        # Cool textured ground shadow pool (offset bottom-right from sun at top-left)
        sw, shh = int(r * 1.45), max(4, int(r * 0.56))
        yy, xx = np.ogrid[-shh:shh + 1, -sw:sw + 1]
        m = (xx / float(sw)) ** 2 + (yy / float(shh)) ** 2 <= 1.0
        ys0, xs0 = y - shh + 3, x - sw + 5
        for (iy, ix) in zip(*np.nonzero(m)):
            ty, tx = ys0 + iy, xs0 + ix
            if 0 <= ty < H and 0 <= tx < W and not lm[ty, tx]:
                arr[ty, tx, :3] = (arr[ty, tx, :3].astype(np.float32) * smul).astype(np.uint8)
    ground = Image.fromarray(arr)
    d = ImageDraw.Draw(ground)

    for idx_t, (x, y, r, kind) in enumerate(trees):
        tseed = abs(x * 31 + y * 17 + idx_t * 13)
        if kind in ('oak', 'apple'):
            if kind == 'apple':
                # Fallen crimson & golden apples stay on ground (z: 0)
                for fax, fay, fac in ((x - 7, y + 1, (218, 46, 42)), (x + 6, y + 2, (238, 178, 52)), (x - 3, y + 3, (218, 46, 42))):
                    d.rectangle([fax, fay, fax + 1, fay + 1], fill=rgba(fac))
            def _draw_oak_trunk(td, _x=x, _y=y, _r=r, _k=kind, _ts=tseed):
                ps.draw_gnarled_trunk(td, _x, _y, _r, th['trunk'], th['moss'], blade_cols, _ts)
                if _k == 'apple' and (_x + _y) % 2 == 0:
                    th_l = int(_r * 0.9)
                    lx0, ly0, lx1, ly1 = _x + 3, _y - th_l - 4, _x + 9, _y + 2
                    td.line([(lx0, ly0), (lx1, ly1)], fill=rgba(WOOD['d']), width=1)
                    td.line([(lx0 + 3, ly0), (lx1 + 3, ly1)], fill=rgba(WOOD['l']), width=1)
                    for step_t in (0.2, 0.45, 0.7, 0.9):
                        rx_l = int(lx0 + (lx1 - lx0) * step_t)
                        ry_l = int(ly0 + (ly1 - ly0) * step_t)
                        td.line([(rx_l, ry_l), (rx_l + 3, ry_l)], fill=rgba(WOOD['hl']))
            if depth is not None:
                with depth.capture_region(x - 10, y - int(r * 1.2) - 8, x + 16, y + 4, base_y=y, snow=False) as (_im, od):
                    _draw_oak_trunk(od)
            else:
                _draw_oak_trunk(d)
            rv = tseed % 10
            ramp = th['oak_ramps'][0] if rv < 5 else (th['oak_ramps'][1] if rv < 8 else th['oak_ramps'][2])
            tile, ox, oy = ps.make_organic_oak_tile(
                r, ramp, th['trunk'], th['out_dark'], th['out_lit'], tseed, is_apple=(kind == 'apple'),
            )
        elif kind == 'willow':
            if depth is not None:
                with depth.capture_region(x - 10, y - int(r * 1.2) - 4, x + 10, y + 4, base_y=y, snow=False) as (_im, od):
                    ps.draw_gnarled_trunk(od, x, y, r, th['trunk'], th['moss'], blade_cols, tseed)
            else:
                ps.draw_gnarled_trunk(d, x, y, r, th['trunk'], th['moss'], blade_cols, tseed)
            tile, ox, oy = ps.make_organic_willow_tile(r, th['willow_ramp'], th['out_dark'], th['out_lit'], tseed)
        else:
            def _draw_pine_trunk(td, _x=x, _y=y):
                td.rectangle([_x - 2, _y - 6, _x + 1, _y], fill=rgba(th['trunk'][1]))
                td.line([(_x - 2, _y - 6), (_x - 2, _y)], fill=rgba(th['trunk'][2]))
                td.line([(_x + 1, _y - 6), (_x + 1, _y)], fill=rgba(th['trunk'][0]))
            if depth is not None:
                with depth.capture_region(x - 4, y - 8, x + 4, y + 2, base_y=y, snow=False) as (_im, od):
                    _draw_pine_trunk(od)
            else:
                _draw_pine_trunk(d)
            tile, ox, oy = ps.make_organic_pine_tile(r, th['pine_ramp'], th['out_dark'], th['out_lit'], tseed)
        _composite_clipped(canopy, tile, x - ox, y - oy)
        if depth is not None:
            depth.add_sprite(tile, x - ox, y - oy, base_y=y, channel='world', snow='canopy')

    # Lush multi-cluster shrubs (ground level)
    for bi, (bx, by) in enumerate((
        (60, 136), (178, 136), (404, 214), (524, 248), (776, 364), (896, 364), (262, 424),
        (354, 258), (590, 320), (736, 196), (356, 154), (832, 130), (636, 132),
    )):
        bramp = th['oak_ramps'][bi % 2]
        ps.draw_organic_bush(
            ground, bx, by, bramp, th['out_dark'], th['out_lit'],
            th['grass_ramp'][0], seed=800 + bi, berries=(bi % 3 == 0),
        )

    ground.save(os.path.join(OUT, f'village_reference_map{suffix}.png'))
    canopy.save(os.path.join(OUT, f'village_canopy{suffix}.png'))
    if suffix == '':
        with open(os.path.join(OUT, 'nav_extra_obstacles.json'), 'w') as f:
            json.dump(nav_rects, f)
    return path


def _composite_clipped(dst, src, x, y):
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    w = min(src.width - sx0, dst.width - dx0)
    h = min(src.height - sy0, dst.height - dy0)
    if w > 0 and h > 0:
        crop = src.crop((sx0, sy0, sx0 + w, sy0 + h))
        dst.alpha_composite(crop, (dx0, dy0))


def build_composite_base(theme_name='glade', suffix='', path_mask=None, depth=None):
    th = STYLE_THEMES[theme_name]
    P = th['path']
    blade_cols = (th['grass_blade_dark'], th['grass_blade_mid'], th['grass_blade_hi'])
    rock_cols = (STONE['d'], STONE['b'], STONE['hl'])
    flower_cols = [(248, 224, 96), (252, 246, 224), (232, 134, 108), (156, 206, 238)]
    ground = Image.open(os.path.join(OUT, f'village_reference_map{suffix}.png')).convert('RGBA')
    # Detect water pixels so dirt aprons never spill into lake or creek
    g_arr0 = np.asarray(ground)
    water_m = (g_arr0[:, :, 2].astype(np.int16) > g_arr0[:, :, 0].astype(np.int16) + 18) & (g_arr0[:, :, 2] > 60)
    # All 14 structures in authoritative main.tscn order
    order = [
        'c1', 'tavern', 'c_west', 'stall', 'stall_ne', 'stall_sw', 'fountain',
        'c3', 'c_bakery', 'c_carpenter', 'c_lodge',
        'c2', 'c_forge', 'barn', 'c4', 'c_weaver',
        'c_apiary', 'c_cartographer', 'c_carver',
        'c_merchant', 'c_craftsman', 'c_bard', 'c_farmhouse', 'c_otter',
        'c_orchard', 'c_potter', 'c_shepherd', 'c_livestock_barn', 'c_poultry_coop',
        'c_windmill', 'c_cobbler', 'c_mage_tower', 'c_chronicler', 'c_halvar_fenn',
        'c_outskirt_stables', 'c_schoolhouse'
    ]
    for idx_b, key in enumerate(order):
        if key in BFILE_MAP:
            fn = BFILE_MAP[key]
            path = os.path.join(OUT, fn)
            if os.path.exists(path):
                img = Image.open(path).convert('RGBA')
                bw, bh = img.size
                cx, cy = BUILDINGS[key][0]
                x0 = int(round(cx - bw / 2.0))
                y0 = int(round(cy - bh / 2.0))
                if key not in ('stall', 'stall_ne', 'stall_sw', 'fountain'):
                    # Fix 2: Trampled dirt apron wider than the building with organically frayed edges
                    ps.paint_building_dirt_apron(
                        ground, x0, y0, bw, bh,
                        dirt_tones={'b': P['b'], 'l': P['l'], 'd': P['d'], 'edge': P['d']},
                        blade_cols=blade_cols, seed=x0 * 13 + y0 * 7 + idx_b,
                        water_mask=water_m, pad_x=6, pad_top=3, pad_bot=7,
                    )
                # Fix 1: Crisp hard-pixel directional cast shadow (no blur, top-left sun -> bottom-right)
                ps.stamp_hard_pixel_shadow(ground, img, x0, y0, off=(4, 5), shadow_col=(14, 28, 26, 118))
                if depth is not None and key in ('stall', 'stall_ne', 'stall_sw', 'fountain'):
                    # Tall freestanding plaza props Y-sort directly above/behind villagers!
                    depth.add_sprite(img, x0, y0, base_y=y0 + bh - 2, channel='world', snow=False)
                else:
                    ground.alpha_composite(img, (x0, y0))
                    door_half = 24 if key in ('barn', 'c_outskirt_stables') else 16
                    if depth is not None and key != 'c_windmill':
                        depth.add_building_walls(
                            img, x0, y0,
                            door_ranges=[(bw // 2 - door_half, bw // 2 + door_half)],
                            back_h=12, front_h=8,
                        )
                    # Fix 3: Foreground grass tufts, ferns, wildflowers & mossy rocks overlapping lower wall corners
                    ps.draw_building_grounding_clumps(
                        ground, x0, y0, bw, bh,
                        blade_cols=blade_cols, moss_cols=th['moss'],
                        rock_cols=rock_cols, flower_cols=flower_cols,
                        seed=x0 * 17 + y0 * 11 + idx_b,
                        door_half=door_half if key != 'c_windmill' else 10,
                        depth=depth if key != 'c_windmill' else None,
                    )

    # ---- Distinctive 3/4-View Landmark Guild Architecture Overlays ----
    gd = ImageDraw.Draw(ground)

    # 1. Lakeside Tavern: Covered Timber Entrance Porch & East Lakefront Beer-Garden Pergola Deck
    # 1a. East Lakefront Timber Deck (336..366, 52..116) overlooking the lake
    gd.rectangle([336, 54, 366, 116], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    for dy_dk in range(58, 116, 5):
        gd.line([(337, dy_dk), (365, dy_dk)], fill=rgba(WOOD['d']))
        gd.line([(337, dy_dk + 1), (365, dy_dk + 1)], fill=rgba(WOOD['l']))
    # Two wooden beer-garden trestle benches & iron-hooped oak ale casks on the deck
    for by_bg in (68, 94):
        gd.rectangle([344, by_bg, 360, by_bg + 8], fill=rgba(WOOD['l']), outline=rgba(OUTL))
        gd.line([(345, by_bg + 1), (359, by_bg + 1)], fill=rgba(WOOD['hl']))
        gd.rectangle([344, by_bg - 3, 360, by_bg - 1], fill=rgba(WOOD['b']), outline=rgba(OUTL))
        gd.rectangle([344, by_bg + 9, 360, by_bg + 11], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    # Overhead Pergola Timber Trellis Beams & Climbing Green Hop Vines
    for px_pg, py_pg in ((337, 52), (362, 52), (337, 111), (362, 111)):
        gd.rectangle([px_pg, py_pg, px_pg + 3, py_pg + 6], fill=rgba(WOOD['d']), outline=rgba(OUTL))
        gd.point((px_pg + 1, py_pg + 1), fill=rgba(END['l']))
    for py_tr in (53, 63, 112):
        gd.rectangle([336, py_tr, 366, py_tr + 2], fill=rgba(WOOD['l']), outline=rgba(OUTL))
        gd.line([(337, py_tr), (365, py_tr)], fill=rgba(WOOD['hl']))
    for vx_h, vy_h in ((341, 54), (347, 53), (355, 54), (361, 55), (363, 62), (363, 74), (363, 88), (363, 102), (356, 112), (345, 112)):
        gd.ellipse([vx_h - 2, vy_h - 2, vx_h + 2, vy_h + 2], fill=rgba(LEAF[2]))
        gd.point((vx_h - 1, vy_h - 1), fill=rgba(LEAF[4]))
    # 1b. Tavern Front Covered Porch Gable & Hanging Iron-Bracket Ale Sign (208..252, 114..128)
    gd.polygon([(208, 123), (230, 112), (252, 123)], fill=rgba(LOG['b']), outline=rgba(OUTL))
    gd.polygon([(210, 122), (230, 113), (230, 122)], fill=rgba(LOG['l']))
    gd.line([(210, 122), (230, 113)], fill=rgba(LOG['hl']))
    gd.rectangle([210, 122, 213, 130], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    gd.rectangle([247, 122, 250, 130], fill=rgba(WOOD['b']), outline=rgba(OUTL))
    # Hanging Tavern Signboard on wrought-iron arm
    gd.line([(250, 122), (260, 122)], fill=rgba((52, 54, 64)), width=1)
    gd.rectangle([252, 123, 259, 129], fill=rgba((186, 128, 66)), outline=rgba(OUTL))
    gd.rectangle([254, 125, 257, 127], fill=rgba((246, 206, 92)))  # golden foaming tankard icon

    # 2. Town Hall & Library: Carved Limestone Clock/Bell Gable & Arched Stone Colonnade Porch
    # 2a. Raised Limestone Clock & Bell Gable above north wall (976..1016, 314..342)
    gd.rectangle([978, 324, 1014, 342], fill=rgba(STONE['l']), outline=rgba(OUTL))
    for cy_st in (328, 333, 338):
        gd.line([(979, cy_st), (1013, cy_st)], fill=rgba(STONE['d']))
    gd.polygon([(974, 325), (996, 311), (1018, 325)], fill=rgba((74, 86, 108)), outline=rgba(OUTL))
    gd.polygon([(976, 324), (996, 312), (996, 324)], fill=rgba((102, 118, 144)))
    gd.line([(976, 324), (996, 312)], fill=rgba((146, 162, 188)))
    # Brass Spire Finial & Illuminated Golden Clock Face at (996, 332)
    gd.line([(996, 306), (996, 311)], fill=rgba((232, 192, 84)), width=1)
    gd.point((996, 305), fill=rgba((255, 232, 128)))
    gd.ellipse([990, 326, 1002, 338], fill=rgba((248, 242, 224)), outline=rgba((176, 134, 54)))
    gd.line([(996, 332), (996, 328)], fill=rgba(OUTL))
    gd.line([(996, 332), (999, 333)], fill=rgba(OUTL))
    # 2b. Arched Stone Colonnade Entrance Porch (974..1018, 418..432) & Leaded Bay Window Sills
    gd.rectangle([976, 420, 1016, 425], fill=rgba(STONE['hl']), outline=rgba(OUTL))
    for col_x in (977, 986, 1004, 1013):
        gd.rectangle([col_x, 424, col_x + 3, 432], fill=rgba(STONE['l']), outline=rgba(STONE['o']))
        gd.line([(col_x + 1, 425), (col_x + 1, 431)], fill=rgba(STONE['hl']))
    for wx_th in (946, 1030):
        gd.rectangle([wx_th, 421, wx_th + 16, 426], fill=rgba((118, 164, 198)), outline=rgba(STONE['o']))
        gd.line([(wx_th + 8, 421), (wx_th + 8, 426)], fill=rgba(STONE['hl']))
        gd.line([(wx_th - 1, 427), (wx_th + 17, 427)], fill=rgba(STONE['hl']))

    # 3. Blacksmith Forge: Tapered Ashlar Stone Chimney Tower & Sloped Timber Forge Canopy Overhang
    # 3a. Heavy Tapered Stone Chimney Tower at NE corner (364..386, 306..346)
    gd.polygon([(364, 344), (367, 308), (383, 308), (386, 344)], fill=rgba(STONE['b']), outline=rgba(OUTL))
    gd.polygon([(365, 343), (368, 309), (374, 309), (373, 343)], fill=rgba(STONE['l']))
    for ch_y in (314, 322, 330, 338):
        gd.line([(366, ch_y), (384, ch_y)], fill=rgba(STONE['d']))
    # Wrought-iron structural tie bands & stone chimney crown
    gd.rectangle([366, 318, 384, 320], fill=rgba((56, 58, 68)))
    gd.rectangle([365, 332, 385, 334], fill=rgba((56, 58, 68)))
    gd.rectangle([365, 305, 385, 309], fill=rgba(STONE['hl']), outline=rgba(OUTL))
    gd.rectangle([369, 306, 381, 308], fill=rgba((42, 32, 30)))  # dark soot flue
    # 3b. Sloped Timber Forge Canopy Overhang linking indoor smithy to outdoor blast forge (296..360, 324..337)
    gd.rectangle([296, 325, 360, 336], fill=rgba(LOG['b']), outline=rgba(OUTL))
    gd.line([(297, 326), (359, 326)], fill=rgba(LOG['hl']))
    for sh_x in range(304, 360, 8):
        gd.line([(sh_x, 326), (sh_x, 335)], fill=rgba(LOG['d']))
    for post_fx in (298, 328, 357):
        gd.rectangle([post_fx, 335, post_fx + 2, 340], fill=rgba(WOOD['d']), outline=rgba(OUTL))

    # 3c. Three Miniature Felyne Paw-Cottages nestled cleanly in grassy lots near Widgetwick roads!
    felyne_homes = [
        ('felyne_ginger',  326, 608, (206, 66, 56)),   # Between Merchant & Craftsman (Bakery Assistant)
        ('felyne_cobalt',  960, 178, (68, 128, 186)),  # Between Carpenter & Apiary (Smith & Carpenter Assistant)
        ('felyne_peaches', 1210, 730, (84, 146, 86)),  # Between Windmill & East Road (Farm & Orchard Assistant)
    ]
    for _fkey, fcx, fcy, fcush in felyne_homes:
        fw, fh = 56, 54
        fx0, fy0 = fcx - fw // 2, fcy - fh // 2
        ps.paint_building_dirt_apron(
            ground, fx0, fy0, fw, fh,
            dirt_tones={'b': P['b'], 'l': P['l'], 'd': P['d'], 'edge': P['d']},
            blade_cols=blade_cols, seed=fcx * 13 + fcy,
            water_mask=water_m, pad_x=5, pad_top=3, pad_bot=6,
        )
        gd = ImageDraw.Draw(ground)
        # Soft dirt doorstep connector to the main village road right below
        stub_h = 22 if _fkey == 'felyne_peaches' else 18
        gd.rectangle([fcx - 10, fy0 + fh - 2, fcx + 10, fy0 + fh + stub_h], fill=rgba(P['b']))
        gd.line([(fcx - 10, fy0 + fh), (fcx - 10, fy0 + fh + stub_h - 1)], fill=rgba(P['d']))
        gd.line([(fcx + 10, fy0 + fh), (fcx + 10, fy0 + fh + stub_h - 1)], fill=rgba(P['d']))
        # Crisp hard-pixel directional cast shadow onto apron/grass
        fsh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(fsh).rectangle([fx0 + 4, fy0 + 5, fx0 + fw + 4, fy0 + fh + 5], fill=(14, 28, 26, 118))
        ground.alpha_composite(fsh)
        gd = ImageDraw.Draw(ground)
        # Cozy mini cedar-log walls matching Widgetwick cabin construction!
        gd.rectangle([fx0, fy0, fx0 + fw, fy0 + fh], fill=rgba(LOG['b']), outline=rgba(OUTL))
        # Stacked horizontal log courses on back & front walls
        for ly_f in range(fy0 + 1, fy0 + 14, 3):
            gd.line([(fx0 + 1, ly_f), (fx0 + fw - 1, ly_f)], fill=rgba(LOG['hl']))
            gd.line([(fx0 + 1, ly_f + 2), (fx0 + fw - 1, ly_f + 2)], fill=rgba(LOG['d']))
        for ly_f in (fy0 + fh - 6, fy0 + fh - 3):
            gd.line([(fx0 + 1, ly_f), (fx0 + fw - 1, ly_f)], fill=rgba(LOG['hl']))
        # Timber side posts + notched log corner end-grain rings (matching Widgetwick cabins!)
        gd.rectangle([fx0 + 1, fy0 + 14, fx0 + 5, fy0 + fh - 6], fill=rgba(LOG['b']), outline=rgba(LOG['d']))
        gd.rectangle([fx0 + fw - 5, fy0 + 14, fx0 + fw - 1, fy0 + fh - 6], fill=rgba(LOG['d']), outline=rgba(OUTL))
        for cx_l, cy_l in ((fx0 + 2, fy0 + 2), (fx0 + fw - 2, fy0 + 2), (fx0 + 2, fy0 + fh - 2), (fx0 + fw - 2, fy0 + fh - 2)):
            gd.ellipse([cx_l - 3, cy_l - 3, cx_l + 3, cy_l + 3], fill=rgba((214, 178, 128)), outline=rgba(OUTL))
            gd.point((cx_l, cy_l), fill=rgba(LOG['d']))
        # Two arched warm glowing mullioned windows on back wall
        for wx_f in (fx0 + 10, fx0 + fw - 19):
            gd.rounded_rectangle([wx_f, fy0 + 3, wx_f + 9, fy0 + 12], radius=3, fill=rgba((248, 218, 134)), outline=rgba(OUTL))
            gd.line([(wx_f + 4, fy0 + 4), (wx_f + 4, fy0 + 11)], fill=rgba(LOG['d']))
            gd.line([(wx_f + 1, fy0 + 7), (wx_f + 8, fy0 + 7)], fill=rgba(LOG['d']))
            gd.point((wx_f + 2, fy0 + 5), fill=rgba((255, 250, 224)))
        # Honey-oak interior floorboards with staggered plank joints
        gd.rectangle([fx0 + 6, fy0 + 15, fx0 + fw - 6, fy0 + fh - 7], fill=rgba((168, 124, 78)), outline=rgba(LOG['d']))
        for idx_p, py_f in enumerate(range(fy0 + 19, fy0 + fh - 8, 4)):
            gd.line([(fx0 + 7, py_f - 3), (fx0 + fw - 7, py_f - 3)], fill=rgba((186, 142, 92)))
            gd.line([(fx0 + 7, py_f), (fx0 + fw - 7, py_f)], fill=rgba((134, 96, 56)))
            jx = fx0 + 12 + ((idx_p * 11) % 24)
            gd.line([(jx, py_f - 3), (jx, py_f)], fill=rgba((134, 96, 56)))
        # Cute crimson-gold woven rug
        gd.rectangle([fcx - 11, fcy - 1, fcx + 11, fcy + 13], fill=rgba((186, 66, 54)), outline=rgba((232, 192, 86)))
        gd.rectangle([fcx - 8, fcy + 2, fcx + 8, fcy + 10], outline=rgba((224, 152, 72)))
        # Braided wicker plaid cat-basket bed on left + tiny tea table & milk bowl on right!
        bx_f, by_f = fx0 + 9, fy0 + 18
        gd.ellipse([bx_f, by_f, bx_f + 16, by_f + 15], fill=rgba(LOG['b']), outline=rgba(OUTL))
        gd.ellipse([bx_f + 2, by_f + 2, bx_f + 14, by_f + 13], fill=rgba(fcush))
        gd.line([(bx_f + 3, by_f + 7), (bx_f + 13, by_f + 7)], fill=rgba((246, 232, 198)))
        gd.line([(bx_f + 8, by_f + 3), (bx_f + 8, by_f + 12)], fill=rgba((246, 232, 198)))
        gd.ellipse([bx_f + 4, by_f + 3, bx_f + 12, by_f + 6], fill=rgba((252, 246, 230)))
        gd.rectangle([fx0 + fw - 21, fy0 + 20, fx0 + fw - 9, fy0 + 30], fill=rgba(WOOD['l']), outline=rgba(OUTL))
        gd.ellipse([fx0 + fw - 17, fy0 + 22, fx0 + fw - 13, fy0 + 26], fill=rgba((248, 224, 146)), outline=rgba(OUTL))
        # South timber threshold + paw-print doormat!
        gd.rectangle([fcx - 8, fy0 + fh - 8, fcx + 8, fy0 + fh], fill=rgba(P['b']))
        gd.line([(fcx - 8, fy0 + fh - 7), (fcx + 8, fy0 + fh - 7)], fill=rgba(LOG['d']))
        gd.ellipse([fcx - 4, fy0 + fh - 5, fcx + 4, fy0 + fh - 1], fill=rgba((214, 148, 76)))
        ps.draw_building_grounding_clumps(
            ground, fx0, fy0, fw, fh,
            blade_cols=blade_cols, moss_cols=th['moss'],
            rock_cols=rock_cols, flower_cols=flower_cols,
            seed=fcx * 19 + fcy, door_half=10, depth=depth,
        )
        gd = ImageDraw.Draw(ground)

    # 3d. Rustic Widgetwick Cedar-Log Wayposts & Hanging Lanterns framing the South Forest Path to Imladris Glade!
    for wpx, wpy in ((596, 796), (632, 796)):
        gd.ellipse([wpx - 6, wpy + 2, wpx + 7, wpy + 7], fill=rgba((22, 44, 24)))
        def _draw_wp_s(td, _x=wpx, _y=wpy):
            td.rounded_rectangle([_x - 5, _y - 2, _x + 5, _y + 5], radius=2, fill=rgba((136, 132, 120)), outline=rgba(OUTL))
            td.line([(_x - 4, _y - 1), (_x + 4, _y - 1)], fill=rgba((186, 182, 168)))
            td.rectangle([_x - 3, _y - 18, _x + 3, _y - 1], fill=rgba(LOG['b']), outline=rgba(OUTL))
            td.line([(_x - 1, _y - 17), (_x - 1, _y - 2)], fill=rgba(LOG['hl']))
            td.rectangle([_x - 4, _y - 20, _x + 4, _y - 17], fill=rgba(LOG['d']), outline=rgba(OUTL))
            td.ellipse([_x - 2, _y - 24, _x + 2, _y - 19], fill=rgba((254, 224, 128)), outline=rgba(OUTL))
            td.point((_x - 1, _y - 22), fill=rgba((255, 255, 244)))
            if _x == 596:
                td.polygon([(580, 782), (593, 782), (593, 788), (580, 788), (577, 785)], fill=rgba(WOOD['l']), outline=rgba(OUTL))
                td.line([(581, 783), (592, 783)], fill=rgba((232, 198, 146)))
        if depth is not None:
            with depth.capture_region(wpx - 22, wpy - 26, wpx + 8, wpy + 7, base_y=wpy + 5, snow=False) as (_im, od):
                _draw_wp_s(od)
        else:
            _draw_wp_s(gd)

    # 3e. Rustic Cedar-Log Wayposts & Signpost framing the West Highland Road to Duskhollow Village (y=660)!
    for wpx, wpy in ((100, 642), (100, 678)):
        gd.ellipse([wpx - 6, wpy + 2, wpx + 7, wpy + 7], fill=rgba((22, 44, 24)))
        def _draw_wp_w(td, _x=wpx, _y=wpy):
            td.rounded_rectangle([_x - 5, _y - 2, _x + 5, _y + 5], radius=2, fill=rgba((136, 132, 120)), outline=rgba(OUTL))
            td.line([(_x - 4, _y - 1), (_x + 4, _y - 1)], fill=rgba((186, 182, 168)))
            td.rectangle([_x - 3, _y - 18, _x + 3, _y - 1], fill=rgba(LOG['b']), outline=rgba(OUTL))
            td.line([(_x - 1, _y - 17), (_x - 1, _y - 2)], fill=rgba(LOG['hl']))
            td.rectangle([_x - 4, _y - 20, _x + 4, _y - 17], fill=rgba(LOG['d']), outline=rgba(OUTL))
            td.ellipse([_x - 2, _y - 24, _x + 2, _y - 19], fill=rgba((254, 224, 128)), outline=rgba(OUTL))
            td.point((_x - 1, _y - 22), fill=rgba((255, 255, 244)))
            if _y == 642:
                td.polygon([(84, 628), (97, 628), (97, 634), (84, 634), (81, 631)], fill=rgba(WOOD['l']), outline=rgba(OUTL))
                td.line([(85, 629), (96, 629)], fill=rgba((232, 198, 146)))
        if depth is not None:
            with depth.capture_region(wpx - 22, wpy - 26, wpx + 8, wpy + 7, base_y=wpy + 5, snow=False) as (_im, od):
                _draw_wp_w(od)
        else:
            _draw_wp_w(gd)

    comp_path = os.path.join(OUT, f'village_composite_base{suffix}.png')
    ground.save(comp_path)
    print(f'Composited base saved to {comp_path} ({ground.size})')


def build_roofs_overlay(depth=None):
    """Generates app/assets/village_roofs.png (1536x864 RGBA) AND per-building Y-sorted roof layers:
    3/4-view pitched shingle roofs aligned with every building in BUILDINGS,
    leaving the lower front log wall & doorway visible for a crisp RPG roof toggle.
    """
    roofs = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    from depth_layers import OffsetDraw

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
        'cedar': {
            'o': (42, 22, 24), 'd': (88, 48, 36), 'b': (122, 68, 44),
            'l': (152, 90, 56), 'hl': (184, 120, 76), 'ridge': (198, 142, 92)
        },
        'slate': {
            'o': (26, 30, 42), 'd': (54, 66, 86), 'b': (74, 90, 114),
            'l': (96, 114, 140), 'hl': (130, 150, 176), 'ridge': (154, 170, 192)
        },
        'red': {
            'o': (48, 18, 22), 'd': (108, 38, 36), 'b': (142, 54, 46),
            'l': (172, 74, 58), 'hl': (200, 102, 78), 'ridge': (210, 132, 94)
        },
        'moss': {
            'o': (24, 38, 30), 'd': (52, 82, 54), 'b': (72, 106, 66),
            'l': (94, 132, 80), 'hl': (126, 162, 102), 'ridge': (154, 178, 118)
        },
        'iron': {
            'o': (24, 24, 30), 'd': (52, 52, 62), 'b': (70, 72, 84),
            'l': (92, 94, 108), 'hl': (120, 124, 138), 'ridge': (144, 148, 160)
        },
        'plum': {
            'o': (36, 22, 40), 'd': (78, 48, 82), 'b': (102, 66, 106),
            'l': (128, 88, 132), 'hl': (158, 118, 160), 'ridge': (176, 142, 178)
        },
    }

    STYLE_MAP = {
        'tavern': ('slate', True, True),
        'c_lodge': ('slate', True, False),
        'c_chronicler': ('slate', False, True),
        'c_cartographer': ('slate', False, True),
        'c_mage_tower': ('plum', True, False),
        'barn': ('red', False, False),
        'c_orchard': ('red', False, False),
        'c_bakery': ('red', False, True),
        'c_potter': ('red', False, True),
        'c_merchant': ('red', False, True),
        'c_schoolhouse': ('red', False, True),
        'c_west': ('moss', False, True),
        'c_apiary': ('moss', False, True),
        'c_shepherd': ('moss', False, True),
        'c_livestock_barn': ('red', False, False),
        'c_poultry_coop': ('cedar', False, False),
        'c_farmhouse': ('plum', True, True),
        'c_otter': ('slate', True, True),
        'c_halvar_fenn': ('moss', True, True),
        'c_forge': ('iron', False, False),
        'c_weaver': ('plum', True, True),
        'c_outskirt_stables': ('cedar', True, False),
        'c4': ('cedar', True, True),
    }

    SKIP_KEYS = {'stall', 'stall_ne', 'stall_sw', 'fountain', 'c_mage_tower'}

    order = [
        'c1', 'tavern', 'c_west',
        'c3', 'c_bakery', 'c_carpenter', 'c_lodge',
        'c2', 'c_forge', 'barn', 'c4', 'c_weaver',
        'c_apiary', 'c_cartographer', 'c_carver',
        'c_merchant', 'c_craftsman', 'c_bard', 'c_farmhouse', 'c_otter',
        'c_orchard', 'c_potter', 'c_shepherd', 'c_livestock_barn', 'c_poultry_coop',
        'c_windmill', 'c_cobbler', 'c_mage_tower', 'c_chronicler', 'c_halvar_fenn',
        'c_outskirt_stables', 'c_schoolhouse'
    ]

    for idx, key in enumerate(order):
        if key in SKIP_KEYS or key not in BUILDINGS:
            continue
        (cx, cy), (bw, bh) = BUILDINGS[key]
        x0 = int(round(cx - bw / 2.0))
        y0 = int(round(cy - bh / 2.0))

        style_name, has_dormer, has_chimney = STYLE_MAP.get(key, ('cedar', False, True))
        pal = PALETTES[style_name]
        rnd = random.Random(idx * 97 + bw * 13 + bh)

        # True 3/4-View Angled Medieval Hip Roof + Visible Cozy Half-Timbered Front Facade!
        bx0 = max(0, x0)
        bx1 = min(W - 1, x0 + bw - 1)
        by_bot = min(H - 1, y0 + bh - 1)
        is_inn = (key == 'tavern' or bw >= 180)
        is_forge = (key == 'c_forge')
        facade_h = 22 if is_inn else (18 if bh <= 72 else 20)
        eave_y = by_bot - facade_h
        ex0 = max(0, bx0 - 5)
        ex1 = min(W - 1, bx1 + 5)
        ry0 = max(0, y0 - 8)
        ry1 = eave_y + 2
        rw = ex1 - ex0 + 1
        rh = ry1 - ry0 + 1
        ridge_y = ry0 + max(10, int(rh * 0.34))
        hip_in = min(14, max(7, bw // 9))
        rx0 = ex0 + hip_in
        rx1 = ex1 - hip_in

        def _draw_one_roof(d):
            # 1. Visible 3/4-View Cozy Medieval Half-Timbered & Stone-Plinth Front Facade (y = eave_y .. by_bot)
            d.rectangle([bx0, eave_y, bx1, by_bot], fill=rgba((224, 212, 188) if not is_forge else STONE['b']), outline=rgba(OUTL))
            if is_forge:
                for sy_f in range(eave_y + 4, by_bot, 5):
                    d.line([(bx0 + 1, sy_f), (bx1 - 1, sy_f)], fill=rgba(STONE['d']))
                    for sx_f in range(bx0 + 6 + (sy_f % 2) * 5, bx1 - 2, 11):
                        d.line([(sx_f, sy_f - 4), (sx_f, sy_f)], fill=rgba(STONE['d']))
            else:
                # Warm timber framing + cream plaster infill + stone plinth base
                d.rectangle([bx0 + 1, eave_y + 1, bx1 - 1, eave_y + 6], fill=rgba((198, 184, 162)))
                d.rectangle([bx0, by_bot - 5, bx1, by_bot], fill=rgba(STONE['b']), outline=rgba(OUTL))
                d.line([(bx0 + 1, by_bot - 4), (bx1 - 1, by_bot - 4)], fill=rgba(STONE['l']))
                for sx_p in range(bx0 + 7, bx1 - 2, 10):
                    d.line([(sx_p, by_bot - 4), (sx_p, by_bot - 1)], fill=rgba(STONE['d']))
                for tx_m in range(bx0 + 22, bx1 - 16, 26):
                    d.line([(tx_m, eave_y + 1), (tx_m, by_bot - 5)], fill=rgba(WOOD['b']), width=2)
            for tx_c in (bx0, bx1 - 3):
                d.rectangle([tx_c, eave_y, tx_c + 3, by_bot], fill=rgba(WOOD['b']), outline=rgba(OUTL))
                d.line([(tx_c + 1, eave_y + 1), (tx_c + 1, by_bot - 1)], fill=rgba(WOOD['hl']))
            # Soft eave drop shadow cast onto front facade
            d.rectangle([bx0 + 1, eave_y, bx1 - 1, eave_y + 4], fill=(20, 12, 16, 130))

            # Recessed Arched Oak Cottage Doorway!
            dcx = int(cx)
            dw_h = 11 if is_inn else (10 if key in ('barn', 'c_outskirt_stables') else 8)
            dh_v = min(facade_h - 3, 17 if is_inn else 15)
            d.rounded_rectangle([dcx - dw_h - 2, by_bot - dh_v - 2, dcx + dw_h + 2, by_bot], radius=dw_h, fill=rgba(WOOD['d']), outline=rgba(OUTL))
            d.rounded_rectangle([dcx - dw_h, by_bot - dh_v, dcx + dw_h, by_bot], radius=dw_h - 2, fill=rgba(WOOD['b']), outline=rgba(OUTL))
            for lx_p in range(dcx - dw_h + 3, dcx + dw_h - 1, 4):
                d.line([(lx_p, by_bot - dh_v + 2), (lx_p, by_bot - 1)], fill=rgba(WOOD['d']))
            d.line([(dcx, by_bot - dh_v + 1), (dcx, by_bot - 1)], fill=rgba(OUTL))
            d.point((dcx + 3, by_bot - 7), fill=rgba((246, 212, 92)))

            # Warm Glowing Shuttered Cottage Windows flanking doorway!
            def draw_rwin(wx_c, wy_c, ww=11, wh=9):
                wx0, wy0 = wx_c - ww // 2, wy_c - wh // 2
                # Cozy wooden shutters left & right
                sh_c = pal['b']
                d.rectangle([wx0 - 4, wy0, wx0 - 1, wy0 + wh], fill=rgba(sh_c), outline=rgba(OUTL))
                d.rectangle([wx0 + ww + 1, wy0, wx0 + ww + 4, wy0 + wh], fill=rgba(sh_c), outline=rgba(OUTL))
                d.rectangle([wx0 - 1, wy0 - 1, wx0 + ww + 1, wy0 + wh + 1], fill=rgba(WOOD['d']), outline=rgba(OUTL))
                g_bg = (248, 126, 38) if is_forge else (248, 202, 92)
                g_hi = (255, 212, 102) if is_forge else (255, 240, 158)
                d.rectangle([wx0, wy0, wx0 + ww, wy0 + wh], fill=rgba(g_bg))
                d.rectangle([wx0 + 1, wy0 + 1, wx0 + ww - 2, wy0 + wh - 2], fill=rgba(g_hi))
                d.line([(wx_c, wy0), (wx_c, wy0 + wh)], fill=rgba(WOOD['o']))
                d.line([(wx0, wy_c), (wx0 + ww, wy_c)], fill=rgba(WOOD['o']))
                d.rectangle([wx0 - 2, wy0 + wh, wx0 + ww + 2, wy0 + wh + 2], fill=rgba(WOOD['l']), outline=rgba(OUTL))

            wy_mid = eave_y + facade_h // 2 + 1
            if is_inn:
                for wx_t in (bx0 + 28, bx0 + 62, bx0 + 96, bx1 - 96, bx1 - 62, bx1 - 28):
                    if abs(wx_t - dcx) > dw_h + 10:
                        draw_rwin(wx_t, wy_mid, ww=12, wh=9)
            elif key == 'barn':
                # Classic timber X-bracing on double barn door + two cozy stable lanterns/windows
                d.line([(dcx - dw_h + 2, by_bot - dh_v + 4), (dcx - 1, by_bot - 2)], fill=rgba(WOOD['l']), width=1)
                d.line([(dcx - 1, by_bot - dh_v + 4), (dcx - dw_h + 2, by_bot - 2)], fill=rgba(WOOD['l']), width=1)
                d.line([(dcx + 1, by_bot - dh_v + 4), (dcx + dw_h - 2, by_bot - 2)], fill=rgba(WOOD['l']), width=1)
                d.line([(dcx + dw_h - 2, by_bot - dh_v + 4), (dcx + 1, by_bot - 2)], fill=rgba(WOOD['l']), width=1)
                for wx_b in (bx0 + 13, bx1 - 13):
                    if abs(wx_b - dcx) > dw_h + 6:
                        draw_rwin(wx_b, wy_mid, ww=7, wh=7)
            elif bw >= 76:
                lw = dcx - dw_h - 6 - (bx0 + 6)
                rw_s = (bx1 - 6) - (dcx + dw_h + 6)
                if lw >= 16:
                    draw_rwin(bx0 + 6 + lw // 2, wy_mid, ww=10, wh=8)
                if rw_s >= 16:
                    draw_rwin(dcx + dw_h + 6 + rw_s // 2, wy_mid, ww=10, wh=8)

            # 2. Properly Angled 3/4-View Trapezoidal Hip Roof (shaded North slope, sunlit South slope!)
            d.polygon([(ex0 + 2, ry0 + 4), (rx0, ry0), (rx1, ry0), (ex1 - 2, ry0 + 4), (ex1, ridge_y), (ex0, ridge_y)],
                      fill=rgba(pal['d']), outline=rgba(pal['o']))
            d.polygon([(ex0, ry1), (rx0, ridge_y), (rx0, ry0), (ex0 + 2, ry0 + 4)], fill=rgba(pal['l']), outline=rgba(pal['o']))
            d.polygon([(ex1, ry1), (rx1, ridge_y), (rx1, ry0), (ex1 - 2, ry0 + 4)], fill=rgba(pal['d']), outline=rgba(pal['o']))
            d.polygon([(rx0, ridge_y), (rx1, ridge_y), (ex1, ry1), (ex0, ry1)], fill=rgba(pal['b']), outline=rgba(pal['o']))

            # 3. Weathered staggered shingle courses on shaded north slope (+ moss flecks)
            for row_i, sy in enumerate(range(ry0 + 2, ridge_y - 1, 5)):
                t_n = (sy - ry0) / max(1.0, float(ridge_y - ry0))
                lx0 = int(rx0 - t_n * hip_in + 2)
                lx1 = int(rx1 + t_n * hip_in - 2)
                sh = min(5, ridge_y - 1 - sy)
                if sh <= 0 or lx1 <= lx0:
                    continue
                offset = (row_i % 2) * 4
                for sx in range(lx0 - offset, lx1, 7):
                    sa, sb = max(lx0, sx), min(lx1, sx + 6)
                    if sb > sa:
                        rv = rnd.random()
                        col = pal['d'] if rv < 0.58 else (pal['b'] if rv < 0.88 else shade(pal['d'], 0.84))
                        d.rectangle([sa, sy, sb, sy + sh - 1], fill=rgba(col))
                        d.line([(sa, sy + sh - 1), (sb, sy + sh - 1)], fill=rgba(pal['o']))
                        d.line([(sb, sy), (sb, sy + sh - 1)], fill=rgba(pal['o']))
                        if rv > 0.92 and sb - sa >= 3:
                            d.point((sa + 1, sy + sh - 2), fill=rgba((58, 96, 48)))

            # 4. Sunlit staggered shingle courses on South front slope
            for row_i, sy in enumerate(range(ridge_y + 2, ry1 - 1, 5)):
                t_s = (sy - ridge_y) / max(1.0, float(ry1 - ridge_y))
                lx0 = int(rx0 - t_s * hip_in + 2)
                lx1 = int(rx1 + t_s * hip_in - 2)
                sh = min(5, ry1 - 1 - sy)
                if sh <= 0 or lx1 <= lx0:
                    continue
                offset = (row_i % 2) * 4
                for sx in range(lx0 - offset, lx1, 7):
                    sa, sb = max(lx0, sx), min(lx1, sx + 6)
                    if sb > sa:
                        r_val = rnd.random()
                        col = pal['l'] if r_val < 0.54 else (pal['b'] if r_val < 0.84 else (pal['hl'] if r_val < 0.95 else pal['d']))
                        d.rectangle([sa, sy, sb, sy + sh - 1], fill=rgba(col))
                        d.line([(sa + 1, sy), (sb - 1, sy)], fill=rgba(pal['hl']))
                        d.line([(sa, sy + sh - 1), (sb, sy + sh - 1)], fill=rgba(pal['o']))
                        d.line([(sb, sy), (sb, sy + sh - 1)], fill=rgba(pal['d']))
                        if r_val < 0.07 and sb - sa >= 3:
                            d.point((sa + 1, sy + 1), fill=rgba((62, 98, 48)))

            # 5. Diagonal timber hip-beams, notched eave fascia & sculpted ridge crest with finials!
            d.line([(rx0, ridge_y), (ex0, ry1)], fill=rgba(OUTL), width=4)
            d.line([(rx0, ridge_y), (ex0, ry1)], fill=rgba(WOOD['l']), width=2)
            d.line([(rx1, ridge_y), (ex1, ry1)], fill=rgba(OUTL), width=4)
            d.line([(rx1, ridge_y), (ex1, ry1)], fill=rgba(WOOD['d']), width=2)
            d.rectangle([ex0, ry1 - 2, ex1, ry1 + 1], fill=rgba(WOOD['b']), outline=rgba(OUTL))
            d.line([(ex0 + 1, ry1 - 1), (ex1 - 1, ry1 - 1)], fill=rgba(WOOD['hl']))
            d.rectangle([rx0 - 1, ridge_y - 2, rx1 + 1, ridge_y + 1], fill=rgba(pal['ridge']), outline=rgba(pal['o']))
            d.line([(rx0, ridge_y - 1), (rx1, ridge_y - 1)], fill=rgba(pal['hl']))
            for fx_r in (rx0, rx1):
                d.rectangle([fx_r - 2, ridge_y - 4, fx_r + 2, ridge_y + 1], fill=rgba(WOOD['l']), outline=rgba(OUTL))
                d.point((fx_r, ridge_y - 3), fill=rgba(WOOD['hl']))

            # 6. Optional charming dormer window on wider buildings (south slope)
            if has_dormer and bw >= 96 and (ry1 - ridge_y) >= 18:
                dm_xs = [cx - 42, cx + 42] if bw >= 170 else [cx]
                for dmx in dm_xs:
                    dmx = int(dmx)
                    dmy = ridge_y + 4
                    d.rectangle([dmx - 6, dmy + 13, dmx + 9, dmy + 15], fill=(16, 12, 18, 120))
                    d.rectangle([dmx - 7, dmy + 3, dmx + 7, dmy + 13], fill=rgba(WOOD['b']), outline=rgba(OUTL))
                    d.rectangle([dmx - 4, dmy + 5, dmx + 4, dmy + 11], fill=rgba((246, 208, 124)), outline=rgba(OUTL))
                    d.line([(dmx, dmy + 5), (dmx, dmy + 11)], fill=rgba(WOOD['d']))
                    d.line([(dmx - 4, dmy + 8), (dmx + 4, dmy + 8)], fill=rgba(WOOD['d']))
                    d.polygon([(dmx - 9, dmy + 4), (dmx, dmy - 2), (dmx + 9, dmy + 4)], fill=rgba(pal['l']), outline=rgba(pal['o']))
                    d.line([(dmx - 8, dmy + 4), (dmx, dmy - 1)], fill=rgba(pal['hl']))

            # 7. Proud 3D ashlar stone chimney rising cleanly ABOVE the roof ridge!
            if has_chimney:
                ch_x = rx1 - 18 if (idx % 2 == 0) else rx0 + 8
                ch_y = ry0 - 7
                d.rectangle([ch_x + 3, ch_y + 13, ch_x + 14, ch_y + 18], fill=(16, 12, 18, 120))
                d.rectangle([ch_x, ch_y, ch_x + 11, ch_y + 15], fill=rgba(STONE['b']), outline=rgba(OUTL))
                d.rectangle([ch_x + 1, ch_y + 1, ch_x + 5, ch_y + 14], fill=rgba(STONE['l']))
                d.line([(ch_x + 1, ch_y + 5), (ch_x + 10, ch_y + 5)], fill=rgba(STONE['d']))
                d.line([(ch_x + 1, ch_y + 10), (ch_x + 10, ch_y + 10)], fill=rgba(STONE['d']))
                d.rectangle([ch_x - 1, ch_y - 2, ch_x + 12, ch_y + 1], fill=rgba(STONE['hl']), outline=rgba(OUTL))
                d.rectangle([ch_x + 2, ch_y - 1, ch_x + 9, ch_y], fill=rgba((40, 30, 28)))

            # Landmark crowns paired cleanly with their parent building roof!
            if key == 'c_lodge':
                d.rectangle([978, 324, 1014, 342], fill=rgba(STONE['l']), outline=rgba(OUTL))
                for cy_st in (328, 333, 338):
                    d.line([(979, cy_st), (1013, cy_st)], fill=rgba(STONE['d']))
                d.polygon([(974, 325), (996, 311), (1018, 325)], fill=rgba((74, 86, 108)), outline=rgba(OUTL))
                d.polygon([(976, 324), (996, 312), (996, 324)], fill=rgba((102, 118, 144)))
                d.line([(976, 324), (996, 312)], fill=rgba((146, 162, 188)))
                d.line([(996, 306), (996, 311)], fill=rgba((232, 192, 84)), width=1)
                d.point((996, 305), fill=rgba((255, 232, 128)))
                d.ellipse([990, 326, 1002, 338], fill=rgba((248, 242, 224)), outline=rgba((176, 134, 54)))
                d.line([(996, 332), (996, 328)], fill=rgba(OUTL))
                d.line([(996, 332), (999, 333)], fill=rgba(OUTL))
            elif key == 'c_forge':
                d.polygon([(364, 344), (367, 308), (383, 308), (386, 344)], fill=rgba(STONE['b']), outline=rgba(OUTL))
                d.polygon([(365, 343), (368, 309), (374, 309), (373, 343)], fill=rgba(STONE['l']))
                for ch_y in (314, 322, 330, 338):
                    d.line([(366, ch_y), (384, ch_y)], fill=rgba(STONE['d']))
                d.rectangle([366, 318, 384, 320], fill=rgba((56, 58, 68)))
                d.rectangle([365, 332, 385, 334], fill=rgba((56, 58, 68)))
                d.rectangle([365, 305, 385, 309], fill=rgba(STONE['hl']), outline=rgba(OUTL))
                d.rectangle([369, 306, 381, 308], fill=rgba((42, 32, 30)))
            elif key == 'c_schoolhouse':
                d.rectangle([192, 358, 208, 372], fill=rgba((232, 224, 206)), outline=rgba(OUTL))
                d.rectangle([195, 361, 205, 370], fill=rgba((44, 34, 30)))
                d.polygon([(200, 362), (197, 368), (203, 368)], fill=rgba((228, 184, 68)), outline=rgba(OUTL))
                d.point((200, 369), fill=rgba((255, 232, 132)))
                d.polygon([(189, 359), (200, 349), (211, 359)], fill=rgba((66, 78, 102)), outline=rgba(OUTL))
                d.polygon([(191, 358), (200, 350), (200, 358)], fill=rgba((96, 112, 140)))
                d.line([(200, 345), (200, 349)], fill=rgba((238, 198, 84)), width=1)
                d.point((200, 344), fill=rgba((255, 236, 136)))

        top_pad = 38 if key in ('c_lodge', 'c_forge', 'c_schoolhouse') else 14
        _emit_roof(ex0 - 4, ry0 - top_pad, ex1 + 6, by_bot + 4, base_y=y0 + bh - 1, draw_fn=_draw_one_roof)

    # 9d. Hand-Crafted Multi-Tiered Stone Arcane Mage's Tower (replaces generic cottage roof at (1340, 696))
    def _draw_mage_tower(d):
        d.rectangle([1292, 696, 1388, 738], fill=rgba((86, 92, 114)), outline=rgba(OUTL))
        d.rectangle([1293, 697, 1338, 737], fill=rgba((104, 112, 136)))
        d.rectangle([1342, 697, 1387, 737], fill=rgba((70, 74, 96)))
        for sy_k in range(703, 737, 6):
            d.line([(1293, sy_k), (1387, sy_k)], fill=rgba((52, 56, 74)))
            for sx_k in range(1300 + (sy_k % 12), 1384, 12):
                d.line([(sx_k, sy_k - 5), (sx_k, sy_k)], fill=rgba((52, 56, 74)))
        d.polygon([(1288, 700), (1294, 652), (1386, 652), (1392, 700)], fill=rgba((62, 54, 98)), outline=rgba(OUTL))
        d.polygon([(1290, 699), (1296, 653), (1340, 653), (1340, 699)], fill=rgba((82, 72, 124)))
        for sy_sk in (660, 668, 676, 684, 692):
            d.line([(1292, sy_sk), (1388, sy_sk)], fill=rgba((44, 36, 74)))
        d.rounded_rectangle([1330, 712, 1350, 738], radius=6, fill=rgba((68, 44, 34)), outline=rgba(OUTL))
        d.rectangle([1332, 720, 1348, 737], fill=rgba((96, 62, 42)))
        d.line([(1340, 713), (1340, 737)], fill=rgba(OUTL))
        d.point((1337, 727), fill=rgba((244, 204, 82))); d.point((1343, 727), fill=rgba((244, 204, 82)))
        for wx_l in (1308, 1368):
            d.rounded_rectangle([wx_l, 708, wx_l + 6, 722], radius=2, fill=rgba((146, 224, 255)), outline=rgba(OUTL))
            d.line([(wx_l + 3, 709), (wx_l + 3, 721)], fill=rgba((56, 48, 86)))
            d.point((wx_l + 2, 712), fill=rgba((250, 252, 255)))
        d.rectangle([1310, 654, 1370, 696], fill=rgba((92, 98, 120)), outline=rgba(OUTL))
        d.rectangle([1311, 655, 1326, 695], fill=rgba((122, 130, 154)))
        d.rectangle([1326, 655, 1346, 695], fill=rgba((102, 108, 132)))
        d.rectangle([1356, 655, 1369, 695], fill=rgba((68, 72, 92)))
        for sy_d in range(661, 695, 7):
            d.line([(1311, sy_d), (1369, sy_d)], fill=rgba((54, 58, 76)))
            for sx_d in range(1316 + (sy_d % 14), 1368, 11):
                d.line([(sx_d, sy_d - 6), (sx_d, sy_d)], fill=rgba((54, 58, 76)))
        d.rounded_rectangle([1335, 667, 1345, 683], radius=4, fill=rgba((254, 212, 102)), outline=rgba(OUTL))
        d.line([(1340, 668), (1340, 682)], fill=rgba((64, 44, 34)))
        d.line([(1336, 675), (1344, 675)], fill=rgba((64, 44, 34)))
        d.rectangle([1306, 652, 1374, 658], fill=rgba((74, 78, 98)), outline=rgba(OUTL))
        for cx_b in range(1308, 1372, 8):
            d.rectangle([cx_b, 654, cx_b + 3, 659], fill=rgba((56, 60, 78)))
        d.rectangle([1304, 646, 1376, 653], fill=rgba((118, 126, 150)), outline=rgba(OUTL))
        for cx_m in range(1304, 1372, 12):
            d.rectangle([cx_m, 642, cx_m + 7, 647], fill=rgba((138, 146, 170)), outline=rgba(OUTL))
        d.rectangle([1318, 626, 1362, 646], fill=rgba((96, 102, 126)), outline=rgba(OUTL))
        d.rectangle([1319, 627, 1334, 645], fill=rgba((126, 134, 160)))
        d.rectangle([1350, 627, 1361, 645], fill=rgba((70, 74, 96)))
        d.line([(1319, 636), (1361, 636)], fill=rgba((54, 58, 76)))
        for wx_o in (1326, 1348):
            d.rounded_rectangle([wx_o, 631, wx_o + 6, 641], radius=2, fill=rgba((146, 228, 255)), outline=rgba(OUTL))
            d.point((wx_o + 2, 634), fill=rgba((250, 252, 255)))
        d.polygon([(1308, 630), (1316, 620), (1340, 584), (1364, 620), (1372, 630)], fill=rgba((56, 44, 104)), outline=rgba(OUTL))
        d.polygon([(1311, 629), (1318, 620), (1340, 586), (1340, 629)], fill=rgba((86, 68, 148)))
        for sy_sp in (596, 606, 616, 624):
            half_w = int((sy_sp - 584) * 0.62)
            d.line([(1340 - half_w, sy_sp), (1340 + half_w, sy_sp)], fill=rgba((38, 28, 76)))
        d.ellipse([1335, 610, 1345, 620], fill=rgba((146, 224, 255)), outline=rgba((244, 204, 82)))
        d.point((1339, 614), fill=rgba((250, 252, 255)))
        d.line([(1340, 574), (1340, 584)], fill=rgba((244, 204, 82)), width=2)
        d.ellipse([1335, 573, 1345, 583], outline=rgba((244, 204, 82)))
        d.polygon([(1340, 569), (1342, 574), (1347, 576), (1342, 578), (1340, 582), (1338, 578), (1333, 576), (1338, 574)], fill=rgba((252, 226, 112)), outline=rgba(OUTL))
    _emit_roof(1284, 566, 1396, 742, base_y=737, draw_fn=_draw_mage_tower)

    # Miniature 3/4-View Shingled Cedar & Striped-Awning Roofs + Cozy Timber Facades for Widgetwick's 3 Felyne Paw-Cottages!
    for fcx, fcy, r_col in ((326, 608, (186, 86, 48)), (960, 178, (164, 108, 52)), (1210, 730, (176, 94, 52))):
        fbx0, fbx1 = fcx - 28, fcx + 28
        fb_bot = fcy + 26
        feave_y = fb_bot - 16
        rx0, rx1 = fcx - 32, fcx + 32
        ry0, ry1 = fcy - 32, feave_y + 2
        ridge_y = ry0 + max(10, int((ry1 - ry0) * 0.34))
        fhip = 7
        hx0, hx1 = rx0 + fhip, rx1 - fhip
        r_d = (max(0, r_col[0] - 48), max(0, r_col[1] - 32), max(0, r_col[2] - 20))
        r_l = (min(255, r_col[0] + 34), min(255, r_col[1] + 32), min(255, r_col[2] + 24))
        def _draw_felyne_roof(d, _fbx0=fbx0, _fbx1=fbx1, _fbb=fb_bot, _fey=feave_y,
                              _rx0=rx0, _rx1=rx1, _ry0=ry0, _ry1=ry1, _ry=ridge_y,
                              _hx0=hx0, _hx1=hx1, _fhip=fhip, _fcx=fcx, _rc=r_col, _rd=r_d, _rl=r_l):
            # 1. Cozy timber & plaster front facade with arched doorway & tiny glowing windows
            d.rectangle([_fbx0, _fey, _fbx1, _fbb], fill=rgba((224, 208, 180)), outline=rgba(OUTL))
            d.rectangle([_fbx0, _fbb - 4, _fbx1, _fbb], fill=rgba(STONE['b']), outline=rgba(OUTL))
            for tx_f in (_fbx0, _fbx1 - 3):
                d.rectangle([tx_f, _fey, tx_f + 3, _fbb], fill=rgba(WOOD['b']), outline=rgba(OUTL))
            d.rectangle([_fbx0 + 1, _fey, _fbx1 - 1, _fey + 3], fill=(20, 12, 16, 128))
            d.rounded_rectangle([_fcx - 7, _fbb - 12, _fcx + 7, _fbb], radius=5, fill=rgba(WOOD['d']), outline=rgba(OUTL))
            d.rounded_rectangle([_fcx - 5, _fbb - 10, _fcx + 5, _fbb], radius=4, fill=rgba(WOOD['b']), outline=rgba(OUTL))
            d.point((_fcx + 2, _fbb - 5), fill=rgba((246, 212, 92)))
            for wx_f in (_fbx0 + 11, _fbx1 - 11):
                d.rectangle([wx_f - 4, _fey + 5, wx_f + 4, _fey + 11], fill=rgba(WOOD['d']), outline=rgba(OUTL))
                d.rectangle([wx_f - 3, _fey + 6, wx_f + 3, _fey + 10], fill=rgba((252, 218, 110)))
                d.line([(wx_f, _fey + 6), (wx_f, _fey + 10)], fill=rgba(WOOD['o']))
            # 2. Properly angled 3/4 trapezoidal hip roof
            d.polygon([(_rx0 + 2, _ry0 + 3), (_hx0, _ry0), (_hx1, _ry0), (_rx1 - 2, _ry0 + 3), (_rx1, _ry), (_rx0, _ry)],
                      fill=rgba(_rd), outline=rgba(OUTL))
            d.polygon([(_rx0, _ry1), (_hx0, _ry), (_hx0, _ry0), (_rx0 + 2, _ry0 + 3)], fill=rgba(_rl), outline=rgba(OUTL))
            d.polygon([(_rx1, _ry1), (_hx1, _ry), (_hx1, _ry0), (_rx1 - 2, _ry0 + 3)], fill=rgba(_rd), outline=rgba(OUTL))
            d.polygon([(_hx0, _ry), (_hx1, _ry), (_rx1, _ry1), (_rx0, _ry1)], fill=rgba(_rc), outline=rgba(OUTL))
            for row_i, sy_f in enumerate(range(_ry + 2, _ry1 - 2, 5)):
                t_s = (sy_f - _ry) / max(1.0, float(_ry1 - _ry))
                lx0 = int(_hx0 - t_s * _fhip + 2)
                lx1 = int(_hx1 + t_s * _fhip - 2)
                sh_f = min(4, _ry1 - 2 - sy_f)
                if sh_f > 0 and lx1 > lx0:
                    for sx_f in range(lx0 + (row_i % 2) * 3, lx1 - 2, 7):
                        d.rounded_rectangle([sx_f, sy_f, min(lx1, sx_f + 5), sy_f + sh_f], radius=1,
                                            fill=rgba(_rl if (sx_f + sy_f) % 3 == 0 else _rc), outline=rgba(_rd))
            d.line([(_hx0, _ry), (_rx0, _ry1)], fill=rgba(OUTL), width=3)
            d.line([(_hx0, _ry), (_rx0, _ry1)], fill=rgba((224, 182, 74)), width=1)
            d.line([(_hx1, _ry), (_rx1, _ry1)], fill=rgba(OUTL), width=3)
            d.line([(_hx1, _ry), (_rx1, _ry1)], fill=rgba((186, 144, 54)), width=1)
            d.rectangle([_hx0, _ry - 2, _hx1, _ry + 1], fill=rgba((224, 182, 74)), outline=rgba(OUTL))
            # Cute striped awning tucked neatly under eave above the glowing windows
            for ax_f in range(_rx0 + 5, _rx1 - 8, 8):
                ac = (204, 62, 54) if ((ax_f // 8) % 2 == 0) else (246, 236, 214)
                d.rectangle([ax_f, _ry1 - 3, min(_rx1 - 5, ax_f + 7), _ry1 + 2], fill=rgba(ac), outline=rgba(OUTL))
        _emit_roof(rx0 - 4, ry0 - 4, rx1 + 4, fb_bot + 4, base_y=fb_bot, draw_fn=_draw_felyne_roof)

    roofs_path = os.path.join(OUT, 'village_roofs.png')
    roofs.save(roofs_path)
    print(f'Roofs overlay saved to {roofs_path} ({roofs.size})')


def build_snow_overlays():
    """Generates transparent pixel-art snow overlays for snow-day weather:
      - village_snow_ground.png : frosted meadow snowdrifts + 2 seasonal snowmen (excludes building interiors & water)
      - village_snow_roofs.png  : crisp snow caps on roofs & Mage's Tower spire (preserves glowing windows)
      - village_snow_canopy.png : snow-dusted pine & oak tree crowns
    """
    base = Image.open(os.path.join(OUT, 'village_composite_base.png')).convert('RGBA')
    roofs = Image.open(os.path.join(OUT, 'village_roofs.png')).convert('RGBA')
    canopy = Image.open(os.path.join(OUT, 'village_canopy.png')).convert('RGBA')

    barr = np.asarray(base)
    r_ch = barr[:, :, 0].astype(np.int16)
    g_ch = barr[:, :, 1].astype(np.int16)
    b_ch = barr[:, :, 2].astype(np.int16)

    # 1. Ground snow blanket over outdoor grass & light frost on path rims
    snow_g = np.zeros((H, W, 4), dtype=np.uint8)
    n_drift = 0.65 * value_noise(W, H, 56, 77) + 0.35 * value_noise(W, H, 18, 91)

    # Outdoor green meadow mask
    is_grass = (g_ch > r_ch + 12) & (g_ch > b_ch + 12) & (g_ch > 65)
    # Exclude all building interiors so open-roof floors stay warm & snow-free
    indoor_mask = np.zeros((H, W), dtype=bool)
    for key, ((cx, cy), (bw, bh)) in BUILDINGS.items():
        if key in ('stall', 'stall_ne', 'stall_sw', 'fountain'):
            continue
        x0 = max(0, int(round(cx - bw / 2.0)))
        y0 = max(0, int(round(cy - bh / 2.0)))
        x1 = min(W, x0 + bw)
        y1 = min(H, y0 + bh)
        indoor_mask[y0:y1, x0:x1] = True
    for fcx, fcy in ((326, 608), (960, 178), (1210, 730)):
        indoor_mask[max(0, fcy - 28):min(H, fcy + 28), max(0, fcx - 29):min(W, fcx + 29)] = True
    # Exclude warm campfire & outdoor forge/kiln heat rings
    yy, xx = np.ogrid[:H, :W]
    for hx, hy, hr in ((132, 302, 24), (305, 307, 22), (1418, 558, 22)):
        indoor_mask |= ((xx - hx) ** 2 + (yy - hy) ** 2) <= hr * hr

    grass_snow = is_grass & ~indoor_mask
    # Three-tone pixel-art snow palette (sunlit white, crisp snow, cool blue-shadow drift)
    snow_g[grass_snow] = (224, 236, 248, 215)
    snow_g[grass_snow & (n_drift > 0.56)] = (242, 248, 255, 228)
    snow_g[grass_snow & (n_drift < 0.36)] = (194, 214, 236, 205)

    # Subtle frosty dusting on dirt paths & stone flags (keeps paths readable!)
    is_path = (r_ch > 140) & (g_ch > 100) & (r_ch > b_ch + 30) & ~indoor_mask
    path_frost = is_path & (n_drift > 0.62)
    snow_g[path_frost] = (232, 242, 252, 85)

    snow_ground_im = Image.fromarray(snow_g)
    sd = ImageDraw.Draw(snow_ground_im)

    # Two cute pixel-art Snowmen (only visible on snow days!)
    def draw_snowman(sx, sy, scarf_col):
        sd.ellipse([sx - 6, sy + 2, sx + 7, sy + 6], fill=(148, 172, 204, 180))
        sd.ellipse([sx - 5, sy - 4, sx + 5, sy + 5], fill=(238, 246, 255, 255), outline=rgba(OUTL))
        sd.ellipse([sx - 4, sy - 10, sx + 4, sy - 3], fill=(246, 250, 255, 255), outline=rgba(OUTL))
        # Scarf
        sd.line([(sx - 3, sy - 3), (sx + 3, sy - 3)], fill=rgba(scarf_col), width=2)
        sd.line([(sx + 2, sy - 3), (sx + 4, sy)], fill=rgba(scarf_col), width=1)
        # Coal eyes & buttons + carrot nose
        sd.point((sx - 2, sy - 7), fill=rgba(OUTL)); sd.point((sx + 2, sy - 7), fill=rgba(OUTL))
        sd.line([(sx, sy - 6), (sx + 3, sy - 6)], fill=(236, 126, 42, 255))
        sd.point((sx, sy - 1), fill=rgba(OUTL)); sd.point((sx, sy + 2), fill=rgba(OUTL))
        # Twig arms
        sd.line([(sx - 5, sy - 1), (sx - 8, sy - 4)], fill=rgba(WOOD['d']))
        sd.line([(sx + 5, sy - 1), (sx + 8, sy - 4)], fill=rgba(WOOD['d']))

    draw_snowman(336, 186, (198, 48, 52))   # East Market Square snowman (crimson scarf)
    draw_snowman(536, 636, (54, 108, 184))  # South Creek Plaza snowman (cobalt scarf)

    snow_ground_path = os.path.join(OUT, 'village_snow_ground.png')
    snow_ground_im.save(snow_ground_path)
    save_snow_trail_mask(snow_ground_im, os.path.join(OUT, 'village_snow_trail_mask.png'), thresh=160, exclude_rects=[
        (504, 246, 738, 424), (786, 472, 950, 548), (982, 472, 1130, 548),
        (468, 200, 518, 244), (468, 410, 518, 454), (468, 610, 518, 654), (150, 128, 344, 272),
    ])

    # 2. Snow-capped Roofs Overlay (dusts roof shingle surfaces while keeping glowing windows bright!)
    rarr = np.asarray(roofs)
    ra = rarr[:, :, 3]
    rr = rarr[:, :, 0].astype(np.int16)
    rg = rarr[:, :, 1].astype(np.int16)
    rb = rarr[:, :, 2].astype(np.int16)
    # Exclude glowing warm yellow & cyan arcane windows
    is_glow_win = ((rr > 220) & (rg > 180) & (rb < 140)) | ((rb > 220) & (rg > 200))
    # Top-edge snow accumulation: roof pixels within 16px below a roof top edge
    roof_solid = ra > 180
    snow_r = np.zeros((H, W, 4), dtype=np.uint8)
    # Accumulate snow heavily on upper roof slopes & lightly on lower shingle rows
    top_depth = np.zeros((H, W), dtype=np.int16)
    for y in range(H):
        if y == 0:
            top_depth[y] = np.where(roof_solid[y], 1, 0)
        else:
            top_depth[y] = np.where(roof_solid[y], np.minimum(top_depth[y - 1] + 1, 100), 0)
    heavy_cap = roof_solid & ~is_glow_win & (top_depth >= 2) & (top_depth <= 14) & ((top_depth <= 7) | (n_drift > 0.42))
    light_cap = roof_solid & ~is_glow_win & (top_depth > 14) & (n_drift > 0.58)
    snow_r[heavy_cap] = (242, 248, 255, 220)
    snow_r[heavy_cap & (top_depth >= 10)] = (204, 224, 244, 195)
    snow_r[light_cap] = (232, 242, 252, 130)
    snow_roofs_path = os.path.join(OUT, 'village_snow_roofs.png')
    Image.fromarray(snow_r).save(snow_roofs_path)

    # 3. Snow-dusted Tree Canopies (upper sunlit crowns of oaks & pines)
    carr = np.asarray(canopy)
    ca = carr[:, :, 3] > 180
    cg = carr[:, :, 1].astype(np.int16)
    cr = carr[:, :, 0].astype(np.int16)
    snow_c = np.zeros((H, W, 4), dtype=np.uint8)
    # Brighter upper leaf pixels get crisp snow caps
    crown_hi = ca & (cg > 125)
    crown_mid = ca & (cg > 96) & (cg <= 125) & (n_drift > 0.48)
    snow_c[crown_hi] = (242, 248, 255, 225)
    snow_c[crown_mid] = (208, 226, 244, 165)
    snow_canopy_path = os.path.join(OUT, 'village_snow_canopy.png')
    Image.fromarray(snow_c).save(snow_canopy_path)
    print('Snow overlays saved (ground, roofs, canopy).')


if __name__ == '__main__':
    build_cabins()
    build_tavern()
    build_barn()
    build_props()
    depth_glade = DepthBank(W, H)
    pm_glade = build_ground_and_canopy('glade', '', depth=depth_glade)
    build_composite_base('glade', '', pm_glade, depth=depth_glade)
    build_roofs_overlay(depth=depth_glade)
    depth_glade.export('village', OUT, QML_OUT, 'VillageDepthData.js', variant='glade', emit_snow=True, snow_style='village')

    depth_sunlit = DepthBank(W, H)
    pm_sunlit = build_ground_and_canopy('sunlit', '_sunlit', depth=depth_sunlit)
    build_composite_base('sunlit', '_sunlit', pm_sunlit, depth=depth_sunlit)
    depth_sunlit.export('village', OUT, QML_OUT, 'VillageDepthData.js', variant='sunlit', emit_snow=False)

    build_snow_overlays()
    print('World art generated (glade + sunlit) with Y-sorted depth layers.')
