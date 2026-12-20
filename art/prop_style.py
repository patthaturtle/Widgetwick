"""Shared 16-bit RPG pixel-art prop toolkit (matches Craftpix / Widgetwick world craft).

Key rules so custom props sit seamlessly beside hand-pixelled Craftpix assets:
  1. Never use pitch-black (16, 17, 20) sticker borders. Use material-tinted dark
     outlines (warm umber for wood/gold, cool dark slate for iron/stone, deep plum
     for dark cloth), softer on the top-left lit edge and deeper on the bottom-right.
  2. Use hue-shifted 4-tone ramps (shadows shift cooler/deeper, highlights warmer).
  3. Break up flat primitive fills with subtle pixel-cluster grain (woodgrain,
     hammered iron, stone pitting, cloth weave) and soft stepped ground shadows.
  4. Avoid neon/full-saturation primaries; keep colors warm, earthy, and cohesive.
"""
import colorsys
import math
import random
from PIL import Image


def _hsv255(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0.0, min(1.0, s)), max(0.0, min(1.0, v)))
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)), 255)


def ramp4(rgb, warm_hi=True):
    """Return (deep_shadow, shadow, mid, highlight) as RGBA tuples with hue shift."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255.0 for c in rgb[:3]))
    dd = _hsv255(h + 0.04, min(1.0, s * 1.08 + 0.04), max(0.08, v * 0.40))
    d = _hsv255(h + 0.02, min(1.0, s * 1.05 + 0.02), max(0.14, v * 0.68))
    m = (int(rgb[0]), int(rgb[1]), int(rgb[2]), 255)
    dh = -0.025 if warm_hi else 0.015
    l = _hsv255(h + dh, s * 0.80, min(0.96, v * 1.18 + 0.08))
    return dd, d, m, l


# Canonical muted RPG material palettes (dd, d, m, l)
WOOD_OAK = ((46, 30, 22, 255), (78, 50, 32, 255), (112, 74, 46, 255), (148, 104, 66, 255))
WOOD_DARK = ((36, 24, 20, 255), (62, 40, 28, 255), (88, 58, 38, 255), (120, 82, 54, 255))
IRON = ((28, 28, 36, 255), (48, 50, 62, 255), (74, 78, 92, 255), (112, 118, 134, 255))
STONE = ((38, 38, 44, 255), (66, 68, 74, 255), (96, 98, 104, 255), (132, 134, 138, 255))
GOLD = ((72, 48, 20, 255), (138, 96, 34, 255), (194, 148, 54, 255), (236, 202, 104, 255))
COPPER = ((68, 34, 24, 255), (124, 64, 40, 255), (174, 98, 58, 255), (218, 146, 96, 255))
CRIMSON = ((54, 20, 28, 255), (98, 32, 40, 255), (142, 48, 54, 255), (182, 78, 76, 255))
PARCHMENT = ((96, 78, 58, 255), (154, 132, 98, 255), (198, 178, 138, 255), (228, 212, 176, 255))

# Soft dark outline bases (never pure 0,0,0)
OUT_WARM = (38, 26, 24)
OUT_COOL = (30, 30, 38)


def mute_rgb(rgb, sat_cap=0.62, val_cap=0.84):
    """Tame overly bright/neon RGB values into cohesive 16-bit RPG tones."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255.0 for c in rgb[:3]))
    r, g, b, _ = _hsv255(h, min(s, sat_cap), min(v, val_cap))
    return (r, g, b)


def bayer2(x, y):
    return ((0, 2, 3, 1)[(x & 1) + 2 * (y & 1)]) / 4.0 - 0.375


def soft_ground_shadow(im, x0, y0, x1, y1, max_alpha=105):
    """Paint a soft, feathered pixel-art contact shadow directly onto `im` (underneath prop)."""
    px = im.load()
    w, h = im.size
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    rx = max(1.0, (x1 - x0) * 0.5)
    ry = max(1.0, (y1 - y0) * 0.5)
    for y in range(max(0, int(y0) - 1), min(h, int(y1) + 2)):
        for x in range(max(0, int(x0) - 1), min(w, int(x1) + 2)):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if px[x, y][3] == 0:
                    a = int(max_alpha * (1.0 if d2 < 0.55 else 0.52))
                    px[x, y] = (14, 14, 20, a)


def material_outline(im, base=OUT_WARM, strength=0.45):
    """Add a 1px selective outline tinted by each neighboring material pixel.

    Top/left rim pixels are noticeably softer (lit), bottom/right are deeper (shaded),
    eliminating the harsh MS-Paint black sticker border.
    """
    src = im.load()
    w, h = im.size
    res = im.copy()
    dst = res.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] >= 200:
                continue
            nb = None
            is_lit = False
            for nx, ny, lit in ((x + 1, y, True), (x, y + 1, True), (x - 1, y, False), (x, y - 1, False)):
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] >= 200:
                    nb = src[nx, ny]
                    is_lit = lit
                    break
            if nb is not None:
                k = 0.48 if is_lit else 0.34
                m = strength
                r = int(base[0] * m + nb[0] * k * (1.0 - m))
                g = int(base[1] * m + nb[1] * k * (1.0 - m))
                b = int(base[2] * m + nb[2] * k * (1.0 - m))
                dst[x, y] = (max(18, min(255, r)), max(16, min(255, g)), max(20, min(255, b)), 255)
    return res


def soften_black_outlines(im, base=OUT_WARM, seed=0):
    """Convert harsh near-black (16,17,20) outlines inside a prop into material-tinted
    dark tones + break up flat un-textured fills with subtle 1px pixel-cluster grain.

    Preserves exact sprite dimensions and transparency mask.
    """
    src = im.load()
    w, h = im.size
    res = im.copy()
    dst = res.load()
    rng = random.Random(seed)

    # Pass 1: replace harsh near-black outline pixels with material-tinted darks
    for y in range(h):
        for x in range(w):
            r, g, b, a = src[x, y]
            if a < 200:
                continue
            if r <= 24 and g <= 24 and b <= 28:
                # Find brightest opaque non-black neighbor to tint this outline pixel
                best = None
                lit_side = False
                for nx, ny, lit in ((x + 1, y, True), (x, y + 1, True), (x - 1, y, False), (x, y - 1, False)):
                    if 0 <= nx < w and 0 <= ny < h:
                        nr, ng, nb_, na = src[nx, ny]
                        if na >= 200 and not (nr <= 24 and ng <= 24 and nb_ <= 28):
                            best = (nr, ng, nb_)
                            lit_side = lit
                            break
                if best is not None:
                    k = 0.44 if lit_side else 0.30
                    nr = int(base[0] * 0.42 + best[0] * k * 0.58)
                    ng = int(base[1] * 0.42 + best[1] * k * 0.58)
                    nb_ = int(base[2] * 0.42 + best[2] * k * 0.58)
                    dst[x, y] = (max(22, nr), max(18, ng), max(22, nb_), 255)

    # Pass 2: subtle pixel-cluster texture on large flat interior runs + gentle neon taming
    mid = res.copy().load()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            r, g, b, a = mid[x, y]
            if a < 240:
                continue
            # Tame overly saturated neon pixels (skip tiny 1px glints/flames)
            hv, sv, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            if sv > 0.72 and vv > 0.70:
                nr, ng, nb_, _ = _hsv255(hv, min(sv, 0.68), min(vv, 0.88))
                r, g, b = nr, ng, nb_
                dst[x, y] = (r, g, b, a)
            # If surrounded on all 4 sides by the exact same flat color, add subtle 1px grain
            if (mid[x - 1, y] == mid[x, y] and mid[x + 1, y] == mid[x, y]
                    and mid[x, y - 1] == mid[x, y] and mid[x, y + 1] == mid[x, y]):
                roll = rng.random()
                if roll < 0.14:
                    dst[x, y] = (max(0, r - 10), max(0, g - 10), max(0, b - 8), a)
                elif roll < 0.22:
                    dst[x, y] = (min(255, r + 9), min(255, g + 8), min(255, b + 6), a)
    return res


def draw_wood_box(px, x0, y0, x1, y1, ramp=WOOD_OAK, seed=0, horizontal=True):
    """Fill a wooden plank surface with staggered grain and subtle top-left lighting."""
    rng = random.Random(seed)
    dd, d, m, l = ramp
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            t = ((x - x0) / max(1, x1 - x0) * 0.45 + (y - y0) / max(1, y1 - y0) * 0.55)
            if horizontal and (y - y0) % 3 == 0 and y > y0:
                c = d if rng.random() < 0.82 else dd
            elif not horizontal and (x - x0) % 3 == 0 and x > x0:
                c = d if rng.random() < 0.82 else dd
            elif t < 0.26:
                c = l if (x + y) % 2 == 0 or rng.random() < 0.6 else m
            elif t > 0.78:
                c = d
            else:
                c = m
                if rng.random() < 0.12:
                    c = d if rng.random() < 0.6 else l
            px[x, y] = c
