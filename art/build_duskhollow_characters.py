"""Builds all 32 Duskhollow Village nocturnal villagers (14 men, 12 women, 6 youths):
- 32 Widgetwick-aligned authentic SRW Human walk sheets (48x80 = 3x4 of 16x20)
  saved as app/assets/dusk_<id>_human.png
- 32 Lean, Athletic, Lupine Werewolf walk sheets (72x96 = 3x4 of 24x24)
  saved as app/assets/dusk_<id>_werewolf.png
"""
import colorsys
import os
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, "app", "addons", "SuperRetroWorld_Farming", "Characters", "Characters")
OUT_DIR = os.path.join(ROOT, "app", "assets")


def add_1px_outline(im, out_col=(16, 12, 22, 255)):
    px_in = im.load()
    w, h = im.size
    outlined = im.copy()
    opx = outlined.load()
    for yy in range(h):
        for xx in range(w):
            if px_in[xx, yy][3] == 0:
                for nx, ny in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px_in[nx, ny][3] > 0:
                        opx[xx, yy] = out_col
                        break
    return outlined


def ramp4(rgb):
    r, g, b = rgb
    dd = (max(0, int(r * 0.42)), max(0, int(g * 0.42)), max(0, int(b * 0.54)), 255)
    d = (max(0, int(r * 0.66)), max(0, int(g * 0.66)), max(0, int(b * 0.74)), 255)
    m = (r, g, b, 255)
    l = (min(255, int(r * 1.28 + 18)), min(255, int(g * 1.26 + 16)), min(255, int(b * 1.20 + 14)), 255)
    return dd, d, m, l


def _is_skin(r, g, b):
    return (r > 185 and 115 < g < 225 and 80 < b < 195 and (r - b) > 35 and (r - g) < 80)


def _is_outline_or_eye(r, g, b):
    if r < 52 and g < 48 and b < 58:
        return True
    if r > 235 and g > 235 and b > 235:
        return True
    return False


def _recolor_to_target(r, g, b, target_rgb):
    _, _, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    th, ts, tv = colorsys.rgb_to_hsv(target_rgb[0] / 255.0, target_rgb[1] / 255.0, target_rgb[2] / 255.0)
    new_v = max(0.14, min(0.98, tv * (0.48 + 0.78 * v)))
    new_s = max(0.0, min(1.0, ts * (1.12 - 0.25 * v)))
    nr, ng, nb = colorsys.hsv_to_rgb(th, new_s, new_v)
    return int(nr * 255), int(ng * 255), int(nb * 255), 255


def make_widgetwick_aligned_human(src_file, hair_rgb, outfit_rgb, youth=False):
    sheet = Image.open(os.path.join(SRC_DIR, src_file)).convert("RGBA")
    arr = np.asarray(sheet).copy()

    for y in range(arr.shape[0]):
        cy = y % 20
        row = y // 20
        for x in range(arr.shape[1]):
            r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
            if a == 0 or _is_outline_or_eye(r, g, b) or _is_skin(r, g, b):
                continue
            cx = x % 16
            if row == 0 and cy in (8, 9) and cx in (5, 6, 9, 10):
                continue
            if row == 1 and cy in (8, 9) and cx in (4, 5, 6):
                continue
            if row == 2 and cy in (8, 9) and cx in (9, 10, 11):
                continue
            if cy <= 11:
                arr[y, x] = _recolor_to_target(r, g, b, hair_rgb)
            else:
                arr[y, x] = _recolor_to_target(r, g, b, outfit_rgb)

    out = Image.fromarray(arr)
    if youth:
        comp = Image.new("RGBA", (48, 80), (0, 0, 0, 0))
        for row in range(4):
            for col in range(3):
                ox, oy = col * 16, row * 20
                cell = out.crop((ox, oy, ox + 16, oy + 20))
                nc = Image.new("RGBA", (16, 20), (0, 0, 0, 0))
                nc.paste(cell.crop((0, 13, 16, 20)), (0, 13))
                nc.alpha_composite(cell.crop((0, 0, 16, 13)), (0, 1))
                comp.paste(nc, (ox, oy))
        return comp
    return out


def px(d, x0, y0, x1, y1, col):
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    d.rectangle([x0, y0, x1, y1], fill=col)


def make_lean_werewolf_sheet(fur_rgb, mane_rgb, eye_rgb, rag_rgb, bulky=False, youth=False):
    """Generates a 72x96 (3x4 of 24x24) lean, athletic, lupine Werewolf walk sheet."""
    out = Image.new("RGBA", (72, 96), (0, 0, 0, 0))
    OUT = (16, 12, 22, 255)
    F_DD, F_D, F_B, F_L = ramp4(fur_rgb)
    M_DD, M_D, M_B, M_L = ramp4(mane_rgb)
    R_DD, R_D, R_B, R_L = ramp4(rag_rgb)
    EYE = (*eye_rgb, 255)
    EYE_HOT = (255, 252, 228, 255)
    CLAW = (232, 228, 218, 255)
    FANG = (248, 246, 238, 255)
    NOSE = (18, 14, 22, 255)
    MOUTH = (74, 22, 34, 255)
    EAR_IN = (96, 48, 58, 255)

    y_off = 2 if youth else 0
    sh_pad = 1 if bulky else 0

    for row in range(4):
        for col in range(3):
            cell = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
            d = ImageDraw.Draw(cell)
            bob = 1 if col in (0, 2) else 0
            y = y_off + bob
            wag = -1 if col == 0 else (1 if col == 2 else 0)

            # Sleek flowing brush tail
            if row == 0:
                px(d, 15, 16 + y + wag, 17, 18 + y + wag, F_D)
                px(d, 17, 15 + y + wag, 19, 17 + y + wag, F_B)
                d.point((19, 14 + y + wag), fill=M_L)
            elif row == 1:
                px(d, 14, 15 + y, 17, 17 + y, F_D)
                px(d, 16, 16 + y + wag, 19, 18 + y + wag, F_B)
                px(d, 18, 17 + y + wag, 20, 19 + y + wag, M_L)
            elif row == 2:
                px(d, 6, 15 + y, 9, 17 + y, F_D)
                px(d, 4, 16 + y + wag, 7, 18 + y + wag, F_B)
                px(d, 3, 17 + y + wag, 5, 19 + y + wag, M_L)

            # Lean digitigrade hind legs
            if row in (0, 3):
                ly = 21 if col != 0 else 19
                ry = 21 if col != 2 else 19
                px(d, 7, 15 + y, 10, 18 + y, F_B)
                px(d, 8, 18 + y_off, 9, ly, F_D)
                px(d, 7, ly, 10, min(22, ly + 1), F_DD)
                d.point((7, min(22, ly + 1)), fill=CLAW)
                d.point((9, min(22, ly + 1)), fill=CLAW)
                px(d, 13, 15 + y, 16, 18 + y, F_D)
                px(d, 14, 18 + y_off, 15, ry, F_DD)
                px(d, 13, ry, 16, min(22, ry + 1), F_DD)
                d.point((14, min(22, ry + 1)), fill=CLAW)
                d.point((16, min(22, ry + 1)), fill=CLAW)
            elif row == 1:
                if col == 0:
                    px(d, 9, 15 + y, 12, 18 + y, F_B)
                    px(d, 8, 18, 10, 22, F_D)
                    d.point((7, 22), fill=CLAW)
                    px(d, 12, 15 + y, 15, 18 + y, F_D)
                    px(d, 14, 18, 16, 22, F_DD)
                    d.point((13, 22), fill=CLAW)
                elif col == 2:
                    px(d, 10, 15 + y, 13, 18 + y, F_D)
                    px(d, 10, 18, 12, 22, F_DD)
                    px(d, 11, 15 + y, 14, 18 + y, F_B)
                    px(d, 12, 18, 14, 22, F_D)
                    d.point((11, 22), fill=CLAW)
                else:
                    px(d, 10, 15 + y, 14, 18 + y, F_B)
                    px(d, 11, 18, 13, 20, F_D)
                    px(d, 10, 20, 12, 22, F_D)
                    d.point((9, 22), fill=CLAW)
            else:
                if col == 0:
                    px(d, 11, 15 + y, 14, 18 + y, F_B)
                    px(d, 13, 18, 15, 22, F_D)
                    d.point((16, 22), fill=CLAW)
                    px(d, 8, 15 + y, 11, 18 + y, F_D)
                    px(d, 7, 18, 9, 22, F_DD)
                    d.point((10, 22), fill=CLAW)
                elif col == 2:
                    px(d, 10, 15 + y, 13, 18 + y, F_D)
                    px(d, 11, 18, 13, 22, F_DD)
                    px(d, 9, 15 + y, 12, 18 + y, F_B)
                    px(d, 9, 18, 11, 22, F_D)
                    d.point((12, 22), fill=CLAW)
                else:
                    px(d, 9, 15 + y, 13, 18 + y, F_B)
                    px(d, 10, 18, 12, 20, F_D)
                    px(d, 11, 20, 13, 22, F_D)
                    d.point((14, 22), fill=CLAW)

            # Lean V-tapered athletic torso + tattered garment sash
            if row in (0, 3):
                px(d, 6 - sh_pad, 9 + y, 17 + sh_pad, 12 + y, F_B)
                px(d, 7 - sh_pad, 8 + y, 16 + sh_pad, 10 + y, F_L)
                px(d, 8, 12 + y, 15, 16 + y, F_D)
                px(d, 8, 13 + y, 15, 15 + y, R_B)
                px(d, 9, 13 + y, 14, 13 + y, R_L)
                d.point((9, 16 + y), fill=R_D)
                d.point((12, 16 + y), fill=R_B)
                d.point((14, 16 + y), fill=R_D)
                if row == 0:
                    px(d, 9, 9 + y, 14, 12 + y, M_B)
                    px(d, 10, 9 + y, 13, 10 + y, M_L)
                    d.point((11, 13 + y), fill=M_B)
                    d.point((12, 13 + y), fill=M_D)
                al = 1 if col == 2 else 0
                ar = 1 if col == 0 else 0
                px(d, 4 - sh_pad, 10 + y + al, 6, 16 + y + al, F_D)
                px(d, 5 - sh_pad, 10 + y + al, 6, 13 + y + al, F_B)
                d.point((4 - sh_pad, 17 + y + al), fill=CLAW)
                d.point((6 - sh_pad, 17 + y + al), fill=CLAW)
                px(d, 17, 10 + y + ar, 19 + sh_pad, 16 + y + ar, F_D)
                px(d, 17, 10 + y + ar, 18 + sh_pad, 13 + y + ar, F_B)
                d.point((19 + sh_pad, 17 + y + ar), fill=CLAW)
                d.point((17 + sh_pad, 17 + y + ar), fill=CLAW)
            elif row == 1:
                px(d, 9, 9 + y, 15, 13 + y, F_B)
                px(d, 10, 8 + y, 15, 10 + y, F_L)
                px(d, 10, 13 + y, 15, 16 + y, F_D)
                px(d, 10, 13 + y, 15, 15 + y, R_B)
                d.point((11, 16 + y), fill=R_D)
                d.point((14, 16 + y), fill=R_B)
                px(d, 8, 10 + y, 10, 12 + y, M_B)
                d.point((8, 10 + y), fill=M_L)
                ax = 9 if col == 1 else (7 if col == 0 else 10)
                px(d, ax, 11 + y, ax + 2, 16 + y, F_D)
                d.point((ax - 1, 17 + y), fill=CLAW)
                d.point((ax + 1, 17 + y), fill=CLAW)
            else:
                px(d, 8, 9 + y, 14, 13 + y, F_B)
                px(d, 8, 8 + y, 13, 10 + y, F_L)
                px(d, 8, 13 + y, 13, 16 + y, F_D)
                px(d, 8, 13 + y, 13, 15 + y, R_B)
                d.point((12, 16 + y), fill=R_D)
                d.point((9, 16 + y), fill=R_B)
                px(d, 13, 10 + y, 15, 12 + y, M_B)
                d.point((15, 10 + y), fill=M_L)
                ax = 12 if col == 1 else (14 if col == 0 else 11)
                px(d, ax, 11 + y, ax + 2, 16 + y, F_D)
                d.point((ax + 3, 17 + y), fill=CLAW)
                d.point((ax + 1, 17 + y), fill=CLAW)

            # Noble lupine wolf head & squared canine muzzle
            if row == 0:
                px(d, 6, 1 + y, 8, 4 + y, F_B)
                d.point((6, 0 + y), fill=F_L)
                px(d, 7, 2 + y, 7, 3 + y, EAR_IN)
                px(d, 15, 1 + y, 17, 4 + y, F_B)
                d.point((17, 0 + y), fill=F_L)
                px(d, 16, 2 + y, 16, 3 + y, EAR_IN)
                px(d, 8, 3 + y, 15, 9 + y, F_B)
                px(d, 9, 3 + y, 14, 5 + y, F_L)
                px(d, 7, 6 + y, 16, 8 + y, F_D)
                d.point((6, 7 + y), fill=M_B)
                d.point((17, 7 + y), fill=M_B)
                px(d, 8, 5 + y, 10, 5 + y, F_DD)
                px(d, 13, 5 + y, 15, 5 + y, F_DD)
                px(d, 8, 6 + y, 10, 6 + y, EYE)
                d.point((10, 6 + y), fill=EYE_HOT)
                px(d, 13, 6 + y, 15, 6 + y, EYE)
                d.point((13, 6 + y), fill=EYE_HOT)
                px(d, 10, 7 + y, 13, 10 + y, M_B)
                px(d, 11, 7 + y, 12, 8 + y, NOSE)
                px(d, 10, 9 + y, 13, 10 + y, MOUTH)
                d.point((10, 9 + y), fill=FANG)
                d.point((13, 9 + y), fill=FANG)
            elif row == 1:
                px(d, 11, 0 + y, 13, 3 + y, F_B)
                d.point((12, 0 + y), fill=F_L)
                d.point((11, 2 + y), fill=EAR_IN)
                px(d, 14, 1 + y, 15, 3 + y, F_D)
                px(d, 8, 3 + y, 14, 9 + y, F_B)
                px(d, 9, 3 + y, 13, 5 + y, F_L)
                px(d, 13, 5 + y, 16, 9 + y, M_B)
                d.point((16, 7 + y), fill=M_L)
                px(d, 4, 5 + y, 8, 7 + y, F_B)
                px(d, 4, 5 + y, 5, 6 + y, NOSE)
                px(d, 5, 8 + y, 9, 9 + y, M_B)
                px(d, 5, 7 + y, 8, 8 + y, MOUTH)
                d.point((5, 7 + y), fill=FANG)
                d.point((7, 7 + y), fill=FANG)
                px(d, 8, 4 + y, 10, 4 + y, F_DD)
                px(d, 8, 5 + y, 9, 5 + y, EYE)
                d.point((8, 5 + y), fill=EYE_HOT)
            elif row == 2:
                px(d, 10, 0 + y, 12, 3 + y, F_B)
                d.point((11, 0 + y), fill=F_L)
                d.point((12, 2 + y), fill=EAR_IN)
                px(d, 8, 1 + y, 9, 3 + y, F_D)
                px(d, 9, 3 + y, 15, 9 + y, F_B)
                px(d, 10, 3 + y, 14, 5 + y, F_L)
                px(d, 7, 5 + y, 10, 9 + y, M_B)
                d.point((7, 7 + y), fill=M_L)
                px(d, 15, 5 + y, 19, 7 + y, F_B)
                px(d, 18, 5 + y, 19, 6 + y, NOSE)
                px(d, 14, 8 + y, 18, 9 + y, M_B)
                px(d, 15, 7 + y, 18, 8 + y, MOUTH)
                d.point((18, 7 + y), fill=FANG)
                d.point((16, 7 + y), fill=FANG)
                px(d, 13, 4 + y, 15, 4 + y, F_DD)
                px(d, 14, 5 + y, 15, 5 + y, EYE)
                d.point((15, 5 + y), fill=EYE_HOT)
            else:
                px(d, 6, 1 + y, 8, 4 + y, F_D)
                d.point((6, 0 + y), fill=F_B)
                px(d, 15, 1 + y, 17, 4 + y, F_D)
                d.point((17, 0 + y), fill=F_B)
                px(d, 8, 3 + y, 15, 9 + y, F_B)
                px(d, 9, 3 + y, 14, 5 + y, F_L)
                px(d, 7, 7 + y, 16, 10 + y, M_D)
                px(d, 11 + wag, 15 + y, 13 + wag, 19 + y, F_B)
                px(d, 11 + wag, 18 + y, 13 + wag, 21 + y, M_L)

            cell = add_1px_outline(cell, OUT)
            out.paste(cell, (col * 24, row * 24))
    return out


# 32 Unique Duskhollow Villagers (14 Men, 12 Women, 6 Youths)
VILLAGERS = [
    # --- 1..8: Core Guilds & Watch ---
    dict(id="torin",   src="chara_4.png",  hair=(58, 56, 68),   outfit=(152, 48, 52),  fur=(54, 52, 66),   mane=(136, 140, 154), eye=(255, 162, 36), rag=(152, 48, 52),  bulky=True),
    dict(id="sylvi",   src="chara_5.png",  hair=(172, 74, 48),  outfit=(66, 108, 82),  fur=(156, 68, 44),  mane=(218, 194, 164), eye=(152, 248, 84), rag=(66, 108, 82)),
    dict(id="corvus",  src="chara_18.png", hair=(206, 214, 228),outfit=(62, 78, 112),  fur=(176, 186, 204),mane=(232, 238, 248), eye=(96, 224, 255), rag=(216, 166, 64)),
    dict(id="sable",   src="chara_6.png",  hair=(118, 70, 48),  outfit=(126, 52, 88),  fur=(112, 66, 46),  mane=(208, 184, 154), eye=(255, 198, 58), rag=(126, 52, 88)),
    dict(id="garrick", src="chara_10.png", hair=(82, 54, 40),   outfit=(64, 102, 68),  fur=(78, 52, 38),   mane=(156, 126, 98),  eye=(255, 118, 38), rag=(64, 102, 68),  bulky=True),
    dict(id="vesper",  src="chara_2.png",  hair=(66, 48, 86),   outfit=(168, 134, 108),fur=(68, 54, 92),   mane=(194, 184, 212), eye=(218, 124, 255),rag=(168, 134, 108)),
    dict(id="orrin",   src="chara_14.png", hair=(148, 104, 62), outfit=(128, 84, 52),  fur=(136, 94, 56),  mane=(206, 178, 138), eye=(248, 206, 52), rag=(128, 84, 52),  bulky=True),
    dict(id="linnea",  src="chara_15.png", hair=(224, 196, 128),outfit=(72, 112, 138), fur=(196, 172, 118),mane=(242, 232, 204), eye=(255, 224, 72), rag=(72, 112, 138)),

    # --- 9..16: Pack Council, Lore & Patrol ---
    dict(id="fenris",  src="chara_12.png", hair=(164, 172, 186),outfit=(72, 64, 92),   fur=(122, 130, 144),mane=(218, 224, 236), eye=(255, 184, 48), rag=(72, 64, 92),   bulky=True),
    dict(id="nyx",     src="chara_6.png",  hair=(44, 52, 84),   outfit=(48, 66, 114),  fur=(42, 48, 78),   mane=(136, 152, 194), eye=(104, 234, 255),rag=(198, 168, 88)),
    dict(id="kael",    src="chara_0.png",  hair=(146, 54, 46),  outfit=(82, 92, 84),   fur=(134, 50, 44),  mane=(198, 168, 148), eye=(255, 146, 44), rag=(166, 58, 52)),
    dict(id="alder",   src="chara_4.png",  hair=(106, 82, 58),  outfit=(146, 98, 48),  fur=(98, 76, 54),   mane=(198, 178, 148), eye=(168, 242, 74), rag=(146, 98, 48)),
    dict(id="mirek",   src="chara_13.png", hair=(88, 104, 122), outfit=(66, 118, 112), fur=(84, 98, 116),  mane=(186, 198, 212), eye=(112, 232, 218),rag=(66, 118, 112)),
    dict(id="tamsin",  src="chara_16.png", hair=(204, 158, 88), outfit=(54, 128, 128), fur=(184, 138, 76), mane=(236, 218, 184), eye=(104, 246, 168),rag=(54, 128, 128), youth=True),
    dict(id="pip",     src="chara_14.png", hair=(162, 92, 58),  outfit=(162, 72, 62),  fur=(152, 84, 52),  mane=(232, 204, 168), eye=(255, 194, 48), rag=(162, 72, 62),  youth=True),
    dict(id="lumi",    src="chara_5.png",  hair=(220, 224, 236),outfit=(106, 86, 146), fur=(198, 204, 218),mane=(242, 246, 252), eye=(152, 208, 255),rag=(106, 86, 146), youth=True),

    # --- 17..24: Expanded Duskhollow Artisans & Night-Workers ---
    dict(id="ulric",   src="chara_18.png", hair=(96, 86, 78),   outfit=(92, 72, 58),   fur=(88, 78, 70),   mane=(178, 168, 156), eye=(255, 174, 42), rag=(92, 72, 58),   bulky=True),
    dict(id="freydis", src="chara_15.png", hair=(156, 62, 48),  outfit=(54, 88, 112),  fur=(146, 58, 44),  mane=(226, 192, 164), eye=(255, 208, 62), rag=(54, 88, 112)),
    dict(id="doran",   src="chara_10.png", hair=(64, 62, 74),   outfit=(118, 66, 54),  fur=(58, 56, 68),   mane=(154, 158, 172), eye=(255, 134, 42), rag=(118, 66, 54)),
    dict(id="mira",    src="chara_2.png",  hair=(198, 172, 112),outfit=(84, 118, 86),  fur=(184, 158, 102),mane=(240, 228, 192), eye=(142, 242, 118),rag=(84, 118, 86)),
    dict(id="kestrel", src="chara_0.png",  hair=(76, 56, 46),   outfit=(58, 98, 92),   fur=(72, 52, 42),   mane=(168, 146, 128), eye=(108, 232, 206),rag=(58, 98, 92)),
    dict(id="selene",  src="chara_6.png",  hair=(188, 196, 214),outfit=(88, 62, 118),  fur=(164, 172, 192),mane=(232, 238, 248), eye=(178, 154, 255),rag=(88, 62, 118)),
    dict(id="bastian", src="chara_12.png", hair=(132, 86, 52),  outfit=(136, 86, 48),  fur=(122, 78, 48),  mane=(208, 178, 138), eye=(255, 186, 52), rag=(136, 86, 48),  bulky=True),
    dict(id="astrid_d",src="chara_5.png",  hair=(212, 182, 118),outfit=(138, 58, 68),  fur=(192, 164, 104),mane=(242, 226, 186), eye=(255, 196, 66), rag=(138, 58, 68)),

    # --- 25..32: Night-Market Merchants, Herders, Scouts & 3 More Youths ---
    dict(id="halvar",  src="chara_4.png",  hair=(124, 128, 138),outfit=(76, 94, 72),   fur=(106, 110, 122),mane=(202, 206, 218), eye=(255, 166, 48), rag=(76, 94, 72),   bulky=True),
    dict(id="yrsa",    src="chara_15.png", hair=(84, 54, 46),   outfit=(142, 108, 62), fur=(78, 48, 42),   mane=(176, 146, 124), eye=(244, 202, 58), rag=(142, 108, 62)),
    dict(id="cedric",  src="chara_13.png", hair=(168, 126, 78), outfit=(62, 82, 104),  fur=(156, 116, 72), mane=(222, 198, 158), eye=(118, 216, 255),rag=(62, 82, 104)),
    dict(id="talia",   src="chara_2.png",  hair=(138, 58, 62),  outfit=(68, 112, 98),  fur=(128, 52, 56),  mane=(212, 178, 168), eye=(142, 246, 162),rag=(68, 112, 98)),
    dict(id="rurik",   src="chara_14.png", hair=(52, 54, 62),   outfit=(108, 76, 52),  fur=(46, 48, 56),   mane=(138, 142, 156), eye=(255, 128, 38), rag=(108, 76, 52)),
    dict(id="finn",    src="chara_16.png", hair=(112, 74, 48),  outfit=(72, 106, 132), fur=(104, 68, 44),  mane=(198, 174, 144), eye=(118, 224, 255),rag=(72, 106, 132), youth=True),
    dict(id="wren",    src="chara_5.png",  hair=(178, 112, 62), outfit=(84, 124, 78),  fur=(164, 102, 56), mane=(236, 208, 168), eye=(162, 244, 88), rag=(84, 124, 78),  youth=True),
    dict(id="orin",    src="chara_10.png", hair=(186, 192, 206),outfit=(128, 68, 84),  fur=(168, 174, 190),mane=(236, 240, 248), eye=(255, 198, 68), rag=(128, 68, 84),  youth=True),

    # --- 33..36: Four New Werewolf Children for 3-Person Family Cottages! ---
    dict(id="bram",    src="chara_13.png", hair=(98, 114, 134), outfit=(56, 108, 118), fur=(92, 106, 126), mane=(196, 210, 224), eye=(118, 236, 238),rag=(56, 108, 118), youth=True),
    dict(id="freya_w", src="chara_5.png",  hair=(164, 72, 54),  outfit=(74, 124, 92),  fur=(148, 66, 48),  mane=(224, 198, 172), eye=(154, 246, 104),rag=(74, 124, 92),  youth=True),
    dict(id="torvi",   src="chara_0.png",  hair=(72, 54, 48),   outfit=(128, 88, 56),  fur=(66, 50, 44),   mane=(164, 148, 134), eye=(255, 168, 54), rag=(128, 88, 56),  youth=True),
    dict(id="bjorn_w", src="chara_2.png",  hair=(186, 152, 96), outfit=(152, 108, 76), fur=(168, 136, 86), mane=(236, 220, 184), eye=(232, 162, 255),rag=(152, 108, 76), youth=True),
]


def make_highland_ram_sheet():
    """Creates a 48x80 (3 cols x 4 rows of 16x20) Highland Black-Faced Mountain Ram
    spritesheet (shaggy silver-grey wool fleece, charcoal face & hooves, curved ivory horns)."""
    out = Image.new("RGBA", (48, 80), (0, 0, 0, 0))
    OUT = (22, 18, 28, 255)
    WOOL_D = (118, 124, 136, 255)
    WOOL_B = (164, 170, 182, 255)
    WOOL_L = (208, 214, 224, 255)
    WOOL_HI = (236, 240, 246, 255)
    FACE_D = (42, 40, 48, 255)
    FACE_B = (62, 60, 70, 255)
    HORN = (224, 198, 134, 255)
    HORN_D = (168, 142, 88, 255)
    EYE = (248, 232, 152, 255)

    for row in range(4):  # 0=down, 1=left, 2=right, 3=up
        for col in range(3):
            cell = Image.new("RGBA", (16, 20), (0, 0, 0, 0))
            d = ImageDraw.Draw(cell)
            bob = 1 if col in (0, 2) else 0
            y = 2 + bob

            # Legs / hooves
            if row in (0, 3):
                l_off = 0 if col == 0 else 1
                r_off = 0 if col == 2 else 1
                px(d, 5, 13 + bob, 6, 16 + l_off, FACE_D)
                px(d, 9, 13 + bob, 10, 16 + r_off, FACE_D)
            else:
                s1 = 4 if col == 0 else (6 if col == 2 else 5)
                s2 = 10 if col == 0 else (8 if col == 2 else 9)
                px(d, s1, 13 + bob, s1 + 1, 16, FACE_D)
                px(d, s2, 13 + bob, s2 + 1, 16, FACE_D)

            # Volumetric fluffy fleece body
            if row in (0, 3):
                d.ellipse([3, 6 + y, 12, 14 + y], fill=WOOL_B)
                d.ellipse([4, 6 + y, 11, 11 + y], fill=WOOL_L)
                d.ellipse([5, 7 + y, 9, 9 + y], fill=WOOL_HI)
                d.line([(4, 13 + y), (11, 13 + y)], fill=WOOL_D)
            else:
                d.ellipse([3, 7 + y, 13, 14 + y], fill=WOOL_B)
                d.ellipse([4, 7 + y, 12, 11 + y], fill=WOOL_L)
                d.ellipse([5, 8 + y, 10, 10 + y], fill=WOOL_HI)
                d.line([(4, 13 + y), (12, 13 + y)], fill=WOOL_D)

            # Head & curved alpine ram horns
            if row == 0:  # front
                d.ellipse([5, 5 + y, 10, 11 + y], fill=FACE_B)
                d.rectangle([6, 9 + y, 9, 11 + y], fill=FACE_D)
                d.point((6, 7 + y), fill=EYE)
                d.point((9, 7 + y), fill=EYE)
                # Wool topknot + curved horns
                px(d, 6, 4 + y, 9, 5 + y, WOOL_HI)
                px(d, 3, 4 + y, 5, 6 + y, HORN)
                d.point((3, 7 + y), fill=HORN_D)
                px(d, 10, 4 + y, 12, 6 + y, HORN)
                d.point((12, 7 + y), fill=HORN_D)
            elif row == 1:  # left
                d.ellipse([2, 6 + y, 7, 11 + y], fill=FACE_B)
                d.point((3, 8 + y), fill=EYE)
                px(d, 4, 5 + y, 7, 6 + y, WOOL_HI)
                px(d, 5, 5 + y, 8, 7 + y, HORN)
                d.point((7, 8 + y), fill=HORN_D)
                px(d, 12, 9 + y, 14, 11 + y, WOOL_L)  # fluffy tail
            elif row == 2:  # right
                d.ellipse([8, 6 + y, 13, 11 + y], fill=FACE_B)
                d.point((12, 8 + y), fill=EYE)
                px(d, 8, 5 + y, 11, 6 + y, WOOL_HI)
                px(d, 7, 5 + y, 10, 7 + y, HORN)
                d.point((8, 8 + y), fill=HORN_D)
                px(d, 1, 9 + y, 3, 11 + y, WOOL_L)
            else:  # back
                px(d, 6, 11 + y, 9, 13 + y, WOOL_HI)  # fluffy tail
                px(d, 3, 5 + y, 5, 6 + y, HORN_D)
                px(d, 10, 5 + y, 12, 6 + y, HORN_D)

            cell = add_1px_outline(cell, OUT)
            out.paste(cell, (col * 16, row * 20))
    return out


WOLF_ACTION_MAP = {
    "torin": "forge", "doran": "forge",
    "rurik": "wood", "kestrel": "wood",
    "sylvi": "herbs", "talia": "herbs", "lumi": "herbs", "tamsin": "herbs", "wren": "herbs",
    "mirek": "fish", "cedric": "fish", "finn": "fish",
    "orrin": "tan", "yrsa": "tan", "halvar": "tan",
    "vesper": "bake", "mira": "bake", "ulric": "bake", "garrick": "bake",
    "linnea": "candle", "pip": "candle",
    "alder": "music", "astrid_d": "music",
    "corvus": "watch", "orin": "watch", "kael": "watch",
    "nyx": "stars", "selene": "stars",
    "sable": "tavern", "bastian": "tavern", "freydis": "tavern", "fenris": "tavern",
    "bram": "fish", "freya_w": "herbs", "torvi": "wood", "bjorn_w": "bake",
}


def _draw_tool_overlay(d, kind, row, col):
    """Draws crisp hand-pixelled 1px-outlined pixel-art tools in a 32x32 action cell (matching Widgetwick 32x32 action sheets)."""
    OUT = (20, 16, 24, 255)
    WD = (92, 56, 36, 255)
    WL = (156, 106, 66, 255)
    WH = (204, 152, 98, 255)
    ST_D = (96, 106, 124, 255)
    ST_L = (182, 196, 214, 255)
    ST_H = (232, 242, 252, 255)
    GD = (214, 166, 56, 255)
    GL = (255, 224, 112, 255)
    FLAME = (255, 134, 38, 255)

    # Anchor near the wolf's active paw depending on facing row (0=down, 1=left, 2=right, 3=up)
    if row == 0:
        hx, hy = 22, 18
    elif row == 1:
        hx, hy = 10, 18
    elif row == 2:
        hx, hy = 22, 18
    else:
        hx, hy = 10, 15

    # Swing angles/offsets per frame: col 0 = raised wind-up, col 1 = mid-swing, col 2 = strike/impact
    if kind in ("forge", "wood", "tan"):
        if row == 1:  # facing left
            pts = [(hx - 3, hy - 8), (hx - 7, hy - 2), (hx - 8, hy + 4)][col]
        elif row == 2:  # facing right
            pts = [(hx + 3, hy - 8), (hx + 7, hy - 2), (hx + 8, hy + 4)][col]
        elif row == 3:  # facing up
            pts = [(hx - 1, hy - 9), (hx - 1, hy - 5), (hx - 1, hy - 1)][col]
        else:  # facing down
            pts = [(hx + 2, hy - 7), (hx + 3, hy - 1), (hx + 3, hy + 5)][col]
        tx, ty = pts
        # Wooden handle with dark outline
        d.line([(hx, hy), (tx, ty)], fill=OUT, width=3)
        d.line([(hx, hy), (tx, ty)], fill=WL, width=1)
        if kind == "forge":
            # Heavy rectangular iron smithy hammer head
            d.rectangle([tx - 3, ty - 2, tx + 3, ty + 2], fill=ST_D, outline=OUT)
            d.line([(tx - 2, ty - 1), (tx + 2, ty - 1)], fill=ST_L)
            if col == 2:
                # Crisp 3-pixel forge impact spark right at hammer strike!
                d.point((tx - 3, ty + 3), fill=GL)
                d.point((tx + 3, ty + 3), fill=FLAME)
                d.point((tx, ty + 4), fill=GL)
        elif kind == "wood":
            # Curved steel woodcutter's axe blade
            dir_x = -1 if row == 1 else 1
            d.polygon([(tx, ty - 2), (tx + dir_x * 4, ty - 3), (tx + dir_x * 5, ty + 2), (tx, ty + 2)], fill=ST_L, outline=OUT)
            d.line([(tx + dir_x * 4, ty - 2), (tx + dir_x * 4, ty + 1)], fill=ST_H)
        else:
            # Tanner's wooden mallet / leather-scraping draw-knife
            d.rectangle([tx - 3, ty - 2, tx + 3, ty + 1], fill=WL, outline=OUT)
            d.line([(tx - 2, ty - 1), (tx + 2, ty - 1)], fill=WH)

    elif kind == "fish":
        # Long oak fishing rod + thin silk line
        if row == 1:
            tip = [(hx - 7, hy - 10), (hx - 10, hy - 6), (hx - 9, hy - 8)][col]
        elif row == 2:
            tip = [(hx + 7, hy - 10), (hx + 10, hy - 6), (hx + 9, hy - 8)][col]
        elif row == 3:
            tip = [(hx - 2, hy - 11), (hx - 2, hy - 8), (hx - 2, hy - 10)][col]
        else:
            tip = [(hx + 5, hy - 9), (hx + 8, hy - 5), (hx + 7, hy - 7)][col]
        d.line([(hx, hy), tip], fill=OUT, width=3)
        d.line([(hx, hy), tip], fill=WL, width=1)
        # Silk line hanging down to bobber
        by = min(30, tip[1] + (10 if col == 1 else 8))
        d.line([tip, (tip[0], by)], fill=(214, 230, 242, 220), width=1)
        d.rectangle([tip[0] - 1, by - 1, tip[0] + 1, by], fill=(224, 68, 56, 255))

    elif kind == "herbs":
        # Curved silver moon-sickle / herb shears
        dir_x = -1 if row == 1 else 1
        dy = [-4, 0, 3][col]
        tx, ty = hx + dir_x * 4, hy + dy
        d.line([(hx, hy), (tx, ty)], fill=OUT, width=3)
        d.line([(hx, hy), (tx, ty)], fill=WL, width=1)
        d.arc([tx - 3, ty - 3, tx + 4, ty + 3], 200, 35, fill=OUT, width=3)
        d.arc([tx - 3, ty - 3, tx + 4, ty + 3], 200, 35, fill=ST_H, width=1)

    elif kind == "bake":
        # Long wooden baker's peel / smokehouse paddle
        dir_x = -1 if row == 1 else 1
        off = [-2, 2, 0][col]
        tx, ty = hx + dir_x * (6 + off), hy - 2 + (1 if col == 2 else 0)
        d.line([(hx, hy), (tx, ty)], fill=OUT, width=3)
        d.line([(hx, hy), (tx, ty)], fill=WL, width=1)
        d.rectangle([tx - 2, ty - 2, tx + 2, ty + 2], fill=WH, outline=OUT)

    elif kind == "candle":
        # Wooden taper-dipping bar with 3 golden beeswax candles
        dir_x = -1 if row == 1 else 1
        dy = [-4, 1, -2][col]
        tx, ty = hx + dir_x * 4, hy + dy
        d.rectangle([tx - 4, ty - 1, tx + 4, ty + 1], fill=WL, outline=OUT)
        for cx in (tx - 2, tx, tx + 2):
            d.rectangle([cx, ty + 1, cx + 1, ty + 5], fill=(246, 232, 178, 255))
            d.point((cx, ty + 1), fill=OUT)

    elif kind == "music":
        # Carved spruce fiddle + animated bow stroke
        fx, fy = (hx - 2, hy - 2) if row == 1 else (hx - 1, hy - 2)
        d.ellipse([fx - 3, fy - 2, fx + 3, fy + 3], fill=(176, 98, 48, 255), outline=OUT)
        d.line([(fx, fy - 2), (fx, fy - 6)], fill=WD, width=2)
        bow_dx = [-3, 0, 3][col]
        d.line([(fx - 4 + bow_dx, fy + 1), (fx + 4 + bow_dx, fy - 1)], fill=OUT, width=2)
        d.line([(fx - 4 + bow_dx, fy + 1), (fx + 4 + bow_dx, fy - 1)], fill=WH, width=1)

    elif kind == "watch":
        # Glowing brass watch-lantern held aloft!
        dir_x = -1 if row == 1 else 1
        dy = [-3, -6, -4][col]
        lx, ly = hx + dir_x * 4, hy + dy
        d.line([(hx, hy), (lx, ly)], fill=OUT, width=2)
        d.rectangle([lx - 2, ly - 3, lx + 2, ly + 3], fill=GD, outline=OUT)
        d.rectangle([lx - 1, ly - 2, lx + 1, ly + 1], fill=GL)
        d.point((lx, ly - 1), fill=(255, 252, 224, 255))

    elif kind == "stars":
        # Golden brass astrolabe & parchment star-scroll
        dir_x = -1 if row == 1 else 1
        dy = [-2, -5, -3][col]
        sx, sy = hx + dir_x * 4, hy + dy
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=GD, outline=OUT)
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(124, 198, 242, 255))
        d.point((sx - 1, sy - 2), fill=GL)

    else:  # tavern / market / council
        # Foaming oak tankard / ledger held in hand
        dir_x = -1 if row == 1 else 1
        dy = [0, -3, -1][col]
        mx, my = hx + dir_x * 3, hy + dy
        d.rectangle([mx - 2, my - 2, mx + 2, my + 3], fill=WL, outline=OUT)
        d.rectangle([mx - 2, my - 3, mx + 2, my - 1], fill=(246, 242, 230, 255), outline=OUT)


def make_werewolf_action_sheet(walk_sheet, action_kind):
    """Builds a crisp 96x128 (3x4 grid of 32x32 cells) Werewolf Action Spritesheet matching Widgetwick's 32x32 action standard."""
    out = Image.new("RGBA", (96, 128), (0, 0, 0, 0))
    for row in range(4):
        # Neutral standing wolf frame (col=1) from the approved 24x24 walk sheet
        base_frame = walk_sheet.crop((24, row * 24, 48, (row + 1) * 24))
        for col in range(3):
            cell = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            # Subtle purposeful body posture per swing frame (wind-up, mid, impact)
            dy = -1 if col == 0 else (1 if col == 2 else 0)
            dx = (-1 if row == 1 else (1 if row == 2 else 0)) if col == 2 else 0
            if row == 3:
                # Tool behind body when facing up on frame 2, above head on frames 0-1
                d = ImageDraw.Draw(cell)
                _draw_tool_overlay(d, action_kind, row, col)
                cell.alpha_composite(base_frame, (4 + dx, 5 + dy))
            else:
                cell.alpha_composite(base_frame, (4 + dx, 5 + dy))
                d = ImageDraw.Draw(cell)
                _draw_tool_overlay(d, action_kind, row, col)
            out.paste(cell, (col * 32, row * 32))
    return out


def build_all_duskhollow_characters():
    os.makedirs(OUT_DIR, exist_ok=True)
    for v in VILLAGERS:
        h = make_widgetwick_aligned_human(v["src"], v["hair"], v["outfit"], youth=v.get("youth", False))
        w = make_lean_werewolf_sheet(
            v["fur"], v["mane"], v["eye"], v["rag"],
            bulky=v.get("bulky", False),
            youth=v.get("youth", False),
        )
        act_kind = WOLF_ACTION_MAP.get(v["id"], "tavern")
        wa = make_werewolf_action_sheet(w, act_kind)
        h.save(os.path.join(OUT_DIR, f"dusk_{v['id']}_human.png"))
        w.save(os.path.join(OUT_DIR, f"dusk_{v['id']}_werewolf.png"))
        wa.save(os.path.join(OUT_DIR, f"dusk_{v['id']}_wolf_action.png"))
    make_highland_ram_sheet().save(os.path.join(OUT_DIR, "dusk_ram.png"))
    print(f"Built {len(VILLAGERS)} Duskhollow villagers (Human + Werewolf + 32x32 Werewolf Action sheets) + dusk_ram.png in {OUT_DIR}!")


if __name__ == "__main__":
    build_all_duskhollow_characters()
