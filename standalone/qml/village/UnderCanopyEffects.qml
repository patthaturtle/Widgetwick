import QtQuick

Item {
    id: root

    property bool simRunning: true
    property bool isNight: false
    property bool isRaining: false
    property bool isSnowing: false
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
    property bool skiffActive: false
    property real skiffProgress: 0.0
    property bool oreCartActive: false
    property real oreCartProgress: 0.0
    property int kettleBowlCount: 4
    property var creekFrogs: [
        { x: 176,  y: 480, hop: 0.0, cd: 3.0 },
        { x: 404,  y: 488, hop: 0.0, cd: 5.2 },
        { x: 748,  y: 646, hop: 0.0, cd: 4.1 },
        { x: 1168, y: 578, hop: 0.0, cd: 6.4 }
    ]

    signal skiffExcursionFinished()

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

    function startLeafSkiffExcursion() {
        if (root.skiffActive) return;
        root.skiffActive = true;
        root.skiffProgress = 0.0;
        spawnCreekFish(1078, 594);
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

        var drops = [];
        for (var d = 0; d < 64; d++) {
            drops.push({ x: Math.random() * 1536, y: Math.random() * 864, speed: 1.0 + Math.random() * 0.6 });
        }
        root.weatherDrops = drops;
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

    // ~12 FPS ambient animation timer (zero-drain when scene is unloaded!)
    Timer {
        interval: 85
        running: root.simRunning
        repeat: true
        onTriggered: {
            var dt = 0.085;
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

            // Update Leaf-Skiff creek paddle excursion
            if (root.skiffActive) {
                root.skiffProgress += dt * 0.068;
                if (root.skiffProgress >= 1.0) {
                    root.skiffActive = false;
                    root.skiffProgress = 0.0;
                    root.skiffExcursionFinished();
                }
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

            if (root.isRaining || root.isSnowing) {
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
        renderTarget: Canvas.FramebufferObject
        renderStrategy: Canvas.Cooperative
        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);
            var t = root.animTime;

            // 1. Crackling Great Kettle Hearth Flames + Rising Warm Steam & Embers (768, 458)!
            var flk = 1.0 + Math.sin(t * 9.0) * 0.16 + root.kettleBoost * 0.45;
            ctx.fillStyle = "rgba(255, 134, 42, 0.72)";
            ctx.beginPath();
            ctx.ellipse(768, 460, 10 * flk, 4 * flk, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = "rgba(255, 224, 112, 0.85)";
            ctx.beginPath();
            ctx.ellipse(768 + Math.sin(t * 7.0) * 1.5, 459, 6 * flk, 2.5 * flk, 0, 0, Math.PI * 2);
            ctx.fill();
            for (var st = 0; st < 4; st++) {
                var prog = ((t * 0.45 + st * 0.25) % 1.0);
                var sx = 768 + Math.sin(t * 2.2 + st * 1.7) * 7;
                var sy = 442 - prog * 28;
                var sr = 3.5 + prog * 6.0;
                ctx.fillStyle = "rgba(252, 248, 228, " + ((1.0 - prog) * 0.36).toFixed(2) + ")";
                ctx.beginPath();
                ctx.arc(sx, sy, sr, 0, Math.PI * 2);
                ctx.fill();
            }
            for (var ke2 = 0; ke2 < root.kettleEmbers.length; ke2++) {
                var e2 = root.kettleEmbers[ke2];
                ctx.globalAlpha = Math.max(0, Math.min(1, e2.life));
                ctx.fillStyle = (ke2 % 2 === 0) ? "#ffcf5c" : "#ff8838";
                ctx.fillRect(Math.round(e2.x), Math.round(e2.y), 2, 2);
            }
            ctx.globalAlpha = 1.0;

            // 1b. Rising Chimney Smoke Plumes from Canteen, Forge, Kitchens & Lodge
            for (var ch = 0; ch < root.chimneys.length; ch++) {
                var cm = root.chimneys[ch];
                for (var sp_i = 0; sp_i < 3; sp_i++) {
                    var pr = ((t * cm.rate + cm.phase + sp_i * 0.33) % 1.0);
                    var csx = cm.x + Math.sin(t * 1.4 + cm.phase + sp_i) * 4.5 + pr * 7;
                    var csy = cm.y - pr * 24;
                    var csr = 2.4 + pr * 4.8;
                    var cal = (1.0 - pr) * (root.isNight ? 0.30 : 0.24);
                    ctx.fillStyle = (cm.tint === "forge")
                        ? ("rgba(182, 174, 168, " + (cal * 1.2).toFixed(2) + ")")
                        : ("rgba(242, 236, 224, " + cal.toFixed(2) + ")");
                    ctx.beginPath();
                    ctx.arc(csx, csy, csr, 0, Math.PI * 2);
                    ctx.fill();
                }
            }

            // 2. Live Turning Waterwheel Paddles & Splashing Creek Foam (x=517..527, y=556..598)!
            var phaseY = (t * 14.0) % 6.0;
            ctx.fillStyle = "rgba(56, 38, 24, 0.85)";
            ctx.fillRect(517, 556, 11, 39);
            for (var py = 556 + phaseY; py < 594; py += 6.0) {
                var rY = Math.round(py);
                ctx.fillStyle = "#b8824c";
                ctx.fillRect(517, rY, 11, 3);
                ctx.fillStyle = "#dfb276";
                ctx.fillRect(517, rY, 11, 1);
                ctx.fillStyle = "#34545c";
                ctx.fillRect(517, rY + 3, 11, 1);
            }
            // Sparkling water spray droplets & trailing creek wake beneath wheel
            for (var dr = 0; dr < 5; dr++) {
                var dp = ((t * 1.8 + dr * 0.21) % 1.0);
                var dx = 517 + (dr * 2.5) + dp * 8;
                var dy = 594 + dp * 12 + Math.sin(t * 6 + dr) * 1.5;
                ctx.fillStyle = (dr % 2 === 0) ? "rgba(236, 252, 250, " + ((1.0 - dp) * 0.85).toFixed(2) + ")" : "rgba(120, 224, 232, " + ((1.0 - dp) * 0.75).toFixed(2) + ")";
                ctx.fillRect(Math.round(dx), Math.round(dy), 2, 2);
            }
            ctx.strokeStyle = "rgba(182, 246, 248, 0.42)";
            ctx.lineWidth = 1.4;
            var shimmers = [
                [140, 482], [380, 488], [720, 648], [840, 646], [1120, 584], [1280, 560], [1440, 546]
            ];
            for (var sh = 0; sh < shimmers.length; sh++) {
                var rx = shimmers[sh][0] + Math.sin(t * 1.6 + sh) * 6;
                var ry = shimmers[sh][1];
                ctx.beginPath();
                ctx.moveTo(rx - 7, ry);
                ctx.lineTo(rx + 7, ry);
                ctx.stroke();
            }

            // 3. Drifting Sunlit Woodland Pollen Motes (Daytime)
            if (!root.isNight) {
                for (var i = 0; i < root.forestPollen.length; i++) {
                    var pl = root.forestPollen[i];
                    ctx.fillStyle = pl.col;
                    ctx.globalAlpha = 0.55;
                    ctx.fillRect(Math.round(pl.x), Math.round(pl.y), 2, 2);
                }
                ctx.globalAlpha = 1.0;
            }

            // 4. Twilight & Night Bioluminescent Floating Spores + Lantern Moths + Shooting Stars!
            if (root.isNight) {
                for (var f = 0; f < root.glowSpores.length; f++) {
                    var fl = root.glowSpores[f];
                    var fx = fl.cx + Math.cos(t * fl.speed + fl.phase) * fl.rx;
                    var fy = fl.cy + Math.sin(t * fl.speed * 1.3 + fl.phase) * fl.ry;
                    var pulse = 0.45 + 0.55 * Math.sin(t * 3.1 + fl.phase * 2.0);
                    ctx.globalAlpha = pulse * 0.45;
                    ctx.fillStyle = fl.col;
                    ctx.beginPath();
                    ctx.arc(fx, fy, 4.5, 0, Math.PI * 2);
                    ctx.fill();
                    ctx.globalAlpha = pulse;
                    ctx.fillStyle = "#ffffff";
                    ctx.fillRect(Math.round(fx) - 1, Math.round(fy) - 1, 2, 2);
                }
                for (var lm = 0; lm < root.lanternMoths.length; lm++) {
                    var mo = root.lanternMoths[lm];
                    var mx = mo.cx + Math.cos(t * mo.speed + mo.phase) * mo.rx;
                    var my = mo.cy + Math.sin(t * mo.speed * 1.3 + mo.phase) * mo.ry;
                    ctx.globalAlpha = 0.72;
                    ctx.fillStyle = mo.col;
                    ctx.fillRect(Math.round(mx), Math.round(my), 2, 1);
                }
                ctx.globalAlpha = 1.0;
                if (root.shootingStar) {
                    var ss2 = root.shootingStar;
                    var sa2 = Math.min(1.0, ss2.life * 2.2);
                    ctx.strokeStyle = "rgba(232, 250, 255, " + sa2.toFixed(2) + ")";
                    ctx.lineWidth = 1.6;
                    ctx.beginPath();
                    ctx.moveTo(ss2.x, ss2.y);
                    ctx.lineTo(ss2.x - ss2.vx * 0.12, ss2.y - ss2.vy * 0.12);
                    ctx.stroke();
                    ctx.fillStyle = "#ffffff";
                    ctx.fillRect(Math.round(ss2.x - 1), Math.round(ss2.y - 1), 2, 2);
                }
            }

            // 4b. Creek Rain Ripples, Jumping Trout & Expanding Spore/Kettle Rings
            for (var rr_i = 0; rr_i < root.rainRipples.length; rr_i++) {
                var rrp2 = root.rainRipples[rr_i];
                ctx.strokeStyle = "rgba(218, 248, 255, " + Math.max(0, rrp2.alpha).toFixed(2) + ")";
                ctx.lineWidth = 1.0;
                ctx.beginPath();
                ctx.ellipse(rrp2.x, rrp2.y, rrp2.r, rrp2.r * 0.55, 0, 0, Math.PI * 2);
                ctx.stroke();
            }
            for (var jf_i = 0; jf_i < root.jumpingFish.length; jf_i++) {
                var jf2 = root.jumpingFish[jf_i];
                var fp = jf2.progress;
                var fpx = jf2.x + jf2.dir * fp * 15;
                var fpy = jf2.y - Math.sin(fp * Math.PI) * 13;
                ctx.fillStyle = "#d8f4ff";
                ctx.fillRect(Math.round(fpx - 2), Math.round(fpy - 1), 5, 2);
                ctx.fillStyle = "#76c4d8";
                ctx.fillRect(Math.round(fpx - jf2.dir * 3), Math.round(fpy), 2, 2);
            }
            for (var sr_i = 0; sr_i < root.sporeRings.length; sr_i++) {
                var sr2 = root.sporeRings[sr_i];
                ctx.globalAlpha = Math.max(0, sr2.alpha);
                ctx.strokeStyle = sr2.col;
                ctx.lineWidth = 1.5;
                ctx.beginPath();
                ctx.ellipse(sr2.x, sr2.y, sr2.r, sr2.r * 0.72, 0, 0, Math.PI * 2);
                ctx.stroke();
            }
            ctx.globalAlpha = 1.0;

            // 4c. Hopping Emerald Creek Frogs on Lily Pads
            if (!root.isSnowing) {
                for (var fr_i = 0; fr_i < root.creekFrogs.length; fr_i++) {
                    var fro = root.creekFrogs[fr_i];
                    var hopY = Math.sin(fro.hop * Math.PI) * 6.0;
                    ctx.fillStyle = "#5ad462";
                    ctx.fillRect(Math.round(fro.x - 1), Math.round(fro.y - 2 - hopY), 3, 2);
                    ctx.fillStyle = "#dff8a8";
                    ctx.fillRect(Math.round(fro.x - 1), Math.round(fro.y - 3 - hopY), 1, 1);
                }
            }

            // 4e. Animated Scrapwick Ore Minecart rolling into & out of the Southern Mossy Mine Cave!
            var cartX = 504;
            var cartAlpha = 1.0;
            var cartFull = true;
            if (root.oreCartActive) {
                var cp = root.oreCartProgress;
                if (cp < 0.42) {
                    // Roll east into the dark mine cave tunnel
                    var uIn = cp / 0.42;
                    cartX = 504 + uIn * 110;
                    cartFull = false;
                    if (cartX > 596) cartAlpha = Math.max(0.0, 1.0 - (cartX - 596) / 18.0);
                } else if (cp < 0.58) {
                    // Deep inside the cave being loaded with fresh ore & glowing crystals!
                    cartAlpha = 0.0;
                } else {
                    // Roll back out of the cave loaded with glowing ore!
                    var uOut = (cp - 0.58) / 0.42;
                    cartX = 614 - uOut * 110;
                    cartFull = true;
                    if (cartX > 596) cartAlpha = Math.max(0.0, 1.0 - (cartX - 596) / 18.0);
                }
            }
            if (cartAlpha > 0.02) {
                ctx.globalAlpha = cartAlpha;
                var cy = 799;
                ctx.fillStyle = "#4c5664";
                ctx.strokeStyle = "#1c1816";
                ctx.lineWidth = 1;
                ctx.fillRect(Math.round(cartX), cy - 6, 22, 11);
                ctx.strokeRect(Math.round(cartX), cy - 6, 22, 11);
                ctx.fillStyle = "#2d2a30";
                ctx.fillRect(Math.round(cartX + 2), cy - 4, 18, 7);
                if (cartFull) {
                    ctx.fillStyle = "#ffd462";
                    ctx.fillRect(Math.round(cartX + 4), cy - 4, 4, 4);
                    ctx.fillStyle = "#e08242";
                    ctx.fillRect(Math.round(cartX + 9), cy - 3, 4, 4);
                    ctx.fillStyle = "#7cf6f4";
                    ctx.fillRect(Math.round(cartX + 14), cy - 4, 4, 4);
                }
                ctx.globalAlpha = 1.0;
            }

            // 4f. Dropped Fritter Scraps for Poogies & Boars
            for (var sci2 = 0; sci2 < root.scraps.length; sci2++) {
                var sc = root.scraps[sci2];
                ctx.fillStyle = "#f2c872";
                ctx.fillRect(Math.round(sc.x), Math.round(sc.y), 2, 2);
            }

            // 5. Forge Sparks, Spore Puffs & Lute Notes
            for (var s = 0; s < root.forgeSparks.length; s++) {
                var sp = root.forgeSparks[s];
                ctx.globalAlpha = Math.max(0, Math.min(1, sp.life));
                ctx.fillStyle = sp.col;
                ctx.fillRect(Math.round(sp.x), Math.round(sp.y), 2, 2);
            }
            for (var k = 0; k < root.sporePuffs.length; k++) {
                var pf = root.sporePuffs[k];
                ctx.globalAlpha = Math.max(0, Math.min(1, pf.life));
                ctx.fillStyle = pf.col;
                ctx.beginPath();
                ctx.arc(pf.x, pf.y, 2.5, 0, Math.PI * 2);
                ctx.fill();
            }
            if (root.musicNotes.length > 0) {
                ctx.font = "bold 11px sans-serif";
                for (var n = 0; n < root.musicNotes.length; n++) {
                    var mn = root.musicNotes[n];
                    ctx.globalAlpha = Math.max(0, Math.min(1, mn.life / 1.4));
                    ctx.fillStyle = "#ffe884";
                    ctx.fillText(mn.glyph, mn.x, mn.y);
                }
            }
            ctx.globalAlpha = 1.0;

            // 6. Weather Rain & Snow are rendered by shared VillagePrecipitation layer at z=2500
        }
    }
}
