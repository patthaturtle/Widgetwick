"""Hand-crafted pixel-art dungeon props for Vilewick (Village #6).

Richly shaded, outlined, multi-detail 16-bit RPG pixel art with grounded drop shadows,
3-to-4 tone bevels, woodgrain/stone texture, and storytelling clutter:
  - Matching 25x25 Mahogany & Gold Treasure Chests (closed + overflowing open gold/gems, exact match to Pet Mimic!)
  - Treasury Hoard: 3D Gold Coin Mounds, Gold Bullion Pallets, Velvet Relic Pedestals (Crown/Orb/Scepter), Brass Candelabra
  - Rich Hand-Crafted Tables: Canteen Banquet Tables, War Room Strategy Table, 5 Room-Specific Work Desks,
    9 Styled Round Tables, Stone Necromancy Bone-Assembly Slab
  - Hammered Cast-Iron Grand Doom Cauldron, Coopered Wooden Dye Vats, Glass Alchemy Specimen Vats
  - Ornate Baroque Mirror, Pagoda Doomsday Gong, Easel Chalkboard, Cobblestone Fireplaces, Forge & Anvil
  - Brewing Kegs, Slime Feeding Troughs, Brick Bakery Oven, Cast-Iron Kitchen Stove, Butcher Block,
    Copper Pot Rack, Carved Scullery Wash Sink, Oak Stools, Hanging Hooded Cloak Rack, Riveted Spike Pad
"""
import math
from PIL import Image, ImageDraw

OUT = (16, 17, 20, 255)

try:
    from character_style import selective_outline
    import prop_style as ps
except ImportError:  # imported as art.vilewick_props_art
    from art.character_style import selective_outline
    from art import prop_style as ps


def _shadow_ellipse(d, box, alpha=135):
    d.ellipse(box, fill=(10, 11, 14, alpha))


# =========================================================================
# TREASURY VAULT HOARD & MATCHING 25x25 CHUNKY CHESTS
# =========================================================================

def draw_treasure_chest(open_gold=False):
    """25x25 chunky mahogany & hammered-gold treasure chest matching Pet Mimic's exact 25x25 world scale!"""
    im = Image.new("RGBA", (25, 25), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [1, 18, 23, 24], 150)

    wood_dark = (88, 48, 26, 255)
    wood_mid = (128, 72, 38, 255)
    wood_hi = (164, 98, 52, 255)
    gold_dark = (146, 102, 28, 255)
    gold_mid = (214, 166, 52, 255)
    gold_hi = (252, 224, 112, 255)

    if not open_gold:
        # Closed domed mahogany & gold-banded chest (matches Pet Mimic frame 0 silhouette & palette!)
        # Lower chest box
        d.rounded_rectangle([2, 11, 22, 22], radius=2, fill=wood_dark, outline=OUT)
        d.rectangle([4, 12, 20, 20], fill=wood_mid)
        # Plank seams & vertical shading
        d.line([4, 15, 20, 15], fill=wood_dark)
        d.line([4, 18, 20, 18], fill=wood_dark)
        d.line([4, 13, 20, 13], fill=wood_hi)
        # Domed arched lid
        d.rounded_rectangle([2, 4, 22, 13], radius=4, fill=wood_mid, outline=OUT)
        d.rectangle([4, 6, 20, 10], fill=wood_hi)
        d.line([5, 6, 19, 6], fill=(192, 126, 72, 255))
        d.line([3, 11, 21, 11], fill=wood_dark)
        # Heavy vertical gold straps + rivets
        for sx in (5, 17):
            d.rectangle([sx, 4, sx + 2, 22], fill=gold_mid, outline=OUT)
            d.line([sx + 1, 5, sx + 1, 21], fill=gold_hi)
            d.point((sx + 1, 8), fill=gold_dark)
            d.point((sx + 1, 16), fill=gold_dark)
        # Horizontal gold rim band
        d.rectangle([2, 10, 22, 13], fill=gold_mid, outline=OUT)
        d.line([3, 11, 21, 11], fill=gold_hi)
        # Central ornate lockplate & keyhole
        d.rectangle([10, 10, 14, 16], fill=gold_hi, outline=OUT)
        d.rectangle([11, 11, 13, 15], fill=gold_mid)
        d.point((12, 12), fill=OUT)
        d.point((12, 13), fill=OUT)
        # Corner gold studs
        for cx, cy in [(3, 20), (21, 20)]:
            d.point((cx, cy), fill=gold_hi)
    else:
        # Open overflowing gold-and-jewels treasure chest!
        # Raised open lid behind
        d.rounded_rectangle([2, 1, 22, 10], radius=3, fill=wood_dark, outline=OUT)
        d.rectangle([4, 3, 20, 8], fill=(66, 36, 20, 255))
        d.line([3, 2, 21, 2], fill=gold_mid)
        d.rectangle([5, 1, 7, 9], fill=gold_mid, outline=OUT)
        d.rectangle([17, 1, 19, 9], fill=gold_mid, outline=OUT)
        # Lower chest box
        d.rounded_rectangle([2, 11, 22, 22], radius=2, fill=wood_dark, outline=OUT)
        d.rectangle([4, 13, 20, 20], fill=wood_mid)
        d.line([4, 16, 20, 16], fill=wood_dark)
        d.line([4, 19, 20, 19], fill=wood_dark)
        # Overflowing glinting gold mound + ruby/emerald/sapphire gems!
        d.ellipse([3, 6, 21, 14], fill=gold_dark, outline=OUT)
        d.ellipse([4, 7, 20, 13], fill=gold_mid)
        for gx, gy in [(7, 9), (10, 8), (13, 9), (16, 8), (11, 11), (15, 11), (8, 11)]:
            d.ellipse([gx - 2, gy - 1, gx + 2, gy + 1], fill=gold_hi, outline=gold_dark)
        # Sparkling jewels peeking out
        d.rectangle([7, 8, 9, 10], fill=(228, 48, 68, 255), outline=OUT)    # ruby
        d.point((8, 8), fill=(255, 196, 204, 255))
        d.rectangle([14, 7, 16, 9], fill=(56, 214, 118, 255), outline=OUT)   # emerald
        d.point((15, 7), fill=(214, 255, 228, 255))
        d.rectangle([11, 9, 13, 11], fill=(78, 178, 248, 255), outline=OUT)  # sapphire
        # Front gold straps & rim
        for sx in (5, 17):
            d.rectangle([sx, 12, sx + 2, 22], fill=gold_mid, outline=OUT)
            d.line([sx + 1, 13, sx + 1, 21], fill=gold_hi)
        d.rectangle([2, 11, 22, 13], fill=gold_mid, outline=OUT)
        d.line([3, 12, 21, 12], fill=gold_hi)
        d.rectangle([10, 11, 14, 16], fill=gold_hi, outline=OUT)
        d.point((12, 13), fill=OUT)
        # Stray coins spilled at front base
        d.ellipse([4, 21, 7, 23], fill=gold_hi, outline=gold_dark)
        d.ellipse([18, 21, 21, 23], fill=gold_mid, outline=gold_dark)
    return im


def draw_gold_hoard(size="big"):
    """Hand-pixelled asymmetric gold coin mound with dithered shading, stray floor coins & subtle gems."""
    import random as _r
    w, h = (42, 26) if size == "big" else (28, 19)
    rng = _r.Random(101 if size == "big" else 202)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    ps.soft_ground_shadow(im, 2, h - 8, w - 3, h - 1, 115)

    G_DD, G_D, G_M, G_L = ps.GOLD
    G_SP = (248, 232, 162, 255)
    cx = w * 0.48
    peak_y = 4 if size == "big" else 4
    base_y = h - 4

    # Asymmetric organic coin pile silhouette + top-left lit dithered coin clusters
    for y in range(peak_y, base_y + 1):
        t = (y - peak_y) / max(1.0, base_y - peak_y)
        half_w = (w * 0.44) * (t ** 0.72) + 2.0
        skew = math.sin(t * 4.5) * 1.6 + (1.2 if t > 0.5 else -0.6)
        x0 = max(2, int(cx - half_w + skew))
        x1 = min(w - 3, int(cx + half_w + skew * 0.6))
        for x in range(x0, x1 + 1):
            # Bumpiness along top edge
            if y == peak_y and abs(x - cx) > 2:
                continue
            nx = (x - cx) / max(1.0, half_w)
            light = -0.55 * nx - 0.55 * (t - 0.4) + ps.bayer2(x, y) * 0.25
            # Coin-sized sparkle clusters
            coin_hi = ((x * 3 + y * 5) % 7 == 0)
            if light > 0.36 or (coin_hi and light > 0.05):
                c = G_L
            elif light > -0.06:
                c = G_M
            elif light > -0.42:
                c = G_D
            else:
                c = G_DD
            if rng.random() < 0.06 and light > 0.1:
                c = G_SP
            px[x, y] = c

    # Subtle stray coins spilled onto floor around the mound
    for sx, sy in ([(4, base_y), (7, base_y + 1), (w - 6, base_y), (w - 9, base_y + 1), (13, base_y + 1)]
                   if size == "big" else [(3, base_y), (w - 5, base_y), (w - 8, base_y + 1)]):
        if 1 <= sx < w - 1 and 1 <= sy < h - 1:
            px[sx, sy] = G_M
            px[sx + 1, sy] = G_D

    # Subtle faceted jewels (muted crimson/emerald/sapphire, no harsh black box)
    def gem(gx, gy, d_col, m_col, l_col):
        if 2 <= gx < w - 2 and 2 <= gy < h - 2:
            px[gx, gy] = l_col; px[gx + 1, gy] = m_col
            px[gx, gy + 1] = m_col; px[gx + 1, gy + 1] = d_col

    gem(w // 2 - 6, h - 10, (108, 28, 38, 255), (176, 48, 62, 255), (236, 152, 160, 255))
    gem(w // 2 + 4, h - 9, (28, 96, 62, 255), (56, 158, 98, 255), (168, 228, 186, 255))
    if size == "big":
        gem(w // 2 - 1, 7, (34, 72, 126, 255), (68, 128, 196, 255), (186, 218, 246, 255))
        # Tipped gold chalice nestled on left slope
        for dy in range(4):
            for dx in range(4):
                px[9 + dx, 13 + dy] = G_L if dy == 0 else (G_M if dx < 3 else G_D)
        px[10, 14] = G_SP
    return ps.material_outline(im, ps.OUT_WARM, 0.42)


def draw_gold_bullion_pallet():
    """30x22 weathered oak pallet with slightly uneven stack of shaded gold ingots."""
    im = Image.new("RGBA", (30, 22), (0, 0, 0, 0))
    px = im.load()
    ps.soft_ground_shadow(im, 2, 15, 27, 21, 110)

    W_DD, W_D, W_M, W_L = ps.WOOD_DARK
    ps.draw_wood_box(px, 3, 14, 26, 18, ps.WOOD_DARK, seed=31, horizontal=True)
    # Pallet feet
    for fx in (4, 5, 6, 23, 24, 25):
        px[fx, 19] = W_DD; px[fx, 20] = W_DD
    px[5, 19] = W_D; px[24, 19] = W_D

    G_DD, G_D, G_M, G_L = ps.GOLD
    G_SP = (248, 234, 168, 255)

    def ingot(bx, by):
        for y in range(by, by + 5):
            inset = max(0, 2 - (y - by))
            for x in range(bx + inset, bx + 11 - inset):
                if y == by:
                    px[x, y] = G_SP if x < bx + 6 else G_L
                elif y == by + 1:
                    px[x, y] = G_L if x < bx + 8 else G_M
                elif y == by + 4:
                    px[x, y] = G_DD
                else:
                    px[x, y] = G_M if x < bx + 8 else G_D

    ingot(4, 10); ingot(15, 10)
    ingot(6, 6); ingot(14, 6)
    ingot(10, 2)
    return ps.material_outline(im, ps.OUT_WARM, 0.42)


def draw_velvet_pedestal(relic="crown"):
    """24x32 carved stone plinth with folded crimson velvet drape and shaded dark-overlord relic."""
    im = Image.new("RGBA", (24, 32), (0, 0, 0, 0))
    px = im.load()
    ps.soft_ground_shadow(im, 3, 24, 20, 31, 115)

    S_DD, S_D, S_M, S_L = ps.STONE
    C_DD, C_D, C_M, C_L = ps.CRIMSON
    G_DD, G_D, G_M, G_L = ps.GOLD

    # Stepped carved granite plinth with chiseled bevels & subtle wear
    for y in range(23, 29):
        for x in range(4, 20):
            if y == 23:
                px[x, y] = S_L if x < 14 else S_M
            elif y == 28:
                px[x, y] = S_DD
            else:
                px[x, y] = S_M if x < 12 else S_D
    px[6, 26] = S_DD; px[17, 25] = S_DD  # stone pits
    for y in range(14, 23):
        for x in range(6, 18):
            if x == 6 or x == 7:
                px[x, y] = S_L if y < 18 else S_M
            elif x >= 16:
                px[x, y] = S_DD
            else:
                px[x, y] = S_M if (x + y) % 5 else S_D

    # Draped crimson velvet cushion with vertical cloth folds & aged gold trim
    for y in range(10, 21):
        hw = 7 if y < 16 else max(4, 7 - (y - 15))
        for x in range(12 - hw, 12 + hw):
            fold = math.sin((x - 5) * 1.1)
            if y == 10:
                px[x, y] = C_L if x < 14 else C_M
            elif y == 17:
                px[x, y] = G_L if x < 12 else G_M
            elif y == 18:
                px[x, y] = G_D
            else:
                if fold > 0.35 and x < 15:
                    px[x, y] = C_L
                elif fold < -0.35 or x > 15:
                    px[x, y] = C_DD if y > 15 else C_D
                else:
                    px[x, y] = C_M
    # Gold corner tassels
    px[7, 20] = G_L; px[7, 21] = G_D
    px[16, 20] = G_M; px[16, 21] = G_DD

    if relic == "crown":
        for x in range(7, 17):
            px[x, 10] = G_D; px[x, 9] = G_M; px[x, 8] = G_L if x < 13 else G_M
        for sx, h_ in [(7, 4), (11, 6), (12, 6), (16, 4)]:
            for yy in range(9 - h_, 9):
                px[sx, yy] = G_L if sx < 13 else G_M
        px[8, 7] = G_M; px[15, 7] = G_D
        # Ruby center
        px[11, 8] = (212, 64, 78, 255); px[12, 8] = (148, 32, 46, 255); px[11, 7] = (244, 174, 180, 255)
    elif relic == "orb":
        # Lit jade/emerald orb in iron prongs
        for y in range(3, 11):
            for x in range(8, 16):
                nx, ny = (x - 11.5) / 3.8, (y - 6.8) / 3.8
                if nx * nx + ny * ny <= 1.0:
                    l = -0.6 * nx - 0.7 * ny
                    if l > 0.55:
                        px[x, y] = (196, 238, 206, 255)
                    elif l > 0.1:
                        px[x, y] = (92, 186, 132, 255)
                    elif l > -0.35:
                        px[x, y] = (48, 128, 86, 255)
                    else:
                        px[x, y] = (28, 74, 54, 255)
        for x in range(9, 15):
            px[x, 11] = G_M
        px[9, 10] = G_L; px[14, 10] = G_D
    else:
        # Angled scepter
        for i in range(10):
            sx, sy = 7 + i, 11 - i
            px[sx, sy] = G_L if i < 6 else G_M
            if sy + 1 < 13:
                px[sx, sy + 1] = G_D
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    px[16 + dx, 3 + dy] = (178, 48, 62, 255)
        px[15, 2] = (238, 164, 172, 255)
    return ps.material_outline(im, ps.OUT_COOL, 0.44)


def draw_candelabra():
    """18x28 tall ornate brass 3-branch vault candelabra with dripping candles."""
    im = Image.new("RGBA", (18, 28), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [4, 22, 14, 27], 130)
    # Brass base & stem
    d.polygon([(4, 25), (9, 21), (14, 25)], fill=(196, 152, 48, 255), outline=OUT)
    d.rectangle([8, 10, 10, 23], fill=(214, 168, 56, 255), outline=OUT)
    d.line([9, 11, 9, 22], fill=(252, 224, 118, 255))
    # Curved side arms
    d.arc([2, 8, 16, 16], 0, 180, fill=(214, 168, 56, 255), width=2)
    # 3 ivory candles + warm flames
    for cx, cy in [(3, 5), (9, 3), (15, 5)]:
        d.rectangle([cx - 1, cy, cx + 1, cy + 5], fill=(242, 234, 208, 255), outline=OUT)
        d.ellipse([cx - 1, cy - 3, cx + 1, cy], fill=(255, 194, 62, 255))
        d.point((cx, cy - 2), fill=(255, 248, 200, 255))
    return im


# =========================================================================
# RICH HAND-CRAFTED SHADED TABLES (REPLACING ALL BLAND FLAT TABLES!)
# =========================================================================

def draw_banquet_table(w=88, h=20, variant=0):
    """88x20 (or 68x24) rich dark-oak Canteen banquet table with woodgrain, crimson runner, stew bowls, pies, mugs & candles."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, h - 6, w - 3, h - 1], 140)

    # Sturdy carved legs & bottom cross-stretcher
    leg_top = max(8, h - 9)
    for lx in (5, w - 10):
        d.rectangle([lx, leg_top, lx + 4, h - 2], fill=(82, 50, 28, 255), outline=OUT)
        d.line([lx + 1, leg_top + 1, lx + 1, h - 3], fill=(118, 76, 44, 255))
    d.rectangle([9, h - 5, w - 10, h - 3], fill=(70, 44, 24, 255), outline=OUT)

    # Thick beveled oak apron & tabletop planks
    top_bot = h - 5
    plank_bot = h - 8
    d.rounded_rectangle([1, 2, w - 2, top_bot], radius=2, fill=(92, 56, 32, 255), outline=OUT)
    d.rectangle([3, 3, w - 4, plank_bot], fill=(138, 88, 48, 255))
    d.line([3, 3, w - 4, 3], fill=(176, 122, 70, 255))          # top bevel highlight
    d.line([3, 6, w - 4, 6], fill=(104, 64, 36, 255))           # plank seam 1
    if plank_bot >= 10:
        d.line([3, 10, w - 4, 10], fill=(104, 64, 36, 255))     # plank seam 2
    d.line([3, top_bot - 2, w - 4, top_bot - 2], fill=(74, 44, 24, 255))  # front bevel lip
    # Iron corner rivets
    for rx, ry in [(4, 4), (w - 6, 4), (4, plank_bot - 1), (w - 6, plank_bot - 1)]:
        d.rectangle([rx, ry, rx + 1, ry + 1], fill=(116, 122, 132, 255))

    # Woven crimson-gold table runner down the center
    run_y0, run_y1 = 5, min(10, plank_bot - 1)
    d.rectangle([7, run_y0, w - 8, run_y1], fill=(148, 36, 46, 255), outline=(84, 22, 28, 255))
    d.line([8, run_y0 + 1, w - 9, run_y0 + 1], fill=(214, 168, 62, 255))
    d.line([8, run_y1 - 1, w - 9, run_y1 - 1], fill=(214, 168, 62, 255))

    # Helper dishes for rich varied banquet clutter across 4 seat pairs!
    def bowl(cx, fill_col, herb=None):
        d.ellipse([cx - 4, 4, cx + 4, 10], fill=(108, 72, 46, 255), outline=OUT)
        d.ellipse([cx - 2, 5, cx + 2, 8], fill=fill_col)
        if herb:
            d.point((cx, 6), fill=herb)

    def mug(cx):
        d.rectangle([cx - 2, 3, cx + 2, 9], fill=(138, 146, 158, 255), outline=OUT)
        d.line([cx - 1, 3, cx + 1, 3], fill=(242, 238, 218, 255))

    def candle(cx):
        d.rectangle([cx - 1, 3, cx + 1, 9], fill=(242, 234, 208, 255), outline=OUT)
        d.ellipse([cx - 1, 1, cx + 1, 3], fill=(255, 206, 72, 255))

    def pie(cx):
        d.ellipse([cx - 5, 3, cx + 5, 10], fill=(198, 132, 62, 255), outline=OUT)
        d.ellipse([cx - 3, 4, cx + 3, 8], fill=(228, 166, 86, 255))
        d.line([cx - 2, 6, cx + 2, 6], fill=(154, 92, 42, 255))

    def trencher(cx):
        d.rectangle([cx - 7, 3, cx + 7, 10], fill=(158, 108, 62, 255), outline=OUT)
        d.ellipse([cx - 6, 4, cx, 9], fill=(214, 152, 72, 255), outline=(124, 74, 32, 255))
        d.polygon([(cx + 1, 9), (cx + 6, 9), (cx + 5, 4)], fill=(248, 206, 68, 255), outline=(146, 106, 26, 255))

    def pitcher(cx):
        d.rounded_rectangle([cx - 3, 1, cx + 3, 9], radius=2, fill=(214, 166, 54, 255), outline=OUT)
        d.line([cx - 1, 2, cx - 1, 8], fill=(252, 228, 126, 255))

    # Rich meal storytelling clutter spread cleanly across the full table length
    v = variant % 4
    if v == 0:
        bowl(14, (218, 134, 52, 255), (116, 214, 88, 255))
        mug(25)
        trencher(40)
        bowl(56, (196, 98, 48, 255))
        candle(67)
        mug(76)
    elif v == 1:
        bowl(14, (142, 204, 78, 255))
        pitcher(27)
        pie(43)
        candle(56)
        bowl(67, (214, 122, 54, 255))
        mug(78)
    elif v == 2:
        mug(12)
        pie(24)
        bowl(38, (218, 134, 52, 255), (242, 214, 96, 255))
        candle(49)
        trencher(64)
        mug(77)
    else:
        bowl(13, (196, 98, 48, 255), (116, 214, 88, 255))
        candle(24)
        trencher(38)
        pitcher(53)
        bowl(66, (142, 204, 78, 255))
        mug(77)
    return im


def draw_war_table():
    """58x36 carved mahogany War Strategy Table with brass caps, detailed Widgetwick map, pawns & compass."""
    im = Image.new("RGBA", (58, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 26, 55, 35], 150)

    # Heavy carved legs
    for lx in (5, 48):
        d.rectangle([lx, 24, lx + 4, 33], fill=(74, 40, 26, 255), outline=OUT)
        d.line([lx + 1, 25, lx + 1, 32], fill=(116, 66, 42, 255))

    # Rich mahogany beveled tabletop
    d.rounded_rectangle([2, 2, 55, 28], radius=3, fill=(84, 44, 28, 255), outline=OUT)
    d.rectangle([4, 4, 53, 24], fill=(122, 68, 42, 255))
    d.line([4, 4, 53, 4], fill=(166, 102, 66, 255))
    # Brass corner caps
    for cx, cy in [(3, 3), (50, 3), (3, 22), (50, 22)]:
        d.rectangle([cx, cy, cx + 4, cy + 3], fill=(214, 168, 56, 255), outline=OUT)
        d.point((cx + 1, cy + 1), fill=(252, 226, 124, 255))

    # Curled-edge parchment tactical map of Widgetwick
    d.rectangle([9, 6, 48, 23], fill=(232, 212, 166, 255), outline=(92, 66, 38, 255))
    d.line([10, 7, 47, 7], fill=(248, 236, 198, 255))
    d.line([10, 22, 47, 22], fill=(186, 162, 118, 255))
    # Painted river, village roads & green glade on parchment
    d.line([14, 18, 24, 12, 36, 14, 44, 9], fill=(92, 152, 186, 255), width=2)
    d.ellipse([20, 13, 30, 20], fill=(128, 174, 102, 255))
    # Dashed red invasion arrow
    d.line([13, 10, 22, 12], fill=(208, 52, 52, 255))
    d.line([25, 13, 33, 16], fill=(208, 52, 52, 255))
    # Tiny 3D carved wooden strategy pawns (red & violet) + brass compass!
    for px, py, col in [(15, 10, (226, 58, 62, 255)), (35, 16, (226, 58, 62, 255)), (41, 12, (162, 74, 214, 255))]:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=col, outline=OUT)
        d.point((px - 1, py - 1), fill=(255, 220, 220, 255))
    # Tiny brass candle at top-left corner of map
    d.rectangle([45, 5, 48, 10], fill=(244, 238, 212, 255), outline=OUT)
    d.ellipse([45, 2, 48, 5], fill=(255, 206, 74, 255))
    return im


def draw_work_desk(style="hr"):
    """44x26 richly shaded oak/walnut work desk with beveled top, drawers & room-specific clutter."""
    im = Image.new("RGBA", (44, 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 18, 41, 25], 145)

    # Desk pedestals / legs + drawer fronts
    d.rectangle([3, 14, 12, 23], fill=(82, 50, 28, 255), outline=OUT)
    d.rectangle([31, 14, 40, 23], fill=(82, 50, 28, 255), outline=OUT)
    # Recessed brass drawer pulls
    d.rectangle([5, 16, 10, 18], fill=(112, 72, 42, 255))
    d.point((7, 17), fill=(224, 178, 62, 255))
    d.rectangle([33, 16, 38, 18], fill=(112, 72, 42, 255))
    d.point((35, 17), fill=(224, 178, 62, 255))
    # Shadow knee-well in center
    d.rectangle([13, 15, 30, 21], fill=(38, 24, 16, 255))

    # Beveled hardwood tabletop with woodgrain lines
    d.rounded_rectangle([1, 3, 42, 17], radius=2, fill=(96, 60, 34, 255), outline=OUT)
    d.rectangle([3, 4, 40, 14], fill=(142, 92, 52, 255))
    d.line([3, 4, 40, 4], fill=(182, 128, 76, 255))
    d.line([3, 8, 40, 8], fill=(112, 70, 38, 255))
    d.line([3, 12, 40, 12], fill=(112, 70, 38, 255))

    if style == "alchemy":
        # Open alchemy journal, bubbling emerald & violet flasks, glowing crystal!
        d.rectangle([15, 5, 27, 13], fill=(238, 224, 182, 255), outline=(88, 62, 36, 255))
        d.line([21, 5, 21, 13], fill=(124, 92, 56, 255))
        d.ellipse([5, 5, 11, 12], fill=(82, 228, 104, 255), outline=OUT)
        d.point((7, 7), fill=(214, 255, 224, 255))
        d.ellipse([30, 6, 35, 12], fill=(196, 86, 244, 255), outline=OUT)
        d.polygon([(36, 11), (38, 4), (40, 11)], fill=(86, 224, 248, 255), outline=OUT)
    elif style == "hr":
        # Emerald baize blotter, stacked HR forms, crimson wax stamp, inkwell & feather quill!
        d.rectangle([12, 5, 31, 13], fill=(42, 96, 68, 255), outline=(26, 60, 44, 255))
        d.rectangle([15, 6, 24, 12], fill=(244, 236, 212, 255), outline=(124, 106, 78, 255))
        d.line([17, 8, 22, 8], fill=(72, 68, 64, 255))
        d.line([17, 10, 21, 10], fill=(72, 68, 64, 255))
        d.ellipse([26, 8, 29, 11], fill=(212, 48, 56, 255), outline=OUT)  # red wax stamp
        # Feather quill & inkpot on right
        d.rectangle([34, 8, 37, 12], fill=(38, 42, 52, 255), outline=OUT)
        d.line([36, 8, 40, 2], fill=(244, 240, 226, 255), width=2)
        # Stack of forms on left
        d.rectangle([4, 6, 10, 12], fill=(232, 222, 196, 255), outline=OUT)
    elif style == "guard":
        # Wanted poster of THE PIE, brass ring of keys, oil lantern & guard logbook!
        d.rectangle([5, 5, 15, 13], fill=(238, 220, 174, 255), outline=(92, 68, 38, 255))
        d.ellipse([8, 7, 12, 11], fill=(208, 138, 48, 255))  # tiny pie sketch!
        d.rectangle([19, 5, 30, 13], fill=(124, 42, 46, 255), outline=OUT)  # leather ledger
        d.line([21, 7, 28, 7], fill=(224, 178, 62, 255))
        # Glowing brass guard lantern
        d.rectangle([34, 4, 39, 12], fill=(255, 206, 74, 255), outline=OUT)
        d.rectangle([34, 3, 39, 5], fill=(168, 128, 42, 255), outline=OUT)
    elif style == "tailor":
        # Draped purple cape-in-progress, silver tailor shears, red/cyan thread spools & pincushion!
        d.polygon([(4, 6), (22, 5), (24, 16), (14, 19), (5, 15)], fill=(154, 58, 198, 255), outline=OUT)
        d.line([7, 8, 19, 8], fill=(204, 112, 244, 255))
        d.line([12, 11, 20, 14], fill=(244, 214, 96, 255))  # gold trim stitching!
        # Silver shears
        d.line([27, 6, 33, 12], fill=(194, 204, 218, 255), width=2)
        d.line([33, 6, 27, 12], fill=(194, 204, 218, 255), width=2)
        # Thread spools
        d.rectangle([35, 5, 38, 10], fill=(224, 56, 72, 255), outline=OUT)
        d.rectangle([38, 7, 41, 12], fill=(64, 196, 232, 255), outline=OUT)
    elif style == "kitchen":
        # Floured pastry dough, wooden rolling pin, lattice pie tin & fresh herbs!
        d.ellipse([6, 5, 19, 13], fill=(238, 228, 202, 255), outline=(176, 158, 124, 255))
        d.line([8, 9, 18, 7], fill=(156, 108, 60, 255), width=3)  # rolling pin
        # Baking pie tin
        d.ellipse([23, 5, 33, 13], fill=(148, 156, 168, 255), outline=OUT)
        d.ellipse([25, 6, 31, 11], fill=(214, 142, 52, 255))
        # Herb bundle & tomato
        d.ellipse([35, 6, 40, 11], fill=(84, 186, 72, 255), outline=OUT)
        d.ellipse([36, 9, 40, 13], fill=(218, 56, 52, 255), outline=OUT)
    return im


def draw_round_table(style="dorm", size=24):
    """24x24 richly shaded circular walnut/oak table with beveled edge, legs, drop shadow & room props."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, size - 9, size - 3, size - 1], 145)

    # Turned oak pedestal & splayed legs
    cx = size // 2
    d.rectangle([cx - 6, size - 10, cx - 3, size - 3], fill=(78, 48, 28, 255), outline=OUT)
    d.rectangle([cx + 3, size - 10, cx + 6, size - 3], fill=(78, 48, 28, 255), outline=OUT)
    d.rectangle([cx - 2, size - 10, cx + 2, size - 2], fill=(96, 60, 34, 255), outline=OUT)

    # Beveled circular tabletop with woodgrain sheen
    d.ellipse([1, 2, size - 2, size - 6], fill=(92, 56, 32, 255), outline=OUT)
    d.ellipse([3, 3, size - 4, size - 8], fill=(142, 92, 52, 255))
    d.arc([4, 4, size - 5, size - 9], 200, 340, fill=(184, 132, 78, 255))
    d.line([4, size // 2 - 2, size - 5, size // 2 - 2], fill=(112, 70, 38, 255))

    if style == "archives":
        # Open illuminated grimoire + glowing brass candle
        d.rectangle([5, 6, 15, 13], fill=(242, 228, 186, 255), outline=(92, 54, 34, 255))
        d.line([10, 6, 10, 13], fill=(134, 96, 56, 255))
        d.point((7, 8), fill=(196, 52, 58, 255))
        d.rectangle([16, 5, 19, 10], fill=(244, 236, 208, 255), outline=OUT)
        d.point((17, 4), fill=(255, 206, 74, 255))
    elif style == "dorm":
        # Playing cards, dice & cider mug
        d.rectangle([6, 7, 10, 11], fill=(244, 240, 228, 255), outline=OUT)
        d.point((8, 9), fill=(214, 48, 56, 255))
        d.rectangle([9, 8, 13, 12], fill=(244, 240, 228, 255), outline=OUT)
        d.rectangle([15, 6, 19, 11], fill=(144, 152, 166, 255), outline=OUT)
        d.line([16, 6, 18, 6], fill=(248, 244, 224, 255))
    elif style == "apothecary":
        # Mortar & pestle + red & green potion vials
        d.ellipse([5, 7, 12, 13], fill=(112, 116, 124, 255), outline=OUT)
        d.ellipse([7, 8, 10, 11], fill=(96, 208, 92, 255))
        d.ellipse([14, 5, 18, 10], fill=(224, 56, 68, 255), outline=OUT)
        d.ellipse([13, 9, 17, 13], fill=(78, 218, 114, 255), outline=OUT)
    elif style == "brewery":
        # Tall brass pitcher & 2 foaming tankards
        d.rounded_rectangle([8, 3, 14, 11], radius=2, fill=(216, 168, 54, 255), outline=OUT)
        d.line([10, 4, 10, 10], fill=(252, 228, 128, 255))
        d.rectangle([15, 7, 19, 12], fill=(138, 146, 158, 255), outline=OUT)
        d.line([16, 7, 18, 7], fill=(248, 244, 226, 255))
    elif style == "sanctum":
        # Purple velvet lectern cloth + glowing violet ritual tome
        d.ellipse([4, 4, size - 5, size - 9], fill=(104, 44, 138, 255), outline=(214, 168, 62, 255))
        d.rectangle([7, 6, 16, 13], fill=(238, 224, 184, 255), outline=OUT)
        d.point((11, 9), fill=(186, 98, 255, 255))
    elif style == "ossuary":
        # Bone ledger & glowing emerald skull-candle
        d.rectangle([5, 6, 14, 13], fill=(76, 62, 86, 255), outline=OUT)
        d.line([7, 8, 12, 8], fill=(116, 248, 186, 255))
        d.ellipse([15, 6, 20, 11], fill=(238, 232, 212, 255), outline=OUT)
        d.point((17, 4), fill=(96, 248, 178, 255))
    elif style == "guard_post":
        # Ledger & key ring
        d.rectangle([5, 6, 14, 12], fill=(238, 224, 184, 255), outline=OUT)
        d.ellipse([15, 7, 19, 11], outline=(224, 178, 62, 255))
    elif style == "cell_tea":
        # Tiny dainty tea table with teapot & teacup
        d.ellipse([5, 4, 11, 10], fill=(232, 228, 216, 255), outline=OUT)
        d.point((7, 6), fill=(214, 168, 56, 255))
    elif style == "cell_pie":
        # Ornate crimson-draped maximum-security pie pedestal!
        d.ellipse([3, 3, size - 4, size - 8], fill=(148, 34, 48, 255), outline=(218, 172, 62, 255))
    return im


def draw_cloak_rack():
    """68x32 weathered timber rack draped with 4 folded, muted-tone minion cloaks."""
    im = Image.new("RGBA", (68, 32), (0, 0, 0, 0))
    px = im.load()
    ps.soft_ground_shadow(im, 4, 26, 63, 31, 95)

    W_DD, W_D, W_M, W_L = ps.WOOD_OAK
    # Top rail & wall brackets
    ps.draw_wood_box(px, 4, 4, 63, 6, ps.WOOD_OAK, seed=41, horizontal=True)
    for bx in (7, 58):
        for y in range(2, 10):
            px[bx, y] = W_D; px[bx + 1, y] = W_M; px[bx + 2, y] = W_DD

    # 4 muted minion cloaks with soft vertical cloth folds
    cloaks = [
        (11, (148, 46, 54)),
        (25, (108, 62, 138)),
        (39, (56, 122, 74)),
        (53, (56, 106, 148)),
    ]
    for idx, (cx, rgb) in enumerate(cloaks):
        dd, d, m, l = ps.ramp4(rgb)
        # Brass peg
        px[cx, 3] = ps.GOLD[3]; px[cx + 1, 3] = ps.GOLD[1]
        hem = 26 + (idx % 2)
        for y in range(7, hem):
            t = (y - 7) / max(1.0, hem - 7)
            hw = int(2 + t * 3.5)
            for x in range(cx - hw, cx + hw + 1):
                if y == hem - 1:
                    px[x, y] = dd
                elif x <= cx - hw + 1:
                    px[x, y] = l if y < hem - 4 else m
                elif x >= cx + hw - 1:
                    px[x, y] = dd
                elif (x - cx) == 1:
                    px[x, y] = d
                else:
                    px[x, y] = m if (x + y) % 5 else d
        # Gold clasp at collar
        px[cx, 8] = ps.GOLD[3]; px[cx + 1, 8] = ps.GOLD[2]
    return ps.material_outline(im, ps.OUT_WARM, 0.42)


def draw_spike_pad():
    """66x46 recessed cast-iron spike-trap testing plate with beveled hazard trim, bolts & shadow wells."""
    im = Image.new("RGBA", (66, 46), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Recessed stone rim + beveled metal frame
    d.rectangle([0, 0, 65, 45], fill=(38, 40, 46, 255), outline=OUT)
    d.rectangle([2, 2, 63, 43], fill=(56, 60, 68, 255), outline=(88, 94, 106, 255))
    # Shaded yellow/black diagonal hazard stripes along top & bottom edges
    for hx in range(3, 61, 8):
        d.polygon([(hx, 2), (hx + 4, 2), (hx + 2, 6), (hx - 1, 6)], fill=(230, 174, 44, 255))
        d.polygon([(hx, 39), (hx + 4, 39), (hx + 2, 43), (hx - 1, 43)], fill=(230, 174, 44, 255))
    # Recessed brushed steel plate + seam lines + corner rivets
    d.rectangle([4, 7, 61, 38], fill=(48, 52, 58, 255), outline=(28, 30, 36, 255))
    d.line([5, 8, 60, 8], fill=(74, 80, 90, 255))
    d.line([33, 8, 33, 37], fill=(32, 34, 40, 255))
    for rx, ry in [(6, 9), (59, 9), (6, 36), (59, 36)]:
        d.point((rx, ry), fill=(134, 142, 156, 255))
    # 12 recessed circular spike apertures with inner bevel shadow
    for sy in (14, 23, 32):
        for sx in (12, 25, 39, 52):
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(16, 17, 20, 255), outline=(92, 98, 110, 255))
            d.arc([sx - 3, sy - 3, sx + 3, sy + 3], 35, 165, fill=(132, 140, 154, 255))
    return im


# =========================================================================
# EXISTING HAND-CRAFTED PROPS (ENHANCED SHADING & STRUCTURE!)
# =========================================================================

def _bayer2(x, y):
    return ((0, 2, 3, 1)[(x & 1) + 2 * (y & 1)]) / 4.0 - 0.375


def draw_grand_cauldron():
    """64x54 hand-shaded cast-iron doom cauldron.

    Built from a lit sphere-normal model (key light top-left, ember bounce from below) quantised
    to a 5-tone iron ramp with ordered dither, then given deliberate flaws: a lopsided belly,
    a dented + rust-patched side, uneven rivets, a chipped rim, a rope-wrapped handle opposite
    a snapped one, mismatched legs, soot streaks and a crooked ladle."""
    import random as _r
    import numpy as np
    rng = _r.Random(66)
    W, H = 64, 54
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = im.load()
    IRON = [(18, 19, 25), (33, 35, 45), (52, 56, 69), (80, 87, 102), (126, 136, 152)]
    EMBER = [(120, 38, 20), (214, 82, 26), (255, 150, 40), (255, 214, 96)]

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            px[x, y] = (*c[:3], 255)

    # --- hearth: scorched stones + irregular log pile + embers (not a clean ellipse) ---
    for y in range(36, 53):
        for x in range(4, 60):
            nx, ny = (x - 31.5) / 27.5, (y - 45) / 8.0
            r = nx * nx + ny * ny + 0.12 * math.sin(x * 0.9) + 0.08 * math.sin(y * 1.7 + x * 0.3)
            if r < 1.0:
                tone = (30, 27, 28) if r < 0.55 else (52, 48, 46)
                if rng.random() < 0.12:
                    tone = (70, 64, 60)
                put(x, y, tone)
    for lx0, ly0, lx1, ly1 in [(14, 47, 30, 43), (34, 43, 49, 47), (22, 49, 42, 49)]:
        n = max(abs(lx1 - lx0), abs(ly1 - ly0))
        for i in range(n + 1):
            x = lx0 + (lx1 - lx0) * i // n; y = ly0 + (ly1 - ly0) * i // n
            put(x, y, (74, 46, 28)); put(x, y + 1, (44, 28, 20))
            if i % 3 == 0:
                put(x, y - 1, (104, 66, 38))
    for ex, ey in [(19, 46), (26, 47), (33, 45), (40, 47), (45, 45), (29, 50), (37, 49), (23, 44)]:
        c = EMBER[rng.randint(0, 3)]
        put(ex, ey, c); put(ex + 1, ey, EMBER[max(0, EMBER.index(c) - 1)])
        if rng.random() < 0.5:
            put(ex, ey - 1, EMBER[min(3, EMBER.index(c) + 1)])

    # --- legs: three uneven cast stubs, one cracked + shimmed with a stone ---
    for lx, ly0, ly1, wdt in [(15, 37, 46, 4), (45, 38, 47, 4), (29, 40, 49, 4)]:
        for y in range(ly0, ly1):
            for dx in range(wdt - (1 if y > ly1 - 3 else 0)):
                put(lx + dx + (1 if y > ly1 - 3 else 0) * (-1 if lx < 30 else 1), y, IRON[1] if dx else IRON[2])
        put(lx, ly1 - 1, IRON[0]); put(lx + wdt - 1, ly1 - 1, IRON[0])
    put(46, 44, IRON[0]); put(46, 45, IRON[0])      # crack
    for sx in (44, 45, 46, 47):
        put(sx, 47, (96, 92, 88)); put(sx, 48, (62, 58, 56))   # shim stone

    # --- belly: lit sphere, lopsided (heavier on the right), dithered 5-tone ramp ---
    cx, cy, rx, ry = 31.0, 28.0, 23.0, 15.5
    light = np.array([-0.55, -0.65, 0.52]); light /= np.linalg.norm(light)
    belly = {}
    for y in range(12, 45):
        for x in range(7, 58):
            sk = 0.9 * math.sin(y * 0.35)                # hammered-wobble
            nx = (x - cx - sk) / (rx + (1.5 if x > cx else -0.5))
            ny = (y - cy) / ry
            rr = nx * nx + ny * ny
            if rr > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1.0 - rr))
            n = np.array([nx, ny, nz])
            lam = float(np.dot(n, light))
            bounce = max(0.0, ny) ** 1.5 * 0.55
            v = 0.46 + 0.62 * lam + bounce * 0.10
            v += _bayer2(x, y) * 0.07
            idx = int(max(0, min(4, round(v * 4.0 - 0.1))))
            c = IRON[idx]
            if bounce > 0.28 and idx <= 2:
                c = tuple(min(255, int(c[i] + (60, 22, 4)[i] * bounce * 2.4)) for i in range(3))
            belly[(x, y)] = c
            put(x, y, c)
    # dented, rust-patched left shoulder (ragged blobs, not squares)
    for (rx0, ry0, rr_) in [(17, 27, 4.2), (22, 35, 3.2)]:
        for y in range(int(ry0 - 6), int(ry0 + 7)):
            for x in range(int(rx0 - 6), int(rx0 + 7)):
                d_ = math.hypot(x - rx0, y - ry0) + 1.3 * math.sin(x * 1.9 + y * 1.3)
                if d_ < rr_ and (x, y) in belly:
                    put(x, y, (132, 72, 36) if d_ < rr_ * 0.55 and (x + y) % 3 else (92, 48, 28))
    for x, y in [(37, 33), (40, 36), (44, 31), (28, 39), (14, 31), (35, 38), (46, 35)]:
        if (x, y) in belly:
            put(x, y, (126, 66, 34))
    # dark dent crescent
    for x, y in [(39, 24), (40, 23), (41, 23), (42, 24)]:
        put(x, y, IRON[1])
    for x, y in [(39, 25), (40, 25), (41, 25)]:
        put(x, y, IRON[4])
    # soot streaks climbing from the fire
    for sx0, sy0, ln in [(25, 43, 9), (36, 44, 12), (47, 42, 6), (31, 44, 5)]:
        for k in range(ln):
            if (sx0, sy0 - k) in belly:
                put(sx0 + (k // 5), sy0 - k, IRON[0] if k % 3 else IRON[1])
    # rivet band: uneven spacing, one missing, one popped
    band_y = lambda x: 25 + int(round(2.2 * math.sin((x - 8) / 50.0 * math.pi)))
    for x in (11, 15, 20, 24, 30, 36, 39, 44, 50):
        y = band_y(x)
        put(x, y, IRON[4] if x != 39 else IRON[0]); put(x, y + 1, IRON[0])
    for x in range(9, 56):
        put(x, band_y(x) - 1, IRON[1])

    # --- rim: thick rolled lip with a chip taken out ---
    rim_c, rim_rx, rim_ry = (31.0, 11.5), 25.0, 8.5
    for y in range(3, 20):
        for x in range(5, 60):
            nx = (x - rim_c[0]) / rim_rx; ny = (y - rim_c[1]) / rim_ry
            rr = nx * nx + ny * ny
            if 0.62 < rr <= 1.0:
                lam = -0.7 * nx - 0.8 * ny
                idx = 2 + (1 if lam > 0.35 else 0) + (1 if lam > 0.8 else 0) - (1 if lam < -0.5 else 0)
                put(x, y, IRON[max(0, min(4, idx))])
    for x, y in [(49, 9), (50, 9), (50, 10), (49, 10), (51, 11)]:
        put(x, y, IRON[0]); 
    for x, y in [(48, 9), (51, 10)]:
        put(x, y, IRON[4])
    # --- brew surface ---
    for y in range(5, 18):
        for x in range(8, 56):
            nx = (x - rim_c[0]) / (rim_rx * 0.80); ny = (y - rim_c[1]) / (rim_ry * 0.80)
            rr = nx * nx + ny * ny + 0.05 * math.sin(x * 0.8 + y)
            if rr <= 1.0:
                glow = 1.0 - rr
                tone = [(32, 96, 40), (52, 152, 52), (92, 214, 64), (168, 250, 104)][min(3, int(glow * 3.4 + 0.2 + 0.35 * math.sin(x * 0.45 + y * 0.9)))]
                put(x, y, tone)
    for bx, by in [(23, 11), (34, 13), (41, 10), (29, 9), (45, 13), (20, 13)]:
        r = rng.choice([1, 1, 2])
        put(bx, by, (206, 255, 150)); put(bx + 1, by, (120, 226, 84)); put(bx, by + 1, (60, 150, 56))
        if r == 2:
            put(bx - 1, by, (120, 226, 84)); put(bx, by - 1, (206, 255, 150)); put(bx + 1, by + 1, (60, 150, 56))
    for x, y in [(14, 12), (15, 11), (47, 8), (46, 7)]:   # foam crust at the edge
        put(x, y, (214, 255, 190))
    # --- handles: rope-wrapped ring (left) vs snapped stub with chain (right) ---
    for y in range(17, 31):
        t = (y - 17) / 13.0
        x = int(round(4 + 3.5 * math.sin(t * math.pi)))
        put(x, y, IRON[3]); put(x + 1, y, IRON[1])
        if y % 3 == 0 and 19 <= y <= 28:
            put(x, y, (164, 126, 72)); put(x + 1, y, (108, 78, 44))
    for x, y in [(57, 21), (58, 21), (58, 22), (59, 23), (59, 25), (58, 26), (59, 28)]:
        put(x, y, IRON[3] if (x + y) % 2 else IRON[1])
    # --- crooked ladle with a bent haft ---
    pts = [(36, 12), (39, 10), (42, 8), (45, 5), (47, 3), (48, 2)]
    for (x, y) in pts:
        put(x, y, (146, 98, 56)); put(x + 1, y, (96, 62, 36)); put(x, y - 1, (190, 140, 84))
    put(36, 13, (96, 62, 36)); put(35, 12, (96, 62, 36)); put(36, 12, (196, 255, 150))
    # drip from the lip
    for k in range(6):
        put(19, 19 + k, (110, 236, 80) if k < 5 else (190, 255, 140))
    return selective_outline(im)


def draw_dye_vat(dye_rgb):
    """28x28 coopered oak wooden barrel vat bound in iron hoops, filled with swirling dye + draped cloak."""
    im = Image.new("RGBA", (28, 28), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r, g, b = dye_rgb
    dye_dark = (max(0, r - 56), max(0, g - 56), max(0, b - 56), 255)
    dye_hi = (min(255, r + 62), min(255, g + 62), min(255, b + 62), 255)

    _shadow_ellipse(d, [3, 20, 24, 27], 160)
    d.rounded_rectangle([3, 9, 24, 24], radius=5, fill=(112, 74, 44, 255), outline=OUT)
    for sx in (7, 11, 16, 20):
        d.line([sx, 11, sx, 23], fill=(76, 48, 28, 255))
        d.line([sx + 1, 11, sx + 1, 23], fill=(134, 92, 56, 255))
    d.rectangle([3, 14, 24, 16], fill=(64, 68, 76, 255), outline=OUT)
    d.rectangle([3, 20, 24, 22], fill=(56, 60, 68, 255), outline=OUT)
    for rx in (6, 13, 21):
        d.point((rx, 15), fill=(132, 140, 152, 255))
        d.point((rx, 21), fill=(122, 130, 142, 255))
    d.ellipse([3, 3, 24, 14], fill=(134, 92, 56, 255), outline=OUT)
    d.ellipse([5, 5, 22, 12], fill=dye_dark, outline=(74, 48, 28, 255))
    d.ellipse([6, 6, 21, 11], fill=(*dye_rgb, 255))
    d.arc([8, 6, 19, 10], 190, 340, fill=dye_hi)
    d.polygon([(17, 10), (23, 10), (24, 19), (18, 20)], fill=(*dye_rgb, 255), outline=OUT)
    d.line([19, 11, 20, 18], fill=dye_hi)
    return im


def draw_alchemy_vat(fluid_rgb):
    """20x30 hand-shaded glass specimen cylinder with muted fluid gradient, brass collars & copper pipe."""
    im = Image.new("RGBA", (20, 30), (0, 0, 0, 0))
    px = im.load()
    ps.soft_ground_shadow(im, 2, 25, 17, 29, 105)
    f_dd, f_d, f_m, f_l = ps.ramp4(ps.mute_rgb(fluid_rgb, 0.56, 0.78))
    G_DD, G_D, G_M, G_L = ps.GOLD
    C_DD, C_D, C_M, C_L = ps.COPPER

    # Patinated copper side pipe with elbow joints
    for y in range(6, 25):
        px[17, y] = C_M if y % 4 else C_L
        px[18, y] = C_D
    for x in (15, 16, 17):
        px[x, 6] = C_L; px[x, 7] = C_D
        px[x, 23] = C_M; px[x, 24] = C_DD

    # Curved glass cylinder body with cylindrical shading + floating bubbles
    for y in range(6, 24):
        for x in range(4, 15):
            nx = (x - 9.0) / 5.5
            if x == 4 or x == 14:
                px[x, y] = f_dd
            elif x == 5:
                px[x, y] = (206, 226, 232, 255) if y % 3 else f_l  # glass specular rim
            elif nx < -0.15:
                px[x, y] = f_l if (x + y) % 3 == 0 else f_m
            elif nx > 0.45:
                px[x, y] = f_d if y < 20 else f_dd
            else:
                px[x, y] = f_m if y < 19 else f_d
    # Subtle suspended specimen orb & rising bubbles
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if abs(dx) + abs(dy) <= 1:
                px[9 + dx, 15 + dy] = f_l
    px[9, 15] = f_dd
    px[7, 10] = (224, 242, 244, 255); px[11, 19] = (218, 238, 240, 255)

    # Riveted brass top & bottom end-caps
    for y0, y1 in ((2, 6), (23, 27)):
        for y in range(y0, y1 + 1):
            for x in range(3, 16):
                if y == y0:
                    px[x, y] = G_L if x < 11 else G_M
                elif y == y1:
                    px[x, y] = G_DD
                else:
                    px[x, y] = G_M if x < 12 else G_D
        px[5, y0 + 2] = G_L; px[13, y0 + 2] = G_DD
    return ps.material_outline(im, ps.OUT_COOL, 0.44)


def draw_baroque_mirror():
    """26x56 ornate gilded standing mirror with claw feet, baroque crest & reflective beveled glass."""
    im = Image.new("RGBA", (26, 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 48, 23, 55], 150)
    d.polygon([(3, 51), (9, 44), (16, 44), (22, 51), (18, 52), (13, 47), (7, 52)], fill=(116, 78, 38, 255), outline=OUT)
    d.rectangle([2, 22, 4, 49], fill=(96, 64, 34, 255), outline=OUT)
    d.rectangle([21, 22, 23, 49], fill=(96, 64, 34, 255), outline=OUT)
    d.polygon([(7, 8), (13, 1), (19, 8)], fill=(212, 166, 62, 255), outline=OUT)
    d.ellipse([10, 3, 15, 8], fill=(246, 214, 108, 255))
    d.point((12, 5), fill=(196, 56, 64, 255))
    d.rounded_rectangle([4, 7, 21, 46], radius=4, fill=(186, 140, 48, 255), outline=OUT)
    d.rounded_rectangle([6, 9, 19, 44], radius=3, fill=(238, 198, 92, 255))
    d.rounded_rectangle([7, 10, 18, 43], radius=2, fill=(118, 148, 174, 255), outline=(54, 68, 86, 255))
    d.polygon([(8, 20), (17, 11), (17, 17), (8, 26)], fill=(184, 218, 240, 255))
    d.polygon([(8, 29), (17, 20), (17, 23), (8, 32)], fill=(224, 244, 255, 255))
    d.polygon([(8, 38), (17, 33), (17, 42), (8, 42)], fill=(86, 110, 134, 255))
    return im


def draw_doomsday_gong():
    """56x48 weathered timber pagoda gong stand with hammered bronze disc, patina & mallet."""
    im = Image.new("RGBA", (56, 48), (0, 0, 0, 0))
    px = im.load()
    ps.soft_ground_shadow(im, 4, 39, 51, 47, 115)

    # Timber feet, posts, and curved top beam
    ps.draw_wood_box(px, 6, 40, 17, 44, ps.WOOD_DARK, seed=51, horizontal=True)
    ps.draw_wood_box(px, 38, 40, 49, 44, ps.WOOD_DARK, seed=52, horizontal=True)
    ps.draw_wood_box(px, 10, 8, 13, 40, ps.WOOD_OAK, seed=53, horizontal=False)
    ps.draw_wood_box(px, 42, 8, 45, 40, ps.WOOD_OAK, seed=54, horizontal=False)
    ps.draw_wood_box(px, 5, 4, 50, 8, ps.WOOD_OAK, seed=55, horizontal=True)
    # Upturned pagoda eaves
    for ex, dx in ((3, -1), (4, -1), (51, 1), (52, 1)):
        for y in range(3, 7):
            px[ex, y] = ps.WOOD_OAK[2 if y < 5 else 1]
    # Iron corner brackets
    for bx in (10, 42):
        for y in range(8, 11):
            px[bx, y] = ps.IRON[2]; px[bx + 3, y] = ps.IRON[1]

    # Suspension cords
    for rx in (22, 33):
        for y in range(9, 15):
            px[rx, y] = ps.CRIMSON[2 if y % 2 else 1]

    # Hammered bronze gong disc (lit top-left, concentric lathe rings + subtle verdigris)
    B_DD, B_D, B_M, B_L = ps.GOLD
    B_HI = (246, 224, 146, 255)
    gcx, gcy, gr = 27.5, 25.0, 12.2
    for y in range(12, 39):
        for x in range(14, 42):
            dx, dy = x - gcx, y - gcy
            dist = math.hypot(dx, dy)
            if dist <= gr:
                nx, ny = dx / gr, dy / gr
                lam = -0.6 * nx - 0.6 * ny + ps.bayer2(x, y) * 0.14
                ring = 0.16 * math.sin(dist * 1.4)
                if dist < 3.6:
                    # Raised central boss
                    c = B_HI if lam > 0.1 else (B_L if lam > -0.3 else B_M)
                elif dist > gr - 1.6:
                    c = B_D if lam > 0 else B_DD
                else:
                    v = lam + ring
                    c = B_L if v > 0.35 else (B_M if v > -0.15 else (B_D if v > -0.55 else B_DD))
                # Subtle patina fleck on lower right
                if dx > 5 and dy > 4 and (x + y) % 5 == 0:
                    c = (94, 126, 98, 255)
                px[x, y] = c

    # Angled wooden mallet leaning on right post
    for i in range(18):
        mx = 46 + i // 3
        my = 24 + i
        if 0 <= mx < 56 and 0 <= my < 48:
            px[mx, my] = ps.WOOD_OAK[2]; px[mx + 1, my] = ps.WOOD_OAK[1]
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                px[46 + dx, 23 + dy] = ps.CRIMSON[3 if dy < 0 else (2 if dx <= 0 else 1)]
    return ps.material_outline(im, ps.OUT_WARM, 0.44)


def draw_chalkboard():
    """28x34 wooden easel chalkboard with chalk tray, tactical map sketch & red X."""
    im = Image.new("RGBA", (28, 34), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 28, 25, 33], 125)
    d.line([6, 24, 3, 32], fill=OUT, width=4)
    d.line([6, 24, 3, 32], fill=(116, 78, 44, 255), width=2)
    d.line([21, 24, 24, 32], fill=OUT, width=4)
    d.line([21, 24, 24, 32], fill=(116, 78, 44, 255), width=2)
    d.rectangle([2, 2, 25, 25], fill=(124, 84, 48, 255), outline=OUT)
    d.line([3, 3, 24, 3], fill=(166, 118, 72, 255))
    d.rectangle([4, 4, 23, 23], fill=(34, 42, 40, 255), outline=(74, 52, 32, 255))
    d.rectangle([6, 7, 11, 12], outline=(218, 222, 212, 255))
    d.line([13, 10, 19, 15], fill=(238, 198, 86, 255))
    d.line([17, 17, 21, 21], fill=(238, 76, 72, 255), width=2)
    d.line([21, 17, 17, 21], fill=(238, 76, 72, 255), width=2)
    d.line([6, 17, 14, 17], fill=(196, 202, 194, 255))
    d.line([6, 20, 12, 20], fill=(196, 202, 194, 255))
    d.rectangle([1, 24, 26, 27], fill=(144, 98, 56, 255), outline=OUT)
    d.rectangle([6, 23, 10, 24], fill=(242, 242, 236, 255))
    d.rectangle([16, 22, 21, 24], fill=(184, 62, 58, 255), outline=OUT)
    return im


def draw_fireplace_hearth(flame_rgb=(248, 138, 42)):
    """32x28 weathered cobblestone dungeon fireplace with organic licking flames & timber mantel."""
    import random as _r
    rng = _r.Random(3228)
    im = Image.new("RGBA", (32, 28), (0, 0, 0, 0))
    px = im.load()
    S_DD, S_D, S_M, S_L = ps.STONE

    # Staggered weathered stone chimney breast
    for y in range(1, 25):
        for x in range(3, 29):
            row_i = y // 5
            off = (row_i % 2) * 4
            if y % 5 == 0 or (x + off) % 8 == 0:
                px[x, y] = S_DD
            else:
                v = S_M if (x < 18 and y < 14) else S_D
                if rng.random() < 0.16:
                    v = S_L if x < 14 else S_DD
                px[x, y] = v

    # Grained oak mantel shelf + candle & brass mug
    ps.draw_wood_box(px, 1, 7, 30, 10, ps.WOOD_OAK, seed=71, horizontal=True)
    for y in range(3, 7):
        px[5, y] = ps.PARCHMENT[3]; px[6, y] = ps.PARCHMENT[2]
    px[5, 2] = (248, 206, 104, 255)
    for y in range(4, 7):
        px[25, y] = ps.GOLD[2]; px[26, y] = ps.GOLD[1]

    # Recessed soot-darkened firebox arch with warm firelight on inner bricks
    for y in range(12, 25):
        for x in range(8, 24):
            dx = x - 15.5
            in_arch = (y >= 16) or (math.hypot(dx / 7.5, (y - 16) / 4.2) <= 1.0)
            if in_arch:
                px[x, y] = (30, 20, 22, 255) if y < 22 else (44, 26, 22, 255)
    # Stone hearth apron
    for y in range(24, 27):
        for x in range(3, 29):
            px[x, y] = S_L if y == 24 and x < 22 else (S_M if y == 25 else S_D)

    # Charred logs & organic asymmetric licking flame tongues
    for i in range(11):
        px[10 + i, 23 - (i // 5)] = ps.WOOD_DARK[0]
        px[11 + i, 22 + (i // 6)] = ps.WOOD_DARK[1]
    fl_d, fl_m, fl_l = (196, 68, 26, 255), (*ps.mute_rgb(flame_rgb, 0.72, 0.90), 255), (250, 226, 138, 255)
    for tx, th_, tw in ((13, 6, 2.0), (16, 8, 2.6), (19, 5, 1.8)):
        for dy in range(th_):
            yy = 22 - dy
            frac = dy / float(th_)
            hw = tw * (1.0 - frac * 0.85)
            sway = math.sin(frac * 3.8 + tx) * 0.8
            for xx in range(int(tx + sway - hw), int(tx + sway + hw) + 1):
                if 9 <= xx <= 22 and 13 <= yy <= 23:
                    px[xx, yy] = fl_l if frac < 0.35 else (fl_m if frac < 0.72 else fl_d)
    return ps.material_outline(im, ps.OUT_COOL, 0.44)


def draw_forge_and_anvil():
    """44x32 weathered stone coal forge with dithered glowing coals + horned anvil on oak stump."""
    import random as _r
    rng = _r.Random(4432)
    im = Image.new("RGBA", (44, 32), (0, 0, 0, 0))
    px = im.load()
    ps.soft_ground_shadow(im, 27, 25, 42, 31, 105)
    S_DD, S_D, S_M, S_L = ps.STONE
    I_DD, I_D, I_M, I_L = ps.IRON

    # Stone forge hearth base with staggered blocks & soot
    for y in range(4, 27):
        for x in range(2, 24):
            if y == 4:
                px[x, y] = S_L if x < 16 else S_M
            elif y % 5 == 0 or (x + (y // 5) * 3) % 7 == 0:
                px[x, y] = S_DD
            else:
                px[x, y] = S_M if x < 14 else S_D
    # Recessed coal trough with glowing dithered embers (no concentric target ovals!)
    for y in range(7, 19):
        for x in range(4, 22):
            dist = math.hypot((x - 12.5) / 8.5, (y - 12.5) / 5.5)
            if dist < 0.38:
                px[x, y] = (248, 214, 114, 255) if (x + y) % 2 == 0 else (238, 134, 42, 255)
            elif dist < 0.72:
                px[x, y] = (214, 78, 28, 255) if rng.random() < 0.65 else (118, 38, 22, 255)
            else:
                px[x, y] = (46, 36, 36, 255) if rng.random() < 0.7 else (78, 42, 32, 255)

    # Oak chopping stump & horned wrought-iron anvil on right
    ps.draw_wood_box(px, 29, 19, 40, 28, ps.WOOD_OAK, seed=44, horizontal=False)
    for x in range(30, 40):
        px[x, 18] = ps.WOOD_OAK[3 if x < 36 else 2]
    for y in range(15, 19):
        for x in range(31, 39):
            px[x, y] = I_D if x < 36 else I_DD
    for x in range(27, 42):
        px[x, 13] = I_L if x < 37 else I_M
    for x in range(29, 41):
        px[x, 14] = I_M if x < 37 else I_D
    px[26, 13] = I_M; px[27, 14] = I_D
    return ps.material_outline(im, ps.OUT_COOL, 0.44)


def draw_brewing_keg():
    """30x24 horizontal oak ale/brimstone keg on timber cradle with brass tap spigot."""
    im = Image.new("RGBA", (30, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 17, 27, 23], 140)
    d.rectangle([5, 15, 9, 21], fill=(82, 52, 30, 255), outline=OUT)
    d.rectangle([20, 15, 24, 21], fill=(82, 52, 30, 255), outline=OUT)
    d.rounded_rectangle([2, 3, 26, 18], radius=6, fill=(124, 82, 46, 255), outline=OUT)
    for py in (6, 10, 14):
        d.line([4, py, 24, py], fill=(88, 56, 30, 255))
    d.line([5, 5, 23, 5], fill=(164, 114, 68, 255))
    d.rectangle([7, 3, 9, 18], fill=(64, 68, 76, 255), outline=OUT)
    d.rectangle([19, 3, 21, 18], fill=(64, 68, 76, 255), outline=OUT)
    d.point((8, 6), fill=(136, 144, 156, 255))
    d.point((20, 6), fill=(136, 144, 156, 255))
    d.rectangle([25, 9, 29, 12], fill=(214, 168, 62, 255), outline=OUT)
    d.rectangle([27, 12, 29, 14], fill=(182, 138, 44, 255))
    return im


def draw_slime_trough():
    """34x18 weathered oak feeding trough with iron straps & organic moss-clump slime feed."""
    import random as _r
    rng = _r.Random(3418)
    im = Image.new("RGBA", (34, 18), (0, 0, 0, 0))
    px = im.load()
    ps.soft_ground_shadow(im, 2, 12, 31, 17, 100)
    ps.draw_wood_box(px, 2, 3, 31, 14, ps.WOOD_OAK, seed=81, horizontal=True)
    # Recessed damp moss & cave-mushroom feed bed (muted organic greens/ambers, no neon dots!)
    for y in range(5, 10):
        for x in range(4, 29):
            r_ = rng.random()
            if r_ < 0.32:
                px[x, y] = (68, 124, 62, 255)
            elif r_ < 0.58:
                px[x, y] = (96, 158, 78, 255)
            elif r_ < 0.72:
                px[x, y] = (146, 186, 98, 255)
            else:
                px[x, y] = (46, 72, 46, 255)
    # A couple of muted blue/amber mineral moss puffs
    for mx, my, col in [(9, 7, (96, 168, 178, 255)), (21, 7, (194, 148, 72, 255)), (15, 6, (132, 192, 92, 255))]:
        px[mx, my] = col; px[mx + 1, my] = col
    # Iron corner straps
    for ix in (2, 3, 30, 31):
        for iy in range(4, 14):
            px[ix, iy] = ps.IRON[2 if ix in (2, 30) else 1]
    return ps.material_outline(im, ps.OUT_WARM, 0.42)


def draw_brick_oven():
    """38x34 staggered-brick bakery dome with soot, organic oven flame, crusty loaf & oak peel."""
    import random as _r
    rng = _r.Random(3834)
    im = Image.new("RGBA", (38, 34), (0, 0, 0, 0))
    px = im.load()
    B_DD, B_D, B_M, B_L = ps.ramp4((142, 72, 52))
    S_DD, S_D, S_M, S_L = ps.STONE

    # Chimney flue
    for y in range(1, 8):
        for x in range(14, 23):
            px[x, y] = S_L if x < 17 else (S_M if x < 21 else S_D)
    # Domed staggered terracotta brickwork
    for y in range(6, 25):
        for x in range(4, 33):
            dx = (x - 18.0) / 14.5
            dy = (y - 16.5) / 10.5
            if y >= 15 or dx * dx + dy * dy <= 1.0:
                row_i = y // 4
                off = (row_i % 2) * 3
                if y % 4 == 0 or (x + off) % 6 == 0:
                    px[x, y] = B_DD
                else:
                    lit = (-dx * 0.6 - dy * 0.5)
                    c = B_L if lit > 0.3 else (B_M if lit > -0.25 else B_D)
                    if rng.random() < 0.14:
                        c = B_D
                    px[x, y] = c
    # Stone hearth base & firewood cubby
    for y in range(24, 32):
        for x in range(3, 34):
            px[x, y] = S_L if y == 24 and x < 26 else (S_M if y < 28 else S_D)
    for y in range(27, 31):
        for x in range(8, 28):
            px[x, y] = (32, 24, 22, 255)
    for lx in (10, 14, 19, 24):
        for dy in (0, 1):
            px[lx, 29 + dy] = ps.WOOD_OAK[2]; px[lx + 1, 29 + dy] = ps.WOOD_OAK[1]
    # Recessed oven mouth with soot lip, organic flame & baking loaf
    for y in range(14, 24):
        for x in range(10, 27):
            dx = (x - 18.0) / 8.2
            if y >= 19 or dx * dx + ((y - 19) / 5.2) ** 2 <= 1.0:
                px[x, y] = (38, 20, 18, 255)
    for y in range(15, 22):
        for x in range(12, 25):
            if math.hypot((x - 18.0) / 6.0, (y - 20.5) / 4.2) < 1.0:
                px[x, y] = (242, 168, 62, 255) if y > 18 and abs(x - 18) < 4 else (208, 86, 30, 255)
    # Crusty loaf silhouette in front of coals
    for x in range(15, 22):
        px[x, 22] = (182, 118, 52, 255); px[x, 23] = (124, 74, 34, 255)
    for x in range(16, 21):
        px[x, 21] = (218, 158, 82, 255)
    # Baker's peel leaning on right
    for y in range(12, 32):
        px[34, y] = ps.WOOD_OAK[2]
    ps.draw_wood_box(px, 32, 6, 36, 12, ps.WOOD_OAK, seed=38, horizontal=False)
    return ps.material_outline(im, ps.OUT_WARM, 0.44)


def draw_kitchen_stove():
    """36x28 cast-iron kitchen hearth stove with simmering copper stew-pot & boiling kettle."""
    im = Image.new("RGBA", (36, 28), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([2, 9, 33, 26], fill=(54, 58, 64, 255), outline=OUT)
    d.line([3, 10, 32, 10], fill=(104, 110, 122, 255))
    d.rectangle([6, 16, 18, 24], fill=(26, 20, 18, 255), outline=(82, 86, 94, 255))
    d.ellipse([8, 18, 16, 23], fill=(244, 118, 34, 255))
    d.ellipse([10, 19, 14, 22], fill=(255, 224, 98, 255))
    d.rectangle([21, 16, 30, 24], fill=(42, 46, 52, 255), outline=(88, 94, 104, 255))
    d.line([23, 18, 28, 18], fill=(214, 172, 74, 255))
    d.rounded_rectangle([4, 3, 18, 12], radius=3, fill=(186, 102, 54, 255), outline=OUT)
    d.line([6, 7, 16, 7], fill=(228, 146, 86, 255))
    d.ellipse([5, 2, 17, 7], fill=(224, 162, 58, 255), outline=(124, 68, 34, 255))
    d.line([13, 4, 18, 0], fill=(148, 98, 52, 255), width=2)
    d.ellipse([21, 4, 31, 12], fill=(48, 52, 58, 255), outline=OUT)
    d.arc([23, 1, 29, 7], 180, 360, fill=(134, 142, 156, 255))
    d.point((28, 2), fill=(238, 244, 252, 220))
    return im


def draw_butcher_block():
    """28x24 thick end-grain oak chopping block with shiny steel cleaver, veggies & yellow cheese wedge."""
    im = Image.new("RGBA", (28, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 17, 25, 23], 135)
    d.rectangle([4, 14, 7, 22], fill=(96, 62, 36, 255), outline=OUT)
    d.rectangle([20, 14, 23, 22], fill=(96, 62, 36, 255), outline=OUT)
    d.rectangle([5, 18, 22, 20], fill=(78, 50, 28, 255), outline=OUT)
    d.rectangle([2, 6, 25, 16], fill=(144, 98, 56, 255), outline=OUT)
    d.rectangle([3, 7, 24, 12], fill=(186, 138, 84, 255))
    # End-grain checkerboard shading lines
    for gx in (7, 11, 15, 19):
        d.line([gx, 7, gx, 12], fill=(158, 112, 64, 255))
    d.line([3, 9, 24, 9], fill=(166, 118, 68, 255))
    d.polygon([(5, 11), (11, 11), (10, 7)], fill=(246, 204, 68, 255), outline=(146, 108, 28, 255))
    d.ellipse([12, 9, 16, 12], fill=(92, 186, 74, 255))
    d.point((14, 8), fill=(214, 74, 64, 255))
    d.rectangle([18, 3, 23, 9], fill=(188, 198, 212, 255), outline=OUT)
    d.line([19, 4, 22, 4], fill=(240, 246, 255, 255))
    d.rectangle([21, 1, 25, 4], fill=(116, 68, 38, 255), outline=OUT)
    return im


def draw_pot_rack():
    """44x16 wrought-iron wall rack hanging copper pans, skillets & garlic braids."""
    im = Image.new("RGBA", (44, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([1, 2, 42, 4], fill=(64, 68, 76, 255), outline=OUT)
    d.line([2, 3, 41, 3], fill=(112, 118, 128, 255))
    d.line([8, 4, 8, 8], fill=(112, 118, 128, 255))
    d.ellipse([4, 8, 12, 15], fill=(196, 114, 58, 255), outline=OUT)
    d.ellipse([6, 10, 10, 13], fill=(238, 156, 92, 255))
    d.line([19, 4, 19, 8], fill=(112, 118, 128, 255))
    d.ellipse([15, 7, 23, 14], fill=(78, 84, 94, 255), outline=OUT)
    d.point((17, 9), fill=(138, 146, 158, 255))
    d.line([29, 4, 29, 13], fill=(218, 206, 174, 255), width=2)
    for gy in (7, 10, 13):
        d.ellipse([27, gy - 1, 31, gy + 1], fill=(242, 234, 208, 255), outline=(124, 112, 88, 255))
    d.line([37, 4, 37, 8], fill=(112, 118, 128, 255))
    d.ellipse([33, 8, 41, 15], fill=(186, 104, 52, 255), outline=OUT)
    d.point((35, 10), fill=(242, 164, 98, 255))
    return im


def draw_wash_sink():
    """28x24 carved stone scullery wash basin filled with soapy water + brass tap & stacked plates."""
    im = Image.new("RGBA", (28, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [1, 18, 26, 23], 130)
    d.rectangle([2, 6, 25, 22], fill=(88, 92, 98, 255), outline=OUT)
    d.line([3, 7, 24, 7], fill=(134, 138, 146, 255))
    d.line([3, 17, 24, 17], fill=(56, 60, 66, 255))
    d.rectangle([4, 8, 17, 15], fill=(52, 124, 176, 255), outline=(40, 44, 50, 255))
    d.rectangle([5, 9, 16, 13], fill=(74, 156, 208, 255))
    for bx, by in [(7, 10), (11, 12), (14, 10), (9, 13)]:
        d.ellipse([bx - 2, by - 1, bx + 2, by + 1], fill=(228, 246, 255, 255))
    d.rectangle([9, 3, 12, 8], fill=(208, 164, 58, 255), outline=OUT)
    d.point((10, 4), fill=(252, 228, 128, 255))
    d.ellipse([19, 10, 24, 14], fill=(238, 236, 228, 255), outline=OUT)
    d.ellipse([19, 8, 24, 12], fill=(248, 248, 244, 255), outline=OUT)
    return im


def draw_wooden_stool():
    """14x14 crisp shaded oak canteen stool with beveled top, angled legs & stretcher."""
    im = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 8, 11, 13], 135)
    d.rectangle([3, 7, 5, 12], fill=(82, 50, 28, 255), outline=OUT)
    d.rectangle([8, 7, 10, 12], fill=(82, 50, 28, 255), outline=OUT)
    d.line([4, 10, 9, 10], fill=(64, 38, 22, 255))
    d.ellipse([1, 2, 12, 9], fill=(128, 84, 46, 255), outline=OUT)
    d.ellipse([3, 3, 10, 7], fill=(176, 124, 72, 255))
    d.arc([3, 3, 10, 7], 200, 330, fill=(214, 162, 102, 255))
    return im


def draw_bone_table():
    """48x30 carved granite necromancy assembly slab with bevels, shaded skeleton parts, wrench & blueprint."""
    im = Image.new("RGBA", (48, 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 22, 45, 29], 145)
    # Carved stone legs with runes
    d.rectangle([6, 19, 13, 28], fill=(60, 64, 70, 255), outline=OUT)
    d.rectangle([34, 19, 41, 28], fill=(60, 64, 70, 255), outline=OUT)
    d.line([8, 20, 8, 27], fill=(92, 98, 108, 255))
    d.line([36, 20, 36, 27], fill=(92, 98, 108, 255))
    # Beveled stone mortuary slab top
    d.rectangle([2, 4, 45, 22], fill=(78, 82, 88, 255), outline=OUT)
    d.rectangle([4, 6, 43, 18], fill=(108, 112, 120, 255))
    d.line([4, 5, 43, 5], fill=(144, 150, 160, 255))
    d.rectangle([6, 7, 41, 17], outline=(72, 76, 84, 255))
    # Shaded ivory skull on left
    d.ellipse([8, 8, 16, 16], fill=(238, 232, 212, 255), outline=OUT)
    d.arc([9, 9, 15, 15], 190, 320, fill=(252, 248, 234, 255))
    d.point((10, 11), fill=(48, 228, 186, 255))
    d.point((14, 11), fill=(48, 228, 186, 255))
    # Articulated spine + ribcage in center
    d.line([17, 12, 31, 12], fill=(234, 228, 210, 255), width=2)
    for rx in (19, 22, 25, 28):
        d.line([rx, 8, rx, 16], fill=(224, 218, 198, 255), width=1)
        d.point((rx, 15), fill=(154, 148, 134, 255))
    # Spare femur + parchment assembly diagram on right
    d.line([33, 8, 40, 15], fill=(238, 232, 214, 255), width=2)
    d.rectangle([35, 7, 42, 12], fill=(232, 214, 166, 255), outline=(92, 68, 42, 255))
    # Glowing emerald soul-candle on corner
    d.rectangle([4, 2, 7, 7], fill=(236, 230, 210, 255), outline=OUT)
    d.ellipse([4, 0, 7, 3], fill=(96, 248, 178, 255))
    return im


def draw_skull_alcove():
    """28x24 arched catacomb wall niche with varied shaded weathered skulls & tiny soul-candle."""
    im = Image.new("RGBA", (28, 24), (0, 0, 0, 0))
    px = im.load()
    S_DD, S_D, S_M, S_L = ps.STONE
    for y in range(2, 22):
        for x in range(2, 26):
            dx = (x - 13.5) / 11.5
            if y >= 11 or dx * dx + ((y - 11) / 9.2) ** 2 <= 1.0:
                inner = (y >= 11 and 5 <= x <= 22 and y <= 19) or (y < 11 and ((x - 13.5) / 8.5) ** 2 + ((y - 11) / 6.5) ** 2 <= 1.0)
                if inner:
                    px[x, y] = (28, 26, 32, 255)
                else:
                    px[x, y] = S_L if (y < 10 and x < 14) else (S_M if x < 18 else S_D)
    # 5 varied weathered bone skulls stacked inside niche
    B_L, B_M, B_D = (218, 208, 186, 255), (178, 168, 148, 255), (124, 114, 102, 255)
    for sx, sy in [(8, 14), (13, 14), (18, 14), (10, 9), (16, 9)]:
        for dy in range(4):
            for dx in range(4):
                if (dx in (0, 3) and dy in (0, 3)):
                    continue
                px[sx + dx, sy + dy] = B_L if (dy == 0 or dx == 0) else (B_M if dy < 3 else B_D)
        px[sx + 1, sy + 2] = (34, 30, 34, 255); px[sx + 2, sy + 2] = (34, 30, 34, 255)
    # Tiny emerald candle on sill
    px[13, 18] = (206, 198, 174, 255); px[13, 17] = (108, 204, 148, 255)
    return ps.material_outline(im, ps.OUT_COOL, 0.44)


def draw_bone_pile():
    """24x16 shaded pile of ivory skulls & crossed femurs."""
    im = Image.new("RGBA", (24, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 8, 21, 15], 135)
    d.line([4, 12, 19, 8], fill=(228, 222, 202, 255), width=2)
    d.line([6, 7, 20, 13], fill=(206, 198, 176, 255), width=2)
    for sx, sy in [(8, 9), (15, 10), (12, 6)]:
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 2], fill=(236, 230, 210, 255), outline=OUT)
        d.point((sx - 1, sy - 2), fill=(252, 248, 236, 255))
        d.point((sx - 1, sy - 1), fill=(24, 22, 28, 255))
        d.point((sx + 1, sy - 1), fill=(24, 22, 28, 255))
    return im


# Harmonize every custom prop so none retain harsh pitch-black sticker borders or flat MS-Paint fills
_SKIP_HARMONIZE = {"draw_grand_cauldron", "draw_gold_hoard", "draw_gold_bullion_pallet",
                   "draw_velvet_pedestal", "draw_cloak_rack", "draw_doomsday_gong",
                   "draw_alchemy_vat", "draw_fireplace_hearth", "draw_forge_and_anvil",
                   "draw_slime_trough", "draw_brick_oven", "draw_skull_alcove"}
_COOL_PROPS = {"draw_alchemy_vat", "draw_fireplace_hearth", "draw_forge_and_anvil",
               "draw_brick_oven", "draw_kitchen_stove", "draw_pot_rack", "draw_wash_sink",
               "draw_bone_table", "draw_skull_alcove", "draw_bone_pile", "draw_spike_pad",
               "draw_baroque_mirror"}


def _wrap_harmonize(fn, cool, seed_val):
    def _wrapped(*args, **kwargs):
        res = fn(*args, **kwargs)
        if isinstance(res, Image.Image):
            return ps.soften_black_outlines(res, ps.OUT_COOL if cool else ps.OUT_WARM, seed=seed_val)
        return res
    _wrapped.__name__ = fn.__name__
    _wrapped.__doc__ = fn.__doc__
    return _wrapped


for _idx, (_name, _obj) in enumerate(list(globals().items())):
    if _name.startswith("draw_") and callable(_obj) and _name not in _SKIP_HARMONIZE:
        globals()[_name] = _wrap_harmonize(_obj, _name in _COOL_PROPS, 700 + _idx)
