import QtQuick

Item {
    id: root

    property bool simRunning: true
    property bool isNight: false
    property bool isRaining: false
    property bool isSnowing: false
    property int pcCpu: 0
    property real animTime: 0.0

    property var forgeSparks: []
    property var kettleEmbers: []
    property real kettleBoost: 0.0
    property real ambientEmberTimer: 0.6
    property var musicNotes: []
    property var sporePuffs: []
    property var sporeRings: []
    property var rainRipples: []
    property var jumpingFish: []
    property real jumpFishTimer: 3.0
    property var shootingStar: null
    property real shootingStarTimer: 13.0
    property var forestPollen: []
    property var glowSpores: []
    property var weatherDrops: []
    property var scraps: []
    property bool oreCartActive: false
    property real oreCartProgress: 0.0
    property int kettleBowlCount: 4
    property var creekFrogs: [
        { x: 176,  y: 480, hop: 0.0, cd: 3.0 },
        { x: 404,  y: 488, hop: 0.0, cd: 5.2 },
        { x: 748,  y: 646, hop: 0.0, cd: 4.1 },
        { x: 1168, y: 578, hop: 0.0, cd: 6.4 }
    ]

    function dropScraps(sx, sy) {
        var nextS = root.scraps.slice();
        for (var i = 0; i < 6; i++) {
            nextS.push({
                x: sx + (Math.random() - 0.5) * 20,
                y: sy + (Math.random() - 0.5) * 14,
                life: 9.0 + Math.random() * 4.0
            });
        }
        if (nextS.length > 20) nextS = nextS.slice(nextS.length - 20);
        root.scraps = nextS;
    }

    function triggerOreCartRun() {
        if (root.oreCartActive) return;
        root.oreCartActive = true;
        root.oreCartProgress = 0.0;
        burstForgeSparks(510, 798, 6);
    }

    readonly property var chimneys: [
        { x: 1054, y: 206, phase: 0.3, rate: 0.36, tint: "warm" },  // Bento's Canteen
        { x: 445,  y: 554, phase: 1.5, rate: 0.44, tint: "forge" }, // Scrapwick Waterwheel Forge
        { x: 575,  y: 202, phase: 2.7, rate: 0.32, tint: "warm" },  // Chef Morel's Kitchen
        { x: 415,  y: 716, phase: 3.9, rate: 0.34, tint: "warm" },  // Skillet Burrow
        { x: 1135, y: 374, phase: 5.0, rate: 0.30, tint: "warm" }   // Felyne Lodge
    ]

    readonly property var lanternMoths: [
        { cx: 660,  cy: 402, rx: 6, ry: 4, phase: 0.4, speed: 4.3, col: "#aefcf8" },
        { cx: 878,  cy: 402, rx: 6, ry: 4, phase: 1.8, speed: 4.1, col: "#fff0b2" },
        { cx: 768,  cy: 556, rx: 7, ry: 4, phase: 2.9, speed: 4.5, col: "#fff0b2" },
        { cx: 455,  cy: 262, rx: 6, ry: 4, phase: 3.7, speed: 4.2, col: "#aefcf8" },
        { cx: 1020, cy: 284, rx: 6, ry: 5, phase: 4.6, speed: 4.0, col: "#fff0b2" },
        { cx: 534,  cy: 610, rx: 7, ry: 4, phase: 5.4, speed: 4.4, col: "#ffe69c" }
    ]

    width: 1536
    height: 864

    Component.onCompleted: {
        // Gentle sunlit woodland pollen & drifting moss-motes
        var pollen = [];
        for (var i = 0; i < 20; i++) {
            pollen.push({
                x: Math.random() * 1536,
                y: Math.random() * 864,
                vx: 6 + Math.random() * 8,
                vy: 3 + Math.random() * 5,
                phase: Math.random() * 6.28,
                col: (i % 3 === 0) ? "#f6ec96" : ((i % 3 === 1) ? "#c8f29c" : "#aef6ee")
            });
        }
        root.forestPollen = pollen;

        // Twilight & night bioluminescent cyan & golden spores floating over quarters & creek!
        root.glowSpores = [
            { cx: 340,  cy: 356, rx: 38, ry: 24, phase: 0.3, speed: 1.4, col: "#8af8f8" },
            { cx: 215,  cy: 268, rx: 36, ry: 22, phase: 1.8, speed: 1.2, col: "#8af8f8" },
            { cx: 400,  cy: 248, rx: 32, ry: 20, phase: 2.9, speed: 1.5, col: "#aefcf0" },
            { cx: 768,  cy: 465, rx: 68, ry: 44, phase: 0.9, speed: 1.1, col: "#ffe68a" },
            { cx: 518,  cy: 572, rx: 28, ry: 20, phase: 3.4, speed: 1.6, col: "#ffe28a" },
            { cx: 195,  cy: 590, rx: 34, ry: 22, phase: 4.1, speed: 1.3, col: "#7cf4a6" },
            { cx: 1085, cy: 274, rx: 46, ry: 24, phase: 2.2, speed: 1.2, col: "#ffe896" },
            { cx: 1090, cy: 592, rx: 48, ry: 26, phase: 5.0, speed: 1.3, col: "#8af8f8" },
            { cx: 1358, cy: 676, rx: 36, ry: 22, phase: 1.2, speed: 1.4, col: "#aefcf0" },
            { cx: 805,  cy: 120, rx: 40, ry: 20, phase: 3.9, speed: 1.5, col: "#92f6fa" }
        ];
    }

    function burstForgeSparks(fx, fy, count) {
        var next = root.forgeSparks.slice();
        var n = count || 12;
        for (var i = 0; i < n; i++) {
            next.push({
                x: fx + (Math.random() * 8 - 4),
                y: fy + (Math.random() * 4 - 2),
                vx: (Math.random() - 0.5) * 32,
                vy: -(16 + Math.random() * 20),
                life: 0.7 + Math.random() * 0.3,
                col: (i % 2 === 0) ? "#ffba42" : "#fff2a8"
            });
        }
        root.forgeSparks = next;
        canvas.requestPaint();
    }

    function emitLuteNotes(hx, hy, count) {
        var next = root.musicNotes.slice();
        var n = count || 3;
        for (var i = 0; i < n; i++) {
            next.push({
                x: hx + (Math.random() - 0.5) * 14,
                y: hy - 4,
                vx: (Math.random() - 0.5) * 10,
                vy: -(14 + Math.random() * 10),
                life: 1.4 + Math.random() * 0.5,
                glyph: (i % 2 === 0) ? "♪" : "♫"
            });
        }
        root.musicNotes = next;
        canvas.requestPaint();
    }

    function burstSporePuff(sx, sy, colorHex) {
        var next = root.sporePuffs.slice();
        for (var i = 0; i < 8; i++) {
            next.push({
                x: sx + (Math.random() - 0.5) * 10,
                y: sy + (Math.random() - 0.5) * 6,
                vx: (Math.random() - 0.5) * 18,
                vy: -(10 + Math.random() * 14),
                life: 1.0 + Math.random() * 0.4,
                col: colorHex || "#8af8f8"
            });
        }
        root.sporePuffs = next;
        canvas.requestPaint();
    }

    function stokeKettleFire() {
        root.kettleBoost = 1.0;
        var nextE = root.kettleEmbers.slice();
        for (var i = 0; i < 16; i++) {
            nextE.push({
                x: 768 + (Math.random() - 0.5) * 18,
                y: 458 + (Math.random() - 0.5) * 6,
                vx: (Math.random() - 0.5) * 16,
                vy: -(18 + Math.random() * 24),
                life: 0.9 + Math.random() * 0.8
            });
        }
        root.kettleEmbers = nextE;
        triggerSporeRing(768, 452, "#ffe68a");
        canvas.requestPaint();
    }

    function triggerSporeRing(rx, ry, colHex) {
        var nextR = root.sporeRings.slice();
        nextR.push({ x: rx, y: ry, r: 4.0, alpha: 0.92, col: colHex || "#8af8f8" });
        nextR.push({ x: rx, y: ry, r: 1.0, alpha: 1.0, col: colHex || "#8af8f8" });
        root.sporeRings = nextR;
        canvas.requestPaint();
    }

    function spawnCreekFish(fx, fy) {
        var nextF = root.jumpingFish.slice();
        var tx = fx || (680 + Math.random() * 440);
        var ty = fy || (tx < 900 ? 636 : 582);
        nextF.push({
            x: tx,
            y: ty,
            dir: (Math.random() < 0.5 ? 1 : -1),
            progress: 0.0
        });
        root.jumpingFish = nextF;
        var nextRR = root.rainRipples.slice();
        nextRR.push({ x: tx, y: ty, r: 2.0, alpha: 0.85 });
        root.rainRipples = nextRR;
        canvas.requestPaint();
    }

    // ~12 FPS ambient animation timer (~4.5 FPS in Eco Mode; zero-drain when scene is unloaded!)
    Timer {
        interval: (root.parent && root.parent.ecoActive) ? 220 : ((root.parent && root.parent.ultraActive) ? 50 : 85)
        running: root.simRunning
        repeat: true
        onTriggered: {
            var dt = interval / 1000.0;
            root.animTime += dt;

            for (var i = 0; i < root.forestPollen.length; i++) {
                var p = root.forestPollen[i];
                p.x += p.vx * dt;
                p.y += (p.vy + Math.sin(root.animTime * 2.0 + p.phase) * 3.0) * dt;
                if (p.x > 1544) p.x = -8;
                if (p.y > 872) { p.y = -8; p.x = Math.random() * 1536; }
            }

            if (root.forgeSparks.length > 0) {
                var keptS = [];
                for (var s = 0; s < root.forgeSparks.length; s++) {
                    var sp = root.forgeSparks[s];
                    sp.x += sp.vx * dt;
                    sp.y += sp.vy * dt;
                    sp.vy += 42 * dt;
                    sp.life -= dt;
                    if (sp.life > 0) keptS.push(sp);
                }
                root.forgeSparks = keptS;
            }

            if (root.musicNotes.length > 0) {
                var keptN = [];
                for (var n = 0; n < root.musicNotes.length; n++) {
                    var mn = root.musicNotes[n];
                    mn.x += (mn.vx + Math.sin(root.animTime * 4 + n) * 4) * dt;
                    mn.y += mn.vy * dt;
                    mn.life -= dt;
                    if (mn.life > 0) keptN.push(mn);
                }
                root.musicNotes = keptN;
            }

            if (root.sporePuffs.length > 0) {
                var keptP = [];
                for (var k = 0; k < root.sporePuffs.length; k++) {
                    var pf = root.sporePuffs[k];
                    pf.x += pf.vx * dt;
                    pf.y += pf.vy * dt;
                    pf.life -= dt;
                    if (pf.life > 0) keptP.push(pf);
                }
                root.sporePuffs = keptP;
            }

            // Ambient rising embers beneath Great Kettle Hearth
            if (root.kettleBoost > 0) root.kettleBoost = Math.max(0, root.kettleBoost - dt * 0.65);
            root.ambientEmberTimer -= dt;
            if (root.ambientEmberTimer <= 0) {
                root.ambientEmberTimer = root.isNight ? 0.45 : 0.95;
                var nextKE = root.kettleEmbers.slice();
                nextKE.push({
                    x: 768 + (Math.random() - 0.5) * 16,
                    y: 458,
                    vx: (Math.random() - 0.5) * 8,
                    vy: -(12 + Math.random() * 14),
                    life: 0.9 + Math.random() * 0.6
                });
                if (nextKE.length > 26) nextKE = nextKE.slice(nextKE.length - 26);
                root.kettleEmbers = nextKE;
            }
            if (root.kettleEmbers.length > 0) {
                var keptKE = [];
                for (var ke = 0; ke < root.kettleEmbers.length; ke++) {
                    var emb = root.kettleEmbers[ke];
                    emb.x += (emb.vx + Math.sin(root.animTime * 5 + ke) * 4) * dt;
                    emb.y += emb.vy * dt;
                    emb.life -= dt;
                    if (emb.life > 0) keptKE.push(emb);
                }
                root.kettleEmbers = keptKE;
            }

            if (root.sporeRings.length > 0) {
                var keptSR = [];
                for (var sri = 0; sri < root.sporeRings.length; sri++) {
                    var sro = root.sporeRings[sri];
                    sro.r += 24 * dt;
                    sro.alpha -= 0.78 * dt;
                    if (sro.alpha > 0.02 && sro.r < 42) keptSR.push(sro);
                }
                root.sporeRings = keptSR;
            }

            // Raindrop water ripples across Lily-Pad Creek
            if (root.isRaining && Math.random() < 0.55) {
                var nextRR = root.rainRipples.slice();
                var rx = 120 + Math.random() * 1300;
                var ry = (rx < 500) ? 482 : ((rx < 960) ? 634 : 566);
                nextRR.push({ x: rx, y: ry + (Math.random() - 0.5) * 26, r: 1.0, alpha: 0.72 });
                if (nextRR.length > 18) nextRR = nextRR.slice(nextRR.length - 18);
                root.rainRipples = nextRR;
            }
            if (root.rainRipples.length > 0) {
                var keptRR = [];
                for (var rri = 0; rri < root.rainRipples.length; rri++) {
                    var rro = root.rainRipples[rri];
                    rro.r += 14 * dt;
                    rro.alpha -= 0.85 * dt;
                    if (rro.alpha > 0.02 && rro.r < 12) keptRR.push(rro);
                }
                root.rainRipples = keptRR;
            }

            // Occasional jumping trout in Lily-Pad Creek
            root.jumpFishTimer -= dt;
            if (root.jumpFishTimer <= 0 && !root.isSnowing) {
                root.jumpFishTimer = 6.5 + Math.random() * 9.5;
                root.spawnCreekFish();
            }
            if (root.jumpingFish.length > 0) {
                var keptJF = [];
                for (var jfi = 0; jfi < root.jumpingFish.length; jfi++) {
                    var jfo = root.jumpingFish[jfi];
                    jfo.progress += dt * 1.45;
                    if (jfo.progress < 1.0) keptJF.push(jfo);
                }
                root.jumpingFish = keptJF;
            }

            // Night shooting stars glimpsed through the giant forest canopy!
            if (root.isNight && !root.isRaining) {
                root.shootingStarTimer -= dt;
                if (root.shootingStarTimer <= 0 && !root.shootingStar) {
                    root.shootingStarTimer = 18.0 + Math.random() * 20.0;
                    root.shootingStar = {
                        x: 280 + Math.random() * 920,
                        y: 16 + Math.random() * 120,
                        vx: 220 + Math.random() * 100,
                        vy: 80 + Math.random() * 50,
                        life: 0.50
                    };
                }
            }
            if (root.shootingStar) {
                root.shootingStar.x += root.shootingStar.vx * dt;
                root.shootingStar.y += root.shootingStar.vy * dt;
                root.shootingStar.life -= dt;
                if (root.shootingStar.life <= 0) root.shootingStar = null;
            }

            // Update Scrapwick Ore Minecart shuttle along iron rails
            if (root.oreCartActive) {
                root.oreCartProgress += dt * 0.22;
                if (root.oreCartProgress >= 1.0) {
                    root.oreCartActive = false;
                    root.oreCartProgress = 0.0;
                }
            }

            // Update lily-pad creek frogs
            for (var fi = 0; fi < root.creekFrogs.length; fi++) {
                var fr = root.creekFrogs[fi];
                if (fr.hop > 0) {
                    fr.hop = Math.max(0, fr.hop - dt * 2.4);
                } else {
                    fr.cd -= dt;
                    if (fr.cd <= 0 && !root.isSnowing) {
                        fr.hop = 1.0;
                        fr.cd = 4.5 + Math.random() * 6.5;
                    }
                }
            }

            // Update dropped Poogie/Boar scraps
            if (root.scraps.length > 0) {
                var keptSc = [];
                for (var sci = 0; sci < root.scraps.length; sci++) {
                    root.scraps[sci].life -= dt;
                    if (root.scraps[sci].life > 0) keptSc.push(root.scraps[sci]);
                }
                root.scraps = keptSc;
            }

            // Rain & snow are rendered by shared VillagePrecipitation layer at z=2500
            if (false && (root.isRaining || root.isSnowing)) {
                var vyW = root.isSnowing ? 46 : 260;
                var vxW = root.isSnowing ? 18 : -44;
                for (var w = 0; w < root.weatherDrops.length; w++) {
                    var wd = root.weatherDrops[w];
                    wd.x += vxW * wd.speed * dt;
                    wd.y += vyW * wd.speed * dt;
                    if (wd.y > 868) { wd.y = -8; wd.x = Math.random() * 1536; }
                    if (wd.x < -8) wd.x = 1544;
                    if (wd.x > 1544) wd.x = -8;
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
            var t = root.animTime;
            var frame10 = Math.floor(t * 10);
            var frame6 = Math.floor(t * 6);

            // Pixel-art helpers (strict integer coords, zero anti-aliasing)
            function drawPixelPuff(cx, cy, r) {
                var icx = Math.round(cx), icy = Math.round(cy);
                var ir = Math.max(1, Math.round(r));
                if (ir === 1) {
                    ctx.fillRect(icx, icy, 2, 2);
                } else if (ir === 2) {
                    ctx.fillRect(icx - 1, icy - 2, 2, 4);
                    ctx.fillRect(icx - 2, icy - 1, 4, 2);
                } else if (ir === 3) {
                    ctx.fillRect(icx - 1, icy - 3, 2, 1);
                    ctx.fillRect(icx - 2, icy - 2, 4, 4);
                    ctx.fillRect(icx - 3, icy - 1, 6, 2);
                    ctx.fillRect(icx - 1, icy + 2, 2, 1);
                } else {
                    for (var dy = -ir; dy <= ir; dy++) {
                        var hw = Math.floor(Math.sqrt(ir * ir - dy * dy) + 0.35);
                        if (hw > 0) {
                            ctx.fillRect(icx - hw, icy + dy, hw * 2, 1);
                        }
                    }
                }
            }

            function drawPixelOvalRing(cx, cy, rx, ry) {
                var icx = Math.round(cx), icy = Math.round(cy);
                var irx = Math.max(1, Math.round(rx)), iry = Math.max(1, Math.round(ry));
                var rx2 = irx * irx, ry2 = iry * iry;
                var x = 0, y = iry;
                var px = 0, py = 2 * rx2 * y;
                var p = Math.round(ry2 - rx2 * iry + 0.25 * rx2);
                var seen = {};
                function plot4(ox, oy) {
                    var pts = [[icx + ox, icy + oy], [icx - ox, icy + oy], [icx + ox, icy - oy], [icx - ox, icy - oy]];
                    for (var q = 0; q < 4; q++) {
                        var key = pts[q][0] + "," + pts[q][1];
                        if (!seen[key]) { seen[key] = 1; ctx.fillRect(pts[q][0], pts[q][1], 1, 1); }
                    }
                }
                while (px < py) {
                    plot4(x, y);
                    x++;
                    px += 2 * ry2;
                    if (p < 0) p += ry2 + px;
                    else { y--; py -= 2 * rx2; p += ry2 + px - py; }
                }
                p = Math.round(ry2 * (x + 0.5) * (x + 0.5) + rx2 * (y - 1) * (y - 1) - rx2 * ry2);
                while (y >= 0) {
                    plot4(x, y);
                    y--;
                    py -= 2 * rx2;
                    if (p > 0) p += rx2 - py;
                    else { x++; px += 2 * ry2; p += rx2 - py + px; }
                }
            }

            function drawPixelLine(x0, y0, x1, y1) {
                var ix0 = Math.round(x0), iy0 = Math.round(y0);
                var ix1 = Math.round(x1), iy1 = Math.round(y1);
                var dx = Math.abs(ix1 - ix0), dy = -Math.abs(iy1 - iy0);
                var sx = ix0 < ix1 ? 1 : -1, sy = iy0 < iy1 ? 1 : -1;
                var err = dx + dy;
                var guard = 0;
                while (guard++ < 120) {
                    ctx.fillRect(ix0, iy0, 1, 1);
                    if (ix0 === ix1 && iy0 === iy1) break;
                    var e2 = 2 * err;
                    if (e2 >= dy) { err += dy; ix0 += sx; }
                    if (e2 <= dx) { err += dx; iy0 += sy; }
                }
            }

            function drawPixelFlameTongue(bx, by, h, w, sway) {
                var ih = Math.max(2, Math.round(h));
                var iw = Math.max(2, Math.round(w));
                for (var row = 0; row < ih; row++) {
                    var frac = row / Math.max(1, ih - 1);
                    var rw = Math.max(1, Math.round(iw * (1.0 - frac * 0.85)));
                    var ox = Math.round(sway * frac * frac);
                    ctx.fillRect(bx + ox - Math.floor(rw / 2), by - row, rw, 1);
                }
            }

            // 1. Crackling Great Kettle Hearth Campfire (charred logs, embers, multi-tongue pixel flames)
            var flk = 1.0 + Math.sin(t * 9.0) * 0.16 + root.kettleBoost * 0.45;
            // Ground scorch shadow & charred logs
            ctx.fillStyle = "rgba(22, 12, 8, 0.6)";
            ctx.fillRect(755, 463, 26, 2);
            ctx.fillStyle = "#261812";
            ctx.fillRect(756, 461, 24, 3);
            ctx.fillStyle = "#3e271b";
            ctx.fillRect(757, 460, 22, 2);
            ctx.fillStyle = "#563826";
            ctx.fillRect(758, 460, 6, 1);
            ctx.fillRect(772, 460, 6, 1);
            // Diagonal crossed charred log ends
            ctx.fillStyle = "#1f1410";
            ctx.fillRect(756, 459, 3, 2);
            ctx.fillRect(777, 459, 3, 2);
            ctx.fillStyle = "#4d3122";
            ctx.fillRect(757, 459, 1, 1);
            ctx.fillRect(778, 459, 1, 1);
            // Glowing ember bed
            ctx.fillStyle = "#7a2210";
            ctx.fillRect(760, 459, 16, 2);
            ctx.fillStyle = "#c84418";
            ctx.fillRect(761 + (frame6 % 2), 459, 4, 1);
            ctx.fillRect(768, 459, 5 - (frame6 % 2), 1);
            ctx.fillStyle = "#ff8228";
            ctx.fillRect(762, 459, 2, 1);
            ctx.fillRect(769 + (frame6 % 2), 459, 2, 1);
            ctx.fillRect(774 - (frame6 % 2), 459, 1, 1);
            // Multi-tongue pixel flames: deep orange -> amber -> yellow-white core
            var swL = ((frame10) % 3) - 1;
            var swC = ((frame10 + 1) % 3) - 1;
            var swR = ((frame10 + 2) % 3) - 1;
            var hC = Math.round(7 * flk);
            var hL = Math.round(4.5 * flk);
            var hR = Math.round(5 * flk);
            // Outer deep orange silhouette
            ctx.fillStyle = "rgba(218, 76, 22, 0.90)";
            drawPixelFlameTongue(763, 459, hL, 5, swL);
            drawPixelFlameTongue(768, 459, hC, 8, swC);
            drawPixelFlameTongue(773, 459, hR, 5, swR);
            // Mid amber tongues
            ctx.fillStyle = "rgba(255, 164, 48, 0.94)";
            drawPixelFlameTongue(763, 459, hL - 1, 3, swL);
            drawPixelFlameTongue(768, 459, hC - 1, 5, swC);
            drawPixelFlameTongue(773, 459, hR - 1, 3, swR);
            // Bright yellow-white core
            ctx.fillStyle = "#fff2a2";
            drawPixelFlameTongue(768, 459, Math.max(2, hC - 3), 3, swC);
            ctx.fillStyle = "#ffffff";
            ctx.fillRect(767, 458, 2, 1);

            // Pixel-clustered rising warm kettle steam puffs
            for (var st = 0; st < 4; st++) {
                var prog = ((t * 0.45 + st * 0.25) % 1.0);
                var sx = Math.round(768 + Math.sin(t * 2.2 + st * 1.7) * 7);
                var sy = Math.round(442 - prog * 28);
                var sr = Math.round(2.5 + prog * 3.5);
                var sal = (1.0 - prog) * 0.34;
                ctx.fillStyle = "rgba(232, 228, 208, " + sal.toFixed(2) + ")";
                drawPixelPuff(sx, sy, sr);
                ctx.fillStyle = "rgba(254, 250, 236, " + (sal * 0.95).toFixed(2) + ")";
                drawPixelPuff(sx - 1, sy - 1, Math.max(1, sr - 1));
            }
            // Rising ember sparks
            for (var ke2 = 0; ke2 < root.kettleEmbers.length; ke2++) {
                var e2 = root.kettleEmbers[ke2];
                ctx.globalAlpha = Math.max(0, Math.min(1, e2.life));
                ctx.fillStyle = (ke2 % 3 === 0) ? "#fff4a8" : ((ke2 % 2 === 0) ? "#ffcf5c" : "#ff8838");
                ctx.fillRect(Math.round(e2.x), Math.round(e2.y), 1, 1);
                if (e2.life > 0.55) {
                    ctx.fillStyle = "rgba(255, 136, 56, 0.55)";
                    ctx.fillRect(Math.round(e2.x), Math.round(e2.y) + 1, 1, 1);
                }
            }
            ctx.globalAlpha = 1.0;

            // 1b. Pixel-clustered Chimney Smoke Plumes from Canteen, Forge, Kitchens & Lodge
            for (var ch = 0; ch < root.chimneys.length; ch++) {
                var cm = root.chimneys[ch];
                for (var sp_i = 0; sp_i < 3; sp_i++) {
                    var pr = ((t * cm.rate + cm.phase + sp_i * 0.33) % 1.0);
                    var csx = Math.round(cm.x + Math.sin(t * 1.4 + cm.phase + sp_i) * 4.5 + pr * 7);
                    var csy = Math.round(cm.y - pr * 24);
                    var csr = Math.round(2.0 + pr * 3.2);
                    var cal = (1.0 - pr) * (root.isNight ? 0.30 : 0.24);
                    if (cm.tint === "forge") {
                        ctx.fillStyle = "rgba(138, 130, 128, " + (cal * 1.25).toFixed(2) + ")";
                        drawPixelPuff(csx, csy, csr);
                        ctx.fillStyle = "rgba(196, 188, 182, " + (cal * 0.85).toFixed(2) + ")";
                        drawPixelPuff(csx - 1, csy - 1, Math.max(1, csr - 1));
                    } else {
                        ctx.fillStyle = "rgba(220, 214, 200, " + (cal * 0.95).toFixed(2) + ")";
                        drawPixelPuff(csx, csy, csr);
                        ctx.fillStyle = "rgba(248, 244, 232, " + cal.toFixed(2) + ")";
                        drawPixelPuff(csx - 1, csy - 1, Math.max(1, csr - 1));
                    }
                }
            }

            // 2. Live Turning Shaded Wooden-Slat Waterwheel & Stepped Creek Shimmers (x=516..528, y=555..598)
            var phaseY = (t * 14.0) % 6.0;
            // Recessed dark wheel housing
            ctx.fillStyle = "#1a120d";
            ctx.fillRect(516, 555, 13, 41);
            ctx.fillStyle = "#2d1f16";
            ctx.fillRect(518, 556, 9, 39);
            // Rotating wooden paddle slats (wet/darkened on lower half)
            for (var py = 556 + phaseY; py < 594; py += 6.0) {
                var rY = Math.round(py);
                var isWet = (rY >= 580);
                // Main plank
                ctx.fillStyle = isWet ? "#563b26" : "#a87442";
                ctx.fillRect(518, rY, 9, 3);
                // Top bevel highlight
                ctx.fillStyle = isWet ? "#7c5636" : "#dfb276";
                ctx.fillRect(518, rY, 9, 1);
                // Wet glint / dry shadow underside
                ctx.fillStyle = isWet ? "#284850" : "#5e3d20";
                ctx.fillRect(518, rY + 3, 9, 1);
                if (isWet) {
                    ctx.fillStyle = "#98ecf2";
                    ctx.fillRect(519 + ((rY + frame6) % 3), rY, 2, 1);
                }
            }
            // Iron side rims with moving rivets
            ctx.fillStyle = "#3a424c";
            ctx.fillRect(516, 555, 2, 41);
            ctx.fillRect(527, 555, 2, 41);
            ctx.fillStyle = "#6c7886";
            ctx.fillRect(516, 555, 1, 39);
            ctx.fillRect(527, 555, 1, 39);
            ctx.fillStyle = "#9aa8b8";
            for (var ryRiv = 557 + Math.round(phaseY); ryRiv < 594; ryRiv += 6) {
                ctx.fillRect(516, ryRiv, 1, 1);
                ctx.fillRect(527, ryRiv, 1, 1);
            }
            // Horizontal axle shadow across wheel center
            ctx.fillStyle = "rgba(18, 12, 8, 0.55)";
            ctx.fillRect(518, 574, 9, 3);
            ctx.fillStyle = "#483020";
            ctx.fillRect(518, 575, 9, 1);
            // Churning white pixel foam at wheel base
            var foamStep = frame10 % 2;
            ctx.fillStyle = "#6ec8d4";
            ctx.fillRect(515, 595, 15, 3);
            ctx.fillStyle = "#c2f4f8";
            ctx.fillRect(516 + foamStep, 594, 4, 2);
            ctx.fillRect(522 - foamStep, 594, 5, 2);
            ctx.fillStyle = "#f2feff";
            ctx.fillRect(517 + foamStep, 594, 2, 1);
            ctx.fillRect(523, 594 - foamStep, 2, 1);
            ctx.fillRect(527, 595, 2, 1);
            // Sparkling water spray droplets & trailing creek wake beneath wheel
            for (var dr = 0; dr < 6; dr++) {
                var dp = ((t * 1.8 + dr * 0.17) % 1.0);
                var dx = Math.round(516 + (dr * 2.2) + dp * 9);
                var dy = Math.round(595 + dp * 12 + Math.sin(t * 6 + dr) * 1.5);
                var dal = ((1.0 - dp) * 0.90).toFixed(2);
                ctx.fillStyle = (dr % 2 === 0) ? ("rgba(240, 253, 252, " + dal + ")") : ("rgba(120, 224, 232, " + dal + ")");
                ctx.fillRect(dx, dy, (dr % 3 === 0 ? 2 : 1), 1);
            }
            // Stepped pixel creek glints (no anti-aliased stroke lines)
            var shimmers = [
                [140, 482], [380, 488], [720, 648], [840, 646], [1120, 584], [1280, 560], [1440, 546]
            ];
            for (var sh = 0; sh < shimmers.length; sh++) {
                var rx = Math.round(shimmers[sh][0] + Math.sin(t * 1.6 + sh) * 6);
                var ry = Math.round(shimmers[sh][1]);
                var shimmerStep = (Math.floor(t * 3 + sh) % 2);
                ctx.fillStyle = "rgba(182, 246, 248, 0.44)";
                ctx.fillRect(rx - 6, ry, 10, 1);
                ctx.fillRect(rx - 3 + shimmerStep, ry - 1, 5, 1);
                ctx.fillStyle = "rgba(234, 252, 255, 0.62)";
                ctx.fillRect(rx - 2 + shimmerStep, ry, 3, 1);
                ctx.fillRect(rx + 6, ry + (sh % 2 === 0 ? -1 : 1), 2, 1);
            }

            // 3. Drifting Sunlit Woodland Pollen Motes (Daytime)
            if (!root.isNight) {
                for (var i = 0; i < root.forestPollen.length; i++) {
                    var pl = root.forestPollen[i];
                    ctx.fillStyle = pl.col;
                    ctx.globalAlpha = 0.58;
                    ctx.fillRect(Math.round(pl.x), Math.round(pl.y), 1, 1);
                    if (i % 3 === 0) ctx.fillRect(Math.round(pl.x) + 1, Math.round(pl.y), 1, 1);
                }
                ctx.globalAlpha = 1.0;
            }

            // 4. Twilight & Night Bioluminescent Pixel Glow Spores + Flapping Lantern Moths + Shooting Stars
            if (root.isNight) {
                for (var f = 0; f < root.glowSpores.length; f++) {
                    var fl = root.glowSpores[f];
                    var fx = Math.round(fl.cx + Math.cos(t * fl.speed + fl.phase) * fl.rx);
                    var fy = Math.round(fl.cy + Math.sin(t * fl.speed * 1.3 + fl.phase) * fl.ry);
                    var pulse = 0.45 + 0.55 * Math.sin(t * 3.1 + fl.phase * 2.0);
                    // Outer pixel cross-glow
                    ctx.globalAlpha = pulse * 0.24;
                    ctx.fillStyle = fl.col;
                    ctx.fillRect(fx - 3, fy, 7, 1);
                    ctx.fillRect(fx, fy - 3, 1, 7);
                    // Inner pixel diamond glow
                    ctx.globalAlpha = pulse * 0.52;
                    ctx.fillRect(fx - 1, fy - 1, 3, 3);
                    ctx.fillRect(fx - 2, fy, 5, 1);
                    ctx.fillRect(fx, fy - 2, 1, 5);
                    // Bright 1px (or 2x2 peak) core
                    ctx.globalAlpha = pulse;
                    ctx.fillStyle = "#ffffff";
                    ctx.fillRect(fx, fy, 1, 1);
                    if (pulse > 0.85) {
                        ctx.fillRect(fx - 1, fy, 1, 1);
                        ctx.fillRect(fx, fy - 1, 1, 1);
                    }
                }
                // 2-frame flapping winged pixel moths
                for (var lm = 0; lm < root.lanternMoths.length; lm++) {
                    var mo = root.lanternMoths[lm];
                    var mx = Math.round(mo.cx + Math.cos(t * mo.speed + mo.phase) * mo.rx);
                    var my = Math.round(mo.cy + Math.sin(t * mo.speed * 1.3 + mo.phase) * mo.ry);
                    var flap = (Math.floor(t * 9 + lm * 1.7) % 2);
                    ctx.globalAlpha = 0.88;
                    // Body
                    ctx.fillStyle = "#2b2016";
                    ctx.fillRect(mx, my, 1, 2);
                    // Wings
                    ctx.fillStyle = mo.col;
                    if (flap === 0) {
                        ctx.fillRect(mx - 2, my - 1, 2, 1);
                        ctx.fillRect(mx + 1, my - 1, 2, 1);
                        ctx.fillRect(mx - 1, my, 1, 1);
                        ctx.fillRect(mx + 1, my, 1, 1);
                    } else {
                        ctx.fillRect(mx - 1, my - 2, 1, 2);
                        ctx.fillRect(mx + 1, my - 2, 1, 2);
                        ctx.fillRect(mx - 2, my, 1, 1);
                        ctx.fillRect(mx + 2, my, 1, 1);
                    }
                    // Tiny bright highlight on inner wing
                    ctx.fillStyle = "#ffffff";
                    ctx.fillRect(mx - 1, my - 1, 1, 1);
                    ctx.fillRect(mx + 1, my - 1, 1, 1);
                }
                ctx.globalAlpha = 1.0;
                if (root.shootingStar) {
                    var ss2 = root.shootingStar;
                    var sa2 = Math.min(1.0, ss2.life * 2.2);
                    var tailX = ss2.x - ss2.vx * 0.12;
                    var tailY = ss2.y - ss2.vy * 0.12;
                    var midX = ss2.x - ss2.vx * 0.06;
                    var midY = ss2.y - ss2.vy * 0.06;
                    ctx.fillStyle = "rgba(150, 218, 245, " + (sa2 * 0.45).toFixed(2) + ")";
                    drawPixelLine(midX, midY, tailX, tailY);
                    ctx.fillStyle = "rgba(232, 250, 255, " + (sa2 * 0.88).toFixed(2) + ")";
                    drawPixelLine(ss2.x, ss2.y, midX, midY);
                    var hsx = Math.round(ss2.x), hsy = Math.round(ss2.y);
                    ctx.fillStyle = "#ffffff";
                    ctx.fillRect(hsx - 1, hsy, 3, 1);
                    ctx.fillRect(hsx, hsy - 1, 1, 3);
                }
            }

            // 4b. Pixel-stepped Creek Rain Ripples, Curved Jumping Trout & Expanding Spore/Kettle Rings
            for (var rr_i = 0; rr_i < root.rainRipples.length; rr_i++) {
                var rrp2 = root.rainRipples[rr_i];
                ctx.fillStyle = "rgba(218, 248, 255, " + Math.max(0, rrp2.alpha).toFixed(2) + ")";
                drawPixelOvalRing(rrp2.x, rrp2.y, rrp2.r, rrp2.r * 0.55);
            }
            for (var jf_i = 0; jf_i < root.jumpingFish.length; jf_i++) {
                var jf2 = root.jumpingFish[jf_i];
                var fp = jf2.progress;
                var d = jf2.dir;
                var fpx = Math.round(jf2.x + d * fp * 15);
                var fpy = Math.round(jf2.y - Math.sin(fp * Math.PI) * 13);
                var tilt = (fp < 0.35) ? -1 : ((fp > 0.65) ? 1 : 0);
                // Pixel splash ring near launch / re-entry
                if (fp < 0.22 || fp > 0.78) {
                    var spx = Math.round(fp < 0.22 ? jf2.x : jf2.x + d * 15);
                    var spy = Math.round(jf2.y);
                    ctx.fillStyle = "rgba(232, 252, 255, 0.85)";
                    ctx.fillRect(spx - 3, spy, 2, 1);
                    ctx.fillRect(spx + 2, spy, 2, 1);
                    ctx.fillRect(spx - 1, spy - 2, 1, 1);
                    ctx.fillRect(spx + 1, spy - 2, 1, 1);
                }
                // Curved trout silhouette: dark dorsal edge, teal back, bright belly, dorsal & forked tail fin
                ctx.fillStyle = "#2b6278";
                ctx.fillRect(fpx - d * 2, fpy - 1, 1, 1);
                ctx.fillRect(fpx - d * 1, fpy - 2 + (tilt > 0 ? 1 : 0), 1, 1);
                ctx.fillRect(fpx, fpy - 2, 1, 1);
                ctx.fillRect(fpx + d * 1, fpy - 1 + (tilt < 0 ? -1 : 0), 1, 1);
                // Dorsal fin
                ctx.fillStyle = "#62b6ce";
                ctx.fillRect(fpx - d * 1, fpy - 3, 2, 1);
                // Main silvery body & bright belly highlight
                ctx.fillStyle = "#b8ecff";
                ctx.fillRect(fpx - d * 2, fpy, 1, 1);
                ctx.fillRect(fpx - d * 1, fpy - 1, 1, 2);
                ctx.fillRect(fpx, fpy - 1, 1, 2);
                ctx.fillRect(fpx + d * 1, fpy, 1, 1);
                ctx.fillRect(fpx + d * 2, fpy + (tilt > 0 ? 1 : 0), 1, 1);
                ctx.fillStyle = "#f2fcff";
                ctx.fillRect(fpx - d * 1, fpy, 2, 1);
                // Tiny eye pixel
                ctx.fillStyle = "#162630";
                ctx.fillRect(fpx + d * 2, fpy - 1 + (tilt > 0 ? 1 : 0), 1, 1);
                // Forked tail fin
                ctx.fillStyle = "#6cc2d8";
                ctx.fillRect(fpx - d * 3, fpy + (tilt < 0 ? 1 : 0), 1, 1);
                ctx.fillRect(fpx - d * 4, fpy - 1 + (tilt < 0 ? 1 : 0), 1, 1);
                ctx.fillRect(fpx - d * 4, fpy + 1 + (tilt < 0 ? 1 : 0), 1, 1);
            }
            for (var sr_i = 0; sr_i < root.sporeRings.length; sr_i++) {
                var sr2 = root.sporeRings[sr_i];
                ctx.globalAlpha = Math.max(0, sr2.alpha);
                ctx.fillStyle = sr2.col;
                drawPixelOvalRing(sr2.x, sr2.y, sr2.r, sr2.r * 0.72);
            }
            ctx.globalAlpha = 1.0;

            // 4c. Detailed Emerald Creek Frogs on Lily Pads (resting & leaping poses)
            if (!root.isSnowing) {
                for (var fr_i = 0; fr_i < root.creekFrogs.length; fr_i++) {
                    var fro = root.creekFrogs[fr_i];
                    var hopY = Math.round(Math.sin(fro.hop * Math.PI) * 6.0);
                    var fx0 = Math.round(fro.x);
                    var fy0 = Math.round(fro.y - hopY);
                    // Tiny lily shadow underneath
                    ctx.fillStyle = "rgba(18, 42, 22, 0.45)";
                    ctx.fillRect(fx0 - 2, Math.round(fro.y), 5, 1);
                    if (fro.hop > 0.12) {
                        // Leaping pose: arched forward body + kicked-out hind legs
                        ctx.fillStyle = "#266e34";
                        ctx.fillRect(fx0 - 2, fy0, 1, 2);
                        ctx.fillRect(fx0 + 2, fy0, 1, 2);
                        ctx.fillStyle = "#4ec658";
                        ctx.fillRect(fx0 - 1, fy0 - 3, 3, 3);
                        ctx.fillStyle = "#96ea76";
                        ctx.fillRect(fx0, fy0 - 3, 1, 2);
                        ctx.fillStyle = "#dff8a8";
                        ctx.fillRect(fx0 - 1, fy0 - 4, 1, 1);
                        ctx.fillRect(fx0 + 1, fy0 - 4, 1, 1);
                        ctx.fillStyle = "#162414";
                        ctx.fillRect(fx0 + 1, fy0 - 3, 1, 1);
                    } else {
                        // Resting pose: tucked hind legs, arched emerald back, bright eye pixels
                        ctx.fillStyle = "#266e34";
                        ctx.fillRect(fx0 - 3, fy0 - 1, 2, 2);
                        ctx.fillRect(fx0 + 2, fy0 - 1, 2, 2);
                        ctx.fillStyle = "#3ca84e";
                        ctx.fillRect(fx0 - 2, fy0 - 2, 5, 2);
                        ctx.fillStyle = "#5ad462";
                        ctx.fillRect(fx0 - 1, fy0 - 3, 3, 2);
                        ctx.fillStyle = "#a2f280";
                        ctx.fillRect(fx0, fy0 - 3, 1, 1);
                        ctx.fillStyle = "#dff8a8";
                        ctx.fillRect(fx0 - 1, fy0 - 4, 1, 1);
                        ctx.fillRect(fx0 + 1, fy0 - 4, 1, 1);
                        ctx.fillStyle = "#142012";
                        ctx.fillRect(fx0 - 1, fy0 - 3, 1, 1);
                        ctx.fillRect(fx0 + 1, fy0 - 3, 1, 1);
                    }
                }
            }

            // 4e. Detailed Pixel-Art Riveted Iron/Timber Ore Minecart
            var cartX = 504;
            var cartAlpha = 1.0;
            var cartFull = true;
            if (root.oreCartActive) {
                var cp = root.oreCartProgress;
                if (cp < 0.42) {
                    var uIn = cp / 0.42;
                    cartX = 504 + uIn * 110;
                    cartFull = false;
                    if (cartX > 596) cartAlpha = Math.max(0.0, 1.0 - (cartX - 596) / 18.0);
                } else if (cp < 0.58) {
                    cartAlpha = 0.0;
                } else {
                    var uOut = (cp - 0.58) / 0.42;
                    cartX = 614 - uOut * 110;
                    cartFull = true;
                    if (cartX > 596) cartAlpha = Math.max(0.0, 1.0 - (cartX - 596) / 18.0);
                }
            }
            if (cartAlpha > 0.02) {
                ctx.globalAlpha = cartAlpha;
                var ix = Math.round(cartX);
                var cy = 799;
                // Ground shadow on rails
                ctx.fillStyle = "rgba(14, 10, 8, 0.58)";
                ctx.fillRect(ix + 1, cy + 5, 20, 2);
                // Dark wheel bogies (2 iron wheels)
                var wxs = [ix + 3, ix + 15];
                for (var wi = 0; wi < 2; wi++) {
                    var wx = wxs[wi];
                    ctx.fillStyle = "#18161c";
                    ctx.fillRect(wx, cy + 3, 4, 3);
                    ctx.fillRect(wx + 1, cy + 2, 2, 5);
                    ctx.fillStyle = "#48505c";
                    ctx.fillRect(wx + 1, cy + 3, 2, 2);
                    ctx.fillStyle = "#8a96a6";
                    ctx.fillRect(wx + 1 + (Math.floor(cartX / 3) % 2), cy + 3, 1, 1);
                }
                // Crisp outer dark pixel frame (no strokeRect)
                ctx.fillStyle = "#181412";
                ctx.fillRect(ix, cy - 6, 22, 10);
                // Beveled top rim & recessed interior shadow
                ctx.fillStyle = "#6c7888";
                ctx.fillRect(ix + 1, cy - 5, 20, 1);
                ctx.fillStyle = "#262228";
                ctx.fillRect(ix + 1, cy - 4, 20, 1);
                // Beveled side timber planks
                ctx.fillStyle = "#765238";
                ctx.fillRect(ix + 1, cy - 3, 20, 2);
                ctx.fillStyle = "#342116";
                ctx.fillRect(ix + 1, cy - 1, 20, 1);
                ctx.fillStyle = "#62422b";
                ctx.fillRect(ix + 1, cy, 20, 2);
                // Lower iron chassis bar
                ctx.fillStyle = "#3c4452";
                ctx.fillRect(ix + 1, cy + 2, 20, 1);
                // Iron corner straps & center brace
                var straps = [ix + 1, ix + 10, ix + 19];
                for (var sti = 0; sti < straps.length; sti++) {
                    ctx.fillStyle = "#485260";
                    ctx.fillRect(straps[sti], cy - 5, 2, 8);
                    ctx.fillStyle = "#788496";
                    ctx.fillRect(straps[sti], cy - 5, 1, 7);
                    // Specular rivets
                    ctx.fillStyle = "#b8c4d2";
                    ctx.fillRect(straps[sti], cy - 4, 1, 1);
                    ctx.fillRect(straps[sti], cy + 1, 1, 1);
                }
                // Faceted glowing gold/copper/crystal ore heap
                if (cartFull) {
                    var glintStep = Math.floor(t * 4) % 3;
                    // Slag mound base rising above rim
                    ctx.fillStyle = "#2c2832";
                    ctx.fillRect(ix + 2, cy - 7, 18, 2);
                    ctx.fillRect(ix + 4, cy - 8, 14, 1);
                    ctx.fillStyle = "#443e4a";
                    ctx.fillRect(ix + 5, cy - 9, 12, 1);
                    // Gold ore cluster (left)
                    ctx.fillStyle = "#945a18";
                    ctx.fillRect(ix + 3, cy - 7, 5, 2);
                    ctx.fillStyle = "#e4a62a";
                    ctx.fillRect(ix + 4, cy - 8, 4, 2);
                    ctx.fillStyle = "#ffda62";
                    ctx.fillRect(ix + 5, cy - 9, 2, 2);
                    if (glintStep === 0) {
                        ctx.fillStyle = "#fff9c4";
                        ctx.fillRect(ix + 5, cy - 9, 1, 1);
                    }
                    // Copper ore cluster (center)
                    ctx.fillStyle = "#702c18";
                    ctx.fillRect(ix + 8, cy - 7, 5, 2);
                    ctx.fillStyle = "#c8622c";
                    ctx.fillRect(ix + 9, cy - 9, 4, 2);
                    ctx.fillStyle = "#f29c56";
                    ctx.fillRect(ix + 9, cy - 10, 2, 2);
                    if (glintStep === 1) {
                        ctx.fillStyle = "#ffe2bc";
                        ctx.fillRect(ix + 10, cy - 10, 1, 1);
                    }
                    // Glowing cyan crystal cluster (right)
                    ctx.fillStyle = "#1c6c7a";
                    ctx.fillRect(ix + 13, cy - 7, 6, 2);
                    ctx.fillStyle = "#3ac6d2";
                    ctx.fillRect(ix + 14, cy - 9, 4, 2);
                    ctx.fillStyle = "#7cf6f4";
                    ctx.fillRect(ix + 15, cy - 10, 2, 2);
                    ctx.fillRect(ix + 17, cy - 8, 1, 1);
                    if (glintStep === 2) {
                        ctx.fillStyle = "#f0ffff";
                        ctx.fillRect(ix + 15, cy - 10, 1, 1);
                    }
                }
                ctx.globalAlpha = 1.0;
            }

            // 4f. Dropped Shaded Mushroom / Crumb Scraps for Poogies & Boars
            for (var sci2 = 0; sci2 < root.scraps.length; sci2++) {
                var sc = root.scraps[sci2];
                var scx = Math.round(sc.x), scy = Math.round(sc.y);
                ctx.fillStyle = "rgba(24, 16, 10, 0.45)";
                ctx.fillRect(scx, scy + 2, 3, 1);
                if (sci2 % 2 === 0) {
                    // Tiny shaded mushroom
                    ctx.fillStyle = "#e6d6ae";
                    ctx.fillRect(scx + 1, scy + 1, 1, 1);
                    ctx.fillStyle = "#c45a2e";
                    ctx.fillRect(scx, scy, 3, 1);
                    ctx.fillStyle = "#ea924a";
                    ctx.fillRect(scx, scy - 1, 3, 1);
                    ctx.fillStyle = "#fff2cc";
                    ctx.fillRect(scx + 1, scy - 1, 1, 1);
                } else {
                    // Shaded fritter/crumb cluster
                    ctx.fillStyle = "#9c6024";
                    ctx.fillRect(scx, scy + 1, 2, 1);
                    ctx.fillStyle = "#e09c3e";
                    ctx.fillRect(scx, scy, 2, 1);
                    ctx.fillStyle = "#f8d882";
                    ctx.fillRect(scx, scy, 1, 1);
                    ctx.fillStyle = "#f2c872";
                    ctx.fillRect(scx + 3, scy + 1, 1, 1);
                }
            }

            // 5. Forge Sparks, Pixel Spore Puffs & Pixel-Art Music Notes
            for (var s = 0; s < root.forgeSparks.length; s++) {
                var sp = root.forgeSparks[s];
                ctx.globalAlpha = Math.max(0, Math.min(1, sp.life));
                ctx.fillStyle = sp.col;
                ctx.fillRect(Math.round(sp.x), Math.round(sp.y), 2, 1);
                ctx.fillRect(Math.round(sp.x), Math.round(sp.y) + 1, 1, 1);
            }
            for (var k = 0; k < root.sporePuffs.length; k++) {
                var pf = root.sporePuffs[k];
                ctx.globalAlpha = Math.max(0, Math.min(1, pf.life));
                ctx.fillStyle = pf.col;
                drawPixelPuff(pf.x, pf.y, 2);
            }
            for (var n = 0; n < root.musicNotes.length; n++) {
                var mn = root.musicNotes[n];
                var mnx = Math.round(mn.x), mny = Math.round(mn.y);
                ctx.globalAlpha = Math.max(0, Math.min(1, mn.life / 1.4));
                var isDouble = (mn.glyph === "♫");
                // Crisp dark pixel drop-shadow
                ctx.fillStyle = "rgba(28, 18, 12, 0.72)";
                if (isDouble) {
                    ctx.fillRect(mnx + 1, mny + 1, 3, 2);
                    ctx.fillRect(mnx + 6, mny, 3, 2);
                    ctx.fillRect(mnx + 3, mny - 5, 1, 6);
                    ctx.fillRect(mnx + 8, mny - 6, 1, 6);
                    ctx.fillRect(mnx + 3, mny - 6, 6, 2);
                } else {
                    ctx.fillRect(mnx + 1, mny + 1, 3, 2);
                    ctx.fillRect(mnx + 3, mny - 5, 1, 6);
                    ctx.fillRect(mnx + 4, mny - 5, 2, 1);
                    ctx.fillRect(mnx + 5, mny - 4, 1, 2);
                }
                // Warm bright pixel music note
                ctx.fillStyle = "#ffe884";
                if (isDouble) {
                    ctx.fillRect(mnx, mny, 3, 2);
                    ctx.fillRect(mnx + 5, mny - 1, 3, 2);
                    ctx.fillRect(mnx + 2, mny - 6, 1, 6);
                    ctx.fillRect(mnx + 7, mny - 7, 1, 6);
                    ctx.fillRect(mnx + 2, mny - 7, 6, 2);
                    ctx.fillStyle = "#fff8cc";
                    ctx.fillRect(mnx, mny, 2, 1);
                    ctx.fillRect(mnx + 5, mny - 1, 2, 1);
                } else {
                    ctx.fillRect(mnx, mny, 3, 2);
                    ctx.fillRect(mnx + 2, mny - 6, 1, 6);
                    ctx.fillRect(mnx + 3, mny - 6, 2, 1);
                    ctx.fillRect(mnx + 4, mny - 5, 1, 2);
                    ctx.fillStyle = "#fff8cc";
                    ctx.fillRect(mnx, mny, 2, 1);
                }
            }
            ctx.globalAlpha = 1.0;

            // 6. Weather Rain & Snow are rendered by shared VillagePrecipitation layer at z=2500
        }
    }
}
