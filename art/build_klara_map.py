#!/usr/bin/env python3
"""
Generates Klara's hand-inked Cartographer's Map of the Known Lands (1280x800, 2x supersampled).
Features cohesive fantasy geography:
  - The Great Widgetwick Lake (expansive central-north alpine lake & fjord crossing)
  - Ironspine Mountains & Kragdûr Hold on the northern fjord cliffs
  - Widgetwick on the southern lakefront heartland
  - Duskhollow in the western alpine pine gorge
  - Imladris Glade in the southwestern golden river valley & Starlight Lagoon
  - The Under-Canopy beneath the southeastern giant-tree forest & glowing creek
  - Vilewick Under-Lair in the eastern obsidian crags with a hand-drawn subterranean cutaway inset
"""

import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "app", "assets", "klara_known_lands_map.png")

W, H = 1280, 800
S = 2  # 2x supersampling for crisp anti-aliased ink & watercolor!
SW, SH = W * S, H * S


def load_font(size, bold=False, italic=False):
    candidates = []
    if bold:
        candidates += [
            "/usr/share/fonts/noto/NotoSerif-Bold.ttf",
            "/usr/share/fonts/noto/NotoSerif-SemiBold.ttf",
            "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf",
        ]
    elif italic:
        candidates += [
            "/usr/share/fonts/noto/NotoSerif-Italic.ttf",
            "/usr/share/fonts/noto/NotoSerif-MediumItalic.ttf",
            "/usr/share/fonts/TTF/DejaVuSerif-Italic.ttf",
        ]
    else:
        candidates += [
            "/usr/share/fonts/noto/NotoSerif-Regular.ttf",
            "/usr/share/fonts/TTF/DejaVuSerif.ttf",
        ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, int(round(size * S)))
            except Exception:
                pass
    return ImageFont.load_default()


def pt(x, y):
    return (x * S, y * S)


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def sc(v):
    return int(round(v * S))


# Classic Tolkien / sepia cartographer ink palette
INK = (46, 33, 22, 255)
INK_SOFT = (74, 55, 38, 225)
INK_FAINT = (108, 86, 62, 130)
CRIMSON = (132, 42, 30, 255)
CRIMSON_DARK = (92, 28, 20, 255)
GOLD = (188, 146, 72, 255)
GOLD_LIGHT = (226, 194, 122, 255)
WATER_DEEP = (136, 168, 174, 240)
WATER_BASE = (162, 192, 196, 235)
WATER_SHORE = (194, 214, 212, 235)
WATER_INK = (76, 108, 118, 220)
PARCHMENT_HALO = (228, 212, 180, 210)


def make_parchment():
    """Rich aged vellum parchment with warm organic fiber grain, subtle fold creases, and soft vignette."""
    rng = np.random.default_rng(42)
    # Multi-octave smooth noise at low res -> upscale for organic parchment mottling
    base = np.zeros((SH, SW), dtype=np.float32)
    for grid_w, grid_h, weight in ((16, 10, 0.50), (48, 30, 0.30), (160, 100, 0.14), (480, 300, 0.06)):
        n = rng.uniform(-1.0, 1.0, size=(grid_h, grid_w)).astype(np.float32)
        im_n = Image.fromarray(((n + 1.0) * 127.5).astype(np.uint8), mode="L")
        im_n = im_n.resize((SW, SH), Image.BICUBIC)
        base += (np.asarray(im_n, dtype=np.float32) / 127.5 - 1.0) * weight

    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    nx = (xx / SW - 0.5) * 2.0
    ny = (yy / SH - 0.5) * 2.0
    edge = np.clip(np.maximum(np.abs(nx), np.abs(ny)), 0.0, 1.0)
    vignette = 1.0 - 0.20 * (edge ** 2.6)

    # Subtle vertical & horizontal antique map fold creases
    fold_x = np.exp(-((xx - SW * 0.50) / (6.0 * S)) ** 2) * 0.045
    fold_y = np.exp(-((yy - SH * 0.50) / (6.0 * S)) ** 2) * 0.035

    tone = vignette - fold_x - fold_y + base * 0.065
    r = np.clip(232 * tone + base * 6.0, 0, 255).astype(np.uint8)
    g = np.clip(215 * tone + base * 4.5, 0, 255).astype(np.uint8)
    b = np.clip(182 * tone + base * 2.5, 0, 255).astype(np.uint8)
    a = np.full((SH, SW), 255, dtype=np.uint8)
    return Image.fromarray(np.stack([r, g, b, a], axis=-1), mode="RGBA")


def add_watercolor_wash(img, cx, cy, rx, ry, color_rgb, alpha=48, blur=36):
    layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    ld.ellipse(
        [sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)],
        fill=(color_rgb[0], color_rgb[1], color_rgb[2], alpha),
    )
    layer = layer.filter(ImageFilter.GaussianBlur(radius=sc(blur)))
    return Image.alpha_composite(img, layer)


def catmull_rom_closed(ctrl, steps=10):
    """Smooth closed spline through control points for organic lakes & coastlines."""
    n = len(ctrl)
    out = []
    for i in range(n):
        p0 = ctrl[(i - 1) % n]
        p1 = ctrl[i]
        p2 = ctrl[(i + 1) % n]
        p3 = ctrl[(i + 2) % n]
        for k in range(steps):
            t = k / float(steps)
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    return out


def catmull_rom_open(ctrl, steps=10):
    """Smooth open spline for natural winding rivers & trade roads."""
    if len(ctrl) < 2:
        return ctrl
    ext = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(steps):
            t = k / float(steps)
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(ctrl[-1])
    return out


def add_rhumb_lines(img):
    """Faint sepia cartographer's rhumb lines composited cleanly over parchment."""
    layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    cx, cy = 1184, 112
    for deg in range(0, 360, 22):
        rad = math.radians(deg)
        x1 = cx + math.cos(rad) * 44
        y1 = cy + math.sin(rad) * 44
        x2 = cx + math.cos(rad) * 1450
        y2 = cy + math.sin(rad) * 1450
        ld.line([pt(x1, y1), pt(x2, y2)], fill=(104, 82, 56, 26), width=sc(0.9))
    return Image.alpha_composite(img, layer)


def draw_mountain_peak(d, cx, cy, w, h, stone_tint=(172, 158, 134), shadow_tint=(108, 94, 78), dark_rock=False):
    """Organic Tolkien-style curved-slope mountain peak with jagged ridge & hatched east shadow."""
    if dark_rock:
        stone_tint = (122, 112, 122)
        shadow_tint = (64, 56, 68)
    left = (cx - w * 0.54, cy)
    l_shoulder = (cx - w * 0.28, cy - h * 0.42)
    apex = (cx - w * 0.03, cy - h)
    r_shoulder = (cx + w * 0.26, cy - h * 0.46)
    right = (cx + w * 0.54, cy)
    ridge_mid = (cx + w * 0.05, cy - h * 0.48)
    ridge_low = (cx + w * 0.01, cy - h * 0.22)
    ridge_bot = (cx + w * 0.11, cy)

    # Full organic silhouette (lit west slope)
    d.polygon(pts([left, l_shoulder, apex, r_shoulder, right]), fill=stone_tint + (248,))
    # Shaded east slope
    d.polygon(pts([apex, ridge_mid, ridge_low, ridge_bot, right, r_shoulder]), fill=shadow_tint + (248,))

    # Snow/pale granite crest on taller peaks
    if h >= 38 and not dark_rock:
        sh_l = (apex[0] - w * 0.15, apex[1] + h * 0.28)
        sh_m = (apex[0] + w * 0.03, apex[1] + h * 0.24)
        sh_r = (apex[0] + w * 0.14, apex[1] + h * 0.30)
        d.polygon(pts([apex, sh_l, sh_m]), fill=(238, 230, 214, 225))
        d.polygon(pts([apex, sh_m, sh_r]), fill=(198, 190, 176, 205))

    # East-slope hand-inked hatching
    for i in range(1, 6):
        t = i / 6.0
        rx_a = apex[0] + (ridge_bot[0] - apex[0]) * t
        ry_a = apex[1] + (ridge_bot[1] - apex[1]) * t
        rx_b = apex[0] + (right[0] - apex[0]) * min(0.95, t + 0.14)
        ry_b = apex[1] + (right[1] - apex[1]) * min(0.95, t + 0.14)
        d.line([pt(rx_a, ry_a), pt(rx_b, ry_b)], fill=INK_SOFT, width=sc(1.0))

    # Crisp hand-inked silhouette & crooked central ridge (open bottom so peaks blend into parchment!)
    d.line(pts([left, l_shoulder, apex, r_shoulder, right]), fill=INK, width=sc(1.6), joint="curve")
    d.line(pts([apex, ridge_mid, ridge_low, ridge_bot]), fill=INK, width=sc(1.25))


def draw_pine_tree(d, x, y, scale=1.0, col=(92, 112, 74)):
    w = 7.5 * scale
    h = 14.0 * scale
    d.line([pt(x, y), pt(x, y - h * 0.25)], fill=INK, width=sc(1.2))
    d.polygon(
        pts([(x, y - h), (x - w * 0.55, y - h * 0.22), (x + w * 0.55, y - h * 0.22)]),
        fill=col + (225,),
        outline=INK_SOFT,
    )
    d.polygon(
        pts([(x, y - h * 0.72), (x - w * 0.72, y - h * 0.08), (x + w * 0.72, y - h * 0.08)]),
        fill=(max(0, col[0] - 14), max(0, col[1] - 12), max(0, col[2] - 10), 220),
        outline=INK_SOFT,
    )


def draw_leafy_tree(d, x, y, scale=1.0, col=(144, 152, 88)):
    r = 6.2 * scale
    d.line([pt(x, y + 1), pt(x, y - r * 0.5)], fill=INK, width=sc(1.3))
    d.ellipse([pt(x - r, y - r * 2.1), pt(x + r, y - r * 0.3)], fill=col + (225,), outline=INK_SOFT, width=sc(1.1))
    d.ellipse([pt(x - r * 0.65, y - r * 2.0), pt(x + r * 0.25, y - r * 1.15)], fill=(min(255, col[0] + 24), min(255, col[1] + 22), min(255, col[2] + 14), 170))


def draw_giant_canopy_tree(d, x, y, scale=1.0):
    """Massive gnarled Under-Canopy tree crown with sweeping roots."""
    r = 12.0 * scale
    # Sweeping mossy roots
    d.line([pt(x - r * 0.8, y + 2), pt(x - r * 0.2, y - r * 0.4)], fill=INK_SOFT, width=sc(1.8))
    d.line([pt(x + r * 0.85, y + 2), pt(x + r * 0.2, y - r * 0.4)], fill=INK_SOFT, width=sc(1.8))
    d.rectangle([pt(x - r * 0.22, y - r * 0.9), pt(x + r * 0.22, y + 1)], fill=(118, 92, 68, 235), outline=INK_SOFT)
    # Lush layered canopy dome
    for ox, oy, rr, col in (
        (-r * 0.55, -r * 1.15, r * 0.68, (108, 128, 86)),
        (r * 0.55, -r * 1.10, r * 0.65, (92, 114, 76)),
        (0, -r * 1.45, r * 0.82, (124, 146, 96)),
    ):
        d.ellipse([pt(x + ox - rr, y + oy - rr * 0.8), pt(x + ox + rr, y + oy + rr * 0.8)], fill=col + (235,), outline=INK_SOFT, width=sc(1.2))


def draw_water_body(img, poly_pts, label=None, label_pos=None):
    """Draws an organic spline-smoothed hand-inked lake/lagoon with shore contours & wavelets."""
    smooth_pts = catmull_rom_closed(poly_pts, steps=8)
    mask = Image.new("L", (SW, SH), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(pts(smooth_pts), fill=255)

    layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    # Fill water
    ld.polygon(pts(smooth_pts), fill=WATER_BASE)
    # Inner deeper water contour
    inner1 = mask.filter(ImageFilter.GaussianBlur(radius=sc(9)))
    inner1_arr = np.asarray(inner1) > 215
    inner2 = mask.filter(ImageFilter.GaussianBlur(radius=sc(19)))
    inner2_arr = np.asarray(inner2) > 225

    arr = np.array(layer)
    arr[inner1_arr] = [WATER_BASE[0] - 12, WATER_BASE[1] - 10, WATER_BASE[2] - 8, 235]
    arr[inner2_arr] = list(WATER_DEEP)

    # Subtle coastal ripple contour rings
    shore_ring1 = (np.asarray(mask) > 128) & (np.asarray(mask.filter(ImageFilter.GaussianBlur(radius=sc(4)))) < 232) & (np.asarray(mask.filter(ImageFilter.GaussianBlur(radius=sc(2)))) > 210)
    arr[shore_ring1] = [WATER_INK[0], WATER_INK[1], WATER_INK[2], 95]

    layer = Image.fromarray(arr, mode="RGBA")
    ld = ImageDraw.Draw(layer, "RGBA")
    # Crisp hand-inked shoreline
    closed = smooth_pts + [smooth_pts[0]]
    ld.line(pts(closed), fill=WATER_INK, width=sc(1.9), joint="curve")

    # Gentle horizontal water wavelets inside
    rng = random.Random(int(poly_pts[0][0] * 13 + poly_pts[0][1]))
    xs = [p[0] for p in poly_pts]
    ys = [p[1] for p in poly_pts]
    x0, x1, y0, y1 = int(min(xs)), int(max(xs)), int(min(ys)), int(max(ys))
    mask_np = np.asarray(mask)
    for _ in range(max(10, (x1 - x0) // 10)):
        wx = rng.randint(x0 + 14, max(x0 + 15, x1 - 14))
        wy = rng.randint(y0 + 10, max(y0 + 11, y1 - 10))
        if 0 <= wy * S < SH and 0 <= wx * S < SW and mask_np[wy * S, wx * S] > 200:
            wl = rng.randint(8, 18)
            ld.line([pt(wx - wl * 0.5, wy), pt(wx + wl * 0.5, wy)], fill=(238, 246, 246, 130), width=sc(1.1))
            ld.line([pt(wx - wl * 0.35, wy + 2), pt(wx + wl * 0.35, wy + 2)], fill=(86, 118, 128, 95), width=sc(0.9))

    img = Image.alpha_composite(img, layer)
    if label and label_pos:
        d = ImageDraw.Draw(img, "RGBA")
        f_w = load_font(12, italic=True)
        draw_halo_text(d, label_pos[0], label_pos[1], label, f_w, (44, 74, 86, 245), halo=(206, 224, 226, 200))
    return img


def draw_winding_river(d, river_pts, width=7.0):
    sm = catmull_rom_open(river_pts, steps=10)
    d.line(pts(sm), fill=WATER_INK, width=sc(width + 2.4), joint="curve")
    d.line(pts(sm), fill=WATER_BASE, width=sc(width), joint="curve")
    d.line(pts(sm), fill=(224, 238, 238, 140), width=sc(max(1.2, width * 0.25)), joint="curve")


def draw_dashed_route(d, route_pts, color=INK_SOFT, dash_len=8, gap_len=6, width=1.8):
    """Smooth polyline dashed cartographer's road or shipping lane."""
    # Subdivide polyline into fine segments
    fine = []
    for i in range(len(route_pts) - 1):
        x0, y0 = route_pts[i]
        x1, y1 = route_pts[i + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist / 2.0))
        for k in range(steps):
            t = k / float(steps)
            fine.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    fine.append(route_pts[-1])

    acc = 0.0
    drawing = True
    seg = [fine[0]]
    for i in range(1, len(fine)):
        x0, y0 = fine[i - 1]
        x1, y1 = fine[i]
        step = math.hypot(x1 - x0, y1 - y0)
        acc += step
        if drawing:
            seg.append((x1, y1))
            if acc >= dash_len:
                if len(seg) >= 2:
                    d.line(pts(seg), fill=color, width=sc(width))
                seg = []
                acc = 0.0
                drawing = False
        else:
            if acc >= gap_len:
                seg = [(x1, y1)]
                acc = 0.0
                drawing = True
    if drawing and len(seg) >= 2:
        d.line(pts(seg), fill=color, width=sc(width))


def draw_halo_text(d, cx, cy, text, font, fill, halo=PARCHMENT_HALO, anchor="mm"):
    for ox, oy in ((-1.6, 0), (1.6, 0), (0, -1.6), (0, 1.6), (-1.2, -1.2), (1.2, 1.2), (-1.2, 1.2), (1.2, -1.2)):
        d.text(pt(cx + ox, cy + oy), text, font=font, fill=halo, anchor=anchor)
    d.text(pt(cx, cy), text, font=font, fill=fill, anchor=anchor)


# ── Hand-Illustrated Miniature Architectural Icons (Uniform Scale Across All 6 Realms!) ──

def draw_mini_cottage(d, x, y, w=16, h=11, roof_col=(166, 98, 62), wall_col=(218, 198, 166)):
    # Ground shadow
    d.ellipse([pt(x - w * 0.55, y - 2), pt(x + w * 0.62, y + 4)], fill=(60, 44, 28, 70))
    # Walls
    d.rectangle([pt(x - w * 0.45, y - h * 0.65), pt(x + w * 0.45, y)], fill=wall_col + (245,), outline=INK, width=sc(1.2))
    # Pitched roof
    d.polygon(
        pts([(x - w * 0.58, y - h * 0.58), (x, y - h * 1.28), (x + w * 0.58, y - h * 0.58)]),
        fill=roof_col + (245,),
        outline=INK,
    )
    # Tiny doorway
    d.rectangle([pt(x - 1.8, y - 4.2), pt(x + 1.8, y)], fill=(86, 56, 36, 245))


def draw_mini_windmill(d, x, y):
    d.polygon(pts([(x - 6, y), (x - 4, y - 18), (x + 4, y - 18), (x + 6, y)]), fill=(188, 174, 152, 245), outline=INK)
    d.polygon(pts([(x - 5.5, y - 17), (x, y - 24), (x + 5.5, y - 17)]), fill=(144, 82, 54, 245), outline=INK)
    cx, cy = x, y - 16
    for ang in (32, 122, 212, 302):
        rad = math.radians(ang)
        d.line([pt(cx, cy), pt(cx + math.cos(rad) * 11, cy + math.sin(rad) * 11)], fill=INK, width=sc(1.5))


def draw_widgetwick_icon(d, cx, cy):
    """Balanced miniature lakeside market town: tavern, cottages, windmill, farms, pier."""
    # Faint farm furrow lines
    for fy in range(0, 18, 4):
        d.line([pt(cx - 46, cy + 8 + fy), pt(cx - 20, cy + 8 + fy)], fill=(146, 124, 84, 165), width=sc(1.0))
    # Lakeside wooden pier jutting north into the Great Lake
    d.rectangle([pt(cx - 4, cy - 52), pt(cx + 4, cy - 30)], fill=(154, 118, 78, 245), outline=INK, width=sc(1.1))
    # Market cottages & grand tavern
    draw_mini_cottage(d, cx - 28, cy - 8, w=20, h=13, roof_col=(156, 86, 54))
    draw_mini_cottage(d, cx + 2, cy - 12, w=22, h=14, roof_col=(172, 96, 58))
    draw_mini_cottage(d, cx + 30, cy - 4, w=17, h=11, roof_col=(142, 54, 42))  # Klara's Studio!
    draw_mini_cottage(d, cx - 10, cy + 16, w=18, h=12, roof_col=(164, 96, 60))
    draw_mini_cottage(d, cx + 18, cy + 18, w=16, h=11, roof_col=(156, 92, 58))
    draw_mini_windmill(d, cx + 44, cy + 16)


def draw_kragdur_icon(d, cx, cy):
    """Balanced miniature Dwarven stone hold: carved cliff gate, foundry chimney, stone halls & ore pier."""
    # Stone ore pier jutting south into the Great Lake
    d.rectangle([pt(cx - 5, cy + 28), pt(cx + 5, cy + 50)], fill=(142, 136, 128, 245), outline=INK, width=sc(1.1))
    # Grand mountain-gate arch carved into cliff
    d.rectangle([pt(cx - 16, cy - 22), pt(cx + 16, cy + 2)], fill=(134, 128, 124, 245), outline=INK, width=sc(1.5))
    d.pieslice([pt(cx - 9, cy - 16), pt(cx + 9, cy + 4)], 180, 360, fill=(56, 46, 40, 245), outline=INK)
    d.rectangle([pt(cx - 9, cy - 6), pt(cx + 9, cy + 2)], fill=(56, 46, 40, 245))
    # Golden forge-glow inside gate
    d.ellipse([pt(cx - 4, cy - 8), pt(cx + 4, cy)], fill=(236, 168, 72, 210))
    # Blast foundry + chimney on west side
    draw_mini_cottage(d, cx - 34, cy + 12, w=22, h=13, roof_col=(110, 108, 114), wall_col=(164, 158, 150))
    d.rectangle([pt(cx - 42, cy - 14), pt(cx - 36, cy + 4)], fill=(116, 110, 106, 245), outline=INK, width=sc(1.2))
    # Tiny smoke curls
    for sx, sy, sr in ((-38, -19, 3.2), (-34, -24, 4.0), (-29, -29, 4.5)):
        d.ellipse([pt(cx + sx - sr, cy + sy - sr), pt(cx + sx + sr, cy + sy + sr)], fill=(168, 160, 152, 120))
    # Mead Hall & stone guild houses on east side
    draw_mini_cottage(d, cx + 28, cy + 12, w=22, h=13, roof_col=(104, 104, 112), wall_col=(168, 162, 154))
    draw_mini_cottage(d, cx - 4, cy + 22, w=20, h=12, roof_col=(118, 114, 118), wall_col=(172, 166, 158))


def draw_duskhollow_icon(d, cx, cy):
    """Balanced miniature alpine gorge village: steep slate lodges, watchtower, bonfire & Howling Ring."""
    # Steep-roofed alpine lodges
    draw_mini_cottage(d, cx - 28, cy - 2, w=18, h=13, roof_col=(82, 90, 112), wall_col=(188, 178, 164))
    draw_mini_cottage(d, cx + 4, cy - 6, w=22, h=15, roof_col=(74, 84, 108), wall_col=(194, 184, 170))
    draw_mini_cottage(d, cx - 12, cy + 18, w=19, h=12, roof_col=(86, 94, 114), wall_col=(186, 176, 162))
    draw_mini_cottage(d, cx + 20, cy + 16, w=17, h=12, roof_col=(78, 88, 110), wall_col=(190, 180, 166))
    # Watchtower on west ridge
    d.rectangle([pt(cx - 44, cy - 20), pt(cx - 36, cy + 4)], fill=(154, 146, 138, 245), outline=INK, width=sc(1.3))
    d.polygon(pts([(cx - 46, cy - 20), (cx - 40, cy - 28), (cx - 34, cy - 20)]), fill=(76, 86, 108, 245), outline=INK)
    # Plaza bonfire ember glow
    d.ellipse([pt(cx - 3, cy + 1), pt(cx + 5, cy + 7)], fill=(232, 132, 48, 220), outline=INK_SOFT)
    # Miniature Howling Ring standing stones on east knoll
    hx, hy = cx + 46, cy + 6
    for i in range(6):
        ang = i * (math.pi * 2 / 6.0)
        sx = hx + math.cos(ang) * 9
        sy = hy + math.sin(ang) * 6
        d.rectangle([pt(sx - 1.3, sy - 4.2), pt(sx + 1.3, sy)], fill=(142, 146, 158, 240), outline=INK)


def draw_imladris_icon(d, cx, cy):
    """Balanced miniature Elven sanctuary: pale-stone verdigris pavilions, arched bridge & Observatory dome."""
    # Grand Hall & slender woodland pavilions
    draw_mini_cottage(d, cx - 6, cy - 24, w=26, h=14, roof_col=(78, 128, 118), wall_col=(236, 226, 206))
    # Spire on Grand Hall
    d.polygon(pts([(cx - 10, cy - 40), (cx - 6, cy - 52), (cx - 2, cy - 40)]), fill=(86, 138, 128, 245), outline=INK)
    draw_mini_cottage(d, cx - 38, cy - 10, w=18, h=12, roof_col=(148, 112, 68), wall_col=(234, 224, 204))
    draw_mini_cottage(d, cx - 40, cy + 30, w=17, h=11, roof_col=(82, 130, 120), wall_col=(232, 222, 202))
    draw_mini_cottage(d, cx + 38, cy + 28, w=18, h=11, roof_col=(146, 110, 66), wall_col=(234, 224, 204))
    # Starlight Observatory dome on east bluff
    ox, oy = cx + 38, cy - 14
    d.rectangle([pt(ox - 7, oy - 10), pt(ox + 7, oy + 2)], fill=(230, 220, 200, 245), outline=INK, width=sc(1.2))
    d.pieslice([pt(ox - 8.5, oy - 20), pt(ox + 8.5, oy - 3)], 180, 360, fill=(76, 126, 122, 245), outline=INK)
    d.line([pt(ox, oy - 20), pt(ox, oy - 26)], fill=GOLD, width=sc(1.5))


def draw_mini_mushroom_house(d, x, y, r=10, cap_col=(154, 96, 108)):
    d.ellipse([pt(x - r * 0.7, y - 2), pt(x + r * 0.75, y + 3)], fill=(60, 44, 28, 65))
    d.rectangle([pt(x - r * 0.42, y - r * 0.72), pt(x + r * 0.42, y)], fill=(224, 208, 182, 245), outline=INK, width=sc(1.1))
    d.pieslice([pt(x - r, y - r * 1.6), pt(x + r, y - r * 0.1)], 180, 360, fill=cap_col + (245,), outline=INK)
    d.line([pt(x - r, y - r * 0.85), pt(x + r, y - r * 0.85)], fill=INK, width=sc(1.2))
    # Cute cap spots
    for sx, sy in ((-r * 0.4, -r * 1.25), (r * 0.3, -r * 1.15), (0, -r * 1.4)):
        d.ellipse([pt(x + sx - 1.4, y + sy - 1.1), pt(x + sx + 1.4, y + sy + 1.1)], fill=(242, 232, 212, 220))


def draw_undercanopy_icon(d, cx, cy):
    """Balanced miniature Under-Canopy: giant mushroom-cap domes, Great Stump Hall & waterwheel forge."""
    draw_mini_mushroom_house(d, cx - 26, cy - 8, r=11, cap_col=(156, 92, 104))
    draw_mini_mushroom_house(d, cx + 4, cy - 14, r=13, cap_col=(128, 96, 134))
    draw_mini_mushroom_house(d, cx + 32, cy - 4, r=10.5, cap_col=(168, 108, 86))
    draw_mini_mushroom_house(d, cx - 18, cy + 18, r=10, cap_col=(142, 92, 118))
    draw_mini_mushroom_house(d, cx + 22, cy + 18, r=11, cap_col=(154, 102, 92))
    # Tiny glowing cyan spore lanterns
    for lx, ly in ((cx - 6, cy + 2), (cx + 12, cy + 4), (cx - 12, cy - 2)):
        d.ellipse([pt(lx - 2.5, ly - 2.5), pt(lx + 2.5, ly + 2.5)], fill=(116, 226, 228, 225))


def draw_vilewick_crags_and_cutaway(d, cx, cy):
    """
    Proper, memorable cartography for Village 6 (Vilewick Under-Lair):
      1) Surface Obsidian Crags with arched Iron Cavern Gate & smoking alchemical vents
      2) Integrated Cartographer's Subterranean Cutaway Scroll directly beneath,
         showing descending stone stairs, vaulted dungeon arches, glowing cauldron & summoning circle!
    """
    # 1. Surface Obsidian Cavern Gate carved into the crag (cx, cy)
    d.rectangle([pt(cx - 22, cy - 20), pt(cx + 22, cy + 4)], fill=(78, 70, 82, 245), outline=INK, width=sc(1.6))
    d.pieslice([pt(cx - 12, cy - 16), pt(cx + 12, cy + 8)], 180, 360, fill=(28, 22, 32, 250), outline=INK)
    d.rectangle([pt(cx - 12, cy - 4), pt(cx + 12, cy + 4)], fill=(28, 22, 32, 250))
    # Eerie emerald/violet glow radiating from the cavern mouth
    d.ellipse([pt(cx - 6, cy - 8), pt(cx + 6, cy + 2)], fill=(122, 226, 134, 190))
    # Iron battlements & twin alchemical chimney vents
    for bx in (-22, -12, 4, 14):
        d.rectangle([pt(cx + bx, cy - 25), pt(cx + bx + 7, cy - 20)], fill=(64, 58, 68, 245), outline=INK, width=sc(1.1))
    # Faint purple-green alchemy smoke wisps
    for sx, sy, sr, col in (
        (-16, -30, 3.5, (148, 122, 168)),
        (-12, -37, 4.8, (132, 168, 128)),
        (16, -30, 3.5, (132, 168, 128)),
        (21, -37, 4.6, (148, 122, 168)),
    ):
        d.ellipse([pt(cx + sx - sr, cy + sy - sr), pt(cx + sx + sr, cy + sy + sr)], fill=col + (125,))

    # Dashed vertical leader lines connecting the surface Cavern Gate down to the Subterranean Cutaway
    draw_dashed_route(d, [(cx - 10, cy + 6), (cx - 10, cy + 32)], color=(92, 62, 86, 200), dash_len=4, gap_len=3, width=1.4)
    draw_dashed_route(d, [(cx + 10, cy + 6), (cx + 10, cy + 32)], color=(92, 62, 86, 200), dash_len=4, gap_len=3, width=1.4)

    # 2. Cartographer's Subterranean Cutaway Inset (x: cx-112..cx+112, y: cy+32..cy+124)
    ix0, iy0, ix1, iy1 = cx - 112, cy + 32, cx + 112, cy + 124
    # Drop shadow
    d.rounded_rectangle([pt(ix0 + 4, iy0 + 4), pt(ix1 + 4, iy1 + 4)], radius=sc(6), fill=(48, 34, 24, 95))
    # Earth-strata cutaway backing
    d.rounded_rectangle([pt(ix0, iy0), pt(ix1, iy1)], radius=sc(6), fill=(52, 42, 50, 242), outline=INK, width=sc(1.8))
    d.rounded_rectangle([pt(ix0 + 3, iy0 + 3), pt(ix1 - 3, iy1 - 3)], radius=sc(4), fill=(42, 34, 42, 245), outline=(142, 114, 82, 220), width=sc(1.0))

    # Top subterranean header strip
    f_sub = load_font(10.5, bold=True)
    d.text(pt(cx, iy0 + 13), "SUBTERRANEAN CUTAWAY", font=f_sub, fill=(224, 198, 152, 240), anchor="mm")

    # Three miniature vaulted dungeon chambers inside the cutaway!
    chambers = [
        (cx - 64, iy0 + 52, "lab"),
        (cx,      iy0 + 52, "sanctum"),
        (cx + 64, iy0 + 52, "slime"),
    ]
    # Connecting subterranean corridor
    d.rectangle([pt(cx - 72, iy0 + 56), pt(cx + 72, iy0 + 66)], fill=(74, 62, 74, 245), outline=(128, 108, 118, 200), width=sc(1.0))
    # Descending stone stairs from the surface gate into the central Sanctum
    for st in range(5):
        d.rectangle([pt(cx - 8, iy0 + 23 + st * 3.5), pt(cx + 8, iy0 + 26 + st * 3.5)], fill=(128, 116, 112, 240), outline=INK)

    for chx, chy, kind in chambers:
        d.pieslice([pt(chx - 22, chy - 18), pt(chx + 22, chy + 20)], 180, 360, fill=(66, 56, 68, 245), outline=(156, 134, 112, 220), width=sc(1.2))
        d.rectangle([pt(chx - 22, chy), pt(chx + 22, chy + 18)], fill=(66, 56, 68, 245), outline=(156, 134, 112, 220), width=sc(1.2))
        if kind == "lab":
            # Bubbling green alchemy cauldron
            d.ellipse([pt(chx - 7, chy + 4), pt(chx + 7, chy + 15)], fill=(44, 42, 48, 250), outline=INK)
            d.ellipse([pt(chx - 5, chy + 2), pt(chx + 5, chy + 8)], fill=(112, 232, 126, 240))
            d.ellipse([pt(chx - 2, chy - 4), pt(chx + 2, chy)], fill=(144, 248, 156, 190))
        elif kind == "sanctum":
            # Glowing violet summoning circle
            d.ellipse([pt(chx - 11, chy + 3), pt(chx + 11, chy + 14)], fill=(96, 52, 128, 200), outline=(210, 146, 248, 240), width=sc(1.2))
            d.ellipse([pt(chx - 4, chy + 6), pt(chx + 4, chy + 11)], fill=(238, 194, 255, 220))
        else:
            # Cute glowing slimes & vault chests
            for sx, sy in ((-8, 9), (0, 11), (8, 8)):
                d.ellipse([pt(chx + sx - 4, chy + sy - 3), pt(chx + sx + 4, chy + sy + 4)], fill=(104, 214, 138, 235), outline=INK)

    f_cap = load_font(8.8, italic=True)
    d.text(pt(cx, iy1 - 11), "16 Vaulted Chambers · Alchemy Lab · Slime Farm", font=f_cap, fill=(198, 182, 162, 235), anchor="mm")


def draw_mini_barge(d, x, y):
    """Tiny Kragdûr ore-barge sailing across The Great Widgetwick Lake."""
    d.polygon(pts([(x - 9, y), (x + 9, y), (x + 6, y + 4), (x - 6, y + 4)]), fill=(122, 86, 54, 245), outline=INK)
    d.line([pt(x, y), pt(x, y - 12)], fill=INK, width=sc(1.3))
    d.polygon(pts([(x + 0.5, y - 11), (x + 8, y - 4), (x + 0.5, y - 2)]), fill=(238, 226, 198, 245), outline=INK)


def draw_compass_rose(d, cx, cy):
    r_out = 40
    # Soft parchment disc backing
    d.ellipse([pt(cx - r_out - 4, cy - r_out - 4), pt(cx + r_out + 4, cy + r_out + 4)], fill=(234, 220, 192, 230), outline=INK, width=sc(1.8))
    d.ellipse([pt(cx - r_out, cy - r_out), pt(cx + r_out, cy + r_out)], outline=INK_SOFT, width=sc(1.0))
    d.ellipse([pt(cx - r_out + 6, cy - r_out + 6), pt(cx + r_out - 6, cy + r_out - 6)], outline=INK_FAINT, width=sc(0.9))

    # Diagonal secondary points
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        tip = (cx + math.cos(rad) * 26, cy + math.sin(rad) * 26)
        p1 = (cx + math.cos(rad + 0.35) * 8, cy + math.sin(rad + 0.35) * 8)
        p2 = (cx + math.cos(rad - 0.35) * 8, cy + math.sin(rad - 0.35) * 8)
        d.polygon(pts([(cx, cy), p1, tip]), fill=GOLD, outline=INK)
        d.polygon(pts([(cx, cy), p2, tip]), fill=INK_SOFT, outline=INK)

    # Cardinal main points
    for deg, col_a in ((-90, CRIMSON), (90, INK), (0, INK), (180, INK)):
        rad = math.radians(deg)
        tip = (cx + math.cos(rad) * 38, cy + math.sin(rad) * 38)
        p1 = (cx + math.cos(rad + 0.28) * 9, cy + math.sin(rad + 0.28) * 9)
        p2 = (cx + math.cos(rad - 0.28) * 9, cy + math.sin(rad - 0.28) * 9)
        d.polygon(pts([(cx, cy), p1, tip]), fill=col_a, outline=INK)
        d.polygon(pts([(cx, cy), p2, tip]), fill=(238, 224, 196, 255), outline=INK)

    d.ellipse([pt(cx - 4, cy - 4), pt(cx + 4, cy + 4)], fill=GOLD_LIGHT, outline=INK, width=sc(1.2))
    f_dir = load_font(13, bold=True)
    draw_halo_text(d, cx, cy - 50, "N", f_dir, CRIMSON)
    draw_halo_text(d, cx, cy + 50, "S", f_dir, INK)
    draw_halo_text(d, cx + 52, cy, "E", f_dir, INK)
    draw_halo_text(d, cx - 52, cy, "W", f_dir, INK)


def draw_ornate_border(d):
    m = 18
    d.rectangle([pt(m, m), pt(W - m, H - m)], outline=INK, width=sc(2.6))
    d.rectangle([pt(m + 6, m + 6), pt(W - m - 6, H - m - 6)], outline=INK, width=sc(1.3))
    # Alternating cartographer's degree-bar ticks along all 4 sides
    step = 48
    for i, x in enumerate(range(m + 6, W - m - 6, step)):
        x2 = min(x + step, W - m - 6)
        if i % 2 == 0:
            d.rectangle([pt(x, m + 1), pt(x2, m + 5)], fill=INK_SOFT)
            d.rectangle([pt(x, H - m - 5), pt(x2, H - m - 1)], fill=INK_SOFT)
    for i, y in enumerate(range(m + 6, H - m - 6, step)):
        y2 = min(y + step, H - m - 6)
        if i % 2 == 0:
            d.rectangle([pt(m + 1, y), pt(m + 5, y2)], fill=INK_SOFT)
            d.rectangle([pt(W - m - 5, y), pt(W - m - 1, y2)], fill=INK_SOFT)


def draw_title_cartouche(d):
    x0, y0, x1, y1 = 42, 38, 372, 114
    d.rounded_rectangle([pt(x0 + 3, y0 + 3), pt(x1 + 3, y1 + 3)], radius=sc(4), fill=(68, 50, 32, 75))
    d.rounded_rectangle([pt(x0, y0), pt(x1, y1)], radius=sc(4), fill=(242, 230, 204, 245), outline=INK, width=sc(2.0))
    d.rounded_rectangle([pt(x0 + 5, y0 + 5), pt(x1 - 5, y1 - 5)], radius=sc(2), outline=GOLD, width=sc(1.2))
    f_title = load_font(20, bold=True)
    f_sub = load_font(12, italic=True)
    d.text(pt((x0 + x1) * 0.5, y0 + 31), "CHART OF THE KNOWN LANDS", font=f_title, fill=INK, anchor="mm")
    d.text(pt((x0 + x1) * 0.5, y0 + 56), "Surveyed & Inked by Klara of Widgetwick", font=f_sub, fill=INK_SOFT, anchor="mm")


def draw_scale_bar(d):
    x0, y0, x1, y1 = 42, 718, 250, 762
    d.rounded_rectangle([pt(x0, y0), pt(x1, y1)], radius=sc(3), fill=(242, 230, 204, 238), outline=INK, width=sc(1.6))
    f_sc = load_font(10.5, bold=True)
    f_num = load_font(9.5, italic=True)
    d.text(pt(x0 + 12, y0 + 13), "SCALE OF LEAGUES", font=f_sc, fill=INK, anchor="lm")
    bx0, by0, bw, bh = x0 + 12, y0 + 23, 184, 7
    for i in range(4):
        sx = bx0 + i * (bw / 4.0)
        d.rectangle([pt(sx, by0), pt(sx + bw / 4.0, by0 + bh)], fill=INK if i % 2 == 0 else (242, 230, 204, 255), outline=INK, width=sc(1.0))
    d.text(pt(bx0, by0 + 14), "0", font=f_num, fill=INK_SOFT, anchor="lm")
    d.text(pt(bx0 + bw * 0.5, by0 + 14), "4", font=f_num, fill=INK_SOFT, anchor="mm")
    d.text(pt(bx0 + bw, by0 + 14), "8 Leagues", font=f_num, fill=INK_SOFT, anchor="rm")


def main():
    img = make_parchment()

    # 1. Soft watercolor biome washes (cohesive, never muddying the parchment)
    img = add_watercolor_wash(img, 625, 412, 160, 95, (148, 174, 112), alpha=42, blur=34)   # Widgetwick meadow
    img = add_watercolor_wash(img, 640, 108, 210, 72, (132, 138, 146), alpha=46, blur=30)   # Ironspine & Kragdûr
    img = add_watercolor_wash(img, 215, 336, 148, 108, (112, 126, 152), alpha=48, blur=34)  # Duskhollow alpine gorge
    img = add_watercolor_wash(img, 300, 620, 175, 102, (176, 156, 98), alpha=46, blur=34)   # Imladris golden valley
    img = add_watercolor_wash(img, 950, 622, 175, 105, (124, 150, 114), alpha=48, blur=34)  # Under-Canopy moss woods
    img = add_watercolor_wash(img, 1035, 325, 150, 115, (124, 96, 128), alpha=44, blur=34)  # Vilewick obsidian crags

    img = add_rhumb_lines(img)

    # 2. THE GREAT WIDGETWICK LAKE — expansive alpine lake & fjord between Widgetwick & Kragdûr!
    great_lake = [
        (456, 256), (482, 224), (528, 206), (574, 198), (608, 176), (636, 166),
        (672, 174), (710, 196), (766, 204), (812, 228), (826, 266), (808, 304),
        (764, 328), (702, 340), (632, 344), (566, 338), (506, 324), (466, 294),
    ]
    img = draw_water_body(img, great_lake, label="The Great Widgetwick Lake", label_pos=(642, 264))

    # Moon-Lake Tarn north of Duskhollow
    moon_lake = [
        (170, 246), (206, 236), (244, 242), (256, 258), (236, 270), (192, 268), (168, 258),
    ]
    img = draw_water_body(img, moon_lake, label="Moon-Tarn", label_pos=(212, 254))

    # Starlight Lagoon at Imladris Glade
    starlight_lagoon = [
        (252, 608), (288, 594), (336, 602), (356, 624), (336, 646), (286, 650), (250, 634),
    ]
    img = draw_water_body(img, starlight_lagoon, label="Starlight Lagoon", label_pos=(302, 624))

    d = ImageDraw.Draw(img, "RGBA")

    # Winding Silverfall River feeding Starlight Lagoon from western mountains
    draw_winding_river(d, [(134, 476), (178, 502), (206, 542), (254, 578), (274, 604)], width=6.0)
    # Outflow stream south from Starlight Lagoon
    draw_winding_river(d, [(322, 646), (344, 678), (376, 706), (402, 744)], width=4.5)
    # Lily-Pad Creek meandering through The Under-Canopy
    draw_winding_river(d, [(862, 548), (904, 574), (936, 616), (982, 658), (1026, 712)], width=5.2)

    # 3. Hand-Shaded Mountain Ranges (Tolkien-style ridgelines, NOT flat triangles!)
    # Ironspine Mountains behind Kragdûr Hold (north)
    ironspine = [
        (416, 126, 56, 46), (464, 114, 68, 56), (520, 102, 74, 62), (578, 92, 66, 54),
        (642, 86, 82, 64), (708, 94, 70, 56), (766, 104, 74, 60), (824, 116, 64, 50), (874, 128, 52, 40),
    ]
    for mx, my, mw, mh in ironspine:
        draw_mountain_peak(d, mx, my, mw, mh)

    # Western Alpine Peaks cradling Duskhollow Gorge
    west_peaks = [
        (112, 232, 64, 52), (160, 212, 58, 46), (92, 294, 62, 50), (96, 366, 60, 48),
        (116, 434, 66, 54), (168, 464, 56, 44), (296, 224, 54, 42), (340, 248, 48, 36),
    ]
    for mx, my, mw, mh in west_peaks:
        draw_mountain_peak(d, mx, my, mw, mh, stone_tint=(154, 152, 148), shadow_tint=(92, 92, 102))

    # Eastern Obsidian Crags crowning Vilewick Under-Lair
    east_crags = [
        (952, 286, 56, 46), (998, 270, 68, 58), (1054, 266, 74, 62),
        (1108, 278, 66, 54), (1154, 298, 56, 44), (926, 326, 46, 36), (1168, 336, 48, 38),
    ]
    for mx, my, mw, mh in east_crags:
        draw_mountain_peak(d, mx, my, mw, mh, dark_rock=True)

    # 4. Hand-Inked Woodland Clusters (Pine ridges, Golden Autumn Valley, Giant Root Canopy)
    rng = random.Random(77)
    # Duskhollow dark alpine pines
    for tx, ty in (
        (140, 284), (154, 274), (132, 338), (146, 356), (160, 396), (186, 412),
        (274, 282), (292, 294), (304, 322), (288, 368), (266, 404), (324, 292),
    ):
        draw_pine_tree(d, tx, ty, scale=rng.uniform(0.9, 1.2), col=(78, 102, 74))

    # Northern pine foothills flanking the Great Lake
    for tx, ty in (
        (424, 194), (442, 210), (414, 232), (434, 256), (420, 288),
        (848, 198), (866, 218), (854, 248), (872, 278), (846, 306),
    ):
        draw_pine_tree(d, tx, ty, scale=rng.uniform(0.85, 1.15), col=(88, 112, 72))

    # Widgetwick orchard & meadow trees
    for tx, ty in (
        (488, 384), (506, 424), (528, 456), (724, 376), (748, 406), (736, 448), (682, 466),
    ):
        draw_leafy_tree(d, tx, ty, scale=rng.uniform(0.85, 1.1), col=(126, 148, 86))

    # Imladris Golden-Autumn Woods
    autumn_cols = [(186, 136, 68), (168, 114, 58), (142, 148, 82), (196, 154, 78)]
    for tx, ty in (
        (178, 584), (198, 562), (222, 574), (192, 622), (206, 660), (236, 678),
        (378, 564), (402, 586), (392, 634), (414, 658), (374, 682), (264, 558), (324, 556),
    ):
        draw_leafy_tree(d, tx, ty, scale=rng.uniform(0.95, 1.25), col=rng.choice(autumn_cols))

    # The Under-Canopy Giant Root Forest
    for tx, ty in (
        (838, 578), (868, 542), (918, 534), (986, 536), (1038, 554), (1076, 596),
        (1068, 652), (1034, 694), (864, 676), (828, 636),
    ):
        draw_giant_canopy_tree(d, tx, ty, scale=rng.uniform(0.9, 1.18))

    # 5. Trade Roads, Lake-Barge Crossing & Smuggler's Tunnel
    # Great Lake Ore-Barge Crossing (Widgetwick Pier <-> Kragdûr Ore Pier)
    draw_dashed_route(d, [(625, 354), (632, 306), (638, 240), (640, 174)], color=WATER_INK, dash_len=6, gap_len=5, width=1.8)
    draw_mini_barge(d, 636, 224)

    # High Gorge Road (Duskhollow <-> Widgetwick, curving south of the western shore)
    draw_dashed_route(d, [(268, 352), (336, 368), (412, 384), (492, 396), (566, 402)], color=INK_SOFT, dash_len=8, gap_len=5, width=1.9)

    # Sylvan Forest Road (Widgetwick <-> Imladris Glade)
    draw_dashed_route(d, [(584, 444), (528, 496), (464, 544), (398, 582), (358, 602)], color=INK_SOFT, dash_len=8, gap_len=5, width=1.9)

    # Mossy Root Trail (Widgetwick <-> The Under-Canopy)
    draw_dashed_route(d, [(668, 444), (728, 496), (794, 542), (854, 578), (898, 602)], color=INK_SOFT, dash_len=8, gap_len=5, width=1.9)

    # Southern Woodland Path (Imladris <-> The Under-Canopy)
    draw_dashed_route(d, [(386, 646), (496, 666), (626, 674), (756, 666), (878, 646)], color=INK_FAINT, dash_len=7, gap_len=6, width=1.5)

    # Rumored Subterranean Trade Route (Widgetwick <-> Vilewick Crags)
    draw_dashed_route(d, [(702, 398), (784, 386), (862, 364), (944, 336), (1002, 326)], color=(108, 72, 98, 175), dash_len=4, gap_len=5, width=1.6)

    # 6. Hand-Illustrated Uniform-Scale Realm Landmarks (All 6 Villages!)
    draw_kragdur_icon(d, 640, 122)
    draw_widgetwick_icon(d, 625, 404)
    draw_duskhollow_icon(d, 215, 332)
    draw_imladris_icon(d, 300, 618)
    draw_undercanopy_icon(d, 950, 618)
    draw_vilewick_crags_and_cutaway(d, 1035, 325)

    # 7. Crisp Cartographer's Labels (Hierarchy: Realm Titles in Crimson Serif, Routes & Regions in Italic Ink)
    f_realm = load_font(16, bold=True)
    f_sub = load_font(11, italic=True)
    f_route = load_font(10.5, italic=True)

    # Realm Titles + Subtitles
    draw_halo_text(d, 782, 134, "KRAGDÛR HOLD", f_realm, CRIMSON)
    draw_halo_text(d, 782, 151, "North Mines & Ore Pier", f_sub, INK_SOFT)

    draw_halo_text(d, 625, 452, "WIDGETWICK", f_realm, CRIMSON)
    draw_halo_text(d, 625, 469, "Lakefront Market Valley", f_sub, INK_SOFT)

    draw_halo_text(d, 215, 384, "DUSKHOLLOW", f_realm, CRIMSON)
    draw_halo_text(d, 215, 401, "Nocturnal Alpine Gorge", f_sub, INK_SOFT)

    draw_halo_text(d, 300, 686, "IMLADRIS GLADE", f_realm, CRIMSON)
    draw_halo_text(d, 300, 703, "Golden River Sanctuary", f_sub, INK_SOFT)

    draw_halo_text(d, 950, 686, "THE UNDER-CANOPY", f_realm, CRIMSON)
    draw_halo_text(d, 950, 703, "Great Root & Spore Woods", f_sub, INK_SOFT)

    draw_halo_text(d, 1035, 290, "VILEWICK", f_realm, CRIMSON)
    draw_halo_text(d, 1035, 466, "Obsidian Crags & Under-Lair", f_sub, INK_SOFT)

    # Regional & Route Annotations
    draw_halo_text(d, 424, 370, "High Gorge Road", f_route, INK_SOFT)
    draw_halo_text(d, 468, 520, "Sylvan Forest Road", f_route, INK_SOFT)
    draw_halo_text(d, 788, 520, "Mossy Root Trail", f_route, INK_SOFT)
    draw_halo_text(d, 626, 690, "Southern Woodland Way", f_route, INK_FAINT)
    draw_halo_text(d, 844, 352, "Smuggler's Pass", f_route, (108, 72, 98, 210))
    draw_halo_text(d, 688, 224, "Ore Barge", f_route, WATER_INK)
    draw_halo_text(d, 492, 42, "IRONSPINE PEAKS", load_font(10.5, bold=True), INK_SOFT)

    # 8. Ornate Frame, Title Cartouche, Compass Rose & Scale Bar
    draw_ornate_border(d)
    draw_title_cartouche(d)
    draw_compass_rose(d, 1184, 112)
    draw_scale_bar(d)

    # Downsample 2x -> 1280x800 with high-quality Lanczos anti-aliasing!
    final = img.resize((W, H), Image.LANCZOS)
    final.save(OUT, "PNG", optimize=True)
    print(f"Saved reworked Cartographer's Map -> {OUT} ({W}x{H})")


if __name__ == "__main__":
    main()
