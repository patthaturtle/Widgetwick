#!/usr/bin/env python3
"""Slice, chroma-key, and grade hand-painted UI sprite sheets into app/assets/ui/.

Material palette:
- Deep smoked walnut / charred bog-oak outer frames & planks (anchors cleanly against bright villages)
- Dark hammered slate / forged iron recessed wells inside buttons (breaks up wood monotony + high contrast)
- Aged cream vellum parchment for reading surfaces (with dark charcoal-sepia ink)
- Crisp brightened & de-yellowed painted icons with subtle grounded drop shadows
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ARTIFACT_DIR = "/home/turtyl/.gemini/antigravity/brain/660b2d98-f7c7-463c-a58f-a14a545ca7af"
OUT_DIR = "/home/turtyl/Village/app/assets/ui"
ICONS_DIR = os.path.join(OUT_DIR, "icons")
CONTACT_OUT = os.path.join(ARTIFACT_DIR, "scratch", "ui_assets_contact.png")

PANELS_SRC = os.path.join(ARTIFACT_DIR, "ui_panels_raw_1797892372908.jpg")
CONTROLS_SRC = os.path.join(ARTIFACT_DIR, "ui_controls_raw_1797892372865.jpg")
ICONS_SRC = os.path.join(ARTIFACT_DIR, "ui_icons_raw_1797892377522.jpg")


def chroma_key_magenta(img: Image.Image) -> Image.Image:
    """Remove pure #FF00FF magenta background with smooth edge despill."""
    rgba = np.array(img.convert("RGBA"), dtype=np.float32)
    r, g, b = rgba[..., 0], rgba[..., 1], rgba[..., 2]

    magenta_excess = np.minimum(r, b) - g
    low = 22.0
    high = 95.0
    t = np.clip((magenta_excess - low) / (high - low), 0.0, 1.0)
    alpha = (1.0 - t) * 255.0

    spill_mask = magenta_excess > 8.0
    despill_b = np.minimum(b, g + 6.0)
    fringe = alpha < 235.0
    r_new = np.where(fringe & spill_mask, np.minimum(r, g + 28.0), r)
    b_new = np.where(spill_mask, despill_b, b)

    rgba[..., 0] = np.clip(r_new, 0, 255)
    rgba[..., 1] = np.clip(g, 0, 255)
    rgba[..., 2] = np.clip(b_new, 0, 255)
    rgba[..., 3] = np.where(alpha < 12.0, 0.0, np.clip(alpha, 0, 255))

    return Image.fromarray(rgba.astype(np.uint8), "RGBA")


def crop_tight(img: Image.Image, alpha_thresh: int = 24, pad: int = 0) -> Image.Image:
    arr = np.array(img)
    mask = arr[..., 3] >= alpha_thresh
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return img
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(img.width, int(xs.max()) + 1 + pad)
    y1 = min(img.height, int(ys.max()) + 1 + pad)
    return img.crop((x0, y0, x1, y1))


def fit_square(img: Image.Image, size: int, pad: int = 2) -> Image.Image:
    cropped = crop_tight(img, alpha_thresh=20)
    inner = size - pad * 2
    scale = min(inner / cropped.width, inner / cropped.height)
    nw = max(1, int(round(cropped.width * scale)))
    nh = max(1, int(round(cropped.height * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2), resized)
    return canvas


def resize_exact(img: Image.Image, w: int, h: int) -> Image.Image:
    cropped = crop_tight(img, alpha_thresh=24)
    return cropped.resize((w, h), Image.Resampling.LANCZOS)


def grade_smoked_walnut(img: Image.Image, lum_mult: float = 0.56, sat_mult: float = 0.72,
                        cool_shift: tuple = (0.96, 0.94, 1.00)) -> Image.Image:
    """Deepen light brown wood into rich, grounded smoked walnut / dark bog-oak."""
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    rgb = arr[..., :3]
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[..., None]
    # Reduce muddy yellow saturation slightly, deepen luminance, keep grain contrast
    rgb = lum + (rgb - lum) * sat_mult
    # Gentle S-curve contrast around darkened midtone so wood grain still pops richly
    rgb = rgb * lum_mult
    rgb[..., 0] *= cool_shift[0]
    rgb[..., 1] *= cool_shift[1]
    rgb[..., 2] *= cool_shift[2]
    arr[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def apply_slate_inlay(tile: Image.Image, inset: int = 7,
                      slate_rgb: tuple = (32, 35, 41),
                      rim_rgb: tuple = None,
                      rim_alpha: float = 0.0) -> Image.Image:
    """Recess a hand-textured dark hammered-slate well inside a smoked-walnut wooden tile.
    Gives real two-material substance (carved dark wood bezel + cool forged-slate face)
    and guarantees crisp high contrast for icons and white/ivory text."""
    arr = np.array(tile.convert("RGBA"), dtype=np.float32)
    h, w = arr.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]

    # Distance from inner box [inset .. w-inset]
    dx = np.minimum(xs, w - 1 - xs)
    dy = np.minimum(ys, h - 1 - ys)
    d = np.minimum(dx, dy).astype(np.float32)

    # Smooth mask for the recessed slate well
    well = np.clip((d - (inset - 0.5)) / 2.0, 0.0, 1.0)

    # Preserve subtle organic grain from the underlying painted wood so slate feels hand-painted, not flat CSS
    orig_lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2])
    grain = (orig_lum - np.mean(orig_lum[inset:h - inset, inset:w - inset])) * 0.28

    # Subtle vertical stone lighting gradient (slightly lighter at top, deeper at bottom)
    v_grad = (1.0 - (ys / float(h))) * 9.0 - 4.0

    # Inner recessed shadow along top & left lip of the slate well
    lip_shadow = np.where((d >= inset) & (d < inset + 2.5), -10.0, 0.0)

    slate = np.zeros_like(arr[..., :3])
    for c in range(3):
        slate[..., c] = np.clip(slate_rgb[c] + grain + v_grad + lip_shadow, 8, 255)

    # Blend recessed slate into the smoked-walnut bezel
    arr[..., :3] = arr[..., :3] * (1.0 - well[..., None]) + slate * well[..., None]

    # Optional forged metal / amber inlay rim right at the bezel-to-slate seam
    if rim_rgb is not None and rim_alpha > 0.0:
        seam = np.exp(-((d - float(inset)) ** 2) / 1.4) * rim_alpha
        for c in range(3):
            arr[..., c] = arr[..., c] * (1.0 - seam) + rim_rgb[c] * seam

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def grade_crisp_icon(ic: Image.Image, neutralize_yellow: bool = False) -> Image.Image:
    """Make painted icons pop cleanly against dark slate/walnut with a grounded shadow."""
    arr = np.array(ic.convert("RGBA"), dtype=np.float32)
    rgb = arr[..., :3]
    alpha = arr[..., 3]

    # Lift brightness and crisp contrast slightly so small 18-24px icons read immediately
    rgb = np.clip((rgb - 128.0) * 1.12 + 146.0, 0, 255)

    if neutralize_yellow:
        # Shift muddy brass/yellow-brown icons toward crisp warm silver-ivory / brushed pewter
        lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[..., None]
        # Keep just a hint of warm antique ivory (not yellow)
        silver = np.concatenate([
            np.clip(lum * 1.06 + 10, 0, 255),
            np.clip(lum * 1.03 + 8, 0, 255),
            np.clip(lum * 0.96 + 4, 0, 255),
        ], axis=-1)
        rgb = rgb * 0.25 + silver * 0.75

    arr[..., :3] = np.clip(rgb, 0, 255)
    fg = Image.fromarray(arr.astype(np.uint8), "RGBA")

    # Add a soft 1.5px dark charcoal silhouette shadow behind the icon for instant readability
    shadow_alpha = fg.split()[3].filter(ImageFilter.GaussianBlur(radius=1.2))
    shadow = Image.new("RGBA", fg.size, (8, 6, 6, 0))
    sh_arr = np.array(shadow)
    sh_arr[..., 3] = np.clip(np.array(shadow_alpha, dtype=np.float32) * 0.85, 0, 255).astype(np.uint8)
    shadow = Image.fromarray(sh_arr, "RGBA")

    out = Image.new("RGBA", fg.size, (0, 0, 0, 0))
    out.alpha_composite(shadow, (0, 1))
    out.alpha_composite(fg, (0, 0))
    return out


def main():
    os.makedirs(ICONS_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(CONTACT_OUT), exist_ok=True)

    saved = []

    # 1. Panels sheet (1:1, 2x2 grid)
    panels = chroma_key_magenta(Image.open(PANELS_SRC))
    pw, ph = panels.size
    mx, my = pw // 2, ph // 2

    # Oak & brass modal frame (128x128, corner brackets strictly inside 30px)
    # Darken ONLY the outer wood border into rich smoked walnut, keeping inner cream parchment bright & crisp!
    oak_raw = resize_exact(panels.crop((0, 0, mx, my)), 128, 128)
    oak_arr = np.array(oak_raw, dtype=np.float32)
    ys, xs = np.mgrid[0:128, 0:128]
    border_d = np.minimum(np.minimum(xs, 127 - xs), np.minimum(ys, 127 - ys))
    # Outer wood frame is border_d < 16; inner parchment is border_d >= 16
    is_wood = np.clip((17.0 - border_d) / 3.0, 0.0, 1.0)[..., None]
    smoked_oak = np.array(grade_smoked_walnut(oak_raw, lum_mult=0.58, sat_mult=0.72), dtype=np.float32)
    # Gently brighten & clean the inner parchment slightly (less muddy yellow, cleaner warm vellum)
    vellum = oak_arr[..., :3].copy()
    vellum[..., 0] = np.clip(vellum[..., 0] * 1.02 + 4, 0, 255)
    vellum[..., 1] = np.clip(vellum[..., 1] * 1.03 + 5, 0, 255)
    vellum[..., 2] = np.clip(vellum[..., 2] * 1.07 + 8, 0, 255)
    oak_arr[..., :3] = smoked_oak[..., :3] * is_wood + vellum * (1.0 - is_wood)
    oak_frame = Image.fromarray(oak_arr.astype(np.uint8), "RGBA")
    oak_frame.save(os.path.join(OUT_DIR, "frame_oak_brass_9s.png"))
    saved.append(("frame_oak_brass_9s", oak_frame))

    # Dark smoked-walnut & wrought-iron HUD tray (128x128, corner brackets strictly inside 30px)
    walnut_raw = crop_tight(panels.crop((mx, 0, pw, my)), alpha_thresh=24)
    walnut_base = walnut_raw.resize((128, 128), Image.Resampling.LANCZOS)
    walnut_tray = grade_smoked_walnut(walnut_base, lum_mult=0.52, sat_mult=0.65, cool_shift=(0.94, 0.94, 1.02))
    # Give the inner popover panel a rich deep charcoal-slate wood wash for crisp text readability
    walnut_tray = apply_slate_inlay(walnut_tray, inset=17, slate_rgb=(24, 24, 27), rim_rgb=(110, 96, 80), rim_alpha=0.45)
    walnut_tray.save(os.path.join(OUT_DIR, "frame_walnut_iron_9s.png"))
    saved.append(("frame_walnut_iron_9s", walnut_tray))

    # Bracket-free deep smoked-walnut & slate-trimmed plank bar (128x64) for fullscreen dock, sidebars & Walk HUD
    ww, wh = walnut_raw.size
    center_strip = walnut_raw.crop((int(ww * 0.24), 0, int(ww * 0.76), wh))
    plank = grade_smoked_walnut(center_strip.resize((128, 64), Image.Resampling.LANCZOS),
                                lum_mult=0.48, sat_mult=0.62, cool_shift=(0.94, 0.94, 1.02))
    p_arr = np.array(plank, dtype=np.float32)
    for dx in range(6):
        edge_f = 0.45 + 0.55 * (dx / 6.0)
        p_arr[:, dx, :3] *= edge_f
        p_arr[:, -1 - dx, :3] *= edge_f
    # Subtle forged-pewter inner hairline along left/right ends
    p_arr[4:-4, 2, :3] = np.clip(p_arr[4:-4, 2, :3] + 22, 0, 255)
    p_arr[4:-4, -3, :3] = np.clip(p_arr[4:-4, -3, :3] + 22, 0, 255)
    plank_img = Image.fromarray(p_arr.astype(np.uint8), "RGBA")
    plank_img.save(os.path.join(OUT_DIR, "plank_walnut_9s.png"))
    saved.append(("plank_walnut_9s", plank_img))

    # Clean warm vellum parchment inset card (less yellow, crisp high-contrast backing for sepia/charcoal ink)
    parchment_raw = resize_exact(panels.crop((0, my, mx, ph)), 128, 128)
    pa = np.array(parchment_raw, dtype=np.float32)
    pa[..., 0] = np.clip(pa[..., 0] * 1.01 + 4, 0, 255)
    pa[..., 1] = np.clip(pa[..., 1] * 1.03 + 6, 0, 255)
    pa[..., 2] = np.clip(pa[..., 2] * 1.08 + 10, 0, 255)
    parchment_card = Image.fromarray(pa.astype(np.uint8), "RGBA")
    parchment_card.save(os.path.join(OUT_DIR, "parchment_card_9s.png"))
    saved.append(("parchment_card_9s", parchment_card))

    # Action button (160x40): smoked walnut + dark slate center well + weathered pewter/brass caps
    br = panels.crop((mx, my, pw, ph))
    brw, brh = br.size
    action_raw = resize_exact(br.crop((0, 0, brw, int(brh * 0.48))), 160, 40)
    action_smoked = grade_smoked_walnut(action_raw, lum_mult=0.58, sat_mult=0.68)
    # Recessed dark slate center plaque between the two metal end caps (x in [24..136], y in [6..34])
    a_arr = np.array(action_smoked, dtype=np.float32)
    ys_a, xs_a = np.mgrid[0:40, 0:160]
    cx_m = np.clip(np.minimum((xs_a - 24.0) / 3.0, (136.0 - xs_a) / 3.0), 0.0, 1.0)
    cy_m = np.clip(np.minimum((ys_a - 5.0) / 2.0, (35.0 - ys_a) / 2.0), 0.0, 1.0)
    inlay_m = (cx_m * cy_m)[..., None]
    a_lum = (0.299 * a_arr[..., 0] + 0.587 * a_arr[..., 1] + 0.114 * a_arr[..., 2])[..., None]
    a_grain = (a_lum - 48.0) * 0.25
    slate_center = np.clip(np.array([30.0, 33.0, 38.0]) + a_grain, 12, 70)
    a_arr[..., :3] = a_arr[..., :3] * (1.0 - inlay_m) + slate_center * inlay_m
    action_btn = Image.fromarray(np.clip(a_arr, 0, 255).astype(np.uint8), "RGBA")
    action_btn.save(os.path.join(OUT_DIR, "btn_action_oak_9s.png"))
    saved.append(("btn_action_oak_9s", action_btn))

    wax_plain = fit_square(br.crop((0, int(brh * 0.48), brw // 2, brh)), 64, pad=2)
    wax_plain.save(os.path.join(OUT_DIR, "wax_seal_plain.png"))
    saved.append(("wax_seal_plain", wax_plain))

    wax_close = fit_square(br.crop((brw // 2, int(brh * 0.48), brw, brh)), 64, pad=2)
    wax_close.save(os.path.join(OUT_DIR, "wax_seal_close.png"))
    saved.append(("wax_seal_close", wax_close))

    # 2. Controls sheet (16:9) — Smoked Walnut Bezel + Dark Hammered Slate Inlay!
    controls = chroma_key_magenta(Image.open(CONTROLS_SRC))
    cw, ch = controls.size
    top_h = int(ch * 0.56)

    tile_specs = [
        ("btn_tile_idle",    0.50, 0.68, (30, 33, 39), (112, 102, 90),  0.40),
        ("btn_tile_hover",   0.60, 0.65, (42, 46, 54), (206, 198, 184), 0.58),
        ("btn_tile_pressed", 0.40, 0.68, (20, 22, 26), (86, 76, 66),    0.35),
        ("btn_tile_active",  0.48, 0.38, (38, 46, 56), (176, 158, 128), 0.42),
    ]
    for i, (name, l_mult, s_mult, slate_rgb, rim_rgb, rim_a) in enumerate(tile_specs):
        x0 = int(cw * (i / 4.0))
        x1 = int(cw * ((i + 1) / 4.0))
        raw_t = resize_exact(controls.crop((x0, 0, x1, top_h)), 64, 64)
        smoked_t = grade_smoked_walnut(raw_t, lum_mult=l_mult, sat_mult=s_mult)
        final_t = apply_slate_inlay(smoked_t, inset=7, slate_rgb=slate_rgb, rim_rgb=rim_rgb, rim_alpha=rim_a)
        final_t.save(os.path.join(OUT_DIR, f"{name}.png"))
        saved.append((name, final_t))

    groove = grade_smoked_walnut(resize_exact(controls.crop((0, top_h, int(cw * 0.39), ch)), 256, 40),
                                 lum_mult=0.52, sat_mult=0.68)
    groove.save(os.path.join(OUT_DIR, "slider_groove_9s.png"))
    saved.append(("slider_groove_9s", groove))

    # Brushed silver-brass slider knob (clean, high-contrast, not muddy yellow)
    knob_raw = fit_square(controls.crop((int(cw * 0.39), top_h, int(cw * 0.52), ch)), 48, pad=2)
    knob = grade_crisp_icon(knob_raw, neutralize_yellow=True)
    knob.save(os.path.join(OUT_DIR, "slider_knob_brass.png"))
    saved.append(("slider_knob_brass", knob))

    toggle_track = grade_smoked_walnut(resize_exact(controls.crop((int(cw * 0.52), top_h, int(cw * 0.80), ch)), 120, 48),
                                       lum_mult=0.55, sat_mult=0.70)
    toggle_track.save(os.path.join(OUT_DIR, "toggle_leather_track.png"))
    saved.append(("toggle_leather_track", toggle_track))

    toggle_thumb = grade_crisp_icon(resize_exact(controls.crop((int(cw * 0.80), top_h, cw, ch)), 64, 40),
                                    neutralize_yellow=True)
    toggle_thumb.save(os.path.join(OUT_DIR, "toggle_brass_thumb.png"))
    saved.append(("toggle_brass_thumb", toggle_thumb))

    # 3. Icons sheet (1:1, 4x4 grid) — Bright, crisp, high-contrast with dark drop-shadow
    icons = chroma_key_magenta(Image.open(ICONS_SRC))
    iw, ih = icons.size
    icon_names = [
        "pause", "play", "reload", "expand",
        "villagers", "scroll", "boots", "cottage",
        "lightning", "pickaxe", "gear", "compass",
        "map", "gift", "weather", "spyglass",
    ]
    # De-yellow the monochrome brass/wood utility icons so they read like crisp brushed silver-ivory
    silver_icons = {"pause", "play", "reload", "expand", "gear"}
    for idx, name in enumerate(icon_names):
        r, c = divmod(idx, 4)
        cell = icons.crop((int(iw * c / 4), int(ih * r / 4), int(iw * (c + 1) / 4), int(ih * (r + 1) / 4)))
        ic = fit_square(cell, 48, pad=3)
        ic = grade_crisp_icon(ic, neutralize_yellow=(name in silver_icons))
        ic.save(os.path.join(ICONS_DIR, f"{name}.png"))
        saved.append((f"icon:{name}", ic))

    # Contact sheet on bright mossy village green so we verify dark-walnut grounding & icon legibility
    sheet = Image.new("RGBA", (1024, 680), (68, 102, 54, 255))
    draw = ImageDraw.Draw(sheet)
    x, y, row_h = 16, 16, 0
    for label, im in saved:
        preview = im.copy()
        if preview.height > 128:
            preview.thumbnail((128, 128), Image.Resampling.LANCZOS)
        w = max(preview.width, 64)
        if x + w + 16 > sheet.width:
            x = 16
            y += row_h + 26
            row_h = 0
        sheet.paste(preview, (x, y), preview)
        draw.text((x, y + preview.height + 3), label[:16], fill=(248, 245, 238, 255))
        x += w + 16
        row_h = max(row_h, preview.height)

    sheet.save(CONTACT_OUT)
    print(f"Exported {len(saved)} UI assets to {OUT_DIR}")


if __name__ == "__main__":
    main()
