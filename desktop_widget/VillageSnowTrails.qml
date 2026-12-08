import QtQuick

/*
 * Seamless 3-Layer Pixel-Art Snow Trails (Rim -> Depth Wall -> Compacted Base).
 * Clipped pixel-for-pixel against `snowMaskSource` (`*_snow_trail_mask.png`) so
 * trails ONLY exist where actual deep snow lies on the ground — never on roads,
 * bridges, plazas, tilled crop fields, water, or building interiors.
 *
 * Rendered at half-res (768x432 scaled 2x with smooth: false) for chunky
 * pixel-art edges and 4x lower paint cost. 0% CPU when snowActive is false.
 */
Item {
    id: root

    width: 1536
    height: 864
    visible: root.snowActive

    property bool snowActive: false
    property bool isSnowing: false
    property bool simRunning: true
    // Half-res (768x432) RGBA mask PNG with alpha=255 strictly on snow-covered ground
    property string snowMaskSource: ""
    // Optional secondary predicate function(wx, wy) -> bool
    property var canStampFn: null
    // Optional sampler function() -> [{ key, x, y, r }] called only while snowActive && simRunning
    property var sampleEntitiesFn: null

    property var stamps: []
    property var lastPosByKey: ({})
    property bool dirty: false
    property bool maskReady: false
    property var maskBits: null
    readonly property int maxStamps: 280

    function ensureMaskLoaded() {
        if (root.snowMaskSource.length === 0) return;
        if (!trailCanvas.isImageLoaded(root.snowMaskSource)) {
            trailCanvas.loadImage(root.snowMaskSource);
        } else if (!root.maskReady) {
            root.dirty = true;
            trailCanvas.requestPaint();
        }
    }

    Component.onCompleted: {
        if (root.snowActive) root.ensureMaskLoaded();
    }

    onSnowMaskSourceChanged: {
        root.maskReady = false;
        root.maskBits = null;
        if (root.snowActive) root.ensureMaskLoaded();
    }

    onSnowActiveChanged: {
        if (snowActive) {
            root.ensureMaskLoaded();
        } else {
            root.stamps = [];
            root.lastPosByKey = ({});
            root.dirty = false;
            trailCanvas.requestPaint();
        }
    }

    function hasSnowAt(wx, wy) {
        if (root.snowMaskSource.length > 0) {
            if (!root.maskReady || !root.maskBits) return false;
            var mx = Math.round(wx * 0.5);
            var my = Math.round(wy * 0.5);
            if (mx < 0 || mx >= 768 || my < 0 || my >= 432) return false;
            return root.maskBits[my * 768 + mx] === 1;
        }
        return true;
    }

    function clearAll() {
        root.stamps = [];
        root.lastPosByKey = ({});
        root.dirty = true;
        trailCanvas.requestPaint();
    }

    // Record a trail stamp for an entity ONLY when standing on actual snow-covered ground
    function stampEntity(key, wx, wy, radiusPx, minStepPx) {
        if (!root.snowActive || !root.simRunning) return;
        if (wx < 8 || wx > 1528 || wy < 8 || wy > 856) return;

        var step = minStepPx || 4.0;
        var prev = root.lastPosByKey[key];
        if (prev) {
            var d = Math.hypot(wx - prev.x, wy - prev.y);
            if (d < step) return;
            if (d > 48) {
                root.lastPosByKey[key] = { x: wx, y: wy };
                return;
            }
        }
        root.lastPosByKey[key] = { x: wx, y: wy };

        // Strictly require actual snow beneath the character's feet!
        if (!root.hasSnowAt(wx, wy)) return;
        if (root.canStampFn && !root.canStampFn(wx, wy)) return;

        var now = Date.now();
        var baseR = (radiusPx || 5.2) * 0.5;
        var jitter = (Math.random() - 0.5) * 0.45;
        root.stamps.push({
            x: wx * 0.5,
            y: wy * 0.5,
            r: Math.max(1.6, baseR + jitter),
            v: Math.floor(Math.random() * 4),
            born: now,
            life: root.isSnowing ? 16000 : 26000
        });
        if (root.stamps.length > root.maxStamps) {
            root.stamps.splice(0, root.stamps.length - root.maxStamps);
        }
        root.dirty = true;
    }

    Timer {
        id: repaintTimer
        interval: 140
        repeat: true
        running: root.snowActive && root.simRunning
        onTriggered: {
            if (root.snowMaskSource.length > 0 && !root.maskReady) {
                root.ensureMaskLoaded();
                return;
            }
            if (root.sampleEntitiesFn) {
                var ents = root.sampleEntitiesFn();
                if (ents && ents.length > 0) {
                    for (var e = 0; e < ents.length; e++) {
                        var en = ents[e];
                        root.stampEntity(en.key, en.x, en.y, en.r || 5.2, en.step || 3.8);
                    }
                }
            }
            var now = Date.now();
            var arr = root.stamps;
            var writeIdx = 0;
            for (var i = 0; i < arr.length; i++) {
                if ((now - arr[i].born) < arr[i].life) {
                    arr[writeIdx++] = arr[i];
                }
            }
            var expired = (writeIdx !== arr.length);
            if (expired) {
                arr.length = writeIdx;
            }
            if (root.dirty || expired || arr.length > 0) {
                root.dirty = false;
                trailCanvas.requestPaint();
            }
        }
    }

    Canvas {
        id: trailCanvas
        width: 768
        height: 432
        scale: 2.0
        transformOrigin: Item.TopLeft
        smooth: false
        renderStrategy: Canvas.Immediate

        onImageLoaded: {
            if (root.snowMaskSource.length > 0 && trailCanvas.isImageLoaded(root.snowMaskSource)) {
                root.dirty = true;
                trailCanvas.requestPaint();
            }
        }

        function drawPixelBlob(ctx, cx, cy, rx, ry, variant, addNibs) {
            var ix = Math.round(cx);
            var iy = Math.round(cy);
            var irx = Math.max(1, Math.round(rx));
            var iry = Math.max(1, Math.round(ry));

            for (var dy = -iry; dy <= iry; dy++) {
                var t = dy / (iry + 0.35);
                var span = Math.round(irx * Math.sqrt(Math.max(0, 1.0 - t * t)));
                if (span > 0) {
                    ctx.fillRect(ix - span, iy + dy, span * 2, 1);
                }
            }
            if (addNibs && irx >= 3) {
                if (variant === 0) {
                    ctx.fillRect(ix - irx - 1, iy, 1, 1);
                    ctx.fillRect(ix + irx, iy - 1, 1, 1);
                    ctx.fillRect(ix + 1, iy + iry + 1, 2, 1);
                } else if (variant === 1) {
                    ctx.fillRect(ix - irx, iy + 1, 1, 1);
                    ctx.fillRect(ix + irx, iy + 1, 1, 1);
                    ctx.fillRect(ix - 2, iy - iry - 1, 2, 1);
                } else if (variant === 2) {
                    ctx.fillRect(ix - irx - 1, iy - 1, 1, 1);
                    ctx.fillRect(ix + 2, iy - iry - 1, 1, 1);
                    ctx.fillRect(ix - 1, iy + iry + 1, 2, 1);
                } else {
                    ctx.fillRect(ix + irx, iy, 1, 1);
                    ctx.fillRect(ix - 2, iy + iry + 1, 2, 1);
                    ctx.fillRect(ix, iy - iry - 1, 2, 1);
                }
            }
        }

        onPaint: {
            var ctx = getContext("2d");
            ctx.reset();
            ctx.clearRect(0, 0, width, height);

            if (!root.snowActive) return;

            // One-time extraction of 768x432 snow mask bits for O(1) foot-position checks
            if (root.snowMaskSource.length > 0 && !root.maskReady) {
                if (!trailCanvas.isImageLoaded(root.snowMaskSource)) return;
                ctx.drawImage(root.snowMaskSource, 0, 0, width, height);
                var imgData = ctx.getImageData(0, 0, width, height).data;
                var bits = new Uint8Array(width * height);
                for (var bi = 0, pi = 3; bi < bits.length; bi++, pi += 4) {
                    bits[bi] = imgData[pi] > 128 ? 1 : 0;
                }
                root.maskBits = bits;
                root.maskReady = true;
                ctx.clearRect(0, 0, width, height);
            }

            if (root.stamps.length === 0) return;

            var now = Date.now();
            var list = root.stamps;
            var active = [];
            for (var i = 0; i < list.length; i++) {
                var s = list[i];
                var age = (now - s.born) / s.life;
                if (age >= 1.0) continue;
                var sc = age < 0.65 ? 1.0 : Math.max(0.32, 1.0 - ((age - 0.65) / 0.35) * 0.68);
                active.push({
                    x: s.x,
                    y: s.y,
                    rx: s.r * sc,
                    ry: s.r * 0.72 * sc,
                    v: s.v,
                    fresh: age < 0.78
                });
            }
            if (active.length === 0) return;

            // PASS 1: Pushed-up bright sunlit snow rim (lowest layer — merges seamlessly!)
            ctx.fillStyle = "#f4f9ff";
            for (var p1 = 0; p1 < active.length; p1++) {
                var a1 = active[p1];
                drawPixelBlob(ctx, a1.x, a1.y, a1.rx + 1.15, a1.ry + 1.0, a1.v, a1.fresh);
            }

            // PASS 2: Recessed 3/4-view cool slate-blue snow wall (middle layer)
            ctx.fillStyle = "#95afd4";
            for (var p2 = 0; p2 < active.length; p2++) {
                var a2 = active[p2];
                drawPixelBlob(ctx, a2.x, a2.y - 0.35, a2.rx + 0.25, a2.ry + 0.2, a2.v, false);
            }

            // PASS 3: Compacted soft ice-blue trough floor (top layer — fuses all overlaps!)
            ctx.fillStyle = "#c9dbf2";
            for (var p3 = 0; p3 < active.length; p3++) {
                var a3 = active[p3];
                if (a3.rx >= 1.3) {
                    drawPixelBlob(ctx, a3.x, a3.y + 0.4, Math.max(0.8, a3.rx - 0.65), Math.max(0.8, a3.ry - 0.45), a3.v, false);
                }
            }

            // PIXEL-EXACT CLIP: Keep trails strictly inside snow-covered pixels
            // (zero bleed onto adjacent roads, bridges, plazas, tilled fields, water, or walls!)
            if (root.snowMaskSource.length > 0 && trailCanvas.isImageLoaded(root.snowMaskSource)) {
                ctx.globalCompositeOperation = "destination-in";
                ctx.drawImage(root.snowMaskSource, 0, 0, width, height);
                ctx.globalCompositeOperation = "source-over";
            }
        }
    }
}
