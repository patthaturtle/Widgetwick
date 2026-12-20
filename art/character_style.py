"""Shared character-sprite style helpers (Phase 0 of the villager art-consistency plan).

Used by the Kragdur and Vilewick builders so both pick up the same look as the hand-pixelled
villages: hue-shifted ramps and a selective, colour-tinted outline."""
import colorsys

BASE_OUTLINE = (34, 22, 28)


def _hsv(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0.0, min(1.0, s)), max(0.0, min(1.0, v)))
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)), 255)


def hue_ramp3(rgb):
    """(dark, mid, light): shadows slide cool + saturate, highlights slide warm + soften."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255.0 for c in rgb[:3]))
    d = _hsv(h + 0.03, s * 1.04 + 0.03, v * 0.60)
    m = (rgb[0], rgb[1], rgb[2], 255)
    l = _hsv(h - 0.02, s * 0.88, v * 1.12 + 0.10)
    return d, m, l


def selective_outline(im, base=BASE_OUTLINE):
    """1px outline tinted by the sprite pixel it hugs; softer on the lit (top/left) side."""
    src = im.load()
    w, h = im.size
    res = im.copy()
    dst = res.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] != 0:
                continue
            nb = None
            for nx, ny, shade in ((x - 1, y, 1), (x + 1, y, 0), (x, y - 1, 1), (x, y + 1, 0)):
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0:
                    nb = (src[nx, ny], shade)
                    break
            if nb:
                c, lit = nb
                k = 0.42 if lit else 0.30
                dst[x, y] = tuple(int(base[i] * 0.55 + c[i] * k * 0.45) for i in range(3)) + (255,)
    return res
