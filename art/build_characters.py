"""Builds the villager, livestock (sheep & horses), wildlife, and work-action
spritesheets in the authentic Super Retro World pixel-art style.

- Villager walk sheets: 48x80 (3 cols x 4 rows of 16x20 frames)
- Villager work action sheets: 96x128 (3 cols x 4 rows of 32x32 frames),
  preserving each villager's exact head, hair, hat, face, and tunic colors
  while animating their signature profession tool.
- Sheep sheet (animal_sheep.png): 48x80 (3 cols x 4 rows of 16x20 frames)
  with 5-tone volumetric curly fleece puffs, sculpted dark snout & ears,
  specular eye highlights, and 3-frame walk/graze stride.
- Horse sheets (animal_horse_chestnut.png, animal_horse_dapple.png,
  animal_horse_black.png): 72x96 (3 cols x 4 rows of 24x24 frames) with
  5-tone anatomical musculature, arched neck, flowing mane & tail, blaze,
  saddle/blanket, and 4-leg animated stride.
"""
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'Characters')
FARM_DIR = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'Farm')
OUT_DIR = os.path.join(ROOT, 'app', 'assets')


def add_1px_outline(im, out_col=(36, 22, 26, 255)):
    """Adds a crisp 1px dark outline around all opaque pixels in an RGBA image."""
    px = im.load()
    w, h = im.size
    outlined = im.copy()
    opx = outlined.load()
    for yy in range(h):
        for xx in range(w):
            if px[xx, yy][3] == 0:
                for nx, ny in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                        opx[xx, yy] = out_col
                        break
    return outlined


def make_young_farmhand(src_name, remove_headband=False, tunic_base=(148, 122, 92), tunic_dark=(112, 88, 64)):
    """Creates a younger, slightly smaller farmhand sheet while preserving the
    exact hand-pixelled eyes, hands, outlines, and walk cycle."""
    sheet = Image.open(os.path.join(SRC_DIR, src_name)).convert('RGBA')
    arr = np.asarray(sheet).copy()

    if remove_headband:
        for y in range(arr.shape[0]):
            for x in range(arr.shape[1]):
                r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                if a > 0 and r > 150 and g < 80 and b < 80:
                    cx = x % 16
                    cy = y % 20
                    if cx >= 13 and cy in (6, 7, 8, 9, 10):
                        arr[y, x] = (0, 0, 0, 0)
                    elif r > 200:
                        arr[y, x] = (244, 184, 58, 255)
                    else:
                        arr[y, x] = (196, 126, 38, 255)

    for y in range(arr.shape[0]):
        cy = y % 20
        if 11 <= cy <= 17:
            for x in range(arr.shape[1]):
                r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                if a == 0:
                    continue
                if r < 55 and g < 45 and b < 55:
                    continue
                if r > 210 and g > 145 and b > 105:
                    continue
                lum = (r + g + b) / 3.0
                if lum > 135:
                    arr[y, x] = (*tunic_base, 255)
                else:
                    arr[y, x] = (*tunic_dark, 255)

    src_edited = Image.fromarray(arr)
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))

    for row in range(4):
        for col in range(3):
            ox, oy = col * 16, row * 20
            cell = src_edited.crop((ox, oy, ox + 16, oy + 20))
            new_cell = Image.new('RGBA', (16, 20), (0, 0, 0, 0))
            lower_part = cell.crop((0, 13, 16, 20))
            head_part = cell.crop((0, 0, 16, 13))
            new_cell.paste(lower_part, (0, 13))
            new_cell.alpha_composite(head_part, (0, 1))
            out.paste(new_cell, (ox, oy))

    return out


# ---------------------------------------------------------------------------
# Authentic 32x32 Action Sheet Builder (transplants villager's real head &
# recolors torso onto SuperRetroWorld_Farming 32x32 tool animations)
# ---------------------------------------------------------------------------
HEAD_OFFSETS_HOE = {
    0: [(8, 4), (8, 5), (8, 5)],
    1: [(7, 4), (6, 5), (6, 5)],
    2: [(9, 4), (9, 5), (9, 5)],
    3: [(8, 4), (8, 5), (8, 5)],
}
HEAD_OFFSETS_SHOVEL = {
    0: [(8, 5), (8, 5), (8, 4)],
    1: [(6, 5), (6, 5), (7, 4)],
    2: [(9, 5), (9, 5), (9, 4)],
    3: [(8, 5), (8, 5), (8, 4)],
}
HEAD_OFFSETS_WATER = {
    0: [(8, 2), (8, 2), (8, 2)],
    1: [(14, 5), (14, 5), (14, 5)],
    2: [(1, 5), (1, 5), (1, 5)],
    3: [(8, 7), (8, 7), (8, 7)],
}


def _is_srw_skin_px(r, g, b):
    return (r > 185 and 115 < g < 225 and 80 < b < 195 and (r - b) > 35 and (r - g) < 80)


def _recolor_skin_px(r, g, b, target_rgb):
    import colorsys
    _, _, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    th, ts, tv = colorsys.rgb_to_hsv(target_rgb[0] / 255.0, target_rgb[1] / 255.0, target_rgb[2] / 255.0)
    new_v = max(0.22, min(0.98, tv * (0.54 + 0.70 * v)))
    new_s = max(0.0, min(1.0, ts * (1.06 - 0.16 * v)))
    nr, ng, nb = colorsys.hsv_to_rgb(th, new_s, new_v)
    return int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), 255


def make_transplanted_action_sheet(
    base_farm_png, char_img, offsets_map,
    tunic_base=(164, 118, 78), tunic_dark=(96, 72, 58),
    tool_modifier=None, skin_rgb=None
):
    """Builds a 96x128 (3x4 of 32x32) action sheet from an authentic SRW
    32x32 farm tool animation, transplanting the villager's actual head from
    char_img (48x80) and recoloring the torso (and optional skin_rgb on hands/arms)
    while keeping tool blades, handles, water/smoke, hands, and outlines crisp."""
    base_sheet = Image.open(os.path.join(FARM_DIR, base_farm_png)).convert('RGBA')
    walk01 = Image.open(os.path.join(FARM_DIR, 'farm_walk_01_16x20.png')).convert('RGBA')
    arr = np.asarray(base_sheet).copy()
    w01_arr = np.asarray(walk01)

    # 1. Recolor shirt/overalls (and hands/arms skin if skin_rgb is given) across all frames
    for y in range(arr.shape[0]):
        for x in range(arr.shape[1]):
            r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
            if a == 0:
                continue
            rgb = (r, g, b)
            if rgb in ((231, 70, 42), (210, 65, 41), (170, 56, 56), (169, 59, 59)):
                arr[y, x] = (*tunic_base, 255)
            elif rgb in ((54, 120, 169), (57, 120, 168)):
                arr[y, x] = (*tunic_dark, 255)
            elif skin_rgb is not None and _is_srw_skin_px(r, g, b):
                arr[y, x] = _recolor_skin_px(r, g, b, skin_rgb)

    out_im = Image.new('RGBA', (96, 128), (0, 0, 0, 0))

    for row in range(4):
        # Extract villager's actual idle head (col=1, y=0..13) and walk01's reference head
        v_head = char_img.crop((16, row * 20, 32, row * 20 + 14))
        w_head_cell = w01_arr[row * 20:row * 20 + 13, 16:32]

        for col in range(3):
            ox, oy = col * 32, row * 32
            cell = arr[oy:oy + 32, ox:ox + 32].copy()
            dx, dy = offsets_map[row][col]

            # Save foreground tool pixels (steel blade, wooden shaft, watering can, water drops)
            tool_layer = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
            tpx = tool_layer.load()

            for ty in range(32):
                for tx in range(32):
                    cr, cg, cb, ca = (int(v) for v in cell[ty, tx])
                    if ca == 0:
                        continue
                    is_steel = (cb >= cr + 6 and cr >= 130) or (cr, cg, cb) in ((206, 217, 234), (139, 155, 180))
                    is_water = (cb > 195 and cg > 185)
                    is_can = (cg > cr + 15 and cg > cb + 10)
                    # In row 3 (facing up) of hoe/axe swings, tool shaft is raised above head at tx <= 12
                    is_raised_shaft = ('hoe' in base_farm_png and row == 3 and ty < dy + 6 and tx <= 12)
                    if is_steel or is_water or is_can or is_raised_shaft:
                        if dy <= ty < dy + 13 and dx <= tx < dx + 16:
                            tpx[tx, ty] = (cr, cg, cb, ca)
                    elif ty < dy + 13:
                        # Cleanly clear all old head/hair/outline pixels above the shoulders
                        cell[ty, tx] = (0, 0, 0, 0)

            cell_im = Image.fromarray(cell)
            cell_im.alpha_composite(v_head, (dx, dy))
            cell_im.alpha_composite(tool_layer, (0, 0))

            if tool_modifier is not None:
                cell_im = tool_modifier(cell_im, row, col)

            out_im.alpha_composite(cell_im, (ox, oy))

    return out_im


def mod_woodcutter_axe(cell_im, row, col):
    """Broadens the tool head into a gleaming double-bevel woodcutter's axe."""
    arr = np.asarray(cell_im).copy()
    steel_pts = [
        (x, y) for y in range(32) for x in range(32)
        if arr[y, x, 3] > 0 and (int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2])) == (206, 217, 234)
    ]
    for sx, sy in steel_pts:
        arr[sy, sx] = (238, 244, 252, 255)
        for dx, dy in ((-1, 0), (1, 0), (0, 1)):
            nx, ny = sx + dx, sy + dy
            if 0 <= nx < 32 and 0 <= ny < 32:
                if arr[ny, nx, 3] == 0 or tuple(int(v) for v in arr[ny, nx, :3]) == (0, 0, 0):
                    arr[ny, nx] = (158, 174, 198, 255)
                    for odx, ody in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        onx, ony = nx + odx, ny + ody
                        if 0 <= onx < 32 and 0 <= ony < 32 and arr[ony, onx, 3] == 0:
                            arr[ony, onx] = (24, 20, 24, 255)
    return Image.fromarray(arr)


def mod_blacksmith_hammer(cell_im, row, col):
    """Turns the swung tool into a heavy iron blacksmith's cross-peen hammer,
    with glowing orange-gold ember sparks on impact (col == 2)."""
    arr = np.asarray(cell_im).copy()
    steel_pts = [
        (x, y) for y in range(32) for x in range(32)
        if arr[y, x, 3] > 0 and (int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2])) in ((206, 217, 234), (139, 155, 180))
    ]
    for sx, sy in steel_pts:
        arr[sy, sx] = (118, 126, 142, 255)
        for dx, dy in ((-1, 0), (1, 0), (0, -1)):
            nx, ny = sx + dx, sy + dy
            if 0 <= nx < 32 and 0 <= ny < 32 and arr[ny, nx, 3] == 0:
                arr[ny, nx] = (164, 172, 188, 255)
                for odx, ody in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    onx, ony = nx + odx, ny + ody
                    if 0 <= onx < 32 and 0 <= ony < 32 and arr[ony, onx, 3] == 0:
                        arr[ony, onx] = (28, 22, 26, 255)
    if col == 2 and steel_pts:
        cx = sum(p[0] for p in steel_pts) // len(steel_pts)
        cy = sum(p[1] for p in steel_pts) // len(steel_pts)
        for ox, oy, sc in ((-2, -2, (255, 214, 84, 255)), (2, -3, (255, 142, 42, 255)), (0, -1, (255, 248, 196, 255))):
            if 0 <= cx + ox < 32 and 0 <= cy + oy < 32:
                arr[cy + oy, cx + ox] = sc
    return Image.fromarray(arr)


def mod_carpenter_mallet(cell_im, row, col):
    """Recolors the tool head into a heavy oak carpenter's mallet / saw blade
    with golden wood-shaving flecks on the downstroke."""
    arr = np.asarray(cell_im).copy()
    steel_pts = [
        (x, y) for y in range(32) for x in range(32)
        if arr[y, x, 3] > 0 and (int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2])) in ((206, 217, 234), (139, 155, 180))
    ]
    for sx, sy in steel_pts:
        arr[sy, sx] = (212, 152, 86, 255)
        for dx, dy in ((-1, 0), (0, -1)):
            nx, ny = sx + dx, sy + dy
            if 0 <= nx < 32 and 0 <= ny < 32 and arr[ny, nx, 3] == 0:
                arr[ny, nx] = (238, 186, 114, 255)
                for odx, ody in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    onx, ony = nx + odx, ny + ody
                    if 0 <= onx < 32 and 0 <= ony < 32 and arr[ony, onx, 3] == 0:
                        arr[ony, onx] = (38, 22, 24, 255)
    if col == 2 and steel_pts:
        cx = sum(p[0] for p in steel_pts) // len(steel_pts)
        cy = sum(p[1] for p in steel_pts) // len(steel_pts)
        if 0 <= cx + 2 < 32 and 0 <= cy - 2 < 32:
            arr[cy - 2, cx + 2] = (248, 214, 132, 255)
    return Image.fromarray(arr)


def mod_baker_peel(cell_im, row, col):
    """Transforms the shovel head into an oak baker's bread peel carrying a
    warm golden-crusted sourdough loaf."""
    arr = np.asarray(cell_im).copy()
    steel_pts = [
        (x, y) for y in range(32) for x in range(32)
        if arr[y, x, 3] > 0 and (int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2])) in ((206, 217, 234), (139, 155, 180))
    ]
    for sx, sy in steel_pts:
        arr[sy, sx] = (218, 154, 74, 255)
    if steel_pts:
        cx = sum(p[0] for p in steel_pts) // len(steel_pts)
        cy = sum(p[1] for p in steel_pts) // len(steel_pts)
        if 1 <= cx < 30 and 2 <= cy < 30:
            arr[cy - 1, cx] = (246, 202, 118, 255)
            arr[cy, cx] = (224, 158, 72, 255)
    return Image.fromarray(arr)


def mod_beekeeper_smoker(cell_im, row, col):
    """Transforms the green watering can into a brass beekeeper's smoker and
    turns the blue water spray into gentle, calming white-grey smoke puffs."""
    arr = np.asarray(cell_im).copy()
    for y in range(32):
        for x in range(32):
            r, g, b, a = (int(v) for v in arr[y, x])
            if a == 0:
                continue
            # Green watering can -> warm burnished brass smoker
            if g > r + 12 and g > b + 8:
                arr[y, x] = (218, 168, 68, 255) if g > 110 else (158, 112, 42, 255)
            # Cyan water spray -> soft white smoke puffs (ignore warm cream clothing/veil where r ~= b)
            elif b > r + 14 and b > 200 and g > 185:
                arr[y, x] = (242, 244, 248, 220) if b > 235 else (206, 212, 222, 185)
    return Image.fromarray(arr)


def make_custom_station_sheet(src_name, tool_kind):
    """Builds a 96x128 (3 cols x 4 rows of 32x32) action sheet directly from
    the villager's authentic 16x20 sprite with an articulated 3-frame tool:
      - 'fish': Gunnar's bamboo fishing rod
      - 'lute': Soren's wooden bard lute with floating music notes
      - 'pottery': Rowan shaping a spinning terracotta vessel
      - 'loom': Freya passing a colorful yarn shuttle
      - 'herbs': Arnheid grinding herbs in a stone mortar & pestle
      - 'cobble': Henrik tapping a leather boot on an iron cobbler's last
    """
    src = src_name.convert('RGBA') if isinstance(src_name, Image.Image) else Image.open(os.path.join(SRC_DIR, src_name)).convert('RGBA')
    out = Image.new('RGBA', (96, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    OUT = (36, 22, 20, 255)

    for row in range(4):
        for col in range(3):
            ox, oy = col * 32, row * 32
            # Subtle rhythmic work motion using walk arm frames on col 0 & 2
            src_col = 1 if col == 0 else (0 if col == 1 else 2)
            cell = src.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20))
            bob = 1 if col == 1 else 0
            bx, by = ox + 8, oy + 6 + bob
            out.alpha_composite(cell, (bx, by))

            shift = 0 if col == 0 else (1 if col == 1 else -1)

            if tool_kind == 'fish':
                ROD_DARK = (156, 104, 52, 255)
                ROD_LIT = (218, 168, 92, 255)
                dip = 0 if col == 0 else (2 if col == 1 else -2)
                if row == 0:
                    hx, hy = bx + 11, by + 13
                    tx, ty = bx + 14, by + 23 + max(0, dip)
                    d.line([(hx, hy - 1), (tx, ty - 1)], fill=OUT)
                    d.line([(hx, hy + 1), (tx, ty + 1)], fill=OUT)
                    d.line([(hx, hy), (tx, ty)], fill=ROD_LIT)
                    d.point((hx + 1, hy + 3), fill=ROD_DARK)
                elif row == 1:
                    hx, hy = bx + 3, by + 13
                    tx, ty = ox + 1, by + 7 + dip
                    d.line([(hx, hy - 1), (tx, ty - 1)], fill=OUT)
                    d.line([(hx, hy + 1), (tx, ty + 1)], fill=OUT)
                    d.line([(hx, hy), (tx, ty)], fill=ROD_LIT)
                elif row == 2:
                    hx, hy = bx + 12, by + 13
                    tx, ty = ox + 30, by + 7 + dip
                    d.line([(hx, hy - 1), (tx, ty - 1)], fill=OUT)
                    d.line([(hx, hy + 1), (tx, ty + 1)], fill=OUT)
                    d.line([(hx, hy), (tx, ty)], fill=ROD_LIT)
                else:
                    hx, hy = bx + 12, by + 11
                    tx, ty = bx + 15, oy + 2 + max(0, dip)
                    d.line([(hx - 1, hy), (tx - 1, ty)], fill=OUT)
                    d.line([(hx + 1, hy), (tx + 1, ty)], fill=OUT)
                    d.line([(hx, hy), (tx, ty)], fill=ROD_LIT)

            elif tool_kind == 'lute':
                # Carved amber-wood lute body + fretboard held across torso
                if row != 3:
                    lx = bx + (3 if row == 1 else (7 if row == 2 else 5))
                    ly = by + 12
                    d.ellipse([lx - 1, ly - 1, lx + 6, ly + 5], fill=OUT)
                    d.ellipse([lx, ly, lx + 5, ly + 4], fill=(198, 126, 58, 255))
                    d.point((lx + 2, ly + 2), fill=(62, 34, 24, 255))
                    d.point((lx + 1, ly + 1), fill=(238, 182, 104, 255))
                    # Neck of lute
                    nx = lx - 3 if row == 1 else lx + 7
                    d.line([(lx + 2, ly + 1), (nx, ly - 2 + shift)], fill=OUT, width=3)
                    d.line([(lx + 2, ly + 1), (nx, ly - 2 + shift)], fill=(224, 168, 92, 255), width=1)
                # Floating golden musical note glint on col 1 & 2
                if col in (1, 2):
                    mx = bx + (15 if col == 1 else -3)
                    my = by + 2 - col
                    d.rectangle([mx, my, mx + 2, my + 2], fill=(255, 224, 98, 255))
                    d.line([(mx + 2, my), (mx + 2, my - 3)], fill=(255, 224, 98, 255))

            elif tool_kind == 'pottery':
                # Spinning terracotta clay amphora between hands
                px_c = bx + (1 if row == 1 else (11 if row == 2 else 6))
                py_c = by + (14 if row == 0 else 12)
                if row != 3:
                    d.ellipse([px_c - 1, py_c, px_c + 5, py_c + 6], fill=OUT)
                    d.ellipse([px_c, py_c + 1, px_c + 4, py_c + 5], fill=(198, 108, 68, 255))
                    d.line([(px_c + 1, py_c), (px_c + 3, py_c)], fill=(232, 152, 104, 255))
                    d.point((px_c + 1 + max(0, shift), py_c + 2), fill=(248, 192, 148, 255))

            elif tool_kind == 'loom':
                # Wooden weaving shuttle with trailing indigo & crimson yarn
                sx_c = bx + (1 if row == 1 else (11 if row == 2 else 6 + shift))
                sy_c = by + 13
                if row != 3:
                    d.rectangle([sx_c - 1, sy_c - 1, sx_c + 5, sy_c + 3], fill=OUT)
                    d.rectangle([sx_c, sy_c, sx_c + 4, sy_c + 2], fill=(214, 156, 86, 255))
                    yarn_c = (84, 118, 214, 255) if col % 2 == 0 else (214, 72, 96, 255)
                    d.line([(sx_c + 1, sy_c + 1), (sx_c + 3, sy_c + 1)], fill=yarn_c)

            elif tool_kind == 'herbs':
                # Carved stone mortar bowl & moving pestle with green herb sprig
                mx_c = bx + (1 if row == 1 else (11 if row == 2 else 6))
                my_c = by + 13
                if row != 3:
                    d.ellipse([mx_c - 1, my_c, mx_c + 5, my_c + 5], fill=OUT)
                    d.ellipse([mx_c, my_c + 1, mx_c + 4, my_c + 4], fill=(142, 140, 152, 255))
                    d.point((mx_c + 2, my_c + 1), fill=(88, 178, 78, 255))
                    d.line([(mx_c + 2 + shift, my_c - 2), (mx_c + 2, my_c + 1)], fill=(212, 198, 176, 255))

            elif tool_kind == 'cobble':
                # Leather boot on iron last + small tack hammer tapping down
                cx_c = bx + (0 if row == 1 else (11 if row == 2 else 6))
                cy_c = by + 13
                if row != 3:
                    d.rectangle([cx_c, cy_c + 1, cx_c + 4, cy_c + 4], fill=OUT)
                    d.rectangle([cx_c + 1, cy_c + 2, cx_c + 3, cy_c + 3], fill=(158, 92, 52, 255))
                    hy_off = -2 if col == 0 else (0 if col == 1 else -1)
                    d.line([(cx_c + 2, cy_c + hy_off), (cx_c + 4, cy_c + hy_off)], fill=(192, 202, 218, 255))

            elif tool_kind == 'lamp_pole':
                # Articulated oak-and-brass lamplighter pole with glowing flame & warm halo
                POLE_DARK = (118, 76, 42, 255)
                POLE_LIT = (182, 126, 72, 255)
                BRASS = (232, 188, 86, 255)
                FLAME_CORE = (255, 252, 214, 255)
                FLAME_MID = (255, 204, 78, 255)
                FLAME_HALO = (255, 168, 54, 145)
                lift = 0 if col == 0 else (-2 if col == 1 else -1)
                if row == 0:
                    hx, hy = bx + 12, by + 12
                    tx, ty = bx + 15, by + 2 + lift
                elif row == 1:
                    hx, hy = bx + 3, by + 12
                    tx, ty = bx - 3, by + 2 + lift
                elif row == 2:
                    hx, hy = bx + 12, by + 12
                    tx, ty = bx + 18, by + 2 + lift
                else:
                    hx, hy = bx + 12, by + 11
                    tx, ty = bx + 15, by + 1 + lift
                d.line([(hx - 1, hy), (tx - 1, ty)], fill=OUT)
                d.line([(hx + 1, hy), (tx + 1, ty)], fill=OUT)
                d.line([(hx, hy), (tx, ty)], fill=POLE_LIT)
                d.point((hx, hy - 2), fill=POLE_DARK)
                # Glowing brass tip & animated flame halo
                d.ellipse([tx - 3, ty - 4, tx + 3, ty + 2], fill=FLAME_HALO)
                d.rectangle([tx - 1, ty, tx + 1, ty + 1], fill=BRASS)
                d.rectangle([tx - 1, ty - 2, tx + 1, ty - 1], fill=FLAME_MID)
                d.point((tx, ty - 2), fill=FLAME_CORE)
                if col == 1:
                    d.point((tx, ty - 4), fill=FLAME_MID)

            elif tool_kind == 'bow':
                # Carved recurve ash bow + taut string + feathered arrow (col 0=nock, 1=full draw, 2=release)
                BOW_D = (124, 76, 38, 255)
                BOW_L = (216, 158, 86, 255)
                STR_C = (238, 232, 214, 255)
                ARROW = (232, 198, 124, 255)
                FLETCH = (224, 62, 54, 255)
                if row == 2:  # Facing Right (primary archery range shooting direction!)
                    ax = bx + 13
                    ay = by + 11
                    d.arc([ax - 4, ay - 6, ax + 4, ay + 6], 270, 90, fill=OUT, width=3)
                    d.arc([ax - 3, ay - 5, ax + 3, ay + 5], 270, 90, fill=BOW_L, width=1)
                    pull = 0 if col == 0 else (-3 if col == 1 else 0)
                    d.line([(ax, ay - 5), (ax + pull, ay), (ax, ay + 5)], fill=STR_C)
                    if col in (0, 1):
                        d.line([(ax + pull, ay), (ax + 6 + pull, ay)], fill=ARROW)
                        d.point((ax + pull, ay - 1), fill=FLETCH)
                        d.point((ax + 6 + pull, ay), fill=(210, 224, 240, 255))
                elif row == 1:  # Facing Left
                    ax = bx + 2
                    ay = by + 11
                    d.arc([ax - 4, ay - 6, ax + 4, ay + 6], 90, 270, fill=OUT, width=3)
                    d.arc([ax - 3, ay - 5, ax + 3, ay + 5], 90, 270, fill=BOW_L, width=1)
                    pull = 0 if col == 0 else (3 if col == 1 else 0)
                    d.line([(ax, ay - 5), (ax + pull, ay), (ax, ay + 5)], fill=STR_C)
                    if col in (0, 1):
                        d.line([(ax + pull, ay), (ax - 6 + pull, ay)], fill=ARROW)
                        d.point((ax + pull, ay - 1), fill=FLETCH)
                elif row == 0:  # Facing Down
                    ax = bx + 12
                    ay = by + 12
                    d.arc([ax - 3, ay - 4, ax + 3, ay + 4], 270, 90, fill=BOW_L, width=2)
                    d.line([(ax, ay - 4), (ax, ay + 4)], fill=STR_C)
                else:  # Facing Up
                    ax = bx + 12
                    ay = by + 10
                    d.arc([ax - 3, ay - 4, ax + 3, ay + 4], 270, 90, fill=BOW_D, width=2)
                    d.line([(ax, ay - 4), (ax, ay + 4)], fill=STR_C)

    return out


# ---------------------------------------------------------------------------
# Volumetric 16x20 Sheep Spritesheet (48x80: 3 cols x 4 rows)
# ---------------------------------------------------------------------------
def make_sheep_sheet():
    """Creates a lush, volumetric 48x80 (3 cols x 4 rows of 16x20) pixel-art
    sheep spritesheet matching the Super Retro World character/animal style."""
    sheet = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    OUT = (36, 22, 26, 255)
    WOOL_HI = (255, 253, 244, 255)
    WOOL_L = (246, 239, 222, 255)
    WOOL_M = (228, 216, 192, 255)
    WOOL_D = (198, 182, 158, 255)
    WOOL_SH = (164, 148, 130, 255)
    FACE_D = (54, 42, 42, 255)
    FACE_M = (82, 66, 64, 255)
    FACE_HI = (116, 94, 88, 255)
    EAR_PK = (184, 124, 122, 255)
    EYE_W = (252, 248, 240, 255)
    EYE_P = (22, 16, 18, 255)
    LEG_L = (86, 68, 62, 255)
    HOOF = (44, 32, 32, 255)

    def draw_sheep(frame, direction):
        im = Image.new('RGBA', (16, 20), (0, 0, 0, 0))
        px = im.load()
        step = -1 if frame == 1 else (1 if frame == 2 else 0)
        bob = -1 if frame in (1, 2) else 0

        def p(x, y, c):
            yy = y + bob
            if 0 <= x < 16 and 0 <= yy < 20:
                px[x, yy] = c

        def disc(cx, cy, r, c):
            for yy in range(int(cy - r - 1), int(cy + r + 2)):
                for xx in range(int(cx - r - 1), int(cx + r + 2)):
                    if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r + 0.35:
                        p(xx, yy, c)

        if direction in (1, 2):  # Side profile (Left=1, Right=2)
            flip = (direction == 2)

            def sp(x, y, c):
                p(15 - x if flip else x, y, c)

            def sdisc(cx, cy, r, c):
                disc(15 - cx if flip else cx, cy, r, c)

            # 1. Far legs (darker, shifted opposite to near legs)
            for lx, s_off in ((6, -step), (11, step)):
                sp(lx + s_off, 14, FACE_D)
                sp(lx + s_off, 15, FACE_D)
                sp(lx + s_off, 16, HOOF)

            # 2. Sculpted multi-lobe wool body (cloud-like puffs instead of flat box)
            sdisc(6, 11, 3.2, WOOL_M)
            sdisc(9, 10, 3.4, WOOL_M)
            sdisc(11, 11, 2.8, WOOL_M)
            # Sunlit top fleece puffs
            sdisc(6, 9, 2.3, WOOL_L)
            sdisc(9, 9, 2.5, WOOL_L)
            sdisc(11, 10, 2.0, WOOL_L)
            for hx, hy in ((5, 7), (6, 7), (8, 7), (9, 7), (10, 7), (7, 8), (9, 8)):
                sp(hx, hy, WOOL_HI)
            # Lower belly & rump shadow
            for sx in range(5, 13):
                sp(sx, 13, WOOL_D)
            for sx in range(6, 12):
                sp(sx, 14, WOOL_SH)
            # Interior wool curl creases (gives real 3D fleece texture!)
            for cx_, cy_, cc in ((7, 10, WOOL_D), (8, 11, WOOL_D), (10, 10, WOOL_D),
                                 (6, 12, WOOL_SH), (9, 12, WOOL_SH), (11, 12, WOOL_D)):
                sp(cx_, cy_, cc)

            # Fluffy rounded tail puff on rump
            sdisc(13.2, 10.5, 1.5, WOOL_L)
            sp(13, 10, WOOL_HI)
            sp(13, 12, WOOL_D)

            # 3. Near legs (2px thick upper leg tapering to cloven hoof)
            for lx, s_off in ((5, step), (10, -step)):
                sp(lx + s_off, 14, LEG_L)
                sp(lx + s_off, 15, LEG_L)
                sp(lx + s_off, 16, HOOF)
                sp(lx + s_off, 17, HOOF)

            # 4. Sculpted head, tapered muzzle, glossy eye & floppy ear
            # Dark head & snout projecting left
            for yy in range(8, 12):
                for xx in range(2, 6):
                    sp(xx, yy, FACE_M if yy <= 9 else FACE_D)
            sp(1, 10, FACE_M); sp(1, 11, FACE_D)  # tapered snout tip
            sp(2, 9, FACE_HI); sp(1, 9, FACE_HI)  # sunlit nasal bridge
            # Expressive 2px eye with white highlight
            sp(3, 9, EYE_W); sp(3, 10, EYE_P)
            # Floppy ear with soft pink inner crease
            sp(5, 9, FACE_D); sp(6, 9, FACE_D); sp(5, 10, EAR_PK)
            # Fluffy wool forelock crown on top of head
            for wx in (2, 3, 4, 5):
                sp(wx, 7, WOOL_HI)
                sp(wx, 8, WOOL_L)
            sp(4, 6, WOOL_HI); sp(3, 6, WOOL_HI)

        elif direction == 0:  # Facing Down (Front 3/4 view)
            # Fluffy wool body barrel behind shoulders
            disc(7.5, 10.5, 4.4, WOOL_M)
            disc(7.5, 9.2, 3.8, WOOL_L)
            for hx in range(5, 11):
                p(hx, 6, WOOL_HI)
                p(hx, 7, WOOL_L)
            # Scalloped side wool puffs & chest ruff
            for yy in range(8, 13):
                p(3, yy, WOOL_L if yy < 11 else WOOL_D)
                p(12, yy, WOOL_M if yy < 11 else WOOL_SH)
            for xx in range(4, 12):
                p(xx, 13, WOOL_D)
                p(xx, 14, WOOL_SH)
            # Interior curl texture
            p(4, 10, WOOL_D); p(11, 10, WOOL_D); p(6, 13, WOOL_SH); p(9, 13, WOOL_SH)

            # 4 Front/Back legs with walk cadence
            l_step = 1 if step > 0 else 0
            r_step = 1 if step < 0 else 0
            for lx, dy_l in ((5, l_step), (6, l_step), (9, r_step), (10, r_step)):
                c_leg = LEG_L if lx in (5, 9) else FACE_D
                p(lx, 15, c_leg)
                p(lx, 16 + dy_l, HOOF)

            # Front sculpted face & tapered muzzle
            for yy in range(8, 12):
                for xx in range(5, 11):
                    p(xx, yy, FACE_M if yy <= 9 else FACE_D)
            for xx in range(6, 10):
                p(xx, 12, FACE_D)
            p(7, 10, FACE_HI); p(8, 10, FACE_HI)  # snout bridge highlight
            # Glossy eyes with white glint
            p(5, 9, EYE_W); p(5, 10, EYE_P)
            p(10, 9, EYE_W); p(10, 10, EYE_P)
            # Cute floppy ears sticking out horizontally
            p(3, 8, FACE_D); p(4, 8, FACE_D); p(4, 9, EAR_PK)
            p(11, 8, FACE_D); p(12, 8, FACE_D); p(11, 9, EAR_PK)
            # Puffy wool crown over forehead
            for xx in range(5, 11):
                p(xx, 7, WOOL_HI)
            for xx in range(6, 10):
                p(xx, 8, WOOL_L)

        else:  # Facing Up (Rear 3/4 view)
            # Dark ear tips & top of head peeking over wool back
            p(3, 7, FACE_D); p(4, 7, FACE_M)
            p(11, 7, FACE_M); p(12, 7, FACE_D)
            for xx in range(6, 10):
                p(xx, 5, WOOL_HI)
            # Lush rounded fleece back
            disc(7.5, 10.2, 4.5, WOOL_M)
            disc(7.5, 8.8, 3.8, WOOL_L)
            for xx in range(5, 11):
                p(xx, 6, WOOL_HI)
                p(xx, 7, WOOL_HI)
            for xx in range(4, 12):
                p(xx, 13, WOOL_D)
                p(xx, 14, WOOL_SH)
            # Curl shading on back fleece
            for cx_, cy_ in ((5, 9), (10, 9), (6, 11), (9, 11), (4, 12), (11, 12)):
                p(cx_, cy_, WOOL_D)
            # Fluffy tail puff on rear center
            for xx in range(6, 10):
                p(xx, 11, WOOL_HI)
                p(xx, 12, WOOL_L)
                p(xx, 13, WOOL_D)
            # Hind legs with stride
            l_step = 1 if step > 0 else 0
            r_step = 1 if step < 0 else 0
            for lx, dy_l in ((5, l_step), (6, l_step), (9, r_step), (10, r_step)):
                c_leg = LEG_L if lx in (5, 9) else FACE_D
                p(lx, 15, c_leg)
                p(lx, 16 + dy_l, HOOF)

        return add_1px_outline(im, OUT)

    for d_idx in range(4):
        for f_idx in range(3):
            sheet.alpha_composite(draw_sheep(f_idx, d_idx), (f_idx * 16, d_idx * 20))
    return sheet


# ---------------------------------------------------------------------------
# Volumetric 24x24 Horse Spritesheet (72x96: 3 cols x 4 rows)
# ---------------------------------------------------------------------------
def draw_single_horse_frame(frame, direction, coat_ramp, mane_ramp, saddle_col=None, blaze=True):
    """Draws a single 24x24 pixel-art horse frame with 5-tone musculature,
    arched neck, flowing mane & tail, expressive eye, and 4-leg stride."""
    im = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    px = im.load()
    OUT = (34, 20, 24, 255)
    C_HI, C_L, C_M, C_D, C_SH = [(*c, 255) for c in coat_ramp]
    M_HI, M_M, M_D = [(*c, 255) for c in mane_ramp]
    HOOF = (38, 30, 32, 255)
    BLAZE = (248, 244, 232, 255)
    EYE_W = (252, 248, 240, 255)
    EYE_P = (20, 14, 16, 255)

    step = -1 if frame == 1 else (1 if frame == 2 else 0)
    bob = -1 if frame in (1, 2) else 0

    def p(x, y, c):
        yy = y + bob
        if 0 <= x < 24 and 0 <= yy < 24:
            px[x, yy] = c

    if direction in (1, 2):  # Side profile (Left=1, Right=2)
        # Base drawing faces RIGHT; mirror if direction == 1 (Left)
        flip = (direction == 1)

        def hp(x, y, c):
            p(23 - x if flip else x, y, c)

        # 1. Far legs (shaded darker for depth separation)
        for lx, s_off in ((7, -step), (15, step)):
            for ly in range(15, 20):
                hp(lx + s_off, ly, C_SH)
            hp(lx + s_off, 20, HOOF)

        # 2. Flowing multi-tone tail (swishes with stride)
        t_swish = 1 if frame == 2 else 0
        for tx, ty, tc in (
            (4, 10, M_HI), (3, 10, M_M), (3, 11, M_HI), (2, 11, M_M),
            (2, 12, M_M), (3, 12, M_D), (2 - t_swish, 13, M_M), (3 - t_swish, 13, M_D),
            (2 - t_swish, 14, M_D), (3 - t_swish, 15, M_D)
        ):
            hp(tx, ty, tc)

        # 3. Sculpted muscular hindquarters, barrel & chest (x=5..16, y=9..14)
        for yy in range(10, 15):
            for xx in range(5, 17):
                if (xx == 5 and yy == 10) or (xx == 16 and yy == 14):
                    continue
                col = C_L if yy == 10 else (C_M if yy <= 12 else (C_D if yy == 13 else C_SH))
                hp(xx, yy, col)
        # Rounded croup (rump) & shoulder highlights
        for xx in (6, 7, 8):
            hp(xx, 9, C_HI)
            hp(xx, 10, C_HI)
        for xx in (13, 14, 15):
            hp(xx, 10, C_L)
            hp(xx, 11, C_L)
        hp(16, 11, C_L); hp(16, 12, C_M); hp(16, 13, C_D)

        # Optional contoured saddle & blanket
        if saddle_col:
            S_B = (*saddle_col, 255)
            S_HI = tuple(min(255, int(v * 1.22)) for v in saddle_col) + (255,)
            S_D = tuple(max(0, int(v * 0.72)) for v in saddle_col) + (255,)
            for xx in range(9, 14):
                hp(xx, 9, S_HI)
                hp(xx, 10, S_B)
                hp(xx, 11, S_D)
            hp(11, 12, (86, 54, 34, 255))  # girth strap
            hp(11, 13, (214, 184, 96, 255))  # brass stirrup

        # 4. Proud arched neck & sculpted equine head (x=14..21, y=3..10)
        neck_pixels = [
            (14, 9, C_L), (15, 9, C_M), (16, 9, C_M), (17, 9, C_D),
            (14, 8, C_L), (15, 8, C_L), (16, 8, C_M), (17, 8, C_D),
            (15, 7, C_HI), (16, 7, C_L), (17, 7, C_M),
            (15, 6, C_HI), (16, 6, C_L), (17, 6, C_M),
        ]
        for nx, ny, nc in neck_pixels:
            hp(nx, ny, nc)

        # Head, forehead, tapered muzzle & jawline
        head_pixels = [
            (16, 4, C_HI), (17, 4, C_L), (18, 4, C_L),
            (16, 5, C_L), (17, 5, C_M), (18, 5, C_L), (19, 5, C_HI),
            (17, 6, C_D), (18, 6, C_M), (19, 6, C_L), (20, 6, C_L),
            (19, 7, C_D), (20, 7, C_M), (21, 7, BLAZE if blaze else C_L),
            (20, 8, C_SH), (21, 8, C_D),
        ]
        for hx, hy, hc in head_pixels:
            hp(hx, hy, hc)

        # Pointed ears at crown
        hp(16, 2, C_D); hp(16, 3, C_L)
        hp(18, 2, C_D); hp(18, 3, C_M)
        # Expressive dark eye with white glint
        hp(18, 5, EYE_P); hp(17, 5, EYE_W)
        # Leather bridle noseband & rein
        hp(19, 6, (92, 54, 34, 255)); hp(18, 7, (92, 54, 34, 255))

        # Flowing mane cascading along neck crest
        for mx, my, mc in (
            (15, 4, M_HI), (14, 5, M_HI), (15, 5, M_M),
            (13, 6, M_HI), (14, 6, M_M), (13, 7, M_M), (14, 7, M_D),
            (12, 8, M_M), (13, 8, M_D), (12, 9, M_D)
        ):
            hp(mx, my, mc)

        # 5. Near legs (2px upper thigh/shoulder tapering to knee, cannon & hoof)
        for (lx_top, lx_bot, s_off) in ((6, 6, step), (14, 14, -step)):
            hp(lx_top, 14, C_M); hp(lx_top + 1, 14, C_D)
            hp(lx_top, 15, C_M); hp(lx_top + 1, 15, C_D)
            for ly in range(16, 20):
                hp(lx_bot + s_off, ly, C_L if ly < 18 else C_D)
            hp(lx_bot + s_off, 20, BLAZE if blaze else C_D)
            hp(lx_bot + s_off, 21, HOOF)

    elif direction == 0:  # Facing Down (Front 3/4 view)
        # Sculpted rounded barrel & muscular chest (wider across mid-flanks, tapered top/bottom)
        for yy in range(8, 16):
            x0, x1 = (9, 15) if yy in (8, 15) else ((8, 16) if yy in (9, 14) else (7, 17))
            for xx in range(x0, x1):
                if yy <= 9:
                    col = C_HI if xx < 13 else C_L
                elif yy <= 12:
                    col = C_L if xx in (9, 10) else (C_D if xx in (7, 16) else C_M)
                elif yy == 13:
                    col = C_D
                else:
                    col = C_SH
                p(xx, yy, col)
        if saddle_col:
            S_B = (*saddle_col, 255)
            for xx in (7, 8, 15, 16):
                p(xx, 10, S_B); p(xx, 11, S_B)
        # 4 articulated legs with natural space between left & right pairs
        l_off = 1 if step > 0 else 0
        r_off = 1 if step < 0 else 0
        for lx, dy_l, is_front in ((8, l_off, True), (9, l_off, True), (14, r_off, True), (15, r_off, True)):
            c_leg = C_L if lx in (8, 14) else C_D
            for ly in range(15, 20 + dy_l):
                p(lx, ly, c_leg if ly < 18 else C_D)
            p(lx, 20 + dy_l, HOOF)
        # Proud neck & front sculpted equine head
        for yy in range(4, 11):
            for xx in range(10, 14):
                p(xx, yy, C_D if xx == 13 else (C_M if xx == 10 else C_L))
        # Pointed ears
        p(9, 2, C_D); p(10, 3, C_L)
        p(14, 2, C_D); p(13, 3, C_L)
        # Forelock mane & white forehead blaze
        p(11, 3, M_HI); p(12, 3, M_M); p(11, 4, M_M)
        if blaze:
            p(11, 5, BLAZE); p(12, 5, BLAZE); p(11, 6, BLAZE); p(12, 7, BLAZE)
        # Expressive eyes & tapered muzzle
        p(9, 5, EYE_W); p(9, 6, EYE_P); p(10, 6, EYE_P)
        p(14, 5, EYE_W); p(14, 6, EYE_P); p(13, 6, EYE_P)
        for xx in range(10, 14):
            p(xx, 8, C_D); p(xx, 9, C_SH)
        p(11, 8, BLAZE if blaze else C_L); p(12, 8, BLAZE if blaze else C_L)

    else:  # Facing Up (Rear 3/4 view)
        # Head, ears & mane crest rising in front of shoulders
        p(9, 2, C_D); p(10, 3, C_L)
        p(14, 2, C_D); p(13, 3, C_L)
        for yy in range(3, 8):
            p(10, yy, C_L); p(13, yy, C_D)
            p(11, yy, M_HI if yy < 6 else M_M)
            p(12, yy, M_M if yy < 6 else M_D)
        # Sculpted rounded hindquarters & croup
        for yy in range(8, 16):
            x0, x1 = (9, 15) if yy in (8, 15) else ((8, 16) if yy in (9, 14) else (7, 17))
            for xx in range(x0, x1):
                if yy <= 9:
                    col = C_HI if xx < 13 else C_L
                elif yy <= 12:
                    col = C_L if xx in (8, 9, 10) else (C_D if xx in (7, 15, 16) else C_M)
                elif yy == 13:
                    col = C_D
                else:
                    col = C_SH
                p(xx, yy, col)
        if saddle_col:
            S_B = (*saddle_col, 255)
            S_HI = tuple(min(255, int(v * 1.2)) for v in saddle_col) + (255,)
            for xx in range(8, 16):
                p(xx, 8, S_HI)
                p(xx, 9, S_B)
        # Lush long flowing tail down the center of rump
        t_sw = 1 if frame == 2 else (-1 if frame == 1 else 0)
        for yy in range(10, 19):
            tx = 11 + (t_sw if yy >= 15 else 0)
            p(tx, yy, M_HI if yy < 13 else M_M)
            p(tx + 1, yy, M_M if yy < 14 else M_D)
        # Hind legs with clear separation
        l_off = 1 if step > 0 else 0
        r_off = 1 if step < 0 else 0
        for lx, dy_l in ((8, l_off), (9, l_off), (14, r_off), (15, r_off)):
            c_leg = C_M if lx in (8, 14) else C_D
            for ly in range(15, 20 + dy_l):
                p(lx, ly, c_leg)
            p(lx, 20 + dy_l, HOOF)

    return add_1px_outline(im, OUT)


def make_horse_sheet(coat_ramp, mane_ramp, saddle_col=None, blaze=True):
    """Creates a 72x96 (3 cols x 4 rows of 24x24) animated horse spritesheet."""
    sheet = Image.new('RGBA', (72, 96), (0, 0, 0, 0))
    for d_idx in range(4):
        for f_idx in range(3):
            frame_im = draw_single_horse_frame(f_idx, d_idx, coat_ramp, mane_ramp, saddle_col, blaze)
            sheet.alpha_composite(frame_im, (f_idx * 24, d_idx * 24))
    return sheet


def make_mounted_ragnar_sheet(coat_ramp, mane_ramp, saddle_col=(196, 142, 74)):
    """Creates a 96x128 (3 cols x 4 rows of 32x32) full-body cavalry spritesheet
    showing Ragnar (chara_0.png) seated upright in the saddle on Stormhoof with
    his full head, torso, tunic, gold belt, bent riding legs, boots in brass
    stirrups, and hands holding leather reins across all 4 directions."""
    ragnar_src = Image.open(os.path.join(SRC_DIR, 'chara_0.png')).convert('RGBA')
    sheet = Image.new('RGBA', (96, 128), (0, 0, 0, 0))

    OUT = (34, 20, 24, 255)
    C_HI, C_L, C_M, C_D, C_SH = [(*c, 255) for c in coat_ramp]
    M_HI, M_M, M_D = [(*c, 255) for c in mane_ramp]
    HOOF = (38, 30, 32, 255)
    BLAZE = (248, 244, 232, 255)
    EYE_W = (252, 248, 240, 255)
    EYE_P = (20, 14, 16, 255)
    S_B = (*saddle_col, 255)
    S_HI = tuple(min(255, int(v * 1.22)) for v in saddle_col) + (255,)
    S_D = tuple(max(0, int(v * 0.72)) for v in saddle_col) + (255,)
    REIN = (92, 54, 34, 255)
    BRASS = (234, 198, 96, 255)
    # Ragnar's exact outfit colors from chara_0.png
    TUNIC_L = (169, 98, 86, 255)
    TUNIC_M = (142, 76, 68, 255)
    TUNIC_D = (94, 54, 67, 255)
    SKIN = (244, 204, 161, 255)
    PANTS_L = (72, 134, 184, 255)
    PANTS_D = (57, 71, 120, 255)
    BOOT_L = (244, 126, 27, 255)
    BOOT_D = (182, 74, 34, 255)

    for d_idx in range(4):
        for f_idx in range(3):
            step = -1 if f_idx == 1 else (1 if f_idx == 2 else 0)
            bob = -1 if f_idx in (1, 2) else 0

            # Extract Ragnar's authentic full upper body (head + hair + headband + tunic + gold belt: y=0..17)
            rider_upper = ragnar_src.crop((16, d_idx * 20, 32, d_idx * 20 + 17))

            if d_idx in (1, 2):  # Side profiles (Left=1, Right=2)
                flip = (d_idx == 1)
                horse_raw = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
                hpx = horse_raw.load()

                def hp(x, y, c, use_bob=True):
                    xx = 31 - x if flip else x
                    yy = y + (bob if use_bob else 0)
                    if 0 <= xx < 32 and 0 <= yy < 32:
                        hpx[xx, yy] = c

                # 1. Far legs (darker depth separation, dynamic stride scissor, hooves grounded at y=29)
                for lx, s_off in ((10, -step), (20, step)):
                    for ly in range(23, 29):
                        hp(lx + s_off, ly, C_SH, use_bob=False)
                    hp(lx + s_off, 29, HOOF, use_bob=False)

                # 2. Flowing dark espresso tail (swishes with canter)
                t_sw = 1 if f_idx == 2 else 0
                for tx, ty, tc in (
                    (7, 19, M_HI), (6, 19, M_M), (6, 20, M_HI), (5, 20, M_M),
                    (5, 21, M_M), (6, 21, M_D), (5 - t_sw, 22, M_M), (6 - t_sw, 22, M_D),
                    (4 - t_sw, 23, M_M), (5 - t_sw, 23, M_D), (5 - t_sw, 24, M_D),
                ):
                    hp(tx, ty, tc)

                # 3. Muscular hindquarters, sturdy barrel & broad chest (x=8..22, y=18..23)
                for yy in range(18, 24):
                    for xx in range(8, 23):
                        if (xx == 8 and yy in (18, 23)) or (xx == 22 and yy == 23):
                            continue
                        col = C_L if yy == 18 else (C_M if yy <= 21 else (C_D if yy == 22 else C_SH))
                        hp(xx, yy, col)
                # Rounded croup & sunlit shoulder highlights
                for xx in (9, 10, 11):
                    hp(xx, 17, C_HI)
                    hp(xx, 18, C_HI)
                for xx in (19, 20, 21):
                    hp(xx, 18, C_L)
                    hp(xx, 19, C_L)
                hp(22, 19, C_L); hp(22, 20, C_M); hp(22, 21, C_D); hp(22, 22, C_SH)

                # Contoured saddle & saddle blanket (x=11..17, y=17..20)
                for xx in range(11, 18):
                    hp(xx, 17, S_HI)
                    hp(xx, 18, S_B)
                    hp(xx, 19, S_D)
                hp(12, 20, S_D); hp(13, 20, S_B); hp(14, 20, S_B); hp(15, 20, S_D)
                hp(14, 21, REIN); hp(14, 22, REIN)  # leather girth strap

                # 4. Proud arched neck & sculpted equine head (extending forward at x=20..28, y=9..17)
                for nx, ny, nc in (
                    (20, 18, C_L), (21, 18, C_M), (22, 18, C_M), (23, 18, C_D),
                    (20, 17, C_L), (21, 17, C_L), (22, 17, C_M), (23, 17, C_D),
                    (21, 16, C_HI), (22, 16, C_L), (23, 16, C_M), (24, 16, C_D),
                    (21, 15, C_HI), (22, 15, C_L), (23, 15, C_M), (24, 15, C_D),
                    (22, 14, C_HI), (23, 14, C_L), (24, 14, C_M),
                ):
                    hp(nx, ny, nc)

                # Head, forehead, white blaze, tapered muzzle & jawline
                for hx, hy, hc in (
                    (22, 11, C_HI), (23, 11, C_L), (24, 11, C_L), (25, 11, C_L),
                    (22, 12, C_L), (23, 12, C_M), (24, 12, C_L), (25, 12, C_HI), (26, 12, C_L),
                    (23, 13, C_D), (24, 13, C_M), (25, 13, C_L), (26, 13, C_L), (27, 13, BLAZE),
                    (25, 14, C_D), (26, 14, C_M), (27, 14, C_L), (28, 14, BLAZE),
                    (26, 15, C_SH), (27, 15, C_D), (28, 15, C_D),
                ):
                    hp(hx, hy, hc)

                # Pointed ears (cleanly forward of Ragnar's face!)
                hp(22, 9, C_D); hp(22, 10, C_L)
                hp(24, 9, C_D); hp(24, 10, C_M)
                # Expressive eye with glint
                hp(25, 12, EYE_P); hp(24, 12, EYE_W)
                # Leather bridle & brass bit ring
                hp(26, 13, REIN); hp(25, 14, REIN); hp(26, 15, BRASS)

                # Flowing dark mane cascading along neck crest
                for mx, my, mc in (
                    (21, 11, M_HI), (20, 12, M_HI), (21, 12, M_M),
                    (19, 13, M_HI), (20, 13, M_M), (19, 14, M_M), (20, 14, M_D),
                    (18, 15, M_M), (19, 15, M_D), (18, 16, M_D), (19, 16, M_D),
                ):
                    hp(mx, my, mc)

                # 5. Near legs (sculpted upper thigh/shoulder + crisp stride scissor + white socks + hooves)
                for lx_top, lx_bot, s_off in ((9, 9, step), (18, 18, -step)):
                    hp(lx_top, 22, C_M); hp(lx_top + 1, 22, C_D)
                    hp(lx_top, 23, C_M); hp(lx_top + 1, 23, C_D)
                    hp(lx_top, 24, C_L); hp(lx_top + 1, 24, C_D)
                    for ly in range(25, 28):
                        hp(lx_bot + s_off, ly, C_L if ly < 27 else C_D, use_bob=False)
                    hp(lx_bot + s_off, 28, BLAZE, use_bob=False)
                    hp(lx_bot + s_off, 29, HOOF, use_bob=False)

                frame_im = add_1px_outline(horse_raw, OUT)

                # 6. Composite full-body Ragnar seated squarely over the saddle (clean clearance behind Stormhoof's neck!)
                rx = 7 if d_idx == 2 else 9
                ry = 2 + bob
                frame_im.alpha_composite(rider_upper, (rx, ry))

                # 7. Draw Ragnar's sculpted seated riding leg, boot in brass stirrup, and rein-holding arm!
                rider_ext = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
                rpx = rider_ext.load()

                def rp(x, y, c):
                    xx = 31 - x if flip else x
                    yy = y + bob
                    if 0 <= xx < 32 and 0 <= yy < 32:
                        rpx[xx, yy] = c

                # Seated blue-breeches thigh & bent knee over the saddle flap
                rp(12, 18, PANTS_D); rp(13, 18, PANTS_L); rp(14, 18, PANTS_L); rp(15, 18, PANTS_D)
                rp(13, 19, PANTS_D); rp(14, 19, PANTS_L); rp(15, 19, PANTS_L); rp(16, 19, PANTS_D)
                rp(14, 20, PANTS_D); rp(15, 20, PANTS_L)
                # Orange-russet riding boot descending into gleaming brass stirrup
                rp(14, 21, BOOT_D); rp(15, 21, BOOT_L)
                rp(14, 22, BOOT_D); rp(15, 22, BOOT_L); rp(16, 22, BOOT_L)
                rp(15, 23, BRASS); rp(16, 23, BRASS)
                # Forward-reaching rein arm & hand
                rp(15, 16, TUNIC_M); rp(16, 16, TUNIC_L); rp(17, 16, SKIN); rp(18, 16, SKIN)
                rp(16, 17, TUNIC_D); rp(17, 17, SKIN)

                frame_im.alpha_composite(add_1px_outline(rider_ext, OUT), (0, 0))

                # Leather reins connecting Ragnar's hand to Stormhoof's brass bit
                d_draw = ImageDraw.Draw(frame_im)
                if d_idx == 2:
                    d_draw.line([(18, 16 + bob), (25, 15 + bob)], fill=REIN)
                else:
                    d_draw.line([(13, 16 + bob), (6, 15 + bob)], fill=REIN)

            elif d_idx == 0:  # Facing Down (Front 3/4 view — Ragnar tall in saddle, Stormhoof head foreshortened forward)
                body_raw = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
                bpx = body_raw.load()

                def bp(x, y, c, use_bob=True):
                    yy = y + (bob if use_bob else 0)
                    if 0 <= x < 32 and 0 <= yy < 32:
                        bpx[x, yy] = c

                # Horse muscular chest & rounded barrel (x=10..21, y=17..24)
                for yy in range(17, 25):
                    x0, x1 = (12, 20) if yy in (17, 24) else ((11, 21) if yy in (18, 23) else (10, 22))
                    for xx in range(x0, x1):
                        if yy <= 18:
                            col = C_HI if xx < 17 else C_L
                        elif yy <= 21:
                            col = C_L if xx in (12, 13, 14) else (C_D if xx in (10, 21) else C_M)
                        elif yy == 22:
                            col = C_D
                        else:
                            col = C_SH
                        bp(xx, yy, col)
                # Saddle flaps visible at flanks
                for xx in (10, 11, 20, 21):
                    bp(xx, 18, S_HI); bp(xx, 19, S_B)
                # Four articulated legs with natural gap & white socks
                l_off = 1 if step > 0 else 0
                r_off = 1 if step < 0 else 0
                for lx, dy_l in ((11, l_off), (12, l_off), (19, r_off), (20, r_off)):
                    c_leg = C_L if lx in (11, 19) else C_D
                    for ly in range(24, 28 + dy_l):
                        bp(lx, ly, c_leg if ly < 27 else C_D, use_bob=False)
                    bp(lx, 28 + dy_l, BLAZE, use_bob=False)
                    bp(lx, 29 + dy_l, HOOF, use_bob=False)

                frame_im = add_1px_outline(body_raw, OUT)

                # Composite full-body Ragnar upright in the saddle (face completely unobstructed!)
                frame_im.alpha_composite(rider_upper, (8, 1 + bob))

                # Straddling legs, blue breeches, orange riding boots & brass stirrups hugging both flanks!
                legs_raw = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
                lpx = legs_raw.load()

                def lp(x, y, c):
                    yy = y + bob
                    if 0 <= x < 32 and 0 <= yy < 32:
                        lpx[x, yy] = c

                for side_x in (9, 21):
                    lp(side_x, 18, PANTS_L); lp(side_x + 1, 18, PANTS_D)
                    lp(side_x, 19, PANTS_L); lp(side_x + 1, 19, PANTS_D)
                    lp(side_x, 20, PANTS_D); lp(side_x + 1, 20, PANTS_D)
                    lp(side_x, 21, BOOT_L); lp(side_x + 1, 21, BOOT_D)
                    lp(side_x, 22, BOOT_L); lp(side_x + 1, 22, BOOT_D)
                    lp(side_x, 23, BRASS); lp(side_x + 1, 23, BRASS)
                frame_im.alpha_composite(add_1px_outline(legs_raw, OUT), (0, 0))

                # Foreshortened horse head & neck IN FRONT of Ragnar's lower torso/belt (y=14..22, revealing Ragnar's shoulders cleanly!)
                head_raw = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
                fhpx = head_raw.load()

                def fhp(x, y, c):
                    yy = y + bob
                    if 0 <= x < 32 and 0 <= yy < 32:
                        fhpx[x, yy] = c

                # Pointed ears cleanly below Ragnar's collar/shoulders (y=14..15)
                fhp(13, 14, C_D); fhp(14, 15, C_L)
                fhp(18, 14, C_D); fhp(17, 15, C_L)
                # Sculpted horse forehead, dark forelock & white blaze
                for yy in range(16, 22):
                    for xx in range(14, 18):
                        fhp(xx, yy, C_D if xx == 17 else (C_M if xx == 14 else C_L))
                fhp(15, 15, M_HI); fhp(16, 15, M_M); fhp(15, 16, M_M)
                fhp(15, 17, BLAZE); fhp(16, 17, BLAZE); fhp(15, 18, BLAZE); fhp(16, 19, BLAZE)
                # Expressive eyes & tapered muzzle
                fhp(13, 17, EYE_W); fhp(13, 18, EYE_P); fhp(14, 18, EYE_P)
                fhp(18, 17, EYE_W); fhp(18, 18, EYE_P); fhp(17, 18, EYE_P)
                for xx in range(14, 18):
                    fhp(xx, 20, C_D); fhp(xx, 21, C_SH)
                fhp(15, 20, BLAZE); fhp(16, 20, BLAZE)
                fhp(13, 20, REIN); fhp(18, 20, REIN)

                frame_im.alpha_composite(add_1px_outline(head_raw, OUT), (0, 0))

                # Leather reins from Ragnar's hands to Stormhoof's bridle
                d_draw = ImageDraw.Draw(frame_im)
                d_draw.line([(11, 16 + bob), (13, 20 + bob)], fill=REIN)
                d_draw.line([(20, 16 + bob), (18, 20 + bob)], fill=REIN)

            else:  # Facing Up (Rear 3/4 view — full back of Ragnar + Stormhoof's ears ahead & hindquarters/tail behind)
                horse_raw = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
                hpx = horse_raw.load()

                def hp(x, y, c, use_bob=True):
                    yy = y + (bob if use_bob else 0)
                    if 0 <= x < 32 and 0 <= yy < 32:
                        hpx[x, yy] = c

                # Horse pointed ears & mane crest rising ahead of shoulders (visible peeking past neck)
                hp(12, 11, C_D); hp(13, 12, C_L)
                hp(19, 11, C_D); hp(18, 12, C_L)
                for yy in range(13, 17):
                    hp(14, yy, C_L); hp(17, yy, C_D)
                    hp(15, yy, M_HI); hp(16, yy, M_M)

                # Sculpted rounded hindquarters & croup (x=10..21, y=17..24)
                for yy in range(17, 25):
                    x0, x1 = (12, 20) if yy in (17, 24) else ((11, 21) if yy in (18, 23) else (10, 22))
                    for xx in range(x0, x1):
                        if yy <= 18:
                            col = C_HI if xx < 17 else C_L
                        elif yy <= 21:
                            col = C_L if xx in (11, 12, 13) else (C_D if xx in (10, 20, 21) else C_M)
                        elif yy == 22:
                            col = C_D
                        else:
                            col = C_SH
                        hp(xx, yy, col)
                # Golden saddle cantle
                for xx in range(11, 21):
                    hp(xx, 17, S_HI)
                    hp(xx, 18, S_B)
                # Hind legs with alternating stride & white socks
                l_off = 1 if step > 0 else 0
                r_off = 1 if step < 0 else 0
                for lx, dy_l in ((11, l_off), (12, l_off), (19, r_off), (20, r_off)):
                    c_leg = C_M if lx in (11, 19) else C_D
                    for ly in range(24, 28 + dy_l):
                        hp(lx, ly, c_leg, use_bob=False)
                    hp(lx, 28 + dy_l, BLAZE, use_bob=False)
                    hp(lx, 29 + dy_l, HOOF, use_bob=False)
                # Lush long flowing dark tail swishing down the center of the rump
                t_sw = 1 if f_idx == 2 else (-1 if f_idx == 1 else 0)
                for yy in range(19, 28):
                    tx = 15 + (t_sw if yy >= 24 else 0)
                    hp(tx, yy, M_HI if yy < 22 else M_M)
                    hp(tx + 1, yy, M_M if yy < 23 else M_D)

                frame_im = add_1px_outline(horse_raw, OUT)

                # Straddling legs & riding boots hugging both flanks behind saddle
                legs_raw = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
                lpx = legs_raw.load()

                def lp(x, y, c):
                    yy = y + bob
                    if 0 <= x < 32 and 0 <= yy < 32:
                        lpx[x, yy] = c

                for side_x in (9, 21):
                    lp(side_x, 18, PANTS_D); lp(side_x + 1, 18, PANTS_L)
                    lp(side_x, 19, PANTS_D); lp(side_x + 1, 19, PANTS_L)
                    lp(side_x, 20, PANTS_D); lp(side_x + 1, 20, PANTS_D)
                    lp(side_x, 21, BOOT_D); lp(side_x + 1, 21, BOOT_L)
                    lp(side_x, 22, BOOT_D); lp(side_x + 1, 22, BOOT_L)
                    lp(side_x, 23, BRASS); lp(side_x + 1, 23, BRASS)
                frame_im.alpha_composite(add_1px_outline(legs_raw, OUT), (0, 0))

                # Full back of Ragnar seated upright in the saddle!
                frame_im.alpha_composite(rider_upper, (8, 1 + bob))

            sheet.alpha_composite(frame_im, (f_idx * 32, d_idx * 32))
    return sheet


def make_lake_skiff_sheet():
    """Creates a 96x96 (3 cols x 4 rows of 32x24) animated pixel-art lake skiff:
      - Row 0: Empty moored clinker-built wooden skiff bobbing gently at the pier
      - Row 1: Gunnar rowing left across the lake with dipping oars & white splash foam
      - Row 2: Gunnar rowing right across the lake with dipping oars & white splash foam
      - Row 3: Gunnar seated in the skiff casting his bamboo fishing rod over the water
    """
    gunnar_src = Image.open(os.path.join(SRC_DIR, 'chara_3.png')).convert('RGBA')
    sheet = Image.new('RGBA', (96, 96), (0, 0, 0, 0))
    OUT = (34, 22, 18, 255)
    HULL_HI = (216, 158, 96, 255)
    HULL_M = (178, 118, 64, 255)
    HULL_D = (136, 84, 42, 255)
    HULL_SH = (96, 56, 28, 255)
    SEAT_C = (196, 138, 78, 255)
    OAR_LIT = (226, 174, 106, 255)
    OAR_D = (152, 98, 50, 255)
    FOAM = (238, 248, 255, 220)
    RIPPLE = (146, 206, 238, 175)

    for row in range(4):
        for col in range(3):
            im = Image.new('RGBA', (32, 24), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            bob = 1 if col == 1 else 0

            # 1. Waterline ripple ring & wake under hull
            d.ellipse([3, 15 + bob, 28, 21 + bob], outline=RIPPLE)
            if col in (1, 2):
                d.line([(6, 21), (25, 21)], fill=FOAM)

            # 2. Far oar (when rowing in rows 1 & 2)
            oar_swing = -3 if col == 0 else (0 if col == 1 else 3)
            oar_dip = 2 if col in (1, 2) else -1
            if row in (1, 2):
                d.line([(15, 12 + bob), (15 + oar_swing, 7 + bob - max(0, oar_dip))], fill=OAR_D, width=1)

            # 3. Clinker-built wooden skiff interior & thwarts (seats)
            d.polygon([(5, 13 + bob), (26, 13 + bob), (23, 17 + bob), (8, 17 + bob)], fill=HULL_SH)
            for sx in (10, 16, 21):
                d.line([(sx, 13 + bob), (sx, 15 + bob)], fill=SEAT_C)

            # 4. Seated Gunnar (Rows 1, 2, 3)
            if row > 0:
                g_dir = 1 if row == 1 else (2 if row == 2 else 0)
                rider = gunnar_src.crop((16, g_dir * 20, 32, g_dir * 20 + 14))
                im.alpha_composite(rider, (8, 2 + bob))

            # 5. Sculpted outer clinker hull planks with curved bow & stern
            hull_poly = [
                (3, 12 + bob), (7, 13 + bob), (24, 13 + bob), (28, 12 + bob),
                (26, 16 + bob), (22, 18 + bob), (9, 18 + bob), (5, 16 + bob)
            ]
            d.polygon(hull_poly, fill=HULL_M, outline=OUT)
            # Sunlit gunwale rim & clinker plank strake lines
            d.line([(4, 13 + bob), (27, 13 + bob)], fill=HULL_HI)
            d.line([(6, 15 + bob), (25, 15 + bob)], fill=HULL_D)
            d.line([(8, 17 + bob), (23, 17 + bob)], fill=HULL_SH)
            # Brass oarlocks on gunwale
            d.point((14, 12 + bob), fill=(232, 194, 96, 255))
            d.point((17, 12 + bob), fill=(232, 194, 96, 255))

            # 6. Near oar & splash foam (Rows 1 & 2) or Bamboo Fishing Rod (Row 3) or Stowed Oar (Row 0)
            if row == 0:
                d.line([(8, 13 + bob), (23, 13 + bob)], fill=OAR_LIT)
            elif row in (1, 2):
                ox_tip = 16 - oar_swing if row == 1 else 16 + oar_swing
                oy_tip = 18 + bob + oar_dip
                d.line([(16, 12 + bob), (ox_tip, oy_tip)], fill=OUT, width=3)
                d.line([(16, 12 + bob), (ox_tip, oy_tip)], fill=OAR_LIT, width=1)
                if oar_dip > 0:
                    d.line([(ox_tip - 2, oy_tip), (ox_tip + 2, oy_tip)], fill=FOAM)
                    d.point((ox_tip, oy_tip + 1), fill=FOAM)
            elif row == 3:
                # Gunnar casting fishing rod out over the water with bobber
                rod_dip = 0 if col == 0 else (1 if col == 1 else -1)
                hx, hy = 18, 11 + bob
                tx, ty = 29, 5 + bob + rod_dip
                d.line([(hx, hy), (tx, ty)], fill=OUT, width=2)
                d.line([(hx, hy), (tx, ty)], fill=OAR_LIT, width=1)
                # Fishing line & red/white float bobber in water
                d.line([(tx, ty), (29, 19 + bob)], fill=(220, 232, 245, 190))
                d.rectangle([28, 19 + bob, 30, 20 + bob], fill=(232, 68, 58, 255))
                d.point((29, 18 + bob), fill=(255, 255, 255, 255))
                if col == 1:
                    d.ellipse([26, 18 + bob, 31, 21 + bob], outline=FOAM)

            sheet.alpha_composite(im, (col * 32, row * 24))
    return sheet


def make_sheepdog_sheet(coat_dark=(34, 34, 42), coat_mid=(54, 54, 66), coat_hi=(82, 82, 96), tan_acc=(214, 152, 88)):
    """Creates a 48x80 (3 cols x 4 rows of 16x20) 5-tone volumetric Border Collie / Shepherd Dog
    spritesheet with 3/4-view sculpted ribcage, white chest ruff, white blaze/muzzle,
    brass-buckled leather collar, specular eye highlights, and wagging white-tipped tail."""
    sheet = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    OUT = (28, 18, 22, 255)
    D_HI = (*coat_hi, 255)
    D_M = (*coat_mid, 255)
    D_D = (*coat_dark, 255)
    D_SH = (max(0, coat_dark[0] - 12), max(0, coat_dark[1] - 12), max(0, coat_dark[2] - 10), 255)
    TAN = (*tan_acc, 255)
    W_HI = (255, 253, 246, 255)
    W_M = (234, 226, 212, 255)
    W_D = (196, 186, 170, 255)
    COLLAR = (176, 54, 44, 255)
    BELL = (242, 198, 84, 255)
    NOSE = (22, 14, 16, 255)
    TONGUE = (238, 108, 118, 255)
    EYE_W = (255, 252, 240, 255)
    EYE_P = (20, 14, 16, 255)

    for d_idx in range(4):
        for f_idx in range(3):
            im = Image.new('RGBA', (16, 20), (0, 0, 0, 0))
            px = im.load()
            step = -1 if f_idx == 1 else (1 if f_idx == 2 else 0)
            bob = -1 if f_idx in (1, 2) else 0
            wag = 1 if f_idx == 1 else (-1 if f_idx == 2 else 0)

            def p(x, y, c):
                yy = y + bob
                if 0 <= x < 16 and 0 <= yy < 20:
                    px[x, yy] = c

            if d_idx in (1, 2):  # Side profile (1=Left, 2=Right)
                flip = (d_idx == 1)

                def sp(x, y, c):
                    p(15 - x if flip else x, y, c)

                # Far legs shaded darker for depth separation
                for lx, s_o in ((5, -step), (10, step)):
                    sp(lx + s_o, 14, D_SH)
                    sp(lx + s_o, 15, D_SH)
                    sp(lx + s_o, 16, W_D)
                # Bushy curved shepherd tail with white plume tip
                for tx, ty, tc in (
                    (3, 10, D_M), (2, 10, D_D),
                    (2, 9 + wag, D_HI), (3, 9 + wag, D_M),
                    (1, 8 + wag, W_HI), (2, 8 + wag, W_M)
                ):
                    sp(tx, ty, tc)
                # Sculpted 5-tone body barrel, tucked waist & fluffy white chest ruff
                for yy in range(10, 15):
                    for xx in range(4, 12):
                        if yy == 14 and xx in (6, 7):
                            continue  # athletic tucked belly
                        col = D_HI if yy == 10 else (D_M if yy <= 12 else (D_D if yy == 13 else D_SH))
                        if xx in (4, 5) and yy == 10:
                            col = D_HI
                        if xx >= 9 and yy >= 10:
                            col = W_HI if yy <= 12 else W_M
                        sp(xx, yy, col)
                # Red leather collar & brass tag
                sp(9, 10, COLLAR); sp(10, 11, COLLAR); sp(11, 12, BELL)
                # Near legs (2px upper shoulder/thigh tapering to white socks)
                for lx, s_o in ((4, step), (10, -step)):
                    sp(lx, 13, D_M); sp(lx + 1, 13, D_D)
                    sp(lx + s_o, 14, D_M)
                    sp(lx + s_o, 15, W_M)
                    sp(lx + s_o, 16, W_HI)
                # Sculpted canine head, brow, tan cheek & tapered white muzzle
                for yy in range(6, 10):
                    for xx in range(9, 13):
                        sp(xx, yy, D_HI if yy == 6 else (D_M if yy <= 8 else D_D))
                sp(11, 9, TAN); sp(10, 9, W_M)
                # Alert semi-pricked herding ears
                sp(9, 4, D_D); sp(9, 5, TAN); sp(10, 5, D_HI)
                sp(11, 4, D_D); sp(11, 5, D_M)
                # Tapered white snout & black nose
                sp(13, 7, W_HI); sp(14, 7, NOSE)
                sp(13, 8, W_M); sp(14, 8, W_D)
                if f_idx == 1:
                    sp(13, 9, TONGUE)
                # 2px expressive eye with white glint
                sp(11, 7, EYE_W); sp(12, 7, EYE_P)

            elif d_idx == 0:  # Facing Down (Front 3/4 view)
                # Rounded back barrel peeking behind chest ruff
                for yy in range(8, 15):
                    for xx in range(4, 12):
                        if (xx in (4, 11)) and (yy < 10 or yy > 13):
                            continue
                        is_ruff = (5 <= xx <= 10 and yy >= 10 and yy <= 13)
                        if is_ruff:
                            col = W_HI if (6 <= xx <= 9 and yy <= 12) else W_M
                        else:
                            col = D_HI if yy <= 9 else (D_M if yy <= 12 else D_D)
                        p(xx, yy, col)
                p(6, 10, COLLAR); p(9, 10, COLLAR); p(7, 11, BELL); p(8, 11, BELL)
                l_o = 1 if step > 0 else 0
                r_o = 1 if step < 0 else 0
                for lx, dy_l in ((5, l_o), (6, l_o), (9, r_o), (10, r_o)):
                    p(lx, 14, D_M if lx in (5, 9) else D_D)
                    p(lx, 15, W_M)
                    p(lx, 16 + dy_l, W_HI)
                # Sculpted head with white forehead blaze, tan eyebrows & alert ears
                for yy in range(5, 10):
                    for xx in range(5, 11):
                        p(xx, yy, W_HI if xx in (7, 8) else (D_HI if yy == 5 else D_M))
                p(4, 3, D_D); p(5, 3, D_D); p(4, 4, TAN); p(5, 4, D_M)
                p(10, 3, D_D); p(11, 3, D_D); p(11, 4, TAN); p(10, 4, D_M)
                p(6, 6, TAN); p(9, 6, TAN)
                p(5, 7, EYE_W); p(6, 7, EYE_P)
                p(10, 7, EYE_W); p(9, 7, EYE_P)
                p(7, 8, NOSE); p(8, 8, NOSE)
                if f_idx in (1, 2):
                    p(7, 9, TONGUE); p(8, 9, TONGUE)

            else:  # Facing Up (Rear 3/4 view)
                p(4, 3, D_D); p(5, 4, D_M)
                p(11, 3, D_D); p(10, 4, D_M)
                for yy in range(5, 15):
                    for xx in range(4, 12):
                        if (xx in (4, 11)) and (yy < 8 or yy > 13):
                            continue
                        col = W_HI if yy == 8 else (D_HI if yy <= 10 else (D_M if yy <= 12 else D_D))
                        p(xx, yy, col)
                l_o = 1 if step > 0 else 0
                r_o = 1 if step < 0 else 0
                for lx, dy_l in ((5, l_o), (6, l_o), (9, r_o), (10, r_o)):
                    p(lx, 14, D_D)
                    p(lx, 15, W_M)
                    p(lx, 16 + dy_l, W_D)
                # Lush wagging vertical tail with white plume tip
                p(7 + wag, 12, D_D); p(8 + wag, 12, D_M)
                p(7 + wag, 10, D_M); p(8 + wag, 11, D_HI)
                p(7 + wag, 9, W_HI); p(8 + wag, 9, W_M); p(7 + wag, 8, W_HI)

            sheet.alpha_composite(add_1px_outline(im, OUT), (f_idx * 16, d_idx * 20))
    return sheet


def draw_cart_driver(d, dx, dy, d_idx, hat_col, hat_hi, hat_trim, tunic_col, tunic_hi, hair_col, feather_col=None):
    """Draws a crisp pixel-art seated wagon driver anchored at top-center (dx, dy)
    for all 4 directions (0=Down, 1=Left, 2=Right, 3=Up)."""
    OUT = (34, 20, 18, 255)
    SKIN_HI = (252, 214, 178, 255)
    SKIN_M = (232, 184, 144, 255)

    if d_idx in (1, 2):
        s = 1 if d_idx == 2 else -1
        # Torso / tunic (drawn first so head overlaps collar cleanly)
        d.rectangle([dx - 2, dy + 6, dx + 2, dy + 11], fill=tunic_col, outline=OUT)
        d.line([(dx, dy + 7), (dx, dy + 10)], fill=tunic_hi)
        # Outstretched arm & hand holding reins
        d.line([(dx + s, dy + 8), (dx + 4 * s, dy + 8)], fill=OUT, width=3)
        d.line([(dx + s, dy + 8), (dx + 3 * s, dy + 8)], fill=tunic_hi, width=1)
        d.point((dx + 4 * s, dy + 8), fill=SKIN_HI)
        # Head & face
        d.rectangle([dx - 2, dy + 2, dx + 2, dy + 6], fill=SKIN_M, outline=OUT)
        d.point((dx + s, dy + 3), fill=SKIN_HI)
        d.point((dx + s, dy + 5), fill=SKIN_HI)
        d.point((dx + s, dy + 4), fill=OUT)  # eye
        # Hair at back of head
        d.line([(dx - s, dy + 3), (dx - s, dy + 5)], fill=hair_col)
        d.point((dx - 2 * s, dy + 4), fill=hair_col)
        # Hat crown & brim
        d.rectangle([dx - 2, dy, dx + 2, dy + 2], fill=hat_col, outline=OUT)
        d.point((dx - s, dy + 1), fill=hat_hi)
        d.line([(dx - 3, dy + 2), (dx + 3, dy + 2)], fill=OUT)
        d.line([(dx - 2, dy + 2), (dx + 2, dy + 2)], fill=hat_trim)
        if feather_col is not None:
            d.point((dx - 2 * s, dy - 1), fill=feather_col)
            d.point((dx - 3 * s, dy), fill=feather_col)
    elif d_idx == 0:  # Facing Down (Front)
        # Shoulders & torso
        d.rectangle([dx - 3, dy + 6, dx + 3, dy + 10], fill=tunic_col, outline=OUT)
        d.line([(dx - 1, dy + 7), (dx + 1, dy + 7)], fill=tunic_hi)
        d.point((dx - 3, dy + 8), fill=SKIN_HI)
        d.point((dx + 3, dy + 8), fill=SKIN_HI)
        # Face
        d.rectangle([dx - 2, dy + 2, dx + 2, dy + 6], fill=SKIN_M, outline=OUT)
        d.point((dx, dy + 3), fill=SKIN_HI)
        d.point((dx - 1, dy + 4), fill=OUT)
        d.point((dx + 1, dy + 4), fill=OUT)
        # Hat
        d.rectangle([dx - 2, dy, dx + 2, dy + 2], fill=hat_col, outline=OUT)
        d.point((dx, dy + 1), fill=hat_hi)
        d.line([(dx - 3, dy + 2), (dx + 3, dy + 2)], fill=OUT)
        d.line([(dx - 2, dy + 2), (dx + 2, dy + 2)], fill=hat_trim)
        if feather_col is not None:
            d.point((dx + 2, dy - 1), fill=feather_col)
            d.point((dx + 3, dy), fill=feather_col)
    else:  # Facing Up (Rear)
        # Back of torso & shoulders
        d.rectangle([dx - 3, dy + 5, dx + 3, dy + 10], fill=tunic_col, outline=OUT)
        d.line([(dx - 2, dy + 6), (dx + 2, dy + 6)], fill=tunic_hi)
        # Back of head / hair
        d.rectangle([dx - 2, dy + 2, dx + 2, dy + 5], fill=hair_col, outline=OUT)
        # Hat
        d.rectangle([dx - 2, dy, dx + 2, dy + 2], fill=hat_col, outline=OUT)
        d.point((dx, dy + 1), fill=hat_hi)
        d.line([(dx - 3, dy + 2), (dx + 3, dy + 2)], fill=OUT)
        d.line([(dx - 2, dy + 2), (dx + 2, dy + 2)], fill=hat_trim)
        if feather_col is not None:
            d.point((dx - 2, dy - 1), fill=feather_col)
            d.point((dx - 3, dy), fill=feather_col)


def make_pack_horse_cart_sheet(coat_ramp, mane_ramp):
    """Creates a 144x112 (3 cols x 4 rows of 48x28) volumetric Pack-Horse & Cargo Cart
    spritesheet showing Frostmane hitched to a 3/4-view timber merchant wagon with
    a seated teamster driver holding reins, far/near wheels, flared sideboards,
    corner iron brackets, and 5-tone cargo."""
    sheet = Image.new('RGBA', (144, 112), (0, 0, 0, 0))
    OUT = (34, 20, 18, 255)
    W_HI = (232, 178, 112, 255)
    W_L = (204, 146, 84, 255)
    W_M = (172, 114, 62, 255)
    W_D = (132, 82, 42, 255)
    W_SH = (94, 56, 28, 255)
    IRON_HI = (142, 150, 168, 255)
    IRON_D = (74, 78, 90, 255)
    SACK_HI = (248, 238, 208, 255)
    SACK_M = (224, 208, 172, 255)
    SACK_D = (188, 168, 132, 255)
    APPLE = (224, 54, 46, 255)
    GOLD = (244, 198, 82, 255)
    REIN = (82, 48, 30, 255)
    # Teamster driver palette (warm straw cap & forest wool tunic)
    DRV_HAT = (206, 166, 92, 255)
    DRV_HAT_HI = (236, 202, 126, 255)
    DRV_TRIM = (132, 74, 42, 255)
    DRV_TUN = (72, 112, 76, 255)
    DRV_TUN_HI = (106, 148, 102, 255)
    DRV_HAIR = (108, 66, 38, 255)

    for d_idx in range(4):
        for f_idx in range(3):
            im = Image.new('RGBA', (48, 28), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            bob = -1 if f_idx in (1, 2) else 0
            horse_im = draw_single_horse_frame(f_idx, d_idx, coat_ramp, mane_ramp, saddle_col=(156, 98, 52), blaze=False)

            if d_idx in (1, 2):  # Side profile (1=Left, 2=Right)
                hx = 23 if d_idx == 2 else 1
                cx = 2 if d_idx == 2 else 23
                sx0 = cx + 19 if d_idx == 2 else cx + 1
                sx1 = hx + 13 if d_idx == 2 else hx + 10

                # 1. Far wheel peeking behind undercarriage (darkened for 3/4 depth)
                fwx, fwy = (cx + 13 if d_idx == 2 else cx + 7), 17
                d.ellipse([fwx - 4, fwy - 4, fwx + 4, fwy + 4], fill=W_SH, outline=OUT)
                # 2. Far wagon backboard rim
                d.rectangle([cx + 2, 10 + bob, cx + 19, 13 + bob], fill=W_D, outline=OUT)
                # 3. 3D Cargo tucked in rear of wagon bed + Seated Driver on front bench
                if d_idx == 2:
                    # Grain sack + hooped cider barrel at rear (cx+2..cx+13)
                    d.ellipse([cx + 2, 6 + bob, cx + 9, 14 + bob], fill=SACK_M, outline=OUT)
                    d.ellipse([cx + 3, 7 + bob, cx + 7, 11 + bob], fill=SACK_HI)
                    d.line([(cx + 4, 11 + bob), (cx + 7, 12 + bob)], fill=SACK_D)
                    d.rectangle([cx + 8, 6 + bob, cx + 14, 14 + bob], fill=W_M, outline=OUT)
                    d.line([(cx + 9, 7 + bob), (cx + 9, 13 + bob)], fill=W_HI)
                    d.line([(cx + 8, 9 + bob), (cx + 14, 9 + bob)], fill=IRON_D)
                    d.line([(cx + 8, 12 + bob), (cx + 14, 12 + bob)], fill=IRON_D)
                    d.rectangle([cx + 10, 5 + bob, cx + 12, 6 + bob], fill=APPLE)
                    # Seated driver on front bench (cx+17)
                    draw_cart_driver(d, cx + 17, 2 + bob, d_idx, DRV_HAT, DRV_HAT_HI, DRV_TRIM, DRV_TUN, DRV_TUN_HI, DRV_HAIR)
                else:
                    # Seated driver on front bench (cx+5)
                    draw_cart_driver(d, cx + 5, 2 + bob, d_idx, DRV_HAT, DRV_HAT_HI, DRV_TRIM, DRV_TUN, DRV_TUN_HI, DRV_HAIR)
                    # Hooped cider barrel + grain sack at rear (cx+8..cx+20)
                    d.rectangle([cx + 8, 6 + bob, cx + 14, 14 + bob], fill=W_M, outline=OUT)
                    d.line([(cx + 9, 7 + bob), (cx + 9, 13 + bob)], fill=W_HI)
                    d.line([(cx + 8, 9 + bob), (cx + 14, 9 + bob)], fill=IRON_D)
                    d.line([(cx + 8, 12 + bob), (cx + 14, 12 + bob)], fill=IRON_D)
                    d.rectangle([cx + 10, 5 + bob, cx + 12, 6 + bob], fill=APPLE)
                    d.ellipse([cx + 13, 6 + bob, cx + 20, 14 + bob], fill=SACK_M, outline=OUT)
                    d.ellipse([cx + 14, 7 + bob, cx + 18, 11 + bob], fill=SACK_HI)
                    d.line([(cx + 15, 11 + bob), (cx + 18, 12 + bob)], fill=SACK_D)
                # 4. Sculpted 3/4 wagon bed with plank strakes, flared top rail & iron corner straps
                d.rectangle([cx + 1, 12 + bob, cx + 21, 19 + bob], fill=W_M, outline=OUT)
                d.line([(cx + 2, 12 + bob), (cx + 20, 12 + bob)], fill=W_HI)
                d.line([(cx + 2, 15 + bob), (cx + 20, 15 + bob)], fill=W_L)
                d.line([(cx + 2, 17 + bob), (cx + 20, 17 + bob)], fill=W_D)
                d.line([(cx + 2, 18 + bob), (cx + 20, 18 + bob)], fill=W_SH)
                for ix in (cx + 3, cx + 11, cx + 19):
                    d.line([(ix, 12 + bob), (ix, 18 + bob)], fill=IRON_D)
                    d.point((ix, 13 + bob), fill=IRON_HI)
                # 5. Composite Frostmane
                im.alpha_composite(horse_im, (hx, 3))
                # 6. Heavy oak hitch shafts, brass hames collar & leather reins from driver to bridle
                d.line([(sx0, 15 + bob), (sx1, 13 + bob)], fill=OUT, width=3)
                d.line([(sx0, 15 + bob), (sx1, 13 + bob)], fill=W_HI, width=1)
                d.line([(sx1, 10 + bob), (sx1, 15 + bob)], fill=GOLD, width=1)
                if d_idx == 2:
                    d.line([(cx + 21, 10 + bob), (hx + 16, 9 + bob)], fill=REIN, width=1)
                else:
                    d.line([(cx + 1, 10 + bob), (hx + 7, 9 + bob)], fill=REIN, width=1)
                # 7. Near 8-spoke iron-shod wooden wheel (rotates across frames)
                wx, wy = cx + 10, 19
                d.ellipse([wx - 6, wy - 6, wx + 6, wy + 6], fill=OUT)
                d.ellipse([wx - 5, wy - 5, wx + 5, wy + 5], fill=IRON_D)
                d.ellipse([wx - 4, wy - 4, wx + 4, wy + 4], fill=W_D)
                if f_idx % 2 == 0:
                    d.line([(wx - 4, wy), (wx + 4, wy)], fill=W_HI)
                    d.line([(wx, wy - 4), (wx, wy + 4)], fill=W_HI)
                    d.line([(wx - 3, wy - 3), (wx + 3, wy + 3)], fill=W_L)
                    d.line([(wx - 3, wy + 3), (wx + 3, wy - 3)], fill=W_L)
                else:
                    d.line([(wx - 3, wy - 3), (wx + 3, wy + 3)], fill=W_HI)
                    d.line([(wx - 3, wy + 3), (wx + 3, wy - 3)], fill=W_HI)
                    d.line([(wx - 4, wy), (wx + 4, wy)], fill=W_L)
                    d.line([(wx, wy - 4), (wx, wy + 4)], fill=W_L)
                d.rectangle([wx - 1, wy - 1, wx + 1, wy + 1], fill=GOLD)

            elif d_idx == 0:  # Facing Down (Cart rolling behind horse, driver on front seat)
                cx, cy = 14, 2 + bob
                d.rectangle([cx - 2, cy + 5, cx, cy + 14], fill=IRON_D, outline=OUT)
                d.rectangle([cx + 19, cy + 5, cx + 21, cy + 14], fill=IRON_D, outline=OUT)
                d.rectangle([cx, cy + 2, cx + 19, cy + 13], fill=W_M, outline=OUT)
                d.line([(cx + 1, cy + 3), (cx + 18, cy + 3)], fill=W_HI)
                # Cargo peeking behind driver on left & right
                d.ellipse([cx + 1, cy - 1, cx + 7, cy + 6], fill=SACK_HI, outline=OUT)
                d.rectangle([cx + 12, cy, cx + 18, cy + 6], fill=W_L, outline=OUT)
                d.point((cx + 14, cy + 1), fill=APPLE); d.point((cx + 16, cy + 1), fill=GOLD)
                # Seated driver centered on front bench
                draw_cart_driver(d, cx + 9, max(0, cy - 2), d_idx, DRV_HAT, DRV_HAT_HI, DRV_TRIM, DRV_TUN, DRV_TUN_HI, DRV_HAIR)
                im.alpha_composite(horse_im, (12, 4))

            else:  # Facing Up (Rear tailgate view of cart with driver & horse pulling ahead)
                im.alpha_composite(horse_im, (12, 1))
                cx, cy = 14, 10 + bob
                # Seated driver visible ahead of cargo holding reins
                draw_cart_driver(d, cx + 9, cy - 6, d_idx, DRV_HAT, DRV_HAT_HI, DRV_TRIM, DRV_TUN, DRV_TUN_HI, DRV_HAIR)
                d.rectangle([cx - 2, cy + 3, cx, cy + 13], fill=IRON_D, outline=OUT)
                d.point((cx - 1, cy + 5), fill=IRON_HI)
                d.rectangle([cx + 19, cy + 3, cx + 21, cy + 13], fill=IRON_D, outline=OUT)
                d.point((cx + 20, cy + 5), fill=IRON_HI)
                # Cargo above tailgate
                d.ellipse([cx + 1, cy - 1, cx + 8, cy + 5], fill=SACK_M, outline=OUT)
                d.ellipse([cx + 2, cy, cx + 6, cy + 3], fill=SACK_HI)
                d.rectangle([cx + 11, cy, cx + 18, cy + 5], fill=W_L, outline=OUT)
                d.point((cx + 13, cy + 1), fill=APPLE); d.point((cx + 15, cy + 1), fill=GOLD)
                # Sculpted oak tailgate with iron hinges
                d.rectangle([cx, cy + 3, cx + 19, cy + 12], fill=W_M, outline=OUT)
                d.line([(cx + 1, cy + 4), (cx + 18, cy + 4)], fill=W_HI)
                d.line([(cx + 1, cy + 7), (cx + 18, cy + 7)], fill=W_L)
                d.line([(cx + 1, cy + 10), (cx + 18, cy + 10)], fill=W_D)
                for ix in (cx + 3, cx + 15):
                    d.line([(ix, cy + 4), (ix, cy + 11)], fill=IRON_D)

            sheet.alpha_composite(im, (f_idx * 48, d_idx * 28))
    return sheet


def make_peddler_wagon_sheet(coat_ramp, mane_ramp):
    """Creates a 144x112 (3 cols x 4 rows of 48x28) volumetric Traveling Peddler
    Caravan spritesheet: chestnut mare hitched to a crimson-and-gold striped
    covered peddler wagon with a plumed-hat merchant seated on the front driver's
    box holding leather reins."""
    sheet = Image.new('RGBA', (144, 112), (0, 0, 0, 0))
    OUT = (34, 20, 18, 255)
    W_HI = (176, 118, 72, 255)
    W_L = (146, 92, 52, 255)
    W_M = (118, 70, 38, 255)
    W_D = (86, 48, 26, 255)
    W_SH = (62, 34, 18, 255)
    IRON_HI = (142, 150, 168, 255)
    IRON_D = (74, 78, 90, 255)
    RED_HI = (212, 74, 72, 255)
    RED_M = (180, 50, 52, 255)
    RED_D = (132, 34, 38, 255)
    GOLD_HI = (252, 224, 126, 255)
    GOLD_M = (232, 188, 84, 255)
    GOLD_D = (182, 138, 48, 255)
    REIN = (76, 42, 26, 255)
    # Peddler driver palette (plum merchant hat with gold feather & royal-teal coat)
    PED_HAT = (92, 42, 78, 255)
    PED_HAT_HI = (134, 66, 114, 255)
    PED_TRIM = GOLD_M
    PED_TUN = (46, 96, 124, 255)
    PED_TUN_HI = (78, 138, 168, 255)
    PED_HAIR = (62, 38, 28, 255)

    for d_idx in range(4):
        for f_idx in range(3):
            im = Image.new('RGBA', (48, 28), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            bob = -1 if f_idx in (1, 2) else 0
            horse_im = draw_single_horse_frame(f_idx, d_idx, coat_ramp, mane_ramp, saddle_col=(180, 50, 52), blaze=True)

            if d_idx in (1, 2):  # Side profile (1=Left, 2=Right)
                hx = 23 if d_idx == 2 else 1
                cx = 2 if d_idx == 2 else 23
                sx0 = cx + 19 if d_idx == 2 else cx + 1
                sx1 = hx + 13 if d_idx == 2 else hx + 10

                # 1. Far wheel peeking behind undercarriage
                fwx, fwy = (cx + 13 if d_idx == 2 else cx + 7), 17
                d.ellipse([fwx - 4, fwy - 4, fwx + 4, fwy + 4], fill=W_SH, outline=OUT)

                # 2. Striped crimson & gold arched caravan canopy over rear 2/3 of wagon
                can_x0, can_x1 = (cx + 1, cx + 14) if d_idx == 2 else (cx + 8, cx + 21)
                d.rounded_rectangle([can_x0, 3 + bob, can_x1, 12 + bob], radius=3, fill=RED_M, outline=OUT)
                # Vertical alternating crimson & gold stripes
                for si, sx_c in enumerate(range(can_x0 + 1, can_x1, 2)):
                    is_gold = (si % 2 == 1)
                    c_top = GOLD_HI if is_gold else RED_HI
                    c_mid = GOLD_M if is_gold else RED_M
                    c_bot = GOLD_D if is_gold else RED_D
                    d.line([(sx_c, 4 + bob), (sx_c, 5 + bob)], fill=c_top)
                    d.line([(sx_c, 6 + bob), (sx_c, 9 + bob)], fill=c_mid)
                    d.line([(sx_c, 10 + bob), (sx_c, 11 + bob)], fill=c_bot)
                    if sx_c + 1 < can_x1:
                        d.line([(sx_c + 1, 5 + bob), (sx_c + 1, 10 + bob)], fill=c_mid)
                # Scalloped bottom valance along canopy hem
                d.line([(can_x0 + 1, 11 + bob), (can_x1 - 1, 11 + bob)], fill=OUT)
                for vx in range(can_x0 + 1, can_x1, 2):
                    d.point((vx, 12 + bob), fill=GOLD_M if ((vx - can_x0) % 4 == 0) else RED_HI)

                # 3. Seated Traveling Peddler on front open driver's box
                drv_x = (cx + 18) if d_idx == 2 else (cx + 4)
                draw_cart_driver(
                    d, drv_x, 2 + bob, d_idx,
                    PED_HAT, PED_HAT_HI, PED_TRIM, PED_TUN, PED_TUN_HI, PED_HAIR,
                    feather_col=GOLD_HI
                )

                # 4. Dark walnut caravan wagon body with brass trim & hanging lantern
                d.rectangle([cx + 1, 12 + bob, cx + 21, 19 + bob], fill=W_M, outline=OUT)
                d.line([(cx + 2, 12 + bob), (cx + 20, 12 + bob)], fill=W_HI)
                d.line([(cx + 2, 15 + bob), (cx + 20, 15 + bob)], fill=W_L)
                d.line([(cx + 2, 17 + bob), (cx + 20, 17 + bob)], fill=W_D)
                d.line([(cx + 2, 18 + bob), (cx + 20, 18 + bob)], fill=W_SH)
                for ix in (cx + 3, cx + 11, cx + 19):
                    d.line([(ix, 12 + bob), (ix, 18 + bob)], fill=IRON_D)
                    d.point((ix, 13 + bob), fill=GOLD_M)
                # Little brass caravan lantern hanging off rear corner
                lan_x = (cx + 1) if d_idx == 2 else (cx + 21)
                d.rectangle([lan_x - 1, 10 + bob, lan_x + 1, 13 + bob], fill=GOLD_HI, outline=OUT)

                # 5. Composite Chestnut Mare
                im.alpha_composite(horse_im, (hx, 3))

                # 6. Heavy hitch shafts, brass hames collar & leather reins from peddler to horse
                d.line([(sx0, 15 + bob), (sx1, 13 + bob)], fill=OUT, width=3)
                d.line([(sx0, 15 + bob), (sx1, 13 + bob)], fill=W_HI, width=1)
                d.line([(sx1, 10 + bob), (sx1, 15 + bob)], fill=GOLD_M, width=1)
                if d_idx == 2:
                    d.line([(cx + 21, 10 + bob), (hx + 16, 9 + bob)], fill=REIN, width=1)
                else:
                    d.line([(cx + 1, 10 + bob), (hx + 7, 9 + bob)], fill=REIN, width=1)

                # 7. Rotating 8-spoke caravan wheel with brass hubcap
                wx, wy = cx + 10, 19
                d.ellipse([wx - 6, wy - 6, wx + 6, wy + 6], fill=OUT)
                d.ellipse([wx - 5, wy - 5, wx + 5, wy + 5], fill=IRON_D)
                d.ellipse([wx - 4, wy - 4, wx + 4, wy + 4], fill=W_D)
                if f_idx % 2 == 0:
                    d.line([(wx - 4, wy), (wx + 4, wy)], fill=GOLD_M)
                    d.line([(wx, wy - 4), (wx, wy + 4)], fill=GOLD_M)
                    d.line([(wx - 3, wy - 3), (wx + 3, wy + 3)], fill=W_HI)
                    d.line([(wx - 3, wy + 3), (wx + 3, wy - 3)], fill=W_HI)
                else:
                    d.line([(wx - 3, wy - 3), (wx + 3, wy + 3)], fill=GOLD_M)
                    d.line([(wx - 3, wy + 3), (wx + 3, wy - 3)], fill=GOLD_M)
                    d.line([(wx - 4, wy), (wx + 4, wy)], fill=W_HI)
                    d.line([(wx, wy - 4), (wx, wy + 4)], fill=W_HI)
                d.rectangle([wx - 1, wy - 1, wx + 1, wy + 1], fill=GOLD_HI)

            elif d_idx == 0:  # Facing Down (Front view: arched striped canopy behind seated peddler & horse)
                cx, cy = 14, 2 + bob
                d.rectangle([cx - 2, cy + 6, cx, cy + 15], fill=IRON_D, outline=OUT)
                d.rectangle([cx + 19, cy + 6, cx + 21, cy + 15], fill=IRON_D, outline=OUT)
                # Arched crimson-and-gold canopy
                d.rounded_rectangle([cx, max(0, cy - 2), cx + 19, cy + 10], radius=4, fill=RED_M, outline=OUT)
                for si, sx_c in enumerate(range(cx + 2, cx + 18, 3)):
                    col = GOLD_M if (si % 2 == 1) else RED_HI
                    d.line([(sx_c, max(0, cy - 1)), (sx_c, cy + 8)], fill=col)
                # Dark open interior arch behind peddler
                d.rectangle([cx + 4, cy + 2, cx + 15, cy + 10], fill=W_SH, outline=OUT)
                # Wooden front dashboard
                d.rectangle([cx, cy + 8, cx + 19, cy + 14], fill=W_M, outline=OUT)
                d.line([(cx + 1, cy + 9), (cx + 18, cy + 9)], fill=W_HI)
                # Seated peddler on front bench
                draw_cart_driver(
                    d, cx + 9, max(0, cy - 1), d_idx,
                    PED_HAT, PED_HAT_HI, PED_TRIM, PED_TUN, PED_TUN_HI, PED_HAIR,
                    feather_col=GOLD_HI
                )
                im.alpha_composite(horse_im, (12, 4))

            else:  # Facing Up (Rear view: chestnut mare ahead, arched striped canopy & rear lantern)
                im.alpha_composite(horse_im, (12, 1))
                cx, cy = 14, 9 + bob
                d.rectangle([cx - 2, cy + 4, cx, cy + 14], fill=IRON_D, outline=OUT)
                d.point((cx - 1, cy + 6), fill=IRON_HI)
                d.rectangle([cx + 19, cy + 4, cx + 21, cy + 14], fill=IRON_D, outline=OUT)
                d.point((cx + 20, cy + 6), fill=IRON_HI)
                # Arched striped caravan canopy rear
                d.rounded_rectangle([cx, cy - 4, cx + 19, cy + 6], radius=4, fill=RED_M, outline=OUT)
                for si, sx_c in enumerate(range(cx + 2, cx + 18, 3)):
                    col = GOLD_M if (si % 2 == 1) else RED_HI
                    d.line([(sx_c, cy - 3), (sx_c, cy + 5)], fill=col)
                # Rear oak tailgate with brass hinges & hanging lantern
                d.rectangle([cx, cy + 4, cx + 19, cy + 13], fill=W_M, outline=OUT)
                d.line([(cx + 1, cy + 5), (cx + 18, cy + 5)], fill=W_HI)
                d.line([(cx + 1, cy + 8), (cx + 18, cy + 8)], fill=W_L)
                d.line([(cx + 1, cy + 11), (cx + 18, cy + 11)], fill=W_D)
                for ix in (cx + 3, cx + 15):
                    d.line([(ix, cy + 5), (ix, cy + 12)], fill=IRON_D)
                d.rectangle([cx + 8, cy + 6, cx + 11, cy + 9], fill=GOLD_HI, outline=OUT)

            sheet.alpha_composite(im, (f_idx * 48, d_idx * 28))
    return sheet


def make_owl_sheet():
    """Creates a 48x80 (3 cols x 4 rows of 16x20) authentic Super Retro World
    Tawny Owl flight spritesheet built on the official SRW bird flight silhouette
    (true 4-direction aerial wingbeat animation: Down, Left, Right, Up) with
    mottled tawny-brown plumage, dark primary wingtips, cream breast, and warm outlines."""
    bird_path = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'Animals', 'bird1_16x20.png')
    bird = Image.open(bird_path).convert('RGBA')
    arr = np.asarray(bird).copy()

    # Palette ramps for Tawny Owl (matching SRW warm hue-shifted outlines)
    OUT_OWL = (58, 34, 24, 255)
    FEATH_HI = (232, 198, 148, 255)   # pale buff / cream face & breast
    FEATH_L  = (194, 142, 86, 255)    # warm tawny body
    FEATH_M  = (146, 94, 52, 255)     # rich chestnut covert feathers
    FEATH_D  = (98, 58, 34, 255)      # dark umber wingtip primaries & bars
    BEAK_COL = (242, 186, 62, 255)

    for y in range(arr.shape[0]):
        cy = y % 20
        row = y // 20
        for x in range(arr.shape[1]):
            cx = x % 16
            r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
            if a == 0:
                continue
            # Keep golden beak pixels warm amber
            if r > 180 and g > 140 and b < 110:
                arr[y, x] = BEAK_COL
                continue
            lum = (r + g + b) / 3.0
            # Dark blue-grey outline pixels -> warm dark umber owl outline
            if lum < 125:
                arr[y, x] = OUT_OWL
            # Mid-shadow slate pixels -> dark chestnut/umber wing bars & tail feathers
            elif lum < 195:
                arr[y, x] = FEATH_D if ((cx + cy) % 2 == 0) else FEATH_M
            # Light grey-blue pixels -> warm tawny covert plumage
            elif lum < 238:
                arr[y, x] = FEATH_M if (cx <= 3 or cx >= 12) else FEATH_L
            # Bright white highlight pixels -> mottled buff-cream owl plumage
            else:
                # Subtle tawny feather mottling on wings/back, creamier on head & breast
                if row in (0, 3) and (cx <= 4 or cx >= 11):
                    arr[y, x] = FEATH_L if ((cx + cy) % 2 == 0) else FEATH_HI
                elif row in (1, 2) and (cy <= 8 or cy >= 14):
                    arr[y, x] = FEATH_L if ((cx + cy) % 2 == 0) else FEATH_M
                else:
                    arr[y, x] = FEATH_HI

    return Image.fromarray(arr)


def make_child_sheet(src_name, trim_ears=False):
    """Creates a compact child-proportioned 48x80 spritesheet (3x4 frames)
    from a source character sheet, preserving crisp hand-pixelled eyes,
    outlines, and walk cycle while making children ~20% shorter than adults."""
    sheet = Image.open(os.path.join(SRC_DIR, src_name)).convert('RGBA')
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))

    for row in range(4):
        for col in range(3):
            ox, oy = col * 16, row * 20
            cell = sheet.crop((ox, oy, ox + 16, oy + 20))
            if trim_ears:
                arr = np.asarray(cell).copy()
                # Front (row 0) & back (row 3): trim protruding side ears on x<=2 or x>=13
                if row in (0, 3):
                    for y in range(7, 13):
                        for x in (0, 1, 2, 13, 14, 15):
                            if arr[y, x, 3] > 0:
                                arr[y, x] = (0, 0, 0, 0)
                    for y in range(8, 12):
                        if arr[y, 3, 3] > 0:
                            arr[y, 2] = (36, 22, 26, 255)
                        if arr[y, 12, 3] > 0:
                            arr[y, 13] = (36, 22, 26, 255)
                elif row == 1:  # Left-facing: trim trailing right ear tip
                    for y in range(8, 12):
                        for x in (13, 14, 15):
                            if arr[y, x, 3] > 0:
                                arr[y, x] = (0, 0, 0, 0)
                        if arr[y, 12, 3] > 0:
                            arr[y, 13] = (36, 22, 26, 255)
                elif row == 2:  # Right-facing: trim trailing left ear tip
                    for y in range(8, 12):
                        for x in (0, 1, 2):
                            if arr[y, x, 3] > 0:
                                arr[y, x] = (0, 0, 0, 0)
                        if arr[y, 3, 3] > 0:
                            arr[y, 2] = (36, 22, 26, 255)
                cell = Image.fromarray(arr)

            # Compact body/legs (y 12..19 -> 5px) and lower head by 3px for child stature
            frame = Image.new('RGBA', (16, 20), (0, 0, 0, 0))
            head = cell.crop((0, 0, 16, 12))
            body = cell.crop((0, 12, 16, 20)).resize((14, 5), Image.NEAREST)
            frame.alpha_composite(body, (1, 15))
            frame.alpha_composite(head, (0, 3))
            out.alpha_composite(frame, (ox, oy))
    return out


def make_original_adult_sheet(kind):
    """Dresses the official Super Retro World CharaNude.png base (preserving its exact
    chibi head, 2x3 expressive eyes, ears, nose profile, warm shading, and walk cycle)
    with completely original hair, facial features, accessories, and outfits for
    'halvar', 'fenn', or 'signe'."""
    cn_path = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'CharaNude.png')
    cn = Image.open(cn_path).convert('RGBA')
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    # CharaNude is 64x80 (4 cols): col 1 = stepA, col 0 = idle, col 3 = stepB (matching chara_*.png)
    col_map = (1, 0, 3)

    if kind == 'halvar':
        EYE = (92, 134, 178, 255)
        H = dict(o=(92, 94, 112, 255), d=(148, 152, 168, 255), b=(198, 200, 210, 255), l=(234, 234, 238, 255), hl=(252, 250, 246, 255))
        TOP = dict(o=(24, 48, 36, 255), d=(38, 76, 56, 255), b=(58, 112, 78, 255), l=(92, 150, 106, 255))
        FUR = dict(d=(148, 106, 66, 255), b=(196, 154, 102, 255), hl=(234, 198, 142, 255))
        GOLD = (246, 206, 88, 255)
        BOOT = (72, 48, 38, 255)
    elif kind == 'fenn':
        EYE = (72, 152, 126, 255)
        H = dict(o=(68, 32, 26, 255), d=(104, 54, 34, 255), b=(142, 80, 46, 255), l=(176, 108, 62, 255), hl=(212, 146, 88, 255))
        TOP = dict(o=(34, 42, 54, 255), d=(58, 70, 88, 255), b=(86, 104, 126, 255), l=(126, 146, 168, 255))
        SHIRT = dict(d=(186, 170, 144, 255), b=(232, 222, 198, 255), hl=(250, 244, 228, 255))
        GOLD = (242, 192, 68, 255)
        LENS = (118, 226, 244, 255)
        LEATH = (124, 74, 40, 255)
        BOOT = (64, 42, 34, 255)
    else:  # signe
        EYE = (128, 92, 188, 255)
        H = dict(o=(108, 34, 32, 255), d=(154, 56, 36, 255), b=(198, 86, 46, 255), l=(232, 124, 62, 255), hl=(252, 176, 98, 255))
        TOP = dict(o=(36, 40, 88, 255), d=(56, 64, 132, 255), b=(82, 92, 168, 255), l=(118, 130, 206, 255))
        DR = dict(o=(74, 24, 38, 255), d=(118, 40, 58, 255), b=(164, 62, 80, 255), l=(204, 92, 108, 255))
        GOLD = (250, 214, 96, 255)
        BOOT = (76, 42, 42, 255)

    for row in range(4):
        for dst_col, src_col in enumerate(col_map):
            cell = cn.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20)).copy()
            arr = np.asarray(cell).copy()
            bob = 1 if dst_col in (0, 2) else 0

            # 1. Recolor eye iris blue pixels on CharaNude
            for y in range(6, 13):
                for x in range(3, 13):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a > 0 and b > 140 and b > r + 40:
                        arr[y, x] = EYE

            # 2. Dress torso & legs while preserving CharaNude hands & silhouette
            for y in range(13 + bob, 19):
                for x in range(1, 15):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0:
                        continue
                    if r < 30 and g < 25 and b < 30:
                        continue
                    if row in (0, 3) and (x <= 3 or x >= 12) and y in (14 + bob, 15 + bob):
                        continue
                    is_foot = (y >= 17 + bob) or (y == 17 and bob == 1)
                    if is_foot:
                        if kind == 'signe' and y == 17:
                            arr[y, x] = DR['d'] if x in (5, 10) else DR['b']
                        else:
                            arr[y, x] = BOOT
                    else:
                        if kind == 'halvar':
                            if y == 13 + bob:
                                arr[y, x] = FUR['hl'] if 5 <= x <= 10 else FUR['b']
                            elif y == 16 + bob and 4 <= x <= 11:
                                arr[y, x] = FUR['d']
                            else:
                                arr[y, x] = TOP['l'] if 5 <= x <= 7 else (TOP['d'] if x >= 10 else TOP['b'])
                        elif kind == 'fenn':
                            if y == 13 + bob and (x <= 5 or x >= 10):
                                arr[y, x] = SHIRT['hl'] if x <= 5 else SHIRT['b']
                            elif y == 16 + bob and 4 <= x <= 11:
                                arr[y, x] = LEATH
                            else:
                                arr[y, x] = TOP['l'] if 6 <= x <= 9 else (TOP['d'] if x >= 11 else TOP['b'])
                        else:
                            if y <= 14 + bob:
                                arr[y, x] = TOP['l'] if 5 <= x <= 9 else TOP['b']
                            elif y == 15 + bob:
                                arr[y, x] = GOLD if 4 <= x <= 11 else TOP['d']
                            else:
                                arr[y, x] = DR['l'] if 5 <= x <= 9 else DR['b']

            cell = Image.fromarray(arr).copy()
            px = cell.load()

            def p(x, y, c):
                if 0 <= x < 16 and 0 <= y < 20:
                    px[x, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            if row == 0:
                if kind == 'halvar':
                    p(7, 14 + bob, GOLD); p(8, 14 + bob, GOLD)
                    p(7, 16 + bob, GOLD)
                elif kind == 'fenn':
                    p(7, 16 + bob, GOLD); p(8, 16 + bob, GOLD)
                    p(10, 15 + bob, GOLD)
                elif kind == 'signe':
                    p(7, 16 + bob, (248, 238, 214, 255)); p(8, 16 + bob, (248, 238, 214, 255))

            # 3. Paint sculpted SRW hair (stepped dome, broken specular band, jagged locks & cloak depth)
            hy = 2 + bob
            if kind == 'halvar':
                if row == 0:
                    # Stepped silver crown with broken highlight band & bushy brows
                    rect(5, hy, 10, hy, H['o'])
                    rect(4, hy + 1, 11, hy + 1, H['l']); p(3, hy + 1, H['o']); p(12, hy + 1, H['o'])
                    rect(3, hy + 2, 12, hy + 3, H['b'])
                    p(5, hy + 2, H['hl']); p(6, hy + 2, H['hl']); p(9, hy + 2, H['hl']); p(10, hy + 2, H['hl'])
                    p(2, hy + 2, H['o']); p(13, hy + 2, H['o'])
                    # Organic side locks framing temples
                    p(2, hy + 3, H['o']); p(3, hy + 3, H['l']); p(2, hy + 4, H['o']); p(3, hy + 4, H['b']); p(3, hy + 5, H['d']); p(2, hy + 5, H['o'])
                    p(13, hy + 3, H['o']); p(12, hy + 3, H['l']); p(13, hy + 4, H['o']); p(12, hy + 4, H['b']); p(12, hy + 5, H['d']); p(13, hy + 5, H['o'])
                    p(4, hy + 4, H['l']); p(5, hy + 4, H['d']); p(10, hy + 4, H['d']); p(11, hy + 4, H['l'])
                    # Sculpted layered white beard
                    rect(3, hy + 8, 12, hy + 9, H['l'])
                    rect(4, hy + 9, 11, hy + 10, H['hl'])
                    rect(5, hy + 10, 10, hy + 11, H['b'])
                    p(6, hy + 11, H['l']); p(9, hy + 11, H['l'])
                    p(3, hy + 9, H['o']); p(12, hy + 9, H['o']); p(4, hy + 11, H['o']); p(11, hy + 11, H['o'])
                    rect(5, hy + 12, 10, hy + 12, H['o'])
                    p(7, hy + 8, (206, 146, 106, 255)); p(8, hy + 8, (206, 146, 106, 255))
                elif row == 1:  # Left side: stepped rounded dome, ear tuft, sculpted beard & trailing cloak!
                    rect(5, hy, 10, hy, H['o'])
                    rect(4, hy + 1, 11, hy + 2, H['l']); p(3, hy + 1, H['o']); p(12, hy + 1, H['o'])
                    rect(3, hy + 2, 12, hy + 3, H['b']); p(2, hy + 2, H['o']); p(13, hy + 2, H['o'])
                    p(5, hy + 2, H['hl']); p(6, hy + 2, H['hl']); p(9, hy + 2, H['hl'])
                    # Swept back-of-head rounded hair with jagged nape locks
                    rect(7, hy + 3, 12, hy + 6, H['b']); rect(8, hy + 3, 11, hy + 5, H['l'])
                    p(13, hy + 3, H['o']); p(13, hy + 4, H['b']); p(13, hy + 5, H['o'])
                    rect(8, hy + 6, 12, hy + 7, H['d']); p(9, hy + 7, H['b']); p(11, hy + 8, H['d']); p(12, hy + 7, H['o']); p(10, hy + 8, H['o']); p(12, hy + 8, H['o'])
                    p(7, hy + 5, H['d'])  # sideburn shadow
                    # Sculpted side beard
                    rect(3, hy + 8, 7, hy + 9, H['hl']); rect(4, hy + 10, 7, hy + 10, H['l']); p(5, hy + 11, H['b'])
                    p(3, hy + 10, H['o']); p(4, hy + 11, H['o']); p(6, hy + 11, H['o'])
                    # Trailing forest-green elder cloak drape behind shoulders
                    for cy_c in range(13 + bob, 18):
                        p(11, cy_c, TOP['b']); p(12, cy_c, TOP['d'] if cy_c > 14 + bob else TOP['l']); p(13, cy_c, TOP['o'])
                    p(12, 18, TOP['o'])
                elif row == 2:  # Right side (mirror of Left)
                    rect(5, hy, 10, hy, H['o'])
                    rect(4, hy + 1, 11, hy + 2, H['l']); p(3, hy + 1, H['o']); p(12, hy + 1, H['o'])
                    rect(3, hy + 2, 12, hy + 3, H['b']); p(2, hy + 2, H['o']); p(13, hy + 2, H['o'])
                    p(6, hy + 2, H['hl']); p(9, hy + 2, H['hl']); p(10, hy + 2, H['hl'])
                    rect(3, hy + 3, 8, hy + 6, H['b']); rect(4, hy + 3, 7, hy + 5, H['l'])
                    p(2, hy + 3, H['o']); p(2, hy + 4, H['b']); p(2, hy + 5, H['o'])
                    rect(3, hy + 6, 7, hy + 7, H['d']); p(6, hy + 7, H['b']); p(4, hy + 8, H['d']); p(3, hy + 7, H['o']); p(5, hy + 8, H['o']); p(3, hy + 8, H['o'])
                    p(8, hy + 5, H['d'])
                    rect(8, hy + 8, 12, hy + 9, H['hl']); rect(8, hy + 10, 11, hy + 10, H['l']); p(10, hy + 11, H['b'])
                    p(12, hy + 10, H['o']); p(11, hy + 11, H['o']); p(9, hy + 11, H['o'])
                    for cy_c in range(13 + bob, 18):
                        p(4, cy_c, TOP['b']); p(3, cy_c, TOP['d'] if cy_c > 14 + bob else TOP['l']); p(2, cy_c, TOP['o'])
                    p(3, 18, TOP['o'])
                else:  # Back view: stepped dome, broken highlight band, jagged nape locks & draped cloak folds!
                    rect(5, hy, 10, hy, H['o'])
                    rect(4, hy + 1, 11, hy + 1, H['l']); p(3, hy + 1, H['o']); p(12, hy + 1, H['o'])
                    rect(3, hy + 2, 12, hy + 6, H['b']); p(2, hy + 3, H['o']); p(2, hy + 4, H['o']); p(2, hy + 5, H['o']); p(13, hy + 3, H['o']); p(13, hy + 4, H['o']); p(13, hy + 5, H['o'])
                    rect(4, hy + 2, 11, hy + 4, H['l'])
                    # Broken specular highlight band across upper back crown
                    p(5, hy + 3, H['hl']); p(6, hy + 3, H['hl']); p(9, hy + 3, H['hl']); p(10, hy + 3, H['hl'])
                    # Sculpted vertical strand shadows & tapered nape locks
                    rect(3, hy + 6, 12, hy + 7, H['d'])
                    for sx_h in (5, 7, 8, 10):
                        p(sx_h, hy + 6, H['b']); p(sx_h, hy + 7, H['l'] if sx_h in (7, 8) else H['b'])
                    rect(4, hy + 8, 11, hy + 8, H['d']); p(6, hy + 8, H['b']); p(9, hy + 8, H['b'])
                    p(3, hy + 7, H['o']); p(12, hy + 7, H['o']); rect(4, hy + 9, 11, hy + 9, H['o'])
                    # Cloak vertical fold shading on back
                    rect(4, 14 + bob, 11, 17, TOP['b'])
                    p(6, 14 + bob, TOP['l']); p(6, 15 + bob, TOP['l']); p(9, 14 + bob, TOP['l']); p(9, 15 + bob, TOP['l'])
                    p(5, 16 + bob, TOP['d']); p(8, 15 + bob, TOP['d']); p(10, 16 + bob, TOP['d'])

            elif kind == 'fenn':
                if row == 0:
                    rect(5, hy, 10, hy, H['o']); p(3, hy + 1, H['o']); p(4, hy + 1, H['o']); p(11, hy + 1, H['o']); p(12, hy + 1, H['o'])
                    rect(4, hy + 1, 11, hy + 3, H['b'])
                    rect(5, hy + 1, 10, hy + 2, H['l'])
                    p(6, hy + 1, H['hl']); p(9, hy + 1, H['hl'])
                    p(2, hy + 2, H['o']); p(3, hy + 2, H['l']); p(2, hy + 3, H['d']); p(3, hy + 3, H['b'])
                    p(13, hy + 2, H['o']); p(12, hy + 2, H['l']); p(13, hy + 3, H['d']); p(12, hy + 3, H['b'])
                    p(7, hy + 4, H['b']); p(8, hy + 4, H['l']); p(4, hy + 4, H['d']); p(11, hy + 4, H['d'])
                    rect(3, hy + 2, 12, hy + 3, LEATH)
                    rect(4, hy + 2, 6, hy + 3, GOLD); p(5, hy + 2, LENS); p(5, hy + 3, (216, 250, 255, 255))
                    rect(9, hy + 2, 11, hy + 3, GOLD); p(10, hy + 2, LENS); p(10, hy + 3, (216, 250, 255, 255))
                elif row == 1:  # Left side: spiky tousled crown, goggle lens in front, jagged back spikes!
                    rect(5, hy, 10, hy, H['o']); p(4, hy + 1, H['o']); p(11, hy + 1, H['o'])
                    rect(4, hy + 1, 11, hy + 3, H['l']); p(6, hy + 1, H['hl']); p(9, hy + 1, H['hl'])
                    p(2, hy + 2, H['o']); p(3, hy + 2, H['b'])  # front bang spike
                    # Sculpted spiky back-of-head locks (like Hakon!)
                    rect(7, hy + 3, 12, hy + 6, H['b']); rect(8, hy + 3, 11, hy + 5, H['l'])
                    p(12, hy + 2, H['o']); p(13, hy + 3, H['l']); p(14, hy + 3, H['o'])  # upper back spike
                    p(13, hy + 5, H['b']); p(14, hy + 5, H['o']); p(13, hy + 6, H['d']); p(12, hy + 7, H['d'])  # lower spike
                    p(9, hy + 7, H['d']); p(10, hy + 7, H['b']); p(11, hy + 8, H['o']); p(9, hy + 8, H['o'])
                    p(7, hy + 5, H['d'])  # sideburn
                    # Goggle strap + gleaming front cyan lens
                    rect(3, hy + 2, 12, hy + 3, LEATH)
                    rect(4, hy + 2, 6, hy + 3, GOLD); p(5, hy + 2, LENS); p(5, hy + 3, (216, 250, 255, 255))
                    p(10, hy + 15 - hy + bob, GOLD)  # brass belt pouch on hip
                elif row == 2:  # Right side (mirror of Left)
                    rect(5, hy, 10, hy, H['o']); p(4, hy + 1, H['o']); p(11, hy + 1, H['o'])
                    rect(4, hy + 1, 11, hy + 3, H['l']); p(6, hy + 1, H['hl']); p(9, hy + 1, H['hl'])
                    p(13, hy + 2, H['o']); p(12, hy + 2, H['b'])
                    rect(3, hy + 3, 8, hy + 6, H['b']); rect(4, hy + 3, 7, hy + 5, H['l'])
                    p(3, hy + 2, H['o']); p(2, hy + 3, H['l']); p(1, hy + 3, H['o'])
                    p(2, hy + 5, H['b']); p(1, hy + 5, H['o']); p(2, hy + 6, H['d']); p(3, hy + 7, H['d'])
                    p(6, hy + 7, H['d']); p(5, hy + 7, H['b']); p(4, hy + 8, H['o']); p(6, hy + 8, H['o'])
                    p(8, hy + 5, H['d'])
                    rect(3, hy + 2, 12, hy + 3, LEATH)
                    rect(9, hy + 2, 11, hy + 3, GOLD); p(10, hy + 2, LENS); p(10, hy + 3, (216, 250, 255, 255))
                    p(5, 15 + bob, GOLD)
                else:  # Back view: spiky dome, highlight glints, goggle strap + brass clasp, jagged nape tufts & apron X-straps!
                    rect(5, hy, 10, hy, H['o']); p(4, hy + 1, H['o']); p(11, hy + 1, H['o'])
                    rect(4, hy + 1, 11, hy + 3, H['l']); p(6, hy + 1, H['hl']); p(9, hy + 1, H['hl'])
                    rect(3, hy + 2, 12, hy + 6, H['b'])
                    p(2, hy + 3, H['l']); p(1, hy + 3, H['o']); p(13, hy + 3, H['l']); p(14, hy + 3, H['o'])
                    p(2, hy + 5, H['o']); p(13, hy + 5, H['o'])
                    # Leather goggle strap + brass adjuster buckle across back of head
                    rect(3, hy + 3, 12, hy + 3, LEATH); p(7, hy + 3, GOLD); p(8, hy + 3, GOLD)
                    # Sculpted lower hair spikes & shadow grooves
                    rect(4, hy + 5, 11, hy + 7, H['d'])
                    for sx_f in (5, 7, 8, 10):
                        p(sx_f, hy + 5, H['l'] if sx_f in (7, 8) else H['b'])
                        p(sx_f, hy + 6, H['b'])
                    p(5, hy + 7, H['b']); p(8, hy + 7, H['b']); p(10, hy + 7, H['b'])
                    p(4, hy + 8, H['o']); p(6, hy + 8, H['d']); p(7, hy + 8, H['o']); p(9, hy + 8, H['d']); p(11, hy + 8, H['o'])
                    # Back of cream shirt + crossed slate apron straps
                    rect(5, 13 + bob, 10, 15 + bob, SHIRT['b'])
                    p(5, 13 + bob, TOP['d']); p(6, 14 + bob, TOP['d']); p(7, 15 + bob, TOP['b'])
                    p(10, 13 + bob, TOP['d']); p(9, 14 + bob, TOP['d']); p(8, 15 + bob, TOP['b'])

            else:  # signe
                if row == 0:
                    rect(5, hy, 10, hy, H['o']); rect(3, hy + 1, 12, hy + 1, H['o'])
                    rect(4, hy + 1, 11, hy + 3, H['l'])
                    p(5, hy + 1, H['hl']); p(6, hy + 1, H['hl']); p(9, hy + 1, H['hl'])
                    p(2, hy + 2, H['o']); p(3, hy + 2, H['l']); p(13, hy + 2, H['o']); p(12, hy + 2, H['l'])
                    p(4, hy + 4, H['l']); p(5, hy + 4, H['hl']); p(6, hy + 3, H['b']); p(10, hy + 4, H['l']); p(11, hy + 4, H['b'])
                    p(10, hy + 2, GOLD); p(11, hy + 2, (255, 246, 188, 255))
                    for side_x, out_x in ((3, 2), (12, 13)):
                        for yy in range(hy + 3, hy + 11):
                            p(out_x, yy, H['o'])
                            p(side_x, yy, H['hl'] if yy in (hy + 4, hy + 7) else H['b'])
                        p(out_x, hy + 10, H['d']); p(side_x, hy + 11, H['o'])
                    p(4, hy + 8, (238, 150, 136, 255)); p(11, hy + 8, (238, 150, 136, 255))
                elif row == 1:  # Left side: rounded crown, broken specular highlight, flowing wavy ponytail/locks!
                    rect(5, hy, 10, hy, H['o']); p(4, hy + 1, H['o']); p(11, hy + 1, H['o'])
                    rect(4, hy + 1, 11, hy + 3, H['l']); p(3, hy + 2, H['o']); p(12, hy + 2, H['o'])
                    p(5, hy + 2, H['hl']); p(6, hy + 2, H['hl']); p(9, hy + 2, H['hl'])  # specular band!
                    p(6, hy + 2, GOLD); p(7, hy + 2, (255, 246, 188, 255))  # golden star hairpin
                    # Swept wavy hair down back with tapered end + strand grooves (like Leif/Astrid!)
                    rect(7, hy + 3, 12, hy + 6, H['b']); rect(8, hy + 3, 11, hy + 5, H['l'])
                    p(13, hy + 3, H['o']); p(13, hy + 4, H['b']); p(13, hy + 5, H['b']); p(13, hy + 6, H['o'])
                    rect(8, hy + 6, 12, hy + 10, H['d']); rect(9, hy + 6, 11, hy + 9, H['b'])
                    p(10, hy + 7, H['hl']); p(10, hy + 8, H['l'])  # wave highlight
                    p(12, hy + 7, H['o']); p(12, hy + 8, H['o']); p(12, hy + 9, H['o'])
                    p(9, hy + 10, H['d']); p(10, hy + 11, H['d']); p(11, hy + 11, H['o']); p(9, hy + 11, H['o'])
                    p(5, hy + 8, (238, 150, 136, 255))
                elif row == 2:  # Right side (mirror of Left)
                    rect(5, hy, 10, hy, H['o']); p(4, hy + 1, H['o']); p(11, hy + 1, H['o'])
                    rect(4, hy + 1, 11, hy + 3, H['l']); p(3, hy + 2, H['o']); p(12, hy + 2, H['o'])
                    p(6, hy + 2, H['hl']); p(9, hy + 2, H['hl']); p(10, hy + 2, H['hl'])
                    p(9, hy + 2, GOLD); p(8, hy + 2, (255, 246, 188, 255))
                    rect(3, hy + 3, 8, hy + 6, H['b']); rect(4, hy + 3, 7, hy + 5, H['l'])
                    p(2, hy + 3, H['o']); p(2, hy + 4, H['b']); p(2, hy + 5, H['b']); p(2, hy + 6, H['o'])
                    rect(3, hy + 6, 7, hy + 10, H['d']); rect(4, hy + 6, 6, hy + 9, H['b'])
                    p(5, hy + 7, H['hl']); p(5, hy + 8, H['l'])
                    p(3, hy + 7, H['o']); p(3, hy + 8, H['o']); p(3, hy + 9, H['o'])
                    p(6, hy + 10, H['d']); p(5, hy + 11, H['d']); p(4, hy + 11, H['o']); p(6, hy + 11, H['o'])
                    p(10, hy + 8, (238, 150, 136, 255))
                else:  # Back view: stepped dome, bright specular band, sculpted wavy locks cascading over indigo shawl!
                    rect(5, hy, 10, hy, H['o']); p(4, hy + 1, H['o']); p(11, hy + 1, H['o'])
                    rect(4, hy + 1, 11, hy + 3, H['l']); p(3, hy + 2, H['o']); p(12, hy + 2, H['o'])
                    rect(3, hy + 2, 12, hy + 7, H['b'])
                    p(2, hy + 3, H['o']); p(2, hy + 4, H['b']); p(2, hy + 5, H['o']); p(13, hy + 3, H['o']); p(13, hy + 4, H['b']); p(13, hy + 5, H['o'])
                    # Bright broken specular band across upper crown (signature SRW look!)
                    rect(4, hy + 2, 11, hy + 4, H['l'])
                    p(5, hy + 3, H['hl']); p(6, hy + 3, H['hl']); p(9, hy + 3, H['hl']); p(10, hy + 3, H['hl'])
                    p(10, hy + 2, GOLD); p(11, hy + 2, (255, 246, 188, 255))  # golden star hairpin
                    # Sculpted wavy cascading hair locks with dark vertical grooves & tapered tips!
                    rect(3, hy + 6, 12, hy + 9, H['d'])
                    for sx_s in (4, 5, 7, 8, 10, 11):
                        p(sx_s, hy + 6, H['l'] if sx_s in (5, 7, 8, 10) else H['b'])
                        p(sx_s, hy + 7, H['b'] if sx_s in (4, 11) else H['l'])
                    for sx_s in (5, 7, 8, 10):
                        p(sx_s, hy + 8, H['b'])
                        p(sx_s, hy + 9, H['l'] if sx_s in (7, 8) else H['b'])
                    # Tapered lower tips over the indigo-and-gold shawl
                    p(5, hy + 10, H['d']); p(7, hy + 10, H['b']); p(8, hy + 10, H['b']); p(10, hy + 10, H['d'])
                    p(7, hy + 11, H['d']); p(8, hy + 11, H['d'])
                    p(3, hy + 8, H['o']); p(12, hy + 8, H['o']); p(4, hy + 10, H['o']); p(11, hy + 10, H['o'])
                    p(6, hy + 11, H['o']); p(9, hy + 11, H['o'])

            out.alpha_composite(cell, (dst_col * 16, row * 20))
    return out


def make_stone_golem_sheet():
    """Creates a 48x80 (3 cols x 4 rows of 16x20) Mossy Stone Golem (Pebble-Kin)
    villager spritesheet on the official SRW CharaNude skeleton with river-slate
    stone shading, glowing amber eyes in a shadowed brow recess, spring-green moss
    patches, a bobbing 2px head sprout, and an ochre rope belt."""
    cn_path = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'CharaNude.png')
    cn = Image.open(cn_path).convert('RGBA')
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    col_map = (1, 0, 3)

    OUT = (34, 20, 18, 255)
    ST_D = (92, 100, 116, 255)
    ST_B = (138, 148, 164, 255)
    ST_L = (182, 192, 206, 255)
    BODY_D = (84, 92, 108, 255)
    BODY_B = (124, 134, 150, 255)
    BODY_L = (166, 176, 192, 255)
    ROPE = (196, 142, 68, 255)
    BOOT = (68, 74, 88, 255)
    MOSS_D = (56, 116, 48, 255)
    MOSS_B = (96, 168, 66, 255)
    MOSS_L = (146, 208, 92, 255)
    BROW = (52, 56, 68, 255)
    AMBER = (252, 206, 78, 255)
    AMBER_HI = (255, 244, 186, 255)

    for row in range(4):
        for dst_col, src_col in enumerate(col_map):
            cell = cn.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20)).copy()
            arr = np.asarray(cell).copy()
            bob = 1 if dst_col in (0, 2) else 0

            # 1. Recolor skin pixels to cool river-slate stone ramp
            for y in range(20):
                for x in range(16):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 45 and g < 35 and b < 45):
                        continue
                    if b > 140 and b > r + 30:
                        arr[y, x] = ST_B
                        continue
                    if r > 235 and g > 235 and b > 235:
                        arr[y, x] = ST_B
                        continue
                    if r >= 130 and r > b + 15:
                        lum = 0.3 * r + 0.59 * g + 0.11 * b
                        arr[y, x] = ST_L if lum >= 205 else (ST_B if lum >= 170 else ST_D)

            # 2. Shade carved stone torso, ochre rope belt & stone feet
            for y in range(13 + bob, 19):
                for x in range(1, 15):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 45 and g < 35 and b < 45):
                        continue
                    if row in (0, 3) and (x <= 3 or x >= 12) and y in (14 + bob, 15 + bob):
                        continue
                    if y == 16 and 4 <= x <= 11:
                        arr[y, x] = ROPE
                    elif y >= 17:
                        arr[y, x] = BOOT
                    else:
                        arr[y, x] = BODY_L if 5 <= x <= 7 else (BODY_D if x >= 10 else BODY_B)

            cell = Image.fromarray(arr).copy()
            px = cell.load()

            def p(x, y, c):
                if 0 <= x < 16 and 0 <= y < 20:
                    px[x, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            # 3. Sculpted stone crown, moss patch & bobbing 2px sprout
            rect(4, 3 + bob, 11, 5 + bob, ST_B)
            rect(5, 3 + bob, 10, 4 + bob, ST_L)
            rect(8, 3 + bob, 11, 5 + bob, MOSS_B)
            p(9, 3 + bob, MOSS_L)
            p(10, 4 + bob, MOSS_D)
            p(9, 2 + bob, OUT)
            p(9, 1 + bob, MOSS_L)
            p(10, 1 + bob, MOSS_B)
            p(8, 1 + bob, MOSS_B)

            if row == 0:
                rect(4, 8 + bob, 11, 9 + bob, BROW)
                p(5, 8 + bob, AMBER); p(6, 8 + bob, AMBER_HI)
                p(9, 8 + bob, AMBER_HI); p(10, 8 + bob, AMBER)
                p(6, 5 + bob, ST_D); p(7, 6 + bob, ST_D)
                p(4, 13 + bob, MOSS_B); p(5, 13 + bob, MOSS_L)
            elif row == 1:
                rect(4, 8 + bob, 6, 9 + bob, BROW)
                p(5, 8 + bob, AMBER)
                p(9, 13 + bob, MOSS_B); p(10, 14 + bob, MOSS_D)
            elif row == 2:
                rect(9, 8 + bob, 11, 9 + bob, BROW)
                p(10, 8 + bob, AMBER)
                p(5, 13 + bob, MOSS_B); p(6, 14 + bob, MOSS_D)
            else:
                rect(4, 4 + bob, 11, 11 + bob, ST_B)
                rect(8, 4 + bob, 11, 7 + bob, MOSS_B)
                p(9, 5 + bob, MOSS_L)
                p(6, 8 + bob, ST_D); p(7, 9 + bob, ST_D)

            out.alpha_composite(cell, (dst_col * 16, row * 20))
    return out


def _compact_child_sheet(sheet_48x80):
    """Applies the exact same compact child stature as make_child_sheet:
    shrinks body/legs (y 12..19 -> 14x5 at (1, 15)) and lowers head by 3px."""
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    for row in range(4):
        for col in range(3):
            ox, oy = col * 16, row * 20
            cell = sheet_48x80.crop((ox, oy, ox + 16, oy + 20))
            frame = Image.new('RGBA', (16, 20), (0, 0, 0, 0))
            head = cell.crop((0, 0, 16, 12))
            body = cell.crop((0, 12, 16, 20)).resize((14, 5), Image.NEAREST)
            frame.alpha_composite(body, (1, 15))
            frame.alpha_composite(head, (0, 3))
            out.alpha_composite(frame, (ox, oy))
    return out


def make_owl_villager_sheet():
    """Creates a 48x80 (3 cols x 4 rows of 16x20) Barn-Owl Folk villager spritesheet
    (for Vera the Chronicler): tawny-brown plumage, heart-shaped buff facial disc,
    amber eyes, golden beak, ear-tufts, and navy scholar's cloak with gold clasp."""
    cn_path = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'CharaNude.png')
    cn = Image.open(cn_path).convert('RGBA')
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    col_map = (1, 0, 3)

    OUT = (34, 20, 18, 255)
    PLUM_D = (124, 76, 44, 255)
    PLUM_B = (176, 122, 74, 255)
    PLUM_L = (218, 166, 108, 255)
    TOP_D = (36, 46, 82, 255)
    TOP_B = (54, 70, 118, 255)
    TOP_L = (84, 106, 158, 255)
    TRIM = (236, 224, 196, 255)
    GOLD = (244, 204, 82, 255)
    BOOT = (118, 76, 42, 255)
    BUFF = (244, 232, 206, 255)
    BEAK = (244, 188, 56, 255)
    BEAK_D = (196, 132, 34, 255)
    AMBER = (242, 178, 52, 255)

    for row in range(4):
        for dst_col, src_col in enumerate(col_map):
            cell = cn.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20)).copy()
            arr = np.asarray(cell).copy()
            bob = 1 if dst_col in (0, 2) else 0

            for y in range(20):
                for x in range(16):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 45 and g < 35 and b < 45):
                        continue
                    if b > 140 and b > r + 30:
                        arr[y, x] = AMBER
                        continue
                    if r > 235 and g > 235 and b > 235:
                        continue
                    if r >= 130 and r > b + 15:
                        lum = 0.3 * r + 0.59 * g + 0.11 * b
                        arr[y, x] = PLUM_L if lum >= 205 else (PLUM_B if lum >= 170 else PLUM_D)

            for y in range(13 + bob, 19):
                for x in range(1, 15):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 45 and g < 35 and b < 45):
                        continue
                    if row in (0, 3) and (x <= 3 or x >= 12) and y in (14 + bob, 15 + bob):
                        continue
                    if y == 16 and 4 <= x <= 11:
                        arr[y, x] = GOLD
                    elif y >= 17:
                        arr[y, x] = BOOT
                    elif y == 13 + bob and 5 <= x <= 10:
                        arr[y, x] = TRIM
                    else:
                        arr[y, x] = TOP_L if 5 <= x <= 7 else (TOP_D if x >= 10 else TOP_B)

            cell = Image.fromarray(arr).copy()
            px = cell.load()
            def p(x, y, c):
                if 0 <= x < 16 and 0 <= y < 20:
                    px[x, y] = c
            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            if row in (0, 3):
                p(3, 2 + bob, OUT); p(4, 2 + bob, PLUM_D)
                p(12, 2 + bob, OUT); p(11, 2 + bob, PLUM_D)
            rect(4, 3 + bob, 11, 5 + bob, PLUM_B)
            rect(5, 3 + bob, 10, 4 + bob, PLUM_L)

            if row == 0:
                rect(4, 7 + bob, 11, 11 + bob, BUFF)
                p(7, 7 + bob, PLUM_D); p(8, 7 + bob, PLUM_D)
                p(5, 8 + bob, AMBER); p(5, 9 + bob, OUT)
                p(10, 8 + bob, AMBER); p(10, 9 + bob, OUT)
                p(7, 9 + bob, BEAK); p(8, 9 + bob, BEAK)
                p(7, 10 + bob, BEAK_D); p(8, 10 + bob, BEAK_D)
                p(7, 13 + bob, GOLD); p(8, 13 + bob, GOLD)
            elif row == 1:
                rect(4, 7 + bob, 7, 11 + bob, BUFF)
                p(5, 8 + bob, AMBER); p(5, 9 + bob, OUT)
                p(3, 9 + bob, BEAK); p(2, 10 + bob, OUT); p(3, 10 + bob, BEAK)
            elif row == 2:
                rect(8, 7 + bob, 11, 11 + bob, BUFF)
                p(10, 8 + bob, AMBER); p(10, 9 + bob, OUT)
                p(12, 9 + bob, BEAK); p(13, 10 + bob, OUT); p(12, 10 + bob, BEAK)
            else:
                rect(4, 4 + bob, 11, 11 + bob, PLUM_B)
                for fy in (5, 7, 9):
                    for fx in (5, 7, 9):
                        p(fx, fy + bob, PLUM_L); p(fx + 1, fy + 1 + bob, PLUM_D)

            out.alpha_composite(cell, (dst_col * 16, row * 20))
    return out


def make_otter_villager_sheet(variant='male'):
    """Creates a 48x80 River-Otter Folk spritesheet for 'male' (Otto), 'female' (Mina),
    or 'child' (Kip, compacted to child stature)."""
    cn_path = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'CharaNude.png')
    cn = Image.open(cn_path).convert('RGBA')
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    col_map = (1, 0, 3)

    OUT = (34, 20, 18, 255)
    EYE = (42, 28, 24, 255)
    if variant == 'male':
        FUR = ((92, 52, 32, 255), (140, 86, 52, 255), (178, 118, 76, 255))
        TOP = ((48, 84, 116, 255), (74, 122, 160, 255), (112, 162, 198, 255))
        BELT = (96, 62, 38, 255)
        TRIM = (240, 196, 68, 255)
        APRON = None
    elif variant == 'female':
        FUR = ((108, 62, 38, 255), (156, 98, 62, 255), (194, 134, 92, 255))
        TOP = ((44, 106, 104, 255), (66, 142, 138, 255), (104, 178, 170, 255))
        BELT = (196, 86, 78, 255)
        TRIM = (244, 232, 208, 255)
        APRON = (244, 234, 212, 255)
    else:  # child
        FUR = ((104, 62, 38, 255), (152, 98, 62, 255), (190, 132, 90, 255))
        TOP = ((56, 96, 138, 255), (84, 134, 182, 255), (124, 172, 214, 255))
        BELT = (242, 198, 72, 255)
        TRIM = (244, 204, 78, 255)
        APRON = None

    FUR_D, FUR_B, FUR_L = FUR
    TAN = (224, 188, 144, 255)
    BOOT = (68, 42, 30, 255)
    BLUSH = (234, 128, 122, 255)

    for row in range(4):
        for dst_col, src_col in enumerate(col_map):
            cell = cn.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20)).copy()
            arr = np.asarray(cell).copy()
            bob = 1 if dst_col in (0, 2) else 0

            for y in range(20):
                for x in range(16):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 45 and g < 35 and b < 45):
                        continue
                    if b > 140 and b > r + 30:
                        arr[y, x] = EYE
                        continue
                    if r > 235 and g > 235 and b > 235:
                        continue
                    if r >= 130 and r > b + 15:
                        lum = 0.3 * r + 0.59 * g + 0.11 * b
                        arr[y, x] = FUR_L if lum >= 205 else (FUR_B if lum >= 170 else FUR_D)

            for y in range(13 + bob, 19):
                for x in range(1, 15):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 45 and g < 35 and b < 45):
                        continue
                    if row in (0, 3) and (x <= 3 or x >= 12) and y in (14 + bob, 15 + bob):
                        continue
                    if y == 16 and 4 <= x <= 11:
                        arr[y, x] = BELT
                    elif y >= 17:
                        arr[y, x] = BOOT
                    elif APRON is not None and row == 0 and 6 <= x <= 9 and y >= 14 + bob:
                        arr[y, x] = APRON
                    elif y == 13 + bob and 5 <= x <= 10:
                        arr[y, x] = TRIM
                    else:
                        arr[y, x] = TOP[2] if 5 <= x <= 7 else (TOP[0] if x >= 10 else TOP[1])

            cell = Image.fromarray(arr).copy()
            px = cell.load()
            def p(x, y, c):
                if 0 <= x < 16 and 0 <= y < 20:
                    px[x, y] = c
            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            # Small round otter ears
            if row in (0, 3):
                p(3, 5 + bob, OUT); p(4, 5 + bob, FUR_D)
                p(12, 5 + bob, OUT); p(11, 5 + bob, FUR_D)

            # Variant headwear
            if variant == 'male':
                # Red knit sailor beanie
                rect(5, 1 + bob, 10, 1 + bob, OUT)
                rect(4, 2 + bob, 11, 5 + bob, OUT)
                rect(5, 2 + bob, 10, 4 + bob, (206, 66, 58, 255))
                rect(6, 2 + bob, 9, 3 + bob, (236, 102, 86, 255))
                rect(4, 4 + bob, 11, 5 + bob, (156, 42, 42, 255))
                rect(5, 4 + bob, 10, 4 + bob, (206, 66, 58, 255))
            elif variant == 'female':
                # Cozy coral-rose headscarf & bow
                rect(4, 2 + bob, 11, 5 + bob, OUT)
                rect(5, 2 + bob, 10, 4 + bob, (214, 92, 84, 255))
                rect(6, 2 + bob, 9, 3 + bob, (242, 134, 118, 255))
                rect(4, 4 + bob, 11, 5 + bob, (168, 62, 58, 255))
                # Little cream ribbon bow on side
                p(10, 3 + bob, (250, 240, 214, 255)); p(11, 3 + bob, (250, 240, 214, 255))
            else:
                # Cute bare rounded otter crown with sunlit tuft
                rect(5, 3 + bob, 10, 5 + bob, FUR_B)
                rect(6, 3 + bob, 9, 4 + bob, FUR_L)

            if row == 0:
                rect(5, 9 + bob, 10, 11 + bob, TAN)
                p(7, 9 + bob, OUT); p(8, 9 + bob, OUT)
                if variant == 'male':
                    p(9, 14 + bob, (242, 198, 72, 255)); p(9, 15 + bob, (206, 158, 42, 255))
                elif variant == 'female':
                    p(4, 9 + bob, BLUSH); p(11, 9 + bob, BLUSH)
                else:
                    p(4, 9 + bob, BLUSH); p(11, 9 + bob, BLUSH)
                    p(7, 14 + bob, (242, 198, 72, 255)); p(8, 14 + bob, (242, 198, 72, 255))
            elif row == 1:
                rect(3, 9 + bob, 6, 11 + bob, TAN); p(3, 9 + bob, OUT)
                rect(11, 15 + bob, 14, 17 + bob, OUT); p(12, 16 + bob, FUR_B); p(13, 16 + bob, FUR_D)
            elif row == 2:
                rect(9, 9 + bob, 12, 11 + bob, TAN); p(12, 9 + bob, OUT)
                rect(1, 15 + bob, 4, 17 + bob, OUT); p(3, 16 + bob, FUR_B); p(2, 16 + bob, FUR_D)
            else:
                rect(4, 6 + bob, 11, 11 + bob, FUR_B)
                rect(7, 15 + bob, 8, 18 + bob, OUT); p(7, 16 + bob, FUR_B); p(8, 16 + bob, FUR_D)

            out.alpha_composite(cell, (dst_col * 16, row * 20))

    return _compact_child_sheet(out) if variant == 'child' else out


def make_fox_villager_sheet(variant='male'):
    """Creates a 48x80 Red Foxfolk spritesheet for 'male' (Reynard), 'female' (Faye),
    or 'child' (Kit, compacted to child stature)."""
    cn_path = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'CharaNude.png')
    cn = Image.open(cn_path).convert('RGBA')
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    col_map = (1, 0, 3)

    OUT = (34, 20, 18, 255)
    CREAM = (248, 238, 214, 255)
    EAR_TIP = (58, 34, 28, 255)
    GOLD = (244, 198, 76, 255)
    LENS = (126, 224, 238, 255)
    BOOT = (64, 38, 30, 255)
    BLUSH = (238, 132, 124, 255)

    if variant == 'male':
        FUR = ((168, 72, 28, 255), (216, 112, 46, 255), (242, 154, 78, 255))
        EYE = (68, 156, 112, 255)
        TOP = ((42, 62, 102, 255), (62, 92, 142, 255), (96, 130, 182, 255))
        BELT = (124, 72, 38, 255)
        TRIM = CREAM
        APRON = None
    elif variant == 'female':
        FUR = ((176, 82, 34, 255), (224, 124, 54, 255), (248, 166, 92, 255))
        EYE = (108, 168, 96, 255)
        TOP = ((98, 38, 68, 255), (144, 58, 96, 255), (186, 88, 128, 255))
        BELT = GOLD
        TRIM = CREAM
        APRON = (246, 238, 220, 255)
    else:  # child
        FUR = ((178, 84, 34, 255), (226, 126, 56, 255), (250, 168, 94, 255))
        EYE = (74, 162, 118, 255)
        TOP = ((56, 104, 56, 255), (84, 144, 76, 255), (124, 182, 106, 255))
        BELT = (132, 82, 44, 255)
        TRIM = (242, 194, 78, 255)
        APRON = None

    FUR_D, FUR_B, FUR_L = FUR

    for row in range(4):
        for dst_col, src_col in enumerate(col_map):
            cell = cn.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20)).copy()
            arr = np.asarray(cell).copy()
            bob = 1 if dst_col in (0, 2) else 0

            for y in range(20):
                for x in range(16):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 45 and g < 35 and b < 45):
                        continue
                    if b > 140 and b > r + 30:
                        arr[y, x] = EYE
                        continue
                    if r > 235 and g > 235 and b > 235:
                        continue
                    if r >= 130 and r > b + 15:
                        lum = 0.3 * r + 0.59 * g + 0.11 * b
                        arr[y, x] = FUR_L if lum >= 205 else (FUR_B if lum >= 170 else FUR_D)

            for y in range(13 + bob, 19):
                for x in range(1, 15):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 45 and g < 35 and b < 45):
                        continue
                    if row in (0, 3) and (x <= 3 or x >= 12) and y in (14 + bob, 15 + bob):
                        continue
                    if y == 16 and 4 <= x <= 11:
                        arr[y, x] = BELT
                    elif y >= 17:
                        arr[y, x] = BOOT
                    elif APRON is not None and row == 0 and 6 <= x <= 9 and y >= 14 + bob:
                        arr[y, x] = APRON
                    elif y == 13 + bob and 5 <= x <= 10:
                        arr[y, x] = TRIM
                    else:
                        arr[y, x] = TOP[2] if 5 <= x <= 7 else (TOP[0] if x >= 10 else TOP[1])

            cell = Image.fromarray(arr).copy()
            px = cell.load()
            def p(x, y, c):
                if 0 <= x < 16 and 0 <= y < 20:
                    px[x, y] = c
            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            # Crown fur
            rect(5, 3 + bob, 10, 4 + bob, FUR_B)
            rect(6, 3 + bob, 9, 3 + bob, FUR_L)
            # Tall pointed fox ears
            if row in (0, 3):
                for ex in (3, 11):
                    p(ex + (0 if ex == 3 else 1), bob, OUT)
                    rect(ex, 1 + bob, ex + 1, 3 + bob, OUT)
                    p(ex + (1 if ex == 3 else 0), 1 + bob, EAR_TIP)
                    p(ex + (1 if ex == 3 else 0), 2 + bob, CREAM if row == 0 else FUR_D)
                    p(ex + (1 if ex == 3 else 0), 3 + bob, FUR_B)
                # Little flower tucked behind right ear for female fox
                if variant == 'female' and row == 0:
                    p(10, 4 + bob, (250, 236, 128, 255)); p(11, 4 + bob, (242, 134, 156, 255))
            else:
                ex = 6 if row == 1 else 8
                p(ex, bob, OUT); rect(ex - 1, 1 + bob, ex + 1, 3 + bob, OUT)
                p(ex, 1 + bob, EAR_TIP); p(ex, 2 + bob, CREAM); p(ex, 3 + bob, FUR_B)
                if variant == 'female':
                    p(ex + (1 if row == 1 else -1), 4 + bob, (242, 134, 156, 255))

            if row == 0:
                rect(4, 10 + bob, 11, 11 + bob, CREAM)
                p(7, 10 + bob, OUT); p(8, 10 + bob, OUT)
                if variant == 'male':
                    rect(5, 5 + bob, 10, 6 + bob, OUT)
                    p(5, 5 + bob, GOLD); p(6, 5 + bob, LENS); p(7, 5 + bob, GOLD)
                    p(8, 5 + bob, GOLD); p(9, 5 + bob, LENS); p(10, 5 + bob, GOLD)
                    p(7, 15 + bob, GOLD)
                elif variant == 'female':
                    p(4, 9 + bob, BLUSH); p(11, 9 + bob, BLUSH)
                else:
                    p(4, 9 + bob, BLUSH); p(11, 9 + bob, BLUSH)
            elif row == 1:
                rect(3, 10 + bob, 7, 11 + bob, CREAM); p(2, 10 + bob, OUT); p(3, 10 + bob, CREAM)
                rect(11, 13 + bob, 15, 16 + bob, OUT)
                rect(12, 14 + bob, 13, 15 + bob, FUR_B)
                p(14, 14 + bob, CREAM); p(14, 15 + bob, CREAM)
            elif row == 2:
                rect(8, 10 + bob, 12, 11 + bob, CREAM); p(13, 10 + bob, OUT); p(12, 10 + bob, CREAM)
                rect(0, 13 + bob, 4, 16 + bob, OUT)
                rect(2, 14 + bob, 3, 15 + bob, FUR_B)
                p(1, 14 + bob, CREAM); p(1, 15 + bob, CREAM)
            else:
                rect(4, 4 + bob, 11, 11 + bob, FUR_B); rect(5, 4 + bob, 10, 6 + bob, FUR_L)
                rect(6, 15 + bob, 9, 18 + bob, OUT)
                rect(7, 15 + bob, 8, 16 + bob, FUR_B)
                p(7, 17 + bob, CREAM); p(8, 17 + bob, CREAM)

            out.alpha_composite(cell, (dst_col * 16, row * 20))

    return _compact_child_sheet(out) if variant == 'child' else out


def make_mage_villager_sheet():
    """Creates a 48x80 (3 cols x 4 rows of 16x20) Grumpy Arcane Mage spritesheet
    (Aldric): pointed indigo-violet wizard hat with gold band, furrowed brows,
    long silver-grey beard, and midnight-indigo robe with gold trim."""
    cn_path = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'CharaNude.png')
    cn = Image.open(cn_path).convert('RGBA')
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    col_map = (1, 0, 3)

    OUT = (34, 20, 28, 255)
    HAT_D = (44, 34, 86, 255)
    HAT_B = (68, 52, 128, 255)
    HAT_L = (104, 82, 168, 255)
    ROBE_D = (36, 30, 74, 255)
    ROBE_B = (56, 46, 108, 255)
    ROBE_L = (86, 72, 146, 255)
    GOLD = (246, 204, 78, 255)
    GOLD_D = (192, 146, 44, 255)
    BEARD_D = (158, 162, 178, 255)
    BEARD_B = (206, 210, 224, 255)
    BEARD_L = (240, 242, 248, 255)
    EYE = (118, 92, 196, 255)
    BOOT = (44, 30, 48, 255)

    for row in range(4):
        for dst_col, src_col in enumerate(col_map):
            cell = cn.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20)).copy()
            arr = np.asarray(cell).copy()
            bob = 1 if dst_col in (0, 2) else 0

            # Recolor eyes
            for y in range(6, 13):
                for x in range(3, 13):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a > 0 and b > 140 and b > r + 30:
                        arr[y, x] = EYE

            # Dress midnight-indigo wizard robe & golden sash
            for y in range(13 + bob, 19):
                for x in range(1, 15):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 45 and g < 35 and b < 45):
                        continue
                    if row in (0, 3) and (x <= 3 or x >= 12) and y in (14 + bob, 15 + bob):
                        continue
                    if y == 16 and 4 <= x <= 11:
                        arr[y, x] = GOLD
                    elif y >= 17:
                        arr[y, x] = BOOT if x in (5, 10) else ROBE_D
                    else:
                        arr[y, x] = ROBE_L if 5 <= x <= 7 else (ROBE_D if x >= 10 else ROBE_B)

            cell = Image.fromarray(arr).copy()
            px = cell.load()
            def p(x, y, c):
                if 0 <= x < 16 and 0 <= y < 20:
                    px[x, y] = c
            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            # Tall pointed wizard hat (y=0..6+bob)
            p(8, bob, OUT); p(9, bob, OUT)
            rect(6, 1 + bob, 9, 1 + bob, OUT); p(7, 1 + bob, HAT_L); p(8, 1 + bob, HAT_B)
            rect(5, 2 + bob, 10, 3 + bob, OUT)
            rect(6, 2 + bob, 9, 3 + bob, HAT_B); p(6, 2 + bob, HAT_L); p(7, 2 + bob, HAT_L)
            rect(4, 4 + bob, 11, 5 + bob, OUT)
            rect(5, 4 + bob, 10, 4 + bob, GOLD); p(7, 4 + bob, (255, 242, 168, 255))
            # Wide hat brim
            rect(2, 5 + bob, 13, 6 + bob, OUT)
            rect(3, 5 + bob, 12, 5 + bob, HAT_B); rect(4, 5 + bob, 8, 5 + bob, HAT_L)
            rect(3, 6 + bob, 12, 6 + bob, HAT_D)

            if row == 0:
                # Furrowed grumpy silver eyebrows
                p(4, 7 + bob, BEARD_D); p(5, 7 + bob, BEARD_L); p(6, 8 + bob, BEARD_D)
                p(11, 7 + bob, BEARD_D); p(10, 7 + bob, BEARD_L); p(9, 8 + bob, BEARD_D)
                # Long silver-grey beard cascading onto robe
                rect(4, 10 + bob, 11, 13 + bob, BEARD_B)
                rect(5, 10 + bob, 10, 11 + bob, BEARD_L)
                rect(5, 14 + bob, 10, 14 + bob, BEARD_B)
                rect(6, 15 + bob, 9, 15 + bob, BEARD_D)
                p(4, 13 + bob, OUT); p(11, 13 + bob, OUT)
                p(5, 15 + bob, OUT); p(10, 15 + bob, OUT)
                p(7, 16 + bob, GOLD_D); p(8, 16 + bob, GOLD_D)
            elif row == 1:
                p(5, 7 + bob, BEARD_L); p(4, 8 + bob, BEARD_D)
                rect(3, 10 + bob, 7, 13 + bob, BEARD_B); rect(4, 10 + bob, 6, 11 + bob, BEARD_L)
                p(4, 14 + bob, BEARD_D); p(5, 14 + bob, BEARD_D)
                rect(9, 7 + bob, 11, 10 + bob, BEARD_D)  # silver hair in back
            elif row == 2:
                p(10, 7 + bob, BEARD_L); p(11, 8 + bob, BEARD_D)
                rect(8, 10 + bob, 12, 13 + bob, BEARD_B); rect(9, 10 + bob, 11, 11 + bob, BEARD_L)
                p(10, 14 + bob, BEARD_D); p(11, 14 + bob, BEARD_D)
                rect(4, 7 + bob, 6, 10 + bob, BEARD_D)
            else:
                # Silver hair peeking under wizard hat brim from behind
                rect(4, 7 + bob, 11, 11 + bob, BEARD_B)
                rect(5, 7 + bob, 10, 8 + bob, BEARD_L)
                rect(4, 10 + bob, 11, 11 + bob, BEARD_D)

            out.alpha_composite(cell, (dst_col * 16, row * 20))
    return out


def recolor_oskar_sheet(src_im):
    """Recolors Oskar's bright cyan/white cap on chara_1.png into a warm
    wheat-gold & russet-leather miller's cap so it never looks like a winter hat."""
    im = src_im.copy()
    px = im.load()
    w, h = im.size
    for row in range(4):
        for col in range(3):
            ox, oy = col * 16, row * 20
            for dy in range(20):
                for dx in range(16):
                    r, g, b, a = px[ox + dx, oy + dy]
                    if a == 0:
                        continue
                    c = (r, g, b)
                    if dy <= 12:
                        if c == (223, 246, 245):
                            px[ox + dx, oy + dy] = (232, 198, 134, a)
                        elif c == (40, 204, 223):
                            px[ox + dx, oy + dy] = (186, 136, 76, a)
                        elif c == (57, 120, 168) and dy <= 8:
                            px[ox + dx, oy + dy] = (144, 96, 52, a)
                        elif c == (57, 71, 120):
                            px[ox + dx, oy + dy] = (88, 56, 36, a)
                    else:
                        if c == (40, 204, 223):
                            px[ox + dx, oy + dy] = (176, 128, 72, a)
                        elif c == (57, 120, 168):
                            px[ox + dx, oy + dy] = (128, 88, 52, a)
    return im


def make_beekeeper_villager_sheet():
    """Creates a 48x80 (3 cols x 4 rows of 16x20) authentic Super Retro World
    spritesheet for Tove the Beekeeper on the official CharaNude.png base:
    wide-brimmed woven straw beekeeper's sun hat with honey-amber ribbon & soft
    cream veil drape in back, warm chestnut hair locks, protective unbleached
    cream linen smock, honey-gold apron panel, tan leather beekeeping gloves,
    and sturdy brown boots."""
    cn_path = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'CharaNude.png')
    cn = Image.open(cn_path).convert('RGBA')
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    col_map = (1, 0, 3)

    OUT = (38, 24, 20, 255)
    EYE = (146, 98, 42, 255)
    BLUSH = (238, 152, 136, 255)

    # Woven straw hat palette
    ST_O = (94, 58, 28, 255)
    ST_D = (176, 130, 52, 255)
    ST_B = (224, 178, 82, 255)
    ST_L = (246, 214, 122, 255)
    ST_HI = (255, 240, 174, 255)
    BAND = (158, 76, 36, 255)
    BAND_HI = (252, 216, 86, 255)

    # Warm honey-chestnut hair peeking under hat
    H_O = (76, 40, 26, 255)
    H_D = (128, 72, 36, 255)
    H_B = (172, 106, 52, 255)
    H_L = (212, 146, 78, 255)

    # Soft cream veil drape at back/sides of straw hat
    VEIL_L = (248, 244, 232, 255)
    VEIL_B = (226, 220, 204, 255)
    VEIL_D = (188, 180, 164, 255)

    # Protective cream linen beekeeper smock + honey-gold apron + tan leather gloves
    SM_L = (248, 240, 218, 255)
    SM_B = (228, 216, 188, 255)
    SM_D = (188, 174, 146, 255)
    AP_L = (244, 198, 78, 255)
    AP_B = (212, 156, 46, 255)
    AP_D = (162, 110, 34, 255)
    GLOVE_L = (168, 114, 66, 255)
    GLOVE_D = (126, 80, 44, 255)
    BELT = (124, 72, 36, 255)
    BOOT_L = (96, 62, 42, 255)
    BOOT_D = (66, 42, 30, 255)

    for row in range(4):
        for dst_col, src_col in enumerate(col_map):
            cell = cn.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20)).copy()
            arr = np.asarray(cell).copy()
            bob = 1 if dst_col in (0, 2) else 0

            # 1. Warm honey-hazel eye iris
            for y in range(6, 13):
                for x in range(3, 13):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a > 0 and b > 140 and b > r + 40:
                        arr[y, x] = EYE

            # 2. Dress protective cream beekeeper smock, honey-gold apron, leather gloves & boots
            for y in range(13 + bob, 20):
                for x in range(1, 15):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 32 and g < 26 and b < 32):
                        continue
                    # Gloved hands on front/back views
                    if row in (0, 3) and (x <= 3 or x >= 12) and y in (14 + bob, 15 + bob, 16 + bob):
                        arr[y, x] = GLOVE_L if y == 14 + bob else GLOVE_D
                        continue
                    is_foot = (y >= 17 + bob) or (y == 17 and bob == 1)
                    if is_foot:
                        arr[y, x] = BOOT_L if y == 17 + bob else BOOT_D
                    elif y == 16 + bob and 4 <= x <= 11:
                        arr[y, x] = BELT
                    elif row == 0 and 6 <= x <= 9 and y >= 14 + bob:
                        arr[y, x] = AP_L if x in (6, 7) else AP_B
                    elif row in (1, 2) and y >= 14 + bob:
                        front_x = (x <= 7) if row == 1 else (x >= 8)
                        arr[y, x] = (AP_L if y == 14 + bob else AP_B) if front_x else (SM_L if y == 14 + bob else SM_B)
                    else:
                        arr[y, x] = SM_L if 5 <= x <= 8 else (SM_D if x >= 10 else SM_B)

            cell = Image.fromarray(arr).copy()
            px = cell.load()

            def p(x, y, c):
                if 0 <= x < 16 and 0 <= y < 20:
                    px[x, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            # Golden honeycomb clasp on belt & subtle smock collar detail
            if row == 0:
                p(7, 16 + bob, BAND_HI); p(8, 16 + bob, BAND_HI)
                p(4, 9 + bob, BLUSH); p(11, 9 + bob, BLUSH)
            elif row == 1:
                p(5, 9 + bob, BLUSH)
                p(6, 15 + bob, GLOVE_L)
            elif row == 2:
                p(10, 9 + bob, BLUSH)
                p(9, 15 + bob, GLOVE_L)

            # 3. Paint warm hair locks & wide-brimmed woven straw beekeeper's sun hat!
            hy = bob
            if row == 0:
                # Warm honey-chestnut bangs & side locks peeking beneath hat brim
                for side_x, out_x in ((3, 2), (12, 13)):
                    p(out_x, hy + 6, H_O); p(side_x, hy + 6, H_L)
                    p(out_x, hy + 7, H_O); p(side_x, hy + 7, H_B)
                    p(out_x, hy + 8, H_O); p(side_x, hy + 8, H_B)
                    p(out_x, hy + 9, H_O); p(side_x, hy + 9, H_D)
                    p(side_x, hy + 10, H_O)
                p(4, hy + 6, H_L); p(5, hy + 6, H_B); p(10, hy + 6, H_B); p(11, hy + 6, H_L)
                # Sheer tucked veil edging just under brim sides
                p(2, hy + 6, VEIL_L); p(13, hy + 6, VEIL_L)
                p(2, hy + 7, VEIL_B); p(13, hy + 7, VEIL_B)
            elif row == 1:  # Facing Left: hair + draped light veil down back of neck
                rect(8, hy + 6, 11, hy + 10, H_B); rect(9, hy + 6, 11, hy + 8, H_L)
                p(8, hy + 10, H_D); p(9, hy + 11, H_D); p(10, hy + 11, H_O)
                # Light sheer cream veil cloth tucked behind hat brim
                for vy in range(hy + 6, hy + 12):
                    p(12, vy, VEIL_L if vy < hy + 9 else VEIL_B)
                    p(13, vy, VEIL_B if vy < hy + 10 else VEIL_D)
                    p(14, vy, ST_O)
                p(12, hy + 12, VEIL_D); p(13, hy + 12, ST_O)
            elif row == 2:  # Facing Right (mirror of Left)
                rect(4, hy + 6, 7, hy + 10, H_B); rect(4, hy + 6, 6, hy + 8, H_L)
                p(7, hy + 10, H_D); p(6, hy + 11, H_D); p(5, hy + 11, H_O)
                for vy in range(hy + 6, hy + 12):
                    p(3, vy, VEIL_L if vy < hy + 9 else VEIL_B)
                    p(2, vy, VEIL_B if vy < hy + 10 else VEIL_D)
                    p(1, vy, ST_O)
                p(3, hy + 12, VEIL_D); p(2, hy + 12, ST_O)
            else:  # Back view: sheer cream veil with soft drape pleats & honey-chestnut braid cascading under straw brim
                rect(3, hy + 6, 12, hy + 10, VEIL_B)
                rect(4, hy + 6, 11, hy + 8, VEIL_L)
                # Subtle vertical cloth fold pleats for organic fabric depth
                for px_v in (5, 10):
                    p(px_v, hy + 7, VEIL_D); p(px_v, hy + 8, VEIL_D); p(px_v, hy + 9, VEIL_D)
                rect(4, hy + 10, 11, hy + 10, VEIL_D)
                p(3, hy + 10, ST_O); p(12, hy + 10, ST_O)
                p(2, hy + 6, ST_O); p(2, hy + 7, ST_O); p(2, hy + 8, ST_O); p(2, hy + 9, ST_O)
                p(13, hy + 6, ST_O); p(13, hy + 7, ST_O); p(13, hy + 8, ST_O); p(13, hy + 9, ST_O)
                # Honey-chestnut hair locks & braided tail peeking below veil hem
                p(4, hy + 11, H_D); p(5, hy + 11, H_B); p(10, hy + 11, H_B); p(11, hy + 11, H_D)
                p(7, hy + 11, H_B); p(8, hy + 11, H_L); p(7, hy + 12, H_D); p(8, hy + 12, H_B); p(7, hy + 13, H_O); p(8, hy + 13, H_O)
                # Crossed honey-gold apron tie bow on back of cream smock
                p(6, 15 + bob, AP_B); p(7, 15 + bob, AP_L); p(8, 15 + bob, AP_L); p(9, 15 + bob, AP_B)

            # Wide-brimmed woven straw hat crown + amber ribbon + flared brim (all 4 directions!)
            rect(5, hy, 10, hy, ST_O)
            rect(4, hy + 1, 11, hy + 2, ST_B)
            p(3, hy + 1, ST_O); p(12, hy + 1, ST_O); p(3, hy + 2, ST_O); p(12, hy + 2, ST_O)
            rect(5, hy + 1, 10, hy + 1, ST_L)
            p(6, hy + 1, ST_HI); p(7, hy + 1, ST_HI); p(9, hy + 2, ST_L)
            # Warm burnt-amber hatband + golden bee pin
            rect(3, hy + 3, 12, hy + 3, BAND)
            p(2, hy + 3, ST_O); p(13, hy + 3, ST_O)
            if row == 0:
                p(10, hy + 3, BAND_HI); p(11, hy + 3, ST_HI)
            elif row == 1:
                p(5, hy + 3, BAND_HI); p(6, hy + 3, ST_HI)
            elif row == 2:
                p(9, hy + 3, ST_HI); p(10, hy + 3, BAND_HI)
            else:
                p(7, hy + 3, BAND_HI); p(8, hy + 3, BAND_HI)
            # Wide flared straw brim (x=1..14, y=hy+4..hy+5)
            p(0, hy + 4, ST_O); p(15, hy + 4, ST_O)
            rect(1, hy + 4, 14, hy + 4, ST_L)
            p(4, hy + 4, ST_HI); p(5, hy + 4, ST_HI); p(10, hy + 4, ST_HI)
            p(1, hy + 4, ST_B); p(14, hy + 4, ST_B)
            rect(1, hy + 5, 14, hy + 5, ST_D)
            rect(3, hy + 5, 12, hy + 5, ST_B)
            p(0, hy + 5, ST_O); p(15, hy + 5, ST_O)

            out.alpha_composite(cell, (dst_col * 16, row * 20))
    return out


def make_cobbler_villager_sheet():
    """Creates a 48x80 (3 cols x 4 rows of 16x20) authentic Super Retro World
    spritesheet for Henrik the Cobbler on the official CharaNude.png base:
    warm sculpted walnut-brown hair, friendly craftsman mustache, sage-olive
    rolled-sleeve work shirt, oak-tanned russet leather cobbler's apron with
    brass buckle & stitching awl glint, dark trousers, and sturdy polished
    cobbler's boots."""
    cn_path = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'CharaNude.png')
    cn = Image.open(cn_path).convert('RGBA')
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    col_map = (1, 0, 3)

    OUT = (38, 22, 18, 255)
    EYE = (82, 118, 72, 255)

    # Sculpted walnut-chestnut hair & mustache ramp
    H_O = (48, 26, 20, 255)
    H_D = (84, 48, 32, 255)
    H_B = (122, 74, 44, 255)
    H_L = (162, 106, 62, 255)
    H_HI = (196, 138, 86, 255)

    # Sage-olive linen artisan work shirt (rolled sleeves)
    SH_L = (166, 188, 138, 255)
    SH_B = (126, 150, 102, 255)
    SH_D = (88, 110, 72, 255)

    # Oak-tanned russet leather cobbler's apron
    AP_L = (188, 116, 58, 255)
    AP_B = (148, 84, 40, 255)
    AP_D = (104, 56, 28, 255)
    STRAP = (86, 46, 24, 255)
    GOLD = (242, 198, 78, 255)
    STEEL = (212, 224, 238, 255)
    BOOT_L = (122, 68, 38, 255)
    BOOT_D = (78, 42, 26, 255)

    for row in range(4):
        for dst_col, src_col in enumerate(col_map):
            cell = cn.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20)).copy()
            arr = np.asarray(cell).copy()
            bob = 1 if dst_col in (0, 2) else 0

            # 1. Warm olive-hazel eyes
            for y in range(6, 13):
                for x in range(3, 13):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a > 0 and b > 140 and b > r + 40:
                        arr[y, x] = EYE

            # 2. Dress sage-olive work shirt, oak-tanned leather cobbler's apron & polished boots
            for y in range(13 + bob, 20):
                for x in range(1, 15):
                    r, g, b, a = int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]), int(arr[y, x, 3])
                    if a == 0 or (r < 32 and g < 26 and b < 32):
                        continue
                    # Preserve bare forearms / hands on rolled-up sleeves
                    if row in (0, 3) and (x <= 3 or x >= 12) and y in (14 + bob, 15 + bob):
                        continue
                    is_foot = (y >= 17 + bob) or (y == 17 and bob == 1)
                    if is_foot:
                        arr[y, x] = BOOT_L if y == 17 + bob else BOOT_D
                    elif y == 16 + bob and 4 <= x <= 11:
                        arr[y, x] = STRAP
                    elif row == 0:
                        if 5 <= x <= 10 and y >= 14 + bob:
                            arr[y, x] = AP_L if x in (6, 7) else (AP_D if x == 10 else AP_B)
                        elif y == 13 + bob and x in (5, 10):
                            arr[y, x] = STRAP
                        else:
                            arr[y, x] = SH_L if x <= 7 else SH_B
                    elif row in (1, 2):
                        front_x = (x <= 8) if row == 1 else (x >= 7)
                        if front_x and y >= 14 + bob:
                            arr[y, x] = AP_L if y == 14 + bob else AP_B
                        else:
                            arr[y, x] = SH_L if y == 13 + bob else (SH_B if y == 14 + bob else SH_D)
                    else:  # Back view: sage work shirt + crossed leather apron straps
                        arr[y, x] = SH_L if 5 <= x <= 8 else (SH_D if x >= 10 else SH_B)

            cell = Image.fromarray(arr).copy()
            px = cell.load()

            def p(x, y, c):
                if 0 <= x < 16 and 0 <= y < 20:
                    px[x, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            # Leather apron details: brass buckle, silver awl glint on pocket, crossed back straps
            if row == 0:
                p(7, 16 + bob, GOLD); p(8, 16 + bob, GOLD)
                p(9, 15 + bob, STEEL)  # tiny silver stitching awl tucked in apron pocket
            elif row == 1:
                p(7, 16 + bob, GOLD); p(6, 15 + bob, STEEL)
            elif row == 2:
                p(8, 16 + bob, GOLD); p(9, 15 + bob, STEEL)
            else:
                # Crossed leather apron straps on back of sage work shirt
                p(5, 13 + bob, STRAP); p(6, 14 + bob, AP_D); p(7, 15 + bob, AP_B)
                p(10, 13 + bob, STRAP); p(9, 14 + bob, AP_D); p(8, 15 + bob, AP_B)
                p(7, 16 + bob, AP_L); p(8, 16 + bob, AP_L)

            # 3. Paint sculpted warm walnut hair (no helmet/armor!) & friendly cobbler's mustache
            hy = 2 + bob
            if row == 0:
                rect(5, hy, 10, hy, H_O)
                rect(4, hy + 1, 11, hy + 1, H_L); p(3, hy + 1, H_O); p(12, hy + 1, H_O)
                rect(3, hy + 2, 12, hy + 3, H_B)
                p(5, hy + 2, H_HI); p(6, hy + 2, H_HI); p(9, hy + 2, H_L); p(10, hy + 2, H_HI)
                p(2, hy + 2, H_O); p(13, hy + 2, H_O)
                # Sideburns & neatly parted brow fringe
                p(2, hy + 3, H_O); p(3, hy + 3, H_L); p(2, hy + 4, H_O); p(3, hy + 4, H_B); p(3, hy + 5, H_D); p(2, hy + 5, H_O)
                p(13, hy + 3, H_O); p(12, hy + 3, H_L); p(13, hy + 4, H_O); p(12, hy + 4, H_B); p(12, hy + 5, H_D); p(13, hy + 5, H_O)
                p(4, hy + 4, H_L); p(5, hy + 4, H_B); p(6, hy + 4, H_D); p(10, hy + 4, H_D); p(11, hy + 4, H_L)
                # Warm friendly cobbler's mustache (neatly trimmed, distinct from Halvar's full beard)
                rect(5, hy + 8, 10, hy + 8, H_B)
                p(6, hy + 8, H_L); p(9, hy + 8, H_L)
                p(5, hy + 9, H_D); p(10, hy + 9, H_D)
            elif row == 1:  # Left side
                rect(5, hy, 10, hy, H_O)
                rect(4, hy + 1, 11, hy + 2, H_L); p(3, hy + 1, H_O); p(12, hy + 1, H_O)
                rect(3, hy + 2, 12, hy + 3, H_B); p(2, hy + 2, H_O); p(13, hy + 2, H_O)
                p(5, hy + 2, H_HI); p(6, hy + 2, H_HI); p(9, hy + 2, H_L)
                rect(7, hy + 3, 12, hy + 6, H_B); rect(8, hy + 3, 11, hy + 5, H_L)
                p(13, hy + 3, H_O); p(13, hy + 4, H_B); p(13, hy + 5, H_O)
                rect(8, hy + 6, 12, hy + 7, H_D); p(9, hy + 7, H_B); p(11, hy + 7, H_O); p(9, hy + 8, H_O)
                p(7, hy + 5, H_D)  # sideburn
                # Side profile mustache
                p(3, hy + 8, H_L); p(4, hy + 8, H_B); p(5, hy + 8, H_D); p(4, hy + 9, H_D)
            elif row == 2:  # Right side (mirror of Left)
                rect(5, hy, 10, hy, H_O)
                rect(4, hy + 1, 11, hy + 2, H_L); p(3, hy + 1, H_O); p(12, hy + 1, H_O)
                rect(3, hy + 2, 12, hy + 3, H_B); p(2, hy + 2, H_O); p(13, hy + 2, H_O)
                p(6, hy + 2, H_L); p(9, hy + 2, H_HI); p(10, hy + 2, H_HI)
                rect(3, hy + 3, 8, hy + 6, H_B); rect(4, hy + 3, 7, hy + 5, H_L)
                p(2, hy + 3, H_O); p(2, hy + 4, H_B); p(2, hy + 5, H_O)
                rect(3, hy + 6, 7, hy + 7, H_D); p(6, hy + 7, H_B); p(4, hy + 7, H_O); p(6, hy + 8, H_O)
                p(8, hy + 5, H_D)
                p(12, hy + 8, H_L); p(11, hy + 8, H_B); p(10, hy + 8, H_D); p(11, hy + 9, H_D)
            else:  # Back view: layered walnut hair crown & clean nape locks
                rect(5, hy, 10, hy, H_O)
                rect(4, hy + 1, 11, hy + 1, H_L); p(3, hy + 1, H_O); p(12, hy + 1, H_O)
                rect(3, hy + 2, 12, hy + 6, H_B)
                p(2, hy + 3, H_O); p(2, hy + 4, H_O); p(2, hy + 5, H_O)
                p(13, hy + 3, H_O); p(13, hy + 4, H_O); p(13, hy + 5, H_O)
                rect(4, hy + 2, 11, hy + 4, H_L)
                p(5, hy + 3, H_HI); p(6, hy + 3, H_HI); p(9, hy + 3, H_HI); p(10, hy + 3, H_HI)
                rect(3, hy + 6, 12, hy + 7, H_D)
                for sx_c in (5, 7, 8, 10):
                    p(sx_c, hy + 6, H_B); p(sx_c, hy + 7, H_L if sx_c in (7, 8) else H_B)
                rect(4, hy + 8, 11, hy + 8, H_D); p(6, hy + 8, H_B); p(9, hy + 8, H_B)
                p(3, hy + 7, H_O); p(12, hy + 7, H_O)
                rect(4, hy + 9, 11, hy + 9, H_O)

            out.alpha_composite(cell, (dst_col * 16, row * 20))
    return out


def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Young farmhands (Thorfinn: tousled blonde lad in slate-blue farm tunic so he stands out against golden wheat; Einar: olive-green farmhand)
    thorfinn = make_young_farmhand(
        'chara_16.png', remove_headband=True,
        tunic_base=(68, 134, 168), tunic_dark=(44, 92, 122)
    )
    thorfinn.save(os.path.join(OUT_DIR, 'villager_thorfinn.png'))

    thorfinn_hoe = make_transplanted_action_sheet(
        'farm_hoe_01_32x32.png', thorfinn, HEAD_OFFSETS_HOE,
        tunic_base=(68, 134, 168), tunic_dark=(44, 92, 122)
    )
    thorfinn_hoe.save(os.path.join(OUT_DIR, 'villager_thorfinn_hoe.png'))

    einar = make_young_farmhand(
        'chara_13.png', remove_headband=False,
        tunic_base=(142, 152, 108), tunic_dark=(98, 108, 72)
    )
    einar.save(os.path.join(OUT_DIR, 'villager_einar.png'))

    einar_hoe = make_transplanted_action_sheet(
        'farm_hoe_01_32x32.png', einar, HEAD_OFFSETS_HOE,
        tunic_base=(142, 152, 108), tunic_dark=(98, 108, 72)
    )
    einar_hoe.save(os.path.join(OUT_DIR, 'villager_einar_hoe.png'))

    # 2. Adult villagers (full stature)
    adults = {
        'villager_gunnar.png': 'chara_3.png',
        'villager_leif.png': 'chara_14.png',
        'villager_malik.png': 'chara_4.png',
        'villager_ragnar.png': 'chara_0.png',
        'villager_thorold.png': 'chara_24.png',
        'villager_arnheid.png': 'chara_15.png',
        'villager_astrid.png': 'chara_5.png',
        'villager_sigurd.png': 'chara_9.png',
        'villager_hakon.png': 'chara_26.png',
        'villager_freya.png': 'chara_6.png',
        'villager_ingrid.png': 'chara_2.png',
        'villager_soren.png': 'chara_7.png',
        'villager_bram.png': 'chara_8.png',
        'villager_klara.png': 'chara_17.png',
        'villager_maren.png': 'chara_10.png',
        'villager_rowan.png': 'chara_12.png',
        'villager_alden.png': 'chara_18.png',
        'villager_bryn.png': 'chara_22.png',
    }
    for dst_name, src_name in adults.items():
        shutil.copyfile(os.path.join(SRC_DIR, src_name), os.path.join(OUT_DIR, dst_name))

    # Tove the Beekeeper (wide woven straw hat, cream linen smock, honey-gold apron)
    tove_im = make_beekeeper_villager_sheet()
    tove_im.save(os.path.join(OUT_DIR, 'villager_tove.png'))

    # Henrik the Cobbler (walnut hair, mustache, sage work shirt, oak-tanned leather apron)
    henrik_im = make_cobbler_villager_sheet()
    henrik_im.save(os.path.join(OUT_DIR, 'villager_henrik.png'))

    # Linus the Lamplighter: Mossy Stone Golem (Pebble-Kin)
    golem_lina = make_stone_golem_sheet()
    golem_lina.save(os.path.join(OUT_DIR, 'villager_lina.png'))

    # Vera the Chronicler: Barn-Owl Folk
    make_owl_villager_sheet().save(os.path.join(OUT_DIR, 'villager_vera.png'))

    # River-Otter Family (Otto, Mina & Kip)
    make_otter_villager_sheet('male').save(os.path.join(OUT_DIR, 'villager_otto.png'))
    make_otter_villager_sheet('female').save(os.path.join(OUT_DIR, 'villager_mina.png'))
    make_otter_villager_sheet('child').save(os.path.join(OUT_DIR, 'villager_kip.png'))

    # Red Foxfolk Family (Reynard, Faye & Kit)
    make_fox_villager_sheet('male').save(os.path.join(OUT_DIR, 'villager_reynard.png'))
    make_fox_villager_sheet('female').save(os.path.join(OUT_DIR, 'villager_faye.png'))
    make_fox_villager_sheet('child').save(os.path.join(OUT_DIR, 'villager_kit.png'))

    # Aldric the Grumpy Arcane Mage
    make_mage_villager_sheet().save(os.path.join(OUT_DIR, 'villager_aldric.png'))

    # Oskar the Miller: warm wheat-gold & leather miller's cap (no winter/Santa look)
    oskar_im = recolor_oskar_sheet(Image.open(os.path.join(SRC_DIR, 'chara_1.png')).convert('RGBA'))
    oskar_im.save(os.path.join(OUT_DIR, 'villager_oskar.png'))

    # 2b. Village Children (compact child stature, living with village families)
    make_child_sheet('chara_29.png', trim_ears=True).save(os.path.join(OUT_DIR, 'villager_toby.png'))
    make_child_sheet('chara_21.png', trim_ears=False).save(os.path.join(OUT_DIR, 'villager_pippa.png'))
    make_child_sheet('chara_25.png', trim_ears=False).save(os.path.join(OUT_DIR, 'villager_milo.png'))
    make_child_sheet('chara_31.png', trim_ears=True).save(os.path.join(OUT_DIR, 'villager_nora.png'))

    # 2c. Original Hand-Pixelled Adult Villagers (Halvar, Fenn, Signe)
    make_original_adult_sheet('halvar').save(os.path.join(OUT_DIR, 'villager_halvar.png'))
    make_original_adult_sheet('fenn').save(os.path.join(OUT_DIR, 'villager_fenn.png'))
    make_original_adult_sheet('signe').save(os.path.join(OUT_DIR, 'villager_signe.png'))

    # 3. Authentic wildlife sprites
    ANIMALS_DIR = os.path.join(ROOT, 'app', 'addons', 'SuperRetroWorld_Farming', 'Characters', 'Animals')
    for dst_name, src_name in {
        'animal_bunny.png': 'bunny1_16x20.png',
        'animal_fox.png': 'fox1_16x20.png',
        'animal_bird.png': 'bird1_16x20.png',
    }.items():
        shutil.copyfile(os.path.join(ANIMALS_DIR, src_name), os.path.join(OUT_DIR, dst_name))

    # 4. Artisan & Field Work Action Spritesheets (preserving each villager's exact head!)
    def load_char(src_fn):
        return Image.open(os.path.join(SRC_DIR, src_fn)).convert('RGBA')

    make_transplanted_action_sheet(
        'farm_hoe_01_32x32.png', load_char('chara_24.png'), HEAD_OFFSETS_HOE,
        tunic_base=(206, 98, 54), tunic_dark=(122, 68, 74),
        tool_modifier=mod_woodcutter_axe
    ).save(os.path.join(OUT_DIR, 'villager_thorold_axe.png'))

    make_transplanted_action_sheet(
        'farm_hoe_01_32x32.png', load_char('chara_26.png'), HEAD_OFFSETS_HOE,
        tunic_base=(92, 88, 96), tunic_dark=(56, 52, 58),
        tool_modifier=mod_blacksmith_hammer
    ).save(os.path.join(OUT_DIR, 'villager_hakon_hammer.png'))

    make_transplanted_action_sheet(
        'farm_hoe_01_32x32.png', load_char('chara_9.png'), HEAD_OFFSETS_HOE,
        tunic_base=(224, 134, 48), tunic_dark=(68, 96, 138),
        tool_modifier=mod_carpenter_mallet
    ).save(os.path.join(OUT_DIR, 'villager_sigurd_saw.png'))

    make_transplanted_action_sheet(
        'farm_hoe_01_32x32.png', load_char('chara_4.png'), HEAD_OFFSETS_HOE,
        tunic_base=(160, 147, 142), tunic_dark=(96, 84, 82),
        tool_modifier=mod_carpenter_mallet
    ).save(os.path.join(OUT_DIR, 'villager_malik_chisel.png'))

    make_transplanted_action_sheet(
        'farm_hoe_01_32x32.png', load_char('chara_8.png'), HEAD_OFFSETS_HOE,
        tunic_base=(178, 114, 78), tunic_dark=(108, 72, 54),
        tool_modifier=mod_carpenter_mallet
    ).save(os.path.join(OUT_DIR, 'villager_bram_carve.png'))

    make_transplanted_action_sheet(
        'farm_shovel_01_32x32.png', load_char('chara_5.png'), HEAD_OFFSETS_SHOVEL,
        tunic_base=(234, 136, 54), tunic_dark=(60, 89, 86),
        tool_modifier=mod_baker_peel
    ).save(os.path.join(OUT_DIR, 'villager_astrid_peel.png'))

    make_transplanted_action_sheet(
        'farm_shovel_01_32x32.png', oskar_im, HEAD_OFFSETS_SHOVEL,
        tunic_base=(176, 128, 72), tunic_dark=(128, 88, 52)
    ).save(os.path.join(OUT_DIR, 'villager_oskar_shovel.png'))

    make_transplanted_action_sheet(
        'farm_shovel_01_32x32.png', load_char('chara_18.png'), HEAD_OFFSETS_SHOVEL,
        tunic_base=(146, 136, 128), tunic_dark=(68, 62, 64)
    ).save(os.path.join(OUT_DIR, 'villager_alden_fork.png'))

    make_transplanted_action_sheet(
        'farm_watering_01_32x32.png', load_char('chara_22.png'), HEAD_OFFSETS_WATER,
        tunic_base=(116, 174, 68), tunic_dark=(64, 112, 52)
    ).save(os.path.join(OUT_DIR, 'villager_bryn_water.png'))

    make_transplanted_action_sheet(
        'farm_watering_01_32x32.png', load_char('chara_10.png'), HEAD_OFFSETS_WATER,
        tunic_base=(184, 78, 68), tunic_dark=(78, 58, 64)
    ).save(os.path.join(OUT_DIR, 'villager_maren_water.png'))

    make_transplanted_action_sheet(
        'farm_watering_01_32x32.png', tove_im, HEAD_OFFSETS_WATER,
        tunic_base=(228, 216, 188), tunic_dark=(212, 156, 46),
        tool_modifier=mod_beekeeper_smoker
    ).save(os.path.join(OUT_DIR, 'villager_tove_smoker.png'))

    # Articulated station action sheets
    make_custom_station_sheet('chara_3.png', 'fish').save(os.path.join(OUT_DIR, 'villager_gunnar_fish.png'))
    make_custom_station_sheet('chara_7.png', 'lute').save(os.path.join(OUT_DIR, 'villager_soren_lute.png'))
    make_custom_station_sheet('chara_12.png', 'pottery').save(os.path.join(OUT_DIR, 'villager_rowan_wheel.png'))
    make_custom_station_sheet('chara_6.png', 'loom').save(os.path.join(OUT_DIR, 'villager_freya_loom.png'))
    make_custom_station_sheet('chara_15.png', 'herbs').save(os.path.join(OUT_DIR, 'villager_arnheid_herbs.png'))
    make_custom_station_sheet(henrik_im, 'cobble').save(os.path.join(OUT_DIR, 'villager_henrik_cobble.png'))
    make_custom_station_sheet(golem_lina, 'lamp_pole').save(os.path.join(OUT_DIR, 'villager_lina_lamp.png'))
    make_custom_station_sheet('chara_0.png', 'bow').save(os.path.join(OUT_DIR, 'villager_ragnar_bow.png'))

    # 5. Volumetric Sheep & Horses
    sheep_sheet = make_sheep_sheet()
    sheep_sheet.save(os.path.join(OUT_DIR, 'animal_sheep.png'))

    # Stormhoof (Rich Chestnut Scout Steed)
    chestnut_coat = [(228, 148, 86), (196, 114, 62), (164, 84, 42), (126, 58, 28), (88, 38, 22)]
    chestnut_mane = [(92, 58, 42), (62, 38, 28), (38, 22, 20)]
    chestnut_sheet = make_horse_sheet(
        coat_ramp=chestnut_coat,
        mane_ramp=chestnut_mane,
        saddle_col=(196, 142, 74),
        blaze=True
    )
    chestnut_sheet.save(os.path.join(OUT_DIR, 'animal_horse_chestnut.png'))

    # Ragnar Mounted on Stormhoof (Cavalry Patrol Spritesheet)
    mounted_ragnar = make_mounted_ragnar_sheet(
        coat_ramp=chestnut_coat,
        mane_ramp=chestnut_mane,
        saddle_col=(196, 142, 74)
    )
    mounted_ragnar.save(os.path.join(OUT_DIR, 'villager_ragnar_mounted.png'))

    # Lake Skiff (Moored & Rowing/Fishing Excursion Spritesheet)
    lake_skiff = make_lake_skiff_sheet()
    lake_skiff.save(os.path.join(OUT_DIR, 'prop_lake_skiff.png'))

    # Frostmane (Silver Dapple-Grey Mare)
    dapple_coat = [(244, 246, 252), (216, 222, 232), (182, 188, 202), (144, 150, 166), (104, 110, 126)]
    dapple_mane = [(252, 252, 255), (212, 218, 228), (156, 162, 176)]
    dapple_sheet = make_horse_sheet(
        coat_ramp=dapple_coat,
        mane_ramp=dapple_mane,
        saddle_col=None,
        blaze=False
    )
    dapple_sheet.save(os.path.join(OUT_DIR, 'animal_horse_dapple.png'))

    # Frostmane Pack-Horse Cargo Cart Spritesheet (144x112: 3x4 of 48x28)
    pack_cart = make_pack_horse_cart_sheet(coat_ramp=dapple_coat, mane_ramp=dapple_mane)
    pack_cart.save(os.path.join(OUT_DIR, 'prop_pack_horse_cart.png'))

    # Traveling Peddler Covered Caravan Wagon Spritesheet (144x112: 3x4 of 48x28)
    peddler_wagon = make_peddler_wagon_sheet(coat_ramp=chestnut_coat, mane_ramp=chestnut_mane)
    peddler_wagon.save(os.path.join(OUT_DIR, 'prop_peddler_wagon.png'))

    # Herding Sheepdogs: Bran (Black & White Border Collie) & Pippa (Red-Sable Shepherd Dog)
    make_sheepdog_sheet(
        coat_dark=(34, 34, 42), coat_mid=(54, 54, 66), coat_hi=(82, 82, 96), tan_acc=(214, 152, 88)
    ).save(os.path.join(OUT_DIR, 'animal_sheepdog.png'))
    make_sheepdog_sheet(
        coat_dark=(118, 62, 34), coat_mid=(166, 94, 48), coat_hi=(212, 134, 72), tan_acc=(244, 196, 124)
    ).save(os.path.join(OUT_DIR, 'animal_sheepdog_sable.png'))

    # Nocturnal Barn Owl Spritesheet
    make_owl_sheet().save(os.path.join(OUT_DIR, 'animal_owl.png'))

    # Nightwind (Obsidian-Black Charger with Crimson Saddle Blanket)
    black_sheet = make_horse_sheet(
        coat_ramp=[(122, 118, 134), (92, 88, 102), (66, 62, 74), (46, 42, 52), (32, 28, 38)],
        mane_ramp=[(74, 70, 82), (48, 44, 54), (26, 22, 30)],
        saddle_col=(172, 54, 52),
        blaze=True
    )
    black_sheet.save(os.path.join(OUT_DIR, 'animal_horse_black.png'))

    print('Characters, work action sheets, volumetric sheep, and 3 horse spritesheets built.')


if __name__ == '__main__':
    build_all()
