#!/usr/bin/env python3
"""
Generate pixel-seamless 1536x256 southern world continuation strips
(TOP_PAD=64 transparent canopy overlap covering y=800..864 + H=192 opaque world
covering y=864..1056) for all 5 villages in 'glade', 'sunlit', and 'snow' variants.

Every seam at y=864 is eliminated:
- TOP_PAD=64 guarantees ZERO clipped tree crowns at the top edge.
- Every river, fjord bank, and road tapers its meander to 0 at y=0 for pixel-exact alignment.
- Top 20px of turf, water, and roads cross-fade smoothly into row y=863 of each village's base map.
- Tree sizes, palettes, and species match each village's exact southern border flora.
- Snow overlays snow ONLY visible open ground + depth_layers.make_canopy_snow on tree crowns.
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw
import pixel_style as ps
from depth_layers import make_canopy_snow

OUT = "/home/turtyl/Village/app/assets"
W = 1536
TOP_PAD = 64  # Full canopy headroom above y=864 (world y=800..864) -> ZERO clipped tree tops!
H = 192       # Opaque extension below y=864 (world y=864..1056)
TOTAL_H = H + TOP_PAD


def finalize_with_canopy_overlap(base_img, trees_draw_fn):
    """Compose base_img (W x H) onto a (W x TOTAL_H) RGBA canvas at y=TOP_PAD,
    and render trees onto a separate transparent tree_layer so we can generate
    exact depth_layers-matched canopy snow without whitewashing the trees!"""
    tree_layer = Image.new("RGBA", (W, TOTAL_H), (0, 0, 0, 0))
    trees_draw_fn(tree_layer, TOP_PAD)
    canvas = Image.new("RGBA", (W, TOTAL_H), (0, 0, 0, 0))
    canvas.alpha_composite(base_img, (0, TOP_PAD))
    canvas.alpha_composite(tree_layer, (0, 0))
    return canvas, tree_layer


def value_noise(w, h, cell, seed):
    rng = np.random.default_rng(seed)
    gw = w // cell + 3
    gh = h // cell + 3
    grid = rng.random((gh, gw))
    ys = np.arange(h) / float(cell)
    xs = np.arange(w) / float(cell)
    yi = ys.astype(int)
    xi = xs.astype(int)
    yf = ys - yi
    xf = xs - xi
    sy = yf * yf * (3 - 2 * yf)
    sx = xf * xf * (3 - 2 * xf)
    v00 = grid[yi[:, None], xi[None, :]]
    v10 = grid[yi[:, None], xi[None, :] + 1]
    v01 = grid[yi[:, None] + 1, xi[None, :]]
    v11 = grid[yi[:, None] + 1, xi[None, :] + 1]
    top = v00 * (1 - sx[None, :]) + v10 * sx[None, :]
    bot = v01 * (1 - sx[None, :]) + v11 * sx[None, :]
    return top * (1 - sy[:, None]) + bot * sy[:, None]


def blend_top_seam(arr, base_png_path, blend_rows=20, skip_mask=None):
    """Smoothly cross-fade the top rows of arr (y=0..blend_rows) into the exact
    bottom edge (y=861..863) of the village's composite_base PNG on matching grass/path
    pixels, skipping water/shorelines so banks & cattails NEVER smear vertically!"""
    if not os.path.exists(base_png_path):
        return arr
    ref = np.asarray(Image.open(base_png_path).convert("RGBA"))
    edge_row = ref[861:864, :, :3].mean(axis=0).astype(np.float32)  # (W, 3)
    out = arr.copy()
    for y in range(min(blend_rows, H)):
        t = 0.5 * (1.0 + math.cos(math.pi * y / float(blend_rows)))
        blended = edge_row * t + out[y, :, :3].astype(np.float32) * (1.0 - t)
        if skip_mask is not None:
            keep = ~skip_mask[y]
            out[y, keep, :3] = np.clip(blended[keep], 0, 255).astype(np.uint8)
        else:
            out[y, :, :3] = np.clip(blended, 0, 255).astype(np.uint8)
    return out


def make_base_turf(th, seed):
    n = (
        0.55 * value_noise(W, H, 64, seed)
        + 0.30 * value_noise(W, H, 24, seed + 17)
        + 0.15 * value_noise(W, H, 9, seed + 31)
    )
    tuft_n = value_noise(W, H, 6, seed + 53)
    # Match each village's dark forest-border shade right from y=0
    yy = np.linspace(0.0, 1.0, H)[:, None]
    xx = np.linspace(-1.0, 1.0, W)[None, :]
    edge_dark = np.clip(0.58 + 0.22 * yy + 0.14 * (xx ** 2), 0.0, 0.90)
    forest_light = 1.0 - edge_dark * th.get("forest_vignette", 0.36)
    fcols = th.get("fcols", [(236, 224, 152), (220, 232, 244), (218, 174, 212)])
    np_rng = np.random.default_rng(seed + 99)
    g_rgb, _idx = ps.build_stepped_turf(
        W, H, n, forest_light,
        th["grass_ramp"], tuft_n, th.get("forest_vignette", 0.36),
        th["blade_dark"], th["blade_mid"], th["blade_hi"],
        fcols, np_rng,
        clump_count=320, flower_count=55, flower_y_min=4,
    )
    arr = np.full((H, W, 4), 255, dtype=np.uint8)
    arr[:, :, :3] = g_rgb
    return arr, n


def paint_river_strip(arr, water_mask, river_cx_arr, WCOL, seed, fjord_mode=False, moss_cols=None, glints=()):
    # Pad top & bottom by 36px so apply_six_layer_water never treats y=0 or y=H-1 as a shoreline!
    pad = 36
    ph = H + 2 * pad
    arr_p = np.pad(arr, ((pad, pad), (0, 0), (0, 0)), mode="edge")
    wm_p = np.pad(water_mask, ((pad, pad), (0, 0)), mode="edge")
    wn = value_noise(W, ph, 26, seed + 101)
    wn_fine = value_noise(W, ph, 8, seed + 131)
    if fjord_mode:
        # Whole-lake unified progression matching build_kragdur_world.py:
        # y=0..64 (world 864..928): rich `deep` alpine blue -> y=64..192 (world 928..1056): smooth `abyss` open fjord!
        wm_im = Image.fromarray((wm_p * 255).astype(np.uint8))
        b8 = np.asarray(ps.erode_mask(wm_im, 8)) > 0
        b16 = np.asarray(ps.erode_mask(wm_im, 16)) > 0
        yy_p, xx_p = np.mgrid[:ph, :W]
        world_y_p = (yy_p - pad) + 864.0
        abyss_line = 928.0 + 14.0 * np.sin((xx_p - 490.0) / 64.0) + (wn - 0.5) * 26.0
        abyss_m = b16 & (world_y_p > abyss_line)
        glints_p = tuple((gx, gy + pad) for gx, gy in glints)
        out_p, _bands = ps.apply_six_layer_water(
            arr_p, wm_p, WCOL, wn, wn_fine,
            deep_mask=b8, abyss_mask=abyss_m,
            moss_cols=moss_cols, glints=glints_p,
        )
    else:
        out_p, _bands = ps.apply_six_layer_water(arr_p, wm_p, WCOL, wn, wn_fine)
    if river_cx_arr is not None:
        cx_p = np.pad(river_cx_arr, (pad, pad), mode="edge")
        ps.paint_smooth_river_flow(out_p, wm_p, cx_p[:, None], WCOL, wn, wn_fine)
    return out_p[pad:pad + H]


def paint_path_strip(arr, path_mask, P, th, seed, cobble=False):
    np_rng = np.random.default_rng(seed + 211)
    if cobble:
        ps.paint_crafted_cobble_road(
            arr, path_mask, P,
            th["blade_dark"], th["blade_mid"], th["blade_hi"],
            th["moss"], np_rng
        )
    else:
        p_norm = dict(
            rim=P.get("rim", P.get("edge")),
            d=P.get("d", P.get("dirt_d")),
            b=P.get("b", P.get("dirt_b")),
            l=P.get("l", P.get("dirt_l")),
            ll=P.get("ll", P.get("dirt_l")),
        )
        stone_pal = th.get("stone", dict(d=(88, 86, 82), b=(118, 114, 108), l=(148, 144, 136)))
        ps.paint_crafted_dirt_road(
            arr, path_mask, p_norm,
            th["blade_dark"], th["blade_mid"], th["blade_hi"],
            stone_pal, np_rng, cobble_count=45
        )
    return arr


def make_snow_overlay(img, tree_layer, water_mask, path_mask, seed):
    """Match the main village's exact snow look:
    1) 3-tone snowdrifts ONLY on visible open ground grass (erased wherever trees cover ground)
    2) Delicate depth_layers.make_canopy_snow frost caps ONLY on top of tree crowns!
    """
    ih, iw = img.height, img.width
    sn_noise = 0.65 * value_noise(iw, ih, 54, seed + 401) + 0.35 * value_noise(iw, ih, 18, seed + 419)
    s_arr = np.zeros((ih, iw, 4), dtype=np.uint8)
    barr = np.asarray(img)
    t_alpha = np.asarray(tree_layer)[:, :, 3]
    is_visible_ground = (barr[:, :, 3] > 20) & (t_alpha < 20)
    r_c = barr[:, :, 0].astype(np.int16)
    g_c = barr[:, :, 1].astype(np.int16)
    b_c = barr[:, :, 2].astype(np.int16)
    wm_full = np.zeros((ih, iw), dtype=bool)
    pm_full = np.zeros((ih, iw), dtype=bool)
    wm_full[TOP_PAD:, :] = water_mask
    pm_full[TOP_PAD:, :] = path_mask
    is_grass = is_visible_ground & (g_c > r_c + 4) & (b_c < 96)
    open_mask = is_grass & (~wm_full) & (~pm_full)
    s_arr[open_mask] = (224, 236, 248, 210)
    s_arr[open_mask & (sn_noise > 0.56)] = (242, 248, 255, 224)
    s_arr[open_mask & (sn_noise < 0.36)] = (194, 214, 236, 198)
    snow_out = Image.fromarray(s_arr, "RGBA")
    canopy_snow = make_canopy_snow(tree_layer, style="village")
    if canopy_snow is not None:
        snow_out.alpha_composite(canopy_snow, (0, 0))
    return snow_out


def build_village_ext(theme_name, suffix):
    if theme_name == "glade":
        th = dict(
            grass_ramp=np.array([
                [24, 52, 34], [34, 68, 40], [46, 86, 46],
                [62, 106, 52], [84, 126, 58], [108, 144, 66],
            ], dtype=np.uint8),
            blade_dark=(24, 52, 34), blade_mid=(52, 92, 46), blade_hi=(104, 142, 62),
            # Exact Widgetwick path palette from build_world_art.py!
            path=dict(rim=(86, 58, 42), d=(122, 86, 58), b=(152, 114, 76), l=(176, 136, 94), ll=(196, 158, 114)),
            # Exact 3 Widgetwick deciduous oak_ramps from build_world_art.py (ZERO pines!)
            oak=[(22, 40, 34), (36, 64, 40), (60, 94, 44), (96, 128, 52), (144, 162, 68)],
            oak2=[(17, 35, 34), (28, 56, 42), (45, 82, 48), (72, 110, 56), (108, 142, 68)],
            olive=[(26, 42, 34), (46, 68, 38), (76, 98, 44), (118, 126, 50), (168, 154, 70)],
            stone=dict(o=(24, 28, 32), dd=(48, 54, 58), d=(72, 78, 80), b=(102, 106, 104), l=(134, 136, 128), hl=(168, 168, 154)),
            moss=[(38, 74, 40), (66, 110, 48), (102, 146, 60)],
            out_dark=(14, 26, 22), out_lit=(28, 52, 34), forest_vignette=0.46,
        )
    else:
        th = dict(
            grass_ramp=np.array([
                [30, 68, 40], [44, 92, 48], [62, 116, 54],
                [82, 138, 62], [106, 160, 70], [130, 180, 82],
            ], dtype=np.uint8),
            blade_dark=(34, 74, 42), blade_mid=(68, 122, 56), blade_hi=(126, 174, 78),
            path=dict(rim=(112, 74, 50), d=(148, 100, 66), b=(178, 128, 84), l=(200, 152, 104), ll=(220, 176, 126)),
            oak=[(24, 56, 40), (40, 86, 46), (66, 120, 54), (104, 154, 64), (154, 192, 84)],
            oak2=[(20, 48, 42), (34, 76, 50), (54, 106, 58), (84, 138, 66), (124, 172, 82)],
            olive=[(28, 56, 40), (50, 88, 44), (84, 122, 52), (126, 154, 62), (174, 184, 84)],
            stone=dict(o=(30, 32, 38), dd=(58, 64, 70), d=(86, 90, 94), b=(118, 120, 118), l=(150, 150, 144), hl=(184, 182, 170)),
            moss=[(48, 96, 48), (80, 134, 58), (120, 170, 74)],
            out_dark=(16, 34, 28), out_lit=(36, 68, 42), forest_vignette=0.32,
        )

    arr, _ = make_base_turf(th, seed=1101)
    yy, xx = np.mgrid[:H, :W]
    # Quadratic ease-in so the road exits straight down at x=608..626 matching Widgetwick's road tangent!
    road_ramp = np.clip(yy[:, 0] / 48.0, 0.0, 1.0) ** 2
    road_cx = 617.0 + road_ramp * (12.0 * np.sin(yy[:, 0] / 64.0) + yy[:, 0] * 0.04)
    path_mask = np.abs(xx - road_cx[:, None]) <= 9.0
    water_mask = np.zeros((H, W), dtype=bool)

    # Sparse stepping stones (cobble_count=10) so road matches Widgetwick's warm clean dirt avenue!
    np_rng = np.random.default_rng(1101 + 211)
    ps.paint_crafted_dirt_road(
        arr, path_mask, th["path"],
        th["blade_dark"], th["blade_mid"], th["blade_hi"],
        th["stone"], np_rng, cobble_count=10
    )
    arr = blend_top_seam(arr, os.path.join(OUT, f"village_composite_base{suffix}.png"), blend_rows=18)
    img = Image.fromarray(arr, "RGBA")

    rng = random.Random(1107)
    # Dense continuous deciduous oaks covering the former river outlet & interlocking seamlessly at y=864!
    trunk_cols = [(44, 30, 24), (68, 48, 36), (96, 68, 50)]
    trees = []
    # First dense interlocking seam row right along y=6..20 so tree tops connect seamlessly across the river & border
    for tx in range(8, W - 8, 19):
        jx = tx + rng.randint(-6, 6)
        jy = rng.randint(6, 18)
        if abs(jx - road_cx[jy]) < 22:
            continue
        r = rng.randint(13, 17)
        roll = rng.random()
        kind = "oak" if roll < 0.42 else ("oak2" if roll < 0.76 else "olive")
        trees.append((jy, jx, r, kind))
    for ty in range(24, H + 18, 20):
        for tx in range(8, W - 8, 21):
            jx = tx + rng.randint(-8, 8)
            jy = ty + rng.randint(-6, 6)
            cy_c = max(0, min(H - 1, jy))
            if abs(jx - road_cx[cy_c]) < 22:
                continue
            if rng.random() < 0.92:
                r = rng.randint(13, 18)
                roll = rng.random()
                kind = "oak" if roll < 0.42 else ("oak2" if roll < 0.76 else "olive")
                trees.append((jy, jx, r, kind))
    trees.sort()

    def draw_trees(canvas, y_off):
        for ty, tx, r, kind in trees:
            tile, ox, oy = ps.make_organic_oak_tile(r, th[kind], trunk_cols, th["out_dark"], th["out_lit"], seed=tx * 23 + ty * 11)
            canvas.alpha_composite(tile, (tx - ox, ty + y_off - oy))

    return finalize_with_canopy_overlap(img, draw_trees), water_mask, path_mask


def build_elven_ext(theme_name, suffix):
    if theme_name == "glade":
        th = dict(
            grass_ramp=np.array([
                [24, 54, 36], [36, 72, 42], [50, 92, 48],
                [68, 114, 54], [90, 134, 62], [116, 154, 70],
            ], dtype=np.uint8),
            blade_dark=(26, 56, 36), blade_mid=(56, 98, 48), blade_hi=(112, 150, 68),
            water=dict(
                abyss=(16, 48, 68), deep=(24, 74, 96), mid=(38, 104, 124),
                shallow=(58, 130, 120), shelf=(76, 134, 104),
                sky_lo=(76, 152, 168), sky_hi=(114, 186, 196), sky_peak=(158, 216, 224),
                foam=(208, 242, 238), bank_mud=(50, 40, 30), bank_wet=(30, 54, 38), back_refl=(14, 36, 52),
            ),
            path=dict(edge=(74, 56, 40), dirt_d=(110, 84, 58), dirt_b=(140, 110, 78), dirt_l=(168, 138, 100)),
            gold=[(78, 42, 18), (124, 68, 24), (172, 104, 32), (214, 148, 48), (244, 196, 86)],
            crimson=[(66, 28, 22), (108, 44, 28), (154, 68, 36), (196, 102, 50), (232, 148, 76)],
            emerald=[(18, 44, 32), (32, 70, 40), (52, 102, 48), (82, 136, 60), (122, 170, 78)],
            willow=[(24, 54, 36), (40, 84, 46), (64, 118, 56), (98, 152, 70), (138, 186, 92)],
            out_dark=(16, 26, 22), out_lit=(34, 56, 36), forest_vignette=0.42,
        )
    else:
        th = dict(
            grass_ramp=np.array([
                [30, 68, 42], [46, 94, 50], [64, 120, 56],
                [86, 144, 64], [112, 168, 74], [138, 190, 86],
            ], dtype=np.uint8),
            blade_dark=(34, 76, 44), blade_mid=(70, 126, 58), blade_hi=(130, 180, 82),
            water=dict(
                abyss=(16, 58, 82), deep=(24, 88, 118), mid=(40, 124, 150),
                shallow=(62, 152, 148), shelf=(84, 158, 126),
                sky_lo=(80, 172, 196), sky_hi=(122, 208, 222), sky_peak=(168, 234, 242),
                foam=(220, 250, 246), bank_mud=(60, 48, 36), bank_wet=(38, 74, 46), back_refl=(16, 44, 64),
            ),
            path=dict(edge=(88, 68, 48), dirt_d=(128, 98, 68), dirt_b=(160, 128, 92), dirt_l=(188, 156, 116)),
            gold=[(92, 50, 20), (144, 80, 28), (194, 120, 38), (234, 166, 58), (252, 212, 104)],
            crimson=[(78, 34, 24), (126, 52, 32), (176, 80, 42), (218, 118, 60), (246, 166, 90)],
            emerald=[(22, 58, 36), (38, 90, 48), (62, 126, 60), (96, 162, 74), (140, 198, 98)],
            willow=[(30, 68, 42), (50, 104, 54), (78, 142, 68), (116, 178, 84), (158, 212, 110)],
            out_dark=(18, 34, 28), out_lit=(40, 72, 46), forest_vignette=0.28,
        )

    arr, _ = make_base_turf(th, seed=2201)
    yy, xx = np.mgrid[:H, :W]
    ramp = np.clip(yy[:, 0] / 28.0, 0.0, 1.0)

    # Southern river exiting at exact x=710 (span 698..723), zero offset at y=0
    river_cx = 710.5 + ramp * (16.0 * np.sin(yy[:, 0] / 64.0))
    water_mask = np.abs(xx - river_cx[:, None]) <= 12.5

    # Southern elven gate path exiting at exact x=1142 (span 1135..1148)
    road_cx = 1141.5 + ramp * (-10.0 * np.sin(yy[:, 0] / 54.0))
    path_mask = (np.abs(xx - road_cx[:, None]) <= 7.0) & (~water_mask)

    arr = paint_path_strip(arr, path_mask, th["path"], th, seed=2201, cobble=False)
    arr = paint_river_strip(arr, water_mask, river_cx, th["water"], seed=2201)
    arr = blend_top_seam(arr, os.path.join(OUT, f"elven_composite_base{suffix}.png"), blend_rows=22)
    img = Image.fromarray(arr, "RGBA")

    rng = random.Random(2209)
    d = ImageDraw.Draw(img, "RGBA")
    blades = [th["blade_dark"], th["blade_mid"], th["blade_hi"]]
    for cy in range(20, H - 12, 36):
        cx = int(river_cx[cy])
        ps.draw_cattail_clump(d, cx - 14, cy, 4, blades, th["water"]["back_refl"], seed=cy * 7)
        ps.draw_cattail_clump(d, cx + 14, cy + 10, 4, blades, th["water"]["back_refl"], seed=cy * 9 + 5)

    trunk_cols = [(52, 36, 28), (78, 56, 42), (108, 80, 60)]
    trees = []
    for wy in (40, 102, 162):
        cx = int(river_cx[wy])
        trees.append((wy, cx - 26, 14, "willow"))
        trees.append((wy + 12, cx + 26, 14, "willow"))

    # Pure elven golden/emerald/crimson trees matching exact Imladris scale (r=13..18), ZERO pines!
    for ty in range(10, H + 18, 20):
        for tx in range(8, W - 8, 23):
            jx = tx + rng.randint(-8, 8)
            jy = ty + rng.randint(-6, 6)
            cy_c = max(0, min(H - 1, jy))
            if abs(jx - river_cx[cy_c]) < 26 or abs(jx - road_cx[cy_c]) < 21:
                continue
            if rng.random() < 0.90:
                r = rng.randint(13, 18)
                roll = rng.random()
                kind = "gold" if roll < 0.42 else ("emerald" if roll < 0.78 else "crimson")
                trees.append((jy, jx, r, kind))
    trees.sort()

    def draw_trees(canvas, y_off):
        for ty, tx, r, kind in trees:
            if kind == "willow":
                tile, ox, oy = ps.make_organic_willow_tile(r, th["willow"], th["out_dark"], th["out_lit"], seed=tx * 13 + ty * 11)
            else:
                tile, ox, oy = ps.make_organic_oak_tile(r, th[kind], trunk_cols, th["out_dark"], th["out_lit"], seed=tx * 29 + ty * 7)
            canvas.alpha_composite(tile, (tx - ox, ty + y_off - oy))

    return finalize_with_canopy_overlap(img, draw_trees), water_mask, path_mask


def build_undercanopy_ext(theme_name, suffix):
    if theme_name == "glade":
        th = dict(
            # Match Under-Canopy's deep shadowed southern forest floor (never weirdly bright!)
            grass_ramp=np.array([
                [14, 34, 26], [18, 42, 30], [24, 52, 34],
                [32, 64, 38], [42, 76, 42], [54, 90, 46],
            ], dtype=np.uint8),
            blade_dark=(16, 36, 26), blade_mid=(30, 60, 36), blade_hi=(58, 94, 48),
            oak=[(18, 40, 32), (30, 62, 40), (48, 90, 46), (76, 122, 56), (116, 156, 72)],
            moss_t=[(22, 46, 34), (36, 72, 42), (60, 104, 50), (94, 138, 60), (138, 174, 78)],
            amber=[(68, 38, 20), (108, 60, 26), (150, 90, 36), (188, 130, 52), (222, 176, 86)],
            cedar=[(12, 32, 34), (20, 50, 44), (34, 74, 56), (56, 102, 72), (86, 134, 90)],
            stone=dict(o=(24, 28, 32), dd=(48, 54, 58), d=(72, 78, 80), b=(102, 106, 104), l=(134, 136, 128), hl=(168, 168, 154)),
            moss=[(38, 72, 40), (66, 108, 48), (102, 144, 60)],
            out_dark=(14, 26, 24), out_lit=(28, 52, 34), forest_vignette=0.62,
        )
    else:
        th = dict(
            grass_ramp=np.array([
                [20, 48, 32], [28, 62, 38], [38, 78, 44],
                [50, 96, 50], [64, 114, 56], [80, 132, 64],
            ], dtype=np.uint8),
            blade_dark=(24, 56, 34), blade_mid=(46, 88, 46), blade_hi=(84, 132, 62),
            oak=[(20, 54, 34), (34, 82, 44), (56, 116, 56), (88, 152, 70), (132, 188, 96)],
            moss_t=[(24, 60, 36), (42, 94, 46), (70, 132, 58), (108, 168, 72), (154, 204, 98)],
            amber=[(78, 44, 22), (124, 70, 30), (170, 106, 42), (210, 148, 62), (242, 196, 102)],
            cedar=[(14, 42, 40), (24, 66, 54), (40, 96, 70), (66, 130, 92), (98, 162, 114)],
            stone=dict(o=(30, 32, 38), dd=(58, 64, 70), d=(86, 90, 94), b=(118, 120, 118), l=(150, 150, 144), hl=(184, 182, 170)),
            moss=[(48, 96, 48), (80, 134, 58), (120, 170, 74)],
            out_dark=(16, 34, 30), out_lit=(36, 68, 44), forest_vignette=0.45,
        )

    arr, _ = make_base_turf(th, seed=3301)
    arr = blend_top_seam(arr, os.path.join(OUT, f"undercanopy_composite_base{suffix}.png"), blend_rows=22)
    water_mask = np.zeros((H, W), dtype=bool)
    path_mask = np.zeros((H, W), dtype=bool)
    img = Image.fromarray(arr, "RGBA")

    rng = random.Random(3313)
    blades = [th["blade_dark"], th["blade_mid"], th["blade_hi"]]
    d = ImageDraw.Draw(img, "RGBA")

    for _ in range(120):
        ps._draw_fern_clump(d, rng.randint(10, W - 10), rng.randint(10, H - 8), blades)
    for _ in range(20):
        ps.draw_mossy_boulder(img, rng.randint(20, W - 20), rng.randint(20, H - 14), rng.randint(5, 8), th["stone"], th["moss"], blades, (10, 22, 18), seed=rng.randint(1, 9999))
    for _ in range(32):
        ps.draw_organic_bush(img, rng.randint(18, W - 18), rng.randint(18, H - 14), th["moss_t"][:4], th["out_dark"], th["out_lit"], (10, 22, 18), seed=rng.randint(1, 9999), berries=(rng.random() < 0.45))

    # Match Under-Canopy's exact forest rhythm, dark tree shadows & tree scale (r=14..20)
    trunk_cols = [(44, 30, 26), (68, 48, 38), (94, 68, 52)]
    trees = []
    for ty in range(14, H + 18, 24):
        for tx in range(12, W - 12, 26):
            jx = tx + rng.randint(-10, 10)
            jy = ty + rng.randint(-8, 8)
            if rng.random() < 0.86:
                r = rng.randint(14, 20)
                roll = rng.random()
                kind = "oak" if roll < 0.42 else ("moss_t" if roll < 0.74 else ("cedar" if roll < 0.90 else "amber"))
                trees.append((jy, jx, r, kind))
    trees.sort()

    # Soft dark woodland shadows under every tree (matches build_undercanopy_world.py!)
    sh_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh_d = ImageDraw.Draw(sh_im)
    for ty, tx, r, _ in trees:
        if 0 <= ty < H:
            sh_d.ellipse([tx - r - 4, ty - 5, tx + r + 5, ty + 8], fill=(8, 20, 16, 115))
    img = Image.alpha_composite(img, sh_im)

    def draw_trees(canvas, y_off):
        for ty, tx, r, kind in trees:
            if kind == "cedar":
                tile, ox, oy = ps.make_organic_pine_tile(r, th["cedar"], th["out_dark"], th["out_lit"], seed=tx * 19 + ty * 7)
            else:
                tile, ox, oy = ps.make_organic_oak_tile(r, th[kind], trunk_cols, th["out_dark"], th["out_lit"], seed=tx * 23 + ty * 13)
            canvas.alpha_composite(tile, (tx - ox, ty + y_off - oy))

    return finalize_with_canopy_overlap(img, draw_trees), water_mask, path_mask


def build_duskhollow_ext(theme_name, suffix):
    if theme_name == "glade":
        th = dict(
            grass_ramp=np.array([
                [18, 36, 38], [26, 48, 46], [36, 64, 54],
                [48, 82, 62], [66, 102, 70], [88, 122, 82],
            ], dtype=np.uint8),
            blade_dark=(22, 44, 42), blade_mid=(44, 76, 58), blade_hi=(78, 114, 76),
            water=dict(
                abyss=(12, 28, 48), deep=(18, 44, 70), mid=(28, 66, 94),
                shallow=(44, 88, 104), shelf=(56, 98, 96),
                sky_lo=(58, 106, 134), sky_hi=(90, 140, 164), sky_peak=(132, 178, 198),
                foam=(186, 218, 232), bank_mud=(38, 36, 38), bank_wet=(24, 42, 42), back_refl=(10, 22, 36),
            ),
            pine=[(10, 24, 34), (18, 42, 52), (30, 64, 72), (52, 92, 98), (88, 128, 134)],
            spruce=[(12, 28, 30), (22, 48, 46), (36, 72, 62), (58, 100, 82), (92, 134, 106)],
            oak=[(14, 34, 28), (24, 56, 42), (38, 82, 56), (60, 112, 74), (92, 144, 96)],
            willow=[(16, 40, 34), (28, 66, 50), (44, 94, 66), (68, 124, 84), (102, 156, 108)],
            stone=dict(o=(20, 24, 34), dd=(44, 50, 64), d=(68, 76, 92), b=(96, 104, 118), l=(126, 134, 146), hl=(158, 166, 176)),
            moss=[(32, 62, 48), (54, 92, 62), (86, 124, 78)],
            out_dark=(10, 18, 26), out_lit=(24, 44, 52), forest_vignette=0.44,
        )
    else:
        th = dict(
            grass_ramp=np.array([
                [26, 56, 48], [38, 74, 56], [52, 94, 66],
                [70, 116, 76], [92, 140, 88], [118, 164, 102],
            ], dtype=np.uint8),
            blade_dark=(32, 66, 52), blade_mid=(62, 106, 72), blade_hi=(106, 152, 96),
            water=dict(
                abyss=(14, 44, 72), deep=(22, 66, 100), mid=(36, 96, 128),
                shallow=(56, 122, 134), shelf=(72, 134, 122),
                sky_lo=(74, 138, 168), sky_hi=(114, 176, 200), sky_peak=(160, 212, 230),
                foam=(214, 242, 250), bank_mud=(50, 46, 44), bank_wet=(34, 62, 54), back_refl=(12, 34, 54),
            ),
            pine=[(14, 34, 44), (24, 56, 66), (40, 82, 90), (68, 114, 120), (110, 154, 160)],
            spruce=[(16, 38, 38), (28, 64, 56), (46, 94, 76), (74, 126, 98), (114, 164, 126)],
            oak=[(20, 48, 36), (34, 76, 52), (52, 108, 68), (78, 142, 88), (114, 176, 112)],
            willow=[(22, 54, 44), (38, 86, 62), (58, 118, 82), (88, 152, 102), (124, 184, 126)],
            stone=dict(o=(26, 28, 38), dd=(54, 60, 74), d=(80, 88, 104), b=(108, 116, 130), l=(138, 146, 158), hl=(170, 178, 188)),
            moss=[(42, 82, 58), (68, 118, 74), (106, 154, 92)],
            out_dark=(14, 26, 34), out_lit=(34, 60, 68), forest_vignette=0.30,
        )

    arr, _ = make_base_turf(th, seed=4401)
    yy, xx = np.mgrid[:H, :W]
    ramp = np.clip(yy[:, 0] / 30.0, 0.0, 1.0)

    # Southern dark river exiting at exact x=524 (span 503..546), tapering gently into woods
    river_cx = 524.5 + ramp * (-14.0 * np.sin(yy[:, 0] / 60.0))
    hw = np.linspace(21.5, 16.0, H)
    water_mask = np.abs(xx - river_cx[:, None]) <= hw[:, None]
    path_mask = np.zeros((H, W), dtype=bool)

    arr = paint_river_strip(arr, water_mask, river_cx, th["water"], seed=4401)
    arr = blend_top_seam(arr, os.path.join(OUT, f"duskhollow_composite_base{suffix}.png"), blend_rows=26)
    img = Image.fromarray(arr, "RGBA")

    rng = random.Random(4409)
    d = ImageDraw.Draw(img, "RGBA")
    blades = [th["blade_dark"], th["blade_mid"], th["blade_hi"]]
    for cy in range(22, H - 12, 34):
        cx = int(river_cx[cy])
        ps.draw_cattail_clump(d, cx - 22, cy, 4, blades, th["water"]["back_refl"], seed=cy * 7)
        ps.draw_cattail_clump(d, cx + 22, cy + 8, 4, blades, th["water"]["back_refl"], seed=cy * 11)

    for _ in range(90):
        fx, fy = rng.randint(12, W - 12), rng.randint(12, H - 8)
        if not water_mask[fy, fx]:
            ps._draw_fern_clump(d, fx, fy, blades)
    for _ in range(28):
        bx, by = rng.randint(18, W - 18), rng.randint(20, H - 14)
        if abs(bx - river_cx[by]) > 28:
            ps.draw_organic_bush(img, bx, by, th["spruce"][:4], th["out_dark"], th["out_lit"], (10, 18, 24), seed=bx * 19 + by, berries=(rng.random() < 0.35))

    trunk_cols = [(36, 24, 24), (58, 40, 34), (82, 58, 46)]
    trees = []
    for wy in (44, 112, 170):
        cx = int(river_cx[wy])
        trees.append((wy, cx - 32, 14, "willow"))
        trees.append((wy + 14, cx + 32, 14, "willow"))

    # Top rows pure pine/spruce matching Duskhollow's southern border; deeper rows weave in alpine oaks
    for ty in range(12, H + 18, 22):
        for tx in range(10, W - 10, 24):
            jx = tx + rng.randint(-8, 8)
            jy = ty + rng.randint(-6, 6)
            cy_c = max(0, min(H - 1, jy))
            if abs(jx - river_cx[cy_c]) < 34:
                continue
            if rng.random() < 0.90:
                r = rng.randint(14, 19)
                roll = rng.random()
                if jy < 46:
                    kind = "pine" if roll < 0.52 else "spruce"
                else:
                    kind = "pine" if roll < 0.44 else ("spruce" if roll < 0.78 else "oak")
                trees.append((jy, jx, r, kind))
    trees.sort()

    def draw_trees(canvas, y_off):
        for ty, tx, r, kind in trees:
            if kind == "oak":
                tile, ox, oy = ps.make_organic_oak_tile(r, th["oak"], trunk_cols, th["out_dark"], th["out_lit"], seed=tx * 29 + ty * 11)
            elif kind == "willow":
                tile, ox, oy = ps.make_organic_willow_tile(r, th["willow"], th["out_dark"], th["out_lit"], seed=tx * 17 + ty * 13)
            else:
                tile, ox, oy = ps.make_organic_pine_tile(r, th[kind], th["out_dark"], th["out_lit"], seed=tx * 23 + ty * 7)
            canvas.alpha_composite(tile, (tx - ox, ty + y_off - oy))

    return finalize_with_canopy_overlap(img, draw_trees), water_mask, path_mask


def build_kragdur_ext(theme_name, suffix):
    if theme_name == "glade":
        th = dict(
            grass_ramp=np.array([
                [20, 44, 34], [30, 60, 40], [44, 80, 48],
                [60, 102, 56], [82, 124, 66], [108, 148, 78],
            ], dtype=np.uint8),
            blade_dark=(24, 52, 36), blade_mid=(50, 90, 50), blade_hi=(96, 138, 72),
            path=dict(rim=(42, 48, 58), d=(66, 74, 86), b=(92, 100, 112), l=(118, 126, 138), ll=(146, 154, 166)),
            water=dict(
                abyss=(14, 38, 58), deep=(22, 58, 84), mid=(36, 88, 116),
                shallow=(54, 114, 120), shelf=(72, 122, 104),
                sky_lo=(72, 134, 160), sky_hi=(110, 174, 194), sky_peak=(152, 208, 222),
                foam=(210, 238, 244), bank_mud=(48, 42, 36), bank_wet=(32, 54, 42), back_refl=(12, 30, 44),
            ),
            pine=[(12, 28, 32), (20, 46, 44), (34, 70, 54), (56, 98, 68), (86, 128, 84)],
            spruce=[(14, 34, 30), (24, 56, 42), (40, 82, 56), (66, 112, 74), (102, 144, 92)],
            oak=[(18, 42, 32), (30, 68, 46), (48, 96, 60), (74, 128, 78), (110, 160, 100)],
            stone=dict(o=(22, 26, 34), dd=(46, 52, 64), d=(72, 78, 92), b=(100, 108, 120), l=(130, 138, 148), hl=(162, 170, 180)),
            moss=[(38, 72, 44), (66, 108, 52), (104, 142, 64)],
            out_dark=(12, 22, 26), out_lit=(28, 48, 38), forest_vignette=0.38,
        )
    else:
        th = dict(
            grass_ramp=np.array([
                [28, 62, 42], [42, 86, 52], [58, 110, 62],
                [78, 134, 72], [102, 158, 84], [128, 180, 98],
            ], dtype=np.uint8),
            blade_dark=(34, 72, 46), blade_mid=(66, 118, 64), blade_hi=(118, 168, 92),
            path=dict(rim=(56, 62, 72), d=(82, 90, 102), b=(110, 118, 130), l=(136, 144, 156), ll=(164, 172, 184)),
            water=dict(
                abyss=(16, 50, 76), deep=(24, 74, 106), mid=(38, 106, 136),
                shallow=(58, 132, 136), shelf=(76, 138, 116),
                sky_lo=(76, 154, 182), sky_hi=(118, 192, 212), sky_peak=(162, 222, 234),
                foam=(220, 246, 250), bank_mud=(60, 50, 40), bank_wet=(40, 70, 48), back_refl=(16, 40, 60),
            ),
            pine=[(14, 36, 36), (24, 60, 50), (40, 90, 62), (66, 120, 76), (102, 154, 96)],
            spruce=[(16, 42, 36), (30, 70, 52), (48, 100, 68), (78, 132, 86), (116, 168, 108)],
            oak=[(24, 56, 38), (42, 88, 54), (66, 124, 72), (98, 158, 92), (136, 192, 118)],
            stone=dict(o=(28, 30, 38), dd=(56, 62, 74), d=(84, 90, 104), b=(114, 120, 132), l=(144, 150, 160), hl=(176, 182, 190)),
            moss=[(46, 90, 48), (76, 128, 60), (118, 164, 78)],
            out_dark=(16, 30, 32), out_lit=(36, 64, 46), forest_vignette=0.25,
        )

    arr, _ = make_base_turf(th, seed=5501)
    yy, xx = np.mgrid[:H, :W]
    ramp = np.clip(yy[:, 0] / 28.0, 0.0, 1.0)

    # Exact pixel-locked fjord edges at y=0: left_bank[0]==468, right_bank[0]==1018!
    # Smooth quadratic ease-in so tangent at y=0 is vertical (matches y=840..863!)
    bank_ramp = np.clip(yy[:, 0] / 40.0, 0.0, 1.0) ** 2
    edge_n = value_noise(W, H, 32, seed=5521)
    left_bank = 468.0 + bank_ramp * (-20.0 * np.sin(yy[:, 0] / 95.0) - yy[:, 0] * 0.10 + (edge_n[:, 0] - 0.5) * 14.0)
    right_bank = 1018.0 + bank_ramp * (12.0 * np.sin(yy[:, 0] / 85.0) + yy[:, 0] * 0.04 + (edge_n[:, -1] - 0.5) * 10.0)
    water_mask = (xx >= left_bank[:, None]) & (xx <= right_bank[:, None])

    # East-Center cobblestone road exiting at exact x=1046 (span 1037..1055), zero offset at y=0
    road_cx = 1046.0 + bank_ramp * (yy[:, 0] * 0.14 + 10.0 * np.sin(yy[:, 0] / 64.0))
    path_mask = (np.abs(xx - road_cx[:, None]) <= 9.0) & (~water_mask)

    arr = paint_path_strip(arr, path_mask, th["path"], th, seed=5501, cobble=True)
    fjord_glints = (
        (560, 28), (680, 52), (820, 40), (910, 68),
        (610, 98), (760, 118), (880, 138), (690, 162),
        (520, 144), (955, 110),
    )
    arr = paint_river_strip(arr, water_mask, None, th["water"], seed=5501, fjord_mode=True, moss_cols=th["moss"], glints=fjord_glints)
    # Only blend grass & road at y=0 — NEVER smear fjord water/banks vertically!
    skip_water_zone = (xx >= (left_bank[:, None] - 2)) & (xx <= (right_bank[:, None] + 2))
    arr = blend_top_seam(arr, os.path.join(OUT, f"kragdur_composite_base{suffix}.png"), blend_rows=18, skip_mask=skip_water_zone)
    img = Image.fromarray(arr, "RGBA")

    # Handcrafted 16-bit fjord water shimmer: subtle horizontal wave ripples, deep shore reflections & cove lily pads!
    rng = random.Random(5519)
    d = ImageDraw.Draw(img, "RGBA")
    WCOL = th["water"]
    for _ in range(110):
        ry = rng.randint(10, H - 8)
        lb = int(left_bank[ry]) + 22
        rb = int(right_bank[ry]) - 22
        if rb <= lb + 24:
            continue
        rx = rng.randint(lb, rb - 16)
        rlen = rng.randint(8, 22)
        col = WCOL["deep"] if rng.random() < 0.72 else WCOL["mid"]
        alpha = rng.randint(95, 165)
        d.line([(rx, ry), (rx + rlen, ry)], fill=(col[0], col[1], col[2], alpha), width=1)
        if rng.random() < 0.35:
            d.line([(rx + 3, ry + 1), (rx + rlen - 3, ry + 1)], fill=(WCOL["sky_lo"][0], WCOL["sky_lo"][1], WCOL["sky_lo"][2], 65), width=1)
    # Subtle cove lily pads near the rocky west & east fjord banks
    for py, side in ((38, "L"), (86, "L"), (136, "L"), (54, "R"), (116, "R"), (158, "R")):
        px = int(left_bank[py]) + rng.randint(16, 34) if side == "L" else int(right_bank[py]) - rng.randint(16, 34)
        pr = rng.randint(4, 5)
        d.ellipse([px - pr, py - pr + 1, px + pr, py + pr], fill=(th["moss"][0][0], th["moss"][0][1], th["moss"][0][2], 235), outline=(12, 26, 32, 220))
        d.ellipse([px - pr + 1, py - pr + 1, px + pr - 2, py + pr - 2], fill=(th["moss"][1][0], th["moss"][1][1], th["moss"][1][2], 235))
        d.line([(px, py), (px + pr, py)], fill=(WCOL["deep"][0], WCOL["deep"][1], WCOL["deep"][2], 255))

    blades = [th["blade_dark"], th["blade_mid"], th["blade_hi"]]

    # Sparse, natural shoreline cattails & a few organic cove boulders (no vertical row!)
    for cy in (28, 76, 128, 168):
        lb = int(left_bank[cy])
        rb = int(right_bank[cy])
        ps.draw_cattail_clump(d, lb - 4, cy, 4, blades, th["water"]["back_refl"], seed=cy * 7)
        ps.draw_cattail_clump(d, rb + 4, cy + 8, 4, blades, th["water"]["back_refl"], seed=cy * 11)
    for by_b, side_b, br_b in ((54, "L", 7), (138, "L", 6), (92, "R", 7), (164, "R", 6)):
        bx_b = int(left_bank[by_b]) + 10 if side_b == "L" else int(right_bank[by_b]) - 10
        ps.draw_mossy_boulder(img, bx_b, by_b, br_b, th["stone"], th["moss"], blades, th["water"]["deep"], seed=by_b * 17, in_water=True, water_col=th["water"]["back_refl"])

    for _ in range(85):
        fx, fy = rng.randint(12, W - 12), rng.randint(12, H - 8)
        if not water_mask[fy, fx] and not path_mask[fy, fx]:
            ps._draw_fern_clump(d, fx, fy, blades)
    for _ in range(28):
        bx, by = rng.randint(18, W - 18), rng.randint(18, H - 14)
        if not water_mask[by, bx] and abs(bx - road_cx[by]) > 22:
            if rng.random() < 0.55:
                ps.draw_organic_bush(img, bx, by, th["spruce"][:4], th["out_dark"], th["out_lit"], (10, 18, 22), seed=bx * 17 + by, berries=(rng.random() < 0.35))
            else:
                ps.draw_mossy_boulder(img, bx, by, rng.randint(5, 9), th["stone"], th["moss"], blades, (12, 20, 24), seed=bx * 23 + by)

    trunk_cols = [(44, 30, 26), (68, 48, 38), (94, 68, 52)]
    trees = []
    for ty in range(14, H + 18, 22):
        for tx in range(10, W - 10, 24):
            jx = tx + rng.randint(-8, 8)
            jy = ty + rng.randint(-6, 6)
            cy_c = max(0, min(H - 1, jy))
            if (left_bank[cy_c] - 18) <= jx <= (right_bank[cy_c] + 18):
                continue
            if abs(jx - road_cx[cy_c]) < 24:
                continue
            if rng.random() < 0.88:
                r = rng.randint(14, 19)
                roll = rng.random()
                kind = "pine" if roll < 0.44 else ("spruce" if roll < 0.78 else "oak")
                trees.append((jy, jx, r, kind))
    trees.sort()

    def draw_trees(canvas, y_off):
        for ty, tx, r, kind in trees:
            if kind == "oak":
                tile, ox, oy = ps.make_organic_oak_tile(r, th["oak"], trunk_cols, th["out_dark"], th["out_lit"], seed=tx * 29 + ty * 11)
            else:
                tile, ox, oy = ps.make_organic_pine_tile(r, th[kind], th["out_dark"], th["out_lit"], seed=tx * 23 + ty * 7)
            canvas.alpha_composite(tile, (tx - ox, ty + y_off - oy))

    return finalize_with_canopy_overlap(img, draw_trees), water_mask, path_mask


def main():
    builders = [
        ("village", build_village_ext, 1101),
        ("elven", build_elven_ext, 2201),
        ("undercanopy", build_undercanopy_ext, 3301),
        ("duskhollow", build_duskhollow_ext, 4401),
        ("kragdur", build_kragdur_ext, 5501),
    ]
    for key, fn, seed in builders:
        for theme_name, suffix in (("glade", ""), ("sunlit", "_sunlit")):
            (img, tree_layer), water_mask, path_mask = fn(theme_name, suffix)
            out_path = os.path.join(OUT, f"{key}_south_ext{suffix}.png")
            img.save(out_path)
            if suffix == "":
                snow_img = make_snow_overlay(img, tree_layer, water_mask, path_mask, seed)
                snow_img.save(os.path.join(OUT, f"{key}_south_ext_snow.png"))
        print(f"Built southern extension for {key} (glade + sunlit + snow)")


if __name__ == "__main__":
    main()
