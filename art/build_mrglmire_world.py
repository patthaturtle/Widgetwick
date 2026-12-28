#!/usr/bin/env python3
"""Pixel-art world generator for Mrglmire Cove (mrglmire) — V3 3/4-Depth 16-Bit Overhaul.

Upgrades every terrain layer, cliff bank, boardwalk, building, roof, tree, and prop from
flat geometric shapes to authentic 3/4-perspective, normal-mapped, Bayer-dithered Widgetwick
pixel art:
  - Swamp Hummocks & Marsh Banks: multi-octave pixel-clustered bog moss (no concentric rings)
    with 7px vertical 3/4 fissured peat-and-root south cliff faces & rippled water reflections.
  - Tidal Rock Sanctuary & Sea-Stack: fractured slab crowns with 10px faceted 3/4 stratified
    rock cliff walls, barnacle tidal bands, and crashing pixel surf foam.
  - Continuous Eastern Mainland Beach & Dunes: Bayer-dithered tidal sand gradient, directional
    3D wind-carved dune ridges, stepped grassy coastal dune banks, and 3D recessed tidepools.
  - Elevated Boardwalks & Bridges: woodgrained planks with warm material seams, 4px 3/4 south
    timber fascia beams, cross-braced 3D cylinder pilings with water reflections, & rope rails.
  - Architecture & Props: powered by `mrglmire_art_craft.py` + `craftpix_assets.py`.
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw

import pixel_style as ps
import prop_style as ups
import craftpix_assets as ca
import mrglmire_art_craft as mac
from depth_layers import DepthBank
from village_art_kit import (
    WORLD_W,
    WORLD_H,
    SOUTH_EXT_H,
    value_noise_2d,
    export_standard_snow_layers,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "app", "assets")
QML_OUT = os.path.join(ROOT, "desktop_widget")

BAYER4 = np.array(
    [
        [0,  8,  2, 10],
        [12, 4, 14,  6],
        [3, 11,  1,  9],
        [15, 7, 13,  5],
    ],
    dtype=np.float32,
) / 16.0


def rgba(c, a=255):
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def lerp_col(c1, c2, t):
    t = max(0.0, min(1.0, float(t)))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
    )


def _comp(dst, src, x, y):
    x, y = int(round(x)), int(round(y))
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    cw = min(src.width - sx0, dst.width - dx0)
    ch = min(src.height - sy0, dst.height - dy0)
    if cw > 0 and ch > 0:
        dst.alpha_composite(src, (dx0, dy0), (sx0, sy0, sx0 + cw, sy0 + ch))


def paste_shadow(dst, spr, x, y, dx=2, dy=3, alpha=96):
    arr = np.asarray(spr)
    sh = np.zeros_like(arr)
    mask = arr[:, :, 3] > 30
    sh[mask] = (12, 18, 22, alpha)
    _comp(dst, Image.fromarray(sh, "RGBA"), x + dx, y + dy)
    _comp(dst, spr, x, y)


# Rich Swamp Marsh Archipelago Hummocks / Peat Islands: (cx, cy, rx, ry)
SWAMP_HUMMOCKS = [
    (216, 194, 152, 58),
    (410, 186, 62, 38),
    (132, 356, 68, 34),
    (286, 362, 58, 28),
    (548, 344, 62, 32),
    (552, 196, 48, 26),
    (136, 516, 54, 24),
    (264, 518, 52, 24),
    (542, 506, 58, 28),
    (392, 586, 56, 26),
    (118, 616, 48, 24),
    (168, 694, 58, 30),
    (304, 690, 62, 32),
    (418, 696, 50, 28),
    (398, 782, 68, 34),
    (184, 804, 72, 30),
    (536, 788, 56, 28),
]

# Elevated wooden plank boardwalks, stilt work-decks, bridges & beach walkways: (x0, y0, x1, y1, orient)
BOARDWALK_SEGMENTS = [
    # 1. Main East-West Boardwalk Spine
    (44, 430, 1246, 456, "h"),

    # 2. NW Spawning Nursery, Watch-Shack & Swamp Alchemy Loop
    (194, 242, 216, 434, "v"),
    (84, 242, 646, 262, "h"),
    (384, 212, 408, 246, "v"),
    (96, 314, 202, 386, "h"),
    (138, 260, 160, 318, "v"),
    (138, 382, 160, 434, "v"),

    # 3. Plankwright Timber Yard & Eel-Weir Pier
    (244, 324, 342, 388, "h"),
    (282, 260, 304, 328, "v"),
    (282, 384, 304, 434, "v"),
    (416, 376, 444, 434, "v"),
    (504, 302, 600, 362, "h"),
    (542, 260, 564, 306, "v"),
    (542, 358, 564, 434, "v"),

    # 4. Mirefin Stilt Huts Row, Shared Porches & Lantern-Fungus Farm
    (58, 452, 80, 568, "v"),
    (180, 452, 202, 568, "v"),
    (312, 452, 334, 568, "v"),
    (58, 546, 602, 566, "h"),
    (448, 452, 470, 816, "v"),
    (580, 452, 602, 568, "v"),
    (248, 564, 270, 736, "v"),
    (108, 716, 470, 736, "h"),
    (108, 564, 130, 736, "v"),
    (388, 734, 414, 824, "v"),
    (256, 808, 470, 826, "h"),

    # 5. Central Mangrove Rootwalk, North Reef-Outpost Pier, Great Mrgl Compound & Estuary Fish-Pen
    (632, 168, 654, 434, "v"),
    (632, 168, 892, 188, "h"),
    (754, 102, 776, 318, "v"),
    (734, 72, 796, 106, "h"),
    (870, 168, 892, 434, "v"),
    (656, 408, 882, 468, "h"),
    (656, 466, 676, 568, "v"),

    # 6. Oracle Conch Sanctuary, Deepfin Hut, Archive Pavilion & Twin Lagoon Bridges
    (756, 464, 780, 616, "v"),
    (560, 682, 728, 702, "h"),
    (544, 682, 566, 816, "v"),
    (604, 700, 626, 814, "v"),
    (560, 798, 734, 816, "h"),
    (810, 646, 1084, 666, "h"),

    # 7. Tidefin Coastal Huts, Reefclaw Lodges, Twin Canoe Docks & Beach Boardwalks
    (912, 452, 934, 666, "v"),
    (974, 392, 1002, 434, "v"),
    (1096, 392, 1124, 434, "v"),
    (1212, 380, 1236, 434, "v"),
    (912, 562, 1196, 582, "h"),
    (1056, 580, 1082, 812, "v"),
    (956, 664, 980, 796, "v"),
    (942, 784, 1124, 810, "h"),
    (1080, 734, 1396, 754, "h"),
    (1210, 726, 1284, 754, "h"),
    (1220, 506, 1502, 526, "h"),
    (1234, 452, 1256, 526, "v"),

    # 8. North Headland Boardwalk to Sea-Stack Rope Bridge
    (1082, 232, 1106, 278, "v"),
    (1038, 258, 1288, 278, "h"),
    (1038, 258, 1060, 434, "v"),
]

# 14 Roofed Dwellings & Halls: id, style, x, y, w, h, door_x, beds [(bx, by, col)]
HUT_SPECS = [
    {
        "id": "hut_nursery", "style": "mirefin",
        "x": 356, "y": 148, "w": 80, "h": 64, "door_x": 396,
        "beds": [(370, 174, (108, 152, 64)), (418, 174, (132, 164, 68))],
    },
    {
        "id": "hut_mire_1", "style": "mirefin",
        "x": 76, "y": 480, "w": 88, "h": 66, "door_x": 120,
        "beds": [(90, 506, (98, 142, 62)), (140, 506, (116, 134, 58))],
    },
    {
        "id": "hut_mire_2", "style": "mirefin",
        "x": 212, "y": 480, "w": 88, "h": 66, "door_x": 256,
        "beds": [(226, 506, (112, 148, 66)), (276, 506, (86, 132, 72))],
    },
    {
        "id": "hut_mire_3", "style": "mirefin",
        "x": 386, "y": 312, "w": 88, "h": 66, "door_x": 430,
        "beds": [(400, 338, (124, 152, 64)), (450, 338, (92, 138, 68))],
    },
    {
        "id": "hut_mire_4", "style": "mirefin",
        "x": 482, "y": 480, "w": 88, "h": 66, "door_x": 526,
        "beds": [(496, 506, (102, 146, 62)), (546, 506, (128, 144, 58))],
    },
    {
        "id": "hut_shaman", "style": "mirefin",
        "x": 356, "y": 742, "w": 88, "h": 66, "door_x": 400,
        "beds": [(370, 768, (96, 196, 112)), (420, 768, (74, 184, 148))],
    },
    {
        "id": "hut_chieftain", "style": "chieftain",
        "x": 696, "y": 318, "w": 144, "h": 90, "door_x": 768,
        "beds": [(712, 346, (186, 62, 54)), (808, 346, (56, 148, 142))],
    },
    {
        "id": "hut_deepfin", "style": "deepfin",
        "x": 572, "y": 614, "w": 88, "h": 68, "door_x": 616,
        "beds": [(586, 640, (74, 96, 178)), (636, 640, (62, 138, 184))],
    },
    {
        "id": "hut_archive", "style": "deepfin",
        "x": 572, "y": 732, "w": 88, "h": 66, "door_x": 616,
        "beds": [(586, 758, (88, 82, 168)), (636, 758, (58, 164, 196))],
    },
    {
        "id": "hut_tide_1", "style": "tidefin",
        "x": 944, "y": 324, "w": 88, "h": 68, "door_x": 988,
        "beds": [(958, 350, (58, 164, 156)), (1008, 350, (226, 124, 78))],
    },
    {
        "id": "hut_tide_2", "style": "tidefin",
        "x": 1066, "y": 324, "w": 88, "h": 68, "door_x": 1110,
        "beds": [(1080, 350, (64, 172, 162)), (1130, 350, (234, 156, 74))],
    },
    {
        "id": "hut_reef_1", "style": "reefclaw",
        "x": 944, "y": 494, "w": 88, "h": 68, "door_x": 988,
        "beds": [(958, 520, (196, 74, 68)), (1008, 520, (218, 134, 58))],
    },
    {
        "id": "hut_reef_2", "style": "reefclaw",
        "x": 1072, "y": 494, "w": 88, "h": 68, "door_x": 1116,
        "beds": [(1086, 520, (184, 68, 74)), (1136, 520, (228, 156, 62))],
    },
    {
        "id": "hut_shipwreck", "style": "shipwreck",
        "x": 1308, "y": 626, "w": 176, "h": 106, "door_x": 1392,
        "beds": [(1328, 658, (178, 82, 66)), (1382, 658, (74, 138, 164)), (1438, 658, (196, 146, 66))],
    },
]

LANTERN_POSTS = [
    (216, 428, "bog"),
    (472, 428, "bog"),
    (204, 244, "bog"),
    (656, 424, "mangrove"),
    (880, 424, "mangrove"),
    (752, 598, "cyan"),
    (1052, 428, "beach"),
    (1234, 428, "beach"),
    (1086, 778, "beach"),
    (1381, 506, "beach"),
]


def _shift_north(mask, dy):
    """Return mask shifted down by dy pixels (True at y if mask was True at y - dy)."""
    if dy <= 0:
        return mask
    out = np.zeros_like(mask)
    if dy < mask.shape[0]:
        out[dy:, :] = mask[:-dy, :]
    return out


def _shift_west(mask, dx):
    if dx <= 0:
        return mask
    out = np.zeros_like(mask)
    if dx < mask.shape[1]:
        out[:, dx:] = mask[:, :-dx]
    return out


def paint_continuous_water_and_coast(w, h, sunlit=False, y_offset=0):
    """Paint continuous mainland eastern beach & 3D dune coastline, central mangrove estuary,
    and western swamp marsh archipelago with true 3/4 vertical mud/rock south cliffs & Bayer depth!"""
    yy, xx = np.mgrid[0:h, 0:w]
    wy = yy + y_offset
    bayer = BAYER4[yy & 3, xx & 3]

    # Generate noise once across combined WORLD_H + SOUTH_EXT_H canvas with fixed seeds
    # so row 0 of south_ext aligns seamlessly with row 863 of composite_base.
    full_h = WORLD_H + SOUTH_EXT_H
    n_coarse = value_noise_2d(w, full_h, cell=64, seed=41)[y_offset:y_offset + h]
    n_med = value_noise_2d(w, full_h, cell=18, seed=73)[y_offset:y_offset + h]
    n_tuft = value_noise_2d(w, full_h, cell=9, seed=97)[y_offset:y_offset + h]
    n_fine = value_noise_2d(w, full_h, cell=4, seed=109)[y_offset:y_offset + h]

    # Diagonal biome water blend: SW Murky Bog (0.0) -> Center Jade Estuary (0.5) -> NE Turquoise Sea (1.0)
    diag = (xx.astype(np.float32) - 470.0) / 540.0 - (wy.astype(np.float32) - 432.0) / 1500.0 + (n_coarse - 0.5) * 0.36 + (n_med - 0.5) * 0.14
    t_sea = np.clip(diag, 0.0, 1.0)

    bog_abyss = np.array([15, 24, 14] if not sunlit else [20, 32, 17], dtype=np.float32)
    bog_deep = np.array([24, 38, 21] if not sunlit else [32, 48, 25], dtype=np.float32)
    bog_mid = np.array([42, 62, 32] if not sunlit else [54, 76, 37], dtype=np.float32)
    bog_shal = np.array([66, 92, 45] if not sunlit else [80, 108, 50], dtype=np.float32)

    man_abyss = np.array([13, 48, 54] if not sunlit else [17, 60, 66], dtype=np.float32)
    man_deep = np.array([20, 70, 76] if not sunlit else [26, 84, 88], dtype=np.float32)
    man_mid = np.array([36, 108, 110] if not sunlit else [46, 126, 124], dtype=np.float32)
    man_shal = np.array([64, 148, 142] if not sunlit else [78, 166, 156], dtype=np.float32)

    sea_abyss = np.array([12, 62, 98] if not sunlit else [16, 76, 116], dtype=np.float32)
    sea_deep = np.array([18, 92, 132] if not sunlit else [24, 108, 150], dtype=np.float32)
    sea_mid = np.array([38, 150, 178] if not sunlit else [48, 170, 196], dtype=np.float32)
    sea_shal = np.array([86, 204, 212] if not sunlit else [102, 220, 224], dtype=np.float32)

    w1 = np.clip(t_sea * 2.0, 0.0, 1.0)
    w1 = (w1 * w1 * (3.0 - 2.0 * w1))[:, :, None]
    w2 = np.clip((t_sea - 0.5) * 2.0, 0.0, 1.0)
    w2 = (w2 * w2 * (3.0 - 2.0 * w2))[:, :, None]

    c_abyss = (bog_abyss * (1.0 - w1) + man_abyss * w1) * (1.0 - w2) + sea_abyss * w2
    c_deep = (bog_deep * (1.0 - w1) + man_deep * w1) * (1.0 - w2) + sea_deep * w2
    c_mid = (bog_mid * (1.0 - w1) + man_mid * w1) * (1.0 - w2) + sea_mid * w2
    c_shal = (bog_shal * (1.0 - w1) + man_shal * w1) * (1.0 - w2) + sea_shal * w2

    # 1. TRUE CONTINUOUS MAINLAND BEACH COASTLINE (East & South-East: extends to x=1536 and y=1120)
    surf_y = 206.0 + 18.0 * np.sin((xx - 960.0) / 95.0) - 0.055 * np.maximum(0.0, xx - 960.0) + (n_fine - 0.5) * 5.0
    est_x = 1018.0 - 36.0 * np.sin((wy - 210.0) / 145.0) + np.maximum(0.0, wy - 520.0) * 0.22 + (n_med - 0.5) * 18.0
    beach_mask = (xx >= est_x) & (wy >= surf_y)
    head_dx = np.maximum(0.0, 1060.0 - xx)
    head_dy = np.maximum(0.0, 260.0 - wy)
    beach_mask &= ~((head_dx * head_dx + head_dy * head_dy) > (54.0 * 54.0)) | (xx >= 1060) | (wy >= 260)

    # 2. DENSE WESTERN SWAMP MARSH ARCHIPELAGO & PEAT BANKS (organic jagged silhouettes)
    peat_mask = np.zeros((h, w), dtype=bool)
    if y_offset == 0:
        taper_nw = np.clip((535.0 - xx) / 160.0, 0.0, 1.0)
        taper_nw = taper_nw * taper_nw * (3.0 - 2.0 * taper_nw)
        nw_y = (138.0 + 20.0 * np.sin(xx / 56.0) + (n_med - 0.5) * 22.0 + (n_tuft - 0.5) * 9.0) * taper_nw
        peat_mask |= wy < nw_y
        wb_x = 54.0 + 24.0 * np.sin(wy / 58.0) + (n_med - 0.5) * 18.0 + (n_tuft - 0.5) * 8.0
        peat_mask |= (xx < wb_x) & ((wy < 420) | (wy > 466))
        for hx, hy, rx, ry in SWAMP_HUMMOCKS:
            d_h = ((xx - hx) / float(rx)) ** 2 + ((wy - hy) / float(ry)) ** 2 + (n_med - 0.5) * 0.25 + (n_tuft - 0.5) * 0.12 + (n_fine - 0.5) * 0.06
            peat_mask |= d_h < 1.0
    else:
        wb_s = 68.0 + 26.0 * np.sin(wy / 54.0) + (n_med - 0.5) * 18.0 + (n_tuft - 0.5) * 8.0
        peat_mask |= xx < wb_s
        for hx, hy, rx, ry in [(168, 72, 82, 34), (376, 128, 74, 32), (218, 198, 88, 34), (512, 86, 58, 26), (492, 204, 66, 28)]:
            peat_mask |= (((xx - hx) / rx) ** 2 + ((yy - hy) / ry) ** 2 + (n_med - 0.5) * 0.25 + (n_tuft - 0.5) * 0.10) < 1.0
        for sx, sy, rx, ry in [(790, 96, 72, 24), (940, 174, 84, 28)]:
            beach_mask |= (((xx - sx) / rx) ** 2 + ((yy - sy) / ry) ** 2 + (n_med - 0.5) * 0.18) < 1.0

    # 3. TIDAL ROCK SANCTUARY & OFFSHORE SEA-STACK
    rock_mask = np.zeros((h, w), dtype=bool)
    if y_offset == 0:
        shrine_d = ((xx - 766.0) / 76.0) ** 2 + ((wy - 654.0) / 50.0) ** 2 + (n_tuft - 0.5) * 0.16 + (n_fine - 0.5) * 0.08
        rock_mask |= shrine_d < 1.0
        stack_d = ((xx - 1094.0) / 54.0) ** 2 + ((wy - 102.0) / 37.0) ** 2 + (n_tuft - 0.5) * 0.16 + (n_fine - 0.5) * 0.08
        rock_mask |= stack_d < 1.0
        for rx_c, ry_c, rrx, rry in [
            (1012, 224, 26, 15), (1296, 196, 28, 14), (1506, 184, 34, 17),
            (604, 60, 34, 16), (918, 66, 30, 15), (1356, 82, 28, 13),
        ]:
            rock_mask |= (((xx - rx_c) / rrx) ** 2 + ((wy - ry_c) / rry) ** 2 + (n_tuft - 0.5) * 0.18 + (n_fine - 0.5) * 0.08) < 1.0

    land_mask = beach_mask | peat_mask | rock_mask
    water_mask = ~land_mask

    # -----------------------------------------------------------------------
    # A. Bayer-Dithered 6-Layer Water Depth, Submerged Shoals & Caustic Glints
    # -----------------------------------------------------------------------
    wm_im = Image.fromarray((water_mask * 255).astype(np.uint8))
    b3 = np.asarray(ps.erode_mask(wm_im, 3)) > 0
    b8 = np.asarray(ps.erode_mask(wm_im, 8)) > 0
    b16 = np.asarray(ps.erode_mask(wm_im, 16)) > 0
    b28 = np.asarray(ps.erode_mask(wm_im, 28)) > 0

    # Smooth depth field + Bayer dithering between water layers (zero banded contour rings!)
    depth_f = (
        0.22 * b3.astype(np.float32)
        + 0.28 * b8.astype(np.float32)
        + 0.28 * b16.astype(np.float32)
        + 0.22 * b28.astype(np.float32)
        + (n_med - 0.5) * 0.24
        + (n_tuft - 0.5) * 0.10
    )
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[:] = c_mid

    shal_m = water_mask & ((depth_f + (bayer - 0.5) * 0.22) < 0.34)
    rgb[shal_m] = c_shal[shal_m]
    shelf_m = water_mask & ~b3 & ((n_fine + bayer * 0.5) > 0.52)
    rgb[shelf_m] = np.minimum(255.0, c_shal[shelf_m] * 1.14 + 10.0)

    deep_m = water_mask & ((depth_f + (bayer - 0.5) * 0.22) > 0.68)
    rgb[deep_m] = c_deep[deep_m]
    abyss_m = water_mask & b28 & (((n_coarse + (bayer - 0.5) * 0.20) < 0.44) | ((wy < 115) & ((n_med + bayer * 0.2) < 0.62)))
    rgb[abyss_m] = c_abyss[abyss_m]

    # Submerged lagoon sand-ripples & bog mud-shoals visible through translucent shallows
    shoal_wave = np.sin(wy * 0.28 + xx * 0.09 + n_med * 4.5)
    shoal = water_mask & b3 & ~b28 & (shoal_wave > 0.58) & (n_tuft > 0.46)
    rgb[shoal] = rgb[shoal] * 0.78 + c_shal[shoal] * 0.28

    # Sky reflection patches & crisp pixel sun-glints on water ripples
    wave_pat = np.sin(wy * 0.40 + xx * 0.08 + n_med * 5.2)
    sky_refl = water_mask & b8 & (n_coarse > 0.60) & (((wy + (xx // 4)) % 2) == 0)
    rgb[sky_refl] = np.minimum(255.0, rgb[sky_refl] * 1.07 + 6.0)
    shimmer = water_mask & b8 & (wave_pat > 0.80) & (n_fine > 0.58)
    rgb[shimmer] = np.minimum(255.0, rgb[shimmer] * 1.20 + 18.0)

    # Crashing North-Coast Surf Foam (offshore rolling swells are animated live in MrglmireFeature.qml!)
    if y_offset == 0:
        foam_shore = water_mask & ~b8 & (xx >= 985) & (wy < 252) & ((n_fine + bayer * 0.35) > 0.52)
        foam_lace = water_mask & ~b3 & (xx >= 985) & (wy < 250) & (n_fine > 0.28)
        foam_est = water_mask & ~b3 & (xx >= 960) & (wy >= 240) & (n_fine > 0.58)
        rgb[foam_shore | foam_est] = [166, 224, 234]
        rgb[foam_lace] = [228, 248, 252]

    # -----------------------------------------------------------------------
    # B. Multi-Octave Stepped Bog-Moss Turf + 7px 3/4 Vertical Mud-Root Cliffs!
    # -----------------------------------------------------------------------
    if np.any(peat_mask):
        # 5-tone hue-shifted bog moss & damp peat turf (zero concentric bullseye rings!)
        t0 = np.array([42, 54, 28] if not sunlit else [52, 66, 32], dtype=np.float32)
        t1 = np.array([56, 78, 36] if not sunlit else [68, 94, 42], dtype=np.float32)
        t2 = np.array([74, 104, 44] if not sunlit else [88, 122, 50], dtype=np.float32)
        t3 = np.array([96, 132, 54] if not sunlit else [112, 150, 62], dtype=np.float32)
        t4 = np.array([122, 160, 68] if not sunlit else [138, 178, 76], dtype=np.float32)
        damp_soil = np.array([62, 46, 32] if not sunlit else [74, 56, 38], dtype=np.float32)

        turf_val = n_med * 0.55 + n_tuft * 0.30 + n_fine * 0.15 + (bayer - 0.5) * 0.16
        # Directional NW 3/4 bevel on hummock crowns (brighter on NW rim, deeper near SE edge)
        nw_bevel = (~_shift_north(peat_mask, 3) | ~_shift_west(peat_mask, 3)) & peat_mask
        turf_val = np.where(nw_bevel, turf_val + 0.14, turf_val)

        rgb[peat_mask] = t1
        rgb[peat_mask & (turf_val < 0.34)] = t0
        rgb[peat_mask & (turf_val >= 0.46)] = t2
        rgb[peat_mask & (turf_val >= 0.60)] = t3
        rgb[peat_mask & (turf_val >= 0.75)] = t4
        # Organic exposed damp peat soil patches along worn centers
        soil_patch = peat_mask & (n_coarse < 0.36) & ((n_tuft + (bayer - 0.5) * 0.2) < 0.42)
        rgb[soil_patch] = damp_soil

        # 7px Vertical 3/4 South Mud-and-Tangled-Root Cliff Face dropping into water!
        # Where peat_mask sits immediately north of water_mask, project a sculpted 3/4 mudbank.
        cliff_h = 7
        peat_cliff_any = np.zeros((h, w), dtype=bool)
        striation = ((xx * 7 + (n_fine * 9.0).astype(np.int32)) % 6)
        east_shade = ~_shift_west(peat_mask, 4)  # darker on right/SE curvature
        for k in range(1, cliff_h + 1):
            row_k = _shift_north(peat_mask, k) & ~peat_mask & ~rock_mask & ~beach_mask
            if not np.any(row_k):
                continue
            peat_cliff_any |= row_k
            if k == 1:
                # Overhanging jagged moss lip casting shadow onto mud wall below
                lip_hi = row_k & ((xx + wy) % 3 != 0)
                rgb[row_k] = t0 * 0.82
                rgb[lip_hi] = t2
            elif k == 2:
                # Deep under-lip occlusion crease
                rgb[row_k] = [24, 18, 15]
            elif k < cliff_h:
                # Vertical fissured peat mudbank + gnarled root tendrils
                is_root = (striation == 0) & (k <= 5)
                is_fissure = (striation == 3)
                mud_c = np.where(east_shade[:, :, None], np.array([42, 30, 22]), np.array([56, 40, 28]))
                rgb[row_k] = mud_c[row_k]
                rgb[row_k & is_fissure] = [28, 20, 16]
                rgb[row_k & is_root] = [88, 66, 44]
            else:
                # Wet dark waterline mud base + occasional bog-water ripple glint
                rgb[row_k] = [22, 28, 18]
                glint_k = row_k & ((xx % 7) < 2) & (n_fine > 0.45)
                rgb[glint_k] = np.minimum(255.0, c_shal[glint_k] * 1.18 + 14.0)

        # Rippled vertical water reflection for 6px beneath every 3/4 swamp mudbank!
        for rk in range(cliff_h + 1, cliff_h + 7):
            refl_k = _shift_north(peat_mask, rk) & water_mask & ~peat_cliff_any
            scan = ((wy + (xx // 3)) % 2) == 0
            m_rk = refl_k & (scan if rk > cliff_h + 2 else np.ones_like(scan))
            fade = 0.68 + 0.04 * (rk - cliff_h)
            rgb[m_rk] = rgb[m_rk] * fade

    # -----------------------------------------------------------------------
    # C. Continuous Mainland Golden Beach, Directional 3D Sand Dunes & Grass Banks
    # -----------------------------------------------------------------------
    sand_mask = beach_mask.copy()
    if np.any(beach_mask):
        bm_im = Image.fromarray((beach_mask * 255).astype(np.uint8))
        b_in4 = np.asarray(ps.erode_mask(bm_im, 4)) > 0
        b_in10 = np.asarray(ps.erode_mask(bm_im, 10)) > 0
        b_in20 = np.asarray(ps.erode_mask(bm_im, 20)) > 0
        b_in40 = np.asarray(ps.erode_mask(bm_im, 40)) > 0

        wet_dark = np.array([148, 120, 78] if not sunlit else [160, 132, 86], dtype=np.float32)
        wet_sand = np.array([176, 148, 98] if not sunlit else [190, 160, 106], dtype=np.float32)
        mid_sand = np.array([208, 182, 128] if not sunlit else [222, 196, 138], dtype=np.float32)
        dry_sand = np.array([228, 204, 148] if not sunlit else [240, 218, 160], dtype=np.float32)
        hi_sand = np.array([244, 224, 172] if not sunlit else [252, 236, 186], dtype=np.float32)

        # Smooth Bayer-dithered shoreline wetness gradient (zero hard concentric sand rings!)
        shore_f = (
            0.25 * b_in4.astype(np.float32)
            + 0.35 * b_in10.astype(np.float32)
            + 0.40 * b_in20.astype(np.float32)
            + (n_tuft - 0.5) * 0.18
            + (bayer - 0.5) * 0.22
        )
        rgb[beach_mask] = wet_dark
        rgb[beach_mask & (shore_f >= 0.18)] = wet_sand
        rgb[beach_mask & (shore_f >= 0.48)] = mid_sand
        rgb[beach_mask & (shore_f >= 0.74)] = dry_sand

        # 3D Wind-Sculpted Sand-Dune Heightfield with directional NW Lambertian slope shading!
        dune_h = (
            0.55 * n_coarse
            + 0.30 * np.sin(wy * 0.085 + xx * 0.032 + n_med * 2.6) * 0.5
            + 0.15 * np.sin(wy * 0.22 - xx * 0.05 + n_tuft * 2.0) * 0.5
        )
        dh_dy = np.zeros_like(dune_h)
        dh_dx = np.zeros_like(dune_h)
        dh_dy[1:, :] = dune_h[1:, :] - dune_h[:-1, :]
        dh_dx[:, 1:] = dune_h[:, 1:] - dune_h[:, :-1]
        dune_lam = (-dh_dx * 11.0 - dh_dy * 15.0) + (n_fine - 0.5) * 0.14 + (bayer - 0.5) * 0.22

        dry_zone = beach_mask & b_in20
        rgb[dry_zone & (dune_lam > 0.15)] = hi_sand
        rgb[dry_zone & (dune_lam < -0.14)] = mid_sand

        # Raised 3/4 Vegetated Coastal Dune Terraces along far East & SE mainland!
        inland_dune = beach_mask & b_in40 & (
            (xx > 1442 + (n_med - 0.5) * 68.0 + (n_tuft - 0.5) * 20.0)
            | ((wy > 792 + (n_med - 0.5) * 44.0 + (n_tuft - 0.5) * 16.0) & (xx > 1188))
        )
        inland_dune &= ~((xx >= 1210) & (xx <= 1505) & (wy >= 456) & (wy <= 562))  # Bazaar clear
        inland_dune &= ~((xx >= 1300) & (xx <= 1495) & (wy >= 618) & (wy <= 742))  # Shipwreck clear

        dg0 = np.array([96, 118, 58] if not sunlit else [110, 134, 64], dtype=np.float32)
        dg1 = np.array([124, 150, 74] if not sunlit else [138, 166, 82], dtype=np.float32)
        dg2 = np.array([150, 176, 92] if not sunlit else [166, 192, 100], dtype=np.float32)
        dg3 = np.array([176, 200, 112] if not sunlit else [192, 214, 122], dtype=np.float32)

        dg_val = n_med * 0.5 + n_tuft * 0.35 + (bayer - 0.5) * 0.22
        rgb[inland_dune] = dg1
        rgb[inland_dune & (dg_val < 0.38)] = dg0
        rgb[inland_dune & (dg_val > 0.56)] = dg2
        rgb[inland_dune & (dg_val > 0.72)] = dg3
        # 4px 3/4 sandy-loam south terrace bank where raised grassy dunes step down onto dry sand!
        sand_mask &= ~inland_dune
        for dk in range(1, 5):
            d_bank = _shift_north(inland_dune, dk) & ~inland_dune & beach_mask
            sand_mask &= ~d_bank
            if dk == 1:
                rgb[d_bank] = dg0
            elif dk < 4:
                rgb[d_bank] = [166, 140, 94]
            else:
                rgb[d_bank] = [188, 162, 112]

        # Tiny coral-pink & nacre shell pebbles glinting in wet/mid sand
        speck = beach_mask & b_in4 & ~inland_dune & (n_fine > 0.90) & (((xx * 13 + wy * 7) % 19) == 0)
        rgb[speck] = [236, 152, 130]

    # -----------------------------------------------------------------------
    # D. Fractured Coral-Limestone Crowns + 10px Faceted 3/4 Rock Cliff Walls!
    # -----------------------------------------------------------------------
    if np.any(rock_mask):
        rk_dd = np.array([44, 50, 62], dtype=np.float32)
        rk_d = np.array([68, 76, 90], dtype=np.float32)
        rk_m = np.array([98, 108, 122], dtype=np.float32)
        rk_l = np.array([128, 138, 152], dtype=np.float32)
        rk_hl = np.array([158, 168, 180], dtype=np.float32)

        # Fractured limestone slab crown texture + stepped NW sunlit ridge + damp waterline rim
        rk_val = n_tuft * 0.52 + n_fine * 0.32 + n_med * 0.16 + (bayer - 0.5) * 0.20
        nw_rk = (~_shift_north(rock_mask, 2) | ~_shift_west(rock_mask, 2)) & rock_mask & ((n_fine + bayer * 0.4) > 0.45)
        rk_south = np.zeros_like(rock_mask)
        rk_south[:-3, :] = rock_mask[3:, :]
        rk_east = np.zeros_like(rock_mask)
        rk_east[:, :-3] = rock_mask[:, 3:]
        se_rk = (~rk_south | ~rk_east) & rock_mask
        cracks = rock_mask & ((np.abs((n_med - 0.5)) < 0.028) | (((xx + (wy // 5) * 5) % 11 == 0) & (n_fine < 0.40)))
        moss_rk = rock_mask & (n_coarse > 0.56) & (n_tuft > 0.54) & (wy < 210)
        rgb[rock_mask] = rk_m
        rgb[rock_mask & (rk_val < 0.42)] = rk_d
        rgb[rock_mask & (rk_val < 0.26)] = rk_dd
        rgb[rock_mask & (rk_val > 0.62)] = rk_l
        rgb[se_rk] = rk_d * 0.85
        rgb[nw_rk] = rk_hl * 0.92
        rgb[moss_rk] = [66, 98, 62]
        rgb[cracks] = rk_dd

        # Carved Coral-Stone Ritual Ring Pavement on Oracle Conch Sanctuary ((766, 654))!
        if y_offset == 0:
            r_shrine = np.hypot((xx - 766.0) / 1.15, (wy - 654.0) / 0.82)
            pave_ring = rock_mask & (r_shrine <= 46.0)
            ashlar_seam = pave_ring & ((np.abs(r_shrine - 44.0) < 1.2) | (np.abs(r_shrine - 28.0) < 1.1))
            rune_glow = pave_ring & (np.abs(r_shrine - 36.0) < 1.1) & (((xx + wy) % 4) != 0)
            rgb[pave_ring & ~cracks] = np.where(((xx // 8 + wy // 6) % 2 == 0)[:, :, None], [112, 122, 146], [98, 108, 134])[pave_ring & ~cracks]
            rgb[ashlar_seam] = [52, 58, 78]
            rgb[rune_glow] = [84, 232, 236]

        # 10px Vertical Faceted 3/4 Stratified Rock Cliff Face on every south rock edge!
        cliff_rk_h = 10
        rock_cliff_any = np.zeros((h, w), dtype=bool)
        facet_col = ((xx + (n_tuft * 6.0).astype(np.int32)) // 5) % 4
        east_rk = ~_shift_west(rock_mask, 5)
        for k in range(1, cliff_rk_h + 1):
            row_k = _shift_north(rock_mask, k) & ~rock_mask
            if not np.any(row_k):
                continue
            rock_cliff_any |= row_k
            sand_mask &= ~row_k
            if k == 1:
                rgb[row_k] = rk_dd
            elif k <= 8:
                strata = k in (4, 7)
                crevice = (facet_col == 0)
                lit_facet = (facet_col == 1) & ~east_rk
                rgb[row_k] = np.where(east_rk[:, :, None], rk_dd, rk_d)[row_k]
                rgb[row_k & lit_facet] = rk_m
                rgb[row_k & strata] = rk_dd * 0.85
                rgb[row_k & crevice] = [30, 34, 44]
            else:
                # Wet dark tidal barnacle band in water; warm shadowed sand-scree base on beach!
                in_sea = row_k & ~beach_mask
                on_sand = row_k & beach_mask
                rgb[in_sea] = [36, 44, 48]
                barn = in_sea & (((xx * 5 + k * 3) % 7) == 0)
                rgb[barn] = [196, 204, 192]
                rgb[on_sand] = [138, 118, 84] if k == 9 else [168, 144, 102]
                if k == cliff_rk_h:
                    foam_rk = in_sea & water_mask & ((n_fine + bayer * 0.4) > 0.44)
                    rgb[foam_rk] = [226, 248, 252]

        # Dark vertical sea reflection below 3/4 rock cliffs
        for rk in range(cliff_rk_h + 1, cliff_rk_h + 8):
            refl_rk = _shift_north(rock_mask, rk) & water_mask & ~rock_cliff_any
            scan = ((wy + (xx // 3)) % 2) == 0
            rgb[refl_rk & scan] *= 0.70

    sand_mask &= ~rock_mask
    alpha = np.full((h, w, 1), 255, dtype=np.uint8)
    im = Image.fromarray(np.concatenate([rgb.astype(np.uint8), alpha], axis=2), "RGBA")
    return im, water_mask, beach_mask, peat_mask, sand_mask


def _draw_3d_tidepool(im, cx, cy, rx, ry):
    """True 3/4 recessed rock-rimmed coastal tidepool: visible dark north inner rock wall,
    lit south stone lip, multi-depth turquoise crystal water, sea-star & caustic glints!"""
    px = im.load()
    w, h = im.size
    for yy in range(max(0, cy - ry - 4), min(h, cy + ry + 5)):
        for xx in range(max(0, cx - rx - 5), min(w, cx + rx + 6)):
            nx = (xx - cx) / float(rx)
            ny = (yy - cy) / float(ry)
            r = math.hypot(nx, ny)
            if 1.0 < r <= 1.20:
                # Outer weathered rock rim embedded in wet sand (NW lit, SE shaded)
                lit = (-nx * 0.6 - ny * 0.8) > 0
                px[xx, yy] = (164, 152, 124, 255) if lit else (106, 94, 74, 255)
            elif r <= 1.0:
                # Inside basin: top 4px reveals the vertical 3/4 north rock shelf wall!
                ny_wall = (yy - (cy - ry * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
                if ny_wall < 3.5:
                    fiss = ((xx * 3 + yy) % 6 == 0)
                    px[xx, yy] = (42, 48, 56, 255) if fiss else (68, 76, 84, 255)
                elif ny_wall < 5.0:
                    # Submerged wet rock ledge under crystal surface
                    px[xx, yy] = (34, 118, 134, 255)
                else:
                    # Multi-tone crystal pool floor + Bayer dithering
                    d_pool = 1.0 - r
                    bt = BAYER4[yy & 3, xx & 3]
                    if d_pool + (bt - 0.5) * 0.22 > 0.42:
                        px[xx, yy] = (46, 166, 184, 255)
                    else:
                        px[xx, yy] = (86, 208, 218, 255)
                    # Specular water-surface caustic glints
                    if ((xx + yy * 2) % 11 == 0) and r < 0.72:
                        px[xx, yy] = (224, 252, 254, 255)
    # Tiny coral-orange sea-star resting on the tidepool floor!
    sx, sy = cx - rx // 3, cy + 2
    for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (-1, 1), (1, 1)):
        if 0 <= sx + dx < w and 0 <= sy + dy < h:
            px[sx + dx, sy + dy] = (238, 108, 78, 255)


def _draw_3d_mud_spawning_pool(im, cx, cy, rx, ry):
    """True 3/4 sculpted raised clay spawning crater: lit NW earthen berm, SE berm shadow,
    dark vertical 3/4 north inner mud wall, swirling warm geothermal mud & glowing egg clutches!"""
    px = im.load()
    w, h = im.size
    for yy in range(max(0, cy - ry - 6), min(h, cy + ry + 8)):
        for xx in range(max(0, cx - rx - 7), min(w, cx + rx + 8)):
            nx = (xx - cx) / float(rx)
            ny = (yy - cy) / float(ry)
            r = math.hypot(nx, ny)
            if 1.18 < r <= 1.32 and ny > 0.1:
                # Soft ground contact shadow along south-east base of raised clay berm
                old = px[xx, yy]
                px[xx, yy] = (int(old[0] * 0.68), int(old[1] * 0.68), int(old[2] * 0.68), 255)
            elif 0.96 < r <= 1.18:
                # Sculpted 3D raised clay/peat berm (lit NW crest, mid flank, dark SE outer slope)
                lam = (-0.55 * nx - 0.72 * ny) + (1.0 - abs(r - 1.06) * 6.0) * 0.22 + (BAYER4[yy & 3, xx & 3] - 0.5) * 0.18
                if lam > 0.35:
                    px[xx, yy] = (132, 102, 68, 255)
                elif lam > -0.05:
                    px[xx, yy] = (98, 74, 48, 255)
                elif lam > -0.38:
                    px[xx, yy] = (72, 54, 36, 255)
                else:
                    px[xx, yy] = (48, 36, 24, 255)
            elif r <= 0.96:
                top_y = cy - ry * 0.96 * math.sqrt(max(0.0, 1.0 - min(1.0, (nx / 0.96) ** 2)))
                wall_d = yy - top_y
                if wall_d < 5.0:
                    # Visible 5px dark shaded vertical 3/4 north inner mud wall!
                    streak = ((xx * 5 + yy) % 5 == 0)
                    px[xx, yy] = (36, 26, 18, 255) if streak else (52, 38, 26, 255)
                else:
                    # Warm swirling glossy spawning mud with concentric convection ripples
                    swirl = math.sin(r * 11.0 + math.atan2(ny, nx) * 2.0) + (BAYER4[yy & 3, xx & 3] - 0.5) * 0.5
                    if swirl > 0.45:
                        px[xx, yy] = (126, 96, 62, 255)
                    elif swirl > -0.25:
                        px[xx, yy] = (104, 78, 50, 255)
                    else:
                        px[xx, yy] = (82, 60, 38, 255)

    # 3D shaded mud-bubbles & bioluminescent amphibian roe/egg clusters floating in warm mud!
    d = ImageDraw.Draw(im, "RGBA")
    for bx, by, br in ((cx - 15, cy - 1, 4), (cx + 12, cy + 4, 3), (cx + 1, cy - 4, 3)):
        d.ellipse([bx - br, by - br // 2, bx + br, by + br // 2 + 1], fill=(74, 54, 34, 255))
        d.ellipse([bx - br + 1, by - br // 2, bx + br - 1, by + br // 2], fill=(138, 106, 68, 255))
        px[bx - 1, by - 1] = (228, 206, 162, 255)
    for ex, ey in ((cx - 6, cy + 5), (cx - 3, cy + 6), (cx + 18, cy - 1), (cx + 20, cy)):
        px[ex, ey] = (158, 246, 132, 255)
        px[ex, ey + 1] = (74, 158, 78, 255)


def _draw_3d_beach_bonfire_amphitheater(im, bfx, bfy):
    """Sunken stone-ringed coastal bonfire hearth with 3D woodgrained driftwood benches & shadows."""
    d = ImageDraw.Draw(im, "RGBA")
    px = im.load()
    # Trampled warm sand amphitheater circle
    for yy in range(bfy - 24, bfy + 25):
        for xx in range(bfx - 38, bfx + 39):
            dist = math.hypot((xx - bfx) / 37.0, (yy - bfy) / 23.0)
            if dist <= 1.0:
                bt = BAYER4[yy & 3, xx & 3]
                if dist < 0.85 + (bt - 0.5) * 0.15:
                    px[xx, yy] = (198, 170, 118, 255)

    # 3D Sunken Stone Fire-Ring (individual shaded cobbles + glowing ember bed + crossed logs)
    for ang_i in range(16):
        ang = ang_i * (2.0 * math.pi / 16.0)
        sx = int(round(bfx + math.cos(ang) * 15.0))
        sy = int(round(bfy + math.sin(ang) * 9.5))
        d.ellipse([sx - 3, sy - 2, sx + 3, sy + 3], fill=(44, 42, 46, 255))
        d.ellipse([sx - 3, sy - 3, sx + 2, sy + 1], fill=(116, 112, 108, 255) if sy < bfy else (88, 84, 82, 255))
        px[sx - 1, sy - 2] = (158, 154, 146, 255)
    d.ellipse([bfx - 12, bfy - 7, bfx + 12, bfy + 7], fill=(48, 26, 22, 255))
    d.ellipse([bfx - 9, bfy - 5, bfx + 9, bfy + 5], fill=(218, 88, 36, 255))
    d.ellipse([bfx - 5, bfy - 3, bfx + 5, bfy + 3], fill=(255, 196, 76, 255))
    d.line([(bfx - 10, bfy + 3), (bfx + 10, bfy - 3)], fill=(68, 44, 30, 255), width=3)
    d.line([(bfx - 9, bfy - 4), (bfx + 9, bfy + 4)], fill=(86, 56, 38, 255), width=3)
    d.ellipse([bfx - 4, bfy - 2, bfx + 4, bfy + 2], fill=(255, 236, 138, 255))

    # 3D Woodgrained Driftwood Log Benches (north, south, and east) with support blocks & cast shadows!
    for bx0, by0, bx1, by1, horiz in [
        (bfx - 27, bfy - 26, bfx + 27, bfy - 20, True),
        (bfx - 27, bfy + 19, bfx + 27, bfy + 25, True),
        (bfx + 29, bfy - 13, bfx + 36, bfy + 13, False),
    ]:
        d.rectangle([bx0 + 2, by0 + 3, bx1 + 2, by1 + 4], fill=(18, 16, 14, 95))
        ups.draw_wood_box(px, bx0, by0, bx1, by1 - 2, ups.WOOD_OAK, seed=bx0 + by0, horizontal=horiz)
        ups.draw_wood_box(px, bx0, by1 - 1, bx1, by1, ups.WOOD_DARK, seed=bx0 + 9, horizontal=horiz)


def paint_wetland_and_coastal_details(im, water_mask, beach_mask, peat_mask, y_offset=0):
    """Fill swamp channels, estuary, and beach coastline with rich 3/4 organic detail:
    shaded lily-pads, mossy sunken logs, coral heads, fish-pen stakes, 3D recessed tidepools,
    stepped bog grass & organic 5-tone bushes!"""
    w, h = im.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    rng = random.Random(909 + y_offset)

    # 1. Textured Duckweed Mats & 3D Shaded Lily-Pad Clusters with Water Drop-Shadows (x < 650)
    for _ in range(44 if y_offset == 0 else 18):
        dx = rng.randint(44, 625)
        dy = rng.randint(24, h - 24)
        if water_mask[dy, dx]:
            for _ in range(rng.randint(6, 12)):
                px_d = dx + rng.randint(-13, 13)
                py_d = dy + rng.randint(-6, 6)
                if 0 <= px_d < w - 2 and 0 <= py_d < h - 1 and water_mask[py_d, px_d]:
                    c_dw = (104, 148, 56, 210) if ((px_d + py_d) % 2 == 0) else (68, 108, 42, 200)
                    d.rectangle([px_d, py_d, px_d + 1, py_d + 1], fill=c_dw)

    for _ in range(96 if y_offset == 0 else 36):
        lx = rng.randint(28, 630)
        ly = rng.randint(20, h - 20)
        if water_mask[ly, lx]:
            r = rng.choice((3, 4, 5, 6))
            d.ellipse([lx - r, ly - r // 2 + 1, lx + r, ly + r // 2 + 2], fill=(12, 22, 12, 175))
            d.ellipse([lx - r, ly - r // 2, lx + r, ly + r // 2 + 1], fill=(54, 96, 38, 250))
            d.ellipse([lx - r + 1, ly - r // 2, lx + r - 2, ly + r // 2], fill=(86, 134, 52, 255))
            # Notch + NW highlight + occasional water-lily blossom
            d.point((lx + r - 1, ly), fill=(18, 32, 18, 220))
            d.point((lx - r // 2, ly - 1), fill=(128, 176, 72, 255))
            if rng.random() < 0.28:
                d.rectangle([lx - 1, ly - 2, lx + 1, ly], fill=(238, 158, 186, 255))
                d.point((lx, ly - 2), fill=(255, 236, 242, 255))

    # 2. 3D Cylinder-Shaded Half-Submerged Mossy Bog Logs & Water Ripples
    if y_offset == 0:
        for lx, ly, lw in [(88, 286, 26), (344, 286, 24), (492, 404, 28), (192, 616, 24), (508, 654, 26)]:
            if water_mask[ly, lx]:
                d.rounded_rectangle([lx - 1, ly + 3, lx + lw + 1, ly + 8], radius=2, fill=(14, 24, 14, 170))
                d.line([(lx - 2, ly + 6), (lx + lw + 2, ly + 6)], fill=(144, 188, 142, 115))
                d.rounded_rectangle([lx, ly, lx + lw, ly + 5], radius=2, fill=(52, 38, 26, 255))
                d.line([(lx + 1, ly + 1), (lx + lw - 2, ly + 1)], fill=(96, 72, 48, 255))
                d.line([(lx + 4, ly), (lx + lw - 5, ly)], fill=(92, 136, 52, 255), width=2)
                d.point((lx + 6, ly), fill=(132, 176, 74, 255))

    # 3. Submerged Shaded Coral Heads, Fish Silhouettes & Estuary Weir Stakes (x >= 630)
    coral_ramps = [
        ((164, 62, 54, 185), (232, 108, 92, 205), (255, 178, 158, 215)),
        ((174, 116, 44, 185), (242, 176, 78, 205), (255, 226, 148, 215)),
        ((122, 66, 152, 175), (182, 112, 214, 195), (228, 176, 248, 210)),
        ((46, 154, 136, 185), (94, 224, 196, 205), (178, 252, 236, 215)),
    ]
    for _ in range(78 if y_offset == 0 else 88):
        cx = rng.randint(635 if y_offset == 0 else 540, w - 20)
        cy = rng.randint(18, h - 18)
        if water_mask[cy, cx]:
            cd, cm, cl = rng.choice(coral_ramps)
            r = rng.choice((3, 4, 5, 6))
            d.ellipse([cx - r, cy - r // 2 + 1, cx + r, cy + r // 2 + 1], fill=cd)
            d.ellipse([cx - r, cy - r // 2, cx + r - 1, cy + r // 2], fill=cm)
            d.point((cx - r // 2, cy - 1), fill=cl)

    for _ in range(22 if y_offset == 0 else 16):
        fx = rng.randint(580, w - 40)
        fy = rng.randint(28, h - 28)
        if water_mask[fy, fx]:
            d.ellipse([fx - 4, fy - 2, fx + 4, fy + 2], fill=(14, 56, 76, 120))
            d.polygon([(fx + 4, fy), (fx + 7, fy - 2), (fx + 7, fy + 2)], fill=(14, 56, 76, 120))

    if y_offset == 0:
        # Estuary Tidal Fish-Pen & Crab-Pot Corral (x: 684..742, y: 494..560) with 3D cylinder stakes & reflections!
        px0, py0, px1, py1 = 684, 494, 742, 560
        d.rectangle([px0, py0 - 2, px1, py1 - 2], outline=(168, 142, 98, 215), width=1)
        stake_pts = [(sx, sy) for sx in range(px0, px1 + 1, 8) for sy in (py0, py1)] + \
                    [(sx, sy) for sy in range(py0 + 8, py1, 8) for sx in (px0, px1)]
        for sx, sy in stake_pts:
            d.line([(sx, sy + 3), (sx, sy + 7)], fill=(14, 38, 42, 130))  # water reflection
            d.line([(sx - 2, sy + 3), (sx + 2, sy + 3)], fill=(168, 224, 222, 130))
            d.line([(sx - 1, sy - 5), (sx - 1, sy + 2)], fill=(176, 142, 98, 255))
            d.line([(sx, sy - 5), (sx, sy + 2)], fill=(128, 96, 62, 255))
            d.line([(sx + 1, sy - 5), (sx + 1, sy + 2)], fill=(64, 46, 30, 255))

        # 3D Woven Wicker Crab Pots & Bobbing Painted Cork Buoys
        for bx, by in [(702, 516), (724, 538), (522, 286), (578, 282), (852, 542), (918, 738)]:
            d.ellipse([bx - 6, by, bx + 6, by + 4], fill=(154, 216, 214, 120))
            d.ellipse([bx - 5, by - 3, bx + 5, by + 3], fill=(86, 60, 36, 245))
            d.ellipse([bx - 4, by - 3, bx + 3, by + 1], fill=(142, 104, 62, 255))
            d.ellipse([bx - 2, by - 5, bx + 2, by - 1], fill=(218, 72, 48, 255))
            d.point((bx - 1, by - 4), fill=(255, 198, 168, 255))

        # V-shaped 3D Wooden Eel-Weir Stakes (funneling toward Eel-Weir Deck)
        for i_w in range(7):
            for sgn in (-1, 1):
                wx_s = 552 + sgn * (10 + i_w * 6)
                wy_s = 372 + i_w * 5
                d.line([(wx_s, wy_s + 3), (wx_s, wy_s + 6)], fill=(16, 28, 18, 140))
                d.line([(wx_s - 1, wy_s - 5), (wx_s - 1, wy_s + 2)], fill=(144, 110, 72, 255))
                d.line([(wx_s, wy_s - 5), (wx_s, wy_s + 2)], fill=(96, 70, 44, 255))
                d.line([(wx_s + 1, wy_s - 5), (wx_s + 1, wy_s + 2)], fill=(48, 34, 22, 255))

        # Half-buried 3D sun-bleached driftwood logs & forged iron ship anchor on the beach
        for dx_l, dy_l, dlw in [(1152, 242, 24), (1326, 226, 28), (1186, 686, 26), (1474, 768, 24)]:
            d.rounded_rectangle([dx_l + 1, dy_l + 3, dx_l + dlw + 1, dy_l + 7], radius=2, fill=(138, 114, 76, 155))
            d.rounded_rectangle([dx_l, dy_l, dx_l + dlw, dy_l + 5], radius=2, fill=(118, 94, 66, 255))
            d.line([(dx_l + 1, dy_l + 1), (dx_l + dlw - 2, dy_l + 1)], fill=(176, 148, 108, 255))
            d.line([(dx_l + 2, dy_l), (dx_l + dlw - 4, dy_l)], fill=(210, 184, 142, 255))

        # Forged 3D Iron Ship Anchor & Heavy Chain Links beside Shipwreck
        d.line([(1277, 686), (1313, 690)], fill=(34, 36, 42, 180), width=2)
        for cx_c in range(1276, 1312, 4):
            cy_c = 684 + int((cx_c - 1276) * 0.11)
            d.ellipse([cx_c, cy_c, cx_c + 3, cy_c + 2], outline=(98, 106, 118, 255))
        d.line([(1272, 677), (1272, 693)], fill=(64, 70, 80, 255), width=3)
        d.line([(1271, 677), (1271, 692)], fill=(134, 144, 158, 255), width=1)
        d.arc([1264, 682, 1280, 696], 0, 180, fill=(84, 92, 104, 255), width=2)

        for sx, sy, col in [
            (1204, 636, (238, 104, 82, 255)), (1346, 398, (246, 232, 210, 255)),
            (1486, 554, (242, 136, 112, 255)), (1268, 368, (244, 224, 192, 255)),
            (1292, 606, (238, 112, 88, 255)), (1412, 238, (246, 232, 210, 255)),
            (1148, 412, (238, 108, 86, 255)), (1462, 818, (244, 224, 196, 255)),
        ]:
            d.rectangle([sx, sy + 1, sx + 3, sy + 3], fill=(148, 122, 82, 160))
            d.rectangle([sx - 1, sy - 1, sx + 2, sy + 2], fill=col)
            d.point((sx, sy - 1), fill=(255, 250, 240, 255))
    else:
        for tx, ty in [(684, 118), (882, 148), (998, 86)]:
            if water_mask[ty, tx]:
                d.rectangle([tx - 5, ty - 3, tx + 5, ty + 3], fill=(116, 80, 42, 235), outline=(44, 32, 22, 230))
                d.line([(tx - 4, ty - 2), (tx + 4, ty - 2)], fill=(172, 128, 76, 245))
                d.rectangle([tx - 3, ty - 1, tx + 3, ty + 1], fill=(255, 224, 92, 245))

    im.alpha_composite(ov)

    # 3D Recessed Coastal Tidepools on the Golden Mainland Beach!
    if y_offset == 0:
        _draw_3d_tidepool(im, 1164, 628, 30, 14)
        _draw_3d_tidepool(im, 1244, 240, 22, 10)

    # 4. Cattails, Bog Grass Blades, Sea-Oat Dune Clumps, Mossy Boulders & 5-Tone Organic Bushes!
    blade_cols = ((36, 62, 28), (66, 104, 42), (108, 148, 58))
    dune_blades = ((92, 114, 54), (132, 158, 76), (176, 198, 104))
    stone_pal = {
        "dd": (36, 40, 48), "d": (58, 64, 74), "b": (88, 96, 106),
        "m": (114, 122, 132), "l": (144, 154, 162), "hl": (178, 188, 194), "o": (24, 28, 34),
    }
    moss_pal = [(52, 88, 38), (82, 122, 50), (116, 158, 64)]
    bog_bush_ramp = [(24, 48, 26), (40, 76, 36), (64, 108, 46), (94, 142, 58), (128, 174, 76)]
    dune_bush_ramp = [(46, 72, 34), (72, 104, 46), (102, 138, 60), (136, 172, 78), (172, 204, 102)]
    gd = ImageDraw.Draw(im, "RGBA")

    # Grass tufts across swamp peat hummocks so crowns feel lush & organic
    peat_rng = random.Random(612 + y_offset)
    for _ in range(95 if y_offset == 0 else 28):
        gx = peat_rng.randint(18, 595)
        gy = peat_rng.randint(16, h - 16)
        if peat_mask[gy, gx]:
            ps._draw_grass_clump(gd, gx, gy, blade_cols, peat_rng)

    if y_offset == 0:
        cattail_pts = [
            (76, 234), (352, 232), (458, 198), (94, 378), (222, 368), (336, 366),
            (496, 356), (602, 344), (118, 608), (352, 584), (428, 588), (512, 504),
            (124, 684), (242, 694), (362, 688), (472, 696), (144, 798), (324, 796),
            (504, 784), (582, 256), (618, 524),
        ]
        for i_c, (cx_r, cy_r) in enumerate(cattail_pts):
            ps.draw_cattail_clump(gd, cx_r, cy_r, 5, blade_cols, (26, 38, 22), seed=710 + i_c)

        dune_rng = random.Random(845)
        for _ in range(48):
            gx = dune_rng.randint(1140, 1522)
            gy = dune_rng.randint(224, 848)
            if beach_mask[gy, gx] and not (1215 <= gx <= 1505 and 458 <= gy <= 545) and not (1304 <= gx <= 1490 and 620 <= gy <= 736):
                if gx > 1410 or gy > 755 or gy < 254 or dune_rng.random() < 0.28:
                    ps._draw_grass_clump(gd, gx, gy, dune_blades, dune_rng)

        # Volumetric 5-tone 3/4 Organic Bushes anchoring swamp hummocks & inland coastal dunes!
        bog_bushes = [
            (74, 192, True), (328, 178, False), (452, 176, True), (548, 192, False),
            (84, 348, False), (352, 358, True), (584, 502, False), (104, 616, True),
            (418, 584, False), (142, 704, False), (326, 704, True), (212, 804, False), (548, 786, True),
            # Lush upper-left forest understory shrubs
            (38, 108, True), (118, 118, False), (174, 108, True), (236, 118, False),
            (298, 108, True), (366, 98, False), (434, 96, True), (58, 146, False),
            (158, 134, False), (264, 132, True), (318, 128, False),
        ]
        for i_sh, (bx, by, ber) in enumerate(bog_bushes):
            ps.draw_organic_bush(im, bx, by, bog_bush_ramp, (20, 30, 20), (48, 72, 40), (14, 22, 16, 105),
                                 seed=1100 + i_sh, berries=ber)

        coastal_bushes = [
            (1344, 214, False), (1446, 218, True), (1508, 302, False), (1506, 434, True),
            (1506, 608, False), (1498, 818, True), (1358, 816, False), (1222, 812, False),
        ]
        for i_cb, (bx, by, ber) in enumerate(coastal_bushes):
            ps.draw_organic_bush(im, bx, by, dune_bush_ramp, (32, 44, 24), (72, 96, 48), (64, 52, 32, 95),
                                 seed=1250 + i_cb, berries=ber)

        boulder_pts = [
            (74, 162, 6, True), (464, 174, 5, False), (518, 368, 6, False), (382, 594, 5, False),
            (700, 634, 5, False), (832, 638, 5, False), (1014, 226, 7, False), (1296, 198, 6, False),
            (1126, 632, 6, False), (1048, 124, 5, False), (1492, 212, 7, False), (1476, 804, 6, False),
        ]
        for i_b, (bx, by, br, in_w) in enumerate(boulder_pts):
            ps.draw_mossy_boulder(im, bx, by, br, stone_pal, moss_pal, blade_cols, (24, 34, 20),
                                  seed=760 + i_b, in_water=in_w, water_col=(28, 52, 48))

    im.putalpha(255)


def draw_boardwalk_network(ground, water_mask):
    """Paint true 3/4-perspective elevated wooden plank boardwalks & stilted work-decks:
    - Cross-braced 3D cylinder-shaded timber pilings with moss/barnacle collars & water reflections
    - 4px dark vertical 3/4 south timber fascia beams underneath every horizontal span & deck
    - Woodgrained planks with warm wood-tinted seams (zero black sticker outlines!) & iron nails
    - Low 3/4 post-and-rope bridge railings along north edges of major water crossings!
    """
    w, h = ground.size

    # 1. Soft translucent water/sand cast drop-shadows beneath all decks & buildings
    sh_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_layer, "RGBA")
    for x0, y0, x1, y1, orient in BOARDWALK_SEGMENTS:
        fascia_extra = 3 if orient == "h" else 1
        sd.rectangle([x0 + 3, y0 + 5, x1 + 4, y1 + 6 + fascia_extra], fill=(8, 16, 20, 112))
    for spec in HUT_SPECS:
        if spec["style"] != "shipwreck":
            sd.rounded_rectangle([spec["x"] + 4, spec["y"] + 6, spec["x"] + spec["w"] + 4, spec["y"] + spec["h"] + 8],
                                 radius=6, fill=(8, 16, 20, 120))
    ground.alpha_composite(sh_layer)

    d = ImageDraw.Draw(ground, "RGBA")

    # 2. 3D Cylinder-Shaded Stilt Pilings + Cross-Braces + Rippled Water Reflections!
    def draw_piling(px, py, tall=11):
        if not (2 <= px < w - 2 and 0 <= min(h - 1, py + tall + 5) < h):
            return
        in_w = bool(water_mask[min(h - 1, py + 6), px])
        if not in_w and px < 1020:
            return
        # Short pilings on beach sand under stilted piers, full pilings + water reflections over water
        ph = tall if in_w else 5
        p_mid = (66, 48, 32) if px < 590 else ((94, 68, 46) if px < 920 else (138, 114, 84))
        p_lit = lerp_col(p_mid, (242, 224, 192), 0.32)
        p_dk = lerp_col(p_mid, (20, 14, 12), 0.48)
        p_out = lerp_col(p_mid, (16, 12, 10), 0.65)

        # Cylinder-shaded vertical timber column (lit left, mid center, dark right, warm outline)
        d.line([(px - 2, py), (px - 2, py + ph)], fill=rgba(p_out))
        d.line([(px - 1, py), (px - 1, py + ph)], fill=rgba(p_lit))
        d.line([(px, py), (px, py + ph)], fill=rgba(p_mid))
        d.line([(px + 1, py), (px + 1, py + ph)], fill=rgba(p_dk))
        d.line([(px + 2, py), (px + 2, py + ph)], fill=rgba(p_out))

        if in_w:
            # Wet tidal algae/barnacle band + water ripple + 6px rippled vertical reflection!
            d.rectangle([px - 2, py + ph - 3, px + 2, py + ph], fill=(26, 36, 26, 248))
            if px < 640:
                d.point((px - 1, py + ph - 3), fill=(98, 148, 56, 255))
                d.point((px, py + ph - 2), fill=(72, 116, 44, 255))
            else:
                d.point((px - 1, py + ph - 3), fill=(214, 226, 214, 255))
                d.point((px + 1, py + ph - 2), fill=(184, 198, 188, 255))
            d.line([(px - 4, py + ph + 1), (px + 4, py + ph + 1)], fill=(188, 234, 234, 138))
            for ry_r in range(1, 7):
                if py + ph + 1 + ry_r < h and (ry_r % 2 == 1):
                    d.line([(px - 1, py + ph + 1 + ry_r), (px + 1, py + ph + 1 + ry_r)], fill=(12, 22, 24, 125))

    for x0, y0, x1, y1, orient in BOARDWALK_SEGMENTS:
        if orient == "h":
            step = 20 if (y1 - y0) >= 36 else 22
            pts_x = list(range(x0 + 7, x1 - 3, step))
            for i_p, px in enumerate(pts_x):
                draw_piling(px, y1 + 1, tall=11 if (y1 - y0) >= 36 else 10)
                # Diagonal 3/4 timber X-bracing under wide stilted work-decks!
                if (y1 - y0) >= 36 and i_p + 1 < len(pts_x) and water_mask[min(h - 1, y1 + 7), px]:
                    nx_p = pts_x[i_p + 1]
                    d.line([(px + 1, y1 + 2), (nx_p - 1, y1 + 8)], fill=(54, 38, 26, 235), width=1)
                    d.line([(px + 1, y1 + 8), (nx_p - 1, y1 + 2)], fill=(76, 54, 36, 235), width=1)
        else:
            for py in range(y0 + 10, y1 - 4, 22):
                draw_piling(x0 + 2, py, tall=9)
                draw_piling(x1 - 2, py, tall=9)
            draw_piling(x0 + 3, y1, tall=9)
            draw_piling(x1 - 3, y1, tall=9)

    for spec in HUT_SPECS:
        if spec["style"] != "shipwreck":
            for sx in (spec["x"] + 9, spec["x"] + spec["w"] // 2, spec["x"] + spec["w"] - 10):
                draw_piling(sx, spec["y"] + spec["h"] - 2, tall=11)

    # 3. 4px Vertical 3/4 South Timber Fascia / Stringer Beams + Woodgrained Plank Decks!
    for idx, (x0, y0, x1, y1, orient) in enumerate(BOARDWALK_SEGMENTS):
        rnd = random.Random(1000 + idx * 37)
        cx_mid = (x0 + x1) * 0.5
        t_zone_seg = max(0.0, min(1.0, (cx_mid - 520.0) / 480.0))
        fascia_base = lerp_col((54, 38, 26), (112, 88, 62), t_zone_seg)
        fascia_dk = lerp_col(fascia_base, (18, 12, 10), 0.48)
        fascia_seams = lerp_col(fascia_base, (14, 10, 8), 0.66)

        if orient == "h":
            # 3/4 South Vertical Timber Stringer Fascia visible below the plank overhang!
            d.rectangle([x0 + 1, y1, x1 - 1, y1 + 3], fill=rgba(fascia_base))
            d.line([(x0 + 1, y1 + 1), (x1 - 1, y1 + 1)], fill=rgba(fascia_dk))
            d.line([(x0 + 1, y1 + 3), (x1 - 1, y1 + 3)], fill=rgba(fascia_seams))
            # Support joists visible through plank gaps
            d.rectangle([x0, y0 + 3, x1, y0 + 5], fill=rgba(fascia_dk))
            d.rectangle([x0, y1 - 5, x1, y1 - 3], fill=rgba(fascia_dk))

            x = x0
            p_i = 0
            while x < x1:
                pw = 5 if (p_i % 3 == 0) else 4
                gap = 2 if (x < 560 and (y1 - y0 < 34) and (p_i % 9 == 4)) else 1
                rx1 = min(x1, x + pw - gap)
                if rx1 > x:
                    t_zone = max(0.0, min(1.0, (x - 520.0) / 480.0))
                    bog_c = rnd.choice([(84, 62, 42), (96, 72, 48), (74, 54, 36)])
                    man_c = rnd.choice([(116, 86, 58), (128, 96, 64), (104, 76, 50)])
                    bch_c = rnd.choice([(174, 148, 110), (188, 162, 122), (160, 134, 100)])
                    base_c = lerp_col(bog_c, man_c, min(1.0, t_zone * 2.0)) if t_zone < 0.5 else lerp_col(man_c, bch_c, (t_zone - 0.5) * 2.0)
                    hi_c = lerp_col(base_c, (248, 236, 208), 0.28)
                    grain_c = lerp_col(base_c, (38, 26, 18), 0.22)
                    seam_c = lerp_col(base_c, (32, 22, 16), 0.54)
                    lip_dk = lerp_col(base_c, (22, 16, 12), 0.42)

                    jt_top = rnd.choice((-1, 0, 0, 1)) if (x < 920 and y1 - y0 < 34) else 0
                    jt_bot = rnd.choice((-1, 0, 0, 1)) if (x < 920 and y1 - y0 < 34) else 0
                    py0, py1 = y0 + jt_top, y1 + jt_bot

                    # Plank top face + 1px 3/4 plank end-grain thickness at py1!
                    d.rectangle([x, py0, rx1, py1], fill=rgba(base_c), outline=rgba(seam_c))
                    d.line([(x + 1, py0 + 1), (rx1 - 1, py0 + 1)], fill=rgba(hi_c))
                    d.line([(x + 1, py0), (x + 1, py1 - 1)], fill=rgba(lerp_col(base_c, hi_c, 0.45)))
                    # Subtle vertical woodgrain streak along plank
                    gy0 = py0 + rnd.randint(3, 6)
                    gy1 = max(gy0 + 2, py1 - rnd.randint(3, 6))
                    if gy1 > gy0 and rx1 - x >= 2:
                        d.line([(x + 2, gy0), (x + 2, gy1)], fill=rgba(grain_c))
                    # 3/4 front bevel thickness of individual plank overhanging stringer beam
                    d.line([(x, py1), (rx1, py1)], fill=rgba(lip_dk))
                    # Iron/bronze nail heads
                    d.point((x + 1, py0 + 3), fill=rgba(seam_c))
                    d.point((x + 1, py1 - 3), fill=rgba(seam_c))
                    if x < 560 and rnd.random() < 0.24:
                        d.rectangle([x + 1, py0 + 1, min(rx1, x + 2), py0 + 2], fill=(96, 140, 54, 255))
                x += pw
                p_i += 1
        else:
            # Vertical boardwalks: horizontal cross-planks + 3px south end-fascia
            d.rectangle([x0 + 3, y0, x0 + 5, y1], fill=rgba(fascia_dk))
            d.rectangle([x1 - 5, y0, x1 - 3, y1], fill=rgba(fascia_dk))
            d.rectangle([x0 + 1, y1, x1 - 1, y1 + 2], fill=rgba(fascia_dk))
            y = y0
            p_i = 0
            while y < y1:
                ph = 5 if (p_i % 3 == 0) else 4
                gap = 2 if (cx_mid < 560 and (p_i % 8 == 3)) else 1
                ry1 = min(y1, y + ph - gap)
                if ry1 > y:
                    bog_c = rnd.choice([(84, 62, 42), (96, 72, 48), (74, 54, 36)])
                    man_c = rnd.choice([(116, 86, 58), (128, 96, 64), (104, 76, 50)])
                    bch_c = rnd.choice([(174, 148, 110), (188, 162, 122), (160, 134, 100)])
                    base_c = lerp_col(bog_c, man_c, min(1.0, t_zone_seg * 2.0)) if t_zone_seg < 0.5 else lerp_col(man_c, bch_c, (t_zone_seg - 0.5) * 2.0)
                    hi_c = lerp_col(base_c, (248, 236, 208), 0.28)
                    grain_c = lerp_col(base_c, (38, 26, 18), 0.22)
                    seam_c = lerp_col(base_c, (32, 22, 16), 0.54)
                    jt_l = rnd.choice((-1, 0, 0, 1)) if cx_mid < 920 else 0
                    jt_r = rnd.choice((-1, 0, 0, 1)) if cx_mid < 920 else 0
                    px0, px1 = x0 + jt_l, x1 + jt_r

                    d.rectangle([px0, y, px1, ry1], fill=rgba(base_c), outline=rgba(seam_c))
                    d.line([(px0 + 1, y + 1), (px1 - 1, y + 1)], fill=rgba(hi_c))
                    if ry1 - y >= 3:
                        gx0 = px0 + rnd.randint(3, 6)
                        d.line([(gx0, y + 2), (min(px1 - 2, gx0 + 7), y + 2)], fill=rgba(grain_c))
                    d.point((px0 + 3, y + 1), fill=rgba(seam_c))
                    d.point((px1 - 3, y + 1), fill=rgba(seam_c))
                    if cx_mid < 560 and rnd.random() < 0.22:
                        d.rectangle([px0 + 1, y + 1, px0 + 2, min(ry1, y + 2)], fill=(96, 140, 54, 255))
                y += ph
                p_i += 1

    # 4. Low 3/4 Post-and-Rope Bridge Railings along North Edges of Major Water Spans!
    for rx0, rx1, ry_rail in [
        (816, 1052, 646),   # Shrine-to-Coast East Estuary Bridge
        (658, 750, 168),    # North Mangrove Bridge (west half)
        (780, 868, 168),    # North Mangrove Bridge (east half)
        (476, 628, 430),    # Main Spine across west-central swamp channel
        (896, 970, 430),    # Main Spine across east estuary channel
    ]:
        posts_x = list(range(rx0, rx1 + 1, 22))
        for i_r in range(len(posts_x) - 1):
            p_a, p_b = posts_x[i_r], posts_x[i_r + 1]
            pm = (p_a + p_b) // 2
            d.line([(p_a, ry_rail - 5), (pm, ry_rail - 3), (p_b, ry_rail - 5)], fill=(148, 122, 82, 245), width=2)
            d.line([(p_a, ry_rail - 6), (pm, ry_rail - 4), (p_b, ry_rail - 6)], fill=(214, 190, 142, 255), width=1)
        for px_r in posts_x:
            d.rectangle([px_r - 1, ry_rail - 8, px_r + 1, ry_rail + 1], fill=(116, 86, 56, 255), outline=(42, 30, 20, 255))
            d.line([(px_r - 1, ry_rail - 8), (px_r - 1, ry_rail)], fill=(172, 138, 96, 255))

    # 5. Sagging 3/4 Rope-and-Plank Suspension Bridge across the Surf to Sea-Stack Lookout (y: 134..234)
    for py in range(136, 234, 6):
        sag_x = int(round(1.5 * math.sin((py - 136) / 98.0 * math.pi)))
        d.rectangle([1084 + sag_x + 2, py + 3, 1102 + sag_x + 2, py + 7], fill=(10, 24, 32, 110))
        d.rectangle([1084 + sag_x, py, 1102 + sag_x, py + 4], fill=(176, 148, 108, 255), outline=(64, 46, 30, 255))
        d.line([(1085 + sag_x, py + 1), (1101 + sag_x, py + 1)], fill=(218, 194, 152, 255))
    # Dual catenary side handrail ropes + anchor bollards
    for rx_s in (1083, 1103):
        d.line([(rx_s, 126), (rx_s + 2, 182), (rx_s, 230)], fill=(138, 108, 66, 255), width=2)
        d.line([(rx_s, 125), (rx_s + 2, 181), (rx_s, 229)], fill=(218, 190, 134, 255), width=1)
    for ax, ay in [(1082, 130), (1103, 130), (1082, 232), (1103, 232)]:
        d.rectangle([ax - 2, ay - 6, ax + 2, ay + 3], fill=(116, 86, 54, 255), outline=(38, 26, 18, 255))
        d.line([(ax - 1, ay - 5), (ax - 1, ay + 2)], fill=(168, 134, 92, 255))

    # Draped woven kelp/hemp fishing nets hanging off south fascia beams
    for nx, ny in [(352, 456), (532, 456), (892, 456), (1032, 582), (1088, 810)]:
        for dx_n in range(0, 18, 3):
            d.line([(nx + dx_n, ny), (nx + dx_n + 2, ny + 6)], fill=(192, 178, 136, 235))
            d.line([(nx + dx_n + 2, ny), (nx + dx_n, ny + 6)], fill=(154, 140, 102, 225))


def make_cargo_cluster(kind="barrel_crates_mix", coastal=True):
    """Real 16-bit CraftPix barrel/crate/sack clusters harmonized for swamp or coastal decks!"""
    im = ca.get_dungeon_object(kind, trim=True)
    if coastal:
        im = ca.tint_image(im, r_mul=1.05, g_mul=1.02, b_mul=0.95, sat=0.92, bright=1.05)
    else:
        im = ca.tint_image(im, r_mul=0.92, g_mul=0.98, b_mul=0.88, sat=0.88, bright=0.92)
    return im


def build_world(theme_name="glade", suffix=""):
    sunlit = (theme_name == "sunlit")
    ground, water_mask, beach_mask, peat_mask, sand_mask = paint_continuous_water_and_coast(WORLD_W, WORLD_H, sunlit=sunlit, y_offset=0)
    roofs = Image.new("RGBA", (WORLD_W, WORLD_H), (0, 0, 0, 0))
    canopy = Image.new("RGBA", (WORLD_W, WORLD_H), (0, 0, 0, 0))
    depth = DepthBank(WORLD_W, WORLD_H)

    paint_wetland_and_coastal_details(ground, water_mask, beach_mask, peat_mask, y_offset=0)
    d = ImageDraw.Draw(ground, "RGBA")

    # 3D Sculpted Mud Spawning Pools + 3/4 Woven-Wattle Nursery Palisade (NW mound)
    for mx, my, rx, ry in [(152, 194, 42, 22), (272, 194, 42, 22)]:
        _draw_3d_mud_spawning_pool(ground, mx, my, rx, ry)
    for px_n in range(104, 326, 9):
        d.rectangle([px_n + 1, 162, px_n + 4, 167], fill=(22, 28, 18, 95))
        d.line([(px_n, 154), (px_n, 165)], fill=(156, 124, 82, 255))
        d.line([(px_n + 1, 154), (px_n + 1, 165)], fill=(108, 80, 50, 255))
        d.line([(px_n + 2, 155), (px_n + 2, 165)], fill=(54, 38, 24, 255))
    for wy_w, wc in ((157, (168, 138, 90, 255)), (158, (112, 86, 54, 255)), (161, (158, 128, 82, 255)), (162, (98, 74, 46, 255))):
        d.line([(104, wy_w), (324, wy_w)], fill=wc)

    # Elevated 3/4 wooden boardwalks, stilted work-decks & suspension bridge
    draw_boardwalk_network(ground, water_mask)

    # 3D Sunken Stone Beach Bonfire Amphitheater (1418, 384)
    _draw_3d_beach_bonfire_amphitheater(ground, 1418, 384)

    # Offshore Sea-Stack Watchtower (replaces old flat brazier dot & 4 bare stakes!)
    # Placed at (1048, 18), 92x96 px -> stone plinth sits squarely on rock slab (y: 80..108)
    # with beacon brazier aligned at (1094, 52) and Salty-Fin's lookout post right in front (1094, 116).
    # Note: stamped after place_world_prop is defined below.

    # Stamp all 14 True 3/4 Finfolk Dwellings & Volumetric Bayer-Dithered Roofs!
    for spec in HUT_SPECS:
        b_im, rf_im, (rox, roy) = mac.build_hut_interior_and_roof(spec)
        paste_shadow(ground, b_im, spec["x"], spec["y"], dx=3, dy=4, alpha=105)
        dx = spec["door_x"]
        depth.add_building_walls(b_im, spec["x"], spec["y"], door_ranges=[(dx - 12, dx + 12)], back_h=19, front_h=10)
        _comp(roofs, rf_im, spec["x"] + rox, spec["y"] + roy)
        depth.add_sprite(rf_im, spec["x"] + rox, spec["y"] + roy, base_y=spec["y"] + spec["h"] - 1, channel="roof", snow=True)

    def place_world_prop(spr, x, y, base_y=None, to_canopy=False, snow=False, shadow=True):
        if shadow:
            paste_shadow(ground, spr, x, y, dx=2, dy=3, alpha=88)
        else:
            _comp(ground, spr, x, y)
        if to_canopy:
            _comp(canopy, spr, x, y)
        by = (y + spr.height - 2) if base_y is None else base_y
        depth.add_sprite(spr, x, y, base_y=by, channel="world", snow=snow)

    # --- Open-Air Stilted Workshops, Pavilions, Markets & 16-Bit Village Constructs ---
    # 0. Offshore Sea-Stack Watchtower (x: 1048..1140, y: 18..114, plinth base_y=106)
    place_world_prop(mac.make_seastack_watchtower(), 1048, 18, base_y=106, snow=True, shadow=False)

    # 1. Swamp Cauldron Alchemy Deck (x: 96..202, y: 314..386)
    place_world_prop(mac.make_herb_potion_shelf(), 102, 300, base_y=326, shadow=False)
    place_world_prop(mac.make_swamp_alchemy_cauldron(), 153, 322, base_y=356, shadow=False)
    place_world_prop(make_cargo_cluster("barrel_crate_sack", coastal=False), 102, 352, base_y=380)

    # 2. Plankwright Timber Yard (x: 244..342, y: 324..388)
    place_world_prop(mac.make_plankwright_bench(), 248, 328, base_y=354, shadow=False)
    place_world_prop(make_cargo_cluster("crates_stack3", coastal=False), 308, 346, base_y=380)

    # 3. Eel-Weir Fishing Deck & Offshore North Reef-Harpoon Outpost
    place_world_prop(mac.make_fish_drying_rack(), 510, 284, base_y=316, shadow=False)
    place_world_prop(make_cargo_cluster("barrel_crates_mix", coastal=False), 566, 324, base_y=354)
    place_world_prop(mac.make_tribal_totem_pole("beach"), 736, 50, base_y=88, shadow=False)
    place_world_prop(make_cargo_cluster("sacks_cluster_a", coastal=True), 764, 74, base_y=96)

    # 4. Great Mrgl Longhouse Compound: 3D Shell-Gong + Twin Tribal Totems + Tribute Cargo
    place_world_prop(mac.make_shell_gong(), 658, 392, base_y=428, shadow=False)
    place_world_prop(mac.make_tribal_totem_pole("bog"), 668, 312, base_y=350, shadow=False)
    place_world_prop(mac.make_tribal_totem_pole("beach"), 846, 312, base_y=350, shadow=False)
    place_world_prop(make_cargo_cluster("barrel_crates_mix", coastal=True), 846, 380, base_y=410)

    # 5. Oracle Conch Sanctuary + Tribal Totems
    place_world_prop(mac.make_oracle_conch_monument(), 740, 620, base_y=668, shadow=False)
    place_world_prop(mac.make_tribal_totem_pole("bog"), 334, 486, base_y=524, shadow=False)
    place_world_prop(mac.make_tribal_totem_pole("beach"), 1364, 342, base_y=380, shadow=False)

    # 6. Open-Air Coastal Net-Loft Pavilion (x: 1182, y: 320)
    place_world_prop(mac.make_net_loft_pavilion(), 1182, 320, base_y=376, shadow=False)

    # 7. Upper Beach Fish-Curing Yard: 3 Drying Racks + Brick Smokehouse Kiln + Salt Cargo
    place_world_prop(mac.make_fish_drying_rack(), 1292, 252, base_y=284, shadow=False)
    place_world_prop(mac.make_fish_drying_rack(), 1358, 252, base_y=284, shadow=False)
    place_world_prop(mac.make_fish_drying_rack(), 1292, 294, base_y=326, shadow=False)
    place_world_prop(mac.make_smokehouse_kiln(), 1432, 254, base_y=288)
    place_world_prop(make_cargo_cluster("barrel_crate_sack", coastal=True), 1474, 260, base_y=288)

    # 8. Bustling 4-Stall Clam & Salvage Bazaar along the Beach Timber Promenade!
    place_world_prop(mac.make_clam_market_stall((224, 96, 72), seed=11), 1256, 464, base_y=506, shadow=False)
    place_world_prop(mac.make_clam_market_stall((58, 168, 162), seed=22), 1320, 464, base_y=506, shadow=False)
    place_world_prop(mac.make_clam_market_stall((236, 174, 64), seed=33), 1384, 464, base_y=506, shadow=False)
    place_world_prop(mac.make_clam_market_stall((164, 92, 182), seed=44), 1448, 464, base_y=506, shadow=False)
    place_world_prop(make_cargo_cluster("barrel_crates_mix", coastal=True), 1262, 530, base_y=560)
    place_world_prop(make_cargo_cluster("sacks_cluster_a", coastal=True), 1446, 534, base_y=558)

    # 9. Outrigger Canoe Carving Slipway & Shipwreck Driftwood Galley Bar!
    place_world_prop(mac.make_canoe_slipway_craft(), 1092, 674, base_y=702, shadow=False)
    place_world_prop(mac.make_shipwreck_galley_bar(), 1214, 692, base_y=730, shadow=False)
    place_world_prop(make_cargo_cluster("crates_stack3", coastal=True), 1168, 526, base_y=560)

    # 9b. Rich Street-Corner Activity Stations & Lived-In Micro-Clutter Around Every Corner!
    # Outdoor Chowder Kettle Firepots & Plaza Benches
    place_world_prop(mac.make_chowder_firepot(), 806, 404, base_y=430, shadow=False)
    place_world_prop(mac.make_driftwood_bench(), 704, 408, base_y=421, shadow=False)
    place_world_prop(mac.make_chowder_firepot(), 338, 528, base_y=554, shadow=False)
    place_world_prop(mac.make_driftwood_bench(), 1316, 528, base_y=541, shadow=False)
    place_world_prop(mac.make_driftwood_bench(), 1408, 528, base_y=541, shadow=False)
    place_world_prop(mac.make_driftwood_bench(), 206, 698, base_y=711, shadow=False)

    # Reef-Harpoon & Coral-Trident Weapon Racks
    place_world_prop(mac.make_harpoon_weapon_rack(), 1036, 524, base_y=548, shadow=False)
    place_world_prop(mac.make_harpoon_weapon_rack(), 678, 380, base_y=404, shadow=False)
    place_world_prop(mac.make_harpoon_weapon_rack(), 508, 326, base_y=350, shadow=False)

    # Outdoor Pearl & Shell Sorting Worktables
    place_world_prop(mac.make_pearl_sorting_table(), 1030, 358, base_y=373, shadow=False)
    place_world_prop(mac.make_pearl_sorting_table(), 664, 766, base_y=781, shadow=False)
    place_world_prop(mac.make_pearl_sorting_table(), 1188, 474, base_y=489, shadow=False)

    # Stacked Cypress Timber & Plank Piles at Carpentry, Slipway & Hut Yards
    place_world_prop(mac.make_stacked_timber_pile(), 248, 360, base_y=378, shadow=False)
    place_world_prop(mac.make_stacked_timber_pile(), 474, 348, base_y=366, shadow=False)
    place_world_prop(mac.make_stacked_timber_pile(), 1152, 682, base_y=700, shadow=False)
    place_world_prop(mac.make_stacked_timber_pile(), 1244, 282, base_y=300, shadow=False)

    # Overflowing Wicker Fish & Clam Baskets at Hut Porches, Docks, Weir & Bazaar Corners
    for i_bk, (bkx, bky) in enumerate([
        (164, 526), (300, 526), (570, 526), (662, 662),
        (938, 762), (1154, 368), (918, 534), (1354, 294), (1492, 498),
    ]):
        place_world_prop(mac.make_wicker_fish_baskets(seed=40 + i_bk), bkx, bky, base_y=bky + 18, shadow=False)

    # Corner Barrels, Sacks & Salvage Cargo along Boardwalk Hubs & Coast
    place_world_prop(make_cargo_cluster("barrel", coastal=False), 358, 412, base_y=434)
    place_world_prop(make_cargo_cluster("sacks_cluster_a", coastal=False), 482, 412, base_y=434)
    place_world_prop(make_cargo_cluster("barrel_crate_sack", coastal=True), 908, 408, base_y=436)
    place_world_prop(make_cargo_cluster("barrel", coastal=True), 1164, 354, base_y=378)
    place_world_prop(make_cargo_cluster("barrel_crate_sack", coastal=True), 1090, 756, base_y=784)
    place_world_prop(make_cargo_cluster("sacks_cluster_a", coastal=True), 1278, 704, base_y=728)

    # 10. Coastal Driftwood Dune Fences framing the beach coastline
    for fx_d, fy_d in [(1152, 222), (1216, 218), (1324, 774), (1394, 778)]:
        place_world_prop(mac.make_driftwood_fence_segment(48), fx_d, fy_d, base_y=fy_d + 16, shadow=False)

    # 11. Fish-Bone Signposts & Dusk Shell-Lantern Posts
    for sx, sy in [(214, 410), (650, 242), (782, 442), (1080, 558), (1232, 490)]:
        place_world_prop(mac.make_fishbone_signpost(), sx, sy, base_y=sy + 24, shadow=False)

    for lx, ly, lst in LANTERN_POSTS:
        place_world_prop(mac.make_lantern_post(lst), lx - 8, ly - 24, base_y=ly, shadow=False)

    # 12. Volumetric 3D Normal-Mapped Bioluminescent Lantern-Fungus Clusters!
    # Keep NW woodland-edge mushrooms compact & natural next to the bog cypresses!
    for i, (fx, fy, big, nw_small) in enumerate([
        (144, 670, True, False), (186, 680, False, False), (282, 664, True, False), (322, 674, True, False),
        (394, 670, True, False), (430, 682, False, False), (166, 778, True, False), (494, 764, True, False),
        (86, 102, False, True), (454, 92, False, True), (114, 592, False, False), (384, 570, False, False),
        (32, 136, False, True), (204, 132, False, True), (336, 116, False, True), (416, 108, False, True),
    ]):
        mush = mac.make_volumetric_glow_mushrooms(seed=300 + i, big=big)
        if nw_small:
            mush = mush.resize((max(10, int(mush.width * 0.60)), max(10, int(mush.height * 0.60))), Image.NEAREST)
            place_world_prop(mush, fx, fy, base_y=fy + mush.height - 2, shadow=False)
        else:
            place_world_prop(mush, fx, fy, base_y=fy + (32 if big else 23), shadow=False)

    # 13. SpriteCook Weeping Bog Cypresses across Swamp Banks & Hummocks
    # Dense multi-row upper-left bog cypress grove (sorted back-to-front by base_y)
    # framing the NW spawning pools (fence y=154..165) and hut_nursery (x=346..446, y=132..212)
    cypress_specs = [
        # Very top-edge forest canopy wall (fills y=0..50 cleanly off the frame edge!)
        (-12, -52, 20, True), (46, -48, 21, True), (112, -54, 20, True), (176, -48, 22, True),
        (246, -54, 20, True), (314, -46, 21, True), (382, -52, 20, True), (442, -46, 18, True),
        # Upper-mid deep canopy row
        (16, -24, 19, True), (82, -20, 20, True), (150, -26, 19, True), (218, -18, 21, True),
        (288, -24, 19, True), (356, -22, 18, True), (420, -24, 18, True), (476, -28, 17, True),
        # Deep back canopy row along top-left edge
        (0, 0, 17, True), (62, 0, 18, True), (132, 0, 17, True), (198, 0, 19, True),
        (268, 0, 17, True), (338, 0, 18, True), (404, 0, 16, True),
        # Lush mid-row filling the formerly bare hillside
        (26, 26, 16, False), (92, 24, 17, False), (164, 30, 16, False), (232, 22, 18, False),
        (304, 28, 16, False), (376, 18, 15, False), (434, 20, 15, False),
        # Lower edge framing the nursery fence, bank & hut_nursery
        (2, 62, 15, False), (58, 52, 14, False), (128, 56, 14, False),
        (198, 58, 13, False), (266, 56, 14, False), (332, 52, 13, False),
        # Far-left cliff & swamp anchors
        (4, 124, 14, False), (496, 130, 15, False),
        (6, 264, 14, False), (8, 560, 14, False), (24, 738, 14, False), (506, 714, 14, False),
    ]
    for i, (tx, ty, cr, is_deep) in enumerate(cypress_specs):
        tr = mac.make_bog_cypress(seed=400 + i, sunlit=sunlit, r=cr, deep=is_deep)
        place_world_prop(tr, tx, ty, base_y=ty + tr.height - 6, to_canopy=True, snow="canopy")

    # 14. Overarching 3D Mangrove Root-Tunnel Trees along Central Estuary
    for i, (mx, my) in enumerate([
        (594, 108), (696, 104), (800, 108),
        (594, 234), (838, 238), (544, 502), (826, 504),
    ]):
        place_world_prop(mac.make_mangrove_arch_tree(seed=500 + i, sunlit=sunlit), mx, my,
                         base_y=my + 84, to_canopy=True, snow="canopy")

    # 15. Volumetric 3/4 Coastal Coconut Palm Groves anchoring the Eastern & SE Mainland Dunes!
    for i, (px_t, py_t, ln) in enumerate([
        (1184, 182, -1), (1380, 180, 1), (1472, 194, -1),
        (1470, 340, 1), (1474, 554, -1), (1180, 562, 1),
        (1246, 752, -1), (1464, 744, 1),
    ]):
        plm = mac.make_coastal_palm(seed=620 + i, lean=ln)
        place_world_prop(plm, px_t, py_t, base_y=py_t + 72, to_canopy=True, snow="canopy", shadow=False)

    # Seamless 1536x256 South Extension
    south, s_water, s_beach, s_peat, _s_sand = paint_continuous_water_and_coast(WORLD_W, SOUTH_EXT_H, sunlit=sunlit, y_offset=WORLD_H)
    paint_wetland_and_coastal_details(south, s_water, s_beach, s_peat, y_offset=WORLD_H)

    ground.save(os.path.join(OUT, f"mrglmire_composite_base{suffix}.png"))
    canopy.save(os.path.join(OUT, f"mrglmire_canopy{suffix}.png"))
    south.save(os.path.join(OUT, f"mrglmire_south_ext{suffix}.png"))

    if suffix == "":
        roofs.save(os.path.join(OUT, "mrglmire_roofs.png"))
        boardwalk_mask = np.zeros((WORLD_H, WORLD_W), dtype=bool)
        for x0, y0, x1, y1, _ in BOARDWALK_SEGMENTS:
            boardwalk_mask[max(0, y0):min(WORLD_H, y1), max(0, x0):min(WORLD_W, x1)] = True
        hut_rects = [(s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]) for s in HUT_SPECS]
        # Exclude huts, active beach/plaza prop zones, and boardwalk interiors from heavy snow
        # so the eastern beach, Clam Bazaar, bonfire, kiln, fish racks, and boardwalk planks stay readable.
        snow_ground_mask = (beach_mask | peat_mask) & (~boardwalk_mask)
        for x0, y0, x1, y1 in hut_rects:
            snow_ground_mask[max(0, y0):min(WORLD_H, y1), max(0, x0):min(WORLD_W, x1)] = False
        for px0, py0, px1, py1 in [
            (1240, 450, 1470, 540),  # Clam Bazaar stalls
            (1160, 300, 1240, 380),  # Net-Loft Pavilion
            (1140, 195, 1320, 275),  # Smokehouse Kiln & drying racks
            (690, 595, 815, 675),    # Oracle Conch Sanctuary
        ]:
            snow_ground_mask[max(0, py0):min(WORLD_H, py1), max(0, px0):min(WORLD_W, px1)] = False
        sy_g, sx_g = np.mgrid[0:WORLD_H, 0:WORLD_W]
        snow_ground_mask &= (((sx_g - 1418) ** 2 + (sy_g - 384) ** 2) > (34 ** 2))
        export_standard_snow_layers(
            "mrglmire", OUT, ground, roofs, canopy, snow_ground_mask,
            trail_exclude_rects=hut_rects, seed=91,
        )
        # Soften coastal snow into patchy frost/slush (alpha 110-145) + subtle 2px boardwalk outer-edge frost
        mg_snow_path = os.path.join(OUT, "mrglmire_snow_ground.png")
        mg_arr = np.asarray(Image.open(mg_snow_path).convert("RGBA")).copy()
        n_coastal = value_noise_2d(WORLD_W, WORLD_H, cell=20, seed=149)
        on_sand = sand_mask & (mg_arr[:, :, 3] > 0)
        mg_arr[on_sand & (n_coastal < 0.38), 3] = 0
        mg_arr[on_sand & (n_coastal >= 0.38), 3] = np.clip((mg_arr[on_sand & (n_coastal >= 0.38), 3].astype(np.float32) * 0.62).astype(np.uint8), 105, 145)
        bw_pad = np.pad(boardwalk_mask, 2, mode="constant", constant_values=False)
        bw_inner = (
            bw_pad[0:WORLD_H, 2:WORLD_W+2] & bw_pad[4:WORLD_H+4, 2:WORLD_W+2]
            & bw_pad[2:WORLD_H+2, 0:WORLD_W] & bw_pad[2:WORLD_H+2, 4:WORLD_W+4]
        )
        bw_edge = boardwalk_mask & (~bw_inner) & (n_coastal > 0.42)
        mg_arr[bw_edge] = (224, 238, 250, 140)
        Image.fromarray(mg_arr, "RGBA").save(mg_snow_path)
        # Pixel-exact half-res (768x432) bare beach sand mask for animated sand footsteps
        sand_trail = sand_mask & ~boardwalk_mask
        for x0, y0, x1, y1 in hut_rects:
            sand_trail[max(0, y0):min(WORLD_H, y1), max(0, x0):min(WORLD_W, x1)] = False
        sy_grid, sx_grid = np.mgrid[0:WORLD_H, 0:WORLD_W]
        # Exclude coastal tidepools and beach bonfire stone fire-ring
        for cx, cy, rx, ry in [(1164, 628, 32, 16), (1244, 240, 24, 12), (1418, 384, 19, 13)]:
            sand_trail &= (((sx_grid - cx) / float(rx)) ** 2 + ((sy_grid - cy) / float(ry)) ** 2) > 1.0
        sand_rgba = np.zeros((WORLD_H, WORLD_W, 4), dtype=np.uint8)
        sand_rgba[sand_trail] = (255, 255, 255, 255)
        Image.fromarray(sand_rgba, "RGBA").resize((WORLD_W // 2, WORLD_H // 2), Image.NEAREST).save(
            os.path.join(OUT, "mrglmire_sand_trail_mask.png")
        )
        n_s_frost = value_noise_2d(WORLD_W, SOUTH_EXT_H, cell=20, seed=157)
        s_snow = np.zeros((SOUTH_EXT_H, WORLD_W, 4), dtype=np.uint8)
        s_snow[(s_beach | s_peat) & (n_s_frost > 0.36)] = (224, 238, 250, 135)
        Image.fromarray(s_snow, "RGBA").save(os.path.join(OUT, "mrglmire_south_ext_snow.png"))
        depth.export("mrglmire", OUT, QML_OUT, "MrglmireDepthData.js", variant="glade", emit_snow=True)
    else:
        depth.export("mrglmire", OUT, QML_OUT, "MrglmireDepthData.js", variant="sunlit", emit_snow=False)

    print(f"Built V3 3/4-Depth Mrglmire Cove ({theme_name}): {len(depth._world_items)} world depth sprites, {len(depth._roof_items)} roof sprites!")


if __name__ == "__main__":
    build_world("glade", "")
    build_world("sunlit", "_sunlit")
