"""The Under-Canopy (Shared 3-Race Giant Forest-Floor Sanctuary) — Master Pixel-Art World Pipeline.

Hand-textured 1536x864 Super Retro World pixel art matching the craftsmanship, shading depth,
organic terrain, and dense canopy harmony of Imladris Glade:
  - Deep mossy giant-forest floor with multi-octave value-noise meadow grass, warm dappled
    sunbeams, 1,800+ grass/clover/flower/pebble flecks, delicate ferns, mossy boulders, and
    260+ volumetric 5-tone canopy trees & giant mossy surface roots framing every border.
  - Organic noise-feathered winding dirt & mossy stepping-stone trails (zero hard straight lines,
    zero trails cutting through buildings!) + noise-wobbled 4-tone turquoise Lily-Pad Creek
    with mossy root-spring cascade, floating notched lily pads, pink lotuses & 3 hand-detailed
    fallen mossy hollow-log footbridges.
  - 14 deeply textured open-roof dollhouse buildings across 3 distinct architectural tongues:
      * NW Bramblecap Glade (Mycelin): Gnarled mossy oak-stump walls, warm root-plank floors,
        arched glowing cyan/amber leaded windows, ornate mossy rugs & leaf-quilted moss-nests.
      * NE Meowstead Terrace (Felynes): Carved cedar half-timber & cream plaster walls,
        honey-oak floors, crimson-gold rugs, braided wicker plaid cat-baskets & brick oven.
      * SW Scrapwick Burrow (Goblins): Weathered mossy ashlar stone & salvaged timber walls,
        brass-studded doors, patchwork scrap rugs, stitched canvas hammocks & creek waterwheel.
      * Center Great Kettle Plaza & Crossroads Pavilion: Flagstone plaza, curved slatted timber
        benches, 4 beveled brass-button picnic tables, and volumetric copper soup cauldron!
  - Toggleable hand-textured roofs (`undercanopy_roofs.png`): stippled 5-tone mushroom caps
    with radial gills, individual scalloped cedar shingles with dormers & striped awnings,
    wildflower-speckled grassy turf mounds with riveted crooked copper chimneys, and snow layers.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import pixel_style as ps
import prop_style as ups
from depth_layers import DepthBank, OffsetDraw, save_snow_trail_mask

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'app', 'assets')
QML_OUT = os.path.join(ROOT, 'desktop_widget')
W, H = 1536, 864
random.seed(73)

UC_THEMES = {
    'glade': {
        'grass_ramp': np.array([
            [20, 44, 34], [30, 62, 40], [44, 84, 46],
            [62, 104, 52], [84, 122, 58], [108, 140, 64],
        ], dtype=np.uint8),
        'sun_patch': (116, 148, 68),
        'blade_dark': (26, 54, 36),
        'blade_mid': (52, 90, 48),
        'blade_hi': (108, 144, 64),
        'trail': dict(dirt_d=(98, 72, 52), dirt_b=(128, 98, 68), dirt_l=(154, 122, 86), edge=(68, 50, 36)),
        'water': dict(
            abyss=(16, 44, 56), deep=(24, 66, 82), mid=(38, 94, 108),
            shallow=(56, 118, 104), shelf=(74, 122, 92),
            sky_lo=(72, 142, 154), sky_hi=(108, 176, 184), sky_peak=(148, 206, 212),
            foam=(192, 232, 226), bank_mud=(44, 36, 28), bank_wet=(28, 48, 36), back_refl=(14, 32, 42),
        ),
        'ramps': {
            'oak': [(18, 40, 32), (30, 62, 40), (48, 90, 46), (76, 122, 56), (116, 156, 72)],
            'moss': [(22, 46, 34), (36, 72, 42), (60, 104, 50), (94, 138, 60), (138, 174, 78)],
            'sunlit': [(42, 62, 28), (68, 94, 36), (102, 130, 48), (142, 164, 64), (184, 198, 94)],
            'amber': [(68, 38, 20), (108, 60, 26), (150, 90, 36), (188, 130, 52), (222, 176, 86)],
            'cedar': [(12, 32, 34), (20, 50, 44), (34, 74, 56), (56, 102, 72), (86, 134, 90)],
        },
        'stone': dict(o=(24, 28, 32), dd=(48, 54, 58), d=(72, 78, 80), b=(102, 106, 104), l=(134, 136, 128), hl=(168, 168, 154)),
        'moss': [(38, 72, 40), (66, 108, 48), (102, 144, 60)],
        'forest_vignette': 0.34,
        'out_dark': (14, 26, 24),
        'out_lit': (28, 52, 34),
    },
    'sunlit': {
        'grass_ramp': np.array([
            [28, 66, 42], [42, 90, 48], [60, 114, 54],
            [80, 136, 62], [104, 158, 70], [128, 178, 82],
        ], dtype=np.uint8),
        'sun_patch': (138, 186, 88),
        'blade_dark': (36, 76, 44),
        'blade_mid': (68, 122, 56),
        'blade_hi': (126, 174, 78),
        'trail': dict(dirt_d=(118, 88, 62), dirt_b=(150, 118, 84), dirt_l=(176, 144, 106), edge=(84, 64, 46)),
        'water': dict(
            abyss=(14, 54, 76), deep=(22, 82, 108), mid=(36, 116, 140),
            shallow=(56, 144, 140), shelf=(78, 150, 118),
            sky_lo=(74, 164, 186), sky_hi=(116, 200, 214), sky_peak=(162, 226, 234),
            foam=(210, 246, 240), bank_mud=(56, 46, 34), bank_wet=(36, 70, 44), back_refl=(14, 40, 58),
        ),
        'ramps': {
            'oak': [(20, 54, 34), (34, 82, 44), (56, 116, 56), (88, 152, 70), (132, 188, 96)],
            'moss': [(24, 60, 36), (42, 94, 46), (70, 132, 58), (108, 168, 72), (154, 204, 98)],
            'sunlit': [(50, 74, 30), (82, 112, 40), (120, 154, 54), (164, 192, 76), (206, 224, 114)],
            'amber': [(78, 44, 22), (124, 70, 30), (170, 106, 42), (210, 148, 62), (242, 196, 102)],
            'cedar': [(14, 42, 40), (24, 66, 54), (40, 96, 70), (66, 130, 92), (98, 162, 114)],
        },
        'stone': dict(o=(30, 32, 38), dd=(58, 64, 70), d=(86, 90, 94), b=(118, 120, 118), l=(150, 150, 144), hl=(184, 182, 170)),
        'moss': [(48, 96, 48), (80, 134, 58), (120, 170, 74)],
        'forest_vignette': 0.22,
        'out_dark': (16, 34, 30),
        'out_lit': (36, 68, 44),
    },
}

# --------------------------------------------------------------------------
# Rich Cohesive Woodland Palette (Harmonious with Imladris Glade!)
# --------------------------------------------------------------------------
OUTL = (26, 22, 24)

GRASS = dict(
    dd=(18, 52, 32),
    d=(28, 74, 42),
    b=(40, 98, 50),
    l=(60, 124, 60),
    ll=(90, 152, 70),
    sun=(118, 174, 80),
)
TRAIL = dict(
    edge=(42, 66, 38),
    dirt_d=(96, 76, 52),
    dirt_b=(126, 102, 72),
    dirt_l=(154, 128, 92),
    stone_d=(128, 124, 110),
    stone_b=(162, 158, 140),
    stone_l=(196, 192, 174),
)
WATER = dict(
    deep=(14, 72, 92),
    b=(22, 106, 126),
    l=(46, 144, 158),
    ll=(104, 198, 204),
    foam=(232, 250, 248),
)
ROCK = dict(
    o=(30, 28, 32),
    dd=(56, 58, 60),
    d=(84, 84, 82),
    b=(114, 112, 104),
    l=(146, 142, 130),
    hl=(174, 170, 158),
    mortar=(48, 48, 50),
    moss=(46, 104, 52),
    moss_l=(78, 142, 66),
)
BARK = dict(
    o=(28, 20, 16),
    dd=(54, 36, 26),
    d=(80, 54, 36),
    b=(108, 76, 48),
    l=(138, 100, 66),
    hl=(166, 126, 86),
)
TIMBER = dict(
    o=(36, 22, 14),
    dd=(72, 46, 28),
    d=(102, 68, 40),
    b=(136, 94, 54),
    l=(170, 124, 74),
    hl=(202, 156, 98),
)
SANDSTONE = dict(
    o=(44, 36, 30),
    mortar=(84, 74, 62),
    d=(138, 124, 102),
    b=(170, 154, 126),
    l=(198, 184, 154),
    hl=(222, 210, 182),
)
GOLD = dict(
    o=(68, 48, 18),
    d=(154, 114, 42),
    b=(208, 162, 62),
    l=(238, 198, 92),
    hl=(252, 232, 146),
)
IVY = dict(
    d=(24, 66, 36),
    b=(44, 104, 50),
    l=(74, 144, 66),
    hl=(116, 180, 86),
)

# 5-tone volumetric tree foliage ramps (lush deep oak, mossy emerald, sunlit lime, golden beech, cedar)
LEAF_OAK     = [(18, 52, 32), (32, 78, 42), (52, 110, 54), (82, 146, 68), (124, 182, 92)]
LEAF_MOSS    = [(22, 58, 34), (40, 90, 44), (66, 126, 56), (102, 162, 70), (146, 198, 94)]
LEAF_SUNLIT  = [(48, 72, 28), (78, 108, 38), (114, 148, 52), (156, 184, 72), (198, 218, 108)]
LEAF_AMBER   = [(78, 42, 20), (122, 68, 28), (166, 102, 38), (206, 144, 58), (236, 192, 96)]
LEAF_CEDAR   = [(14, 44, 42), (24, 66, 56), (38, 94, 72), (62, 126, 92)]
TREE_BARK    = [(48, 34, 24), (80, 56, 38), (112, 82, 56)]

FLOOR_ROOT  = [(132, 96, 60), (124, 88, 54), (140, 102, 64), (118, 84, 50)]
FLOOR_CEDAR = [(158, 114, 72), (148, 104, 64), (166, 122, 78), (142, 98, 60)]
FLOOR_BURROW = [(114, 86, 58), (104, 78, 52), (122, 92, 62), (98, 72, 48)]
FLOOR_STONE = [(158, 152, 134), (144, 138, 122), (170, 164, 144), (136, 130, 116)]

SIDE, BACK, FRONT = 9, 20, 10


def rgba(c, a=255):
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def shade(c, f):
    return (max(0, min(255, int(c[0] * f))),
            max(0, min(255, int(c[1] * f))),
            max(0, min(255, int(c[2] * f))))


def value_noise(w, h, cell, seed):
    rng = np.random.default_rng(seed)
    gw = w // cell + 3
    gh = h // cell + 3
    grid = rng.random((gh, gw))
    ys = np.arange(h) / cell
    xs = np.arange(w) / cell
    y0 = np.floor(ys).astype(int)
    x0 = np.floor(xs).astype(int)
    fy = ys - y0
    fx = xs - x0
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    v00 = grid[y0[:, None], x0[None, :]]
    v10 = grid[y0[:, None], x0[None, :] + 1]
    v01 = grid[y0[:, None] + 1, x0[None, :]]
    v11 = grid[y0[:, None] + 1, x0[None, :] + 1]
    top = v00 * (1 - fx[None, :]) + v10 * fx[None, :]
    bot = v01 * (1 - fx[None, :]) + v11 * fx[None, :]
    return top * (1 - fy[:, None]) + bot * fy[:, None]


def erode(mask_img, n=1):
    out = mask_img
    for _ in range(n):
        out = out.filter(ImageFilter.MinFilter(3))
    return out


def dilate(mask_img, n=1):
    out = mask_img
    for _ in range(n):
        out = out.filter(ImageFilter.MaxFilter(3))
    return out


def quad_curve(p0, p1, p2, steps=16):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((round(x), round(y)))
    return pts


def sphere(d, cx, cy, r, ramp):
    """5-tone volumetric SRW pixel sphere (identical craft to build_elven_world.py)."""
    def e(x, y, rr, c):
        d.ellipse([round(x - rr), round(y - rr), round(x + rr), round(y + rr)], fill=rgba(c))
    e(cx, cy, r, ramp[0])
    e(cx - r * 0.08, cy - r * 0.08, r * 0.90, ramp[1])
    e(cx - r * 0.16, cy - r * 0.17, r * 0.74, ramp[2])
    e(cx - r * 0.24, cy - r * 0.25, r * 0.52, ramp[3])
    e(cx - r * 0.30, cy - r * 0.32, r * 0.26, ramp[4])


def paste_with_shadow(base, sprite, x, y, off=(2, 3), strength=0.60):
    alpha = sprite.split()[3]
    sh = Image.new('RGBA', sprite.size, (0, 0, 0, 0))
    sh.paste((12, 24, 18, 255), (0, 0), alpha.point(lambda p: int(p * strength)))
    base.alpha_composite(sh, (int(x + off[0]), int(y + off[1])))
    base.alpha_composite(sprite, (int(x), int(y)))


# --------------------------------------------------------------------------
# Creek Geometry (Smooth S-Curve — Zero Building Overlap!)
# --------------------------------------------------------------------------
CREEK_CTRL = [
    (0, 480),
    (160, 482),
    (300, 486),    # Bridge 1: West Moss-Log Bridge
    (460, 492),
    (542, 548),    # Brushes east side of Waterwheel Forge!
    (605, 610),    # Bridge 2: Kettle Hollow-Log Bridge
    (768, 654),    # Curves smoothly south of Great Kettle Plaza
    (965, 628),    # Bridge 3: Lily Hollow-Log Bridge
    (1125, 582),   # SE Lily-Pad Lagoon & Angler's Dock
    (1320, 558),
    (1536, 544),
]


def creek_center_y(x):
    if x <= CREEK_CTRL[0][0]:
        return CREEK_CTRL[0][1]
    for i in range(len(CREEK_CTRL) - 1):
        x0, y0 = CREEK_CTRL[i]
        x1, y1 = CREEK_CTRL[i + 1]
        if x0 <= x <= x1:
            t = (x - x0) / max(1.0, (x1 - x0))
            st = t * t * (3 - 2 * t)
            return y0 * (1 - st) + y1 * st
    return CREEK_CTRL[-1][1]


def creek_half_width(x):
    w = 20.0
    if 1040 <= x <= 1280:
        t = 1.0 - abs(x - 1160) / 120.0
        w += 18.0 * max(0.0, t)
    elif 670 <= x <= 870:
        t = 1.0 - abs(x - 770) / 100.0
        w += 7.0 * max(0.0, t)
    return w


# --------------------------------------------------------------------------
# 14 Open-Roof Dollhouse Buildings (Aligned 1:1 with UnderCanopyData.js!)
# --------------------------------------------------------------------------
UC_BUILDINGS = {
    # NW Quarter — Bramblecap Glade (Mycelin)
    'elder_stump':       ((215, 225), (118, 82), 'mycelin', 'amanita'),
    'spore_apothecary':  ((400, 210), (112, 80), 'mycelin', 'mycena'),
    'chef_toadstool':    ((575, 225), (110, 78), 'mycelin', 'chanterelle'),
    'cloudcap_den':      ((175, 365), (104, 74), 'mycelin', 'puffball'),

    # NE Quarter — Meowstead Terrace (Felynes)
    'canteen_hall':      ((1085, 230), (150, 88), 'felyne', 'canteen'),
    'bell_parlour':      ((1310, 220), (116, 80), 'felyne', 'bells'),
    'scout_roost':       ((1360, 380), (112, 78), 'felyne', 'roost'),
    'hearth_lodge':      ((1135, 395), (118, 80), 'felyne', 'lodge'),

    # SW Quarter — Scrapwick Burrow (Goblins)
    'waterwheel_forge':  ((445, 582), (118, 82), 'goblin', 'forge'),
    'fizz_burrow':       ((195, 580), (114, 78), 'goblin', 'turf_alchemy'),
    'shiny_bazaar':      ((195, 740), (118, 78), 'goblin', 'bazaar'),
    'skillet_mound':     ((415, 740), (116, 78), 'goblin', 'turf_cook'),

    # Center & SE — Shared Hubs
    'crossroads_pavilion': ((805, 225), (136, 80), 'shared', 'pavilion'),
    'se_berry_greenhouse': ((1225, 735), (114, 76), 'shared', 'greenhouse'),
}


# --------------------------------------------------------------------------
# Hand-Textured Masonry, Bark & Timber Wall Helpers
# --------------------------------------------------------------------------
def _draw_weathered_ashlar(d, x0, y0, x1, y1, pal, rnd, row_h=5, block_w=10):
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
                if hh >= 3:
                    d.line([(bx0, y), (bx1, y)], fill=rgba(pal['hl'] if c == pal['l'] else pal['l']))
                d.line([(bx0, y + hh - 1), (bx1, y + hh - 1)], fill=rgba(pal['mortar']))
                if bx1 < x1:
                    d.line([(bx1, y), (bx1, y + hh - 1)], fill=rgba(pal['mortar']))
                if rnd.random() < 0.16 and hh >= 3:
                    d.point((bx0 + 1, y + hh - 2), fill=rgba(IVY['b']))
            x += block_w
        y += row_h
        ri += 1


def _draw_carved_timber(d, x0, y0, x1, y1, pal, rnd, log_h=5):
    y = y0
    while y < y1:
        hh = min(log_h, y1 - y)
        d.rectangle([x0, y, x1, y + hh - 1], fill=rgba(pal['b']))
        d.line([(x0, y), (x1, y)], fill=rgba(pal['hl']))
        if hh > 2:
            d.line([(x0, y + 1), (x1, y + 1)], fill=rgba(pal['l']))
        if hh > 3:
            d.line([(x0, y + hh - 2), (x1, y + hh - 2)], fill=rgba(pal['d']))
        d.line([(x0, y + hh - 1), (x1, y + hh - 1)], fill=rgba(pal['o']))
        for kx in range(x0 + 5 + rnd.randint(0, 8), x1 - 4, 16):
            d.point((kx, y + 2), fill=rgba(pal['dd']))
        y += log_h


def _draw_gnarled_bark(d, x0, y0, x1, y1, rnd):
    """Vertical-fissured ancient oak stump bark with rich shadow grooves & moss flecks."""
    d.rectangle([x0, y0, x1, y1], fill=rgba(BARK['b']))
    x = x0
    while x < x1:
        bw = rnd.randint(4, 7)
        bx1 = min(x1, x + bw)
        c = BARK['b'] if rnd.random() < 0.55 else BARK['l']
        d.rectangle([x, y0, bx1, y1], fill=rgba(c))
        d.line([(x, y0), (x, y1)], fill=rgba(BARK['dd']))
        if bx1 - x >= 3:
            d.line([(x + 1, y0), (x + 1, y1)], fill=rgba(BARK['hl'] if c == BARK['l'] else BARK['l']))
        # Occasional mossy cleft on bark
        for my in range(y0 + rnd.randint(2, 6), y1 - 2, rnd.randint(9, 15)):
            if rnd.random() < 0.42:
                d.ellipse([x, my, min(x1, x + 3), my + 2], fill=rgba(IVY['b']))
                d.point((x + 1, my), fill=rgba(IVY['l']))
        x += bw


# --------------------------------------------------------------------------
# High-Craft Miniature Interior Furniture (Matching build_elven_world.py!)
# --------------------------------------------------------------------------
def draw_ornate_rug(d, cx, cy, rw, rh, base_c, border_c, center_c, oval=True):
    """Woven 16-bit tapestry rug with muted dyes, subtle fabric weave & fringe (no flat fills)."""
    im = d._image
    px = im.load()
    W_i, H_i = im.size
    b_dd, b_d, b_m, b_l = ups.ramp4(ups.mute_rgb(base_c, 0.56, 0.74))
    r_dd, r_d, r_m, r_l = ups.ramp4(ups.mute_rgb(border_c, 0.56, 0.80))
    c_m = (*ups.mute_rgb(center_c, 0.55, 0.86), 255)
    x0, y0 = cx - rw // 2, cy - rh // 2
    x1, y1 = x0 + rw - 1, y0 + rh - 1
    if oval:
        rx, ry = max(1.0, rw * 0.5), max(1.0, rh * 0.5)
        for yy in range(max(0, y0), min(H_i, y1 + 1)):
            for xx in range(max(0, x0), min(W_i, x1 + 1)):
                dist = math.hypot((xx - cx) / rx, (yy - cy) / ry)
                if dist <= 1.0:
                    if dist > 0.90:
                        px[xx, yy] = b_dd
                    elif dist > 0.76:
                        px[xx, yy] = r_m if (xx + yy) % 2 == 0 else r_d
                    elif dist < 0.28 and abs(xx - cx) + abs(yy - cy) <= 4:
                        px[xx, yy] = c_m
                    else:
                        px[xx, yy] = b_m if (xx + yy) % 2 == 0 else b_d
    else:
        for yy in range(max(0, y0), min(H_i, y1 + 1)):
            for xx in range(max(0, x0), min(W_i, x1 + 1)):
                if xx in (x0, x1) or yy in (y0, y1):
                    px[xx, yy] = b_dd
                elif xx in (x0 + 1, x1 - 1) or yy in (y0 + 1, y1 - 1):
                    px[xx, yy] = r_m if (xx + yy) % 2 == 0 else r_d
                elif abs(xx - cx) + abs(yy - cy) <= 3:
                    px[xx, yy] = c_m
                else:
                    px[xx, yy] = b_m if (xx + yy) % 2 == 0 else b_d
        for yy in range(y0 + 2, y1 - 1, 2):
            if 0 <= x0 - 1 < W_i and 0 <= yy < H_i:
                px[x0 - 1, yy] = r_d
            if 0 <= x1 + 1 < W_i and 0 <= yy < H_i:
                px[x1 + 1, yy] = r_d


def draw_moss_nest(d, x, y, quilt=(196, 62, 52)):
    """Hand-shaded mossy leaf-nest bed with layered notched leaves, plump pillow & dithered quilt."""
    im = d._image
    nest = Image.new("RGBA", (24, 22), (0, 0, 0, 0))
    npx = nest.load()
    ups.soft_ground_shadow(nest, 2, 4, 22, 21, 80)
    q_dd, q_d, q_m, q_l = ups.ramp4(ups.mute_rgb(quilt, 0.58, 0.78))
    # Layered leafy moss rim with notched organic perimeter
    cx_, cy_ = 11.5, 10.0
    for yy in range(1, 20):
        for xx in range(1, 23):
            dx, dy = xx - cx_, yy - cy_
            ang = math.atan2(dy, dx)
            wob = 1.0 + 0.08 * math.sin(ang * 6 + 0.5)
            dist = math.hypot(dx / (10.0 * wob), dy / (8.8 * wob))
            if dist <= 1.0:
                if dist > 0.74:
                    lit = (-dx - dy) > 0
                    npx[xx, yy] = (*IVY['l'], 255) if (lit and (xx + yy) % 2 == 0) else ((*IVY['b'], 255) if lit else (*IVY['d'], 255))
                else:
                    npx[xx, yy] = (*IVY['d'], 255)
    # Plump linen pillow at top
    for yy in range(4, 9):
        for xx in range(6, 17):
            if (xx in (6, 16) and yy in (4, 8)):
                continue
            npx[xx, yy] = (242, 236, 220, 255) if yy == 4 else ((224, 216, 198, 255) if yy < 8 else (182, 172, 154, 255))
    # Dithered quilted petal blanket tucked over lower half
    for yy in range(8, 17):
        for xx in range(4, 19):
            dist = math.hypot((xx - cx_) / 7.2, (yy - 12.2) / 4.6)
            if dist <= 1.0:
                lam = (-0.5 * (xx - cx_) / 7.0 - 0.6 * (yy - 12.0) / 4.5) + ups.bayer2(xx, yy) * 0.16
                npx[xx, yy] = q_l if lam > 0.25 else (q_m if lam > -0.2 else (q_d if lam > -0.55 else q_dd))
    nest = ups.material_outline(nest, ups.OUT_WARM, 0.42)
    im.alpha_composite(nest, (x - 1, y - 1))


def draw_cat_basket(d, x, y, cushion=(196, 66, 56), small=False):
    """Braided wicker round cat-basket with plush quilted cushion & linen pillow (no flat + cross!)."""
    im = d._image
    bw = 16 if small else 20
    bh = 15 if small else 18
    bsk = Image.new("RGBA", (bw + 4, bh + 4), (0, 0, 0, 0))
    bpx = bsk.load()
    cx_, cy_ = (bw + 3) * 0.5, (bh + 3) * 0.5
    rx, ry = bw * 0.48, bh * 0.48
    ups.soft_ground_shadow(bsk, 2, 4, bw + 2, bh + 3, 80)
    W_DD, W_D, W_M, W_L = ups.WOOD_OAK
    c_dd, c_d, c_m, c_l = ups.ramp4(ups.mute_rgb(cushion, 0.56, 0.78))
    # Braided wicker rim (alternating diagonal woven reed segments)
    for yy in range(1, bh + 3):
        for xx in range(1, bw + 3):
            dx, dy = xx - cx_, yy - cy_
            dist = math.hypot(dx / rx, dy / ry)
            if dist <= 1.0:
                if dist > 0.70:
                    ang = math.atan2(dy / (ry / rx), dx)
                    weave = int((ang + math.pi) / (math.pi / 8.0))
                    lit = (-dx * 0.6 - dy) > 0
                    if (weave + yy) % 2 == 0:
                        bpx[xx, yy] = W_L if lit else W_M
                    else:
                        bpx[xx, yy] = W_D if lit else W_DD
                else:
                    # Plush quilted cushion with subtle stitched tuft dimples
                    lam = (-dx * 0.5 / rx - dy * 0.6 / ry) + ups.bayer2(xx, yy) * 0.14
                    col = c_l if lam > 0.25 else (c_m if lam > -0.2 else (c_d if lam > -0.55 else c_dd))
                    if (int(abs(dx)) == 3 and int(abs(dy)) == 2):
                        col = c_dd  # quilted tuft button dimple
                    bpx[xx, yy] = col
    # Soft cream linen pillow nestled at top of basket
    pw = 4 if small else 5
    for yy in range(int(cy_ - ry * 0.58), int(cy_ - ry * 0.12) + 1):
        for xx in range(int(cx_ - pw), int(cx_ + pw) + 1):
            if 2 <= xx < bw + 2 and 2 <= yy < bh + 2:
                bpx[xx, yy] = (242, 236, 222, 255) if yy == int(cy_ - ry * 0.58) else ((224, 216, 198, 255) if yy < int(cy_ - ry * 0.12) else (182, 172, 154, 255))
    bsk = ups.material_outline(bsk, ups.OUT_WARM, 0.42)
    im.alpha_composite(bsk, (x - 1, y - 1))


def draw_goblin_hammock(d, x, y, cloth=(172, 118, 66), small=False):
    """Weathered timber-framed goblin cot with slung stitched patchwork quilt & plump pillow."""
    im = d._image
    hw = 17 if small else 22
    cot = Image.new("RGBA", (hw + 4, 19), (0, 0, 0, 0))
    cpx = cot.load()
    ups.soft_ground_shadow(cot, 2, 4, hw + 2, 18, 75)
    c_dd, c_d, c_m, c_l = ups.ramp4(ups.mute_rgb(cloth, 0.54, 0.76))
    # Corner timber posts with rope lashings
    for px_ in (1, hw - 1):
        for yy in range(2, 16):
            cpx[px_, yy] = ups.WOOD_DARK[2 if yy < 6 else 1]
            cpx[px_ + 1, yy] = ups.WOOD_DARK[1 if yy < 12 else 0]
        cpx[px_, 2] = ups.GOLD[3]
    # Slung shaded canvas blanket with stitched patch
    for yy in range(4, 15):
        for xx in range(3, hw - 1):
            if yy == 4:
                cpx[xx, yy] = c_l
            elif yy == 14:
                cpx[xx, yy] = c_dd
            elif (xx + yy) % 5 == 0:
                cpx[xx, yy] = c_d
            else:
                cpx[xx, yy] = c_m if yy < 11 else c_d
    # Plump pillow on left + olive stitched patch on right
    for yy in range(6, 12):
        for xx in range(4, 9):
            cpx[xx, yy] = (238, 230, 208, 255) if yy == 6 else ((218, 208, 186, 255) if yy < 11 else (174, 164, 144, 255))
    for yy in range(7, 13):
        for xx in range(hw - 7, hw - 2):
            cpx[xx, yy] = (92, 132, 88, 255) if (xx + yy) % 2 == 0 else (68, 102, 68, 255)
    cot = ups.material_outline(cot, ups.OUT_WARM, 0.42)
    im.alpha_composite(cot, (x - 1, y - 1))


def draw_furniture_table(d, x, y, w, h, items=()):
    """Plank-grained oak table holding delicate pixel-art bowls, potions & candles (no flat colored dots!)."""
    im = d._image
    tbl = Image.new("RGBA", (w + 4, h + 5), (0, 0, 0, 0))
    tpx = tbl.load()
    ups.soft_ground_shadow(tbl, 2, 4, w + 2, h + 3, 75)
    # Table legs
    for lx in (3, w - 2):
        for ly in range(h - 1, h + 3):
            tpx[lx, ly] = ups.WOOD_DARK[0]
    ups.draw_wood_box(tpx, 2, 2, w, h - 1, ups.WOOD_OAK, seed=w * 13 + len(items) * 5, horizontal=True)
    for xx in range(2, w + 1):
        tpx[xx, 2] = ups.WOOD_OAK[3 if xx < w - 3 else 2]
        tpx[xx, h - 1] = ups.WOOD_DARK[1]
        tpx[xx, h] = ups.WOOD_DARK[0]
    # Delicate shaded tabletop props (mini glazed bowl, corked vial, brass candle/mug)
    for idx, (ix, iy, col) in enumerate(items):
        ix_ = max(3, min(w - 5, ix + 1))
        iy_ = max(2, min(h - 5, iy + 1))
        _, c_d, c_m, c_l = ups.ramp4(ups.mute_rgb(col, 0.58, 0.80))
        if idx % 3 == 0:
            # Tiny glazed ceramic bowl
            tpx[ix_ + 1, iy_] = c_l; tpx[ix_ + 2, iy_] = c_l
            tpx[ix_, iy_ + 1] = c_m; tpx[ix_ + 1, iy_ + 1] = (232, 198, 118, 255); tpx[ix_ + 2, iy_ + 1] = c_m; tpx[ix_ + 3, iy_ + 1] = c_d
            tpx[ix_ + 1, iy_ + 2] = c_d; tpx[ix_ + 2, iy_ + 2] = c_d
        elif idx % 3 == 1:
            # Tiny corked glass potion vial
            tpx[ix_ + 1, iy_] = ups.WOOD_OAK[2]
            tpx[ix_, iy_ + 1] = c_l; tpx[ix_ + 1, iy_ + 1] = c_m; tpx[ix_ + 2, iy_ + 1] = c_d
            tpx[ix_, iy_ + 2] = c_m; tpx[ix_ + 1, iy_ + 2] = c_d; tpx[ix_ + 2, iy_ + 2] = c_d
        else:
            # Tiny ceramic mug or brass candle
            tpx[ix_ + 1, iy_] = (246, 224, 134, 255)
            tpx[ix_ + 1, iy_ + 1] = c_l; tpx[ix_ + 2, iy_ + 1] = c_m
            tpx[ix_ + 1, iy_ + 2] = c_m; tpx[ix_ + 2, iy_ + 2] = c_d
    tbl = ups.material_outline(tbl, ups.OUT_WARM, 0.42)
    im.alpha_composite(tbl, (x - 1, y - 1))


def draw_furniture_hearth(d, x, y, glow=(252, 168, 54)):
    """Weathered stone miniature hearth with soot-stained arch & organic licking flames."""
    im = d._image
    hr = Image.new("RGBA", (26, 19), (0, 0, 0, 0))
    hpx = hr.load()
    S_DD, S_D, S_M, S_L = ups.STONE
    for yy in range(2, 17):
        for xx in range(2, 24):
            if yy == 2:
                hpx[xx, yy] = S_L if xx < 18 else S_M
            elif yy % 4 == 0 or (xx + (yy // 4) * 3) % 6 == 0:
                hpx[xx, yy] = S_DD
            else:
                hpx[xx, yy] = S_M if xx < 16 else S_D
    for yy in range(6, 16):
        for xx in range(6, 20):
            if yy >= 10 or ((xx - 12.5) / 6.5) ** 2 + ((yy - 10) / 3.8) ** 2 <= 1.0:
                hpx[xx, yy] = (34, 20, 20, 255)
    # Organic licking flame tongues
    for tx, th_, tw in ((10, 5, 1.5), (13, 7, 2.2), (16, 4, 1.4)):
        for dy in range(th_):
            yy = 14 - dy
            frac = dy / float(th_)
            hw = tw * (1.0 - frac * 0.8)
            for xx in range(int(tx - hw), int(tx + hw) + 1):
                if 7 <= xx <= 18 and 7 <= yy <= 14:
                    hpx[xx, yy] = (252, 236, 162, 255) if frac < 0.35 else ((*ups.mute_rgb(glow, 0.72, 0.92), 255) if frac < 0.7 else (208, 76, 28, 255))
    hr = ups.material_outline(hr, ups.OUT_COOL, 0.44)
    im.alpha_composite(hr, (x - 1, y - 1))


def draw_furniture_shelf(d, x, y, w, cols):
    """Woodgrained timber bookshelf stocked with varied books & jars."""
    im = d._image
    sh = Image.new("RGBA", (w + 4, 17), (0, 0, 0, 0))
    spx = sh.load()
    ups.draw_wood_box(spx, 2, 2, w, 14, ups.WOOD_DARK, seed=w * 9, horizontal=True)
    for xx in range(3, w):
        spx[xx, 2] = ups.WOOD_OAK[3]
        spx[xx, 7] = ups.WOOD_OAK[2]
        spx[xx, 8] = ups.WOOD_DARK[0]
    for i, c in enumerate(cols):
        bx = 4 + i * 5
        if bx + 3 < w:
            _, c_d, c_m, c_l = ups.ramp4(ups.mute_rgb(c, 0.56, 0.76))
            for yy in range(3, 7):
                spx[bx, yy] = c_l; spx[bx + 1, yy] = c_m; spx[bx + 2, yy] = c_d
            c2 = cols[(i + 2) % len(cols)]
            _, d2, m2, l2 = ups.ramp4(ups.mute_rgb(c2, 0.56, 0.76))
            for yy in range(9, 13):
                spx[bx, yy] = l2; spx[bx + 1, yy] = m2; spx[bx + 2, yy] = d2
    sh = ups.material_outline(sh, ups.OUT_WARM, 0.42)
    im.alpha_composite(sh, (x - 1, y - 1))


def draw_furniture_barrel(d, x, y, w=9, h=11):
    im = d._image
    br = Image.new("RGBA", (w + 4, h + 4), (0, 0, 0, 0))
    bpx = br.load()
    ups.soft_ground_shadow(br, 2, 4, w + 2, h + 3, 70)
    ups.draw_wood_box(bpx, 2, 2, w, h, ups.WOOD_OAK, seed=w * 5 + h, horizontal=False)
    for xx in range(2, w + 1):
        bpx[xx, 4] = ups.IRON[1]; bpx[xx, h - 2] = ups.IRON[1]
        bpx[xx, 2] = ups.WOOD_OAK[3 if xx < w - 2 else 2]
    br = ups.material_outline(br, ups.OUT_WARM, 0.42)
    im.alpha_composite(br, (x - 1, y - 1))


def draw_potted_fern(d, x, y, glow=False):
    im = d._image
    pf = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
    ppx = pf.load()
    ups.soft_ground_shadow(pf, 3, 8, 11, 13, 65)
    # Terracotta pot
    for yy in range(7, 12):
        for xx in range(4, 10):
            ppx[xx, yy] = (182, 106, 68, 255) if xx < 7 else (132, 72, 46, 255)
    for xx in range(3, 11):
        ppx[xx, 6] = (196, 122, 78, 255) if xx < 8 else (142, 78, 50, 255)
    # Irregular leafy fern fronds
    for fx, fy, fc in [(6, 2, IVY['l']), (4, 3, IVY['l']), (8, 3, IVY['b']), (3, 4, IVY['b']), (5, 4, IVY['l']),
                       (7, 4, IVY['b']), (9, 4, IVY['d']), (4, 5, IVY['d']), (6, 5, IVY['b']), (8, 5, IVY['d'])]:
        ppx[fx, fy] = (*fc, 255)
    ppx[5, 3] = (134, 218, 216, 255) if glow else (232, 198, 92, 255)
    pf = ups.material_outline(pf, ups.OUT_WARM, 0.42)
    im.alpha_composite(pf, (x - 1, y - 1))


# --------------------------------------------------------------------------
# Master Open-Roof Dollhouse Building Builder (14 Bespoke Structures!)
# --------------------------------------------------------------------------
def build_open_roof_building(key, w, h, race, roof_style):
    rnd = random.Random((hash(key) & 0xFFFF) + w * 19)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    door_x = w // 2
    door_w = 20
    cut = 12 if race == 'mycelin' else (9 if race == 'goblin' else 6)

    outer_poly = [
        (cut, 0), (w - 1 - cut, 0),
        (w - 1, cut), (w - 1, h - 1 - cut),
        (w - 1 - cut, h - 1), (cut, h - 1),
        (0, h - 1 - cut), (0, cut),
    ]
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).polygon(outer_poly, fill=255)
    inner_poly = [
        (SIDE + 2, BACK), (w - 1 - SIDE - 2, BACK),
        (w - 1 - SIDE, BACK + 2), (w - 1 - SIDE, h - 1 - FRONT - 2),
        (w - 1 - SIDE - 2, h - 1 - FRONT), (SIDE + 2, h - 1 - FRONT),
        (SIDE, h - 1 - FRONT - 2), (SIDE, BACK + 2),
    ]

    # 1. Outer Wall Shell (True Material Craft per Race!)
    if race == 'mycelin':
        _draw_gnarled_bark(d, 0, 0, w - 1, h - 1, rnd)
        d.rectangle([0, 0, w - 1, 3], fill=rgba(IVY['b']))
        d.line([(0, 0), (w - 1, 0)], fill=rgba(IVY['hl']))
        d.line([(0, 4), (w - 1, 4)], fill=rgba(BARK['dd']))
        # Mossy sandstone corner footings
        for sx_c, sy_c in ((5, h - 11), (w - 12, h - 11), (6, 3), (w - 13, 3)):
            d.rounded_rectangle([sx_c, sy_c, sx_c + 6, sy_c + 5], radius=2, fill=rgba(SANDSTONE['b']), outline=rgba(OUTL))
            d.line([(sx_c + 1, sy_c + 1), (sx_c + 5, sy_c + 1)], fill=rgba(SANDSTONE['hl']))
        win_tint = (132, 236, 236) if roof_style == 'mycena' else (246, 214, 134)
    elif race == 'felyne':
        _draw_carved_timber(d, 0, 0, w - 1, h - 1, TIMBER, rnd, log_h=5)
        d.line([(0, 4), (w - 1, 4)], fill=rgba(GOLD['b']))
        # Warm cream-plaster half-timbered back wall panels with decorative red-gold trim
        for px in range(cut + 4, w - cut - 20, 26):
            d.rectangle([px, 5, px + 22, BACK - 2], fill=rgba((234, 220, 188)), outline=rgba(TIMBER['d']))
            d.line([(px + 1, 6), (px + 21, 6)], fill=rgba((246, 236, 208)))
        win_tint = (248, 216, 132)
    elif race == 'goblin':
        _draw_weathered_ashlar(d, 0, 0, w - 1, h - 1, ROCK, rnd, row_h=5, block_w=10)
        d.rectangle([0, 0, w - 1, 3], fill=rgba(IVY['b']))
        d.line([(0, 0), (w - 1, 0)], fill=rgba(IVY['hl']))
        d.line([(0, 4), (w - 1, 4)], fill=rgba(TIMBER['dd']))
        # Riveted iron corner braces on Goblin stonework
        for bx_i, by_i in ((6, 5), (w - 12, 5), (6, h - 11), (w - 12, h - 11)):
            d.rectangle([bx_i, by_i, bx_i + 5, by_i + 5], fill=rgba((74, 82, 94)), outline=rgba(OUTL))
            d.point((bx_i + 2, by_i + 2), fill=rgba(GOLD['hl']))
        win_tint = (122, 238, 152) if roof_style == 'turf_alchemy' else (248, 202, 114)
    else:
        _draw_weathered_ashlar(d, 0, 0, w - 1, h - 1, SANDSTONE, rnd, row_h=5, block_w=11)
        d.rectangle([0, 0, w - 1, 3], fill=rgba(TIMBER['d']))
        d.line([(0, 0), (w - 1, 0)], fill=rgba(TIMBER['hl']))
        d.line([(0, 4), (w - 1, 4)], fill=rgba(GOLD['b']))
        win_tint = (244, 216, 136)

    # Structural corner & side timber pilasters
    for px in range(cut + 2, w - cut - 2, 30):
        d.rectangle([px - 1, 4, px + 2, BACK - 1], fill=rgba(TIMBER['d']), outline=rgba(TIMBER['o']))
        d.line([(px, 5), (px, BACK - 2)], fill=rgba(TIMBER['l']))

    # Arched glowing leaded windows with flower-boxes / moss ledges along back wall!
    n_win = max(2, (w - 34) // 34)
    step_w = (w - 34) // n_win
    for wi in range(n_win):
        wx = 17 + wi * step_w + step_w // 2 - 5
        d.rounded_rectangle([wx - 1, 5, wx + 11, 17], radius=5, fill=rgba(TIMBER['dd']), outline=rgba(OUTL))
        d.rounded_rectangle([wx, 6, wx + 10, 16], radius=4, fill=rgba(win_tint), outline=rgba(TIMBER['b']))
        d.line([(wx + 5, 7), (wx + 5, 15)], fill=rgba(TIMBER['d']))
        d.line([(wx + 1, 11), (wx + 9, 11)], fill=rgba(TIMBER['d']))
        d.point((wx + 3, 8), fill=rgba((255, 252, 232)))
        d.rectangle([wx - 1, 16, wx + 11, 19], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        d.line([(wx, 16), (wx + 10, 16)], fill=rgba(IVY['l']))
        if wi % 2 == 0:
            d.point((wx + 3, 16), fill=rgba((250, 224, 96)))
        else:
            d.point((wx + 7, 16), fill=rgba((248, 244, 226)))

    # 2. Richly Textured Interior Floor Planks / Flagstones
    fl = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    if race == 'shared':
        for y in range(BACK, h - FRONT, 7):
            ri = (y - BACK) // 7
            off = (ri % 2) * 4
            for x in range(SIDE - off, w - SIDE, 9):
                c = FLOOR_STONE[rnd.randint(0, len(FLOOR_STONE) - 1)]
                fd.rectangle([x, y, x + 8, y + 6], fill=rgba(c))
                fd.line([(x, y), (x + 8, y)], fill=rgba(shade(c, 1.10)))
                fd.line([(x, y + 6), (x + 8, y + 6)], fill=rgba(SANDSTONE['mortar']))
                fd.line([(x + 8, y), (x + 8, y + 6)], fill=rgba(SANDSTONE['mortar']))
        fd.rectangle([SIDE + 3, BACK + 3, w - SIDE - 4, h - FRONT - 4], outline=rgba(TIMBER['b']))
    else:
        f_pal = FLOOR_ROOT if race == 'mycelin' else (FLOOR_CEDAR if race == 'felyne' else FLOOR_BURROW)
        seam = shade(f_pal[3], 0.68)
        hl_c = shade(f_pal[0], 1.15)
        for i, y in enumerate(range(BACK, h - FRONT, 4)):
            c = f_pal[i % len(f_pal)]
            y2 = min(h - FRONT, y + 3)
            fd.rectangle([SIDE, y, w - SIDE, y2], fill=rgba(c))
            fd.line([(SIDE, y), (w - SIDE, y)], fill=rgba(hl_c))
            fd.line([(SIDE, y2), (w - SIDE, y2)], fill=rgba(seam))
            off = (i * 11) % 18
            for x in range(SIDE + off, w - SIDE, 18):
                fd.line([(x, y), (x, y2)], fill=rgba(seam))
                if rnd.random() < 0.28:
                    fd.point((x + 5, y + 1), fill=rgba(seam))

    in_mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(in_mask).polygon(inner_poly, fill=255)
    im.paste(fl, (0, 0), in_mask)

    # Cozy depth shadows cast by interior walls
    d.rectangle([SIDE + 2, BACK, w - SIDE - 3, BACK + 3], fill=(24, 18, 16, 86))
    d.rectangle([SIDE, BACK + 3, SIDE + 3, h - FRONT - 3], fill=(24, 18, 16, 56))

    # 3. Warm Ornate Center Rug & Bespoke Furniture (Distinct per Building!)
    cx_in, cy_in = w // 2, BACK + (h - BACK - FRONT) // 2 + 2
    if race == 'mycelin':
        rug_pal = {
            'elder_stump':      ((62, 114, 62), (186, 152, 74)),
            'spore_apothecary': ((46, 112, 114), (108, 212, 206)),
            'chef_toadstool':   ((138, 86, 42), (226, 178, 72)),
            'cloudcap_den':     ((104, 82, 122), (212, 194, 218)),
        }.get(key, ((64, 114, 62), (104, 156, 84)))
        draw_ornate_rug(d, cx_in, cy_in, 44, 24, rug_pal[0], rug_pal[1], (248, 236, 174), oval=True)
    elif race == 'felyne':
        f_rug = {
            'canteen_hall': ((176, 62, 50), (232, 186, 82), 54, 24, False),
            'bell_parlour': ((54, 114, 96), (236, 196, 86), 46, 24, True),
            'scout_roost':  ((132, 92, 52), (214, 178, 92), 44, 22, False),
            'hearth_lodge': ((144, 58, 66), (226, 184, 88), 46, 24, False),
        }[key]
        draw_ornate_rug(d, cx_in, cy_in, f_rug[2], f_rug[3], f_rug[0], f_rug[1], (252, 240, 198), oval=f_rug[4])
    elif race == 'goblin':
        g_rug = {
            'waterwheel_forge': ((96, 78, 66), (168, 124, 72), False),
            'fizz_burrow':      ((56, 108, 86), (124, 212, 146), True),
            'shiny_bazaar':     ((146, 52, 68), (238, 196, 78), False),
            'skillet_mound':    ((148, 82, 46), (224, 174, 74), True),
        }[key]
        draw_ornate_rug(d, cx_in, cy_in, 44, 22, g_rug[0], g_rug[1], (244, 206, 86), oval=g_rug[2])

    if key == 'elder_stump':
        draw_moss_nest(d, 13, 21, (198, 58, 48))
        draw_moss_nest(d, w - 35, 21, (104, 106, 156))
        draw_furniture_shelf(d, w // 2 - 16, 20, 32, [(238, 224, 178), (98, 224, 224), (212, 86, 68)])
        draw_furniture_table(d, 14, h - 29, 24, 12, [(4, 3, (112, 236, 236)), (11, 3, (246, 232, 184)), (17, 3, (216, 82, 64))])
        draw_potted_fern(d, w - 25, h - 29, glow=True)
    elif key == 'spore_apothecary':
        draw_moss_nest(d, 13, 21, (76, 192, 202))
        draw_moss_nest(d, w - 35, 21, (82, 196, 152))
        draw_furniture_shelf(d, w // 2 - 16, 20, 32, [(84, 234, 238), (138, 248, 212), (242, 204, 88)])
        draw_furniture_table(d, w - 38, h - 29, 24, 12, [(4, 3, (88, 240, 244)), (11, 3, (158, 250, 222)), (17, 3, (246, 202, 82))])
        draw_potted_fern(d, 14, h - 29, glow=True)
    elif key == 'chef_toadstool':
        draw_moss_nest(d, 13, 21, (226, 164, 48))
        draw_moss_nest(d, w - 35, 21, (206, 62, 52))
        draw_furniture_hearth(d, w // 2 - 11, 20, (254, 174, 52))
        draw_furniture_table(d, 14, h - 28, 24, 11, [(4, 3, (242, 198, 92)), (11, 3, (206, 86, 62)), (17, 3, (112, 186, 84))])
        draw_furniture_barrel(d, w - 25, h - 28)
    elif key == 'cloudcap_den':
        draw_moss_nest(d, 12, 21, (214, 198, 218))
        draw_moss_nest(d, w - 34, 21, (114, 176, 104))
        # Carved woodland weaving loom with draped pastel yarn!
        d.rectangle([w // 2 - 13, 21, w // 2 + 13, 33], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        d.line([(w // 2 - 12, 22), (w // 2 + 12, 22)], fill=rgba(TIMBER['hl']))
        for lx in range(w // 2 - 10, w // 2 + 11, 3):
            d.line([(lx, 24), (lx, 31)], fill=rgba((242, 234, 224)))
        d.rectangle([w // 2 - 9, 27, w // 2 + 9, 31], fill=rgba((186, 148, 198)))
        draw_potted_fern(d, 14, h - 28, glow=False)
        draw_potted_fern(d, w - 24, h - 28, glow=True)
    elif key == 'canteen_hall':
        draw_cat_basket(d, 12, 22, (206, 64, 54))
        draw_cat_basket(d, w - 34, 22, (72, 136, 188))
        draw_furniture_hearth(d, w // 2 - 11, 20, (254, 148, 48))
        # Copper broth cauldron simmering right in front of the kitchen hearth!
        d.ellipse([w // 2 - 6, 30, w // 2 + 6, 39], fill=rgba((172, 86, 42)), outline=rgba(OUTL))
        d.ellipse([w // 2 - 4, 31, w // 2 + 4, 35], fill=rgba((244, 196, 76)))
        # Two bustling feast tables + stools + spice barrels!
        draw_furniture_table(d, 16, h - 30, 36, 13, [(5, 3, (248, 228, 164)), (14, 3, (224, 108, 62)), (24, 3, (112, 188, 226))])
        draw_furniture_table(d, w - 52, h - 30, 36, 13, [(6, 3, (244, 214, 114)), (16, 3, (218, 94, 68)), (26, 3, (96, 186, 98))])
        draw_furniture_barrel(d, 36, 22)
        draw_furniture_barrel(d, w - 46, 22)
    elif key == 'bell_parlour':
        draw_cat_basket(d, 13, 22, (192, 62, 68))
        draw_cat_basket(d, w - 35, 22, (88, 148, 108))
        draw_furniture_shelf(d, w // 2 - 16, 20, 32, [(248, 212, 82), (242, 228, 196), (112, 186, 142)])
        # Bell-polishing workbench gleaming with golden brass bells & silk ribbons
        draw_furniture_table(d, 14, h - 29, 26, 12, [(4, 3, (248, 212, 74)), (12, 3, (218, 76, 86)), (19, 3, (248, 212, 74))])
        draw_potted_fern(d, w - 25, h - 29, glow=False)
    elif key == 'scout_roost':
        draw_cat_basket(d, 13, 22, (74, 134, 78))
        draw_cat_basket(d, w - 35, 22, (218, 148, 58))
        # Cartographer's map table with parchment scroll, red route pins & brass spyglass!
        draw_furniture_table(d, w // 2 - 15, 21, 30, 14, [(4, 3, (244, 232, 192)), (13, 3, (218, 72, 62)), (21, 3, (226, 182, 72))])
        draw_furniture_barrel(d, 14, h - 28)
        draw_potted_fern(d, w - 24, h - 28, glow=False)
    elif key == 'hearth_lodge':
        draw_cat_basket(d, 13, 22, (124, 96, 146))
        draw_cat_basket(d, w - 35, 22, (68, 142, 136))
        draw_furniture_hearth(d, w // 2 - 11, 20, (254, 158, 54))
        # Hunter's shield & lance display table + supply crate
        draw_furniture_table(d, 14, h - 29, 24, 11, [(4, 3, (176, 186, 202)), (14, 3, (224, 174, 68))])
        draw_furniture_barrel(d, w - 25, h - 28)
    elif key == 'waterwheel_forge':
        draw_goblin_hammock(d, 12, 21, (164, 116, 66))
        draw_goblin_hammock(d, w - 36, 21, (118, 138, 86))
        draw_furniture_hearth(d, w // 2 - 11, 20, (254, 132, 42))
        # Horned iron anvil with glowing orange ingot + turquoise quenching barrel!
        d.rectangle([15, h - 28, 30, h - 20], fill=rgba((78, 88, 106)), outline=rgba(OUTL))
        d.line([(16, h - 27), (29, h - 27)], fill=rgba((158, 172, 194)))
        d.line([(19, h - 24), (26, h - 24)], fill=rgba((254, 158, 54)), width=2)
        d.ellipse([w - 31, h - 29, w - 18, h - 18], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        d.ellipse([w - 29, h - 27, w - 20, h - 20], fill=rgba(WATER['l']))
        d.point((w - 26, h - 25), fill=rgba(WATER['foam']))
    elif key == 'fizz_burrow':
        draw_goblin_hammock(d, 12, 21, (88, 136, 80))
        draw_goblin_hammock(d, w - 36, 21, (72, 132, 138))
        draw_furniture_shelf(d, w // 2 - 16, 20, 32, [(62, 232, 124), (244, 174, 46), (108, 224, 240)])
        # Bubbling copper alembic still & alchemy workbench
        draw_furniture_table(d, 14, h - 28, 26, 11, [(4, 3, (62, 236, 124)), (12, 3, (244, 174, 46)), (19, 3, (96, 228, 244))])
        d.ellipse([w - 28, h - 28, w - 17, h - 19], fill=rgba((186, 102, 54)), outline=rgba(OUTL))
        d.ellipse([w - 25, h - 26, w - 20, h - 22], fill=rgba((96, 246, 148)))
    elif key == 'shiny_bazaar':
        draw_goblin_hammock(d, 12, 21, (152, 94, 118))
        draw_goblin_hammock(d, w - 36, 21, (182, 134, 66))
        # Gleaming iron-bound treasure chests & velvet gem display tables!
        for cx_b, gems in ((w // 2 - 15, [(252, 222, 84), (234, 82, 74)]), (w // 2 + 2, [(92, 214, 246), (252, 222, 84)])):
            d.rectangle([cx_b, 21, cx_b + 13, 31], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
            d.line([(cx_b + 1, 25), (cx_b + 12, 25)], fill=rgba(GOLD['b']))
            d.point((cx_b + 4, 23), fill=rgba(gems[0]))
            d.point((cx_b + 9, 23), fill=rgba(gems[1]))
        draw_furniture_table(d, 14, h - 28, 24, 11, [(4, 3, (252, 218, 78)), (11, 3, (232, 68, 86)), (17, 3, (88, 222, 244))])
        draw_furniture_barrel(d, w - 25, h - 28)
    elif key == 'skillet_mound':
        draw_goblin_hammock(d, 12, 21, (192, 74, 56))
        draw_goblin_hammock(d, w - 36, 21, (102, 142, 78))
        draw_furniture_hearth(d, w // 2 - 11, 20, (254, 164, 48))
        # Roasting skewer rack, chopping table & spiced cider kegs!
        draw_furniture_table(d, 14, h - 28, 24, 11, [(4, 3, (206, 98, 52)), (11, 3, (242, 196, 84)), (17, 3, (96, 178, 74))])
        draw_furniture_barrel(d, w - 26, h - 28)
        draw_furniture_barrel(d, w - 36, h - 28)
    elif key == 'crossroads_pavilion':
        # Bustling 3-race trade pavilion counters with mushrooms, fish, brass gears & golden balance scales!
        draw_furniture_table(d, 13, 21, 38, 14, [(4, 3, (232, 82, 60)), (13, 3, (94, 224, 226)), (22, 3, (246, 208, 78)), (30, 3, (124, 198, 96))])
        draw_furniture_table(d, w - 51, 21, 38, 14, [(4, 3, (248, 236, 196)), (13, 3, (112, 188, 224)), (22, 3, (236, 162, 58)), (30, 3, (218, 82, 92))])
        # Central wooden guild counter with gleaming brass trade scales
        d.rectangle([w // 2 - 9, 22, w // 2 + 9, 34], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        d.line([(w // 2 - 8, 23), (w // 2 + 8, 23)], fill=rgba(TIMBER['hl']))
        d.line([(w // 2 - 5, 27), (w // 2 + 5, 27)], fill=rgba(GOLD['hl']))
        d.point((w // 2 - 5, 29), fill=rgba(GOLD['b']))
        d.point((w // 2 + 5, 29), fill=rgba(GOLD['b']))
        draw_furniture_barrel(d, 14, h - 28)
        draw_potted_fern(d, w - 25, h - 28, glow=True)
    elif key == 'se_berry_greenhouse':
        for bx in (14, w // 2 - 12, w - 38):
            d.rectangle([bx, 22, bx + 24, 39], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
            d.rectangle([bx + 2, 24, bx + 22, 37], fill=rgba((62, 48, 36)))
            for sy_g in (27, 32):
                d.line([(bx + 3, sy_g), (bx + 21, sy_g)], fill=rgba((46, 34, 24)))
            d.ellipse([bx + 3, 24, bx + 11, 31], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
            d.ellipse([bx + 4, 25, bx + 9, 29], fill=rgba(IVY['l']))
            d.ellipse([bx + 12, 27, bx + 21, 35], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
            d.ellipse([bx + 13, 28, bx + 19, 33], fill=rgba(IVY['l']))
            d.point((bx + 6, 26), fill=rgba((234, 68, 78)))
            d.point((bx + 15, 30), fill=rgba((94, 236, 238)))
            d.point((bx + 18, 28), fill=rgba((248, 214, 78)))
        draw_potted_fern(d, 14, h - 27, glow=True)
        draw_potted_fern(d, w - 24, h - 27, glow=False)

    # 4. South Doorway Arch, Threshold Steps & Carved Side Columns
    dl, dr = door_x - door_w // 2, door_x + door_w // 2
    d.rectangle([dl, h - FRONT - 1, dr, h - 1], fill=rgba(TRAIL['stone_b']))
    d.line([(dl, h - FRONT), (dr, h - FRONT)], fill=rgba(TIMBER['d']))
    d.line([(dl, h - FRONT + 4), (dr, h - FRONT + 4)], fill=rgba(SANDSTONE['mortar']))
    for cx_p in (dl - 3, dr + 1):
        d.rectangle([cx_p, h - FRONT - 3, cx_p + 2, h - 1], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
        d.point((cx_p + 1, h - FRONT - 2), fill=rgba(GOLD['hl']))
    if race == 'felyne':
        d.ellipse([door_x - 4, h - 8, door_x + 4, h - 4], fill=rgba((214, 146, 76)))

    # 5. Clip to Chamfered Silhouette & Add Lush Climbing Ivy + Mossy Corner Bases!
    clipped = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    clipped.paste(im, (0, 0), mask)
    cd = ImageDraw.Draw(clipped)
    cd.polygon(outer_poly, outline=rgba(OUTL))
    cd.line([(dl + 1, h - 1), (dr - 1, h - 1)], fill=rgba(TRAIL['stone_b']))

    vine_anchors = [
        (cut + 1, 2), (w - cut - 4, 2),
        (3, cut + 6), (w - 5, cut + 8),
        (3, h - cut - 8), (w - 5, h - cut - 8),
        (dl - 5, h - 5), (dr + 4, h - 5),
    ]
    for vi, (vx, vy) in enumerate(vine_anchors):
        for k in range(5):
            dx = rnd.randint(-4, 4)
            dy = rnd.randint(-3, 3)
            col = IVY['l'] if k % 2 == 0 else IVY['b']
            cd.ellipse([vx + dx - 2, vy + dy - 1, vx + dx + 2, vy + dy + 2], fill=rgba(col), outline=rgba(IVY['d']))
        if vi % 3 == 0:
            cd.point((vx, vy), fill=rgba((246, 206, 78)))
        elif vi % 2 == 0 and race == 'mycelin':
            cd.point((vx, vy), fill=rgba((116, 246, 246)))
    if race == 'mycelin':
        m_cap = {'amanita': (198, 56, 46), 'mycena': (72, 186, 198), 'chanterelle': (218, 158, 46)}.get(roof_style, (194, 168, 204))
        for mx_s, my_s in ((dl - 8, h - 4), (dr + 6, h - 4)):
            cd.rectangle([mx_s, my_s, mx_s + 2, my_s + 2], fill=rgba((232, 222, 198)))
            cd.ellipse([mx_s - 2, my_s - 3, mx_s + 4, my_s + 1], fill=rgba(m_cap), outline=rgba(OUTL))
            cd.point((mx_s, my_s - 2), fill=rgba((252, 250, 240)))

    return clipped


# --------------------------------------------------------------------------
# Hand-Textured Roof Builder (3D Bayer-Dithered Caps · Bespoke Palico · Turf Burrows · Bazaar Tent!)
# --------------------------------------------------------------------------
BAYER4 = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)


def _draw_botanical_mushroom_roof(roofs, cx, cy, bw, bh, roof_style, seed):
    """3D Bayer 4x4 dithered botanical mushroom-cap roof with fluted radial gills & 3/4 mossy-bark facade."""
    sw, sh = bw + 36, bh + 38
    cx_s = sw // 2
    cy_s = sh // 2 - 4
    spr = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spr)

    ramps = {
        'amanita':     [(88, 22, 24), (144, 34, 34), (192, 54, 44), (222, 86, 66), (242, 136, 108)],
        'mycena':      [(24, 72, 80), (42, 114, 120), (74, 162, 164), (124, 208, 204), (186, 240, 234)],
        'chanterelle': [(92, 54, 20), (146, 88, 30), (196, 130, 44), (228, 172, 68), (248, 216, 126)],
        'puffball':    [(76, 60, 84), (118, 98, 126), (164, 140, 168), (206, 188, 206), (240, 230, 238)],
    }[roof_style]
    win_col = (140, 236, 236) if roof_style == 'mycena' else (248, 216, 132)

    # 1. Lower 3/4-view gnarled-bark cottage facade & recessed arched round timber door
    fw0 = cx_s - (bw // 2 - 4)
    fw1 = cx_s + (bw // 2 - 4)
    fy0 = cy_s + bh // 2 - 25
    fy1 = cy_s + bh // 2 + 3
    sd.rounded_rectangle([fw0, fy0, fw1, fy1], radius=8, fill=rgba(BARK['d']), outline=rgba(OUTL))
    for vx_b in range(fw0 + 3, fw1 - 2, 5):
        sd.line([(vx_b, fy0 + 1), (vx_b, fy1 - 1)], fill=rgba(BARK['b']))
        sd.line([(vx_b + 1, fy0 + 1), (vx_b + 1, fy1 - 1)], fill=rgba(BARK['dd']))
    # Soft eaves cast shadow across upper front wall
    sd.rectangle([fw0 + 2, fy0 + 1, fw1 - 2, fy0 + 7], fill=(16, 14, 16, 140))
    # Arched round wooden doorway with planks & brass handle
    sd.rounded_rectangle([cx_s - 9, fy1 - 16, cx_s + 9, fy1], radius=7, fill=rgba(TIMBER['l']), outline=rgba(OUTL))
    for dx_p in (-4, 0, 4):
        sd.line([(cx_s + dx_p, fy1 - 14), (cx_s + dx_p, fy1 - 1)], fill=rgba(TIMBER['d']))
    sd.point((cx_s + 5, fy1 - 7), fill=rgba(GOLD['hl']))
    # Flanking warm glowing porthole windows + leafy ivy corners
    for px_w in (fw0 + 10, fw1 - 18):
        sd.ellipse([px_w, fy1 - 14, px_w + 8, fy1 - 6], fill=rgba(win_col), outline=rgba(OUTL))
        sd.line([(px_w + 4, fy1 - 13), (px_w + 4, fy1 - 7)], fill=rgba(TIMBER['d']))
        sd.point((px_w + 2, fy1 - 12), fill=rgba((255, 252, 236)))
    for ivx, ivy in ((fw0 + 5, fy1 - 3), (fw1 - 6, fy1 - 3), (cx_s - 13, fy1 - 2), (cx_s + 13, fy1 - 2)):
        sd.ellipse([ivx - 5, ivy - 3, ivx + 5, ivy + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
        sd.point((ivx - 2, ivy - 1), fill=rgba(IVY['hl']))

    # 2. Fluted Radial Gill Underside
    px = spr.load()
    gill_rx = bw * 0.55
    gill_ry = 14.0
    gill_cy = fy0 + 2.5
    for py_g in range(max(1, int(gill_cy - gill_ry - 1)), min(sh - 1, int(gill_cy + gill_ry + 2))):
        for px_g in range(max(1, int(cx_s - gill_rx - 1)), min(sw - 1, int(cx_s + gill_rx + 2))):
            dx = (px_g - cx_s) / gill_rx
            dy = (py_g - gill_cy) / gill_ry
            r2 = dx * dx + dy * dy
            if r2 <= 1.0 and dy >= -0.18:
                ang = math.atan2(dy * 1.45 + 0.35, dx)
                rib = math.sin(ang * 30.0)
                ao = 0.70 + 0.30 * min(1.0, math.sqrt(r2))
                if rib > 0.15:
                    gc = (int(228 * ao), int(208 * ao), int(168 * ao), 255)
                elif rib > -0.35:
                    gc = (int(194 * ao), int(170 * ao), int(132 * ao), 255)
                else:
                    gc = (int(134 * ao), int(108 * ao), int(80 * ao), 255)
                px[px_g, py_g] = gc
            elif r2 <= 1.10 and dy >= 0.0:
                px[px_g, py_g] = rgba(OUTL)

    # 3. 3D Volumetric Sculpted Mushroom Cap Dome (Bayer 4x4 ordered dithering, full seamless footprint coverage!)
    cap_rx = bw * 0.59 + (2.0 if roof_style == 'chanterelle' else 0.0)
    cap_ry = bh * 0.55
    cap_cy = cy_s - 5.5
    cap_mask = np.zeros((sh, sw), dtype=bool)
    lx, ly, lz = -0.52, -0.58, 0.63

    # Raised 3D-shaded spots (scaled cleanly to cap size)
    if roof_style == 'amanita':
        spots = [
            (-cap_rx * 0.44, -cap_ry * 0.28, 7.2, 5.0),
            (cap_rx * 0.04,  -cap_ry * 0.50, 8.2, 5.4),
            (cap_rx * 0.48,  -cap_ry * 0.18, 6.6, 4.6),
            (-cap_rx * 0.22,  cap_ry * 0.14, 6.2, 4.4),
            (cap_rx * 0.28,   cap_ry * 0.22, 5.4, 3.8),
            (-cap_rx * 0.62,  cap_ry * 0.10, 4.8, 3.5),
        ]
    elif roof_style == 'puffball':
        spots = [
            (-cap_rx * 0.40, -cap_ry * 0.26, 6.2, 4.4),
            (cap_rx * 0.12,  -cap_ry * 0.44, 6.8, 4.6),
            (cap_rx * 0.48,  -cap_ry * 0.14, 5.8, 4.0),
            (-cap_rx * 0.12,  cap_ry * 0.10, 5.4, 3.8),
            (cap_rx * 0.30,   cap_ry * 0.24, 4.8, 3.4),
        ]
    else:
        spots = []

    arch_half = bw * 0.42
    for y_c in range(2, sh - 2):
        for x_c in range(2, sw - 2):
            dx_raw = x_c - cx_s
            dy_raw = y_c - cap_cy
            ang = math.atan2(dy_raw, dx_raw)
            if roof_style == 'chanterelle':
                wave = 1.0 + 0.062 * math.sin(ang * 7.0 + 0.5) + 0.028 * math.cos(ang * 3.0)
            elif roof_style == 'mycena':
                wave = 1.0 + 0.028 * math.sin(ang * 12.0)
            else:
                wave = 1.0 + 0.024 * math.sin(ang * 5.0 + 1.1)

            top_pinch = 1.0 - 0.12 * max(0.0, -dy_raw / cap_ry) ** 2
            nx = dx_raw / (cap_rx * wave * top_pinch)
            ny = dy_raw / (cap_ry * (0.85 if dy_raw > 0 else 1.0) * wave)
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            # Graceful arched front brim revealing fluted radial gills underneath
            brim_cut = cap_ry * 0.56 - 4.2 * math.cos(min(1.0, abs(dx_raw) / max(1.0, arch_half)) * math.pi * 0.5)
            if dy_raw > cap_ry * 0.42 and abs(dx_raw) < arch_half and dy_raw > brim_cut:
                continue

            cap_mask[y_c, x_c] = True
            nz = math.sqrt(max(0.02, 1.0 - r2))

            rib_mod = 0.0
            if roof_style == 'mycena':
                rib_mod = 0.11 * math.sin(ang * 20.0) * (0.30 + 0.70 * math.sqrt(r2))
            elif roof_style == 'chanterelle':
                fold = math.sin(ang * 7.0 + 0.5) * max(0.0, math.sqrt(r2) - 0.30)
                rib_mod = 0.17 * fold - (0.14 if r2 < 0.16 else 0.0)

            ndotl = max(0.0, nx * lx + ny * ly + nz * lz) + rib_mod
            rim_ao = 1.0 - 0.34 * max(0.0, ny) ** 1.5
            val = max(0.0, min(0.999, ndotl * rim_ao))

            scaled = val * (len(ramps) - 1)
            idx_lo = int(scaled)
            frac = scaled - idx_lo
            bayer_t = (BAYER4[y_c & 3][x_c & 3] + 0.5) / 16.0
            idx = min(len(ramps) - 1, idx_lo + (1 if frac > bayer_t else 0))
            col = ramps[idx]

            # 3D-shaded cream velum spots on Amanita & Puffball!
            if spots:
                for spx, spy, srx, sry in spots:
                    sdx = (dx_raw - spx) / srx
                    sdy = (dy_raw - spy) / sry
                    sr2 = sdx * sdx + sdy * sdy
                    if sr2 <= 1.0:
                        if sdx + sdy < -0.25:
                            col = (254, 250, 238)
                        elif sdy > 0.45:
                            col = (206, 192, 174)
                        else:
                            col = (242, 234, 214)
                        break
                    elif sr2 <= 1.42 and sdy > 0.25:
                        col = ramps[max(0, idx - 1)]

            px[x_c, y_c] = (col[0], col[1], col[2], 255)

    # 4. Crisp 1px dark pixel-art outline around the organic cap silhouette
    for y_c in range(1, sh - 1):
        for x_c in range(1, sw - 1):
            if not cap_mask[y_c, x_c]:
                if (cap_mask[y_c - 1, x_c] or cap_mask[y_c + 1, x_c] or
                        cap_mask[y_c, x_c - 1] or cap_mask[y_c, x_c + 1]):
                    px[x_c, y_c] = rgba(OUTL)

    # 5. Bespoke botanical rooftop character details!
    if roof_style == 'mycena':
        for mx_m, my_m in ((cx_s + 24, cy_s - 12), (cx_s + 29, cy_s - 8), (cx_s + 20, cy_s - 9)):
            sd.ellipse([mx_m - 4, my_m - 2, mx_m + 4, my_m + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
        sd.point((cx_s + 23, cy_s - 13), fill=rgba(IVY['hl']))
        sd.line([(cx_s, int(cap_cy - cap_ry) - 1), (cx_s, int(cap_cy - cap_ry) - 7)], fill=rgba(GOLD['hl']), width=2)
        sd.point((cx_s, int(cap_cy - cap_ry) - 8), fill=rgba((255, 252, 224)))
    elif roof_style == 'chanterelle':
        # Cozy stone-and-brass kitchen hearth chimney on shaded right slope
        chx = cx_s + 24
        chy = int(cap_cy - cap_ry * 0.65)
        sd.rectangle([chx, chy - 9, chx + 8, chy + 5], fill=rgba(SANDSTONE['d']), outline=rgba(OUTL))
        sd.line([(chx + 1, chy - 8), (chx + 1, chy + 4)], fill=rgba(SANDSTONE['l']))
        sd.rectangle([chx - 1, chy - 12, chx + 9, chy - 9], fill=rgba(GOLD['b']), outline=rgba(OUTL))
        sd.line([(chx, chy - 11), (chx + 8, chy - 11)], fill=rgba(GOLD['hl']))
    elif roof_style == 'amanita':
        # Cozy mossy tuft & wooden lantern chimney on Elder's Great Stump
        for mx_m, my_m in ((cx_s - 28, cy_s + 2), (cx_s - 23, cy_s + 5)):
            sd.ellipse([mx_m - 4, my_m - 2, mx_m + 4, my_m + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
        sd.point((cx_s - 29, cy_s + 1), fill=rgba(IVY['hl']))
        chx = cx_s + 26
        chy = int(cap_cy - cap_ry * 0.55)
        sd.rectangle([chx, chy - 7, chx + 7, chy + 5], fill=rgba(BARK['b']), outline=rgba(OUTL))
        sd.rectangle([chx - 1, chy - 10, chx + 8, chy - 7], fill=rgba(GOLD['b']), outline=rgba(OUTL))
    else:
        # Creeping emerald ivy & autumn golden leaves on Cloudcap Den
        for ivx, ivy in ((cx_s + 22, cy_s - 5), (cx_s + 28, cy_s + 1), (cx_s + 18, cy_s)):
            sd.ellipse([ivx - 4, ivy - 2, ivx + 4, ivy + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
            sd.point((ivx - 1, ivy - 1), fill=rgba(IVY['hl']))
        sd.point((cx_s + 25, cy_s - 2), fill=rgba((246, 204, 76)))

    roofs.alpha_composite(spr, (cx - cx_s, cy - cy_s - 2))


def _draw_goblin_turf_burrow_roof(roofs, cx, cy, bw, bh, roof_style, seed):
    """3D Bayer-dithered rolling mossy turf-mound burrow roof (completely drapes over the stone walls!)
    with gnarled root-beams, recessed round hobbit/goblin door, wildflowers & unique copper/brick chimneys."""
    sw, sh = bw + 34, bh + 44
    cx_s = sw // 2
    cy_s = sh // 2
    spr = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spr)
    srnd = random.Random(seed)

    # 1. Lower 3/4-view stone & timber burrow facade with arched iron-bound round wooden door!
    fw0 = cx_s - (bw // 2 - 2)
    fw1 = cx_s + (bw // 2 - 2)
    fy0 = cy_s + bh // 2 - 26
    fy1 = cy_s + bh // 2 + 2
    _draw_weathered_ashlar(sd, fw0, fy0, fw1, fy1, ROCK, srnd, row_h=5, block_w=9)
    sd.rectangle([fw0, fy0, fw1, fy1], outline=rgba(OUTL))
    # Soft turf overhang shadow
    sd.rectangle([fw0 + 1, fy0 + 1, fw1 - 1, fy0 + 7], fill=(14, 18, 14, 140))
    # Arched recessed round hobbit/goblin door with riveted iron strap hinges!
    sd.rounded_rectangle([cx_s - 10, fy1 - 17, cx_s + 10, fy1], radius=9, fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    sd.rounded_rectangle([cx_s - 8, fy1 - 15, cx_s + 8, fy1 - 1], radius=7, fill=rgba(TIMBER['l']))
    for dx_p in (-4, 0, 4):
        sd.line([(cx_s + dx_p, fy1 - 14), (cx_s + dx_p, fy1 - 1)], fill=rgba(TIMBER['d']))
    sd.line([(cx_s - 7, fy1 - 9), (cx_s + 2, fy1 - 9)], fill=rgba((66, 74, 86)), width=2)
    sd.point((cx_s + 5, fy1 - 7), fill=rgba(GOLD['hl']))
    # Flanking glowing round porthole windows
    w_col = (126, 244, 154) if roof_style == 'turf_alchemy' else (252, 208, 114)
    for px_w in (fw0 + 12, fw1 - 21):
        sd.ellipse([px_w, fy1 - 15, px_w + 9, fy1 - 6], fill=rgba(w_col), outline=rgba(OUTL))
        sd.line([(px_w + 4, fy1 - 14), (px_w + 4, fy1 - 7)], fill=rgba(TIMBER['dd']))
        sd.line([(px_w + 1, fy1 - 10), (px_w + 8, fy1 - 10)], fill=rgba(TIMBER['dd']))
        sd.point((px_w + 2, fy1 - 13), fill=rgba((255, 252, 236)))
    # Lush moss & fern footings along lower stonework
    for ivx, ivy in ((fw0 + 5, fy1 - 3), (fw1 - 6, fy1 - 3), (cx_s - 14, fy1 - 2), (cx_s + 14, fy1 - 2)):
        sd.ellipse([ivx - 5, ivy - 3, ivx + 5, ivy + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
        sd.point((ivx - 1, ivy - 1), fill=rgba(IVY['hl']))

    # 2. 3D Bayer 4x4 Dithered Lush Rolling Mossy Turf Mound (full seamless coverage over all 4 corners!)
    px = spr.load()
    turf_ramp = [(24, 58, 34), (38, 86, 46), (58, 116, 58), (86, 146, 72), (122, 178, 92)]
    m_rx = bw * 0.59
    m_ry = bh * 0.55
    m_cy = cy_s - 5.0
    m_mask = np.zeros((sh, sw), dtype=bool)
    lx, ly, lz = -0.50, -0.58, 0.64

    for y_c in range(3, sh - 3):
        for x_c in range(3, sw - 3):
            dx_raw = x_c - cx_s
            dy_raw = y_c - m_cy
            ang = math.atan2(dy_raw, dx_raw)
            wave = 1.0 + 0.032 * math.sin(ang * 6.0 + 0.4) + 0.02 * math.cos(ang * 11.0)
            nx = dx_raw / (m_rx * wave)
            ny = dy_raw / (m_ry * (0.86 if dy_raw > 0 else 1.0) * wave)
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            # Arched front brow opening neatly above the round goblin doorway!
            if dy_raw > m_ry * 0.44 and abs(dx_raw) < 22 and dy_raw > (m_ry * 0.62 - 6.5 * math.cos(dx_raw / 22.0 * math.pi * 0.5)):
                continue

            m_mask[y_c, x_c] = True
            nz = math.sqrt(max(0.02, 1.0 - r2))
            # Subtle organic rolling hillock undulation + grass-tuft micro-texture
            tuft = 0.06 * math.sin(x_c * 0.55 + y_c * 0.35) * math.cos(y_c * 0.45)
            ndotl = max(0.0, nx * lx + ny * ly + nz * lz) + tuft
            rim_ao = 1.0 - 0.30 * max(0.0, ny) ** 1.6
            val = max(0.0, min(0.999, ndotl * rim_ao))

            scaled = val * (len(turf_ramp) - 1)
            idx_lo = int(scaled)
            frac = scaled - idx_lo
            bayer_t = (BAYER4[y_c & 3][x_c & 3] + 0.5) / 16.0
            idx = min(len(turf_ramp) - 1, idx_lo + (1 if frac > bayer_t else 0))
            col = turf_ramp[idx]
            px[x_c, y_c] = (col[0], col[1], col[2], 255)

    # 3. Crisp 1px dark outline around the organic turf hillock
    for y_c in range(1, sh - 1):
        for x_c in range(1, sw - 1):
            if not m_mask[y_c, x_c]:
                if (m_mask[y_c - 1, x_c] or m_mask[y_c + 1, x_c] or
                        m_mask[y_c, x_c - 1] or m_mask[y_c, x_c + 1]):
                    px[x_c, y_c] = rgba(OUTL)

    # 4. Carved curved timber brow arch above the round door + gnarled root ribs + wildflower clusters!
    brow_y = int(m_cy + m_ry * 0.48)
    sd.arc([cx_s - 22, brow_y - 12, cx_s + 22, brow_y + 12], 185, 355, fill=rgba(OUTL), width=6)
    sd.arc([cx_s - 22, brow_y - 12, cx_s + 22, brow_y + 12], 185, 355, fill=rgba(TIMBER['b']), width=4)
    sd.arc([cx_s - 21, brow_y - 11, cx_s + 21, brow_y + 11], 200, 340, fill=rgba(TIMBER['hl']), width=1)
    # Tiny wildflower & clover blossoms nestled in the sunlit moss
    for fx, fy, fc in ((-0.36, -0.28, (248, 214, 84)), (0.34, -0.22, (242, 134, 146)),
                       (-0.18, 0.10, (252, 248, 232)), (0.44, 0.14, (248, 214, 84)), (-0.48, 0.08, (186, 224, 248))):
        fpx, fpy = int(cx_s + fx * m_rx), int(m_cy + fy * m_ry)
        sd.rectangle([fpx - 1, fpy - 1, fpx + 1, fpy + 1], fill=rgba(fc))
        sd.point((fpx, fpy + 2), fill=rgba(GRASS['dd']))

    # 5. Unique Goblin Craft Crown per Building!
    if roof_style == 'forge':
        # Tall weathered brick & iron-banded smithy smokestack + gleaming rooftop brass gear!
        chx, chy = cx_s - 26, int(m_cy - m_ry * 0.52)
        _draw_weathered_ashlar(sd, chx, chy - 18, chx + 12, chy + 6, ROCK, srnd, row_h=4, block_w=6)
        sd.rectangle([chx, chy - 18, chx + 12, chy + 6], outline=rgba(OUTL))
        sd.rectangle([chx - 2, chy - 21, chx + 14, chy - 17], fill=rgba((74, 82, 94)), outline=rgba(OUTL))
        sd.line([(chx - 1, chy - 20), (chx + 13, chy - 20)], fill=rgba((142, 152, 168)))
        sd.rectangle([chx - 1, chy - 9, chx + 13, chy - 7], fill=rgba((74, 82, 94)), outline=rgba(OUTL))
        # Mounted brass cogwheel beside forge gable
        gx, gy = cx_s + 22, int(m_cy - m_ry * 0.28)
        sd.ellipse([gx - 8, gy - 8, gx + 8, gy + 8], fill=rgba(GOLD['b']), outline=rgba(OUTL))
        sd.ellipse([gx - 6, gy - 6, gx + 6, gy + 6], outline=rgba(GOLD['hl']))
        sd.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=rgba(TIMBER['dd']), outline=rgba(OUTL))
    elif roof_style == 'turf_alchemy':
        # Twin crooked copper alchemy pipes + glowing emerald glass skylight dome!
        chx, chy = cx_s - 28, int(m_cy - m_ry * 0.44)
        sd.rectangle([chx, chy - 14, chx + 7, chy + 4], fill=rgba((166, 94, 52)), outline=rgba(OUTL))
        sd.line([(chx + 2, chy - 13), (chx + 2, chy + 3)], fill=rgba((228, 154, 102)))
        sd.rectangle([chx - 4, chy - 18, chx + 8, chy - 13], fill=rgba((196, 118, 68)), outline=rgba(OUTL))
        sd.rectangle([chx + 9, chy - 10, chx + 14, chy + 5], fill=rgba((146, 82, 46)), outline=rgba(OUTL))
        # Emerald alchemist skylight dome on top!
        sd.ellipse([cx_s - 9, int(m_cy - 12), cx_s + 9, int(m_cy + 2)], fill=rgba((62, 198, 128)), outline=rgba(OUTL))
        sd.ellipse([cx_s - 6, int(m_cy - 10), cx_s + 3, int(m_cy - 3)], fill=rgba((148, 250, 186)))
        sd.arc([cx_s - 9, int(m_cy - 12), cx_s + 9, int(m_cy + 2)], 180, 360, fill=rgba(GOLD['b']))
    else:
        # Skillet's Grillhouse: wide stone roasting chimney with copper rain-cap + warm round dormer!
        chx, chy = cx_s + 18, int(m_cy - m_ry * 0.48)
        _draw_weathered_ashlar(sd, chx, chy - 14, chx + 12, chy + 5, SANDSTONE, srnd, row_h=4, block_w=6)
        sd.rectangle([chx, chy - 14, chx + 12, chy + 5], outline=rgba(OUTL))
        sd.polygon([(chx - 3, chy - 14), (chx + 6, chy - 21), (chx + 15, chy - 14)], fill=rgba((186, 104, 56)), outline=rgba(OUTL))
        # Cozy glowing round roof dormer
        dm_x, dm_y = cx_s - 14, int(m_cy - 6)
        sd.ellipse([dm_x - 7, dm_y - 7, dm_x + 7, dm_y + 7], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        sd.ellipse([dm_x - 5, dm_y - 5, dm_x + 5, dm_y + 5], fill=rgba((254, 218, 122)), outline=rgba(TIMBER['d']))
        sd.line([(dm_x, dm_y - 4), (dm_x, dm_y + 4)], fill=rgba(TIMBER['d']))
        sd.line([(dm_x - 4, dm_y), (dm_x + 4, dm_y)], fill=rgba(TIMBER['d']))

    roofs.alpha_composite(spr, (cx - cx_s, cy - cy_s - 2))


def _draw_goblin_bazaar_tent(roofs, cx, cy, bw, bh):
    """True 3/4-view Hipped & Draped Goblin Bazaar Pavilion Tent with 3D shaded fabric folds,
    scalloped tasseled valances, twin brass ridge-pole finials, pennants & hanging lanterns!"""
    sw, sh = bw + 34, bh + 44
    cx_s = sw // 2
    cy_s = sh // 2 + 2
    spr = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spr)

    # Lower shaded market stall base + hanging warm lanterns + timber corner posts
    rx0, rx1 = cx_s - bw // 2 - 5, cx_s + bw // 2 + 5
    ry0, ry1 = cy_s - bh // 2 - 6, cy_s + bh // 2 - 12
    ridge_y = ry0 + 14
    ridge_x0, ridge_x1 = rx0 + 18, rx1 - 18

    # Soft cast shadow below tent eaves
    sd.rectangle([rx0 + 4, ry1 - 2, rx1 - 4, ry1 + 6], fill=(16, 22, 18, 110))
    # Visible timber support posts & gleaming bazaar wares below front eaves
    for px_t in (rx0 + 8, rx1 - 11):
        sd.rectangle([px_t, ry1 - 2, px_t + 3, ry1 + 12], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        sd.line([(px_t + 1, ry1 - 1), (px_t + 1, ry1 + 11)], fill=rgba(TIMBER['hl']))
    # Warm glowing market lanterns hanging under the eaves
    for lx_t in (rx0 + 26, cx_s, rx1 - 26):
        sd.line([(lx_t, ry1 + 2), (lx_t, ry1 + 6)], fill=rgba(OUTL))
        sd.ellipse([lx_t - 3, ry1 + 5, lx_t + 3, ry1 + 11], fill=rgba((254, 226, 128)), outline=rgba(GOLD['o']))
        sd.point((lx_t - 1, ry1 + 7), fill=rgba((255, 255, 242)))

    # 3D Hipped Tent Canvas Panels (pixel-shaded converging stripes with fabric fold shading!)
    stripe_cols = [
        (178, 56, 52),   # Crimson
        (218, 166, 52),  # Ochre-Gold
        (52, 128, 134),  # Verdigris-Teal
        (134, 78, 146),  # Plum
        (178, 56, 52),   # Crimson
        (218, 166, 52),  # Ochre-Gold
    ]
    n_s = len(stripe_cols)
    # Shaded north-facing back hip slope
    sd.polygon([(ridge_x0, ridge_y), (ridge_x1, ridge_y), (rx1 - 4, ry0), (rx0 + 4, ry0)],
               fill=rgba((76, 42, 46)), outline=rgba(OUTL))
    for i, c in enumerate(stripe_cols):
        t0, t1 = i / n_s, (i + 1) / n_s
        bx0 = int(rx0 + 4 + (rx1 - rx0 - 8) * t0)
        bx1 = int(rx0 + 4 + (rx1 - rx0 - 8) * t1)
        tx0 = int(ridge_x0 + (ridge_x1 - ridge_x0) * t0)
        tx1 = int(ridge_x0 + (ridge_x1 - ridge_x0) * t1)
        sd.polygon([(tx0, ridge_y), (tx1, ridge_y), (bx1, ry0), (bx0, ry0)],
                   fill=rgba(shade(c, 0.56)), outline=rgba(OUTL))

    # Left & right tapered hip triangles
    sd.polygon([(ridge_x0, ridge_y), (rx0 + 4, ry0), (rx0 - 2, ry1)], fill=rgba(shade(stripe_cols[0], 0.88)), outline=rgba(OUTL))
    sd.polygon([(ridge_x1, ridge_y), (rx1 - 4, ry0), (rx1 + 2, ry1)], fill=rgba(shade(stripe_cols[-1], 0.62)), outline=rgba(OUTL))

    # Sunlit front-facing draped canvas panels with 3D sunlit top-left folds & bottom shadow!
    px = spr.load()
    for i, c in enumerate(stripe_cols):
        t0, t1 = i / n_s, (i + 1) / n_s
        tx0 = ridge_x0 + (ridge_x1 - ridge_x0) * t0
        tx1 = ridge_x0 + (ridge_x1 - ridge_x0) * t1
        fx0 = rx0 + (rx1 - rx0) * t0
        fx1 = rx0 + (rx1 - rx0) * t1
        # Fill panel scanline-by-scanline with crisp draped fabric fold shading!
        for y_f in range(ridge_y, ry1 + 1):
            v = (y_f - ridge_y) / max(1.0, (ry1 - ridge_y))
            xl = int(round(tx0 + (fx0 - tx0) * v))
            xr = int(round(tx1 + (fx1 - tx1) * v))
            for x_f in range(xl, xr + 1):
                u = (x_f - xl) / max(1.0, (xr - xl))
                # Gentle concave fabric swag + top-left sunlight
                fold_lit = 1.12 - 0.24 * v + 0.14 * math.sin(u * math.pi) - 0.10 * (i / n_s)
                # Bayer micro-dither for cloth weave texture
                bt = (BAYER4[y_f & 3][x_f & 3] - 7.5) * 0.012
                f = max(0.55, min(1.28, fold_lit + bt))
                if x_f == xl or x_f == xr:
                    px[x_f, y_f] = rgba(shade(c, 0.48))
                else:
                    px[x_f, y_f] = rgba(shade(c, f))
        # Scalloped draped front valance tab with gold trim tassel!
        vx0, vx1 = int(fx0), int(fx1)
        sd.chord([vx0, ry1 - 6, vx1, ry1 + 6], 0, 180, fill=rgba(shade(c, 0.85)), outline=rgba(OUTL))
        sd.arc([vx0 + 1, ry1 - 5, vx1 - 1, ry1 + 5], 10, 170, fill=rgba(GOLD['hl']))
        sd.point(((vx0 + vx1) // 2, ry1 + 6), fill=rgba(GOLD['hl']))

    # Carved ridge pole with gleaming brass acorn finials & tiny fluttering bazaar pennants!
    sd.rectangle([ridge_x0 - 2, ridge_y - 2, ridge_x1 + 2, ridge_y + 1], fill=rgba(GOLD['b']), outline=rgba(OUTL))
    sd.line([(ridge_x0, ridge_y - 1), (ridge_x1, ridge_y - 1)], fill=rgba(GOLD['hl']))
    for fx_p, p_col in ((ridge_x0, (226, 68, 60)), (ridge_x1, (64, 178, 186))):
        sd.line([(fx_p, ridge_y - 2), (fx_p, ridge_y - 15)], fill=rgba(TIMBER['d']), width=2)
        sd.ellipse([fx_p - 2, ridge_y - 17, fx_p + 2, ridge_y - 13], fill=rgba(GOLD['hl']), outline=rgba(OUTL))
        sd.polygon([(fx_p + 1, ridge_y - 14), (fx_p + 11, ridge_y - 11), (fx_p + 1, ridge_y - 8)], fill=rgba(p_col), outline=rgba(OUTL))

    roofs.alpha_composite(spr, (cx - cx_s, cy - cy_s - 2))


def build_undercanopy_roofs(depth=None):
    roofs = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    rnd = random.Random(419)

    def _emit_roof_fn(x0_r, y0_r, x1_r, y1_r, base_y, draw_fn):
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

    for key, ((cx, cy), (bw, bh), race, roof_style) in UC_BUILDINGS.items():
        x0 = int(round(cx - bw / 2.0))
        y0 = int(round(cy - bh / 2.0))
        b_south = y0 + bh - 1

        if race == 'mycelin':
            one = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            _draw_botanical_mushroom_roof(one, cx, cy, bw, bh, roof_style, seed=(hash(key) & 0xFFFF))
            bb = one.getbbox()
            if bb:
                crop = one.crop(bb)
                roofs.alpha_composite(crop, (bb[0], bb[1]))
                if depth is not None:
                    depth.add_sprite(crop, bb[0], bb[1], base_y=b_south, channel='roof', snow='roof')

        elif race == 'felyne':
            pal_map = {
                'canteen': dict(o=(46, 22, 18), d=(124, 52, 34), b=(166, 78, 46), l=(204, 114, 66), hl=(236, 158, 98)),
                'bells':   dict(o=(44, 28, 16), d=(118, 78, 34), b=(158, 112, 48), l=(198, 152, 74), hl=(234, 194, 112)),
                'lodge':   dict(o=(38, 22, 18), d=(96, 52, 36),  b=(132, 74, 48),  l=(166, 102, 66), hl=(202, 140, 94)),
                'roost':   dict(o=(24, 36, 28), d=(52, 86, 58),  b=(76, 118, 74),  l=(112, 154, 96), hl=(152, 192, 126)),
            }
            pal = pal_map.get(roof_style, pal_map['canteen'])
            bx0, bx1 = x0, x0 + bw - 1
            facade_h = 20
            eave_y = b_south - facade_h
            rx0, rx1 = bx0 - 6, bx1 + 6
            ry0, ry1 = y0 - 8, eave_y + 2
            rh = ry1 - ry0 + 1
            ridge_y = ry0 + max(10, int(rh * 0.34))
            hip_in = min(14, max(8, bw // 9))
            hx0, hx1 = rx0 + hip_in, rx1 - hip_in

            def _draw_felyne(d):
                # 1. Visible 3/4-View Cozy Honey-Timber & Stone-Plinth Felyne Front Facade!
                d.rectangle([bx0, eave_y, bx1, b_south], fill=rgba((214, 196, 166)), outline=rgba(OUTL))
                d.rectangle([bx0, b_south - 5, bx1, b_south], fill=rgba(ROCK['b']), outline=rgba(OUTL))
                d.line([(bx0 + 1, b_south - 4), (bx1 - 1, b_south - 4)], fill=rgba(ROCK['l']))
                for tx_f in (bx0, bx1 - 3):
                    d.rectangle([tx_f, eave_y, tx_f + 3, b_south], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                    d.line([(tx_f + 1, eave_y + 1), (tx_f + 1, b_south - 1)], fill=rgba(TIMBER['hl']))
                for tx_m in range(bx0 + 24, bx1 - 18, 28):
                    d.line([(tx_m, eave_y + 1), (tx_m, b_south - 5)], fill=rgba(TIMBER['b']), width=2)
                d.rectangle([bx0 + 1, eave_y, bx1 - 1, eave_y + 4], fill=(16, 22, 18, 130))
                # Arched wooden Felyne doorway & glowing amber windows!
                dcx = int(cx)
                d.rounded_rectangle([dcx - 9, b_south - 15, dcx + 9, b_south], radius=7, fill=rgba(TIMBER['d']), outline=rgba(OUTL))
                d.rounded_rectangle([dcx - 7, b_south - 13, dcx + 7, b_south], radius=5, fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                d.line([(dcx, b_south - 12), (dcx, b_south - 1)], fill=rgba(OUTL))
                d.point((dcx + 3, b_south - 7), fill=rgba(GOLD['hl']))
                wy_f = eave_y + facade_h // 2 + 1
                win_xs = [bx0 + 26, bx0 + 54, bx1 - 54, bx1 - 26] if bw >= 140 else [bx0 + 22, bx1 - 22]
                for wx_c in win_xs:
                    if abs(wx_c - dcx) > 16:
                        d.rectangle([wx_c - 6, wy_f - 5, wx_c + 6, wy_f + 4], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
                        d.rectangle([wx_c - 5, wy_f - 4, wx_c + 5, wy_f + 3], fill=rgba((252, 214, 108)))
                        d.line([(wx_c, wy_f - 4), (wx_c, wy_f + 3)], fill=rgba(TIMBER['o']))
                        d.line([(wx_c - 5, wy_f), (wx_c + 5, wy_f)], fill=rgba(TIMBER['o']))

                # 2. Properly Angled 3/4-View Trapezoidal Hip Roof (shaded North, bright scalloped South!)
                d.polygon([(rx0 + 2, ry0 + 4), (hx0, ry0), (hx1, ry0), (rx1 - 2, ry0 + 4), (rx1, ridge_y), (rx0, ridge_y)],
                          fill=rgba(pal['d']), outline=rgba(pal['o']))
                d.polygon([(rx0, ry1), (hx0, ridge_y), (hx0, ry0), (rx0 + 2, ry0 + 4)], fill=rgba(pal['l']), outline=rgba(pal['o']))
                d.polygon([(rx1, ry1), (hx1, ridge_y), (hx1, ry0), (rx1 - 2, ry0 + 4)], fill=rgba(pal['d']), outline=rgba(pal['o']))
                d.polygon([(hx0, ridge_y), (hx1, ridge_y), (rx1, ry1), (rx0, ry1)], fill=rgba(pal['b']), outline=rgba(pal['o']))

                for row_i, ny_s in enumerate(range(ry0 + 2, ridge_y - 1, 5)):
                    t_n = (ny_s - ry0) / max(1.0, float(ridge_y - ry0))
                    lx0 = int(hx0 - t_n * hip_in + 2)
                    lx1 = int(hx1 + t_n * hip_in - 2)
                    if lx1 > lx0:
                        d.line([(lx0, ny_s), (lx1, ny_s)], fill=rgba(pal['o']))
                        for nx_s in range(lx0 + (row_i % 2) * 4, lx1 - 2, 8):
                            d.line([(nx_s, ny_s), (nx_s, min(ridge_y - 1, ny_s + 4))], fill=rgba(pal['b']))

                for row_i, sy in enumerate(range(ridge_y + 2, ry1 - 2, 5)):
                    t_s = (sy - ridge_y) / max(1.0, float(ry1 - ridge_y))
                    lx0 = int(hx0 - t_s * hip_in + 2)
                    lx1 = int(hx1 + t_s * hip_in - 2)
                    sh = min(5, ry1 - 2 - sy)
                    if sh <= 0 or lx1 <= lx0:
                        continue
                    for sx in range(lx0 + (row_i % 2) * 3, lx1 - 3, 7):
                        rv = rnd.random()
                        col = pal['hl'] if rv < 0.24 else (pal['l'] if rv < 0.72 else pal['b'])
                        d.rounded_rectangle([sx, sy, min(lx1, sx + 6), sy + sh], radius=2, fill=rgba(col), outline=rgba(pal['d']))
                        if rnd.random() < 0.09:
                            d.point((sx + 2, sy + 2), fill=rgba(IVY['l']))

                # Angled hip-ridge beams + golden upturned Felyne ridge crest + eave fascia
                d.line([(hx0, ridge_y), (rx0, ry1)], fill=rgba(pal['o']), width=4)
                d.line([(hx0, ridge_y), (rx0, ry1)], fill=rgba(GOLD['l']), width=2)
                d.line([(hx1, ridge_y), (rx1, ry1)], fill=rgba(pal['o']), width=4)
                d.line([(hx1, ridge_y), (rx1, ry1)], fill=rgba(GOLD['d']), width=2)
                d.rectangle([hx0, ridge_y - 2, hx1, ridge_y + 1], fill=rgba(GOLD['b']), outline=rgba(GOLD['o']))
                d.polygon([(hx0, ridge_y), (hx0 - 8, ridge_y - 7), (hx0 + 4, ridge_y - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))
                d.polygon([(hx1, ridge_y), (hx1 + 8, ridge_y - 7), (hx1 - 4, ridge_y - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))
                d.rectangle([rx0, ry1 - 2, rx1, ry1 + 1], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                d.line([(rx0 + 1, ry1 - 1), (rx1 - 1, ry1 - 1)], fill=rgba(TIMBER['hl']))

                if roof_style == 'canteen':
                    _draw_weathered_ashlar(d, rx0 + 18, ry0 - 14, rx0 + 32, ry0 + 6, ROCK, rnd, row_h=4, block_w=6)
                    d.rectangle([rx0 + 18, ry0 - 14, rx0 + 32, ry0 + 6], outline=rgba(OUTL))
                    d.rectangle([rx0 + 16, ry0 - 16, rx0 + 34, ry0 - 13], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
                    for dmx in (cx - 28, cx + 28):
                        d.rounded_rectangle([dmx - 6, ridge_y + 6, dmx + 6, ridge_y + 17], radius=5, fill=rgba(TIMBER['l']), outline=rgba(OUTL))
                        d.rounded_rectangle([dmx - 4, ridge_y + 8, dmx + 4, ridge_y + 15], radius=3, fill=rgba((254, 224, 134)), outline=rgba(TIMBER['d']))
                        d.polygon([(dmx - 8, ridge_y + 8), (dmx, ridge_y - 1), (dmx + 8, ridge_y + 8)], fill=rgba(pal['l']), outline=rgba(pal['o']))
                    ay0, ay1 = ry1 - 4, ry1 + 3
                    for sx in range(rx0 + 12, rx1 - 14, 9):
                        c_a = (198, 56, 48) if ((sx // 9) % 2 == 0) else (246, 236, 214)
                        d.rounded_rectangle([sx, ay0, min(rx1 - 12, sx + 8), ay1], radius=2, fill=rgba(c_a), outline=rgba(OUTL))
                        d.line([(sx + 1, ay0 + 1), (min(rx1 - 13, sx + 7), ay0 + 1)], fill=rgba(shade(c_a, 1.16)))
                    d.line([(rx1, ry1 - 4), (rx1 + 10, ry1 - 4)], fill=rgba(TIMBER['d']), width=2)
                    d.rounded_rectangle([rx1 + 2, ry1 - 2, rx1 + 11, ry1 + 7], radius=2, fill=rgba(TIMBER['l']), outline=rgba(OUTL))
                    d.ellipse([rx1 + 4, ry1 + 1, rx1 + 9, ry1 + 4], fill=rgba((122, 188, 224)))
                elif roof_style == 'bells':
                    bfx0, bfx1 = cx - 13, cx + 13
                    by0, by1 = ridge_y - 22, ridge_y + 2
                    d.rectangle([bfx0, by0 + 8, bfx1, by1], fill=rgba(TIMBER['dd']), outline=rgba(OUTL))
                    d.rectangle([bfx0 + 3, by0 + 9, bfx1 - 3, by1 - 2], fill=rgba((38, 26, 22)))
                    for px_b in (bfx0, bfx0 + 7, bfx1 - 8, bfx1 - 2):
                        d.rectangle([px_b, by0 + 8, px_b + 2, by1], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
                    d.polygon([(cx - 4, by0 + 11), (cx + 4, by0 + 11), (cx + 6, by1 - 4), (cx - 6, by1 - 4)], fill=rgba(GOLD['b']), outline=rgba(OUTL))
                    d.line([(cx - 2, by0 + 12), (cx - 3, by1 - 5)], fill=rgba(GOLD['hl']), width=2)
                    d.ellipse([cx - 2, by1 - 5, cx + 2, by1 - 2], fill=rgba(GOLD['hl']))
                    d.polygon([(bfx0 - 4, by0 + 9), (cx, by0 - 5), (bfx1 + 4, by0 + 9)], fill=rgba((52, 124, 114)), outline=rgba(OUTL))
                    d.polygon([(bfx0 - 2, by0 + 8), (cx, by0 - 4), (cx, by0 + 8)], fill=rgba((86, 168, 156)))
                    d.line([(cx, by0 - 12), (cx, by0 - 5)], fill=rgba(GOLD['hl']), width=2)
                    d.point((cx, by0 - 13), fill=rgba((255, 252, 224)))
                    ay0, ay1 = ry1 - 4, ry1 + 3
                    for sx in range(rx0 + 10, rx1 - 12, 9):
                        c_a = (192, 58, 56) if ((sx // 9) % 2 == 0) else (246, 236, 214)
                        d.rounded_rectangle([sx, ay0, min(rx1 - 10, sx + 8), ay1], radius=2, fill=rgba(c_a), outline=rgba(OUTL))
                    for bx in (rx0 + 24, cx, rx1 - 24):
                        d.ellipse([bx - 3, ry1 + 1, bx + 3, ry1 + 6], fill=rgba(GOLD['hl']), outline=rgba(GOLD['o']))
                elif roof_style == 'roost':
                    d.rectangle([cx - 14, ridge_y - 11, cx + 14, ridge_y + 1], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                    for rx_p in range(cx - 12, cx + 13, 5):
                        d.line([(rx_p, ridge_y - 10), (rx_p, ridge_y)], fill=rgba(TIMBER['dd']))
                    d.line([(cx - 14, ridge_y - 11), (cx + 14, ridge_y - 11)], fill=rgba(TIMBER['hl']), width=2)
                    d.line([(cx + 10, ridge_y - 11), (cx + 10, ridge_y - 29)], fill=rgba(TIMBER['d']), width=2)
                    d.polygon([(cx + 11, ridge_y - 28), (cx + 26, ridge_y - 24), (cx + 11, ridge_y - 19)], fill=rgba((206, 56, 48)), outline=rgba(OUTL))
                    d.line([(cx + 12, ridge_y - 24), (cx + 21, ridge_y - 24)], fill=rgba(GOLD['hl']))
                    d.point((cx + 10, ridge_y - 30), fill=rgba(GOLD['hl']))
                    d.rounded_rectangle([cx - 6, ridge_y + 8, cx + 6, ridge_y + 18], radius=5, fill=rgba(TIMBER['l']), outline=rgba(OUTL))
                    d.rounded_rectangle([cx - 4, ridge_y + 10, cx + 4, ridge_y + 16], radius=3, fill=rgba((254, 224, 134)), outline=rgba(TIMBER['d']))
                else:
                    _draw_weathered_ashlar(d, rx1 - 30, ry0 - 12, rx1 - 16, ry0 + 6, ROCK, rnd, row_h=4, block_w=6)
                    d.rectangle([rx1 - 30, ry0 - 12, rx1 - 16, ry0 + 6], outline=rgba(OUTL))
                    d.rounded_rectangle([cx - 7, ridge_y + 6, cx + 7, ridge_y + 18], radius=5, fill=rgba(TIMBER['l']), outline=rgba(OUTL))
                    d.rounded_rectangle([cx - 5, ridge_y + 8, cx + 5, ridge_y + 16], radius=3, fill=rgba((254, 224, 134)), outline=rgba(TIMBER['d']))
                    d.polygon([(cx - 9, ridge_y + 8), (cx, ridge_y - 2), (cx + 9, ridge_y + 8)], fill=rgba(pal['l']), outline=rgba(pal['o']))
                    for ivx, ivy in ((rx0 + 12, ry1 - 3), (rx0 + 20, ry1 - 6), (rx1 - 14, ry1 - 4)):
                        d.ellipse([ivx - 4, ivy - 2, ivx + 4, ivy + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
                        d.point((ivx - 1, ivy - 1), fill=rgba(IVY['hl']))
            _emit_roof_fn(rx0 - 8, ry0 - 38, rx1 + 16, b_south + 6, base_y=b_south, draw_fn=_draw_felyne)

        elif race == 'goblin':
            one = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            if roof_style == 'bazaar':
                _draw_goblin_bazaar_tent(one, cx, cy, bw, bh)
            else:
                _draw_goblin_turf_burrow_roof(one, cx, cy, bw, bh, roof_style, seed=(hash(key) & 0xFFFF))
            bb = one.getbbox()
            if bb:
                crop = one.crop(bb)
                roofs.alpha_composite(crop, (bb[0], bb[1]))
                if depth is not None:
                    depth.add_sprite(crop, bb[0], bb[1], base_y=b_south, channel='roof', snow='roof')

        else:  # Shared Crossroads Pavilion & SE Berry Greenhouse
            if roof_style == 'greenhouse':
                rx0, rx1 = x0 - 2, x0 + bw + 2
                ry0, ry1 = y0 - 8, y0 + bh - 10
                def _draw_gh(d):
                    d.ellipse([rx0 + 2, ry1 - 4, rx1 - 2, ry1 + 4], fill=(18, 30, 28, 95))
                    d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=18, fill=(104, 178, 174, 186), outline=rgba(TIMBER['dd']))
                    d.rounded_rectangle([rx0 + 4, ry0 + 4, rx1 - 4, ry1 - 4], radius=14, fill=(158, 220, 214, 132), outline=rgba(GOLD['b']))
                    for gx in range(rx0 + 16, rx1 - 12, 16):
                        d.line([(gx, ry0 + 3), (gx, ry1 - 3)], fill=rgba(TIMBER['b']), width=2)
                        d.line([(gx + 3, ry0 + 7), (gx + 9, ry0 + 14)], fill=(238, 254, 252, 170), width=1)
                    d.line([(rx0 + 6, (ry0 + ry1) // 2), (rx1 - 6, (ry0 + ry1) // 2)], fill=rgba(GOLD['b']), width=1)
                    for ix, iy in ((rx0 + 8, ry1 - 6), (rx1 - 10, ry1 - 8), (rx0 + 18, ry0 + 6)):
                        d.ellipse([ix - 4, iy - 3, ix + 4, iy + 3], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
                        d.point((ix - 1, iy - 1), fill=rgba(IVY['hl']))
                    d.ellipse([cx - 13, ry0 - 5, cx + 13, ry0 + 9], fill=(192, 238, 232, 206), outline=rgba(GOLD['b']))
                    d.line([(cx, ry0 - 11), (cx, ry0 - 5)], fill=rgba(GOLD['hl']), width=2)
                _emit_roof_fn(rx0 - 6, ry0 - 16, rx1 + 6, ry1 + 8, base_y=b_south, draw_fn=_draw_gh)
            else:
                pal = dict(o=(20, 40, 32), d=(38, 82, 58), b=(56, 114, 76), l=(86, 146, 98), hl=(128, 184, 126))
                pbx0, pbx1 = x0, x0 + bw - 1
                pfac_h = 20
                peave_y = b_south - pfac_h
                rx0, rx1 = pbx0 - 6, pbx1 + 6
                ry0, ry1 = y0 - 8, peave_y + 2
                rh_p = ry1 - ry0 + 1
                ridge_y = ry0 + max(10, int(rh_p * 0.34))
                phip = min(14, max(8, bw // 9))
                phx0, phx1 = rx0 + phip, rx1 - phip
                def _draw_pav(d):
                    # 1. Visible 3/4-View Sandstone & Timber Shared Crossroads Pavilion Front Facade
                    d.rectangle([pbx0, peave_y, pbx1, b_south], fill=rgba(SANDSTONE['l']), outline=rgba(OUTL))
                    d.rectangle([pbx0, b_south - 5, pbx1, b_south], fill=rgba(ROCK['b']), outline=rgba(OUTL))
                    d.line([(pbx0 + 1, b_south - 4), (pbx1 - 1, b_south - 4)], fill=rgba(ROCK['l']))
                    for tx_p in (pbx0, pbx1 - 3):
                        d.rectangle([tx_p, peave_y, tx_p + 3, b_south], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                        d.line([(tx_p + 1, peave_y + 1), (tx_p + 1, b_south - 1)], fill=rgba(TIMBER['hl']))
                    d.rectangle([pbx0 + 1, peave_y, pbx1 - 1, peave_y + 4], fill=(16, 24, 18, 130))
                    dcx = int(cx)
                    d.rounded_rectangle([dcx - 10, b_south - 15, dcx + 10, b_south], radius=8, fill=rgba(TIMBER['d']), outline=rgba(OUTL))
                    d.rounded_rectangle([dcx - 8, b_south - 13, dcx + 8, b_south], radius=6, fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                    d.line([(dcx, b_south - 12), (dcx, b_south - 1)], fill=rgba(OUTL))
                    d.point((dcx + 3, b_south - 7), fill=rgba(GOLD['hl']))
                    wy_p = peave_y + pfac_h // 2 + 1
                    for wx_c in (pbx0 + 24, pbx0 + 48, pbx1 - 48, pbx1 - 24):
                        if abs(wx_c - dcx) > 16:
                            d.rounded_rectangle([wx_c - 6, wy_p - 5, wx_c + 6, wy_p + 4], radius=4, fill=rgba(TIMBER['d']), outline=rgba(OUTL))
                            d.rounded_rectangle([wx_c - 4, wy_p - 4, wx_c + 4, wy_p + 3], radius=3, fill=rgba((252, 224, 118)))
                            d.line([(wx_c, wy_p - 4), (wx_c, wy_p + 3)], fill=rgba(TIMBER['o']))
                    # 2. Properly Angled 3/4-View Trapezoidal Hip Roof
                    d.polygon([(rx0 + 2, ry0 + 4), (phx0, ry0), (phx1, ry0), (rx1 - 2, ry0 + 4), (rx1, ridge_y), (rx0, ridge_y)],
                              fill=rgba(pal['d']), outline=rgba(pal['o']))
                    d.polygon([(rx0, ry1), (phx0, ridge_y), (phx0, ry0), (rx0 + 2, ry0 + 4)], fill=rgba(pal['l']), outline=rgba(pal['o']))
                    d.polygon([(rx1, ry1), (phx1, ridge_y), (phx1, ry0), (rx1 - 2, ry0 + 4)], fill=rgba(pal['d']), outline=rgba(pal['o']))
                    d.polygon([(phx0, ridge_y), (phx1, ridge_y), (rx1, ry1), (rx0, ry1)], fill=rgba(pal['b']), outline=rgba(pal['o']))
                    for row_i, ny_s in enumerate(range(ry0 + 2, ridge_y - 1, 5)):
                        t_n = (ny_s - ry0) / max(1.0, float(ridge_y - ry0))
                        lx0 = int(phx0 - t_n * phip + 2)
                        lx1 = int(phx1 + t_n * phip - 2)
                        if lx1 > lx0:
                            d.line([(lx0, ny_s), (lx1, ny_s)], fill=rgba(pal['o']))
                            for nx_s in range(lx0 + (row_i % 2) * 4, lx1 - 2, 8):
                                d.line([(nx_s, ny_s), (nx_s, min(ridge_y - 1, ny_s + 4))], fill=rgba(pal['b']))
                    for row_i, sy in enumerate(range(ridge_y + 2, ry1 - 2, 5)):
                        t_s = (sy - ridge_y) / max(1.0, float(ry1 - ridge_y))
                        lx0 = int(phx0 - t_s * phip + 2)
                        lx1 = int(phx1 + t_s * phip - 2)
                        sh = min(5, ry1 - 2 - sy)
                        if sh > 0 and lx1 > lx0:
                            for sx in range(lx0 + (row_i % 2) * 3, lx1 - 3, 7):
                                rv = rnd.random()
                                col = pal['hl'] if rv < 0.22 else (pal['l'] if rv < 0.72 else pal['b'])
                                d.rounded_rectangle([sx, sy, min(lx1, sx + 6), sy + sh], radius=2, fill=rgba(col), outline=rgba(pal['d']))
                                if rnd.random() < 0.08:
                                    d.point((sx + 2, sy + 2), fill=rgba(IVY['l']))
                    d.line([(phx0, ridge_y), (rx0, ry1)], fill=rgba(pal['o']), width=4)
                    d.line([(phx0, ridge_y), (rx0, ry1)], fill=rgba(GOLD['l']), width=2)
                    d.line([(phx1, ridge_y), (rx1, ry1)], fill=rgba(pal['o']), width=4)
                    d.line([(phx1, ridge_y), (rx1, ry1)], fill=rgba(GOLD['d']), width=2)
                    d.rectangle([phx0, ridge_y - 2, phx1, ridge_y + 1], fill=rgba(GOLD['b']), outline=rgba(GOLD['o']))
                    d.polygon([(phx0, ridge_y), (phx0 - 8, ridge_y - 7), (phx0 + 4, ridge_y - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))
                    d.polygon([(phx1, ridge_y), (phx1 + 8, ridge_y - 7), (phx1 - 4, ridge_y - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))
                    d.rectangle([rx0, ry1 - 2, rx1, ry1 + 1], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
                    d.line([(rx0 + 1, ry1 - 1), (rx1 - 1, ry1 - 1)], fill=rgba(TIMBER['hl']))
                    d.rounded_rectangle([cx - 7, ridge_y + 6, cx + 7, ridge_y + 17], radius=5, fill=rgba(TIMBER['l']), outline=rgba(OUTL))
                    d.rounded_rectangle([cx - 5, ridge_y + 8, cx + 5, ridge_y + 15], radius=3, fill=rgba((254, 224, 134)), outline=rgba(TIMBER['d']))
                    d.polygon([(cx - 9, ridge_y + 8), (cx, ridge_y - 2), (cx + 9, ridge_y + 8)], fill=rgba(pal['l']), outline=rgba(pal['o']))
                    d.line([(cx, ridge_y - 10), (cx, ridge_y - 2)], fill=rgba(GOLD['hl']), width=2)
                    d.point((cx, ridge_y - 11), fill=rgba((255, 252, 224)))
                _emit_roof_fn(rx0 - 8, ry0 - 16, rx1 + 8, b_south + 6, base_y=b_south, draw_fn=_draw_pav)

    return roofs


# --------------------------------------------------------------------------
# Hand-Detailed Landmarks, Bridges, Lanterns & Forest Flora
# --------------------------------------------------------------------------
def draw_hollow_log_bridge(im, cx, cy, length=68, width=28, angle_deg=0):
    """Richly grained fallen mossy hollow-log footbridge with wooden plank walkway & moss cushions."""
    s = Image.new('RGBA', (length + 28, width + 28), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    ox, oy = 14, 14
    # Bark side rims with multi-tone grain
    d.rounded_rectangle([ox, oy, ox + length, oy + width], radius=7, fill=rgba(BARK['dd']), outline=rgba(OUTL))
    d.rounded_rectangle([ox + 1, oy + 1, ox + length - 1, oy + width - 3], radius=6, fill=rgba(BARK['b']))
    d.line([(ox + 3, oy + 2), (ox + length - 3, oy + 2)], fill=rgba(BARK['hl']))
    # Warm inset planked walkway inside the hollow log!
    d.rectangle([ox + 3, oy + 5, ox + length - 3, oy + width - 6], fill=rgba(TIMBER['l']), outline=rgba(TIMBER['dd']))
    for px in range(ox + 8, ox + length - 4, 6):
        d.line([(px, oy + 5), (px, oy + width - 6)], fill=rgba(TIMBER['d']))
        d.point((px + 2, oy + 7), fill=rgba(TIMBER['hl']))
    # Lush organic moss pads & tiny mushrooms clinging to the bark sides!
    for mx in range(ox + 5, ox + length - 10, 12):
        d.ellipse([mx, oy - 1, mx + 9, oy + 4], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
        d.ellipse([mx + 2, oy, mx + 6, oy + 2], fill=rgba(IVY['l']))
        d.ellipse([mx + 2, oy + width - 5, mx + 10, oy + width], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
    if angle_deg != 0:
        s = s.rotate(angle_deg, resample=Image.NEAREST, expand=True)
    paste_with_shadow(im, s, cx - s.width // 2, cy - s.height // 2, off=(2, 4), strength=0.48)


def draw_great_kettle_plaza(im, cx=768, cy=465):
    """Hero centerpiece: weathered mossy-stone circular mosaic plaza, curved slatted timber benches,
    4 beveled brass-button picnic tables with soup bowls & mugs, stacked firewood & barrels,
    and a volumetric burnished copper soup kettle!"""
    d = ImageDraw.Draw(im)
    rnd = random.Random(909)
    # 1. Soft mossy rim & weathered warm sandstone flagstone circle
    d.ellipse([cx - 106, cy - 86, cx + 106, cy + 86], fill=rgba(TRAIL['edge']))
    d.ellipse([cx - 102, cy - 82, cx + 102, cy + 82], fill=rgba(SANDSTONE['d']))
    d.ellipse([cx - 98, cy - 78, cx + 98, cy + 78], fill=rgba(SANDSTONE['b']))
    # Concentric weathered radial flagstone rings (clean cobblestone mosaic!)
    for r_x, r_y, step_a in ((88, 70, 18), (64, 51, 24), (40, 32, 36)):
        d.ellipse([cx - r_x - 5, cy - r_y - 4, cx + r_x + 5, cy + r_y + 4], outline=rgba(SANDSTONE['mortar']))
        for a in range(0, 360, step_a):
            rad = math.radians(a)
            sx, sy = int(cx + math.cos(rad) * r_x), int(cy + math.sin(rad) * r_y)
            c = SANDSTONE['l'] if (a // step_a) % 2 == 0 else SANDSTONE['b']
            d.rounded_rectangle([sx - 7, sy - 5, sx + 7, sy + 5], radius=3, fill=rgba(c), outline=rgba(SANDSTONE['mortar']))
            d.line([(sx - 4, sy - 3), (sx + 4, sy - 3)], fill=rgba(SANDSTONE['hl']))
    # Subtle mossy crevices along outer ring
    for _ in range(28):
        ang = rnd.random() * math.tau
        mx, my = int(cx + math.cos(ang) * 96), int(cy + math.sin(ang) * 76)
        d.ellipse([mx - 3, my - 2, mx + 3, my + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
        d.point((mx - 1, my - 1), fill=rgba(IVY['hl']))

    # 2. Curved slatted wooden benches framing all four quadrants
    for a0, a1 in ((22, 70), (110, 158), (202, 250), (290, 338)):
        pts = [(cx + math.cos(math.radians(a)) * 84, cy + math.sin(math.radians(a)) * 66) for a in range(a0, a1 + 1, 6)]
        pts_sh = [(p[0] + 2, p[1] + 3) for p in pts]
        d.line(pts_sh, fill=(24, 22, 18, 90), width=9)
        d.line(pts, fill=rgba((52, 36, 26)), width=10)
        d.line(pts, fill=rgba(TIMBER['b']), width=7)
        d.line(pts, fill=rgba(TIMBER['hl']), width=3)

    # 3. Four Aged-Brass Button Picnic Tables (soft material-tinted rims, dithered sheen, delicate bowls & stools!)
    bowl_cols = ((172, 68, 58), (68, 138, 146), (194, 146, 56), (124, 92, 144))
    for ti, (tx, ty) in enumerate(((cx - 56, cy - 30), (cx + 56, cy - 30), (cx - 56, cy + 32), (cx + 56, cy + 32))):
        bt = Image.new("RGBA", (50, 30), (0, 0, 0, 0))
        bpx = bt.load()
        ox_, oy_ = 25, 14
        ups.soft_ground_shadow(bt, 9, 6, 41, 27, 80)
        # Stools flanking the table
        for sx in (-19, 19):
            ups.soft_ground_shadow(bt, ox_ + sx - 4, oy_ - 1, ox_ + sx + 5, oy_ + 5, 65)
            for dy in range(-3, 4):
                for dx in range(-4, 5):
                    if (dx / 4.0) ** 2 + (dy / 3.0) ** 2 <= 1.0:
                        bpx[ox_ + sx + dx, oy_ + dy] = ups.WOOD_OAK[3 if (-dx - dy) > 1.5 else (2 if dy < 1 else 1)]
        # Aged brass button table (lit top-left with beveled rim & 4 recessed thread holes)
        G_DD, G_D, G_M, G_L = ups.GOLD
        for dy in range(-10, 11):
            for dx in range(-14, 15):
                dist = math.hypot(dx / 14.0, dy / 10.0)
                if dist <= 1.0:
                    if dist > 0.82:
                        bpx[ox_ + dx, oy_ + dy] = G_M if (-dx - dy) > 0 else G_DD
                    else:
                        lam = (-dx * 0.6 - dy * 0.7) / 12.0 + ups.bayer2(dx, dy) * 0.14
                        bpx[ox_ + dx, oy_ + dy] = G_L if lam > 0.25 else (G_M if lam > -0.25 else G_D)
        for hx, hy_ in ((-3, -2), (3, -2), (-3, 2), (3, 2)):
            bpx[ox_ + hx, oy_ + hy_] = G_DD; bpx[ox_ + hx + 1, oy_ + hy_] = G_DD
            bpx[ox_ + hx, oy_ + hy_ + 1] = G_D
        # Delicate glazed stew bowl & wooden cider mug
        bc_dd, bc_d, bc_m, bc_l = ups.ramp4(bowl_cols[ti % len(bowl_cols)])
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                if (dx / 3.0) ** 2 + (dy / 2.2) ** 2 <= 1.0:
                    bpx[ox_ - 7 + dx, oy_ - 2 + dy] = (232, 186, 86, 255) if abs(dx) <= 1 and dy <= 0 else (bc_l if dx < 0 else bc_d)
        for dy in range(-2, 2):
            bpx[ox_ + 6, oy_ - 1 + dy] = ups.PARCHMENT[3 if dy == -2 else 2]
            bpx[ox_ + 7, oy_ - 1 + dy] = ups.PARCHMENT[2 if dy == -2 else 1]
            bpx[ox_ + 8, oy_ - 1 + dy] = ups.PARCHMENT[1]
        bt = ups.material_outline(bt, ups.OUT_WARM, 0.42)
        im.alpha_composite(bt, (tx - ox_, ty - oy_))

    # 3b. Cozy firewood stack & spice barrel tucked neatly beside the kettle hearth!
    for l_off in (0, 3, 6):
        d.rounded_rectangle([cx - 42, cy + 4 + l_off, cx - 29, cy + 7 + l_off], radius=1, fill=rgba(BARK['b']), outline=rgba(OUTL))
        d.point((cx - 30, cy + 5 + l_off), fill=rgba(TIMBER['hl']))
    draw_furniture_barrel(d, cx + 31, cy - 2, w=9, h=11)

    # 4. Hand-Shaded Hammered Copper Soup Cauldron & Rough-Hewn Hearth Ring!
    hy = cy - 6
    _crng = random.Random(1660)
    caul_im = Image.new("RGBA", (62, 64), (0, 0, 0, 0))
    cpx = caul_im.load()
    ox_c, oy_c = 31, 36
    ups.soft_ground_shadow(caul_im, 3, 28, 58, 58, 95)

    # Irregular mossy hearth stones encircling the glowing ember bed (replaces 12 identical grey ovals!)
    for yy in range(25, 56):
        for xx in range(5, 57):
            dx, dy = xx - ox_c, yy - (oy_c + 4)
            d_o = math.hypot(dx / 25.0, dy / 15.5)
            d_i = math.hypot(dx / 17.5, dy / 10.5)
            if d_o <= 1.0:
                ang = math.atan2(dy / 0.62, dx)
                if d_i > 1.0:
                    seg = int((ang + math.pi) / (math.pi / 6.0))
                    seg_n = int((math.atan2((dy + 1) / 0.62, dx + 1) + math.pi) / (math.pi / 6.0))
                    if seg != seg_n:
                        cpx[xx, yy] = (46, 44, 42, 255)
                    else:
                        lit = (-dx * 0.6 - dy) > 0
                        base = 114 if lit else 86
                        base += ((seg * 11) % 15) - 7
                        if d_i < 1.16:
                            cpx[xx, yy] = (min(255, base + 42), min(255, base + 12), max(0, base - 16), 255)
                        else:
                            cpx[xx, yy] = (base, base - 2, base - 4, 255)
                else:
                    # Glowing ember bed & charred twigs
                    if d_i < 0.65:
                        cpx[xx, yy] = (238, 128, 40, 255) if (xx + yy) % 2 == 0 else (196, 68, 24, 255)
                    else:
                        cpx[xx, yy] = (68, 34, 22, 255) if _crng.random() < 0.65 else (138, 48, 22, 255)

    # Hammered 5-tone copper kettle belly (lit sphere-normal + Bayer dither + firelight bounce + rivets!)
    COP = [(58, 28, 20), (104, 48, 28), (154, 78, 42), (202, 118, 66), (238, 174, 114)]
    lx, ly, lz = -0.52, -0.62, 0.58
    for yy in range(oy_c - 22, oy_c + 12):
        for xx in range(ox_c - 21, ox_c + 22):
            nx = (xx - ox_c) / 20.5
            ny = (yy - (oy_c - 5.5)) / 16.0
            rr = nx * nx + ny * ny
            if rr > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1.0 - rr))
            lam = nx * lx + ny * ly + nz * lz
            bounce = max(0.0, ny) ** 1.6 * 0.45
            v = 0.45 + 0.58 * lam + bounce * 0.14 + ups.bayer2(xx, yy) * 0.08
            idx = int(max(0, min(4, round(v * 4.0 - 0.15))))
            col = COP[idx]
            if bounce > 0.25 and idx <= 2:
                col = (min(255, col[0] + int(bounce * 88)), min(255, col[1] + int(bounce * 36)), col[2])
            cpx[xx, yy] = (*col, 255)
    # Riveted copper belly seam & subtle patina flecks
    for xx in range(ox_c - 19, ox_c + 20):
        sy = oy_c - 7 + int(round(2.0 * math.sin((xx - ox_c + 19) / 38.0 * math.pi)))
        cpx[xx, sy] = (*COP[1], 255)
        if (xx - ox_c) % 6 == 0:
            cpx[xx, sy + 1] = (*COP[4], 255)
    for px_v, py_v in ((ox_c + 11, oy_c - 10), (ox_c + 13, oy_c - 8), (ox_c - 14, oy_c - 4)):
        cpx[px_v, py_v] = (92, 134, 102, 255)
    # Rolled copper rim & simmering mushroom-herb stew
    for yy in range(oy_c - 22, oy_c - 8):
        for xx in range(ox_c - 18, ox_c + 19):
            nx, ny = (xx - ox_c) / 17.5, (yy - (oy_c - 15.0)) / 6.2
            rr = nx * nx + ny * ny
            if 0.62 < rr <= 1.0:
                cpx[xx, yy] = (*(COP[4] if (-nx - ny) > 0.35 else (COP[3] if (-nx - ny) > -0.2 else COP[1])), 255)
            elif rr <= 0.62:
                sw = math.sin(xx * 0.5 + yy * 0.8)
                stew = (232, 184, 82, 255) if (rr < 0.28 or sw > 0.4) else (196, 136, 46, 255)
                cpx[xx, yy] = stew
    # Floating mushroom cap, carrot slice & herb leaf in the stew
    cpx[ox_c - 6, oy_c - 15] = (196, 72, 46, 255); cpx[ox_c - 5, oy_c - 15] = (232, 118, 66, 255)
    cpx[ox_c + 5, oy_c - 14] = (86, 148, 66, 255); cpx[ox_c + 6, oy_c - 15] = (122, 182, 84, 255)
    cpx[ox_c, oy_c - 13] = (238, 226, 198, 255); cpx[ox_c + 1, oy_c - 13] = (198, 184, 152, 255)
    # Wrought-iron side handles
    for yy in range(oy_c - 15, oy_c - 6):
        t = (yy - (oy_c - 15)) / 8.0
        off = int(round(3.0 * math.sin(t * math.pi)))
        cpx[ox_c - 21 - off, yy] = ups.IRON[2]; cpx[ox_c - 20 - off, yy] = ups.IRON[1]
        cpx[ox_c + 21 + off, yy] = ups.IRON[1]; cpx[ox_c + 20 + off, yy] = ups.IRON[0]
    # Carved wooden soup ladle resting at an angle
    for i in range(15):
        lx_ = ox_c + 4 + (i * 11) // 14
        ly_ = oy_c - 15 - i
        if 1 <= lx_ < 60 and 1 <= ly_ < 62:
            cpx[lx_, ly_] = ups.WOOD_OAK[3]; cpx[lx_ + 1, ly_] = ups.WOOD_OAK[1]
    caul_im = ups.material_outline(caul_im, ups.OUT_WARM, 0.44)
    im.alpha_composite(caul_im, (cx - ox_c, hy - oy_c))


def draw_spore_lantern(d, x, y, cyan=True):
    d.ellipse([x - 3, y + 1, x + 4, y + 4], fill=rgba(GRASS['dd']))
    d.rectangle([x - 1, y - 13, x + 1, y + 2], fill=rgba(BARK['b']), outline=rgba(OUTL))
    d.line([(x, y - 12), (x, y + 1)], fill=rgba(BARK['hl']))
    d.arc([x - 3, y - 18, x + 6, y - 10], 180, 360, fill=rgba(BARK['l']))
    glow = (118, 248, 246) if cyan else (254, 232, 146)
    rim = (42, 164, 174) if cyan else GOLD['d']
    d.ellipse([x + 1, y - 16, x + 6, y - 11], fill=rgba(glow), outline=rgba(rim))
    d.point((x + 3, y - 14), fill=rgba((255, 255, 246)))


def draw_fern(d, x, y, scale=1.0):
    r_x, r_y = int(7 * scale), int(5 * scale)
    for ang in (-150, -115, -75, -35, 18, 162):
        lx = x + int(r_x * math.cos(math.radians(ang)))
        ly = y + int(r_y * math.sin(math.radians(ang)))
        d.line([(x, y), (lx, ly)], fill=rgba(IVY['b']), width=1)
        d.point((lx, ly), fill=rgba(IVY['hl']))
    d.point((x, y), fill=rgba(IVY['d']))


def draw_mossy_boulder(d, x, y, r=5):
    d.ellipse([x - r, y - r + 2, x + r + 1, y + r + 2], fill=rgba(GRASS['dd']))
    d.ellipse([x - r, y - r, x + r, y + r - 1], fill=rgba(ROCK['b']), outline=rgba(OUTL))
    d.ellipse([x - r + 1, y - r + 1, x + r - 2, y], fill=rgba(ROCK['l']))
    d.ellipse([x - r + 1, y - r, x + r // 2, y - 1], fill=rgba(ROCK['moss_l']))


def draw_giant_toadstool_cluster(im, cx, cy, kind='amanita', scale=1.0, depth=None):
    """Bayer 4x4 pixel-dithered 3D woodland giant toadstool cluster with fluted gills, mossy base & baby sprout!"""
    sw, sh = max(32, int(42 * scale)), max(34, int(44 * scale))
    s = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    ramps = {
        'amanita':     [(88, 22, 24), (154, 38, 36), (206, 62, 50), (236, 98, 76), (248, 152, 124)],
        'mycena':      [(24, 72, 80), (44, 118, 124), (78, 168, 170), (132, 214, 212), (196, 248, 242)],
        'chanterelle': [(92, 54, 20), (146, 90, 32), (198, 134, 46), (232, 178, 74), (252, 222, 134)],
    }[kind]
    mx = sw // 2
    cap_cy = int(sh * 0.36)
    cap_rx = sw * 0.41
    cap_ry = sh * 0.27

    # Shaded tapering stalk + mossy collar at base
    st_w = max(3, int(4.5 * scale))
    d.rounded_rectangle([mx - st_w, cap_cy + 3, mx + st_w, sh - 4], radius=3, fill=rgba((204, 190, 160)), outline=rgba(OUTL))
    d.line([(mx - st_w + 2, cap_cy + 4), (mx - st_w + 2, sh - 5)], fill=rgba((246, 238, 216)))
    d.line([(mx + st_w - 1, cap_cy + 4), (mx + st_w - 1, sh - 5)], fill=rgba((152, 136, 110)))
    # Fluted underside gill shadow
    d.ellipse([mx - int(cap_rx * 0.86), cap_cy + 1, mx + int(cap_rx * 0.86), cap_cy + int(cap_ry * 0.88)],
              fill=rgba((186, 166, 132)), outline=rgba(OUTL))
    for gx in range(mx - int(cap_rx * 0.65), mx + int(cap_rx * 0.68), 3):
        d.line([(mx, cap_cy + 2), (gx, cap_cy + int(cap_ry * 0.80))], fill=rgba((134, 112, 84)))

    # 3D Bayer-dithered pixel-shaded cap dome!
    px = s.load()
    cmask = np.zeros((sh, sw), dtype=bool)
    lx, ly, lz = -0.52, -0.58, 0.63
    for yc in range(2, sh - 2):
        for xc in range(2, sw - 2):
            dx = (xc - mx) / cap_rx
            dy = (yc - cap_cy) / cap_ry
            r2 = dx * dx + dy * dy
            if r2 > 1.0 or dy > 0.62:
                continue
            cmask[yc, xc] = True
            nz = math.sqrt(max(0.02, 1.0 - r2))
            ang = math.atan2(dy, dx)
            rib = 0.12 * math.sin(ang * 12.0) if kind != 'amanita' else 0.0
            val = max(0.0, min(0.999, (max(0.0, dx * lx + dy * ly + nz * lz) + rib) * (1.0 - 0.30 * max(0.0, dy))))
            sc = val * (len(ramps) - 1)
            lo = int(sc)
            bt = (BAYER4[yc & 3][xc & 3] + 0.5) / 16.0
            col = ramps[min(len(ramps) - 1, lo + (1 if (sc - lo) > bt else 0))]
            px[xc, yc] = (col[0], col[1], col[2], 255)
    for yc in range(1, sh - 1):
        for xc in range(1, sw - 1):
            if not cmask[yc, xc] and (cmask[yc - 1, xc] or cmask[yc + 1, xc] or cmask[yc, xc - 1] or cmask[yc, xc + 1]):
                px[xc, yc] = rgba(OUTL)
    if kind == 'amanita':
        for sx, sy in ((0.30, 0.28), (0.54, 0.18), (0.70, 0.34), (0.44, 0.40)):
            px_s, py_s = int(sw * sx), int(sh * sy)
            d.ellipse([px_s - 2, py_s - 1, px_s + 2, py_s + 2], fill=rgba((246, 238, 214)), outline=rgba(ramps[0]))
            d.point((px_s - 1, py_s), fill=rgba((255, 252, 240)))

    # Moss tuft at stalk base + companion baby mushroom!
    d.ellipse([mx - st_w - 3, sh - 7, mx + st_w + 3, sh - 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
    d.point((mx - st_w, sh - 6), fill=rgba(IVY['hl']))
    bx, by = sw - int(10 * scale), sh - int(11 * scale)
    d.rectangle([bx - 1, by, bx + 2, sh - 3], fill=rgba((224, 210, 180)), outline=rgba(OUTL))
    d.ellipse([bx - 5, by - 4, bx + 5, by + 2], fill=rgba(ramps[2]), outline=rgba(OUTL))
    d.point((bx - 2, by - 2), fill=rgba(ramps[4]))
    if depth is not None:
        # Soft drop shadow on ground (z: 0); giant toadstool cluster Y-sorts cleanly!
        sh_im = Image.new('RGBA', im.size, (0, 0, 0, 0))
        a_ch = s.split()[3]
        sh_sil = Image.new('RGBA', s.size, (12, 24, 18, 90))
        sh_sil.putalpha(a_ch.point(lambda v: int(v * 0.35)))
        _composite_clipped(sh_im, sh_sil, cx - sw // 2 + 2, cy - sh + 7)
        im.alpha_composite(sh_im)
        depth.add_sprite(s, cx - sw // 2, cy - sh + 4, base_y=cy + 2, channel='world', snow=False)
    else:
        paste_with_shadow(im, s, cx - sw // 2, cy - sh + 4, off=(2, 3), strength=0.45)


def _composite_clipped(dst, src, x, y):
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    cw = min(src.width - sx0, dst.width - dx0)
    ch = min(src.height - sy0, dst.height - dy0)
    if cw > 0 and ch > 0:
        dst.alpha_composite(src, (dx0, dy0), (sx0, sy0, sx0 + cw, sy0 + ch))


def draw_forest_tree(ground_im, canopy_im, x, base_y, r, kind, shadow_d=None, theme=None, depth=None):
    """Organic clustered pixel-art woodland tree with gnarled root trunk & selective outline."""
    th = theme or UC_THEMES['glade']
    gd = ImageDraw.Draw(ground_im)
    if shadow_d is not None:
        shadow_d.ellipse([x - r - 4, base_y - 5, x + r + 5, base_y + 7], fill=(10, 26, 20, 94))

    seed = abs(x * 41 + base_y * 23 + r * 7)
    blade_cols = (th['blade_dark'], th['blade_mid'], th['blade_hi'])
    ramps = th['ramps']

    if kind == 'cedar':
        def _draw_uc_cedar(td):
            td.rectangle([x - 2, base_y - 6, x + 2, base_y + 1], fill=rgba(TREE_BARK[0]))
            td.line([(x - 1, base_y - 6), (x - 1, base_y)], fill=rgba(TREE_BARK[1]))
        if depth is not None:
            with depth.capture_region(x - 4, base_y - 8, x + 4, base_y + 3, base_y=base_y, snow=False) as (_im, od):
                _draw_uc_cedar(od)
        else:
            _draw_uc_cedar(gd)
        tile, ox, oy = ps.make_organic_pine_tile(r, ramps['cedar'], th['out_dark'], th['out_lit'], seed, tiers=5, trunk_h=6)
        _composite_clipped(canopy_im, tile, x - ox, base_y - oy)
        if depth is not None:
            depth.add_sprite(tile, x - ox, base_y - oy, base_y=base_y, channel='world', snow='canopy')
        return

    bark_cols = (shade(TREE_BARK[0], 0.72), TREE_BARK[0], TREE_BARK[1], TREE_BARK[2])
    if depth is not None:
        with depth.capture_region(x - 10, base_y - int(r * 0.95) - 6, x + 10, base_y + 4, base_y=base_y, snow=False) as (_im, od):
            ps.draw_gnarled_trunk(od, x, base_y, r, bark_cols, th['moss'], blade_cols, seed, trunk_ratio=0.72)
    else:
        ps.draw_gnarled_trunk(gd, x, base_y, r, bark_cols, th['moss'], blade_cols, seed, trunk_ratio=0.72)
    ramp = ramps.get(kind, ramps['oak'])
    tile, ox, oy = ps.make_organic_oak_tile(r, ramp, bark_cols, th['out_dark'], th['out_lit'], seed, trunk_ratio=0.74)
    _composite_clipped(canopy_im, tile, x - ox, base_y - oy)
    if depth is not None:
        depth.add_sprite(tile, x - ox, base_y - oy, base_y=base_y, channel='world', snow='canopy')


# --------------------------------------------------------------------------
# Main Under-Canopy World Pipeline
# --------------------------------------------------------------------------
def build_undercanopy_world(theme_name='glade', suffix=''):
    depth = DepthBank(W, H)
    th = UC_THEMES[theme_name]
    WCOL = th['water']
    T_TR = th['trail']
    blade_cols = (th['blade_dark'], th['blade_mid'], th['blade_hi'])
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(707)
    print(f'Rebuilding The Under-Canopy [{theme_name}] (1536x864)...')

    # 1. Organic Stepped Deep-Moss Forest Meadow Floor with Sunlit Canopy Clearings
    n1 = value_noise(W, H, 64, 17)
    n2 = value_noise(W, H, 22, 29)
    n3 = value_noise(W, H, 7, 43)
    sun = value_noise(W, H, 130, 89)
    # Fold gentle dappled canopy sunlight into the turf heightfield BEFORE stepping & blade/flower scattering
    # (never stomp a flat solid sun_patch color on top of the textured turf!)
    sun_dapple = np.clip((sun - 0.56) * 1.45, 0.0, 1.0)
    gn = np.clip(0.50 * n1 + 0.30 * n2 + 0.14 * n3 + 0.10 * sun_dapple, 0.0, 1.0)
    yy_g, xx_g = np.mgrid[0:H, 0:W]
    edge_l = np.clip((xx_g - 22) / 90.0, 0.0, 1.0)
    edge_r = np.clip((W - 22 - xx_g) / 90.0, 0.0, 1.0)
    edge_t = np.clip((yy_g - 26) / 100.0, 0.0, 1.0)
    edge_b = np.clip((H - 22 - yy_g) / 80.0, 0.0, 1.0)
    forest_light = np.minimum(np.minimum(edge_l, edge_r), np.minimum(edge_t, edge_b))
    tuft_noise = value_noise(W, H, 3, 73)
    fcols = [(242, 206, 84), (242, 238, 218), (144, 192, 224), (212, 114, 78)]
    g_rgb, _idx = ps.build_stepped_turf(
        W, H, gn, forest_light, th['grass_ramp'], tuft_noise, th['forest_vignette'],
        th['blade_dark'], th['blade_mid'], th['blade_hi'], fcols, rng,
        clump_count=1320, flower_count=220, flower_y_min=86,
    )
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[:, :, :3] = g_rgb
    arr[:, :, 3] = 255
    ground = Image.fromarray(arr)

    # 2. Organic Noise-Feathered Curved Mossy Trails (EXACT build_elven_world.py technique!)
    trail_curves = [
        # Northern Giant-Root Archway curving cleanly west of Crossroads Pavilion -> Great Kettle Plaza (ZERO wall clipping!)
        [(805, 0), (805, 122)],
        quad_curve((805, 122), (704, 140), (702, 224), 14),
        quad_curve((702, 224), (704, 288), (768, 310), 12),
        quad_curve((768, 310), (772, 346), (768, 382), 10),
        quad_curve((768, 310), (790, 294), (805, 281), 10),
        # NW Mycelin Quarter (clean organic curves around cloudcap_den & Spore-Garden!)
        [(215, 282), (264, 282)],
        quad_curve((264, 282), (332, 272), (400, 266), 14),
        quad_curve((400, 266), (488, 274), (575, 280), 14),
        quad_curve((575, 280), (674, 326), (768, 382), 16),
        quad_curve((264, 282), (266, 350), (264, 418), 14),
        [(175, 418), (264, 418)],
        quad_curve((264, 418), (288, 422), (300, 456), 10),
        quad_curve((400, 266), (404, 336), (396, 366), 12),
        quad_curve((396, 366), (360, 412), (300, 432), 14),
        # NE Felyne Quarter (clean curved alley at x=1248!)
        quad_curve((805, 281), (945, 294), (1085, 290), 16),
        quad_curve((1085, 290), (1170, 288), (1248, 284), 14),
        [(1248, 284), (1310, 276)],
        quad_curve((1248, 284), (1252, 364), (1248, 444), 14),
        quad_curve((862, 462), (998, 458), (1135, 451), 16),
        quad_curve((1135, 451), (1192, 448), (1248, 444), 12),
        quad_curve((1248, 444), (1304, 442), (1360, 435), 12),
        # SW Goblin Quarter (building-clear alleys around fizz, bazaar, skillet & forge!)
        [(300, 514), (300, 635)],
        [(195, 635), (300, 635)],
        quad_curve((300, 635), (298, 712), (300, 790), 14),
        [(195, 790), (300, 790)],
        quad_curve((300, 790), (358, 788), (415, 785), 12),
        quad_curve((415, 785), (464, 788), (492, 785), 10),
        quad_curve((492, 785), (496, 712), (492, 639), 14),
        [(445, 639), (492, 639)],
        quad_curve((300, 635), (372, 642), (445, 639), 14),
        quad_curve((492, 639), (538, 632), (576, 620), 12),
        quad_curve((636, 588), (674, 558), (706, 524), 12),
        # SE Lily-Pad Creek, Angler's Fishing Pier & Berry Greenhouse
        quad_curve((836, 524), (888, 568), (936, 608), 14),
        quad_curve((992, 648), (1034, 672), (1070, 690), 12),
        [(1070, 690), (1070, 628)],
        quad_curve((1070, 690), (1068, 742), (1070, 789), 12),
        quad_curve((1070, 789), (1148, 792), (1225, 789), 14),
        quad_curve((1225, 789), (1276, 792), (1314, 789), 10),
        quad_curve((1314, 789), (1346, 756), (1365, 718), 12),
        # Short doorstep connectors
        [(215, 264), (215, 282)], [(400, 248), (400, 266)], [(575, 262), (575, 280)],
        [(175, 400), (175, 418)], [(1085, 272), (1085, 290)], [(1310, 258), (1310, 276)],
        [(1360, 417), (1360, 435)], [(1135, 433), (1135, 451)], [(445, 621), (445, 639)],
        [(195, 617), (195, 635)], [(195, 777), (195, 790)], [(415, 777), (415, 785)],
        [(805, 263), (805, 281)], [(1225, 771), (1225, 789)],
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
    pd.ellipse([768 - 104, 465 - 84, 768 + 104, 465 + 84], fill=255)

    bld_excl = np.zeros((H, W), dtype=bool)
    for (bcx, bcy), (bw, bh), _, _ in UC_BUILDINGS.values():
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
    p_uc = dict(
        rim=T_TR['edge'], d=T_TR['dirt_d'], b=T_TR['dirt_b'],
        l=T_TR['dirt_l'], ll=tuple(min(255, int(v * 1.12)) for v in T_TR['dirt_l']),
    )
    ps.paint_crafted_dirt_road(
        arr, path_mask, p_uc, th['blade_dark'], th['blade_mid'], th['blade_hi'],
        th['stone'], rng, cobble_count=290,
    )
    ground = Image.fromarray(arr)
    gd = ImageDraw.Draw(ground)

    # 3. Noise-Wobbled 4-Tone Turquoise Lily-Pad Creek!
    wm = Image.new('L', (W, H), 0)
    wd = ImageDraw.Draw(wm)
    for x in range(0, W, 3):
        cy = creek_center_y(x)
        hw = creek_half_width(x)
        wd.ellipse([x - 4, int(cy - hw), x + 4, int(cy + hw)], fill=255)
    # Stone-lined millrace creek pocket flowing right beneath the Waterwheel Forge paddles!
    wd.polygon([(504, 520), (546, 534), (566, 594), (514, 602), (510, 552)], fill=255)
    wmb = np.asarray(wm.filter(ImageFilter.GaussianBlur(2.4)), np.float32) / 255.0
    wn = value_noise(W, H, 14, 81)
    wn_fine = value_noise(W, H, 6, 97)
    water_mask = (wmb + (wn - 0.5) * 0.28) > 0.48
    w_img = Image.fromarray((water_mask * 255).astype(np.uint8))
    w_b4 = np.asarray(erode(w_img, 4)) > 0
    w_b8 = np.asarray(erode(w_img, 8)) > 0
    w_b13 = np.asarray(erode(w_img, 13)) > 0

    # 6-Layer SpriteCook Forest Creek: deep channel, sunlit canopy sky mirror, bridge/bank reflections,
    # shallow mossy shelf + damp mud bank, dark undercut overhanging bank, notched lily pads & lotuses!
    creek_cy_arr = np.array([creek_center_y(x) for x in range(W)], dtype=np.float32)[None, :]
    sky_m1 = w_b4 & (yy_g > creek_cy_arr - 4 + (wn - 0.5) * 14)
    sky_m2 = w_b8 & (yy_g > creek_cy_arr + 2 + (wn - 0.5) * 10) & ((sun > 0.42) | (wn_fine > 0.52))
    deep_m = w_b8 & (yy_g < creek_cy_arr + 4 + (wn - 0.5) * 12)
    abyss_m = w_b13 & (yy_g < creek_cy_arr + 1)

    uc_refls = [
        # Canopy overhang & bridge reflections shimmering on the creek surface
        (160, int(creek_center_y(160)) - 12, 34, 14, (20, 46, 42)),
        (430, int(creek_center_y(430)) - 14, 38, 16, (22, 48, 44)),
        (760, int(creek_center_y(760)) - 14, 42, 16, (20, 44, 46)),
        (1140, int(creek_center_y(1140)) - 14, 40, 16, (22, 48, 44)),
        (1390, int(creek_center_y(1390)) - 12, 36, 14, (18, 44, 42)),
        # Bridge underside reflections
        (300, 496, 22, 14, (24, 34, 38)),
        (605, 616, 28, 16, (24, 34, 38)),
        (965, 638, 28, 16, (24, 34, 38)),
    ]
    rnd_w = random.Random(515)
    uc_pads = []
    uc_glints = []
    for lx in range(36, W - 30, 38):
        if abs(lx - 300) < 34 or abs(lx - 605) < 42 or abs(lx - 965) < 42:
            continue
        ly = int(creek_center_y(lx) + rnd_w.randint(-10, 10))
        if 8 < ly < H - 8 and water_mask[ly, lx]:
            if rnd_w.random() < 0.62:
                uc_pads.append((lx, ly, rnd_w.randint(4, 6), rnd_w.random() < 0.38))
            else:
                uc_glints.append((lx, ly))

    arr, _ucbands = ps.apply_six_layer_water(
        np.asarray(ground), water_mask, WCOL, wn, wn_fine,
        sky_mask_1=sky_m1, sky_mask_2=sky_m2,
        deep_mask=deep_m, abyss_mask=abyss_m,
        refl_blobs=uc_refls, pad_list=uc_pads, moss_cols=th['moss'],
        glints=uc_glints,
    )
    ground = Image.fromarray(arr)
    for i_ub, bx in enumerate((110, 215, 412, 712, 848, 1185, 1345, 1465)):
        by = int(creek_center_y(bx) + creek_half_width(bx) + 1)
        ps.draw_mossy_boulder(
            ground, bx, by, rnd_w.randint(4, 6), th['stone'], th['moss'], blade_cols,
            th['grass_ramp'][0], seed=700 + i_ub, in_water=(i_ub % 2 == 0), water_col=WCOL['back_refl'],
        )
    gd = ImageDraw.Draw(ground)
    for i_ur, rx_u in enumerate((76, 188, 368, 466, 748, 882, 1138, 1280, 1420)):
        ry_u = int(creek_center_y(rx_u) + creek_half_width(rx_u) + 2)
        ps.draw_cattail_clump(gd, rx_u, ry_u, 4, blade_cols, WCOL['back_refl'], seed=760 + i_ur)

    # 4. Three Hand-Detailed Fallen Mossy Hollow-Log Footbridges!
    draw_hollow_log_bridge(ground, 300, 486, length=68, width=28, angle_deg=90)
    draw_hollow_log_bridge(ground, 605, 606, length=74, width=28, angle_deg=30)
    draw_hollow_log_bridge(ground, 965, 628, length=74, width=28, angle_deg=-34)

    # 5. Hero Centerpiece: The Great Kettle Plaza!
    draw_great_kettle_plaza(ground, 768, 465)

    # 6. Outdoor Cultural Landmarks (Spore-Garden, Drying Fish Rack, Creek Waterwheel, Dock, Berry Patch)
    # 6a. NW Bioluminescent Spore-Garden (weathered log raised bed, furrowed loam rows, shaded multi-cap clusters & harvest basket!)
    gd.rectangle([307, 330, 377, 386], fill=(16, 26, 18, 95))
    gd.rectangle([305, 328, 375, 384], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    gd.line([(306, 329), (374, 329)], fill=rgba(TIMBER['hl']))
    gd.rectangle([309, 332, 371, 380], fill=rgba((58, 44, 32)), outline=rgba(TIMBER['dd']))
    # Furrowed rich dark soil rows
    for sy_r in range(337, 379, 6):
        gd.line([(311, sy_r), (369, sy_r)], fill=rgba((44, 32, 24)))
        gd.line([(311, sy_r + 1), (369, sy_r + 1)], fill=rgba((74, 56, 40)))
    # Corner timber stakes & mossy edging
    for sx_p, sy_p in ((304, 327), (372, 327), (304, 381), (372, 381)):
        gd.rectangle([sx_p, sy_p, sx_p + 4, sy_p + 4], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
        gd.point((sx_p + 1, sy_p + 1), fill=rgba(TIMBER['hl']))
    # Detailed pixel-shaded mini mushroom clusters with stems, mossy bases & baby sprouts!
    for gx, gy, gc, ghl in (
        (320, 344, (64, 182, 186), (176, 246, 242)),
        (341, 341, (194, 54, 46),  (246, 146, 122)),
        (360, 347, (76, 192, 152), (178, 248, 214)),
        (322, 366, (216, 156, 46), (252, 224, 128)),
        (344, 368, (168, 134, 184),(234, 218, 240)),
        (361, 365, (64, 182, 186), (176, 246, 242)),
    ):
        gd.ellipse([gx - 7, gy + 1, gx + 7, gy + 5], fill=rgba(IVY['d']))
        gd.rectangle([gx - 2, gy - 2, gx + 2, gy + 3], fill=rgba((224, 212, 182)), outline=rgba(OUTL))
        gd.ellipse([gx - 6, gy - 8, gx + 6, gy - 1], fill=rgba(shade(gc, 0.72)), outline=rgba(OUTL))
        gd.ellipse([gx - 5, gy - 7, gx + 4, gy - 3], fill=rgba(gc))
        gd.point((gx - 2, gy - 6), fill=rgba(ghl))
        # Companion baby sprout
        gd.rectangle([gx + 4, gy - 1, gx + 6, gy + 3], fill=rgba((224, 212, 182)), outline=rgba(OUTL))
        gd.ellipse([gx + 2, gy - 4, gx + 8, gy], fill=rgba(gc), outline=rgba(OUTL))
    # Wicker harvest basket & wooden watering can sitting outside east fence edge
    gd.ellipse([378, 358, 389, 368], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    gd.ellipse([380, 359, 387, 364], fill=rgba((206, 58, 48)))
    gd.point((383, 361), fill=rgba((96, 234, 236)))

    # 6b. NE Felyne Crafted A-Frame Fish Drying Rack + Salting Barrel & Fish Basket!
    gd.ellipse([1204, 267, 1248, 276], fill=(16, 26, 18, 85))
    # Sturdy angled timber A-frame legs & top beam
    gd.line([(1206, 272), (1210, 248)], fill=rgba(OUTL), width=4)
    gd.line([(1206, 272), (1210, 248)], fill=rgba(TIMBER['b']), width=2)
    gd.line([(1244, 272), (1240, 248)], fill=rgba(OUTL), width=4)
    gd.line([(1244, 272), (1240, 248)], fill=rgba(TIMBER['b']), width=2)
    gd.rectangle([1206, 247, 1244, 251], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
    gd.line([(1207, 248), (1243, 248)], fill=rgba(TIMBER['hl']))
    # Strung twine & 4 pixel-shaded hanging silver-blue creek trout (with forked tails & dorsal highlights!)
    gd.line([(1210, 253), (1240, 253)], fill=rgba((214, 194, 146)), width=1)
    for fx in (1214, 1221, 1228, 1235):
        gd.line([(fx, 251), (fx, 255)], fill=rgba((214, 194, 146)))
        gd.polygon([(fx - 2, 254), (fx + 2, 254), (fx, 257)], fill=rgba((104, 144, 174)), outline=rgba(OUTL))
        gd.ellipse([fx - 2, 256, fx + 3, 268], fill=rgba((134, 176, 206)), outline=rgba(OUTL))
        gd.line([(fx - 1, 258), (fx - 1, 265)], fill=rgba((222, 242, 252)))
        gd.point((fx, 265), fill=rgba(OUTL))
    draw_furniture_barrel(d=gd, x=1193, y=258, w=9, h=11)

    # 6c. SW Goblin Creekside Wooden Watermill Wheel & Mossy Stone Millrace (x=503..533, y=552..600)
    # Recessed stone sluice wall & timber support beams projecting from east wall of Waterwheel Forge!
    gd.rectangle([502, 550, 513, 600], fill=rgba(ROCK['d']), outline=rgba(OUTL))
    gd.rectangle([504, 552, 511, 598], fill=rgba(ROCK['b']))
    gd.line([(504, 552), (511, 552)], fill=rgba(ROCK['moss_l']))
    gd.line([(504, 597), (511, 597)], fill=rgba(ROCK['moss']))
    # Heavy horizontal oak axle shaft with iron collar & brass bearing hub
    gd.rectangle([503, 572, 524, 579], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
    gd.line([(504, 574), (523, 574)], fill=rgba(TIMBER['hl']))
    gd.rectangle([508, 571, 512, 580], fill=rgba((76, 84, 98)), outline=rgba(OUTL))
    gd.point((510, 574), fill=rgba(GOLD['hl']))
    # 3/4 Top-Down Vertical Wooden Paddle-Drum dipping right into the turquoise creek!
    gd.rounded_rectangle([513, 554, 531, 598], radius=3, fill=rgba(TIMBER['dd']), outline=rgba(OUTL))
    # Left & right thick spoked wooden wheel rims
    gd.rectangle([513, 555, 516, 597], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    gd.line([(514, 556), (514, 596)], fill=rgba(TIMBER['hl']))
    gd.rectangle([528, 555, 531, 597], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    gd.line([(529, 556), (529, 596)], fill=rgba(TIMBER['hl']))
    # Horizontal wet-oak paddle blades across the drum (animated live in UnderCanopyEffects.qml!)
    for py_w in range(558, 595, 6):
        gd.rectangle([517, py_w, 527, py_w + 3], fill=rgba(TIMBER['b']), outline=rgba(TIMBER['o']))
        gd.line([(517, py_w), (527, py_w)], fill=rgba(TIMBER['hl']))
        gd.line([(517, py_w + 3), (527, py_w + 3)], fill=rgba((44, 72, 78)))
    # Subtle layered water ripples where bottom paddles dip into the turquoise millrace
    gd.line([(514, 596), (532, 596)], fill=rgba(WATER['ll']), width=2)
    gd.line([(516, 599), (530, 599)], fill=rgba(WATER['foam']), width=2)
    gd.line([(520, 603), (534, 603)], fill=rgba(WATER['ll']), width=1)

    # 6d. SE Angler's Short Fishing Pier (projects HALFWAY into the lagoon from south bank — NOT a bridge!)
    gd.rectangle([1056, 604, 1084, 628], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    for dy in range(608, 627, 4):
        gd.line([(1057, dy), (1083, dy)], fill=rgba(TIMBER['d']))
        gd.line([(1057, dy + 1), (1083, dy + 1)], fill=rgba(TIMBER['hl']))
    for px_d, py_d in ((1055, 602), (1082, 602), (1055, 624), (1082, 624)):
        gd.rectangle([px_d, py_d, px_d + 3, py_d + 4], fill=rgba(TIMBER['dd']), outline=rgba(OUTL))
        gd.point((px_d + 1, py_d + 1), fill=rgba(TIMBER['hl']))
    gd.rectangle([1076, 612, 1082, 618], fill=rgba((146, 86, 48)), outline=rgba(OUTL))
    gd.point((1079, 614), fill=rgba(GOLD['hl']))
    gd.ellipse([1059, 606, 1064, 611], fill=rgba((214, 192, 134)), outline=rgba(TIMBER['d']))

    # 6e. SE Berry & Herb Raised Garden Patch (weathered log frame, furrowed loam, lush multi-tone berry bushes & trellis!)
    gd.rectangle([1328, 644, 1412, 706], fill=(16, 26, 18, 95))
    gd.rectangle([1326, 642, 1410, 704], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    gd.line([(1327, 643), (1409, 643)], fill=rgba(TIMBER['hl']))
    gd.rectangle([1330, 646, 1406, 700], fill=rgba((60, 46, 34)), outline=rgba(TIMBER['dd']))
    for sy_b in range(651, 699, 6):
        gd.line([(1332, sy_b), (1404, sy_b)], fill=rgba((44, 32, 24)))
        gd.line([(1332, sy_b + 1), (1404, sy_b + 1)], fill=rgba((76, 58, 42)))
    for sx_p, sy_p in ((1325, 641), (1407, 641), (1325, 701), (1407, 701)):
        gd.rectangle([sx_p, sy_p, sx_p + 4, sy_p + 4], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
        gd.point((sx_p + 1, sy_p + 1), fill=rgba(TIMBER['hl']))
    for bi, bx in enumerate(range(1342, 1398, 17)):
        for row_b, by in enumerate((659, 684)):
            # Multi-lobe leafy pixel-shaded bush
            gd.ellipse([bx - 8, by - 5, bx + 8, by + 6], fill=rgba(IVY['d']), outline=rgba(OUTL))
            gd.ellipse([bx - 7, by - 6, bx + 3, by + 2], fill=rgba(IVY['b']))
            gd.ellipse([bx - 1, by - 5, bx + 7, by + 3], fill=rgba(IVY['b']))
            gd.ellipse([bx - 5, by - 5, bx + 2, by], fill=rgba(IVY['l']))
            gd.point((bx - 3, by - 4), fill=rgba(IVY['hl']))
            # Bright crimson, golden & sapphire berries!
            b_c = (232, 62, 74) if (bi + row_b) % 2 == 0 else (84, 178, 242)
            gd.rectangle([bx - 4, by - 2, bx - 3, by - 1], fill=rgba(b_c))
            gd.rectangle([bx + 2, by, bx + 3, by + 1], fill=rgba(b_c))
            gd.point((bx, by - 3), fill=rgba((248, 214, 78)))
    # Wicker harvest basket beside south-west corner of berry garden
    gd.ellipse([1314, 686, 1324, 696], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    gd.ellipse([1316, 687, 1322, 692], fill=rgba((232, 62, 74)))

    # 7. Place All 14 Hand-Textured Open-Roof Dollhouse Buildings (with frayed dirt apron, hard-pixel shadow & corner foliage!)
    uc_dirt = {'b': T_TR['dirt_b'], 'l': T_TR['dirt_l'], 'd': T_TR['dirt_d'], 'edge': T_TR['edge']}
    uc_rocks = (ROCK['d'], ROCK['b'], ROCK['l'])
    uc_flowers = [(242, 206, 84), (242, 238, 218), (144, 192, 224), (212, 114, 78)]
    for idx_u, (key, ((cx, cy), (bw, bh), race, roof_style)) in enumerate(UC_BUILDINGS.items()):
        bld = build_open_roof_building(key, bw, bh, race, roof_style)
        bx, by = cx - bw // 2, cy - bh // 2
        ps.paint_building_dirt_apron(
            ground, bx, by, bw, bh,
            dirt_tones=uc_dirt, blade_cols=blade_cols,
            seed=bx * 13 + by * 7 + idx_u, water_mask=water_mask,
            pad_x=6, pad_top=3, pad_bot=7,
        )
        ps.stamp_hard_pixel_shadow(ground, bld, bx, by, off=(4, 5), shadow_col=(10, 24, 18, 120))
        ground.alpha_composite(bld, (bx, by))
        depth.add_building_walls(
            bld, bx, by,
            door_ranges=[(bw // 2 - 18, bw // 2 + 18)],
            back_h=13, front_h=8,
        )
        ps.draw_building_grounding_clumps(
            ground, bx, by, bw, bh,
            blade_cols=blade_cols, moss_cols=th['moss'],
            rock_cols=uc_rocks, flower_cols=uc_flowers,
            seed=bx * 17 + by * 11 + idx_u, door_half=18, depth=depth,
        )
    gd = ImageDraw.Draw(ground, 'RGBA')

    # 7b. Lively Village Micro-Props, Tribal Plaza Stalls & Quarter Landmarks (Widgetwick-level micro-detail!)
    # Crossroads wooden directional signpost near Great Kettle Plaza north trail
    gd.ellipse([824, 376, 833, 381], fill=(16, 26, 18, 90))
    with depth.capture_region(813, 355, 842, 382, base_y=378, snow=False) as (_im, od):
        od.rectangle([827, 358, 830, 378], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        od.line([(828, 359), (828, 377)], fill=rgba(TIMBER['hl']))
        od.polygon([(820, 360), (836, 360), (839, 363), (836, 365), (820, 365)], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
        od.polygon([(818, 366), (834, 366), (834, 371), (818, 371), (815, 368)], fill=rgba(TIMBER['b']), outline=rgba(OUTL))

    # Helper for master-textured wooden market/trade stalls (wood grain, shaded fabric folds & cast shadows!)
    def draw_canopy_stall(cx_s, cy_s, awning_a, awning_b, goods_kind, seed_s=1):
        sw, sh = 48, 36
        st_im = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st_im)
        srnd = random.Random(seed_s)
        x0, y0 = 4, 4
        # Worn dirt/flagstone customer pad under stall
        for _ in range(18):
            px_d = srnd.randint(4, sw - 5)
            py_d = srnd.randint(sh - 10, sh - 3)
            sd.point((px_d, py_d), fill=rgba(TRAIL['dirt_b'] if srnd.random() < 0.6 else TRAIL['dirt_d']))
        # Wood-grained timber counter with vertical plank seams & sunlit bevel
        sd.rectangle([x0 + 2, y0 + 15, x0 + 38, y0 + 27], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        for vx in range(x0 + 4, x0 + 37, 4):
            tone = TIMBER['b'] if ((vx // 4) % 2 == 0) else TIMBER['l']
            sd.rectangle([vx, y0 + 16, vx + 3, y0 + 26], fill=rgba(tone))
            sd.line([(vx, y0 + 16), (vx, y0 + 26)], fill=rgba(TIMBER['dd']))
        sd.rectangle([x0 + 1, y0 + 14, x0 + 39, y0 + 17], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
        sd.line([(x0 + 2, y0 + 15), (x0 + 38, y0 + 15)], fill=rgba(TIMBER['hl']))
        # Sturdy carved corner posts
        for px_s in (x0 + 2, x0 + 36):
            sd.rectangle([px_s, y0 + 5, px_s + 2, y0 + 27], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
            sd.line([(px_s, y0 + 6), (px_s, y0 + 26)], fill=rgba(TIMBER['hl']))
        # Detailed goods on the counter
        if goods_kind == 'jam':
            for jx, jc in ((x0 + 7, (76, 224, 234)), (x0 + 14, (214, 62, 54)), (x0 + 21, (242, 198, 64)), (x0 + 28, (152, 114, 208))):
                sd.rectangle([jx, y0 + 12, jx + 4, y0 + 17], fill=rgba(jc), outline=rgba(OUTL))
                sd.rectangle([jx + 1, y0 + 11, jx + 3, y0 + 12], fill=rgba(TIMBER['hl']))
                sd.point((jx + 1, y0 + 13), fill=rgba((255, 255, 248)))
        elif goods_kind == 'skewers':
            # Mini charcoal grill box + sizzling trout skewers + spoked wooden cart wheels
            sd.rectangle([x0 + 7, y0 + 12, x0 + 33, y0 + 16], fill=rgba((52, 44, 46)), outline=rgba(OUTL))
            for sx_k in (x0 + 10, x0 + 16, x0 + 22, x0 + 28):
                sd.line([(sx_k, y0 + 11), (sx_k + 3, y0 + 16)], fill=rgba((232, 212, 168)), width=1)
                sd.ellipse([sx_k - 1, y0 + 12, sx_k + 3, y0 + 15], fill=rgba((214, 126, 62)), outline=rgba(OUTL))
                sd.point((sx_k, y0 + 13), fill=rgba((252, 212, 128)))
            for wx_c in (x0 - 1, x0 + 35):
                sd.ellipse([wx_c, y0 + 20, wx_c + 6, y0 + 28], fill=rgba(TIMBER['dd']), outline=rgba(OUTL))
                sd.ellipse([wx_c + 1, y0 + 21, wx_c + 5, y0 + 27], fill=rgba(TIMBER['b']))
                sd.point((wx_c + 3, y0 + 24), fill=rgba(GOLD['hl']))
        else:
            for gx_b, gc_b in ((x0 + 8, GOLD['hl']), (x0 + 15, (118, 240, 238)), (x0 + 22, GOLD['b']), (x0 + 29, (224, 134, 62))):
                sd.ellipse([gx_b - 2, y0 + 12, gx_b + 3, y0 + 17], fill=rgba(gc_b), outline=rgba(OUTL))
                sd.point((gx_b, y0 + 13), fill=rgba((255, 255, 240)))
        # Cast shadow under awning onto counter
        sd.rectangle([x0 + 2, y0 + 12, x0 + 38, y0 + 14], fill=(24, 18, 16, 110))
        # Shaded 3-tone fabric awning with sunlit ridge, fabric fold troughs & scalloped valence
        sd.rectangle([x0, y0, x0 + 40, y0 + 11], fill=rgba(awning_a), outline=rgba(OUTL))
        for si, sx_a in enumerate(range(x0 + 1, x0 + 39, 6)):
            base_c = awning_b if si % 2 == 0 else awning_a
            hi_c = shade(base_c, 1.18)
            lo_c = shade(base_c, 0.74)
            sd.rectangle([sx_a, y0 + 1, sx_a + 5, y0 + 10], fill=rgba(base_c))
            sd.line([(sx_a + 1, y0 + 1), (sx_a + 4, y0 + 1)], fill=rgba(hi_c))
            sd.line([(sx_a, y0 + 2), (sx_a, y0 + 10)], fill=rgba(lo_c))
            sd.line([(sx_a + 2, y0 + 2), (sx_a + 2, y0 + 9)], fill=rgba(hi_c))
            sd.ellipse([sx_a, y0 + 8, sx_a + 5, y0 + 13], fill=rgba(lo_c), outline=rgba(OUTL))
            sd.ellipse([sx_a + 1, y0 + 8, sx_a + 4, y0 + 12], fill=rgba(base_c))
        sd.line([(x0 + 1, y0), (x0 + 39, y0)], fill=rgba(OUTL))
        # Put stall drop shadow on ground (z: 0); lift stall onto depth so villagers walk behind awnings!
        sh_im = Image.new('RGBA', ground.size, (0, 0, 0, 0))
        a_ch = st_im.split()[3]
        sh_sil = Image.new('RGBA', st_im.size, (12, 24, 18, 92))
        sh_sil.putalpha(a_ch.point(lambda v: int(v * 0.36)))
        _composite_clipped(sh_im, sh_sil, cx_s - sw // 2 + 2, cy_s - sh // 2 + 3)
        ground.alpha_composite(sh_im)
        depth.add_sprite(st_im, cx_s - sw // 2, cy_s - sh // 2, base_y=cy_s + sh // 2 - 4, channel='world', snow=False)

    # Three Tribal Market Stalls framing Great Kettle Plaza!
    draw_canopy_stall(592, 368, (186, 54, 46), (236, 224, 194), 'jam', 101)      # NW Mycelin Spore-Jam Stall
    draw_canopy_stall(928, 344, (198, 72, 52), (242, 220, 162), 'skewers', 102)  # NE Felyne Skewer Cart
    draw_canopy_stall(686, 578, (124, 110, 62), (186, 144, 62), 'trinkets', 103) # SW Goblin Salvage Stall

    # NW Mycelin Glowing Fairy-Ring Dew Clearing (textured mossy stones & 3D shaded mushrooms on natural grass!)
    fr_rnd = random.Random(303)
    # Soft organic ring of dappled moss tufts & tiny clover dots (NO flat solid oval!)
    for _ in range(42):
        ang_f = fr_rnd.uniform(0, math.tau)
        rad_f = fr_rnd.uniform(12, 30)
        mx_t = int(476 + rad_f * math.cos(ang_f))
        my_t = int(342 + rad_f * 0.72 * math.sin(ang_f))
        gd.point((mx_t, my_t), fill=rgba(IVY['l'] if fr_rnd.random() < 0.6 else IVY['hl']))
        if fr_rnd.random() < 0.35:
            gd.point((mx_t + 1, my_t), fill=rgba(IVY['d']))
    # Hand-carved mossy radial stone dew-basin (replaces 9 tiny grey squares around a flat cyan oval!)
    basin_im = Image.new('RGBA', (28, 22), (0, 0, 0, 0))
    bpx = basin_im.load()
    bcx, bcy = 13.5, 10.5
    for yy in range(2, 20):
        for xx in range(2, 26):
            dx, dy = xx - bcx, yy - bcy
            d_o = math.hypot(dx / 11.5, dy / 8.5)
            d_i = math.hypot(dx / 7.2, dy / 5.2)
            if d_o <= 1.0:
                ang = math.atan2(dy / 0.74, dx)
                if d_i > 1.0:
                    seg = int((ang + math.pi) / (math.pi / 4.5))
                    seg_n = int((math.atan2((dy + 1) / 0.74, dx + 1) + math.pi) / (math.pi / 4.5))
                    if seg != seg_n:
                        bpx[xx, yy] = (46, 50, 52, 255)
                    else:
                        lit = (-dx * 0.6 - dy) > 0
                        if seg % 3 == 0 and d_o > 0.85:
                            bpx[xx, yy] = (*IVY['l'], 255) if lit else (*IVY['d'], 255)
                        else:
                            b_ = 114 if lit else 84
                            bpx[xx, yy] = (b_, b_ + 2, b_ + 4, 255)
                else:
                    if d_i > 0.76:
                        bpx[xx, yy] = (44, 126, 142, 255)
                    elif d_i > 0.38:
                        bpx[xx, yy] = (74, 178, 192, 255) if (xx + yy) % 2 == 0 else (58, 154, 170, 255)
                    else:
                        bpx[xx, yy] = (144, 224, 232, 255)
    bpx[11, 9] = (228, 250, 252, 255); bpx[12, 9] = (228, 250, 252, 255)
    basin_im = ups.material_outline(basin_im, ups.OUT_COOL, 0.44)
    paste_with_shadow(ground, basin_im, 462, 331, off=(2, 2), strength=0.45)
    # 8 3D-shaded mini toadstools ringing the basin with gill undersides, stalks & mossy bases
    for fi_m, fang in enumerate(range(0, 360, 45)):
        fmx = 476 + int(24 * math.cos(math.radians(fang)))
        fmy = 342 + int(17 * math.sin(math.radians(fang)))
        is_cyan = (fi_m % 2 == 0)
        c_d = (32, 108, 116) if is_cyan else (142, 88, 26)
        c_b = (68, 184, 188) if is_cyan else (216, 154, 48)
        c_hl = (178, 252, 248) if is_cyan else (254, 228, 126)
        gd.ellipse([fmx - 5, fmy + 1, fmx + 5, fmy + 4], fill=rgba(IVY['d']))
        gd.rectangle([fmx - 1, fmy - 1, fmx + 2, fmy + 3], fill=rgba((216, 204, 176)), outline=rgba(OUTL))
        gd.point((fmx, fmy), fill=rgba((246, 238, 218)))
        gd.ellipse([fmx - 5, fmy - 6, fmx + 5, fmy], fill=rgba(c_d), outline=rgba(OUTL))
        gd.ellipse([fmx - 4, fmy - 6, fmx + 3, fmy - 2], fill=rgba(c_b))
        gd.point((fmx - 2, fmy - 5), fill=rgba(c_hl))
        gd.point((fmx - 1, fmy - 4), fill=rgba((255, 255, 246)))

    # NE Felyne Furrowed Catnip & Silvervine Herb Bed (x=870..936, y=288..320)
    cat_im = Image.new('RGBA', (70, 36), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cat_im)
    cd.rectangle([2, 2, 67, 33], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    cd.line([(3, 3), (66, 3)], fill=rgba(TIMBER['hl']))
    cd.rectangle([6, 6, 63, 29], fill=rgba((58, 44, 32)), outline=rgba(TIMBER['dd']))
    for fy_c in range(10, 29, 5):
        cd.line([(8, fy_c), (61, fy_c)], fill=rgba((42, 30, 22)))
        cd.line([(8, fy_c + 1), (61, fy_c + 1)], fill=rgba((74, 56, 40)))
    for sx_c, sy_c in ((1, 1), (64, 1), (1, 30), (64, 30)):
        cd.rectangle([sx_c, sy_c, sx_c + 4, sy_c + 4], fill=rgba(TIMBER['l']), outline=rgba(OUTL))
        cd.point((sx_c + 1, sy_c + 1), fill=rgba(TIMBER['hl']))
    for cnx in range(14, 60, 11):
        for cny in (12, 22):
            cd.ellipse([cnx - 5, cny - 3, cnx + 5, cny + 4], fill=rgba(IVY['d']), outline=rgba(OUTL))
            cd.ellipse([cnx - 4, cny - 4, cnx + 2, cny + 2], fill=rgba(IVY['b']))
            cd.ellipse([cnx - 1, cny - 3, cnx + 4, cny + 2], fill=rgba(IVY['l']))
            cd.point((cnx - 2, cny - 2), fill=rgba((196, 134, 238)))
            cd.point((cnx + 1, cny - 1), fill=rgba((242, 214, 255)))
    cat_im = ups.soften_black_outlines(cat_im, ups.OUT_WARM, seed=868)
    paste_with_shadow(ground, cat_im, 868, 286, off=(2, 3), strength=0.45)

    # Checkered Felyne Picnic Blanket (textured weave, soft folds, fringe & wicker basket) + Sisal Cat-Tree
    pic_im = Image.new('RGBA', (76, 46), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pic_im)
    # Checkered woven cloth with soft fold shadows & fringed tassels
    pd.rectangle([4, 12, 48, 40], fill=rgba((198, 68, 54)), outline=rgba(OUTL))
    for pbx in range(5, 47, 6):
        for pby in range(13, 39, 6):
            is_cream = (((pbx - 5) // 6) + ((pby - 13) // 6)) % 2 == 0
            c_sq = (238, 226, 192) if is_cream else (196, 68, 54)
            if pbx > 32:
                c_sq = shade(c_sq, 0.88)
            pd.rectangle([pbx, pby, min(47, pbx + 5), min(39, pby + 5)], fill=rgba(c_sq))
    for fy_f in range(14, 39, 3):
        pd.point((2, fy_f), fill=rgba((232, 218, 182)))
        pd.point((50, fy_f), fill=rgba((232, 218, 182)))
    # Wicker picnic basket + fish platter on blanket
    pd.rounded_rectangle([10, 18, 22, 27], radius=2, fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    pd.line([(11, 20), (21, 20)], fill=rgba(TIMBER['hl']))
    pd.line([(11, 23), (21, 23)], fill=rgba(TIMBER['dd']))
    pd.ellipse([28, 24, 40, 32], fill=rgba((240, 232, 214)), outline=rgba(OUTL))
    pd.ellipse([30, 26, 38, 30], fill=rgba((146, 188, 214)))
    # Sisal-wrapped timber Cat-Tree Lookout Perch
    pd.ellipse([52, 30, 70, 39], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    pd.rectangle([59, 10, 63, 33], fill=rgba((204, 174, 118)), outline=rgba(OUTL))
    for ry_s in range(12, 32, 3):
        pd.line([(60, ry_s), (62, ry_s)], fill=rgba((154, 124, 74)))
    pd.rounded_rectangle([50, 4, 72, 13], radius=2, fill=rgba(TIMBER['l']), outline=rgba(OUTL))
    pd.rectangle([53, 6, 69, 11], fill=rgba((194, 62, 52)))
    pd.line([(54, 7), (68, 7)], fill=rgba((234, 112, 92)))
    pic_im = ups.soften_black_outlines(pic_im, ups.OUT_WARM, seed=974)
    paste_with_shadow(ground, pic_im, 974, 316, off=(2, 3), strength=0.45)

    # SW Goblin Southern Mine Tunnel & Iron Ore-Cart Rails leading into a Craggy Bayer-Dithered Mossy Cave!
    # 1. Textured gravel & pebble ballast track bed + wooden sleepers + iron rails (x=496..618, y=792..808)
    mrnd = random.Random(707)
    for rx_g in range(494, 620):
        for ry_g in range(791, 808):
            if mrnd.random() < 0.72:
                edge_f = (ry_g <= 792 or ry_g >= 806)
                if edge_f and mrnd.random() < 0.55:
                    continue
                gcol = TRAIL['dirt_d'] if mrnd.random() < 0.45 else (ROCK['d'] if mrnd.random() < 0.7 else TRAIL['dirt_b'])
                gd.point((rx_g, ry_g), fill=rgba(gcol))
    for tx_r in range(500, 616, 7):
        gd.rectangle([tx_r, 793, tx_r + 2, 805], fill=rgba(TIMBER['d']), outline=rgba(TIMBER['o']))
        gd.point((tx_r + 1, 794), fill=rgba(TIMBER['hl']))
    gd.line([(496, 795), (618, 795)], fill=rgba((72, 80, 92)), width=2)
    gd.line([(496, 795), (618, 795)], fill=rgba((154, 166, 182)), width=1)
    gd.line([(496, 803), (618, 803)], fill=rgba((72, 80, 92)), width=2)
    gd.line([(496, 803), (618, 803)], fill=rgba((154, 166, 182)), width=1)
    # Sturdy timber end-bumper with iron brace
    gd.rectangle([492, 792, 498, 806], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    gd.line([(493, 793), (493, 805)], fill=rgba(TIMBER['hl']))
    gd.rectangle([494, 797, 497, 801], fill=rgba((82, 90, 102)))

    # 2. Master-Textured 3D Bayer-Dithered Craggy Mossy Mine Cave Sprite (80x68)!
    cw, ch = 80, 68
    cave_im = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    cpx = cave_im.load()
    rock_ramp = [(42, 44, 50), (66, 70, 76), (96, 100, 104), (128, 130, 128), (160, 158, 148)]
    moss_ramp = [(22, 64, 38), (36, 94, 48), (58, 126, 58), (94, 158, 70), (138, 188, 92)]
    cmask = np.zeros((ch, cw), dtype=bool)
    cn = value_noise(cw, ch, 8, seed=771)
    cmx, cmy = cw // 2, 40
    for yc in range(4, ch - 4):
        for xc in range(4, cw - 4):
            dx = (xc - cmx) / 33.0
            dy = (yc - cmy) / 26.0
            ang = math.atan2(dy, dx)
            # Irregular craggy rocky ridge silhouette (NOT a smooth oval!)
            crag = 0.08 * math.sin(ang * 5.0 + 0.6) + 0.05 * math.cos(ang * 9.0) + (cn[yc, xc] - 0.5) * 0.14
            r2 = dx * dx + dy * dy
            if r2 > (1.0 + crag) ** 2 or yc > ch - 7:
                continue
            cmask[yc, xc] = True
            nz = math.sqrt(max(0.02, 1.0 - min(0.98, r2)))
            # Top-left sunlight + striated rock grain
            lit = max(0.0, dx * -0.52 + dy * -0.58 + nz * 0.63) + (cn[yc, xc] - 0.5) * 0.28
            # Strata cracks every ~7px vertically
            if (yc + int(cn[yc, xc] * 4)) % 7 == 0 and dy > -0.2:
                lit -= 0.22
            lit = max(0.0, min(0.999, lit))
            # Lush mossy turf cap draping over the top & upper flanks of the cave hillock!
            is_moss = (dy < -0.18 + 0.18 * math.sin(xc * 0.28) + (cn[yc, xc] - 0.5) * 0.22)
            ramp = moss_ramp if is_moss else rock_ramp
            sc = lit * (len(ramp) - 1)
            lo = int(sc)
            bt = (BAYER4[yc & 3][xc & 3] + 0.5) / 16.0
            col = ramp[min(len(ramp) - 1, lo + (1 if (sc - lo) > bt else 0))]
            cpx[xc, yc] = (col[0], col[1], col[2], 255)
    # Crisp dark pixel outline around craggy hillock
    for yc in range(1, ch - 1):
        for xc in range(1, cw - 1):
            if not cmask[yc, xc] and (cmask[yc - 1, xc] or cmask[yc + 1, xc] or cmask[yc, xc - 1] or cmask[yc, xc + 1]):
                cpx[xc, yc] = rgba(OUTL)
    cd_m = ImageDraw.Draw(cave_im)
    # Recessed vaulted dark mine tunnel with layered depth rings & interior rails disappearing inside!
    cd_m.pieslice([19, 26, 61, 68], 180, 360, fill=rgba((26, 24, 32)), outline=rgba(OUTL))
    cd_m.rectangle([19, 46, 61, 61], fill=rgba((22, 20, 28)))
    cd_m.pieslice([23, 30, 57, 66], 180, 360, fill=rgba((14, 12, 18)))
    cd_m.rectangle([23, 46, 57, 61], fill=rgba((12, 10, 16)))
    # Interior track rails vanishing into the dark tunnel
    cd_m.line([(16, 48), (44, 48)], fill=rgba((54, 58, 68)), width=2)
    cd_m.line([(16, 56), (44, 56)], fill=rgba((54, 58, 68)), width=2)
    # Heavy wood-grained oak mine portal posts, diagonal knee-braces, crossbeam lintel & iron straps!
    for px_m in (16, 58):
        cd_m.rectangle([px_m, 27, px_m + 6, 61], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        cd_m.line([(px_m + 1, 28), (px_m + 1, 60)], fill=rgba(TIMBER['hl']))
        cd_m.line([(px_m + 4, 28), (px_m + 4, 60)], fill=rgba(TIMBER['dd']))
        cd_m.rectangle([px_m - 1, 44, px_m + 7, 47], fill=rgba((76, 84, 96)), outline=rgba(OUTL))
        cd_m.point((px_m + 3, 45), fill=rgba(GOLD['hl']))
    cd_m.rectangle([13, 22, 67, 29], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    cd_m.line([(14, 23), (66, 23)], fill=rgba(TIMBER['hl']))
    cd_m.line([(14, 27), (66, 27)], fill=rgba(TIMBER['dd']))
    cd_m.polygon([(22, 29), (30, 29), (22, 37)], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
    cd_m.polygon([(58, 29), (50, 29), (58, 37)], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
    # Hanging glowing brass mine-lantern beneath lintel
    cd_m.line([(40, 29), (40, 33)], fill=rgba(OUTL))
    cd_m.rectangle([38, 32, 42, 38], fill=rgba((254, 218, 112)), outline=rgba(GOLD['o']))
    cd_m.point((40, 34), fill=rgba((255, 255, 240)))
    # Hanging ivy tendrils & tiny glowing cave-shrooms clinging to the lintel & rocky base!
    for vx_c, vy_c in ((26, 22), (48, 22), (14, 58), (64, 57)):
        cd_m.ellipse([vx_c - 4, vy_c - 2, vx_c + 4, vy_c + 3], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
        cd_m.point((vx_c - 1, vy_c - 1), fill=rgba(IVY['hl']))
    cd_m.ellipse([61, 52, 68, 57], fill=rgba((68, 198, 204)), outline=rgba(OUTL))
    cd_m.point((63, 53), fill=rgba((212, 254, 252)))
    paste_with_shadow(ground, cave_im, 596, 750, off=(3, 4), strength=0.52)

    # Quenching barrel & coal heap outside Scrapwick Forge
    gd.ellipse([378, 594, 392, 606], fill=rgba((44, 42, 48)), outline=rgba(OUTL))
    gd.point((384, 598), fill=rgba((252, 146, 54)))
    gd.point((387, 601), fill=rgba((255, 206, 84)))

    # Wooden wheelbarrow beside SE Berry Garden (x=1298, y=664 — live animated Leaf-Skiff docks beside Angler's Pier!)
    gd.rectangle([1298, 662, 1314, 672], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
    gd.ellipse([1301, 664, 1311, 670], fill=rgba((62, 46, 34)))
    gd.point((1305, 666), fill=rgba((232, 62, 74)))
    gd.line([(1292, 664), (1298, 665)], fill=rgba(TIMBER['hl']), width=2)
    gd.line([(1292, 670), (1298, 669)], fill=rgba(TIMBER['hl']), width=2)
    gd.ellipse([1313, 664, 1319, 670], fill=rgba(TIMBER['dd']), outline=rgba(OUTL))

    # Outdoor trade barrels & crates nestled beside Canteen, Forge, Bazaar & Pavilion
    for bx_p, by_p in ((1004, 256), (994, 261), (382, 608), (132, 764), (732, 254), (716, 486), (822, 490)):
        draw_furniture_barrel(gd, bx_p, by_p, w=9, h=11)
    for cx_p, cy_p in ((1164, 258), (258, 766), (878, 254), (620, 384)):
        gd.rectangle([cx_p + 1, cy_p + 2, cx_p + 12, cy_p + 12], fill=(16, 24, 18, 80))
        gd.rectangle([cx_p, cy_p, cx_p + 11, cy_p + 10], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        gd.line([(cx_p + 1, cy_p + 1), (cx_p + 10, cy_p + 1)], fill=rgba(TIMBER['hl']))
        gd.line([(cx_p + 1, cy_p + 1), (cx_p + 10, cy_p + 9)], fill=rgba(TIMBER['d']))
        gd.line([(cx_p + 10, cy_p + 1), (cx_p + 1, cy_p + 9)], fill=rgba(TIMBER['d']))
    # Creekside reeds, cattails & blooming pink/white lotus flowers on the water
    for rx_r, ry_r in ((148, 456), (442, 454), (668, 578), (866, 616), (1126, 560), (1314, 540), (226, 496), (784, 658)):
        for dx_r in (-3, 0, 3):
            gd.line([(rx_r + dx_r, ry_r + 4), (rx_r + dx_r - 1, ry_r - 5)], fill=rgba(IVY['d']), width=1)
            gd.point((rx_r + dx_r - 1, ry_r - 5), fill=rgba(IVY['hl']))
        gd.rectangle([rx_r - 1, ry_r - 6, rx_r + 1, ry_r - 2], fill=rgba((116, 68, 38)), outline=rgba(OUTL))
    for lfx, lfy in ((176, 480), (404, 488), (748, 646), (1168, 578), (1358, 548)):
        gd.ellipse([lfx - 5, lfy - 3, lfx + 5, lfy + 3], fill=rgba((44, 132, 68)), outline=rgba((20, 58, 34)))
        gd.ellipse([lfx - 2, lfy - 3, lfx + 2, lfy + 1], fill=rgba((252, 224, 236)), outline=rgba((186, 114, 144)))
        gd.point((lfx, lfy - 1), fill=rgba((255, 244, 178)))

    # 8. Grand Carved Forest-Floor Timber & Mossy-Stone Gatehouse (Trail to Imladris Glade at x=805, y=88!)
    def draw_undercanopy_waygate(base_im, cx, cy):
        sw, sh = 94, 70
        spr = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(spr)
        grnd = random.Random(808)
        mx = sw // 2
        pl, pr = mx - 25, mx + 25
        base_y = sh - 8
        beam_y = 28

        # 1. Grounded Mossy Stone Plinths & Sturdy Gnarled-Oak Gate Pillars
        for px_c in (pl, pr):
            sd.rounded_rectangle([px_c - 8, base_y - 8, px_c + 8, base_y + 2], radius=2, fill=rgba(ROCK['d']), outline=rgba(OUTL))
            sd.rectangle([px_c - 7, base_y - 7, px_c + 7, base_y - 2], fill=rgba(ROCK['b']))
            sd.line([(px_c - 6, base_y - 7), (px_c + 6, base_y - 7)], fill=rgba(ROCK['hl']))
            sd.line([(px_c, base_y - 7), (px_c, base_y + 1)], fill=rgba(ROCK['o']))
            # Carved gnarled-oak pillar with bark grain & iron bracket bands
            sd.rectangle([px_c - 5, beam_y + 2, px_c + 5, base_y - 7], fill=rgba(BARK['b']), outline=rgba(OUTL))
            sd.line([(px_c - 3, beam_y + 3), (px_c - 3, base_y - 8)], fill=rgba(BARK['hl']))
            sd.line([(px_c + 2, beam_y + 3), (px_c + 2, base_y - 8)], fill=rgba(BARK['dd']))
            sd.rectangle([px_c - 6, base_y - 16, px_c + 6, base_y - 13], fill=rgba((74, 82, 94)), outline=rgba(OUTL))
            sd.point((px_c, base_y - 15), fill=rgba(GOLD['hl']))
            sd.rectangle([px_c - 6, beam_y, px_c + 6, beam_y + 4], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
            sd.line([(px_c - 5, beam_y + 1), (px_c + 5, beam_y + 1)], fill=rgba(TIMBER['hl']))

        # 2. Heavy Carved Oak Lintel Crossbeam, Diagonal Knee-Braces & Twin Hanging Crystal/Amber Lanterns
        sd.rectangle([pl - 8, beam_y - 4, pr + 8, beam_y + 2], fill=rgba(TIMBER['b']), outline=rgba(OUTL))
        sd.line([(pl - 7, beam_y - 3), (pr + 7, beam_y - 3)], fill=rgba(TIMBER['hl']))
        sd.line([(pl - 7, beam_y + 1), (pr + 7, beam_y + 1)], fill=rgba(TIMBER['dd']))
        sd.polygon([(pl + 5, beam_y + 2), (pl + 13, beam_y + 2), (pl + 5, beam_y + 10)], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        sd.polygon([(pr - 5, beam_y + 2), (pr - 13, beam_y + 2), (pr - 5, beam_y + 10)], fill=rgba(TIMBER['d']), outline=rgba(OUTL))
        # Twin glowing lanterns suspended cleanly beneath the crossbeam (warm amber + cyan spore-glow!)
        for lx_g, l_col, l_rim in ((pl + 11, (124, 248, 246), (42, 152, 162)), (pr - 11, (254, 224, 128), GOLD['o'])):
            sd.line([(lx_g, beam_y + 2), (lx_g, beam_y + 6)], fill=rgba(OUTL))
            sd.ellipse([lx_g - 3, beam_y + 5, lx_g + 3, beam_y + 11], fill=rgba(l_col), outline=rgba(l_rim))
            sd.point((lx_g - 1, beam_y + 7), fill=rgba((255, 255, 246)))

        # 3. Hand-Shingled Mossy Emerald Gatehouse Roof Hood (matching Crossroads Pavilion architecture!)
        pal = dict(o=(20, 40, 32), d=(38, 82, 58), b=(56, 114, 76), l=(86, 146, 98), hl=(128, 184, 126))
        rx0, rx1 = pl - 13, pr + 13
        ry0, ry1 = 7, beam_y - 2
        ridge_y = ry0 + 7
        sd.polygon([(rx0 + 8, ry0), (rx1 - 8, ry0), (rx1 - 3, ridge_y), (rx1 + 2, ry1), (rx0 - 2, ry1), (rx0 + 3, ridge_y)],
                   fill=rgba(pal['b']), outline=rgba(pal['o']))
        sd.polygon([(rx0 + 8, ry0), (rx1 - 8, ry0), (rx1 - 3, ridge_y), (rx0 + 3, ridge_y)],
                   fill=rgba(pal['d']), outline=rgba(pal['o']))
        sy, row_i = ridge_y + 2, 0
        while sy < ry1 - 2:
            sh_r = min(4, ry1 - 2 - sy)
            sx = rx0 + 3 + (row_i % 2) * 3
            while sx < rx1 - 6:
                rv = grnd.random()
                col = pal['hl'] if rv < 0.24 else (pal['l'] if rv < 0.72 else pal['b'])
                sd.rounded_rectangle([sx, sy, sx + 5, sy + sh_r], radius=1, fill=rgba(col), outline=rgba(pal['d']))
                if grnd.random() < 0.14:
                    sd.point((sx + 2, sy + 1), fill=rgba(IVY['l']))
                sx += 6
            sy += 4
            row_i += 1
        # Golden ridge beam with upturned Palico/woodland finials + central gleaming brass acorn crest!
        sd.rectangle([rx0 + 5, ridge_y - 2, rx1 - 5, ridge_y + 1], fill=rgba(GOLD['b']), outline=rgba(GOLD['o']))
        sd.polygon([(rx0 + 5, ridge_y), (rx0 - 3, ridge_y - 6), (rx0 + 9, ridge_y - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))
        sd.polygon([(rx1 - 5, ridge_y), (rx1 + 3, ridge_y - 6), (rx1 - 9, ridge_y - 2)], fill=rgba(GOLD['l']), outline=rgba(GOLD['o']))
        sd.line([(mx, ridge_y - 8), (mx, ridge_y - 2)], fill=rgba(GOLD['hl']), width=2)
        sd.ellipse([mx - 2, ridge_y - 10, mx + 2, ridge_y - 6], fill=rgba(GOLD['hl']), outline=rgba(OUTL))

        # 4. Lush Moss Pads, Ivy Tendrils & Companion Woodland Mushrooms at Pillar Bases!
        for ivx, ivy in ((pl - 6, base_y - 2), (pr + 6, base_y - 2), (pl - 5, beam_y + 6), (pr + 5, beam_y + 6), (mx - 12, ridge_y - 1), (mx + 12, ridge_y - 1)):
            sd.ellipse([ivx - 4, ivy - 2, ivx + 4, ivy + 2], fill=rgba(IVY['b']), outline=rgba(IVY['d']))
            sd.point((ivx - 1, ivy - 1), fill=rgba(IVY['hl']))
        for msx, mcol in ((pl - 11, (196, 56, 46)), (pr + 11, (72, 182, 184))):
            sd.rectangle([msx - 1, base_y - 3, msx + 1, base_y + 2], fill=rgba((232, 222, 196)), outline=rgba(OUTL))
            sd.ellipse([msx - 4, base_y - 7, msx + 4, base_y - 2], fill=rgba(mcol), outline=rgba(OUTL))
            sd.point((msx - 1, base_y - 6), fill=rgba((252, 250, 238)))

        # Shadow on ground (z: 0); waygate arch Y-sorts so travelers walk UNDER the gatehouse!
        sh_im = Image.new('RGBA', base_im.size, (0, 0, 0, 0))
        a_ch = spr.split()[3]
        sh_sil = Image.new('RGBA', spr.size, (12, 24, 18, 92))
        sh_sil.putalpha(a_ch.point(lambda v: int(v * 0.36)))
        _composite_clipped(sh_im, sh_sil, cx - sw // 2 + 3, cy - sh // 2 + 4)
        base_im.alpha_composite(sh_im)
        depth.add_sprite(spr, cx - sw // 2, cy - sh // 2, base_y=cy - sh // 2 + base_y, channel='world', snow=False)

    draw_undercanopy_waygate(ground, 805, 88)
    gd = ImageDraw.Draw(ground, 'RGBA')

    # 9. Trail Spore-Lanterns & Brass Salvage Lanterns
    lanterns = [
        (270, 286, True), (455, 272, True), (300, 442, True), (660, 412, True),
        (878, 412, False), (1020, 294, False), (1245, 282, False), (1252, 448, False),
        (338, 636, False), (534, 620, False), (288, 782, False),
        (1042, 662, True), (1152, 766, True), (768, 566, False),
    ]
    for lx, ly, is_cyan in lanterns:
        gd.ellipse([lx - 3, ly + 1, lx + 4, ly + 4], fill=rgba(GRASS['dd']))
        with depth.capture_region(lx - 6, ly - 20, lx + 8, ly + 5, base_y=ly + 2, snow=False) as (_im, od):
            od.rectangle([lx - 1, ly - 13, lx + 1, ly + 2], fill=rgba(BARK['b']), outline=rgba(OUTL))
            od.line([(lx, ly - 12), (lx, ly + 1)], fill=rgba(BARK['hl']))
            od.arc([lx - 3, ly - 18, lx + 6, ly - 10], 180, 360, fill=rgba(BARK['l']))
            glow = (118, 248, 246) if is_cyan else (254, 232, 146)
            rim = (42, 164, 174) if is_cyan else GOLD['d']
            od.ellipse([lx + 1, ly - 16, lx + 6, ly - 11], fill=rgba(glow), outline=rgba(rim))
            od.point((lx + 3, ly - 14), fill=rgba((255, 255, 246)))

    # 10. Volumetric Giant-Toadstool Clusters, Delicate Ferns & Mossy Boulders
    toadstool_props = [
        (108, 258, 'amanita', 1.05), (316, 224, 'mycena', 0.92), (496, 238, 'chanterelle', 0.92),
        (256, 392, 'mycena', 0.88), (668, 304, 'amanita', 0.90),
        (1440, 654, 'amanita', 1.15), (1412, 682, 'chanterelle', 0.88),
        (542, 762, 'mycena', 0.92), (96, 668, 'amanita', 0.92),
    ]
    for mx, my, mk, ms in toadstool_props:
        draw_giant_toadstool_cluster(ground, mx, my, kind=mk, scale=ms, depth=depth)

    rnd_f = random.Random(818)
    for _ in range(110):
        fx = rnd_f.randint(32, W - 32)
        fy = rnd_f.randint(32, H - 32)
        if not path_mask[fy, fx] and not water_mask[fy, fx] and not bld_excl[fy, fx]:
            if math.hypot(fx - 768, fy - 465) > 112:
                if rnd_f.random() < 0.72:
                    draw_fern(gd, fx, fy, scale=rnd_f.uniform(0.9, 1.35))
                else:
                    draw_mossy_boulder(gd, fx, fy, r=rnd_f.randint(3, 5))

    # 11. Dense, Lush Multi-Layered Surrounding Giant Forest Canopy (Exact Elven Craft!)
    canopy = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    shadow_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh_d = ImageDraw.Draw(shadow_layer)

    # Strict clear-zone mask so NO tree trunk or canopy ever obscures buildings, doors, bridges, or plaza!
    excl_boxes = []
    for (bcx, bcy), (bw, bh), _, _ in UC_BUILDINGS.values():
        excl_boxes.append((bcx - bw // 2 - 22, bcy - bh // 2 - 26, bcx + bw // 2 + 22, bcy + bh // 2 + 28))
    excl_boxes.extend([
        (652, 355, 886, 578),   # Great Kettle Plaza
        (742, 0, 868, 170),     # Northern Waygate & road to Imladris Glade
        (676, 120, 738, 316),   # Curved North Trail bypassing Crossroads Pavilion to the west
        (296, 318, 386, 396),   # NW Spore-Garden
        (1316, 632, 1422, 718), # SE Berry Patch
        (1042, 566, 1102, 628), # Angler's Dock
        (268, 444, 334, 534),   # Bridge 1
        (562, 568, 650, 646),   # Bridge 2
        (924, 588, 1006, 668),  # Bridge 3
        (1196, 238, 1254, 286), # Fish Rack
        (500, 548, 542, 608),   # Waterwheel
        (560, 344, 628, 404),   # NW Mycelin Jam Stall
        (896, 320, 964, 376),   # NE Felyne Skewer Cart
        (654, 554, 720, 610),   # SW Goblin Salvage Stall
        (434, 310, 518, 372),   # NW Glowing Fairy-Ring Clearing
        (860, 278, 946, 330),   # NE Catnip Herb Bed
        (968, 312, 1054, 368),  # NE Picnic Blanket & Cat-Tree
        (488, 750, 676, 828),   # SW Southern Mine Cave & Ore Cart Rails
        (1080, 598, 1126, 628), # Moored Leaf-Skiff
        (1288, 652, 1326, 682), # SE Wheelbarrow
    ])
    for mx, my, _, _ in toadstool_props:
        excl_boxes.append((mx - 26, my - 34, mx + 26, my + 16))

    def tree_clear(tx, ty):
        if tx < 16 or tx > W - 16 or ty < 22 or ty > H - 14:
            return False
        if path_mask[ty, tx] or water_mask[ty, tx]:
            return False
        # Also keep 12px buffer off trails and creek
        for dx, dy in ((-12, 0), (12, 0), (0, -12), (0, 12)):
            nx, ny = max(0, min(W - 1, tx + dx)), max(0, min(H - 1, ty + dy))
            if path_mask[ny, nx] or water_mask[ny, nx]:
                return False
        for x0, y0, x1, y1 in excl_boxes:
            if x0 <= tx <= x1 and y0 <= ty <= y1:
                return False
        return True

    # Lush forest-floor undergrowth: mossy boulders, berry bushes, ferns & woodland wildflowers!
    urg = random.Random(6129)
    blade_cols_u = [th['blade_dark'], th['blade_mid'], th['blade_hi']]
    uc_flowers = [(242, 226, 138), (156, 232, 224), (242, 168, 188), (226, 238, 178)]
    gd_uc = ImageDraw.Draw(ground, 'RGBA')
    for _ in range(70):
        bx = urg.randint(24, W - 24)
        by = urg.randint(36, H - 24)
        if tree_clear(bx, by):
            ps.draw_mossy_boulder(
                ground, bx, by, urg.randint(5, 8), th['stone'], th['moss'],
                blade_cols_u, (14, 28, 22), seed=bx * 17 + by
            )
            excl_boxes.append((bx - 12, by - 12, bx + 12, by + 12))
    for _ in range(260):
        fx = urg.randint(18, W - 18)
        fy = urg.randint(24, H - 18)
        if tree_clear(fx, fy):
            if urg.random() < 0.62:
                ps._draw_fern_clump(gd_uc, fx, fy, blade_cols_u)
            else:
                ps._draw_flower_clump(gd_uc, fx, fy, blade_cols_u, uc_flowers, urg)
    uc_bushes = []
    for _ in range(240):
        bx = urg.randint(22, W - 22)
        by = urg.randint(40, H - 22)
        if not tree_clear(bx, by):
            continue
        if any((bx - ox) ** 2 + (by - oy) ** 2 < 28 ** 2 for ox, oy in uc_bushes):
            continue
        uc_bushes.append((bx, by))
        b_ramp = th['ramps']['moss'][:4] if urg.random() < 0.6 else th['ramps']['oak'][:4]
        ps.draw_organic_bush(
            ground, bx, by, b_ramp, th['out_dark'], th['out_lit'],
            (14, 28, 22), seed=bx * 23 + by, berries=(urg.random() < 0.38)
        )
        if len(uc_bushes) >= 64:
            break

    rnd_t = random.Random(612)
    trees = []
    # Dense organic perimeter forest (north, south, west, east) + lush glade accents!
    for ty in range(26, H - 12, 26):
        for tx in range(22, W - 22, 30):
            jx = tx + rnd_t.randint(-12, 12)
            jy = ty + rnd_t.randint(-10, 10)
            is_border = (jy < 138 or jy > H - 72 or jx < 104 or jx > W - 104)
            prob = 0.88 if is_border else 0.19
            if rnd_t.random() < prob and tree_clear(jx, jy):
                roll = rnd_t.random()
                kind = 'oak' if roll < 0.38 else ('moss' if roll < 0.66 else ('cedar' if roll < 0.84 else ('sunlit' if roll < 0.94 else 'amber')))
                r = rnd_t.randint(15, 22) if is_border else rnd_t.randint(12, 17)
                trees.append((jy, jx, r, kind))

    trees.sort(key=lambda t: t[0])  # Painter's Y-sort for natural overlapping woodland depth!
    for ty, tx, tr, tk in trees:
        draw_forest_tree(ground, canopy, tx, ty, tr, tk, shadow_d=sh_d, theme=th, depth=depth)

    # Composite soft tree shadows under canopy
    ground = Image.alpha_composite(ground, shadow_layer)

    # 12. Save composite base & canopy (+ roofs/snow/skiff on default glade pass)
    ground.save(os.path.join(OUT, f'undercanopy_composite_base{suffix}.png'))
    canopy.save(os.path.join(OUT, f'undercanopy_canopy{suffix}.png'))
    if suffix != '':
        depth.export('undercanopy', OUT, QML_OUT, 'UnderCanopyDepthData.js', variant='sunlit', emit_snow=False)
        print(f'Rebuilt The Under-Canopy [{theme_name}] with {len(trees)} organic trees!')
        return

    roofs = build_undercanopy_roofs(depth=depth)
    roofs.save(os.path.join(OUT, 'undercanopy_roofs.png'))
    depth.export('undercanopy', OUT, QML_OUT, 'UnderCanopyDepthData.js', variant='glade', emit_snow=True, snow_style='village')

    def make_directional_snow(src_img, cap_px=9, fade_px=19, seed=131):
        s_arr = np.asarray(src_img.convert("RGBA"))
        solid = s_arr[:, :, 3] > 140
        top_d = np.zeros((H, W), dtype=np.int16)
        for y in range(H):
            top_d[y] = np.where(solid[y], 1 if y == 0 else np.minimum(top_d[y - 1] + 1, 100), 0)
        n_fine = value_noise(W, H, 10, seed)
        snow = np.zeros((H, W, 4), dtype=np.uint8)
        heavy = solid & (top_d >= 1) & (top_d <= cap_px) & ((top_d <= 5) | (n_fine > 0.30))
        dither = solid & (top_d > cap_px) & (top_d <= fade_px) & (n_fine > (0.35 + (top_d - cap_px) * 0.04))
        snow[dither] = (214, 232, 248, 148)
        snow[heavy] = (242, 248, 255, 222)
        snow[heavy & (top_d >= cap_px - 3)] = (206, 226, 246, 192)
        return Image.fromarray(snow, 'RGBA')

    # Uniform Widgetwick-style 3-tone snowdrifts ground overlay (clean trails, creek, plaza & interiors!)
    sn_noise = 0.65 * value_noise(W, H, 54, seed=83) + 0.35 * value_noise(W, H, 18, seed=97)
    s_arr = np.zeros((H, W, 4), dtype=np.uint8)
    barr = np.asarray(ground)
    r_c = barr[:, :, 0].astype(np.int16)
    g_c = barr[:, :, 1].astype(np.int16)
    b_c = barr[:, :, 2].astype(np.int16)
    is_grass = (g_c > r_c + 8) & (g_c > b_c + 6) & (g_c > 44)
    open_grass = is_grass & (~water_mask) & (~bld_excl) & (~path_mask)
    s_arr[open_grass] = (224, 236, 248, 215)
    s_arr[open_grass & (sn_noise > 0.56)] = (242, 248, 255, 228)
    s_arr[open_grass & (sn_noise < 0.36)] = (194, 214, 236, 205)
    # Feathered warm melt ring around the Great Kettle fire (768, 458)
    yy_s, xx_s = np.ogrid[:H, :W]
    dist_k = np.sqrt((xx_s - 768.0) ** 2 + (yy_s - 458.0) ** 2) + (sn_noise - 0.5) * 14.0
    melt_t = np.clip((dist_k - 36.0) / 24.0, 0.0, 1.0)
    s_arr[:, :, 3] = (s_arr[:, :, 3].astype(np.float32) * melt_t).astype(np.uint8)
    snow_g = Image.fromarray(s_arr, 'RGBA')
    snow_g.save(os.path.join(OUT, 'undercanopy_snow_ground.png'))
    save_snow_trail_mask(snow_g, os.path.join(OUT, 'undercanopy_snow_trail_mask.png'), thresh=160, exclude_rects=[
        (296, 318, 386, 396), (1316, 632, 1422, 718),
        (268, 444, 334, 534), (562, 568, 650, 646), (924, 588, 1006, 668),
    ])
    make_directional_snow(roofs, cap_px=8, fade_px=18, seed=131).save(os.path.join(OUT, 'undercanopy_snow_roofs.png'))
    make_directional_snow(canopy, cap_px=7, fade_px=16, seed=149).save(os.path.join(OUT, 'undercanopy_snow_canopy.png'))

    print(f'Rebuilt The Under-Canopy with {len(trees)} volumetric trees, 14 hand-textured buildings & roofs!')
    build_undercanopy_leaf_skiff_sheet()


def build_undercanopy_leaf_skiff_sheet():
    """Generate 96x96 (3x4 of 32x24) animated Carved Leaf-Skiff sprite sheet with real Barley sprite seated inside!"""
    sheet = Image.new('RGBA', (96, 96), (0, 0, 0, 0))
    char_path = os.path.join(OUT, 'felyne_barley.png')
    char_sheet = Image.open(char_path).convert('RGBA') if os.path.exists(char_path) else None

    for row in range(4):
        for col in range(3):
            fr = Image.new('RGBA', (32, 24), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fr)
            bob = 1 if col == 1 else 0
            rip_dx = (col - 1)
            fd.arc([2 + rip_dx, 15 + bob, 29 + rip_dx, 22 + bob], 0, 180, fill=rgba((172, 242, 244), 210), width=1)
            # Back inner rim of the carved giant-leaf skiff
            fd.rectangle([6, 12 + bob, 25, 16 + bob], fill=rgba((32, 82, 42)), outline=rgba(OUTL))
            fd.line([(7, 13 + bob), (24, 13 + bob)], fill=rgba((96, 174, 84)))

            # Composite real Felyne Angler sprite (Barley) seated cleanly inside the leaf-skiff!
            if row > 0 and char_sheet is not None:
                c_row = 1 if row == 1 else (2 if row == 2 else 0)
                bust = char_sheet.crop((16, c_row * 20, 32, c_row * 20 + 15))
                fr.alpha_composite(bust, (8, 0 + bob))
                fd = ImageDraw.Draw(fr)

            # Front 3/4 shaded Emerald Giant-Leaf Skiff Hull overlapping Barley's waist!
            hull_poly = [(2, 13 + bob), (29, 13 + bob), (25, 19 + bob), (6, 19 + bob)]
            fd.polygon(hull_poly, fill=rgba((62, 144, 62)), outline=rgba(OUTL))
            fd.line([(4, 14 + bob), (27, 14 + bob)], fill=rgba((136, 206, 108)))
            fd.line([(5, 16 + bob), (26, 16 + bob)], fill=rgba((48, 118, 52)))
            fd.line([(6, 18 + bob), (25, 18 + bob)], fill=rgba((30, 82, 38)))
            # Diagonal leaf-vein highlights along the hull
            for vx in (9, 15, 21):
                fd.line([(vx, 14 + bob), (vx + 2, 18 + bob)], fill=rgba((118, 190, 94)))

            # Crisp 3px outlined sweeping wooden paddle (rows 1 & 2) or Barley's fishing rod + bobber (row 3)
            if row in (1, 2):
                oar_dx = (col - 1) * 3 * (-1 if row == 1 else 1)
                ox0, oy0 = 16, 13 + bob
                ox1, oy1 = 16 + oar_dx, 21 + bob
                fd.line([(ox0, oy0), (ox1, oy1)], fill=rgba(OUTL), width=3)
                fd.line([(ox0, oy0), (ox1, oy1)], fill=rgba(TIMBER['hl']), width=1)
            elif row == 3:
                tip_y = 6 + (1 if col == 1 else (0 if col == 0 else -1))
                fd.line([(18, 12 + bob), (28, tip_y)], fill=rgba(OUTL), width=3)
                fd.line([(18, 12 + bob), (28, tip_y)], fill=rgba(TIMBER['hl']), width=1)
                fd.line([(28, tip_y), (28, 19 + bob)], fill=rgba((224, 246, 255)), width=1)
                fd.rectangle([27, 19 + bob, 29, 21 + bob], fill=rgba((232, 62, 54)), outline=rgba(OUTL))

            sheet.paste(fr, (col * 32, row * 24))
    sheet.save(os.path.join(OUT, 'undercanopy_leaf_skiff.png'))
    print('Saved animated undercanopy_leaf_skiff.png (96x96) with Barley!')


if __name__ == '__main__':
    build_undercanopy_world('glade', '')
    build_undercanopy_world('sunlit', '_sunlit')
