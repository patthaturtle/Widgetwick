"""Duskhollow Village - Full Widgetwick-Quality Hand-Textured World Art Pipeline (1536x864).

Crafted using the exact pixel-art & interior asset pipeline of Widgetwick
(build_world_art.py):
- 5-band 4x4 Bayer-dithered alpine meadow turf with V-shaped grass tufts & moon-clover
- Clean, organic blurred/eroded packed-slate roads with dark north rim & south grass lip
  (every single building — including the entire southern residential row — has a clean
  connected entrance road and ZERO roads intersect any building!)
- True 3/4-view thick-walled log & ashlar-stone open-roof buildings (BACK=20, SIDE=8,
  FRONT=10) with staggered floor planks, nail dots, interior ambient occlusion,
  cylindrical log courses, circular birch end-grain corner posts, and ground drop shadows
- Real OpenGameArt Baseline Indoor RPG sprites (oga_prop: armor stand, wall weapons,
  crimson/emerald rugs, bookshelves, knotwork & round tables, chairs, red beds, torches)
  paired with outlined, drop-shadowed custom alpine craft equipment
- Organic worn-earth & split-rail fenced outdoor workyards (Tanning Yard, Timber Yard,
  Botanical Herb Garden, Highland Ram Pen) — ZERO flat grey placeholder boxes!
- Volumetric notched-bough Silver-Pine & Dark-Spruce canopy layer

Outputs (app/assets):
  duskhollow_composite_base.png
  duskhollow_canopy.png
  duskhollow_roofs.png
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import pixel_style as ps
import prop_style as dps
import craftpix_assets as ca
from depth_layers import DepthBank, OffsetDraw, save_snow_trail_mask

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "app", "assets")
QML_OUT = os.path.join(ROOT, "desktop_widget")
W, H = 1536, 864
random.seed(88)

DUSK_THEMES = {
    "glade": {
        "grass_ramp": np.array([
            [18, 36, 38], [26, 48, 46], [36, 64, 54],
            [48, 82, 62], [66, 102, 70], [88, 122, 82],
        ], dtype=np.uint8),
        "blade_dark": (22, 44, 42),
        "blade_mid": (44, 76, 58),
        "blade_hi": (78, 114, 76),
        "path": dict(rim=(44, 50, 60), d=(66, 74, 86), b=(90, 98, 110), l=(114, 122, 134), ll=(142, 150, 162)),
        "water": dict(
            abyss=(12, 28, 48), deep=(18, 44, 70), mid=(28, 66, 94),
            shallow=(44, 88, 104), shelf=(56, 98, 96),
            sky_lo=(58, 106, 134), sky_hi=(90, 140, 164), sky_peak=(132, 178, 198),
            foam=(186, 218, 232), bank_mud=(38, 36, 38), bank_wet=(24, 42, 42), back_refl=(10, 22, 36),
        ),
        "pine": [(10, 24, 34), (18, 42, 52), (30, 64, 72), (52, 92, 98), (88, 128, 134)],
        "spruce": [(12, 28, 30), (22, 48, 46), (36, 72, 62), (58, 100, 82), (92, 134, 106)],
        "stone": dict(o=(20, 24, 34), dd=(44, 50, 64), d=(68, 76, 92), b=(96, 104, 118), l=(126, 134, 146), hl=(158, 166, 176)),
        "moss": [(32, 62, 48), (54, 92, 62), (86, 124, 78)],
        "forest_vignette": 0.34,
        "out_dark": (10, 18, 26),
        "out_lit": (24, 44, 52),
    },
    "sunlit": {
        "grass_ramp": np.array([
            [34, 58, 42], [48, 76, 48], [66, 98, 56],
            [88, 122, 64], [116, 148, 76], [148, 174, 88],
        ], dtype=np.uint8),
        "blade_dark": (42, 68, 46),
        "blade_mid": (78, 112, 62),
        "blade_hi": (132, 160, 84),
        "path": dict(rim=(70, 66, 66), d=(98, 94, 92), b=(128, 124, 120), l=(152, 146, 140), ll=(180, 174, 164)),
        "water": dict(
            abyss=(14, 44, 72), deep=(22, 66, 100), mid=(36, 96, 128),
            shallow=(56, 122, 134), shelf=(72, 134, 122),
            sky_lo=(84, 140, 164), sky_hi=(128, 178, 194), sky_peak=(178, 216, 224),
            foam=(224, 244, 246), bank_mud=(58, 48, 40), bank_wet=(42, 62, 48), back_refl=(14, 34, 52),
        ),
        "pine": [(18, 34, 38), (30, 56, 56), (48, 84, 78), (80, 116, 102), (126, 158, 138)],
        "spruce": [(20, 38, 32), (34, 64, 48), (56, 94, 66), (88, 128, 84), (132, 166, 108)],
        "stone": dict(o=(30, 28, 34), dd=(62, 60, 66), d=(92, 88, 94), b=(122, 116, 120), l=(152, 146, 148), hl=(184, 176, 174)),
        "moss": [(52, 84, 50), (84, 122, 64), (128, 160, 82)],
        "forest_vignette": 0.20,
        "out_dark": (16, 26, 30),
        "out_lit": (42, 62, 58),
    },
}

# --------------------------------------------------------------------------
# Hue-Shifted Alpine Nocturnal Palette (cool shadows / warm wood & hearthlight)
# --------------------------------------------------------------------------
GRASS = dict(dd=(20, 44, 42), d=(28, 60, 52), b=(38, 76, 62), l=(52, 94, 72), ll=(74, 118, 86))
PATH = dict(rim=(52, 58, 68), d=(76, 84, 96), b=(102, 110, 122), l=(126, 134, 146), ll=(154, 162, 174))
EARTH = dict(rim=(48, 38, 30), d=(68, 52, 40), b=(88, 68, 52), l=(108, 86, 64))
WATER = dict(deep=(12, 42, 70), b=(20, 64, 96), l=(38, 96, 128), ll=(92, 156, 182), foam=(216, 238, 248))
SLATE = dict(o=(24, 26, 36), mortar=(48, 54, 70), d=(68, 76, 94), b=(94, 104, 124), l=(124, 134, 152), hl=(156, 166, 184))
# Deep smoked alpine cedar logs (cohesive with Widgetwick's 3D log shading, cooled slightly for Duskhollow)
LOG = dict(o=(30, 18, 24), d=(58, 34, 34), b=(84, 50, 42), l=(114, 70, 54), hl=(146, 96, 70))
END = dict(o=(58, 34, 26), d=(150, 102, 66), b=(194, 146, 98), l=(226, 186, 136))
WOOD = dict(o=(34, 20, 22), dd=(60, 36, 30), d=(86, 52, 38), b=(118, 74, 52), l=(152, 102, 70), hl=(188, 138, 96))
FLOOR = [(142, 90, 58), (150, 96, 62), (134, 84, 54), (156, 104, 68)]
FLOOR_HL = (176, 122, 80)
FLOOR_SEAM = (88, 52, 36)
PINE = [(12, 30, 38), (22, 50, 58), (36, 74, 82), (62, 106, 112), (104, 146, 152)]
SPRUCE = [(14, 38, 34), (24, 60, 48), (38, 86, 64), (62, 116, 82), (96, 148, 104)]
LEAF = [(22, 62, 48), (34, 88, 56), (52, 116, 64), (82, 146, 78), (126, 182, 104)]
PINE_OUT = (10, 20, 28)
TRUNK = [(44, 26, 24), (72, 44, 34), (102, 66, 48)]
ROOF_SLATE = [(32, 42, 62), (48, 62, 88), (68, 86, 118), (96, 118, 150)]
OUTL = (28, 20, 28)

BACK, SIDE, FRONT = 20, 8, 10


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
    ring = dilate(a)
    ring_np = (np.asarray(ring) > 0) & (np.asarray(a) == 0)
    arr = np.asarray(img).copy()
    arr[ring_np] = rgba(color)
    return Image.fromarray(arr)


def spr(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def paste_with_shadow(base, sprite, x, y, off=(2, 2), strength=0.64):
    """Exact Widgetwick technique: darken pixels beneath sprite's offset silhouette, then composite."""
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


def oga_prop(name):
    """Loads a crisp 16x16-scale interior prop from the OpenGameArt Baseline Indoor RPG Tileset
    (exact same real asset sheet used by Widgetwick in build_world_art.py)."""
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
    t = y / float(H)
    return 496 + 34 * math.sin(t * math.pi * 2.1 + 0.2) - 16 * math.cos(t * math.pi * 1.2)


# --------------------------------------------------------------------------
# Widgetwick-Grade 3/4-View Thick-Walled Building Shells (Log & Ashlar Stone)
# --------------------------------------------------------------------------
def log_rows(d, x0, y0, x1, y1, log_h=5, lit=True):
    y = y0
    row_i = 0
    while y < y1:
        hh = min(log_h, y1 - y)
        d.rectangle([x0, y, x1, y + hh - 1], fill=rgba(LOG["b"]))
        d.line([(x0, y), (x1, y)], fill=rgba(LOG["hl"] if lit else LOG["l"]))
        if hh > 2:
            d.line([(x0, y + 1), (x1, y + 1)], fill=rgba(LOG["l"]))
        if hh > 3:
            d.line([(x0, y + hh - 2), (x1, y + hh - 2)], fill=rgba(LOG["d"]))
        d.line([(x0, y + hh - 1), (x1, y + hh - 1)], fill=rgba(LOG["o"]))
        splice_off = 14 + (row_i * 19 + y * 3) % 23
        for jx in range(x0 + splice_off, x1 - 5, 31):
            d.line([(jx, y + 1), (jx, y + hh - 1)], fill=rgba(LOG["o"]))
            if jx + 1 < x1:
                d.line([(jx + 1, y + 1), (jx + 1, y + hh - 2)], fill=rgba(LOG["d"]))
        for kx in range(x0 + 6 + (y * 7) % 13, x1 - 4, 17):
            d.point((kx, y + min(2, hh - 1)), fill=rgba(LOG["d"]))
        y += log_h
        row_i += 1


def end_grain(d, cx, cy, r=4):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(LOG["d"]), outline=rgba(LOG["o"]))
    if r >= 3:
        d.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], fill=rgba(END["d"]))
        d.ellipse([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2], fill=rgba(END["b"]))
        d.point((cx - 1, cy - 1), fill=rgba(END["l"]))
        d.point((cx, cy), fill=rgba(END["o"]))
    else:
        d.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], fill=rgba(END["b"]))
        d.point((cx, cy), fill=rgba(END["d"]))


def ashlar_rows(d, x0, y0, x1, y1, row_h=5, block_w=12, seed=7):
    rnd = random.Random(seed)
    tones = (SLATE["d"], SLATE["b"], SLATE["b"], SLATE["l"])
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
                    d.line([(bx0, y), (bx1, y)], fill=rgba(SLATE["hl"] if c == SLATE["l"] else SLATE["l"]))
                d.line([(bx0, y + hh - 1), (bx1, y + hh - 1)], fill=rgba(SLATE["mortar"]))
                if bx1 < x1:
                    d.line([(bx1, y), (bx1, y + hh - 1)], fill=rgba(SLATE["mortar"]))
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


def build_cabin_sprite(w, h, door_x=None, door_w=24, stone_walls=False, stone_floor=False, indigo_floor=False, seed=1):
    """True Widgetwick-grade 3/4-view open-roof building sprite (staggered planks/flags + AO + 3D logs/stone + corner posts)."""
    if door_x is None:
        door_x = w // 2 - door_w // 2
    im, d = spr(w, h)

    # 1. Floor
    if indigo_floor:
        d.rectangle([SIDE, BACK, w - SIDE - 1, h - FRONT - 1], fill=rgba((34, 42, 68)))
        for fy in range(BACK, h - FRONT, 10):
            for fx in range(SIDE, w - SIDE, 14):
                off = 7 if ((fy // 10) % 2) else 0
                rx0, rx1 = max(SIDE, fx + off - 7), min(w - SIDE - 1, fx + off + 6)
                if rx1 > rx0:
                    tone = (40, 50, 78) if ((fx + fy) % 3 == 0) else (32, 40, 64)
                    d.rectangle([rx0, fy, rx1, min(h - FRONT - 1, fy + 9)], fill=rgba(tone), outline=rgba((24, 30, 50)))
                    d.line([(rx0 + 1, fy + 1), (rx1 - 1, fy + 1)], fill=rgba((52, 64, 96)))
    elif stone_floor:
        rnd = random.Random(seed * 17 + w)
        d.rectangle([SIDE, BACK, w - SIDE - 1, h - FRONT - 1], fill=rgba(SLATE["d"]))
        tones = ((78, 84, 98), (88, 94, 108), (72, 78, 92), (96, 102, 116))
        for fy in range(BACK, h - FRONT, 9):
            off = 6 if ((fy // 9) % 2) else 0
            for fx in range(SIDE - off, w - SIDE, 13):
                rx0, rx1 = max(SIDE, fx), min(w - SIDE - 1, fx + 12)
                ry1 = min(h - FRONT - 1, fy + 8)
                if rx1 > rx0:
                    t = rnd.choice(tones)
                    d.rectangle([rx0, fy, rx1, ry1], fill=rgba(t), outline=rgba(SLATE["mortar"]))
                    d.line([(rx0 + 1, fy + 1), (rx1 - 1, fy + 1)], fill=rgba(shade(t, 1.15)))
    else:
        draw_staggered_plank_floor(d, SIDE, BACK, w - SIDE, h - FRONT, seed=seed * 31 + w * 7 + h)

    # 2. Real Interior Ambient Occlusion (exact Widgetwick technique!)
    arr = np.asarray(im).copy()
    arr[BACK:min(h - FRONT, BACK + 4), SIDE:w - SIDE, :3] = (
        arr[BACK:min(h - FRONT, BACK + 4), SIDE:w - SIDE, :3] * 0.72
    ).astype(np.uint8)
    arr[BACK:h - FRONT, SIDE:min(w - SIDE, SIDE + 3), :3] = (
        arr[BACK:h - FRONT, SIDE:min(w - SIDE, SIDE + 3), :3] * 0.80
    ).astype(np.uint8)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)

    # 3. Walls (either 3D smoked-cedar logs OR weathered ashlar stone masonry)
    if stone_walls:
        # Back wall cap + ashlar face
        d.rectangle([0, 0, w - 1, 3], fill=rgba(SLATE["hl"]), outline=rgba(SLATE["o"]))
        ashlar_rows(d, 0, 4, w - 1, BACK, row_h=5, block_w=12, seed=seed)
        d.line([(0, BACK - 1), (w - 1, BACK - 1)], fill=rgba(SLATE["o"]))
        # Side stone walls
        for x0 in (0, w - SIDE):
            ashlar_rows(d, x0, 0, x0 + SIDE - 1, h - 1, row_h=7, block_w=SIDE, seed=seed + x0)
            d.line([(x0, 0), (x0, h - 1)], fill=rgba(SLATE["o"]))
            d.line([(x0 + SIDE - 1, 0), (x0 + SIDE - 1, h - 1)], fill=rgba(SLATE["o"]))
            d.line([(x0 + 1, 0), (x0 + 1, h - 1)], fill=rgba(SLATE["hl"]))
        # Front stone wall segments
        for x0, x1 in ((0, door_x - 1), (door_x + door_w, w - 1)):
            d.rectangle([x0, h - FRONT, x1, h - FRONT + 2], fill=rgba(SLATE["hl"]), outline=rgba(SLATE["o"]))
            ashlar_rows(d, x0, h - FRONT + 3, x1, h - 1, row_h=4, block_w=10, seed=seed + 9)
            d.line([(x0, h - 1), (x1, h - 1)], fill=rgba(SLATE["o"]))
        # Corner granite quoins
        for qx, qy in ((0, 0), (w - 8, 0), (0, h - 10), (w - 8, h - 10)):
            d.rectangle([qx, qy, qx + 7, qy + 7], fill=rgba(SLATE["l"]), outline=rgba(SLATE["o"]))
            d.line([(qx + 1, qy + 1), (qx + 6, qy + 1)], fill=rgba(SLATE["hl"]))
    else:
        # Back wall cap + cylindrical stacked logs
        d.rectangle([0, 0, w - 1, 2], fill=rgba(LOG["hl"]))
        d.line([(0, 3), (w - 1, 3)], fill=rgba(LOG["o"]))
        log_rows(d, 0, 4, w - 1, BACK, log_h=4)
        # Side stacked timber walls
        for x0 in (0, w - SIDE):
            d.rectangle([x0, 0, x0 + SIDE - 1, h - 1], fill=rgba(LOG["b"]))
            d.line([(x0 + 1, 0), (x0 + 1, h - 1)], fill=rgba(LOG["hl"]))
            d.line([(x0 + 2, 0), (x0 + 2, h - 1)], fill=rgba(LOG["l"]))
            d.line([(x0 + SIDE - 2, 0), (x0 + SIDE - 2, h - 1)], fill=rgba(LOG["d"]))
            d.line([(x0, 0), (x0, h - 1)], fill=rgba(LOG["o"]))
            d.line([(x0 + SIDE - 1, 0), (x0 + SIDE - 1, h - 1)], fill=rgba(LOG["o"]))
        # Front wall segments with doorway opening
        for x0, x1 in ((0, door_x - 1), (door_x + door_w, w - 1)):
            d.rectangle([x0, h - FRONT, x1, h - FRONT + 2], fill=rgba(LOG["hl"]))
            d.line([(x0, h - FRONT + 3), (x1, h - FRONT + 3)], fill=rgba(LOG["o"]))
            log_rows(d, x0, h - FRONT + 4, x1, h, log_h=3)

    # 4. Open doorway threshold (continuing planks or flagstones + heavy timber jambs)
    if stone_floor or indigo_floor:
        d.rectangle([door_x + 2, h - FRONT, door_x + door_w - 3, h - 1], fill=rgba(SLATE["b"]), outline=rgba(SLATE["o"]))
        d.line([(door_x + 3, h - FRONT + 1), (door_x + door_w - 4, h - FRONT + 1)], fill=rgba(SLATE["hl"]))
    else:
        for ty in range(h - FRONT, h, 5):
            th = min(5, h - ty)
            d.rectangle([door_x + 2, ty, door_x + door_w - 3, ty + th - 1], fill=rgba(FLOOR[0]))
            d.line([(door_x + 2, ty), (door_x + door_w - 3, ty)], fill=rgba(FLOOR_HL))
            d.line([(door_x + 2, ty + th - 1), (door_x + door_w - 3, ty + th - 1)], fill=rgba(FLOOR_SEAM))
    for jx in (door_x, door_x + door_w - 3):
        d.rectangle([jx, h - FRONT - 1, jx + 2, h - 1], fill=rgba(LOG["l"]), outline=rgba(LOG["o"]))

    # 5. Corner birch end-grain posts on log buildings
    if not stone_walls:
        for cx, cy in ((4, 4), (w - 5, 4), (4, h - 6), (w - 5, h - 6)):
            end_grain(d, cx, cy)

    return im


# --------------------------------------------------------------------------
# Crisp Outlined Widgetwick-Grade Furniture & Workplace Prop Sprites
# --------------------------------------------------------------------------
def spr_bed(quilt, w=18, h=26):
    im, d = spr(w, h)
    q_d, q_b, q_l = shade(quilt, 0.72), quilt, shade(quilt, 1.24)
    d.rectangle([0, 0, w - 1, 5], fill=rgba(WOOD["b"]))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD["hl"]))
    d.line([(0, 5), (w - 1, 5)], fill=rgba(WOOD["d"]))
    d.point((2, 2), fill=rgba(WOOD["hl"]))
    d.point((w - 3, 2), fill=rgba(WOOD["hl"]))
    d.rectangle([1, 6, w - 2, h - 3], fill=rgba((226, 220, 212)))
    d.rectangle([3, 7, w - 4, 11], fill=rgba((246, 242, 234)))
    d.line([(3, 11), (w - 4, 11)], fill=rgba((194, 186, 180)))
    d.rectangle([1, 12, w - 2, h - 3], fill=rgba(q_b))
    d.rectangle([1, 12, w - 2, 13], fill=rgba((238, 232, 222)))
    d.line([(1, 14), (w - 2, 14)], fill=rgba(q_l))
    d.line([(w - 3, 15), (w - 3, h - 4)], fill=rgba(q_d))
    for yy in range(17, h - 4, 4):
        for xx in range(4, w - 4, 4):
            d.point((xx, yy), fill=rgba(q_d))
    d.rectangle([0, h - 2, w - 1, h - 1], fill=rgba(WOOD["d"]))
    return add_outline(im)


def spr_wardrobe(w=22, h=24):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(WOOD["b"]))
    d.rectangle([0, 0, w - 1, 3], fill=rgba(WOOD["l"]))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD["hl"]))
    d.line([(0, 4), (w - 1, 4)], fill=rgba(WOOD["d"]))
    half = w // 2
    for x0, x1 in ((2, half - 1), (half + 1, w - 3)):
        d.rectangle([x0, 6, x1, h - 4], fill=rgba(WOOD["b"]), outline=rgba(WOOD["d"]))
        d.line([(x0 + 1, 7), (x0 + 1, h - 5)], fill=rgba(WOOD["l"]))
    d.rectangle([half - 2, h // 2, half - 1, h // 2 + 1], fill=rgba((240, 200, 90)))
    d.rectangle([half + 1, h // 2, half + 2, h // 2 + 1], fill=rgba((240, 200, 90)))
    d.rectangle([0, h - 2, w - 1, h - 1], fill=rgba(WOOD["d"]))
    return add_outline(im)


def spr_rug(w, h, base, border, oval=False):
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
        d.polygon([(cx, cy - 4), (cx + 6, cy), (cx, cy + 4), (cx - 6, cy)], fill=rgba(border))
        d.polygon([(cx, cy - 2), (cx + 3, cy), (cx, cy + 2), (cx - 3, cy)], fill=rgba(base))
        for x in range(1, w - 1, 2):
            d.point((x, 0), fill=rgba((232, 218, 184)))
            d.point((x, h - 1), fill=rgba((232, 218, 184)))
    return im


def spr_hearth(w=20, h=22):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(SLATE["b"]))
    for yy in range(0, h, 4):
        d.line([(0, yy), (w - 1, yy)], fill=rgba(SLATE["d"]))
        off = 0 if (yy // 4) % 2 == 0 else 3
        for xx in range(off, w, 6):
            d.line([(xx, yy), (xx, yy + 3)], fill=rgba(SLATE["d"]))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(SLATE["hl"]))
    d.rectangle([4, 8, w - 5, h - 3], fill=rgba((36, 22, 24)))
    d.rectangle([5, 12, w - 6, h - 3], fill=rgba((234, 102, 32)))
    d.rectangle([6, 14, w - 7, h - 3], fill=rgba((254, 188, 68)))
    d.point((w // 2, 15), fill=rgba((255, 246, 196)))
    d.line([(5, h - 3), (w - 6, h - 3)], fill=rgba((96, 52, 34)))
    return add_outline(im)


def spr_table(w, h, items=()):
    im, d = spr(w, h + 5)
    grain_hi = shade(WOOD["l"], 1.09)
    grain_mid = shade(WOOD["l"], 0.90)
    iron_d = (38, 42, 52)
    iron_l = (74, 82, 96)

    # Tabletop surface with subtle directional bevels
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(WOOD["l"]))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD["hl"]))
    d.line([(0, 1), (0, h - 1)], fill=rgba(WOOD["b"]))
    d.line([(w - 1, 1), (w - 1, h - 1)], fill=rgba(WOOD["d"]))
    d.line([(1, h - 1), (w - 2, h - 1)], fill=rgba(WOOD["d"]))

    # Wood-plank seams, bevel highlights, staggered plank joints & subtle grain streaks
    for pi, yy in enumerate(range(3, h - 1, 4)):
        d.line([(1, yy), (w - 2, yy)], fill=rgba(WOOD["b"]))
        if yy + 1 < h - 1:
            d.line([(1, yy + 1), (w - 2, yy + 1)], fill=rgba(grain_hi))
        # Subtle staggered plank cross-joint on wider tables
        if w >= 20:
            jx = ((pi * 17 + 11) % max(8, w - 10)) + 5
            d.line([(jx, max(1, yy - 2)), (jx, yy - 1)], fill=rgba(WOOD["d"]))
    for yy in range(1, h - 1):
        if yy % 4 == 0:
            continue
        for xx in range(2, w - 2):
            hv = (xx * 13 + yy * 29 + (yy // 4) * 7) % 19
            if hv == 0:
                d.point((xx, yy), fill=rgba(grain_mid))
                if xx + 1 < w - 2:
                    d.point((xx + 1, yy), fill=rgba(grain_mid))
            elif hv == 5 and (yy % 4 == 1):
                d.point((xx, yy), fill=rgba(grain_hi))

    # Dark wrought-iron corner brackets with subtle rivets
    if w >= 12 and h >= 6:
        for bx, by, sx_d, sy_d in ((0, 0, 1, 1), (w - 1, 0, -1, 1), (0, h - 1, 1, -1), (w - 1, h - 1, -1, -1)):
            d.point((bx, by), fill=rgba(iron_d))
            d.point((bx + sx_d, by), fill=rgba(iron_d))
            d.point((bx, by + sy_d), fill=rgba(iron_d))
            d.point((bx + sx_d, by + sy_d), fill=rgba(iron_l))

    # Front apron with underside shadow lip, corner bracket caps & chamfered legs
    d.rectangle([0, h, w - 1, h + 2], fill=rgba(WOOD["d"]))
    d.line([(0, h), (w - 1, h)], fill=rgba(WOOD["dd"]))
    if w >= 12:
        d.line([(0, h), (0, h + 1)], fill=rgba(iron_d))
        d.line([(w - 1, h), (w - 1, h + 1)], fill=rgba(iron_d))
    d.rectangle([1, h + 3, 2, h + 4], fill=rgba(WOOD["dd"]))
    d.point((2, h + 4), fill=rgba(WOOD["o"]))
    d.rectangle([w - 3, h + 3, w - 2, h + 4], fill=rgba(WOOD["dd"]))
    d.point((w - 2, h + 4), fill=rgba(WOOD["o"]))

    for kind, x, y in items:
        if kind == "bread":
            # Grounded scored golden loaf with dark crust rim & contact shadow
            d.line([(x + 1, y + 5), (x + 7, y + 5)], fill=rgba(WOOD["dd"]))
            d.rectangle([x + 1, y, x + 6, y + 4], fill=rgba((182, 114, 48)))
            d.rectangle([x, y + 1, x + 7, y + 3], fill=rgba((182, 114, 48)))
            d.line([(x + 1, y), (x + 6, y)], fill=rgba((126, 70, 34)))
            d.line([(x, y + 4), (x + 7, y + 4)], fill=rgba((108, 56, 28)))
            d.rectangle([x + 1, y + 1, x + 6, y + 2], fill=rgba((224, 158, 76)))
            d.line([(x + 2, y + 1), (x + 5, y + 1)], fill=rgba((248, 212, 136)))
            # Diagonal artisan crust scores
            d.point((x + 3, y + 2), fill=rgba((136, 76, 36)))
            d.point((x + 5, y + 2), fill=rgba((136, 76, 36)))
        elif kind == "mug":
            d.rectangle([x, y, x + 3, y + 4], fill=rgba((214, 210, 200)))
            d.line([(x, y), (x + 3, y)], fill=rgba((146, 98, 62)))
            d.point((x + 4, y + 2), fill=rgba((214, 210, 200)))
        elif kind == "candle":
            # Brass dish saucer, shaded wax pillar with drip & 3-tone flame
            d.line([(x - 1 if x > 0 else x, y + 5), (x + 2, y + 5)], fill=rgba((86, 66, 36)))
            d.line([(x, y + 5), (x + 1, y + 5)], fill=rgba((148, 116, 62)))
            d.rectangle([x, y + 2, x + 1, y + 4], fill=rgba((244, 236, 218)))
            d.line([(x + 1, y + 3), (x + 1, y + 4)], fill=rgba((198, 188, 166)))
            d.point((x, y + 3), fill=rgba((255, 250, 238)))
            d.point((x, y + 1), fill=rgba((244, 146, 42)))
            d.point((x + 1, y + 1), fill=rgba((255, 214, 88)))
            d.point((x, y), fill=rgba((255, 248, 206)))
        elif kind == "lantern":
            d.rectangle([x, y, x + 3, y + 4], fill=rgba((255, 214, 100)))
            d.point((x + 1, y + 1), fill=rgba((255, 250, 210)))
            d.line([(x, y - 1), (x + 3, y - 1)], fill=rgba(WOOD["o"]))
        elif kind == "scroll":
            # Rolled parchment ends, shaded sheet, ink script & crimson wax seal
            d.line([(x + 1, y + 6), (x + 8, y + 6)], fill=rgba(WOOD["dd"]))
            d.rectangle([x + 1, y, x + 8, y + 5], fill=rgba((242, 232, 202)))
            d.line([(x + 1, y), (x + 8, y)], fill=rgba((252, 244, 222)))
            d.line([(x + 1, y + 5), (x + 8, y + 5)], fill=rgba((194, 174, 138)))
            # Left & right rolled parchment cylinders
            d.rectangle([x, y, x, y + 5], fill=rgba((182, 152, 112)))
            d.point((x, y), fill=rgba((214, 188, 148)))
            d.point((x, y + 5), fill=rgba((132, 102, 70)))
            d.rectangle([x + 9, y, x + 9, y + 5], fill=rgba((158, 128, 92)))
            d.point((x + 9, y), fill=rgba((194, 166, 124)))
            d.point((x + 9, y + 5), fill=rgba((118, 88, 60)))
            # Ink lines & tiny crimson wax seal
            d.line([(x + 2, y + 2), (x + 6, y + 2)], fill=rgba((104, 84, 72)))
            d.line([(x + 2, y + 4), (x + 5, y + 4)], fill=rgba((118, 98, 86)))
            d.point((x + 7, y + 4), fill=rgba((164, 48, 52)))
            d.point((x + 7, y + 3), fill=rgba((212, 82, 82)))
        elif kind == "potion":
            # Flared glass flask with cork, deep base, glowing cyan liquid & specular glint
            d.line([(x, y + 5), (x + 3, y + 5)], fill=rgba((32, 114, 142)))
            d.rectangle([x, y + 2, x + 3, y + 4], fill=rgba((74, 206, 224)))
            d.line([(x + 1, y + 1), (x + 2, y + 1)], fill=rgba((168, 222, 232)))
            d.line([(x + 1, y), (x + 2, y)], fill=rgba((194, 150, 98)))
            d.point((x + 1, y), fill=rgba((228, 192, 136)))
            d.point((x, y + 2), fill=rgba((124, 238, 248)))
            d.point((x + 1, y + 2), fill=rgba((226, 254, 255)))
            d.point((x + 3, y + 3), fill=rgba((44, 154, 180)))
            d.point((x + 3, y + 4), fill=rgba((34, 122, 150)))
        elif kind == "meat":
            d.ellipse([x, y, x + 8, y + 5], fill=rgba((166, 58, 46)))
            d.ellipse([x + 2, y + 1, x + 6, y + 3], fill=rgba((204, 96, 72)))
            d.point((x + 1, y + 2), fill=rgba((238, 228, 210)))
        elif kind == "boots":
            # Stitched leather boots on the tanner/cobbler bench!
            d.rectangle([x, y + 1, x + 3, y + 5], fill=rgba((118, 66, 38)))
            d.rectangle([x, y + 4, x + 5, y + 5], fill=rgba((92, 50, 28)))
            d.rectangle([x + 6, y + 1, x + 9, y + 5], fill=rgba((118, 66, 38)))
            d.rectangle([x + 6, y + 4, x + 11, y + 5], fill=rgba((92, 50, 28)))
            d.point((x + 1, y + 2), fill=rgba((168, 108, 66)))
            d.point((x + 7, y + 2), fill=rgba((168, 108, 66)))
        elif kind == "plank":
            # Beveled timber plank with end-grain caps, wood-grain streak & iron nails
            d.line([(x, y + 5), (x + 12, y + 5)], fill=rgba(WOOD["dd"]))
            d.rectangle([x, y + 1, x + 12, y + 4], fill=rgba((214, 162, 96)), outline=rgba(WOOD["d"]))
            d.line([(x + 1, y + 2), (x + 11, y + 2)], fill=rgba((246, 210, 148)))
            d.line([(x + 3, y + 3), (x + 8, y + 3)], fill=rgba((166, 114, 62)))
            d.line([(x, y + 1), (x, y + 4)], fill=rgba((128, 82, 46)))
            d.line([(x + 12, y + 1), (x + 12, y + 4)], fill=rgba((112, 70, 38)))
            d.point((x + 2, y + 2), fill=rgba(iron_d))
            d.point((x + 10, y + 2), fill=rgba(iron_d))
    return add_outline(im)


def spr_stool(w=8, h=6):
    im, d = spr(w, h + 2)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba(WOOD["l"]))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD["hl"]))
    d.rectangle([0, h - 2, w - 1, h - 1], fill=rgba(WOOD["d"]))
    d.point((1, h), fill=rgba(WOOD["o"]))
    d.point((w - 2, h), fill=rgba(WOOD["o"]))
    return add_outline(im)


def spr_chest(w=15, h=11):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, 4], fill=rgba(WOOD["l"]))
    d.line([(0, 0), (w - 1, 0)], fill=rgba(WOOD["hl"]))
    d.rectangle([0, 5, w - 1, h - 1], fill=rgba(WOOD["b"]))
    d.line([(0, 5), (w - 1, 5)], fill=rgba(WOOD["o"]))
    for x in (2, w - 3):
        d.line([(x, 0), (x, h - 1)], fill=rgba((86, 86, 98)))
    d.rectangle([w // 2 - 1, 4, w // 2, 6], fill=rgba((240, 202, 88)))
    return add_outline(im)


def spr_barrel(w=11, h=13):
    im, d = spr(w, h)
    d.ellipse([0, 0, w - 1, 5], fill=rgba(WOOD["l"]))
    d.rectangle([0, 3, w - 1, h - 3], fill=rgba(WOOD["b"]))
    d.ellipse([0, h - 6, w - 1, h - 1], fill=rgba(WOOD["b"]))
    d.rectangle([1, 3, 3, h - 3], fill=rgba(WOOD["l"]))
    d.rectangle([w - 3, 3, w - 2, h - 3], fill=rgba(WOOD["d"]))
    for yy in (5, h - 5):
        d.line([(0, yy), (w - 1, yy)], fill=rgba((78, 80, 92)))
    d.ellipse([2, 1, w - 3, 4], fill=rgba(WOOD["b"]))
    return add_outline(im)


def spr_crate(w=11, h=11):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, 3], fill=rgba(WOOD["hl"]))
    d.rectangle([0, 4, w - 1, h - 1], fill=rgba(WOOD["l"]))
    d.rectangle([0, 4, w - 1, h - 1], outline=rgba(WOOD["d"]))
    d.line([(1, 5), (w - 2, h - 2)], fill=rgba(WOOD["d"]))
    d.line([(0, 3), (w - 1, 3)], fill=rgba(WOOD["d"]))
    return add_outline(im)


def spr_potted_plant():
    im, d = spr(10, 12)
    d.rectangle([2, 7, 7, 11], fill=rgba((158, 86, 56)))
    d.line([(2, 7), (7, 7)], fill=rgba((198, 122, 78)))
    d.ellipse([1, 1, 8, 8], fill=rgba(LEAF[1]))
    d.ellipse([2, 1, 7, 6], fill=rgba(LEAF[3]))
    d.point((3, 2), fill=rgba(LEAF[4]))
    return add_outline(im)


def spr_anvil_on_stump():
    """Widgetwick house_forge-style sculpted horned anvil on heavy oak stump with glowing moon-silver bar."""
    im, d = spr(20, 16)
    d.ellipse([3, 10, 16, 15], fill=rgba(LOG["d"]))
    d.rectangle([5, 6, 14, 13], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.line([(6, 7), (6, 12)], fill=rgba(WOOD["hl"]))
    d.line([(13, 7), (13, 12)], fill=rgba(WOOD["d"]))
    d.polygon([(1, 4), (4, 1), (15, 1), (18, 4), (14, 7), (4, 7)], fill=rgba(SLATE["b"]), outline=rgba(SLATE["o"]))
    d.line([(4, 2), (14, 2)], fill=rgba(SLATE["hl"]))
    d.rectangle([6, 3, 12, 4], fill=rgba((255, 166, 62)))  # glowing hot moon-silver bar
    d.line([(7, 3), (10, 3)], fill=rgba((255, 244, 186)))
    return add_outline(im)


def spr_weapon_rack():
    """Shaded timber weapon rack holding forged silver-steel blades & halberd."""
    im, d = spr(22, 16)
    d.rectangle([1, 12, 20, 14], fill=rgba(WOOD["b"]), outline=rgba(WOOD["o"]))
    d.rectangle([2, 4, 4, 13], fill=rgba(WOOD["l"]))
    d.rectangle([17, 4, 19, 13], fill=rgba(WOOD["l"]))
    d.rectangle([2, 5, 19, 6], fill=rgba(WOOD["hl"]))
    for wx in (6, 10, 14):
        d.line([(wx, 1), (wx, 11)], fill=rgba((214, 224, 238)))
        d.line([(wx + 1, 2), (wx + 1, 11)], fill=rgba((148, 162, 184)))
        d.line([(wx - 1, 9), (wx + 2, 9)], fill=rgba((218, 178, 84)))
        d.line([(wx, 10), (wx, 12)], fill=rgba(WOOD["d"]))
    return add_outline(im)


def spr_quench_trough():
    """Weathered stone & iron-banded smithy quenching trough with cool ripples."""
    im, d = spr(22, 13)
    d.rectangle([0, 0, 21, 12], fill=rgba(SLATE["b"]), outline=rgba(SLATE["o"]))
    d.line([(1, 1), (20, 1)], fill=rgba(SLATE["hl"]))
    d.rectangle([3, 3, 18, 9], fill=rgba(WATER["b"]))
    d.line([(4, 4), (17, 4)], fill=rgba(WATER["deep"]))
    d.line([(5, 6), (11, 6)], fill=rgba(WATER["ll"]))
    d.line([(13, 8), (17, 8)], fill=rgba(WATER["l"]))
    return add_outline(im)


def spr_furnace():
    im, d = spr(32, 24)
    ashlar_rows(d, 1, 1, 30, 22, row_h=5, block_w=8, seed=42)
    px = im.load()
    for x in range(1, 31):
        px[x, 1] = dps.STONE[3 if x < 24 else 2]
    # Recessed firebox arch + organic licking flame tongues & glowing coal bed
    for y in range(7, 23):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.5
            if y >= 13 or dx * dx + ((y - 13) / 5.5) ** 2 <= 1.0:
                px[x, y] = (34, 18, 18, 255)
    for x in range(9, 23):
        px[x, 21] = (214, 76, 26, 255) if x % 2 == 0 else (142, 42, 20, 255)
    for tx, th_, tw in ((12, 7, 2.2), (16, 10, 3.0), (19, 6, 2.0)):
        for dy in range(th_):
            yy = 21 - dy
            frac = dy / float(th_)
            hw = tw * (1.0 - frac * 0.85)
            sway = math.sin(frac * 3.8 + tx) * 0.8
            for xx in range(int(tx + sway - hw), int(tx + sway + hw) + 1):
                if 8 <= xx <= 23 and 8 <= yy <= 21:
                    px[xx, yy] = (252, 234, 154, 255) if frac < 0.35 else ((244, 164, 52, 255) if frac < 0.7 else (214, 80, 28, 255))
    return dps.material_outline(im, dps.OUT_COOL, 0.44)


def spr_bread_oven():
    """Richly textured brick-and-stone domed bread oven with roaring firebox."""
    im, d = spr(32, 26)
    d.pieslice([0, 0, 31, 22], 180, 360, fill=rgba((158, 88, 62)))
    d.rectangle([0, 10, 31, 25], fill=rgba((134, 72, 50)))
    # Brick courses on dome & base
    for yy in (6, 11, 16, 21):
        d.line([(2, yy), (29, yy)], fill=rgba((96, 48, 34)))
    d.arc([2, 2, 29, 20], 195, 345, fill=rgba((204, 134, 96)))
    # Stone hearth ledge
    d.rectangle([1, 22, 30, 25], fill=rgba(SLATE["b"]))
    d.line([(1, 22), (30, 22)], fill=rgba(SLATE["hl"]))
    # Firebox arch
    d.pieslice([8, 10, 24, 23], 180, 360, fill=rgba((38, 20, 18)))
    d.rectangle([8, 16, 24, 22], fill=rgba((238, 112, 30)))
    d.rectangle([11, 18, 21, 22], fill=rgba((255, 208, 86)))
    d.point((16, 19), fill=rgba((255, 248, 198)))
    return add_outline(im)


def spr_cauldron(liquid_b=(54, 184, 162), liquid_l=(146, 246, 232)):
    im, d = spr(18, 16)
    px = im.load()
    I_DD, I_D, I_M, I_L = dps.IRON
    lb = dps.mute_rgb(liquid_b, 0.60, 0.78)
    ll = dps.mute_rgb(liquid_l, 0.55, 0.90)
    for y in range(4, 15):
        for x in range(2, 16):
            nx, ny = (x - 8.5) / 6.8, (y - 9.2) / 5.2
            if nx * nx + ny * ny <= 1.0:
                lam = -0.6 * nx - 0.6 * ny + dps.bayer2(x, y) * 0.16
                px[x, y] = I_L if lam > 0.35 else (I_M if lam > -0.15 else (I_D if lam > -0.55 else I_DD))
    for y in range(2, 8):
        for x in range(3, 15):
            nx, ny = (x - 8.5) / 5.6, (y - 4.8) / 2.6
            rr = nx * nx + ny * ny
            if 0.65 < rr <= 1.0:
                px[x, y] = I_L if (-nx - ny) > 0.2 else I_D
            elif rr <= 0.65:
                px[x, y] = (*ll, 255) if (rr < 0.28 or (x + y) % 3 == 0) else (*lb, 255)
    px[7, 4] = (232, 248, 244, 255)
    return dps.material_outline(im, dps.OUT_COOL, 0.44)


def spr_hide_frame(pelt_col=(168, 112, 68)):
    im, d = spr(22, 22)
    d.rectangle([1, 1, 3, 20], fill=rgba(WOOD["b"]))
    d.line([(1, 1), (1, 20)], fill=rgba(WOOD["hl"]))
    d.rectangle([18, 1, 20, 20], fill=rgba(WOOD["b"]))
    d.line([(18, 1), (18, 20)], fill=rgba(WOOD["hl"]))
    d.rectangle([0, 2, 21, 4], fill=rgba(WOOD["l"]))
    d.rectangle([0, 16, 21, 18], fill=rgba(WOOD["d"]))
    d.polygon([(5, 5), (16, 5), (18, 10), (16, 15), (6, 15), (4, 10)], fill=rgba(pelt_col))
    d.polygon([(6, 6), (14, 6), (15, 11), (7, 12)], fill=rgba(shade(pelt_col, 1.18)))
    d.line([(7, 14), (15, 14)], fill=rgba(shade(pelt_col, 0.78)))
    for tx, ty in [(4, 5), (17, 5), (4, 15), (17, 15), (4, 10), (17, 10)]:
        d.point((tx, ty), fill=rgba((224, 206, 168)))
    return add_outline(im)


def spr_candle_rack():
    im, d = spr(26, 18)
    d.rectangle([1, 2, 3, 16], fill=rgba(WOOD["b"]))
    d.rectangle([22, 2, 24, 16], fill=rgba(WOOD["b"]))
    d.rectangle([0, 3, 25, 5], fill=rgba(WOOD["hl"]))
    for cx in range(5, 21, 3):
        d.rectangle([cx, 6, cx + 1, 14], fill=rgba((246, 232, 182)))
        d.point((cx, 6), fill=rgba((255, 248, 218)))
        d.point((cx, 5), fill=rgba((96, 78, 54)))
    return add_outline(im)


def spr_meat_rack():
    im, d = spr(28, 19)
    d.rectangle([1, 2, 3, 17], fill=rgba(WOOD["d"]))
    d.rectangle([24, 2, 26, 17], fill=rgba(WOOD["d"]))
    d.rectangle([0, 3, 27, 5], fill=rgba(WOOD["hl"]))
    for mx, col in [(6, (158, 52, 42)), (12, (132, 46, 36)), (18, (170, 64, 46))]:
        d.line([(mx + 2, 5), (mx + 2, 7)], fill=rgba(SLATE["hl"]))
        d.ellipse([mx, 7, mx + 4, 15], fill=rgba(col))
        d.point((mx + 1, 9), fill=rgba((220, 128, 100)))
        d.point((mx + 2, 14), fill=rgba((238, 224, 206)))
    return add_outline(im)


def spr_butcher_block():
    """Thick round oak chopping stump with cleaver & herb bundle."""
    im, d = spr(16, 15)
    d.rectangle([2, 5, 13, 13], fill=rgba(WOOD["b"]))
    d.line([(3, 6), (3, 12)], fill=rgba(WOOD["l"]))
    d.ellipse([1, 1, 14, 8], fill=rgba(END["b"]))
    d.ellipse([3, 2, 12, 6], fill=rgba(END["l"]))
    # Cleaver blade embedded in block
    d.rectangle([8, 0, 13, 4], fill=rgba((210, 220, 234)), outline=rgba(SLATE["o"]))
    d.line([(6, 2), (8, 2)], fill=rgba(WOOD["d"]), width=2)
    return add_outline(im)


def spr_flour_sack():
    im, d = spr(10, 12)
    d.ellipse([1, 3, 9, 11], fill=rgba((224, 212, 188)))
    d.ellipse([2, 4, 7, 9], fill=rgba((244, 236, 216)))
    d.rectangle([3, 1, 7, 4], fill=rgba((200, 186, 160)))
    d.line([(3, 3), (7, 3)], fill=rgba((142, 98, 58)))
    return add_outline(im)


def spr_tanning_vat(liquor_col=(118, 72, 38)):
    im, d = spr(20, 16)
    d.ellipse([0, 2, 19, 15], fill=rgba(WOOD["d"]))
    d.ellipse([0, 0, 19, 11], fill=rgba(WOOD["l"]))
    d.ellipse([2, 2, 17, 9], fill=rgba(liquor_col))
    d.ellipse([5, 3, 13, 7], fill=rgba(shade(liquor_col, 1.28)))
    d.line([(1, 8), (18, 8)], fill=rgba(SLATE["d"]))
    d.line([(2, 11), (17, 11)], fill=rgba(SLATE["d"]))
    return add_outline(im)


def spr_fleshing_beam():
    im, d = spr(24, 14)
    d.line([(3, 12), (5, 4)], fill=rgba(WOOD["d"]), width=2)
    d.line([(20, 12), (18, 6)], fill=rgba(WOOD["d"]), width=2)
    d.polygon([(3, 4), (21, 7), (20, 10), (2, 7)], fill=rgba(WOOD["l"]))
    d.polygon([(6, 4), (16, 6), (15, 10), (5, 8)], fill=rgba((192, 138, 88)))
    d.line([(7, 5), (15, 7)], fill=rgba((224, 178, 126)))
    return add_outline(im)


def spr_leather_rolls():
    """Stacked rolls of cured saddle-leather & wolfskin pelts."""
    im, d = spr(18, 12)
    for ry, col in ((6, (132, 78, 44)), (2, (164, 104, 58))):
        d.rectangle([1, ry, 16, ry + 4], fill=rgba(col), outline=rgba(WOOD["o"]))
        d.line([(2, ry + 1), (15, ry + 1)], fill=rgba(shade(col, 1.25)))
        d.ellipse([13, ry, 16, ry + 4], fill=rgba(END["b"]), outline=rgba(WOOD["o"]))
    return add_outline(im)


def spr_weaving_loom():
    im, d = spr(26, 22)
    d.rectangle([1, 1, 3, 20], fill=rgba(WOOD["b"]))
    d.line([(1, 1), (1, 20)], fill=rgba(WOOD["hl"]))
    d.rectangle([22, 1, 24, 20], fill=rgba(WOOD["b"]))
    d.rectangle([0, 2, 25, 4], fill=rgba(WOOD["hl"]))
    d.rectangle([0, 17, 25, 19], fill=rgba(WOOD["d"]))
    for wx in range(5, 21, 2):
        d.line([(wx, 5), (wx, 16)], fill=rgba((224, 218, 204)))
    d.rectangle([4, 10, 21, 16], fill=rgba((144, 54, 66)))
    d.line([(4, 12), (21, 12)], fill=rgba((68, 126, 138)))
    d.line([(4, 14), (21, 14)], fill=rgba((232, 196, 98)))
    return add_outline(im)


def spr_spinning_wheel():
    im, d = spr(16, 16)
    d.rectangle([1, 11, 14, 14], fill=rgba(WOOD["b"]))
    d.line([(2, 11), (13, 11)], fill=rgba(WOOD["hl"]))
    d.ellipse([4, 1, 14, 11], outline=rgba(WOOD["hl"]), width=2)
    d.line([(9, 2), (9, 10)], fill=rgba(WOOD["l"]))
    d.line([(5, 6), (13, 6)], fill=rgba(WOOD["l"]))
    d.rectangle([2, 5, 4, 11], fill=rgba((234, 224, 204)))  # spun wool bobbin
    return add_outline(im)


def spr_millstone():
    im, d = spr(26, 22)
    d.ellipse([1, 4, 24, 21], fill=rgba(SLATE["d"]))
    d.ellipse([1, 2, 24, 18], fill=rgba(SLATE["l"]))
    d.ellipse([4, 4, 21, 16], outline=rgba(SLATE["d"]))
    for ang in range(0, 360, 45):
        ax = 12 + int(8 * math.cos(math.radians(ang)))
        ay = 10 + int(5 * math.sin(math.radians(ang)))
        d.line([(12, 10), (ax, ay)], fill=rgba(SLATE["d"]))
    d.ellipse([9, 7, 16, 13], fill=rgba(WOOD["b"]), outline=rgba(WOOD["o"]))
    d.rectangle([10, 1, 15, 8], fill=rgba(WOOD["hl"]), outline=rgba(WOOD["o"]))
    return add_outline(im)


def spr_telescope():
    """Brass lunar telescope mounted on an oak tripod (Nyx's Observatory)."""
    im, d = spr(22, 20)
    # Oak tripod legs
    d.line([(10, 10), (5, 18)], fill=rgba(WOOD["b"]), width=2)
    d.line([(11, 10), (16, 18)], fill=rgba(WOOD["d"]), width=2)
    d.line([(10, 10), (10, 19)], fill=rgba(WOOD["l"]), width=2)
    # Brass optical tube tilted toward sky
    d.line([(4, 12), (18, 3)], fill=rgba((184, 138, 48)), width=5)
    d.line([(4, 11), (18, 2)], fill=rgba((242, 206, 102)), width=2)
    d.ellipse([16, 1, 20, 5], fill=rgba((136, 214, 246)), outline=rgba(OUTL))  # glass lens
    return add_outline(im)


def spr_log_stack(w=42, h=18):
    """Richly shaded pile of felled silver-pine logs with birch end-grain rings."""
    im, d = spr(w, h)
    for row_i, (ly, count, inset) in enumerate(((10, 4, 0), (5, 3, 5), (0, 2, 10))):
        lx0, lx1 = inset, w - 1 - inset
        d.rectangle([lx0, ly, lx1 - 5, ly + 6], fill=rgba(LOG["b"]), outline=rgba(LOG["o"]))
        d.line([(lx0 + 1, ly + 1), (lx1 - 6, ly + 1)], fill=rgba(LOG["hl"]))
        d.line([(lx0 + 1, ly + 5), (lx1 - 6, ly + 5)], fill=rgba(LOG["d"]))
        d.ellipse([lx1 - 7, ly, lx1, ly + 6], fill=rgba(END["b"]), outline=rgba(END["o"]))
        d.point((lx1 - 4, ly + 3), fill=rgba(END["d"]))
    return add_outline(im)


def spr_sawhorse_beam():
    """Twin carpenter sawhorses supporting a notched silver-pine beam."""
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
    # Embedded woodcutter's axe
    d.polygon([(7, 0), (12, 1), (11, 5), (7, 4)], fill=rgba((204, 216, 230)), outline=rgba(SLATE["o"]))
    d.line([(12, 2), (16, 6)], fill=rgba(WOOD["l"]), width=2)
    return add_outline(im)


def spr_fish_rack():
    im, d = spr(24, 16)
    d.rectangle([1, 2, 3, 14], fill=rgba(WOOD["b"]))
    d.rectangle([20, 2, 22, 14], fill=rgba(WOOD["b"]))
    d.rectangle([0, 3, 23, 5], fill=rgba(WOOD["hl"]))
    for fx in (6, 11, 16):
        d.ellipse([fx, 6, fx + 3, 12], fill=rgba((152, 188, 206)))
        d.point((fx + 1, 8), fill=rgba((224, 242, 250)))
    return add_outline(im)


def spr_hay_bale(w=14, h=10):
    im, d = spr(w, h)
    d.rectangle([0, 0, w - 1, h - 1], fill=rgba((198, 164, 74)))
    d.line([(0, 0), (w - 1, 0)], fill=rgba((234, 206, 114)))
    d.line([(0, h - 1), (w - 1, h - 1)], fill=rgba((146, 114, 48)))
    d.line([(4, 0), (4, h - 1)], fill=rgba((126, 86, 42)))
    d.line([(w - 5, 0), (w - 5, h - 1)], fill=rgba((126, 86, 42)))
    return add_outline(im)


# --------------------------------------------------------------------------
# 1. Ground Turf (4x4 Bayer-Dithered Alpine Meadow — Widgetwick technique!)
# --------------------------------------------------------------------------
def build_ground(th):
    n1 = value_noise(W, H, 64, 11)
    n2 = value_noise(W, H, 22, 22)
    n3 = value_noise(W, H, 8, 33)
    n = 0.56 * n1 + 0.30 * n2 + 0.14 * n3
    yy_g, xx_g = np.mgrid[0:H, 0:W]
    edge_l = np.clip((xx_g - 18) / 76.0, 0.0, 1.0)
    edge_r = np.clip((W - 18 - xx_g) / 76.0, 0.0, 1.0)
    edge_b = np.clip((H - 24 - yy_g) / 78.0, 0.0, 1.0)
    edge_t = np.where((xx_g < 350) | (xx_g > 850), np.clip((yy_g - 32) / 84.0, 0.0, 1.0), 1.0)
    forest_light = np.minimum(np.minimum(edge_l, edge_r), np.minimum(edge_t, edge_b))
    tuft_noise = value_noise(W, H, 3, 77)
    rng = np.random.default_rng(7)
    fcols = [(186, 224, 244), (206, 184, 238), (236, 228, 194), (154, 214, 188)]
    g, _idx = ps.build_stepped_turf(
        W, H, n, forest_light, th["grass_ramp"], tuft_noise, th["forest_vignette"],
        th["blade_dark"], th["blade_mid"], th["blade_hi"], fcols, rng,
        clump_count=960, flower_count=165, flower_y_min=112,
    )
    return Image.fromarray(g).convert("RGBA")


def paint_organic_earth_patch(ground, rect, seed=55):
    """Paints an organic worn-dirt & pebble workyard (NO flat grey boxes!) using Widgetwick's blur+noise edge."""
    x0, y0, x1, y1 = rect
    pm = Image.new("L", (W, H), 0)
    pd = ImageDraw.Draw(pm)
    pd.rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=10, fill=255)
    pmb = np.asarray(pm.filter(ImageFilter.GaussianBlur(3.0)), np.float32) / 255.0
    en = value_noise(W, H, 7, seed)
    mask = (pmb + (en - 0.5) * 0.36) > 0.5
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
# 2. Clean Organic Packed-Slate Roads (ZERO buildings intersected, EVERY door connected!)
# --------------------------------------------------------------------------
def paint_organic_roads(ground, th):
    P = th["path"]
    roads = [
        # Main 3 East-West Avenues (Central Ave extends east to x=1536 as the Alpine Road to Widgetwick!)
        ((126, 228), (1402, 228)),
        ((136, 436), (1536, 436)),
        ((148, 676), (1238, 676)),
        # Main North-South Streets
        ((152, 228), (152, 802)),       # West Street extends cleanly down to Bottom Residential Lane!
        ((700, 124), (700, 802)),       # Pier Avenue extends cleanly between home_11 & home_12 to Bottom Lane!
        ((1072, 228), (1072, 676)),     # Craft Lane
        ((1252, 228), (1252, 436)),     # East Observatory Lane
        ((1148, 676), (1148, 802)),     # East-South Connector to Bottom Residential Lane
        # Bottom Residential Avenue (y=802) serving ALL 6 lower cottages' real south doors!
        ((152, 802), (378, 802)),       # West bottom cottages (home_09 & home_10)
        ((613, 802), (1148, 802)),      # East bottom cottages (home_11..home_14)
        # Clean doorway spurs into north buildings & ram paddock gate
        ((128, 210), (128, 228)),
        ((608, 206), (608, 228)),
        ((796, 206), (796, 228)),
        ((944, 206), (944, 228)),
        ((1158, 206), (1158, 228)),
        ((1338, 206), (1338, 228)),
        # Doorway spurs into central buildings & garden gate
        ((224, 422), (224, 436)),
        ((360, 422), (360, 436)),
        ((590, 372), (590, 436)),
        ((814, 412), (814, 436)),
        ((985, 374), (985, 436)),
        ((1160, 376), (1160, 436)),
        ((1348, 376), (1348, 436)),
        # Mid-row pedestrian lanes + crisp doorway spurs (home_02, home_03, home_05, carpenter)
        ((94, 542), (94, 560)),
        ((94, 560), (152, 560)),
        ((607, 546), (607, 560)),
        ((588, 560), (700, 560)),
        ((995, 546), (995, 560)),
        ((1165, 554), (1165, 560)),
        ((994, 560), (1340, 560)),
        # Mid-south building doorway spurs into South Avenue (y=676)
        ((94, 652), (94, 676)),
        ((94, 676), (152, 676)),
        ((284, 652), (284, 676)),
        ((607, 656), (607, 676)),
        ((820, 572), (820, 676)),
        ((995, 656), (995, 676)),
        ((1159, 656), (1159, 676)),
        ((1306, 652), (1306, 676)),
        # Southern Residential Row doorway spurs into Bottom Avenue (y=802) — ZERO back-wall hits!
        ((234, 778), (234, 802)),
        ((378, 778), (378, 802)),
        ((613, 778), (613, 802)),
        ((785, 778), (785, 802)),
        ((923, 778), (923, 802)),
        ((1061, 778), (1061, 802)),
    ]
    pm = Image.new("L", (W, H), 0)
    pd = ImageDraw.Draw(pm)
    for (x1, y1), (x2, y2) in roads:
        pd.line([(x1, y1), (x2, y2)], fill=255, width=18)
        for x, y in ((x1, y1), (x2, y2)):
            pd.ellipse([x - 9, y - 9, x + 9, y + 9], fill=255)

    pmb = np.asarray(pm.filter(ImageFilter.GaussianBlur(2.0)), np.float32) / 255.0
    edge_noise = value_noise(W, H, 6, 9)
    path = (pmb + (edge_noise - 0.5) * 0.30) > 0.50
    arr = np.asarray(ground).copy()
    rng = np.random.default_rng(19)
    ps.paint_crafted_cobble_road(
        arr, path, P, th["blade_dark"], th["blade_mid"], th["blade_hi"], th["moss"], rng,
    )
    return Image.fromarray(arr)


# --------------------------------------------------------------------------
# 3. Night-Market Plaza, Furrowed Herb Farm, Fences, Lake & Bridges
# --------------------------------------------------------------------------
def draw_market_plaza(ground, th=None, depth=None):
    th = th or DUSK_THEMES["glade"]
    px0, py0, px1, py1 = 184, 196, 364, 326
    cx, cy = (px0 + px1) // 2, (py0 + py1) // 2
    paver_tones = ((96, 104, 118), (88, 96, 110), (104, 112, 126), (82, 90, 104), (92, 100, 114))
    ps.draw_crafted_plaza(
        ground, px0, py0, px1, py1, paver_tones,
        mortar_col=(42, 48, 60), moss_cols=th["moss"],
        blade_cols=(th["blade_dark"], th["blade_mid"], th["blade_hi"]),
        center_xy=(cx, cy), center_r=19, warm_glow=True, seed=3,
    )
    d = ImageDraw.Draw(ground, "RGBA")

    # Rough-hewn highland slate bonfire ring with firelight bounce & dithered embers
    _frng = random.Random(1026)
    gpx = ground.load()
    for yy in range(cy - 18, cy + 19):
        for xx in range(cx - 24, cx + 25):
            dx, dy = xx - cx, yy - cy
            d_o = math.hypot(dx / 21.5, dy / 15.0)
            d_i = math.hypot(dx / 13.0, dy / 8.8)
            if d_o <= 1.0:
                ang = math.atan2(dy / 0.70, dx)
                if d_o > 0.94:
                    gpx[xx, yy] = (36, 40, 48, 255)
                elif d_i > 1.0:
                    seg = int((ang + math.pi) / (math.pi / 6.5))
                    seg_n = int((math.atan2((dy + 1) / 0.70, dx + 1) + math.pi) / (math.pi / 6.5))
                    if seg != seg_n:
                        gpx[xx, yy] = (38, 42, 50, 255)
                    else:
                        lit = (-dx * 0.6 - dy) > 0
                        base = 112 if lit else 84
                        base += ((seg * 7) % 15) - 7
                        if d_i < 1.18:
                            gpx[xx, yy] = (min(255, base + 42), min(255, base + 12), max(0, base - 12), 255)
                        else:
                            gpx[xx, yy] = (base - 2, base + 2, base + 10, 255)
                else:
                    if d_i < 0.45:
                        gpx[xx, yy] = (232, 114, 34, 255) if (xx + yy) % 2 == 0 else (188, 64, 22, 255)
                    elif d_i < 0.75:
                        gpx[xx, yy] = (116, 40, 22, 255) if _frng.random() < 0.55 else (54, 30, 26, 255)
                    else:
                        gpx[xx, yy] = (46, 38, 38, 255) if _frng.random() < 0.7 else (70, 62, 60, 255)
    d.line([(cx - 10, cy + 3), (cx + 9, cy - 3)], fill=rgba((52, 34, 26)), width=2)
    d.line([(cx - 9, cy - 3), (cx + 10, cy + 3)], fill=rgba((68, 44, 30)), width=2)
    for ex, ey, ec in [(cx - 3, cy, (248, 178, 62)), (cx + 2, cy - 1, (244, 146, 44)), (cx, cy + 2, (252, 212, 104))]:
        d.point((ex, ey), fill=rgba(ec))

    def _draw_market_awning(target_draw, sx, sy, c1):
        # Shaded front timber posts with highlight edges & iron collar brackets
        for px_l in (sx + 2, sx + 43):
            target_draw.rectangle([px_l, sy + 14, px_l + 2, sy + 26], fill=rgba(WOOD["d"]), outline=rgba(WOOD["o"]))
            target_draw.line([(px_l + 1, sy + 15), (px_l + 1, sy + 25)], fill=rgba(WOOD["b"]))
            target_draw.point((px_l + 1, sy + 16), fill=rgba((68, 74, 86)))
        # Cast overhang shadow band beneath the scalloped fringe
        target_draw.line([(sx + 2, sy + 17), (sx + 45, sy + 17)], fill=rgba((26, 18, 20)))
        target_draw.line([(sx + 4, sy + 16), (sx + 43, sy + 16)], fill=rgba((18, 12, 18), 145))

        # 6 striped draped canvas panels with checkerboard-dithered cloth-fold shading
        for i in range(0, 48, 8):
            c = c1 if ((i // 8) % 2 == 0) else (228, 214, 186)
            c_hi = shade(c, 1.18)
            c_mid = shade(c, 0.88)
            c_fold = shade(c, 0.72)
            c_deep = shade(c, 0.52)

            px0_s = sx + i
            target_draw.rectangle([px0_s, sy + 1, px0_s + 7, sy + 11], fill=rgba(c), outline=rgba(WOOD["o"]))

            for dy_s in range(1, 10):
                yy_s = sy + 1 + dy_s
                for dx_s in range(1, 7):
                    xx_s = px0_s + dx_s
                    chk = (xx_s + yy_s) % 2 == 0
                    # Draped vertical fold profile across each stripe width
                    if dx_s in (2, 3):
                        if dy_s <= 3:
                            col = c_hi if (dy_s <= 2 or chk) else c
                        elif dy_s <= 6:
                            col = c if chk else c_mid
                        else:
                            col = c_mid if chk else c_fold
                    elif dx_s in (1, 4):
                        if dy_s <= 3:
                            col = c if chk else c_mid
                        elif dy_s <= 6:
                            col = c_mid if chk else c_fold
                        else:
                            col = c_fold if chk else c_deep
                    else:
                        # Deep crease shadow near panel seam (dx_s == 5, 6)
                        if dy_s <= 3:
                            col = c_mid if chk else c_fold
                        elif dy_s <= 6:
                            col = c_fold if chk else c_deep
                        else:
                            col = c_deep
                    # Tension shadow directly beneath wooden ridge pole
                    if dy_s == 1:
                        col = c_fold if chk else c_mid
                    target_draw.point((xx_s, yy_s), fill=rgba(col))

            # Subtle woven horizontal hem stitch line along bottom edge of slope
            for dx_s in range(1, 7):
                target_draw.point((px0_s + dx_s, sy + 10), fill=rgba(c_deep if dx_s % 2 == 0 else c_fold))

            # Crisp scalloped fringe tab with deeper drop shadow & layered cloth crease
            # Tapered pixel-rounded scallop silhouette (rows sy+11..sy+15)
            for dx_s in range(1, 7):
                target_draw.point((px0_s + dx_s, sy + 11), fill=rgba(c_deep))  # overhang crease
            target_draw.line([(px0_s, sy + 11), (px0_s, sy + 13)], fill=rgba(WOOD["o"]))
            target_draw.line([(px0_s + 7, sy + 11), (px0_s + 7, sy + 13)], fill=rgba(WOOD["o"]))
            for dx_s in range(1, 7):
                col = c if dx_s in (2, 3) else (c_mid if dx_s in (1, 4) else c_fold)
                target_draw.point((px0_s + dx_s, sy + 12), fill=rgba(col))
            for dx_s in range(1, 7):
                col = c_mid if dx_s in (2, 3) else c_fold
                target_draw.point((px0_s + dx_s, sy + 13), fill=rgba(col))
            # Lower curve outline + shadow row
            target_draw.point((px0_s + 1, sy + 14), fill=rgba(WOOD["o"]))
            target_draw.point((px0_s + 6, sy + 14), fill=rgba(WOOD["o"]))
            for dx_s in range(2, 6):
                target_draw.point((px0_s + dx_s, sy + 14), fill=rgba(c_fold if dx_s in (2, 3) else c_deep))
            target_draw.line([(px0_s + 2, sy + 15), (px0_s + 5, sy + 15)], fill=rgba(WOOD["o"]))
            # Crisp dark overhang shadow pixels directly below each scallop peak
            target_draw.line([(px0_s + 2, sy + 16), (px0_s + 5, sy + 16)], fill=rgba((18, 12, 18), 165))

        # Wooden ridge pole spanning awning peak with turned finial end-caps
        target_draw.rectangle([sx - 1, sy - 1, sx + 48, sy + 1], fill=rgba(WOOD["d"]), outline=rgba(WOOD["o"]))
        target_draw.line([(sx, sy), (sx + 47, sy)], fill=rgba(WOOD["b"]))
        target_draw.line([(sx, sy - 1), (sx + 47, sy - 1)], fill=rgba(WOOD["hl"]))
        # Turned end-cap knobs & center seam bracket
        for cap_x in (sx - 1, sx + 48):
            target_draw.line([(cap_x, sy - 2), (cap_x, sy + 1)], fill=rgba(WOOD["o"]))
            target_draw.point((cap_x, sy - 1), fill=rgba(WOOD["hl"]))
            target_draw.point((cap_x, sy), fill=rgba(WOOD["b"]))
        target_draw.line([(sx + 23, sy - 1), (sx + 24, sy - 1)], fill=rgba((86, 94, 108)))
        target_draw.line([(sx + 23, sy), (sx + 24, sy)], fill=rgba((48, 54, 64)))

    # 4 Stocked Market Stalls with shaded timber frames & scalloped striped canvas awnings
    for sx, sy, c1, items in [
        (px0 + 12, py0 + 10, (146, 54, 54), [("bread", 4, 2), ("bread", 16, 2), ("mug", 30, 2)]),
        (px1 - 58, py0 + 10, (54, 94, 126), [("potion", 6, 2), ("potion", 16, 2), ("scroll", 26, 2)]),
        (px0 + 12, py1 - 38, (64, 102, 70), [("meat", 4, 2), ("meat", 18, 2), ("bread", 30, 2)]),
        (px1 - 58, py1 - 38, (128, 82, 48), [("candle", 8, 1), ("candle", 18, 1), ("boots", 26, 2)]),
    ]:
        tbl = spr_table(42, 10, items)
        if depth is not None:
            # Ground shadow stays on plaza; stall table + posts + scalloped awning Y-sort!
            sh_im = Image.new("RGBA", ground.size, (0, 0, 0, 0))
            sd_sh = ImageDraw.Draw(sh_im)
            sd_sh.rounded_rectangle([sx + 2, sy + 18, sx + 47, sy + 29], radius=2, fill=(12, 18, 28, 92))
            ground = Image.alpha_composite(ground, sh_im)
            with depth.capture_region(sx - 2, sy - 2, sx + 50, sy + 30, base_y=sy + 26, snow=False) as (sim, od):
                sim.alpha_composite(tbl, (4, 17))
                _draw_market_awning(od, sx, sy, c1)
        else:
            ground = place(ground, tbl, sx + 2, sy + 15)
            d = ImageDraw.Draw(ground, "RGBA")
            _draw_market_awning(d, sx, sy, c1)
    return ground


def draw_split_rail_fence(d, x0, y0, x1, y1, gate_gaps_bottom=(), depth=None):
    for ry, gaps in ((y0, ()), (y1, gate_gaps_bottom)):
        posts = list(range(x0, x1 + 1, 12))
        if (x1 - x0) % 12 != 0:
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
        def _draw_v_slice(td, _vx=vx, sy0=y0, sy1=y1):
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
                    _draw_v_slice(od, vx, sy0, sy1)
        else:
            _draw_v_slice(d, vx, y0, y1)


def draw_botanical_herb_garden(ground, depth=None):
    d = ImageDraw.Draw(ground, "RGBA")
    srnd = random.Random(91)

    def draw_soil_bed(x0, y0, x1, y1):
        d.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], radius=3, fill=rgba((38, 22, 18)))
        d.rectangle([x0, y0, x1, y1], fill=rgba((62, 36, 26)))
        for yy in range(y0 + 2, y1 - 2, 8):
            d.line([(x0 + 1, yy + 5), (x1 - 1, yy + 5)], fill=rgba((38, 22, 18)))
            d.rectangle([x0 + 1, yy + 1, x1 - 1, yy + 4], fill=rgba((84, 48, 34)))
            d.line([(x0 + 2, yy + 1), (x1 - 2, yy + 1)], fill=rgba((106, 62, 42)))
        d.line([(x0 - 1, y0 - 1), (x1 + 1, y0 - 1)], fill=rgba(WOOD["d"]), width=2)
        d.line([(x0, y0 - 2), (x1, y0 - 2)], fill=rgba(WOOD["l"]))
        d.line([(x0 - 1, y0), (x0 - 1, y1)], fill=rgba(WOOD["d"]), width=2)
        d.line([(x1 + 1, y0), (x1 + 1, y1)], fill=rgba(WOOD["dd"]), width=2)
        d.line([(x0 - 1, y1 + 1), (x1 + 1, y1 + 1)], fill=rgba(WOOD["dd"]), width=2)

    draw_split_rail_fence(d, 730, 256, 898, 404, gate_gaps_bottom=[(800, 828)], depth=depth)

    # CraftPix Farm Plants harmonized subtly to Duskhollow's moody twilight-alpine palette
    def dusk_crop(name, scale=0.72):
        sp = ca.get_plant(name, on_grass=False, scale=scale)
        return ca.tint_image(sp, r_mul=0.95, g_mul=0.96, b_mul=1.03, sat=0.90, bright=0.95)

    draw_soil_bed(742, 270, 808, 392)
    p_pump = dusk_crop("pumpkin_ripe", 0.72)
    p_caul = dusk_crop("cauliflower_ripe", 0.68)
    p_cabb = dusk_crop("cabbage_leafy", 0.68)
    p_carr = dusk_crop("carrot_ripe", 0.78)
    p_radi = dusk_crop("radish_ripe", 0.78)
    # West bed: Autumn pumpkins, frost-cabbages & root crops
    for yy in (288, 306):
        for px in (754, 774, 794):
            ca.paste_bottom_center(ground, p_pump, px, yy)
    for yy in (328, 348):
        for i, sx in enumerate((754, 774, 794)):
            ca.paste_bottom_center(ground, p_caul if (i + yy) % 2 == 0 else p_cabb, sx, yy)
    for yy in (369, 388):
        for i, rx in enumerate(range(751, 804, 12)):
            ca.paste_bottom_center(ground, p_carr if i % 2 == 0 else p_radi, rx, yy)

    draw_soil_bed(822, 270, 888, 392)
    p_grape = dusk_crop("grape_ripe", 0.66)
    p_chili = dusk_crop("chili_ripe", 0.68)
    p_sh_b  = dusk_crop("shroom_brown_full", 0.92)
    p_sh_w  = dusk_crop("shroom_white_full", 0.92)
    p_spin  = dusk_crop("spinach_ripe", 0.74)
    # East bed: Darkberry trellises, culinary peppers, alpine greens & alchemy mushrooms
    for yy in (296, 322):
        for wx in (834, 855, 876):
            ca.paste_bottom_center(ground, p_grape if yy == 296 else p_chili, wx, yy)
    for i, mx in enumerate((834, 855, 876)):
        ca.paste_bottom_center(ground, p_spin, mx, 344)
    for yy in (366, 386):
        for i, mx in enumerate((833, 848, 863, 878)):
            ca.paste_bottom_center(ground, p_sh_b if (i + yy) % 2 == 0 else p_sh_w, mx, yy)

    ca.paste_bottom_center(ground, ca.tint_image(ca.get_supply("crate_pumpkin", scale=0.68), sat=0.88, bright=0.92), 815, 394)
    return ground


def draw_lake_and_creek(ground, th):
    """SpriteCook 6-layer highland water: Moon-Lake, flared outlet, Gorge Creek & Southern Tarn."""
    WCOL = th["water"]
    blade_cols = (th["blade_dark"], th["blade_mid"], th["blade_hi"])
    lake = Image.new("L", (W, H), 0)
    ld = ImageDraw.Draw(lake)

    lx0, lx1 = 360, 840
    pts = [(lx0, -4)]
    for x in range(lx0, lx1 + 1, 2):
        corner = 0.0
        if x - lx0 < 44:
            t = (44 - (x - lx0)) / 44.0
            corner = 44.0 * (1.0 - math.sqrt(max(0.0, 1.0 - t * t)))
        if lx1 - x < 44:
            t = (44 - (lx1 - x)) / 44.0
            corner = 44.0 * (1.0 - math.sqrt(max(0.0, 1.0 - t * t)))
        yb = 114.0 + 3.0 * math.sin(x / 23.0) + 1.4 * math.sin(x / 9.5) - corner
        pts.append((x, int(round(yb))))
    pts.append((lx1, -4))
    ld.polygon(pts, fill=255)

    mouth_x = int(round(creek_x(118)))
    ld.polygon([
        (mouth_x - 42, 92), (mouth_x + 42, 92),
        (mouth_x + 28, 118), (mouth_x + 21, 146),
        (mouth_x - 21, 146), (mouth_x - 28, 118),
    ], fill=255)

    for y in range(104, H + 8, 3):
        cx = creek_x(y)
        r = 19.5 + 2.5 * math.sin(y * 0.025)
        ld.ellipse([cx - r, y - r, cx + r, y + r], fill=255)

    tarn_cx = int(round(creek_x(812)))
    ld.ellipse([tarn_cx - 46, 774, tarn_cx + 46, 848], fill=255)
    ld.ellipse([tarn_cx - 32, 764, tarn_cx + 32, 856], fill=255)

    lmb = np.asarray(lake.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255.0
    shore_noise = value_noise(W, H, 6, 47)
    lm = (lmb + (shore_noise - 0.5) * 0.28) > 0.49
    lm[0:10, lx0 + 4:lx1 - 4] = True
    lake_smooth = Image.fromarray((lm * 255).astype(np.uint8))

    yy_g, xx_g = np.mgrid[0:H, 0:W]
    wn = value_noise(W, H, 32, 33)
    wn_fine = value_noise(W, H, 7, 55)
    db3 = np.asarray(erode(lake_smooth, 3)) > 0
    db5 = np.asarray(erode(lake_smooth, 5)) > 0
    db8 = np.asarray(erode(lake_smooth, 8)) > 0
    db10 = np.asarray(erode(lake_smooth, 10)) > 0
    db14 = np.asarray(erode(lake_smooth, 14)) > 0

    in_lake = lm & (yy_g < 122)
    in_creek = lm & (yy_g >= 118) & (yy_g < 774)
    creek_cx_arr = np.array([creek_x(y) for y in range(H)], dtype=np.float32)[:, None]
    sky_curve = 52 + 12 * np.sin((xx_g - 380) / 52.0) + (wn - 0.5) * 24
    # Smooth bank-to-center creek channel + gentle longitudinal flow (keep bright sky-mirror sheen strictly on Lake & Tarn!)
    deep_m = (db8 & (yy_g < 72 + (wn - 0.5) * 28)) | (db8 & in_creek & (wn < 0.72)) | (db5 & (yy_g >= 774))
    abyss_m = (db14 & (yy_g < 44 + (wn - 0.5) * 20)) | (db8 & (yy_g > 774))
    sky_m1 = (in_lake & db3 & (yy_g > sky_curve) & (yy_g < 112)) | (lm & (yy_g > 804) & (yy_g < 844) & db3)
    sky_m2 = (in_lake & db5 & (yy_g > sky_curve + 14) & (yy_g < 108) & (xx_g > 400) & (xx_g < 800)) | (lm & (yy_g > 816) & (yy_g < 840) & db5)

    dusk_refls = [
        (420, 14, 44, 24, (14, 30, 44)), (505, 10, 48, 26, (12, 28, 42)),
        (590, 12, 52, 26, (14, 32, 46)), (680, 10, 46, 22, (12, 28, 42)),
        (765, 16, 48, 26, (16, 34, 46)), (386, 60, 22, 30, (16, 34, 42)),
        (816, 56, 22, 32, (16, 34, 42)),
        (tarn_cx, 784, 30, 14, (12, 26, 40)),
        # Bridge underside reflections on Gorge Creek
        (int(creek_x(242)), 242, 20, 10, (12, 24, 38)),
        (int(creek_x(450)), 450, 20, 10, (12, 24, 38)),
        (int(creek_x(690)), 690, 20, 10, (12, 24, 38)),
    ]
    dusk_pads = [
        (392, 92, 5, True), (406, 100, 5, False), (420, 94, 4, False),
        (796, 94, 5, True), (782, 102, 5, False),
        (int(creek_x(184)) - 8, 184, 4, False), (int(creek_x(588)) + 6, 588, 4, True),
        (tarn_cx - 22, 804, 5, True), (tarn_cx + 18, 818, 5, False),
    ]
    dusk_glints = (
        (468, 72), (534, 62), (602, 78), (766, 72), (tarn_cx + 4, 822),
    )

    arr, _dbands = ps.apply_six_layer_water(
        np.asarray(ground), lm, WCOL, wn, wn_fine,
        sky_mask_1=sky_m1, sky_mask_2=sky_m2,
        deep_mask=deep_m, abyss_mask=abyss_m,
        refl_blobs=dusk_refls, pad_list=dusk_pads, moss_cols=th["moss"],
        glints=dusk_glints, skip_refl_rects=((644, 34, 758, 98), (682, 94, 720, 130)),
    )
    arr = ps.paint_smooth_river_flow(arr, in_creek, creek_cx_arr, WCOL, wn, wn_fine)
    ground = Image.fromarray(arr)

    # Mossy highland shoreline boulders & cattails
    for i_db, (bx_d, by_d, br_d, in_w) in enumerate((
        (376, 106, 5, True), (446, 114, 4, False), (620, 110, 5, True),
        (768, 108, 5, True), (824, 96, 5, True),
        (466, 168, 4, False), (528, 286, 5, False), (470, 520, 5, False),
        (526, 754, 4, False), (tarn_cx - 42, 808, 5, True), (tarn_cx + 40, 804, 5, True),
    )):
        ps.draw_mossy_boulder(
            ground, bx_d, by_d, br_d, th["stone"], th["moss"], blade_cols,
            th["grass_ramp"][0], seed=900 + i_db, in_water=in_w, water_col=WCOL["back_refl"],
        )
    d = ImageDraw.Draw(ground, "RGBA")
    for i_dr, (rx, ry) in enumerate((
        (372, 104), (384, 110), (824, 102), (814, 108),
        (464, 134), (534, 148), (470, 520), (528, 766), (tarn_cx - 46, 816), (tarn_cx + 44, 812),
    )):
        ps.draw_cattail_clump(d, rx, ry, 4, blade_cols, WCOL["back_refl"], seed=950 + i_dr)

    # 9. Lantern Pier with pixel-shifted water reflections & pilings
    px0, py0, px1, py1 = 646, 36, 756, 96
    rx0, rx1, ry1 = 684, 718, 128
    pier_refl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    prd = ImageDraw.Draw(pier_refl)
    for py_r in range(py1 + 2, py1 + 26):
        sh = int(round(math.sin(py_r * 0.85) * 1.6))
        fade = max(0.0, 1.0 - (py_r - py1 - 2) / 24.0)
        al = int(160 * fade)
        if py_r < py1 + 16:
            prd.line([(px0 + 2 + sh, py_r), (px1 - 2 + sh, py_r)], fill=(18, 28, 42, al))
        for x_p in (px0 + 2, px0 + 36, px1 - 38, px1 - 5):
            prd.line([(x_p + sh, py_r), (x_p + 2 + sh, py_r)], fill=(12, 20, 34, int(al * 1.15)))
    ground = Image.alpha_composite(ground, pier_refl)
    d = ImageDraw.Draw(ground, "RGBA")
    for x_p in (px0 + 2, px0 + 36, px1 - 38, px1 - 5):
        d.rectangle([x_p, py1 + 1, x_p + 3, py1 + 9], fill=rgba(WOOD["d"]))
        d.line([(x_p, py1 + 1), (x_p, py1 + 9)], fill=rgba(WOOD["b"]))
        d.line([(x_p - 2, py1 + 10), (x_p + 5, py1 + 10)], fill=rgba(WCOL["foam"], 180))
    d.rectangle([px0, py0, px1, py1], fill=rgba(WOOD["b"]), outline=rgba(WOOD["o"]), width=2)
    for py in range(py0 + 4, py1, 4):
        d.line([(px0 + 2, py), (px1 - 2, py)], fill=rgba(WOOD["dd"]))
        d.line([(px0 + 2, py + 1), (px1 - 2, py + 1)], fill=rgba(WOOD["l"]))
    d.rectangle([rx0, py1 - 2, rx1, ry1], fill=rgba(WOOD["b"]), outline=rgba(WOOD["o"]), width=2)
    for gy in range(py1 + 2, ry1 - 1, 4):
        d.line([(rx0 + 2, gy), (rx1 - 2, gy)], fill=rgba(WOOD["dd"]))
        d.line([(rx0 + 2, gy + 1), (rx1 - 2, gy + 1)], fill=rgba(WOOD["l"]))
    for bx, by in [(px0 + 4, py0 + 4), (px1 - 10, py0 + 4), (px0 + 4, py1 - 10), (px1 - 10, py1 - 10)]:
        d.rectangle([bx, by, bx + 6, by + 6], fill=rgba(END["b"]), outline=rgba(WOOD["o"]))
    ground = place(ground, spr_barrel(), px1 - 26, py0 + 8)
    ground = place(ground, spr_crate(), px1 - 40, py0 + 10)
    ground = place(ground, spr_fish_rack(), px0 + 26, py0 + 10)
    d = ImageDraw.Draw(ground, "RGBA")
    d.ellipse([px0 + 18, py1 - 22, px0 + 30, py1 - 12], outline=rgba((198, 166, 112)), width=2)
    draw_iron_lantern(d, px0 + 12, py0 + 18)
    return ground


def draw_iron_lantern(d, x, y, depth=None):
    d.ellipse([x - 4, y, x + 5, y + 4], fill=(10, 14, 22, 120))
    def _draw_ln(td):
        td.rectangle([x - 1, y - 22, x + 2, y + 2], fill=rgba(SLATE["o"]))
        td.line([(x, y - 20), (x, y)], fill=rgba(SLATE["d"]))
        td.rectangle([x - 1, y - 22, x + 8, y - 20], fill=rgba(SLATE["o"]))
        td.rectangle([x + 3, y - 18, x + 9, y - 10], fill=(255, 208, 96, 255), outline=rgba(SLATE["o"]))
        td.rectangle([x + 5, y - 16, x + 7, y - 12], fill=(255, 248, 204, 255))
    if depth is not None:
        with depth.capture_region(x - 4, y - 24, x + 12, y + 4, base_y=y + 2, snow=False) as (_im, od):
            _draw_ln(od)
    else:
        _draw_ln(d)


def draw_stone_bridge(ground, y, width=34, th=None):
    th = th or DUSK_THEMES["glade"]
    cx = int(creek_x(y))
    x0, x1 = cx - 36, cx + 36
    y0, y1 = y - width // 2, y + width // 2
    # Pixel-shifted water arch shadow cleanly alpha-composited (no semi-transparent cutout!)
    br_sh = Image.new("RGBA", ground.size, (0, 0, 0, 0))
    bsd = ImageDraw.Draw(br_sh)
    for ry_b in range(y1 + 1, min(ground.height, y1 + 13)):
        rsh = int(round(math.sin(ry_b * 0.85) * 1.4))
        al = int(165 * (1.0 - (ry_b - y1 - 1) / 12.0))
        bsd.line([(x0 + 3 + rsh, ry_b), (x1 - 3 + rsh, ry_b)], fill=(10, 20, 34, al))
    ground.alpha_composite(br_sh)
    d = ImageDraw.Draw(ground, "RGBA")

    d.rectangle([x0, y0, x1, y1], fill=rgba(SLATE["d"]), outline=rgba(SLATE["o"]), width=2)
    # Staggered hand-cut slate carriageway pavers with cracks & bevels
    for idx_s, sx in enumerate(range(x0 + 4, x1 - 4, 9)):
        st = SLATE["l"] if idx_s % 2 == 0 else SLATE["b"]
        d.rectangle([sx, y0 + 5, min(x1 - 4, sx + 7), y1 - 5], fill=rgba(st), outline=rgba(SLATE["mortar"]))
        d.line([(sx + 1, y0 + 6), (min(x1 - 5, sx + 6), y0 + 6)], fill=rgba(SLATE["hl"]))
        d.line([(sx + 1, y1 - 6), (min(x1 - 5, sx + 6), y1 - 6)], fill=rgba(SLATE["d"]))
    # Mossy stepped parapet walls with chamfered coping & stone bollards
    for py in (y0 - 4, y1 - 3):
        d.rectangle([x0 - 2, py, x1 + 2, py + 7], fill=rgba(SLATE["b"]), outline=rgba(SLATE["o"]), width=2)
        d.line([(x0, py + 1), (x1, py + 1)], fill=rgba(SLATE["hl"]))
        d.line([(x0, py + 5), (x1, py + 5)], fill=rgba(SLATE["d"]))
        d.point((x0 + 6, py + 2), fill=rgba(th["moss"][1]))
        d.point((x1 - 7, py + 4), fill=rgba(th["moss"][0]))
        for px in range(x0 + 4, x1 - 4, 16):
            d.rectangle([px, py - 1, px + 5, py + 7], fill=rgba(SLATE["l"]), outline=rgba(SLATE["o"]))
            d.line([(px + 1, py), (px + 4, py)], fill=rgba(SLATE["hl"]))


def draw_pitched_slate_roof(roof_img, x, y, w, h, depth=None):
    """Master-detailed 3/4-View Angled Gothic-Alpine Slate Hip Roof + Half-Timbered Front Facade!
    - True 3/4 perspective: darker receding North slope (~34%), bright sunlit South front slope (~66%)
    - Angled trapezoidal hip slopes with timber hip-ridge trim, gilded-bronze finials & proud 3D slate chimneys
    - Visible 3/4-view alpine timber-and-slate front facade beneath overhanging eaves with deep drop shadow,
      recessed arched iron-bound oak doorway & warm glowing mullioned windows!"""
    rnd = random.Random(x * 19 + y * 7 + w)
    pad_x, pad_top, pad_bot = 6, 16, 2
    rx_a, ry_a = max(0, x - pad_x - 2), max(0, y - pad_top - 4)
    rx_b, ry_b = min(roof_img.width, x + w + pad_x + 2), min(roof_img.height, y + h + pad_bot + 2)
    spr_r = Image.new("RGBA", (max(1, rx_b - rx_a), max(1, ry_b - ry_a)), (0, 0, 0, 0))
    d = OffsetDraw(spr_r, rx_a, ry_a)

    bx0, bx1 = x, x + w - 1
    by_bot = y + h - 1
    is_tavern = (w >= 210)
    facade_h = 24 if is_tavern else (18 if h <= 68 else 21)
    eave_y = by_bot - facade_h

    # Subtle moody alpine slate tonal variation across Duskhollow buildings so roofs feel alive & handcrafted!
    v_idx = (x // 37 + y // 53) % 3
    if v_idx == 1:
        # Dusk charcoal-violet slate
        c_nd, c_nm, c_sm, c_sl, c_sh = (36, 36, 52), (52, 50, 72), (74, 72, 98), (96, 94, 122), (126, 124, 152)
    elif v_idx == 2:
        # Deep alpine pine-teal slate
        c_nd, c_nm, c_sm, c_sl, c_sh = (30, 44, 52), (44, 62, 72), (62, 86, 98), (84, 110, 122), (114, 140, 150)
    else:
        # Classic Duskhollow twilight blue-slate
        c_nd, c_nm, c_sm, c_sl, c_sh = (34, 42, 58), (50, 60, 80), (70, 84, 108), (92, 108, 134), (124, 140, 166)

    # 1. Visible 3/4-View Alpine Half-Timber & Slate-Stone Front Facade (y = eave_y .. by_bot)
    d.rectangle([bx0, eave_y, bx1, by_bot], fill=rgba(SLATE["b"]), outline=rgba(SLATE["o"]), width=1)
    # Warm timber-framed upper plaster panel & stone plinth base
    plaster_c = (152, 146, 138)
    plaster_sh = (128, 122, 118)
    d.rectangle([bx0 + 3, eave_y + 1, bx1 - 3, by_bot - 6], fill=rgba(plaster_c))
    d.rectangle([bx0 + 3, eave_y + 1, bx1 - 3, eave_y + 6], fill=rgba(plaster_sh))
    # Stone foundation plinth along bottom 6px
    d.rectangle([bx0, by_bot - 6, bx1, by_bot], fill=rgba(SLATE["d"]), outline=rgba(SLATE["o"]))
    for sx_p in range(bx0 + 6, bx1 - 2, 10):
        d.line([(sx_p, by_bot - 5), (sx_p, by_bot - 1)], fill=rgba(SLATE["o"]))
    d.line([(bx0 + 1, by_bot - 5), (bx1 - 1, by_bot - 5)], fill=rgba(SLATE["l"]))
    # Dark oak half-timber corner posts, studs & mid-rail
    for tx_s in (bx0, bx1 - 3):
        d.rectangle([tx_s, eave_y, tx_s + 3, by_bot], fill=rgba(WOOD["d"]), outline=rgba(WOOD["o"]))
        d.line([(tx_s + 1, eave_y + 1), (tx_s + 1, by_bot - 1)], fill=rgba(WOOD["l"]))
    for tx_m in range(bx0 + 22, bx1 - 16, 26):
        d.line([(tx_m, eave_y + 1), (tx_m, by_bot - 6)], fill=rgba(WOOD["d"]), width=2)
    # Eave drop-shadow cast from overhanging slate roof onto front facade
    d.rectangle([bx0 + 1, eave_y, bx1 - 1, eave_y + 4], fill=(12, 16, 26, 145))

    # Arched Iron-Banded Oak Front Doorway centered cleanly on facade
    dcx = x + w // 2
    dw_h = 11 if is_tavern else 8
    dh_v = 17 if is_tavern else min(15, facade_h - 3)
    d.rounded_rectangle([dcx - dw_h - 2, by_bot - dh_v - 2, dcx + dw_h + 2, by_bot], radius=dw_h, fill=rgba(SLATE["l"]), outline=rgba(SLATE["o"]))
    d.rounded_rectangle([dcx - dw_h, by_bot - dh_v, dcx + dw_h, by_bot], radius=dw_h - 2, fill=rgba(WOOD["b"]), outline=rgba(WOOD["o"]))
    for lx_p in range(dcx - dw_h + 3, dcx + dw_h - 1, 4):
        d.line([(lx_p, by_bot - dh_v + 2), (lx_p, by_bot - 1)], fill=rgba(WOOD["d"]))
    d.line([(dcx, by_bot - dh_v + 1), (dcx, by_bot - 1)], fill=rgba(WOOD["o"]))
    d.line([(dcx - dw_h + 1, by_bot - 7), (dcx + dw_h - 1, by_bot - 7)], fill=rgba((46, 52, 64)), width=1)
    d.point((dcx + 3, by_bot - 8), fill=rgba((242, 204, 88)))

    # Warm Glowing Amber Mullioned Windows flanking the doorway!
    def draw_win(wx_c, wy_c, ww=12, wh=9):
        wx0, wy0 = wx_c - ww // 2, wy_c - wh // 2
        d.rectangle([wx0 - 1, wy0 - 1, wx0 + ww + 1, wy0 + wh + 2], fill=rgba(WOOD["d"]), outline=rgba(WOOD["o"]))
        d.rectangle([wx0, wy0, wx0 + ww, wy0 + wh], fill=rgba((246, 194, 78)))
        d.rectangle([wx0 + 1, wy0 + 1, wx0 + ww - 2, wy0 + wh - 2], fill=rgba((255, 236, 146)))
        d.line([(wx_c, wy0), (wx_c, wy0 + wh)], fill=rgba(WOOD["o"]))
        d.line([(wx0, wy_c), (wx0 + ww, wy_c)], fill=rgba(WOOD["o"]))
        d.rectangle([wx0 - 2, wy0 + wh, wx0 + ww + 2, wy0 + wh + 2], fill=rgba(SLATE["hl"]), outline=rgba(SLATE["o"]))

    wy_mid = eave_y + facade_h // 2 + 1
    if is_tavern:
        for wx_t in (bx0 + 28, bx0 + 62, bx0 + 96, bx1 - 96, bx1 - 62, bx1 - 28):
            draw_win(wx_t, wy_mid, ww=14, wh=10)
    elif w >= 80:
        lw = dcx - dw_h - 6 - (bx0 + 6)
        rw_s = (bx1 - 6) - (dcx + dw_h + 6)
        if lw >= 14:
            draw_win(bx0 + 6 + lw // 2, wy_mid, ww=12, wh=9)
        if rw_s >= 14:
            draw_win(dcx + dw_h + 6 + rw_s // 2, wy_mid, ww=12, wh=9)

    # 2. Properly Angled 3/4-View Trapezoidal Hip Slate Roof (DARKER North slope, BRIGHT Sunlit South slope!)
    roof_top = y - 10
    roof_h = eave_y - roof_top + 2
    ridge_y = roof_top + max(10, int(roof_h * 0.34))
    hip_in = min(15, max(8, w // 9))
    ex0, ex1 = bx0 - 5, bx1 + 5
    rx0, rx1 = ex0 + hip_in, ex1 - hip_in

    # Shaded North back slope
    d.polygon([(ex0 + 2, roof_top + 4), (rx0, roof_top), (rx1, roof_top), (ex1 - 2, roof_top + 4), (ex1, ridge_y), (ex0, ridge_y)],
              fill=rgba(c_nd), outline=rgba(SLATE["o"]))
    # Angled West & East hip flanks
    d.polygon([(ex0, eave_y + 2), (rx0, ridge_y), (rx0, roof_top), (ex0 + 2, roof_top + 4)], fill=rgba(c_sl), outline=rgba(SLATE["o"]))
    d.polygon([(ex1, eave_y + 2), (rx1, ridge_y), (rx1, roof_top), (ex1 - 2, roof_top + 4)], fill=rgba(c_nm), outline=rgba(SLATE["o"]))
    # Bright sunlit South front slope
    d.polygon([(rx0, ridge_y), (rx1, ridge_y), (ex1, eave_y + 2), (ex0, eave_y + 2)], fill=rgba(c_sm), outline=rgba(SLATE["o"]))

    # Staggered alpine slate shingles on North slope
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
                d.line([(bx_a, sy + sh_h - 1), (bx_b, sy + sh_h - 1)], fill=rgba(SLATE["o"]))
                d.line([(bx_b, sy), (bx_b, sy + sh_h - 1)], fill=rgba(SLATE["o"]))

    # Sunlit South front slope shingles with bevel highlights & alpine moss flecks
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
                d.line([(bx_a, sy + sh_h - 1), (bx_b, sy + sh_h - 1)], fill=rgba(SLATE["o"]))
                d.line([(bx_b, sy), (bx_b, sy + sh_h - 1)], fill=rgba(SLATE["o"]))
                if rv > 0.91 and (bx_b - bx_a) >= 4:
                    d.point((bx_a + 2, sy + 1), fill=rgba((52, 92, 58)))

    # Diagonal hip-ridge trim beams + timber eave fascia + carved ridge crest with finials!
    d.line([(rx0, ridge_y), (ex0, eave_y + 2)], fill=rgba(SLATE["o"]), width=4)
    d.line([(rx0, ridge_y), (ex0, eave_y + 2)], fill=rgba(WOOD["l"]), width=2)
    d.line([(rx1, ridge_y), (ex1, eave_y + 2)], fill=rgba(SLATE["o"]), width=4)
    d.line([(rx1, ridge_y), (ex1, eave_y + 2)], fill=rgba(WOOD["d"]), width=2)
    d.rectangle([ex0, eave_y, ex1, eave_y + 3], fill=rgba(WOOD["b"]), outline=rgba(WOOD["o"]))
    d.line([(ex0 + 1, eave_y + 1), (ex1 - 1, eave_y + 1)], fill=rgba(WOOD["hl"]))
    d.rectangle([rx0 - 1, ridge_y - 2, rx1 + 1, ridge_y + 2], fill=rgba(WOOD["l"]), outline=rgba(WOOD["o"]))
    d.line([(rx0, ridge_y - 1), (rx1, ridge_y - 1)], fill=rgba(WOOD["hl"]))
    for fx_r in (rx0, rx1):
        d.rectangle([fx_r - 2, ridge_y - 4, fx_r + 2, ridge_y + 1], fill=rgba((186, 152, 82)), outline=rgba(WOOD["o"]))
        d.point((fx_r, ridge_y - 3), fill=rgba((246, 224, 134)))

    # 3. Proud 3D Slate Stone Chimney(s) rising above roof ridge with cast shadow!
    chimneys = [rx0 + 48, rx1 - 58] if is_tavern else [rx1 - 20]
    for chx in chimneys:
        d.rectangle([chx + 3, roof_top + 8, chx + 16, roof_top + 13], fill=(10, 14, 24, 125))
        d.rectangle([chx, roof_top - 7, chx + 12, roof_top + 11], fill=rgba(SLATE["b"]), outline=rgba(SLATE["o"]), width=1)
        d.rectangle([chx + 1, roof_top - 6, chx + 5, roof_top + 10], fill=rgba(SLATE["l"]))
        d.line([(chx + 1, roof_top - 1), (chx + 11, roof_top - 1)], fill=rgba(SLATE["d"]))
        d.line([(chx + 1, roof_top + 5), (chx + 11, roof_top + 5)], fill=rgba(SLATE["d"]))
        d.rectangle([chx - 1, roof_top - 9, chx + 13, roof_top - 5], fill=rgba(SLATE["hl"]), outline=rgba(SLATE["o"]))
        d.rectangle([chx + 2, roof_top - 8, chx + 10, roof_top - 6], fill=rgba(SLATE["o"]))

    roof_img.alpha_composite(spr_r, (rx_a, ry_a))
    if depth is not None:
        depth.add_sprite(spr_r, rx_a, ry_a, base_y=y + h - 1, channel="roof", snow="roof")


def stamp_building(ground, roof_img, sprite, x, y, depth=None, th=None):
    """Composites a finished open-roof building sprite onto ground with frayed dirt apron, hard-pixel shadow, corner clumps + roof."""
    w, h = sprite.size
    th = th or DUSK_THEMES["glade"]
    blade_cols = (th["blade_dark"], th["blade_mid"], th["blade_hi"])
    # Alpine dark slate-loam apron blending cleanly between mossy pine turf & slate cobblestones
    dusk_dirt = {
        "b": (82, 74, 72) if th is DUSK_THEMES["glade"] else (106, 94, 82),
        "l": (102, 94, 90) if th is DUSK_THEMES["glade"] else (128, 114, 98),
        "d": (58, 54, 56) if th is DUSK_THEMES["glade"] else (76, 68, 62),
        "edge": (44, 48, 52) if th is DUSK_THEMES["glade"] else (60, 58, 54),
    }
    g_arr = np.asarray(ground)
    water_m = (g_arr[:, :, 2].astype(np.int16) > g_arr[:, :, 0].astype(np.int16) + 20) & (g_arr[:, :, 2] > 64)
    ps.paint_building_dirt_apron(
        ground, x, y, w, h,
        dirt_tones=dusk_dirt, blade_cols=blade_cols,
        seed=x * 13 + y * 7, water_mask=water_m,
        pad_x=5, pad_top=3, pad_bot=6,
    )
    ps.stamp_hard_pixel_shadow(ground, sprite, x, y, off=(4, 5), shadow_col=(10, 18, 28, 128))
    ground.alpha_composite(sprite, (x, y))
    if depth is not None:
        depth.add_building_walls(
            sprite, x, y,
            door_ranges=[(w // 2 - 16, w // 2 + 16)],
            back_h=13, front_h=8,
        )
    ps.draw_building_grounding_clumps(
        ground, x, y, w, h,
        blade_cols=blade_cols, moss_cols=th["moss"],
        rock_cols=(SLATE["d"], SLATE["b"], SLATE["hl"]),
        flower_cols=[(198, 226, 246), (236, 224, 168), (168, 152, 224)],
        seed=x * 19 + y * 11, door_half=16, depth=depth, outl=OUTL,
    )
    draw_pitched_slate_roof(roof_img, x, y, w, h, depth=depth)
    return ground


# --------------------------------------------------------------------------
# 4. Authentic Bespoke Workplace Builders (Each is a True Textured RPG Asset!)
# --------------------------------------------------------------------------
def build_smokehouse():
    # Garrick's Smokehouse & Butchery (120x84)
    c = build_cabin_sprite(120, 84, seed=2)
    c = place(c, spr_rug(36, 18, (112, 52, 46), (174, 114, 72)), 42, 46, shadow=False)
    c = place(c, spr_hearth(22, 22), 10, 4)
    c = place(c, oga_prop("wall_axe"), 40, 7, shadow=False)
    c = place(c, spr_meat_rack(), 56, 18)
    c = place(c, spr_meat_rack(), 84, 18)
    c = place(c, spr_butcher_block(), 14, 34)
    c = place(c, spr_table(32, 11, [("meat", 4, 2), ("meat", 18, 2)]), 44, 42)
    c = place(c, spr_barrel(), 12, 56)
    c = place(c, spr_barrel(), 98, 42)
    c = place(c, spr_crate(), 98, 58)
    return c


def build_bakery():
    # Vesper's Night-Bakery (124x84)
    c = build_cabin_sprite(124, 84, seed=3)
    c = place(c, oga_prop("rug_crimson"), 38, 42, shadow=False)
    c = place(c, spr_bread_oven(), 10, 4)
    c = place(c, ps.load_oga_exp1_prop("banner_red"), 58, 4, shadow=False)
    c = place(c, spr_wardrobe(22, 22), 92, 4)
    c = place(c, spr_table(42, 12, [("bread", 4, 2), ("bread", 16, 2), ("bread", 28, 2)]), 46, 20)
    c = place(c, ps.load_oga_exp1_prop("plate_stack"), 76, 17, shadow=False)
    c = place(c, oga_prop("chair_up"), 60, 34)
    c = place(c, spr_flour_sack(), 12, 42)
    c = place(c, spr_flour_sack(), 23, 44)
    c = place(c, spr_flour_sack(), 12, 56)
    c = place(c, ps.load_oga_exp1_prop("amphora"), 94, 30)
    c = place(c, spr_barrel(), 102, 54)
    c = place(c, spr_crate(), 90, 56)
    return c


def build_weaver_chandler():
    # Linnea's Weaver & Chandler Hall (124x84)
    c = build_cabin_sprite(124, 84, seed=4)
    c = place(c, oga_prop("rug_emerald"), 38, 42, shadow=False)
    c = place(c, oga_prop("bookshelf"), 46, 1)
    c = place(c, spr_weaving_loom(), 10, 18)
    c = place(c, spr_spinning_wheel(), 12, 46)
    c = place(c, spr_candle_rack(), 72, 16)
    c = place(c, spr_cauldron((214, 174, 72), (252, 228, 136)), 96, 22)  # melted golden beeswax vat!
    c = place(c, spr_table(32, 11, [("candle", 4, 1), ("candle", 12, 1), ("scroll", 19, 2)]), 46, 38)
    c = place(c, oga_prop("chair_up"), 56, 52)
    c = place(c, spr_crate(), 102, 56)
    c = place(c, spr_barrel(), 90, 54)
    return c


def build_tannery():
    # Orrin & Yrsa's Tannery & Leatherworks (130x84)
    c = build_cabin_sprite(130, 84, seed=5)
    c = place(c, spr_rug(44, 20, (112, 72, 48), (176, 126, 78)), 43, 46, shadow=False)
    c = place(c, oga_prop("bookshelf"), 54, 1)
    c = place(c, oga_prop("wall_axe"), 96, 6, shadow=False)
    c = place(c, spr_hide_frame((176, 118, 70)), 10, 18)
    c = place(c, spr_hide_frame((126, 82, 52)), 98, 18)
    c = place(c, spr_table(44, 12, [("boots", 4, 2), ("scroll", 20, 2), ("lantern", 34, 2)]), 42, 32)
    c = place(c, oga_prop("chair_up"), 58, 46)
    c = place(c, spr_leather_rolls(), 12, 56)
    c = place(c, spr_chest(), 32, 58)
    c = place(c, spr_barrel(), 108, 54)
    return c


def build_smithy():
    # Torin's Night-Smithy (144x92) — ashlar stone forge matching Widgetwick's house_forge.png!
    c = build_cabin_sprite(144, 92, stone_walls=True, stone_floor=True, seed=7)
    c = place(c, spr_rug(36, 18, (112, 52, 48), (186, 122, 76)), 54, 58, shadow=False)
    c = place(c, spr_furnace(), 10, 4)
    c = place(c, oga_prop("armor_stand"), 52, 2)
    c = place(c, oga_prop("wall_sword"), 76, 6, shadow=False)
    c = place(c, oga_prop("wall_axe"), 102, 5, shadow=False)
    c = place(c, oga_prop("torch_wall"), 126, 6, shadow=False)
    c = place(c, spr_anvil_on_stump(), 52, 34)
    c = place(c, spr_quench_trough(), 108, 28)
    c = place(c, spr_weapon_rack(), 108, 56)
    c = place(c, spr_barrel(), 12, 36)
    c = place(c, spr_table(26, 11, [("lantern", 4, 2), ("mug", 16, 3)]), 12, 56)
    c = place(c, spr_crate(), 88, 66)
    return c


def build_gristmill():
    # Waterwheel Gristmill (108x82)
    c = build_cabin_sprite(108, 82, seed=8)
    c = place(c, spr_rug(28, 16, (158, 134, 92), (112, 88, 58), oval=True), 40, 48, shadow=False)
    c = place(c, spr_millstone(), 12, 20)
    c = place(c, spr_wardrobe(20, 22), 76, 4)
    c = place(c, spr_flour_sack(), 44, 22)
    c = place(c, spr_flour_sack(), 56, 22)
    c = place(c, spr_flour_sack(), 50, 32)
    c = place(c, spr_table(24, 11, [("scroll", 3, 2), ("lantern", 16, 2)]), 72, 34)
    c = place(c, spr_crate(), 12, 56)
    c = place(c, spr_barrel(), 86, 56)
    return c


def build_apothecary():
    # Sylvi's Moon-Apothecary & Healer's Infirmary (134x102)
    c = build_cabin_sprite(134, 102, seed=10)
    c = place(c, oga_prop("rug_emerald"), 42, 54, shadow=False)
    c = place(c, oga_prop("bookshelf"), 12, 1)
    c = place(c, ps.load_oga_exp1_prop("banner_green"), 36, 4, shadow=False)
    c = place(c, oga_prop("bookshelf"), 102, 1)
    c = place(c, spr_hearth(20, 20), 57, 3)
    c = place(c, spr_cauldron((56, 198, 174), (154, 248, 236)), 38, 24)
    c = place(c, spr_table(38, 12, [("potion", 4, 2), ("potion", 13, 2), ("scroll", 23, 2)]), 48, 42)
    c = place(c, ps.load_oga_exp1_prop("flask_round"), 74, 34, shadow=False)
    c = place(c, oga_prop("chair_up"), 61, 56)
    c = place(c, spr_bed((148, 62, 66), 18, 25), 105, 36)  # Healer's infirmary recovery bed
    c = place(c, ps.load_oga_exp1_prop("plant_fern"), 12, 30)
    c = place(c, ps.load_oga_exp1_prop("amphora"), 34, 68)
    c = place(c, spr_chest(), 14, 74)
    c = place(c, spr_barrel(), 110, 72)
    return c


def build_observatory():
    # Nyx's Lunar Observatory (130x100) — stone walls, indigo star-slate, brass astrolabe & telescope!
    c = build_cabin_sprite(130, 100, stone_walls=True, indigo_floor=True, seed=11)
    d = ImageDraw.Draw(c, "RGBA")
    ocx, ocy = 65, 56
    # Inlaid brass & moonstone celestial mosaic on floor
    d.ellipse([ocx - 24, ocy - 16, ocx + 24, ocy + 16], fill=rgba((46, 62, 98)), outline=rgba((224, 190, 98)), width=2)
    d.ellipse([ocx - 14, ocy - 9, ocx + 14, ocy + 9], outline=rgba((148, 204, 246)), width=1)
    d.line([(ocx - 22, ocy), (ocx + 22, ocy)], fill=rgba((186, 158, 86)))
    d.line([(ocx, ocy - 14), (ocx, ocy + 14)], fill=rgba((186, 158, 86)))
    c = place(c, oga_prop("bookshelf"), 12, 1)
    c = place(c, oga_prop("bookshelf"), 98, 1)
    c = place(c, ps.load_oga_exp1_prop("banner_blue"), 57, 4, shadow=False)
    c = place(c, oga_prop("torch_wall"), 42, 6, shadow=False)
    c = place(c, oga_prop("torch_wall"), 84, 6, shadow=False)
    c = place(c, spr_telescope(), 54, 40)
    c = place(c, spr_table(26, 11, [("scroll", 4, 2), ("candle", 18, 1)]), 12, 68)
    c = place(c, ps.load_oga_exp1_prop("book_open"), 15, 65, shadow=False)
    c = place(c, oga_prop("chair_up"), 20, 50)
    c = place(c, spr_chest(), 102, 72)
    return c


def build_tavern():
    # "The Silver Pail" Tavern (220x118) — full alpine lodge with OGA tables, chairs, rugs & hearth!
    c = build_cabin_sprite(220, 118, door_x=96, door_w=28, seed=12)
    c = place(c, oga_prop("rug_crimson"), 86, 60, shadow=False)
    c = place(c, oga_prop("rug_emerald"), 154, 48, shadow=False)
    c = place(c, spr_hearth(24, 22), 184, 3)
    c = place(c, oga_prop("bookshelf"), 14, 1)
    c = place(c, oga_prop("bookshelf"), 56, 1)
    c = place(c, ps.load_oga_exp1_prop("banner_red"), 86, 4, shadow=False)
    c = place(c, oga_prop("wall_axe"), 118, 7, shadow=False)
    c = place(c, ps.load_oga_exp1_prop("banner_green"), 136, 4, shadow=False)
    c = place(c, oga_prop("torch_wall"), 154, 6, shadow=False)
    # Full oak tavern bar counter with foaming mugs, wine bottles, stacked plates & stools
    c = place(c, spr_table(116, 12, [("mug", 10, 3), ("mug", 36, 3), ("mug", 64, 3), ("bread", 88, 3), ("lantern", 104, 2)]), 16, 28)
    c = place(c, ps.load_oga_exp1_prop("bottle_red"), 39, 19, shadow=False)
    c = place(c, ps.load_oga_exp1_prop("bottle_green"), 47, 19, shadow=False)
    c = place(c, ps.load_oga_exp1_prop("plate_stack"), 90, 23, shadow=False)
    for sx in (24, 46, 68, 90, 112):
        c = place(c, spr_stool(), sx, 46)
    # Three cozy dining areas using real OGA round tables & chairs!
    for idx_t, (tx, ty) in enumerate(((26, 74), (88, 74), (156, 74))):
        c = place(c, oga_prop("round_table"), tx, ty)
        c = place(c, oga_prop("chair_left"), tx - 11, ty + 1)
        c = place(c, oga_prop("chair_right"), tx + 19, ty + 1)
        if idx_t == 0:
            c = place(c, ps.load_oga_exp1_prop("bowl_stew"), tx + 4, ty + 2, shadow=False)
        elif idx_t == 1:
            c = place(c, ps.load_oga_exp1_prop("candlestick"), tx + 6, ty - 2, shadow=False)
        else:
            c = place(c, ps.load_oga_exp1_prop("cup_tea"), tx + 4, ty + 2, shadow=False)
    c = place(c, ps.load_oga_exp1_prop("plant_flowers"), 190, 70)
    c = place(c, spr_barrel(), 196, 32)
    c = place(c, spr_barrel(), 196, 48)
    return c


def build_packhall():
    # Grand Pack Hall (186x110) — monumental council longhouse!
    c = build_cabin_sprite(186, 110, door_x=79, door_w=28, seed=13)
    c = place(c, oga_prop("rug_crimson"), 45, 44, shadow=False)
    c = place(c, oga_prop("rug_crimson"), 93, 44, shadow=False)
    c = place(c, spr_hearth(26, 22), 80, 3)
    c = place(c, oga_prop("wall_sword"), 52, 7, shadow=False)
    c = place(c, oga_prop("wall_axe"), 116, 6, shadow=False)
    c = place(c, oga_prop("bookshelf"), 14, 1)
    c = place(c, oga_prop("bookshelf"), 152, 1)
    c = place(c, oga_prop("torch_wall"), 42, 6, shadow=False)
    c = place(c, oga_prop("torch_wall"), 140, 6, shadow=False)
    # Grand twin knotwork council tables + real OGA chairs!
    c = place(c, oga_prop("knotwork_table"), 62, 46)
    c = place(c, oga_prop("knotwork_table"), 94, 46)
    c = place(c, ps.load_oga_exp1_prop("book_open"), 85, 48, shadow=False)
    c = place(c, ps.load_oga_exp1_prop("candlestick"), 67, 42, shadow=False)
    for cx_c in (68, 86, 104):
        c = place(c, oga_prop("chair_down"), cx_c, 28)
        c = place(c, oga_prop("chair_up"), cx_c, 66)
    c = place(c, oga_prop("chair_left"), 50, 48)
    c = place(c, oga_prop("chair_right"), 126, 48)
    c = place(c, spr_chest(), 14, 82)
    c = place(c, spr_chest(), 156, 82)
    c = place(c, ps.load_oga_exp1_prop("amphora"), 14, 56)
    c = place(c, ps.load_oga_exp1_prop("plant_fern"), 158, 54)
    c = place(c, spr_barrel(), 14, 42)
    c = place(c, spr_barrel(), 160, 42)
    return c


def build_carpenter():
    # Carpenter's Workshop (138x94)
    c = build_cabin_sprite(138, 94, seed=14)
    c = place(c, spr_rug(36, 18, (86, 112, 130), (144, 174, 192)), 51, 56, shadow=False)
    c = place(c, spr_wardrobe(22, 22), 58, 4)
    c = place(c, oga_prop("wall_axe"), 22, 7, shadow=False)
    c = place(c, oga_prop("wall_axe"), 102, 7, shadow=False)
    # Heavy joinery bench with planed timber planks & blueprints
    c = place(c, spr_table(46, 12, [("plank", 4, 2), ("scroll", 22, 2), ("lantern", 36, 2)]), 46, 34)
    c = place(c, oga_prop("chair_up"), 64, 48)
    c = place(c, spr_table(26, 10, [("plank", 6, 2)]), 12, 28)
    c = place(c, spr_crate(), 12, 64)
    c = place(c, spr_chest(), 108, 64)
    c = place(c, spr_barrel(), 114, 30)
    return c


def build_home_cottage(w, h, q1, q2, rug_base, rug_border, variant=0, layout="classic", q3=None):
    """Widgetwick-quality residential cottage with varied separated bedroom layouts & optional 3rd child cot for family homes!"""
    c = build_cabin_sprite(w, h, door_w=22, seed=100 + variant * 13)
    cx = w // 2

    def _bed_sprite(quilt):
        return spr_bed(quilt, 18, 25)

    def _cot_sprite(quilt):
        return spr_bed(quilt, 15, 20)

    def _back_piece(px_c):
        if variant % 3 == 0:
            return place(c, spr_hearth(18, 20), px_c - 9, 3)
        elif variant % 3 == 1:
            return place(c, spr_wardrobe(20, 22), px_c - 10, 3)
        return place(c, oga_prop("bookshelf"), px_c - 10, 1)

    t_items = [("candle", 4, 1), ("mug", 11, 3)] if (variant % 2 == 0) else [("bread", 3, 2), ("lantern", 13, 2)]

    if layout == "diag_lr":
        # Diagonal: Bed 1 upper-left, Bed 2 lower-right; hearth/wardrobe/bookshelf upper-right, table center!
        c = place(c, oga_prop("rug_crimson") if (w >= 112 and variant % 2 == 0) else spr_rug(34, 18, rug_base, rug_border, oval=True), cx - 20, 38, shadow=False)
        c = _back_piece(w - 28)
        c = place(c, _bed_sprite(q1), 10, 22)
        c = place(c, _bed_sprite(q2), w - 28, h - 37)
        c = place(c, spr_table(20, 10, t_items), cx - 10, 28)
        c = place(c, spr_stool(), cx - 4, 42)
        c = place(c, spr_chest(14, 10), 11, h - 22)

    elif layout == "diag_rl":
        # Diagonal: Bed 1 upper-right, Bed 2 lower-left; hearth/wardrobe/bookshelf upper-left, table center!
        c = place(c, oga_prop("rug_emerald") if (w >= 112 and variant % 2 == 0) else spr_rug(34, 18, rug_base, rug_border, oval=True), cx - 20, 38, shadow=False)
        c = _back_piece(28)
        c = place(c, _bed_sprite(q1), w - 28, 22)
        c = place(c, _bed_sprite(q2), 10, h - 37)
        c = place(c, spr_table(20, 10, t_items), cx - 10, 28)
        c = place(c, spr_stool(), cx - 4, 42)
        c = place(c, spr_crate(10, 10), w - 22, h - 22)

    elif layout in ("family_3", "family_3_se", "family_3_sw"):
        # 3-Person Family Cottage: 2 parent beds on opposite walls (NW & NE) + cozy Child Cot (SE or SW)!
        c = place(c, oga_prop("rug_emerald") if variant % 2 == 0 else oga_prop("rug_crimson"), cx - 24, 38, shadow=False)
        c = _back_piece(cx)
        c = place(c, _bed_sprite(q1), 10, 22)
        c = place(c, _bed_sprite(q2), w - 28, 22)
        c = place(c, spr_table(20, 10, t_items), cx - 10, 30)
        c = place(c, spr_stool(), cx - 4, 44)
        cot_se = (layout == "family_3_se") or (layout == "family_3" and variant == 2)
        if cot_se:  # child cot lower-right, chest lower-left
            c = place(c, _cot_sprite(q3 or (118, 178, 198)), w - 26, h - 34)
            c = place(c, spr_chest(14, 10), 11, h - 22)
        else:  # child cot lower-left, chest/plant lower-right
            c = place(c, _cot_sprite(q3 or (186, 134, 78)), 12, h - 34)
            c = place(c, spr_potted_plant() if layout == "family_3_sw" else spr_chest(14, 10), w - 21 if layout == "family_3_sw" else w - 26, h - 24 if layout == "family_3_sw" else h - 22)

    else:  # classic — separated NW & NE beds with central hearth/rug/table between them
        c = place(c, spr_rug(34, 18, rug_base, rug_border, oval=(variant % 2 == 1)), cx - 17, 42, shadow=False)
        c = _back_piece(cx)
        c = place(c, _bed_sprite(q1), 10, 22)
        c = place(c, _bed_sprite(q2), w - 28, 22)
        c = place(c, spr_table(20, 10, t_items), cx - 10, 30)
        c = place(c, oga_prop("chair_up") if variant % 2 == 0 else spr_stool(), cx - 5, 43)
        c = place(c, spr_chest(14, 10), 11, h - 22)
        c = place(c, spr_potted_plant() if variant % 3 == 2 else spr_barrel(10, 12), w - 22, h - 24)
    return c


def draw_watchtower(ground, canopy, wx=124, wy=186):
    """Monumental 3-Story Alpine Stone & Half-Timber Moon-Bell Watchtower (136px tall: y=76..218).

    Crafted to match Widgetwick's Monumental 3-Story Grand Windmill:
    - Volumetric cylindrical/octagonal tapering dressed-granite shaft with per-pixel lighting
    - Stepped cobblestone foundation plinth & deep ground shadow
    - West guardhouse timber supply deck with blazing wrought-iron signal brazier & crates
    - East exterior timber staircase climbing up to the 2nd-story Lookout Gallery
    - Cantilevered 2nd-story timber Lookout Balcony (front railing placed on `canopy` so the
      Moon-Bell Watchman stands physically BEHIND the balustrade while on duty!)
    - 3rd-story open arched stone Belfry chamber housing a sculpted 3D Brass Moon-Bell & pull-rope
    - Steep faceted blue-slate octagonal spire crowned with a golden Crescent-Moon weathervane
    """
    d = ImageDraw.Draw(ground, "RGBA")
    dc = ImageDraw.Draw(canopy, "RGBA")

    # 0. Soft ground cast shadow
    d.ellipse([wx - 48, wy + 16, wx + 46, wy + 38], fill=(10, 16, 26, 135))

    # 1. Attached West Guardhouse Supply Deck & Wrought-Iron Signal Brazier (wx-52..wx-24, wy+2..wy+28)
    d.rectangle([wx - 52, wy + 4, wx - 24, wy + 28], fill=rgba(WOOD["dd"]), outline=rgba(OUTL))
    d.rectangle([wx - 51, wy + 5, wx - 25, wy + 23], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    for py_dk in range(wy + 8, wy + 23, 4):
        d.line([(wx - 50, py_dk), (wx - 26, py_dk)], fill=rgba(WOOD["d"]))
        d.line([(wx - 50, py_dk + 1), (wx - 26, py_dk + 1)], fill=rgba(WOOD["l"]))
    # Blazing wrought-iron signal brazier on west deck (center at wx-40, wy+12 -> 84, 198; live CraftPix flame in QML!)
    bx, by = wx - 40, wy + 12
    d.ellipse([bx - 8, by - 4, bx + 8, by + 6], fill=rgba(SLATE["o"]))
    d.ellipse([bx - 7, by - 6, bx + 7, by + 3], fill=rgba(SLATE["d"]), outline=rgba(SLATE["o"]))
    d.ellipse([bx - 5, by - 5, bx + 5, by + 1], fill=rgba((198, 62, 22)))
    d.ellipse([bx - 3, by - 4, bx + 3, by], fill=rgba((246, 134, 36)))

    # 2. East Exterior Timber Watchtower Staircase (wx+22..wx+38, wy-14..wy+26) climbing up to Lookout Gallery!
    for sy_st in range(wy - 12, wy + 25, 4):
        frac = (sy_st - (wy - 12)) / 36.0
        sx0 = int(wx + 20 + frac * 6)
        sx1 = sx0 + 13
        d.rectangle([sx0, sy_st, sx1, sy_st + 3], fill=rgba(WOOD["l"]), outline=rgba(OUTL))
        d.line([(sx0 + 1, sy_st + 1), (sx1 - 1, sy_st + 1)], fill=rgba(WOOD["hl"]))
    # Stair outer stringer & handrail
    d.line([(wx + 33, wy - 14), (wx + 39, wy + 24)], fill=rgba(WOOD["d"]), width=2)
    d.line([(wx + 34, wy - 20), (wx + 40, wy + 18)], fill=rgba(WOOD["hl"]), width=1)
    for post_y in (wy - 12, wy, wy + 12, wy + 22):
        frac = (post_y - (wy - 12)) / 36.0
        px_s = int(wx + 33 + frac * 6)
        d.line([(px_s, post_y - 6), (px_s, post_y + 2)], fill=rgba(WOOD["b"]), width=2)

    # 3. Wide Stepped Cobblestone Octagonal Foundation Plinth (wx-34..wx+34, wy+18..wy+34)
    d.ellipse([wx - 34, wy + 20, wx + 34, wy + 35], fill=rgba(SLATE["o"]))
    d.ellipse([wx - 33, wy + 19, wx + 33, wy + 33], fill=rgba(SLATE["d"]), outline=rgba(SLATE["o"]))
    d.ellipse([wx - 30, wy + 16, wx + 30, wy + 30], fill=rgba(SLATE["b"]), outline=rgba(SLATE["mortar"]))

    # 4. 3-Story Tapering Volumetric Cylindrical Granite & Half-Timber Shaft (wy-66..wy+26 = 92px shaft)
    # 1st Story Battered Granite Base (wy-12..wy+26, hw: 24 -> 30) + 2nd/3rd Story Upper Tower (wy-66..wy-12, hw: 18 -> 24)
    for yy_t in range(wy - 66, wy + 26):
        if yy_t < wy - 12:
            t_frac = (yy_t - (wy - 66)) / 54.0
            hw = int(round(18 + t_frac * 6.0))
        else:
            t_frac = (yy_t - (wy - 12)) / 38.0
            hw = int(round(24 + t_frac * 6.0))
        for xx_t in range(wx - hw, wx + hw + 1):
            x_rel = (xx_t - wx) / float(max(1, hw))
            if yy_t >= wy - 12:
                # 1st Story: Heavy dressed dark alpine granite
                if x_rel < -0.35:
                    c_st = (144, 154, 174)
                elif x_rel < 0.15:
                    c_st = (114, 124, 144)
                elif x_rel < 0.58:
                    c_st = (84, 94, 114)
                else:
                    c_st = (58, 66, 84)
            else:
                # 2nd & 3rd Stories: Moonlit pale alpine ashlar stone
                if x_rel < -0.35:
                    c_st = (168, 178, 198)
                elif x_rel < 0.15:
                    c_st = (138, 148, 168)
                elif x_rel < 0.58:
                    c_st = (104, 114, 134)
                else:
                    c_st = (74, 82, 102)
            row_m = (yy_t - (wy - 66)) // 6
            if (yy_t - (wy - 66)) % 6 == 0 or ((xx_t + row_m * 5) % 9 == 0 and abs(x_rel) < 0.88):
                c_st = shade(c_st, 0.78)
            d.point((xx_t, yy_t), fill=rgba(c_st))
    # Crisp outer silhouette
    d.polygon([
        (wx - 30, wy + 25), (wx - 24, wy - 12), (wx - 18, wy - 66),
        (wx + 18, wy - 66), (wx + 24, wy - 12), (wx + 30, wy + 25)
    ], outline=rgba(OUTL))

    # Heavy vertical & horizontal dark-walnut half-timber framing & iron-bolted collar bands
    for tx_b in (-12, 12):
        d.line([(wx + tx_b, wy - 64), (wx + int(tx_b * 1.25), wy - 14)], fill=rgba(WOOD["dd"]), width=2)
    for by_band, bhw in ((wy - 39, 21), (wy - 14, 24), (wy + 10, 27)):
        d.rectangle([wx - bhw, by_band, wx + bhw, by_band + 3], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
        d.line([(wx - bhw + 1, by_band + 1), (wx + 2, by_band + 1)], fill=rgba(WOOD["hl"]))

    # 5. Cantilevered 2nd-Story Timber Lookout Gallery / Parapet Floor (base layer — Watchman walks ON this!)
    # Gallery floor sits at wy-18..wy-12 (y=168..174), width 66px (wx-33..wx+33)
    d.rectangle([wx - 33, wy - 17, wx + 33, wy - 12], fill=rgba(WOOD["l"]), outline=rgba(OUTL))
    d.line([(wx - 32, wy - 16), (wx + 32, wy - 16)], fill=rgba(WOOD["hl"]))
    # Diagonal heavy timber support struts underneath balcony
    for sx_br in (-27, -17, -7, 7, 17, 27):
        d.line([(wx + sx_br, wy - 12), (wx + int(sx_br * 0.82), wy - 3)], fill=rgba(WOOD["dd"]), width=2)
        d.line([(wx + sx_br - 1, wy - 12), (wx + int(sx_br * 0.82) - 1, wy - 4)], fill=rgba(WOOD["b"]), width=1)
    # Front Balcony Balustrade Railing drawn on CANOPY layer so the Watchman stands BEHIND the rail!
    for sx_br in (-30, -20, -10, 0, 10, 20, 30):
        dc.rectangle([wx + sx_br - 1, wy - 24, wx + sx_br + 1, wy - 16], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
        dc.point((wx + sx_br, wy - 23), fill=rgba(END["b"]))
    dc.rectangle([wx - 32, wy - 24, wx + 32, wy - 22], fill=rgba(WOOD["hl"]), outline=rgba(OUTL))
    dc.line([(wx - 31, wy - 23), (wx + 31, wy - 23)], fill=rgba(END["l"]))
    dc.line([(wx - 31, wy - 19), (wx + 31, wy - 19)], fill=rgba(WOOD["d"]))

    # 6. 1st-Floor Grand Double-Leaf Arched Oak Doorway + Iron Hinges & Brass Rings (wy+4..wy+27)
    d.rounded_rectangle([wx - 10, wy + 3, wx + 10, wy + 27], radius=6, fill=rgba(SLATE["l"]), outline=rgba(OUTL))
    d.rounded_rectangle([wx - 8, wy + 5, wx + 8, wy + 27], radius=5, fill=rgba(WOOD["dd"]), outline=rgba(OUTL))
    d.rounded_rectangle([wx - 6, wy + 7, wx + 6, wy + 26], radius=4, fill=rgba(WOOD["b"]))
    d.line([(wx, wy + 7), (wx, wy + 26)], fill=rgba(WOOD["o"]), width=2)
    d.line([(wx - 6, wy + 15), (wx + 6, wy + 15)], fill=rgba(SLATE["d"]))
    d.line([(wx - 6, wy + 21), (wx + 6, wy + 21)], fill=rgba(SLATE["d"]))
    d.point((wx - 2, wy + 18), fill=rgba((242, 204, 92)))
    d.point((wx + 2, wy + 18), fill=rgba((242, 204, 92)))

    # 7. 2nd-Floor Warm Glowing Guardhouse Watch-Window (wy-35..wy-23)
    d.rounded_rectangle([wx - 5, wy - 35, wx + 5, wy - 23], radius=2, fill=rgba(WOOD["dd"]), outline=rgba(OUTL))
    d.rectangle([wx - 3, wy - 33, wx + 3, wy - 25], fill=rgba((246, 186, 82)))
    d.rectangle([wx - 2, wy - 32, wx + 2, wy - 26], fill=rgba((255, 224, 132)))
    d.line([(wx, wy - 33), (wx, wy - 25)], fill=rgba(WOOD["d"]))
    d.line([(wx - 3, wy - 29), (wx + 3, wy - 29)], fill=rgba(WOOD["d"]))

    # 8. 3rd-Story Open Arched Stone Belfry Chamber & Sculpted 3D Brass Moon-Bell (wy-64..wy-42)
    d.rounded_rectangle([wx - 12, wy - 62, wx + 12, wy - 41], radius=5, fill=rgba((18, 22, 36)), outline=rgba(OUTL))
    # Stone belfry side piers & heavy oak bell-yoke beam
    d.rectangle([wx - 14, wy - 62, wx - 11, wy - 41], fill=rgba(SLATE["l"]), outline=rgba(OUTL))
    d.rectangle([wx + 11, wy - 62, wx + 14, wy - 41], fill=rgba(SLATE["d"]), outline=rgba(OUTL))
    d.rectangle([wx - 11, wy - 60, wx + 11, wy - 57], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    # Sculpted 3D Brass Moon-Bell hanging from yoke!
    d.polygon([
        (wx - 4, wy - 56), (wx + 4, wy - 56),
        (wx + 6, wy - 49), (wx + 8, wy - 45),
        (wx - 8, wy - 45), (wx - 6, wy - 49)
    ], fill=rgba((214, 166, 56)), outline=rgba(WOOD["o"]))
    d.polygon([(wx - 3, wy - 55), (wx + 1, wy - 55), (wx + 1, wy - 46), (wx - 6, wy - 46)], fill=rgba((246, 208, 96)))
    d.line([(wx - 3, wy - 54), (wx - 5, wy - 47)], fill=rgba((255, 244, 178)))
    d.ellipse([wx - 2, wy - 45, wx + 2, wy - 42], fill=rgba((168, 122, 38)), outline=rgba(WOOD["o"]))  # clapper
    # Bell pull-rope running down to the lookout gallery
    d.line([(wx + 8, wy - 56), (wx + 9, wy - 19)], fill=rgba((204, 174, 118)))

    # 9. Monumental Steep Faceted Shingled Blue-Slate Spire Roof (wy-102..wy-64)
    d.ellipse([wx - 24, wy - 67, wx + 24, wy - 60], fill=rgba(OUTL))
    d.polygon([
        (wx - 24, wy - 64), (wx + 24, wy - 64),
        (wx + 18, wy - 76), (wx + 10, wy - 89), (wx, wy - 101),
        (wx - 10, wy - 89), (wx - 18, wy - 76)
    ], fill=rgba(ROOF_SLATE[0]), outline=rgba(OUTL))
    # Midtone & moonlit left roof facets
    d.polygon([
        (wx - 22, wy - 65), (wx + 4, wy - 65),
        (wx + 2, wy - 98), (wx - 9, wy - 88), (wx - 16, wy - 76)
    ], fill=rgba(ROOF_SLATE[1]))
    d.polygon([
        (wx - 20, wy - 65), (wx - 4, wy - 65),
        (wx - 1, wy - 97), (wx - 9, wy - 88), (wx - 15, wy - 76)
    ], fill=rgba(ROOF_SLATE[2]))
    d.line([(wx - 19, wy - 66), (wx - 1, wy - 98)], fill=rgba(ROOF_SLATE[3]))
    # Horizontal slate shingle courses
    for ry_s, hw_w in ((-69, 20), (-74, 17), (-79, 14), (-84, 11), (-89, 8), (-94, 4)):
        d.line([(wx - hw_w, wy + ry_s), (wx + hw_w, wy + ry_s)], fill=rgba((22, 30, 46)))
    # Wrought-iron & golden Crescent-Moon weathervane finial at wy-109 (y=77)
    d.line([(wx, wy - 101), (wx, wy - 110)], fill=rgba((236, 202, 92)), width=2)
    d.arc([wx - 5, wy - 113, wx + 4, wy - 104], 120, 310, fill=rgba((255, 232, 134)), width=2)

    # 10. Ground-level supply barrel & crates beside the foundation plinth
    ground = place(ground, spr_barrel(10, 12), wx - 36, wy + 16)
    ground = place(ground, spr_crate(10, 10), wx - 24, wy + 18)
    ground = place(ground, spr_crate(10, 10), wx + 22, wy + 18)
    return ground


def draw_howling_ring(ground, cx, cy):
    """Ancient weathered moon-glade flagstone ring with 8 varied mossy standing menhirs & carved runes."""
    _hrng = random.Random(2078)
    gpx = ground.load()
    # Weathered radial slate flagstones with mossy cracks & carved lunar crescent center
    for yy in range(cy - 56, cy + 57):
        for xx in range(cx - 84, cx + 85):
            dx, dy = xx - cx, yy - cy
            ang = math.atan2(dy / 0.66, dx)
            wob = 1.0 + 0.025 * math.sin(ang * 5 + 0.7)
            d_o = math.hypot(dx / (81.0 * wob), dy / (53.5 * wob))
            d_m = math.hypot(dx / 56.0, dy / 35.5)
            d_i = math.hypot(dx / 27.0, dy / 17.5)
            if d_o <= 1.0:
                if d_o > 0.96:
                    gpx[xx, yy] = (32, 46, 52, 255)
                elif d_m > 1.0:
                    # Outer mossy slate flagstones
                    seg = int((ang + math.pi) / (math.pi / 12.0))
                    seg_n = int((math.atan2((dy + 1) / 0.66, dx + 1) + math.pi) / (math.pi / 12.0))
                    if seg != seg_n or (0.76 < d_o < 0.78):
                        gpx[xx, yy] = (34, 48, 52, 255)
                    else:
                        t_b = 54 + ((seg * 7) % 11) - 5
                        if _hrng.random() < 0.14 and d_o > 0.84:
                            gpx[xx, yy] = (46, 76, 58, 255)  # creeping moss
                        else:
                            gpx[xx, yy] = (t_b - 4, t_b + 12, t_b + 20, 255)
                elif d_m > 0.94:
                    # Carved moon-rune groove
                    gpx[xx, yy] = (118, 166, 192, 255) if _hrng.random() < 0.78 else (44, 62, 72, 255)
                elif d_i > 1.0:
                    # Inner cobbled moon-dais
                    base = 76 if ((xx // 12 + yy // 9) % 2 == 0) else 70
                    if (xx % 12 == 0) or (yy % 9 == 0):
                        base -= 14
                    gpx[xx, yy] = (base - 6, base + 16, base + 30, 255)
                else:
                    # Sunken carved moon-crescent stone altar disc
                    cres = math.hypot((dx - 6) / 14.0, dy / 10.5)
                    if 0.88 < d_i <= 1.0:
                        gpx[xx, yy] = (52, 72, 86, 255)
                    elif cres > 0.85 and d_i < 0.78:
                        gpx[xx, yy] = (146, 188, 210, 255) if (xx + yy) % 2 == 0 else (126, 168, 194, 255)
                    else:
                        gpx[xx, yy] = (88, 122, 142, 255) if (xx + yy) % 3 else (74, 106, 126, 255)

    # 8 varied, weathered, slightly leaning standing menhirs with distinct carved runes
    stones = sorted([(cy + int(39 * math.sin(math.radians(i * 45 + 15))),
                      cx + int(64 * math.cos(math.radians(i * 45 + 15))), i) for i in range(8)])
    for sy, sx, idx in stones:
        sh = 25 + ((idx * 5) % 8)   # varied heights 25..32
        lean = (-1 if idx % 3 == 0 else (1 if idx % 3 == 1 else 0))
        men = Image.new("RGBA", (22, sh + 12), (0, 0, 0, 0))
        mpx = men.load()
        mx0, my0 = 11, sh + 4
        dps.soft_ground_shadow(men, 3, my0 - 1, 18, my0 + 5, 115)
        for dy in range(sh):
            y_ = my0 - dy
            frac = dy / float(sh)
            hw = int(round(6.2 - frac * 2.2 + (0.6 if dy % 7 == 0 else 0)))
            lx_off = int(round(lean * frac * 2.0))
            for x_ in range(mx0 - hw + lx_off, mx0 + hw + lx_off + 1):
                if 1 <= x_ < 21 and 1 <= y_ < sh + 11:
                    if x_ <= mx0 - hw + lx_off + 1:
                        c = (132, 142, 158, 255)  # moonlit left facet
                    elif x_ >= mx0 + hw + lx_off - 1:
                        c = (56, 62, 76, 255)     # deep shadow right facet
                    else:
                        c = (94, 102, 118, 255) if (x_ + y_ + idx) % 5 else (76, 84, 98, 255)
                    # Creeping moss cap & base tufts
                    if frac > 0.84 and (x_ + y_ + idx) % 3 != 0:
                        c = (56, 98, 66, 255) if x_ < mx0 else (40, 74, 52, 255)
                    elif frac < 0.14 and (x_ + idx) % 3 == 0:
                        c = (46, 82, 58, 255)
                    mpx[x_, y_] = c
        # Distinct carved glowing lunar rune (vertical stem + unique branch per stone)
        rc = (158, 224, 244, 255)
        for ry in range(my0 - sh // 2 - 4, my0 - sh // 2 + 4):
            mpx[mx0 + lean, ry] = rc
        if idx % 3 == 0:
            mpx[mx0 + lean + 1, my0 - sh // 2 - 2] = rc; mpx[mx0 + lean - 1, my0 - sh // 2 + 1] = rc
        elif idx % 3 == 1:
            mpx[mx0 + lean - 1, my0 - sh // 2 - 2] = rc; mpx[mx0 + lean + 1, my0 - sh // 2] = rc
        else:
            mpx[mx0 + lean - 1, my0 - sh // 2 - 1] = rc; mpx[mx0 + lean + 1, my0 - sh // 2 - 1] = rc
        men = dps.material_outline(men, dps.OUT_COOL, 0.44)
        ground.alpha_composite(men, (sx - mx0, sy - my0))


def _composite_clipped(dst, src, x, y):
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    cw = min(src.width - sx0, dst.width - dx0)
    ch = min(src.height - sy0, dst.height - dy0)
    if cw > 0 and ch > 0:
        dst.alpha_composite(src, (dx0, dy0), (sx0, sy0, sx0 + cw, sy0 + ch))


def draw_volumetric_conifer(base_img, canopy_img, cx, cy, scale=1.0, spruce=False, th=None, depth=None):
    th = th or DUSK_THEMES["glade"]
    db = ImageDraw.Draw(base_img, "RGBA")
    pal = th["spruce"] if spruce else th["pine"]
    r = max(11, int(15 * scale))
    seed = abs(cx * 31 + cy * 17 + (11 if spruce else 3))
    blade_cols = (th["blade_dark"], th["blade_mid"], th["blade_hi"])
    def _draw_tr(td):
        td.rectangle([cx - 2, cy - 8, cx + 2, cy + 1], fill=rgba(TRUNK[1]), outline=rgba(TRUNK[0]))
        td.line([(cx - 1, cy - 7), (cx - 1, cy)], fill=rgba(TRUNK[2]))
        for gx, gc in ((cx - 3, blade_cols[1]), (cx, blade_cols[2]), (cx + 3, blade_cols[0])):
            if 0 <= gx < base_img.width and 0 <= cy + 1 < base_img.height:
                td.point((gx, cy + 1), fill=rgba(blade_cols[0]))
                td.point((gx, cy), fill=rgba(gc))
    if depth is not None:
        with depth.capture_region(cx - 5, cy - 10, cx + 6, cy + 3, base_y=cy, snow=False) as (_im, od):
            _draw_tr(od)
    else:
        _draw_tr(db)
    tile, ox, oy = ps.make_organic_pine_tile(r, pal, th["out_dark"], th["out_lit"], seed, tiers=5, trunk_h=6)
    _composite_clipped(canopy_img, tile, cx - ox, cy - oy)
    if depth is not None:
        depth.add_sprite(tile, cx - ox, cy - oy, base_y=cy, channel="world", snow="canopy")


_DH_SKIP_HARM = {"spr_furnace", "spr_cauldron"}
_DH_COOL_HARM = {"spr_hearth", "spr_anvil_on_stump", "spr_quench_trough", "spr_millstone", "spr_telescope"}


def _dh_wrap(fn, cool, seed_val):
    def _w(*args, **kwargs):
        res = fn(*args, **kwargs)
        if isinstance(res, Image.Image):
            return dps.soften_black_outlines(res, dps.OUT_COOL if cool else dps.OUT_WARM, seed=seed_val)
        return res
    _w.__name__ = fn.__name__
    return _w


for _i, (_n, _o) in enumerate(list(globals().items())):
    if _n.startswith("spr_") and callable(_o) and _n not in _DH_SKIP_HARM:
        globals()[_n] = _dh_wrap(_o, _n in _DH_COOL_HARM, 900 + _i)


def build_duskhollow_world(theme_name="glade", suffix=""):
    depth = DepthBank(W, H)
    th = DUSK_THEMES[theme_name]
    os.makedirs(OUT, exist_ok=True)
    ground = build_ground(th)
    ground = paint_organic_roads(ground, th)
    # Paint organic packed-earth yards BEFORE props (Tanning Yard & Timber Yard — NO flat grey boxes!)
    ground = paint_organic_earth_patch(ground, (1012, 126, 1090, 208), seed=61)
    ground = paint_organic_earth_patch(ground, (1242, 466, 1384, 556), seed=73)
    ground = draw_lake_and_creek(ground, th)
    canopy = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    roofs = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    for by in (228, 436, 676):
        draw_stone_bridge(ground, by, width=34, th=th)

    # ── 14 BESPOKE WORKPLACES (True Widgetwick 3D texture + OGA indoor RPG props!) ──
    ground = draw_watchtower(ground, canopy, wx=124, wy=186)
    # Lift watchtower lookout balustrade cleanly onto depth right in front of the watchman!
    wt_bb = canopy.getbbox()
    if wt_bb:
        depth.add_sprite(canopy.crop(wt_bb), wt_bb[0], wt_bb[1], base_y=192, channel="world", snow=False)
    ground = draw_market_plaza(ground, th, depth=depth)

    # North Craft Row
    ground = stamp_building(ground, roofs, build_smokehouse(),      548, 124, depth=depth, th=th)
    ground = stamp_building(ground, roofs, build_bakery(),          734, 124, depth=depth, th=th)
    ground = stamp_building(ground, roofs, build_weaver_chandler(), 882, 124, depth=depth, th=th)
    ground = stamp_building(ground, roofs, build_tannery(),        1094, 124, depth=depth, th=th)

    # Organic Fenced Outdoor Tanning Yard (1012..1090, 126..208)
    d = ImageDraw.Draw(ground, "RGBA")
    draw_split_rail_fence(d, 1012, 126, 1088, 200, gate_gaps_bottom=[(1036, 1064)], depth=depth)
    ground = place(ground, spr_hide_frame((186, 134, 84)), 1018, 134)
    ground = place(ground, spr_hide_frame((136, 90, 56)),  1044, 134)
    ground = place(ground, spr_tanning_vat((122, 74, 38)), 1018, 162)
    ground = place(ground, spr_tanning_vat((98, 62, 34)),  1042, 162)
    ground = place(ground, spr_fleshing_beam(),            1062, 164)
    ground = place(ground, spr_leather_rolls(),            1018, 184)
    ground = place(ground, spr_barrel(10, 12),             1072, 182)

    # Highland Cattle Pen (1246..1432, 124..204) — Bull & Calves with a Warm Timber Cattle Byre!
    d = ImageDraw.Draw(ground, "RGBA")
    draw_split_rail_fence(d, 1246, 124, 1432, 204, gate_gaps_bottom=[(1324, 1352)], depth=depth)
    # Build open-roof warm Highland Cattle Byre (92x56 at (1252, 122)) with golden straw stalls & brass barn lantern
    byre = build_cabin_sprite(92, 56, door_w=28, seed=412)
    bd = ImageDraw.Draw(byre, "RGBA")
    brng = random.Random(4129)
    for sx0, sy0, sx1, sy1 in [(10, 18, 43, 45), (47, 18, 82, 45)]:
        bd.rectangle([sx0, sy0, sx1, sy1], fill=rgba((202, 164, 76)), outline=rgba((128, 96, 40)))
        for _ in range(30):
            px = brng.randint(sx0 + 2, sx1 - 4)
            py = brng.randint(sy0 + 2, sy1 - 2)
            col = (228, 194, 98) if brng.random() < 0.55 else (172, 134, 54)
            bd.line([(px, py), (px + brng.randint(2, 5), py + brng.randint(-1, 1))], fill=rgba(col))
    # Hay manger along north wall & warm hanging barn lantern
    bd.rectangle([14, 10, 40, 17], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
    bd.rectangle([16, 12, 38, 15], fill=rgba((224, 188, 86)))
    bd.rectangle([52, 10, 78, 17], fill=rgba(WOOD["d"]), outline=rgba(OUTL))
    bd.rectangle([54, 12, 76, 15], fill=rgba((224, 188, 86)))
    bd.rectangle([43, 11, 49, 17], fill=rgba((255, 214, 112)), outline=rgba(OUTL))
    ground = stamp_building(ground, roofs, byre, 1252, 122, depth=depth, th=th)

    # Stone water trough + hay bales cleanly clear of byre doorway
    d = ImageDraw.Draw(ground, "RGBA")
    d.rectangle([1384, 138, 1418, 152], fill=rgba(SLATE["b"]), outline=rgba(SLATE["o"]), width=2)
    d.rectangle([1387, 141, 1415, 149], fill=rgba(WATER["l"]))
    d.line([(1390, 144), (1402, 144)], fill=rgba(WATER["ll"]))
    ground = place(ground, spr_hay_bale(), 1356, 134)
    ground = place(ground, spr_hay_bale(), 1398, 182)

    # Warm Alpine Poultry Coop on Central Green (54x40 at (748, 584)) for Rooster Ember & Turkey Rustle!
    coop = build_cabin_sprite(54, 40, door_w=16, seed=748)
    cd = ImageDraw.Draw(coop, "RGBA")
    for nx0, ny0, nx1, ny1 in [(8, 15, 20, 25), (22, 15, 34, 25), (36, 15, 46, 25)]:
        cd.rectangle([nx0, ny0, nx1, ny1], fill=rgba((210, 172, 80)), outline=rgba((128, 94, 40)))
        cd.ellipse([nx0 + 2, ny0 + 2, nx1 - 2, ny1 - 2], fill=rgba((234, 200, 106)))
    cd.line([(10, 29), (44, 29)], fill=rgba(WOOD["l"]), width=2)
    cd.rectangle([24, 8, 30, 13], fill=rgba((255, 214, 112)), outline=rgba(OUTL))
    ground = stamp_building(ground, roofs, coop, 748, 584, depth=depth, th=th)

    # Central Workplaces
    ground = stamp_building(ground, roofs, build_smithy(),      288, 332, depth=depth, th=th)
    # Stone chimney crown cleanly atop NW forge wall (zero overlap with Night-Market Plaza y<=326!)
    d = ImageDraw.Draw(ground, "RGBA")
    d.rectangle([296, 326, 318, 336], fill=rgba(SLATE["b"]), outline=rgba(SLATE["o"]))
    d.rectangle([297, 327, 305, 335], fill=rgba(SLATE["l"]))
    d.line([(297, 331), (317, 331)], fill=rgba(SLATE["d"]))
    d.rectangle([295, 324, 319, 328], fill=rgba(SLATE["hl"]), outline=rgba(SLATE["o"]))
    d.rectangle([299, 325, 315, 327], fill=rgba((38, 28, 28)))

    ground = stamp_building(ground, roofs, build_gristmill(),   536, 292, depth=depth, th=th)
    # Churning oak waterwheel dipping into the creek with foam spray
    d = ImageDraw.Draw(ground, "RGBA")
    d.rectangle([522, 310, 535, 356], fill=rgba(WOOD["b"]), outline=rgba(WOOD["o"]), width=2)
    d.line([(524, 312), (524, 354)], fill=rgba(WOOD["hl"]))
    for wy in range(315, 355, 6):
        d.line([(523, wy), (534, wy)], fill=rgba(WOOD["o"]), width=2)
        d.line([(523, wy + 1), (533, wy + 1)], fill=rgba(WOOD["hl"]))
    d.line([(515, 354), (533, 354)], fill=rgba(WATER["foam"], 210), width=2)
    d.line([(517, 358), (529, 358)], fill=rgba(WATER["ll"], 190), width=1)

    ground = draw_botanical_herb_garden(ground, depth=depth)
    ground = stamp_building(ground, roofs, build_apothecary(),  918, 274, depth=depth, th=th)
    ground = stamp_building(ground, roofs, build_observatory(), 1284, 278, depth=depth, th=th)

    # Mid-South Landmarks
    ground = stamp_building(ground, roofs, build_tavern(),      174, 536, depth=depth, th=th)
    # Tavern front porch gable & hanging Silver-Pail ale sign (Widgetwick Tavern craftsmanship!)
    d = ImageDraw.Draw(ground, "RGBA")
    d.polygon([(262, 652), (284, 641), (306, 652)], fill=rgba(LOG["b"]), outline=rgba(OUTL))
    d.polygon([(264, 651), (284, 642), (284, 651)], fill=rgba(LOG["l"]))
    d.line([(264, 651), (284, 642)], fill=rgba(LOG["hl"]))
    d.rectangle([264, 651, 267, 658], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.rectangle([301, 651, 304, 658], fill=rgba(WOOD["b"]), outline=rgba(OUTL))
    d.line([(304, 650), (315, 650)], fill=rgba((52, 54, 64)), width=1)
    d.rectangle([306, 651, 314, 658], fill=rgba(SLATE["b"]), outline=rgba(OUTL))
    d.rectangle([308, 653, 312, 656], fill=rgba((224, 236, 248)))  # silver pail emblem
    ground = place(ground, spr_barrel(), 158, 558)
    ground = place(ground, spr_barrel(), 158, 576)
    ground = place(ground, spr_barrel(), 158, 594)

    ground = stamp_building(ground, roofs, build_packhall(),    728, 464, depth=depth, th=th)
    ground = stamp_building(ground, roofs, build_carpenter(),  1096, 462, depth=depth, th=th)

    # Natural Packed-Earth Outdoor Timber Yard (1242..1384, 466..556 — NO flat grey box!)
    ground = place(ground, spr_sawhorse_beam(), 1252, 480)
    ground = place(ground, spr_chopping_stump(), 1326, 478)
    ground = place(ground, spr_log_stack(46, 18), 1250, 522)
    ground = place(ground, spr_log_stack(46, 18), 1308, 522)
    ground = place(ground, spr_crate(), 1356, 482)
    ground = place(ground, spr_barrel(10, 12), 1362, 526)

    # ── 16 VARIED RESIDENTIAL COTTAGES (separated opposite-wall & diagonal layouts + 4 three-person family homes = 36 real beds!) ──
    homes = [
        # (x, y, w, h, quilt1, quilt2, rug_base, rug_border, layout, quilt3)
        (174, 348, 100, 76, (146, 56, 62),  (68, 96, 128),  (98, 52, 62),  (186, 148, 86),  "diag_lr",     None),             # home_01
        (46,  464, 96,  80, (74, 114, 86),  (118, 72, 128), (64, 96, 78),  (164, 198, 174), "diag_lr",     None),             # home_02
        (546, 464, 122, 84, (132, 62, 72),  (78, 112, 118), (112, 54, 62), (204, 166, 98),  "family_3_se", (98, 166, 188)),   # home_03 (+Bram)
        (546, 574, 122, 84, (68, 114, 108), (156, 102, 58), (58, 92, 98),  (166, 204, 198), "diag_rl",     None),             # home_04
        (936, 464, 118, 84, (108, 72, 134), (168, 118, 66), (86, 58, 108), (192, 164, 214), "family_3_sw", (112, 182, 124)),  # home_05 (+Freya)
        (936, 574, 118, 84, (148, 106, 58), (74, 104, 138), (116, 78, 48), (218, 184, 116), "classic",     None),             # home_06
        (1100,290, 122, 88, (128, 56, 82),  (74, 116, 86),  (96, 46, 66),  (198, 152, 168), "diag_lr",     None),             # home_07
        (1098,574, 122, 84, (74, 108, 78),  (146, 84, 58),  (62, 92, 68),  (174, 206, 168), "family_3_sw", (184, 126, 74)),   # home_08 (+Torvi)
        (174, 696, 120, 84, (68, 92, 132),  (148, 64, 74),  (58, 76, 112), (168, 188, 218), "classic",     None),             # home_09
        (318, 696, 120, 84, (124, 76, 56),  (82, 118, 88),  (98, 62, 48),  (196, 154, 112), "diag_rl",     None),             # home_10
        (554, 696, 118, 84, (82, 112, 78),  (138, 98, 58),  (68, 96, 66),  (182, 206, 164), "classic",     None),             # home_11
        (726, 696, 118, 84, (134, 54, 86),  (72, 104, 134), (108, 44, 68), (214, 162, 182), "family_3_se", (196, 148, 92)),   # home_12 (+Bjorn)
        (864, 696, 118, 84, (68, 102, 126), (144, 108, 62), (56, 86, 106), (168, 198, 214), "diag_lr",     None),             # home_13
        (1002,696, 118, 84, (118, 86, 64),  (98, 68, 124),  (96, 68, 52),  (198, 168, 128), "diag_rl",     None),             # home_14
        (1246,574, 122, 80, (94, 76, 128),  (68, 116, 108), (76, 62, 106), (186, 174, 214), "diag_rl",     None),             # home_15
        (46,  574, 96,  80, (142, 72, 58),  (74, 98, 128),  (112, 56, 48), (206, 164, 134), "classic",     None),             # home_16
    ]
    for vi, (hx, hy, hw, hh, q1, q2, rb, rbd, lay, q3) in enumerate(homes):
        ground = stamp_building(ground, roofs, build_home_cottage(hw, hh, q1, q2, rb, rbd, variant=vi, layout=lay, q3=q3), hx, hy, depth=depth, th=th)

    # Ancient Howling Ring
    draw_howling_ring(ground, 1304, 718)

    # Creekside Stone Well & Iron Moon-Lanterns
    d = ImageDraw.Draw(ground, "RGBA")
    with depth.capture_region(418, 605, 454, 649, base_y=645, snow=False) as (_im, od):
        od.ellipse([424, 628, 448, 646], fill=rgba(SLATE["b"]), outline=rgba(SLATE["o"]), width=2)
        od.ellipse([428, 631, 444, 643], fill=rgba(WATER["b"]))
        od.line([(426, 618), (426, 635)], fill=rgba(WOOD["d"]), width=2)
        od.line([(446, 618), (446, 635)], fill=rgba(WOOD["d"]), width=2)
        od.polygon([(436, 608), (421, 619), (451, 619)], fill=rgba(ROOF_SLATE[1]), outline=rgba(SLATE["o"]))

    for lx, ly in [
        (168, 218), (376, 218), (542, 218), (718, 218), (874, 218), (1086, 218), (1236, 218),
        (168, 426), (444, 426), (544, 426), (718, 426), (908, 426), (1058, 426), (1236, 426),
        (168, 666), (444, 666), (544, 666), (718, 666), (908, 666), (1058, 666),
        (168, 796), (716, 796), (1134, 796),
        (1432, 418), (1432, 456),  # Twin East Alpine Road trail lanterns leading to Widgetwick!
    ]:
        draw_iron_lantern(d, lx, ly, depth=depth)
    # Carved wooden signpost pointing east toward Widgetwick
    with depth.capture_region(1432, 402, 1454, 415, base_y=420, snow=False) as (_im, od):
        od.polygon([(1435, 405), (1448, 405), (1451, 408), (1448, 411), (1435, 411)], fill=rgba(WOOD["l"]), outline=rgba(OUTL))
        od.line([(1436, 406), (1447, 406)], fill=rgba(WOOD["hl"]))

    # Build a pixel-exact grass clearance mask BEFORE placing foliage so every tree,
    # bush, fern, boulder, and wildflower stays cleanly off roads, water, roofs, and yards!
    g_arr0 = np.asarray(ground)
    r0 = g_arr0[:, :, 0].astype(np.int16)
    g0 = g_arr0[:, :, 1].astype(np.int16)
    b0 = g_arr0[:, :, 2].astype(np.int16)
    is_open_grass = (g0 > r0 + 7) & (g0 >= b0 - 6) & (g0 > 16) & (b0 < 96)
    # Exclude non-grass landmarks that contain green pixels (Ram Pen, Howling Ring, Watchtower, Well, Herb Garden)
    for ex0, ey0, ex1, ey1 in [
        (72, 70, 178, 224),      # Watchtower
        (1240, 118, 1438, 212),  # Highland Ram Pen
        (1224, 644, 1388, 798),  # Ancient Howling Ring
        (414, 602, 458, 654),    # Creekside Well
        (734, 262, 896, 400),    # Botanical Herb Garden
        (356, 0, 846, 132),      # Northern Lake & Pier
        (742, 578, 808, 632),    # Central Green Poultry Coop
    ]:
        is_open_grass[max(0, ey0):min(H, ey1), max(0, ex0):min(W, ex1)] = False

    def grass_clear(cx, cy, pad=10):
        x0, y0 = max(0, cx - pad), max(0, cy - pad)
        x1, y1 = min(W, cx + pad + 1), min(H, cy + pad + 1)
        if x1 <= x0 or y1 <= y0:
            return False
        patch = is_open_grass[y0:y1, x0:x1]
        return bool(patch.all())

    # ── Lush Alpine Undergrowth: Mossy Boulders, Bushes, Ferns & Wildflowers ──
    urg = random.Random(7741)
    blade_cols = [th["blade_dark"], th["blade_mid"], th["blade_hi"]]
    bush_ramp = th["spruce"][:4]
    bush_ramp_alt = th["pine"][:4]
    oak_ramp = (
        [(14, 34, 28), (24, 56, 42), (38, 82, 56), (60, 112, 74), (92, 144, 96)]
        if theme_name == "glade" else
        [(20, 48, 36), (34, 76, 52), (52, 108, 68), (78, 142, 88), (114, 176, 112)]
    )
    willow_ramp = (
        [(16, 40, 34), (28, 66, 50), (44, 94, 66), (68, 124, 84), (102, 156, 108)]
        if theme_name == "glade" else
        [(22, 54, 44), (38, 86, 62), (58, 118, 82), (88, 152, 102), (124, 184, 126)]
    )
    trunk_cols = [(36, 24, 24), (58, 40, 34), (82, 58, 46)]
    flower_cols = [(198, 226, 246), (236, 224, 168), (168, 152, 224), (168, 232, 214)]

    # 1. Scattered mossy highland boulders in wooded clearings & around Watchtower / Howling Ring
    for _ in range(90):
        bx = urg.randint(24, W - 24)
        by = urg.randint(36, H - 24)
        if grass_clear(bx, by, pad=11):
            ps.draw_mossy_boulder(
                ground, bx, by, urg.randint(5, 8), th["stone"], th["moss"],
                blade_cols, (10, 20, 24), seed=bx * 17 + by
            )
            # Mark boulder area occupied so bushes don't stack on top
            is_open_grass[max(0, by - 10):min(H, by + 10), max(0, bx - 10):min(W, bx + 10)] = False

    # 2. Lush fern clumps & alpine wildflowers across meadows and forest edges
    gd_u = ImageDraw.Draw(ground, "RGBA")
    for _ in range(280):
        fx = urg.randint(18, W - 18)
        fy = urg.randint(24, H - 18)
        if grass_clear(fx, fy, pad=5):
            if urg.random() < 0.58:
                ps._draw_fern_clump(gd_u, fx, fy, blade_cols)
            else:
                ps._draw_flower_clump(gd_u, fx, fy, blade_cols, flower_cols, urg)

    # 3. Organic alpine bushes (with occasional twilight-berries) tucked near cottages, edges & clearings
    bush_spots = []
    for _ in range(260):
        bx = urg.randint(22, W - 22)
        by = urg.randint(44, H - 22)
        if not grass_clear(bx, by, pad=10):
            continue
        if any((bx - ox) ** 2 + (by - oy) ** 2 < 26 ** 2 for ox, oy in bush_spots):
            continue
        bush_spots.append((bx, by))
        ramp_b = bush_ramp if urg.random() < 0.65 else bush_ramp_alt
        ps.draw_organic_bush(
            ground, bx, by, ramp_b, th["out_dark"], th["out_lit"],
            (10, 20, 24), seed=bx * 31 + by, berries=(urg.random() < 0.32)
        )
        if len(bush_spots) >= 72:
            break

    # Volumetric Conifer + Alpine Oak + River Willow Woodland (strictly clear of ALL roads & buildings!)
    trees = []  # (ty, tx, sc, kind) where kind in ("pine", "spruce", "oak", "willow")
    rng = random.Random(314)
    # Dense 2-row northern forest border
    for tx in range(14, W - 12, 24):
        if 352 < tx < 852:
            continue
        trees.append((rng.randint(18, 48), tx + rng.randint(-6, 6), rng.uniform(0.95, 1.28), "spruce" if rng.random() < 0.45 else "pine"))
        if not (68 <= tx <= 178):
            k2 = "oak" if rng.random() < 0.30 else ("spruce" if rng.random() < 0.55 else "pine")
            trees.append((rng.randint(52, 92), tx + rng.randint(-6, 6), rng.uniform(0.88, 1.18), k2))

    # Dense multi-layered WEST & EAST forest walls (strictly clear of cottages, roads, Watchtower, Ram Pen & Howling Ring!)
    for ty in range(74, H - 16, 22):
        # West outer edge (everywhere)
        wx_outer = rng.randint(10, 28) if (446 <= ty <= 666) else rng.randint(12, 36)
        trees.append((ty + rng.randint(-5, 5), wx_outer, rng.uniform(0.92, 1.24), "spruce" if rng.random() < 0.48 else "pine"))
        # West 2nd & 3rd layered woodland rows wherever grass is clear (NW below watchtower, mid-west, SW)
        for wx_band in ((42, 76), (82, 128)):
            wx = rng.randint(wx_band[0], wx_band[1])
            wy = ty + rng.randint(-6, 6)
            if grass_clear(wx, wy, pad=12):
                k_w = "oak" if rng.random() < 0.30 else ("spruce" if rng.random() < 0.55 else "pine")
                trees.append((wy, wx, rng.uniform(0.88, 1.18), k_w))

        # East outer edge (keep East Alpine Road y=400..474 clear!)
        if not (400 <= ty <= 474):
            ex_outer = rng.randint(W - 34, W - 10)
            trees.append((ty + rng.randint(-5, 5), ex_outer, rng.uniform(0.94, 1.26), "spruce" if rng.random() < 0.48 else "pine"))
            # East 2nd & 3rd layered woodland rows wherever grass is clear
            for ex_band in ((W - 76, W - 40), (W - 122, W - 80)):
                ex = rng.randint(ex_band[0], ex_band[1])
                ey = ty + rng.randint(-6, 6)
                if grass_clear(ex, ey, pad=12):
                    k_e = "oak" if rng.random() < 0.30 else ("spruce" if rng.random() < 0.55 else "pine")
                    trees.append((ey, ex, rng.uniform(0.88, 1.18), k_e))

    # Dense southern forest border (cleanly below Bottom Residential Avenue y=802!)
    for tx in range(18, W - 14, 26):
        if 425 < tx < 565:
            continue
        ty_s = rng.randint(H - 26, H - 10) if (136 <= tx <= 1168) else rng.randint(H - 52, H - 14)
        trees.append((ty_s, tx + rng.randint(-6, 6), rng.uniform(0.88, 1.18), "spruce" if rng.random() < 0.45 else "pine"))

    # Riverbank weeping willows in clear green pockets along the creek
    for wx, wy in [(450, 298), (452, 374), (446, 514), (532, 516), (448, 742), (536, 756)]:
        if grass_clear(wx, wy, pad=8):
            trees.append((wy, wx, rng.uniform(0.92, 1.08), "willow"))

    # Lush interior woodland trees (pines, spruces & alpine oaks) in clear grassy pockets
    interior_candidates = [
        (448, 294), (666, 342), (1418, 524), (1422, 696),
        (98, 286), (118, 376), (394, 152), (434, 186),
        (696, 168), (868, 168), (1236, 246), (1448, 260),
        (686, 386), (1076, 354), (1256, 356), (1446, 358),
        (408, 492), (694, 520), (694, 614), (770, 622),
        (868, 622), (1074, 520), (1418, 598), (1436, 774),
        (1168, 754), (1204, 704), (92, 748), (116, 710),
    ]
    for tx, ty in interior_candidates:
        if grass_clear(tx, ty, pad=11):
            roll = rng.random()
            kind = "oak" if roll < 0.36 else ("spruce" if roll < 0.70 else "pine")
            trees.append((ty, tx, rng.uniform(0.82, 1.06), kind))

    trees.sort()
    # Composite proper opaque tree ground shadows cleanly before trunks (NO alpha cutouts!)
    tree_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tsd = ImageDraw.Draw(tree_sh)
    for ty, tx, sc, kind in trees:
        r_s = int((20 if kind in ("oak", "willow") else 17) * sc)
        tsd.ellipse([tx - r_s, ty - 4, tx + r_s + 4, ty + 8], fill=(8, 16, 22, 108))
    ground = Image.alpha_composite(ground, tree_sh)
    for ty, tx, sc, kind in trees:
        if kind == "oak":
            r_o = max(12, int(16 * sc))
            tile, ox, oy = ps.make_organic_oak_tile(r_o, oak_ramp, trunk_cols, th["out_dark"], th["out_lit"], seed=tx * 31 + ty * 17)
            canopy.alpha_composite(tile, (tx - ox, ty - oy))
            depth.add_sprite(tile, tx - ox, ty - oy, base_y=ty, channel="world", snow="canopy")
        elif kind == "willow":
            r_w = max(13, int(16 * sc))
            tile, ox, oy = ps.make_organic_willow_tile(r_w, willow_ramp, th["out_dark"], th["out_lit"], seed=tx * 29 + ty * 13)
            canopy.alpha_composite(tile, (tx - ox, ty - oy))
            depth.add_sprite(tile, tx - ox, ty - oy, base_y=ty, channel="world", snow="canopy")
        else:
            draw_volumetric_conifer(ground, canopy, tx, ty, sc, spruce=(kind == "spruce"), th=th, depth=depth)

    ground.save(os.path.join(OUT, f"duskhollow_composite_base{suffix}.png"))
    canopy.save(os.path.join(OUT, f"duskhollow_canopy{suffix}.png"))
    if suffix == "":
        roofs.save(os.path.join(OUT, "duskhollow_roofs.png"))
        depth.export("duskhollow", OUT, QML_OUT, "DuskhollowDepthData.js", variant="glade", emit_snow=True, snow_style="village")
        # Uniform Widgetwick-style 3-tone snowdrifts ground overlay + pixel-exact snow trail mask!
        barr = np.asarray(ground)
        r_c = barr[:, :, 0].astype(np.int16)
        g_c = barr[:, :, 1].astype(np.int16)
        b_c = barr[:, :, 2].astype(np.int16)
        # Alpine pine-meadow grass has green cleanly dominant over red (excludes slate roads, plaza, roofs, wood & blue water)
        # Allow shadowed turf under perimeter conifers (g_c > 16) so pine shadows blend into cool blue snowdrifts instead of black ovals
        is_grass = (g_c > r_c + 7) & (g_c >= b_c - 6) & (g_c > 16) & (b_c < 96)
        indoor_mask = np.zeros((H, W), dtype=bool)
        # Exclude exact building interiors, cobblestone plaza, and tilled herb beds (NO oversized boxes around Watchtower, Howling Ring, or Tanning Yard!)
        for bx0, by0, bx1, by1 in [
            (184, 196, 364, 326),   # Night-Market Cobblestone Plaza (exact bounds)
            (740, 268, 810, 394),   # Botanical Herb Garden — West raised soil bed
            (820, 268, 890, 394),   # Botanical Herb Garden — East raised soil bed
            (548, 124, 672, 208), (734, 124, 858, 208), (882, 124, 1006, 208), (1094, 124, 1224, 208),
            (288, 332, 432, 424), (536, 292, 644, 374), (918, 274, 1052, 376), (1284, 278, 1414, 378),
            (174, 536, 394, 654), (728, 464, 914, 574), (1096, 462, 1234, 556),
            (1252, 122, 1344, 178), (748, 584, 802, 624),
        ]:
            indoor_mask[max(0, by0):min(H, by1), max(0, bx0):min(W, bx1)] = True
        for hx, hy, hw, hh, *_ in homes:
            indoor_mask[max(0, hy):min(H, hy + hh), max(0, hx):min(W, hx + hw)] = True
        # Exact elliptical mask for Ancient Howling Ring stone altar (snow hugs the curved stone rim cleanly!)
        yy_g, xx_g = np.ogrid[:H, :W]
        indoor_mask |= (((xx_g - 1304.0) / 82.0) ** 2 + ((yy_g - 718.0) / 54.0) ** 2) <= 1.0
        # Subtle warm snow-melt halo right around the Watchtower's burning fire brazier (wx=124, wy=186 -> brazier at 82, 198)
        indoor_mask |= ((xx_g - 82.0) ** 2 + (yy_g - 198.0) ** 2) <= 13.0 ** 2
        n_drift = 0.65 * value_noise(W, H, 54, 83) + 0.35 * value_noise(W, H, 18, 97)
        gs = is_grass & (~indoor_mask)
        snow_g = np.zeros((H, W, 4), dtype=np.uint8)
        snow_g[gs] = (224, 236, 248, 215)
        snow_g[gs & (n_drift > 0.56)] = (242, 248, 255, 228)
        snow_g[gs & (n_drift < 0.36)] = (194, 214, 236, 205)
        snow_g_im = Image.fromarray(snow_g, "RGBA")
        snow_g_im.save(os.path.join(OUT, "duskhollow_snow_ground.png"))
        save_snow_trail_mask(snow_g_im, os.path.join(OUT, "duskhollow_snow_trail_mask.png"), thresh=160)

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
        Image.fromarray(snow_r, "RGBA").save(os.path.join(OUT, "duskhollow_snow_roofs.png"))

        carr = np.asarray(canopy)
        ca = carr[:, :, 3] > 180
        clum = 0.299 * carr[:, :, 0] + 0.587 * carr[:, :, 1] + 0.114 * carr[:, :, 2]
        snow_c = np.zeros((H, W, 4), dtype=np.uint8)
        snow_c[ca & (clum > 98)] = (242, 248, 255, 225)
        snow_c[ca & (clum > 70) & (clum <= 98) & (n_drift > 0.46)] = (208, 226, 244, 165)
        Image.fromarray(snow_c, "RGBA").save(os.path.join(OUT, "duskhollow_snow_canopy.png"))
        print("Saved Duskhollow Widgetwick-style snow ground, snow roofs, snow canopy & trail mask.")
    else:
        depth.export("duskhollow", OUT, QML_OUT, "DuskhollowDepthData.js", variant="sunlit", emit_snow=False)
    print(f"Built Duskhollow [{theme_name}] world art in {OUT}!")


if __name__ == "__main__":
    build_duskhollow_world("glade", "")
    build_duskhollow_world("sunlit", "_sunlit")
