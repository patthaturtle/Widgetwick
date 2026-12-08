#!/usr/bin/env python3
"""
Generates Klara's hand-drawn parchment Map of the Known Lands (1280x800).
Uses real building footprints from VillageData.js, ElvenData.js, and UnderCanopyData.js,
and covers all uncharted territory outside the 3 known realms with hand-inked Fog of War.
"""

import math
import os
import random
import re
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DW = os.path.join(ROOT, "desktop_widget")
OUT = os.path.join(ROOT, "app", "assets", "klara_known_lands_map.png")

W, H = 1280, 800
rng = random.Random(108)


def load_font(size, bold=False, italic=False):
    candidates = []
    if bold:
        candidates += [
            "/usr/share/fonts/noto/NotoSerif-Bold.ttf",
            "/usr/share/fonts/noto/NotoSerif-SemiBold.ttf",
            "/usr/share/fonts/noto/NotoSerif-Regular.ttf",
            "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf",
        ]
    elif italic:
        candidates += [
            "/usr/share/fonts/noto/NotoSerif-Italic.ttf",
            "/usr/share/fonts/noto/NotoSerif-Regular.ttf",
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
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def parse_buildings(js_filename):
    path = os.path.join(DW, js_filename)
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    pattern = re.compile(
        r'id:\s*"([^"]+)"[^}]*?bounds:\s*\{\s*x1:\s*(\d+),\s*y1:\s*(\d+),\s*x2:\s*(\d+),\s*y2:\s*(\d+)\s*\}',
        re.DOTALL,
    )
    out = []
    for m in pattern.finditer(text):
        out.append({
            "id": m.group(1),
            "x1": int(m.group(2)),
            "y1": int(m.group(3)),
            "x2": int(m.group(4)),
            "y2": int(m.group(5)),
        })
    return out


def jitter_line(draw, p0, p1, color, width=1, amp=0.9, step=8):
    x0, y0 = p0
    x1, y1 = p1
    dist = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(dist / step))
    pts = []
    for i in range(n + 1):
        u = i / n
        jx = 0 if i in (0, n) else rng.uniform(-amp, amp)
        jy = 0 if i in (0, n) else rng.uniform(-amp, amp)
        pts.append((x0 + (x1 - x0) * u + jx, y0 + (y1 - y0) * u + jy))
    draw.line(pts, fill=color, width=width)


def jitter_poly(draw, pts, fill=None, outline=None, amp=1.4, width=1):
    jpts = []
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        dist = math.hypot(x1 - x0, y1 - y0)
        segs = max(2, int(dist / 14))
        for s in range(segs):
            u = s / segs
            jpts.append((
                x0 + (x1 - x0) * u + rng.uniform(-amp, amp),
                y0 + (y1 - y0) * u + rng.uniform(-amp, amp),
            ))
    if fill:
        draw.polygon(jpts, fill=fill)
    if outline:
        draw.line(jpts + [jpts[0]], fill=outline, width=width)


def draw_dotted_trail(draw, pts, color, width=2, dash=7, gap=6):
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        pos = 0.0
        while pos < dist:
            u0 = pos / dist
            u1 = min(1.0, (pos + dash) / dist)
            ax = x0 + (x1 - x0) * u0 + rng.uniform(-0.6, 0.6)
            ay = y0 + (y1 - y0) * u0 + rng.uniform(-0.6, 0.6)
            bx = x0 + (x1 - x0) * u1 + rng.uniform(-0.6, 0.6)
            by = y0 + (y1 - y0) * u1 + rng.uniform(-0.6, 0.6)
            draw.line([(ax, ay), (bx, by)], fill=color, width=width)
            pos += dash + gap


def draw_tiny_tree(draw, x, y, ink, fill):
    draw.ellipse([x - 3, y - 5, x + 3, y + 1], fill=fill, outline=ink)
    draw.line([(x, y + 1), (x, y + 3)], fill=ink, width=1)


def draw_tiny_cap(draw, x, y, ink, fill):
    draw.pieslice([x - 5, y - 6, x + 5, y + 2], 180, 360, fill=fill, outline=ink)
    draw.line([(x, y - 1), (x, y + 3)], fill=ink, width=1)


def make_parchment():
    # Low-res smooth mottling upscaled for authentic watercolor/parchment grain
    small = Image.new("RGB", (160, 100))
    spx = small.load()
    for y in range(100):
        for x in range(160):
            base = 228 + rng.randint(-14, 12)
            spx[x, y] = (
                min(246, max(185, base + 4)),
                min(232, max(168, base - 12)),
                min(198, max(132, base - 42)),
            )
    parch = small.resize((W, H), Image.Resampling.BICUBIC).convert("RGBA")

    # Fine paper fiber grain + warm edge vignette + subtle folded map creases
    px = parch.load()
    for y in range(H):
        dy = (y - H * 0.5) / (H * 0.5)
        fold_y = max(0.0, 1.0 - abs(y - H * 0.5) / 5.0) * 11.0
        for x in range(W):
            dx = (x - W * 0.5) / (W * 0.5)
            fold_x = max(0.0, 1.0 - abs(x - W * 0.5) / 5.0) * 9.0
            dist = math.hypot(dx, dy)
            vig = max(0.0, dist - 0.58) * 52.0
            g = rng.randint(-4, 4)
            r, gr, b, _ = px[x, y]
            r = max(110, min(248, int(r - vig - fold_x - fold_y + g)))
            gr = max(92, min(234, int(gr - vig * 1.08 - fold_x - fold_y + g)))
            b = max(68, min(204, int(b - vig * 1.22 - fold_x - fold_y + g)))
            px[x, y] = (r, gr, b, 255)
    return parch


def main():
    img = make_parchment()

    INK = (54, 37, 23, 240)
    INK_MID = (86, 62, 41, 210)
    INK_SOFT = (112, 85, 58, 165)
    WATER = (164, 189, 194, 165)
    WATER_LINE = (82, 112, 122, 200)
    RED_INK = (138, 46, 34, 240)
    GREEN_WASH = (158, 178, 132, 95)
    BLUE_WASH = (146, 172, 178, 85)
    PLUM_WASH = (154, 124, 142, 85)

    f_title = load_font(24, bold=True)
    f_sub = load_font(12, italic=True)
    f_realm = load_font(18, bold=True)
    f_place = load_font(11, bold=True)
    f_note = load_font(11, italic=True)
    f_fog = load_font(13, italic=True)

    # ── 1. Soft watercolor terrain washes ONLY inside the 3 known realms ──
    wash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wdraw = ImageDraw.Draw(wash, "RGBA")
    # Widgetwick clearing (North-Central)
    wdraw.ellipse([365, 88, 865, 368], fill=GREEN_WASH)
    # Imladris Glade clearing (South-West)
    wdraw.ellipse([115, 428, 560, 712], fill=BLUE_WASH)
    # The Under-Canopy clearing (South-East)
    wdraw.ellipse([695, 420, 1155, 708], fill=PLUM_WASH)
    wash = wash.filter(ImageFilter.GaussianBlur(radius=22))
    img = Image.alpha_composite(img, wash)

    draw = ImageDraw.Draw(img, "RGBA")

    # ── 2. Connecting Known Trails between the 3 Realms ──
    # Widgetwick South -> Imladris North (Forest Path)
    draw_dotted_trail(draw, [(555, 342), (512, 385), (456, 425), (398, 462)], INK_MID, width=2)
    # Widgetwick East-South -> Under-Canopy North-West (Mossy Root Trail)
    draw_dotted_trail(draw, [(725, 336), (775, 376), (822, 420), (868, 462)], INK_MID, width=2)
    # Imladris East -> Under-Canopy West (Southern Track)
    draw_dotted_trail(draw, [(520, 610), (595, 622), (675, 616), (745, 595)], INK_SOFT, width=2)

    # Helper to map a realm's 1536x864 world coords into a parchment inset box
    def map_pt(wx, wy, rx, ry, rw, rh):
        return (rx + (wx / 1536.0) * rw, ry + (wy / 864.0) * rh)

    # ── 3b. KRAGDÛR HOLD (Directly North of Widgetwick Lake, parsed from KragdurData.js) ──
    kr_x, kr_y, kr_w, kr_h = 472, 18, 286, 108
    # Inked granite mountain peaks along Kragdûr's northern cliff edge
    for mx in range(kr_x + 12, kr_x + kr_w - 8, 26):
        draw.polygon([(mx - 12, kr_y + 18), (mx, kr_y + 4), (mx + 12, kr_y + 18)],
                     fill=(166, 154, 138, 175), outline=INK_MID)
    # Stone roads & buildings parsed from KragdurData.js
    kr_buildings = parse_buildings("KragdurData.js")
    for b in kr_buildings:
        if b["id"] == "plaza":
            continue
        p0 = map_pt(b["x1"], b["y1"], kr_x, kr_y, kr_w, kr_h)
        p1 = map_pt(b["x2"], b["y2"], kr_x, kr_y, kr_w, kr_h)
        draw.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=(124, 130, 140, 220), outline=INK)
    # Dotted lake-barge route across Widgetwick Lake between Kragdûr Pier & Widgetwick Pier
    draw_dotted_trail(draw, [(615, 112), (615, 134)], (52, 82, 96, 195), width=2)

    # ── 3. WIDGETWICK (Real layout from VillageData.js) ──
    ry_x, ry_y, ry_w, ry_h = 410, 116, 410, 230

    # Widgetwick Lake (real north-center position x: 360..800, y: 10..126)
    lake_pts = [
        map_pt(365, 22, ry_x, ry_y, ry_w, ry_h),
        map_pt(490, 10, ry_x, ry_y, ry_w, ry_h),
        map_pt(650, 12, ry_x, ry_y, ry_w, ry_h),
        map_pt(795, 24, ry_x, ry_y, ry_w, ry_h),
        map_pt(785, 112, ry_x, ry_y, ry_w, ry_h),
        map_pt(610, 126, ry_x, ry_y, ry_w, ry_h),
        map_pt(410, 122, ry_x, ry_y, ry_w, ry_h),
        map_pt(352, 74, ry_x, ry_y, ry_w, ry_h),
    ]
    jitter_poly(draw, lake_pts, fill=WATER, outline=WATER_LINE, amp=1.6, width=1)
    # Shoreline ripple lines
    for ry_r in (48, 76, 100):
        a = map_pt(420, ry_r, ry_x, ry_y, ry_w, ry_h)
        b = map_pt(540, ry_r, ry_x, ry_y, ry_w, ry_h)
        draw.line([a, b], fill=(82, 112, 122, 110), width=1)
    # Pier tick
    p_top = map_pt(661, 35, ry_x, ry_y, ry_w, ry_h)
    p_bot = map_pt(661, 128, ry_x, ry_y, ry_w, ry_h)
    draw.line([p_top, p_bot], fill=INK, width=2)

    # Main village roads (real street axes)
    ry_roads = [
        [(130, 222), (1440, 222)],  # Lakeside & East Avenue
        [(230, 124), (230, 640)],   # West Market Avenue
        [(340, 442), (1180, 442)],  # South Avenue
        [(230, 640), (1280, 640)],  # Far South Lane
        [(760, 222), (760, 640)],   # Central Cross Road
    ]
    for seg in ry_roads:
        p0 = map_pt(seg[0][0], seg[0][1], ry_x, ry_y, ry_w, ry_h)
        p1 = map_pt(seg[1][0], seg[1][1], ry_x, ry_y, ry_w, ry_h)
        jitter_line(draw, p0, p1, (148, 114, 76, 180), width=2, amp=0.7)

    # Real crop field furrows (West Veg & East Wheat)
    for fy in range(285, 420, 18):
        a = map_pt(520, fy, ry_x, ry_y, ry_w, ry_h)
        b = map_pt(720, fy, ry_x, ry_y, ry_w, ry_h)
        draw.line([a, b], fill=(146, 122, 68, 145), width=1)

    # Real Widgetwick buildings parsed from VillageData.js
    ry_buildings = parse_buildings("VillageData.js")
    for b in ry_buildings:
        p0 = map_pt(b["x1"], b["y1"], ry_x, ry_y, ry_w, ry_h)
        p1 = map_pt(b["x2"], b["y2"], ry_x, ry_y, ry_w, ry_h)
        is_klara = (b["id"] == "cartographer")
        roof_col = RED_INK if is_klara else (178, 122, 82, 220)
        # Tiny ink drop shadow
        draw.rectangle([p0[0] + 1.5, p0[1] + 1.5, p1[0] + 1.5, p1[1] + 1.5], fill=(64, 44, 28, 75))
        draw.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=roof_col, outline=INK, width=1)
        # Roof ridge line
        mid_y = (p0[1] + p1[1]) * 0.5
        draw.line([(p0[0] + 1, mid_y), (p1[0] - 1, mid_y)], fill=(64, 38, 22, 160), width=1)

    # Small tree clusters along Widgetwick edges
    for tx, ty in [(95, 190), (85, 290), (110, 480), (1380, 110), (1440, 210), (1450, 490), (1150, 560)]:
        pt = map_pt(tx, ty, ry_x, ry_y, ry_w, ry_h)
        draw_tiny_tree(draw, pt[0], pt[1], INK_MID, (124, 148, 102, 190))

    # ── 4. IMLADRIS GLADE (Real layout from ElvenData.js) ──
    el_x, el_y, el_w, el_h = 155, 458, 355, 200

    # Starlight Lagoon (central-south water basin in Imladris)
    el_lagoon = [
        map_pt(520, 440, el_x, el_y, el_w, el_h),
        map_pt(760, 405, el_x, el_y, el_w, el_h),
        map_pt(1040, 435, el_x, el_y, el_w, el_h),
        map_pt(1120, 580, el_x, el_y, el_w, el_h),
        map_pt(980, 745, el_x, el_y, el_w, el_h),
        map_pt(650, 765, el_x, el_y, el_w, el_h),
        map_pt(475, 625, el_x, el_y, el_w, el_h),
    ]
    jitter_poly(draw, el_lagoon, fill=WATER, outline=WATER_LINE, amp=1.6, width=1)
    # Sanctuary Island
    el_island = [
        map_pt(705, 515, el_x, el_y, el_w, el_h),
        map_pt(890, 505, el_x, el_y, el_w, el_h),
        map_pt(945, 595, el_x, el_y, el_w, el_h),
        map_pt(855, 665, el_x, el_y, el_w, el_h),
        map_pt(695, 645, el_x, el_y, el_w, el_h),
    ]
    jitter_poly(draw, el_island, fill=(224, 210, 178, 240), outline=INK_MID, amp=1.2, width=1)

    # Elven paths
    for seg in [
        [(290, 274), (1235, 282)],
        [(185, 424), (485, 470)],
        [(235, 618), (440, 754)],
        [(895, 412), (1385, 422)],
    ]:
        p0 = map_pt(seg[0][0], seg[0][1], el_x, el_y, el_w, el_h)
        p1 = map_pt(seg[1][0], seg[1][1], el_x, el_y, el_w, el_h)
        jitter_line(draw, p0, p1, (148, 124, 90, 165), width=2, amp=0.8)

    el_buildings = parse_buildings("ElvenData.js")
    for b in el_buildings:
        p0 = map_pt(b["x1"], b["y1"], el_x, el_y, el_w, el_h)
        p1 = map_pt(b["x2"], b["y2"], el_x, el_y, el_w, el_h)
        draw.rectangle([p0[0] + 1.5, p0[1] + 1.5, p1[0] + 1.5, p1[1] + 1.5], fill=(54, 44, 34, 70))
        draw.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=(138, 164, 174, 225), outline=INK, width=1)

    for tx, ty in [(110, 180), (140, 490), (110, 690), (1310, 190), (1390, 560), (1260, 680)]:
        pt = map_pt(tx, ty, el_x, el_y, el_w, el_h)
        draw_tiny_tree(draw, pt[0], pt[1], INK_MID, (112, 146, 118, 190))

    # ── 5. THE UNDER-CANOPY (Real layout from UnderCanopyData.js) ──
    uc_x, uc_y, uc_w, uc_h = 755, 456, 355, 200

    # Glowing Creek curving through the south-east of Under-Canopy
    creek_pts = [
        map_pt(640, 490, uc_x, uc_y, uc_w, uc_h),
        map_pt(760, 540, uc_x, uc_y, uc_w, uc_h),
        map_pt(900, 610, uc_x, uc_y, uc_w, uc_h),
        map_pt(1030, 710, uc_x, uc_y, uc_w, uc_h),
        map_pt(1080, 820, uc_x, uc_y, uc_w, uc_h),
    ]
    draw.line(creek_pts, fill=WATER_LINE, width=4)
    draw.line(creek_pts, fill=WATER, width=2)

    # Under-Canopy root paths
    for seg in [
        [(215, 282), (1310, 276)],
        [(175, 418), (1360, 435)],
        [(195, 635), (445, 639)],
        [(805, 281), (805, 640)],
    ]:
        p0 = map_pt(seg[0][0], seg[0][1], uc_x, uc_y, uc_w, uc_h)
        p1 = map_pt(seg[1][0], seg[1][1], uc_x, uc_y, uc_w, uc_h)
        jitter_line(draw, p0, p1, (140, 108, 80, 165), width=2, amp=0.8)

    uc_buildings = parse_buildings("UnderCanopyData.js")
    for b in uc_buildings:
        p0 = map_pt(b["x1"], b["y1"], uc_x, uc_y, uc_w, uc_h)
        p1 = map_pt(b["x2"], b["y2"], uc_x, uc_y, uc_w, uc_h)
        draw.ellipse([p0[0] + 1.5, p0[1] + 1.5, p1[0] + 1.5, p1[1] + 1.5], fill=(52, 34, 38, 70))
        draw.ellipse([p0[0], p0[1], p1[0], p1[1]], fill=(164, 110, 132, 225), outline=INK, width=1)

    for tx, ty in [(90, 260), (680, 220), (940, 210), (1420, 280), (1380, 560), (680, 740)]:
        pt = map_pt(tx, ty, uc_x, uc_y, uc_w, uc_h)
        draw_tiny_cap(draw, pt[0], pt[1], INK_MID, (152, 102, 126, 195))

    # ── 5b. DUSKHOLLOW VILLAGE (Real layout from DuskhollowData.js) ──
    dh_x, dh_y, dh_w, dh_h = 88, 178, 254, 152
    # Alpine Moon-Lake & Gorge Creek
    dh_lake = [
        map_pt(370, 20, dh_x, dh_y, dh_w, dh_h),
        map_pt(830, 20, dh_x, dh_y, dh_w, dh_h),
        map_pt(800, 110, dh_x, dh_y, dh_w, dh_h),
        map_pt(400, 110, dh_x, dh_y, dh_w, dh_h),
    ]
    jitter_poly(draw, dh_lake, fill=WATER, outline=WATER_LINE, amp=1.2, width=1)
    dh_creek = [map_pt(496, yy, dh_x, dh_y, dh_w, dh_h) for yy in (110, 300, 520, 780)]
    draw.line(dh_creek, fill=WATER_LINE, width=3)
    draw.line(dh_creek, fill=WATER, width=2)
    # Duskhollow cobblestone avenues
    for seg in [[(130, 232), (1360, 232)], [(140, 434), (1360, 434)], [(140, 678), (1200, 678)]]:
        p0 = map_pt(seg[0][0], seg[0][1], dh_x, dh_y, dh_w, dh_h)
        p1 = map_pt(seg[1][0], seg[1][1], dh_x, dh_y, dh_w, dh_h)
        jitter_line(draw, p0, p1, (112, 116, 128, 175), width=2, amp=0.6)
    dh_buildings = parse_buildings("DuskhollowData.js")
    for b in dh_buildings:
        p0 = map_pt(b["x1"], b["y1"], dh_x, dh_y, dh_w, dh_h)
        p1 = map_pt(b["x2"], b["y2"], dh_x, dh_y, dh_w, dh_h)
        draw.rectangle([p0[0] + 1.5, p0[1] + 1.5, p1[0] + 1.5, p1[1] + 1.5], fill=(42, 46, 58, 70))
        draw.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=(92, 108, 134, 225), outline=INK, width=1)

    # ── 6. HAND-INKED FOG OF WAR over all uncharted outer regions ──
    # Layered misty fog-of-war outside the 4 surveyed realm clearings & trails
    fog_mask = Image.new("L", (W, H), 235)
    fmd = ImageDraw.Draw(fog_mask)
    # Organic scalloped clearings for the 4 known realms + connecting trails
    fmd.ellipse([365, 86, 868, 374], fill=0)
    fmd.ellipse([54, 146, 376, 386], fill=0)
    fmd.ellipse([115, 424, 558, 710], fill=0)
    fmd.ellipse([700, 420, 1158, 710], fill=0)
    # Trail corridors through the fog
    fmd.line([(338, 256), (435, 238)], fill=0, width=64)
    fmd.line([(228, 340), (268, 456)], fill=0, width=62)
    fmd.line([(555, 342), (398, 462)], fill=0, width=82)
    fmd.line([(725, 336), (868, 462)], fill=0, width=82)
    fmd.line([(520, 610), (745, 595)], fill=0, width=56)
    fog_mask = fog_mask.filter(ImageFilter.GaussianBlur(radius=38))

    # Rich smoky umber-parchment fog with internal billowing texture
    fog_tex = Image.new("RGBA", (W, H), (164, 145, 116, 205))
    ft_draw = ImageDraw.Draw(fog_tex, "RGBA")
    for _ in range(95):
        bx = rng.randint(-40, W + 40)
        by = rng.randint(-40, H + 40)
        brx = rng.randint(55, 145)
        bry = rng.randint(28, 75)
        shade = rng.choice([(198, 182, 152, 75), (142, 122, 94, 65), (212, 198, 170, 55)])
        ft_draw.ellipse([bx - brx, by - bry, bx + brx, by + bry], fill=shade)
    fog_tex = fog_tex.filter(ImageFilter.GaussianBlur(radius=20))

    fog_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fog_layer.paste(fog_tex, (0, 0), fog_mask)
    img = Image.alpha_composite(img, fog_layer)
    draw = ImageDraw.Draw(img, "RGBA")

    # Delicate hand-inked swirling mist wisps in the uncharted fog margins
    mist_swirls = [
        (110, 230, 80), (195, 290, 70), (130, 355, 75), (245, 200, 65),
        (1025, 260, 82), (1120, 325, 76), (1055, 380, 68), (1175, 485, 65),
        (560, 56, 72), (740, 56, 70), (620, 742, 85),
    ]
    for sx, sy, sw in mist_swirls:
        jitter_line(draw, (sx - sw * 0.5, sy), (sx + sw * 0.5, sy - 4), (96, 76, 54, 88), width=1, amp=1.8, step=10)
        jitter_line(draw, (sx - sw * 0.35, sy + 7), (sx + sw * 0.42, sy + 4), (96, 76, 54, 72), width=1, amp=1.6, step=10)
        draw.arc([sx + sw * 0.32, sy - 11, sx + sw * 0.54, sy + 1], 190, 355, fill=(96, 76, 54, 85), width=1)

    # Subtle "Uncharted" cartographic inscriptions in the fog
    draw.text((1042, 316), "Uncharted", fill=(86, 65, 44, 155), font=f_fog)
    draw.text((580, 730), "Uncharted", fill=(86, 65, 44, 145), font=f_fog)

    # ── 7. Decorative Double Map Border ──
    draw.rectangle([18, 18, W - 18, H - 18], outline=INK, width=3)
    draw.rectangle([26, 26, W - 26, H - 26], outline=INK_MID, width=1)
    for x in range(44, W - 44, 52):
        draw.line([(x, 18), (x, 26)], fill=INK_MID, width=1)
        draw.line([(x, H - 26), (x, H - 18)], fill=INK_MID, width=1)
    for y in range(44, H - 44, 52):
        draw.line([(18, y), (26, y)], fill=INK_MID, width=1)
        draw.line([(W - 26, y), (W - 18, y)], fill=INK_MID, width=1)

    # ── 8. Title Cartouche (Top-Left) ──
    draw.rectangle([42, 38, 456, 108], fill=(240, 226, 196, 238), outline=INK, width=2)
    draw.rectangle([47, 43, 451, 103], outline=INK_MID, width=1)
    draw.text((58, 50), "CHART OF THE KNOWN LANDS", fill=INK, font=f_title)
    draw.text((60, 81), "Surveyed & Inked by Klara of Widgetwick", fill=INK_MID, font=f_sub)

    # ── 9. Compass Rose (Top-Right) ──
    cx_r, cy_r = 1152, 132
    draw.ellipse([cx_r - 44, cy_r - 44, cx_r + 44, cy_r + 44], fill=(240, 226, 196, 220), outline=INK, width=2)
    draw.ellipse([cx_r - 37, cy_r - 37, cx_r + 37, cy_r + 37], outline=INK_MID, width=1)
    for ang, length, col in [
        (0, 36, INK), (90, 36, INK), (180, 36, INK), (270, 43, RED_INK),
        (45, 24, INK_MID), (135, 24, INK_MID), (225, 24, INK_MID), (315, 24, INK_MID),
    ]:
        rad = math.radians(ang)
        rad_l = math.radians(ang - 90)
        rad_r = math.radians(ang + 90)
        wb = 6 if ang % 90 == 0 else 4
        tip = (cx_r + math.cos(rad) * length, cy_r + math.sin(rad) * length)
        p1 = (cx_r + math.cos(rad_l) * wb, cy_r + math.sin(rad_l) * wb)
        p2 = (cx_r + math.cos(rad_r) * wb, cy_r + math.sin(rad_r) * wb)
        draw.polygon([tip, p1, (cx_r, cy_r)], fill=col)
        draw.polygon([tip, p2, (cx_r, cy_r)], fill=(238, 224, 194, 240), outline=INK_MID)
    draw.text((cx_r - 6, cy_r - 63), "N", fill=RED_INK, font=f_realm)
    draw.text((cx_r - 4, cy_r + 46), "S", fill=INK, font=f_place)
    draw.text((cx_r + 49, cy_r - 6), "E", fill=INK, font=f_place)
    draw.text((cx_r - 60, cy_r - 6), "W", fill=INK, font=f_place)

    # ── 10. Crisp Inked Labels for Real Places Only ──
    def ink_label(x, y, text, font=f_place, col=INK):
        draw.text((x + 1, y + 1), text, fill=(244, 232, 206, 215), font=font)
        draw.text((x, y), text, fill=col, font=font)

    # Kragdûr Hold labels (directly north of Widgetwick Lake)
    ink_label(764, 52, "KRAGDÛR HOLD", f_realm, RED_INK)
    ink_label(766, 72, "North Mines & Ore Pier", f_note, INK_MID)

    # Duskhollow Village labels
    ink_label(132, 338, "DUSKHOLLOW", f_realm, RED_INK)
    ink_label(162, 184, "Moon-Lake", f_note, (52, 82, 92, 235))
    ink_label(274, 294, "Howling Ring", f_note, INK_MID)

    # Widgetwick labels
    ink_label(540, 344, "WIDGETWICK", f_realm, RED_INK)
    ink_label(526, 134, "Widgetwick Lake", f_note, (52, 82, 92, 235))
    ink_label(436, 186, "Market", f_note, INK_MID)
    ink_label(544, 216, "Farms", f_note, INK_MID)
    ink_label(722, 146, "Klara's Studio", f_note, RED_INK)
    ink_label(664, 304, "Windmill", f_note, INK_MID)

    # Imladris Glade labels
    ink_label(252, 668, "IMLADRIS GLADE", f_realm, RED_INK)
    ink_label(318, 578, "Starlight Lagoon", f_note, (52, 82, 92, 235))
    ink_label(334, 514, "Grand Hall", f_note, INK_MID)
    ink_label(432, 536, "Observatory", f_note, INK_MID)

    # The Under-Canopy labels
    ink_label(838, 666, "THE UNDER-CANOPY", f_realm, RED_INK)
    ink_label(912, 492, "Crossroads", f_note, INK_MID)
    ink_label(806, 594, "Forge", f_note, INK_MID)
    ink_label(992, 520, "Canteen Hall", f_note, INK_MID)

    # Real connecting trails
    ink_label(466, 398, "Forest Path", f_note, INK_MID)
    ink_label(766, 386, "Mossy Root Trail", f_note, INK_MID)

    # ── 11. Scale Bar (Bottom-Left) ──
    draw.rectangle([42, H - 82, 250, H - 36], fill=(240, 226, 196, 225), outline=INK_MID, width=1)
    draw.text((54, H - 76), "SCALE OF LEAGUES", fill=INK, font=f_place)
    for i in range(4):
        bx = 54 + i * 42
        draw.rectangle([bx, H - 58, bx + 42, H - 51], fill=INK if i % 2 == 0 else (240, 226, 196, 255), outline=INK)
    draw.text((52, H - 49), "0", fill=INK_MID, font=f_note)
    draw.text((134, H - 49), "2", fill=INK_MID, font=f_note)
    draw.text((216, H - 49), "4 Lgs", fill=INK_MID, font=f_note)

    img.save(OUT)
    print(f"Saved {OUT} ({W}x{H}) with {len(ry_buildings)} Widgetwick, {len(el_buildings)} Elven, {len(uc_buildings)} Under-Canopy structures.")


if __name__ == "__main__":
    main()
