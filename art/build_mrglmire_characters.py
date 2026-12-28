#!/usr/bin/env python3
"""Character, hatchling, action, and creature sprite generator for Mrglmire Cove (mrglmire).

Builds upon the slim, wiry, hunched 24x24 amphibian finfolk silhouette (72x96 3x4 walk sheets,
rendered at Config.VILLAGER_SCALE = 1.25 -> 30x30 px) across all 4 coastal/swamp tribes plus
Chieftain Rrlglug, tadpole hatchlings, 4-direction 32x32 work action sheets (96x128), and
ambient reef crab & outrigger dugout canoe sprites.
"""
import colorsys
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "app", "assets")
CHARA_DIR = os.path.join(ROOT, "app", "addons", "SuperRetroWorld_Farming", "Characters", "Characters")
os.makedirs(OUT, exist_ok=True)

from art.build_mycelin_characters import make_mycelin_sheet

OUTLINE = (18, 16, 22, 255)


def ramp4(rgb):
    h, s, v = colorsys.rgb_to_hsv(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
    def mk(hh, ss, vv):
        rr, gg, bb = colorsys.hsv_to_rgb(hh % 1.0, max(0.0, min(1.0, ss)), max(0.0, min(1.0, vv)))
        return (int(round(rr * 255)), int(round(gg * 255)), int(round(bb * 255)), 255)
    dd = mk(h + 0.04, s * 1.06 + 0.04, v * 0.34 + 0.03)
    d = mk(h + 0.02, s * 1.04 + 0.02, v * 0.62)
    m = (rgb[0], rgb[1], rgb[2], 255)
    l = mk(h - 0.02, s * 0.88, min(0.99, v * 1.16 + 0.10))
    return dd, d, m, l


def add_1px_outline(im, out_col=OUTLINE):
    px_in = im.load()
    w, h = im.size
    res = im.copy()
    opx = res.load()
    for yy in range(h):
        for xx in range(w):
            if px_in[xx, yy][3] == 0:
                for nx, ny in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px_in[nx, ny][3] > 0:
                        opx[xx, yy] = out_col
                        break
    return res


def px_pt(px, x, y, col, flip=False, w=24, h=24):
    tx = (w - 1 - x) if flip else x
    if 1 <= tx <= w - 2 and 1 <= y <= h - 2:
        px[tx, y] = col


def px_rect(px, x0, y0, x1, y1, col, flip=False, w=24, h=24):
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            px_pt(px, xx, yy, col, flip, w, h)


def px_line(px, x0, y0, x1, y1, col, flip=False, w=24, h=24):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / float(steps)
        px_pt(px, int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)), col, flip, w, h)


CAST_VARIANTS = [
    {
        "file": "mrgl_chieftain.png",
        "skin": (40, 158, 148),
        "spot": (24, 96, 124),
        "belly": (188, 234, 214),
        "spike": (238, 62, 44),
        "tip": (244, 92, 38),
        "tip_mid": (250, 196, 54),
        "eye": (255, 224, 64),
        "gear": "crown",
    },
    {
        "file": "mrgl_mirefin.png",
        "skin": (118, 212, 42),
        "spot": (28, 138, 152),
        "belly": (206, 232, 162),
        "spike": (222, 42, 34),
        "tip": (236, 68, 32),
        "tip_mid": (246, 178, 38),
        "eye": (238, 86, 58),
        "gear": None,
    },
    {
        "file": "mrgl_mirefin_shaman.png",
        "skin": (92, 184, 58),
        "spot": (44, 118, 86),
        "belly": (196, 228, 152),
        "spike": (166, 246, 74),
        "tip": (198, 224, 56),
        "tip_mid": (132, 214, 96),
        "eye": (255, 196, 58),
        "gear": "shroom_cap",
    },
    {
        "file": "mrgl_tidefin.png",
        "skin": (46, 176, 152),
        "spot": (32, 92, 156),
        "belly": (182, 234, 214),
        "spike": (242, 112, 44),
        "tip": (242, 112, 44),
        "tip_mid": (248, 206, 86),
        "eye": (255, 206, 52),
        "gear": "shells",
    },
    {
        "file": "mrgl_tidefin_trader.png",
        "skin": (64, 192, 176),
        "spot": (36, 116, 162),
        "belly": (204, 242, 226),
        "spike": (246, 168, 52),
        "tip": (242, 142, 48),
        "tip_mid": (252, 218, 108),
        "eye": (255, 162, 68),
        "gear": "pearls",
    },
    {
        "file": "mrgl_reefclaw.png",
        "skin": (204, 72, 66),
        "spot": (122, 32, 54),
        "belly": (246, 204, 168),
        "spike": (250, 198, 48),
        "tip": (248, 186, 44),
        "tip_mid": (238, 128, 52),
        "eye": (106, 246, 218),
        "gear": "spear",
    },
    {
        "file": "mrgl_reefclaw_scout.png",
        "skin": (218, 102, 56),
        "spot": (138, 48, 44),
        "belly": (248, 216, 174),
        "spike": (244, 226, 88),
        "tip": (238, 194, 62),
        "tip_mid": (242, 148, 58),
        "eye": (126, 250, 196),
        "gear": None,
    },
    {
        "file": "mrgl_deepfin.png",
        "skin": (72, 96, 186),
        "spot": (46, 42, 118),
        "belly": (168, 208, 244),
        "spike": (64, 236, 224),
        "tip": (74, 224, 232),
        "tip_mid": (132, 148, 244),
        "eye": (255, 234, 108),
        "gear": "staff",
    },
]


def refine_shapes(im, v):
    """Clarity pass (proportions untouched): crisp dark seam where the crest meets the head,
    a bright rim on skin edges facing the light, and darker limbs so they separate from the torso."""
    px = im.load()
    w, h = im.size
    skin = set(ramp4(v["skin"]))
    spike = set(ramp4(v["spike"]))
    S_DD, S_D, S_M, S_L = ramp4(v["skin"])
    src = im.copy().load()

    def a(x, y):
        return 0 <= x < w and 0 <= y < h and src[x, y][3] > 0

    for y in range(h):
        for x in range(w):
            c = src[x, y]
            if c[3] == 0:
                continue
            if c in skin:
                # seam against crest above
                if y > 0 and src[x, y - 1] in spike:
                    px[x, y] = S_DD
                # rim light on top/left silhouette edge
                elif not a(x, y - 1) or not a(x - 1, y):
                    px[x, y] = S_L
                # limbs: skin pixels with transparent neighbours on both sides are thin limbs -> darker
                elif c == S_M and (not a(x - 1, y)) + (not a(x + 1, y)) >= 1 and (not a(x, y + 1)):
                    px[x, y] = S_D
    return im


def draw_finfolk_v3_frame(v, direction, frame_idx):
    """Slim, wiry, hunched 24x24 finfolk frame with role gear accents."""
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    px = im.load()

    S_DD, S_D, S_M, S_L = ramp4(v["skin"])
    SP_DD, SP_D, SP_M, SP_L = ramp4(v["spot"])
    B_DD, B_D, B_M, B_L = ramp4(v["belly"])
    K_DD, K_D, K_M, K_L = ramp4(v["spike"])
    T_DD, T_D, T_M, T_L = ramp4(v["tip"])
    TM = (*v["tip_mid"], 255)
    EYE_M = (*v["eye"], 255)
    EYE_L = (min(255, v["eye"][0] + 55), min(255, v["eye"][1] + 55), min(255, v["eye"][2] + 55), 255)
    EYE_D = (max(0, int(v["eye"][0] * 0.52)), max(0, int(v["eye"][1] * 0.52)), max(0, int(v["eye"][2] * 0.52)), 255)
    PUPIL = (18, 14, 18, 255)
    WHITE = (248, 248, 242, 255)
    MOUTH = (48, 16, 22, 255)
    GUMS = (144, 48, 56, 255)
    GOLD = (250, 212, 76, 255)
    GOLD_D = (186, 134, 34, 255)
    PEARL = (176, 250, 255, 255)
    WOOD = (134, 94, 56, 255)
    BONE = (238, 232, 210, 255)

    gear = v.get("gear")
    bob = -1 if frame_idx in (0, 2) else 0
    step = -1 if frame_idx == 0 else (1 if frame_idx == 2 else 0)
    sway = step

    if direction == 0:
        y0 = 8 + bob
        px_line(px, 6 + sway, max(1, y0 - 4), 8, y0 + 1, K_M); px_pt(px, 6 + sway, max(1, y0 - 4), K_L)
        px_line(px, 9 + sway, max(1, y0 - 7), 10, y0, K_M); px_pt(px, 9 + sway, max(1, y0 - 7), K_L)
        px_line(px, 12 + sway, max(1, y0 - 7), 12, y0 + 1, K_L); px_pt(px, 12, y0, K_M)
        px_line(px, 15 + sway, max(1, y0 - 7), 14, y0, K_M); px_pt(px, 15 + sway, max(1, y0 - 7), K_L)
        px_line(px, 18 + sway, max(1, y0 - 4), 16, y0 + 1, K_M); px_pt(px, 18 + sway, max(1, y0 - 4), K_L)

        px_rect(px, 8, y0 + 1, 15, y0 + 4, S_D)
        px_rect(px, 9, y0, 14, y0 + 2, S_M)
        px_pt(px, 9, y0 + 1, SP_L); px_pt(px, 14, y0 + 1, SP_L)

        px_rect(px, 8, y0 + 2, 15, y0 + 7, S_M)
        px_rect(px, 9, y0 + 1, 14, y0 + 3, S_L)
        px_rect(px, 9, y0 + 8, 14, y0 + 8, B_M)
        px_pt(px, 10, y0 + 5, SP_M); px_pt(px, 13, y0 + 5, SP_M)

        if gear == "crown":
            px_rect(px, 9, y0 + 1, 14, y0 + 1, GOLD_D)
            px_pt(px, 9, y0, GOLD); px_pt(px, 11, y0, GOLD); px_pt(px, 12, y0, WHITE); px_pt(px, 14, y0, GOLD)
        elif gear == "shroom_cap":
            px_rect(px, 9, y0, 14, y0 + 1, (148, 242, 92, 255))
            px_pt(px, 10, y0, (226, 255, 178, 255)); px_pt(px, 13, y0 + 1, (226, 255, 178, 255))

        px_rect(px, 7, y0 + 3, 8, y0 + 5, EYE_M)
        px_pt(px, 7, y0 + 3, EYE_L); px_pt(px, 8, y0 + 3, WHITE)
        px_pt(px, 8, y0 + 4, PUPIL); px_pt(px, 7, y0 + 5, EYE_D)
        px_rect(px, 15, y0 + 3, 16, y0 + 5, EYE_M)
        px_pt(px, 16, y0 + 3, EYE_L); px_pt(px, 15, y0 + 3, WHITE)
        px_pt(px, 15, y0 + 4, PUPIL); px_pt(px, 16, y0 + 5, EYE_D)

        px_rect(px, 8, y0 + 6, 15, y0 + 7, MOUTH)
        px_pt(px, 9, y0 + 6, WHITE); px_pt(px, 11, y0 + 6, WHITE)
        px_pt(px, 13, y0 + 6, WHITE); px_pt(px, 15, y0 + 6, WHITE)
        px_pt(px, 10, y0 + 7, GUMS); px_pt(px, 12, y0 + 7, GUMS); px_pt(px, 14, y0 + 7, GUMS)
        px_pt(px, 10, y0 + 7, WHITE); px_pt(px, 13, y0 + 7, WHITE)

        px_rect(px, 10, y0 + 9, 13, y0 + 10, S_D)
        px_rect(px, 11, y0 + 9, 12, y0 + 10, B_D)
        if gear in ("shells", "pearls", "crown"):
            c_bead = PEARL if gear == "pearls" else (GOLD if gear == "crown" else WHITE)
            px_pt(px, 10, y0 + 9, c_bead); px_pt(px, 13, y0 + 9, c_bead)

        la_y = y0 + 5 + (1 if step < 0 else 0)
        ra_y = y0 + 5 + (1 if step > 0 else 0)
        px_pt(px, 7, la_y, S_L)
        px_line(px, 6, la_y + 1, 5, la_y + 4, S_M)
        px_pt(px, 5, la_y + 5, TM)
        px_pt(px, 4, la_y + 6, T_M); px_pt(px, 5, la_y + 6, T_L)
        px_pt(px, 3, la_y + 7, T_D); px_pt(px, 5, la_y + 7, T_D)

        px_pt(px, 16, ra_y, S_L)
        px_line(px, 17, ra_y + 1, 18, ra_y + 4, S_M)
        px_pt(px, 18, ra_y + 5, TM)
        px_pt(px, 18, ra_y + 6, T_L); px_pt(px, 19, ra_y + 6, T_M)
        px_pt(px, 18, ra_y + 7, T_D); px_pt(px, 20, ra_y + 7, T_D)

        if gear == "spear":
            px_line(px, 20, max(2, y0 - 3), 19, min(22, y0 + 13), WOOD)
            px_pt(px, 20, max(1, y0 - 4), BONE); px_pt(px, 20, max(2, y0 - 3), WHITE)
        elif gear == "staff":
            px_line(px, 20, max(3, y0 - 1), 19, min(22, y0 + 13), (96, 72, 128, 255))
            px_rect(px, 19, max(2, y0 - 3), 20, max(2, y0 - 2), PEARL)
            px_pt(px, 20, max(2, y0 - 3), WHITE)

        fy = min(21, y0 + 12)
        lf_y = fy - (1 if step > 0 else 0)
        rf_y = fy - (1 if step < 0 else 0)
        px_pt(px, 10, y0 + 10, S_D); px_pt(px, 9, y0 + 11, S_M)
        px_pt(px, 9, lf_y, TM)
        px_pt(px, 8, lf_y + 1, T_M); px_pt(px, 9, lf_y + 1, T_L)
        px_pt(px, 7, lf_y + 2, T_D); px_pt(px, 9, lf_y + 2, T_M); px_pt(px, 10, lf_y + 2, T_D)
        px_pt(px, 13, y0 + 10, S_D); px_pt(px, 14, y0 + 11, S_M)
        px_pt(px, 14, rf_y, TM)
        px_pt(px, 14, rf_y + 1, T_L); px_pt(px, 15, rf_y + 1, T_M)
        px_pt(px, 13, rf_y + 2, T_D); px_pt(px, 14, rf_y + 2, T_M); px_pt(px, 16, rf_y + 2, T_D)

    elif direction in (1, 2):
        flip = (direction == 2)
        y0 = 8 + bob

        px_line(px, 7, max(1, y0 - 5), 8, y0 + 1, K_L, flip); px_pt(px, 7, max(1, y0 - 5), K_M, flip)
        px_line(px, 10, max(1, y0 - 7), 10, y0, K_L, flip); px_pt(px, 10, y0 - 1, K_M, flip)
        px_line(px, 14, max(1, y0 - 7), 12, y0, K_L, flip); px_pt(px, 13, y0 - 2, K_M, flip)
        px_line(px, 18, max(1, y0 - 6), 14, y0 + 2, K_L, flip); px_pt(px, 16, y0 - 2, K_M, flip)
        px_line(px, 21, max(1, y0 - 3), 16, y0 + 4, K_M, flip); px_pt(px, 21, max(1, y0 - 3), K_L, flip)
        px_line(px, 20, y0 + 1, 17, y0 + 6, K_D, flip); px_pt(px, 20, y0 + 1, K_M, flip)

        px_rect(px, 8, y0 + 1, 13, y0 + 4, S_M, flip)
        px_rect(px, 9, y0, 13, y0 + 1, S_L, flip)
        px_rect(px, 12, y0 + 2, 15, y0 + 6, S_M, flip)
        px_rect(px, 14, y0 + 4, 16, y0 + 8, S_D, flip)
        px_pt(px, 16, y0 + 7, S_DD, flip); px_pt(px, 15, y0 + 8, S_DD, flip)
        px_pt(px, 11, y0 + 1, SP_L, flip); px_pt(px, 13, y0 + 2, SP_L, flip)
        px_pt(px, 14, y0 + 3, SP_M, flip); px_pt(px, 15, y0 + 4, SP_M, flip)
        px_pt(px, 16, y0 + 5, SP_D, flip); px_pt(px, 16, y0 + 6, SP_D, flip)

        px_rect(px, 5, y0 + 2, 10, y0 + 6, S_M, flip)
        px_rect(px, 6, y0 + 1, 9, y0 + 2, S_L, flip)
        px_rect(px, 4, y0 + 4, 5, y0 + 6, S_M, flip)
        px_rect(px, 5, y0 + 7, 9, y0 + 7, B_M, flip)
        px_pt(px, 6, y0 + 8, B_D, flip); px_pt(px, 8, y0 + 8, B_D, flip)
        px_pt(px, 7, y0 + 5, SP_M, flip)

        if gear == "crown":
            px_rect(px, 6, y0, 9, y0, GOLD_D, flip)
            px_pt(px, 6, max(1, y0 - 1), GOLD, flip); px_pt(px, 8, max(1, y0 - 1), GOLD, flip)

        px_rect(px, 6, y0 + 2, 8, y0 + 4, EYE_M, flip)
        px_pt(px, 7, y0 + 2, WHITE, flip); px_pt(px, 6, y0 + 2, EYE_L, flip)
        px_pt(px, 7, y0 + 3, PUPIL, flip); px_pt(px, 7, y0 + 4, PUPIL, flip)
        px_pt(px, 8, y0 + 4, EYE_D, flip); px_pt(px, 5, y0 + 3, EYE_D, flip)

        px_rect(px, 4, y0 + 6, 9, y0 + 7, MOUTH, flip)
        px_pt(px, 5, y0 + 6, WHITE, flip); px_pt(px, 7, y0 + 6, WHITE, flip); px_pt(px, 9, y0 + 6, WHITE, flip)
        px_pt(px, 6, y0 + 7, GUMS, flip); px_pt(px, 8, y0 + 7, GUMS, flip)
        px_pt(px, 6, y0 + 7, WHITE, flip)

        fy = min(21, y0 + 12)
        bl_x = 12 - step * 2
        px_line(px, 14, y0 + 7, bl_x + 1, fy, S_DD, flip)
        px_pt(px, bl_x + 1, fy, TM, flip)
        px_pt(px, bl_x, fy + 1, T_D, flip); px_pt(px, bl_x + 1, fy + 1, T_D, flip)
        px_pt(px, bl_x - 1, fy + 2, T_DD, flip); px_pt(px, bl_x + 1, fy + 2, T_DD, flip)

        fl_x = 17 + step * 2
        px_line(px, 15, y0 + 8, 17, y0 + 10, S_M, flip)
        px_line(px, 17, y0 + 10, fl_x, fy, S_M, flip)
        px_pt(px, fl_x, fy, TM, flip)
        px_pt(px, fl_x - 1, fy + 1, T_M, flip); px_pt(px, fl_x, fy + 1, T_L, flip)
        px_pt(px, fl_x - 2, fy + 2, T_D, flip); px_pt(px, fl_x, fy + 2, T_M, flip); px_pt(px, fl_x + 1, fy + 2, T_D, flip)

        arm_x = 11 + step * 2
        px_rect(px, 11, y0 + 4, 12, y0 + 5, S_L, flip)
        px_line(px, 12, y0 + 6, arm_x, y0 + 10, S_M, flip)
        px_pt(px, arm_x, y0 + 11, TM, flip)
        px_pt(px, arm_x - 1, y0 + 12, T_M, flip); px_pt(px, arm_x, y0 + 12, T_L, flip)
        px_pt(px, arm_x - 2, y0 + 13, T_D, flip); px_pt(px, arm_x, y0 + 13, T_D, flip)

        far_x = 6 - step
        px_line(px, 8, y0 + 8, far_x + 1, y0 + 10, S_D, flip)
        px_pt(px, far_x, y0 + 11, TM, flip)
        px_pt(px, far_x - 1, y0 + 12, T_D, flip); px_pt(px, far_x, y0 + 12, T_M, flip)

        if gear == "spear":
            px_line(px, 3, max(2, y0 + 1), 14, min(22, y0 + 12), WOOD, flip)
            px_pt(px, 2, max(2, y0), BONE, flip); px_pt(px, 3, max(2, y0 + 1), WHITE, flip)
        elif gear == "staff":
            px_line(px, 4, max(3, y0 + 1), 4, min(22, y0 + 13), (96, 72, 128, 255), flip)
            px_rect(px, 3, max(2, y0 - 1), 4, max(2, y0), PEARL, flip)

    else:
        y0 = 8 + bob
        px_rect(px, 8, y0 + 1, 15, y0 + 6, S_M)
        px_rect(px, 9, y0, 14, y0 + 2, S_L)
        px_rect(px, 9, y0 + 6, 14, y0 + 9, S_D)
        # Subtle staggered back spots so the true base skin color stays dominant in back view
        px_pt(px, 9, y0 + 3, SP_L); px_pt(px, 14, y0 + 4, SP_M)
        px_pt(px, 10, y0 + 6, SP_M); px_pt(px, 13, y0 + 7, SP_D)

        px_line(px, 7 + sway, max(1, y0 - 4), 9, y0 + 1, K_M); px_pt(px, 7 + sway, max(1, y0 - 4), K_L)
        px_line(px, 10 + sway, max(1, y0 - 7), 11, y0, K_L)
        px_line(px, 12 + sway, max(1, y0 - 7), 12, y0 + 1, K_L)
        px_line(px, 14 + sway, max(1, y0 - 7), 13, y0, K_L)
        px_line(px, 17 + sway, max(1, y0 - 4), 15, y0 + 1, K_M); px_pt(px, 17 + sway, max(1, y0 - 4), K_L)
        px_line(px, 11, y0 + 1, 11, y0 + 8, K_M)
        px_pt(px, 12, y0 + 2, K_L); px_pt(px, 12, y0 + 5, K_L); px_pt(px, 12, y0 + 7, K_D)

        la_y = y0 + 5 + (1 if step < 0 else 0)
        ra_y = y0 + 5 + (1 if step > 0 else 0)
        px_pt(px, 7, la_y, S_D); px_line(px, 6, la_y + 1, 5, la_y + 4, S_D)
        px_pt(px, 5, la_y + 5, TM); px_pt(px, 4, la_y + 6, T_M); px_pt(px, 5, la_y + 6, T_D)
        px_pt(px, 16, ra_y, S_D); px_line(px, 17, ra_y + 1, 18, ra_y + 4, S_D)
        px_pt(px, 18, ra_y + 5, TM); px_pt(px, 18, ra_y + 6, T_D); px_pt(px, 19, ra_y + 6, T_M)

        fy = min(21, y0 + 12)
        lf_y = fy - (1 if step > 0 else 0)
        rf_y = fy - (1 if step < 0 else 0)
        px_pt(px, 10, y0 + 10, S_D); px_pt(px, 9, y0 + 11, S_D); px_pt(px, 9, lf_y, TM)
        px_pt(px, 8, lf_y + 1, T_M); px_pt(px, 9, lf_y + 1, T_D)
        px_pt(px, 7, lf_y + 2, T_D); px_pt(px, 10, lf_y + 2, T_D)
        px_pt(px, 13, y0 + 10, S_D); px_pt(px, 14, y0 + 11, S_D); px_pt(px, 14, rf_y, TM)
        px_pt(px, 14, rf_y + 1, T_D); px_pt(px, 15, rf_y + 1, T_M)
        px_pt(px, 13, rf_y + 2, T_D); px_pt(px, 16, rf_y + 2, T_D)

    refine_shapes(im, v)
    return add_1px_outline(im)


def draw_tadpole_frame(direction, frame_idx):
    """Detailed, expressive baby Mirefin tadpole hatchling (24x24 frame, feet planted on y=21).
    Rounded bulbous head, teal marsh-spots, glossy bulging eyes, toothy grin, curved amber-coral
    baby dorsal crest, webbed orange-tipped flippers, and a waving fin-edged tadpole tail!"""
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    px = im.load()

    S_DD, S_D, S_M, S_L = ramp4((116, 212, 54))
    SP_DD, SP_D, SP_M, SP_L = ramp4((34, 152, 158))
    B_DD, B_D, B_M, B_L = ramp4((216, 242, 168))
    K_DD, K_D, K_M, K_L = ramp4((232, 82, 42))
    K_GOLD = (252, 198, 62, 255)
    T_DD, T_D, T_M, T_L = ramp4((242, 128, 36))
    TAIL_FIN = (176, 238, 126, 255)
    EYE_M = (250, 122, 52, 255)
    EYE_L = (255, 196, 112, 255)
    EYE_D = (156, 54, 26, 255)
    PUPIL = (18, 14, 18, 255)
    WHITE = (250, 250, 244, 255)
    MOUTH = (48, 16, 22, 255)
    GUMS = (168, 62, 68, 255)

    bob = -1 if frame_idx in (0, 2) else 0
    step = -1 if frame_idx == 0 else (1 if frame_idx == 2 else 0)
    # Plant feet cleanly near bottom of 24x24 frame (outline lands at y=22..23)
    y0 = 13 + bob

    if direction == 0:
        # Curved baby dorsal crest fanning across the crown
        px_line(px, 8 + step, y0 - 4, 10, y0 - 1, K_M)
        px_pt(px, 8 + step, y0 - 4, K_GOLD); px_pt(px, 9 + step, y0 - 3, K_L)
        px_line(px, 12 + step, y0 - 5, 12, y0 - 1, K_M)
        px_pt(px, 12 + step, y0 - 5, K_GOLD); px_pt(px, 12, y0 - 3, K_L)
        px_line(px, 16 + step, y0 - 4, 14, y0 - 1, K_M)
        px_pt(px, 16 + step, y0 - 4, K_GOLD); px_pt(px, 15 + step, y0 - 3, K_L)

        # Peek of wagging tail behind body
        tx = 16 if step <= 0 else 7
        px_pt(px, tx, y0 + 5, S_D)
        px_pt(px, tx + (1 if step <= 0 else -1), y0 + 4, TAIL_FIN)

        # Rounded bulbous baby head & plump cheeks
        px_rect(px, 9, y0 - 1, 14, y0 + 5, S_M)
        px_rect(px, 8, y0, 15, y0 + 4, S_M)
        px_rect(px, 7, y0 + 1, 16, y0 + 3, S_M)
        # Crown rim highlight + lower cheek shade
        px_rect(px, 9, y0 - 1, 14, y0, S_L)
        px_pt(px, 8, y0, S_L); px_pt(px, 15, y0, S_D)
        px_rect(px, 8, y0 + 4, 15, y0 + 4, S_D)
        # Dark crest seam right where spines meet forehead
        px_rect(px, 10, y0 - 1, 13, y0 - 1, S_DD)
        # Forehead & cheek teal Mirefin spots
        px_pt(px, 10, y0 + 1, SP_L); px_pt(px, 13, y0 + 1, SP_L)
        px_pt(px, 12, y0, SP_M)
        px_pt(px, 7, y0 + 3, SP_M); px_pt(px, 16, y0 + 3, SP_M)

        # Pale rounded belly
        px_rect(px, 10, y0 + 5, 13, y0 + 6, B_M)
        px_rect(px, 11, y0 + 5, 12, y0 + 5, B_L)
        px_pt(px, 9, y0 + 5, B_D); px_pt(px, 14, y0 + 5, B_D)

        # Expressive bulging murloc eyes with white glint & dark brow
        px_rect(px, 7, y0, 9, y0 + 2, EYE_M)
        px_pt(px, 7, y0, EYE_L); px_pt(px, 8, y0, WHITE)
        px_pt(px, 8, y0 + 1, PUPIL); px_pt(px, 8, y0 + 2, EYE_D)
        px_pt(px, 7, y0 + 2, EYE_D)
        px_rect(px, 14, y0, 16, y0 + 2, EYE_M)
        px_pt(px, 16, y0, EYE_L); px_pt(px, 15, y0, WHITE)
        px_pt(px, 15, y0 + 1, PUPIL); px_pt(px, 15, y0 + 2, EYE_D)
        px_pt(px, 16, y0 + 2, EYE_D)

        # Cute wide murloc grin with rosy gums & baby fangs
        px_rect(px, 9, y0 + 3, 14, y0 + 4, MOUTH)
        px_pt(px, 10, y0 + 3, WHITE); px_pt(px, 13, y0 + 3, WHITE)
        px_pt(px, 11, y0 + 4, GUMS); px_pt(px, 12, y0 + 4, GUMS)
        px_pt(px, 14, y0 + 4, GUMS)

        # Stubby little webbed arms at sides
        la_y = y0 + 4 + (1 if step < 0 else 0)
        ra_y = y0 + 4 + (1 if step > 0 else 0)
        px_pt(px, 6, la_y, S_M); px_pt(px, 5, la_y + 1, T_L); px_pt(px, 6, la_y + 1, T_M)
        px_pt(px, 17, ra_y, S_M); px_pt(px, 18, ra_y + 1, T_L); px_pt(px, 17, ra_y + 1, T_M)

        # Chubby webbed orange-amber flippers planted on ground (y=21)
        fy = min(21, y0 + 7)
        lf_y = fy - (1 if step > 0 else 0)
        rf_y = fy - (1 if step < 0 else 0)
        px_pt(px, 10, lf_y - 1, S_D)
        px_pt(px, 9, lf_y, T_M); px_pt(px, 10, lf_y, T_L)
        px_pt(px, 8, min(21, lf_y + 1), T_D); px_pt(px, 9, min(21, lf_y + 1), T_M); px_pt(px, 10, min(21, lf_y + 1), T_D)
        px_pt(px, 13, rf_y - 1, S_D)
        px_pt(px, 13, rf_y, T_L); px_pt(px, 14, rf_y, T_M)
        px_pt(px, 13, min(21, rf_y + 1), T_D); px_pt(px, 14, min(21, rf_y + 1), T_M); px_pt(px, 15, min(21, rf_y + 1), T_D)

    elif direction in (1, 2):
        flip = (direction == 2)

        # Curved baby dorsal crest arching along head and spine
        px_line(px, 8, y0 - 4, 9, y0 - 1, K_M, flip); px_pt(px, 8, y0 - 4, K_GOLD, flip)
        px_line(px, 11, y0 - 5, 11, y0 - 1, K_M, flip); px_pt(px, 11, y0 - 5, K_GOLD, flip); px_pt(px, 11, y0 - 3, K_L, flip)
        px_line(px, 14, y0 - 4, 13, y0, K_M, flip); px_pt(px, 14, y0 - 4, K_GOLD, flip)
        px_line(px, 17, y0 - 2, 15, y0 + 2, K_D, flip); px_pt(px, 17, y0 - 2, K_L, flip)

        # Expressive waving tadpole tail with translucent lime fin membrane
        tw = step
        px_line(px, 14, y0 + 4, 18, y0 + 3 + tw, S_M, flip)
        px_line(px, 15, y0 + 3, 19, y0 + 2 + tw, TAIL_FIN, flip)
        px_pt(px, 20, y0 + 2 + tw, K_GOLD, flip)
        px_pt(px, 19, y0 + 3 + tw, TAIL_FIN, flip)
        px_pt(px, 18, y0 + 4 + tw, S_D, flip)

        # Rounded hunched baby silhouette with slight forward snout
        px_rect(px, 7, y0 - 1, 13, y0 + 5, S_M, flip)
        px_rect(px, 6, y0 + 1, 14, y0 + 4, S_M, flip)
        px_rect(px, 5, y0 + 2, 6, y0 + 4, S_M, flip)  # cute snout
        px_rect(px, 8, y0 - 1, 12, y0, S_L, flip)
        px_pt(px, 7, y0, S_L, flip)
        px_rect(px, 12, y0 + 3, 14, y0 + 5, S_D, flip)
        px_pt(px, 10, y0 - 1, S_DD, flip); px_pt(px, 12, y0 - 1, S_DD, flip)

        # Teal spots along cheek & back
        px_pt(px, 11, y0 + 1, SP_L, flip)
        px_pt(px, 13, y0 + 2, SP_M, flip)
        px_pt(px, 13, y0 + 4, SP_D, flip)
        px_pt(px, 8, y0 + 4, SP_M, flip)

        # Soft rounded belly
        px_rect(px, 7, y0 + 5, 11, y0 + 6, B_M, flip)
        px_rect(px, 8, y0 + 5, 10, y0 + 5, B_L, flip)

        # Big glossy side-profile eye
        px_rect(px, 6, y0, 9, y0 + 2, EYE_M, flip)
        px_pt(px, 7, y0, WHITE, flip); px_pt(px, 6, y0, EYE_L, flip)
        px_pt(px, 7, y0 + 1, PUPIL, flip); px_pt(px, 8, y0 + 2, EYE_D, flip)
        px_pt(px, 6, y0 + 2, EYE_D, flip)

        # Toothy little murloc grin
        px_rect(px, 5, y0 + 3, 9, y0 + 4, MOUTH, flip)
        px_pt(px, 6, y0 + 3, WHITE, flip); px_pt(px, 8, y0 + 3, WHITE, flip)
        px_pt(px, 7, y0 + 4, GUMS, flip)

        # Little webbed flippers mid-waddle
        fy = min(21, y0 + 7)
        bl_x = 13 - step
        fl_x = 9 + step
        px_pt(px, bl_x, fy - 1, S_DD, flip)
        px_pt(px, bl_x, fy, T_D, flip); px_pt(px, bl_x - 1, min(21, fy + 1), T_DD, flip); px_pt(px, bl_x + 1, min(21, fy + 1), T_D, flip)
        px_pt(px, fl_x, fy - 1, S_M, flip)
        px_pt(px, fl_x, fy, T_L, flip); px_pt(px, fl_x - 1, fy, T_M, flip)
        px_pt(px, fl_x - 2, min(21, fy + 1), T_D, flip); px_pt(px, fl_x, min(21, fy + 1), T_M, flip)

        # Tiny foreground arm
        ax = 10 + step
        px_pt(px, 10, y0 + 4, S_L, flip); px_pt(px, ax, y0 + 5, T_M, flip); px_pt(px, ax - 1, y0 + 6, T_L, flip)

    else:
        # Back view: rounded silhouette, teal back spots, bold dorsal crest & waving tail!
        px_rect(px, 9, y0 - 1, 14, y0 + 5, S_M)
        px_rect(px, 8, y0, 15, y0 + 4, S_M)
        px_rect(px, 9, y0 - 1, 14, y0, S_L)
        px_rect(px, 9, y0 + 4, 14, y0 + 6, S_D)
        for sy in (y0 + 1, y0 + 3, y0 + 5):
            px_pt(px, 9, sy, SP_M); px_pt(px, 14, sy, SP_M)
        px_pt(px, 10, y0 + 2, SP_L); px_pt(px, 13, y0 + 2, SP_L)

        # Mini fan crest & spine ridge down the back
        px_line(px, 8 + step, y0 - 4, 10, y0 - 1, K_M); px_pt(px, 8 + step, y0 - 4, K_GOLD)
        px_line(px, 12 + step, y0 - 5, 12, y0 - 1, K_L); px_pt(px, 12 + step, y0 - 5, K_GOLD)
        px_line(px, 16 + step, y0 - 4, 14, y0 - 1, K_M); px_pt(px, 16 + step, y0 - 4, K_GOLD)
        px_line(px, 12, y0, 12 + step, y0 + 5, K_M)
        px_pt(px, 12, y0 + 1, K_L); px_pt(px, 12, y0 + 3, K_GOLD)

        # Wiggling tadpole tail extending downward/sideways
        px_pt(px, 12 + step, y0 + 6, S_M)
        px_pt(px, 12 + step * 2, y0 + 7, TAIL_FIN)
        px_pt(px, 13 + step * 2, y0 + 7, K_GOLD)

        # Back-view stubby arms & webbed flippers
        la_y = y0 + 4 + (1 if step < 0 else 0)
        ra_y = y0 + 4 + (1 if step > 0 else 0)
        px_pt(px, 6, la_y, S_D); px_pt(px, 5, la_y + 1, T_M)
        px_pt(px, 17, ra_y, S_D); px_pt(px, 18, ra_y + 1, T_M)

        fy = min(21, y0 + 7)
        lf_y = fy - (1 if step > 0 else 0)
        rf_y = fy - (1 if step < 0 else 0)
        px_pt(px, 9, lf_y, T_M); px_pt(px, 8, min(21, lf_y + 1), T_D); px_pt(px, 10, min(21, lf_y + 1), T_D)
        px_pt(px, 14, rf_y, T_M); px_pt(px, 13, min(21, rf_y + 1), T_D); px_pt(px, 15, min(21, rf_y + 1), T_D)

    return add_1px_outline(im)


def make_action_sheet_96x128(v_base, mode="spear"):
    """Full 4-direction 96x128 (3 cols x 4 rows of 32x32) action sheet compatible with BaseVillager!"""
    sheet = Image.new("RGBA", (96, 128), (0, 0, 0, 0))
    WOOD = (134, 94, 56, 255)
    BONE = (238, 232, 210, 255)
    CYAN = (84, 244, 238, 255)
    CYAN_L = (196, 255, 252, 255)
    FOAM = (224, 250, 255, 255)
    FISH_M = (102, 198, 236, 255)
    FISH_L = (206, 246, 255, 255)

    for direction in range(4):
        for f in range(3):
            cell = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            base = draw_finfolk_v3_frame(v_base, direction, 1 if f == 0 else (0 if f == 1 else 2))
            oy = 4 if f != 2 else 2  # lively hop on frame 2!
            cell.alpha_composite(base, (4, oy))

            ov = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            px = ov.load()
            if mode == "spear":
                sx = 23 if direction != 1 else 8
                if f == 0:
                    px_line(px, sx, 6, sx, 24, WOOD, False, 32, 32)
                    px_rect(px, sx - 1, 4, sx + 1, 5, BONE, False, 32, 32)
                elif f == 1:
                    px_line(px, sx, 11, sx, 28, WOOD, False, 32, 32)
                    px_pt(px, sx - 2, 27, CYAN, False, 32, 32); px_pt(px, sx + 2, 27, CYAN, False, 32, 32)
                    px_pt(px, sx - 3, 25, FOAM, False, 32, 32); px_pt(px, sx + 3, 25, FOAM, False, 32, 32)
                else:
                    px_line(px, sx, 7, sx, 23, WOOD, False, 32, 32)
                    px_rect(px, sx - 2, 4, sx + 2, 6, FISH_M, False, 32, 32)
                    px_rect(px, sx - 1, 4, sx + 1, 5, FISH_L, False, 32, 32)
                    px_pt(px, sx + 3, 4, FISH_M, False, 32, 32); px_pt(px, sx + 3, 6, FISH_M, False, 32, 32)
                    px_pt(px, sx - 1, 8, FOAM, False, 32, 32)
            elif mode == "chant":
                # Rising bioluminescent tide-rune bubbles!
                by = 16 - f * 4
                px_rect(px, 7, by, 8, by + 1, CYAN, False, 32, 32); px_pt(px, 7, by, CYAN_L, False, 32, 32)
                px_rect(px, 23, by + 2, 24, by + 3, CYAN, False, 32, 32); px_pt(px, 23, by + 2, CYAN_L, False, 32, 32)
                if f == 2:
                    px_rect(px, 15, 3, 16, 4, CYAN_L, False, 32, 32)
            else:
                # Shell-mallet & clam-shucking sparkles
                hx = 22 if direction != 1 else 9
                hy = 16 + (2 if f == 1 else -1)
                px_line(px, hx, hy, hx, hy + 5, WOOD, False, 32, 32)
                px_rect(px, hx - 1, hy - 1, hx + 1, hy, BONE, False, 32, 32)
                if f == 1:
                    px_pt(px, hx - 2, hy + 3, FOAM, False, 32, 32); px_pt(px, hx + 2, hy + 2, GOLD := (250, 214, 92, 255), False, 32, 32)

            ov = add_1px_outline(ov)
            cell.alpha_composite(ov, (0, 0))
            sheet.paste(cell, (f * 32, direction * 32))
    return sheet


def build_canoe_sprite():
    """48x24 3/4-perspective carved driftwood outrigger canoe with interior ribs, bone prow & shaded float."""
    import prop_style as ups
    im = Image.new("RGBA", (48, 24), (0, 0, 0, 0))
    px = im.load()
    d = ImageDraw.Draw(im)
    # Outrigger struts + cylinder-shaded outrigger float log
    for sx in (16, 32):
        px[sx, 16] = ups.WOOD_OAK[2]; px[sx, 17] = ups.WOOD_OAK[1]; px[sx, 18] = ups.WOOD_DARK[1]
    for xx in range(11, 38):
        px[xx, 19] = ups.WOOD_OAK[3]
        px[xx, 20] = ups.WOOD_OAK[2]
        px[xx, 21] = ups.WOOD_DARK[1]
    # 3D Carved Dugout Hull with hollowed ribbed interior & cylinder-shaded strakes
    for yy in range(6, 17):
        ty = (yy - 6) / 10.0
        taper = 1.0 - 0.36 * ((ty - 0.35) ** 2)
        xl = int(round(24 - 19 * taper))
        xr = int(round(24 + 19 * taper))
        for xx in range(xl, xr + 1):
            nx = (xx - 24.0) / 19.0
            if 8 <= yy <= 11 and abs(nx) < 0.72:
                rib = ((xx - 10) % 5 == 0)
                px[xx, yy] = ups.WOOD_OAK[1] if rib else ups.WOOD_DARK[0]
            else:
                px[xx, yy] = ups.WOOD_OAK[3] if yy <= 7 else (ups.WOOD_OAK[2] if ty < 0.55 else (ups.WOOD_OAK[1] if ty < 0.82 else ups.WOOD_DARK[0]))
    # Thwart benches, coral lashings & carved bone prow/stern horns
    for bx in (17, 24, 31):
        for by in range(8, 12):
            px[bx, by] = ups.WOOD_OAK[3]
    px[16, 19] = (224, 82, 58, 255); px[32, 19] = (224, 82, 58, 255)
    d.line([(5, 9), (2, 5)], fill=(244, 238, 216, 255), width=2)
    d.line([(43, 9), (45, 5)], fill=(214, 204, 182, 255), width=2)
    return ups.material_outline(im, ups.OUT_WARM, 0.44)


def build_crab_sheet():
    """32x16 (2 frames of 16x16) scuttling coral-red beach crab."""
    sheet = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    for f in range(2):
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        px = im.load()
        C_D = (156, 42, 38, 255)
        C_M = (224, 74, 54, 255)
        C_L = (250, 138, 92, 255)
        s = 1 if f == 1 else 0
        px_rect(px, 5, 7, 10, 10, C_M, False, 16, 16)
        px_rect(px, 6, 7, 9, 8, C_L, False, 16, 16)
        # Eye stalks
        px_pt(px, 6, 5, (18, 16, 22, 255), False, 16, 16); px_pt(px, 9, 5, (18, 16, 22, 255), False, 16, 16)
        px_pt(px, 6, 6, C_L, False, 16, 16); px_pt(px, 9, 6, C_L, False, 16, 16)
        # Snapping claws
        px_rect(px, 2, 5 + s, 4, 7 + s, C_L, False, 16, 16)
        px_rect(px, 11, 6 - s, 13, 8 - s, C_L, False, 16, 16)
        # Scuttling legs
        for lx in (4, 6, 9, 11):
            px_pt(px, lx + (s if lx < 8 else -s), 11, C_D, False, 16, 16)
            px_pt(px, lx, 12, C_D, False, 16, 16)
        im = add_1px_outline(im)
        sheet.paste(im, (f * 16, 0))
    return sheet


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
    new_v = max(0.18, min(0.98, tv * (0.48 + 0.78 * v)))
    new_s = max(0.0, min(1.0, ts * (1.08 - 0.22 * v)))
    nr, ng, nb = colorsys.hsv_to_rgb(th, new_s, new_v)
    return int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), 255


def _oval(px, cx, cy, rx, ry, col, flip=False, w=24, h=24):
    for yy in range(int(round(cy - ry)) - 1, int(round(cy + ry)) + 2):
        for xx in range(int(round(cx - rx)) - 1, int(round(cx + rx)) + 2):
            dx = (xx - cx) / max(0.5, rx)
            dy = (yy - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                px_pt(px, xx, yy, col, flip, w, h)


def build_pipcap_mycelin():
    """Pipcap (mrgl_sporegl.png): authentic Mycelin envoy built directly from make_mycelin_sheet."""
    return make_mycelin_sheet(
        cap_morph="mycena",
        cap_rgb=(48, 178, 188),
        spot_rgb=(196, 255, 252),
        gill_rgb=(176, 236, 234),
        skin_rgb=(124, 168, 114),
        eye_rgb=(255, 224, 92),
        tunic_rgb=(78, 112, 84),
        trim_rgb=(218, 186, 108),
        has_satchel=True,
        has_goggles=True,
    )


def build_capn_brine_sailor():
    """Cap'n Brine (mrgl_wreckmrgl.png): authentic SRW chara_0.png castaway sailor (48x80)
    with bright warm skin, completely unobstructed crisp eyes, silver-slate hair, neat
    chin beard (no inner outline ring!), navy peacoat with brass buttons, and sculpted
    4-dir tricorn captain's hat sitting cleanly on the crown."""
    src = Image.open(os.path.join(CHARA_DIR, "chara_0.png")).convert("RGBA")
    arr = np.asarray(src).copy()
    hair_rgb = (176, 184, 198)
    coat_rgb = (42, 68, 118)
    for y in range(arr.shape[0]):
        cy = y % 20
        row = y // 20
        for x in range(arr.shape[1]):
            r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
            if a == 0 or _is_srw_outline_or_eye(r, g, b):
                continue
            # Preserve bright warm native SRW skin (and inner face peach) so face & eyes pop!
            if _is_srw_skin(r, g, b):
                continue
            cx = x % 16
            # Preserve BOTH eyes cleanly on front and side views (zero stray orange pixels)
            if row == 0 and cy in (7, 8, 9, 10) and cx in (5, 6, 7, 8, 9, 10):
                if r > 150 and g < 130:  # orange hair fringe overlapping brow -> silver hair
                    arr[y, x] = _recolor_srw_pixel(r, g, b, hair_rgb)
                continue
            if row == 1 and cy in (7, 8, 9, 10) and cx in (3, 4, 5, 6):
                if r > 150 and g < 130:
                    arr[y, x] = _recolor_srw_pixel(r, g, b, hair_rgb)
                continue
            if row == 2 and cy in (7, 8, 9, 10) and cx in (9, 10, 11, 12):
                if r > 150 and g < 130:
                    arr[y, x] = _recolor_srw_pixel(r, g, b, hair_rgb)
                continue
            if cy <= 11:
                arr[y, x] = _recolor_srw_pixel(r, g, b, hair_rgb)
            else:
                arr[y, x] = _recolor_srw_pixel(r, g, b, coat_rgb)

    out = Image.fromarray(arr)
    HAT_DD, HAT_D, HAT_M, HAT_L = ramp4((38, 48, 86))
    GOLD_D = (186, 142, 42, 255)
    GOLD = (246, 212, 102, 255)
    BEARD_D = (146, 156, 172, 255)
    BEARD_M = (206, 212, 222, 255)
    BEARD_L = (242, 246, 250, 255)
    OUT_C = (26, 20, 28, 255)

    for row in range(4):
        flip = (row == 2)
        for col in range(3):
            cell = out.crop((col * 16, row * 20, (col + 1) * 16, (row + 1) * 20))
            hat_ov = Image.new("RGBA", (16, 20), (0, 0, 0, 0))
            hpx = hat_ov.load()
            bob = 1 if col in (0, 2) else 0
            hy = 1 + bob  # Hat sits strictly on crown (y=0..4) — NEVER touches eyes/brows!

            if row in (0, 3):
                # Sculpted upturned navy & gold tricorn captain's hat on crown
                px_rect(hpx, 5, hy, 10, hy + 1, HAT_M, False, 16, 20)
                px_rect(hpx, 6, hy, 8, hy, HAT_L, False, 16, 20)
                px_rect(hpx, 3, hy + 1, 12, hy + 2, HAT_M, False, 16, 20)
                px_rect(hpx, 2, hy + 2, 13, hy + 3, HAT_D, False, 16, 20)
                px_pt(hpx, 2, hy + 2, HAT_L, False, 16, 20)
                px_pt(hpx, 13, hy + 2, HAT_DD, False, 16, 20)
                px_rect(hpx, 4, hy + 3, 11, hy + 3, GOLD_D, False, 16, 20)
                if row == 0:
                    px_pt(hpx, 7, hy + 2, GOLD, False, 16, 20)
                    px_pt(hpx, 8, hy + 2, GOLD, False, 16, 20)
            else:
                px_rect(hpx, 5, hy, 9, hy + 1, HAT_M, flip, 16, 20)
                px_rect(hpx, 5, hy, 7, hy, HAT_L, flip, 16, 20)
                px_rect(hpx, 2, hy + 2, 11, hy + 3, HAT_M, flip, 16, 20)
                px_pt(hpx, 1, hy + 3, HAT_D, flip, 16, 20)
                px_pt(hpx, 11, hy + 1, HAT_D, flip, 16, 20)
                px_rect(hpx, 4, hy + 3, 10, hy + 3, GOLD_D, flip, 16, 20)
                px_pt(hpx, 3, hy + 2, GOLD, flip, 16, 20)

            hat_ov = add_1px_outline(hat_ov, OUT_C)
            cell.alpha_composite(hat_ov, (0, 0))

            # Draw neat beard & brass buttons DIRECTLY onto cell (NO thick inner outline bar!)
            cpx = cell.load()
            if row == 0:
                # Re-ensure crisp matching eyes on front view (blue iris + dark pupil + white glint)
                cpx[5, 8 + bob] = (248, 250, 254, 255); cpx[6, 8 + bob] = (28, 34, 52, 255)
                cpx[5, 9 + bob] = (72, 134, 192, 255);  cpx[6, 9 + bob] = (28, 34, 52, 255)
                cpx[9, 8 + bob] = (28, 34, 52, 255);    cpx[10, 8 + bob] = (248, 250, 254, 255)
                cpx[9, 9 + bob] = (28, 34, 52, 255);    cpx[10, 9 + bob] = (72, 134, 192, 255)
                # Neat salt-and-pepper chin beard right along lower jaw (y=11..12)
                by = 11 + bob
                px_rect(cpx, 5, by, 10, by, BEARD_M, False, 16, 20)
                px_pt(cpx, 6, by, BEARD_L, False, 16, 20)
                px_pt(cpx, 9, by, BEARD_L, False, 16, 20)
                px_rect(cpx, 6, by + 1, 9, by + 1, BEARD_D, False, 16, 20)
                px_pt(cpx, 7, by + 1, BEARD_M, False, 16, 20)
                # Brass peacoat buttons
                px_pt(cpx, 7, 14 + bob, GOLD, False, 16, 20)
                px_pt(cpx, 8, 14 + bob, GOLD, False, 16, 20)
                px_pt(cpx, 7, 16 + bob, GOLD_D, False, 16, 20)
            elif row in (1, 2):
                # Clean side-profile eye (white glint + blue iris + dark pupil)
                px_pt(cpx, 4, 8 + bob, (248, 250, 254, 255), flip, 16, 20)
                px_pt(cpx, 5, 8 + bob, (28, 34, 52, 255), flip, 16, 20)
                px_pt(cpx, 4, 9 + bob, (72, 134, 192, 255), flip, 16, 20)
                px_pt(cpx, 5, 9 + bob, (28, 34, 52, 255), flip, 16, 20)
                # Neat side chin beard tucked strictly below cheek
                by = 11 + bob
                px_rect(cpx, 3, by, 6, by, BEARD_M, flip, 16, 20)
                px_pt(cpx, 3, by, BEARD_L, flip, 16, 20)
                px_rect(cpx, 4, by + 1, 6, by + 1, BEARD_D, flip, 16, 20)

            out.paste(cell, (col * 16, row * 20))
    return out


def draw_brine_clank_frame(direction, frame_idx):
    """Brine-Clank (mrgl_barnacla.png): 24x24 salvaged brass diving automaton with domed
    riveted copper-brass helm, recessed cyan porthole + cross-grille, air-valve, canvas
    shoulders, separated brass-jointed arms, lead belt, and heavy striding diving boots."""
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    px = im.load()

    BR_DD, BR_D, BR_M, BR_L = ramp4((186, 126, 62))
    CP_DD, CP_D, CP_M, CP_L = ramp4((154, 88, 54))
    CV_DD, CV_D, CV_M, CV_L = ramp4((84, 108, 106))
    LEAD_DD, LEAD_D, LEAD_M, LEAD_L = ramp4((68, 76, 88))
    CYAN_D = (34, 146, 178, 255)
    CYAN_M = (86, 224, 246, 255)
    CYAN_L = (206, 255, 255, 255)
    BARN = (212, 206, 176, 255)
    BARN_D = (138, 132, 106, 255)
    KELP = (76, 138, 74, 255)

    bob = -1 if frame_idx in (0, 2) else 0
    step = -1 if frame_idx == 0 else (1 if frame_idx == 2 else 0)
    y = 4 + bob

    if direction in (0, 3):
        # Heavy separated weighted diving boots
        ly = 18 + (1 if step < 0 else 0)
        ry = 18 + (1 if step > 0 else 0)
        px_rect(px, 7, 16, 9, ly, CV_D)
        px_rect(px, 6, ly, 10, min(21, ly + 2), LEAD_D)
        px_rect(px, 7, ly, 9, ly, BR_M)
        px_pt(px, 7, min(21, ly + 1), LEAD_M)
        px_rect(px, 14, 16, 16, ry, CV_D)
        px_rect(px, 13, ry, 17, min(21, ry + 2), LEAD_D)
        px_rect(px, 14, ry, 16, ry, BR_M)
        px_pt(px, 14, min(21, ry + 1), LEAD_M)

        # Tapered padded canvas diving torso + cinched weighted lead belt
        _oval(px, 11.5, y + 10.2, 5.2, 3.6, CV_M)
        _oval(px, 10.5, y + 9.2, 3.8, 2.2, CV_L)
        px_rect(px, 13, y + 9, 16, y + 13, CV_D)
        px_rect(px, 7, y + 12, 16, y + 13, LEAD_M)
        px_rect(px, 7, y + 13, 16, y + 13, LEAD_D)
        if direction == 0:
            px_rect(px, 10, y + 12, 13, y + 13, BR_M)
            px_pt(px, 11, y + 12, BR_L)
            # Chest pressure plate + barnacle cluster
            px_rect(px, 9, y + 9, 14, y + 11, CV_D)
            px_pt(px, 10, y + 10, BR_L); px_pt(px, 13, y + 10, BR_D)
            px_pt(px, 15, y + 10, BARN); px_pt(px, 15, y + 11, KELP)
        else:
            # Back air-tank cylinder + hose collar
            px_rect(px, 9, y + 8, 14, y + 12, CP_M)
            px_rect(px, 9, y + 8, 10, y + 11, CP_L)
            px_rect(px, 13, y + 9, 14, y + 12, CP_D)
            px_pt(px, 11, y + 7, BR_L); px_pt(px, 12, y + 7, BR_D)

        # Separated articulated brass-jointed swinging arms
        la_y = y + 8 + (1 if step < 0 else 0)
        ra_y = y + 8 + (1 if step > 0 else 0)
        _oval(px, 6, la_y + 1, 1.5, 1.5, BR_M); px_pt(px, 5, la_y, BR_L)
        px_rect(px, 4, la_y + 2, 6, la_y + 4, CV_M)
        px_rect(px, 4, la_y + 5, 6, la_y + 6, BR_M); px_pt(px, 4, la_y + 5, BR_L)

        _oval(px, 17, ra_y + 1, 1.5, 1.5, BR_D); px_pt(px, 17, ra_y, BR_M)
        px_rect(px, 17, ra_y + 2, 19, ra_y + 4, CV_D)
        px_rect(px, 17, ra_y + 5, 19, ra_y + 6, BR_D)

        # Tapered riveted brass breastplate & neck collar ring
        px_rect(px, 7, y + 6, 16, y + 8, BR_M)
        px_rect(px, 8, y + 6, 12, y + 7, BR_L)
        px_rect(px, 14, y + 7, 16, y + 8, BR_D)
        px_pt(px, 8, y + 7, CP_DD); px_pt(px, 11, y + 7, CP_DD); px_pt(px, 15, y + 7, CP_DD)

        # Rounded domed copper-brass diving helmet (NO flat box!)
        _oval(px, 11.5, y + 3.0, 4.8, 4.1, BR_M)
        _oval(px, 10.2, y + 1.8, 3.2, 2.3, BR_L)
        _oval(px, 13.6, y + 4.4, 2.2, 2.0, BR_D)
        px_pt(px, 11, y - 1, BR_L); px_pt(px, 12, y - 1, BR_M)  # crown cap valve
        # Side ear porthole valves + tiny barnacle
        px_rect(px, 6, y + 3, 6, y + 4, CP_L)
        px_rect(px, 17, y + 3, 17, y + 4, CP_D)
        px_pt(px, 14, y, BARN); px_pt(px, 15, y + 1, BARN_D)

        if direction == 0:
            # Recessed round glowing cyan porthole with brass cross-grille
            _oval(px, 11.5, y + 3.4, 2.6, 2.2, CYAN_D)
            px_rect(px, 10, y + 2, 13, y + 4, CYAN_M)
            px_pt(px, 10, y + 2, CYAN_L); px_pt(px, 11, y + 2, CYAN_L)
            # Crisp brass grille crosshairs
            px_pt(px, 11, y + 3, BR_DD); px_pt(px, 12, y + 3, BR_DD)
            px_pt(px, 11, y + 4, BR_D)
        else:
            # Rear helmet viewport + brass cross-bolts
            _oval(px, 11.5, y + 3.2, 2.0, 1.6, CP_D)
            px_pt(px, 11, y + 3, CYAN_D); px_pt(px, 12, y + 3, BR_L)
    else:
        flip = (direction == 2)
        # Side striding weighted diving boots
        bl_x = 12 - step * 2
        fl_x = 11 + step * 2
        px_rect(px, bl_x, 16, bl_x + 2, 19, CV_DD, flip)
        px_rect(px, bl_x - 1, 19, bl_x + 2, 21, LEAD_DD, flip)
        px_rect(px, fl_x, 16, fl_x + 2, 19, CV_M, flip)
        px_rect(px, fl_x - 1, 19, fl_x + 2, 21, LEAD_M, flip)
        px_rect(px, fl_x, 19, fl_x + 2, 19, BR_M, flip)

        # Back air-tank + hose curving over shoulder
        px_rect(px, 14, y + 8, 17, y + 13, CP_M, flip)
        px_rect(px, 14, y + 8, 15, y + 12, CP_L, flip)
        px_pt(px, 15, y + 7, BR_L, flip)

        # Tapered torso & lead belt (wider side volume to match front silhouette!)
        _oval(px, 11.5, y + 10.5, 4.8, 3.8, CV_M, flip)
        _oval(px, 10.5, y + 9.2, 3.2, 2.2, CV_L, flip)
        px_rect(px, 7, y + 12, 16, y + 13, LEAD_M, flip)
        px_pt(px, 9, y + 12, BR_L, flip)

        # Articulated side arm swinging opposite stride
        ax = 10 + step * 2
        _oval(px, 11, y + 9, 1.5, 1.5, BR_L, flip)
        px_line(px, 11, y + 10, ax, y + 13, CV_M, flip)
        px_rect(px, ax - 1, y + 13, ax + 1, y + 14, BR_M, flip)

        # Brass collar & domed side-profile helmet
        px_rect(px, 8, y + 6, 14, y + 8, BR_M, flip)
        px_rect(px, 8, y + 6, 11, y + 7, BR_L, flip)
        _oval(px, 11, y + 3.0, 4.5, 4.0, BR_M, flip)
        _oval(px, 10.2, y + 1.8, 3.0, 2.2, BR_L, flip)
        px_pt(px, 11, y - 1, BR_L, flip)
        # Forward-facing glowing cyan porthole visor
        px_rect(px, 6, y + 2, 8, y + 4, CYAN_M, flip)
        px_pt(px, 6, y + 2, CYAN_L, flip)
        px_pt(px, 7, y + 4, CYAN_D, flip)
        px_pt(px, 12, y + 3, CP_D, flip)
        px_pt(px, 14, y + 1, BARN, flip)

    return add_1px_outline(im)


def draw_elder_mossback_frame(direction, frame_idx):
    """Elder Mossback (mrgl_gulgurgl.png): 24x24 Tortle Tide-Oracle with rounded domed
    hexagonal-scute mossy carapace, wizened olive-sage head + neck, golden spectacles,
    segmented cream plastron, pearl-tipped driftwood staff & separated webbed legs."""
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    px = im.load()

    SH_DD, SH_D, SH_M, SH_L = ramp4((78, 118, 72))
    SK_DD, SK_D, SK_M, SK_L = ramp4((138, 158, 92))
    PL_DD, PL_D, PL_M, PL_L = ramp4((216, 196, 134))
    MOSS = (102, 168, 76, 255)
    MOSS_L = (158, 214, 106, 255)
    GOLD = (246, 212, 86, 255)
    LENS = (206, 248, 255, 255)
    WOOD = (126, 86, 52, 255)
    PEARL = (124, 248, 242, 255)
    WHITE = (248, 252, 252, 255)
    PUPIL = (22, 20, 24, 255)

    bob = -1 if frame_idx in (0, 2) else 0
    step = -1 if frame_idx == 0 else (1 if frame_idx == 2 else 0)
    y = 4 + bob

    if direction in (0, 3):
        # Separated sturdy tortoise legs
        ly = 18 + (1 if step < 0 else 0)
        ry = 18 + (1 if step > 0 else 0)
        px_rect(px, 7, 15, 9, ly, SK_M)
        px_rect(px, 6, ly, 9, min(21, ly + 2), SK_D)
        px_pt(px, 6, min(21, ly + 2), PL_M); px_pt(px, 8, min(21, ly + 2), PL_M)
        px_rect(px, 14, 15, 16, ry, SK_D)
        px_rect(px, 14, ry, 17, min(21, ry + 2), SK_DD)
        px_pt(px, 15, min(21, ry + 2), PL_D); px_pt(px, 17, min(21, ry + 2), PL_D)

        # Rounded domed mossy tortoise carapace (visible behind shoulders on front, full on back!)
        _oval(px, 11.5, y + 9.2, 6.8, 5.2, SH_M)
        _oval(px, 10.6, y + 7.6, 5.2, 3.4, SH_L)
        _oval(px, 12.8, y + 11.4, 5.2, 2.8, SH_D)
        # Cream shell rim border
        px_rect(px, 6, y + 12, 17, y + 13, PL_D)
        px_rect(px, 7, y + 13, 16, y + 13, PL_M)

        if direction == 3:
            # Hexagonal scute plates & hanging moss tufts on back shell!
            px_line(px, 8, y + 6, 15, y + 6, SH_DD)
            px_line(px, 7, y + 9, 16, y + 9, SH_DD)
            px_line(px, 11, y + 5, 11, y + 12, SH_DD)
            px_line(px, 8, y + 6, 8, y + 11, SH_DD)
            px_line(px, 15, y + 6, 15, y + 11, SH_DD)
            px_rect(px, 9, y + 4, 13, y + 5, MOSS)
            px_pt(px, 10, y + 4, MOSS_L); px_pt(px, 16, y + 7, MOSS)
            # Little stubby tortoise tail
            px_pt(px, 11, y + 14, SK_D); px_pt(px, 12, y + 14, SK_M)
        else:
            # Segmented cream plastron belly on front
            _oval(px, 11.5, y + 9.8, 3.8, 3.8, PL_M)
            _oval(px, 11.0, y + 9.0, 2.6, 2.6, PL_L)
            px_line(px, 11, y + 7, 11, y + 13, PL_D)
            px_line(px, 8, y + 10, 15, y + 10, PL_D)
            # Subtle shoulder moss tufts peeking over shell rim
            px_pt(px, 6, y + 6, MOSS_L); px_pt(px, 16, y + 6, MOSS)

        # Separated scaly tortoise arms
        la_y = y + 8 + (1 if step < 0 else 0)
        ra_y = y + 8 + (1 if step > 0 else 0)
        px_line(px, 6, la_y, 4, la_y + 3, SK_M)
        px_pt(px, 4, la_y + 4, SK_L); px_pt(px, 5, la_y + 4, SK_D)
        px_line(px, 17, ra_y, 19, ra_y + 3, SK_D)
        px_pt(px, 19, ra_y + 4, SK_M)

        if direction == 0:
            # Pearl-tipped driftwood oracle staff
            px_line(px, 20, y - 1, 20, 21, WOOD)
            px_pt(px, 19, y - 2, PEARL); px_pt(px, 20, y - 2, WHITE)
            px_pt(px, 20, y - 1, PEARL)

        # Distinct neck & rounded wizened turtle head
        px_rect(px, 10, y + 5, 13, y + 6, SK_D)
        _oval(px, 11.5, y + 2.8, 3.8, 2.8, SK_M)
        _oval(px, 10.6, y + 1.8, 2.6, 1.6, SK_L)
        if direction == 0:
            # Golden round spectacles with glossy lenses
            px_pt(px, 9, y + 3, GOLD); px_pt(px, 10, y + 3, LENS); px_pt(px, 11, y + 3, GOLD)
            px_pt(px, 12, y + 3, GOLD); px_pt(px, 13, y + 3, LENS); px_pt(px, 14, y + 3, GOLD)
            px_pt(px, 10, y + 4, PUPIL); px_pt(px, 13, y + 4, PUPIL)
            # Wise curved beak-smile line
            px_line(px, 10, y + 5, 13, y + 5, SK_DD)
            px_pt(px, 11, y + 4, SK_D)
        else:
            px_pt(px, 10, y + 2, MOSS_L); px_pt(px, 13, y + 3, SK_D)
    else:
        flip = (direction == 2)
        # Side striding legs
        bl_x = 13 - step * 2
        fl_x = 11 + step * 2
        px_rect(px, bl_x, 16, bl_x + 2, 20, SK_DD, flip)
        px_rect(px, fl_x, 16, fl_x + 2, 20, SK_M, flip)
        px_pt(px, fl_x - 1, 20, PL_M, flip)

        # Domed carapace jutting richly backward (unmistakable tortle silhouette!)
        _oval(px, 13.5, y + 9.2, 5.8, 5.0, SH_M, flip)
        _oval(px, 13.0, y + 7.4, 4.4, 3.2, SH_L, flip)
        px_line(px, 10, y + 7, 17, y + 8, SH_DD, flip)
        px_line(px, 10, y + 10, 18, y + 11, SH_DD, flip)
        px_rect(px, 10, y + 12, 18, y + 13, PL_D, flip)
        px_rect(px, 9, y + 9, 10, y + 12, PL_M, flip)
        px_rect(px, 12, y + 4, 15, y + 5, MOSS, flip)
        px_pt(px, 13, y + 4, MOSS_L, flip)
        px_pt(px, 19, y + 13, SK_D, flip)  # tiny rear tail

        # Extended turtle neck & wizened head facing forward!
        px_rect(px, 6, y + 5, 10, y + 7, SK_D, flip)
        px_rect(px, 7, y + 5, 9, y + 6, SK_M, flip)
        _oval(px, 6.2, y + 3.4, 3.2, 2.4, SK_M, flip)
        _oval(px, 5.8, y + 2.4, 2.2, 1.4, SK_L, flip)
        px_pt(px, 5, y + 3, LENS, flip); px_pt(px, 6, y + 3, GOLD, flip)
        px_pt(px, 4, y + 4, SK_DD, flip)

        # Foreground arm + driftwood staff angled slightly forward
        ax = 8 + step
        px_line(px, 9, y + 9, ax, y + 12, SK_M, flip)
        px_line(px, 4, y + 1, 5, 20, WOOD, flip)
        px_pt(px, 4, y, PEARL, flip); px_pt(px, 3, y, WHITE, flip)

    return add_1px_outline(im)


def draw_auntie_croak_frame(direction, frame_idx):
    """Auntie Croak (mrgl_grrlgl.png): endearing 24x24 JRPG/Ghibli frog-grandma matriarch!
    Soft rounded emerald-sage head, large glossy expressive eyes with white catchlights,
    rosy peach cheeks, folded lilypad bonnet with pink water-lily blossom, flared berry-plum
    pleated dress with cream linen apron (& back bow), and warm amber webbed frog feet."""
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    px = im.load()

    FG_DD, FG_D, FG_M, FG_L = ramp4((96, 168, 86))
    BL_DD, BL_D, BL_M, BL_L = ramp4((228, 236, 186))
    DR_DD, DR_D, DR_M, DR_L = ramp4((162, 78, 114))
    AP_DD, AP_D, AP_M, AP_L = ramp4((238, 228, 204))
    FT_DD, FT_D, FT_M, FT_L = ramp4((232, 146, 54))
    LP_D, LP_M, LP_L = (52, 116, 62, 255), (76, 162, 82, 255), (132, 214, 112, 255)
    FL_P = (248, 168, 196, 255)
    FL_L = (255, 220, 234, 255)
    FL_GOLD = (252, 214, 86, 255)
    CHEEK = (240, 148, 144, 255)
    IRIS = (242, 178, 62, 255)
    PUPIL = (24, 18, 26, 255)
    WHITE = (255, 255, 252, 255)

    bob = -1 if frame_idx in (0, 2) else 0
    step = -1 if frame_idx == 0 else (1 if frame_idx == 2 else 0)
    y = 4 + bob

    if direction in (0, 3):
        # Warm amber-orange webbed frog feet peeking beneath dress hem
        lf_y = 19 + (1 if step < 0 else 0)
        rf_y = 19 + (1 if step > 0 else 0)
        px_rect(px, 6, min(21, lf_y), 9, min(21, lf_y + 1), FT_M)
        px_pt(px, 6, min(21, lf_y), FT_L); px_pt(px, 5, min(21, lf_y + 1), FT_D)
        px_rect(px, 14, min(21, rf_y), 17, min(21, rf_y + 1), FT_M)
        px_pt(px, 14, min(21, rf_y), FT_L); px_pt(px, 18, min(21, rf_y + 1), FT_D)

        # Flared berry-plum cottage dress with pleated shading
        px_rect(px, 6, y + 8, 17, y + 10, DR_M)
        px_rect(px, 5, y + 10, 18, y + 14, DR_M)
        px_rect(px, 4, y + 14, 19, y + 15, DR_D)
        px_rect(px, 5, y + 8, 8, y + 13, DR_L)
        px_rect(px, 15, y + 9, 18, y + 14, DR_D)
        # Subtle pleat lines & warm hem trim
        px_line(px, 6, y + 15, 17, y + 15, DR_DD)
        px_pt(px, 7, y + 12, DR_D); px_pt(px, 16, y + 12, DR_DD)

        # Cream linen apron (front) or tied cream apron bow (back)
        if direction == 0:
            px_rect(px, 8, y + 8, 15, y + 14, AP_M)
            px_rect(px, 8, y + 8, 11, y + 12, AP_L)
            px_line(px, 7, y + 10, 16, y + 10, AP_D)  # waistband
            px_rect(px, 9, y + 14, 14, y + 14, AP_D)
            # Sweet cream Peter Pan collar
            px_pt(px, 9, y + 8, AP_L); px_pt(px, 10, y + 8, AP_L)
            px_pt(px, 13, y + 8, AP_L); px_pt(px, 14, y + 8, AP_L)
        else:
            # Back apron sash & cute tied bow!
            px_line(px, 6, y + 10, 17, y + 10, AP_M)
            px_rect(px, 10, y + 9, 13, y + 11, AP_L)
            px_pt(px, 11, y + 10, AP_D); px_pt(px, 12, y + 10, AP_D)
            px_pt(px, 10, y + 12, AP_M); px_pt(px, 13, y + 12, AP_M)

        # Puffed dress sleeves + gentle green webbed frog hands
        la_y = y + 9 + (1 if step < 0 else 0)
        ra_y = y + 9 + (1 if step > 0 else 0)
        _oval(px, 5.0, la_y, 1.8, 1.6, DR_L)
        px_rect(px, 3, la_y + 1, 5, la_y + 3, FG_M); px_pt(px, 3, la_y + 1, FG_L)
        _oval(px, 18.0, ra_y, 1.8, 1.6, DR_D)
        px_rect(px, 18, ra_y + 1, 20, ra_y + 3, FG_D)

        # Soft rounded frog-grandma head + twin rounded eye-domes
        _oval(px, 11.5, y + 4.8, 5.2, 3.0, FG_M)
        _oval(px, 10.6, y + 3.6, 3.6, 1.8, FG_L)
        _oval(px, 8.0, y + 2.0, 2.2, 1.9, FG_M)
        _oval(px, 15.0, y + 2.0, 2.2, 1.9, FG_D)

        # Cozy folded lilypad bonnet resting neatly between/behind the eye-domes
        px_rect(px, 9, y + 1, 14, y + 2, LP_M)
        px_rect(px, 10, y, 13, y + 1, LP_L)
        px_pt(px, 14, y + 1, LP_D)
        # Cute pink water-lily blossom tucked on the right side!
        px_pt(px, 12, y - 1, FL_L); px_pt(px, 13, y, FL_P); px_pt(px, 11, y, FL_P)
        px_pt(px, 12, y, FL_GOLD)

        if direction == 0:
            # Large expressive glossy frog eyes with white catchlights!
            px_rect(px, 7, y + 1, 9, y + 3, IRIS)
            px_rect(px, 7, y + 1, 8, y + 2, PUPIL)
            px_pt(px, 7, y + 1, WHITE)
            px_pt(px, 9, y + 3, FG_L)
            px_rect(px, 14, y + 1, 16, y + 3, IRIS)
            px_rect(px, 14, y + 1, 15, y + 2, PUPIL)
            px_pt(px, 14, y + 1, WHITE)
            px_pt(px, 16, y + 3, FG_M)
            # Soft pale cream throat & rosy peach cheeks & gentle smile
            _oval(px, 11.5, y + 6.4, 3.6, 1.4, BL_L)
            px_pt(px, 7, y + 5, CHEEK); px_pt(px, 8, y + 5, CHEEK)
            px_pt(px, 15, y + 5, CHEEK); px_pt(px, 16, y + 5, CHEEK)
            px_line(px, 9, y + 6, 14, y + 6, FG_DD)
            px_pt(px, 9, y + 5, FG_D); px_pt(px, 14, y + 5, FG_D)
        else:
            # Full cozy lilypad bonnet cap across back of head + tiny flower
            _oval(px, 11.5, y + 2.8, 4.0, 2.2, LP_M)
            _oval(px, 10.6, y + 2.0, 2.6, 1.2, LP_L)
            px_pt(px, 12, y + 1, FL_P); px_pt(px, 13, y + 1, FL_GOLD)
    else:
        flip = (direction == 2)
        # Side-profile striding warm amber webbed frog feet
        bx = 12 - step * 2
        fx = 9 + step * 2
        px_rect(px, bx, 19, bx + 3, 21, FT_D, flip)
        px_rect(px, fx - 1, 19, fx + 3, 21, FT_M, flip)
        px_pt(px, fx - 1, 19, FT_L, flip)

        # Flared berry-plum cottage dress + front cream apron + back tie bow
        _oval(px, 11.8, y + 12.2, 5.2, 3.8, DR_M, flip)
        _oval(px, 11.0, y + 10.6, 3.6, 2.4, DR_L, flip)
        px_rect(px, 6, y + 14, 17, y + 15, DR_D, flip)
        px_rect(px, 6, y + 9, 10, y + 14, AP_M, flip)
        px_rect(px, 6, y + 9, 8, y + 12, AP_L, flip)
        px_pt(px, 16, y + 10, AP_L, flip); px_pt(px, 17, y + 11, AP_M, flip)  # apron bow tie

        # Puffed sleeve + green frog hand
        ax = 10 + step
        _oval(px, 11.0, y + 9.4, 2.0, 1.8, DR_L, flip)
        px_rect(px, ax - 1, y + 10, ax + 1, y + 12, FG_M, flip)

        # Cute rounded side frog head, big glossy eye, rosy cheek & lilypad bonnet!
        _oval(px, 10.0, y + 4.8, 4.8, 2.8, FG_M, flip)
        _oval(px, 9.4, y + 3.6, 3.2, 1.6, FG_L, flip)
        _oval(px, 8.6, y + 2.0, 2.1, 1.8, FG_M, flip)
        px_rect(px, 7, y + 1, 9, y + 3, IRIS, flip)
        px_rect(px, 7, y + 1, 8, y + 2, PUPIL, flip)
        px_pt(px, 7, y + 1, WHITE, flip)
        px_pt(px, 8, y + 5, CHEEK, flip)
        px_rect(px, 6, y + 6, 10, y + 7, BL_L, flip)
        px_line(px, 6, y + 5, 10, y + 5, FG_DD, flip)
        # Lilypad bonnet + pink blossom
        _oval(px, 12.2, y + 1.8, 3.0, 1.5, LP_M, flip)
        px_pt(px, 11, y + 1, LP_L, flip)
        px_pt(px, 11, y, FL_P, flip); px_pt(px, 12, y, FL_GOLD, flip)

    return add_1px_outline(im)


def make_bespoke_action_sheet_96x128(walk_sheet, cell_w, cell_h, mode="bubble"):
    """Builds a 96x128 (3x4 of 32x32) action sheet directly from any villager's own
    walk sheet so ZERO shapeshifting ever happens during work animations."""
    sheet = Image.new("RGBA", (96, 128), (0, 0, 0, 0))
    ox = (32 - cell_w) // 2
    oy_base = 32 - cell_h - 3
    CYAN = (84, 244, 238, 255)
    CYAN_L = (206, 255, 255, 255)
    WOOD = (134, 94, 56, 255)
    WOOD_L = (182, 134, 82, 255)
    STEEL = (158, 174, 194, 255)
    STEEL_L = (224, 234, 246, 255)
    FOAM = (244, 248, 250, 255)
    GOLD = (246, 208, 92, 255)
    LEAF = (132, 208, 92, 255)

    for direction in range(4):
        for f in range(3):
            cell = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            src_col = 1 if f == 0 else (0 if f == 1 else 2)
            base = walk_sheet.crop((src_col * cell_w, direction * cell_h, (src_col + 1) * cell_w, (direction + 1) * cell_h))
            bob = -1 if f == 1 else 0
            cell.alpha_composite(base, (ox, oy_base + bob))

            ov = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            px = ov.load()
            if mode == "spore":
                by = 15 - f * 4
                px_rect(px, 6, by, 7, by + 1, CYAN, False, 32, 32)
                px_pt(px, 6, by, CYAN_L, False, 32, 32)
                px_rect(px, 24, by + 2, 25, by + 3, CYAN, False, 32, 32)
                px_pt(px, 24, by + 2, CYAN_L, False, 32, 32)
                if f == 2:
                    px_rect(px, 15, 3, 16, 4, CYAN_L, False, 32, 32)
            elif mode == "tankard":
                hx = 7 if direction == 1 else 23
                hy = 16 + (-2 if f == 1 else (1 if f == 2 else 0))
                px_rect(px, hx - 2, hy - 1, hx + 2, hy + 3, WOOD, False, 32, 32)
                px_rect(px, hx - 1, hy, hx + 1, hy + 2, WOOD_L, False, 32, 32)
                px_rect(px, hx - 2, hy - 2, hx + 2, hy - 1, FOAM, False, 32, 32)
                px_pt(px, hx, hy + 1, GOLD, False, 32, 32)
            elif mode == "wrench":
                hx = 7 if direction == 1 else 24
                hy = 16 + (-2 if f == 0 else (2 if f == 2 else 0))
                px_line(px, hx - 2, hy + 4, hx + 1, hy - 2, STEEL, False, 32, 32)
                px_rect(px, hx - 1, hy - 5, hx + 3, hy - 1, STEEL_L, False, 32, 32)
                px_pt(px, hx + 1, hy - 5, (0, 0, 0, 0), False, 32, 32)
                px_pt(px, hx + 1, hy - 4, (0, 0, 0, 0), False, 32, 32)
                if f == 2:
                    px_pt(px, hx + 4, hy - 2, GOLD, False, 32, 32)
                    px_pt(px, hx - 2, hy - 5, CYAN_L, False, 32, 32)
            elif mode == "bubble":
                by = 14 - f * 4
                px_rect(px, 5, by, 6, by + 1, CYAN, False, 32, 32)
                px_pt(px, 5, by, CYAN_L, False, 32, 32)
                px_rect(px, 25, by + 3, 26, by + 4, CYAN, False, 32, 32)
                px_pt(px, 25, by + 3, CYAN_L, False, 32, 32)
                if f == 2:
                    px_rect(px, 15, 2, 16, 3, CYAN_L, False, 32, 32)
            else:  # "nurture" (water/leaf scoop for Auntie Croak)
                hx = 7 if direction == 1 else 24
                hy = 17 + (-1 if f == 1 else 1)
                px_rect(px, hx - 2, hy, hx + 2, hy + 2, LEAF, False, 32, 32)
                px_pt(px, hx, hy - 2, CYAN_L, False, 32, 32)
                if f in (1, 2):
                    px_pt(px, hx - 2, hy - 4 + f, CYAN, False, 32, 32)
                    px_pt(px, hx + 2, hy - 3 + f, CYAN_L, False, 32, 32)

            ov = add_1px_outline(ov)
            cell.alpha_composite(ov, (0, 0))
            sheet.paste(cell, (f * 32, direction * 32))
    return sheet


def main():
    for v in CAST_VARIANTS:
        sheet = Image.new("RGBA", (72, 96), (0, 0, 0, 0))
        for r in range(4):
            for c in range(3):
                sheet.paste(draw_finfolk_v3_frame(v, r, c), (c * 24, r * 24))
        out_p = os.path.join(OUT, v["file"])
        sheet.save(out_p)

    # 5 customized finfolk variants with distinct crests & gear + MATCHING action sheets!
    CUSTOM_FINFOLK = [
        dict(file="mrgl_krrkl.png",     mode="work",  skin=(138, 198, 64),  spot=(58, 126, 78),  belly=(214, 232, 168), spike=(232, 142, 48), tip=(218, 112, 38), tip_mid=(248, 212, 96),  eye=(255, 224, 72),  gear="shells"),
        dict(file="mrgl_mmrrsh.png",    mode="work",  skin=(48, 196, 184),  spot=(28, 112, 148), belly=(202, 244, 236), spike=(248, 198, 72), tip=(244, 168, 52), tip_mid=(255, 238, 148), eye=(255, 134, 62),  gear="crown"),
        dict(file="mrgl_kraggmrgl.png", mode="spear", skin=(184, 52, 58),   spot=(98, 26, 46),   belly=(238, 194, 158), spike=(252, 212, 74), tip=(244, 142, 42), tip_mid=(252, 228, 122), eye=(124, 255, 224), gear="spear"),
        dict(file="mrgl_lumamrgl.png",  mode="chant", skin=(58, 108, 196),  spot=(38, 56, 134),  belly=(186, 224, 252), spike=(108, 252, 242),tip=(92, 238, 248), tip_mid=(168, 214, 255), eye=(255, 244, 142), gear="staff"),
        dict(file="mrgl_saltyfin.png",  mode="spear", skin=(214, 116, 48),  spot=(134, 54, 42),  belly=(248, 222, 178), spike=(96, 224, 176), tip=(82, 198, 156), tip_mid=(198, 248, 214), eye=(255, 216, 72),  gear="pearls"),
    ]
    for cv in CUSTOM_FINFOLK:
        sheet = Image.new("RGBA", (72, 96), (0, 0, 0, 0))
        for r in range(4):
            for c in range(3):
                sheet.paste(draw_finfolk_v3_frame(cv, r, c), (c * 24, r * 24))
        sheet.save(os.path.join(OUT, cv["file"]))
        stem = cv["file"].replace("mrgl_", "").replace(".png", "")
        make_action_sheet_96x128(cv, cv["mode"]).save(
            os.path.join(OUT, f"mrgl_action_{stem}_{cv['mode']}.png")
        )

    # 5 high-craft non-murloc coastal species + MATCHING bespoke action sheets!
    pipcap = build_pipcap_mycelin()
    pipcap.save(os.path.join(OUT, "mrgl_sporegl.png"))
    make_bespoke_action_sheet_96x128(pipcap, 16, 20, "spore").save(os.path.join(OUT, "mrgl_action_sporegl.png"))

    brine = build_capn_brine_sailor()
    brine.save(os.path.join(OUT, "mrgl_wreckmrgl.png"))
    make_bespoke_action_sheet_96x128(brine, 16, 20, "tankard").save(os.path.join(OUT, "mrgl_action_wreckmrgl.png"))

    for stem, fn, mode in (
        ("barnacla", draw_brine_clank_frame, "wrench"),
        ("gulgurgl", draw_elder_mossback_frame, "bubble"),
        ("grrlgl", draw_auntie_croak_frame, "nurture"),
    ):
        sheet = Image.new("RGBA", (72, 96), (0, 0, 0, 0))
        for r in range(4):
            for c in range(3):
                sheet.paste(fn(r, c), (c * 24, r * 24))
        sheet.save(os.path.join(OUT, f"mrgl_{stem}.png"))
        make_bespoke_action_sheet_96x128(sheet, 24, 24, mode).save(os.path.join(OUT, f"mrgl_action_{stem}.png"))

    tad_sheet = Image.new("RGBA", (72, 96), (0, 0, 0, 0))
    for r in range(4):
        for c in range(3):
            tad_sheet.paste(draw_tadpole_frame(r, c), (c * 24, r * 24))
    tad_sheet.save(os.path.join(OUT, "mrgl_tadpole.png"))

    # Per-variant action sheets so no villager ever changes tribe color while working/chanting/spear-fishing!
    variant_map = {v["file"]: v for v in CAST_VARIANTS}
    action_combos = [
        ("mrgl_chieftain.png", "spear"),
        ("mrgl_deepfin.png", "chant"),
        ("mrgl_deepfin.png", "work"),
        ("mrgl_mirefin.png", "spear"),
        ("mrgl_mirefin.png", "work"),
        ("mrgl_mirefin_shaman.png", "chant"),
        ("mrgl_mirefin_shaman.png", "work"),
        ("mrgl_reefclaw.png", "spear"),
        ("mrgl_reefclaw.png", "work"),
        ("mrgl_reefclaw_scout.png", "spear"),
        ("mrgl_reefclaw_scout.png", "work"),
        ("mrgl_tidefin.png", "work"),
        ("mrgl_tidefin_trader.png", "work"),
    ]
    for fn, mode in action_combos:
        stem = fn.replace("mrgl_", "").replace(".png", "")
        make_action_sheet_96x128(variant_map[fn], mode).save(
            os.path.join(OUT, f"mrgl_action_{stem}_{mode}.png")
        )

    # Keep legacy fallback filenames matching their original tribes
    make_action_sheet_96x128(CAST_VARIANTS[5], "spear").save(os.path.join(OUT, "mrgl_action_spear.png"))
    make_action_sheet_96x128(CAST_VARIANTS[7], "chant").save(os.path.join(OUT, "mrgl_action_chant.png"))
    make_action_sheet_96x128(CAST_VARIANTS[3], "work").save(os.path.join(OUT, "mrgl_action_work.png"))

    build_canoe_sprite().save(os.path.join(OUT, "mrgl_canoe.png"))
    build_crab_sheet().save(os.path.join(OUT, "mrgl_crab.png"))
    print("Generated Mrglmire cast (finfolk + 5 high-craft non-murlocs + matching action sheets), canoe & crab sprites!")


if __name__ == "__main__":
    main()
