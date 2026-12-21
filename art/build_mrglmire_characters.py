#!/usr/bin/env python3
"""Character, hatchling, action, and creature sprite generator for Mrglmire Cove (mrglmire).

Builds upon the slim, wiry, hunched 24x24 amphibian finfolk silhouette (72x96 3x4 walk sheets,
rendered at Config.VILLAGER_SCALE = 1.25 -> 30x30 px) across all 4 coastal/swamp tribes plus
Chieftain Rrlglug, tadpole hatchlings, 4-direction 32x32 work action sheets (96x128), and
ambient reef crab & outrigger dugout canoe sprites.
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "app", "assets")
os.makedirs(OUT, exist_ok=True)

OUTLINE = (18, 16, 22, 255)


def ramp4(rgb):
    r, g, b = rgb
    dd = (max(0, int(r * 0.34)), max(0, int(g * 0.36)), max(0, int(b * 0.42)), 255)
    d = (max(0, int(r * 0.62)), max(0, int(g * 0.64)), max(0, int(b * 0.68)), 255)
    m = (r, g, b, 255)
    l = (min(255, int(r * 1.24 + 26)), min(255, int(g * 1.22 + 24)), min(255, int(b * 1.15 + 14)), 255)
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


def main():
    for v in CAST_VARIANTS:
        sheet = Image.new("RGBA", (72, 96), (0, 0, 0, 0))
        for r in range(4):
            for c in range(3):
                sheet.paste(draw_finfolk_v3_frame(v, r, c), (c * 24, r * 24))
        out_p = os.path.join(OUT, v["file"])
        sheet.save(out_p)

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
    print("Generated 9 finfolk 72x96 walk sheets, 3 96x128 action sheets, canoe & crab sprites in app/assets/!")


if __name__ == "__main__":
    main()
