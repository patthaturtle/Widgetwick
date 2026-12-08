"""Shared offline Y-sorted depth layer builder for all 4 realms.

Replaces monolithic fixed-Z canopy/roof PNGs and flat-baked vertical props with
tight-cropped Y-sorted GPU sprites + a Quickshell `.pragma library` JS manifest.
Zero runtime CPU cost: every sprite is a static GPU-textured QML Image with a
fixed integer `z` matching its ground-contact `base_y`.
"""

import json
import os
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw


def _composite_clipped(dst, src, x, y):
    sx0 = max(0, -x)
    sy0 = max(0, -y)
    dx0 = max(0, x)
    dy0 = max(0, y)
    cw = min(src.width - sx0, dst.width - dx0)
    ch = min(src.height - sy0, dst.height - dy0)
    if cw > 0 and ch > 0:
        dst.alpha_composite(src, (dx0, dy0), (sx0, sy0, sx0 + cw, sy0 + ch))


def _shift_xy(xy, ox, oy):
    if isinstance(xy, (list, tuple)):
        if len(xy) == 2 and isinstance(xy[0], (int, float)) and isinstance(xy[1], (int, float)):
            return (xy[0] - ox, xy[1] - oy)
        if len(xy) == 4 and all(isinstance(v, (int, float)) for v in xy):
            return [xy[0] - ox, xy[1] - oy, xy[2] - ox, xy[3] - oy]
        return [_shift_xy(p, ox, oy) for p in xy]
    return xy


class OffsetDraw:
    """PIL ImageDraw wrapper that accepts world coordinates and draws into a local sprite."""

    def __init__(self, img, ox, oy):
        self._d = ImageDraw.Draw(img, "RGBA")
        self._ox = ox
        self._oy = oy

    def rectangle(self, xy, *args, **kwargs):
        return self._d.rectangle(_shift_xy(xy, self._ox, self._oy), *args, **kwargs)

    def rounded_rectangle(self, xy, *args, **kwargs):
        return self._d.rounded_rectangle(_shift_xy(xy, self._ox, self._oy), *args, **kwargs)

    def ellipse(self, xy, *args, **kwargs):
        return self._d.ellipse(_shift_xy(xy, self._ox, self._oy), *args, **kwargs)

    def line(self, xy, *args, **kwargs):
        return self._d.line(_shift_xy(xy, self._ox, self._oy), *args, **kwargs)

    def polygon(self, xy, *args, **kwargs):
        return self._d.polygon(_shift_xy(xy, self._ox, self._oy), *args, **kwargs)

    def arc(self, xy, *args, **kwargs):
        return self._d.arc(_shift_xy(xy, self._ox, self._oy), *args, **kwargs)

    def pieslice(self, xy, *args, **kwargs):
        return self._d.pieslice(_shift_xy(xy, self._ox, self._oy), *args, **kwargs)

    def chord(self, xy, *args, **kwargs):
        return self._d.chord(_shift_xy(xy, self._ox, self._oy), *args, **kwargs)

    def point(self, xy, *args, **kwargs):
        return self._d.point(_shift_xy(xy, self._ox, self._oy), *args, **kwargs)


def _top_band(mask, depth_px):
    h, _ = mask.shape
    k = min(depth_px, h)
    if k <= 0:
        return np.zeros_like(mask)
    shifted = np.zeros_like(mask)
    if k < h:
        shifted[k:, :] = mask[:-k, :]
    return mask & (~shifted)


def make_canopy_snow(img, style="village"):
    """Generate crisp pixel-art snow dusting on a foliage cluster sprite."""
    arr = np.asarray(img)
    h, w, _ = arr.shape
    a = arr[:, :, 3] > 20
    if not np.any(a):
        return None
    r = arr[:, :, 0].astype(np.float32)
    g = arr[:, :, 1].astype(np.float32)
    b = arr[:, :, 2].astype(np.float32)
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    snow = np.zeros_like(arr)
    if style == "undercanopy":
        # Soft bright forest canopy snow tint matching Under-Canopy aesthetic
        top_edge = _top_band(a, 1)
        near_top = _top_band(a, 2)
        snow[a] = (232, 242, 252, 92)
        snow[a & (lum > 92)] = (240, 248, 255, 165)
        snow[near_top] = (246, 251, 255, 210)
        snow[top_edge] = (252, 254, 255, 232)
    else:
        # Sunlit top foliage snow caps + cool frost (Widgetwick & Elven)
        yy, xx = np.mgrid[0:h, 0:w]
        dither = ((xx * 13 + yy * 7) % 11) / 11.0
        top_band = _top_band(a, 3)
        snow[a & (lum > 112)] = (242, 248, 255, 214)
        snow[a & (lum > 82) & (lum <= 112) & (dither > 0.45)] = (206, 228, 246, 152)
        snow[top_band & (lum > 62)] = (246, 251, 255, 226)
    if not np.any(snow[:, :, 3] > 0):
        return None
    return Image.fromarray(snow, "RGBA")


def make_roof_snow(img, style="village"):
    """Generate crisp pixel-art snow cap strictly on the pitched roof (NEVER on vertical front walls/doors)."""
    arr = np.asarray(img)
    h, w, _ = arr.shape
    a = arr[:, :, 3] > 20
    if not np.any(a):
        return None

    # Detect vertical front wall facade below the overhanging roof eave/brim by scanning UP from the bottom:
    # A vertical wall has near-constant width (`<= bottom_w + 3`) until it meets the wider overhanging eave/mushroom brim!
    opaque = arr[:, :, 3] > 128
    y_eave = h - 1
    spans = np.zeros(h, dtype=np.int32)
    for ry in range(h):
        xs = np.flatnonzero(opaque[ry])
        if xs.size > 0:
            spans[ry] = int(xs[-1] - xs[0] + 1)
    nz_rows = np.flatnonzero(spans > 0)
    if nz_rows.size > 10:
        bot_y = int(nz_rows[-1])
        # Reference vertical wall width just above the very bottom border/shadow pixel
        ref_y = max(int(nz_rows[0]), bot_y - 3)
        wall_w = int(spans[ref_y])
        max_span = int(spans.max())
        # Only a building with overhanging eaves/brim wider than its front wall (>= 6px wider) has a vertical facade below
        if max_span >= wall_w + 6:
            # Walk up from ref_y while we are still on the vertical wall (width <= wall_w + 4)
            cur = ref_y
            while cur > int(h * 0.45) and spans[cur] <= wall_w + 4:
                cur -= 1
            # `cur` is now the exact bottom pixel row of the overhanging eave / mushroom brim!
            if cur < bot_y - 5:
                y_eave = cur

    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)
    # Preserve warm glowing dormer / spire windows
    is_glow = (r > 210) & (g > 165) & (b < 150)
    snow = np.zeros_like(arr)

    yy, xx = np.mgrid[0:h, 0:w]
    roof_zone = a & (yy <= y_eave) & (~is_glow)

    if style == "undercanopy":
        snow[roof_zone] = (236, 244, 252, 118)
        top_band = _top_band(a & (yy <= y_eave), 3) & (~is_glow)
        snow[top_band] = (248, 252, 255, 212)
    else:
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        dither = ((xx * 17 + yy * 11) % 13) / 13.0
        snow[roof_zone & (lum > 76)] = (234, 244, 254, 185)
        snow[roof_zone & (lum > 106)] = (246, 250, 255, 218)
        snow[roof_zone & (lum <= 76) & (dither > 0.55)] = (196, 218, 240, 130)
    if not np.any(snow[:, :, 3] > 0):
        return None
    return Image.fromarray(snow, "RGBA")


def save_snow_trail_mask(snow_ground_img, out_path, thresh=160, exclude_rects=()):
    """Save a crisp half-res (768x432) RGBA mask strictly where thick ground snow sits."""
    a = np.asarray(snow_ground_img.convert("RGBA"))[:, :, 3]
    mask = (a >= thresh).copy()
    for x0, y0, x1, y1 in exclude_rects:
        mask[max(0, y0):min(mask.shape[0], y1), max(0, x0):min(mask.shape[1], x1)] = False
    rgba = np.zeros((mask.shape[0], mask.shape[1], 4), dtype=np.uint8)
    rgba[mask] = (255, 255, 255, 255)
    out = Image.fromarray(rgba, "RGBA").resize((mask.shape[1] // 2, mask.shape[0] // 2), Image.NEAREST)
    out.save(out_path)
    return out_path


class DepthBank:
    """Collects Y-sorted vertical occluders and writes tight-cropped GPU sprite layers."""

    def __init__(self, width=1536, height=864):
        self.W = width
        self.H = height
        self._world_items = []  # dicts: {img, x, y, base_y, snow}
        self._roof_items = []   # dicts: {img, x, y, base_y, snow}

    def add_sprite(self, img, x, y, base_y, channel="world", snow=False):
        if img is None:
            return
        x = int(round(x))
        y = int(round(y))
        # Clip sprite strictly to world canvas [0..W, 0..H]
        sx0 = max(0, -x)
        sy0 = max(0, -y)
        dx0 = max(0, x)
        dy0 = max(0, y)
        cw = min(img.width - sx0, self.W - dx0)
        ch = min(img.height - sy0, self.H - dy0)
        if cw <= 0 or ch <= 0:
            return
        if sx0 != 0 or sy0 != 0 or cw != img.width or ch != img.height:
            cropped = img.crop((sx0, sy0, sx0 + cw, sy0 + ch))
        else:
            cropped = img
        bbox = cropped.getbbox()
        if not bbox:
            return
        bx0, by0, bx1, by1 = bbox
        tight = cropped.crop(bbox)
        item = {
            "img": tight,
            "x": dx0 + bx0,
            "y": dy0 + by0,
            "w": bx1 - bx0,
            "h": by1 - by0,
            "base_y": int(round(base_y)),
            "snow": snow,
        }
        if channel == "roof":
            self._roof_items.append(item)
        else:
            self._world_items.append(item)

    @contextmanager
    def capture_region(self, x0, y0, x1, y1, base_y, channel="world", snow=False):
        """Context manager allowing world-coordinate drawing into a clipped depth sprite."""
        rx0 = max(0, int(x0))
        ry0 = max(0, int(y0))
        rx1 = min(self.W, int(x1))
        ry1 = min(self.H, int(y1))
        w = max(1, rx1 - rx0)
        h = max(1, ry1 - ry0)
        spr = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = OffsetDraw(spr, rx0, ry0)
        yield spr, od
        self.add_sprite(spr, rx0, ry0, base_y=base_y, channel=channel, snow=snow)

    def add_building_walls(self, bld_img, x0, y0, door_ranges=(), back_h=13, front_h=9):
        """Lift north back wall & south front wall (excluding doorway gaps) for Roofs-OFF depth."""
        bw, bh = bld_img.size
        # 1. North back wall: villagers walking north of building pass behind it;
        #    villagers inside building (y >= y0 + back_h + 2) walk in front of it!
        if back_h > 0 and bh > back_h + 6:
            north_strip = bld_img.crop((0, 0, bw, back_h))
            self.add_sprite(north_strip, x0, y0, base_y=y0 + back_h - 3, channel="world", snow=False)

        # 2. South front wall (split around doorway gaps so villagers walk cleanly through doors!)
        if front_h > 0 and bh > front_h + 6:
            fy_local = bh - front_h
            # Normalize door_ranges into local [0..bw] coordinates
            norm_gaps = []
            for gx0, gx1 in door_ranges:
                # Accept either local or world X coordinates
                if gx0 >= x0 - 4 and gx1 <= x0 + bw + 4:
                    lg0, lg1 = int(gx0 - x0), int(gx1 - x0)
                else:
                    lg0, lg1 = int(gx0), int(gx1)
                lg0 = max(0, min(bw, lg0))
                lg1 = max(0, min(bw, lg1))
                if lg1 > lg0:
                    norm_gaps.append((lg0, lg1))
            norm_gaps.sort()
            segments = []
            cur = 0
            for lg0, lg1 in norm_gaps:
                if lg0 > cur:
                    segments.append((cur, lg0))
                cur = max(cur, lg1)
            if cur < bw:
                segments.append((cur, bw))
            for sx0, sx1 in segments:
                if sx1 - sx0 >= 3:
                    seg = bld_img.crop((sx0, fy_local, sx1, bh))
                    # z = south foundation - 2 so roofs (at south foundation - 1) sit cleanly over front wall
                    self.add_sprite(seg, x0 + sx0, y0 + fy_local, base_y=y0 + bh - 2, channel="world", snow=False)

    @staticmethod
    def _cluster_items(items, y_tol=4, x_gap=44):
        """Merge nearby items with near-identical base_y into compact depth clusters."""
        if not items:
            return []
        ordered = sorted(items, key=lambda it: (it["base_y"], it["x"]))
        clusters = []
        for it in ordered:
            ix0, ix1 = it["x"], it["x"] + it["w"]
            best_c = None
            for c in reversed(clusters):
                # Since ordered by base_y ascending, once outside y_tol we can stop scanning
                if it["base_y"] - c["min_y"] > y_tol:
                    break
                if ix1 >= c["x0"] - x_gap and ix0 <= c["x1"] + x_gap:
                    best_c = c
                    break
            if best_c is not None:
                best_c["items"].append(it)
                best_c["x0"] = min(best_c["x0"], ix0)
                best_c["x1"] = max(best_c["x1"], ix1)
                best_c["y0"] = min(best_c["y0"], it["y"])
                best_c["y1"] = max(best_c["y1"], it["y"] + it["h"])
                best_c["max_y"] = max(best_c["max_y"], it["base_y"])
            else:
                clusters.append({
                    "items": [it],
                    "x0": ix0,
                    "x1": ix1,
                    "y0": it["y"],
                    "y1": it["y"] + it["h"],
                    "min_y": it["base_y"],
                    "max_y": it["base_y"],
                })
        # Sort clusters by final z then x for clean deterministic IDs
        for c in clusters:
            ys = [it["base_y"] for it in c["items"]]
            c["z"] = max(12, min(1350, int(round(sum(ys) / float(len(ys))))))
        clusters.sort(key=lambda c: (c["z"], c["x0"]))
        return clusters

    def export(
        self,
        realm,
        out_assets_dir,
        out_qml_dir,
        js_filename,
        variant="glade",
        emit_snow=True,
        snow_style="village",
        y_tol=6,
        x_gap=64,
    ):
        """Export tight-cropped PNG slices and `.pragma library` JS manifest."""
        realm_dir = os.path.join(out_assets_dir, f"depth_{realm}")
        var_dir = os.path.join(realm_dir, variant)
        os.makedirs(var_dir, exist_ok=True)
        # Clean stale PNGs in this variant dir before writing
        for fn in os.listdir(var_dir):
            if fn.endswith(".png"):
                os.remove(os.path.join(var_dir, fn))

        layout_path = os.path.join(realm_dir, "_layout.json")
        clusters_w = self._cluster_items(self._world_items, y_tol=y_tol, x_gap=x_gap)

        # If exporting secondary palette (sunlit), snap crop rects to glade's saved layout
        # so palette toggles never shift a single pixel.
        saved_layout = None
        if variant != "glade" and os.path.exists(layout_path):
            with open(layout_path, "r") as f:
                saved_layout = json.load(f)

        world_manifest = []
        snow_dir = os.path.join(realm_dir, "snow")
        if variant == "glade" and emit_snow:
            os.makedirs(snow_dir, exist_ok=True)
            for fn in os.listdir(snow_dir):
                if fn.endswith(".png"):
                    os.remove(os.path.join(snow_dir, fn))

        if saved_layout is not None:
            # Match every glade layout slot spatially so sunlit slices NEVER shift or go missing
            glade_dir = os.path.join(realm_dir, "glade")
            for ref in saved_layout["world"]:
                cid = ref["id"]
                cx0, cy0, cw, ch = ref["x"], ref["y"], ref["w"], ref["h"]
                rz = ref["z"]
                rx1, ry1 = cx0 + cw, cy0 + ch
                canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
                matched = []
                for it in self._world_items:
                    if abs(it["base_y"] - rz) > max(y_tol + 8, 14):
                        continue
                    ix0, iy0 = it["x"], it["y"]
                    ix1, iy1 = ix0 + it["w"], iy0 + it["h"]
                    if ix1 > cx0 and ix0 < rx1 and iy1 > cy0 and iy0 < ry1:
                        matched.append(it)
                if matched:
                    for it in sorted(matched, key=lambda m: (m["base_y"], m["x"])):
                        _composite_clipped(canvas, it["img"], it["x"] - cx0, it["y"] - cy0)
                    canvas.save(os.path.join(var_dir, f"{cid}.png"))
                else:
                    # Fallback to glade slice if palette color threshold skipped a tree
                    glade_src = os.path.join(glade_dir, f"{cid}.png")
                    if os.path.exists(glade_src):
                        Image.open(glade_src).save(os.path.join(var_dir, f"{cid}.png"))
                    else:
                        canvas.save(os.path.join(var_dir, f"{cid}.png"))
                world_manifest.append(ref)
            print(f"[DepthBank:{realm}/{variant}] exported {len(world_manifest)} spatially-matched Y-sorted world sprites")
            return

        for idx, c in enumerate(clusters_w):
            cid = f"w_{idx:03d}"
            cx0, cy0 = c["x0"], c["y0"]
            cw = max(1, c["x1"] - cx0)
            ch = max(1, c["y1"] - cy0)

            canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            snow_src = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)) if (variant == "glade" and emit_snow) else None
            has_canopy_snow = False

            # Composite member items in exact base_y ascending order (north before south)
            for it in sorted(c["items"], key=lambda m: (m["base_y"], m["x"])):
                _composite_clipped(canvas, it["img"], it["x"] - cx0, it["y"] - cy0)
                if snow_src is not None and it["snow"] == "canopy":
                    _composite_clipped(snow_src, it["img"], it["x"] - cx0, it["y"] - cy0)
                    has_canopy_snow = True

            bbox = canvas.getbbox()
            if not bbox:
                continue
            bx0, by0, bx1, by1 = bbox
            canvas = canvas.crop(bbox)
            if snow_src is not None:
                snow_src = snow_src.crop(bbox)
            cx0 += bx0
            cy0 += by0
            cw = bx1 - bx0
            ch = by1 - by0

            canvas.save(os.path.join(var_dir, f"{cid}.png"))

            snow_ok = False
            if variant == "glade" and emit_snow and has_canopy_snow and snow_src is not None:
                sn = make_canopy_snow(snow_src, style=snow_style)
                if sn is not None:
                    sn.save(os.path.join(snow_dir, f"{cid}.png"))
                    snow_ok = True

            world_manifest.append({
                "id": cid,
                "x": cx0,
                "y": cy0,
                "w": cw,
                "h": ch,
                "z": c["z"],
                "snow": snow_ok,
            })

        # Export individual Y-sorted roofs (only on primary glade pass)
        roof_dir = os.path.join(realm_dir, "roofs")
        os.makedirs(roof_dir, exist_ok=True)
        for fn in os.listdir(roof_dir):
            if fn.endswith(".png"):
                os.remove(os.path.join(roof_dir, fn))

        roof_manifest = []
        # Keep each building roof distinct (no horizontal merging across buildings)
        ordered_roofs = sorted(self._roof_items, key=lambda it: (it["base_y"], it["x"]))
        for idx, it in enumerate(ordered_roofs):
            rid = f"r_{idx:03d}"
            it["img"].save(os.path.join(roof_dir, f"{rid}.png"))
            snow_ok = False
            if emit_snow and it["snow"]:
                sn = make_roof_snow(it["img"], style=snow_style)
                if sn is not None:
                    sn.save(os.path.join(snow_dir, f"{rid}.png"))
                    snow_ok = True
            roof_manifest.append({
                "id": rid,
                "x": it["x"],
                "y": it["y"],
                "w": it["w"],
                "h": it["h"],
                "z": max(12, min(1350, it["base_y"])),
                "snow": snow_ok,
            })

        # Persist layout spec so secondary palette aligns pixel-for-pixel
        with open(layout_path, "w") as f:
            json.dump({"world": world_manifest, "roofs": roof_manifest}, f)

        # Emit Quickshell `.pragma library` JS manifest
        js_path = os.path.join(out_qml_dir, js_filename)
        js_body = (
            ".pragma library\n"
            ".import \"VillageConfig.js\" as Config\n"
            f"// Auto-generated Y-sorted depth layers for {realm} (do not edit by hand)\n"
            f"var ASSET_DIR = Config.assetUrl(\"depth_{realm}\");\n"
            f"var WORLD = {json.dumps(world_manifest, separators=(',', ':'))};\n"
            f"var ROOFS = {json.dumps(roof_manifest, separators=(',', ':'))};\n"
        )
        with open(js_path, "w") as f:
            f.write(js_body)

        total_px_w = sum(m["w"] * m["h"] for m in world_manifest)
        total_px_r = sum(m["w"] * m["h"] for m in roof_manifest)
        print(
            f"[DepthBank:{realm}] exported {len(world_manifest)} world sprites "
            f"({total_px_w / 1e6:.2f}M px) + {len(roof_manifest)} roof sprites "
            f"({total_px_r / 1e6:.2f}M px) -> {js_filename}"
        )
