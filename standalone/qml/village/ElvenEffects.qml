import QtQuick

Item {
    id: root

    property bool simRunning: true
    property bool isNight: false
    property bool isRaining: false
    property bool isSnowing: false
    property real animTime: 0.0

    property var flyingArrows: []
    property var stuckArrows: [
        { x: 414, y: 559 },
        { x: 415, y: 587 }
    ]
    property var forgeSparks: []
    property var musicNotes: []
    property var mirrorRipples: []
    property var chimeRings: []
    property var rainRipples: []
    property var jumpingFish: []
    property real jumpFishTimer: 2.5
    property var shootingStar: null
    property real shootingStarTimer: 11.0
    property var autumnLeaves: []
    property var fireflies: []
    property var weatherDrops: []
    property var breadcrumbs: []
    property var butterflies: [
        { cx: 184,  cy: 222, rx: 28, ry: 20, phase: 0.4, speed: 2.3, col: "#fff098" },
        { cx: 196,  cy: 236, rx: 22, ry: 16, phase: 2.1, speed: 2.7, col: "#b4ecff" },
        { cx: 845,  cy: 505, rx: 34, ry: 22, phase: 1.2, speed: 2.1, col: "#ffe28a" },
        { cx: 1140, cy: 702, rx: 46, ry: 28, phase: 3.4, speed: 2.4, col: "#f6d2ff" },
        { cx: 1185, cy: 688, rx: 38, ry: 24, phase: 4.8, speed: 2.2, col: "#fff098" },
        { cx: 1068, cy: 394, rx: 26, ry: 18, phase: 5.5, speed: 2.6, col: "#b4ecff" }
    ]
    property bool skiffActive: false
    property real skiffProgress: 0.0
    property int lembasLoafCount: 3
    property int mithrilIngotCount: 3

    signal skiffExcursionFinished()

    function dropBreadcrumbs(lx, ly) {
        var nextB = root.breadcrumbs.slice();
        for (var i = 0; i < 6; i++) {
            nextB.push({
                x: lx + (Math.random() - 0.5) * 18,
                y: ly + (Math.random() - 0.5) * 12,
                life: 10.0 + Math.random() * 4.0,
                phase: Math.random() * 6.28
            });
        }
        if (nextB.length > 24) nextB = nextB.slice(nextB.length - 24);
        root.breadcrumbs = nextB;
        triggerMirrorRipple(lx, ly);
    }

    function startSwanSkiffExcursion() {
        if (root.skiffActive) return;
        root.skiffActive = true;
        root.skiffProgress = 0.0;
        triggerMirrorRipple(762, 728);
    }

    readonly property var chimneys: [
        { x: 886,  y: 302, phase: 0.2, rate: 0.34, tint: "warm" }, // Grand Hall Hearth
        { x: 434,  y: 682, phase: 1.4, rate: 0.38, tint: "warm" }, // Lembas Bakery Oven
        { x: 464,  y: 394, phase: 2.6, rate: 0.42, tint: "star" }, // Star-Forge Chimney
        { x: 460,  y: 180, phase: 3.8, rate: 0.28, tint: "warm" }, // NW Villa Hearth
        { x: 1325, y: 696, phase: 4.9, rate: 0.30, tint: "warm" }  // SE Willow Cottage
    ]

    readonly property var lanternMoths: [
        { cx: 608,  cy: 120, rx: 6, ry: 4, phase: 0.4, speed: 4.3 },
        { cx: 614,  cy: 390, rx: 7, ry: 4, phase: 1.9, speed: 4.0 },
        { cx: 794,  cy: 482, rx: 6, ry: 5, phase: 2.8, speed: 4.5 },
        { cx: 896,  cy: 482, rx: 6, ry: 4, phase: 3.7, speed: 4.2 },
        { cx: 1052, cy: 196, rx: 7, ry: 5, phase: 4.6, speed: 3.9 },
        { cx: 1120, cy: 570, rx: 6, ry: 4, phase: 5.5, speed: 4.4 }
    ]

    width: 1536
    height: 864

    Component.onCompleted: {
        // Initialize gentle drifting golden autumn beech leaves
        var leaves = [];
        for (var i = 0; i < 18; i++) {
            leaves.push({
                x: Math.random() * 1536,
                y: Math.random() * 864,
                vx: 9 + Math.random() * 10,
                vy: 6 + Math.random() * 7,
                phase: Math.random() * 6.28,
                col: (i % 3 === 0) ? "#f4cc58" : ((i % 3 === 1) ? "#e89444" : "#d9a94e")
            });
        }
        root.autumnLeaves = leaves;

        // Twilight & night starlight fireflies over waterfalls, Mirror Pool & Swan Lagoon
        var flies = [
            { cx: 1095, cy: 174, rx: 32, ry: 22, phase: 0.2, speed: 1.4, col: "#b4f8ff" },
            { cx: 1085, cy: 192, rx: 24, ry: 16, phase: 2.1, speed: 1.7, col: "#fff09c" },
            { cx: 665,  cy: 702, rx: 52, ry: 28, phase: 1.1, speed: 1.2, col: "#fff09c" },
            { cx: 740,  cy: 718, rx: 48, ry: 24, phase: 3.4, speed: 1.3, col: "#b4f8ff" },
            { cx: 568,  cy: 164, rx: 28, ry: 20, phase: 4.2, speed: 1.6, col: "#d2fbff" },
            { cx: 845,  cy: 505, rx: 44, ry: 30, phase: 0.8, speed: 1.1, col: "#ffe98c" },
            { cx: 654,  cy: 418, rx: 24, ry: 18, phase: 2.8, speed: 1.5, col: "#b4f8ff" },
            { cx: 625,  cy: 582, rx: 24, ry: 18, phase: 5.1, speed: 1.5, col: "#ffe98c" },
            { cx: 1160, cy: 556, rx: 34, ry: 22, phase: 1.9, speed: 1.4, col: "#ffe98c" },
            { cx: 1130, cy: 708, rx: 42, ry: 24, phase: 3.9, speed: 1.3, col: "#b4f8ff" }
        ];
        root.fireflies = flies;

        var drops = [];
        for (var d = 0; d < 64; d++) {
            drops.push({ x: Math.random() * 1536, y: Math.random() * 864, speed: 1.0 + Math.random() * 0.6 });
        }
        root.weatherDrops = drops;
    }

    function fireElvenArrow(sx, sy) {
        var next = root.flyingArrows.slice();
        var useUpper = (Math.random() < 0.55);
        next.push({
            startX: sx || 332,
            startY: sy || 572,
            targetX: 414,
            targetY: useUpper ? 560 : 586,
            progress: 0.0
        });
        root.flyingArrows = next;
        canvas.requestPaint();
    }

    function burstStarSparks(fx, fy, count) {
        var next = root.forgeSparks.slice();
        var n = count || 14;
        for (var i = 0; i < n; i++) {
            next.push({
                x: fx + (Math.random() * 8 - 4),
                y: fy + (Math.random() * 4 - 2),
                vx: (Math.random() - 0.5) * 30,
                vy: -(16 + Math.random() * 20),
                life: 0.7 + Math.random() * 0.3,
                col: (i % 2 === 0) ? "#96ecff" : "#fff2a8"
            });
        }
        root.forgeSparks = next;
        canvas.requestPaint();
    }

    function emitHarpNotes(hx, hy, count) {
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

    function triggerMirrorRipple(mx, my) {
        var next = root.mirrorRipples.slice();
        next.push({ x: mx || 1095, y: my || 174, r: 4.0, alpha: 0.95 });
        next.push({ x: mx || 1095, y: my || 174, r: 1.0, alpha: 1.0 });
        root.mirrorRipples = next;
        canvas.requestPaint();
    }

    function triggerChimeRing(cx, cy) {
        var next = root.chimeRings.slice();
        next.push({ x: cx, y: cy, r: 4.0, alpha: 0.95 });
        next.push({ x: cx, y: cy, r: 0.5, alpha: 1.0 });
        root.chimeRings = next;
        canvas.requestPaint();
    }

    function spawnJumpingTrout(tx, ty) {
        var next = root.jumpingFish.slice();
        next.push({
            x: tx || (660 + Math.random() * 90),
            y: ty || (688 + Math.random() * 54),
            dir: (Math.random() < 0.5 ? 1 : -1),
            progress: 0.0
        });
        root.jumpingFish = next;
        triggerMirrorRipple(next[next.length - 1].x, next[next.length - 1].y);
    }

    // Efficient ~12 FPS ambient animation timer (only active while ElvenScene is loaded & running!)
    Timer {
        interval: 85
        running: root.simRunning
        repeat: true
        onTriggered: {
            var dt = 0.085;
            root.animTime += dt;

            // Update drifting golden leaves
            for (var i = 0; i < root.autumnLeaves.length; i++) {
                var lf = root.autumnLeaves[i];
                lf.x += lf.vx * dt;
                lf.y += (lf.vy + Math.sin(root.animTime * 2.2 + lf.phase) * 3.5) * dt;
                if (lf.x > 1544) lf.x = -8;
                if (lf.y > 872) { lf.y = -8; lf.x = Math.random() * 1536; }
            }

            // Update arrows (and stick landed arrows in the targets!)
            if (root.flyingArrows.length > 0) {
                var keptA = [];
                var nextStuck = null;
                for (var a = 0; a < root.flyingArrows.length; a++) {
                    var ar = root.flyingArrows[a];
                    ar.progress += dt * 3.2;
                    if (ar.progress < 1.0) {
                        keptA.push(ar);
                    } else {
                        if (!nextStuck) nextStuck = root.stuckArrows.slice();
                        nextStuck.push({ x: ar.targetX + (Math.random() * 2 - 1), y: ar.targetY + (Math.random() * 2 - 1) });
                        if (nextStuck.length > 6) nextStuck = nextStuck.slice(nextStuck.length - 6);
                    }
                }
                root.flyingArrows = keptA;
                if (nextStuck) root.stuckArrows = nextStuck;
            }

            // Update chime sound rings
            if (root.chimeRings.length > 0) {
                var keptC = [];
                for (var ci = 0; ci < root.chimeRings.length; ci++) {
                    var cr = root.chimeRings[ci];
                    cr.r += 26 * dt;
                    cr.alpha -= 0.78 * dt;
                    if (cr.alpha > 0.02 && cr.r < 44) keptC.push(cr);
                }
                root.chimeRings = keptC;
            }

            // Raindrop water ripples across Swan Lagoon & Bruinen River
            if (root.isRaining && Math.random() < 0.55) {
                var nextRR = root.rainRipples.slice();
                var inLagoon = (Math.random() < 0.65);
                nextRR.push({
                    x: inLagoon ? (618 + Math.random() * 164) : (624 + Math.random() * 44),
                    y: inLagoon ? (668 + Math.random() * 88) : (260 + Math.random() * 320),
                    r: 1.0,
                    alpha: 0.72
                });
                if (nextRR.length > 18) nextRR = nextRR.slice(nextRR.length - 18);
                root.rainRipples = nextRR;
            }
            if (root.rainRipples.length > 0) {
                var keptRR = [];
                for (var rr = 0; rr < root.rainRipples.length; rr++) {
                    var rrp = root.rainRipples[rr];
                    rrp.r += 14 * dt;
                    rrp.alpha -= 0.85 * dt;
                    if (rrp.alpha > 0.02 && rrp.r < 12) keptRR.push(rrp);
                }
                root.rainRipples = keptRR;
            }

            // Occasional jumping silver trout in Swan Lagoon!
            root.jumpFishTimer -= dt;
            if (root.jumpFishTimer <= 0 && !root.isSnowing) {
                root.jumpFishTimer = 6.0 + Math.random() * 9.0;
                root.spawnJumpingTrout();
            }
            if (root.jumpingFish.length > 0) {
                var keptF = [];
                for (var jf = 0; jf < root.jumpingFish.length; jf++) {
                    var fiObj = root.jumpingFish[jf];
                    fiObj.progress += dt * 1.45;
                    if (fiObj.progress < 1.0) keptF.push(fiObj);
                    else root.triggerMirrorRipple(fiObj.x + fiObj.dir * 16, fiObj.y);
                }
                root.jumpingFish = keptF;
            }

            // Night shooting stars streaking across Imladris Glade!
            if (root.isNight && !root.isRaining) {
                root.shootingStarTimer -= dt;
                if (root.shootingStarTimer <= 0 && !root.shootingStar) {
                    root.shootingStarTimer = 16.0 + Math.random() * 20.0;
                    root.shootingStar = {
                        x: 240 + Math.random() * 980,
                        y: 18 + Math.random() * 140,
                        vx: 240 + Math.random() * 110,
                        vy: 85 + Math.random() * 55,
                        life: 0.55
                    };
                }
            }
            if (root.shootingStar) {
                var ss = root.shootingStar;
                ss.x += ss.vx * dt;
                ss.y += ss.vy * dt;
                ss.life -= dt;
                if (ss.life <= 0) root.shootingStar = null;
            }

            // Update floating Swan Lagoon breadcrumbs
            if (root.breadcrumbs.length > 0) {
                var keptB = [];
                for (var bi = 0; bi < root.breadcrumbs.length; bi++) {
                    var bc = root.breadcrumbs[bi];
                    bc.life -= dt;
                    if (bc.life > 0) keptB.push(bc);
                }
                root.breadcrumbs = keptB;
            }

            // Update gliding Ivory Swan-Skiff excursion across Swan Lagoon
            if (root.skiffActive) {
                root.skiffProgress += dt * 0.065; // ~15s scenic lagoon loop
                if (root.skiffProgress >= 1.0) {
                    root.skiffActive = false;
                    root.skiffProgress = 0.0;
                    root.skiffExcursionFinished();
                }
            }

            // Update starfire sparks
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

            // Update harp music notes
            if (root.musicNotes.length > 0) {
                var keptN = [];
                for (var m = 0; m < root.musicNotes.length; m++) {
                    var mn = root.musicNotes[m];
                    mn.x += mn.vx * dt;
                    mn.y += mn.vy * dt;
                    mn.life -= dt;
                    if (mn.life > 0) keptN.push(mn);
                }
                root.musicNotes = keptN;
            }

            // Update Mirror Pool ripples
            if (root.mirrorRipples.length > 0) {
                var keptR = [];
                for (var r = 0; r < root.mirrorRipples.length; r++) {
                    var rp = root.mirrorRipples[r];
                    rp.r += 20 * dt;
                    rp.alpha -= 0.72 * dt;
                    if (rp.alpha > 0.02 && rp.r < 32) keptR.push(rp);
                }
                root.mirrorRipples = keptR;
            }

            // Update weather rain/snow particles
            if (root.isRaining || root.isSnowing) {
                for (var w = 0; w < root.weatherDrops.length; w++) {
                    var wd = root.weatherDrops[w];
                    if (root.isSnowing) {
                        wd.y += 32 * wd.speed * dt;
                        wd.x += Math.sin(root.animTime * 1.8 + w) * 14 * dt;
                    } else {
                        wd.y += 220 * wd.speed * dt;
                        wd.x -= 36 * dt;
                    }
                    if (wd.y > 868) { wd.y = -6; wd.x = Math.random() * 1536; }
                    if (wd.x < -8) wd.x = 1540;
                    if (wd.x > 1544) wd.x = -4;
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

            // 1. Cascading Animated Cliff Waterfalls & Plunge-Pool Mist Spray (2 Natural Cliff Cascades)
            var falls = [
                { x: 568,  y: 96,  w: 22, h: 48 }, // Great Bruinen North Cliff Waterfall
                { x: 1095, y: 102, w: 14, h: 46 }  // East Starlight Grotto Cliff Waterfall
            ];
            for (var fi = 0; fi < falls.length; fi++) {
                var wf = falls[fi];
                ctx.fillStyle = "rgba(232, 252, 252, 0.78)";
                for (var s = -wf.w / 2 + 2; s < wf.w / 2 - 1; s += 4) {
                    var dropY = ((t * 52 + fi * 11 + s * 3) % wf.h);
                    ctx.fillRect(wf.x + s, wf.y + dropY, 2, Math.min(8, wf.h - dropY));
                }
                // Pulsing mist ring at base of waterfall
                var mistR = wf.w * 0.55 + Math.sin(t * 4.2 + fi) * 2.5;
                ctx.strokeStyle = "rgba(228, 250, 252, 0.62)";
                ctx.lineWidth = 1.5;
                ctx.save();
                ctx.translate(wf.x, wf.y + wf.h);
                ctx.scale(1.0, 0.42);
                ctx.beginPath();
                ctx.arc(0, 0, mistR, 0, Math.PI * 2);
                ctx.restore();
                ctx.stroke();
            }

            // 2. Gentle Swan Lagoon & Plunge-Pool Shimmer Wavelets (soft, non-striped!)
            var wavelets = [
                { x: 568, y: 170, len: 8 },
                { x: 658, y: 696, len: 12 }, { x: 726, y: 688, len: 12 },
                { x: 702, y: 730, len: 14 }, { x: 760, y: 722, len: 10 }
            ];
            ctx.lineWidth = 1.0;
            for (var wi = 0; wi < wavelets.length; wi++) {
                var wl = wavelets[wi];
                var a = 0.18 + 0.22 * Math.sin(t * 2.2 + wi * 1.1);
                var dx = Math.sin(t * 1.4 + wi) * 2.5;
                ctx.strokeStyle = "rgba(214, 248, 250, " + a.toFixed(2) + ")";
                ctx.beginPath();
                ctx.moveTo(wl.x + dx - wl.len / 2, wl.y);
                ctx.lineTo(wl.x + dx + wl.len / 2, wl.y);
                ctx.stroke();
            }

            // 3. Sacred Mirror Pool Expanding Starlight Ripples
            for (var ri = 0; ri < root.mirrorRipples.length; ri++) {
                var rp = root.mirrorRipples[ri];
                ctx.strokeStyle = "rgba(198, 246, 255, " + Math.max(0, rp.alpha).toFixed(2) + ")";
                ctx.lineWidth = 1.4;
                ctx.save();
                ctx.translate(rp.x, rp.y);
                ctx.scale(1.0, 0.78);
                ctx.beginPath();
                ctx.arc(0, 0, rp.r, 0, Math.PI * 2);
                ctx.restore();
                ctx.stroke();
            }

            // 4. Drifting Golden Autumn Beech Leaves (signature Rivendell breeze!)
            if (!root.isSnowing) {
                for (var li = 0; li < root.autumnLeaves.length; li++) {
                    var lf = root.autumnLeaves[li];
                    ctx.fillStyle = lf.col;
                    ctx.fillRect(Math.round(lf.x), Math.round(lf.y), 3, 2);
                }
            }

            // 5. Flying & Stuck Silver-Fletched Arrows at Forest Archery Glade
            for (var sa = 0; sa < root.stuckArrows.length; sa++) {
                var sar = root.stuckArrows[sa];
                ctx.strokeStyle = "#e8eff5";
                ctx.lineWidth = 1.2;
                ctx.beginPath();
                ctx.moveTo(sar.x - 6, sar.y + 1);
                ctx.lineTo(sar.x, sar.y);
                ctx.stroke();
                ctx.fillStyle = "#ffe680";
                ctx.fillRect(sar.x - 7, sar.y, 2, 2);
            }
            for (var ai = 0; ai < root.flyingArrows.length; ai++) {
                var ar = root.flyingArrows[ai];
                var p = ar.progress;
                var ax = ar.startX + (ar.targetX - ar.startX) * p;
                var ay = ar.startY + (ar.targetY - ar.startY) * p - Math.sin(p * Math.PI) * 10;
                ctx.strokeStyle = "#f2f6fa";
                ctx.lineWidth = 1.5;
                ctx.beginPath();
                ctx.moveTo(ax - 7, ay);
                ctx.lineTo(ax + 3, ay);
                ctx.stroke();
                ctx.fillStyle = "#ffe680";
                ctx.fillRect(ax + 2, ay - 1, 2, 2);
            }

            // 5b. Rising Curling Hearth & Forge Chimney Smoke Plumes
            for (var ch = 0; ch < root.chimneys.length; ch++) {
                var cm = root.chimneys[ch];
                for (var sp_i = 0; sp_i < 3; sp_i++) {
                    var pr = ((t * cm.rate + cm.phase + sp_i * 0.33) % 1.0);
                    var sx = cm.x + Math.sin(t * 1.4 + cm.phase + sp_i) * 4.5 + pr * 7;
                    var sy = cm.y - pr * 24;
                    var sr = 2.4 + pr * 4.8;
                    var al = (1.0 - pr) * (root.isNight ? 0.30 : 0.24);
                    ctx.fillStyle = (cm.tint === "star")
                        ? ("rgba(196, 236, 248, " + al.toFixed(2) + ")")
                        : ("rgba(236, 232, 224, " + al.toFixed(2) + ")");
                    ctx.beginPath();
                    ctx.arc(sx, sy, sr, 0, Math.PI * 2);
                    ctx.fill();
                }
            }

            // 5c. Raindrop Water Ripples & Jumping Silver Trout in Swan Lagoon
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
                var fpx = jf2.x + jf2.dir * fp * 16;
                var fpy = jf2.y - Math.sin(fp * Math.PI) * 14;
                ctx.fillStyle = "#d8f4ff";
                ctx.fillRect(Math.round(fpx - 2), Math.round(fpy - 1), 5, 2);
                ctx.fillStyle = "#76c4d8";
                ctx.fillRect(Math.round(fpx - jf2.dir * 3), Math.round(fpy), 2, 2);
            }

            // 5d. Council Ring / Song-Shell Expanding Golden Chime Rings
            for (var cr_i = 0; cr_i < root.chimeRings.length; cr_i++) {
                var cr2 = root.chimeRings[cr_i];
                ctx.strokeStyle = "rgba(255, 234, 146, " + Math.max(0, cr2.alpha).toFixed(2) + ")";
                ctx.lineWidth = 1.5;
                ctx.beginPath();
                ctx.ellipse(cr2.x, cr2.y, cr2.r, cr2.r * 0.72, 0, 0, Math.PI * 2);
                ctx.stroke();
            }

            // 5e. Night Shooting Star Streak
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

            // 5f. Floating Breadcrumbs on Swan Lagoon
            for (var bci = 0; bci < root.breadcrumbs.length; bci++) {
                var bco = root.breadcrumbs[bci];
                var bob = Math.sin(t * 3.0 + bco.phase) * 0.8;
                ctx.fillStyle = "#f4dca2";
                ctx.fillRect(Math.round(bco.x), Math.round(bco.y + bob), 2, 2);
            }

            // 5h. Daytime Woodland Butterflies over Herb Beds, Council Ring & Golden Orchard
            if (!root.isNight && !root.isRaining && !root.isSnowing) {
                for (var bfi = 0; bfi < root.butterflies.length; bfi++) {
                    var bf = root.butterflies[bfi];
                    var bfx = bf.cx + Math.cos(t * bf.speed * 0.45 + bf.phase) * bf.rx;
                    var bfy = bf.cy + Math.sin(t * bf.speed * 0.65 + bf.phase) * bf.ry;
                    var wingW = (Math.sin(t * 14.0 + bf.phase) > 0) ? 2 : 1;
                    ctx.fillStyle = bf.col;
                    ctx.fillRect(Math.round(bfx - wingW), Math.round(bfy), wingW, 2);
                    ctx.fillRect(Math.round(bfx + 1), Math.round(bfy), wingW, 2);
                }
            }

            // 5i. Live Visible Production Counters (Lembas Loaves at Bakery & Mithril Ingots at Forge!)
            for (var lb = 0; lb < Math.min(5, root.lembasLoafCount); lb++) {
                ctx.fillStyle = "#e6b85c";
                ctx.fillRect(490 + (lb % 3) * 3, 722 + Math.floor(lb / 3) * 3, 2, 2);
            }
            for (var mi = 0; mi < Math.min(5, root.mithrilIngotCount); mi++) {
                ctx.fillStyle = "#aef0ff";
                ctx.fillRect(417 + mi * 3, 451, 2, 3);
            }

            // 6. Starfire Silver-Forge Sparks
            for (var si = 0; si < root.forgeSparks.length; si++) {
                var sp = root.forgeSparks[si];
                ctx.fillStyle = sp.col;
                ctx.fillRect(Math.round(sp.x), Math.round(sp.y), 2, 2);
            }

            // 7. Rising Golden Harp Music Notes
            if (root.musicNotes.length > 0) {
                ctx.font = "bold 11px sans-serif";
                for (var ni = 0; ni < root.musicNotes.length; ni++) {
                    var mn = root.musicNotes[ni];
                    ctx.fillStyle = "rgba(255, 232, 138, " + Math.min(1, mn.life).toFixed(2) + ")";
                    ctx.fillText(mn.glyph, mn.x, mn.y);
                }
            }

            // 8. Enchanted Twilight & Night Fireflies + Star-Lantern Moths
            if (root.isNight) {
                for (var fli = 0; fli < root.fireflies.length; fli++) {
                    var fl = root.fireflies[fli];
                    var fx = fl.cx + Math.cos(t * fl.speed + fl.phase) * fl.rx;
                    var fy = fl.cy + Math.sin(t * fl.speed * 0.8 + fl.phase) * fl.ry;
                    var glow = 0.45 + 0.55 * Math.sin(t * 4.5 + fl.phase * 2.0);
                    ctx.globalAlpha = glow;
                    ctx.fillStyle = fl.col;
                    ctx.beginPath();
                    ctx.arc(fx, fy, 2.2, 0, Math.PI * 2);
                    ctx.fill();
                }
                for (var lm = 0; lm < root.lanternMoths.length; lm++) {
                    var mo = root.lanternMoths[lm];
                    var mx = mo.cx + Math.cos(t * mo.speed + mo.phase) * mo.rx;
                    var my = mo.cy + Math.sin(t * mo.speed * 1.3 + mo.phase) * mo.ry;
                    ctx.globalAlpha = 0.72;
                    ctx.fillStyle = "#fff5d2";
                    ctx.fillRect(Math.round(mx), Math.round(my), 2, 1);
                }
                ctx.globalAlpha = 1.0;
            }

            // 9. Weather Rain & Snow are rendered by shared VillagePrecipitation layer at z=2500
        }
    }
}
