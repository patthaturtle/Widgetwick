"""Dense, Logical, 25-Chamber Subterranean Stronghold for Vilewick (Village #6).

Rebuilt wall-to-wall with zero wasted voids, neutral granite/slate masonry (zero purple wash),
zero green river, zero roofs, structured dirt/moss/flagstone ground textures, hand-crafted RPG
pixel-art props (from vilewick_props_art.py), and fireplaces placed ONLY on unbroken solid walls:
  - NW Arcane & Research Wing: Mad Alchemy Lab <-> Apothecary <-> Forbidden Archives <-> Grand Summoning Sanctum
  - NE Command & Security Wing: Evil War Room <-> Guardhouse <-> Dead-End Holding Cells (3 steel cages)
  - W Bio-Farming & Food Wing: 1 Dense Plantation <-> Botany Tool Shed <-> Evil HR Office,
    plus Compost Cellar (below Plantation) <-> Brewery Cellar <-> Lair Kitchen (directly above Canteen!)
  - Center Axis: Luminous Summoning Sanctum -> Grand Cauldron Hub -> Red-Carpeted Grand Avenue -> Gatehouse
  - E Engineering, Vault & Slime Wing: Dungeon Smithy <-> Trap Workshop -> Dead-End Treasury Vault,
    plus Relic & Trophy Gallery <-> 1 Dense Mossy Slime Farm Corral
  - S Living & Amenities Wing: Dorm A <-> Dorm B <-> Minion Canteen | Cape Dye Studio | Training Dojo <-> Dorm C
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw
import craftpix_assets as ca
import vilewick_props_art as vp
from depth_layers import DepthBank
from village_art_kit import (
    WORLD_W,
    WORLD_H,
    SOUTH_EXT_H,
    export_standard_snow_layers,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "app", "assets")
QML_OUT = os.path.join(ROOT, "desktop_widget")
OUTLINE = (16, 17, 20, 255)

TILE = 16
COLS = WORLD_W // TILE   # 96
ROWS = WORLD_H // TILE   # 54

_ASSET_CACHE = {}


def load_wf():
    if "wf" not in _ASSET_CACHE:
        p = os.path.join(ROOT, "art", "craftpix", "dungeon", "PNG", "walls_floor.png")
        _ASSET_CACHE["wf"] = Image.open(p).convert("RGBA")
    return _ASSET_CACHE["wf"]


def wf_crop(c0, r0, cw, rh):
    return load_wf().crop((c0 * 16, r0 * 16, (c0 + cw) * 16, (r0 + rh) * 16))


def neutralize_stone(img, bright=1.0, warmth=1.03, sat=0.12):
    """Strip CraftPix's purple cast into crisp warm-neutral granite/slate dungeon stone."""
    arr = np.asarray(img.convert("RGBA"), dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    nr = (luma * (1.0 - sat) + r * sat) * bright * warmth
    ng = (luma * (1.0 - sat) + g * sat) * bright * 1.00
    nb = (luma * (1.0 - sat) + b * sat) * bright * (2.0 - warmth - 0.05)
    out = np.stack([np.clip(nr, 0, 255), np.clip(ng, 0, 255), np.clip(nb, 0, 255), a], axis=-1).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def load_oga_base():
    if "oga_base" not in _ASSET_CACHE:
        p = os.path.join(ROOT, "app", "addons", "OGA_Baseline_Indoor", "tilesetformattedupdate1.png")
        im = Image.open(p).convert("RGBA")
        arr = np.asarray(im).copy()
        mag = (arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255)
        arr[mag, 3] = 0
        _ASSET_CACHE["oga_base"] = Image.fromarray(arr)
    return _ASSET_CACHE["oga_base"]


def load_oga_exp1():
    if "oga_exp1" not in _ASSET_CACHE:
        p = os.path.join(ROOT, "app", "addons", "OGA_Indoor_Exp1", "rpg_indoor_expansion1.png")
        _ASSET_CACHE["oga_exp1"] = Image.open(p).convert("RGBA")
    return _ASSET_CACHE["oga_exp1"]


OGA_BASE_BOXES = {
    "rug_emerald":    (0, 3, 48, 31),
    "rug_crimson":    (48, 1, 96, 33),
    "chair_up":       (3, 48, 14, 65),
    "chair_down":     (18, 43, 29, 65),
    "chair_left":     (35, 43, 46, 65),
    "chair_right":    (50, 43, 61, 65),
    "round_table":    (71, 44, 90, 65),
    "armor_stand":    (48, 76, 64, 97),
    "red_bed":        (64, 69, 80, 97),
    "bookshelf":      (54, 100, 74, 127),
    "wall_axe":       (1, 117, 15, 127),
    "wall_sword":     (16, 118, 34, 125),
    "knotwork_table": (81, 123, 111, 144),
}

OGA_EXP1_BOXES = {
    "banner_purple":  (112, 32, 128, 64),
    "banner_emerald": (128, 32, 144, 64),
    "banner_crimson": (144, 32, 160, 64),
    "rug_purple":     (0, 96, 48, 128),
    "pillar":         (64, 96, 80, 144),
    "open_book":      (48, 128, 64, 144),
    "bottle_red":     (32, 144, 48, 176),
    "bottle_green":   (48, 144, 64, 176),
    "candlestick":    (32, 176, 48, 192),
    "grimoire":       (48, 176, 64, 192),
    "banquet_table":  (80, 160, 128, 192),
    "plate_stack":    (16, 144, 32, 160),
    "bowl_soup":      (0, 160, 16, 176),
    "jug_gold":       (64, 160, 80, 192),
}


def oga_prop(name, scale=1.0):
    im = load_oga_base().crop(OGA_BASE_BOXES[name]) if name in OGA_BASE_BOXES else load_oga_exp1().crop(OGA_EXP1_BOXES[name])
    if scale != 1.0:
        im = im.resize((max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))), Image.NEAREST)
    return im



def recolor_bed(quilt_rgb, scale=0.72):
    bed_im = oga_prop("red_bed", scale=scale)
    arr = np.asarray(bed_im.convert("RGBA")).copy()
    r, g, b, a = arr[:, :, 0].astype(np.float32), arr[:, :, 1].astype(np.float32), arr[:, :, 2].astype(np.float32), arr[:, :, 3]
    is_red = (a > 120) & (r > 120) & ((r - g) > 45) & ((r - b) > 45)
    luma = np.clip(r / 220.0, 0.35, 1.15)
    arr[is_red, 0] = np.clip(quilt_rgb[0] * luma[is_red], 0, 255).astype(np.uint8)
    arr[is_red, 1] = np.clip(quilt_rgb[1] * luma[is_red], 0, 255).astype(np.uint8)
    arr[is_red, 2] = np.clip(quilt_rgb[2] * luma[is_red], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def comp_clipped(dst, src, x, y):
    x, y = int(round(x)), int(round(y))
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    cw = min(src.width - sx0, dst.width - dx0)
    ch = min(src.height - sy0, dst.height - dy0)
    if cw > 0 and ch > 0:
        dst.alpha_composite(src, (dx0, dy0), (sx0, sy0, sx0 + cw, sy0 + ch))


def draw_floor_grate(w=18, h=14):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(56, 58, 62, 255), outline=OUTLINE)
    d.rectangle([2, 2, w - 3, h - 3], fill=(18, 20, 22, 255))
    for gx in range(4, w - 3, 3):
        d.line([gx, 2, gx, h - 3], fill=(74, 78, 84, 255))
    return im



def draw_red_runner(w, h):
    """Crisp royal-crimson woven corridor runner with gold border & fringe."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(124, 34, 42, 255), outline=(42, 16, 20, 255))
    if w >= h:
        d.line([1, 2, w - 2, 2], fill=(208, 164, 62, 255))
        d.line([1, h - 3, w - 2, h - 3], fill=(208, 164, 62, 255))
    else:
        d.line([2, 1, 2, h - 2], fill=(208, 164, 62, 255))
        d.line([w - 3, 1, w - 3, h - 2], fill=(208, 164, 62, 255))
    return im


# ---------------------------------------------------------------------------
# Guild Hall Asset Pack Loader (art/craftpix/guild_hall/PNG/) & Subterranean Rock Art
# ---------------------------------------------------------------------------
GH_PNG_DIR = os.path.join(ROOT, "art", "craftpix", "guild_hall", "PNG")

GH_OBJECT_BOXES = {
    "dragon_skull_lg": (128, 10, 160, 44),
    "dragon_skull_sm": (160, 1, 192, 36),
    "serpent_fossil":  (192, 2, 384, 86),
    "monster_skull_1": (138, 57, 162, 82),
    "monster_skull_2": (180, 69, 204, 94),
    "monster_skull_3": (219, 71, 234, 94),
    "monster_skull_4": (248, 69, 263, 92),
    "pipe_organ":      (6, 48, 61, 78),
    "shelf_skull_a":   (75, 100, 122, 158),
    "shelf_skull_b":   (135, 100, 182, 158),
    "bookcase_full_a": (268, 100, 314, 158),
    "bookcase_full_b": (332, 100, 378, 158),
    "bounty_board_a":  (51, 169, 92, 218),
    "bounty_board_b":  (99, 169, 140, 218),
    "armory_shelf":    (313, 170, 360, 221),
    "guild_desk_a":    (220, 227, 276, 260),
    "guild_desk_b":    (300, 226, 356, 260),
    "weapon_rack":     (0, 309, 48, 346),
    "carved_bench":    (65, 307, 112, 332),
    "sunburst_banner": (178, 309, 223, 348),
    "flower_vase_a":   (228, 309, 246, 342),
    "flower_vase_b":   (267, 308, 284, 342),
    "wall_halberd":    (374, 163, 381, 212),
    "wall_battleaxe":  (371, 214, 381, 260),
    "wall_sword_lg":   (370, 262, 384, 304),
}


def load_gh_objects():
    if "gh_obj" not in _ASSET_CACHE:
        p = os.path.join(GH_PNG_DIR, "Interior_objects.png")
        _ASSET_CACHE["gh_obj"] = Image.open(p).convert("RGBA")
    return _ASSET_CACHE["gh_obj"]


def gh_prop(name, scale=1.0):
    im = load_gh_objects().crop(GH_OBJECT_BOXES[name]).copy()
    if name == "serpent_fossil":
        # Mask out the two wooden ladders tucked in the top-right corner of the serpent sheet region
        arr = np.asarray(im).copy()
        arr[0:48, 140:192, 3] = 0
        im = Image.fromarray(arr, "RGBA")
    if scale != 1.0:
        im = im.resize((max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))), Image.NEAREST)
    return im


def make_fossil_stone(img, alpha_mult=0.58):
    """Tint a skeleton/skull sprite into dusty subterranean limestone fossil embedded inside bedrock."""
    arr = np.asarray(img.convert("RGBA"), dtype=np.float32)
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    nr = np.clip(luma * 0.56 + 24.0, 0, 255)
    ng = np.clip(luma * 0.55 + 22.0, 0, 255)
    nb = np.clip(luma * 0.52 + 20.0, 0, 255)
    na = np.clip(arr[:, :, 3] * alpha_mult, 0, 255)
    return Image.fromarray(np.stack([nr, ng, nb, na], axis=-1).astype(np.uint8), "RGBA")


def export_guild_hall_anim_assets():
    """Export animated waving crimson banner & Guild Hall training mannequin sprites into app/assets/."""
    # 1. 6-frame waving crimson-gold Overlord banner (144x36, frames of 24x36)
    fl_path = os.path.join(GH_PNG_DIR, "Flags_animation.png")
    if os.path.exists(fl_path):
        fl = Image.open(fl_path).convert("RGBA")
        strip = Image.new("RGBA", (24 * 6, 36), (0, 0, 0, 0))
        for fi in range(6):
            row_y = fi * 2 * 48
            # Left crimson banner sits cleanly inside x=10..34, y=3..39 of each 48px band
            cell = fl.crop((10, row_y + 3, 34, row_y + 39))
            strip.paste(cell, (fi * 24, 0))
        strip.save(os.path.join(OUT, "vile_wave_banner.png"))

    # 2. 4-frame wobbling Guild Hall training mannequin (128x32, frames of 32x32)
    mq_path = os.path.join(GH_PNG_DIR, "Attacked_Manequin2_with_shadow.png")
    if os.path.exists(mq_path):
        mq = Image.open(mq_path).convert("RGBA")
        strip = mq.crop((0, 0, 128, 32))
        strip.save(os.path.join(OUT, "vile_guild_mannequin.png"))


def draw_crystal_cluster(base_rgb, hi_rgb, size=24):
    """Shaded subterranean glowing crystal cluster protruding from dark granite bedrock."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r, g, b = base_rgb
    dark = (max(0, r - 64), max(0, g - 64), max(0, b - 64), 255)
    mid = (r, g, b, 255)
    hi = (*hi_rgb, 255)
    # Soft rocky base shadow
    d.ellipse([2, size - 8, size - 3, size - 1], fill=(16, 17, 21, 185))
    # 3 faceted angled crystal shards
    shards = [
        [(6, size - 5), (3, 7), (7, 4), (11, size - 5)],
        [(9, size - 4), (11, 2), (16, 4), (15, size - 4)],
        [(14, size - 5), (18, 8), (21, 10), (19, size - 5)],
    ]
    for poly in shards:
        d.polygon(poly, fill=dark, outline=OUTLINE)
        # Left lit facet
        d.polygon([poly[0], poly[1], poly[2], ((poly[0][0] + poly[3][0]) // 2, poly[0][1])], fill=mid)
        d.line([poly[1], poly[2]], fill=hi)
        d.point((poly[1][0] + 1, poly[1][1] + 2), fill=(255, 255, 255, 220))
    return im


def draw_gold_ore_vein(w=34, h=20):
    """Glinting gold ore chunks embedded inside carved granite bedrock near the Treasury & Smithy."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Dark quartz crack running through bedrock
    d.line([(2, h // 2 + 2), (w // 2, h // 2 - 2), (w - 3, h // 2 + 1)], fill=(22, 24, 28, 220), width=3)
    for ox, oy, rx, ry in [(7, 9, 4, 3), (15, 7, 5, 3), (23, 11, 4, 3), (12, 13, 3, 2), (27, 8, 3, 2)]:
        d.ellipse([ox - rx, oy - ry, ox + rx, oy + ry], fill=(162, 114, 30, 255), outline=OUTLINE)
        d.ellipse([ox - rx + 1, oy - ry + 1, ox + rx - 2, oy + ry - 1], fill=(226, 178, 56, 255))
        d.point((ox - 1, oy - 1), fill=(255, 240, 152, 255))
    return im


def draw_cave_moss_roots(w=42, h=24):
    """Creeping subterranean tree-roots & glowing emerald moss tucked in bedrock near Plantation/Slimes."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Gnarled earthy roots
    d.line([(3, 4), (14, 11), (26, 9), (38, 17)], fill=(78, 56, 38, 235), width=3)
    d.line([(4, 4), (14, 10), (26, 8)], fill=(116, 84, 54, 235), width=1)
    d.line([(16, 11), (11, 20)], fill=(68, 48, 32, 225), width=2)
    d.line([(24, 10), (31, 4)], fill=(74, 52, 36, 225), width=2)
    # Luminous moss tufts & tiny glowing cave-mushrooms
    for mx, my in [(10, 12), (22, 10), (32, 16), (14, 18)]:
        d.ellipse([mx - 5, my - 3, mx + 5, my + 3], fill=(42, 86, 48, 225), outline=(24, 38, 26, 220))
        d.ellipse([mx - 3, my - 2, mx + 2, my + 1], fill=(74, 148, 76, 235))
        d.point((mx - 1, my - 1), fill=(154, 244, 118, 255))
    return im


def paint_subterranean_bedrock(canvas, grid_or_none, w, h, sunlit=False):
    """Fill ALL non-room void space with rich layered subterranean mountain granite, strata & rubble!"""
    d = ImageDraw.Draw(canvas)
    sh = 4 if sunlit else 0
    # Warm-neutral dark carved mountain-rock palette (distinctly darker/rougher than walkable flagstones!)
    base_a = (33 + sh, 35 + sh, 40 + sh, 255)
    base_b = (39 + sh, 41 + sh, 47 + sh, 255)
    strata_hi = (52 + sh, 55 + sh, 62 + sh, 255)
    strata_lo = (25 + sh, 27 + sh, 31 + sh, 255)
    crack_c = (19 + sh, 20 + sh, 24 + sh, 255)
    pebble_hi = (66 + sh, 69 + sh, 77 + sh, 255)

    # Load CraftPix dark-slate masonry block texture from Guild Hall Decorative_cracks.png (neutralized!)
    cr_path = os.path.join(GH_PNG_DIR, "Decorative_cracks.png")
    rock_block_tile = None
    if os.path.exists(cr_path):
        cr = Image.open(cr_path).convert("RGBA")
        # Crop clean 16x16 dark stone brickwork from (48, 4, 64, 20) and darken to subterranean bedrock tone
        rock_block_tile = neutralize_stone(cr.crop((48, 4, 64, 20)), bright=0.58 if not sunlit else 0.65, warmth=1.02, sat=0.08)

    rows = h // TILE
    cols = w // TILE
    for r in range(rows):
        for c in range(cols):
            if grid_or_none is not None and int(grid_or_none[r, c]) != 0:
                continue
            x, y = c * TILE, r * TILE
            seed = (r * 73 + c * 37 + (r ^ c) * 19) % 29
            # Layered geological rock strata bands
            if rock_block_tile is not None and seed in (1, 5, 11, 17, 23):
                canvas.paste(rock_block_tile, (x, y))
            else:
                col = base_b if ((r + (c // 2)) % 2 == 0) else base_a
                d.rectangle([x, y, x + 15, y + 15], fill=col)
            # Horizontal carved rock strata ledges & beveled granite outcrops
            if seed % 3 == 0:
                d.rounded_rectangle([x + 1, y + 2, x + 14, y + 13], radius=3, fill=base_b, outline=strata_lo)
                d.line([x + 3, y + 3, x + 12, y + 3], fill=strata_hi)
                d.line([x + 3, y + 12, x + 12, y + 12], fill=crack_c)
            elif seed % 4 == 1:
                d.polygon([(x + 2, y + 13), (x + 5, y + 4), (x + 12, y + 5), (x + 14, y + 13)], fill=(44 + sh, 47 + sh, 54 + sh, 255), outline=strata_lo)
                d.line([x + 6, y + 5, x + 11, y + 6], fill=pebble_hi)
            else:
                # Tectonic horizontal fracture lines & mineral flecks
                ly = y + 4 + (seed % 7)
                d.line([x, ly, x + 8, ly + 1, x + 15, ly], fill=crack_c)
                d.line([x + 2, ly - 1, x + 9, ly], fill=strata_hi)
                if seed % 5 == 0:
                    d.point((x + 4 + (seed % 8), y + 3 + (seed % 9)), fill=pebble_hi)
                    d.point((x + 11 - (seed % 6), y + 11 - (seed % 5)), fill=strata_lo)


# ---------------------------------------------------------------------------
# 1. Dense, Logical 25-Chamber Stronghold Grid (96x54 @ 16px)
#    Wall-to-wall underground fortress — ZERO empty black chasms!
# ---------------------------------------------------------------------------
def build_labyrinth_grid():
    g = np.zeros((ROWS, COLS), dtype=np.uint8)

    def carve(c0, r0, c1, r1, val=1):
        g[max(3, r0):min(ROWS - 1, r1), max(2, c0):min(COLS - 2, c1)] = val

    # === ROW 1: NORTH ARCANE, SANCTUM & SECURITY WING (rows 4..10/11) ===
    carve(3,  4, 13, 10, 1)   # 1. Mad Alchemy Lab (48..208, 64..160)
    carve(15, 4, 23, 10, 1)   # 2. Apothecary & Reagent Store (240..368, 64..160)
    carve(25, 4, 36, 10, 1)   # 3. Forbidden Archives (400..576, 64..160)
    carve(39, 4, 53, 11, 2)   # 4. Grand Summoning Sanctum (624..848, 64..176)
    carve(56, 4, 67, 10, 1)   # 5. Evil Strategy War Room (896..1072, 64..160)
    carve(69, 4, 76, 10, 1)   # 6. Guardhouse & Warden Post (1104..1216, 64..160)
    carve(78, 4, 93, 11, 1)   # 7. Secure Holding Cells — DEAD-END! (1248..1488, 64..176)

    # === ROW 2: UPPER-MIDDLE BIO, ADMIN, HUB, SMITHY, TRAPS & VAULT ===
    carve(3,  15, 18, 27, 1)  # 8. ONE Dense Carnivorous Plantation (48..288, 240..432)
    carve(20, 15, 27, 21, 1)  # 9. Botany Tool Shed & Seeds (320..432, 240..336)
    carve(29, 15, 37, 21, 1)  # 10. Evil HR & Paperwork Office (464..592, 240..336)
    carve(40, 15, 55, 27, 2)  # 11. Grand Lair Hub / Cauldron Hall (640..880, 240..432)
    carve(58, 15, 66, 21, 1)  # 12. Dungeon Smithy & Forge (928..1056, 240..336)
    carve(68, 15, 77, 22, 1)  # 13. Trap Workshop (1088..1232, 240..352)
    carve(79, 15, 92, 22, 1)  # 14. Treasury Vault — DEAD-END behind Trap Workshop! (1264..1472, 240..352)

    # === ROW 3: LOWER-MIDDLE CELLARS, KITCHEN, RELICS & SLIME FARM (ZERO RIVER!) ===
    carve(3,  31, 15, 37, 1)  # 15. Compost & Mushroom Cellar (48..240, 496..592)
    carve(17, 26, 26, 36, 1)  # 16. Brewery & Brimstone Cellar (272..416, 416..576)
    carve(28, 26, 38, 36, 1)  # 17. Lair Kitchen & Bakery — right above Canteen! (448..608, 416..576)
    carve(55, 26, 66, 36, 1)  # 18. Relic & Trophy Gallery (880..1056, 416..576)
    carve(69, 27, 92, 37, 1)  # 19. ONE Dense Slime Farm Corral (1104..1472, 432..592)

    # === ROW 4: SOUTH LIVING & AMENITIES WING (rows 45..52, y=720..832) ===
    carve(3,  45, 14, 52, 1)  # 20. Minion Dormitory A (48..224, 720..832 — 11 bunks)
    carve(16, 45, 27, 52, 1)  # 21. Minion Dormitory B (256..432, 720..832 — 11 bunks)
    carve(29, 45, 44, 53, 1)  # 22. Expanded Minion Canteen & Mess Hall (464..704, 720..848 — 32 stools!)
    carve(52, 45, 63, 52, 1)  # 23. Cape Dye & Tailor Studio (832..1008, 720..832)
    carve(65, 45, 77, 52, 1)  # 24. Training Dojo & Evil Laugh Pit (1040..1232, 720..832)
    carve(79, 45, 92, 52, 1)  # 25. Guard & Trainee Dormitory C (1264..1472, 720..832 — 10 bunks)

    # === LOGICAL CORRIDORS & DOORWAYS ===
    # North Wing Links
    carve(13, 6,  15, 8,  2)  # Lab <-> Apothecary
    carve(23, 6,  25, 8,  2)  # Apothecary <-> Archives
    carve(36, 6,  39, 8,  2)  # Archives <-> Grand Summoning Sanctum
    carve(53, 6,  56, 8,  2)  # Grand Summoning Sanctum <-> Evil War Room
    carve(67, 6,  69, 8,  2)  # Evil War Room <-> Guardhouse
    carve(76, 8,  78, 10, 2)  # Guardhouse <-> Holding Cells Guard Vestibule (DEAD-END!)

    # Vertical North <-> Upper-Middle Links
    carve(7,  10, 9,  15, 2)  # Lab <-> Plantation
    carve(32, 10, 34, 15, 2)  # Archives <-> Evil HR Office
    carve(45, 11, 49, 15, 2)  # Grand Summoning <-> Grand Hub (64px ceremonial arch!)
    carve(61, 10, 63, 15, 2)  # Evil War Room <-> Dungeon Smithy
    carve(72, 10, 74, 15, 2)  # Guardhouse <-> Trap Workshop

    # Upper-Middle Horizontal Links
    carve(18, 17, 20, 19, 2)  # Plantation <-> Botany Tool Shed
    carve(27, 17, 29, 19, 2)  # Botany Tool Shed <-> Evil HR Office
    carve(37, 18, 40, 20, 2)  # Evil HR Office <-> Grand Hub
    carve(55, 18, 58, 20, 2)  # Grand Hub <-> Dungeon Smithy
    carve(66, 18, 68, 20, 2)  # Dungeon Smithy <-> Trap Workshop
    carve(77, 18, 79, 20, 2)  # Trap Workshop <-> Treasury Vault (DEAD-END!)

    # Lower-Middle Service Links
    carve(9,  27, 11, 31, 2)  # Plantation <-> Compost Cellar
    carve(15, 32, 17, 34, 2)  # Compost Cellar <-> Brewery Cellar
    carve(22, 21, 24, 26, 2)  # Botany Tool Shed <-> Brewery Cellar
    carve(26, 31, 28, 33, 2)  # Brewery Cellar <-> Lair Kitchen
    carve(38, 31, 45, 33, 2)  # Lair Kitchen <-> Grand Avenue
    carve(49, 31, 55, 33, 2)  # Grand Avenue <-> Relic Gallery
    carve(61, 21, 63, 26, 2)  # Dungeon Smithy <-> Relic Gallery
    carve(66, 31, 69, 33, 2)  # Relic Gallery <-> Slime Farm West Gate
    carve(72, 22, 74, 27, 2)  # Trap Workshop <-> Slime Farm North Gate

    # Central Grand Avenue & South Living Gallery
    carve(45, 27, 49, 54, 2)  # Grand Avenue (Hub -> South Gallery -> Gatehouse)
    carve(6,  40, 89, 42, 2)  # South Living Gallery
    carve(33, 36, 35, 40, 2)  # Lair Kitchen -> Gallery (directly above Canteen!)
    carve(59, 36, 61, 40, 2)  # Relic Gallery -> Gallery
    carve(78, 37, 80, 40, 2)  # Slime Farm -> Gallery

    # Gallery Doorways into South Living & Amenities Wing (kept clear of ALL fireplaces; Canteen centered at col 36..38!)
    for dc in (6, 19, 36, 56, 69, 82):
        carve(dc, 42, dc + 2, 45, 2)

    # Interior Living Suite Doors
    carve(14, 48, 16, 50, 2)  # Dorm A <-> Dorm B
    carve(27, 48, 29, 50, 2)  # Dorm B <-> Minion Canteen
    carve(77, 48, 79, 50, 2)  # Training Dojo <-> Dorm C

    return g


# ---------------------------------------------------------------------------
# 2. Master World Builder — Structured Grounds, Rich Props & Zero Blocked Doors!
# ---------------------------------------------------------------------------
def build_world(theme_name="glade", suffix=""):
    sunlit = (theme_name == "sunlit")
    grid = build_labyrinth_grid()
    rnd = random.Random(77)

    ground = Image.new("RGBA", (WORLD_W, WORLD_H), (16, 17, 19, 255))
    roofs = Image.new("RGBA", (WORLD_W, WORLD_H), (0, 0, 0, 0))
    canopy = Image.new("RGBA", (WORLD_W, WORLD_H), (0, 0, 0, 0))
    depth = DepthBank(WORLD_W, WORLD_H)

    # Neutral granite/slate stone tiles (ZERO purple!)
    b_fl = 0.92 if not sunlit else 1.02
    tile_fl_a = neutralize_stone(wf_crop(0, 21, 2, 2), bright=0.80 * b_fl, warmth=1.02, sat=0.10)
    tile_fl_b = neutralize_stone(wf_crop(11, 21, 2, 2), bright=0.90 * b_fl, warmth=1.03, sat=0.10)
    wall_16x32 = neutralize_stone(wf_crop(1, 2, 1, 2), bright=0.98 if not sunlit else 1.08, warmth=1.02, sat=0.12)

    wall_top_cap = (82, 83, 85, 255)
    wall_top_hl  = (114, 115, 116, 255)
    wall_side_m  = (60, 61, 64, 255)
    wall_side_d  = (40, 41, 44, 255)
    wall_mortar  = (26, 27, 30, 255)
    bedrock_a    = (18, 19, 22, 255)
    bedrock_b    = (22, 23, 27, 255)

    dg = ImageDraw.Draw(ground)

    # 1. Fill ALL non-room void space with carved subterranean granite strata + fossils/crystals/ore!
    paint_subterranean_bedrock(ground, grid, WORLD_W, WORLD_H, sunlit=sunlit)

    # Embed subterranean fossils, amethyst crystals, gold ore & moss-roots STRICTLY inside safe solid rock!
    safe_rock = np.ones((ROWS, COLS), dtype=bool)
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r, c] > 0:
                for dr in (-2, -1, 0, 1):
                    for dc in (-1, 0, 1):
                        rr, cc = r + dr, c + dc
                        if 0 <= rr < ROWS and 0 <= cc < COLS:
                            safe_rock[rr, cc] = False
    safe_px = np.repeat(np.repeat(safe_rock, TILE, axis=0), TILE, axis=1)
    geol = Image.new("RGBA", (WORLD_W, WORLD_H), (0, 0, 0, 0))

    # Giant Coiled Serpent/Dragon Skeleton Fossils buried in the deep rock bands!
    fossil_serp = make_fossil_stone(gh_prop("serpent_fossil", scale=0.62), alpha_mult=0.64)
    comp_clipped(geol, fossil_serp, 210, 168)
    comp_clipped(geol, fossil_serp.transpose(Image.FLIP_LEFT_RIGHT), 432, 344)
    # Embedded fossilized monster skulls in rock shelves beside Ossuary & Grand Avenue!
    comp_clipped(geol, make_fossil_stone(gh_prop("dragon_skull_lg", scale=0.88), 0.65), 646, 556)
    comp_clipped(geol, make_fossil_stone(gh_prop("monster_skull_1", scale=0.95), 0.65), 816, 560)
    comp_clipped(geol, make_fossil_stone(gh_prop("monster_skull_2", scale=0.90), 0.60), 908, 356)
    comp_clipped(geol, make_fossil_stone(gh_prop("monster_skull_3", scale=0.90), 0.62), 26, 636)
    comp_clipped(geol, make_fossil_stone(gh_prop("dragon_skull_sm", scale=0.82), 0.62), 1498, 668)

    # Glowing Amethyst & Cyan Arcane Crystal Clusters near NW Arcane Wing & Top Strata
    crys_amy = draw_crystal_cluster((124, 76, 158), (186, 146, 212), 22)
    crys_cyn = draw_crystal_cluster((66, 138, 162), (144, 204, 218), 20)
    for cx_p, cy_p, cim in [
        (36, 178, crys_amy), (174, 180, crys_cyn), (366, 180, crys_amy), (464, 180, crys_cyn),
        (572, 180, crys_amy), (656, 548, crys_amy), (168, 6, crys_amy), (536, 6, crys_cyn),
        (812, 6, crys_amy), (1240, 6, crys_cyn), (1498, 212, crys_amy),
    ]:
        comp_clipped(geol, cim, cx_p, cy_p)

    # Glinting Gold Ore Veins embedded in rock around Treasury Vault, Smithy & Trap Workshop!
    ore_im = draw_gold_ore_vein(34, 20)
    for ox_p, oy_p in [
        (884, 180), (1046, 180), (1084, 372), (1288, 374), (1388, 374),
        (1494, 276), (1494, 344), (1494, 424), (1026, 358),
    ]:
        comp_clipped(geol, ore_im, ox_p, oy_p)

    # Creeping Subterranean Tree-Roots & Glowing Emerald Cave-Moss around Plantation, Cellars & Slime Farm!
    roots_im = draw_cave_moss_roots(42, 24)
    for rx_p, ry_p in [
        (14, 616), (34, 654), (14, 444), (408, 354), (566, 356),
        (630, 580), (804, 580), (1490, 496), (1490, 578), (288, 6),
    ]:
        comp_clipped(geol, roots_im, rx_p, ry_p)

    # Mask geology layer STRICTLY to safe solid rock so zero pixels ever leak into rooms or walls!
    g_arr = np.asarray(geol).copy()
    g_arr[~safe_px, 3] = 0
    ground.alpha_composite(Image.fromarray(g_arr, "RGBA"))

    # Paint textured granite flagstones + subtle weathered stone variation inside walkable rooms
    for r in range(ROWS):
        for c in range(COLS):
            v = int(grid[r, c])
            if v == 0:
                continue
            x, y = c * TILE, r * TILE
            src = tile_fl_b if v == 2 else tile_fl_a
            ground.paste(src.crop(((c % 2) * 16, (r % 2) * 16, (c % 2) * 16 + 16, (r % 2) * 16 + 16)), (x, y))
            # Subtle architectural stone wear & micro-pebbles so floors never look flat/sterile
            h_seed = (r * 31 + c * 17) % 19
            if h_seed == 0:
                dg.rectangle([x + 3, y + 4, x + 12, y + 11], outline=(48, 50, 54, 255))
            elif h_seed == 5:
                dg.line([x + 4, y + 8, x + 9, y + 10], fill=(34, 36, 40, 255))
                dg.point((x + 11, y + 5), fill=(92, 94, 98, 255))

    # 2. Architectural 3D Thick Stone Walls on ALL 4 SIDES!
    def is_floor(rr, cc):
        return 0 <= rr < ROWS and 0 <= cc < COLS and grid[rr, cc] > 0

    for r in range(ROWS):
        for c in range(COLS):
            if grid[r, c] != 0:
                continue
            x, y = c * TILE, r * TILE
            s1 = is_floor(r + 1, c)
            s2 = is_floor(r + 2, c)
            if s1:
                comp_clipped(ground, wall_16x32, x, y - 16)
                dg.rectangle([x, y - 18, x + 15, y - 14], fill=wall_top_cap)
                dg.line([x, y - 18, x + 15, y - 18], fill=wall_top_hl)
                dg.line([x, y - 14, x + 15, y - 14], fill=OUTLINE)
                dg.line([x, y + 15, x + 15, y + 15], fill=OUTLINE)
                sh = Image.new("RGBA", (16, 4), (10, 11, 14, 108))
                comp_clipped(ground, sh, x, y + 16)
            elif s2:
                dg.rectangle([x, y, x + 15, y + 15], fill=wall_side_d)

    for r in range(ROWS):
        for c in range(COLS):
            if not is_floor(r, c):
                continue
            x, y = c * TILE, r * TILE
            if not is_floor(r, c - 1):
                dg.rectangle([x - 8, y, x - 1, y + 15], fill=wall_side_m)
                dg.rectangle([x - 8, y, x - 6, y + 15], fill=wall_top_cap)
                dg.line([x - 8, y, x - 8, y + 15], fill=OUTLINE)
                dg.line([x - 1, y, x - 1, y + 15], fill=OUTLINE)
                dg.line([x - 7, y + 8, x - 2, y + 8], fill=wall_mortar)
                dg.line([x - 7, y, x - 2, y], fill=wall_top_hl if (r % 2 == 0) else wall_mortar)
                comp_clipped(ground, Image.new("RGBA", (4, 16), (10, 11, 14, 92)), x, y)
            if not is_floor(r, c + 1):
                dg.rectangle([x + 16, y, x + 23, y + 15], fill=wall_side_m)
                dg.rectangle([x + 21, y, x + 23, y + 15], fill=wall_top_cap)
                dg.line([x + 16, y, x + 16, y + 15], fill=OUTLINE)
                dg.line([x + 23, y, x + 23, y + 15], fill=OUTLINE)
                dg.line([x + 17, y + 8, x + 22, y + 8], fill=wall_mortar)
                dg.line([x + 17, y, x + 22, y], fill=wall_top_hl if (r % 2 == 0) else wall_mortar)
                comp_clipped(ground, Image.new("RGBA", (4, 16), (10, 11, 14, 92)), x + 12, y)

    for r in range(ROWS - 1):
        c = 0
        while c < COLS:
            if is_floor(r, c) and not is_floor(r + 1, c):
                c0 = c
                while c < COLS and is_floor(r, c) and not is_floor(r + 1, c):
                    c += 1
                c1 = c
                pw = (c1 - c0) * TILE
                px, py = c0 * TILE, (r + 1) * TILE - 1
                parapet = Image.new("RGBA", (pw, 10), (0, 0, 0, 0))
                dp = ImageDraw.Draw(parapet)
                dp.rectangle([0, 0, pw - 1, 9], fill=wall_side_m, outline=OUTLINE)
                dp.rectangle([1, 1, pw - 2, 4], fill=wall_top_cap)
                dp.line([1, 1, pw - 2, 1], fill=wall_top_hl)
                dp.line([1, 5, pw - 2, 5], fill=wall_mortar)
                for bx in range(8, pw - 2, 16):
                    dp.line([bx, 1, bx, 4], fill=wall_mortar)
                    dp.line([bx - 4, 5, bx - 4, 8], fill=wall_mortar)
                comp_clipped(ground, parapet, px, py)
                depth.add_sprite(parapet, px, py, base_y=py + 6, channel="world", snow=False)
            else:
                c += 1

    # Shared verified OGA & CraftPix props
    arch_gate = neutralize_stone(wf_crop(7, 1, 2, 2), bright=1.02, warmth=1.02, sat=0.14)
    arch_niche = neutralize_stone(wf_crop(5, 1, 2, 2), bright=0.98, warmth=1.02, sat=0.14)
    banner_p = oga_prop("banner_purple", 0.72)
    banner_c = oga_prop("banner_crimson", 0.72)
    banner_e = oga_prop("banner_emerald", 0.72)
    pillar_im = neutralize_stone(oga_prop("pillar", 0.84), bright=1.04, warmth=1.02, sat=0.10)
    shelf_im = oga_prop("bookshelf", 0.88)
    armor_im = oga_prop("armor_stand", 0.88)
    rug_em = oga_prop("rug_emerald", 0.92)
    rug_cr = oga_prop("rug_crimson", 0.92)
    rug_pu = oga_prop("rug_purple", 0.92)
    table_lg = oga_prop("banquet_table", 0.90)
    table_kw = oga_prop("knotwork_table", 0.96)
    table_rd = oga_prop("round_table", 0.90)
    chair_u = oga_prop("chair_up", 0.85)
    chair_d = oga_prop("chair_down", 0.85)
    chair_l = oga_prop("chair_left", 0.85)
    chair_r = oga_prop("chair_right", 0.85)
    open_bk = oga_prop("open_book", 0.80)
    grimoire_im = oga_prop("grimoire", 0.80)
    bottle_r = oga_prop("bottle_red", 0.68)
    bottle_g = oga_prop("bottle_green", 0.68)
    bowl_im = oga_prop("bowl_soup", 0.80)
    plate_im = oga_prop("plate_stack", 0.80)
    jug_gold = oga_prop("jug_gold", 0.72)
    wall_axe = oga_prop("wall_axe", 0.88)
    wall_swd = oga_prop("wall_sword", 0.88)

    crate_stack = ca.get_dungeon_object("crates_stack3", scale=0.78)
    crates_pair = ca.get_dungeon_object("crates_pair", scale=0.74)
    barrel_im = ca.get_dungeon_object("barrel", scale=0.84)
    pots_im = ca.get_dungeon_object("barrel_crate_sm", scale=0.80)
    sacks_im = ca.get_dungeon_object("sacks_cluster_a", scale=0.78)
    chest_closed = vp.draw_treasure_chest(open_gold=False)
    chest_gold = vp.draw_treasure_chest(open_gold=True)
    gold_big = vp.draw_gold_hoard(size="big")
    gold_med = vp.draw_gold_hoard(size="med")
    trapdoor_im = ca.get_dungeon_object("trapdoor", scale=0.92)
    lever_im = ca.get_dungeon_door("lever_left", trim=True, scale=1.0)
    mush_brn = ca.get_supply("crate_shroom_brn", scale=0.74)
    mush_wht = ca.get_supply("crate_shroom_wht", scale=0.74)
    crate_herbs = ca.get_supply("crate_herbs", scale=0.70)
    sack_grain = ca.get_supply("sack_grain", scale=0.74)

    def place_prop(im, x, y, y_sort=False, base_y=None):
        comp_clipped(ground, im, x, y)
        if y_sort:
            by = base_y if base_y is not None else int(round(y + im.height))
            depth.add_sprite(im, int(round(x)), int(round(y)), base_y=by, channel="world", snow=False)

    # Royal red carpet runners along the main ceremonial spine & corridors!
    comp_clipped(ground, draw_red_runner(26, 404), 739, 444)   # Grand Avenue vertical runner
    comp_clipped(ground, draw_red_runner(26, 62),  739, 178)   # Summoning -> Hub ceremonial runner

    # Floor drainage grates across major corridors & workrooms
    for gx, gy in [(216, 105), (594, 105), (866, 105), (1082, 105), (420, 649), (668, 649), (848, 649), (1052, 649)]:
        comp_clipped(ground, draw_floor_grate(), gx, gy)

    # ------------------------------------------------------------------
    # 3. FURNISH ALL 25 PACKED, LOGICAL CHAMBERS WITH HAND-CRAFTED PROPS!
    # ------------------------------------------------------------------

    # === 1. MAD ALCHEMY LABORATORY (48..208, 64..160) ===
    place_prop(arch_niche, 112, 32)
    place_prop(rug_em, 104, 116)
    place_prop(vp.draw_work_desk("alchemy"), 108, 66, y_sort=True, base_y=90)
    # 3 detailed glass alchemy specimen vats along west wall!
    place_prop(vp.draw_alchemy_vat((92, 238, 124)), 52, 68)
    place_prop(vp.draw_alchemy_vat((196, 104, 248)), 52, 98)
    place_prop(vp.draw_alchemy_vat((82, 212, 248)), 52, 128)
    place_prop(gh_prop("shelf_skull_a", 0.56), 174, 46)
    place_prop(crate_stack, 174, 128)
    place_prop(barrel_im, 194, 134)

    # === 2. APOTHECARY & REAGENT STORE (240..368, 64..160) ===
    place_prop(gh_prop("bookcase_full_a", 0.56), 246, 46)
    place_prop(gh_prop("shelf_skull_b", 0.56), 278, 46)
    place_prop(gh_prop("bookcase_full_b", 0.56), 336, 46)
    place_prop(rug_pu, 282, 104)
    place_prop(vp.draw_round_table("apothecary", 26), 292, 96, y_sort=True, base_y=118)
    place_prop(crate_herbs, 248, 128)
    place_prop(sacks_im, 336, 126)
    place_prop(barrel_im, 352, 132)

    # === 3. FORBIDDEN ARCHIVES (400..576, 64..160) ===
    place_prop(arch_niche, 472, 32)
    place_prop(gh_prop("bookcase_full_a", 0.56), 404, 46)
    place_prop(gh_prop("shelf_skull_a", 0.56), 434, 46)
    place_prop(shelf_im, 496, 56)  # Interactive secret bookshelf nook!
    place_prop(gh_prop("bookcase_full_b", 0.56), 520, 46)
    place_prop(gh_prop("shelf_skull_b", 0.56), 548, 46)
    place_prop(shelf_im, 406, 126)
    place_prop(shelf_im, 548, 126)
    place_prop(rug_cr, 464, 104)
    place_prop(vp.draw_round_table("archives", 26), 446, 104, y_sort=True, base_y=126)
    place_prop(vp.draw_round_table("archives", 26), 500, 104, y_sort=True, base_y=126)
    place_prop(chair_l, 432, 108)
    place_prop(chair_r, 528, 108)

    # === 4. GRAND SUMMONING SANCTUM (624..848, 64..176, pentagram at 736, 120) ===
    # BRIGHT, LUMINOUS inlaid golden-violet arcane pentagram + Giant Dragon Skull + Evil Pipe Organ!
    place_prop(arch_gate, 720, 32)
    place_prop(gh_prop("dragon_skull_lg", 0.92), 721, 26)
    place_prop(gh_prop("pipe_organ", 0.72), 628, 36)
    px0, py0, prad = 736, 120, 46
    # Hand-carved recessed stone summoning circle (replaces flat neon-pink PIL lines & brown disc)
    _prng = random.Random(736)
    gpx = ground.load()
    # Recessed weathered stone disc with subtle bevel & radial flagstone joints
    for yy in range(py0 - prad - 6, py0 + prad + 7):
        for xx in range(px0 - prad - 6, px0 + prad + 7):
            dx, dy = xx - px0, yy - py0
            dist = math.hypot(dx, dy)
            if dist <= prad + 4:
                ang = math.atan2(dy, dx)
                if dist >= prad + 1.5:
                    # Beveled dark stone curb (lit top-left, shadowed bottom-right)
                    lit = (-dx - dy) > 0
                    col = (94, 92, 98, 255) if lit else (42, 42, 48, 255)
                    if int((ang + math.pi) / (math.pi / 8)) != int((math.atan2(dy, dx + 1) + math.pi) / (math.pi / 8)):
                        col = (36, 36, 42, 255)
                    gpx[xx, yy] = col
                elif prad - 2.0 <= dist < prad + 1.5:
                    # Tarnished brass inlay ring with worn gaps
                    if _prng.random() < 0.86:
                        lit = (-dx - dy) > 0
                        gpx[xx, yy] = (176, 140, 68, 255) if lit else (118, 90, 42, 255)
                    else:
                        gpx[xx, yy] = (54, 52, 58, 255)
                elif prad - 5.5 <= dist < prad - 2.0:
                    # Carved rune trench with muted arcane violet pigment
                    gpx[xx, yy] = (52, 46, 62, 255)
                    if int(math.degrees(ang)) % 15 in (0, 1, 2) and _prng.random() < 0.72:
                        gpx[xx, yy] = (152, 108, 178, 255)
                else:
                    # Recessed slate stone floor inside the circle (slightly darker than room floor)
                    base = 76 if ((xx // 14 + yy // 10) % 2 == 0) else 72
                    if (xx % 14 == 0 and (yy // 10) % 2 == 0) or (yy % 10 == 0):
                        base -= 16
                    if _prng.random() < 0.08:
                        base += _prng.choice([-6, 6])
                    gpx[xx, yy] = (base, base - 1, base + 4, 255)
    # Carved star channels (dark stone groove + muted violet-amber inlay inside, no harsh neon)
    pts5 = [(px0 + int(math.cos(math.radians(-90 + i * 72)) * (prad - 6)),
             py0 + int(math.sin(math.radians(-90 + i * 72)) * (prad - 6))) for i in range(5)]
    for i in range(5):
        dg.line([pts5[i], pts5[(i + 2) % 5]], fill=(44, 38, 54, 255), width=3)
    for i in range(5):
        dg.line([pts5[i], pts5[(i + 2) % 5]], fill=(166, 118, 188, 255), width=1)
    # Recessed carved central altar basin (replaces flat brown circle)
    for yy in range(py0 - 13, py0 + 14):
        for xx in range(px0 - 13, px0 + 14):
            dx, dy = xx - px0, yy - py0
            d = math.hypot(dx, dy)
            if d <= 12.5:
                if d > 10.0:
                    lit = (-dx - dy) > 0
                    gpx[xx, yy] = (172, 138, 68, 255) if lit else (106, 82, 40, 255)
                elif d > 8.2:
                    gpx[xx, yy] = (40, 36, 46, 255)
                else:
                    # Sunken ash/rune basin with subtle violet center ember
                    gpx[xx, yy] = (54, 48, 62, 255) if d > 4.0 else (84, 62, 98, 255)
                    if d < 2.2:
                        gpx[xx, yy] = (148, 108, 168, 255)
    # Tiny wax drips & scorched candle marks at the 5 star vertices
    for vx, vy in pts5:
        dg.point((vx, vy), fill=(214, 198, 158, 255))
        dg.point((vx + 1, vy), fill=(158, 144, 112, 255))
    # Ornate ritual lecterns, blue blossom vases, skull cabinets & flanking armor guards
    for lx in (634, 802):
        place_prop(vp.draw_round_table("sanctum", 24), lx, 66, y_sort=True, base_y=88)
    place_prop(armor_im, 636, 136)
    place_prop(armor_im, 822, 136)
    place_prop(gh_prop("flower_vase_a", 0.72), 686, 142, y_sort=True, base_y=166)
    place_prop(gh_prop("flower_vase_b", 0.72), 800, 142, y_sort=True, base_y=166)
    place_prop(gh_prop("shelf_skull_a", 0.56), 808, 42)

    # === 5. EVIL STRATEGY WAR ROOM (896..1072, 64..160) ===
    place_prop(arch_niche, 968, 32)
    place_prop(gh_prop("dragon_skull_sm", 0.78), 972, 26)
    place_prop(gh_prop("bounty_board_a", 0.66), 918, 38)
    place_prop(banner_c, 1028, 38)
    place_prop(gh_prop("wall_halberd", 0.65), 902, 34)
    place_prop(gh_prop("wall_battleaxe", 0.65), 1052, 36)
    place_prop(rug_cr, 956, 98)
    place_prop(vp.draw_war_table(), 950, 90, y_sort=True, base_y=122)
    place_prop(chair_u, 962, 78); place_prop(chair_u, 986, 78)
    place_prop(chair_d, 962, 124); place_prop(chair_d, 986, 124)
    place_prop(chair_l, 938, 102); place_prop(chair_r, 1010, 102)
    place_prop(armor_im, 904, 72)
    place_prop(gh_prop("bookcase_full_a", 0.56), 1044, 48)
    place_prop(vp.draw_chalkboard(), 1034, 116, y_sort=True, base_y=148)

    # === 6. GUARDHOUSE & WARDEN POST (1104..1216, 64..160) ===
    place_prop(gh_prop("bounty_board_b", 0.64), 1108, 36)
    place_prop(gh_prop("armory_shelf", 0.60), 1184, 38)
    place_prop(rug_cr, 1136, 98)
    place_prop(gh_prop("guild_desk_a", 0.78), 1138, 70, y_sort=True, base_y=96)
    place_prop(chair_d, 1154, 96)
    place_prop(armor_im, 1110, 72)
    place_prop(chest_closed, 1110, 130, y_sort=True, base_y=152)
    place_prop(barrel_im, 1194, 132)

    # === 7. SECURE HOLDING CELLS — DEAD-END! (1248..1488, 64..176) ===
    # 3 crisp steel cages across x=1256..1480, y=64..124 (ZERO "yellow pie"!)
    dg.rectangle([1256, 64, 1480, 124], fill=(42, 44, 48, 255))
    for sx in (1330, 1406):
        dg.rectangle([sx - 3, 64, sx + 3, 124], fill=wall_side_m, outline=OUTLINE)
        dg.line([sx - 1, 64, sx - 1, 124], fill=wall_top_cap)
    # Cell #1 (Sir Cedric): royal rug + dainty tea table!
    place_prop(rug_cr.resize((38, 24), Image.NEAREST), 1266, 76)
    place_prop(vp.draw_round_table("cell_tea", 18), 1302, 78)
    # Cell #2 (Timeout Slime): woven straw mat shifted slightly higher so slime sits clearly above top bar edge!
    dg.rectangle([1346, 68, 1388, 96], fill=(82, 72, 52, 255), outline=(48, 40, 28, 255))
    dg.rectangle([1350, 72, 1384, 92], fill=(96, 84, 60, 255))
    place_prop(barrel_im.resize((9, 14), Image.NEAREST), 1392, 68)
    # Cell #3 (Maximum-Security Captured Pie Cell!): royal velvet rug + crimson-draped pedestal table for the steaming Cinnamon Pie!
    place_prop(rug_cr.resize((42, 24), Image.NEAREST), 1422, 76)
    place_prop(vp.draw_round_table("cell_pie", 22), 1432, 74)

    # Full-height 28px steel jail bars (Y-sorted at base_y=124 so Sir Cedric & Slime sit cleanly BEHIND bars!)
    cage_im = Image.new("RGBA", (225, 28), (0, 0, 0, 0))
    dcg = ImageDraw.Draw(cage_im)
    dcg.rectangle([0, 0, 224, 3], fill=(92, 98, 110, 255), outline=OUTLINE)
    dcg.rectangle([0, 24, 224, 27], fill=(74, 80, 92, 255), outline=OUTLINE)
    for cx0, cw in [(0, 74), (74, 76), (150, 74)]:
        for bx in range(cx0 + 5, cx0 + cw - 3, 7):
            dcg.rectangle([bx, 2, bx + 2, 25], fill=(142, 150, 166, 255), outline=(22, 24, 30, 255))
            dcg.line([bx + 1, 3, bx + 1, 24], fill=(204, 212, 228, 255))
        dcg.rectangle([cx0 + cw // 2 - 4, 14, cx0 + cw // 2 + 3, 21], fill=(224, 178, 62, 255), outline=OUTLINE)
        dcg.point((cx0 + cw // 2 - 1, 18), fill=OUTLINE)
    for sx in (74, 150):
        dcg.rectangle([sx - 3, 0, sx + 3, 27], fill=wall_side_m, outline=OUTLINE)
    place_prop(cage_im, 1256, 96, y_sort=True, base_y=124)

    # Guard Vestibule south of the cages (1248..1488, 128..176)
    place_prop(vp.draw_round_table("guard_post", 24), 1268, 138, y_sort=True, base_y=160)
    place_prop(chair_d, 1274, 158)
    place_prop(armor_im, 1460, 134)
    place_prop(barrel_im, 1412, 142)
    place_prop(chest_closed, 1430, 140, y_sort=True, base_y=162)

    # === 8. ONE DENSE CARNIVOROUS PLANTATION (48..288, 240..432) ===
    # STRUCTURED SOIL BED: raised cut-stone curb, textured humus soil, 15 sculpted dirt mounds, stone pavers & irrigation trough!
    place_prop(banner_e, 86, 216)
    place_prop(banner_e, 232, 216)
    px0, py0, px1, py1 = 72, 268, 260, 412
    # Cut-stone planter curb
    dg.rectangle([px0 - 5, py0 - 5, px1 + 5, py1 + 5], fill=(92, 94, 98, 255), outline=OUTLINE, width=2)
    dg.rectangle([px0 - 2, py0 - 2, px1 + 2, py1 + 2], fill=(64, 66, 70, 255), outline=OUTLINE)
    for sx in range(px0 + 14, px1, 20):
        dg.line([sx, py0 - 4, sx, py0 - 2], fill=(42, 44, 48, 255))
        dg.line([sx, py1 + 2, sx, py1 + 4], fill=(42, 44, 48, 255))
    # Rich textured dark-humus tilled soil (pixel-varied clumps, furrows & stones!)
    dg.rectangle([px0, py0, px1, py1], fill=(58, 42, 30, 255))
    for ty in range(py0 + 2, py1 - 2, 4):
        for tx in range(px0 + 2, px1 - 2, 4):
            v_n = (tx * 19 + ty * 37) % 11
            if v_n < 3:
                dg.rectangle([tx, ty, tx + 2, ty + 1], fill=(44, 30, 22, 255))
            elif v_n == 7:
                dg.rectangle([tx, ty, tx + 1, ty + 1], fill=(76, 56, 40, 255))
            elif v_n == 10:
                dg.point((tx, ty), fill=(96, 94, 88, 255))  # tiny stone pebble
    # Stepping-stone paths dividing the 3 plant rows!
    for py_path in (313, 361):
        for sx in range(px0 + 8, px1 - 12, 18):
            dg.rounded_rectangle([sx, py_path, sx + 12, py_path + 6], radius=2, fill=(84, 86, 90, 255), outline=(42, 30, 22, 255))
            dg.line([sx + 2, py_path + 1, sx + 10, py_path + 1], fill=(112, 114, 118, 255))
    # Sculpted raised dirt mounds under ALL 15 plant slots (rows y=296, 344, 392)!
    for row_i, my in enumerate((296, 344, 392)):
        for col_i in range(5):
            mx = 94 + col_i * 35 + (2 if row_i == 1 else 0)
            dg.ellipse([mx - 12, my - 5, mx + 12, my + 7], fill=(40, 28, 20, 255))
            dg.ellipse([mx - 10, my - 4, mx + 10, my + 5], fill=(74, 54, 38, 255))
            dg.ellipse([mx - 7, my - 3, mx + 7, my + 2], fill=(92, 68, 48, 255))
    # Garden supplies & crates tucked neatly along perimeter
    place_prop(crate_herbs, 52, 248)
    place_prop(sack_grain, 52, 408)
    place_prop(crate_stack, 266, 274, y_sort=True, base_y=296)
    place_prop(barrel_im, 272, 384, y_sort=True, base_y=404)

    # === 9. BOTANY TOOL SHED & SEEDS (320..432, 240..336) ===
    place_prop(shelf_im, 328, 232)
    place_prop(shelf_im, 402, 232)
    place_prop(vp.draw_round_table("apothecary", 24), 364, 272, y_sort=True, base_y=294)
    place_prop(crate_herbs, 328, 304)
    place_prop(sacks_im, 394, 302)
    place_prop(mush_brn, 362, 308)

    # === 10. EVIL HR & SAFETY OFFICE (464..592, 240..336) ===
    place_prop(gh_prop("shelf_skull_a", 0.56), 468, 222)
    place_prop(gh_prop("bounty_board_a", 0.62), 558, 218)
    place_prop(rug_pu, 504, 280)
    place_prop(gh_prop("guild_desk_b", 0.78), 506, 268, y_sort=True, base_y=294)
    place_prop(chair_u, 520, 256); place_prop(chair_d, 520, 298)
    place_prop(crates_pair, 470, 298)
    place_prop(chest_closed, 560, 298, y_sort=True, base_y=320)

    # === 11. GRAND LAIR HUB / CAULDRON HALL (640..880, 240..432, Cauldron at 760, 336) ===
    place_prop(arch_gate, 816, 208)
    place_prop(gh_prop("sunburst_banner", 0.72), 815, 206)
    for plx, ply in [(652, 236), (854, 236), (652, 382), (854, 382)]:
        place_prop(pillar_im, plx, ply, y_sort=True, base_y=ply + 38)
    # Hand-carved circular flagstone dais under the Grand Doom Cauldron (760, 336)
    cx, cy = 760, 336
    _rng = random.Random(1336)
    gpx = ground.load()
    rx_o, ry_o = 64.0, 49.0
    rx_i, ry_i = 55.0, 41.5
    for yy in range(cy - 52, cy + 53):
        for xx in range(cx - 67, cx + 68):
            dx, dy = xx - cx, yy - cy
            d_o = math.hypot(dx / rx_o, dy / ry_o)
            d_i = math.hypot(dx / rx_i, dy / ry_i)
            if d_o <= 1.0:
                ang = math.atan2(dy / 0.77, dx)
                if d_o > 0.96:
                    # Outer dark stone curb
                    gpx[xx, yy] = (44, 44, 50, 255)
                elif d_i > 1.0:
                    # Beveled radial stone rim blocks
                    seg = int((ang + math.pi) / (math.pi / 10))
                    seg_prev = int((math.atan2((dy - 1) / 0.77, dx - 1) + math.pi) / (math.pi / 10))
                    if seg != seg_prev:
                        gpx[xx, yy] = (46, 46, 52, 255)
                    else:
                        lit = (-dx * 0.7 - dy) > 0
                        base = 92 if lit else 72
                        if seg % 2 == 0:
                            base -= 5
                        gpx[xx, yy] = (base, base + 1, base + 5, 255)
                elif d_i > 0.96:
                    gpx[xx, yy] = (46, 46, 52, 255)
                else:
                    # Sunken hearth flagstones with mortar lines & subtle wear
                    base = 66 if ((xx // 14 + yy // 10) % 2 == 0) else 62
                    if (xx % 14 == 0) or (yy % 10 == 0):
                        base -= 14
                    if _rng.random() < 0.07:
                        base += _rng.choice([-5, 5])
                    gpx[xx, yy] = (base, base + 1, base + 4, 255)
    # Scuffed chalk rune circle & scorch/brew spill near cauldron base
    for k in range(0, 360, 3):
        if (k // 28) % 3 == 1 or _rng.random() < 0.25:
            continue
        a_ = math.radians(k)
        dg.point((cx + math.cos(a_) * 38, cy + math.sin(a_) * 38 * 0.77), fill=(166, 160, 142, 255))
    for k in range(60):
        a_ = _rng.random() * math.tau
        r_ = _rng.uniform(14, 29)
        dg.point((cx + math.cos(a_) * r_, cy + math.sin(a_) * r_ * 0.77), fill=(36, 32, 34, 255))
    for (sx_, sy_) in ((cx + 9, cy + 25), (cx + 10, cy + 27), (cx + 12, cy + 28), (cx + 13, cy + 30), (cx + 10, cy + 31)):
        dg.point((sx_, sy_), fill=(72, 162, 62, 255))
    for pts_ in (((cx - 42, cy + 14), (cx - 38, cy + 18), (cx - 39, cy + 23), (cx - 34, cy + 26)),
                 ((cx + 28, cy - 30), (cx + 32, cy - 27), (cx + 31, cy - 23), (cx + 36, cy - 20))):
        dg.line(pts_, fill=(36, 36, 40, 255), width=1)
    # Hand-crafted hammered cast-iron Grand Doom Cauldron over embers!
    place_prop(vp.draw_grand_cauldron(), cx - 32, cy - 28, y_sort=True, base_y=cy + 18)
    # Hand-crafted curved-timber Pagoda Doomsday Gong!
    place_prop(vp.draw_doomsday_gong(), 648, 254, y_sort=True, base_y=302)
    place_prop(gh_prop("flower_vase_a", 0.72), 686, 396, y_sort=True, base_y=420)
    place_prop(gh_prop("flower_vase_b", 0.72), 824, 396, y_sort=True, base_y=420)
    place_prop(crate_stack, 856, 356, y_sort=True, base_y=378)
    place_prop(chest_closed, 648, 368, y_sort=True, base_y=390)

    # === 12. DUNGEON SMITHY & FORGE (928..1056, 240..336) ===
    # Forge & anvil on unbroken north wall (doorway is at cols 61..63 = x=976..1008, so place forge at x=932 & weapon rack at x=1014!)
    place_prop(vp.draw_forge_and_anvil(), 932, 232)
    place_prop(gh_prop("wall_battleaxe", 0.65), 1018, 214)
    place_prop(gh_prop("wall_sword_lg", 0.65), 1034, 216)
    place_prop(gh_prop("weapon_rack", 0.76), 1014, 244, y_sort=True, base_y=272)
    place_prop(crate_stack, 936, 302)
    place_prop(barrel_im, 960, 306)
    place_prop(gh_prop("armory_shelf", 0.58), 1022, 298, y_sort=True, base_y=328)

    # === 13. TRAP WORKSHOP (1088..1232, 240..352) ===
    # Fireplace cleanly on unbroken right north wall (doorway is cols 72..74 = x=1152..1184 -> place hearth at x=1194!)
    place_prop(vp.draw_fireplace_hearth((248, 132, 42)), 1194, 224)
    place_prop(wall_axe, 1102, 224); place_prop(wall_swd, 1122, 224)
    # Recessed cast-iron hazard-striped Spike-Trap Testing Pad
    place_prop(vp.draw_spike_pad(), 1098, 274)
    place_prop(trapdoor_im, 1172, 282)
    place_prop(lever_im, 1202, 290)
    place_prop(crate_stack, 1206, 322)

    # === 14. TREASURY VAULT — PACKED OVERLORD HOARD! (1264..1472, 240..352) ===
    # All chests are chunky 25x25 matching Pet Mimic (slot 1380, 244 left cleanly for animated Pet Mimic!)
    place_prop(banner_c, 1304, 216); place_prop(banner_c, 1420, 216)
    place_prop(vp.draw_candelabra(), 1272, 218, y_sort=True, base_y=244)
    place_prop(vp.draw_candelabra(), 1448, 218, y_sort=True, base_y=244)
    # Royal red vault runner & ornate central treasure carpet
    comp_clipped(ground, draw_red_runner(154, 48), 1292, 274)
    place_prop(rug_cr, 1344, 280)
    # Matching 25x25 north-wall & alcove chests (slot 1380,244 = live Pet Mimic!)
    place_prop(chest_gold, 1286, 244, y_sort=True, base_y=267)
    place_prop(chest_closed, 1332, 244, y_sort=True, base_y=267)
    place_prop(chest_gold, 1426, 244, y_sort=True, base_y=267)
    place_prop(chest_gold, 1438, 284, y_sort=True, base_y=307)
    # 3 Velvet-Draped Relic Display Pedestals (Emerald Orb, Spiked Overlord Crown, Ruby Scepter!)
    place_prop(vp.draw_velvet_pedestal("orb"), 1312, 272, y_sort=True, base_y=302)
    place_prop(vp.draw_velvet_pedestal("crown"), 1356, 268, y_sort=True, base_y=298)
    place_prop(vp.draw_velvet_pedestal("scepter"), 1400, 272, y_sort=True, base_y=302)
    # Overflowing 3D shaded Gold Coin Mounds & Stacked Gold Bullion Pallets!
    place_prop(gold_big, 1346, 316, y_sort=True, base_y=340)
    place_prop(gold_med, 1274, 294, y_sort=True, base_y=312)
    place_prop(gold_med, 1412, 304, y_sort=True, base_y=322)
    place_prop(vp.draw_gold_bullion_pallet(), 1304, 320, y_sort=True, base_y=340)
    place_prop(vp.draw_gold_bullion_pallet(), 1398, 322, y_sort=True, base_y=342)
    place_prop(armor_im, 1272, 320, y_sort=True, base_y=340)
    place_prop(armor_im, 1446, 320, y_sort=True, base_y=340)

    # === 15. COMPOST & MUSHROOM CELLAR (48..240, 496..592 — directly under Plantation!) ===
    # Alpha-blended damp mossy earth patches (never overwrite alpha!)
    moss_ov = Image.new("RGBA", (192, 96), (0, 0, 0, 0))
    dmv = ImageDraw.Draw(moss_ov)
    for mx, my, rx, ry in [(44, 38, 22, 11), (120, 56, 26, 12), (164, 32, 18, 9)]:
        dmv.ellipse([mx - rx, my - ry, mx + rx, my + ry], fill=(42, 66, 40, 125))
        dmv.ellipse([mx - rx + 6, my - ry + 3, mx + rx - 6, my + ry - 3], fill=(56, 86, 50, 115))
    comp_clipped(ground, moss_ov, 48, 496)
    place_prop(mush_brn, 60, 508); place_prop(mush_wht, 92, 508); place_prop(mush_brn, 124, 508)
    place_prop(barrel_im, 198, 504); place_prop(barrel_im, 214, 504)
    place_prop(crate_stack, 58, 554); place_prop(sacks_im, 98, 556)
    place_prop(mush_wht, 166, 558); place_prop(pots_im, 206, 556)

    # === 16. BREWERY & BRIMSTONE CELLAR (272..416, 416..576) ===
    place_prop(vp.draw_brewing_keg(), 284, 428)
    place_prop(vp.draw_brewing_keg(), 322, 428)
    place_prop(vp.draw_brewing_keg(), 376, 428)
    place_prop(rug_em, 320, 488)
    place_prop(vp.draw_round_table("brewery", 26), 330, 484, y_sort=True, base_y=508)
    place_prop(chair_l, 316, 488); place_prop(chair_r, 356, 488)
    place_prop(barrel_im, 282, 540); place_prop(barrel_im, 298, 540)
    place_prop(crates_pair, 378, 536); place_prop(sacks_im, 344, 544)

    # === 17. DUNGEON KITCHEN & BAKERY (448..608, 416..576 — directly above Minion Canteen!) ===
    # Unmistakable kitchen: domed brick baking oven, iron stew stove, copper pot rack, butcher block & pastry table!
    place_prop(vp.draw_brick_oven(), 454, 392)
    place_prop(vp.draw_kitchen_stove(), 502, 402)
    place_prop(vp.draw_pot_rack(), 550, 396)
    place_prop(rug_cr, 504, 464)
    place_prop(vp.draw_butcher_block(), 472, 462, y_sort=True, base_y=484)
    place_prop(vp.draw_work_desk("kitchen"), 508, 462, y_sort=True, base_y=486)
    place_prop(vp.draw_wash_sink(), 456, 526, y_sort=True, base_y=548)
    place_prop(sack_grain, 578, 430); place_prop(sack_grain, 578, 462)
    place_prop(barrel_im, 586, 538); place_prop(crate_stack, 560, 536); place_prop(mush_brn, 492, 540)

    # === 18. THE OSSUARY & SKELETON ASSEMBLY CRYPT (880..1056, 416..576) ===
    # Recessed catacomb skull alcoves, mounted monster trophy skulls, bone-assembly table & skeleton interns!
    place_prop(vp.draw_skull_alcove(), 912, 392)
    place_prop(vp.draw_skull_alcove(), 1012, 392)
    place_prop(gh_prop("monster_skull_1", 0.78), 952, 394)
    place_prop(banner_e, 892, 392); place_prop(banner_e, 1042, 392)
    place_prop(rug_em, 944, 468)
    place_prop(vp.draw_bone_table(), 944, 464, y_sort=True, base_y=492)
    place_prop(gh_prop("shelf_skull_b", 0.56), 884, 412)
    place_prop(vp.draw_bone_pile(), 890, 448)
    place_prop(vp.draw_bone_pile(), 1020, 444)
    place_prop(vp.draw_bone_pile(), 894, 546)
    place_prop(crate_stack, 1020, 538, y_sort=True, base_y=560)
    place_prop(chest_closed, 922, 540, y_sort=True, base_y=562)
    place_prop(vp.draw_round_table("ossuary", 24), 1018, 492, y_sort=True, base_y=514)

    # === 19. ONE DENSE SLIME FARM CORRAL (1104..1472, 432..592) ===
    # STRUCTURED CORRAL FLOOR: damp mossy cobblestones, stone paving clusters, hay/moss nests & 2 wooden feeding troughs!
    place_prop(banner_e, 1148, 408); place_prop(banner_e, 1416, 408)
    sx0, sy0, sx1, sy1 = 1144, 452, 1424, 574
    # Organic damp mossy cavern earth & irregular slime-sheen puddles (replaces repetitive circle/square grid!)
    _srng = random.Random(1144)
    gpx = ground.load()
    for yy in range(sy0, sy1 + 1):
        for xx in range(sx0, sx1 + 1):
            # Multi-frequency organic moss/soil height field
            n1 = math.sin(xx * 0.065 + 0.4) * math.cos(yy * 0.085 - 0.3)
            n2 = math.sin(xx * 0.14 - yy * 0.11 + 1.2) * 0.5
            v = n1 + n2
            if v > 0.55:
                c = (56, 76, 54, 255)
            elif v > 0.12:
                c = (48, 62, 48, 255)
            elif v > -0.35:
                c = (44, 52, 46, 255)
            else:
                c = (38, 44, 40, 255)
            if _srng.random() < 0.06:
                c = (c[0] + 6, c[1] + 8, c[2] + 5, 255)
            gpx[xx, yy] = c
    # Irregular stepped damp flagstones & scattered mossy stones
    for _ in range(34):
        fx = _srng.randint(sx0 + 6, sx1 - 16)
        fy = _srng.randint(sy0 + 6, sy1 - 12)
        fw, fh = _srng.randint(6, 11), _srng.randint(4, 7)
        dg.rectangle([fx, fy, fx + fw, fy + fh], fill=(58, 62, 60, 255), outline=(36, 40, 38, 255))
        dg.line([fx + 1, fy + 1, fx + fw - 1, fy + 1], fill=(74, 78, 76, 255))
    # Organic wobbly shallow slime puddles with subtle specular highlight
    for nx, ny, rx, ry, seed_p in [
        (1182, 488, 17, 9, 1.1), (1376, 490, 15, 8, 2.3),
        (1278, 524, 21, 10, 3.7), (1202, 548, 14, 7, 4.9), (1362, 546, 16, 8, 5.5),
    ]:
        for yy in range(ny - ry - 3, ny + ry + 4):
            for xx in range(nx - rx - 3, nx + rx + 4):
                if not (sx0 < xx < sx1 and sy0 < yy < sy1):
                    continue
                ang = math.atan2((yy - ny) / float(ry), (xx - nx) / float(rx))
                wob = 1.0 + 0.16 * math.sin(ang * 3 + seed_p) + 0.10 * math.cos(ang * 5 - seed_p)
                d = math.hypot((xx - nx) / (rx * wob), (yy - ny) / (ry * wob))
                if d <= 1.0:
                    if d > 0.84:
                        gpx[xx, yy] = (36, 52, 40, 255)
                    elif d > 0.48:
                        gpx[xx, yy] = (54, 82, 56, 255)
                    else:
                        gpx[xx, yy] = (66, 98, 66, 255)
        dg.line([nx - rx // 3, ny - ry // 3, nx - rx // 3 + 3, ny - ry // 3], fill=(104, 142, 98, 255))
    # 2 hand-crafted slatted oak Slime Feeding Troughs brimming with glowing pellets!
    place_prop(vp.draw_slime_trough(), 1204, 460)
    place_prop(vp.draw_slime_trough(), 1326, 460)
    # Sturdy wooden corral fence (north gate opening 1160..1200 for Trap Bay door!)
    for fx in range(sx0, sx1 + 1, 18):
        if not (1154 <= fx <= 1198):
            dg.rectangle([fx - 2, sy0 - 5, fx + 2, sy0 + 4], fill=(108, 76, 48, 255), outline=OUTLINE)
    dg.rectangle([sx0, sy0 - 2, 1152, sy0 + 1], fill=(124, 88, 56, 255), outline=OUTLINE)
    dg.rectangle([1200, sy0 - 2, sx1, sy0 + 1], fill=(124, 88, 56, 255), outline=OUTLINE)
    dg.rectangle([sx0 - 2, sy0, sx0 + 1, sy1], fill=(108, 76, 48, 255), outline=OUTLINE)
    dg.rectangle([sx1 - 1, sy0, sx1 + 2, sy1], fill=(108, 76, 48, 255), outline=OUTLINE)
    # South wooden corral fence WITH proper South Gate opening (x=1246..1286 -> local 102..142) so herders never walk through fences!
    fence_s = Image.new("RGBA", (sx1 - sx0 + 6, 13), (0, 0, 0, 0))
    dfs = ImageDraw.Draw(fence_s)
    # Left span (0..102) & right span (144..end)
    dfs.rectangle([2, 3, 102, 6], fill=(124, 88, 56, 255), outline=OUTLINE)
    dfs.rectangle([2, 8, 102, 10], fill=(96, 68, 42, 255), outline=OUTLINE)
    dfs.rectangle([144, 3, sx1 - sx0 + 3, 6], fill=(124, 88, 56, 255), outline=OUTLINE)
    dfs.rectangle([144, 8, sx1 - sx0 + 3, 10], fill=(96, 68, 42, 255), outline=OUTLINE)
    for fx in range(0, sx1 - sx0 + 1, 18):
        if not (104 <= fx <= 140):
            dfs.rectangle([fx, 0, fx + 4, 12], fill=(112, 80, 50, 255), outline=OUTLINE)
    dfs.rectangle([100, 0, 104, 12], fill=(126, 90, 56, 255), outline=OUTLINE)
    dfs.rectangle([142, 0, 146, 12], fill=(126, 90, 56, 255), outline=OUTLINE)
    place_prop(fence_s, sx0 - 2, sy1 - 9, y_sort=True, base_y=sy1 + 2)
    place_prop(crate_stack, 1112, 462, y_sort=True, base_y=484)
    place_prop(sacks_im, 1112, 548, y_sort=True, base_y=568)
    place_prop(crate_stack, 1436, 464, y_sort=True, base_y=486)
    place_prop(barrel_im, 1442, 544, y_sort=True, base_y=564)

    # === 20, 21, 25. THREE COZY MINION DORMITORIES (32 BUNKS — ZERO FIREPLACES BLOCKING DOORS!) ===
    # Dormitory A (48..224, 720..832; doorway cols 6..8 = x=96..128; fireplace safely at x=166!)
    place_prop(vp.draw_fireplace_hearth((248, 136, 48)), 166, 700)
    place_prop(rug_em, 114, 764)
    place_prop(vp.draw_round_table("dorm", 24), 124, 764, y_sort=True, base_y=786)
    place_prop(chest_closed, 52, 760, y_sort=True, base_y=783)
    for bx, col in [(56, (206, 58, 66)), (76, (194, 146, 56)), (140, (158, 74, 188)), (204, (226, 118, 48))]:
        place_prop(recolor_bed(col, 0.72), bx, 724)
    for bx, col in [(54, (74, 178, 86)), (78, (112, 172, 68)), (102, (62, 158, 124)), (126, (64, 186, 198)), (150, (84, 136, 206)), (174, (162, 92, 46)), (198, (58, 124, 128))]:
        place_prop(recolor_bed(col, 0.72), bx, 804)

    # Dormitory B (256..432, 720..832; doorway cols 19..21 = x=304..336; fireplace safely at x=374!)
    place_prop(vp.draw_fireplace_hearth((248, 136, 48)), 374, 700)
    place_prop(rug_cr, 322, 764)
    place_prop(vp.draw_round_table("dorm", 24), 332, 764, y_sort=True, base_y=786)
    place_prop(chest_closed, 260, 760, y_sort=True, base_y=783)
    for bx, col in [(264, (88, 182, 118)), (284, (72, 158, 224)), (348, (186, 98, 224)), (412, (148, 62, 194))]:
        place_prop(recolor_bed(col, 0.72), bx, 724)
    for bx, col in [(262, (214, 72, 152)), (286, (226, 98, 52)), (310, (98, 114, 172)), (334, (74, 92, 144)), (358, (188, 48, 58)), (382, (98, 116, 52)), (406, (118, 44, 72))]:
        place_prop(recolor_bed(col, 0.72), bx, 804)

    # Dormitory C (1264..1472, 720..832; doorway cols 82..84 = x=1312..1344; fireplace safely at x=1408!)
    place_prop(vp.draw_fireplace_hearth((248, 136, 48)), 1408, 700)
    place_prop(rug_pu, 1344, 764)
    place_prop(vp.draw_round_table("dorm", 24), 1356, 764, y_sort=True, base_y=786)
    place_prop(chest_closed, 1442, 760, y_sort=True, base_y=783)
    for bx, col in [(1272, (214, 128, 54)), (1292, (182, 112, 62)), (1358, (186, 162, 78)), (1380, (124, 136, 156)), (1448, (76, 52, 48))]:
        place_prop(recolor_bed(col, 0.72), bx, 724)
    for bx, col in [(1274, (132, 64, 168)), (1308, (224, 88, 144)), (1342, (84, 88, 144)), (1376, (116, 108, 158)), (1410, (96, 84, 132))]:
        place_prop(recolor_bed(col, 0.72), bx, 804)

    # === 22. EXPANDED GRAND MINION CANTEEN & MESS HALL (464..704, 720..848; doorway 576..608; fireplace at 640!) ===
    # 4 dark-oak 88x20 banquet tables x 8 oak stools each = 32 dedicated seats (1 for every living minion — skeletons don't eat!)
    place_prop(vp.draw_fireplace_hearth((248, 148, 56)), 640, 700)
    place_prop(shelf_im, 466, 702)
    place_prop(vp.draw_brewing_keg(), 528, 704)
    place_prop(rug_cr, 570, 766)
    stool_im = vp.draw_wooden_stool()
    # 4 Banquet Tables (NW, NE, SW, SE) with 8 oak stools cleanly aligned under every seated minion!
    canteen_tables = [
        (486, 742, 0),  # NW Banquet Table
        (602, 742, 1),  # NE Banquet Table
        (486, 806, 2),  # SW Banquet Table
        (602, 806, 3),  # SE Banquet Table
    ]
    for tx, ty, var in canteen_tables:
        place_prop(vp.draw_banquet_table(88, 20, variant=var), tx, ty, y_sort=True, base_y=ty + 18)
        for dx in (4, 26, 48, 70):
            place_prop(stool_im, tx + dx, ty - 13)
            place_prop(stool_im, tx + dx, ty + 22)
    place_prop(barrel_im, 466, 828); place_prop(crate_stack, 686, 826)

    # === 23. CAPE DYE & TAILOR STUDIO (832..1008, 720..832) ===
    place_prop(rug_pu, 898, 762)
    # 4 hand-crafted wooden-staved Dye Vats with iron hoops & draped dyed cloth!
    place_prop(vp.draw_dye_vat((212, 54, 72)), 846, 738)
    place_prop(vp.draw_dye_vat((162, 66, 214)), 968, 738)
    place_prop(vp.draw_dye_vat((58, 188, 114)), 846, 794)
    place_prop(vp.draw_dye_vat((56, 184, 224)), 968, 794)
    # Shaded Tailor workbench + shaded hooded cloak rack + matching supply chest
    place_prop(vp.draw_work_desk("tailor"), 898, 792, y_sort=True, base_y=816)
    place_prop(chest_closed, 844, 768, y_sort=True, base_y=791); place_prop(barrel_im, 984, 770)
    place_prop(vp.draw_cloak_rack(), 938, 702)

    # === 24. TRAINING DOJO & EVIL LAUGH PIT (1040..1232, 720..832) ===
    place_prop(gh_prop("wall_halberd", 0.65), 1054, 692)
    place_prop(gh_prop("bounty_board_b", 0.62), 1152, 692)
    place_prop(banner_c, 1076, 696); place_prop(banner_c, 1196, 696)
    place_prop(rug_cr, 1112, 762)
    # Hand-crafted ornate baroque gilded Evil Laugh Mirror!
    place_prop(vp.draw_baroque_mirror(), 1196, 742, y_sort=True, base_y=796)
    place_prop(gh_prop("weapon_rack", 0.78), 1046, 726, y_sort=True, base_y=754)
    place_prop(armor_im, 1052, 798, y_sort=True, base_y=818)
    place_prop(gh_prop("carved_bench", 0.78), 1084, 804, y_sort=True, base_y=824)

    # === GRAND AVENUE CEREMONIAL PILLARS ===
    for plx, ply in [(708, 456), (784, 456), (708, 588), (784, 588)]:
        place_prop(pillar_im, plx, ply, y_sort=True, base_y=ply + 38)

    # ------------------------------------------------------------------
    # 4. SAVE ALL ASSETS (ZERO ROOFS — ROOFS = []!)
    # ------------------------------------------------------------------
    if sunlit:
        # "Peak Hearth & Torchlight" sunlit pass: warm radial washes + colored arcane bounce glows
        import numpy as _np
        g_arr = _np.asarray(ground).astype(_np.float32)
        yy_v, xx_v = _np.ogrid[:WORLD_H, :WORLD_W]
        washes = [
            (760, 336, 150, 22.0, 12.0, -8.0),   # Grand Hub Cauldron & Braziers
            (524, 512, 120, 20.0, 10.0, -6.0),   # Kitchen Oven warm bounce
            (992, 296, 120, 22.0, 9.0, -8.0),    # Smithy Forge ember bounce
            (588, 780, 145, 18.0, 10.0, -6.0),   # Canteen Hearth & Tables
            (736, 120, 115, 10.0, -4.0, 22.0),   # Summoning Sanctum violet bounce
            (128, 112, 110, -6.0, 16.0, 24.0),   # Mad Alchemy Lab cyan bounce
            (1288, 512, 145, -4.0, 20.0, 6.0),   # Slime Corral emerald underglow
        ]
        for wx, wy, wr, dr, dg, db in washes:
            falloff = _np.clip(1.0 - _np.sqrt((xx_v - wx) ** 2 + (yy_v - wy) ** 2) / float(wr), 0.0, 1.0) ** 1.6
            g_arr[:, :, 0] += falloff * dr
            g_arr[:, :, 1] += falloff * dg
            g_arr[:, :, 2] += falloff * db
        ground = Image.fromarray(_np.clip(g_arr, 0, 255).astype(_np.uint8), "RGBA")

    ground.save(os.path.join(OUT, f"vilewick_composite_base{suffix}.png"))
    roofs.save(os.path.join(OUT, f"vilewick_roofs{suffix}.png"))
    canopy.save(os.path.join(OUT, f"vilewick_canopy{suffix}.png"))

    south_ext = Image.new("RGBA", (WORLD_W, SOUTH_EXT_H), bedrock_a)
    paint_subterranean_bedrock(south_ext, None, WORLD_W, SOUTH_EXT_H, sunlit=sunlit)
    # Add subterranean crystals, roots & gold ore flanking the south Grand Avenue exit!
    for sx_c, sy_c in [(180, 18), (440, 26), (980, 20), (1320, 24)]:
        comp_clipped(south_ext, crys_amy, sx_c, sy_c)
    for sx_r, sy_r in [(300, 14), (620, 22), (830, 18), (1140, 20)]:
        comp_clipped(south_ext, roots_im, sx_r, sy_r)
    for r in range(SOUTH_EXT_H // TILE):
        for c in range(45, 49):
            south_ext.paste(tile_fl_b.crop(((c % 2) * 16, (r % 2) * 16, (c % 2) * 16 + 16, (r % 2) * 16 + 16)), (c * TILE, r * TILE))
    comp_clipped(south_ext, draw_red_runner(26, SOUTH_EXT_H), 739, 0)
    # Frame the stronghold entrance with flanking carved gate pillars & glowing braziers
    for gpx in (704, 784):
        comp_clipped(south_ext, pillar_im, gpx, 6)
    south_ext.save(os.path.join(OUT, f"vilewick_south_ext{suffix}.png"))

    if not sunlit:
        export_guild_hall_anim_assets()
        export_standard_snow_layers(
            "vilewick", OUT, ground, roofs, canopy,
            np.zeros((WORLD_H, WORLD_W), dtype=bool),
        )
        Image.new("RGBA", (WORLD_W, SOUTH_EXT_H), (0, 0, 0, 0)).save(os.path.join(OUT, "vilewick_south_ext_snow.png"))
    depth.export(
        "vilewick",
        OUT,
        QML_OUT,
        "VilewickDepthData.js",
        variant=theme_name,
        emit_snow=False,
    )
    print(f"Built Vilewick Dense 25-Chamber Neutral-Stone Stronghold ({theme_name}): {len(depth._world_items)} depth sprites, {len(depth._roof_items)} roofs!")


if __name__ == "__main__":
    build_world("glade", "")
    build_world("sunlit", "_sunlit")
