import QtQuick

// Ultra-only 24/7 HD-2D atmospheric particle, soaring flock, and micro-weather overlay.
// Renders crisp, integer pixel-snapped effects across all 7 realms at ~25 FPS while
// remaining completely idle (0% CPU) in Eco and Normal modes or when paused/occluded.
Item {
    id: root

    property bool simRunning: true
    property bool ultraActive: false
    property string biomeId: "main"
    property bool isUnderground: false
    property int currentHour: 12
    property bool isRaining: false
    property bool isSnowing: false
    property bool hasGroundSnow: false
    property var villagerRepeater: null
    property var campfires: []
    property bool cursorActive: false
    property real cursorWorldX: -999
    property real cursorWorldY: -999
    property real _lastCurX: -999
    property real _lastCurY: -999

    width: 1536
    height: 864
    visible: root.ultraActive && root.simRunning

    readonly property bool isNight: root.currentHour >= 20 || root.currentHour < 6
    readonly property bool isDaytime: root.currentHour >= 7 && root.currentHour < 19

    property real animTime: 0.0
    property var motes: []
    property string _moteBiome: ""
    property var fxPuffs: []          // dust puffs, rain splashes, winter breath, campfire smoke
    property var flock: null          // { x, y, vx, vy, dir, phase, active }
    property real _nextFlockTime: 0.8 // spawn initial flock quickly after enabling Ultra
    property real _smokeAccum: 0.0
    property real _footAccum: 0.0
    property real _breathAccum: 0.0

    function _paletteForBiome(bid, night) {
        if (bid === "elven") {
            return night
                ? ["#b6f6ff", "#ffe8a0", "#c8e6ff", "#88e0f4"]
                : ["#f2a83c", "#d86438", "#f6d468", "#aef6ff", "#e8844c"];
        }
        if (bid === "undercanopy") {
            return night
                ? ["#7af8f8", "#7cf4a8", "#ffe88c", "#a8fce8"]
                : ["#7af8f8", "#9ef6a2", "#f6ec96", "#c8f29c"];
        }
        if (bid === "duskhollow") {
            return night
                ? ["#b8d8f8", "#dceeff", "#8eb4e4", "#a8c8ec"]
                : ["#c8dceb", "#dceaf4", "#98b8cc", "#e8f2fa"];
        }
        if (bid === "kragdur") {
            return night
                ? ["#ffaa4c", "#74e6f8", "#ffe08c", "#e4f4ff"]
                : ["#e8f4ff", "#ffba5c", "#84e8f8", "#d4e8f8"];
        }
        if (bid === "vilewick") {
            return ["#ff8844", "#c87cff", "#68f4a4", "#ffbe68", "#9a74b8"];
        }
        if (bid === "mrglmire") {
            return night
                ? ["#5cf2dc", "#88f8ff", "#d8fff8", "#48ccb8"]
                : ["#e8fcff", "#98f0f6", "#c8f8ff", "#fff4cc"];
        }
        // main (Widgetwick)
        return night
            ? ["#ffbe66", "#ffe8a6", "#c8dcff", "#ff9848"]
            : ["#f8e88c", "#fff8dc", "#9bc45c", "#d8b24c", "#eef6dc"];
    }

    function initMotes() {
        var cols = root._paletteForBiome(root.biomeId, root.isNight);
        var arr = [];
        for (var i = 0; i < 56; i++) {
            var depth = 0.45 + Math.random() * 0.95;
            var isLeaf = (root.biomeId === "elven" || (root.biomeId === "main" && !root.isNight && i % 5 === 0));
            var isRising = (root.biomeId === "vilewick" || root.biomeId === "undercanopy" || (root.biomeId === "kragdur" && i % 3 === 0));
            arr.push({
                x: Math.random() * 1536,
                y: Math.random() * 864,
                vx: (isLeaf ? 18 : 8) * depth + (Math.random() - 0.35) * 10,
                vy: isRising
                    ? -(7 + depth * 12 + Math.random() * 6)
                    : ((isLeaf ? 14 : 4.5) * depth + Math.random() * 5),
                swayAmp: isLeaf ? (12 + Math.random() * 14) : (6 + Math.random() * 10),
                swayFreq: 0.7 + Math.random() * 1.1,
                phase: Math.random() * 6.283,
                kind: isLeaf ? "leaf" : (i % 3 === 0 ? "big" : (depth > 0.95 ? "big" : "dot")),
                halo: (!isLeaf && (root.isNight || root.biomeId === "undercanopy" || root.biomeId === "vilewick" || i % 4 === 0)),
                color: cols[i % cols.length],
                alpha: Math.min(0.96, 0.48 + depth * 0.34)
            });
        }
        root.motes = arr;
        root._moteBiome = root.biomeId + "|" + (root.isNight ? "n" : "d");
    }

    function _spawnPuff(x, y, vx, vy, life, color, size) {
        var arr = root.fxPuffs;
        if (arr.length >= 72) arr.shift();
        arr.push({ x: x, y: y, vx: vx, vy: vy, age: 0.0, life: life, color: color, size: size });
    }

    function _spawnFlock() {
        var dir = Math.random() < 0.5 ? 1 : -1;
        root.flock = {
            x: dir > 0 ? -48 : 1584,
            y: 96 + Math.random() * 340,
            vx: dir * (58 + Math.random() * 20),
            vy: (Math.random() - 0.5) * 14,
            dir: dir,
            phase: Math.random() * 6.283,
            active: true
        };
    }

    onUltraActiveChanged: {
        if (root.ultraActive) {
            root.initMotes();
            root._nextFlockTime = root.animTime + 1.5;
            atmosCanvas.requestPaint();
        }
    }
    onBiomeIdChanged: if (root.ultraActive) root.initMotes()
    onIsNightChanged: if (root.ultraActive) root.initMotes()

    Timer {
        id: atmosTimer
        interval: 40 // ~25 FPS crisp HD-2D atmosphere
        running: root.ultraActive && root.simRunning
        repeat: true
        property double _lastTickMs: 0
        onRunningChanged: if (!running) _lastTickMs = 0
        onTriggered: {
            var now = Date.now();
            var dt = (_lastTickMs > 0) ? ((now - _lastTickMs) / 1000.0) : 0.04;
            _lastTickMs = now;
            if (dt < 0.008) dt = 0.008;
            else if (dt > 0.10) dt = 0.10;
            root.animTime += dt;

            if (root.motes.length === 0 || root._moteBiome !== (root.biomeId + "|" + (root.isNight ? "n" : "d"))) {
                root.initMotes();
            }

            // 1. Update 24/7 biome motes
            var m = root.motes;
            for (var i = 0; i < m.length; i++) {
                var p = m[i];
                p.x += (p.vx + Math.sin(root.animTime * p.swayFreq + p.phase) * p.swayAmp) * dt;
                p.y += (p.vy + Math.cos(root.animTime * p.swayFreq * 0.8 + p.phase) * 3.5) * dt;
                if (p.x > 1548) p.x = -10;
                else if (p.x < -12) p.x = 1546;
                if (p.y > 876) { p.y = -10; p.x = Math.random() * 1536; }
                else if (p.y < -12) { p.y = 874; p.x = Math.random() * 1536; }
            }

            // 2. Update soaring bird flock (outdoor clear daytime)
            if (!root.isUnderground && root.isDaytime && !root.isRaining && !root.isSnowing) {
                if (root.flock && root.flock.active) {
                    root.flock.x += root.flock.vx * dt;
                    root.flock.y += root.flock.vy * dt + Math.sin(root.animTime * 0.9 + root.flock.phase) * 0.25;
                    if ((root.flock.dir > 0 && root.flock.x > 1620) || (root.flock.dir < 0 && root.flock.x < -84)) {
                        root.flock.active = false;
                        root._nextFlockTime = root.animTime + 8.0 + Math.random() * 6.0;
                    }
                } else if (root.animTime >= root._nextFlockTime) {
                    root._spawnFlock();
                }
            } else if (root.flock) {
                root.flock.active = false;
            }

            // 3. Sample villager footsteps (dust / rain splash) & winter cold breath
            var vRep = root.villagerRepeater;
            if (vRep && vRep.count > 0) {
                root._footAccum += dt;
                if (root._footAccum >= 0.22) {
                    root._footAccum = 0.0;
                    var footSpawned = 0;
                    for (var vi = 0; vi < vRep.count && footSpawned < 4; vi++) {
                        var v = vRep.itemAt(vi);
                        if (!v || !v.visible || !v.isMoving || v.isSleeping || v.isSwimming || v.isUnderMountain) continue;
                        if (Math.random() > 0.45) continue;
                        if (root.isRaining) {
                            root._spawnPuff(v.currentX + (Math.random() * 6 - 3), v.currentY + 1, (Math.random() - 0.5) * 18, -14 - Math.random() * 8, 0.34, "#b8e6ff", 1);
                            footSpawned++;
                        } else if (!root.hasGroundSnow && !root.isSnowing) {
                            root._spawnPuff(v.currentX + (Math.random() * 5 - 2.5), v.currentY + 1, (Math.random() - 0.5) * 8, -5 - Math.random() * 5, 0.58, "#d8c29e", 2);
                            footSpawned++;
                        }
                    }
                }

                if (!root.isUnderground && (root.isSnowing || root.hasGroundSnow)) {
                    root._breathAccum += dt;
                    if (root._breathAccum >= 0.65) {
                        root._breathAccum = 0.0;
                        var breathSpawned = 0;
                        for (var bi = 0; bi < vRep.count && breathSpawned < 3; bi++) {
                            var bv = vRep.itemAt(bi);
                            if (!bv || !bv.visible || bv.isSleeping || bv.isUnderMountain) continue;
                            if (Math.random() > 0.35) continue;
                            var bxOff = bv.facingDirection === 1 ? -5 : (bv.facingDirection === 2 ? 5 : 1);
                            root._spawnPuff(bv.currentX + bxOff, bv.currentY - 17, bxOff * 1.4 + 2.0, -7.5, 1.10, "#eaf6ff", 2);
                            breathSpawned++;
                        }
                    }
                }
            }

            // 4. Universal subtle campfire smoke wisps
            if (root.campfires && root.campfires.length > 0) {
                root._smokeAccum += dt;
                if (root._smokeAccum >= 0.36) {
                    root._smokeAccum = 0.0;
                    for (var ci = 0; ci < root.campfires.length; ci++) {
                        var cf = root.campfires[ci];
                        if (!cf) continue;
                        root._spawnPuff(cf.x + (Math.random() * 4 - 2), cf.y - 10, 4.0 + Math.random() * 3.0, -14.0 - Math.random() * 6.0, 1.65, "#c8d0dc", 3);
                    }
                }
            }

            // 4b. Daytime interactive cursor wind-glint sparkles
            if (root.cursorActive && !root.isNight && !root.isUnderground
                && root.cursorWorldX >= 0 && root.cursorWorldX <= 1536
                && root.cursorWorldY >= 0 && root.cursorWorldY <= 864) {
                if (Math.hypot(root.cursorWorldX - root._lastCurX, root.cursorWorldY - root._lastCurY) >= 6.0) {
                    var spCols = root._paletteForBiome(root.biomeId, false);
                    for (var cs = 0; cs < 2; cs++) {
                        root._spawnPuff(
                            root.cursorWorldX + (Math.random() - 0.5) * 10,
                            root.cursorWorldY + (Math.random() - 0.5) * 8,
                            (Math.random() - 0.5) * 18,
                            -8 - Math.random() * 14,
                            0.65,
                            spCols[(cs + Math.floor(root.animTime * 10)) % spCols.length],
                            2
                        );
                    }
                    root._lastCurX = root.cursorWorldX;
                    root._lastCurY = root.cursorWorldY;
                }
            }

            // 5. Update micro-puffs
            var kept = [];
            for (var ki = 0; ki < root.fxPuffs.length; ki++) {
                var pf = root.fxPuffs[ki];
                pf.age += dt;
                if (pf.age < pf.life) {
                    pf.x += pf.vx * dt;
                    pf.y += pf.vy * dt;
                    kept.push(pf);
                }
            }
            root.fxPuffs = kept;

            atmosCanvas.requestPaint();
        }
    }

    Canvas {
        id: atmosCanvas
        anchors.fill: parent
        smooth: false
        antialiasing: false
        renderTarget: Canvas.FramebufferObject
        renderStrategy: Canvas.Cooperative

        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);
            if (!root.ultraActive) return;

            var t = root.animTime;

            // 0. Rolling low-lying storm / winter ground mist haze (outdoor rain or snow)
            if (!root.isUnderground && (root.isRaining || root.isSnowing)) {
                ctx.fillStyle = root.isSnowing ? "rgba(226, 242, 255, 0.11)" : "rgba(204, 224, 240, 0.08)";
                for (var mi = 0; mi < 5; mi++) {
                    var mw = 210 + (mi % 2) * 90;
                    var mx = Math.round(((mi * 360 + t * (16 + mi * 4)) % (1536 + mw)) - mw);
                    var my = Math.round(672 + mi * 36 + Math.sin(t * 0.55 + mi * 1.4) * 8);
                    ctx.globalAlpha = 1.0;
                    ctx.fillRect(mx, my, mw, 18);
                    ctx.globalAlpha = 0.55;
                    ctx.fillRect(mx + 22, my - 8, Math.max(40, mw - 44), 8);
                }
                ctx.globalAlpha = 1.0;
            }

            // 1. 24/7 Biome atmospheric motes (84 readable particles with soft glow halos)
            var m = root.motes;
            for (var i = 0; i < m.length; i++) {
                var p = m[i];
                var tw = 0.68 + 0.32 * Math.sin(t * 2.2 + p.phase);
                var ma = Math.max(0.10, p.alpha * tw);
                ctx.fillStyle = p.color;
                var px = Math.round(p.x);
                var py = Math.round(p.y);
                if (p.halo) {
                    ctx.globalAlpha = ma * 0.24;
                    ctx.fillRect(px - 1, py - 1, 4, 4);
                }
                ctx.globalAlpha = ma;
                if (p.kind === "leaf") {
                    if (Math.sin(t * 4.5 + p.phase) >= 0) {
                        ctx.fillRect(px, py, 3, 1);
                        ctx.fillRect(px + 1, py + 1, 2, 1);
                    } else {
                        ctx.fillRect(px + 1, py, 3, 1);
                        ctx.fillRect(px, py + 1, 2, 1);
                    }
                } else if (p.kind === "big") {
                    ctx.fillRect(px, py, 2, 2);
                } else {
                    ctx.fillRect(px, py, 1, 1);
                }
            }

            // 2. Micro-puffs (dust, rain splashes, cold breath, campfire smoke)
            var puffs = root.fxPuffs;
            for (var k = 0; k < puffs.length; k++) {
                var pf = puffs[k];
                var u = pf.age / Math.max(0.05, pf.life);
                var a = (u < 0.2 ? (u / 0.2) : (1.0 - (u - 0.2) / 0.8)) * 0.56;
                if (a <= 0.03) continue;
                ctx.globalAlpha = a;
                ctx.fillStyle = pf.color;
                var sz = pf.size + (pf.size >= 2 && u > 0.5 ? 1 : 0);
                ctx.fillRect(Math.round(pf.x - sz * 0.5), Math.round(pf.y - sz * 0.5), sz, Math.max(1, sz - 1));
            }

            // 3. Soaring 5-bird V-formation with stepped ground shadows
            if (root.flock && root.flock.active) {
                var fl = root.flock;
                var offsets = [
                    { dx: 0, dy: 0 },
                    { dx: -16 * fl.dir, dy: -11 },
                    { dx: -16 * fl.dir, dy: 11 },
                    { dx: -32 * fl.dir, dy: -21 },
                    { dx: -32 * fl.dir, dy: 21 }
                ];
                for (var bi = 0; bi < offsets.length; bi++) {
                    var bx = Math.round(fl.x + offsets[bi].dx);
                    var by = Math.round(fl.y + offsets[bi].dy);
                    var wing = Math.sin(t * 7.2 + bi * 1.05);

                    // Ground shadow 64px below
                    ctx.globalAlpha = 0.20;
                    ctx.fillStyle = "#101420";
                    ctx.fillRect(bx - 4, by + 64, 9, 1);
                    ctx.fillRect(bx - 1, by + 63, 3, 3);

                    // Bird silhouette (crisp pixel V)
                    ctx.globalAlpha = 0.84;
                    ctx.fillStyle = "#1c2434";
                    ctx.fillRect(bx, by, 3, 1); // body
                    if (wing > 0.25) {
                        ctx.fillRect(bx - 3, by - 2, 3, 2);
                        ctx.fillRect(bx + 3, by - 2, 3, 2);
                        ctx.fillRect(bx - 6, by - 3, 3, 1);
                        ctx.fillRect(bx + 6, by - 3, 3, 1);
                    } else if (wing < -0.25) {
                        ctx.fillRect(bx - 3, by + 1, 3, 2);
                        ctx.fillRect(bx + 3, by + 1, 3, 2);
                        ctx.fillRect(bx - 6, by + 2, 3, 1);
                        ctx.fillRect(bx + 6, by + 2, 3, 1);
                    } else {
                        ctx.fillRect(bx - 5, by, 5, 1);
                        ctx.fillRect(bx + 3, by, 5, 1);
                    }
                }
            }

            ctx.globalAlpha = 1.0;
        }
    }
}
