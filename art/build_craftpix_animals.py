"""Export normalized CraftPix Farm Animal spritesheets for Village QML scenes.

CraftPix row order:
  0: Walk Down, 1: Walk Up, 2: Walk Left, 3: Walk Right  (6 frames)
  4: Idle Down, 5: Idle Up, 6: Idle Left, 7: Idle Right  (4 frames; Rooster has 6)

Village QML facingDirection order:
  0: Down, 1: Left, 2: Right, 3: Up

This script remaps every animal sheet into:
  Rows 0..3: Walk (Down, Left, Right, Up), 6 frames per row
  Rows 4..7: Idle (Down, Left, Right, Up), 4 frames per row (cols 0..3)
And tightly aligns each animal's feet to `out_h - 2` so Y-sorting (`z: Math.round(currentY)`)
is pixel-accurate with zero floating.
"""
import os
import numpy as np
from PIL import Image

from craftpix_assets import CRAFTPIX_DIR, ASSETS_OUT, tint_image

SRC_DIR = os.path.join(CRAFTPIX_DIR, "animals", "PNG", "With_shadow")

# Row remapping: target_row -> source_row
# Target: 0=WalkDown, 1=WalkLeft, 2=WalkRight, 3=WalkUp, 4=IdleDown, 5=IdleLeft, 6=IdleRight, 7=IdleUp
ROW_MAP = [0, 2, 3, 1, 4, 6, 7, 5]


def export_animal(src_filename, out_filename, src_cell, out_w, out_h, bottom_pad=2, tint_kwargs=None):
    src = Image.open(os.path.join(SRC_DIR, src_filename)).convert("RGBA")
    # Measure overall max bottom y across all frames so every frame shifts consistently
    max_y = 0
    for r in range(8):
        for c in range(6):
            cell = src.crop((c * src_cell, r * src_cell, (c + 1) * src_cell, (r + 1) * src_cell))
            bb = cell.getbbox()
            if bb:
                max_y = max(max_y, bb[3])

    out = Image.new("RGBA", (out_w * 6, out_h * 8), (0, 0, 0, 0))
    # Horizontal offset: center src_cell inside out_w
    dx = (out_w - src_cell) // 2
    # Vertical offset: map max_y to out_h - bottom_pad
    dy = (out_h - bottom_pad) - max_y

    for dst_r, src_r in enumerate(ROW_MAP):
        n_frames = 6 if dst_r < 4 else 4
        for c in range(n_frames):
            cell = src.crop((c * src_cell, src_r * src_cell, (c + 1) * src_cell, (src_r + 1) * src_cell))
            if tint_kwargs:
                cell = tint_image(cell, **tint_kwargs)
            # Composite cell into target frame box, clipping cleanly to frame bounds
            frame = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
            frame.alpha_composite(cell, (dx, dy))
            out.paste(frame, (c * out_w, dst_r * out_h))

    out_path = os.path.join(ASSETS_OUT, out_filename)
    out.save(out_path)
    print(f"Saved {out_filename}: {out.size} (frame {out_w}x{out_h})")


def main():
    # Standard farm animals (native 16-bit pixel scale, crisp 1:1)
    export_animal("Sheep_animation_with_shadow.png",   "craftpix_sheep.png",   32, 32, 32, bottom_pad=2)
    export_animal("Lamb_animation_with_shadow.png",    "craftpix_lamb.png",    32, 32, 32, bottom_pad=2)
    export_animal("Bull_animation_with_shadow.png",    "craftpix_bull.png",    64, 48, 40, bottom_pad=2)
    export_animal("Calf_animation_with_shadow.png",    "craftpix_calf.png",    64, 40, 32, bottom_pad=2)
    export_animal("Rooster_animation_with_shadow.png", "craftpix_rooster.png", 32, 32, 32, bottom_pad=2)
    export_animal("Chick_animation_with_shadow.png",   "craftpix_chick.png",   16, 16, 16, bottom_pad=2)
    export_animal("Piglet_animation_with_shadow.png",  "craftpix_piglet.png",  32, 32, 32, bottom_pad=2)
    export_animal("Turkey_animation_with_shadow.png",  "craftpix_turkey.png",  32, 32, 32, bottom_pad=2)

    # Biome-harmonized sheep variants:
    # 1. Duskhollow Highland Ram: richer warm autumn-umber wool
    export_animal(
        "Sheep_animation_with_shadow.png",
        "craftpix_highland_ram.png",
        32, 32, 32, bottom_pad=2,
        tint_kwargs=dict(r_mul=0.92, g_mul=0.84, b_mul=0.78, sat=0.88, bright=0.92),
    )
    # 2. Kragdûr Mountain Sheep: cool alpine granite-silver wool
    export_animal(
        "Sheep_animation_with_shadow.png",
        "craftpix_mountain_sheep.png",
        32, 32, 32, bottom_pad=2,
        tint_kwargs=dict(r_mul=0.94, g_mul=0.97, b_mul=1.06, sat=0.45, bright=1.04),
    )


if __name__ == "__main__":
    main()
