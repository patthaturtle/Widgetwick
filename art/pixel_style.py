"""Shared SpriteCook-inspired pixel-art styling helpers for all Widgetwick realms.

Provides:
  - Directional selective pixel outlines (softer lit top-left, deep shadowed bottom-right)
  - Organic notched pixel leaf-cluster foliage (oaks, pines, willows, bushes)
  - Gnarled root-flared trunks with moss & grass blades overlapping the base
  - Faceted mossy boulders & tall cattail/sedge reed clumps
  - Stepped pixel-art turf terrain with forest-border shadow pools & grass-blade seams
  - Natural grass encroachment along dirt/stone trails
  - Reusable 6-layer pixel water engine (Depth, Sky Light, Pixel-Shifted Reflections,
    Shallow Shelf + Damp Mud Shore + Lapping Dashes, Dark Mirrored Back Bank + Creeping
    Waterline, and Notched Lily Pads + Glints)
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def rgba(c, a=255):
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def erode_mask(mask_img, n=1):
    out = mask_img
    for _ in range(n):
        out = out.filter(ImageFilter.MinFilter(3))
    return out


def dilate_mask(mask_img, n=1):
    out = mask_img
    for _ in range(n):
        out = out.filter(ImageFilter.MaxFilter(3))
    return out


def alpha_over_np(dst, src):
    """Alpha-composite an RGBA uint8 numpy array `src` over opaque RGBA `dst`."""
    sa = src[:, :, 3:4].astype(np.float32) / 255.0
    out = dst.copy()
    out[:, :, :3] = (
        dst[:, :, :3].astype(np.float32) * (1.0 - sa)
        + src[:, :, :3].astype(np.float32) * sa
    ).astype(np.uint8)
    out[:, :, 3] = 255
    return out


def add_selective_outline(img, dark_col, lit_col):
    """Directional 1px outline: softer dark tone on sunlit top-left, deep on bottom-right."""
    a = np.asarray(img)
    solid = a[:, :, 3] > 20
    up = np.roll(solid, 1, axis=0)
    dn = np.roll(solid, -1, axis=0)
    lt = np.roll(solid, 1, axis=1)
    rt = np.roll(solid, -1, axis=1)
    up[0, :] = False
    dn[-1, :] = False
    lt[:, 0] = False
    rt[:, -1] = False
    rim = (~solid) & (up | dn | lt | rt)
    is_lit = rim & (dn | rt) & ~(up | lt)
    out = a.copy()
    out[rim] = rgba(dark_col)
    out[is_lit] = rgba(lit_col)
    return Image.fromarray(out)


def draw_leaf_cluster(arr, cx, cy, rx, ry, ramp, np_rng, light_bias=0.0):
    """Paint one irregular, notched pixel-art leaf cluster (replaces smooth geometric spheres)."""
    h, w, _ = arr.shape
    x0 = max(1, int(cx - rx - 3))
    x1 = min(w - 2, int(cx + rx + 3))
    y0 = max(1, int(cy - ry - 3))
    y1 = min(h - 2, int(cy + ry + 3))
    if x1 <= x0 or y1 <= y0:
        return

    n_tufts = max(5, int((rx + ry) * 0.9))
    tufts = []
    for i in range(n_tufts):
        ang = (2.0 * math.pi * i) / n_tufts + float(np_rng.uniform(-0.35, 0.35))
        dist = float(np_rng.uniform(0.18, 0.72))
        tx = cx + math.cos(ang) * rx * dist
        ty = cy + math.sin(ang) * ry * dist
        tr = float(np_rng.uniform(2.0, max(2.6, min(rx, ry) * 0.56)))
        tufts.append((tx, ty, tr))
    tufts.append((cx, cy, max(2.2, min(rx, ry) * 0.62)))

    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    mask = np.zeros_like(xx, dtype=bool)
    for tx, ty, tr in tufts:
        dx = np.abs(xx - tx) / tr
        dy = np.abs(yy - ty) / (tr * 0.88)
        mask |= (dx * dx + dy * dy + 0.18 * (dx + dy)) <= 1.08

    nx = (xx - cx) / max(1.0, float(rx))
    ny = (yy - cy) / max(1.0, float(ry))
    lit = 0.52 - 0.34 * nx - 0.42 * ny + light_bias
    noise = np_rng.uniform(-0.14, 0.14, size=lit.shape)
    if noise.shape[1] > 1:
        noise[:, 1:] = 0.65 * noise[:, 1:] + 0.35 * noise[:, :-1]
    val = np.clip(lit + noise, 0.0, 0.999)

    n_c = len(ramp)
    idx = np.clip((val * n_c).astype(np.int32), 0, n_c - 1)
    bot_edge = mask & ~np.roll(mask, -1, axis=0)
    bot_edge[-1, :] = mask[-1, :]
    idx = np.where(bot_edge, np.maximum(0, idx - 1), idx)

    ramp_arr = np.array([rgba(c) for c in ramp], dtype=np.uint8)
    sub = arr[y0:y1 + 1, x0:x1 + 1]
    sub[mask] = ramp_arr[idx[mask]]


def make_organic_oak_tile(r, ramp, trunk_cols, out_dark, out_lit, seed, is_apple=False, crown_stretch=1.0, trunk_ratio=0.95):
    """Build a SpriteCook-inspired clustered deciduous crown tile."""
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    tw = int(r * 4.4 * crown_stretch) + 14
    th_img = int(r * 4.8) + 16
    ox, oy = tw // 2, th_img - 5

    tile = Image.new('RGBA', (tw, th_img), (0, 0, 0, 0))
    arr = np.asarray(tile).copy()

    trunk_h = int(r * trunk_ratio)
    ccx = ox + rng.uniform(-1.0, 1.0)
    ccy = oy - trunk_h - r * 0.85

    back_lobes = [
        (-0.62 * crown_stretch, 0.24, 0.54, 0.44, -0.26),
        (0.62 * crown_stretch, 0.22, 0.56, 0.44, -0.34),
        (0.0, 0.36, 0.66, 0.44, -0.32),
        (-0.32 * crown_stretch, 0.42, 0.48, 0.36, -0.24),
        (0.35 * crown_stretch, 0.40, 0.48, 0.36, -0.36),
    ]
    for lx, ly, rx, ry, lb in back_lobes:
        draw_leaf_cluster(
            arr,
            ccx + lx * r + rng.uniform(-1.2, 1.2),
            ccy + ly * r + rng.uniform(-1.0, 1.0),
            rx * r, ry * r, ramp, np_rng, light_bias=lb,
        )

    mid_lobes = [
        (-0.68 * crown_stretch, -0.06, 0.54, 0.46, -0.02),
        (0.66 * crown_stretch, -0.04, 0.54, 0.46, -0.18),
        (-0.26 * crown_stretch, 0.14, 0.58, 0.46, 0.02),
        (0.28 * crown_stretch, 0.16, 0.56, 0.46, -0.14),
        (0.0, -0.06, 0.64, 0.50, 0.04),
    ]
    for lx, ly, rx, ry, lb in mid_lobes:
        draw_leaf_cluster(
            arr,
            ccx + lx * r + rng.uniform(-1.4, 1.4),
            ccy + ly * r + rng.uniform(-1.2, 1.2),
            rx * r, ry * r, ramp, np_rng, light_bias=lb,
        )

    branch_y = int(ccy + r * 0.42)
    branch_x = int(ccx + rng.choice((-2, -1, 0, 1)))
    if 2 <= branch_y < th_img - 2 and 2 <= branch_x < tw - 2:
        arr[branch_y - 1:branch_y + 2, branch_x:branch_x + 2] = rgba(trunk_cols[0])
        arr[branch_y, branch_x + 1] = rgba(trunk_cols[min(1, len(trunk_cols) - 1)])

    top_lobes = [
        (-0.42 * crown_stretch, -0.44, 0.50, 0.42, 0.22),
        (0.18 * crown_stretch, -0.52, 0.52, 0.42, 0.14),
        (-0.12 * crown_stretch, -0.62, 0.48, 0.38, 0.26),
        (0.46 * crown_stretch, -0.30, 0.42, 0.36, -0.02),
    ]
    for lx, ly, rx, ry, lb in top_lobes:
        draw_leaf_cluster(
            arr,
            ccx + lx * r + rng.uniform(-1.2, 1.2),
            ccy + ly * r + rng.uniform(-1.0, 1.0),
            rx * r, ry * r, ramp, np_rng, light_bias=lb,
        )

    solid = arr[:, :, 3] > 0
    for _ in range(int(r * 1.1)):
        sx = int(ccx + rng.uniform(-r * 0.85, r * 0.25))
        sy = int(ccy + rng.uniform(-r * 0.95, -r * 0.08))
        if 1 <= sx < tw - 2 and 1 <= sy < th_img - 2 and solid[sy, sx]:
            arr[sy, sx] = rgba(ramp[-1])
            if rng.random() < 0.55 and solid[sy, sx + 1]:
                arr[sy, sx + 1] = rgba(ramp[-1])

    for _ in range(int(r * 0.7)):
        sx = int(ccx + rng.uniform(-r * 0.7, r * 0.75))
        sy = int(ccy + rng.uniform(-r * 0.2, r * 0.65))
        if 1 <= sx < tw - 2 and 1 <= sy < th_img - 2 and solid[sy, sx]:
            arr[sy, sx] = rgba(ramp[0])
            if solid[sy, sx + 1]:
                arr[sy, sx + 1] = rgba(ramp[0])

    tile = Image.fromarray(arr)
    if is_apple:
        td = ImageDraw.Draw(tile)
        apple_pts = [
            (-6, -4, (216, 48, 42)), (-2, -8, (238, 178, 56)), (4, -5, (216, 48, 42)),
            (-8, 1, (206, 42, 38)), (0, 1, (226, 58, 46)), (7, 1, (238, 178, 56)),
            (-4, 5, (216, 50, 42)), (4, 5, (206, 42, 38)),
        ]
        for ax_o, ay_o, ac_o in apple_pts:
            ax_p, ay_p = int(ccx + ax_o), int(ccy + ay_o)
            td.rectangle([ax_p, ay_p, ax_p + 2, ay_p + 2], fill=rgba(ac_o))
            td.point((ax_p, ay_p), fill=rgba((255, 224, 176)))

    tile = add_selective_outline(tile, out_dark, out_lit)
    return tile, ox, oy


def draw_gnarled_trunk(d, x, y, r, trunk_cols, moss_cols, blade_cols, seed, trunk_ratio=0.92):
    """Draw a grounded, root-flared tree trunk with moss specks and overlapping grass blades."""
    rng = random.Random(seed)
    th = max(6, int(r * trunk_ratio))
    lean = rng.choice((-1, 0, 0, 1))
    c0 = trunk_cols[0]
    c1 = trunk_cols[min(1, len(trunk_cols) - 1)]
    c2 = trunk_cols[min(2, len(trunk_cols) - 1)]
    c3 = trunk_cols[min(3, len(trunk_cols) - 1)]

    for dy in range(th + 1):
        t = dy / max(1.0, float(th))
        cx = x + int(round((1.0 - t) * lean))
        hw = 2 + (1 if t > 0.62 else 0) + (1 if t > 0.85 else 0)
        d.line([(cx - hw, y - th + dy), (cx + hw, y - th + dy)], fill=rgba(c1))
        d.point((cx - hw + 1, y - th + dy), fill=rgba(c2))
        if t < 0.7 and dy % 2 == 0:
            d.point((cx - hw, y - th + dy), fill=rgba(c3))
        d.point((cx + hw, y - th + dy), fill=rgba(c0))
        if hw >= 3:
            d.point((cx + hw - 1, y - th + dy), fill=rgba(c0))
        if dy % 3 == 1:
            d.point((cx, y - th + dy), fill=rgba(c0))

    d.line([(x - 5, y + 1), (x - 2, y)], fill=rgba(c0))
    d.point((x - 4, y), fill=rgba(c2))
    d.line([(x + 2, y), (x + 5, y + 1)], fill=rgba(c0))
    d.point((x + 3, y), fill=rgba(c1))
    d.point((x - 3, y - 1), fill=rgba(moss_cols[min(1, len(moss_cols) - 1)]))
    for gx, gc in ((x - 4, blade_cols[1]), (x - 1, blade_cols[2]), (x + 2, blade_cols[0]), (x + 4, blade_cols[1])):
        d.point((gx, y + 1), fill=rgba(blade_cols[0]))
        d.point((gx, y), fill=rgba(gc))


def make_organic_pine_tile(r, pine_ramp, out_dark, out_lit, seed, tiers=5, trunk_h=6):
    """Layered, drooping pixel-art spruce/pine with feathery scalloped boughs."""
    rng = random.Random(seed)
    tw, th_img = r * 4 + 10, r * 5 + 12
    ox, oy = tw // 2, th_img - 5
    tile = Image.new('RGBA', (tw, th_img), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    n_c = len(pine_ramp)
    c0 = pine_ramp[0]
    c1 = pine_ramp[min(1, n_c - 1)]
    c2 = pine_ramp[min(2, n_c - 1)]
    c3 = pine_ramp[min(3, n_c - 1)]
    c4 = pine_ramp[min(4, n_c - 1)]

    for i in range(tiers):
        ty = oy - trunk_h - i * int(r * 0.44)
        half = max(3, int(r * (0.98 - i * (0.76 / max(2, tiers)))))
        top = ty - int(r * 0.78)
        td.polygon([(ox - half, ty), (ox, top), (ox + half, ty)], fill=rgba(c0))
        td.polygon([(ox - half + 1, ty - 1), (ox, top + 1), (ox + half - 1, ty - 1)], fill=rgba(c1))
        td.polygon([(ox - half + 1, ty - 2), (ox, top + 1), (ox + 1, ty - 2)], fill=rgba(c2))
        td.polygon([(ox - max(2, half // 2), ty - 3), (ox - 1, top + 2), (ox - 1, ty - 3)], fill=rgba(c3))
        for sx in range(-half, half + 1, 3):
            drop = 2 if abs(sx) < half - 2 else 1
            col = c3 if sx < -2 else (c2 if sx <= 1 else c1)
            td.rectangle([ox + sx - 1, ty - 2, ox + sx + 1, ty + drop], fill=rgba(col))
            td.point((ox + sx, ty + drop + 1), fill=rgba(c0))
            if sx < 0 and rng.random() < 0.65:
                td.point((ox + sx - 1, ty - 2), fill=rgba(c4))
    tile = add_selective_outline(tile, out_dark, out_lit)
    return tile, ox, oy


def make_organic_willow_tile(r, willow_ramp, out_dark, out_lit, seed):
    """Lush cascading weeping willow with clustered crown and swaying pixel frond curtains."""
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    tw, th_img = r * 4 + 12, r * 5 + 12
    ox, oy = tw // 2, th_img - 5
    tile = Image.new('RGBA', (tw, th_img), (0, 0, 0, 0))
    arr = np.asarray(tile).copy()
    th = int(r * 0.82)
    ccx, ccy = ox, oy - th - r + 5
    for lx, ly, rx, ry, lb in (
        (-0.52, -0.06, 0.56, 0.44, 0.08),
        (0.52, -0.04, 0.56, 0.44, -0.14),
        (0.0, -0.42, 0.62, 0.48, 0.16),
        (-0.22, 0.08, 0.52, 0.40, 0.04),
        (0.24, 0.10, 0.52, 0.40, -0.12),
    ):
        draw_leaf_cluster(arr, ccx + lx * r, ccy + ly * r, rx * r, ry * r, willow_ramp, np_rng, light_bias=lb)
    tile = Image.fromarray(arr)
    td = ImageDraw.Draw(tile)
    for vx_o in range(-r + 1, r, 2):
        vlen = int(r * (1.02 - abs(vx_o) / float(r * 1.8))) + rng.randint(2, 5)
        vx_p = int(ccx + vx_o)
        vy_start = int(ccy + 1 + rng.randint(-1, 2))
        sway = 1 if vx_o > 2 else (-1 if vx_o < -2 else 0)
        c_main = willow_ramp[3] if vx_o < -2 else (willow_ramp[2] if vx_o < 4 else willow_ramp[1])
        c_hi = willow_ramp[4] if vx_o < 0 else willow_ramp[3]
        td.line([(vx_p, vy_start), (vx_p + sway, vy_start + vlen)], fill=rgba(willow_ramp[0]), width=2)
        td.line([(vx_p, vy_start), (vx_p + sway, vy_start + vlen - 1)], fill=rgba(c_main), width=1)
        if vx_o % 4 == 0:
            td.point((vx_p, vy_start + vlen - 2), fill=rgba(c_hi))
    tile = add_selective_outline(tile, out_dark, out_lit)
    return tile, ox, oy


def draw_organic_bush(ground, bx, by, ramp, out_dark, out_lit, shadow_col, seed, berries=False):
    """SpriteCook-style rich multi-cluster pixel shrub with dark crevices & leaf tips."""
    np_rng = np.random.default_rng(seed)
    gd = ImageDraw.Draw(ground)
    gd.ellipse([bx - 9, by + 1, bx + 10, by + 7], fill=rgba(shadow_col, 155))
    bt = Image.new('RGBA', (24, 18), (0, 0, 0, 0))
    arr = np.asarray(bt).copy()
    for lx, ly, rx, ry, lb in (
        (7, 11, 5.2, 4.0, -0.18),
        (16, 11, 5.4, 4.0, -0.28),
        (11, 10, 5.8, 4.5, -0.06),
        (8, 7, 4.8, 3.8, 0.16),
        (14, 7, 4.6, 3.6, 0.02),
        (11, 5, 4.2, 3.2, 0.24),
    ):
        draw_leaf_cluster(arr, lx, ly, rx, ry, ramp, np_rng, light_bias=lb)
    bt = Image.fromarray(arr)
    if berries:
        bd = ImageDraw.Draw(bt)
        bcol = (218, 74, 78) if seed % 2 == 0 else (240, 212, 104)
        for px_, py_ in ((7, 7), (12, 6), (15, 10), (9, 11)):
            bd.point((px_, py_), fill=rgba(bcol))
            bd.point((px_, py_ + 1), fill=rgba(ramp[0]))
    bt = add_selective_outline(bt, out_dark, out_lit)
    ground.alpha_composite(bt, (bx - 12, by - 11))
    gd = ImageDraw.Draw(ground)
    for gx in (bx - 6, bx - 1, bx + 5):
        if 0 <= gx < ground.width and 0 <= by + 4 < ground.height:
            gd.point((gx, by + 4), fill=rgba(ramp[1]))
            gd.point((gx, by + 3), fill=rgba(ramp[min(3, len(ramp) - 1)]))


def draw_mossy_boulder(ground, rx, ry, r, stone, moss, blade_cols, shadow_col, seed, in_water=False, water_col=None):
    """Faceted pixel-art boulder with mossy green cap, dark crevices & overlapping grass/water."""
    rng = random.Random(seed)
    gd = ImageDraw.Draw(ground)
    rw = int(r * 1.45) + 2
    rh = max(3, int(r * 0.95) + 1)
    if in_water and water_col is not None:
        gd.ellipse([rx - rw - 1, ry + 1, rx + rw + 1, ry + rh + 3], fill=rgba(water_col, 200))
    else:
        gd.ellipse([rx - rw, ry, rx + rw + 2, ry + rh + 2], fill=rgba(shadow_col, 155))

    bt = Image.new('RGBA', (rw * 2 + 6, rh * 2 + 6), (0, 0, 0, 0))
    cx, cy = rw + 3, rh + 3
    bd = ImageDraw.Draw(bt)
    pts = [
        (cx - rw, cy + 1),
        (cx - rw + 1, cy - rh + 2),
        (cx - rw // 3, cy - rh),
        (cx + rw // 2, cy - rh + 1),
        (cx + rw, cy - 1),
        (cx + rw - 1, cy + rh - 1),
        (cx, cy + rh),
        (cx - rw + 2, cy + rh - 1),
    ]
    bd.polygon(pts, fill=rgba(stone['d']))
    lit_pts = [
        (cx - rw + 1, cy),
        (cx - rw + 2, cy - rh + 2),
        (cx - rw // 3, cy - rh + 1),
        (cx + rw // 2 - 1, cy - rh + 2),
        (cx + 1, cy + 1),
        (cx - rw // 2, cy + 2),
    ]
    bd.polygon(lit_pts, fill=rgba(stone['b']))
    bd.line([(cx - rw // 2, cy - rh + 1), (cx + rw // 3, cy - rh + 1)], fill=rgba(stone['l']))
    bd.point((cx - rw // 3, cy - rh + 2), fill=rgba(stone['hl']))
    bd.line([(cx - rw + 3, cy + rh - 1), (cx + rw - 2, cy + rh - 1)], fill=rgba(stone['dd']))
    bd.point((cx + 1, cy), fill=rgba(stone['dd']))
    if r >= 4:
        for mx in range(cx - rw + 2, cx + rw // 2):
            if rng.random() < 0.78:
                my = cy - rh + 1 + (0 if mx < cx else 1)
                bd.point((mx, my), fill=rgba(moss[min(1, len(moss) - 1)]))
                if rng.random() < 0.55:
                    bd.point((mx, my + 1), fill=rgba(moss[0]))
                if mx < cx and rng.random() < 0.45:
                    bd.point((mx, my), fill=rgba(moss[min(2, len(moss) - 1)]))
    bt = add_selective_outline(bt, stone['o'], stone['dd'])
    ground.alpha_composite(bt, (rx - cx, ry - cy))
    if in_water:
        gd.line([(rx - rw, ry + rh), (rx + rw - 1, ry + rh)], fill=rgba((184, 224, 222), 180))
    else:
        for gx in (rx - rw + 1, rx - 1, rx + rw - 2):
            if 0 <= gx < ground.width and 0 <= ry + rh < ground.height:
                gd.point((gx, ry + rh), fill=rgba(blade_cols[0]))
                gd.point((gx, ry + rh - 1), fill=rgba(blade_cols[2]))


def draw_cattail_clump(d, cx, cy, count, blade_cols, back_refl, seed):
    """Tall varied reeds & cattails rising from water/shoreline."""
    rng = random.Random(seed)
    blade_d, blade_m, blade_h = blade_cols
    for i in range(count):
        bx = cx + (i - count // 2) * 2 + rng.randint(-1, 1)
        by = cy + rng.randint(-1, 1)
        h_stalk = rng.randint(7, 13)
        lean = rng.choice((-2, -1, 0, 1, 2))
        col = blade_m if i % 2 == 0 else blade_h
        d.point((bx, by + 1), fill=rgba(back_refl))
        d.line([(bx, by), (bx + lean, by - h_stalk)], fill=rgba(blade_d))
        d.line([(bx, by - 2), (bx + lean, by - h_stalk)], fill=rgba(col))
        if i % 2 == 0 and h_stalk >= 9:
            tx = bx + int(lean * 0.85)
            ty = by - h_stalk + 2
            d.rectangle([tx, ty - 2, tx + 1, ty + 1], fill=rgba((96, 56, 36)))
            d.point((tx, ty - 2), fill=rgba((146, 94, 58)))


def build_stepped_turf(W, H, n, forest_light, grass_ramp, tuft_noise, forest_vignette,
                       blade_dark, blade_mid, blade_hi, fcols, rng,
                       clump_count=950, flower_count=180, flower_y_min=90):
    """Build organic stepped pixel-art turf with forest-edge shadow pools, seam blades & wildflowers."""
    t = np.clip((n - 0.18) / 0.62, 0.0, 1.0)
    t = np.clip(
        t * (1.0 - forest_vignette * (1.0 - forest_light)) - 0.30 * (1.0 - forest_light),
        0.0, 1.0,
    )
    band_f = t * (len(grass_ramp) - 1) + (tuft_noise - 0.5) * 0.42
    idx = np.clip(np.round(band_f).astype(np.int32), 0, len(grass_ramp) - 1)
    g = grass_ramp[idx].copy()

    # Step-edge pixel grass blades poking across turf band seams
    up_idx = np.roll(idx, 1, axis=0)
    seam = (idx > up_idx) & (rng.random((H, W)) < 0.38)
    ys_s, xs_s = np.nonzero(seam)
    for y_s, x_s in zip(ys_s, xs_s):
        if y_s >= 2:
            c_hi = grass_ramp[idx[y_s, x_s]]
            g[y_s - 1, x_s] = c_hi
            if rng.random() < 0.45:
                g[y_s - 2, x_s] = c_hi

    # Clustered contextual grass blade tufts
    for _ in range(clump_count):
        cx = int(rng.integers(6, W - 6))
        cy = int(rng.integers(6, H - 6))
        local_band = int(idx[cy, cx])
        c_base = grass_ramp[max(0, local_band - 1)]
        c_tip = grass_ramp[min(len(grass_ramp) - 1, local_band + 1)]
        n_blades = int(rng.integers(2, 5))
        for _b in range(n_blades):
            bx = cx + int(rng.integers(-3, 4))
            by = cy + int(rng.integers(-2, 3))
            if 3 <= bx < W - 3 and 3 <= by < H - 3:
                g[by, bx] = c_base
                g[by - 1, bx] = c_tip
                if rng.random() < 0.6:
                    g[by - 1, bx - 1] = c_tip
                if rng.random() < 0.45:
                    g[by - 2, bx + (1 if rng.random() < 0.5 else -1)] = c_tip

    # Wildflower & fern clusters
    if fcols and flower_count > 0:
        for _ in range(flower_count):
            cx = int(rng.integers(32, W - 32))
            cy = int(rng.integers(flower_y_min, H - 52))
            fc = fcols[int(rng.integers(0, len(fcols)))]
            for _ in range(int(rng.integers(3, 7))):
                x = cx + int(rng.integers(-6, 7))
                y = cy + int(rng.integers(-4, 5))
                if 3 <= x < W - 3 and 3 <= y < H - 3:
                    g[y + 1, x] = blade_dark
                    g[y + 1, x - 1] = blade_mid
                    g[y, x] = fc
    return g, idx


def apply_path_encroachment(arr, path_mask, blade_dark, blade_mid, blade_hi, rng):
    """Poke organic grass tufts slightly over the edges of dirt/stone roads."""
    H, W = path_mask.shape
    south_edge = (~path_mask) & np.roll(path_mask, 1, axis=0)
    north_edge = (~path_mask) & np.roll(path_mask, -1, axis=0)
    arr[north_edge, :3] = (arr[north_edge, :3] * 0.80).astype(np.uint8)

    ys_se, xs_se = np.nonzero(south_edge)
    for y_s, x_s in zip(ys_se, xs_se):
        if rng.random() < 0.34 and y_s >= 2:
            arr[y_s - 1, x_s] = rgba(blade_mid)
            if rng.random() < 0.45:
                arr[y_s - 2, x_s] = rgba(blade_hi)

    ys_ne, xs_ne = np.nonzero(north_edge)
    for y_n, x_n in zip(ys_ne, xs_ne):
        if rng.random() < 0.24 and y_n + 1 < H:
            arr[y_n + 1, x_n] = rgba(blade_dark)


def apply_six_layer_water(ground_arr, water_mask, WCOL, wn, wn_fine,
                          sky_mask_1=None, sky_mask_2=None,
                          deep_mask=None, abyss_mask=None,
                          refl_blobs=(), pad_list=(), moss_cols=None,
                          glints=(), skip_refl_rects=()):
    """Apply SpriteCook's 6-layer water system cleanly onto an RGBA ground numpy array.

    Returns (new_ground_arr, bands) so callers can add custom pier/bridge reflections or props.
    """
    H, W = water_mask.shape
    yy_g, xx_g = np.mgrid[0:H, 0:W]
    wm_img = Image.fromarray((water_mask * 255).astype(np.uint8))

    bands = [water_mask]
    cur = wm_img
    for _ in range(18):
        cur = erode_mask(cur)
        bands.append(np.asarray(cur) > 0)

    # Layer 1: Depth
    layer1 = np.zeros((H, W, 4), dtype=np.uint8)
    layer1[water_mask] = rgba(WCOL['mid'])
    if deep_mask is None:
        deep_mask = bands[6]
    if abyss_mask is None:
        abyss_mask = bands[12] & (wn < 0.62)
    layer1[water_mask & deep_mask] = rgba(WCOL['deep'])
    layer1[water_mask & abyss_mask] = rgba(WCOL['abyss'])

    # Layer 2: Sky light mirror (smooth calm interior + organic liquid edge feathering, no horizontal barcode stripes!)
    layer2 = np.zeros((H, W, 4), dtype=np.uint8)
    edge_shimmer = (wn_fine > 0.46) & (np.sin(yy_g * 0.65 + wn * 5.0) > -0.35)
    if sky_mask_1 is not None:
        sm1 = water_mask & sky_mask_1
        sm1_core = np.asarray(erode_mask(Image.fromarray((sm1 * 255).astype(np.uint8)), 2)) > 0
        layer2[sm1 & (sm1_core | edge_shimmer)] = rgba(WCOL['sky_lo'], 190)
    if sky_mask_2 is not None:
        sm2 = water_mask & sky_mask_2
        sm2_core = np.asarray(erode_mask(Image.fromarray((sm2 * 255).astype(np.uint8)), 2)) > 0
        layer2[sm2 & (sm2_core | edge_shimmer)] = rgba(WCOL['sky_hi'], 205)

    # Layer 4: Shallow shelf + damp dark bank + static shore lapping dashes
    layer4 = np.zeros((H, W, 4), dtype=np.uint8)
    shallow_band = water_mask & ~bands[5]
    shelf_inner = water_mask & ~bands[3]
    layer4[shallow_band] = rgba(WCOL['shallow'], 190)
    layer4[shelf_inner] = rgba(WCOL['shelf'], 200)
    ring1 = (np.asarray(dilate_mask(wm_img, 1)) > 0) & ~water_mask
    ring2 = (np.asarray(dilate_mask(wm_img, 2)) > 0) & ~water_mask & ~ring1
    ring3 = (np.asarray(dilate_mask(wm_img, 4)) > 0) & ~water_mask & ~ring1 & ~ring2
    layer4[ring1] = rgba(WCOL['bank_mud'], 235)
    layer4[ring2 & (wn_fine < 0.68)] = rgba(WCOL['bank_wet'], 215)
    layer4[ring2 & (wn_fine >= 0.68)] = rgba(WCOL['bank_mud'], 175)
    layer4[ring3 & (wn_fine < 0.55)] = rgba(WCOL['bank_wet'], 115)
    lap_y = water_mask & ~bands[2] & np.roll(~water_mask, -2, axis=0)
    lap_dash = lap_y & (((xx_g // 4 + yy_g) % 3) == 0) & (wn_fine > 0.35)
    layer4[lap_dash] = rgba(WCOL['foam'], 185)

    # Layer 5: Dark mirrored back bank & creeping waterline
    layer5 = np.zeros((H, W, 4), dtype=np.uint8)
    land_above = np.roll(~water_mask, 1, axis=0) | np.roll(~water_mask, 2, axis=0) | np.roll(~water_mask, 3, axis=0)
    land_above2 = np.roll(~water_mask, 4, axis=0) | np.roll(~water_mask, 5, axis=0)
    land_left = np.roll(~water_mask, 1, axis=1) | np.roll(~water_mask, 2, axis=1)
    land_right = np.roll(~water_mask, -1, axis=1) | np.roll(~water_mask, -2, axis=1)
    back_deep = water_mask & (land_above | land_left | land_right)
    back_soft = water_mask & land_above2 & ~back_deep & (wn_fine < 0.68)
    layer5[back_deep] = rgba(WCOL['back_refl'], 210)
    layer5[back_soft] = rgba(WCOL['back_refl'], 135)
    waterline_1px = water_mask & ~bands[1]
    layer5[waterline_1px & (wn_fine < 0.72)] = rgba(WCOL['back_refl'], 200)

    out = alpha_over_np(ground_arr, layer1)
    out = alpha_over_np(out, layer2)
    out = alpha_over_np(out, layer4)
    out = alpha_over_np(out, layer5)

    # Layer 3: Pixel-shifted reflections
    if refl_blobs:
        l3 = np.zeros((H, W, 4), dtype=np.uint8)
        for rcx, rcy, rrx, rry, rcol in refl_blobs:
            for ry in range(max(0, rcy - rry), min(H, rcy + rry + 1)):
                row_shift = int(round(math.sin(ry * 0.72 + rcx * 0.05) * 2.0))
                dy_n = (ry - rcy) / max(1.0, float(rry))
                if abs(dy_n) > 1.0:
                    continue
                span = int(rrx * math.sqrt(max(0.0, 1.0 - dy_n * dy_n)))
                wob = int(round(math.sin(ry * 1.9 + rcx) * 3.0))
                x_a = max(0, rcx - span + row_shift + wob)
                x_b = min(W - 1, rcx + span + row_shift - wob // 2)
                if abs(dy_n) > 0.72 and (ry % 2 == 0):
                    continue
                al = int(150 * (1.0 - 0.45 * abs(dy_n)))
                for rx_i in range(x_a, x_b + 1):
                    if water_mask[ry, rx_i]:
                        skip = False
                        for sx0, sy0, sx1, sy1 in skip_refl_rects:
                            if sx0 <= rx_i <= sx1 and sy0 <= ry <= sy1:
                                skip = True
                                break
                        if not skip:
                            l3[ry, rx_i] = (rcol[0], rcol[1], rcol[2], al)
        out = alpha_over_np(out, l3)

    # Layer 6: Notched lily pads & crisp pixel glints
    if pad_list or glints:
        l6_im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        l6d = ImageDraw.Draw(l6_im)
        mc = moss_cols or [(44, 78, 44), (72, 112, 50), (108, 144, 60)]
        for lx, ly, lr, has_flower in pad_list:
            l6d.ellipse([lx - lr, ly - lr // 2 + 1, lx + lr, ly + lr // 2 + 2], fill=rgba(WCOL['back_refl'], 210))
            l6d.ellipse([lx - lr, ly - lr // 2, lx + lr, ly + lr // 2 + 1], fill=rgba(mc[0]))
            l6d.ellipse([lx - lr + 1, ly - lr // 2, lx + lr - 1, ly + lr // 2], fill=rgba(mc[1]))
            l6d.point((lx - 1, ly - lr // 2 + 1), fill=rgba(mc[2]))
            l6d.line([(lx, ly), (lx + lr, ly - 1)], fill=rgba(WCOL['mid']))
            if has_flower:
                fcol = (234, 148, 178) if (lx + ly) % 2 == 0 else (242, 234, 198)
                l6d.rectangle([lx - 1, ly - 2, lx + 1, ly], fill=rgba(fcol))
                l6d.point((lx, ly - 1), fill=rgba((255, 246, 242)))
        for gx, gy in glints:
            l6d.rectangle([gx, gy, gx + 1, gy], fill=rgba(WCOL['foam'], 215))
            l6d.point((gx + 2, gy + 1), fill=rgba(WCOL['sky_peak'], 160))
        out = alpha_over_np(out, np.asarray(l6_im))

    return out, bands


def paint_smooth_river_flow(out, river_mask, river_cx_arr, WCOL, wn, wn_fine):
    """Add delicate, low-contrast downstream current flow to vertical rivers
    without horizontal stripes or bright blocky sky-sheen patches."""
    H, W = river_mask.shape
    yy_g, xx_g = np.mgrid[0:H, 0:W]
    rm_img = Image.fromarray((river_mask * 255).astype(np.uint8))
    inner2 = np.asarray(erode_mask(rm_img, 2)) > 0
    inner3 = np.asarray(erode_mask(rm_img, 3)) > 0
    inner4 = np.asarray(erode_mask(rm_img, 4)) > 0

    dx_c = xx_g.astype(np.float32) - river_cx_arr
    wob = (wn - 0.5) * 6.5 + np.sin(yy_g * 0.055) * 1.8
    flow_d = dx_c + wob

    # Subtle translucent sunlit water lift & sinuous downstream current threads
    soft_band = inner2 & (flow_d > -1.5) & (flow_d < 7.5) & (wn > 0.34)
    thread_1 = inner3 & (np.abs(flow_d - 2.2) < 1.05) & (np.sin(yy_g * 0.13 + wn * 5.0) > -0.10)
    thread_2 = inner4 & (np.abs(flow_d + 3.0) < 0.85) & (np.sin(yy_g * 0.16 + wn * 6.0 + 2.1) > 0.25)

    layer = np.zeros((H, W, 4), dtype=np.uint8)
    layer[soft_band] = rgba(WCOL['sky_lo'], 52)
    layer[thread_1] = rgba(WCOL['sky_lo'], 98)
    layer[thread_2] = rgba(WCOL['shallow'], 80)

    fleck = thread_1 & (wn_fine > 0.68) & ((yy_g % 9) < 2)
    layer[fleck] = rgba(WCOL['sky_hi'], 128)
    return alpha_over_np(out, layer)


def ground_building_foundation(comp, x0, y0, bw, bh, path_mask, blade_dark, blade_mid, blade_hi, skip_grass=False):
    """Add cool contact shadow underneath a building and optional creeping grass tufts along its base."""
    W, H = comp.size
    sh_a = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_a)
    sd.rounded_rectangle([x0 + 3, y0 + 5, x0 + bw + 4, y0 + bh + 5], radius=3, fill=(14, 28, 26, 95))
    comp = Image.alpha_composite(comp, sh_a)
    if not skip_grass:
        cd = ImageDraw.Draw(comp)
        b_rng = random.Random(x0 * 7 + y0)
        for gx in range(x0 + 4, x0 + bw - 4, 9):
            if b_rng.random() < 0.65:
                gy = y0 + bh - 1
                if 2 <= gx < W - 2 and 2 <= gy < H - 2 and (path_mask is None or not path_mask[gy, gx]):
                    cd.point((gx, gy + 1), fill=rgba(blade_dark))
                    cd.point((gx, gy), fill=rgba(blade_mid))
                    if b_rng.random() < 0.5:
                        cd.point((gx, gy - 1), fill=rgba(blade_hi))
    return comp


# ---------------------------------------------------------------------------
# Handcrafted Pixel-Art Roads & Plazas (replaces blobby noise camo paths!)
# ---------------------------------------------------------------------------
def paint_crafted_dirt_road(arr, path_mask, P, blade_dark, blade_mid, blade_hi,
                            stone_pal, rng, cobble_count=260):
    """Render structured, walked-on dirt roads with worn center tracks, fine soil grain,
    inset weathered stepping flagstones, edge pebbles & encroaching grass tufts."""
    H, W = path_mask.shape
    p_img = Image.fromarray((path_mask * 255).astype(np.uint8))
    d1 = np.asarray(erode_mask(p_img, 1)) > 0
    d2 = np.asarray(erode_mask(p_img, 2)) > 0
    d4 = np.asarray(erode_mask(p_img, 4)) > 0
    d6 = np.asarray(erode_mask(p_img, 6)) > 0

    # Fine-grained 1-2px soil texture (never giant camo blobs!)
    grain = rng.random((H, W))
    # Subtle 2px horizontal soil streak smoothing
    grain[:, 1:] = 0.62 * grain[:, 1:] + 0.38 * grain[:, :-1]

    # 1. Distance-from-edge worn earth profile
    arr[path_mask] = rgba(P['d'])
    arr[d1] = rgba(P['b'])
    # Outer shoulder dampening & subtle broken north rim
    rim = path_mask & ~d1
    north_rim = path_mask & ~np.roll(path_mask, 1, axis=0)
    arr[rim & (grain < 0.52)] = rgba(P['d'])
    arr[north_rim & (grain < 0.62)] = rgba(P['rim'])

    # Fine mid-band soil speckling
    mid_band = d1 & ~d4
    arr[mid_band & (grain < 0.22)] = rgba(P['d'])
    arr[mid_band & (grain > 0.80)] = rgba(P['l'])

    # Walked-on compacted center track (d4+): warmer sun-baked earth with fine grit
    arr[d4 & (grain > 0.36)] = rgba(P['l'])
    arr[d6 & (grain > 0.64)] = rgba(P['ll'])
    arr[d4 & (grain < 0.14)] = rgba(P['b'])

    # 2. Inset weathered stepping flagstones embedded organically along the trail!
    ys_c, xs_c = np.nonzero(d2)
    if len(xs_c) > 0 and cobble_count > 0:
        # Spatial hash grid so stepping stones never overlap awkwardly
        placed = set()
        order = rng.permutation(len(xs_c))
        placed_n = 0
        s_d = stone_pal['d']
        s_b = stone_pal['b']
        s_l = stone_pal['l']
        for idx_o in order:
            if placed_n >= cobble_count:
                break
            sx, sy = int(xs_c[idx_o]), int(ys_c[idx_o])
            cell = (sx // 11, sy // 11)
            if cell in placed:
                continue
            # Prefer stones near junctions/wider road areas or spaced organically along path
            sw = int(rng.integers(4, 8))
            sh = int(rng.integers(3, 5))
            x0, y0 = sx - sw // 2, sy - sh // 2
            x1, y1 = x0 + sw, y0 + sh
            if x0 < 2 or y0 < 2 or x1 >= W - 2 or y1 >= H - 2:
                continue
            if not np.all(d1[y0:y1 + 1, x0:x1 + 1]):
                continue
            placed.add(cell)
            placed_n += 1
            # Subtle warm-earth-blended flagstone (harmonizes with dirt instead of stark grey!)
            mix_f = 0.58
            c_base = tuple(int(s_b[i] * mix_f + P['b'][i] * (1.0 - mix_f)) for i in range(3))
            c_hi = tuple(int(s_l[i] * mix_f + P['ll'][i] * (1.0 - mix_f)) for i in range(3))
            c_sh = tuple(int(s_d[i] * 0.65 + P['rim'][i] * 0.35) for i in range(3))
            # Soft chamfered rectangle stone
            arr[y0:y1, x0 + 1:x1 - 1] = rgba(c_base)
            arr[y0 + 1:y1 - 1, x0:x1] = rgba(c_base)
            # Top-left sunlit bevel
            arr[y0, x0 + 1:x1 - 1] = rgba(c_hi)
            arr[y0 + 1, x0] = rgba(c_hi)
            # Dark soil recess beneath bottom edge
            arr[y1, x0 + 1:x1 - 1] = rgba(c_sh)
            arr[y0 + 1:y1, x1 - 1] = rgba(c_sh)

    # 3. Embedded sunlit gravel pebbles tucked near shoulders & mid-trail
    ys_p, xs_p = np.nonzero(d1)
    if len(xs_p) > 0:
        for i_p in rng.choice(len(xs_p), min(420, len(xs_p)), replace=False):
            xp, yp = int(xs_p[i_p]), int(ys_p[i_p])
            arr[yp, xp] = rgba(P['ll'])
            if yp + 1 < H and path_mask[yp + 1, xp]:
                arr[yp + 1, xp] = rgba(P['rim'])

    # 4. Natural overhanging grass tufts along both borders
    apply_path_encroachment(arr, path_mask, blade_dark, blade_mid, blade_hi, rng)


def paint_crafted_cobble_road(arr, path_mask, P, blade_dark, blade_mid, blade_hi, moss_cols, rng):
    """Render hand-laid irregular mossy slate cobblestones across an entire road network."""
    H, W = path_mask.shape
    p_img = Image.fromarray((path_mask * 255).astype(np.uint8))
    d1 = np.asarray(erode_mask(p_img, 1)) > 0
    d3 = np.asarray(erode_mask(p_img, 3)) > 0

    # Deep weathered mortar bed across entire road silhouette
    arr[path_mask] = rgba(P['rim'])

    # Lay staggered irregular cobblestone courses inside path_mask
    py_rng = random.Random(409)
    tones = (P['d'], P['b'], P['b'], P['l'])
    row_h = 5
    y = 0
    row_i = 0
    while y < H - 1:
        # Quick skip if this horizontal strip has no road pixels
        y_end = min(H, y + row_h)
        if not np.any(path_mask[y:y_end]):
            y += row_h
            row_i += 1
            continue
        x = -(row_i % 2) * 3
        while x < W:
            sw = py_rng.choice((6, 7, 8, 9))
            x0 = max(0, x)
            x1 = min(W - 1, x + sw - 2)
            y0 = y
            y1 = min(H - 1, y + row_h - 2)
            if x1 - x0 >= 3 and y1 - y0 >= 2:
                sub_mask = path_mask[y0:y1 + 1, x0:x1 + 1]
                # Only paint stone where majority fits cleanly inside road
                if int(np.count_nonzero(sub_mask)) >= ((x1 - x0 + 1) * (y1 - y0 + 1)) * 0.65:
                    # Slightly brighter/worn stones along road center (d3)
                    cy_m = (y0 + y1) // 2
                    cx_m = (x0 + x1) // 2
                    if d3[cy_m, cx_m]:
                        tone = py_rng.choice((P['b'], P['l'], P['b']))
                    else:
                        tone = py_rng.choice(tones)
                    hi = P['ll'] if tone == P['l'] else P['l']
                    sh = P['d'] if tone != P['d'] else P['rim']

                    # Fill stone clipped to road mask
                    for yy in range(y0, y1 + 1):
                        for xx in range(x0, x1 + 1):
                            if not path_mask[yy, xx]:
                                continue
                            # Slight chamfer on corners for rounded cobble feel
                            if (yy == y0 or yy == y1) and (xx == x0 or xx == x1):
                                continue
                            if yy == y0 or (xx == x0 and yy == y0 + 1):
                                arr[yy, xx] = rgba(hi)
                            elif yy == y1 or xx == x1:
                                arr[yy, xx] = rgba(sh)
                            else:
                                arr[yy, xx] = rgba(tone)
                    # Occasional hairline stone crack
                    if py_rng.random() < 0.14 and x0 + 2 < x1:
                        cx_c = py_rng.randint(x0 + 1, x1 - 1)
                        if path_mask[y0 + 1, cx_c]:
                            arr[y0 + 1, cx_c] = rgba(P['rim'])
                    # Creeping alpine moss specks tucked into outer shoulder mortar seams
                    if not d3[cy_m, cx_m] and py_rng.random() < 0.42:
                        my = min(H - 1, y1 + 1)
                        mx = min(W - 1, x0 + 1)
                        if path_mask[my, mx]:
                            arr[my, mx] = rgba(moss_cols[1])
                            if mx + 1 < W and path_mask[my, mx + 1]:
                                arr[my, mx + 1] = rgba(moss_cols[0])
            x += sw
        y += row_h
        row_i += 1

    # Soft overhanging grass blades hugging cobblestone edges
    apply_path_encroachment(arr, path_mask, blade_dark, blade_mid, blade_hi, rng)


def draw_crafted_plaza(ground, px0, py0, px1, py1, paver_tones, mortar_col, moss_cols,
                       blade_cols, center_xy=None, center_r=0, warm_glow=False, seed=3):
    """Draw a hand-chiseled ashlar flagstone plaza with worn foot-traffic halo,
    radial inlaid medallion around center_xy, weathered cracks, mossy border seams & grass curb."""
    d = ImageDraw.Draw(ground, 'RGBA')
    srnd = random.Random(seed)
    W, H = ground.size

    # Stepped organic perimeter mask (softly notched corners instead of sterile rounded box)
    def in_plaza(x, y):
        if x < px0 or x > px1 or y < py0 or y > py1:
            return False
        # Trim outer 6px corners diagonally with organic jitter
        dx = min(x - px0, px1 - x)
        dy = min(y - py0, py1 - y)
        return (dx + dy) >= 7

    # Deep mortar foundation bed with cool ground shadow along south/east curb
    sh_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sh_layer)
    shd.rounded_rectangle([px0 + 1, py0 + 2, px1 + 3, py1 + 4], radius=7, fill=(14, 24, 22, 85))
    ground.alpha_composite(sh_layer)
    d = ImageDraw.Draw(ground, 'RGBA')

    d.rounded_rectangle([px0 - 1, py0 - 1, px1 + 1, py1 + 1], radius=7, fill=rgba(mortar_col))

    # Staggered weathered ashlar flagstone courses
    row_h = 7
    y = py0
    row = 0
    while y < py1 - 1:
        x = px0 - (row % 2) * 5
        while x < px1:
            sw = srnd.choice((8, 9, 10, 11, 13))
            x0 = max(px0, x)
            x1 = min(px1, x + sw - 2)
            y1 = min(py1, y + row_h - 2)
            cx_s, cy_s = (x0 + x1) // 2, (y + y1) // 2
            if x1 - x0 >= 3 and y1 - y >= 3 and in_plaza(cx_s, cy_s):
                base_tone = srnd.choice(paver_tones)
                # Worn lighter foot-traffic halo around central landmark!
                dist_c = 999.0
                if center_xy is not None:
                    dist_c = math.hypot(cx_s - center_xy[0], cy_s - center_xy[1])
                if center_xy is not None and center_r + 6 < dist_c < center_r + 34:
                    tone = tuple(min(255, int(v * 1.07)) for v in base_tone)
                elif warm_glow and center_xy is not None and dist_c <= center_r + 22:
                    tone = (
                        min(255, int(base_tone[0] * 1.24 + 14)),
                        min(255, int(base_tone[1] * 1.12 + 4)),
                        min(255, int(base_tone[2] * 0.96)),
                    )
                else:
                    tone = base_tone

                hi = tuple(min(255, int(v * 1.15)) for v in tone)
                sh = tuple(max(0, int(v * 0.78)) for v in tone)
                d.rectangle([x0, y, x1, y1], fill=rgba(tone))
                # Chamfered top-left bevel & bottom-right recess
                d.line([(x0 + 1, y), (x1 - 1, y)], fill=rgba(hi))
                d.line([(x0, y + 1), (x0, y1 - 1)], fill=rgba(hi))
                d.line([(x0 + 1, y1), (x1, y1)], fill=rgba(sh))
                d.line([(x1, y + 1), (x1, y1)], fill=rgba(sh))
                # Subtle chamfer corners showing dark mortar
                d.point((x0, y), fill=rgba(mortar_col))
                d.point((x1, y1), fill=rgba(mortar_col))

                # Subtle weather crack on ~14% of flagstones
                if srnd.random() < 0.14 and x1 - x0 >= 6:
                    kx = srnd.randint(x0 + 2, x1 - 2)
                    d.line([(kx, y + 1), (kx + 1, y + 3)], fill=rgba(mortar_col))

                # Moss tucked into outer curb mortar joints
                near_edge = (x0 <= px0 + 10 or x1 >= px1 - 10 or y <= py0 + 8 or y1 >= py1 - 10)
                if near_edge and srnd.random() < 0.44:
                    d.point((x0, y1 + 1 if y1 + 1 <= py1 else y1), fill=rgba(moss_cols[1]))
                    d.point((x0 + 1, y1 + 1 if y1 + 1 <= py1 else y1), fill=rgba(moss_cols[0]))
            x += sw
        y += row_h
        row += 1

    # Ornamental radial cut-stone medallion ring around central fountain/bonfire
    if center_xy is not None and center_r > 0:
        mcx, mcy = center_xy
        outer_r = center_r + 12
        inner_r = center_r + 4
        ring_tone = tuple(min(255, int(v * 1.12)) for v in paver_tones[0])
        ring_hi = tuple(min(255, int(v * 1.22)) for v in paver_tones[0])
        d.ellipse([mcx - outer_r, mcy - outer_r + 3, mcx + outer_r, mcy + outer_r - 3],
                  outline=rgba(mortar_col), width=2)
        d.ellipse([mcx - outer_r + 1, mcy - outer_r + 4, mcx + outer_r - 1, mcy + outer_r - 4],
                  outline=rgba(ring_tone), width=4)
        d.arc([mcx - outer_r + 1, mcy - outer_r + 4, mcx + outer_r - 1, mcy + outer_r - 4],
              195, 345, fill=rgba(ring_hi), width=1)
        for deg in range(0, 360, 30):
            rad = math.radians(deg)
            rx1 = mcx + int(inner_r * math.cos(rad))
            ry1 = mcy + int((inner_r - 2) * math.sin(rad))
            rx2 = mcx + int(outer_r * math.cos(rad))
            ry2 = mcy + int((outer_r - 3) * math.sin(rad))
            d.line([(rx1, ry1), (rx2, ry2)], fill=rgba(mortar_col))

    # Overhanging grass tufts creeping onto the plaza perimeter curb
    for gx in range(px0 + 8, px1 - 8, 11):
        if srnd.random() < 0.52:
            d.point((gx, py1 + 1), fill=rgba(blade_cols[0]))
            d.point((gx, py1), fill=rgba(blade_cols[1]))
            d.point((gx + 1, py1), fill=rgba(blade_cols[2]))
        if srnd.random() < 0.42:
            d.point((gx, py0), fill=rgba(blade_cols[0]))
            d.point((gx, py0 - 1), fill=rgba(blade_cols[1]))
    for gy in range(py0 + 8, py1 - 8, 12):
        if srnd.random() < 0.45:
            d.point((px0, gy), fill=rgba(blade_cols[1]))
            d.point((px0 - 1, gy), fill=rgba(blade_cols[0]))
        if srnd.random() < 0.45:
            d.point((px1, gy), fill=rgba(blade_cols[1]))
            d.point((px1 + 1, gy), fill=rgba(blade_cols[0]))


# --------------------------------------------------------------------------
# 8. Building Grounding Pass (Hard-Pixel Shadow + Frayed Dirt Apron + Corner Clumps)
# --------------------------------------------------------------------------
def paint_building_dirt_apron(
    ground_im, x0, y0, bw, bh,
    dirt_tones, blade_cols, seed=1,
    water_mask=None, pad_x=6, pad_top=3, pad_bot=8,
):
    """Paint an organic, softly-rounded trampled-earth apron focused around the
    south front doorway and lower flanks of a building. Lush meadow grass hugs
    the rear (north) and upper side walls cleanly with zero protruding back dirt,
    while encroaching grass patches and tufts break up the lower front edges."""
    W, H = ground_im.size
    rng = random.Random(seed)
    d = ImageDraw.Draw(ground_im, 'RGBA')

    cx = x0 + bw * 0.5
    cy = y0 + bh * 0.5
    # Keep rear (north) wall completely free of protruding dirt; taper sides softly toward front
    eff_pad_x_front = max(1.5, pad_x * 0.58)
    eff_pad_bot = max(3.5, pad_bot * 0.82)
    hy_top = max(4.0, bh * 0.5 - 4.0)  # stays cleanly inside rear wall so grass touches the back!
    hy_bot = bh * 0.5 + eff_pad_bot
    corner_r = min(15.0, min(bw * 0.5, hy_top) * 0.38)

    bx0 = max(0, int(x0 - pad_x - 4))
    bx1 = min(W - 1, int(x0 + bw + pad_x + 4))
    by0 = max(0, int(y0 + 2))
    by1 = min(H - 1, int(y0 + bh + pad_bot + 7))

    c_b = dirt_tones['b']
    c_l = dirt_tones['l']
    c_d = dirt_tones['d']
    c_edge = dirt_tones.get('edge', c_d)

    # Multi-frequency spatial phases so front & lower side edges undulate organically
    p1x, p1y = rng.uniform(0.0, math.tau), rng.uniform(0.0, math.tau)
    p2x, p2y = rng.uniform(0.0, math.tau), rng.uniform(0.0, math.tau)
    p3 = rng.uniform(0.0, math.tau)

    # Generate organic encroaching grass patches along lower corners, lower sides & front flanks
    grass_patches = []  # (gx, gy, rx, ry)
    # 1. Soften lower-left and lower-right corners with grassy encroachments
    for gx, gy in (
        (x0 + rng.uniform(-2, 6),      y0 + bh + rng.uniform(-2, 4)),
        (x0 + bw + rng.uniform(-6, 2), y0 + bh + rng.uniform(-2, 4)),
    ):
        if rng.random() < 0.88:
            grass_patches.append((gx, gy, rng.uniform(6.5, 11.5), rng.uniform(4.5, 8.0)))

    # 2. Lower side-wall grass encroachments
    for side_x in (x0 - rng.uniform(0.0, eff_pad_x_front), x0 + bw + rng.uniform(0.0, eff_pad_x_front)):
        grass_patches.append((
            side_x + rng.uniform(-1.5, 1.5),
            y0 + bh * rng.uniform(0.55, 0.88),
            rng.uniform(4.0, 7.0),
            rng.uniform(6.0, 11.0),
        ))

    # 3. Lower front flanks (strictly outside centered doorway abs(dx) > 18)
    for side_sign in (-1, 1):
        flank_w = bw * 0.5 - 18.0
        if flank_w >= 12.0 and rng.random() < 0.85:
            fx = cx + side_sign * rng.uniform(20.0, bw * 0.5 - 2.0)
            fy = y0 + bh + rng.uniform(1.0, eff_pad_bot + 1.5)
            grass_patches.append((fx, fy, rng.uniform(6.5, 12.0), rng.uniform(4.0, 6.5)))

    # Small grass tuft spots along the softened lower perimeter + 1-2 tucked against the mossy back wall
    tuft_spots = []
    for gx, gy, rx, ry in grass_patches:
        if rng.random() < 0.65:
            tx = int(round(gx + rng.uniform(-rx * 0.35, rx * 0.35)))
            ty = int(round(gy + rng.uniform(-ry * 0.35, ry * 0.35)))
            if tx < x0 + 2 or tx > x0 + bw - 2 or ty > y0 + bh - 2:
                tuft_spots.append((tx, ty))
    # Subtle grass tuft tucked naturally along the grassy rear wall
    if rng.random() < 0.70:
        tuft_spots.append((int(round(x0 + bw * rng.uniform(0.18, 0.82))), int(y0 - 1)))

    for py in range(by0, by1 + 1):
        dy = py - cy
        # Taper side apron width from 0 at the rear half to eff_pad_x_front along the lower front half
        y_frac = max(0.0, min(1.0, (py - (y0 + bh * 0.35)) / max(1.0, bh * 0.55)))
        hx = bw * 0.5 - 1.5 + (eff_pad_x_front + 1.5) * y_frac
        hy = hy_bot if dy > 0 else hy_top
        for px in range(bx0, bx1 + 1):
            if water_mask is not None and water_mask[py, px]:
                continue
            dx = px - cx
            # Natural worn doorway flare on south side
            door_flare = 0.0
            if dy > bh * 0.30 and abs(dx) < 22:
                door_flare = 3.5 * (1.0 - abs(dx) / 22.0)

            # Spatial multi-octave wobble (smooth organic curve, damped to 0 toward rear)
            wob_x = (2.4 * math.sin(py * 0.11 + p1y) + 1.3 * math.cos(py * 0.23 + p2y)) * y_frac
            wob_y = (2.4 * math.sin(px * 0.09 + p1x) + 1.3 * math.cos(px * 0.21 + p2x)) if dy > 0 else 0.0
            clump = 1.2 * math.sin((px // 2) * 0.45 + (py // 2) * 0.37 + p3)

            qx = abs(dx) - (hx - corner_r + wob_x * 0.85)
            qy = abs(dy) - (hy + door_flare - corner_r + wob_y * 0.75)
            sd = math.hypot(max(0.0, qx), max(0.0, qy)) + min(0.0, max(qx, qy)) - corner_r + clump

            # Carve back dirt where encroaching grass patches creep over the apron edge
            outside_house = (px < x0 - 1 or px > x0 + bw + 1 or py < y0 - 1 or py > y0 + bh + 1)
            in_doorstep = (py > y0 + bh - 2 and abs(dx) < 16)
            if outside_house and not in_doorstep:
                for gx, gy, rx, ry in grass_patches:
                    pd = math.hypot((px - gx) / rx, (py - gy) / ry)
                    if pd < 1.15:
                        sd += (1.15 - pd) * 6.5

            if sd > 2.0:
                continue

            h_fine = (((px * 73856093) ^ (py * 19349663) ^ (seed * 83492791)) & 0xFF) / 255.0
            h_clump = ((((px // 2) * 5381) ^ ((py // 2) * 9187) ^ (seed * 1337)) & 0xFF) / 255.0

            if sd <= -1.4:
                if h_fine < 0.14:
                    col = c_d
                elif h_fine > 0.86:
                    col = c_l
                else:
                    col = c_b
                d.point((px, py), fill=rgba(col))
            elif sd <= 0.6:
                edge_p = 0.72 - (sd + 1.4) * 0.24
                if h_clump * 0.65 + h_fine * 0.35 < edge_p:
                    col = c_d if h_fine < 0.45 else c_edge
                    d.point((px, py), fill=rgba(col))
            elif sd <= 2.0:
                if h_clump < 0.22 and h_fine < 0.35:
                    d.point((px, py), fill=rgba(c_edge))

    # Paint tiny organic grass-patch tufts & moss cushions right over the softened perimeter edges
    c_g0 = blade_cols[0]
    c_g1 = blade_cols[min(1, len(blade_cols) - 1)]
    c_g2 = blade_cols[min(2, len(blade_cols) - 1)]
    for tx, ty in tuft_spots:
        if tx < 3 or tx >= W - 3 or ty < 3 or ty >= H - 3:
            continue
        if water_mask is not None and water_mask[ty, tx]:
            continue
        kind = rng.random()
        if kind < 0.55:
            d.ellipse([tx - 2, ty - 1, tx + 2, ty + 1], fill=rgba(c_g0))
            d.line([(tx - 1, ty), (tx + 1, ty)], fill=rgba(c_g1))
            d.point((tx, ty - 1), fill=rgba(c_g2))
            if rng.random() < 0.6:
                d.point((tx - 1, ty - 2), fill=rgba(c_g1))
                d.point((tx + 1, ty - 2), fill=rgba(c_g2))
        else:
            d.line([(tx - 2, ty + 1), (tx + 2, ty + 1)], fill=rgba(c_g0))
            d.point((tx - 2, ty), fill=rgba(c_g1))
            d.point((tx, ty), fill=rgba(c_g1))
            d.point((tx, ty - 1), fill=rgba(c_g2))
            d.point((tx + 2, ty), fill=rgba(c_g1))
            d.point((tx + 2, ty - 1), fill=rgba(c_g2))


def stamp_hard_pixel_shadow(
    ground_im, sprite_im, x0, y0,
    off=(4, 5), shadow_col=(14, 28, 24, 118),
):
    """Composite a crisp hard-pixel directional cast shadow (no blur, light from top-left)."""
    W, H = ground_im.size
    a_arr = np.asarray(sprite_im)[:, :, 3]
    mask = a_arr >= 140
    sh = np.zeros((sprite_im.height, sprite_im.width, 4), dtype=np.uint8)
    sh[mask] = shadow_col
    sh_im = Image.fromarray(sh, 'RGBA')

    sx = int(round(x0 + off[0]))
    sy = int(round(y0 + off[1]))
    # Clipped alpha composite onto ground_im
    src_x0 = max(0, -sx)
    src_y0 = max(0, -sy)
    dst_x0 = max(0, sx)
    dst_y0 = max(0, sy)
    cw = min(sh_im.width - src_x0, W - dst_x0)
    ch = min(sh_im.height - src_y0, H - dst_y0)
    if cw > 0 and ch > 0:
        ground_im.alpha_composite(sh_im, (dst_x0, dst_y0), (src_x0, src_y0, src_x0 + cw, src_y0 + ch))


def _draw_grass_clump(d, cx, by, blade_cols, rng):
    """Crisp 3-5px tall hand-pixeled grass tuft overlapping a wall base."""
    c_d, c_m, c_h = blade_cols[0], blade_cols[1], blade_cols[2]
    d.line([(cx - 3, by + 1), (cx + 3, by + 1)], fill=rgba(c_d))
    blades = [(-3, 3, -1), (-1, 5, 0), (0, 4, 0), (2, 5, 1), (3, 3, 1)]
    for bx, bh, lean in blades:
        if rng.random() < 0.18:
            continue
        for k in range(bh):
            px = cx + bx + (lean if k >= bh - 2 else 0)
            py = by - k
            col = c_d if k == 0 else (c_h if k >= bh - 1 else c_m)
            d.point((px, py), fill=rgba(col))


def _draw_flower_clump(d, cx, by, blade_cols, flower_cols, rng):
    """Bushy pixel herb & wildflower clump tucked against a building corner."""
    c_d, c_m, c_h = blade_cols[0], blade_cols[1], blade_cols[2]
    d.ellipse([cx - 4, by - 2, cx + 4, by + 2], fill=rgba(c_d))
    d.ellipse([cx - 3, by - 4, cx + 3, by + 1], fill=rgba(c_m))
    d.point((cx - 2, by - 3), fill=rgba(c_h))
    d.point((cx + 1, by - 4), fill=rgba(c_h))
    fcol = rng.choice(flower_cols)
    for fx, fy in ((-2, -2), (1, -3), (3, -1)):
        if rng.random() < 0.78:
            d.point((cx + fx, by + fy), fill=rgba(fcol))


def _draw_mossy_corner_rock(d, cx, by, rock_cols, moss_cols, outl=(26, 22, 24)):
    """Small outlined mossy foundation stone hugging a building wall base."""
    r_d, r_b, r_l = rock_cols[0], rock_cols[1], rock_cols[2]
    d.ellipse([cx - 4, by - 3, cx + 4, by + 2], fill=rgba(r_d), outline=rgba(outl))
    d.ellipse([cx - 3, by - 3, cx + 2, by], fill=rgba(r_b))
    d.line([(cx - 2, by - 2), (cx + 1, by - 2)], fill=rgba(r_l))
    d.point((cx - 2, by - 3), fill=rgba(moss_cols[1]))
    d.point((cx - 1, by - 3), fill=rgba(moss_cols[0]))
    d.point((cx + 2, by - 2), fill=rgba(moss_cols[1]))


def _draw_fern_clump(d, cx, by, blade_cols):
    """Compact 3-frond pixel woodland fern tucked in front of a foundation corner."""
    c_d, c_m, c_h = blade_cols[0], blade_cols[1], blade_cols[2]
    d.rectangle([cx - 2, by, cx + 2, by + 1], fill=rgba(c_d))
    for dx, dy in ((-4, -3), (-2, -4), (0, -5), (2, -4), (4, -3)):
        d.line([(cx, by), (cx + dx, by + dy)], fill=rgba(c_m))
        d.point((cx + dx, by + dy), fill=rgba(c_h))


def draw_building_grounding_clumps(
    ground_im, x0, y0, bw, bh,
    blade_cols, moss_cols, rock_cols, flower_cols,
    seed=1, door_half=18, depth=None, outl=(26, 22, 24),
):
    """Place foreground grass tufts, ferns, wildflowers & mossy rocks right over lower wall corners."""
    rng = random.Random(seed)
    mid_x = x0 + bw * 0.5
    base_y = y0 + bh - 1

    # Pick 1-2 spots on left side of doorway and 1-2 on right side (strictly clear of doorway!)
    left_max = int(mid_x - door_half - 6)
    right_min = int(mid_x + door_half + 6)
    placements = []  # (cx, by, kind)

    if left_max > x0 + 6:
        lx1 = x0 + rng.randint(3, min(11, max(3, left_max - x0)))
        placements.append((lx1, base_y, rng.choice(('grass', 'rock', 'fern', 'flower'))))
        if left_max - lx1 >= 12 and rng.random() < 0.72:
            lx2 = min(left_max, lx1 + rng.randint(9, 15))
            placements.append((lx2, base_y, rng.choice(('grass', 'flower', 'grass'))))

    if x0 + bw - 6 > right_min:
        rx1 = x0 + bw - rng.randint(4, min(12, max(4, (x0 + bw) - right_min)))
        placements.append((rx1, base_y, rng.choice(('rock', 'grass', 'flower', 'fern'))))
        if rx1 - right_min >= 12 and rng.random() < 0.72:
            rx2 = max(right_min, rx1 - rng.randint(9, 15))
            placements.append((rx2, base_y, rng.choice(('grass', 'fern', 'flower'))))

    # Occasional side-wall edge tuft near lower-left or lower-right flank
    if bh >= 48 and rng.random() < 0.65:
        side_x = (x0 - 1) if rng.random() < 0.5 else (x0 + bw)
        side_y = y0 + bh - rng.randint(10, 22)
        placements.append((side_x, side_y, rng.choice(('grass', 'rock'))))

    def _paint_all(td):
        for idx_p, (px_c, py_c, kind) in enumerate(placements):
            prng = random.Random(seed * 31 + idx_p * 17)
            if kind == 'grass':
                _draw_grass_clump(td, px_c, py_c, blade_cols, prng)
            elif kind == 'flower':
                _draw_flower_clump(td, px_c, py_c, blade_cols, flower_cols, prng)
            elif kind == 'rock':
                _draw_mossy_corner_rock(td, px_c, py_c, rock_cols, moss_cols, outl=outl)
            else:
                _draw_fern_clump(td, px_c, py_c, blade_cols)

    gd = ImageDraw.Draw(ground_im, 'RGBA')
    _paint_all(gd)
    if depth is not None and placements:
        # Also place front-wall corner clumps into DepthBank at base_y = y0 + bh - 1
        # so they stay cleanly IN FRONT of the lifted south front wall (z = y0 + bh - 2)!
        with depth.capture_region(x0 - 8, y0 + bh - 28, x0 + bw + 8, y0 + bh + 6, base_y=y0 + bh - 1, snow=False) as (_im, od):
            _paint_all(od)


def load_oga_exp1_prop(name):
    """Load a crisp 1:1 16x16-scale interior prop from OpenGameArt RPG Indoor Expansion 1.

    Same artist, outline weight, and warm-oak palette as OGA_Baseline_Indoor.
    Returns an RGBA PIL Image cropped tightly to the requested prop.
    """
    import os
    if not hasattr(load_oga_exp1_prop, '_sheet'):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        p = os.path.join(root, 'app', 'addons', 'OGA_Indoor_Exp1', 'rpg_indoor_expansion1.png')
        im = Image.open(p).convert('RGBA')
        arr = np.asarray(im).copy()
        mag = (arr[:, :, 0] > 240) & (arr[:, :, 1] < 15) & (arr[:, :, 2] > 240)
        arr[mag, 3] = 0
        load_oga_exp1_prop._sheet = Image.fromarray(arr)
    boxes = {
        'banner_blue':    (112,  38, 128,  61),  # 16x23 royal blue & gold wall tapestry
        'banner_green':   (128,  38, 144,  61),  # 16x23 emerald & gold Celtic tapestry
        'banner_red':     (144,  38, 160,  61),  # 16x23 crimson & gold wall tapestry
        'rug_purple':     (  0,  97,  47, 128),  # 47x31 ornate royal purple & gold rug
        'cup_tea':        (  3, 133,  15, 143),  # 12x10 saucer & teacup
        'book_open_face': ( 16, 132,  31, 144),  # 15x12 face-down open book
        'jug_small':      ( 36, 131,  45, 144),  #  9x13 stoneware pitcher
        'book_open':      ( 48, 132,  63, 144),  # 15x12 open illuminated book
        'plate_single':   (  0, 150,  15, 160),  # 15x10 ceramic dinner plate
        'plate_stack':    ( 17, 147,  32, 160),  # 15x13 stacked dinner plates
        'bowl_stew':      (  2, 164,  14, 174),  # 12x10 bowl of stew/berries
        'bowl_porridge':  ( 18, 164,  30, 174),  # 12x10 bowl of broth/porridge
        'bottle_red':     ( 37, 155,  44, 174),  #  7x19 red wine bottle
        'bottle_green':   ( 53, 155,  60, 174),  #  7x19 green wine/herb bottle
        'flask_round':    (  4, 178,  13, 191),  #  9x13 glass potion flask
        'vial_tall':      ( 21, 179,  28, 191),  #  7x12 tall alchemist vial
        'candlestick':    ( 37, 176,  44, 192),  #  7x16 brass candlestick
        'book_closed':    ( 51, 178,  62, 192),  # 11x14 closed leather-bound tome
        'amphora':        ( 64, 168,  80, 192),  # 16x24 earthenware storage amphora
        'table_banquet':  ( 82, 161, 126, 192),  # 44x31 heavy oak banquet table
        'plant_fern':     (128, 166, 144, 192),  # 16x26 potted green herb/fern
        'plant_flowers':  (150, 166, 169, 192),  # 19x26 potted blooming flowers
    }
    return load_oga_exp1_prop._sheet.crop(boxes[name])



