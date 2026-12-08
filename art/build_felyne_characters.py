"""Builds all 16 Purely Felyne Folk (Monster Hunter Palico-inspired child-sized cat people)
villagers, 6 custom 32x32 craft-action spritesheets, and 2 iconic companion critters
(Striped Hearth-Piglet & Plump Delivery Owlet) in crisp Super Retro World pixel art.
"""
import os
import sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from art.build_characters import add_1px_outline

OUT_DIR = os.path.join(ROOT, 'app', 'assets')


def _ramp(rgb):
    """Returns a 3-tone (dark, base, light) RGBA color ramp."""
    r, g, b = rgb
    d = (max(0, int(r * 0.68)), max(0, int(g * 0.68)), max(0, int(b * 0.72)), 255)
    m = (r, g, b, 255)
    l = (min(255, int(r * 1.22 + 14)), min(255, int(g * 1.22 + 14)), min(255, int(b * 1.18 + 12)), 255)
    return d, m, l


def _make_cell_canvas():
    return Image.new('RGBA', (16, 20), (0, 0, 0, 0))


def make_felyne_sheet(
    coat='tabby',           # 'tabby' | 'calico' | 'tuxedo' | 'siamese' | 'silver_lynx' | 'snow'
    eye_rgb=(92, 198, 96),
    tunic_rgb=(132, 92, 58),
    trim_rgb=(224, 182, 86),
    boot_rgb=None,          # None = cute furry paws, else leather boot RGB
    apron_rgb=None,
    neckerchief_rgb=None,
    cape_rgb=None,
    headgear='none',        # 'none' | 'chef_hat' | 'bandana' | 'goggles' | 'straw_hat'
    bandana_rgb=(212, 62, 54),
    has_bell=False,
    has_satchel=False,
    has_spectacles=False,
    tiny_kit=False,         # Extra-tiny kitten stature!
):
    """Creates a crisp 48x80 (3 cols x 4 rows of 16x20) SRW-compatible child-sized
    Felyne (Palico) villager spritesheet with upright cat ears, coat-specific fur
    markings, sparkling feline eyes, cozy outfits, and a wagging curled cat tail."""
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    OUT = (34, 24, 28, 255)

    # Coat palette presets (fur base, dark marking/stripe, muzzle/belly, ear inner, tail tip)
    if coat == 'tabby':
        F_D, F_B, F_L = _ramp((224, 142, 64))
        MARK = (158, 82, 32, 255)
        MUZ = (250, 236, 208, 255)
        EAR_IN = (242, 168, 162, 255)
        NOSE = (212, 114, 118, 255)
        PAW = MUZ
        TAIL_TIP = MUZ
    elif coat == 'calico':
        F_D, F_B, F_L = _ramp((242, 232, 214))
        MARK = (224, 128, 52, 255)      # warm ginger patch
        MARK2 = (66, 58, 62, 255)       # charcoal patch
        MUZ = (252, 246, 234, 255)
        EAR_IN = (244, 174, 168, 255)
        NOSE = (218, 124, 128, 255)
        PAW = MUZ
        TAIL_TIP = MARK
    elif coat == 'tuxedo':  # Classic Monster Hunter Melynx!
        F_D, F_B, F_L = _ramp((64, 60, 72))
        MARK = (44, 40, 52, 255)
        MUZ = (246, 244, 240, 255)
        EAR_IN = (182, 128, 134, 255)
        NOSE = (218, 134, 140, 255)
        PAW = MUZ
        TAIL_TIP = MUZ
    elif coat == 'siamese':
        F_D, F_B, F_L = _ramp((232, 214, 184))
        MARK = (104, 72, 54, 255)       # chocolate-point mask/ears/tail/paws
        MUZ = (118, 84, 64, 255)
        EAR_IN = (166, 118, 102, 255)
        NOSE = (68, 44, 36, 255)
        PAW = MARK
        TAIL_TIP = MARK
    elif coat == 'silver_lynx':
        F_D, F_B, F_L = _ramp((164, 174, 188))
        MARK = (102, 114, 132, 255)
        MUZ = (232, 238, 244, 255)
        EAR_IN = (224, 164, 168, 255)
        NOSE = (176, 112, 122, 255)
        PAW = MUZ
        TAIL_TIP = MARK
    else:  # 'snow'
        F_D, F_B, F_L = _ramp((242, 240, 236))
        MARK = (214, 208, 204, 255)
        MUZ = (255, 254, 250, 255)
        EAR_IN = (246, 178, 178, 255)
        NOSE = (228, 142, 146, 255)
        PAW = MUZ
        TAIL_TIP = F_L

    EYE_B = (*eye_rgb, 255)
    EYE_GLINT = (254, 254, 248, 255)
    PUPIL = (28, 22, 26, 255)

    T_D, T_B, T_L = _ramp(tunic_rgb)
    TRIM = (*trim_rgb, 255)
    APRON = (*apron_rgb, 255) if apron_rgb else None
    APRON_D = _ramp(apron_rgb)[0] if apron_rgb else None
    NECK = (*neckerchief_rgb, 255) if neckerchief_rgb else None
    NECK_D = _ramp(neckerchief_rgb)[0] if neckerchief_rgb else None
    CAPE_D, CAPE_B, CAPE_L = _ramp(cape_rgb) if cape_rgb else (None, None, None)
    BOOT_D, BOOT_B, BOOT_L = _ramp(boot_rgb) if boot_rgb else (F_D, PAW, MUZ)
    BAND_D, BAND_B, BAND_L = _ramp(bandana_rgb)

    for row in range(4):
        for col in range(3):
            cell = _make_cell_canvas()
            px = cell.load()
            bob = 1 if col in (0, 2) else 0
            extra_y = 1 if tiny_kit else 0
            # Child-sized vertical placement (matching Elven child & Mycelin height!)
            y_head = 6 + bob + extra_y
            y_body = 14 + (1 if tiny_kit else 0)
            flip_x = (row == 2)

            def p(x, y, c):
                xx = 15 - x if flip_x else x
                if 1 <= xx <= 14 and 1 <= y <= 18:
                    px[xx, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            # ------------------------------------------------------------------
            # 1. EXPRESSIVE CURLED FELINE TAIL (wagging across walk frames!)
            # ------------------------------------------------------------------
            tail_wag = -1 if col == 0 else (0 if col == 1 else 1)
            if row == 0:
                p(12, 16 + (0 if col == 1 else -1), F_D)
                p(13, 15 + (0 if col == 2 else -1), MARK if coat == 'tabby' else F_B)
                p(13, 14 + (0 if col == 2 else -1), TAIL_TIP)
            elif row in (1, 2):
                p(10, 16, F_D)
                p(11, 16, F_B); p(12, 16, MARK if coat in ('tabby', 'silver_lynx') else F_D)
                p(12, 15, F_B); p(13, 15 + min(0, tail_wag), F_L)
                p(13, 14 + tail_wag, TAIL_TIP); p(12, 14 + tail_wag, TAIL_TIP)

            # ------------------------------------------------------------------
            # 2. COMPACT CHILD-SIZED BODY, PAWS & COZY PALICO OUTFIT
            # ------------------------------------------------------------------
            if row in (0, 3):  # Front & Back
                rect(5, y_body, 10, 16, T_B)
                rect(5, y_body, 6, 16, T_L)
                rect(9, y_body, 10, 16, T_D)
                rect(5, 16, 10, 16, TRIM)

                # Short arms with cute furry paws
                arm_l = 15 + (1 if col == 0 else 0)
                arm_r = 15 + (1 if col == 2 else 0)
                p(4, arm_l - 1, T_L if cape_rgb is None else CAPE_B)
                p(4, arm_l, F_B); p(4, arm_l + 1, PAW)
                p(11, arm_r - 1, T_D if cape_rgb is None else CAPE_D)
                p(11, arm_r, F_B); p(11, arm_r + 1, PAW)

                if row == 0:
                    # Fluffy chest tuft peeking at collar
                    p(7, y_body, MUZ); p(8, y_body, MUZ)
                    if APRON:
                        rect(6, y_body + 1, 9, 17, APRON)
                        p(6, 17, APRON_D); p(9, 17, APRON_D)
                    if has_satchel:
                        p(5, y_body, (124, 78, 44, 255))
                        p(6, y_body + 1, (152, 98, 54, 255))
                        p(9, 16, (176, 122, 62, 255)); p(10, 17, (132, 84, 44, 255))
                    if cape_rgb:
                        rect(4, y_body, 11, y_body + 1, CAPE_B)
                        p(5, y_body, CAPE_L); p(6, y_body, CAPE_L)
                        p(10, y_body + 1, CAPE_D); p(11, y_body + 1, CAPE_D)
                        p(7, y_body, TRIM); p(8, y_body, TRIM)
                    if NECK:
                        rect(5, y_body, 10, y_body, NECK)
                        p(7, y_body + 1, NECK_D); p(8, y_body + 1, NECK)
                    if has_bell:
                        rect(5, y_body, 10, y_body, (206, 56, 52, 255))
                        p(7, y_body + 1, (254, 224, 96, 255))
                        p(8, y_body + 1, (214, 162, 46, 255))
                else:
                    if cape_rgb:
                        rect(4, y_body, 11, 16, CAPE_B)
                        rect(5, y_body, 7, 15, CAPE_L)
                        rect(9, y_body + 1, 11, 16, CAPE_D)
                    elif NECK:
                        rect(6, y_body, 9, y_body, NECK_D)

                # Short bouncy legs & paws/boots planted at y=18
                if col == 0:
                    p(5, 17, BOOT_B); p(6, 17, BOOT_L); p(5, 18, BOOT_D); p(6, 18, BOOT_B)
                    p(9, 17, BOOT_D); p(10, 17, BOOT_D)
                elif col == 1:
                    p(5, 17, BOOT_L); p(6, 17, BOOT_B); p(5, 18, BOOT_D); p(6, 18, BOOT_B)
                    p(9, 17, BOOT_B); p(10, 17, BOOT_D); p(9, 18, BOOT_B); p(10, 18, BOOT_D)
                else:
                    p(5, 17, BOOT_D); p(6, 17, BOOT_D)
                    p(9, 17, BOOT_L); p(10, 17, BOOT_B); p(9, 18, BOOT_B); p(10, 18, BOOT_D)

            else:  # Side views (Left = row 1, Right = row 2 via flip_x)
                rect(5, y_body, 10, 16, T_B)
                rect(5, y_body, 7, 16, T_L)
                rect(9, y_body, 10, 16, T_D)
                rect(5, 16, 10, 16, TRIM)
                if APRON:
                    rect(5, y_body + 1, 7, 17, APRON)
                if cape_rgb:
                    rect(5, y_body, 10, y_body + 1, CAPE_B)
                    p(6, y_body, CAPE_L); p(10, y_body + 1, CAPE_D)
                if NECK:
                    rect(5, y_body, 8, y_body, NECK)
                if has_bell:
                    p(5, y_body + 1, (254, 224, 96, 255))

                arm_x = 6 if col == 0 else (7 if col == 1 else 8)
                p(arm_x, 15, T_L); p(arm_x, 16, PAW)

                if col == 0:
                    p(5, 17, BOOT_L); p(5, 18, BOOT_B); p(6, 18, BOOT_D)
                    p(9, 17, BOOT_D); p(10, 18, BOOT_D)
                elif col == 1:
                    p(6, 17, BOOT_L); p(7, 17, BOOT_B); p(8, 17, BOOT_D)
                    p(6, 18, BOOT_B); p(7, 18, BOOT_B); p(8, 18, BOOT_D)
                else:
                    p(4, 18, BOOT_B); p(5, 17, BOOT_B)
                    p(8, 17, BOOT_L); p(9, 18, BOOT_B); p(10, 18, BOOT_D)

            # ------------------------------------------------------------------
            # 3. PLUSH CAT HEAD, UPRIGHT TRIANGULAR EARS & COAT MARKINGS
            # ------------------------------------------------------------------
            if row == 0:  # Facing down
                # Round plush feline head (x=4..11, y=y_head+1..y_head+7)
                rect(4, y_head + 1, 11, y_head + 6, F_B)
                rect(5, y_head + 1, 10, y_head + 3, F_L)
                rect(5, y_head + 7, 10, y_head + 7, F_B)
                p(4, y_head + 6, F_D); p(11, y_head + 6, F_D)
                # Fluffy cheek fur tufts on sides!
                p(3, y_head + 5, F_L); p(12, y_head + 5, F_D)

                # Upright pointed cat ears! (Left x=3..5, Right x=10..12, y=y_head-2..y_head+1)
                p(3, y_head - 2, F_L); p(4, y_head - 1, F_B); p(3, y_head - 1, F_L)
                p(3, y_head + 0, F_B); p(4, y_head + 0, EAR_IN); p(5, y_head + 0, F_B)
                p(12, y_head - 2, F_L); p(11, y_head - 1, F_B); p(12, y_head - 1, F_D)
                p(12, y_head + 0, F_D); p(11, y_head + 0, EAR_IN); p(10, y_head + 0, F_B)

                # Coat-specific fur markings!
                if coat in ('tabby', 'silver_lynx'):
                    # Classic forehead M-stripes + cheek tabby ticks
                    p(7, y_head + 1, MARK); p(8, y_head + 1, MARK)
                    p(6, y_head + 2, MARK); p(9, y_head + 2, MARK)
                    p(4, y_head + 4, MARK); p(11, y_head + 4, MARK)
                elif coat == 'calico':
                    # Orange patch over left ear/brow + charcoal patch over right ear/cheek!
                    p(3, y_head - 2, MARK); p(3, y_head - 1, MARK); p(4, y_head + 1, MARK); p(5, y_head + 1, MARK); p(4, y_head + 2, MARK)
                    p(12, y_head - 2, MARK2); p(12, y_head - 1, MARK2); p(11, y_head + 1, MARK2); p(10, y_head + 1, MARK2)
                elif coat == 'siamese':
                    # Dark chocolate points on ears and center face mask!
                    p(3, y_head - 2, MARK); p(3, y_head - 1, MARK); p(4, y_head - 1, MARK)
                    p(12, y_head - 2, MARK); p(12, y_head - 1, MARK); p(11, y_head - 1, MARK)
                    rect(5, y_head + 4, 10, y_head + 6, MARK)

                # Sparkling Palico cat eyes!
                p(5, y_head + 3, EYE_GLINT); p(6, y_head + 3, PUPIL)
                p(5, y_head + 4, EYE_B);     p(6, y_head + 4, PUPIL)
                p(9, y_head + 3, PUPIL);     p(10, y_head + 3, EYE_GLINT)
                p(9, y_head + 4, PUPIL);     p(10, y_head + 4, EYE_B)

                # Plump pale feline muzzle & cute button nose (:3)
                rect(5, y_head + 5, 10, y_head + 6, MUZ)
                p(6, y_head + 7, MUZ); p(7, y_head + 7, MUZ); p(8, y_head + 7, MUZ); p(9, y_head + 7, MUZ)
                p(7, y_head + 5, NOSE); p(8, y_head + 5, NOSE)

                if has_spectacles:
                    SPEC = (242, 210, 102, 255)
                    p(4, y_head + 3, SPEC); p(7, y_head + 3, SPEC)
                    p(8, y_head + 3, SPEC); p(11, y_head + 3, SPEC)

            elif row in (1, 2):  # Side profile (Left, or Right via flip_x)
                rect(4, y_head + 1, 11, y_head + 6, F_B)
                rect(4, y_head + 1, 8, y_head + 4, F_L)
                rect(10, y_head + 2, 11, y_head + 6, F_D)
                rect(5, y_head + 7, 10, y_head + 7, F_B)
                # Upright pointed cat ear atop crown (slightly angled back)
                p(7, y_head - 2, F_L); p(8, y_head - 2, F_B)
                p(6, y_head - 1, F_L); p(7, y_head - 1, EAR_IN); p(8, y_head - 1, F_B)
                p(6, y_head + 0, F_B); p(7, y_head + 0, EAR_IN); p(8, y_head + 0, F_D)
                # Coat markings on side
                if coat in ('tabby', 'silver_lynx'):
                    p(8, y_head + 1, MARK); p(9, y_head + 2, MARK); p(10, y_head + 4, MARK)
                elif coat == 'calico':
                    p(7, y_head - 2, MARK); p(8, y_head - 1, MARK); p(9, y_head + 1, MARK2); p(10, y_head + 2, MARK2)
                elif coat == 'siamese':
                    p(7, y_head - 2, MARK); p(8, y_head - 2, MARK); p(8, y_head - 1, MARK)
                    rect(4, y_head + 4, 6, y_head + 6, MARK)
                # Cute protruding cat snout + button nose!
                p(3, y_head + 5, NOSE); p(3, y_head + 6, MUZ); p(4, y_head + 5, MUZ); p(4, y_head + 6, MUZ); p(5, y_head + 6, MUZ)
                # Sparkling side cat eye
                p(4, y_head + 3, PUPIL); p(5, y_head + 3, EYE_GLINT)
                p(4, y_head + 4, PUPIL); p(5, y_head + 4, EYE_B)

            else:  # Facing up (back of plush cat head + upright ears + wagging tail!)
                rect(4, y_head + 1, 11, y_head + 6, F_B)
                rect(5, y_head + 7, 10, y_head + 7, F_B)
                rect(5, y_head + 1, 9, y_head + 4, F_L)
                rect(10, y_head + 2, 11, y_head + 6, F_D)
                # Upright pointed cat ears from behind
                p(3, y_head - 2, F_L); p(3, y_head - 1, F_B); p(4, y_head - 1, F_B); p(3, y_head + 0, F_B); p(4, y_head + 0, F_D)
                p(12, y_head - 2, F_L); p(12, y_head - 1, F_D); p(11, y_head - 1, F_B); p(12, y_head + 0, F_D); p(11, y_head + 0, F_D)
                if coat in ('tabby', 'silver_lynx'):
                    p(6, y_head + 2, MARK); p(9, y_head + 2, MARK)
                    p(7, y_head + 4, MARK); p(8, y_head + 4, MARK)
                elif coat == 'calico':
                    rect(4, y_head + 1, 6, y_head + 3, MARK)
                    rect(9, y_head + 2, 11, y_head + 4, MARK2)
                elif coat == 'siamese':
                    p(3, y_head - 2, MARK); p(3, y_head - 1, MARK); p(12, y_head - 2, MARK); p(12, y_head - 1, MARK)
                # Wagging plush cat tail centered on lower back!
                tx = 7 + tail_wag
                p(tx, 17, F_D); p(tx + 1, 17, F_B)
                p(tx, 16, MARK if coat == 'tabby' else F_B); p(tx + 1, 16, F_L)
                p(tx + (1 if tail_wag >= 0 else 0), 15, TAIL_TIP)

            # ------------------------------------------------------------------
            # 4. OPTIONAL COZY PALICO HEADGEAR (ears stay proudly visible!)
            # ------------------------------------------------------------------
            if headgear == 'chef_hat':
                W_HI = (255, 254, 248, 255)
                W_B = (238, 234, 224, 255)
                W_D = (196, 190, 178, 255)
                # Cute mini Palico canteen toque perched right between the cat ears!
                rect(6, y_head - 2, 9, y_head - 2, W_HI)
                rect(5, y_head - 1, 10, y_head + 0, W_B)
                p(6, y_head - 1, W_HI); p(7, y_head - 1, W_HI)
                rect(6, y_head + 1, 9, y_head + 1, W_D)
            elif headgear == 'bandana':
                rect(4, y_head + 1, 11, y_head + 1, BAND_B)
                p(5, y_head + 1, BAND_L); p(6, y_head + 1, BAND_L); p(10, y_head + 1, BAND_D)
                if row == 3:
                    p(7, y_head + 2, BAND_D); p(9, y_head + 2, BAND_B)
                elif row in (1, 2):
                    p(12, y_head + 1, BAND_B); p(12, y_head + 2, BAND_D)
            elif headgear == 'goggles' and row != 3:
                BRASS = (218, 172, 74, 255)
                LENS = (176, 240, 246, 255)
                STRAP = (88, 54, 36, 255)
                if row == 0:
                    rect(4, y_head + 1, 11, y_head + 1, STRAP)
                    p(5, y_head + 1, BRASS); p(6, y_head + 1, LENS)
                    p(9, y_head + 1, LENS); p(10, y_head + 1, BRASS)
                else:
                    rect(4, y_head + 1, 11, y_head + 1, STRAP)
                    p(4, y_head + 1, BRASS); p(5, y_head + 1, LENS)
            elif headgear == 'straw_hat':
                ST_L = (244, 214, 126, 255)
                ST_B = (216, 176, 84, 255)
                ST_D = (168, 126, 52, 255)
                # Cozy farmer straw crown between ears + wide sun-brim
                rect(6, y_head - 1, 9, y_head + 0, ST_L)
                rect(5, y_head + 0, 10, y_head + 0, (196, 72, 58, 255))  # red ribbon!
                rect(2, y_head + 1, 13, y_head + 1, ST_B)
                p(3, y_head + 1, ST_L); p(4, y_head + 1, ST_L); p(12, y_head + 1, ST_D); p(13, y_head + 1, ST_D)

            cell = add_1px_outline(cell, OUT)
            out.alpha_composite(cell, (col * 16, row * 20))

    return out


def make_felyne_action_sheet(walk_sheet, action_kind):
    """Builds a 96x128 (3 cols x 4 rows of 32x32) custom Palico work-action sheet:
      - 'ladle'   : Bento stirring with a giant wooden canteen soup ladle + steam
      - 'hammer'  : Flint forging with a chunky smithing hammer + orange-gold sparks
      - 'fish'    : Barley casting a bamboo fishing rod
      - 'lantern' : Miso holding up a warm glowing scouting lantern
      - 'lute'    : Clover strumming a miniature wooden lute + musical notes
      - 'water'   : Peaches pouring water from a copper watering can
    """
    out = Image.new('RGBA', (96, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    OUT = (34, 24, 28, 255)

    for row in range(4):
        for col in range(3):
            ox, oy = col * 32, row * 32
            src_col = 1 if col == 0 else (0 if col == 1 else 2)
            cell = walk_sheet.crop((src_col * 16, row * 20, (src_col + 1) * 16, (row + 1) * 20))
            bob = 1 if col == 1 else 0
            bx, by = ox + 8, oy + 6 + bob
            out.alpha_composite(cell, (bx, by))
            shift = 0 if col == 0 else (1 if col == 1 else -1)

            if action_kind == 'ladle':
                WOOD_L = (204, 142, 78, 255)
                BOWL = (172, 108, 56, 255)
                STEAM = (248, 244, 224, 220)
                lx = bx + 13 + shift if row != 1 else bx - 2 + shift
                if row in (0, 3):
                    d.line([(lx, by + 6), (lx, by + 18)], fill=OUT, width=3)
                    d.line([(lx, by + 6), (lx, by + 17)], fill=WOOD_L)
                    d.ellipse([lx - 2, by + 3, lx + 2, by + 7], fill=BOWL, outline=OUT)
                else:
                    hx = bx + 4 if row == 1 else bx + 11
                    d.line([(hx, by + 15), (lx, by + 8)], fill=OUT, width=3)
                    d.line([(hx, by + 15), (lx, by + 8)], fill=WOOD_L)
                    d.ellipse([lx - 2, by + 5, lx + 2, by + 9], fill=BOWL, outline=OUT)
                if col != 0 and row != 3:
                    d.point((lx - 1, by + 1), fill=STEAM)
                    d.point((lx + 1, by + 2 - col), fill=STEAM)

            elif action_kind == 'hammer':
                HANDLE = (164, 104, 54, 255)
                IRON = (172, 184, 198, 255)
                SPARK = (254, 186, 62, 255)
                if row == 1:
                    hx, hy = bx - 3, by + 11 + shift * 2
                    d.line([(bx + 4, by + 15), (hx, hy)], fill=OUT, width=3)
                    d.line([(bx + 4, by + 15), (hx, hy)], fill=HANDLE)
                    d.rectangle([hx - 2, hy - 2, hx + 1, hy + 1], fill=IRON, outline=OUT)
                else:
                    hx, hy = bx + 16, by + 11 + shift * 2
                    d.line([(bx + 11, by + 15), (hx, hy)], fill=OUT, width=3)
                    d.line([(bx + 11, by + 15), (hx, hy)], fill=HANDLE)
                    d.rectangle([hx - 1, hy - 2, hx + 2, hy + 1], fill=IRON, outline=OUT)
                if col == 2:
                    d.point((hx, hy - 4), fill=(255, 246, 184, 255))
                    d.point((hx + (2 if row != 1 else -2), hy - 3), fill=SPARK)

            elif action_kind == 'fish':
                ROD = (214, 168, 88, 255)
                dip = 0 if col == 0 else (2 if col == 1 else -2)
                if row == 0:
                    d.line([(bx + 11, by + 14), (bx + 15, by + 23 + max(0, dip))], fill=OUT, width=3)
                    d.line([(bx + 11, by + 14), (bx + 15, by + 23 + max(0, dip))], fill=ROD)
                elif row == 1:
                    d.line([(bx + 3, by + 14), (ox + 1, by + 8 + dip)], fill=OUT, width=3)
                    d.line([(bx + 3, by + 14), (ox + 1, by + 8 + dip)], fill=ROD)
                elif row == 2:
                    d.line([(bx + 12, by + 14), (ox + 30, by + 8 + dip)], fill=OUT, width=3)
                    d.line([(bx + 12, by + 14), (ox + 30, by + 8 + dip)], fill=ROD)
                else:
                    d.line([(bx + 12, by + 12), (bx + 15, oy + 2 + max(0, dip))], fill=OUT, width=3)
                    d.line([(bx + 12, by + 12), (bx + 15, oy + 2 + max(0, dip))], fill=ROD)

            elif action_kind == 'lantern':
                BRASS = (186, 138, 62, 255)
                FLAME = (254, 224, 108, 255)
                HALO = (254, 204, 86, 95)
                lx = bx + 14 if row in (0, 2, 3) else bx - 3
                ly = by + 13 + (1 if col == 1 else 0)
                d.ellipse([lx - 3, ly - 2, lx + 3, ly + 4], fill=HALO)
                d.line([(lx, ly - 3), (lx, ly - 2)], fill=OUT)
                d.rectangle([lx - 1, ly - 1, lx + 1, ly + 3], fill=FLAME, outline=OUT)
                d.line([(lx - 1, ly - 1), (lx + 1, ly - 1)], fill=BRASS)
                d.line([(lx - 1, ly + 3), (lx + 1, ly + 3)], fill=BRASS)
                d.point((lx, ly + 1), fill=(255, 254, 236, 255))

            elif action_kind == 'lute':
                LUTE = (196, 132, 66, 255)
                NOTE = (254, 228, 114, 255)
                cx = bx + 8 if row == 0 else (bx + 4 if row == 1 else bx + 11)
                cy = by + 15
                if row != 3:
                    d.ellipse([cx - 2, cy - 1, cx + 2, cy + 3], fill=LUTE, outline=OUT)
                    d.line([(cx + 2, cy - 1), (cx + 5, cy - 4)], fill=OUT, width=2)
                    d.line([(cx + 2, cy - 1), (cx + 5, cy - 4)], fill=(142, 86, 44, 255))
                if col != 0:
                    d.point((cx + 4, cy - 8 - col), fill=NOTE)
                    d.point((cx + 5, cy - 8 - col), fill=NOTE)
                    d.point((cx + 5, cy - 7 - col), fill=NOTE)

            elif action_kind == 'water':
                CAN = (204, 128, 72, 255)
                DROP = (114, 214, 252, 255)
                cx = bx + 13 if row in (0, 2, 3) else bx - 3
                cy = by + 14 + shift
                d.rectangle([cx - 2, cy, cx + 2, cy + 3], fill=CAN, outline=OUT)
                if col != 0:
                    dx = cx + 4 if row in (0, 2, 3) else cx - 4
                    d.point((dx, cy + 2), fill=DROP)
                    d.point((dx + (1 if row != 1 else -1), cy + 4), fill=DROP)
                    d.point((dx, cy + 5), fill=(214, 246, 255, 255))

    return out


def make_poogie_piglet_sheet():
    """Builds a 72x96 (3 cols x 4 rows of 24x24) volumetric 5-tone Striped Hearth-Piglet
    (Poogie!) sheet (col 0 = idle, cols 1-2 = bouncy 4-hoof trot matching VillageHorse.qml)."""
    out = Image.new('RGBA', (72, 96), (0, 0, 0, 0))
    OUT = (34, 22, 26, 255)
    P_SH, P_D, P_B, P_L, P_HI = (158, 92, 94, 255), (206, 132, 130, 255), (238, 168, 162, 255), (252, 202, 194, 255), (255, 232, 224, 255)
    SNOUT, SNOUT_D = (224, 128, 136, 255), (156, 78, 86, 255)
    HOOF = (66, 46, 44, 255)
    SR_D, SR_B, SR_L = (156, 42, 42, 255), (204, 62, 56, 255), (234, 96, 86, 255)
    SW_D, SW_B, SW_L = (206, 198, 182, 255), (242, 236, 222, 255), (255, 252, 244, 255)
    EYE = (26, 20, 24, 255)

    for row in range(4):
        for col in range(3):
            cell = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
            px = cell.load()
            bob = 1 if col == 1 else 0
            flip_x = (row == 2)

            def p(x, y, c):
                xx = 23 - x if flip_x else x
                if 1 <= xx <= 22 and 1 <= y <= 22:
                    px[xx, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            if row in (1, 2):  # Side trotting profile
                # Plump rounded piglet body wearing shaded striped Poogie sweater!
                rect(8, 9 + bob, 16, 16 + bob, P_B)
                rect(7, 10 + bob, 17, 15 + bob, P_B)
                for xx in range(9, 17):
                    is_red = (xx % 2 == 0)
                    for yy in range(9 + bob, 17 + bob):
                        if yy == 9 + bob and (xx == 9 or xx == 16):
                            continue
                        if yy == 16 + bob and (xx == 9 or xx == 16):
                            continue
                        if yy <= 11 + bob:
                            c = SR_L if is_red else SW_L
                        elif yy <= 14 + bob:
                            c = SR_B if is_red else SW_B
                        else:
                            c = SR_D if is_red else SW_D
                        p(xx, yy, c)
                # Rounded piglet head, sunlit forehead, floppy ear & button snout
                rect(5, 9 + bob, 9, 15 + bob, P_B)
                rect(5, 9 + bob, 8, 12 + bob, P_L)
                p(6, 10 + bob, P_HI); p(7, 10 + bob, P_HI)
                p(5, 15 + bob, P_D); p(6, 15 + bob, P_D); p(8, 15 + bob, P_D)
                p(7, 8 + bob, P_L); p(8, 8 + bob, P_B); p(8, 9 + bob, P_D)  # perky ear
                p(4, 12 + bob, SNOUT); p(4, 13 + bob, SNOUT); p(4, 14 + bob, SNOUT_D)
                p(6, 12 + bob, EYE); p(6, 11 + bob, P_HI)
                # Cute curly piglet tail!
                p(18, 11 + bob, P_L); p(19, 10 + bob, P_B); p(19, 11 + bob, P_D)
                # 4-hoof animated trot (col 0 = neutral, col 1/2 = alternating stride)
                if col == 0:
                    p(7, 17, P_B); p(7, 18, HOOF); p(9, 17, P_D); p(9, 18, HOOF)
                    p(14, 17, P_D); p(14, 18, HOOF); p(16, 17, P_B); p(16, 18, HOOF)
                elif col == 1:
                    p(6, 17, P_L); p(6, 18, HOOF); p(9, 17, P_D)
                    p(13, 17, P_D); p(13, 18, HOOF); p(16, 17, P_B); p(17, 18, HOOF)
                else:
                    p(8, 17, P_L); p(8, 18, HOOF); p(10, 17, P_D); p(10, 18, HOOF)
                    p(14, 17, P_B); p(14, 18, HOOF); p(16, 17, P_D)

            elif row == 0:  # Front view
                rect(8, 9 + bob, 15, 16 + bob, P_B)
                rect(9, 8 + bob, 14, 12 + bob, P_L)
                p(10, 9 + bob, P_HI); p(11, 9 + bob, P_HI)
                rect(9, 15 + bob, 14, 16 + bob, P_D)
                # Striped sweater peeking on rounded shoulders
                p(8, 13 + bob, SR_B); p(15, 13 + bob, SR_B)
                p(8, 14 + bob, SW_B); p(15, 14 + bob, SW_B)
                p(8, 15 + bob, SR_D); p(15, 15 + bob, SR_D)
                # Perky ears
                p(8, 7 + bob, P_L); p(9, 7 + bob, P_B); p(8, 8 + bob, P_B)
                p(15, 7 + bob, P_L); p(14, 7 + bob, P_B); p(15, 8 + bob, P_B)
                # Eyes & shaded oval snout
                p(9, 11 + bob, EYE); p(14, 11 + bob, EYE)
                rect(10, 12 + bob, 13, 14 + bob, SNOUT)
                p(11, 13 + bob, SNOUT_D); p(12, 13 + bob, SNOUT_D)
                p(9, 17 + (0 if col != 1 else -1), P_B); p(9, 18 + (0 if col != 1 else -1), HOOF)
                p(14, 17 + (0 if col != 2 else -1), P_B); p(14, 18 + (0 if col != 2 else -1), HOOF)

            else:  # Back view (rounded striped sweater + curly tail!)
                rect(9, 8 + bob, 14, 16 + bob, P_B)
                rect(8, 9 + bob, 15, 15 + bob, P_B)
                for yy in range(9 + bob, 16 + bob):
                    is_red = (yy % 2 == 0)
                    for xx in range(8, 16):
                        c = (SR_L if xx < 11 else (SR_D if xx > 13 else SR_B)) if is_red else (SW_L if xx < 11 else (SW_D if xx > 13 else SW_B))
                        p(xx, yy, c)
                p(8, 7 + bob, P_B); p(15, 7 + bob, P_B)
                tx = 11 + (0 if col == 0 else (-1 if col == 1 else 1))
                p(tx, 13 + bob, P_L); p(tx + 1, 12 + bob, P_HI); p(tx + 1, 13 + bob, P_D)
                p(9, 17 + (0 if col != 1 else -1), HOOF); p(14, 17 + (0 if col != 2 else -1), HOOF)

            cell = add_1px_outline(cell, OUT)
            out.alpha_composite(cell, (col * 24, row * 24))
    return out


def make_delivery_owlet_sheet():
    """Builds a 48x80 (3 cols x 4 rows of 16x20 — EXACT VillageWildlife.qml format!)
    4-directional swooping Delivery Owlet (Cohoot!) sheet with ZERO frame doubling!"""
    out = Image.new('RGBA', (48, 80), (0, 0, 0, 0))
    OUT = (34, 24, 26, 255)
    B_D, B_B, B_L = (106, 70, 44, 255), (158, 110, 68, 255), (206, 156, 104, 255)
    CREAM, CREAM_D = (248, 238, 214, 255), (214, 198, 168, 255)
    BEAK = (244, 186, 56, 255)
    RIBBON = (206, 58, 52, 255)
    EYE = (26, 20, 24, 255)

    for row in range(4):
        for col in range(3):
            cell = Image.new('RGBA', (16, 20), (0, 0, 0, 0))
            px = cell.load()
            flip_x = (row == 2)
            # col 0 = glide/perched wings tucked, col 1 = wings swept wide/up, col 2 = wings swept down!

            def p(x, y, c):
                xx = 15 - x if flip_x else x
                if 1 <= xx <= 14 and 1 <= y <= 18:
                    px[xx, y] = c

            def rect(x0, y0, x1, y1, c):
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        p(xx, yy, c)

            if row == 0:  # Swooping Down (facing viewer)
                rect(6, 6, 9, 13, B_B)
                rect(6, 9, 9, 13, CREAM)
                p(6, 5, B_L); p(9, 5, B_L)  # cute owl ear-tufts
                p(7, 6, B_L); p(8, 6, B_L)
                rect(6, 7, 9, 8, CREAM)
                p(6, 7, EYE); p(9, 7, EYE)
                p(7, 8, BEAK); p(8, 8, BEAK)
                p(7, 9, RIBBON); p(8, 9, RIBBON)
                p(6, 14, B_D); p(9, 14, B_D)
                if col == 0:  # perched/tucked glide
                    rect(4, 8, 5, 12, B_B); p(4, 8, B_L); p(4, 12, B_D)
                    rect(10, 8, 11, 12, B_B); p(11, 8, B_L); p(11, 12, B_D)
                elif col == 1:  # broad upstroke!
                    for dx in range(1, 5):
                        wy = 8 - (dx // 2)
                        p(6 - dx, wy, B_L); p(6 - dx, wy + 1, B_B); p(6 - dx, wy + 2, B_D)
                        p(9 + dx, wy, B_L); p(9 + dx, wy + 1, B_B); p(9 + dx, wy + 2, B_D)
                else:  # powerful downstroke!
                    for dx in range(1, 5):
                        wy = 8 + (dx // 2)
                        p(6 - dx, wy, B_L); p(6 - dx, wy + 1, B_B); p(6 - dx, wy + 2, B_D)
                        p(9 + dx, wy, B_L); p(9 + dx, wy + 1, B_B); p(9 + dx, wy + 2, B_D)

            elif row in (1, 2):  # Side profile swooping Left (or Right mirrored!)
                # Streamlined round owlet head & body facing left
                rect(4, 8, 11, 12, B_B)
                rect(5, 8, 9, 10, B_L)
                rect(5, 11, 9, 12, CREAM)
                p(10, 11, CREAM_D); p(12, 10, B_D); p(13, 10, B_D); p(12, 11, B_B)  # feathered tail
                p(5, 7, B_L); p(6, 7, B_B)  # ear tuft
                p(3, 10, BEAK)              # golden beak pointing left
                p(5, 9, CREAM); p(4, 9, EYE)
                p(6, 11, RIBBON)            # courier ribbon
                if col == 0:  # tucked wing
                    rect(7, 9, 10, 11, B_D); p(8, 9, B_L)
                elif col == 1:  # high soaring wing!
                    rect(7, 5, 10, 9, B_B); rect(8, 4, 10, 7, B_L); p(11, 6, B_D)
                else:  # swept-down wing!
                    rect(7, 10, 10, 14, B_B); rect(8, 11, 10, 15, B_D); p(7, 10, B_L)

            else:  # Flying Up (back view)
                rect(6, 6, 9, 14, B_B)
                rect(7, 6, 8, 11, B_L)
                rect(6, 13, 9, 14, B_D)  # fanned tail
                p(6, 5, B_L); p(9, 5, B_L); p(7, 5, BEAK); p(8, 5, BEAK)
                if col == 0:
                    rect(4, 8, 5, 12, B_B); rect(10, 8, 11, 12, B_B)
                elif col == 1:
                    for dx in range(1, 5):
                        wy = 8 - (dx // 2)
                        p(6 - dx, wy, B_L); p(6 - dx, wy + 1, B_B); p(6 - dx, wy + 2, B_D)
                        p(9 + dx, wy, B_L); p(9 + dx, wy + 1, B_B); p(9 + dx, wy + 2, B_D)
                else:
                    for dx in range(1, 5):
                        wy = 8 + (dx // 2)
                        p(6 - dx, wy, B_L); p(6 - dx, wy + 1, B_B); p(6 - dx, wy + 2, B_D)
                        p(9 + dx, wy, B_L); p(9 + dx, wy + 1, B_B); p(9 + dx, wy + 2, B_D)

            cell = add_1px_outline(cell, OUT)
            out.alpha_composite(cell, (col * 16, row * 20))
    return out


def build_all_felyne_characters():
    """Generates all 16 child-sized Felyne villagers, 6 work-action sheets,
    and 2 companion critter sheets into app/assets/."""
    os.makedirs(OUT_DIR, exist_ok=True)

    specs = {
        'felyne_bento': dict(
            coat='tabby', eye_rgb=(88, 198, 96),
            tunic_rgb=(148, 102, 62), trim_rgb=(228, 184, 86),
            apron_rgb=(248, 242, 228), neckerchief_rgb=(216, 66, 54),
            headgear='chef_hat',
        ),
        'felyne_miso': dict(
            coat='calico', eye_rgb=(234, 168, 48),
            tunic_rgb=(116, 86, 56), trim_rgb=(214, 174, 84),
            cape_rgb=(74, 134, 78), boot_rgb=(104, 68, 44), has_satchel=True,
        ),
        'felyne_nyx': dict(
            coat='tuxedo', eye_rgb=(244, 202, 62),
            tunic_rgb=(86, 68, 98), trim_rgb=(236, 196, 84),
            has_bell=True, has_satchel=True,
        ),
        'felyne_chai': dict(
            coat='siamese', eye_rgb=(88, 182, 242),
            tunic_rgb=(114, 146, 102), trim_rgb=(238, 222, 166),
            apron_rgb=(244, 236, 218), has_spectacles=True,
        ),
        'felyne_flint': dict(
            coat='silver_lynx', eye_rgb=(82, 204, 132),
            tunic_rgb=(98, 76, 64), trim_rgb=(214, 166, 72),
            apron_rgb=(136, 92, 62), boot_rgb=(82, 58, 46), headgear='goggles',
        ),
        'felyne_mochi': dict(
            coat='snow', eye_rgb=(236, 176, 64),
            tunic_rgb=(134, 86, 128), trim_rgb=(244, 214, 118),
            cape_rgb=(156, 102, 142), has_bell=True, has_spectacles=True,
        ),
        'felyne_ginger': dict(
            coat='tabby', eye_rgb=(104, 196, 112),
            tunic_rgb=(176, 118, 68), trim_rgb=(242, 224, 174),
            apron_rgb=(250, 246, 234), neckerchief_rgb=(72, 138, 196),
        ),
        'felyne_soot': dict(
            coat='tuxedo', eye_rgb=(242, 184, 54),
            tunic_rgb=(64, 78, 106), trim_rgb=(216, 186, 94),
            cape_rgb=(54, 68, 96), boot_rgb=(68, 56, 52),
            headgear='bandana', bandana_rgb=(196, 62, 58),
        ),
        'felyne_peaches': dict(
            coat='calico', eye_rgb=(96, 188, 118),
            tunic_rgb=(84, 142, 84), trim_rgb=(238, 204, 106),
            headgear='straw_hat',
        ),
        'felyne_barley': dict(
            coat='tabby', eye_rgb=(228, 164, 52),
            tunic_rgb=(76, 118, 134), trim_rgb=(218, 188, 102),
            boot_rgb=(96, 66, 44), headgear='straw_hat',
        ),
        'felyne_cobalt': dict(
            coat='silver_lynx', eye_rgb=(96, 192, 232),
            tunic_rgb=(122, 92, 62), trim_rgb=(216, 172, 74),
            boot_rgb=(92, 64, 44), headgear='bandana', bandana_rgb=(64, 124, 186),
        ),
        'felyne_latte': dict(
            coat='siamese', eye_rgb=(84, 174, 236),
            tunic_rgb=(156, 106, 68), trim_rgb=(242, 214, 124),
            apron_rgb=(248, 238, 214), neckerchief_rgb=(214, 126, 52),
        ),
        'felyne_pepper': dict(
            coat='tuxedo', eye_rgb=(112, 214, 118),
            tunic_rgb=(132, 82, 56), trim_rgb=(234, 192, 84),
            headgear='bandana', bandana_rgb=(218, 64, 54), has_satchel=True,
        ),
        'felyne_clover': dict(
            coat='snow', eye_rgb=(86, 186, 232),
            tunic_rgb=(68, 142, 136), trim_rgb=(246, 214, 104),
            has_bell=True,
        ),
        'felyne_marmalade': dict(
            coat='calico', eye_rgb=(236, 162, 54),
            tunic_rgb=(158, 98, 66), trim_rgb=(244, 224, 176),
            apron_rgb=(250, 244, 230), neckerchief_rgb=(234, 128, 48),
        ),
        'felyne_pip': dict(
            coat='tabby', eye_rgb=(96, 212, 104),
            tunic_rgb=(88, 146, 92), trim_rgb=(248, 218, 92),
            has_bell=True, tiny_kit=True,
        ),
    }

    built = {}
    for name, kw in specs.items():
        sheet = make_felyne_sheet(**kw)
        sheet.save(os.path.join(OUT_DIR, f'{name}.png'))
        built[name] = sheet

    # ---- 6 CUSTOM 32x32 WORK-ACTION SHEETS ----
    make_felyne_action_sheet(built['felyne_bento'], 'ladle').save(
        os.path.join(OUT_DIR, 'felyne_bento_ladle.png')
    )
    make_felyne_action_sheet(built['felyne_flint'], 'hammer').save(
        os.path.join(OUT_DIR, 'felyne_flint_hammer.png')
    )
    make_felyne_action_sheet(built['felyne_barley'], 'fish').save(
        os.path.join(OUT_DIR, 'felyne_barley_fish.png')
    )
    make_felyne_action_sheet(built['felyne_miso'], 'lantern').save(
        os.path.join(OUT_DIR, 'felyne_miso_lantern.png')
    )
    make_felyne_action_sheet(built['felyne_clover'], 'lute').save(
        os.path.join(OUT_DIR, 'felyne_clover_lute.png')
    )
    make_felyne_action_sheet(built['felyne_peaches'], 'water').save(
        os.path.join(OUT_DIR, 'felyne_peaches_water.png')
    )

    # ---- 2 COMPANION CRITTER SHEETS ----
    make_poogie_piglet_sheet().save(os.path.join(OUT_DIR, 'felyne_poogie.png'))
    make_delivery_owlet_sheet().save(os.path.join(OUT_DIR, 'felyne_owlet.png'))

    print('All 16 Felyne villagers, 6 craft-action sheets, Poogie Piglet & Delivery Owlet built!')


if __name__ == '__main__':
    build_all_felyne_characters()
