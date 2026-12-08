"""Shared CraftPix pixel-art asset loaders & palette harmonizers for all Village worlds.

Provides clean, pixel-exact crops from the 3 CraftPix freebie packs extracted under
`art/craftpix/{animals,plants,dungeon}/`:
1. Farm Animals (`craftpix_animals` exporter -> normalized 4-dir walk + idle spritesheets)
2. Farm Plants & Supplies (`Plants.png`, `Supplies.png`)
3. 2D Top-Down Pixel Dungeon (`Objects.png`, `doors_lever_chest_animation.png`,
   `fire_animation.png`, `fire_animation2.png`, `walls_floor.png`)
"""
import os
import numpy as np
from PIL import Image

ART_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(ART_DIR)
ASSETS_OUT = os.path.join(ROOT_DIR, "app", "assets")
CRAFTPIX_DIR = os.path.join(ART_DIR, "craftpix")

_CACHE = {}


def _load(rel_path):
    if rel_path not in _CACHE:
        p = os.path.join(CRAFTPIX_DIR, rel_path)
        _CACHE[rel_path] = Image.open(p).convert("RGBA")
    return _CACHE[rel_path]


def _crop16(rel_path, c0, r0, cw, rh, trim=False):
    im = _load(rel_path)
    box = (c0 * 16, r0 * 16, (c0 + cw) * 16, (r0 + rh) * 16)
    sub = im.crop(box)
    if trim:
        bb = sub.getbbox()
        if bb:
            sub = sub.crop(bb)
    return sub


def strip_halo(im, alpha_threshold=80):
    """Remove low-alpha circular light-halo rings while preserving crisp sprite pixels."""
    arr = np.array(im.convert("RGBA"))
    arr[arr[..., 3] <= alpha_threshold, 3] = 0
    return Image.fromarray(arr, "RGBA")


def tint_image(im, r_mul=1.0, g_mul=1.0, b_mul=1.0, sat=1.0, bright=1.0):
    """Subtly harmonize a CraftPix sprite's palette to match a village theme."""
    arr = np.array(im.convert("RGBA"), dtype=np.float32)
    rgb = arr[..., :3]
    if sat != 1.0:
        luma = 0.299 * rgb[..., 0:1] + 0.587 * rgb[..., 1:2] + 0.114 * rgb[..., 2:3]
        rgb = luma + (rgb - luma) * sat
    rgb[..., 0] *= r_mul * bright
    rgb[..., 1] *= g_mul * bright
    rgb[..., 2] *= b_mul * bright
    arr[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def paste_bottom_center(canvas, sprite, cx, by):
    """Alpha-composite `sprite` with its bottom-center anchored at (cx, by)."""
    w, h = sprite.size
    x0 = int(round(cx - w / 2))
    y0 = int(round(by - h))
    canvas.alpha_composite(sprite, (x0, y0))


# =============================================================================
# 1. FARM PLANTS & SUPPLIES (Plants.png 768x432, Supplies.png 288x224)
#    Plants.png left half (cols 0..23) = on dirt mound; right half (cols 24..47) = on grass.
# =============================================================================

# Each entry: (col, row, w_cells, h_cells) in left-half (dirt) coordinates; grass adds +24 to col.
PLANT_CROPS = {
    # Trellis / staked plants (2x3 or 2x2)
    "grape_ripe":        (4, 0, 2, 3),
    "grape_young":       (2, 0, 2, 3),
    "grape_leafy":       (6, 0, 2, 3),
    "bean_ripe":         (4, 3, 2, 3),
    "bean_young":        (2, 3, 2, 3),
    "chili_ripe":        (4, 6, 2, 2),
    "chili_young":       (2, 6, 2, 2),
    "pea_ripe":          (4, 10, 2, 3),
    "pea_young":         (2, 10, 2, 3),
    # Low bed crops (2x2 or 1x2)
    "cauliflower_ripe":  (4, 8, 2, 2),
    "cauliflower_young": (2, 8, 2, 2),
    "cabbage_leafy":     (6, 8, 2, 2),
    "spinach_ripe":      (4, 13, 2, 2),
    "spinach_young":     (2, 13, 2, 2),
    "squash_ripe":       (4, 15, 2, 2),
    "squash_young":      (2, 15, 2, 2),
    "pumpkin_ripe":      (4, 18, 2, 2),
    "pumpkin_young":     (2, 18, 2, 2),
    "wheat_ripe":        (4, 22, 2, 2),
    "wheat_young":       (2, 22, 2, 2),
    "sunflower_ripe":    (4, 24, 2, 3),
    "sunflower_young":   (2, 25, 2, 2),
    # Root crops & mushrooms (1x2 or 1x1)
    "carrot_ripe":       (11, 23, 1, 2),
    "carrot_young":      (10, 23, 1, 2),
    "radish_ripe":       (11, 25, 1, 2),
    "radish_young":      (10, 25, 1, 2),
    "shroom_brown_full": (16, 23, 1, 2),
    "shroom_brown_mid":  (15, 23, 1, 2),
    "shroom_white_full": (16, 25, 1, 2),
    "shroom_white_mid":  (15, 25, 1, 2),
    # Fruit trees (4x5 / 3x4)
    "tree_plum_ripe":    (20, 0, 4, 5),
    "tree_plum_young":   (12, 1, 3, 4),
    "tree_lemon_ripe":   (20, 5, 4, 4),
    "tree_lemon_young":  (12, 6, 3, 3),
    "tree_apple_ripe":   (20, 9, 4, 4),
    "tree_apple_young":  (12, 10, 3, 3),
}

SUPPLY_PROPS = {
    # Single produce crates (2x3 or 2x2)
    "crate_squash":      (0, 0, 2, 3),
    "crate_pumpkin":     (4, 0, 2, 3),
    "crate_corn":        (6, 0, 2, 3),
    "crate_cauliflower": (8, 0, 2, 3),
    "crate_berries":     (12, 0, 2, 3),
    "crate_apples":      (14, 0, 2, 3),
    "crate_herbs":       (16, 0, 2, 3),
    "crate_chili":       (0, 4, 2, 2),
    "crate_shroom_brn":  (2, 4, 2, 2),
    "crate_shroom_wht":  (4, 4, 2, 2),
    "crate_cucumbers":   (6, 4, 2, 2),
    # Sacks
    "sack_brown":        (15, 6, 1, 2),
    "sack_grain":        (16, 6, 2, 2),
    # Clustered market displays
    "cluster_market_a":  (8, 7, 3, 3),
    "cluster_market_b":  (12, 6, 3, 3),
    "cluster_roots":     (8, 10, 3, 3),
}


def get_plant(name, on_grass=False, trim=True, scale=1.0):
    c, r, cw, rh = PLANT_CROPS[name]
    if on_grass:
        c += 24
    im = _crop16("plants/PNG/Plants.png", c, r, cw, rh, trim=trim)
    if scale != 1.0:
        im = im.resize((max(1, int(round(im.width * scale))),
                        max(1, int(round(im.height * scale)))), Image.NEAREST)
    return im


def get_supply(name, trim=True, scale=1.0):
    c, r, cw, rh = SUPPLY_PROPS[name]
    im = _crop16("plants/PNG/Supplies.png", c, r, cw, rh, trim=trim)
    if scale != 1.0:
        im = im.resize((max(1, int(round(im.width * scale))),
                        max(1, int(round(im.height * scale)))), Image.NEAREST)
    return im


# =============================================================================
# 2. DUNGEON / DWARVEN CAVE PROPS (Objects.png, doors_lever_chest_animation.png, walls_floor.png)
# =============================================================================

DUNGEON_OBJECTS = {
    "stairs_down":      (1, 0, 2, 3),
    "ladder_tall":      (6, 0, 1, 3),
    "ladder_short":     (7, 1, 1, 3),
    "chest_closed":     (8, 0, 2, 2),
    "chest_open_gold":  (10, 0, 2, 2),
    "chest_gold_1":     (8, 2, 2, 2),
    "chest_gold_2":     (10, 2, 2, 2),
    "gold_pile_big":    (12, 2, 2, 2),
    "gold_pile_med":    (14, 0, 1, 1),
    "gold_pile_small":  (15, 0, 1, 1),
    "gold_pile_dual":   (12, 0, 2, 2),
    "gold_mound_lg":    (16, 3, 1, 1),
    "gold_mound_pair":  (17, 3, 1, 1),
    "crates_pair":      (16, 0, 2, 3),
    "crates_stack3":    (18, 0, 2, 3),
    "crates_tall":      (20, 0, 2, 2),
    "crate_large":      (2, 4, 2, 2),
    "crate_small":      (4, 4, 1, 2),
    "crate_med":        (5, 4, 1, 2),
    "barrel":           (6, 4, 1, 2),
    "barrel_crate_sack": (18, 3, 2, 2),
    "barrel_crates_mix": (20, 2, 2, 2),
    "barrel_crate_sm":  (20, 4, 2, 2),
    "sack_dark_lg":     (12, 4, 1, 2),
    "sack_dark_md":     (13, 4, 1, 2),
    "sack_brown_lg":    (15, 4, 1, 2),
    "sacks_cluster_a":  (22, 0, 2, 2),
    "sacks_cluster_b":  (22, 2, 2, 2),
    "shield_a":         (22, 4, 1, 2),
    "shield_b":         (23, 4, 1, 1),
    "trapdoor":         (0, 4, 2, 2),
}

DUNGEON_DOORS = {
    # 32x32 arched stone portals from doors_lever_chest_animation.png
    "arch_portcullis_closed": (0, 0, 2, 2),
    "arch_portcullis_half":   (2, 0, 2, 2),
    "arch_portcullis_open":   (8, 0, 2, 2),
    "arch_oak_closed":        (0, 2, 2, 2),
    "arch_oak_ajar":          (2, 2, 2, 2),
    "arch_oak_open":          (6, 2, 2, 2),
    "arch_tall_portcullis":   (0, 4, 2, 2),
    "arch_tall_open":         (8, 4, 2, 2),
    "arch_tall_oak_closed":   (0, 6, 2, 2),
    "arch_tall_oak_ajar":     (2, 6, 2, 2),
    "chest_anim_open":        (6, 8, 2, 2),
    "lever_left":             (0, 11, 1, 1),
    "lever_right":            (4, 11, 1, 1),
}


def get_dungeon_object(name, trim=True, scale=1.0):
    c, r, cw, rh = DUNGEON_OBJECTS[name]
    im = _crop16("dungeon/PNG/Objects.png", c, r, cw, rh, trim=trim)
    if scale != 1.0:
        im = im.resize((max(1, int(round(im.width * scale))),
                        max(1, int(round(im.height * scale)))), Image.NEAREST)
    return im


def get_dungeon_door(name, trim=False, scale=1.0):
    c, r, cw, rh = DUNGEON_DOORS[name]
    im = _crop16("dungeon/PNG/doors_lever_chest_animation.png", c, r, cw, rh, trim=trim)
    if scale != 1.0:
        im = im.resize((max(1, int(round(im.width * scale))),
                        max(1, int(round(im.height * scale)))), Image.NEAREST)
    return im


def get_dungeon_torch_frame(frame=0, big=False):
    im = _load("dungeon/PNG/fire_animation.png")
    x0, x1 = (32, 80) if big else (0, 32)
    f = frame % 6
    sub = im.crop((x0, f * 48, x1, (f + 1) * 48))
    return strip_halo(sub, 80)


def get_dungeon_brazier_frame(frame=0, big=True):
    im = _load("dungeon/PNG/fire_animation.png")
    x0, x1 = (80, 128) if big else (128, 176)
    f = frame % 6
    sub = im.crop((x0, f * 48, x1, (f + 1) * 48))
    return strip_halo(sub, 80)


def export_dungeon_fire_strips():
    """Export 6-frame horizontal strips (halo-stripped) for live QML animations in Kragdûr."""
    # Wall torch (medium): 24x32 per frame -> 144x32
    torch_strip = Image.new("RGBA", (24 * 6, 32), (0, 0, 0, 0))
    for f in range(6):
        fr = get_dungeon_torch_frame(f, big=True)
        # Medium torch sits centered around x=24, y=24 inside 48x48
        crop = fr.crop((12, 8, 36, 40))
        torch_strip.paste(crop, (f * 24, 0))
    torch_strip.save(os.path.join(ASSETS_OUT, "krag_dungeon_torch.png"))

    # Iron brazier (big): 32x36 per frame -> 192x36
    braz_strip = Image.new("RGBA", (32 * 6, 36), (0, 0, 0, 0))
    for f in range(6):
        fr = get_dungeon_brazier_frame(f, big=True)
        crop = fr.crop((8, 6, 40, 42))
        braz_strip.paste(crop, (f * 32, 0))
    braz_strip.save(os.path.join(ASSETS_OUT, "krag_dungeon_brazier.png"))

    # Small candle cluster from fire_animation2.png: 24x24 per frame -> 144x24
    c_im = _load("dungeon/PNG/fire_animation2.png")
    candle_strip = Image.new("RGBA", (24 * 6, 24), (0, 0, 0, 0))
    for f in range(6):
        sub = strip_halo(c_im.crop((0, f * 32, 32, (f + 1) * 32)), 80)
        crop = sub.crop((4, 2, 28, 26))
        candle_strip.paste(crop, (f * 24, 0))
    candle_strip.save(os.path.join(ASSETS_OUT, "krag_dungeon_candles.png"))

    # Pure flame-only strips (no iron bowl/torch wood — for bonfires, campfires & custom braziers!)
    def extract_pure_flame(frame_im, y_cut):
        arr = np.array(frame_im.convert("RGBA"))
        r = arr[..., 0].astype(np.int32)
        g = arr[..., 1].astype(np.int32)
        b = arr[..., 2].astype(np.int32)
        a = arr[..., 3]
        # Keep only warm fire/ember pixels (orange/gold/yellow: R dominant over B by >= 45, bright R >= 150)
        is_fire = (a > 80) & (r >= 150) & ((r - b) >= 45)
        out = np.zeros_like(arr)
        out[is_fire] = arr[is_fire]
        if y_cut is not None:
            out[y_cut:, :, 3] = 0
        return Image.fromarray(out, "RGBA")

    # Large bonfire/brazier flame (28x30 per frame -> 168x30) from big brazier
    flame_lg = Image.new("RGBA", (28 * 6, 30), (0, 0, 0, 0))
    for f in range(6):
        fr = extract_pure_flame(get_dungeon_brazier_frame(f, big=True), y_cut=34)
        crop = fr.crop((10, 4, 38, 34))
        flame_lg.paste(crop, (f * 28, 0))
    flame_lg.save(os.path.join(ASSETS_OUT, "craftpix_flame_lg.png"))

    # Medium/small campfire/brazier flame (20x24 per frame -> 120x24) from medium torch flame
    flame_sm = Image.new("RGBA", (20 * 6, 24), (0, 0, 0, 0))
    for f in range(6):
        fr = extract_pure_flame(get_dungeon_torch_frame(f, big=True), y_cut=29)
        crop = fr.crop((14, 5, 34, 29))
        flame_sm.paste(crop, (f * 20, 0))
    flame_sm.save(os.path.join(ASSETS_OUT, "craftpix_flame_sm.png"))

    print("Exported Kragdûr & Village animated dungeon fire strips.")


# =============================================================================
# 3. HAND-CRAFTED 16-BIT BIOME-MATCHED VILLAGE LATRINE (OUTHOUSE) SPRITES (26x34)
# =============================================================================
def build_latrine_sprite(style="wood"):
    """Create a crisp 3/4-view 16-bit village latrine (outhouse) with a carved crescent-moon door.

    Styles: "wood" (Widgetwick), "elven" (Imladris), "undercanopy" (UnderCanopy),
            "dusk" (Duskhollow), "krag" (Kragdûr).
    """
    from PIL import ImageDraw
    im = Image.new("RGBA", (26, 34), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")

    palettes = {
        "wood": dict(
            out=(34, 22, 16),
            wall_d=(104, 64, 38), wall_b=(138, 88, 52), wall_l=(168, 114, 70),
            door_d=(84, 50, 30), door_b=(116, 72, 42), door_l=(146, 94, 56),
            roof_d=(112, 46, 36), roof_b=(148, 64, 46), roof_l=(184, 88, 60),
            trim=(74, 44, 26), metal=(64, 70, 82), moon=(24, 16, 14),
        ),
        "elven": dict(
            out=(28, 34, 28),
            wall_d=(142, 134, 116), wall_b=(178, 170, 148), wall_l=(212, 206, 184),
            door_d=(92, 74, 52), door_b=(126, 102, 72), door_l=(158, 132, 96),
            roof_d=(38, 86, 52), roof_b=(58, 120, 68), roof_l=(92, 158, 88),
            trim=(108, 96, 74), metal=(188, 164, 92), moon=(20, 26, 22),
        ),
        "undercanopy": dict(
            out=(26, 22, 20),
            wall_d=(82, 62, 46), wall_b=(112, 86, 62), wall_l=(142, 112, 82),
            door_d=(68, 50, 36), door_b=(94, 70, 50), door_l=(122, 92, 66),
            roof_d=(128, 44, 42), roof_b=(168, 62, 54), roof_l=(206, 94, 74),
            trim=(58, 92, 48), metal=(148, 128, 84), moon=(22, 18, 16),
        ),
        "dusk": dict(
            out=(22, 24, 30),
            wall_d=(66, 52, 44), wall_b=(92, 72, 58), wall_l=(118, 94, 76),
            door_d=(54, 40, 34), door_b=(76, 58, 46), door_l=(100, 78, 62),
            roof_d=(52, 60, 74), roof_b=(74, 84, 100), roof_l=(102, 114, 132),
            trim=(44, 34, 30), metal=(92, 100, 114), moon=(18, 20, 26),
        ),
        "krag": dict(
            out=(22, 24, 32),
            wall_d=(72, 78, 90), wall_b=(100, 108, 122), wall_l=(132, 140, 154),
            door_d=(78, 50, 32), door_b=(108, 70, 44), door_l=(138, 94, 60),
            roof_d=(46, 54, 68), roof_b=(68, 78, 94), roof_l=(96, 108, 126),
            trim=(54, 60, 72), metal=(186, 154, 72), moon=(18, 14, 16),
        ),
    }
    p = palettes.get(style, palettes["wood"])
    o = p["out"] + (255,)

    # 1. Soft ground shadow
    d.ellipse([2, 27, 24, 33], fill=(14, 18, 18, 115))

    # 2. Main cabin walls (x: 4..21, y: 12..30)
    d.rectangle([4, 12, 21, 30], fill=p["wall_b"] + (255,), outline=o)
    # Stone ashlar or vertical timber plank seams
    if style == "krag":
        for yy in (16, 20, 24, 28):
            d.line([(5, yy), (20, yy)], fill=p["wall_d"] + (255,))
        d.line([(5, 13), (5, 29)], fill=p["wall_l"] + (255,))
        d.line([(20, 13), (20, 29)], fill=p["wall_d"] + (255,))
    else:
        for xx in (6, 8, 18, 20):
            d.line([(xx, 13), (xx, 29)], fill=p["wall_d"] + (255,))
        d.line([(5, 13), (5, 29)], fill=p["wall_l"] + (255,))
    # Base sill / stone step
    d.rectangle([3, 29, 22, 31], fill=p["trim"] + (255,), outline=o)
    d.line([(4, 29), (21, 29)], fill=p["wall_l"] + (255,))

    # 3. Recessed wooden door (x: 8..17, y: 15..29)
    d.rectangle([8, 15, 17, 29], fill=p["door_b"] + (255,), outline=o)
    for dx in (11, 14):
        d.line([(dx, 16), (dx, 28)], fill=p["door_d"] + (255,))
    d.line([(9, 16), (9, 28)], fill=p["door_l"] + (255,))
    # Iron hinges (left) + latch handle (right)
    d.rectangle([8, 18, 10, 19], fill=p["metal"] + (255,))
    d.rectangle([8, 25, 10, 26], fill=p["metal"] + (255,))
    d.rectangle([15, 22, 16, 23], fill=p["metal"] + (255,))
    # Classic carved crescent moon cutout!
    mcol = p["moon"] + (255,)
    for mx, my in [(12, 18), (13, 18), (11, 19), (11, 20), (12, 21), (13, 21)]:
        d.point((mx, my), fill=mcol)

    # 4. Pitched roof (slanted eaves y: 3..14)
    if style == "undercanopy":
        # Cozy spotted woodland mushroom-cap roof!
        d.pieslice([1, 2, 24, 18], 180, 360, fill=p["roof_b"] + (255,), outline=o)
        d.rectangle([1, 10, 24, 13], fill=p["roof_d"] + (255,), outline=o)
        d.arc([3, 3, 22, 16], 195, 330, fill=p["roof_l"] + (255,))
        for sx, sy in [(6, 7), (12, 5), (17, 8), (9, 9)]:
            d.rectangle([sx, sy, sx + 1, sy + 1], fill=(246, 238, 214, 255))
    else:
        d.polygon([(2, 13), (12, 3), (13, 3), (23, 13)], fill=p["roof_b"] + (255,), outline=o)
        # Lit left slope, shaded right slope, shingle courses
        d.polygon([(4, 12), (12, 4), (12, 12)], fill=p["roof_l"] + (255,))
        d.polygon([(13, 4), (21, 12), (13, 12)], fill=p["roof_d"] + (255,))
        for ry, hw in [(7, 4), (10, 7)]:
            d.line([(12 - hw, ry), (13 + hw, ry)], fill=o)
        # Eave fascia bar
        d.rectangle([2, 12, 23, 14], fill=p["trim"] + (255,), outline=o)
        d.line([(3, 12), (22, 12)], fill=p["roof_l"] + (255,))
        if style == "elven":
            for ix, iy in [(4, 11), (5, 12), (20, 11), (19, 12)]:
                d.point((ix, iy), fill=(96, 172, 88, 255))

    return im


if __name__ == "__main__":
    export_dungeon_fire_strips()
