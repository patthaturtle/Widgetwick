"""Shared technical pixel-art kit for all Widgetwick villages.

Preserves 100% creative freedom over biome color palettes, architecture, flora,
creatures, and signature landmarks while guaranteeing technical consistency across
every realm:
  - Canonical map dimensions: 1536x864 world + 1536x256 seamless south horizon
  - Canonical 3-tone snow overlays: *_snow_ground.png, *_snow_roofs.png, *_snow_canopy.png
  - Pixel-exact 768x432 snow trail masks
  - Spatially matched glade/sunlit/roofs/snow Y-sorted depth slices
  - Canonical spritesheet frame dimensions (humanoid 16x20 -> 48x80, action 32x32 -> 96x128, mount 24x24 -> 72x96)
"""
import os
import numpy as np
from PIL import Image

from depth_layers import save_snow_trail_mask

WORLD_W = 1536
WORLD_H = 864
SOUTH_EXT_H = 256

# Canonical spritesheet grid specs (cols x rows, frame_w x frame_h)
SHEET_SPECS = {
    "villager": (3, 4, 16, 20),  # 48x80  (rendered at Config.VILLAGER_SCALE = 1.25 -> 20x25)
    "action":   (3, 4, 32, 32),  # 96x128 (rendered at Config.VILLAGER_SCALE = 1.25 -> 40x40)
    "mount":    (3, 4, 24, 24),  # 72x96  (rendered at Config.VILLAGER_SCALE = 1.25 -> 30x30)
    "large":    (3, 4, 32, 36),  # 96x144 (e.g. Ents, rendered at 1.0)
}


def value_noise_2d(w, h, cell=48, seed=77):
    """Deterministic bilinear 2D value noise in [0..1] for organic snowdrifts & ground texture."""
    rng = np.random.default_rng(seed)
    gw = max(2, w // cell + 2)
    gh = max(2, h // cell + 2)
    grid = rng.random((gh, gw), dtype=np.float32)
    ys = np.linspace(0, gh - 2, h, dtype=np.float32)
    xs = np.linspace(0, gw - 2, w, dtype=np.float32)
    yi = np.floor(ys).astype(np.int32)
    xi = np.floor(xs).astype(np.int32)
    yf = (ys - yi)[:, None]
    xf = (xs - xi)[None, :]
    yf = yf * yf * (3.0 - 2.0 * yf)
    xf = xf * xf * (3.0 - 2.0 * xf)
    v00 = grid[yi[:, None], xi[None, :]]
    v10 = grid[yi[:, None], xi[None, :] + 1]
    v01 = grid[yi[:, None] + 1, xi[None, :]]
    v11 = grid[yi[:, None] + 1, xi[None, :] + 1]
    return (v00 * (1 - xf) + v10 * xf) * (1 - yf) + (v01 * (1 - xf) + v11 * xf) * yf


def export_standard_snow_layers(
    prefix,
    out_dir,
    ground_img,
    roofs_img,
    canopy_img,
    snow_ground_mask,
    trail_exclude_rects=(),
    seed=83,
):
    """Generate and save all 4 canonical snow assets for a village:
      - <prefix>_snow_ground.png
      - <prefix>_snow_trail_mask.png
      - <prefix>_snow_roofs.png
      - <prefix>_snow_canopy.png
    """
    h, w = WORLD_H, WORLD_W
    n_drift = 0.65 * value_noise_2d(w, h, 54, seed) + 0.35 * value_noise_2d(w, h, 18, seed + 14)

    # 1. Ground snow blanket (Widgetwick 3-tone pixel snow palette)
    snow_g = np.zeros((h, w, 4), dtype=np.uint8)
    gs = np.asarray(snow_ground_mask, dtype=bool)
    snow_g[gs] = (224, 236, 248, 215)
    snow_g[gs & (n_drift > 0.56)] = (242, 248, 255, 228)
    snow_g[gs & (n_drift < 0.36)] = (194, 214, 236, 205)
    snow_g_im = Image.fromarray(snow_g, "RGBA")
    snow_g_im.save(os.path.join(out_dir, f"{prefix}_snow_ground.png"))
    save_snow_trail_mask(
        snow_g_im,
        os.path.join(out_dir, f"{prefix}_snow_trail_mask.png"),
        thresh=160,
        exclude_rects=list(trail_exclude_rects),
    )

    # 2. Snow-capped roofs (preserves glowing warm & arcane windows)
    rarr = np.asarray(roofs_img.convert("RGBA"))
    ra = rarr[:, :, 3]
    rr = rarr[:, :, 0].astype(np.int16)
    rg = rarr[:, :, 1].astype(np.int16)
    rb = rarr[:, :, 2].astype(np.int16)
    is_glow_win = ((rr > 220) & (rg > 175) & (rb < 140)) | ((rb > 215) & (rg > 195))
    roof_solid = ra > 180
    top_depth = np.zeros((h, w), dtype=np.int16)
    for y in range(h):
        top_depth[y] = np.where(roof_solid[y], 1 if y == 0 else np.minimum(top_depth[y - 1] + 1, 100), 0)
    bot_depth = np.zeros((h, w), dtype=np.int16)
    for y in range(h - 1, -1, -1):
        bot_depth[y] = np.where(roof_solid[y], 1 if y == h - 1 else np.minimum(bot_depth[y + 1] + 1, 100), 0)
    n_fine = value_noise_2d(w, h, 8, seed + 47)
    snow_r = np.zeros((h, w, 4), dtype=np.uint8)
    ridge_cap = roof_solid & ~is_glow_win & (top_depth >= 1) & (top_depth <= 7) & ((top_depth <= 4) | (n_fine > 0.30))
    shingle_frost = roof_solid & ~is_glow_win & (top_depth > 7) & (bot_depth > 3) & ((top_depth % 4) <= 1) & (n_fine > 0.44)
    eave_lip = roof_solid & ~is_glow_win & (bot_depth >= 1) & (bot_depth <= 3) & (n_fine > 0.34)
    snow_r[shingle_frost] = (224, 236, 250, 128)
    snow_r[eave_lip] = (232, 242, 252, 185)
    snow_r[ridge_cap] = (242, 248, 255, 224)
    snow_r[ridge_cap & (top_depth >= 5)] = (208, 226, 246, 196)
    Image.fromarray(snow_r, "RGBA").save(os.path.join(out_dir, f"{prefix}_snow_roofs.png"))

    # 3. Snow-dusted canopy crowns
    carr = np.asarray(canopy_img.convert("RGBA"))
    ca = carr[:, :, 3] > 180
    clum = 0.299 * carr[:, :, 0] + 0.587 * carr[:, :, 1] + 0.114 * carr[:, :, 2]
    snow_c = np.zeros((h, w, 4), dtype=np.uint8)
    snow_c[ca & (clum > 98)] = (242, 248, 255, 225)
    snow_c[ca & (clum > 70) & (clum <= 98) & (n_drift > 0.46)] = (208, 226, 244, 165)
    Image.fromarray(snow_c, "RGBA").save(os.path.join(out_dir, f"{prefix}_snow_canopy.png"))
