import QtQuick

/*
 * Pixel-Art Sand Footsteps Layer (Alternating Left/Right Prints, Fox Paws, Tadpole & Crab Tracks).
 * Clipped pixel-for-pixel against `sandMaskSource` (`*_sand_trail_mask.png`) so
 * prints ONLY exist on bare beach sand — never on wooden boardwalks, huts, rocks,
 * tidepools, grassy dunes, or water.
 *
 * Rendered at half-res (768x432 scaled 2x with smooth: false) for crisp 2x2
 * pixel-art footprints and low paint cost. 0% CPU when sandActive is false.
 */
Item {
    id: root

    width: 1536
    height: 864
    visible: root.sandActive

    property bool sandActive: true
    property bool isRaining: false
    property bool simRunning: true
    // Half-res (768x432) RGBA mask PNG with alpha=255 strictly on bare beach sand
    property string sandMaskSource: ""
    // Optional secondary predicate function(wx, wy) -> bool
    property var canStampFn: null
    // Sampler function() -> [{ key, x, y, kind?, step? }]
    property var sampleEntitiesFn: null

    property var stamps: []
    property var lastPosByKey: ({})
    property bool dirty: false
    property bool maskReady: false
    property var maskBits: null
    readonly property int maxStamps: 320

    function ensureMaskLoaded() {
        if (root.sandMaskSource.length === 0) return;
        if (!trailCanvas.isImageLoaded(root.sandMaskSource)) {
            trailCanvas.loadImage(root.sandMaskSource);
        } else if (!root.maskReady) {
            root.dirty = true;
            trailCanvas.requestPaint();
        }
    }

    Component.onCompleted: {
        if (root.sandActive) root.ensureMaskLoaded();
    }

    onSandMaskSourceChanged: {
        root.maskReady = false;
        root.maskBits = null;
        if (root.sandActive) root.ensureMaskLoaded();
    }

    onSandActiveChanged: {
        if (sandActive) {
            root.ensureMaskLoaded();
        } else {
            root.stamps = [];
            root.lastPosByKey = ({});
            root.dirty = false;
            trailCanvas.requestPaint();
        }
    }

    function hasSandAt(wx, wy) {
        if (root.sandMaskSource.length > 0) {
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

    function stampEntity(key, wx, wy, kind, minStepPx) {
        if (!root.sandActive || !root.simRunning) return;
        if (wx < 8 || wx > 1528 || wy < 8 || wy > 856) return;

        var k = kind || "foot";
        var step = minStepPx || (k === "crab" ? 4.8 : (k === "tiny" ? 5.2 : (k === "paw" ? 6.0 : 6.2)));
        var prev = root.lastPosByKey[key];
        if (!prev) {
            root.lastPosByKey[key] = { x: wx, y: wy, side: 1 };
            return;
        }
        var dx = wx - prev.x;
        var dy = wy - prev.y;
        var d = Math.hypot(dx, dy);
        if (d < step) return;
        if (d > 48) {
            root.lastPosByKey[key] = { x: wx, y: wy, side: prev.side };
            return;
        }

        var nextSide = -prev.side;
        root.lastPosByKey[key] = { x: wx, y: wy, side: nextSide };

        var fx = dx / d;
        var fy = dy / d;
        // Perpendicular unit vector for alternating left/right foot offset
        var px = -fy;
        var py = fx;

        var now = Date.now();
        var life = root.isRaining ? 10500 : (k === "crab" ? 13000 : 21000);

        if (k === "crab") {
            // Crabs leave tiny paired scuttling dots along their sideways path
            for (var cs = -1; cs <= 1; cs += 2) {
                var cx = wx + px * (cs * 2.2) + (Math.random() - 0.5) * 0.6;
                var cy = wy + py * (cs * 2.2) + (Math.random() - 0.5) * 0.6;
                if (!root.hasSandAt(cx, cy)) continue;
                if (root.canStampFn && !root.canStampFn(cx, cy)) continue;
                root.stamps.push({
                    x: cx * 0.5,
                    y: cy * 0.5,
                    fx: fx,
                    fy: fy,
                    k: k,
                    born: now,
                    life: life
                });
            }
        } else {
            var lat = (k === "tiny" ? 1.6 : (k === "paw" ? 2.0 : 2.6)) * nextSide;
            var sx = wx + px * lat + (Math.random() - 0.5) * 0.5;
            var sy = wy + py * lat + (Math.random() - 0.5) * 0.5;
            if (!root.hasSandAt(sx, sy)) return;
            if (root.canStampFn && !root.canStampFn(sx, sy)) return;
            root.stamps.push({
                x: sx * 0.5,
                y: sy * 0.5,
                fx: fx,
                fy: fy,
                k: k,
                born: now,
                life: life
            });
        }

        if (root.stamps.length > root.maxStamps) {
            root.stamps.splice(0, root.stamps.length - root.maxStamps);
        }
        root.dirty = true;
    }

    Timer {
        id: repaintTimer
        interval: 120
        repeat: true
        running: root.sandActive && root.simRunning
        onTriggered: {
            if (root.sandMaskSource.length > 0 && !root.maskReady) {
                root.ensureMaskLoaded();
                return;
            }
            if (root.sampleEntitiesFn) {
                var ents = root.sampleEntitiesFn();
                if (ents && ents.length > 0) {
                    for (var e = 0; e < ents.length; e++) {
                        var en = ents[e];
                        root.stampEntity(en.key, en.x, en.y, en.kind || "foot", en.step || 0);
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
            if (root.sandMaskSource.length > 0 && trailCanvas.isImageLoaded(root.sandMaskSource)) {
                root.dirty = true;
                trailCanvas.requestPaint();
            }
        }

        onPaint: {
            var ctx = getContext("2d");
            ctx.reset();
            ctx.clearRect(0, 0, width, height);

            if (!root.sandActive) return;

            // One-time extraction of 768x432 sand mask bits for O(1) foot-position checks
            if (root.sandMaskSource.length > 0 && !root.maskReady) {
                if (!trailCanvas.isImageLoaded(root.sandMaskSource)) return;
                ctx.drawImage(root.sandMaskSource, 0, 0, width, height);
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
            for (var i = 0; i < list.length; i++) {
                var s = list[i];
                var age = (now - s.born) / s.life;
                if (age >= 1.0) continue;

                // Hold crisp impression for first 55% of life, then gently wind-smooth away
                var alpha = age < 0.55 ? 1.0 : Math.max(0.0, 1.0 - (age - 0.55) / 0.45);
                if (alpha <= 0.04) continue;

                var ix = Math.round(s.x);
                var iy = Math.round(s.y);
                var horiz = Math.abs(s.fx) >= Math.abs(s.fy);

                if (s.k === "crab") {
                    ctx.fillStyle = "rgba(92, 66, 32, " + (0.46 * alpha).toFixed(2) + ")";
                    ctx.fillRect(ix, iy, 1, 1);
                } else if (s.k === "tiny") {
                    // Subtle warm sand lip on SE edge + dainty 1px recessed tadpole print
                    ctx.fillStyle = "rgba(255, 240, 198, " + (0.28 * alpha).toFixed(2) + ")";
                    ctx.fillRect(ix, iy + 1, 1, 1);
                    ctx.fillStyle = "rgba(92, 66, 32, " + (0.52 * alpha).toFixed(2) + ")";
                    ctx.fillRect(ix, iy, 1, 1);
                } else if (s.k === "paw") {
                    // Fox pawprint: warm lip + recessed pad + soft forward toe dot
                    var tx = Math.round(s.fx);
                    var ty = Math.round(s.fy);
                    ctx.fillStyle = "rgba(255, 240, 198, " + (0.30 * alpha).toFixed(2) + ")";
                    ctx.fillRect(ix + 1, iy + 1, 1, 1);
                    ctx.fillStyle = "rgba(88, 62, 30, " + (0.56 * alpha).toFixed(2) + ")";
                    ctx.fillRect(ix, iy, 1, 1);
                    if (tx !== 0 || ty !== 0) {
                        ctx.fillStyle = "rgba(112, 82, 42, " + (0.36 * alpha).toFixed(2) + ")";
                        ctx.fillRect(ix + tx, iy + ty, 1, 1);
                    }
                } else {
                    // Villager / Visitor sand footprint: sunlit SE sand rim + 2px recessed oval print
                    if (horiz) {
                        ctx.fillStyle = "rgba(255, 242, 204, " + (0.36 * alpha).toFixed(2) + ")";
                        ctx.fillRect(ix, iy + 1, 2, 1);
                        ctx.fillStyle = "rgba(88, 62, 30, " + (0.54 * alpha).toFixed(2) + ")";
                        ctx.fillRect(ix, iy, 2, 1);
                        // Soft heel/toe depth pixel on NW shadow wall
                        ctx.fillStyle = "rgba(116, 86, 44, " + (0.28 * alpha).toFixed(2) + ")";
                        ctx.fillRect(ix + (s.fx >= 0 ? 1 : 0), iy - 1, 1, 1);
                    } else {
                        ctx.fillStyle = "rgba(255, 242, 204, " + (0.36 * alpha).toFixed(2) + ")";
                        ctx.fillRect(ix + 1, iy, 1, 2);
                        ctx.fillStyle = "rgba(88, 62, 30, " + (0.54 * alpha).toFixed(2) + ")";
                        ctx.fillRect(ix, iy, 1, 2);
                        ctx.fillStyle = "rgba(116, 86, 44, " + (0.28 * alpha).toFixed(2) + ")";
                        ctx.fillRect(ix - 1, iy + (s.fy >= 0 ? 1 : 0), 1, 1);
                    }
                }
            }

            // PIXEL-EXACT CLIP: Keep footprints strictly inside bare sand pixels
            if (root.sandMaskSource.length > 0 && trailCanvas.isImageLoaded(root.sandMaskSource)) {
                ctx.globalCompositeOperation = "destination-in";
                ctx.drawImage(root.sandMaskSource, 0, 0, width, height);
                ctx.globalCompositeOperation = "source-over";
            }
        }
    }
}
