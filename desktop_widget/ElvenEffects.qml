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
    property var autumnLeaves: []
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
    property int lembasLoafCount: 3
    property int mithrilIngotCount: 3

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

    readonly property var chimneys: [
        { x: 886,  y: 302, phase: 0.2, rate: 0.34, tint: "warm" }, // Grand Hall Hearth
        { x: 434,  y: 682, phase: 1.4, rate: 0.38, tint: "warm" }, // Lembas Bakery Oven
        { x: 464,  y: 394, phase: 2.6, rate: 0.42, tint: "star" }, // Star-Forge Chimney
        { x: 460,  y: 180, phase: 3.8, rate: 0.28, tint: "warm" }, // NW Villa Hearth
        { x: 1325, y: 696, phase: 4.9, rate: 0.30, tint: "warm" }  // SE Willow Cottage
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
                kind: (i % 2 === 0) ? 0 : 1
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
        smooth: false
        antialiasing: false
        renderTarget: Canvas.FramebufferObject
        renderStrategy: Canvas.Cooperative

        function drawPixelEllipseRing(ctx, cx, cy, rx, ry) {
            cx = Math.round(cx);
            cy = Math.round(cy);
            rx = Math.max(1, Math.round(rx));
            ry = Math.max(1, Math.round(ry));
            var rx2 = rx * rx;
            var ry2 = ry * ry;
            var twoRx2 = 2 * rx2;
            var twoRy2 = 2 * ry2;
            var x = 0;
            var y = ry;
            var px = 0;
            var py = twoRx2 * y;

            function plot4(qx, qy) {
                ctx.fillRect(cx + qx, cy + qy, 1, 1);
                if (qx !== 0) ctx.fillRect(cx - qx, cy + qy, 1, 1);
                if (qy !== 0) {
                    ctx.fillRect(cx + qx, cy - qy, 1, 1);
                    if (qx !== 0) ctx.fillRect(cx - qx, cy - qy, 1, 1);
                }
            }

            var p = Math.round(ry2 - (rx2 * ry) + (0.25 * rx2));
            while (px < py) {
                plot4(x, y);
                x++;
                px += twoRy2;
                if (p < 0) {
                    p += ry2 + px;
                } else {
                    y--;
                    py -= twoRx2;
                    p += ry2 + px - py;
                }
            }
            p = Math.round(ry2 * (x + 0.5) * (x + 0.5) + rx2 * (y - 1) * (y - 1) - rx2 * ry2);
            while (y >= 0) {
                plot4(x, y);
                y--;
                py -= twoRx2;
                if (p > 0) {
                    p += rx2 - py;
                } else {
                    x++;
                    px += twoRy2;
                    p += rx2 - py + px;
                }
            }
        }

        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);
            var t = root.animTime;

            // 1. Cascading Animated Cliff Waterfalls & Clustered Pixel Foam Spray (2 Natural Cliff Cascades)
            var falls = [
                { x: 568,  y: 96,  w: 22, h: 48 }, // Great Bruinen North Cliff Waterfall
                { x: 1095, y: 102, w: 14, h: 46 }  // East Starlight Grotto Cliff Waterfall
            ];
            for (var fi = 0; fi < falls.length; fi++) {
                var wf = falls[fi];
                ctx.fillStyle = "rgba(232, 252, 252, 0.78)";
                for (var s = -wf.w / 2 + 2; s < wf.w / 2 - 1; s += 4) {
                    var dropY = Math.round((t * 52 + fi * 11 + s * 3) % wf.h);
                    ctx.fillRect(Math.round(wf.x + s), Math.round(wf.y + dropY), 2, Math.max(1, Math.min(8, wf.h - dropY)));
                }
                // Clustered pixel foam & mist puffs at plunge-pool base
                var baseX = Math.round(wf.x);
                var baseY = Math.round(wf.y + wf.h);
                var halfW = Math.round(wf.w * 0.55);
                var pulse = Math.round(Math.sin(t * 4.2 + fi) * 2);
                ctx.fillStyle = "rgba(196, 238, 248, 0.52)";
                ctx.fillRect(baseX - halfW - 2 - Math.abs(pulse), baseY - 1, (halfW + 2 + Math.abs(pulse)) * 2, 2);
                ctx.fillRect(baseX - halfW + 1, baseY - 3, (halfW - 1) * 2, 2);
                ctx.fillStyle = "rgba(238, 254, 255, 0.78)";
                var puffs = Math.max(3, Math.floor(wf.w / 5));
                for (var pf = 0; pf < puffs; pf++) {
                    var fxOff = Math.round(-halfW + 2 + pf * ((wf.w - 2) / Math.max(1, puffs - 1)));
                    var fyOff = Math.round(Math.sin(t * 5.6 + fi * 2.1 + pf * 1.7) * 1.6);
                    var pw = (pf % 2 === 0) ? 4 : 3;
                    ctx.fillRect(baseX + fxOff - 1, baseY - 2 + fyOff, pw, 2);
                    ctx.fillRect(baseX + fxOff, baseY - 3 + fyOff, Math.max(1, pw - 2), 1);
                }
                // Outer stepped foam flecks
                var spr = Math.round(((t * 10 + fi * 3) % 5));
                ctx.fillStyle = "rgba(230, 252, 255, 0.65)";
                ctx.fillRect(baseX - halfW - 2 - spr, baseY + (spr % 2), 2, 1);
                ctx.fillRect(baseX + halfW + spr, baseY + ((spr + 1) % 2), 2, 1);
                // Expanding pixel-stepped plunge ring
                var mistRx = Math.round(wf.w * 0.55 + Math.sin(t * 4.2 + fi) * 2);
                var mistRy = Math.max(2, Math.round(mistRx * 0.42));
                ctx.fillStyle = "rgba(220, 248, 252, 0.50)";
                drawPixelEllipseRing(ctx, baseX, baseY + 1, mistRx, mistRy);
            }

            // 2. Gentle Swan Lagoon & Plunge-Pool Shimmer Wavelets (crisp 1px horizontal pixel ticks)
            var wavelets = [
                { x: 568, y: 170, len: 8 },
                { x: 658, y: 696, len: 12 }, { x: 726, y: 688, len: 12 },
                { x: 702, y: 730, len: 14 }, { x: 760, y: 722, len: 10 }
            ];
            for (var wi = 0; wi < wavelets.length; wi++) {
                var wl = wavelets[wi];
                var a = 0.18 + 0.22 * Math.sin(t * 2.2 + wi * 1.1);
                var dx = Math.sin(t * 1.4 + wi) * 2.5;
                var wx = Math.round(wl.x + dx - wl.len / 2);
                var wy = Math.round(wl.y);
                ctx.fillStyle = "rgba(214, 248, 250, " + a.toFixed(2) + ")";
                ctx.fillRect(wx, wy, wl.len, 1);
                ctx.fillStyle = "rgba(240, 254, 255, " + Math.min(1, a + 0.14).toFixed(2) + ")";
                ctx.fillRect(wx + Math.floor(wl.len / 2) - 1, wy, 2, 1);
            }

            // 3. Sacred Mirror Pool Expanding Starlight Pixel Ripples
            for (var ri = 0; ri < root.mirrorRipples.length; ri++) {
                var rp = root.mirrorRipples[ri];
                ctx.fillStyle = "rgba(198, 246, 255, " + Math.max(0, rp.alpha).toFixed(2) + ")";
                drawPixelEllipseRing(ctx, rp.x, rp.y, rp.r, rp.r * 0.78);
            }

            // 4. Drifting Golden Autumn Beech Leaves (signature Rivendell breeze!)
            if (!root.isSnowing) {
                for (var li = 0; li < root.autumnLeaves.length; li++) {
                    var lf = root.autumnLeaves[li];
                    ctx.fillStyle = lf.col;
                    ctx.fillRect(Math.round(lf.x), Math.round(lf.y), 3, 2);
                }
            }

            // 5. Flying & Stuck Silver-Fletched Arrows at Forest Archery Glade (crisp pixel shafts)
            for (var sa = 0; sa < root.stuckArrows.length; sa++) {
                var sar = root.stuckArrows[sa];
                var sax = Math.round(sar.x);
                var say = Math.round(sar.y);
                ctx.fillStyle = "#e8eff5";
                ctx.fillRect(sax - 6, say + 1, 3, 1);
                ctx.fillRect(sax - 3, say, 3, 1);
                ctx.fillStyle = "#ffe680";
                ctx.fillRect(sax - 7, say, 2, 2);
            }
            for (var ai = 0; ai < root.flyingArrows.length; ai++) {
                var ar = root.flyingArrows[ai];
                var p = ar.progress;
                var ax = Math.round(ar.startX + (ar.targetX - ar.startX) * p);
                var ay = Math.round(ar.startY + (ar.targetY - ar.startY) * p - Math.sin(p * Math.PI) * 10);
                ctx.fillStyle = "#f2f6fa";
                ctx.fillRect(ax - 7, ay, 9, 1);
                ctx.fillStyle = "#ffe680";
                ctx.fillRect(ax + 2, ay - 1, 2, 2);
                ctx.fillRect(ax - 8, ay - 1, 2, 1);
            }

            // 5b. Rising Curling Hearth & Forge Chimney Smoke Puffs (pixel-clustered with warm-to-cool fade)
            for (var ch = 0; ch < root.chimneys.length; ch++) {
                var cm = root.chimneys[ch];
                for (var sp_i = 0; sp_i < 3; sp_i++) {
                    var pr = ((t * cm.rate + cm.phase + sp_i * 0.33) % 1.0);
                    var sx = Math.round(cm.x + Math.sin(t * 1.4 + cm.phase + sp_i) * 4.5 + pr * 7);
                    var sy = Math.round(cm.y - pr * 24);
                    var al = (1.0 - pr) * (root.isNight ? 0.34 : 0.28);
                    var rC, gC, bC, hR, hG, hB;
                    if (cm.tint === "star") {
                        // Pale starlight cyan cooling into misty slate-blue
                        rC = Math.round(220 - pr * 56);
                        gC = Math.round(248 - pr * 42);
                        bC = Math.round(255 - pr * 28);
                        hR = Math.min(255, rC + 24); hG = Math.min(255, gC + 12); hB = 255;
                    } else {
                        // Warm hearth cream cooling into soft ash-gray
                        rC = Math.round(244 - pr * 62);
                        gC = Math.round(226 - pr * 40);
                        bC = Math.round(202 - pr * 6);
                        hR = Math.min(255, rC + 16); hG = Math.min(255, gC + 16); hB = Math.min(255, bC + 14);
                    }
                    ctx.fillStyle = "rgba(" + rC + ", " + gC + ", " + bC + ", " + al.toFixed(2) + ")";
                    if (pr < 0.32) {
                        // Small rounded cross puff
                        ctx.fillRect(sx - 1, sy, 3, 1);
                        ctx.fillRect(sx, sy - 1, 1, 3);
                        ctx.fillStyle = "rgba(" + hR + ", " + hG + ", " + hB + ", " + Math.min(0.6, al * 1.35).toFixed(2) + ")";
                        ctx.fillRect(sx, sy, 1, 1);
                    } else if (pr < 0.68) {
                        // Medium pixel-clustered puff
                        ctx.fillRect(sx - 2, sy - 1, 5, 3);
                        ctx.fillRect(sx - 1, sy - 2, 3, 5);
                        ctx.fillStyle = "rgba(" + hR + ", " + hG + ", " + hB + ", " + Math.min(0.55, al * 1.3).toFixed(2) + ")";
                        ctx.fillRect(sx - 1, sy - 1, 2, 2);
                    } else {
                        // Wide airy dissipating puff
                        ctx.fillRect(sx - 3, sy - 1, 7, 2);
                        ctx.fillRect(sx - 2, sy - 2, 5, 4);
                        ctx.fillStyle = "rgba(" + hR + ", " + hG + ", " + hB + ", " + (al * 0.85).toFixed(2) + ")";
                        ctx.fillRect(sx - 2, sy - 1, 2, 1);
                        ctx.fillRect(sx + 1, sy - 3, 2, 1);
                    }
                }
            }

            // 5c. Raindrop Pixel Water Ripples & Jumping Silver Trout in Swan Lagoon
            for (var rr_i = 0; rr_i < root.rainRipples.length; rr_i++) {
                var rrp2 = root.rainRipples[rr_i];
                ctx.fillStyle = "rgba(218, 248, 255, " + Math.max(0, rrp2.alpha).toFixed(2) + ")";
                drawPixelEllipseRing(ctx, rrp2.x, rrp2.y, rrp2.r, rrp2.r * 0.55);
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

            // 5d. Council Ring / Song-Shell Expanding Golden Pixel Chime Rings
            for (var cr_i = 0; cr_i < root.chimeRings.length; cr_i++) {
                var cr2 = root.chimeRings[cr_i];
                ctx.fillStyle = "rgba(255, 234, 146, " + Math.max(0, cr2.alpha).toFixed(2) + ")";
                drawPixelEllipseRing(ctx, cr2.x, cr2.y, cr2.r, cr2.r * 0.72);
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

            // 5i. Live Visible Production Counters (Shaded Lembas Loaves at Bakery & Beveled Mithril Ingots at Forge)
            var lembasTotal = Math.min(5, root.lembasLoafCount);
            for (var lb = 0; lb < lembasTotal; lb++) {
                var lx = (lb < 3) ? (486 + lb * 6) : (489 + (lb - 3) * 6);
                var ly = (lb < 3) ? 720 : 724;
                // Dark baked crust outline & base
                ctx.fillStyle = "#7a4d22";
                ctx.fillRect(lx + 1, ly, 3, 1);
                ctx.fillRect(lx, ly + 1, 5, 3);
                // Golden lembas body
                ctx.fillStyle = "#dfa84b";
                ctx.fillRect(lx + 1, ly + 1, 3, 2);
                // Warm top highlight & scored center
                ctx.fillStyle = "#ffe59c";
                ctx.fillRect(lx + 1, ly + 1, 2, 1);
                ctx.fillStyle = "#a86f2c";
                ctx.fillRect(lx + 1, ly + 3, 3, 1);
                ctx.fillRect(lx + 3, ly + 2, 1, 1);
            }
            var mithrilTotal = Math.min(5, root.mithrilIngotCount);
            var glintIdx = Math.floor(t * 1.4) % Math.max(1, mithrilTotal);
            for (var mi = 0; mi < mithrilTotal; mi++) {
                var ix = (mi < 3) ? (414 + mi * 6) : (417 + (mi - 3) * 6);
                var iy = (mi < 3) ? 452 : 449;
                // Bottom contact shadow
                ctx.fillStyle = "#243e52";
                ctx.fillRect(ix, iy + 3, 5, 1);
                // Lower shaded side
                ctx.fillStyle = "#4e8ba8";
                ctx.fillRect(ix, iy + 2, 5, 1);
                ctx.fillStyle = "#2f576e";
                ctx.fillRect(ix + 4, iy + 2, 1, 1);
                // Gleaming silver-cyan body
                ctx.fillStyle = "#88dcf2";
                ctx.fillRect(ix, iy + 1, 5, 1);
                // Top bevel highlight
                ctx.fillStyle = "#e6fcff";
                ctx.fillRect(ix + 1, iy, 3, 1);
                ctx.fillStyle = (mi === glintIdx) ? "#ffffff" : "#c8f7ff";
                ctx.fillRect(ix + 1, iy + 1, 2, 1);
            }

            // 6. Starfire Silver-Forge Sparks
            for (var si = 0; si < root.forgeSparks.length; si++) {
                var sp = root.forgeSparks[si];
                ctx.fillStyle = sp.col;
                ctx.fillRect(Math.round(sp.x), Math.round(sp.y), 2, 2);
            }

            // 7. Rising Golden Harp Pixel Music Notes (fillRect notehead + stem + flag/beam)
            if (root.musicNotes.length > 0) {
                for (var ni = 0; ni < root.musicNotes.length; ni++) {
                    var mn = root.musicNotes[ni];
                    var nx = Math.round(mn.x);
                    var ny = Math.round(mn.y);
                    ctx.globalAlpha = Math.max(0, Math.min(1, mn.life));
                    if (mn.kind === 1) {
                        // Beamed double eighth note (♫)
                        ctx.fillStyle = "#8f6218";
                        ctx.fillRect(nx, ny + 6, 3, 1);
                        ctx.fillRect(nx + 4, ny + 5, 3, 1);
                        ctx.fillStyle = "#ffe678";
                        ctx.fillRect(nx, ny + 5, 3, 2);
                        ctx.fillRect(nx + 2, ny + 1, 1, 5);
                        ctx.fillRect(nx + 4, ny + 4, 3, 2);
                        ctx.fillRect(nx + 6, ny, 1, 5);
                        ctx.fillRect(nx + 2, ny + 1, 5, 1);
                        ctx.fillRect(nx + 4, ny, 3, 1);
                        ctx.fillStyle = "#fffbe0";
                        ctx.fillRect(nx + 1, ny + 5, 1, 1);
                        ctx.fillRect(nx + 5, ny + 4, 1, 1);
                        ctx.fillRect(nx + 4, ny, 2, 1);
                    } else {
                        // Single eighth note (♪)
                        ctx.fillStyle = "#8f6218";
                        ctx.fillRect(nx, ny + 5, 3, 1);
                        ctx.fillStyle = "#ffe678";
                        ctx.fillRect(nx, ny + 4, 3, 2);
                        ctx.fillRect(nx + 2, ny, 1, 5);
                        ctx.fillRect(nx + 3, ny, 1, 2);
                        ctx.fillRect(nx + 4, ny + 1, 1, 2);
                        ctx.fillStyle = "#fffbe0";
                        ctx.fillRect(nx + 1, ny + 4, 1, 1);
                        ctx.fillRect(nx + 2, ny, 1, 1);
                    }
                }
                ctx.globalAlpha = 1.0;
            }

            // 8. Fireflies, lamp moths, and shooting stars are rendered by ElvenLightingOverlay (BaseLightingOverlay)
            // 9. Weather Rain & Snow are rendered by shared VillagePrecipitation layer at z=2500
        }
    }
}
