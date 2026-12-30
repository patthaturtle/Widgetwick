import QtQuick

Item {
    id: root

    property bool simRunning: true
    property bool ecoActive: false
    property string graphicsTier: "normal"
    readonly property bool isEco: ecoActive || graphicsTier === "eco"
    readonly property bool isUltra: !isEco && graphicsTier === "ultra"
    property bool isRaining: false
    property bool isSnowing: false

    width: 1536
    height: 864
    visible: root.simRunning && (root.isRaining || root.isSnowing)

    property real animTime: 0.0
    property var rainDrops: []
    property var rainSplashes: []
    property var snowFlakes: []
    property bool initialized: false
    property string _particleTier: ""

    function _syncParticleTier() {
        var target = root.isEco ? "eco" : (root.isUltra ? "ultra" : "normal");
        if (root.initialized && root._particleTier !== target) {
            root.initParticles();
            if (root.visible) canvas.requestPaint();
        }
    }
    onIsEcoChanged: _syncParticleTier()
    onIsUltraChanged: _syncParticleTier()

    function initParticles() {
        var tier = root.isEco ? "eco" : (root.isUltra ? "ultra" : "normal");
        var rainCount = (tier === "eco") ? 75 : ((tier === "ultra") ? 210 : 115);
        var splashCount = (tier === "eco") ? 10 : ((tier === "ultra") ? 32 : 16);
        var snowCount = (tier === "eco") ? 65 : ((tier === "ultra") ? 170 : 95);

        var rDrops = [];
        for (var i = 0; i < rainCount; i++) {
            var depth = (tier === "ultra") ? (0.40 + Math.random() * 1.05) : (0.55 + Math.random() * 0.75);
            rDrops.push({
                x: Math.random() * 1560,
                y: Math.random() * 880,
                speed: 330 + depth * 220 + Math.random() * 65,
                len: 7 + depth * 6,
                windX: -(42 + depth * 26),
                alpha: 0.28 + depth * 0.36
            });
        }
        root.rainDrops = rDrops;

        var splashes = [];
        for (var sp = 0; sp < splashCount; sp++) {
            splashes.push({
                x: 40 + Math.random() * 1456,
                y: 80 + Math.random() * 750,
                age: Math.random(),
                speed: 1.6 + Math.random() * 1.4
            });
        }
        root.rainSplashes = splashes;

        var flakes = [];
        for (var s = 0; s < snowCount; s++) {
            var sd = (tier === "ultra") ? (0.40 + Math.random() * 1.10) : (0.5 + Math.random() * 0.9);
            var flakeKind = (sd < 0.78) ? 0 : ((s % 5 === 0 && sd >= 0.92) ? 2 : 1);
            flakes.push({
                x: Math.random() * 1560,
                y: Math.random() * 880,
                vy: 28 + sd * 34 + Math.random() * 14,
                vxBase: 8 + Math.random() * 12,
                swayAmp: 12 + Math.random() * 20,
                swayFreq: 0.9 + Math.random() * 1.3,
                phase: Math.random() * 6.283,
                kind: flakeKind,
                alpha: Math.min(0.95, 0.40 + sd * 0.38)
            });
        }
        root.snowFlakes = flakes;
        root._particleTier = tier;
        root.initialized = true;
    }

    Component.onCompleted: initParticles()

    onVisibleChanged: {
        if (visible) {
            if (!root.initialized) initParticles();
            canvas.requestPaint();
        }
    }

    // ~60 FPS ultra, ~28 FPS normal, ~9 FPS eco — ONLY active when raining or snowing!
    Timer {
        id: precipTimer
        interval: root.isEco ? 110 : (root.isUltra ? 16 : 36)
        running: root.visible && root.simRunning && (root.isRaining || root.isSnowing)
        repeat: true
        property double _lastTickMs: 0
        onRunningChanged: if (!running) _lastTickMs = 0
        onTriggered: {
            if (!root.initialized) root.initParticles();
            var now = Date.now();
            var dt = (_lastTickMs > 0) ? ((now - _lastTickMs) / 1000.0) : (precipTimer.interval / 1000.0);
            _lastTickMs = now;
            if (dt < 0.004) dt = 0.004;
            else if (dt > 0.12) dt = 0.12;
            root.animTime += dt;

            if (root.isSnowing) {
                var gust = root.isUltra ? (Math.sin(root.animTime * 0.45) * 14.0) : 0.0;
                var sf = root.snowFlakes;
                for (var s = 0; s < sf.length; s++) {
                    var fl = sf[s];
                    fl.y += fl.vy * dt;
                    fl.x += (fl.vxBase + gust + Math.sin(root.animTime * fl.swayFreq + fl.phase) * fl.swayAmp) * dt;
                    if (fl.y > 872) {
                        fl.y = -8 - Math.random() * 24;
                        fl.x = Math.random() * 1536;
                    }
                    if (fl.x > 1546) fl.x = -10;
                    if (fl.x < -12) fl.x = 1544;
                }
            } else if (root.isRaining) {
                var rd = root.rainDrops;
                for (var i = 0; i < rd.length; i++) {
                    var d = rd[i];
                    d.y += d.speed * dt;
                    d.x += d.windX * dt;
                    if (d.y > 876) {
                        d.y = -14 - Math.random() * 48;
                        d.x = Math.random() * 1620;
                    }
                    if (d.x < -16) d.x += 1572;
                }
                var sp = root.rainSplashes;
                for (var k = 0; k < sp.length; k++) {
                    var p = sp[k];
                    p.age += p.speed * dt;
                    if (p.age >= 1.0) {
                        p.age = 0.0;
                        p.x = 40 + Math.random() * 1456;
                        p.y = 80 + Math.random() * 750;
                    }
                }
            }
            canvas.requestPaint();
        }
    }

    Canvas {
        id: canvas
        anchors.fill: parent
        smooth: false
        antialiasing: false
        renderTarget: Canvas.FramebufferObject
        renderStrategy: Canvas.Cooperative

        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);
            if (!root.visible || !root.initialized) return;

            if (root.isSnowing) {
                var sf = root.snowFlakes;
                for (var s = 0; s < sf.length; s++) {
                    var fl = sf[s];
                    var fx = Math.round(fl.x);
                    var fy = Math.round(fl.y);
                    ctx.fillStyle = "rgba(238, 248, 255, " + fl.alpha.toFixed(2) + ")";
                    if (fl.kind === 0) {
                        // Distant 1x1 pixel flake
                        ctx.fillRect(fx, fy, 1, 1);
                    } else if (fl.kind === 2) {
                        // Occasional foreground 3x3 pixel-cross flake
                        ctx.fillRect(fx - 1, fy, 3, 1);
                        ctx.fillRect(fx, fy - 1, 1, 3);
                    } else {
                        // Mid 2x2 pixel flake
                        ctx.fillRect(fx, fy, 2, 2);
                    }
                }
            } else if (root.isRaining) {
                // Crisp 1px pixel-stepped diagonal raindrops
                var rd = root.rainDrops;
                for (var i = 0; i < rd.length; i++) {
                    var d = rd[i];
                    var rx = Math.round(d.x);
                    var ry = Math.round(d.y);
                    var totalH = Math.max(4, Math.round(d.len));
                    var dx = Math.round(d.windX * 0.024);
                    var steps = Math.abs(dx) + 1;
                    var stepDir = dx < 0 ? -1 : 1;
                    ctx.fillStyle = "rgba(176, 222, 250, " + d.alpha.toFixed(2) + ")";
                    var segY = 0;
                    for (var j = 0; j < steps; j++) {
                        var nextY = Math.round((j + 1) * totalH / steps);
                        var segH = Math.max(1, nextY - segY);
                        ctx.fillRect(rx + j * stepDir, ry + segY, 1, segH);
                        segY = nextY;
                    }
                }

                // Ultra-only subtle horizontal storm wind-mist wisps
                if (root.isUltra) {
                    ctx.fillStyle = "rgba(195, 226, 248, 0.14)";
                    for (var wm = 0; wm < 12; wm++) {
                        var wmx = Math.round(((wm * 173 - root.animTime * (42 + (wm % 3) * 16)) % 1620 + 1620) % 1620 - 60);
                        var wmy = Math.round(80 + wm * 64 + Math.sin(root.animTime * 0.8 + wm) * 10);
                        ctx.fillRect(wmx, wmy, 28 + (wm % 3) * 14, 1);
                    }
                }

                // Crisp integer-snapped pixel-stepped splash ripples
                var sp = root.rainSplashes;
                for (var k = 0; k < sp.length; k++) {
                    var p = sp[k];
                    var a = (1.0 - p.age) * 0.42;
                    if (a <= 0.02) continue;
                    var sx = Math.round(p.x);
                    var sy = Math.round(p.y);
                    ctx.fillStyle = "rgba(196, 232, 255, " + a.toFixed(2) + ")";
                    if (p.age < 0.25) {
                        // Impact flash bar (2x1)
                        ctx.fillRect(sx - 1, sy, 2, 1);
                    } else if (p.age < 0.50) {
                        // Small pixel oval ring (4x3)
                        ctx.fillRect(sx - 1, sy - 1, 2, 1);
                        ctx.fillRect(sx - 1, sy + 1, 2, 1);
                        ctx.fillRect(sx - 2, sy, 1, 1);
                        ctx.fillRect(sx + 1, sy, 1, 1);
                    } else if (p.age < 0.78) {
                        // Medium pixel oval ring (6x3)
                        ctx.fillRect(sx - 2, sy - 1, 4, 1);
                        ctx.fillRect(sx - 2, sy + 1, 4, 1);
                        ctx.fillRect(sx - 3, sy, 1, 1);
                        ctx.fillRect(sx + 2, sy, 1, 1);
                    } else {
                        // Wide pixel-stepped oval ring (8x5)
                        ctx.fillRect(sx - 2, sy - 2, 4, 1);
                        ctx.fillRect(sx - 2, sy + 2, 4, 1);
                        ctx.fillRect(sx - 3, sy - 1, 1, 1);
                        ctx.fillRect(sx + 2, sy - 1, 1, 1);
                        ctx.fillRect(sx - 3, sy + 1, 1, 1);
                        ctx.fillRect(sx + 2, sy + 1, 1, 1);
                        ctx.fillRect(sx - 4, sy, 1, 1);
                        ctx.fillRect(sx + 3, sy, 1, 1);
                    }
                }
            }
        }
    }
}
