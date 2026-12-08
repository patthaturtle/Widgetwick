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
    """Rich 3D shaded gold-coin mound studded with coins, gems & chalices (replaces flat triangles!)."""
    w, h = (42, 26) if size == "big" else (28, 19)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [1, h - 9, w - 2, h - 1], 145)

    g_sh = (138, 92, 22, 255)
    g_mid = (206, 154, 42, 255)
    g_hi = (248, 212, 86, 255)
    g_sp = (255, 246, 186, 255)

    # Stepped coin-pile silhouette
    d.polygon([(3, h - 4), (w // 4, 7), (w // 2, 3), (w * 3 // 4, 8), (w - 4, h - 4)], fill=g_sh, outline=OUT)
    d.polygon([(6, h - 5), (w // 4 + 2, 9), (w // 2, 5), (w * 3 // 4 - 2, 10), (w - 7, h - 5)], fill=g_mid)
    # Textured individual overlapping coins with top highlights
    step = 4
    for row_y in range(8, h - 5, 3):
        frac = (row_y - 4) / max(1, (h - 8))
        span = int((w // 2 - 4) * min(1.0, frac + 0.25))
        for cx in range(w // 2 - span, w // 2 + span, step):
            col = g_hi if ((cx + row_y) % 3 != 0) else g_mid
            d.ellipse([cx - 2, row_y - 1, cx + 2, row_y + 1], fill=col, outline=g_sh)
            if (cx * 7 + row_y * 3) % 5 == 0:
                d.point((cx - 1, row_y - 1), fill=g_sp)

    # Embedded ruby, emerald & sapphire jewels + gleaming goblet on big mounds
    d.rectangle([w // 2 - 6, h - 11, w // 2 - 4, h - 9], fill=(224, 46, 68, 255), outline=OUT)
    d.point((w // 2 - 5, h - 11), fill=(255, 198, 206, 255))
    d.rectangle([w // 2 + 4, h - 10, w // 2 + 6, h - 8], fill=(54, 218, 126, 255), outline=OUT)
    d.point((w // 2 + 5, h - 10), fill=(214, 255, 228, 255))
    if size == "big":
        d.rectangle([w // 2 - 1, 5, w // 2 + 2, 8], fill=(74, 174, 248, 255), outline=OUT)
        d.point((w // 2, 5), fill=(220, 244, 255, 255))
        # Tiny tipped golden chalice on left slope
        d.rectangle([9, 12, 13, 16], fill=g_hi, outline=OUT)
        d.line([10, 13, 12, 13], fill=g_sp)
    return im


def draw_gold_bullion_pallet():
    """30x22 stacked shiny gold bullion bars on a reinforced oak pallet."""
    im = Image.new("RGBA", (30, 22), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [1, 14, 28, 21], 145)
    # Oak pallet base
    d.rectangle([2, 13, 27, 19], fill=(102, 66, 36, 255), outline=OUT)
    d.line([3, 15, 26, 15], fill=(142, 96, 54, 255))
    d.rectangle([4, 17, 7, 20], fill=(74, 46, 24, 255), outline=OUT)
    d.rectangle([22, 17, 25, 20], fill=(74, 46, 24, 255), outline=OUT)

    def draw_bar(bx, by):
        d.polygon([(bx, by + 4), (bx + 2, by), (bx + 9, by), (bx + 11, by + 4)], fill=(212, 162, 46, 255), outline=OUT)
        d.line([bx + 2, by + 1, bx + 8, by + 1], fill=(255, 236, 136, 255))
        d.line([bx + 1, by + 3, bx + 10, by + 3], fill=(154, 108, 26, 255))

    # Bottom row of 2 bars + middle row + crown bar on top
    draw_bar(4, 10)
    draw_bar(15, 10)
    draw_bar(7, 6)
    draw_bar(13, 6)
    draw_bar(10, 2)
    return im


def draw_velvet_pedestal(relic="crown"):
    """24x32 carved stone & crimson-gold velvet-draped display pedestal holding a dark-overlord relic."""
    im = Image.new("RGBA", (24, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [2, 24, 21, 31], 150)
    # Stepped granite plinth
    d.rectangle([3, 23, 20, 28], fill=(76, 80, 86, 255), outline=OUT)
    d.line([4, 24, 19, 24], fill=(118, 124, 134, 255))
    d.rectangle([5, 13, 18, 24], fill=(64, 68, 74, 255), outline=OUT)
    d.line([7, 14, 7, 23], fill=(98, 104, 114, 255))
    # Crimson velvet cushion drape with gold tassels
    d.polygon([(4, 10), (19, 10), (20, 17), (16, 21), (7, 21), (3, 17)], fill=(152, 34, 48, 255), outline=OUT)
    d.polygon([(6, 11), (17, 11), (17, 16), (6, 16)], fill=(192, 52, 66, 255))
    d.line([5, 17, 18, 17], fill=(236, 192, 74, 255))
    d.point((7, 20), fill=(246, 214, 108, 255))
    d.point((16, 20), fill=(246, 214, 108, 255))

    if relic == "crown":
        # Spiked dark-gold Overlord Crown with glowing ruby
        d.polygon([(6, 11), (6, 4), (9, 8), (12, 2), (15, 8), (18, 4), (18, 11)], fill=(224, 174, 52, 255), outline=OUT)
        d.line([7, 10, 17, 10], fill=(255, 234, 132, 255))
        d.rectangle([11, 7, 13, 9], fill=(232, 48, 72, 255))
        d.point((12, 7), fill=(255, 204, 214, 255))
    elif relic == "orb":
        # Glowing emerald arcane orb in brass claw mount
        d.ellipse([7, 3, 16, 12], fill=(42, 168, 104, 255), outline=OUT)
        d.ellipse([8, 4, 15, 11], fill=(82, 236, 148, 255))
        d.ellipse([9, 5, 12, 8], fill=(210, 255, 224, 255))
        d.line([8, 12, 15, 12], fill=(224, 178, 62, 255))
    else:
        # Jeweled royal ruby scepter resting at an angle
        d.line([6, 12, 17, 3], fill=OUT, width=4)
        d.line([6, 12, 17, 3], fill=(224, 174, 52, 255), width=2)
        d.ellipse([14, 1, 20, 7], fill=(226, 48, 72, 255), outline=OUT)
        d.point((16, 3), fill=(255, 214, 222, 255))
    return im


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
    """58x26 carved oak wall cloak rack with 4 shaded draped hooded cloaks & silver clasps."""
    im = Image.new("RGBA", (58, 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Wall timber bar & iron brackets
    d.rectangle([1, 2, 56, 6], fill=(116, 76, 42, 255), outline=OUT)
    d.line([2, 3, 55, 3], fill=(162, 112, 66, 255))
    for bx in (4, 51):
        d.rectangle([bx, 1, bx + 2, 7], fill=(78, 84, 94, 255), outline=OUT)

    cloaks = [
        (204, 54, 68),   # Midnight Crimson
        (164, 68, 210),  # Abyssal Violet
        (58, 184, 114),  # Slime Emerald
        (60, 176, 224),  # Arcane Cyan
    ]
    for ci, (r, g, b) in enumerate(cloaks):
        cx = 6 + ci * 13
        dark = (max(0, r - 64), max(0, g - 64), max(0, b - 64), 255)
        hi = (min(255, r + 52), min(255, g + 52), min(255, b + 52), 255)
        # Wooden peg
        d.rectangle([cx + 4, 4, cx + 6, 7], fill=(162, 114, 66, 255), outline=OUT)
        # Draped trapezoidal hooded cloak with fold shading!
        d.polygon([(cx + 2, 7), (cx + 8, 7), (cx + 10, 23), (cx, 23)], fill=(r, g, b, 255), outline=OUT)
        d.polygon([(cx + 6, 8), (cx + 8, 8), (cx + 9, 22), (cx + 6, 22)], fill=dark)
        d.line([cx + 3, 9, cx + 2, 21], fill=hi)
        # Silver cloak clasp at collar
        d.rectangle([cx + 4, 8, cx + 6, 9], fill=(224, 230, 240, 255))
    return im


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

def draw_grand_cauldron():
    """64x54 hammered cast-iron cauldron over glowing red-orange hearth coals with swirling brew & ladle."""
    im = Image.new("RGBA", (64, 54), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 1. Grounded ash & glowing coal hearth ring beneath legs
    d.ellipse([6, 36, 57, 52], fill=(24, 22, 24, 255), outline=OUT)
    d.ellipse([12, 39, 51, 49], fill=(92, 34, 18, 255))
    d.line([14, 42, 48, 47], fill=(56, 34, 22, 255), width=3)
    d.line([16, 47, 46, 41], fill=(68, 42, 26, 255), width=3)
    for ex, ey, col in [
        (20, 44, (238, 92, 28, 255)), (27, 45, (255, 168, 44, 255)),
        (34, 44, (255, 214, 78, 255)), (41, 45, (238, 102, 32, 255)),
        (24, 41, (255, 134, 34, 255)), (37, 42, (255, 152, 42, 255)),
    ]:
        d.ellipse([ex - 3, ey - 2, ex + 3, ey + 2], fill=col)

    # 2. Sturdy curved cast-iron legs
    d.polygon([(15, 38), (20, 38), (18, 47), (13, 47)], fill=(44, 46, 52, 255), outline=OUT)
    d.polygon([(44, 38), (49, 38), (51, 47), (46, 47)], fill=(44, 46, 52, 255), outline=OUT)
    d.polygon([(30, 40), (34, 40), (34, 49), (30, 49)], fill=(36, 38, 44, 255), outline=OUT)

    # 3. Heavy bolted side ring-handles
    d.arc([3, 18, 14, 30], 70, 290, fill=(96, 102, 112, 255), width=2)
    d.arc([50, 18, 61, 30], 250, 110, fill=(96, 102, 112, 255), width=2)

    # 4. Rounded cast-iron belly with 3-tone metallic shading + warm firelight bounce at bottom
    d.ellipse([8, 12, 55, 44], fill=(38, 40, 46, 255), outline=OUT, width=2)
    d.ellipse([11, 14, 47, 40], fill=(54, 58, 66, 255))
    d.ellipse([13, 16, 33, 33], fill=(74, 80, 90, 255))
    d.arc([13, 18, 30, 34], 140, 225, fill=(116, 124, 138, 255), width=2)
    d.arc([14, 29, 49, 42], 20, 160, fill=(198, 92, 34, 255), width=2)
    d.arc([10, 15, 53, 27], 10, 170, fill=(28, 30, 36, 255), width=2)
    for rx in range(15, 50, 6):
        ry = 24 + int(math.sin((rx - 12) / 38.0 * math.pi) * 3)
        d.rectangle([rx, ry, rx + 1, ry + 1], fill=(124, 132, 146, 255))

    # 5. Thick rolled cast-iron rim
    d.ellipse([7, 6, 56, 24], fill=(64, 68, 76, 255), outline=OUT, width=2)
    d.ellipse([10, 8, 53, 21], fill=(28, 32, 34, 255), outline=(96, 104, 114, 255))

    # 6. Swirling multi-tone bubbling emerald-lime brew
    d.ellipse([12, 9, 51, 20], fill=(56, 168, 52, 255))
    d.ellipse([15, 10, 48, 18], fill=(92, 224, 68, 255))
    d.arc([18, 11, 44, 17], 15, 240, fill=(158, 255, 106, 255), width=2)
    for bx, by, br in [(22, 13, 2), (34, 15, 3), (42, 13, 2), (28, 11, 2)]:
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=(178, 255, 128, 255), outline=(54, 148, 48, 255))
        d.point((bx - 1, by - 1), fill=(242, 255, 224, 255))

    # 7. Carved wooden stirring ladle poking out of the right side
    d.line([36, 14, 52, 2], fill=OUT, width=5)
    d.line([36, 14, 52, 2], fill=(138, 92, 52, 255), width=3)
    d.line([37, 13, 51, 2], fill=(178, 126, 74, 255), width=1)
    d.line([20, 22, 20, 28], fill=(116, 244, 84, 255), width=2)
    d.point((20, 29), fill=(178, 255, 128, 255))
    return im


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
    """20x30 glass alchemy specimen cylinder with brass end-caps, copper pipe & rising bubbles."""
    im = Image.new("RGBA", (20, 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r, g, b = fluid_rgb
    f_dark = (max(0, r - 64), max(0, g - 64), max(0, b - 64), 255)
    f_hi = (min(255, r + 72), min(255, g + 72), min(255, b + 72), 255)

    _shadow_ellipse(d, [1, 25, 18, 29], 130)
    d.line([16, 6, 18, 6, 18, 24, 16, 24], fill=(176, 112, 58, 255), width=2)
    d.rectangle([3, 5, 15, 24], fill=f_dark, outline=OUT)
    d.rectangle([4, 7, 14, 23], fill=(*fluid_rgb, 255))
    d.ellipse([7, 13, 11, 17], fill=f_hi)
    d.point((9, 15), fill=OUT)
    d.ellipse([6, 9, 8, 11], fill=(238, 255, 255, 255))
    d.point((11, 20), fill=(238, 255, 255, 255))
    d.line([5, 6, 5, 23], fill=(224, 246, 255, 190))
    d.rounded_rectangle([2, 1, 16, 6], radius=2, fill=(184, 142, 56, 255), outline=OUT)
    d.line([4, 2, 14, 2], fill=(236, 198, 98, 255))
    d.rounded_rectangle([1, 23, 17, 28], radius=2, fill=(148, 110, 44, 255), outline=OUT)
    d.line([3, 24, 15, 24], fill=(214, 172, 78, 255))
    return im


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
    """52x50 curved dark-timber pagoda gong frame with hanging ropes, hammered bronze rings & mallet."""
    im = Image.new("RGBA", (52, 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [4, 42, 47, 49], 150)
    d.rectangle([5, 41, 15, 47], fill=(82, 54, 34, 255), outline=OUT)
    d.rectangle([36, 41, 46, 47], fill=(82, 54, 34, 255), outline=OUT)
    d.rectangle([8, 10, 13, 44], fill=(104, 68, 42, 255), outline=OUT)
    d.rectangle([38, 10, 43, 44], fill=(104, 68, 42, 255), outline=OUT)
    d.line([9, 11, 9, 43], fill=(138, 94, 58, 255))
    d.line([39, 11, 39, 43], fill=(138, 94, 58, 255))
    d.polygon([(2, 7), (7, 4), (44, 4), (49, 7), (46, 12), (5, 12)], fill=(96, 62, 38, 255), outline=OUT)
    d.line([6, 6, 45, 6], fill=(146, 100, 62, 255))
    d.rectangle([8, 8, 13, 12], fill=(74, 78, 88, 255), outline=OUT)
    d.rectangle([38, 8, 43, 12], fill=(74, 78, 88, 255), outline=OUT)
    d.line([19, 12, 21, 18], fill=(176, 54, 58, 255), width=2)
    d.line([32, 12, 30, 18], fill=(176, 54, 58, 255), width=2)
    d.ellipse([14, 16, 37, 39], fill=(154, 108, 36, 255), outline=OUT, width=2)
    d.ellipse([16, 18, 35, 37], fill=(208, 156, 54, 255), outline=(124, 84, 28, 255))
    d.ellipse([19, 21, 32, 34], fill=(236, 188, 76, 255), outline=(154, 108, 36, 255))
    d.ellipse([23, 25, 28, 30], fill=(255, 228, 134, 255), outline=(168, 118, 42, 255))
    d.arc([17, 19, 33, 35], 195, 265, fill=(255, 242, 182, 255))
    d.line([44, 26, 49, 44], fill=OUT, width=4)
    d.line([44, 26, 49, 44], fill=(148, 104, 62, 255), width=2)
    d.ellipse([41, 22, 47, 28], fill=(196, 58, 58, 255), outline=OUT)
    return im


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
    """32x28 carved cobblestone & keystone-arched dungeon fireplace (placed ONLY on solid walls!)."""
    im = Image.new("RGBA", (32, 28), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([2, 0, 29, 25], fill=(74, 76, 80, 255), outline=OUT)
    for ry in (5, 11, 17):
        d.line([3, ry, 28, ry], fill=(42, 44, 48, 255))
    for rx in (9, 17, 24):
        d.line([rx, 1, rx, 5], fill=(42, 44, 48, 255))
    d.rectangle([0, 6, 31, 10], fill=(118, 78, 44, 255), outline=OUT)
    d.line([1, 7, 30, 7], fill=(158, 110, 66, 255))
    d.rectangle([4, 2, 6, 6], fill=(238, 228, 198, 255))
    d.point((5, 1), fill=(255, 206, 78, 255))
    d.rectangle([24, 3, 27, 6], fill=(176, 128, 54, 255), outline=OUT)
    d.rounded_rectangle([7, 12, 24, 25], radius=6, fill=(22, 18, 18, 255), outline=(44, 46, 52, 255))
    d.rectangle([3, 24, 28, 27], fill=(96, 98, 102, 255), outline=OUT)
    d.line([4, 25, 27, 25], fill=(128, 132, 138, 255))
    d.line([9, 23, 22, 21], fill=(82, 48, 26, 255), width=2)
    d.line([10, 21, 21, 23], fill=(66, 38, 20, 255), width=2)
    d.polygon([(11, 22), (16, 14), (21, 22)], fill=(*flame_rgb, 255))
    d.polygon([(13, 22), (16, 17), (19, 22)], fill=(255, 236, 144, 255))
    return im


def draw_forge_and_anvil():
    """44x32 blacksmith coal forge with glowing ember bed + horned wrought-iron anvil on oak stump."""
    im = Image.new("RGBA", (44, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [27, 25, 42, 31], 140)
    d.rectangle([1, 4, 24, 27], fill=(68, 70, 74, 255), outline=OUT)
    d.line([2, 5, 23, 5], fill=(104, 108, 114, 255))
    d.rectangle([3, 6, 22, 18], fill=(32, 28, 28, 255), outline=(46, 48, 52, 255))
    d.ellipse([5, 8, 20, 17], fill=(196, 52, 24, 255))
    d.ellipse([8, 10, 18, 16], fill=(255, 148, 38, 255))
    d.ellipse([11, 11, 15, 15], fill=(255, 236, 132, 255))
    d.rounded_rectangle([29, 18, 41, 29], radius=2, fill=(116, 78, 44, 255), outline=OUT)
    d.line([31, 20, 31, 28], fill=(82, 52, 28, 255))
    d.line([36, 20, 36, 28], fill=(144, 98, 56, 255))
    d.ellipse([29, 17, 41, 21], fill=(158, 114, 68, 255), outline=OUT)
    d.polygon([(26, 14), (31, 12), (42, 12), (42, 16), (39, 19), (31, 19), (29, 16)], fill=(72, 78, 88, 255), outline=OUT)
    d.line([31, 13, 41, 13], fill=(168, 178, 192, 255))
    return im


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
    """34x18 slatted oak feeding trough with iron corner brackets, drop shadow & shimmering moss pellets."""
    im = Image.new("RGBA", (34, 18), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _shadow_ellipse(d, [1, 11, 32, 17], 140)
    d.rectangle([1, 2, 32, 15], fill=(104, 70, 40, 255), outline=OUT)
    d.line([2, 3, 31, 3], fill=(154, 108, 62, 255))
    d.rectangle([3, 4, 30, 10], fill=(38, 46, 36, 255), outline=(66, 44, 26, 255))
    for px, py, col, hi in [
        (6, 7, (118, 236, 94, 255), (218, 255, 198, 255)),
        (10, 8, (88, 214, 232, 255), (208, 248, 255, 255)),
        (14, 6, (162, 255, 118, 255), (236, 255, 218, 255)),
        (18, 8, (118, 236, 94, 255), (218, 255, 198, 255)),
        (22, 7, (238, 178, 68, 255), (255, 238, 168, 255)),
        (26, 8, (88, 214, 232, 255), (208, 248, 255, 255)),
    ]:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=col)
        d.point((px - 1, py - 1), fill=hi)
    d.line([2, 12, 31, 12], fill=(74, 46, 26, 255))
    # Iron corner straps
    for ix in (2, 30):
        d.rectangle([ix, 3, ix + 1, 14], fill=(82, 88, 98, 255))
    return im


def draw_brick_oven():
    """38x34 domed brick & stone dungeon bakery oven with glowing arched mouth, baking pie & baker's peel."""
    im = Image.new("RGBA", (38, 34), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 0, 23, 8], fill=(74, 76, 80, 255), outline=OUT)
    d.line([16, 1, 16, 7], fill=(108, 112, 120, 255))
    d.rounded_rectangle([3, 6, 33, 30], radius=9, fill=(138, 66, 48, 255), outline=OUT)
    d.arc([5, 7, 30, 18], 200, 320, fill=(176, 96, 72, 255))
    for by in (11, 16, 21):
        d.line([5, by, 31, by], fill=(82, 38, 28, 255))
    for bx in (10, 18, 26):
        d.line([bx, 7, bx, 11], fill=(82, 38, 28, 255))
        d.line([bx - 3, 12, bx - 3, 16], fill=(82, 38, 28, 255))
    d.rectangle([2, 24, 34, 32], fill=(84, 86, 90, 255), outline=OUT)
    d.line([3, 25, 33, 25], fill=(118, 122, 128, 255))
    d.rectangle([8, 27, 28, 31], fill=(28, 22, 20, 255))
    for lx in (11, 16, 21, 25):
        d.ellipse([lx - 2, 28, lx + 2, 31], fill=(124, 82, 46, 255), outline=OUT)
    d.rounded_rectangle([9, 13, 27, 25], radius=6, fill=(44, 18, 14, 255), outline=(64, 66, 72, 255))
    d.ellipse([11, 15, 25, 24], fill=(224, 96, 28, 255))
    d.ellipse([13, 17, 23, 23], fill=(255, 188, 64, 255))
    d.ellipse([14, 20, 22, 24], fill=(196, 128, 48, 255), outline=(92, 44, 18, 255))
    d.line([34, 10, 35, 32], fill=OUT, width=3)
    d.line([34, 10, 35, 32], fill=(154, 108, 62, 255), width=1)
    d.rounded_rectangle([31, 6, 37, 13], radius=2, fill=(176, 128, 76, 255), outline=OUT)
    return im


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
    """28x24 arched dark catacomb wall niche stacked with shaded ivory skulls & emerald soul-candle."""
    im = Image.new("RGBA", (28, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([1, 1, 26, 22], radius=8, fill=(64, 68, 74, 255), outline=OUT)
    d.arc([2, 2, 25, 16], 195, 345, fill=(104, 108, 118, 255))
    d.rounded_rectangle([4, 4, 23, 21], radius=6, fill=(20, 22, 26, 255))
    for sx, sy in [(8, 15), (14, 15), (20, 15), (11, 9), (17, 9)]:
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 2], fill=(228, 220, 198, 255), outline=OUT)
        d.point((sx - 1, sy - 2), fill=(252, 248, 232, 255))
        d.point((sx - 1, sy - 1), fill=(26, 24, 30, 255))
        d.point((sx + 1, sy - 1), fill=(26, 24, 30, 255))
    d.point((14, 19), fill=(96, 248, 178, 255))
    return im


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
