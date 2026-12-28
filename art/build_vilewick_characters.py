"""Builds all Vilewick (Village #6 — The Under-Lair) character, creature & mishap spritesheets:
Outputs (app/assets/):
  - 9 Compact Kid/Goblin-Height Moonshire-Style Caped Minion walk sheets (48x80 = 3x4 of 16x20):
    vile_<id>.png
  - 2 Giant Elongated-Mouth Carnivorous Plant animation strips (252x36 = 7 frames of 36x36):
    vile_plant_flytrap.png, vile_plant_snapmaw.png
  - 1 Plant-Swallowing-Bramble slapstick mishap strip (176x40 = 4 frames of 44x40):
    vile_plant_swallow.png
  - 4 Bouncy Squash-and-Stretch Dungeon Slime strips (112x14 = 8 frames of 14x14):
    vile_slime_lime.png, vile_slime_purple.png, vile_slime_cyan.png, vile_slime_amber.png
  - 1 Mega-Slime + Trapped-Oozbert mishap strip (224x26 = 8 frames of 28x26):
    vile_megaslime.png
  - 1 Friendly Moat Tentacle animation strip (144x28 = 6 frames of 24x28):
    vile_tentacle.png
"""
import math
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "app", "assets")

OUTLINE = (18, 12, 26, 255)
VOID_DARK = (10, 8, 16, 255)
VOID_MID = (20, 14, 30, 255)


import colorsys


def _hsv_to_rgb255(h, sat, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0.0, min(1.0, sat)), max(0.0, min(1.0, v)))
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)), 255)


def ramp4(rgb):
    """Hue-shifted 4-tone ramp (shared character style): shadows slide cool/violet and
    gain saturation, highlights slide warm and lose saturation. Matches the hand-pixelled
    villages instead of flat multiplier ramps."""
    h, sat, v = colorsys.rgb_to_hsv(*(c / 255.0 for c in rgb))
    dd = _hsv_to_rgb255(h + 0.045, sat * 1.05 + 0.04, v * 0.34 + 0.03)
    d = _hsv_to_rgb255(h + 0.025, sat * 1.04 + 0.02, v * 0.62)
    m = (rgb[0], rgb[1], rgb[2], 255)
    l = _hsv_to_rgb255(h - 0.02, sat * 0.92, v * 1.10 + 0.10)
    return dd, d, m, l


def mute(rgb, sat_cap=0.72, sat_mul=0.93, v_cap=0.84):
    """Tame neon colours so cloaks sit in the same muted-warm palette as village 1."""
    h, sat, v = colorsys.rgb_to_hsv(*(c / 255.0 for c in rgb))
    r, g, b, _ = _hsv_to_rgb255(h, min(sat * sat_mul, sat_cap), min(v, v_cap))
    return (r, g, b)


def add_1px_outline(im, out_col=OUTLINE):
    """Selective, colour-tinted outline: each outline pixel is a dark version of the sprite
    pixel it hugs (softer on the lit top-left, deepest on the bottom-right), blended with
    the shared warm-dark outline. Replaces the old uniform purple-black ring."""
    px_in = im.load()
    w, h = im.size
    res = im.copy()
    opx = res.load()
    base = (34, 22, 28)
    for yy in range(h):
        for xx in range(w):
            if px_in[xx, yy][3] == 0:
                nb = []
                for nx, ny, wgt in ((xx - 1, yy, 0), (xx + 1, yy, 1), (xx, yy - 1, 0), (xx, yy + 1, 1)):
                    if 0 <= nx < w and 0 <= ny < h and px_in[nx, ny][3] > 0:
                        nb.append((px_in[nx, ny], wgt))
                if nb:
                    c, wgt = nb[0]
                    k = 0.30 if wgt else 0.42
                    mix = 0.55
                    opx[xx, yy] = (
                        int(base[0] * mix + c[0] * k * (1 - mix)),
                        int(base[1] * mix + c[1] * k * (1 - mix)),
                        int(base[2] * mix + c[2] * k * (1 - mix)),
                        255,
                    )
    return res


def rect(px, x0, y0, x1, y1, col, flip=False, w=16, h=20):
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            tx = (w - 1 - xx) if flip else xx
            if 1 <= tx <= w - 2 and 1 <= yy <= h - 2:
                px[tx, yy] = col


def pt(px, x, y, col, flip=False, w=16, h=20):
    tx = (w - 1 - x) if flip else x
    if 1 <= tx <= w - 2 and 1 <= y <= h - 2:
        px[tx, y] = col


VILLAGERS = [
    # Core & Bureaucracy (4)
    {"id": "malkor",   "cloak": (56, 54, 72),   "scarf": (196, 44, 62),  "eye": (255, 68, 68),   "hood_style": "pointed", "eye_style": "scheme", "archetype": "demon_lord"},
    {"id": "gribble",  "cloak": (184, 138, 42), "scarf": (246, 222, 128),"eye": (255, 248, 124), "hood_style": "round",   "eye_style": "wide",   "archetype": "goblin", "skin": (118, 166, 86), "gear": "specs"},
    {"id": "quill",    "cloak": (144, 114, 64), "scarf": (236, 214, 156),"eye": (255, 244, 186), "hood_style": "droop",   "eye_style": "calm",   "archetype": "scholar", "gear": "specs"},
    {"id": "pips",     "cloak": (188, 66, 94),  "scarf": (252, 174, 162),"eye": (255, 208, 188), "hood_style": "droop",   "eye_style": "wide",   "archetype": "goblin", "skin": (146, 178, 92)},
    # Dense Plantation (3)
    {"id": "bramble",  "cloak": (42, 144, 78),  "scarf": (146, 218, 78), "eye": (188, 255, 76),  "hood_style": "droop",   "eye_style": "wide",   "archetype": "gardener"},
    {"id": "thistle",  "cloak": (84, 128, 48),  "scarf": (198, 232, 92), "eye": (224, 255, 108), "hood_style": "round",   "eye_style": "calm",   "archetype": "gardener"},
    {"id": "nettle",   "cloak": (36, 108, 66),  "scarf": (124, 212, 134),"eye": (152, 255, 146), "hood_style": "pointed", "eye_style": "scheme", "archetype": "gardener"},
    # Dense Slime Farm (3)
    {"id": "oozbert",  "cloak": (36, 144, 138), "scarf": (132, 242, 202),"eye": (136, 255, 204), "hood_style": "droop",   "eye_style": "wide",   "archetype": "slime_kin", "skin": (82, 212, 146)},
    {"id": "gloop",    "cloak": (48, 132, 168), "scarf": (138, 234, 248),"eye": (146, 248, 255), "hood_style": "round",   "eye_style": "wide",   "archetype": "slime_kin", "skin": (76, 198, 224)},
    {"id": "squelch",  "cloak": (54, 162, 116), "scarf": (164, 250, 172),"eye": (176, 255, 178), "hood_style": "droop",   "eye_style": "calm",   "archetype": "slime_kin", "skin": (168, 118, 226)},
    # Mad Alchemy Laboratory (2)
    {"id": "zapp",     "cloak": (66, 98, 184),  "scarf": (134, 244, 255),"eye": (142, 252, 255), "hood_style": "pointed", "eye_style": "wide",   "archetype": "automaton", "gear": "antennae"},
    {"id": "fizz",     "cloak": (104, 152, 48), "scarf": (214, 255, 96), "eye": (228, 255, 118), "hood_style": "round",   "eye_style": "wide",   "archetype": "imp", "skin": (182, 74, 88)},
    # Grand Summoning Chamber (3)
    {"id": "malakor",  "cloak": (92, 34, 146),  "scarf": (226, 94, 255), "eye": (244, 116, 255), "hood_style": "pointed", "eye_style": "scheme", "archetype": "scholar", "gear": "spire"},
    {"id": "vesperis", "cloak": (136, 42, 128), "scarf": (248, 146, 224),"eye": (255, 154, 236), "hood_style": "droop",   "eye_style": "calm",   "archetype": "witch"},
    {"id": "cinder",   "cloak": (176, 64, 42),  "scarf": (255, 198, 84), "eye": (255, 224, 96),  "hood_style": "pointed", "eye_style": "scheme", "archetype": "imp", "skin": (204, 88, 62)},
    # Forbidden Archives Library (2)
    {"id": "tome",     "cloak": (86, 62, 118),  "scarf": (224, 196, 134),"eye": (246, 232, 158), "hood_style": "round",   "eye_style": "calm",   "archetype": "scholar"},
    {"id": "inkwell",  "cloak": (48, 56, 96),   "scarf": (148, 188, 242),"eye": (174, 224, 255), "hood_style": "droop",   "eye_style": "wide",   "archetype": "scholar", "gear": "specs"},
    # Evil War Room & Holding Cells (2)
    {"id": "vorn",     "cloak": (134, 34, 44),  "scarf": (236, 184, 78), "eye": (255, 102, 82),  "hood_style": "pointed", "eye_style": "scheme", "archetype": "knight", "gear": "plume"},
    {"id": "latch",    "cloak": (78, 86, 104),  "scarf": (196, 206, 224),"eye": (232, 246, 255), "hood_style": "round",   "eye_style": "calm",   "archetype": "gargoyle"},
    # Trap Bay & Treasury Vault (3)
    {"id": "clank",    "cloak": (192, 88, 38),  "scarf": (244, 188, 72), "eye": (255, 214, 64),  "hood_style": "round",   "eye_style": "wide",   "archetype": "automaton", "gear": "rivets"},
    {"id": "sprocket", "cloak": (134, 76, 46),  "scarf": (224, 146, 68), "eye": (255, 172, 68),  "hood_style": "pointed", "eye_style": "scheme", "archetype": "goblin", "skin": (176, 146, 78), "gear": "goggles"},
    {"id": "grimwald", "cloak": (82, 96, 122),  "scarf": (168, 196, 228),"eye": (186, 232, 255), "hood_style": "round",   "eye_style": "scheme", "archetype": "knight"},
    # Cauldron, Canteen, Cape Tailor, Lights & Watch (4)
    {"id": "vexia",    "cloak": (124, 54, 174), "scarf": (228, 128, 255),"eye": (255, 96, 236),  "hood_style": "pointed", "eye_style": "scheme", "archetype": "witch"},
    {"id": "stitch",   "cloak": (166, 52, 128), "scarf": (248, 214, 98), "eye": (255, 232, 134), "hood_style": "droop",   "eye_style": "wide",   "archetype": "spider_tailor"},
    {"id": "nyx",      "cloak": (46, 74, 158),  "scarf": (108, 206, 246),"eye": (124, 248, 255), "hood_style": "droop",   "eye_style": "calm",   "archetype": "cowl", "gear": "crescent"},
    {"id": "sable",    "cloak": (164, 40, 56),  "scarf": (236, 178, 138),"eye": (250, 252, 255), "hood_style": "pointed", "eye_style": "calm",   "archetype": "cowl", "gear": "mask"},
    {"id": "umbra",    "cloak": (96, 44, 108),  "scarf": (194, 132, 244),"eye": (214, 134, 255), "hood_style": "pointed", "eye_style": "scheme", "archetype": "witch"},
    # Kitchen Bakery, Apothecary, Brewery, Smithy & Relic Gallery (5 more -> 32 total!)
    {"id": "crump",    "cloak": (162, 92, 46),  "scarf": (248, 224, 152),"eye": (255, 226, 118), "hood_style": "round",   "eye_style": "wide",   "archetype": "chef"},
    {"id": "wisp",     "cloak": (58, 124, 128), "scarf": (168, 242, 232),"eye": (176, 255, 246), "hood_style": "droop",   "eye_style": "calm",   "archetype": "cowl", "gear": "halo"},
    {"id": "grit",     "cloak": (98, 116, 52),  "scarf": (228, 194, 96), "eye": (248, 232, 112), "hood_style": "round",   "eye_style": "scheme", "archetype": "cowl", "gear": "cap"},
    {"id": "bellow",   "cloak": (76, 52, 48),   "scarf": (244, 124, 46), "eye": (255, 168, 64),  "hood_style": "pointed", "eye_style": "scheme", "archetype": "knight", "gear": "beard"},
    {"id": "skitter",  "cloak": (118, 44, 72),  "scarf": (154, 226, 176),"eye": (178, 255, 198), "hood_style": "droop",   "eye_style": "wide",   "archetype": "goblin", "skin": (166, 116, 108)},
]


for _v in VILLAGERS:
    _v["cloak"] = mute(_v["cloak"])
    _v["scarf"] = mute(_v["scarf"], sat_cap=0.62, sat_mul=0.88, v_cap=0.95)


def make_caped_minion_sheet(v):
    """Generates a 48x80 (3x4 of 16x20) kid/goblin-height Moonshire-style caped minion sheet."""
    out = Image.new("RGBA", (48, 80), (0, 0, 0, 0))
    C_DD, C_D, C_M, C_L = ramp4(v["cloak"])
    S_DD, S_D, S_M, S_L = ramp4(v["scarf"])
    EYE = (*v["eye"], 255)
    EYE_DIM = (
        min(255, int(v["eye"][0] * 0.45)),
        min(255, int(v["eye"][1] * 0.45)),
        min(255, int(v["eye"][2] * 0.55)),
        255,
    )
    TUNIC_D = (24, 18, 32, 255)
    BOOT = (22, 16, 28, 255)
    BOOT_L = (48, 38, 58, 255)
    CLASP = (246, 212, 102, 255)

    hstyle = v.get("hood_style", "pointed")
    estyle = v.get("eye_style", "wide")

    for row in range(4):
        for col in range(3):
            cell = Image.new("RGBA", (16, 20), (0, 0, 0, 0))
            px = cell.load()
            bob = 1 if col in (0, 2) else 0
            flip = (row == 2)
            y = 4 + bob

            if row in (0, 3):
                # Nimble little dark boots
                if col == 0:
                    rect(px, 5, 17, 6, 18, BOOT)
                    pt(px, 5, 17, BOOT_L)
                    rect(px, 9, 16, 10, 17, BOOT)
                elif col == 2:
                    rect(px, 5, 16, 6, 17, BOOT)
                    rect(px, 9, 17, 10, 18, BOOT)
                    pt(px, 9, 17, BOOT_L)
                else:
                    rect(px, 5, 17, 6, 18, BOOT)
                    rect(px, 9, 17, 10, 18, BOOT)

                if row == 0:
                    rect(px, 6, y + 8, 9, 16, TUNIC_D)

                # Wide draped Moonshire bell-cape
                rect(px, 4, y + 7, 11, y + 8, C_M)
                rect(px, 3, y + 8, 12, y + 10, C_M)
                fl = -1 if col == 0 else 0
                fr = 1 if col == 2 else 0
                rect(px, 2 + fl, y + 10, 13 + fr, 16, C_M)
                rect(px, 3, y + 8, 5, 15, C_L)
                rect(px, 2 + fl, y + 11, 3 + fl, 16, C_L)
                rect(px, 10, y + 8, 12, 16, C_D)
                rect(px, 12 + fr, y + 10, 13 + fr, 16, C_DD)

                if row == 0:
                    rect(px, 7, y + 9, 8, 16, TUNIC_D)
                    rect(px, 6, y + 9, 6, 16, C_D)
                    rect(px, 9, y + 9, 9, 16, C_DD)
                    rect(px, 4, y + 7, 11, y + 8, S_M)
                    rect(px, 4, y + 7, 6, y + 8, S_L)
                    rect(px, 10, y + 7, 11, y + 8, S_D)
                    pt(px, 7, y + 8, CLASP)
                    pt(px, 8, y + 8, CLASP)
                    rect(px, 2 + fl, 16, 6, 16, S_M)
                    rect(px, 9, 16, 13 + fr, 16, S_D)
                else:
                    rect(px, 4, y + 7, 11, y + 8, S_M)
                    rect(px, 4, y + 7, 6, y + 8, S_L)
                    rect(px, 5, y + 9, 6, 15, C_L)
                    rect(px, 7, y + 9, 7, 16, C_D)
                    rect(px, 9, y + 9, 10, 15, C_M)
                    rect(px, 11, y + 9, 12, 16, C_D)
                    rect(px, 2 + fl, 16, 13 + fr, 16, S_M)
                    rect(px, 3 + fl, 16, 6, 16, S_L)
                    rect(px, 10, 16, 13 + fr, 16, S_D)

                if hstyle == "pointed":
                    rect(px, 7, y, 8, y + 1, C_L)
                    rect(px, 5, y + 1, 10, y + 2, C_M)
                elif hstyle == "droop":
                    rect(px, 5, y + 1, 10, y + 2, C_M)
                    pt(px, 10, y + 2, C_D)
                    pt(px, 11, y + 3, C_DD)
                else:
                    rect(px, 5, y + 1, 10, y + 2, C_L)

                rect(px, 4, y + 2, 11, y + 7, C_M)
                rect(px, 4, y + 2, 6, y + 6, C_L)
                rect(px, 10, y + 3, 11, y + 7, C_D)
                rect(px, 3, y + 4, 4, y + 6, C_L)
                rect(px, 11, y + 4, 12, y + 6, C_D)

                if row == 0:
                    rect(px, 5, y + 3, 10, y + 6, VOID_DARK)
                    rect(px, 5, y + 3, 10, y + 3, VOID_MID)
                    if estyle == "scheme":
                        pt(px, 6, y + 5, EYE); pt(px, 9, y + 5, EYE)
                        pt(px, 5, y + 4, EYE_DIM); pt(px, 10, y + 4, EYE_DIM)
                    elif estyle == "calm":
                        pt(px, 6, y + 5, EYE); pt(px, 9, y + 5, EYE)
                        pt(px, 6, y + 6, EYE_DIM); pt(px, 9, y + 6, EYE_DIM)
                    else:
                        pt(px, 6, y + 5, EYE); pt(px, 9, y + 5, EYE)
                        pt(px, 6, y + 4, EYE_DIM); pt(px, 9, y + 4, EYE_DIM)
                else:
                    rect(px, 7, y + 2, 8, y + 7, C_D)
                    rect(px, 5, y + 3, 6, y + 6, C_L)
            else:
                if col == 0:
                    rect(px, 4, 17, 5, 18, BOOT, flip)
                    rect(px, 8, 17, 10, 18, BOOT, flip)
                elif col == 2:
                    rect(px, 5, 17, 7, 18, BOOT, flip)
                    rect(px, 8, 16, 9, 17, BOOT, flip)
                else:
                    rect(px, 5, 17, 8, 18, BOOT, flip)

                rect(px, 4, y + 8, 7, 16, TUNIC_D, flip)
                flutter = 2 if col == 0 else (1 if col == 2 else 0)
                lift = 1 if col == 0 else 0
                rect(px, 4, y + 7, 10, y + 9, C_M, flip)
                rect(px, 6, y + 9, 11, 15, C_M, flip)
                rect(px, 8, y + 10, 12 + flutter, 16 - lift, C_M, flip)
                rect(px, 10, y + 12, 13 + flutter, 16 - lift, C_D, flip)
                rect(px, 5, y + 8, 8, 14, C_L, flip)
                rect(px, 9, y + 10, 11 + flutter, y + 11, C_L, flip)
                rect(px, 7, y + 12, 9, 16, C_DD, flip)
                rect(px, 4, y + 7, 9, y + 8, S_M, flip)
                rect(px, 4, y + 7, 6, y + 7, S_L, flip)
                pt(px, 4, y + 8, CLASP, flip)
                rect(px, 7, 16, 12 + flutter, 16 - lift, S_M, flip)
                rect(px, 11, 16 - lift, 13 + flutter, 16 - lift, S_D, flip)

                if hstyle == "pointed":
                    rect(px, 6, y, 9, y + 1, C_L, flip)
                    rect(px, 9, y + 1, 11, y + 2, C_M, flip)
                    pt(px, 12, y + 2, C_D, flip)
                elif hstyle == "droop":
                    rect(px, 6, y + 1, 10, y + 2, C_L, flip)
                    rect(px, 10, y + 2, 12, y + 4, C_D, flip)
                    pt(px, 12, y + 5, C_DD, flip)
                else:
                    rect(px, 5, y + 1, 9, y + 2, C_L, flip)
                    rect(px, 9, y + 2, 11, y + 3, C_M, flip)

                rect(px, 3, y + 2, 10, y + 7, C_M, flip)
                rect(px, 4, y + 2, 7, y + 4, C_L, flip)
                rect(px, 9, y + 3, 10, y + 7, C_D, flip)
                rect(px, 3, y + 3, 6, y + 6, VOID_DARK, flip)
                rect(px, 2, y + 2, 5, y + 2, C_L, flip)
                pt(px, 3, y + 3, C_D, flip)
                pt(px, 3, y + 5, EYE, flip)
                pt(px, 4, y + 5, EYE_DIM, flip)
                if estyle == "wide":
                    pt(px, 3, y + 4, EYE_DIM, flip)

            # ── Distinct Anatomical Archetype Overlays (breaks 32/35 hood-clone monoculture!) ──
            arch = v.get("archetype", "cowl")
            gear = v.get("gear", "")
            GOLD = (244, 206, 86, 255)
            GOLD_D = (176, 134, 42, 255)
            IRON = (138, 148, 166, 255)
            IRON_D = (78, 86, 102, 255)
            IRON_L = (206, 214, 228, 255)
            HORN_OBS = (46, 36, 54, 255)
            HORN_BONE = (224, 212, 184, 255)
            LEAF = (86, 182, 74, 255)
            LEAF_L = (154, 228, 96, 255)
            WHITE_HAT = (242, 238, 228, 255)
            WHITE_D = (196, 190, 178, 255)

            if arch == "demon_lord":
                # Swept obsidian ram horns + askew golden crown + high crimson collar
                if row in (0, 3):
                    rect(px, 2, y + 1, 3, y + 3, HORN_OBS)
                    pt(px, 1, y, HORN_OBS); pt(px, 3, y + 2, HORN_BONE)
                    rect(px, 12, y + 1, 13, y + 3, HORN_OBS)
                    pt(px, 14, y, HORN_OBS); pt(px, 12, y + 2, HORN_BONE)
                    if row == 0:
                        rect(px, 5, y, 10, y + 1, GOLD_D)
                        pt(px, 5, y - 1 if y > 0 else y, GOLD); pt(px, 7, y, GOLD); pt(px, 10, y - 1 if y > 0 else y, GOLD)
                        pt(px, 4, y + 7, (196, 44, 62, 255)); pt(px, 11, y + 7, (196, 44, 62, 255))
                else:
                    rect(px, 8, y, 11, y + 2, HORN_OBS, flip)
                    pt(px, 12, y, HORN_BONE, flip)
                    rect(px, 4, y + 1, 8, y + 1, GOLD, flip)
                    pt(px, 4, y, GOLD_D, flip)

            elif arch == "goblin":
                # Visible green/ochre/rust goblin face + wide pointed ears sticking past head!
                gskin = v.get("skin", (118, 166, 86))
                GD, GM, GL, _ = ramp4(gskin)
                if row in (0, 3):
                    rect(px, 1, y + 4, 3, y + 5, GM); pt(px, 1, y + 4, GL)
                    rect(px, 12, y + 4, 14, y + 5, GM); pt(px, 14, y + 4, GL)
                    if row == 0:
                        rect(px, 5, y + 3, 10, y + 6, GM)
                        rect(px, 5, y + 3, 10, y + 3, GD)
                        pt(px, 6, y + 5, (32, 24, 24, 255)); pt(px, 9, y + 5, (32, 24, 24, 255))
                        if gear == "specs":
                            pt(px, 5, y + 5, GOLD); pt(px, 7, y + 5, GOLD); pt(px, 8, y + 5, GOLD); pt(px, 10, y + 5, GOLD)
                        elif gear == "goggles":
                            rect(px, 5, y + 2, 10, y + 2, (164, 112, 54, 255))
                            pt(px, 6, y + 2, (124, 232, 252, 255)); pt(px, 9, y + 2, (124, 232, 252, 255))
                else:
                    rect(px, 8, y + 4, 11, y + 5, GM, flip); pt(px, 11, y + 4, GL, flip)
                    rect(px, 3, y + 3, 6, y + 6, GM, flip)
                    pt(px, 3, y + 5, (32, 24, 24, 255), flip)
                    if gear == "goggles":
                        rect(px, 3, y + 2, 7, y + 2, (164, 112, 54, 255), flip)
                        pt(px, 4, y + 2, (124, 232, 252, 255), flip)

            elif arch == "slime_kin":
                # Translucent domed jelly head/body with specular shine & cute ranch brimmed hat!
                sk = v.get("skin", (82, 212, 146))
                JD, JM, JL, JHI = ramp4(sk)
                if row in (0, 3):
                    rect(px, 4, y + 2, 11, y + 7, JM)
                    rect(px, 5, y + 3, 6, y + 4, JHI)
                    rect(px, 2, y + 2, 13, y + 2, (148, 106, 62, 255))
                    rect(px, 5, y, 10, y + 1, (186, 136, 78, 255))
                    if row == 0:
                        pt(px, 6, y + 5, (20, 28, 34, 255)); pt(px, 9, y + 5, (20, 28, 34, 255))
                        pt(px, 6, y + 4, (255, 255, 255, 255)); pt(px, 9, y + 4, (255, 255, 255, 255))
                else:
                    rect(px, 3, y + 2, 10, y + 7, JM, flip)
                    rect(px, 4, y + 3, 6, y + 4, JHI, flip)
                    rect(px, 2, y + 2, 11, y + 2, (148, 106, 62, 255), flip)
                    rect(px, 4, y, 9, y + 1, (186, 136, 78, 255), flip)
                    pt(px, 4, y + 5, (20, 28, 34, 255), flip)

            elif arch == "automaton":
                # Riveted brass/iron diving-helm head + glowing visor slit (+ antennae for Zapp!)
                if row in (0, 3):
                    rect(px, 4, y + 1, 11, y + 7, IRON)
                    rect(px, 4, y + 1, 6, y + 5, IRON_L)
                    rect(px, 10, y + 2, 11, y + 7, IRON_D)
                    if row == 0:
                        rect(px, 5, y + 4, 10, y + 5, VOID_DARK)
                        rect(px, 6, y + 4, 9, y + 4, EYE)
                    if gear == "antennae":
                        pt(px, 5, y, IRON_L); pt(px, 5, max(0, y - 1), EYE)
                        pt(px, 10, y, IRON_L); pt(px, 10, max(0, y - 1), EYE)
                    else:
                        pt(px, 5, y + 2, GOLD); pt(px, 10, y + 2, GOLD)
                else:
                    rect(px, 3, y + 1, 10, y + 7, IRON, flip)
                    rect(px, 4, y + 1, 7, y + 4, IRON_L, flip)
                    rect(px, 3, y + 4, 6, y + 5, VOID_DARK, flip)
                    rect(px, 3, y + 4, 5, y + 4, EYE, flip)
                    if gear == "antennae":
                        pt(px, 7, y, EYE, flip)

            elif arch == "imp":
                isk = v.get("skin", (182, 74, 88))
                ID, IM, IL, _ = ramp4(isk)
                if row in (0, 3):
                    pt(px, 4, y, HORN_BONE); pt(px, 5, y + 1, HORN_BONE)
                    pt(px, 11, y, HORN_BONE); pt(px, 10, y + 1, HORN_BONE)
                    if row == 0:
                        rect(px, 5, y + 3, 10, y + 6, IM)
                        pt(px, 6, y + 5, EYE); pt(px, 9, y + 5, EYE)
                else:
                    pt(px, 7, y, HORN_BONE, flip); pt(px, 6, y + 1, HORN_BONE, flip)
                    rect(px, 3, y + 3, 6, y + 6, IM, flip)
                    pt(px, 3, y + 5, EYE, flip)

            elif arch == "witch":
                # Tall crooked wide-brimmed witch hat with bright potion band
                if row in (0, 3):
                    rect(px, 1, y + 2, 14, y + 2, C_DD)
                    rect(px, 4, y + 1, 11, y + 1, S_M)
                    rect(px, 5, y, 10, y, C_M)
                    rect(px, 7, max(0, y - 1), 9, max(0, y - 1), C_L)
                    pt(px, 10, max(0, y - 1), C_D)
                else:
                    rect(px, 1, y + 2, 13, y + 2, C_DD, flip)
                    rect(px, 4, y + 1, 10, y + 1, S_M, flip)
                    rect(px, 5, y, 9, y, C_M, flip)
                    pt(px, 10, max(0, y - 1), C_D, flip)

            elif arch == "knight":
                if gear == "beard":
                    # Ash-dwarf smith: ember-tipped braided beard + heavy leather apron (4-dir!)
                    if row in (0, 3):
                        rect(px, 4, y + 2, 11, y + 2, IRON_D)
                        if row == 0:
                            rect(px, 5, y + 6, 10, y + 9, (112, 74, 54, 255))
                            pt(px, 6, y + 9, (248, 144, 48, 255)); pt(px, 9, y + 9, (248, 144, 48, 255))
                            rect(px, 6, y + 10, 9, 15, (88, 56, 42, 255))
                    else:
                        rect(px, 3, y + 2, 10, y + 2, IRON_D, flip)
                        rect(px, 3, y + 6, 7, y + 9, (112, 74, 54, 255), flip)
                        pt(px, 4, y + 9, (248, 144, 48, 255), flip)
                        rect(px, 4, y + 10, 7, 15, (88, 56, 42, 255), flip)
                else:
                    # Armored knight helm (+ crimson plume for Commander Vorn!)
                    if row in (0, 3):
                        rect(px, 4, y + 1, 11, y + 6, IRON)
                        rect(px, 4, y + 1, 6, y + 5, IRON_L)
                        if row == 0:
                            rect(px, 5, y + 4, 10, y + 5, VOID_DARK)
                            pt(px, 6, y + 4, EYE); pt(px, 9, y + 4, EYE)
                        if gear == "plume":
                            rect(px, 6, max(0, y - 1), 9, y, (206, 44, 56, 255))
                            pt(px, 4, y + 1, HORN_BONE); pt(px, 11, y + 1, HORN_BONE)
                    else:
                        rect(px, 3, y + 1, 10, y + 6, IRON, flip)
                        rect(px, 3, y + 4, 6, y + 5, VOID_DARK, flip)
                        pt(px, 3, y + 4, EYE, flip)
                        if gear == "plume":
                            rect(px, 6, max(0, y - 1), 10, y, (206, 44, 56, 255), flip)

            elif arch == "gargoyle":
                # Pale-slate stone face + blunt horns + tucked stone wingtips behind shoulders (4-dir!)
                ST_D, ST_M, ST_L, _ = ramp4((138, 146, 162))
                if row in (0, 3):
                    rect(px, 1, y + 7, 3, y + 11, ST_D); pt(px, 1, y + 6, ST_L)
                    rect(px, 12, y + 7, 14, y + 11, ST_D); pt(px, 14, y + 6, ST_L)
                    pt(px, 4, y + 1, ST_L); pt(px, 11, y + 1, ST_L)
                    if row == 0:
                        rect(px, 5, y + 3, 10, y + 6, ST_M)
                        pt(px, 6, y + 5, EYE); pt(px, 9, y + 5, EYE)
                else:
                    rect(px, 9, y + 6, 12, y + 11, ST_D, flip); pt(px, 12, y + 5, ST_L, flip)
                    pt(px, 7, y + 1, ST_L, flip)
                    rect(px, 3, y + 3, 6, y + 6, ST_M, flip)
                    pt(px, 3, y + 5, EYE, flip)

            elif arch == "spider_tailor":
                # Pincushion crown with gold/silver pins!
                if row in (0, 3):
                    rect(px, 5, y, 10, y + 1, (208, 56, 108, 255))
                    pt(px, 4, max(0, y - 1), GOLD); pt(px, 8, max(0, y - 1), IRON_L); pt(px, 11, max(0, y - 1), GOLD)
                else:
                    rect(px, 5, y, 9, y + 1, (208, 56, 108, 255), flip)
                    pt(px, 5, max(0, y - 1), GOLD, flip); pt(px, 9, max(0, y - 1), IRON_L, flip)

            elif arch == "chef":
                # Rounded pleated baker's toque + flour-dusted apron (4-dir!)
                if row in (0, 3):
                    rect(px, 5, max(0, y - 1), 10, max(0, y - 1), WHITE_HAT)
                    rect(px, 3, y, 12, y + 1, WHITE_HAT)
                    pt(px, 6, y, WHITE_D); pt(px, 9, y, WHITE_D)
                    rect(px, 4, y + 2, 11, y + 2, WHITE_D)
                    if row == 0:
                        rect(px, 6, y + 9, 9, 15, WHITE_HAT)
                else:
                    rect(px, 4, max(0, y - 1), 9, max(0, y - 1), WHITE_HAT, flip)
                    rect(px, 3, y, 11, y + 1, WHITE_HAT, flip)
                    pt(px, 6, y, WHITE_D, flip)
                    rect(px, 3, y + 2, 10, y + 2, WHITE_D, flip)
                    rect(px, 4, y + 9, 6, 15, WHITE_HAT, flip)

            elif arch == "scholar":
                if gear == "spire":
                    if row in (0, 3):
                        rect(px, 6, max(0, y - 1), 9, y + 1, (108, 42, 168, 255))
                        rect(px, 3, y + 2, 12, y + 2, (226, 94, 255, 255))
                    else:
                        rect(px, 5, max(0, y - 1), 8, y + 1, (108, 42, 168, 255), flip)
                        rect(px, 2, y + 2, 11, y + 2, (226, 94, 255, 255), flip)
                elif row in (0, 3):
                    rect(px, 3, y + 1, 12, y + 1, (48, 38, 62, 255))
                    pt(px, 12, y + 2, GOLD)
                    if row == 0 and gear == "specs":
                        pt(px, 5, y + 5, GOLD); pt(px, 7, y + 5, GOLD); pt(px, 8, y + 5, GOLD); pt(px, 10, y + 5, GOLD)
                else:
                    rect(px, 2, y + 1, 11, y + 1, (48, 38, 62, 255), flip)
                    pt(px, 11, y + 2, GOLD, flip)
                    if gear == "specs":
                        pt(px, 3, y + 5, GOLD, flip); pt(px, 5, y + 5, GOLD, flip)

            elif arch == "gardener":
                # Wide mossy sun-hat with sprouting green leaf!
                if row in (0, 3):
                    rect(px, 1, y + 2, 14, y + 2, (162, 134, 72, 255))
                    rect(px, 4, y + 1, 11, y + 1, (198, 168, 92, 255))
                    pt(px, 7, y, LEAF); pt(px, 8, max(0, y - 1), LEAF_L)
                else:
                    rect(px, 1, y + 2, 13, y + 2, (162, 134, 72, 255), flip)
                    pt(px, 7, y, LEAF, flip); pt(px, 8, max(0, y - 1), LEAF_L, flip)

            elif arch == "cowl":
                if gear == "halo":
                    if row in (0, 3):
                        rect(px, 5, max(0, y - 1), 10, max(0, y - 1), (186, 252, 248, 255))
                    else:
                        rect(px, 4, max(0, y - 1), 9, max(0, y - 1), (186, 252, 248, 255), flip)
                elif gear == "crescent":
                    if row == 0:
                        pt(px, 7, y + 1, (152, 244, 255, 255)); pt(px, 8, y + 1, (152, 244, 255, 255))
                    elif row in (1, 2):
                        pt(px, 4, y + 1, (152, 244, 255, 255), flip)
                elif gear == "mask":
                    if row == 0:
                        rect(px, 5, y + 6, 10, y + 7, (164, 40, 56, 255))
                    elif row in (1, 2):
                        rect(px, 3, y + 6, 6, y + 7, (164, 40, 56, 255), flip)
                elif gear == "cap":
                    if row in (0, 3):
                        rect(px, 3, y + 1, 12, y + 2, (118, 98, 56, 255))
                    else:
                        rect(px, 2, y + 1, 11, y + 2, (118, 98, 56, 255), flip)

            # Dithered tone transitions (hand-pixelled feel) instead of hard flat bands
            src = cell.copy().load()
            for yy in range(1, 19):
                for xx in range(1, 15):
                    cur = src[xx, yy]
                    for nx in (xx - 1, xx + 1):
                        nb = src[nx, yy]
                        if cur == C_M and nb == C_D and (xx + yy) % 2 == 0:
                            px[xx, yy] = C_D
                        elif cur == C_M and nb == C_L and (xx + yy) % 2 == 1:
                            px[xx, yy] = C_L
                        elif cur == C_D and nb == C_DD and (xx + yy) % 2 == 0:
                            px[xx, yy] = C_DD
            out.paste(add_1px_outline(cell), (col * 16, row * 20))
    return out


# ---------------------------------------------------------------------------
# 2. Elongated-Mouth Giant Carnivorous Plant Strip (7 frames of 36x36 = 252x36)
#    0: idle_a, 1: idle_b, 2: wide_open, 3: snap_chomp, 4: chew_a, 5: chew_b, 6: burp
# ---------------------------------------------------------------------------
def draw_plant_frame(pose, variant="flytrap"):
    W, H = 36, 36
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = im.load()

    if variant == "flytrap":
        STEM_DD, STEM_D, STEM_M, STEM_L = ramp4((44, 134, 56))
        HEAD_DD, HEAD_D, HEAD_M, HEAD_L = ramp4((58, 162, 68))
        SPOT = (192, 248, 76, 255)
        MOUTH_D = (108, 18, 46, 255)
        MOUTH_M = (188, 42, 78, 255)
        MOUTH_L = (244, 108, 138, 255)
        LIP = (218, 72, 102, 255)
    else:
        STEM_DD, STEM_D, STEM_M, STEM_L = ramp4((62, 128, 72))
        HEAD_DD, HEAD_D, HEAD_M, HEAD_L = ramp4((138, 56, 168))
        SPOT = (166, 254, 94, 255)
        MOUTH_D = (56, 88, 22, 255)
        MOUTH_M = (132, 212, 54, 255)
        MOUTH_L = (218, 255, 122, 255)
        LIP = (192, 98, 218, 255)

    TOOTH = (250, 248, 234, 255)
    TOOTH_S = (204, 198, 182, 255)
    SLIME = (154, 255, 84, 255)
    SOIL_D = (42, 30, 38, 255)
    SOIL_M = (66, 48, 56, 255)
    SOIL_L = (92, 68, 74, 255)

    sway_x = {0: -1, 1: 1, 2: -2, 3: 3, 4: 1, 5: 0, 6: 0, 7: 2, 8: 2}[pose]
    sway_y = {0: 0, 1: 1, 2: -2, 3: -1, 4: 1, 5: 0, 6: -1, 7: 6, 8: 7}[pose]

    def p(x, y, c):
        if 1 <= x <= W - 2 and 1 <= y <= H - 2:
            px[x, y] = c

    def r(x0, y0, x1, y1, c):
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                p(xx, yy, c)

    def oval(cx, cy, rx, ry, c):
        for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
            for xx in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (xx - cx) / max(0.5, rx)
                dy = (yy - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    p(xx, yy, c)

    # Soil & basal leaves
    r(5, 30, 23, 33, SOIL_D)
    r(7, 29, 21, 32, SOIL_M)
    r(9, 29, 17, 30, SOIL_L)
    lj = -1 if pose == 3 else 0
    r(2, 27 + lj, 10, 29, STEM_M); r(4, 26 + lj, 8, 27 + lj, STEM_L); p(1, 26 + lj, STEM_L)
    r(18, 27 + lj, 26, 29, STEM_D); r(19, 26 + lj, 25, 27 + lj, STEM_M); p(27, 26 + lj, STEM_L)
    r(11, 28, 17, 30, STEM_L)

    hx = 14 + sway_x
    hy = 14 + sway_y
    for step in range(14):
        t = step / 13.0
        sx = int(round((1 - t) ** 2 * 14 + 2 * (1 - t) * t * (11 - sway_x * 0.5) + t ** 2 * (hx - 1)))
        sy = int(round((1 - t) ** 2 * 28 + 2 * (1 - t) * t * 22 + t ** 2 * (hy + 4)))
        r(sx - 1, sy, sx + 1, sy + 1, STEM_M)
        p(sx - 1, sy, STEM_L); p(sx + 1, sy + 1, STEM_D)
        if step in (4, 9):
            p(sx - 2, sy, STEM_L)
        if step == 7:
            p(sx + 2, sy, STEM_D)

    r(hx - 5, hy + 3, hx + 3, hy + 5, STEM_D)
    r(hx - 4, hy + 3, hx + 1, hy + 4, STEM_M)

    if pose == 2:  # WIDE HINGED V-MAW
        oval(hx - 3, hy - 1, 5.2, 5.0, HEAD_M)
        oval(hx - 4, hy - 3, 3.6, 2.6, HEAD_L)
        oval(hx - 3, hy + 2, 4.4, 2.4, HEAD_D)
        for mx in range(hx - 2, hx + 14):
            t = (mx - (hx - 2)) / 15.0
            yc = hy - 3 - t * 4.2
            th = 2.6 - t * 1.1
            for yy in range(int(round(yc - th)), int(round(yc + th * 0.5)) + 1):
                p(mx, yy, HEAD_L if yy < yc - 0.8 else HEAD_M)
        for mx in range(hx - 2, hx + 13):
            t = (mx - (hx - 2)) / 14.0
            yc = hy + 2 + t * 3.0
            th = 2.0 - t * 0.7
            for yy in range(int(round(yc - th * 0.4)), int(round(yc + th)) + 1):
                p(mx, yy, HEAD_M if yy < yc + 0.3 else HEAD_D)
        p(hx - 5, hy - 3, SPOT); p(hx, hy - 5, SPOT); p(hx + 5, hy - 7, SPOT); p(hx + 9, hy - 8, SPOT)
        for mx in range(hx - 2, hx + 13):
            t = (mx - (hx - 2)) / 14.0
            yt = int(round(hy - 2 - t * 3.8))
            yb = int(round(hy + 1 + t * 2.8))
            for my in range(yt, yb + 1):
                p(mx, my, MOUTH_D if mx < hx + 3 else MOUTH_M)
            p(mx, yt - 1, LIP); p(mx, yb + 1, LIP)
        r(hx + 2, hy + 1, hx + 9, hy + 2, MOUTH_L)
        r(hx + 9, hy + 2, hx + 12, hy + 3, MOUTH_L)
        for tx in (hx, hx + 3, hx + 6, hx + 9, hx + 12):
            t = (tx - (hx - 2)) / 14.0
            yt = int(round(hy - 2 - t * 3.8))
            yb = int(round(hy + 1 + t * 2.8))
            p(tx, yt, TOOTH); p(tx, yt + 1, TOOTH_S)
            if tx <= hx + 10:
                p(tx + 1, yb, TOOTH)
        p(hx + 12, hy + 5, SLIME)

    elif pose == 3:  # SNAP CHOMP
        oval(hx + 2, hy - 1, 10.2, 4.6, HEAD_M)
        oval(hx + 1, hy - 3, 8.2, 2.2, HEAD_L)
        oval(hx + 2, hy + 2, 9.2, 2.2, HEAD_D)
        p(hx - 3, hy - 4, SPOT); p(hx + 3, hy - 4, SPOT); p(hx + 8, hy - 3, SPOT)
        for mx in range(hx - 3, hx + 13):
            ly = hy - 1 if mx > hx + 7 else hy
            p(mx, ly, LIP)
        for tx in (hx - 2, hx + 1, hx + 4, hx + 7, hx + 10):
            ly = hy - 1 if tx > hx + 7 else hy
            p(tx, ly - 1, TOOTH); p(tx + 1, ly, TOOTH)
        r(hx - 3, hy - 3, hx, hy - 3, HEAD_DD); r(hx + 3, hy - 3, hx + 6, hy - 3, HEAD_DD)

    elif pose in (4, 5):  # CHEW
        ex = 1.0 if pose == 4 else 0.0
        oval(hx + 1, hy - 1, 8.8 + ex, 4.8, HEAD_M)
        oval(hx, hy - 3, 6.8, 2.4, HEAD_L)
        oval(hx + 1, hy + 2, 7.8 + ex, 2.4, HEAD_D)
        r(hx - 5, hy, hx - 3, hy + 1, HEAD_L); r(hx + 6, hy, hx + 8, hy + 1, HEAD_L)
        p(hx - 2, hy - 4, SPOT); p(hx + 4, hy - 4, SPOT); p(hx + 8, hy - 2, SPOT)
        r(hx - 2, hy, hx + 9, hy, LIP)
        p(hx, hy + 1, TOOTH); p(hx + 4, hy + 1, TOOTH); p(hx + 7, hy + 1, TOOTH)

    elif pose == 6:  # BURP
        oval(hx + 1, hy - 1, 8.4, 4.8, HEAD_M)
        oval(hx, hy - 3, 6.6, 2.4, HEAD_L)
        oval(hx + 1, hy + 2, 7.4, 2.2, HEAD_D)
        p(hx - 3, hy - 4, SPOT); p(hx + 3, hy - 4, SPOT); p(hx + 7, hy - 3, SPOT)
        oval(hx + 7, hy - 1, 2.3, 1.8, LIP)
        oval(hx + 7, hy - 1, 1.5, 1.2, MOUTH_D)
        p(hx + 7, hy - 1, MOUTH_M)
        p(hx + 6, hy - 2, TOOTH); p(hx + 8, hy - 2, TOOTH)

    elif pose in (7, 8):  # SLEEPING (drooping curled head, closed mouth, snaggletooth & breathing snore bubble!)
        exh = 1 if pose == 8 else 0
        oval(hx + 2, hy - 1 + exh * 0.3, 8.6 + exh * 0.4, 4.6 + exh * 0.3, HEAD_M)
        oval(hx + 1, hy - 3 + exh * 0.2, 6.8, 2.2, HEAD_L)
        oval(hx + 2, hy + 2, 7.6 + exh * 0.3, 2.2, HEAD_D)
        p(hx - 3, hy - 3, SPOT); p(hx + 2, hy - 4, SPOT); p(hx + 6, hy - 3, SPOT)
        # Tightly shut sleeping lip seam + one cute peeking snaggletooth!
        for mx in range(hx - 2, hx + 10):
            p(mx, hy + 1, LIP)
        p(hx + 4, hy + 2, TOOTH)
        # Closed relaxed sleep-eye crease on upper head
        p(hx + 1, hy - 1, HEAD_DD); p(hx + 2, hy, HEAD_DD); p(hx + 3, hy, HEAD_DD); p(hx + 4, hy - 1, HEAD_DD)

    else:  # IDLE SWAY (0, 1)
        br = 1 if pose == 1 else 0
        oval(hx + 1, hy - 1 - br * 0.3, 9.2, 4.8 + br * 0.3, HEAD_M)
        oval(hx, hy - 3 - br * 0.3, 7.2, 2.3, HEAD_L)
        oval(hx + 1, hy + 2, 8.2, 2.3, HEAD_D)
        p(hx - 3, hy - 4 - br, SPOT); p(hx + 3, hy - 4 - br, SPOT); p(hx + 7, hy - 3 - br, SPOT)
        p(hx - 4, hy + 2, SPOT); p(hx + 5, hy + 2, SPOT)
        for mx in range(hx - 3, hx + 11):
            c = -1 if mx >= hx + 7 else 0
            p(mx, hy - 2 + c, LIP)
            p(mx, hy - 1 + c, MOUTH_D if mx < hx + 1 else MOUTH_M)
            p(mx, hy + c, MOUTH_M if mx >= hx + 1 else MOUTH_D)
            p(mx, hy + 1 + c, LIP)
        for tx in (hx - 2, hx + 1, hx + 4, hx + 7, hx + 10):
            c = -1 if tx >= hx + 7 else 0
            p(tx, hy - 1 + c, TOOTH)
        for tx in (hx - 1, hx + 2, hx + 5, hx + 8):
            c = -1 if tx >= hx + 7 else 0
            p(tx, hy + c, TOOTH_S)
        if br:
            p(hx + 9, hy + 2, SLIME)

    outlined = add_1px_outline(im)
    opx = outlined.load()
    if pose == 3:
        for sx, sy in ((hx + 14, hy - 3), (hx + 15, hy - 1), (hx + 14, hy + 2), (hx + 13, hy - 5)):
            if 0 <= sx < W and 0 <= sy < H:
                opx[sx, sy] = (255, 248, 168, 255)
    elif pose == 6:
        for bx, by in ((hx + 11, hy - 5), (hx + 12, hy - 5), (hx + 11, hy - 4), (hx + 12, hy - 4)):
            if 0 <= bx < W and 0 <= by < H:
                opx[bx, by] = (148, 255, 96, 235)
        if 0 <= hx + 11 < W and 0 <= hy - 5 < H:
            opx[hx + 11, hy - 5] = (234, 255, 212, 255)
    elif pose in (7, 8):
        # Translucent inflating/shrinking cyan sleep snore-bubble at snout tip!
        br = 2 if pose == 8 else 1
        bcx, bcy = hx + 12, hy - 1
        for dy in range(-br, br + 1):
            for dx in range(-br, br + 1):
                if dx * dx + dy * dy <= br * br:
                    xx, yy = bcx + dx, bcy + dy
                    if 0 <= xx < W and 0 <= yy < H:
                        opx[xx, yy] = (168, 232, 255, 215)
        if 0 <= bcx - br + 1 < W and 0 <= bcy - br + 1 < H:
            opx[bcx - br + 1, bcy - br + 1] = (242, 252, 255, 250)
    return outlined


def build_plant_strip(variant):
    # 9 frames of 36x36 (324x36): 0..6 awake/chomp/burp + 7..8 sleeping!
    strip = Image.new("RGBA", (36 * 9, 36), (0, 0, 0, 0))
    for i in range(9):
        strip.paste(draw_plant_frame(i, variant), (i * 36, 0))
    return strip


def build_plant_swallow_strip():
    """4-frame strip (176x40 = 4x 44x40) of giant plant swallowing Bramble head-first (kicking boots!)."""
    strip = Image.new("RGBA", (44 * 4, 40), (0, 0, 0, 0))
    STEM_DD, STEM_D, STEM_M, STEM_L = ramp4((44, 134, 56))
    HEAD_DD, HEAD_D, HEAD_M, HEAD_L = ramp4((58, 162, 68))
    SPOT = (192, 248, 76, 255)
    LIP = (218, 72, 102, 255)
    TOOTH = (250, 248, 234, 255)
    C_DD, C_D, C_M, C_L = ramp4((42, 144, 78))
    S_DD, S_D, S_M, S_L = ramp4((146, 218, 78))
    BOOT = (22, 16, 28, 255)
    BOOT_L = (58, 46, 70, 255)
    SOIL_D = (42, 30, 38, 255)
    SOIL_M = (66, 48, 56, 255)

    for fi in range(4):
        W, H = 44, 40
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        px = im.load()
        sx_sh = 1 if fi % 2 == 0 else -1
        sy_sh = -1 if fi in (1, 2) else 0

        def p(x, y, c):
            if 1 <= x <= W - 2 and 1 <= y <= H - 2:
                px[x, y] = c

        def r(x0, y0, x1, y1, c):
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    p(xx, yy, c)

        def oval(cx, cy, rx, ry, c):
            for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
                for xx in range(int(cx - rx - 1), int(cx + rx + 2)):
                    dx = (xx - cx) / max(0.5, rx)
                    dy = (yy - cy) / max(0.5, ry)
                    if dx * dx + dy * dy <= 1.0:
                        p(xx, yy, c)

        r(5, 34, 23, 37, SOIL_D); r(7, 33, 21, 36, SOIL_M)
        r(2, 31, 10, 33, STEM_M); r(18, 31, 26, 33, STEM_D)

        hx, hy = 15 + sx_sh, 16 + sy_sh
        for step in range(15):
            t = step / 14.0
            sx = int(round((1 - t) ** 2 * 14 + 2 * (1 - t) * t * (10 - sx_sh) + t ** 2 * (hx - 1)))
            sy = int(round((1 - t) ** 2 * 32 + 2 * (1 - t) * t * 24 + t ** 2 * (hy + 5)))
            r(sx - 1, sy, sx + 1, sy + 1, STEM_M); p(sx - 1, sy, STEM_L)

        oval(hx + 2, hy - 1, 9.6, 5.8, HEAD_M)
        oval(hx + 1, hy - 4, 7.6, 2.6, HEAD_L)
        oval(hx + 2, hy + 3, 8.6, 2.4, HEAD_D)
        p(hx - 3, hy - 4, SPOT); p(hx + 3, hy - 5, SPOT); p(hx + 7, hy - 3, SPOT)

        for my in range(hy - 4, hy + 4):
            p(hx + 10, my, LIP); p(hx + 11, my, LIP)
        for ty in (hy - 3, hy - 1, hy + 2):
            p(hx + 11, ty, TOOTH)

        kick = 2 if fi % 2 == 0 else -2
        r(hx + 12, hy - 3, hx + 17, hy + 2, C_M)
        r(hx + 12, hy - 3, hx + 16, hy - 1, C_L)
        r(hx + 12, hy + 1, hx + 17, hy + 2, C_D)
        r(hx + 17, hy - 3, hx + 17, hy + 2, S_M)
        p(hx + 17, hy - 2, S_L)

        r(hx + 18, hy - 3 + (0 if kick > 0 else 2), hx + 21, hy - 1 + (0 if kick > 0 else 2), BOOT)
        p(hx + 20, hy - 3 + (0 if kick > 0 else 2), BOOT_L)
        r(hx + 18, hy + 1 + (0 if kick < 0 else -2), hx + 21, hy + 3 + (0 if kick < 0 else -2), BOOT)
        p(hx + 20, hy + 1 + (0 if kick < 0 else -2), BOOT_L)

        outlined = add_1px_outline(im)
        opx = outlined.load()
        mx = hx + 23
        if mx < W - 2:
            for my in (hy - 4, hy, hy + 4):
                if 1 <= my < H - 1 and (fi % 2 == (my % 2)):
                    opx[mx, my] = (255, 248, 178, 255)
        strip.paste(outlined, (fi * 44, 0))
    return strip


# ---------------------------------------------------------------------------
# 3. Bouncy Dungeon Slimes (10 frames of 14x14 = 140x14; 8..9 sleeping!) & Mega-Slime (280x26)
# ---------------------------------------------------------------------------
def build_slime_strip(rgb):
    strip = Image.new("RGBA", (14 * 10, 14), (0, 0, 0, 0))
    DD, D, M, L = ramp4(rgb)
    SHINE = (242, 255, 246, 255)
    EYE = (22, 16, 30, 255)
    for fi in range(10):
        im = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
        px = im.load()
        sleeping = fi >= 8
        if sleeping:
            # Melted cozy breathing puddle pancake (plump enough for clean 1.25x nearest-neighbor scaling!)
            rx = 5.9 if fi == 9 else 5.6
            ry = 3.1 if fi == 9 else 2.6
            cy = 10.3 if fi == 9 else 10.6
        elif fi in (0, 1):
            rx, ry, cy = 5.4, 2.8, 10.2
        elif fi in (2, 3, 4):
            hop = -2.2 if fi == 3 else -1.2
            rx, ry, cy = 3.8, 4.6, 8.6 + hop
        elif fi in (5, 6):
            rx, ry, cy = 5.2, 3.0, 10.0
        else:
            rx, ry, cy = 4.6, 3.6, 9.6
        cx = 6.5
        for y in range(1, 13):
            for x in range(1, 13):
                if y > cy + ry * 0.55:
                    continue
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    if y >= cy + ry * 0.25 or x > cx + rx * 0.35:
                        px[x, y] = D
                    elif x < cx - rx * 0.2 and y < cy - ry * 0.1:
                        px[x, y] = L
                    else:
                        px[x, y] = M
        hx, hy = int(round(cx - rx * 0.38)), int(round(cy - ry * 0.45))
        if 1 <= hx <= 12 and 1 <= hy <= 12:
            px[hx, hy] = SHINE
            if hx + 1 <= 12:
                px[hx + 1, hy] = L
        ey = int(round(cy - (0.1 if sleeping else 0.3)))
        if sleeping:
            # Cute closed horizontal sleeping eyelids (- -)
            for ex in (4, 5, 8, 9):
                if 2 <= ey <= 11:
                    px[ex, ey] = EYE
        else:
            for ex in (int(round(cx - 0.5)), int(round(cx + 2.5))):
                if 2 <= ex <= 11 and 2 <= ey <= 11:
                    px[ex, ey] = EYE
        outlined = add_1px_outline(im)
        if fi == 9:
            # Tiny pale-cyan sleeping snore bubble on right cheek!
            opx = outlined.load()
            for bx, by, col in [(11, 8, (168, 234, 255, 220)), (12, 8, (168, 234, 255, 210)), (11, 7, (242, 252, 255, 245))]:
                opx[bx, by] = col
        strip.paste(outlined, (fi * 14, 0))
    return strip


def build_megaslime_strip():
    """10 frames of 28x26 (280x26): 0..3 normal Mega-Slime, 4..7 Oozbert trapped, 8..9 sleeping Big Jiggle!"""
    strip = Image.new("RGBA", (28 * 10, 26), (0, 0, 0, 0))
    W, H = 28, 26
    DD, D, M, L = ramp4((78, 224, 152))
    J_D = (D[0], D[1], D[2], 210)
    J_M = (M[0], M[1], M[2], 185)
    J_L = (L[0], L[1], L[2], 215)
    SHINE = (242, 255, 248, 245)

    for fi in range(10):
        sleeping = fi >= 8
        trapped = (4 <= fi < 8)
        ph = fi % 4
        wob = math.sin(ph * math.pi * 0.5)
        if sleeping:
            rx = 12.6 if fi == 9 else 12.1
            ry = 7.2 if fi == 9 else 6.4
            cx, cy = 13.5, 18.2 if fi == 9 else 18.7
        else:
            rx = 11.2 + wob * 1.1
            ry = 9.0 - wob * 0.9
            cx, cy = 13.5, 16.0 + wob * 0.4

        sil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        spx = sil.load()
        for y in range(2, H - 1):
            for x in range(1, W - 1):
                if y > cy + ry * 0.65:
                    continue
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    if y >= cy + ry * 0.30 or x > cx + rx * 0.4:
                        spx[x, y] = J_D
                    elif x < cx - rx * 0.25 and y < cy - ry * 0.15:
                        spx[x, y] = J_L
                    else:
                        spx[x, y] = J_M

        outlined = add_1px_outline(sil)
        opx = outlined.load()
        if trapped:
            bob = 1 if ph % 2 == 0 else 0
            ox = 10 + (1 if ph in (1, 2) else 0)
            oy = 11 + bob
            for yy in range(oy, oy + 9):
                for xx in range(ox, ox + 7):
                    if 2 <= xx < W - 2 and 2 <= yy < H - 3:
                        opx[xx, yy] = (18, 42, 46, 225) if yy < oy + 5 else (28, 92, 92, 210)
            ay = oy + 4 + (-1 if ph % 2 == 0 else 1)
            opx[ox - 1, ay] = (28, 92, 92, 210)
            opx[ox + 7, ay] = (28, 92, 92, 210)
            opx[ox + 1, oy + 2] = (232, 255, 238, 255); opx[ox + 1, oy + 3] = (136, 255, 204, 255)
            opx[ox + 5, oy + 2] = (232, 255, 238, 255); opx[ox + 5, oy + 3] = (136, 255, 204, 255)
            for gx, gy in ((7, 10), (8, 9), (9, 9), (7, 11)):
                opx[gx, gy] = SHINE
            b1_y = max(1, 7 - ph * 2)
            opx[14, b1_y] = (224, 255, 248, 245); opx[15, b1_y] = (148, 255, 224, 230)
            b2_y = max(1, 9 - ((ph + 2) % 4) * 2)
            opx[11, b2_y] = (224, 255, 248, 240)
        elif sleeping:
            # Cozy flattened Big Jiggle with curved closed happy eyes, rosy cheeks & inflating snore bubble!
            for gx, gy in ((6, 14), (7, 13), (8, 13), (6, 15)):
                opx[gx, gy] = SHINE
            ey = 18 if fi == 8 else 17
            for ex in (9, 10, 11, 15, 16, 17):
                opx[ex, ey] = (20, 14, 28, 255)
            # Cute rosy sleep cheeks
            opx[8, ey + 1] = (244, 134, 168, 210); opx[18, ey + 1] = (244, 134, 168, 210)
            # Glossy cyan sleep snore-bubble inflating on frame 9!
            br = 2 if fi == 9 else 1
            bcx, bcy = 21, ey - 1
            for dy in range(-br, br + 1):
                for dx in range(-br, br + 1):
                    if dx * dx + dy * dy <= br * br:
                        opx[bcx + dx, bcy + dy] = (168, 234, 255, 220)
            opx[bcx - br + 1, bcy - br + 1] = (248, 254, 255, 250)
        else:
            for gx, gy in ((7, 10), (8, 9), (9, 9), (7, 11)):
                opx[gx, gy] = SHINE
            for ex in (11, 16):
                opx[ex, 15] = (20, 14, 28, 255)
                opx[ex, 16] = (20, 14, 28, 255)
        strip.paste(outlined, (fi * 28, 0))
    return strip


def build_tentacle_strip():
    """6-frame strip (144x28 = 6x 24x28) of the friendly Moat Tentacle waving hello."""
    strip = Image.new("RGBA", (24 * 6, 28), (0, 0, 0, 0))
    T_DD, T_D, T_M, T_L = ramp4((132, 54, 152))
    SUCK = (218, 122, 198, 255)
    FOAM = (154, 255, 162, 210)
    heights = [0, 8, 18, 20, 18, 8]
    sways = [0, -1, -3, 3, -2, 1]

    for fi in range(6):
        im = Image.new("RGBA", (24, 28), (0, 0, 0, 0))
        px = im.load()
        h_tent = heights[fi]
        sw = sways[fi]
        if h_tent > 0:
            for step in range(h_tent):
                t = step / max(1.0, float(h_tent - 1))
                cx = int(round(12 + math.sin(t * math.pi * 1.1) * sw + t * sw * 0.4))
                cy = 24 - step
                rad = max(1, int(round(3.2 * (1.0 - t * 0.65))))
                for dx in range(-rad, rad + 1):
                    xx = cx + dx
                    if 1 <= xx <= 22 and 1 <= cy <= 25:
                        px[xx, cy] = T_L if dx < 0 else (T_D if dx > 0 else T_M)
                if step % 3 == 1 and 2 <= cx + rad - 1 <= 21 and 1 <= cy <= 24:
                    px[cx + rad - 1, cy] = SUCK
        outlined = add_1px_outline(im)
        opx = outlined.load()
        # Bubbly slime-moat splash ring at water surface
        if h_tent > 0:
            for rx in range(6, 19):
                if (rx + fi) % 2 == 0:
                    opx[rx, 25] = FOAM
        strip.paste(outlined, (fi * 24, 0))
    return strip


def build_summons_strip():
    """4 hilarious 24x24 summoned creatures (96x24):
      0: Crowned Demon-Duck
      1: Coffee-Demanding Fire-Imp
      2: Mildly Cursed Potted Cactus
      3: Spectral Rubber Chicken
    """
    strip = Image.new("RGBA", (96, 24), (0, 0, 0, 0))
    from PIL import ImageDraw

    # 0. Crowned Demon-Duck
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([5, 11, 18, 20], fill=(196, 44, 58, 255))
    d.ellipse([7, 5, 16, 14], fill=(224, 62, 72, 255))
    d.rectangle([15, 9, 19, 11], fill=(252, 194, 52, 255))  # beak
    d.point((13, 8), fill=(255, 246, 124, 255))             # glowing eye
    d.polygon([(8, 5), (9, 2), (11, 5), (12, 2), (14, 5)], fill=(248, 212, 74, 255))  # gold crown!
    d.point((7, 4), fill=(242, 242, 248, 255)); d.point((15, 4), fill=(242, 242, 248, 255))  # tiny horns
    strip.paste(add_1px_outline(im), (0, 0))

    # 1. Coffee-Demanding Fire-Imp
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 6, 15, 14], fill=(236, 98, 38, 255))
    d.rectangle([7, 13, 14, 19], fill=(198, 64, 34, 255))
    d.polygon([(6, 6), (4, 3), (8, 5)], fill=(255, 224, 96, 255))
    d.polygon([(15, 6), (17, 3), (13, 5)], fill=(255, 224, 96, 255))
    d.point((9, 9), fill=(255, 252, 164, 255)); d.point((12, 9), fill=(255, 252, 164, 255))
    # Steaming coffee mug held in right hand!
    d.rectangle([15, 13, 19, 18], fill=(236, 232, 244, 255))
    d.rectangle([16, 14, 18, 15], fill=(92, 54, 34, 255))
    d.point((17, 10), fill=(210, 228, 246, 220)); d.point((18, 8), fill=(210, 228, 246, 180))
    strip.paste(add_1px_outline(im), (24, 0))

    # 2. Mildly Cursed Potted Cactus
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(7, 15), (17, 15), (15, 21), (9, 21)], fill=(184, 92, 54, 255))  # pot
    d.rectangle([6, 14, 18, 16], fill=(214, 114, 72, 255))
    d.rounded_rectangle([9, 4, 15, 14], radius=3, fill=(58, 174, 74, 255))
    d.rectangle([5, 7, 9, 11], fill=(58, 174, 74, 255))
    d.rectangle([15, 8, 19, 12], fill=(58, 174, 74, 255))
    d.point((11, 8), fill=(244, 96, 255, 255)); d.point((13, 8), fill=(244, 96, 255, 255))  # cursed purple eyes!
    strip.paste(add_1px_outline(im), (48, 0))

    # 3. Spectral Rubber Chicken
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([7, 12, 17, 20], fill=(118, 244, 255, 225))
    d.rectangle([10, 6, 14, 13], fill=(144, 252, 255, 235))
    d.ellipse([9, 3, 15, 8], fill=(186, 255, 255, 245))
    d.rectangle([14, 5, 18, 7], fill=(255, 214, 86, 245))  # open screaming beak
    d.point((12, 5), fill=(22, 16, 36, 255))
    strip.paste(add_1px_outline(im), (72, 0))
    return strip


def build_ritual_candle_strip():
    """6 frames of 16x24 (96x24): Rich dripping-wax ritual pillar candle in golden brass saucer with smooth swaying flame!"""
    strip = Image.new("RGBA", (96, 24), (0, 0, 0, 0))
    from PIL import ImageDraw
    sways = [0, 1, 1, 0, -1, -1]
    heights = [0, -1, 0, 1, 0, -1]
    for fi in range(6):
        im = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        sw = sways[fi]
        fh = heights[fi]
        # Warm golden flame halo (drawn first so flame sits crisply on top)
        d.ellipse([2 + sw, 1 + fh, 13 + sw, 12 + fh], fill=(255, 186, 62, 58))
        d.ellipse([4 + sw, 3 + fh, 11 + sw, 10 + fh], fill=(255, 224, 112, 95))
        # Ornate brass candlestick saucer & handle
        d.ellipse([3, 18, 12, 22], fill=(156, 114, 38, 255), outline=OUTLINE)
        d.ellipse([4, 18, 11, 21], fill=(224, 178, 68, 255))
        d.arc([11, 17, 14, 21], 270, 90, fill=(214, 168, 58, 255))
        # Tall ivory-cream wax pillar with crimson wax drips
        d.rectangle([5, 10, 10, 19], fill=(218, 206, 178, 255), outline=OUTLINE)
        d.line([6, 11, 6, 18], fill=(246, 240, 222, 255))
        d.line([9, 11, 9, 18], fill=(176, 160, 132, 255))
        # Melted wax drips down front
        d.line([7, 11, 7, 15], fill=(248, 244, 232, 255))
        d.line([9, 11, 9, 14], fill=(238, 228, 204, 255))
        # Wick
        d.line([8, 8, 8, 10], fill=(32, 24, 20, 255))
        # Teardrop animated golden-orange flame (never jumps vertically off the wick!)
        d.polygon([(8 + sw, 3 + fh), (10, 7), (8, 9), (6, 7)], fill=(248, 124, 34, 255))
        d.polygon([(8 + sw, 4 + fh), (9, 7), (8, 8), (7, 7)], fill=(255, 224, 88, 255))
        d.point((8, 7), fill=(255, 254, 232, 255))
        strip.paste(im, (fi * 16, 0))
    return strip


def build_flapping_book_strip():
    """4 frames of 20x20 (80x20): Detailed leather-bound gilded spellbook with fanning rune pages & silk ribbon!"""
    strip = Image.new("RGBA", (80, 20), (0, 0, 0, 0))
    from PIL import ImageDraw
    wings = [(-4, 1), (-1, 0), (3, -1), (-1, 0)]
    for fi, (wy, bob) in enumerate(wings):
        im = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cy = 10 + bob
        # Embossed crimson-leather outer covers
        d.polygon([(9, cy + 1), (2, cy + wy - 2), (2, cy + wy + 3), (9, cy + 5)], fill=(138, 42, 52, 255))
        d.polygon([(11, cy + 1), (18, cy + wy - 2), (18, cy + wy + 3), (11, cy + 5)], fill=(108, 32, 42, 255))
        # Layered fluttering cream parchment pages + dark inked rune flecks
        d.polygon([(9, cy), (3, cy + wy - 3), (3, cy + wy + 1), (9, cy + 3)], fill=(244, 234, 202, 255))
        d.polygon([(11, cy), (17, cy + wy - 3), (17, cy + wy + 1), (11, cy + 3)], fill=(228, 214, 178, 255))
        d.line([(5, cy + wy - 1), (8, cy + 1)], fill=(92, 68, 52, 255))
        d.line([(12, cy + 1), (15, cy + wy - 1)], fill=(92, 68, 52, 255))
        # Gold corner clasps & gilded spine + dangling crimson ribbon bookmark
        d.rectangle([9, cy, 11, cy + 5], fill=(228, 182, 62, 255))
        d.point((3, cy + wy + 2), fill=(244, 206, 88, 255))
        d.point((17, cy + wy + 2), fill=(244, 206, 88, 255))
        d.line([(10, cy + 5), (11 + (fi % 2), cy + 8)], fill=(214, 48, 62, 255))
        strip.paste(add_1px_outline(im), (fi * 20, 0))
    return strip


def build_tesla_coil_strip():
    """4 frames of 24x32 (96x32) crackling Mad Laboratory Arcane Tesla Coil!"""
    strip = Image.new("RGBA", (96, 32), (0, 0, 0, 0))
    from PIL import ImageDraw
    for fi in range(4):
        im = Image.new("RGBA", (24, 32), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Riveted cast-iron pedestal + copper coil windings + luminous glass plasma orb
        d.rectangle([4, 25, 19, 30], fill=(64, 68, 74, 255))
        d.line([5, 26, 18, 26], fill=(112, 118, 128, 255))
        d.rectangle([9, 12, 14, 25], fill=(76, 80, 88, 255))
        for ry in (14, 18, 22):
            d.rectangle([7, ry, 16, ry + 2], fill=(198, 124, 58, 255))
            d.line([8, ry, 15, ry], fill=(244, 178, 102, 255))
        d.ellipse([6, 3, 17, 14], fill=(82, 212, 242, 255))
        d.ellipse([8, 5, 15, 12], fill=(182, 248, 255, 255))
        d.point((10, 6), fill=(255, 255, 255, 255))
        out = add_1px_outline(im)
        od = ImageDraw.Draw(out)
        if fi in (0, 2):
            od.line([(5, 7), (2, 4), (4, 1)], fill=(142, 248, 255, 255))
            od.line([(18, 9), (22, 6), (20, 3)], fill=(255, 232, 126, 255))
        else:
            od.line([(6, 11), (2, 13), (4, 16)], fill=(255, 232, 126, 255))
            od.line([(17, 5), (21, 2), (22, 7)], fill=(142, 248, 255, 255))
        strip.paste(out, (fi * 24, 0))
    return strip


def build_captive_knight_strip():
    """3 frames of 20x24 (60x24): Classic RPG Knight in plumed steel helm, pauldrons & blue heraldic tabard sipping steaming tea!"""
    strip = Image.new("RGBA", (60, 24), (0, 0, 0, 0))
    from PIL import ImageDraw
    for fi in range(3):
        im = Image.new("RGBA", (20, 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Sweeping scarlet feather plume atop curved helm
        d.polygon([(8, 4), (10, 1), (14, 2), (12, 5)], fill=(214, 48, 58, 255))
        d.line([(10, 2), (13, 2)], fill=(248, 126, 128, 255))
        # Curved silver-steel knight helm with highlight ridge & dark T-visor slit
        d.rounded_rectangle([5, 4, 14, 12], radius=3, fill=(168, 180, 198, 255))
        d.line([7, 5, 12, 5], fill=(232, 240, 250, 255))
        d.line([6, 11, 13, 11], fill=(116, 126, 144, 255))
        d.rectangle([6, 7, 13, 8], fill=(24, 26, 34, 255))   # horizontal visor
        d.rectangle([9, 8, 10, 11], fill=(24, 26, 34, 255))  # vertical breather slit
        d.point((7, 7), fill=(244, 248, 255, 255)); d.point((12, 7), fill=(244, 248, 255, 255))
        # Armored shoulder pauldrons
        d.rounded_rectangle([3, 12, 6, 16], radius=2, fill=(148, 160, 178, 255))
        d.rounded_rectangle([13, 12, 16, 16], radius=2, fill=(148, 160, 178, 255))
        d.point((4, 13), fill=(224, 234, 246, 255)); d.point((14, 13), fill=(224, 234, 246, 255))
        # Royal-blue heraldic surcoat with gold trim & steel greaves
        d.rectangle([6, 12, 13, 19], fill=(48, 96, 186, 255))
        d.line([9, 13, 9, 18], fill=(238, 194, 68, 255))
        d.line([7, 15, 12, 15], fill=(238, 194, 68, 255))
        d.rectangle([6, 19, 8, 22], fill=(122, 132, 148, 255))
        d.rectangle([11, 19, 13, 22], fill=(122, 132, 148, 255))
        # Left hand holds leather-bound novel; right gauntlet lifts steaming porcelain teacup!
        d.rectangle([3, 16, 6, 20], fill=(154, 96, 48, 255))
        d.line([4, 17, 5, 17], fill=(238, 222, 174, 255))
        cup_y = 11 if fi == 1 else 15
        d.rectangle([14, cup_y + 2, 18, cup_y + 3], fill=(222, 228, 236, 255))  # saucer
        d.rectangle([15, cup_y, 17, cup_y + 2], fill=(248, 248, 254, 255))      # teacup
        d.point((16, cup_y), fill=(168, 108, 52, 255))                          # tea!
        out = add_1px_outline(im)
        if fi in (1, 2):
            opx = out.load()
            opx[16, cup_y - 2] = (232, 242, 252, 200)
            opx[17, cup_y - 4] = (232, 242, 252, 140)
        strip.paste(out, (fi * 20, 0))
    return strip


def build_paladin_dummy_strip():
    """3 frames of 24x28 (72x28): Unmistakable stuffed straw training dummy with burlap body, straw tufts, wooden buckler & sword!"""
    strip = Image.new("RGBA", (72, 28), (0, 0, 0, 0))
    from PIL import ImageDraw
    tilts = [0, -2, 2]
    for fi, tx in enumerate(tilts):
        im = Image.new("RGBA", (24, 28), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Sturdy crossed oak base & thick central wooden post
        d.polygon([(5, 25), (18, 25), (16, 22), (7, 22)], fill=(104, 68, 38, 255))
        d.line([(7, 23), (16, 23)], fill=(144, 98, 58, 255))
        d.rectangle([10, 17, 13, 23], fill=(124, 84, 48, 255))
        # Wooden crossbar arms
        d.rectangle([4 + tx, 12, 19 + tx, 14], fill=(124, 84, 48, 255))
        d.line([5 + tx, 12, 18 + tx, 12], fill=(164, 114, 68, 255))
        # Stuffed burlap straw torso tied with rope belt + protruding straw tufts!
        d.rounded_rectangle([8 + tx, 10, 15 + tx, 19], radius=2, fill=(196, 162, 96, 255))
        d.rectangle([9 + tx, 11, 14 + tx, 18], fill=(214, 182, 112, 255))
        d.line([8 + tx, 15, 15 + tx, 15], fill=(126, 88, 44, 255))  # rope belt
        # Painted target cross on chest
        d.line([10 + tx, 12, 13 + tx, 14], fill=(198, 54, 52, 255))
        d.line([13 + tx, 12, 10 + tx, 14], fill=(198, 54, 52, 255))
        # Spiky golden straw tufts sticking out of shoulders, neck & hem!
        for sx, sy in [(6 + tx, 11), (17 + tx, 11), (8 + tx, 19), (11 + tx, 20), (14 + tx, 19), (9 + tx, 9), (14 + tx, 9)]:
            d.line([(sx, sy), (sx + (1 if sx > 11 else -1), sy + 2)], fill=(238, 204, 92, 255))
        # Straw-stuffed burlap head + crooked dented tin bucket-helm on top!
        d.ellipse([9 + tx, 6, 14 + tx, 11], fill=(224, 192, 114, 255))
        d.point((10 + tx, 8), fill=(36, 28, 24, 255)); d.point((13 + tx, 8), fill=(36, 28, 24, 255))
        d.polygon([(8 + tx, 7), (9 + tx, 2), (15 + tx, 3), (15 + tx, 7)], fill=(154, 164, 178, 255))
        d.line([9 + tx, 3, 14 + tx, 4], fill=(224, 232, 244, 255))
        # Round wooden buckler on left arm + wooden practice sword on right arm!
        d.ellipse([2 + tx, 10, 6 + tx, 16], fill=(142, 92, 48, 255))
        d.ellipse([3 + tx, 11, 5 + tx, 15], fill=(196, 154, 72, 255))
        d.line([(19 + tx, 6), (19 + tx, 15)], fill=(178, 134, 82, 255), width=2)
        d.line([(17 + tx, 13), (21 + tx, 13)], fill=(116, 76, 42, 255))
        out = add_1px_outline(im)
        if fi in (1, 2):
            opx = out.load()
            # Flying straw flecks when whacked!
            opx[2 + (fi * 2), 6] = (244, 214, 102, 255)
            opx[20 - fi, 4] = (244, 214, 102, 255)
        strip.paste(out, (fi * 24, 0))
    return strip


def build_captive_pie_strip():
    """3 frames of 20x20 (60x20): Steaming golden lattice-crust Widgetwick Cinnamon Pie held in Cell #3!"""
    strip = Image.new("RGBA", (60, 20), (0, 0, 0, 0))
    from PIL import ImageDraw
    for fi in range(3):
        im = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Fluted tin/ceramic pie dish
        d.ellipse([2, 10, 17, 18], fill=(166, 174, 188, 255))
        d.ellipse([3, 11, 16, 17], fill=(124, 132, 146, 255))
        # Golden-brown crimped pie crust rim
        d.ellipse([3, 8, 16, 15], fill=(214, 148, 62, 255))
        # Warm cinnamon-apple filling center
        d.ellipse([5, 9, 14, 14], fill=(154, 72, 34, 255))
        # Crisp golden lattice-crust weave strips across filling!
        d.line([(6, 10), (13, 13)], fill=(238, 184, 86, 255))
        d.line([(6, 13), (13, 10)], fill=(238, 184, 86, 255))
        d.line([(9, 9), (9, 14)], fill=(238, 184, 86, 255))
        d.line([(6, 11), (13, 11)], fill=(246, 204, 112, 255))
        # Crust highlight dots around crimped edge
        for hx, hy in [(5, 9), (8, 8), (12, 8), (15, 9)]:
            d.point((hx, hy), fill=(252, 224, 144, 255))
        out = add_1px_outline(im)
        # Animated curling aromatic steam wisps rising above the pie (drawn outside outline!)
        opx = out.load()
        sw = [0, 1, -1][fi]
        for sx, sy, alpha in [
            (7 + sw, 6, 210), (8 - sw, 4, 185), (7 + sw, 2, 140),
            (12 - sw, 5, 210), (11 + sw, 3, 180), (12 - sw, 1, 130),
        ]:
            if 0 <= sx < 20 and 0 <= sy < 20:
                opx[sx, sy] = (248, 246, 240, alpha)
        strip.paste(out, (fi * 20, 0))
    return strip


def make_skeleton_sheet(spec):
    """48x80 (3x4 of 16x20) compact Skeleton sheet.

    Proportions deliberately match the caped minions (body occupies y=4..18, ~14px wide)
    instead of the old 20px-tall figure that towered over the rest of the Under-Lair."""
    out = Image.new("RGBA", (48, 80), (0, 0, 0, 0))
    BONE_L  = (249, 239, 225, 255)
    BONE_W  = (244, 218, 194, 255)
    BONE_S  = (207, 192, 202, 255)
    BONE_T  = (181, 166, 133, 255)
    SOCK    = (36, 30, 32, 255)
    INK     = (14, 15, 18, 255)
    ACC_DD, ACC_D, ACC_M, ACC_L = ramp4(spec["accent"])
    HELM = spec.get("helm", False)
    APRON = spec.get("apron", False)
    HELM_M, HELM_L, HELM_D = (98, 104, 118, 255), (176, 186, 204, 255), (74, 80, 94, 255)

    for row_idx in range(4):  # 0=down, 1=left, 2=right, 3=up
        for col_idx in range(3):  # 0=stepL, 1=idle, 2=stepR
            im = Image.new("RGBA", (16, 20), (0, 0, 0, 0))
            px = im.load()
            step = -1 if col_idx == 0 else (1 if col_idx == 2 else 0)
            bob = 1 if step != 0 else 0   # minions bob DOWN on step frames; match them
            flip = (row_idx == 2)
            y0 = 4 + bob - bob  # skull top stays at y=4 (feet lift instead), like the minions

            if row_idx in (0, 3):
                # Skull (10 wide x 7 tall)
                rect(px, 5, 4, 10, 4, BONE_L)
                rect(px, 4, 5, 11, 5, BONE_L)
                rect(px, 3, 6, 12, 8, BONE_L)
                rect(px, 4, 9, 11, 9, BONE_L)
                rect(px, 5, 10, 10, 10, BONE_L)
                rect(px, 3, 6, 3, 8, BONE_S); rect(px, 12, 6, 12, 8, BONE_S)
                pt(px, 4, 9, BONE_S); pt(px, 11, 9, BONE_S)
                pt(px, 11, 5, BONE_T); pt(px, 4, 8, BONE_T)
                if HELM:
                    rect(px, 4, 4, 11, 5, HELM_M)
                    rect(px, 5, 4, 8, 4, HELM_L)
                    rect(px, 3, 6, 12, 6, HELM_D)
                elif APRON:
                    rect(px, 5, 4, 10, 5, (248, 250, 254, 255))
                    rect(px, 4, 5, 11, 5, (218, 226, 238, 255))
                    pt(px, 12, 5, (248, 250, 254, 255))
                if row_idx == 0:
                    rect(px, 5, 7, 6, 8, SOCK); rect(px, 9, 7, 10, 8, SOCK)
                    pt(px, 5, 7, INK); pt(px, 9, 7, INK)
                    pt(px, 7, 9, INK); pt(px, 8, 9, INK)
                    pt(px, 6, 10, INK); pt(px, 8, 10, INK); pt(px, 9, 10, INK)
                else:
                    pt(px, 11, 5, BONE_T)

                # Ribcage (3 rows), waist notch, pelvis
                rect(px, 5, 11, 10, 13, BONE_L)
                pt(px, 7, 11, BONE_T)
                rect(px, 5, 12, 6, 12, INK); rect(px, 9, 12, 10, 12, INK)
                pt(px, 9, 13, BONE_S)
                rect(px, 5, 14, 10, 14, INK)
                pt(px, 7, 14, BONE_T)
                rect(px, 5, 15, 10, 15, BONE_L)
                pt(px, 6, 15, BONE_W); pt(px, 9, 15, BONE_S)
                if APRON:
                    rect(px, 6, 14, 9, 15, ACC_M); rect(px, 6, 14, 8, 14, ACC_L)
                elif HELM:
                    rect(px, 6, 14, 9, 14, ACC_M); pt(px, 7, 14, (238, 198, 72, 255))
                else:
                    pt(px, 7, 11, ACC_M); pt(px, 8, 11, ACC_L)

                # Arms (swing opposite the legs)
                ly = 1 if step < 0 else (-1 if step > 0 else 0)
                ry = -ly
                pt(px, 4, 11, BONE_L); pt(px, 3, 12, BONE_L); pt(px, 3, 13, INK)
                rect(px, 2, 13 + ly, 3, 14 + ly, BONE_L); pt(px, 2, 14 + ly, BONE_S)
                pt(px, 11, 11, BONE_L); pt(px, 12, 12, BONE_L); pt(px, 12, 13, INK)
                rect(px, 12, 13 + ry, 13, 14 + ry, BONE_L); pt(px, 13, 14 + ry, BONE_S)

                # Legs: knee joint at y=16, shin y=17, feet y=18
                l_lift = 1 if step < 0 else 0
                r_lift = 1 if step > 0 else 0
                pt(px, 5, 16 - l_lift, BONE_L); pt(px, 6, 16 - l_lift, INK)
                rect(px, 5, 17 - l_lift, 6, 17 - l_lift, BONE_L)
                rect(px, 4, 18 - l_lift, 6, 18 - l_lift, BONE_L); pt(px, 6, 18 - l_lift, BONE_S)
                pt(px, 10, 16 - r_lift, BONE_L); pt(px, 9, 16 - r_lift, INK)
                rect(px, 9, 17 - r_lift, 10, 17 - r_lift, BONE_L)
                rect(px, 9, 18 - r_lift, 11, 18 - r_lift, BONE_L); pt(px, 9, 18 - r_lift, BONE_S)
            else:
                # Profile facing left (flipped for right)
                rect(px, 5, 4, 11, 4, BONE_L, flip)
                rect(px, 4, 5, 12, 5, BONE_L, flip)
                rect(px, 3, 6, 12, 8, BONE_L, flip)
                rect(px, 4, 9, 11, 9, BONE_L, flip)
                rect(px, 4, 10, 8, 10, BONE_L, flip)
                rect(px, 11, 6, 12, 8, BONE_S, flip)
                pt(px, 10, 9, BONE_S, flip); pt(px, 10, 5, BONE_T, flip)
                if HELM:
                    rect(px, 4, 4, 12, 5, HELM_M, flip); rect(px, 5, 4, 8, 4, HELM_L, flip)
                    rect(px, 3, 6, 12, 6, HELM_D, flip)
                elif APRON:
                    rect(px, 5, 4, 11, 5, (248, 250, 254, 255), flip)
                    pt(px, 12, 5, (218, 226, 238, 255), flip)
                rect(px, 4, 7, 5, 8, SOCK, flip); pt(px, 4, 7, INK, flip)
                pt(px, 3, 9, INK, flip)
                pt(px, 5, 10, INK, flip); pt(px, 7, 10, INK, flip)

                rect(px, 5, 11, 10, 13, BONE_L, flip)
                rect(px, 5, 12, 8, 12, INK, flip)
                rect(px, 9, 11, 10, 13, BONE_S, flip)
                rect(px, 5, 14, 10, 14, INK, flip)
                rect(px, 5, 15, 10, 15, BONE_L, flip)
                if APRON:
                    rect(px, 5, 14, 8, 15, ACC_M, flip)
                elif HELM:
                    rect(px, 6, 14, 9, 14, ACC_M, flip)
                else:
                    pt(px, 7, 11, ACC_M, flip)

                ax = 7 + step
                pt(px, ax, 12, BONE_L, flip); pt(px, ax, 13, INK, flip)
                rect(px, ax - 1, 14, ax, 15, BONE_L, flip)
                lx = 6 + step
                rx = 9 - step
                pt(px, lx, 16, BONE_L, flip); pt(px, lx, 17, BONE_L, flip)
                rect(px, lx - 1, 18, lx, 18, BONE_L, flip)
                pt(px, rx, 16, BONE_S, flip); pt(px, rx, 17, BONE_S, flip)
                rect(px, rx - 1, 18, rx, 18, BONE_S, flip)

            out.paste(add_1px_outline(im), (col_idx * 16, row_idx * 20))
    return out


def build_skel_rattle_prop():
    """4 frames of 20x24 (80x24): Mr. Bones waving. Same compact proportions as the walk
    sheets (skull 10x7, body ~15px tall), bottom-aligned in the frame so his feet stay put."""
    strip = Image.new("RGBA", (80, 24), (0, 0, 0, 0))
    from PIL import ImageDraw
    B_L = (249, 239, 225, 255)
    B_S = (207, 192, 202, 255)
    B_T = (181, 166, 133, 255)
    SOCK = (36, 30, 32, 255)
    INK = (14, 15, 18, 255)
    ox, oy = 2, 4   # 16x20 sheet cell -> bottom of the 20x24 frame (feet at y=22)
    for fi in range(4):
        im = Image.new("RGBA", (20, 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        sw = [0, 0, 1, 0][fi]   # tiny head tilt, body stays planted
        sk = oy + 4
        d.rectangle([ox + 5 + sw, sk, ox + 10 + sw, sk], fill=B_L)
        d.rectangle([ox + 4 + sw, sk + 1, ox + 11 + sw, sk + 1], fill=B_L)
        d.rectangle([ox + 3 + sw, sk + 2, ox + 12 + sw, sk + 4], fill=B_L)
        d.rectangle([ox + 4 + sw, sk + 5, ox + 11 + sw, sk + 5], fill=B_L)
        d.rectangle([ox + 5 + sw, sk + 6, ox + 10 + sw, sk + 6], fill=B_L)
        d.line([ox + 3 + sw, sk + 2, ox + 3 + sw, sk + 4], fill=B_S)
        d.line([ox + 12 + sw, sk + 2, ox + 12 + sw, sk + 4], fill=B_S)
        d.point((ox + 11 + sw, sk + 1), fill=B_T)
        d.rectangle([ox + 5 + sw, sk + 3, ox + 6 + sw, sk + 4], fill=SOCK)
        d.rectangle([ox + 9 + sw, sk + 3, ox + 10 + sw, sk + 4], fill=SOCK)
        d.point((ox + 7 + sw, sk + 5), fill=INK); d.point((ox + 8 + sw, sk + 5), fill=INK)
        for tx in (6, 8, 9):
            d.point((ox + tx + sw, sk + 6), fill=INK)
        # ribcage, waist, pelvis
        d.rectangle([ox + 5, oy + 11, ox + 10, oy + 13], fill=B_L)
        d.line([ox + 5, oy + 12, ox + 6, oy + 12], fill=INK); d.line([ox + 9, oy + 12, ox + 10, oy + 12], fill=INK)
        d.line([ox + 5, oy + 14, ox + 10, oy + 14], fill=INK)
        d.rectangle([ox + 5, oy + 15, ox + 10, oy + 15], fill=B_L)
        # resting left arm; right arm waves up beside the skull
        d.point((ox + 4, oy + 11), fill=B_L); d.point((ox + 3, oy + 12), fill=B_L); d.point((ox + 3, oy + 13), fill=INK)
        d.rectangle([ox + 2, oy + 13, ox + 3, oy + 14], fill=B_L)
        d.point((ox + 11, oy + 11), fill=B_L)
        wave = [(13, 10), (14, 9), (14, 8), (14, 9)][fi]
        d.line([ox + 11, oy + 11, ox + 12, oy + 11], fill=B_L)
        d.line([ox + 12, oy + 11, ox + wave[0], oy + wave[1] + 1], fill=B_L)
        d.rectangle([ox + wave[0], oy + wave[1] - 1, ox + wave[0] + 1, oy + wave[1]], fill=B_L)
        # legs + feet (little hop-in-place shuffle)
        j = 1 if fi % 2 else 0
        d.point((ox + 5, oy + 16 - j), fill=B_L); d.point((ox + 6, oy + 16 - j), fill=INK)
        d.rectangle([ox + 5, oy + 17 - j, ox + 6, oy + 17 - j], fill=B_L)
        d.rectangle([ox + 4, oy + 18 - j, ox + 6, oy + 18 - j], fill=B_L)
        d.point((ox + 10, oy + 16 - (1 - j)), fill=B_L); d.point((ox + 9, oy + 16 - (1 - j)), fill=INK)
        d.rectangle([ox + 9, oy + 17 - (1 - j), ox + 10, oy + 17 - (1 - j)], fill=B_L)
        d.rectangle([ox + 9, oy + 18 - (1 - j), ox + 11, oy + 18 - (1 - j)], fill=B_L)
        strip.paste(add_1px_outline(im), (fi * 20, 0))
    return strip


def build_minion_action_sheet(kind, v):
    """Generates a richly shaded 96x128 (3 cols x 4 rows of 32x32) animated working action sprite
    built directly from the villager's full spec so archetype hats/horns/ears NEVER shapeshift!"""
    out = Image.new("RGBA", (96, 128), (0, 0, 0, 0))
    from PIL import ImageDraw
    base_sheet = make_caped_minion_sheet(v)

    for row_idx in range(4):  # 0=down, 1=left, 2=right, 3=up
        for col_idx in range(3):  # 0=windup, 1=action, 2=follow-through
            canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            src_col = 1 if col_idx == 0 else (0 if col_idx == 1 else 2)
            body = base_sheet.crop((src_col * 16, row_idx * 20, (src_col + 1) * 16, (row_idx + 1) * 20))
            bob_y = -1 if col_idx == 1 else 0
            canvas.alpha_composite(body, (8, 7 + bob_y))

            tool = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            d = ImageDraw.Draw(tool)
            sw = [-3, 0, 3][col_idx]
            facing_l = (row_idx == 1)
            facing_r = (row_idx == 2)

            if kind == "broom":
                # Shaded oak shaft + 3-tone bristled straw broom with crimson twine & layered dust puffs!
                if facing_l:
                    hx, hy, bx, by = 14, 15, 5 + sw, 26
                elif facing_r:
                    hx, hy, bx, by = 18, 15, 26 + sw, 26
                else:
                    hx, hy, bx, by = 18 - sw // 2, 14, 13 + sw * 2, 26
                d.line([(hx, hy), (bx, by - 3)], fill=(124, 80, 42, 255), width=2)
                d.line([(hx, hy), (bx - 1, by - 4)], fill=(176, 124, 70, 255), width=1)
                d.polygon([(bx - 4, by), (bx + 4, by), (bx + 2, by - 4), (bx - 2, by - 4)], fill=(204, 162, 66, 255))
                d.polygon([(bx - 3, by), (bx + 1, by), (bx, by - 3), (bx - 2, by - 3)], fill=(238, 204, 98, 255))
                d.line([(bx - 1, by - 2), (bx - 1, by)], fill=(156, 114, 42, 255))
                d.line([(bx + 2, by - 2), (bx + 2, by)], fill=(156, 114, 42, 255))
                d.line([(bx - 2, by - 4), (bx + 2, by - 4)], fill=(196, 54, 58, 255))
                t_out = add_1px_outline(tool)
                if col_idx in (1, 2):
                    td = ImageDraw.Draw(t_out)
                    td.ellipse([bx - 7, by - 2, bx - 4, by + 1], fill=(214, 212, 204, 175))
                    td.ellipse([bx + 4, by - 3, bx + 7, by], fill=(214, 212, 204, 150))
            elif kind == "cook":
                # Shaded copper stirring ladle with gleaming broth & curling steam!
                sx = 7 if facing_l else (24 if facing_r else 16 + sw)
                sy = 16 + (-2 if col_idx == 1 else 0)
                d.line([(16, 18), (sx, sy)], fill=(132, 86, 46, 255), width=2)
                d.line([(16, 17), (sx, sy - 1)], fill=(178, 126, 72, 255), width=1)
                d.ellipse([sx - 3, sy - 2, sx + 3, sy + 2], fill=(196, 112, 54, 255))
                d.point((sx - 1, sy - 1), fill=(248, 178, 108, 255))
                t_out = add_1px_outline(tool)
                td = ImageDraw.Draw(t_out)
                td.point((sx, sy - 4 - col_idx), fill=(242, 246, 252, 210))
                td.point((sx + 2, sy - 6), fill=(242, 246, 252, 175))
            elif kind == "hammer":
                # Beveled 3-tone steel forging hammer on shaded oak handle + glowing orange-gold sparks!
                ang = [-6, -1, 4][col_idx]
                sx = 7 if facing_l else (24 if facing_r else 22)
                sy = 16 + ang
                d.line([(16, 18), (sx, sy)], fill=(124, 80, 42, 255), width=2)
                d.line([(16, 17), (sx, sy - 1)], fill=(168, 118, 68, 255), width=1)
                d.rectangle([sx - 3, sy - 2, sx + 3, sy + 2], fill=(116, 126, 142, 255))
                d.line([sx - 3, sy - 2, sx + 3, sy - 2], fill=(198, 208, 224, 255))
                d.line([sx - 3, sy + 2, sx + 3, sy + 2], fill=(74, 80, 94, 255))
                t_out = add_1px_outline(tool)
                if col_idx == 2:
                    td = ImageDraw.Draw(t_out)
                    for px_s, py_s, col_s in [
                        (sx - 4, sy + 3, (255, 228, 92, 255)),
                        (sx + 4, sy + 2, (255, 168, 52, 255)),
                        (sx, sy + 5, (255, 246, 176, 255)),
                    ]:
                        td.point((px_s, py_s), fill=col_s)
            elif kind == "water":
                # Shaded galvanized steel watering can with brass rim, top handle, curved spout & rose nozzle!
                sx = 6 if facing_l else (24 if facing_r else 21)
                sy = 18 + (-1 if col_idx == 1 else 0)
                d.arc([sx - 2, sy - 5, sx + 2, sy - 1], 180, 360, fill=(104, 124, 144, 255))
                d.rounded_rectangle([sx - 3, sy - 2, sx + 3, sy + 3], radius=1, fill=(118, 142, 166, 255))
                d.line([sx - 2, sy - 2, sx + 2, sy - 2], fill=(216, 176, 72, 255))  # brass rim
                d.line([sx - 2, sy - 1, sx - 2, sy + 2], fill=(176, 202, 224, 255))  # metallic highlight
                spout_x = sx - 5 if facing_l else sx + 5
                d.line([(sx + (-2 if facing_l else 2), sy + 1), (spout_x, sy - 2)], fill=(154, 178, 202, 255), width=2)
                d.rectangle([spout_x - 1, sy - 3, spout_x + 1, sy - 1], fill=(224, 184, 78, 255))  # brass rose!
                t_out = add_1px_outline(tool)
                if col_idx in (1, 2):
                    td = ImageDraw.Draw(t_out)
                    td.point((spout_x, sy + 1 + col_idx), fill=(112, 218, 255, 245))
                    td.point((spout_x + (-1 if facing_l else 1), sy + 3), fill=(184, 244, 255, 225))
            elif kind == "net":
                # Woven-mesh butterfly net with bamboo handle & golden brass hoop rim!
                ang = [-4, 0, 4][col_idx]
                sx = 5 if facing_l else (26 if facing_r else 22 + ang)
                sy = 11 + (2 if col_idx == 2 else -2)
                d.line([(16, 18), (sx, sy + 3)], fill=(138, 92, 48, 255), width=2)
                d.ellipse([sx - 4, sy - 3, sx + 4, sy + 3], fill=(214, 232, 244, 165), outline=(214, 168, 56, 255))
                d.line([sx - 2, sy - 2, sx + 2, sy + 2], fill=(242, 248, 255, 140))
                d.line([sx + 2, sy - 2, sx - 2, sy + 2], fill=(242, 248, 255, 140))
                t_out = add_1px_outline(tool)
            elif kind == "pellet":
                # Tossing glowing 3-tone emerald & cyan slime moss orbs!
                sx = 6 if facing_l else (25 if facing_r else 19 + sw)
                sy = 15 + (-3 if col_idx == 1 else 1)
                d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(92, 224, 76, 255))
                d.point((sx - 1, sy - 1), fill=(214, 255, 186, 255))
                t_out = add_1px_outline(tool)
                if col_idx in (1, 2):
                    td = ImageDraw.Draw(t_out)
                    px2 = sx + (-4 if facing_l else 4)
                    td.ellipse([px2 - 2, sy - 4, px2 + 1, sy - 1], fill=(82, 224, 248, 240))
                    td.point((px2 - 1, sy - 3), fill=(224, 252, 255, 255))
            else:  # wrench / scrub fallback
                sx = 7 if facing_l else (24 if facing_r else 21)
                sy = 16 + ([-3, 0, 3][col_idx])
                d.line([(16, 18), (sx, sy)], fill=(132, 144, 160, 255), width=2)
                d.rectangle([sx - 2, sy - 2, sx + 2, sy + 2], fill=(198, 210, 226, 255))
                t_out = add_1px_outline(tool)

            canvas.alpha_composite(t_out, (0, 0))
            out.paste(canvas, (col_idx * 32, row_idx * 32))
    return out


def build_skeleton_action_sheet(kind, skel_spec):
    """Generates a richly shaded 96x128 (3x4 of 32x32) animated working action sprite for a Skeleton!"""
    out = Image.new("RGBA", (96, 128), (0, 0, 0, 0))
    from PIL import ImageDraw
    base_sheet = make_skeleton_sheet(skel_spec)
    for row_idx in range(4):
        for col_idx in range(3):
            canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            src_col = 1 if col_idx == 0 else (0 if col_idx == 1 else 2)
            body = base_sheet.crop((src_col * 16, row_idx * 20, (src_col + 1) * 16, (row_idx + 1) * 20))
            canvas.alpha_composite(body, (8, 7 + (-1 if col_idx == 1 else 0)))
            tool = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            d = ImageDraw.Draw(tool)
            sw = [-2, 0, 2][col_idx]
            facing_l = (row_idx == 1)
            facing_r = (row_idx == 2)
            if kind == "scrub":
                # Shaded ceramic plate + golden sponge + glossy specular soap bubbles off to side (keeps chibi face clear!)
                sx = 7 if facing_l else (24 if facing_r else 18 + sw)
                sy = 21 + (-1 if col_idx == 1 else 0)
                d.ellipse([sx - 3, sy - 2, sx + 3, sy + 2], fill=(214, 220, 228, 255))
                d.ellipse([sx - 2, sy - 1, sx + 2, sy + 1], fill=(248, 248, 244, 255))
                d.rectangle([sx - 1, sy - 2, sx + 1, sy], fill=(244, 204, 72, 255))  # sponge!
                t_out = add_1px_outline(tool)
                td = ImageDraw.Draw(t_out)
                bx_off = -5 if facing_l else 5
                for bx, by in [(sx + bx_off, sy - 3 - col_idx), (sx + bx_off + (1 if not facing_l else -1), sy - 6), (sx + bx_off, sy - 9)]:
                    if 1 <= bx <= 30 and 1 <= by <= 30:
                        td.ellipse([bx - 1, by - 1, bx + 1, by + 1], fill=(186, 238, 255, 225))
                        td.point((bx - 1, by - 1), fill=(255, 255, 255, 255))
            else:  # beveled steel bone-wrench!
                sx = 7 if facing_l else (24 if facing_r else 21)
                sy = 16 + ([-3, 0, 3][col_idx])
                d.line([(16, 18), (sx, sy)], fill=(124, 134, 150, 255), width=2)
                d.line([(16, 17), (sx, sy - 1)], fill=(198, 208, 224, 255), width=1)
                d.rectangle([sx - 2, sy - 2, sx + 2, sy + 2], fill=(176, 188, 206, 255))
                d.point((sx, sy), fill=(48, 52, 62, 255))  # wrench U-jaw notch
                t_out = add_1px_outline(tool)
            canvas.alpha_composite(t_out, (0, 0))
            out.paste(canvas, (col_idx * 32, row_idx * 32))
    return out


def build_pet_mimic_strip():
    """4 frames of 20x20 (80x20): Rich mahogany & 3-tone gold chest matching static 25x25 chests -> yawning Mimic!"""
    strip = Image.new("RGBA", (80, 20), (0, 0, 0, 0))
    from PIL import ImageDraw
    wood_d = (88, 48, 26, 255)
    wood_m = (128, 72, 38, 255)
    wood_h = (164, 98, 52, 255)
    gold_d = (146, 102, 28, 255)
    gold_m = (214, 166, 52, 255)
    gold_h = (252, 224, 112, 255)
    for fi in range(4):
        im = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Shaded mahogany lower box with wood planks & vertical gold straps
        d.rounded_rectangle([2, 10, 17, 18], radius=2, fill=wood_d)
        d.rectangle([3, 11, 16, 17], fill=wood_m)
        d.line([3, 14, 16, 14], fill=wood_d)
        d.line([3, 16, 16, 16], fill=wood_d)
        for sx in (4, 14):
            d.rectangle([sx, 10, sx + 1, 18], fill=gold_m)
            d.line([sx, 11, sx, 17], fill=gold_h)
        d.rectangle([2, 10, 17, 12], fill=gold_m)
        d.line([3, 10, 16, 10], fill=gold_h)
        d.rectangle([8, 10, 11, 14], fill=gold_h)
        d.point((9, 12), fill=OUTLINE)

        if fi == 0:
            # Closed arched mahogany & gold-banded lid (exact twin of static Treasury chests!)
            d.rounded_rectangle([2, 4, 17, 11], radius=3, fill=wood_m)
            d.rectangle([4, 5, 15, 8], fill=wood_h)
            d.line([5, 5, 14, 5], fill=(192, 126, 72, 255))
            d.line([3, 9, 16, 9], fill=wood_d)
            for sx in (4, 14):
                d.rectangle([sx, 4, sx + 1, 11], fill=gold_m)
                d.line([sx, 5, sx, 10], fill=gold_h)
            d.rectangle([2, 9, 17, 11], fill=gold_m)
            d.line([3, 9, 16, 9], fill=gold_h)
            d.rectangle([8, 9, 11, 13], fill=gold_h)
            d.point((9, 11), fill=OUTLINE)
        else:
            lift = [0, 2, 4, 3][fi]
            # Deep shaded crimson gullet & gleaming ivory fangs
            d.rectangle([3, 10 - lift, 16, 11], fill=(44, 14, 24, 255))
            d.rectangle([4, 10 - lift + 1, 15, 10], fill=(78, 22, 36, 255))
            for tx in (4, 7, 12, 15):
                d.point((tx, 10 - lift + 1), fill=(252, 248, 236, 255))
                d.point((tx, 10), fill=(242, 236, 218, 255))
            # Curved 2-tone shaded pink tongue wagging out
            tw = 1 if fi == 2 else (-1 if fi == 3 else 0)
            d.polygon([(8, 11), (12, 11), (11 + tw, 17), (9 + tw, 17)], fill=(218, 72, 114, 255))
            d.line([(9, 11), (10 + tw, 16)], fill=(252, 148, 178, 255))
            # Raised shaded mahogany & gold lid with expressive glossy googly eyes!
            d.rounded_rectangle([2, 4 - lift, 17, 10 - lift], radius=3, fill=wood_m)
            d.rectangle([4, 5 - lift, 15, 7 - lift], fill=wood_h)
            for sx in (4, 14):
                d.rectangle([sx, 4 - lift, sx + 1, 9 - lift], fill=gold_m)
            d.ellipse([4, 5 - lift, 8, 9 - lift], fill=(252, 252, 255, 255))
            d.ellipse([11, 5 - lift, 15, 9 - lift], fill=(252, 252, 255, 255))
            d.rectangle([6, 6 - lift, 7, 8 - lift], fill=(18, 16, 24, 255))
            d.rectangle([12, 6 - lift, 13, 8 - lift], fill=(18, 16, 24, 255))
            d.point((6, 6 - lift), fill=(255, 255, 255, 255))
            d.point((12, 6 - lift), fill=(255, 255, 255, 255))
        strip.paste(add_1px_outline(im), (fi * 20, 0))
    return strip


def build_skel_puppy_strip():
    """64x32 (4 frames x 2 rows of 16x16): Shaded Biscuit the Skeletal Puppy with red collar & gold bone tag!"""
    strip = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    from PIL import ImageDraw
    B_L = (250, 246, 232, 255)
    B_M = (220, 212, 190, 255)
    B_D = (164, 156, 136, 255)
    B_DD = (118, 110, 96, 255)
    for row_i in range(2):
        for fi in range(4):
            im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            bob = -1 if fi in (1, 3) else 0
            # Shaded arched spine & ribcage
            d.rounded_rectangle([4, 8 + bob, 10, 11 + bob], radius=1, fill=B_DD)
            d.line([4, 8 + bob, 10, 8 + bob], fill=B_L)
            for rx in (5, 7, 9):
                d.line([rx, 8 + bob, rx, 11 + bob], fill=B_M)
                d.point((rx, 8 + bob), fill=B_L)
            # Red leather puppy collar + tiny golden bone tag!
            d.rectangle([9, 7 + bob, 10, 10 + bob], fill=(214, 46, 58, 255))
            d.point((10, 10 + bob), fill=(246, 206, 72, 255))
            # Rounded puppy skull with snout highlight, nose tip & floppy shaded bone ear
            d.rounded_rectangle([10, 5 + bob, 14, 9 + bob], radius=1, fill=B_M)
            d.line([10, 5 + bob, 13, 5 + bob], fill=B_L)
            d.point((14, 7 + bob), fill=(26, 22, 30, 255))        # puppy nose
            d.point((12, 6 + bob), fill=(18, 16, 24, 255))
            d.point((12, 7 + bob), fill=(112, 248, 255, 255))    # glowing cyan pup eye!
            d.rectangle([9, 5 + bob, 10, 8 + bob], fill=B_D)     # floppy ear
            d.point((9, 5 + bob), fill=B_M)
            # Wagging jointed bone tail!
            ty = 5 + bob + (2 if fi % 2 else 0)
            d.line([(4, 8 + bob), (2, ty)], fill=B_L)
            d.point((2, ty), fill=B_M)
            # Articulated trotting bony legs with shaded rear leg
            st = 1 if fi in (0, 1) else -1
            d.line([(5, 11 + bob), (4 + st, 14)], fill=B_D)
            d.line([(6, 11 + bob), (6 + st, 14)], fill=B_L)
            d.line([(9, 11 + bob), (8 - st, 14)], fill=B_D)
            d.line([(10, 11 + bob), (10 - st, 14)], fill=B_L)
            out = add_1px_outline(im)
            if row_i == 1:
                out = out.transpose(Image.FLIP_LEFT_RIGHT)
            strip.paste(out, (fi * 16, row_i * 16))
    return strip


def build_skel_collapse_strip():
    """4 frames of 28x24 (112x24): compact skeleton (same size as walkers) tripping ->
    bone pile with rolled skull -> magnetic snap back. Feet/pile sit on y=22."""
    strip = Image.new("RGBA", (112, 24), (0, 0, 0, 0))
    from PIL import ImageDraw
    B_L = (249, 239, 225, 255)
    B_S = (207, 192, 202, 255)
    B_T = (181, 166, 133, 255)
    SOCK = (36, 30, 32, 255)
    INK = (14, 15, 18, 255)

    def skull(d, x, y, face=True):
        """10x7 skull, top-left at (x, y)."""
        d.rectangle([x + 2, y, x + 7, y], fill=B_L)
        d.rectangle([x + 1, y + 1, x + 8, y + 1], fill=B_L)
        d.rectangle([x, y + 2, x + 9, y + 4], fill=B_L)
        d.rectangle([x + 1, y + 5, x + 8, y + 5], fill=B_L)
        d.rectangle([x + 2, y + 6, x + 7, y + 6], fill=B_L)
        d.line([x, y + 2, x, y + 4], fill=B_S); d.line([x + 9, y + 2, x + 9, y + 4], fill=B_S)
        d.point((x + 8, y + 1), fill=B_T)
        if face:
            d.rectangle([x + 2, y + 3, x + 3, y + 4], fill=SOCK)
            d.rectangle([x + 6, y + 3, x + 7, y + 4], fill=SOCK)
            d.point((x + 4, y + 5), fill=INK); d.point((x + 5, y + 5), fill=INK)
            d.point((x + 3, y + 6), fill=INK); d.point((x + 5, y + 6), fill=INK); d.point((x + 6, y + 6), fill=INK)

    def ribs(d, x, y):
        """6x5 ribcage + waist + pelvis rows (x..x+5, y..y+4)."""
        d.rectangle([x, y, x + 5, y + 2], fill=B_L)
        d.line([x, y + 1, x + 1, y + 1], fill=INK); d.line([x + 4, y + 1, x + 5, y + 1], fill=INK)
        d.line([x, y + 3, x + 5, y + 3], fill=INK)
        d.line([x, y + 4, x + 5, y + 4], fill=B_L)

    for fi in range(4):
        im = Image.new("RGBA", (28, 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if fi == 0:
            # Tripping: skull lurching forward, ribs behind it, limbs flailing
            skull(d, 12, 8)
            ribs(d, 8, 15)
            d.line([(14, 15), (19, 12)], fill=B_L, width=1)       # arm thrown up
            d.rectangle([19, 10, 20, 11], fill=B_L)
            d.line([(8, 16), (4, 14)], fill=B_L, width=1)
            d.rectangle([2, 13, 3, 14], fill=B_L)
            d.line([(9, 20), (6, 22)], fill=B_L, width=1); d.rectangle([4, 22, 6, 22], fill=B_S)
            d.line([(13, 20), (18, 21)], fill=B_L, width=1); d.rectangle([18, 22, 21, 22], fill=B_S)
        elif fi in (1, 2):
            jit = 1 if fi == 2 else 0
            d.ellipse([3, 18, 15, 22], fill=B_S)
            d.line([(4, 21), (14, 18 + jit)], fill=B_L, width=2)
            d.line([(5, 18), (14, 21 - jit)], fill=B_L, width=2)
            d.line([(7, 20 + jit), (12, 20 + jit)], fill=INK)
            skull(d, 16 + jit, 16, face=True)
        else:
            # Snapped back together, standing at the same size as the walkers
            skull(d, 9, 8)
            ribs(d, 11, 15)
            d.point((10, 15), fill=B_L); d.point((9, 16), fill=B_L); d.rectangle([8, 17, 9, 18], fill=B_L)
            d.point((17, 15), fill=B_L); d.point((18, 16), fill=B_L); d.rectangle([18, 17, 19, 18], fill=B_L)
            d.point((11, 20), fill=B_L); d.rectangle([11, 21, 12, 21], fill=B_L); d.rectangle([10, 22, 12, 22], fill=B_L)
            d.point((16, 20), fill=B_L); d.rectangle([15, 21, 16, 21], fill=B_L); d.rectangle([15, 22, 17, 22], fill=B_L)
        out = add_1px_outline(im)
        if fi == 3:
            od = ImageDraw.Draw(out)
            od.point((7, 14), fill=(112, 248, 255, 235)); od.point((21, 14), fill=(112, 248, 255, 235))
            od.point((14, 6), fill=(210, 255, 255, 230))
        strip.paste(out, (fi * 28, 0))
    return strip


def build_mouse_strip():
    """48x24 (4 frames x 2 rows of 12x12): Shaded plump 3-tone scurrying Dungeon Mouse!"""
    strip = Image.new("RGBA", (48, 24), (0, 0, 0, 0))
    from PIL import ImageDraw
    for row_i in range(2):
        for fi in range(4):
            im = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            bob = -1 if fi % 2 else 0
            # Curled shaded pink tail
            d.line([(1, 9 + bob), (3, 7 + bob)], fill=(214, 134, 148, 255))
            # 3-tone shaded warm-grey body + dorsal highlight + tiny paws
            d.ellipse([3, 6 + bob, 9, 10 + bob], fill=(118, 114, 124, 255))
            d.ellipse([4, 6 + bob, 8, 8 + bob], fill=(166, 162, 174, 255))
            d.point((5, 6 + bob), fill=(204, 200, 212, 255))
            d.point((9, 8 + bob), fill=(244, 166, 180, 255))  # rosy nose
            d.point((8, 7 + bob), fill=(18, 16, 22, 255))     # eye
            d.rectangle([6, 4 + bob, 7, 6 + bob], fill=(162, 156, 168, 255))
            d.point((6, 5 + bob), fill=(238, 158, 174, 255))  # pink inner ear
            out = add_1px_outline(im)
            if row_i == 1:
                out = out.transpose(Image.FLIP_LEFT_RIGHT)
            strip.paste(out, (fi * 12, row_i * 12))
    return strip


def build_spider_strip():
    """32x16 (2 frames of 16x16): Plump shaded dark-plum Dungeon Spider with violet sheen & 4 bright emerald eyes!"""
    strip = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    from PIL import ImageDraw
    for fi in range(2):
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        w = 1 if fi == 1 else 0
        # 8 articulated shaded legs (readable against dark dungeon stone!)
        for ly in (5, 7, 9, 11):
            d.line([(5, 8), (2, ly + (w if ly % 4 == 1 else -w))], fill=(76, 68, 92, 255))
            d.line([(10, 8), (13, ly + (-w if ly % 4 == 1 else w))], fill=(76, 68, 92, 255))
        # Plump shaded indigo-plum abdomen with glossy top sheen
        d.ellipse([4, 4, 11, 11], fill=(54, 48, 72, 255))
        d.ellipse([5, 5, 9, 8], fill=(92, 82, 118, 255))
        d.point((6, 5), fill=(148, 134, 184, 255))
        # 4 bright emerald glossy eyes
        d.point((6, 9), fill=(116, 248, 96, 255)); d.point((9, 9), fill=(116, 248, 96, 255))
        d.point((7, 8), fill=(196, 255, 168, 255)); d.point((8, 8), fill=(196, 255, 168, 255))
        strip.paste(add_1px_outline(im), (fi * 16, 0))
    return strip


def build_boxing_glove_strip():
    """60x24 (3 frames of 20x24): Richly shaded 3-tone crimson leather boxing glove on shiny steel spring!"""
    strip = Image.new("RGBA", (60, 24), (0, 0, 0, 0))
    from PIL import ImageDraw
    heights = [14, 6, 3]
    for fi, gy in enumerate(heights):
        im = Image.new("RGBA", (20, 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Metallic shaded steel accordion spring coil
        for sy in range(21, gy + 7, -3):
            d.line([(7, sy), (12, sy - 2)], fill=(134, 144, 160, 255), width=2)
            d.line([(8, sy - 1), (11, sy - 2)], fill=(224, 232, 244, 255), width=1)
        # Padded 3-tone crimson leather boxing glove + thumb + shaded white cuff
        d.rounded_rectangle([5, gy, 14, gy + 8], radius=4, fill=(168, 28, 36, 255))
        d.rounded_rectangle([5, gy, 12, gy + 6], radius=3, fill=(222, 46, 56, 255))
        d.ellipse([6, gy + 1, 10, gy + 4], fill=(252, 132, 136, 255))
        d.point((7, gy + 2), fill=(255, 214, 214, 255))
        d.rectangle([12, gy + 4, 15, gy + 7], fill=(196, 36, 46, 255))  # padded thumb
        d.rectangle([6, gy + 7, 13, gy + 9], fill=(214, 210, 200, 255))
        d.line([7, gy + 7, 12, gy + 7], fill=(252, 250, 244, 255))
        strip.paste(add_1px_outline(im), (fi * 20, 0))
    return strip


def build_mustache_rattles_sheet():
    """48x80: Undercover Rattles wearing a glorious shaded 3-tone curly brown handlebar mustache!"""
    sh = make_skeleton_sheet(SKELETONS[0]).copy()
    from PIL import ImageDraw
    d = ImageDraw.Draw(sh)
    for row_i in range(4):
        if row_i == 3:
            continue
        for col_i in range(3):
            ox, oy = col_i * 16, row_i * 20
            if row_i == 0:
                d.rectangle([ox + 4, oy + 9, ox + 11, oy + 10], fill=(92, 52, 26, 255))
                d.line([ox + 5, oy + 9, ox + 10, oy + 9], fill=(154, 98, 54, 255))
                d.point((ox + 3, oy + 10), fill=(92, 52, 26, 255))
                d.point((ox + 12, oy + 10), fill=(92, 52, 26, 255))
            elif row_i == 1:
                d.rectangle([ox + 3, oy + 9, ox + 7, oy + 10], fill=(92, 52, 26, 255))
                d.line([ox + 3, oy + 9, ox + 6, oy + 9], fill=(154, 98, 54, 255))
            else:
                d.rectangle([ox + 8, oy + 9, ox + 12, oy + 10], fill=(92, 52, 26, 255))
                d.line([ox + 9, oy + 9, ox + 12, oy + 9], fill=(154, 98, 54, 255))
    return sh


SKELETONS = [
    {"id": "rattles", "eye": (112, 248, 255), "accent": (146, 62, 198), "helm": False, "apron": False},
    {"id": "clatter", "eye": (255, 196, 78),  "accent": (188, 52, 58),  "helm": True,  "apron": False},
    {"id": "marrow",  "eye": (168, 255, 146), "accent": (68, 128, 198), "helm": False, "apron": True},
]

MINION_ACTION_ROLES = {
    "pips": "broom",
    "cinder": "cook", "crump": "cook", "vexia": "cook",
    "bellow": "hammer", "clank": "hammer", "sprocket": "hammer",
    "bramble": "water", "thistle": "water", "nettle": "water",
    "inkwell": "net",
    "oozbert": "pellet", "gloop": "pellet",
}


def main():
    v_by_id = {v["id"]: v for v in VILLAGERS}
    for v in VILLAGERS:
        sh = make_caped_minion_sheet(v)
        sh.save(os.path.join(OUT_DIR, f"vile_{v['id']}.png"))

    for sk in SKELETONS:
        make_skeleton_sheet(sk).save(os.path.join(OUT_DIR, f"vile_skel_{sk['id']}.png"))
    build_skel_rattle_prop().save(os.path.join(OUT_DIR, "vile_skel_rattle_prop.png"))
    build_mustache_rattles_sheet().save(os.path.join(OUT_DIR, "vile_mustache_rattles.png"))

    # Color- and archetype-matched per-minion 32x32 working action sheets!
    for vid, kind in MINION_ACTION_ROLES.items():
        v = v_by_id[vid]
        build_minion_action_sheet(kind, v).save(os.path.join(OUT_DIR, f"vile_action_{vid}.png"))
    build_skeleton_action_sheet("scrub", SKELETONS[2]).save(os.path.join(OUT_DIR, "vile_action_marrow.png"))
    build_skeleton_action_sheet("wrench", SKELETONS[0]).save(os.path.join(OUT_DIR, "vile_action_rattles.png"))

    # New Pet, Critter & Comedy Gag spritesheets!
    build_pet_mimic_strip().save(os.path.join(OUT_DIR, "vile_pet_mimic.png"))
    build_skel_puppy_strip().save(os.path.join(OUT_DIR, "vile_skel_puppy.png"))
    build_skel_collapse_strip().save(os.path.join(OUT_DIR, "vile_skel_collapse.png"))
    build_mouse_strip().save(os.path.join(OUT_DIR, "vile_mouse.png"))
    build_spider_strip().save(os.path.join(OUT_DIR, "vile_spider.png"))
    build_boxing_glove_strip().save(os.path.join(OUT_DIR, "vile_boxing_glove.png"))

    build_plant_strip("flytrap").save(os.path.join(OUT_DIR, "vile_plant_flytrap.png"))
    build_plant_strip("snapmaw").save(os.path.join(OUT_DIR, "vile_plant_snapmaw.png"))
    build_plant_swallow_strip().save(os.path.join(OUT_DIR, "vile_plant_swallow.png"))

    for name, rgb in (
        ("lime",   (118, 236, 76)),
        ("purple", (176, 86, 238)),
        ("cyan",   (74, 224, 238)),
        ("amber",  (244, 144, 54)),
    ):
        build_slime_strip(rgb).save(os.path.join(OUT_DIR, f"vile_slime_{name}.png"))

    build_megaslime_strip().save(os.path.join(OUT_DIR, "vile_megaslime.png"))
    build_summons_strip().save(os.path.join(OUT_DIR, "vile_summons.png"))
    build_ritual_candle_strip().save(os.path.join(OUT_DIR, "vile_ritual_candle.png"))
    build_flapping_book_strip().save(os.path.join(OUT_DIR, "vile_flapping_book.png"))
    build_tesla_coil_strip().save(os.path.join(OUT_DIR, "vile_tesla_coil.png"))
    build_captive_knight_strip().save(os.path.join(OUT_DIR, "vile_captive_knight.png"))
    build_paladin_dummy_strip().save(os.path.join(OUT_DIR, "vile_paladin_dummy.png"))
    build_captive_pie_strip().save(os.path.join(OUT_DIR, "vile_captive_pie.png"))
    print(f"Built {len(VILLAGERS)} minions + {len(SKELETONS)} skeletons + {len(MINION_ACTION_ROLES)+2} color-matched action sheets + 7 new pet/critter/gag strips!")


if __name__ == "__main__":
    main()
