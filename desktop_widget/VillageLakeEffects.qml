import QtQuick

Item {
    id: root

    property bool simRunning: true
    property bool ecoActive: false
    readonly property bool ultraActive: !ecoActive && !!(root.parent && root.parent.ultraActive)
    property int currentHour: (new Date()).getHours()
    property bool isNight: false
    property bool isRaining: false
    property bool isSnowing: false
    property real windBoost: 1.0
    property real windmillAngle: 0.0
    property real waterwheelBoost: 1.0
    property real waterwheelAngle: 0.0
    property real campfireBoost: 0.0
    property var campfireEmbers: []
    property real ambientEmberTimer: 0.0
    property var breadcrumbs: []
    property var bellRings: []

    function dropBreadcrumbs(lx, ly) {
        var nextB = root.breadcrumbs.slice();
        for (var i = 0; i < 6; i++) {
            nextB.push({
                x: lx + (Math.random() - 0.5) * 16,
                y: ly + (Math.random() - 0.5) * 10,
                life: 16.0 + Math.random() * 6.0,
                phase: Math.random() * 6.28
            });
        }
        if (nextB.length > 24) nextB = nextB.slice(nextB.length - 24);
        root.breadcrumbs = nextB;
        canvas.requestPaint();
    }

    function eatBreadcrumbsNear(dx, dy, radius) {
        if (!root.breadcrumbs || root.breadcrumbs.length === 0) return 0;
        var r = (radius !== undefined && radius > 0) ? radius : 18.0;
        var eaten = 0;
        var kept = [];
        for (var i = 0; i < root.breadcrumbs.length; i++) {
            var cr = root.breadcrumbs[i];
            if (Math.hypot(cr.x - dx, cr.y - dy) <= r) {
                eaten++;
            } else {
                kept.push(cr);
            }
        }
        if (eaten > 0) {
            root.breadcrumbs = kept;
            canvas.requestPaint();
        }
        return eaten;
    }

    function stokeCampfire() {
        root.campfireBoost = 1.0;
        var nextE = root.campfireEmbers.slice();
        for (var i = 0; i < 18; i++) {
            nextE.push({
                x: 136 + (Math.random() - 0.5) * 14,
                y: 302 + (Math.random() - 0.5) * 6,
                vx: (Math.random() - 0.5) * 14,
                vy: -(16 + Math.random() * 24),
                life: 1.0 + Math.random() * 0.9,
                maxLife: 1.9
            });
        }
        root.campfireEmbers = nextE;
    }
    property var rainRipples: []
    property var jumpingFish: []
    property real jumpFishTimer: 0.0
    property var flyingArrows: []
    property var stuckArrows: [
        { x: 1423, y: 431 },
        { x: 1424, y: 453 }
    ]
    // Live Visible Production Chain Counters (progress naturally through the day & on deliveries/clicks)
    property int skiffBuildStage: 2   // 0: oak keel & ribs, 1: half-planked, 2: full clinker hull, 3: tarred hull + oars
    property int flourSackCount: 3    // 0..5 sacks stacked on Windmill Grinding Deck
    property int bakeryLoafCount: 4   // 0..6 warm sourdough loaves on Bakery Cooling Rack
    property int forgeIngotCount: 3   // 0..5 glowing forged ingots & horseshoes on Forge Anvil Rack
    property int woodpileCount: 4     // 0..6 stacked pine logs beside Thorold's chopping block
    // Crop growth cycle across the day: 0=sprouts (05-09), 1=growing (09-13), 2=golden ripe (13-18), 3=harvested sheaves (18-05)
    readonly property int cropStage: {
        var h = root.currentHour;
        if (h >= 5 && h < 9) return 0;
        if (h >= 9 && h < 13) return 1;
        if (h >= 13 && h < 18) return 2;
        return 3;
    }
    readonly property bool marketOpen: root.currentHour >= 7 && root.currentHour < 19

    function fireArcheryArrow(sx, sy) {
        var nextArrows = root.flyingArrows.slice();
        var useUpper = (Math.random() < 0.55);
        var tx = 1423 + Math.floor(Math.random() * 3) - 1;
        var ty = (useUpper ? 431 : 453) + Math.floor(Math.random() * 3) - 1;
        nextArrows.push({
            startX: sx || 1342,
            startY: sy || 436,
            targetX: tx,
            targetY: ty,
            progress: 0.0
        });
        root.flyingArrows = nextArrows;
        canvas.requestPaint();
    }

    function triggerBellRing(bx, by) {
        var nextRings = root.bellRings.slice();
        nextRings.push({ x: bx, y: by, r: 3.0, alpha: 0.95 });
        nextRings.push({ x: bx, y: by, r: 0.5, alpha: 1.0 });
        root.bellRings = nextRings;
        canvas.requestPaint();
    }

    function burstForgeSparks(fx, fy, count, col) {
        var nextSparks = root.forgeSparks.slice();
        var n = count || 14;
        for (var i = 0; i < n; i++) {
            nextSparks.push({
                x: fx + (Math.random() * 6 - 3),
                y: fy + (Math.random() * 4 - 2),
                vx: (Math.random() - 0.5) * 32.0,
                vy: -(16.0 + Math.random() * 18.0),
                life: 0.65 + Math.random() * 0.25,
                col: col || "#ffd75f"
            });
        }
        root.forgeSparks = nextSparks;
        canvas.requestPaint();
    }

    width: 1536
    height: 864

    // Lake Wavelets (24 wavelets across 4 depth rows)
    readonly property var wavelets: [
        // Row 1 (North lake: y 14..28)
        { x: 376, y: 18, len: 12, phase: 0.0, speed: 1.8 },
        { x: 432, y: 24, len: 14, phase: 1.1, speed: 1.6 },
        { x: 492, y: 16, len: 11, phase: 2.3, speed: 1.9 },
        { x: 548, y: 26, len: 14, phase: 0.7, speed: 1.7 },
        { x: 606, y: 20, len: 12, phase: 3.1, speed: 1.8 },
        { x: 666, y: 18, len: 11, phase: 1.5, speed: 1.7 },
        { x: 722, y: 22, len: 12, phase: 2.8, speed: 1.6 },
        { x: 776, y: 20, len: 13, phase: 0.4, speed: 1.8 },
        // Row 2 (Upper-mid lake: y 38..56)
        { x: 394, y: 42, len: 14, phase: 1.9, speed: 1.7 },
        { x: 458, y: 48, len: 12, phase: 3.8, speed: 1.9 },
        { x: 518, y: 40, len: 15, phase: 2.6, speed: 1.6 },
        { x: 582, y: 50, len: 13, phase: 4.9, speed: 1.8 },
        { x: 624, y: 42, len: 10, phase: 0.9, speed: 1.7 },
        { x: 764, y: 48, len: 12, phase: 2.1, speed: 1.8 },
        // Row 3 (Lower-mid lake: y 64..82)
        { x: 378, y: 68, len: 13, phase: 3.4, speed: 1.8 },
        { x: 438, y: 76, len: 15, phase: 0.5, speed: 1.6 },
        { x: 502, y: 68, len: 12, phase: 1.7, speed: 1.9 },
        { x: 562, y: 78, len: 14, phase: 4.2, speed: 1.7 },
        { x: 616, y: 70, len: 11, phase: 2.9, speed: 1.8 },
        { x: 772, y: 74, len: 13, phase: 3.8, speed: 1.6 },
        // Row 4 (Near-shore lake: y 92..106)
        { x: 408, y: 96, len: 14, phase: 1.2, speed: 1.7 },
        { x: 474, y: 100, len: 13, phase: 2.8, speed: 1.8 },
        { x: 538, y: 94, len: 15, phase: 0.3, speed: 1.6 },
        { x: 598, y: 98, len: 12, phase: 4.5, speed: 1.9 },
        { x: 656, y: 100, len: 10, phase: 1.8, speed: 1.7 },
        { x: 758, y: 96, len: 12, phase: 0.9, speed: 1.8 }
    ]

    // Shoreline lapping foam
    readonly property var shoreGlints: [
        { x: 376, y: 116, len: 12, phase: 0.0 },
        { x: 416, y: 117, len: 14, phase: 0.9 },
        { x: 462, y: 116, len: 13, phase: 1.8 },
        { x: 508, y: 115, len: 15, phase: 2.7 },
        { x: 556, y: 116, len: 14, phase: 3.6 },
        { x: 602, y: 117, len: 13, phase: 4.5 },
        { x: 644, y: 116, len: 12, phase: 1.4 },
        { x: 752, y: 116, len: 13, phase: 2.3 },
        { x: 788, y: 115, len: 11, phase: 0.6 }
    ]

    // Pier Pilings
    readonly property var pierPosts: [652, 682, 711, 741]

    property real animTime: 0.0
    property var fishRipples: [
        { x: 445, y: 52, r: 3.5, alpha: 0.65 },
        { x: 575, y: 82, r: 5.5, alpha: 0.45 }
    ]
    property real fishTimer: 0.0
    property var forgeSparks: []
    property real sparkTimer: 0.0
    property var bees: [
        { cx: 1130, cy: 162, rx: 8,  ry: 5, phase: 0.2, speed: 4.2 },
        { cx: 1152, cy: 162, rx: 9,  ry: 6, phase: 1.8, speed: 3.8 },
        { cx: 1130, cy: 186, rx: 7,  ry: 6, phase: 3.1, speed: 4.5 },
        { cx: 1152, cy: 186, rx: 10, ry: 5, phase: 4.4, speed: 3.6 },
        { cx: 1142, cy: 174, rx: 12, ry: 8, phase: 5.3, speed: 3.2 },
        { cx: 1170, cy: 170, rx: 9,  ry: 7, phase: 0.9, speed: 4.0 }
    ]

    Timer {
        id: animTimer
        interval: root.ecoActive ? 220 : (root.ultraActive ? 66 : 125) // ~15 FPS ultra, ~8 FPS normal, ~4.5 FPS eco
        running: root.simRunning
        repeat: true
        onTriggered: {
            var dt = animTimer.interval / 1000.0;
            root.animTime += dt;
            root.windmillAngle += dt * 0.72 * root.windBoost;
            if (root.windBoost > 1.0) {
                root.windBoost = Math.max(1.0, root.windBoost - dt * 0.18);
            }
            root.waterwheelAngle += dt * 1.65 * root.waterwheelBoost;
            if (root.waterwheelBoost > 1.0) {
                root.waterwheelBoost = Math.max(1.0, root.waterwheelBoost - dt * 0.22);
            }
            if (root.campfireBoost > 0.0) {
                root.campfireBoost = Math.max(0.0, root.campfireBoost - dt * 0.14);
            }
            if (root.campfireEmbers.length > 0) {
                var liveEmbers = [];
                for (var ce = 0; ce < root.campfireEmbers.length; ce++) {
                    var em = root.campfireEmbers[ce];
                    em.x += em.vx * dt;
                    em.y += em.vy * dt;
                    em.life -= dt;
                    if (em.life > 0) liveEmbers.push(em);
                }
                root.campfireEmbers = liveEmbers;
            }
            if (root.isNight) {
                root.ambientEmberTimer += dt;
                if (root.ambientEmberTimer >= 1.1) {
                    root.ambientEmberTimer = 0.0;
                    var ambE = root.campfireEmbers.slice();
                    if (ambE.length < 24) {
                        ambE.push({
                            x: 136 + (Math.random() - 0.5) * 8,
                            y: 301,
                            vx: (Math.random() - 0.5) * 5,
                            vy: -(9 + Math.random() * 9),
                            life: 1.4 + Math.random() * 0.8,
                            maxLife: 2.2
                        });
                        root.campfireEmbers = ambE;
                    }
                }
            }
            if (root.breadcrumbs.length > 0) {
                var liveCrumbs = [];
                for (var bc = 0; bc < root.breadcrumbs.length; bc++) {
                    var cr = root.breadcrumbs[bc];
                    cr.life -= dt;
                    if (cr.life > 0) liveCrumbs.push(cr);
                }
                root.breadcrumbs = liveCrumbs;
            }

            // 0c. Jumping Silver Trout Arcs in the Lake & South Pond
            root.jumpFishTimer += dt;
            if (root.jumpFishTimer >= 4.2) {
                root.jumpFishTimer = 0.0;
                var inSouthPond = Math.random() < 0.25;
                var jx = inSouthPond ? (552 + Math.random() * 32) : (405 + Math.random() * 225);
                var jy = inSouthPond ? (806 + Math.random() * 14) : (32 + Math.random() * 64);
                var nextJumps = root.jumpingFish.slice();
                nextJumps.push({
                    startX: jx,
                    startY: jy,
                    dir: Math.random() < 0.5 ? 1 : -1,
                    progress: 0.0
                });
                root.jumpingFish = nextJumps;
            }
            if (root.jumpingFish.length > 0) {
                var activeJumps = [];
                for (var jf = 0; jf < root.jumpingFish.length; jf++) {
                    var jfish = root.jumpingFish[jf];
                    jfish.progress += dt * 1.45;
                    if (jfish.progress <= 1.0) {
                        activeJumps.push(jfish);
                    } else {
                        var nextRip = root.fishRipples.slice();
                        nextRip.push({
                            x: jfish.startX + jfish.dir * 10,
                            y: jfish.startY,
                            r: 1.5,
                            alpha: 0.85
                        });
                        root.fishRipples = nextRip;
                    }
                }
                root.jumpingFish = activeJumps;
            }

            // 0d. Update Flying Archery Arrows streaking into Ragnar's Straw Targets
            if (root.flyingArrows.length > 0) {
                var activeArr = [];
                for (var ai = 0; ai < root.flyingArrows.length; ai++) {
                    var arr = root.flyingArrows[ai];
                    arr.progress += dt * 3.2;
                    if (arr.progress < 1.0) {
                        activeArr.push(arr);
                    } else {
                        var nextStuck = root.stuckArrows.slice();
                        nextStuck.push({ x: arr.targetX, y: arr.targetY });
                        if (nextStuck.length > 6) nextStuck.shift();
                        root.stuckArrows = nextStuck;
                        root.burstForgeSparks(arr.targetX, arr.targetY, 4, "#ffe87a");
                    }
                }
                root.flyingArrows = activeArr;
            }

            // 0. Update Shrine Bell Soundwave Rings
            if (root.bellRings.length > 0) {
                var activeBells = [];
                for (var bIdx = 0; bIdx < root.bellRings.length; bIdx++) {
                    var br = root.bellRings[bIdx];
                    br.r += dt * 26.0;
                    br.alpha -= dt * 0.55;
                    if (br.alpha > 0.05 && br.r <= 46.0) {
                        activeBells.push(br);
                    }
                }
                root.bellRings = activeBells;
            }

            // 0b. Update Raindrop Splash Ripples across Lake, Creek, South Pond & Flagstone Plaza
            if (root.isRaining) {
                var nextRain = root.rainRipples.slice();
                // Spawn 3 rain splashes per tick across water and flagstone plaza
                nextRain.push({
                    x: 375 + Math.random() * 410,
                    y: 16 + Math.random() * 94,
                    r: 1.0,
                    alpha: 0.75
                });
                nextRain.push({
                    x: 166 + Math.random() * 124,
                    y: 150 + Math.random() * 102,
                    r: 0.8,
                    alpha: 0.55
                });
                if (Math.random() < 0.65) {
                    nextRain.push({
                        x: 540 + Math.random() * 56,
                        y: 794 + Math.random() * 34,
                        r: 1.0,
                        alpha: 0.70
                    });
                }
                // Also spawn rain splashes across East District and South Village avenues
                if (Math.random() < 0.75) {
                    nextRain.push({
                        x: 940 + Math.random() * 520,
                        y: (Math.random() < 0.5 ? 215 : 435) + Math.random() * 20,
                        r: 0.8,
                        alpha: 0.52
                    });
                }
                if (Math.random() < 0.75) {
                    nextRain.push({
                        x: 240 + Math.random() * 1080,
                        y: (Math.random() < 0.6 ? 652 : 778) + Math.random() * 18,
                        r: 0.8,
                        alpha: 0.52
                    });
                }
                root.rainRipples = nextRain;
            }
            if (root.rainRipples.length > 0) {
                var activeRain = [];
                for (var rn = 0; rn < root.rainRipples.length; rn++) {
                    var rr = root.rainRipples[rn];
                    rr.r += dt * 7.5;
                    rr.alpha -= dt * 0.85;
                    if (rr.alpha > 0.05 && rr.r <= 6.5) {
                        activeRain.push(rr);
                    }
                }
                root.rainRipples = activeRain;
            }

            // 1. Update Fish Ripples
            root.fishTimer += dt;
            if (root.fishTimer >= 2.4) {
                root.fishTimer = 0.0;
                root.fishRipples.push({
                    x: 385 + Math.random() * 235,
                    y: 24 + Math.random() * 78,
                    r: 1.5,
                    alpha: 0.72
                });
            }
            var activeR = [];
            for (var rIdx = 0; rIdx < root.fishRipples.length; rIdx++) {
                var rip = root.fishRipples[rIdx];
                rip.r += dt * 3.6;
                rip.alpha -= dt * 0.22;
                if (rip.alpha > 0.05 && rip.r <= 8.5) {
                    activeR.push(rip);
                }
            }
            root.fishRipples = activeR;

            // 2. Update Forge, Anvil & Craft Particles (Outdoor Anvil 337,310, Indoor Forge 316,364, Shipyard 880,168, Carving 1214,396, Joinery 484,598)
            root.sparkTimer += dt;
            if (!root.isNight && root.sparkTimer >= 0.35) {
                root.sparkTimer = 0.0;
                // Outdoor Anvil & Blast Forge golden sparks
                for (var s_i = 0; s_i < 2; s_i++) {
                    root.forgeSparks.push({
                        x: 336 + Math.random() * 4,
                        y: 310,
                        vx: (Math.random() - 0.5) * 18.0,
                        vy: -(13.0 + Math.random() * 11.0),
                        life: 0.55,
                        col: "#ffd75f"
                    });
                }
                // Indoor Forge sparks
                if (Math.random() < 0.7) {
                    root.forgeSparks.push({
                        x: 315 + Math.random() * 4,
                        y: 364,
                        vx: (Math.random() - 0.5) * 14.0,
                        vy: -(12.0 + Math.random() * 9.0),
                        life: 0.50,
                        col: "#ffae42"
                    });
                }
                // Flying wood shavings at Boatwright Shipyard (880, 168), Woodcarver Yard (1214, 396), Craftsman Vise (484, 598) & Chopping Block (1344, 174)
                var woodSites = [
                    { x: 880, y: 168 },
                    { x: 1214, y: 396 },
                    { x: 484, y: 598 },
                    { x: 1344, y: 174 }
                ];
                var ws = woodSites[Math.floor(Math.random() * woodSites.length)];
                root.forgeSparks.push({
                    x: ws.x + (Math.random() * 6 - 3),
                    y: ws.y,
                    vx: (Math.random() - 0.5) * 15.0,
                    vy: -(10.0 + Math.random() * 8.0),
                    life: 0.52,
                    col: "#f8d884"
                });
            }
            var activeSparks = [];
            for (var spk = 0; spk < root.forgeSparks.length; spk++) {
                var sk = root.forgeSparks[spk];
                sk.x += sk.vx * dt;
                sk.y += sk.vy * dt;
                sk.vy += 26.0 * dt;
                sk.life -= dt;
                if (sk.life > 0.05) {
                    activeSparks.push(sk);
                }
            }
            root.forgeSparks = activeSparks;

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

        function drawPixelLine(ctx, x0, y0, x1, y1, size, color) {
            ctx.fillStyle = color;
            var ix0 = Math.round(x0), iy0 = Math.round(y0);
            var ix1 = Math.round(x1), iy1 = Math.round(y1);
            var dx = Math.abs(ix1 - ix0), dy = Math.abs(iy1 - iy0);
            var sx = ix0 < ix1 ? 1 : -1, sy = iy0 < iy1 ? 1 : -1;
            var err = dx - dy;
            var s = size || 1;
            var half = Math.floor(s / 2);
            while (true) {
                ctx.fillRect(ix0 - half, iy0 - half, s, s);
                if (ix0 === ix1 && iy0 === iy1) break;
                var e2 = err * 2;
                if (e2 > -dy) { err -= dy; ix0 += sx; }
                if (e2 < dx) { err += dx; iy0 += sy; }
            }
        }

        function drawPixelRing(ctx, cx, cy, rx, ry, color, size) {
            ctx.fillStyle = color;
            var s = size || 1;
            var half = Math.floor(s / 2);
            var steps = Math.max(12, Math.round((rx + ry) * 3.8));
            var prevX = -999, prevY = -999;
            for (var i = 0; i < steps; i++) {
                var a = (i / steps) * 6.283185;
                var px = Math.round(cx + Math.cos(a) * rx);
                var py = Math.round(cy + Math.sin(a) * ry);
                if (px !== prevX || py !== prevY) {
                    ctx.fillRect(px - half, py - half, s, s);
                    prevX = px;
                    prevY = py;
                }
            }
        }

        onPaint: {
            var ctx = getContext("2d");
            ctx.reset();
            ctx.clearRect(0, 0, width, height);

            var t = root.animTime;

            // ── 1. Subtle Pixel-Snapped Lake Reflection Shimmer & Wavelets ───
            for (var w = 0; w < root.wavelets.length; w++) {
                var item = root.wavelets[w];
                var pulse = (Math.sin(t * item.speed + item.phase) + 1.0) * 0.5;
                var wx = Math.round(item.x + Math.sin(t * item.speed * 0.8 + item.phase) * 3.2);
                var wy = Math.round(item.y + Math.cos(t * item.speed + item.phase) * 0.8);
                var wlen = Math.max(4, Math.round(item.len * 0.72));
                var midLen = Math.max(2, Math.round(wlen * 0.55));
                var midX = wx + Math.round((wlen - midLen) * 0.5);

                // Subtle dark trough & cool sky-tint glint (harmonized with 6-layer water)
                ctx.fillStyle = "rgba(18, 42, 56, " + (0.24 + pulse * 0.24).toFixed(2) + ")";
                ctx.fillRect(wx + 1, wy + 1, Math.max(2, wlen - 2), 1);

                ctx.fillStyle = "rgba(138, 194, 206, " + (0.24 + pulse * 0.34).toFixed(2) + ")";
                ctx.fillRect(wx, wy, wlen, 1);

                if (pulse > 0.58) {
                    ctx.fillStyle = "rgba(214, 242, 238, " + ((pulse - 0.42) * 0.85).toFixed(2) + ")";
                    ctx.fillRect(midX, wy - 1, midLen, 1);
                }
            }

            // ── 1b. Whole-Pixel Shimmer Dashes on Pier & Shoreline Reflections ──
            var reflBands = [
                { x: 653, y: 92, len: 24, p: 0.4 }, { x: 686, y: 96, len: 28, p: 1.7 },
                { x: 718, y: 93, len: 22, p: 2.9 }, { x: 364, y: 66, len: 14, p: 1.1 },
                { x: 374, y: 84, len: 18, p: 2.5 }, { x: 792, y: 58, len: 14, p: 3.6 }
            ];
            for (var rb = 0; rb < reflBands.length; rb++) {
                var rbi = reflBands[rb];
                var rShift = Math.round(Math.sin(t * 1.9 + rbi.p) * 1.6);
                ctx.fillStyle = "rgba(22, 46, 54, 0.32)";
                ctx.fillRect(rbi.x + rShift, rbi.y, rbi.len, 1);
            }

            // ── 1c. Ultra-only Rippling Flipped Water Reflections (16–24% opacity) ──
            if (root.ultraActive) {
                // Mid-lake flipped sky & cloud shimmer bands
                ctx.fillStyle = root.isNight ? "rgba(148, 178, 224, 0.16)" : "rgba(210, 236, 248, 0.16)";
                for (var syR = 16; syR < 56; syR += 3) {
                    var sw = 44 + ((syR * 13) % 48);
                    var sxR = Math.round(456 + ((syR * 37) % 120) + Math.sin(t * 1.5 + syR * 0.45) * 4.0);
                    ctx.fillRect(sxR, syR, sw, 1);
                }

                // Pier pilings vertically flipped rippling reflections
                for (var pp = 0; pp < root.pierPosts.length; pp++) {
                    var postX = root.pierPosts[pp];
                    for (var ry = 0; ry < 22; ry += 2) {
                        var shear = Math.round(Math.sin(t * 2.4 + ry * 0.55 + pp * 1.1) * 1.5);
                        ctx.fillStyle = "rgba(42, 28, 18, " + (0.22 - ry * 0.006).toFixed(3) + ")";
                        ctx.fillRect(postX - 2 + shear, 97 + ry, 5, 1);
                    }
                }
                // Warm golden pier lantern column reflection at night
                if (root.isNight) {
                    for (var ly = 0; ly < 36; ly += 2) {
                        var lShear = Math.round(Math.sin(t * 2.6 + ly * 0.42) * 2.0);
                        var lWidth = Math.max(2, 6 - Math.floor(ly / 8));
                        ctx.fillStyle = "rgba(255, 214, 120, " + (0.24 - ly * 0.005).toFixed(3) + ")";
                        ctx.fillRect(661 - Math.floor(lWidth * 0.5) + lShear, 38 + ly, lWidth, 1);
                    }
                }

                // West & East shoreline inverted foliage / cottage silhouettes
                var bankZones = [
                    { x: 378, w: 46, seed: 0.4 },
                    { x: 752, w: 38, seed: 2.3 }
                ];
                for (var bz = 0; bz < bankZones.length; bz++) {
                    var bn = bankZones[bz];
                    for (var by = 0; by < 24; by += 2) {
                        var bShear = Math.round(Math.sin(t * 2.2 + by * 0.5 + bn.seed) * 1.6);
                        var bLen = Math.max(8, bn.w - by);
                        ctx.fillStyle = root.isNight
                            ? ("rgba(18, 28, 48, " + (0.22 - by * 0.005).toFixed(3) + ")")
                            : ("rgba(72, 108, 62, " + (0.20 - by * 0.005).toFixed(3) + ")");
                        ctx.fillRect(bn.x + Math.floor((bn.w - bLen) * 0.5) + bShear, 78 + by, bLen, 1);
                    }
                }

                // South Pond edge inverted bank reflection
                for (var py = 0; py < 16; py += 2) {
                    var pSh = Math.round(Math.sin(t * 2.1 + py * 0.55) * 1.4);
                    ctx.fillStyle = root.isNight ? "rgba(20, 32, 52, 0.18)" : "rgba(74, 112, 68, 0.18)";
                    ctx.fillRect(548 + pSh, 800 + py, Math.max(10, 40 - py * 2), 1);
                }
            }

            // ── 2. Shoreline Lapping Pixel Dashes ───────────────────────────
            for (var s = 0; s < root.shoreGlints.length; s++) {
                var sg = root.shoreGlints[s];
                var spulse = (Math.sin(t * 2.0 + sg.phase) + 1.0) * 0.5;
                var sy = Math.round(sg.y + Math.sin(t * 2.0 + sg.phase) * 0.9);
                var slen = Math.max(3, Math.round(sg.len * (0.65 + 0.35 * spulse)));
                var sdx = Math.round((sg.len - slen) * 0.5);

                ctx.fillStyle = "rgba(186, 228, 224, " + (0.28 + spulse * 0.48).toFixed(2) + ")";
                ctx.fillRect(sg.x + sdx, sy, slen, 1);
            }

            // ── 3. Pier Pilings Gentle Water Ripples ────────────────────────
            for (var p = 0; p < root.pierPosts.length; p++) {
                var px = root.pierPosts[p];
                var ppulse = (Math.sin(t * 2.2 + px * 0.1) + 1.0) * 0.5;
                var pShift = Math.round(Math.sin(t * 2.0 + px * 0.15));
                ctx.fillStyle = "rgba(196, 236, 232, " + (0.28 + ppulse * 0.44).toFixed(2) + ")";
                ctx.fillRect(px - 3 + pShift, 96, 8, 1);
            }

            // ── 3b. Gently Drifting Lake Leaves (3 tiny 2x1 pixel leaves) ───
            var driftLeaves = [
                { bx: 424, by: 36, vx: 3.4, vy: 1.5, col: "#9aa848", p: 0.4 },
                { bx: 558, by: 28, vx: 2.9, vy: 1.4, col: "#c4a64c", p: 2.1 },
                { bx: 742, by: 34, vx: -2.4, vy: 1.3, col: "#789642", p: 4.0 }
            ];
            for (var dl = 0; dl < driftLeaves.length; dl++) {
                var lf = driftLeaves[dl];
                var lfx = Math.round(lf.bx + ((t * lf.vx) % 52) + Math.sin(t * 1.2 + lf.p) * 2.5);
                var lfy = Math.round(lf.by + ((t * lf.vy) % 44));
                ctx.fillStyle = "rgba(18, 36, 46, 0.55)";
                ctx.fillRect(lfx, lfy + 1, 2, 1);
                ctx.fillStyle = lf.col;
                ctx.fillRect(lfx, lfy, 2, 1);
            }

            // ── 4. Gunnar's Floating Pixel-Art Fishing Bobber ──────────────
            var bobY = Math.round(35.0 + Math.sin(t * 2.6) * 1.2);
            var bobR = 3.0 + (Math.sin(t * 2.6) + 1.0) * 1.4;
            drawPixelRing(ctx, 686, bobY + 2, bobR, bobR * 0.48, "rgba(194, 236, 236, 0.56)");
            // Contact shadow under cork
            ctx.fillStyle = "rgba(14, 34, 48, 0.52)";
            ctx.fillRect(684, bobY + 2, 4, 1);
            // Dark pixel outline
            ctx.fillStyle = "#261816";
            ctx.fillRect(685, bobY - 3, 2, 1);
            ctx.fillRect(684, bobY - 2, 4, 4);
            ctx.fillRect(685, bobY + 2, 2, 1);
            // White float top & stem
            ctx.fillStyle = "#f5f5fa";
            ctx.fillRect(685, bobY - 2, 2, 2);
            ctx.fillRect(685, bobY - 3, 1, 1);
            // Red cork bottom + specular highlight
            ctx.fillStyle = "#e03a34";
            ctx.fillRect(685, bobY, 2, 2);
            ctx.fillStyle = "#ff8c7a";
            ctx.fillRect(685, bobY, 1, 1);

            // ── 5. Expanding Pixel-Stepped Water Drop & Fish Rings ──────────
            for (var r = 0; r < root.fishRipples.length; r++) {
                var rip = root.fishRipples[r];
                drawPixelRing(ctx, rip.x, rip.y, rip.r, rip.r * 0.5, "rgba(196, 236, 238, " + rip.alpha.toFixed(2) + ")");
                if (rip.r > 3.5) {
                    drawPixelRing(ctx, rip.x, rip.y, rip.r * 0.55, rip.r * 0.28, "rgba(140, 206, 220, " + (rip.alpha * 0.65).toFixed(2) + ")");
                }
            }

            // ── 6. Fountain Water Droplets & Spray (centered on Fountain at 248, 204) ──
            var fx1 = Math.round(248 + Math.sin(t * 5.0) * 2.5);
            var fy1 = Math.round(191 + Math.cos(t * 4.0) * 2.0);
            var fx2 = Math.round(248 - Math.cos(t * 4.5) * 2.5);
            var fy2 = Math.round(192 + Math.sin(t * 5.5) * 2.0);

            ctx.fillStyle = "rgba(209, 242, 255, 0.85)";
            ctx.fillRect(fx1, fy1, 2, 2);
            ctx.fillRect(fx2, fy2, 2, 2);
            ctx.fillStyle = "rgba(168, 228, 255, 0.60)";
            ctx.fillRect(246, 193, 4, 3);

            // ── 7. Micro Animations: Hearth/Forge Embers & Sparks ──────────
            // Blacksmith indoor & outdoor blast forge coals, pumping double bellows, quenching steam & craft sparks
            var fgGlow = 0.55 + 0.35 * (Math.sin(t * 5.2) + 1.0) * 0.5;
            ctx.fillStyle = "rgba(255, 130, 38, " + fgGlow.toFixed(2) + ")";
            ctx.fillRect(315, 364, 3, 2);
            // Outdoor Blast Forge roaring coal flare (303, 306) & pumping double bellows (316..324, 304..310)
            var bellowsPump = Math.round(Math.sin(t * 4.5) * 1.5);
            ctx.fillStyle = "rgba(255, 224, 98, " + (0.65 + 0.30 * Math.abs(Math.sin(t * 4.5))).toFixed(2) + ")";
            ctx.fillRect(303, 305, 4, 3);
            ctx.fillStyle = "#c88e58";
            ctx.fillRect(317, 304 + Math.max(0, bellowsPump), 6, 4 - Math.abs(bellowsPump));
            // Outdoor Quenching Barrel rising steam wisp (354, 306)
            if (!root.isNight) {
                var qSteamY = Math.round(306 - ((t * 6.0) % 7.0));
                ctx.fillStyle = "rgba(235, 245, 255, 0.55)";
                ctx.fillRect(353 + Math.round(Math.sin(t * 3.0)), qSteamY, 2, 2);
            }
            for (var fsi = 0; fsi < root.forgeSparks.length; fsi++) {
                var fs = root.forgeSparks[fsi];
                ctx.fillStyle = fs.col || "#ffd75f";
                ctx.fillRect(Math.round(fs.x), Math.round(fs.y), 2, 1);
            }

            // Bakery oven (358, 480), Tavern hearth (147, 40), Town Hall hearth (955, 356), Apiary (1059, 164), Farmhouse (899, 596), Potter kiln (1336, 544 & 1418, 558), Shepherd (159, 726)
            var ovGlow = 0.45 + 0.35 * (Math.sin(t * 4.4) + 1.0) * 0.5;
            ctx.fillStyle = "rgba(255, 148, 48, " + ovGlow.toFixed(2) + ")";
            ctx.fillRect(357, 480, 2, 1);
            ctx.fillRect(146, 40, 2, 1);
            ctx.fillRect(954, 356, 2, 1);
            ctx.fillRect(1058, 164, 2, 1);
            ctx.fillRect(898, 596, 2, 1);
            ctx.fillRect(1335, 544, 2, 1);
            ctx.fillRect(158, 726, 2, 1);
            ctx.fillRect(1018, 726, 2, 1);

            // ── Visible Working Structure Animations (Kiln, Potter's Wheel, Dye Vats, Cauldron, Bread Rack, Cider Press, Millstone, Stage Notes, Shrine Bell) ──
            // 1. Potter Rowan's Beehive Dome Brick Kiln Firebox (1416..1420, 556..562) & Spinning Kick-Wheel (1402, 578)
            var kilnPulse = (Math.sin(t * 6.5) + 1.0) * 0.5;
            ctx.fillStyle = "rgba(255, 142, 38, " + (0.70 + kilnPulse * 0.28).toFixed(2) + ")";
            ctx.fillRect(1416, 557, 4, 4);
            ctx.fillStyle = "rgba(255, 238, 124, 0.95)";
            ctx.fillRect(1417, 558 - (kilnPulse > 0.5 ? 1 : 0), 2, 2);
            // Spinning Potter's Kick-Wheel head & rotating wet clay glint
            var wheelPhase = Math.floor(t * 8.0) % 4;
            ctx.fillStyle = "#d8dce6";
            ctx.fillRect(1399 + wheelPhase, 579, 2, 1);
            ctx.fillStyle = "#f6c298";
            ctx.fillRect(1401 + (wheelPhase % 2), 575, 1, 3);

            // 2. Weaver Freya's Bubbling Indigo (905, 403) & Crimson (919, 403) Dye Vats + Swaying Tapestry
            if (!root.isNight) {
                var bIndX = 903 + (Math.floor(t * 4.0) % 5);
                var bCrimX = 917 + (Math.floor(t * 4.0 + 2) % 5);
                ctx.fillStyle = "#98c2ff";
                ctx.fillRect(bIndX, 402, 2, 1);
                ctx.fillStyle = "#ff9eb0";
                ctx.fillRect(bCrimX, 402, 2, 1);
                // Rising dye steam wisps
                var dyeSteamY = Math.round(399 - ((t * 5.0) % 5.0));
                ctx.fillStyle = "rgba(180, 208, 255, 0.50)";
                ctx.fillRect(905, dyeSteamY, 1, 2);
                ctx.fillStyle = "rgba(255, 188, 202, 0.50)";
                ctx.fillRect(919, dyeSteamY, 1, 2);

                // 3. Baker Astrid's Outdoor Bread Cooling Rack warm rising steam (440..454, 524..538)
                var brSteamY = Math.round(524 - ((t * 4.5) % 6.0));
                ctx.fillStyle = "rgba(255, 248, 232, 0.55)";
                ctx.fillRect(441 + Math.round(Math.sin(t * 3.0)), brSteamY, 1, 2);
                ctx.fillRect(448 - Math.round(Math.cos(t * 3.0)), brSteamY + 6, 1, 2);

                // 4. Herbalist Arnheid's Simmering Cauldron emerald-gold bubbles & vapor (106, 170)
                var caulY = Math.round(166 - ((t * 5.2) % 6.0));
                ctx.fillStyle = "#b8f898";
                ctx.fillRect(104 + (Math.floor(t * 5.0) % 4), 169, 2, 1);
                ctx.fillStyle = "rgba(184, 248, 168, 0.65)";
                ctx.fillRect(105 + Math.round(Math.sin(t * 4.0)), caulY, 2, 2);

                // 5. Orchardist Maren's Cider Press dripping golden apple juice (1056, 574..580)
                var dropY = 574 + Math.floor((t * 7.0) % 5.0);
                ctx.fillStyle = "#ffd24c";
                ctx.fillRect(1056, dropY, 1, 2);
                ctx.fillStyle = "rgba(255, 232, 132, 0.80)";
                ctx.fillRect(1054 + (Math.floor(t * 3.0) % 4), 579, 2, 1);

                // 6. Miller Oskar's Revolving Outdoor Millstone & Falling Golden Grain Stream (1099, 742..749)
                var millAng = t * 3.5;
                var mgx = Math.round(1099 + Math.cos(millAng) * 4.0);
                var mgy = Math.round(747 + Math.sin(millAng) * 2.5);
                ctx.fillStyle = "#5c544e";
                ctx.fillRect(mgx, mgy, 2, 1);
                // Golden grain trickling down chute into millstone eye
                ctx.fillStyle = "#f8ce58";
                ctx.fillRect(1101, 740 + (Math.floor(t * 8.0) % 5), 1, 2);

                // 7. Bard Soren's Amphitheater Stage floating pixel-art eighth notes (714..728, 576..592)
                var noteY1 = Math.round(588 - ((t * 5.5) % 12.0));
                var noteX1 = Math.round(714 + Math.sin(t * 2.5) * 3.0);
                var noteY2 = Math.round(588 - (((t * 5.5) + 6.0) % 12.0));
                var noteX2 = Math.round(726 + Math.cos(t * 2.5) * 3.0);
                // Note 1 (warm gold)
                ctx.fillStyle = "#3a2214";
                ctx.fillRect(noteX1 - 1, noteY1, 4, 3);
                ctx.fillStyle = "#ffe060";
                ctx.fillRect(noteX1, noteY1, 3, 2);
                ctx.fillRect(noteX1 + 2, noteY1 - 4, 1, 5);
                ctx.fillRect(noteX1 + 3, noteY1 - 4, 1, 1);
                ctx.fillRect(noteX1 + 3, noteY1 - 3, 2, 1);
                ctx.fillStyle = "#fff8c4";
                ctx.fillRect(noteX1, noteY1, 1, 1);
                // Note 2 (rose)
                ctx.fillStyle = "#3a1e28";
                ctx.fillRect(noteX2 - 1, noteY2, 4, 3);
                ctx.fillStyle = "#ffa8c4";
                ctx.fillRect(noteX2, noteY2, 3, 2);
                ctx.fillRect(noteX2 + 2, noteY2 - 4, 1, 5);
                ctx.fillRect(noteX2 + 3, noteY2 - 4, 1, 1);
                ctx.fillRect(noteX2 + 3, noteY2 - 3, 2, 1);
                ctx.fillStyle = "#ffe4ee";
                ctx.fillRect(noteX2, noteY2, 1, 1);
            }

            // 7b. Evening Amphitheater Concert Pixel-Art Eighth Notes (when isNight is active)
            if (root.isNight) {
                var eNoteY1 = Math.round(588 - ((t * 4.5) % 12.0));
                var eNoteX1 = Math.round(714 + Math.sin(t * 2.2) * 3.0);
                var eNoteY2 = Math.round(588 - (((t * 4.5) + 6.0) % 12.0));
                var eNoteX2 = Math.round(726 + Math.cos(t * 2.2) * 3.0);
                ctx.fillStyle = "#2c1a10";
                ctx.fillRect(eNoteX1 - 1, eNoteY1, 4, 3);
                ctx.fillStyle = "#ffea80";
                ctx.fillRect(eNoteX1, eNoteY1, 3, 2);
                ctx.fillRect(eNoteX1 + 2, eNoteY1 - 4, 1, 5);
                ctx.fillRect(eNoteX1 + 3, eNoteY1 - 4, 1, 1);
                ctx.fillRect(eNoteX1 + 3, eNoteY1 - 3, 2, 1);
                ctx.fillStyle = "#fffad0";
                ctx.fillRect(eNoteX1, eNoteY1, 1, 1);

                ctx.fillStyle = "#2c1620";
                ctx.fillRect(eNoteX2 - 1, eNoteY2, 4, 3);
                ctx.fillStyle = "#ffb8d4";
                ctx.fillRect(eNoteX2, eNoteY2, 3, 2);
                ctx.fillRect(eNoteX2 + 2, eNoteY2 - 4, 1, 5);
                ctx.fillRect(eNoteX2 + 3, eNoteY2 - 4, 1, 1);
                ctx.fillRect(eNoteX2 + 3, eNoteY2 - 3, 2, 1);
                ctx.fillStyle = "#ffeaf2";
                ctx.fillRect(eNoteX2, eNoteY2, 1, 1);
            }

            // 7c. Crisp Pixel-Art 3/4-View Creek Overshot Waterwheel (518, 566) — integer fillRect only
            var wwX = 518;
            var wwY = 566;
            var wwR = 12;
            var depthDX = -4;
            var depthDY = -2;
            var wwAng = root.waterwheelAngle;

            // 1. Far wheel rim & far spokes (stepped pixel ring + Bresenham lines)
            drawPixelRing(ctx, wwX + depthDX, wwY + depthDY, wwR, wwR, "#3a2012", 2);
            for (var fpIdx = 0; fpIdx < 8; fpIdx++) {
                var fpAng = wwAng + fpIdx * (Math.PI * 0.25);
                drawPixelLine(ctx,
                    wwX + depthDX, wwY + depthDY,
                    wwX + depthDX + Math.cos(fpAng) * wwR,
                    wwY + depthDY + Math.sin(fpAng) * wwR,
                    1, "#54301c");
            }

            // 2. Stepped Wooden Paddle Buckets spanning Far Rim -> Near Rim + Cascading Water Flecks
            for (var bIdx_w = 0; bIdx_w < 8; bIdx_w++) {
                var bAng = wwAng + bIdx_w * (Math.PI * 0.25);
                var cB = Math.cos(bAng);
                var sB = Math.sin(bAng);
                var nx_w = Math.round(wwX + cB * wwR);
                var ny_w = Math.round(wwY + sB * wwR);
                var fx_w = nx_w + depthDX;
                var fy_w = ny_w + depthDY;
                // Dark pixel edge + sunlit/shaded timber paddle plank
                drawPixelLine(ctx, fx_w, fy_w + 1, nx_w, ny_w + 1, 2, "#2e180e");
                drawPixelLine(ctx, fx_w, fy_w, nx_w, ny_w, 2, (sB < 0) ? "#dca062" : "#8c542e");
                // Descending overshot buckets brim with crisp water & splash flecks
                if (cB > -0.1) {
                    ctx.fillStyle = "rgba(154, 226, 250, 0.92)";
                    ctx.fillRect(nx_w - 2, ny_w - 1, 3, 2);
                    ctx.fillStyle = "rgba(236, 252, 255, 0.95)";
                    ctx.fillRect(nx_w - 1, ny_w + 1, 2, 2);
                    ctx.fillRect(nx_w + 1, ny_w + 2 + (bIdx_w % 2), 1, 1);
                }
            }

            // 3. Elevated Sluice Flume Waterfall pouring onto the top crown (520..528, 550..556)
            var crestPulse = Math.floor(t * 12.0) % 3;
            ctx.fillStyle = "rgba(138, 218, 248, 0.90)";
            ctx.fillRect(520, 550, 6, 4);
            ctx.fillStyle = "rgba(235, 252, 255, 0.96)";
            ctx.fillRect(521 + crestPulse, 551, 3, 5);
            ctx.fillRect(522 + ((crestPulse + 1) % 3), 554, 1, 2);

            // 4. Near wheel oak rim & 8 rotating near spokes (integer pixel ring + Bresenham)
            for (var npIdx = 0; npIdx < 8; npIdx++) {
                var npAng = wwAng + npIdx * (Math.PI * 0.25);
                drawPixelLine(ctx,
                    wwX, wwY,
                    wwX + Math.cos(npAng) * (wwR - 1),
                    wwY + Math.sin(npAng) * (wwR - 1),
                    1, "#9e6236");
            }
            drawPixelRing(ctx, wwX, wwY, wwR, wwR, "#2e180e", 3);
            drawPixelRing(ctx, wwX, wwY, wwR, wwR, "#c8864b", 1);
            // Iron-banded oak axle hub & brass journal cap
            ctx.fillStyle = "#2e180e";
            ctx.fillRect(wwX - 3, wwY - 3, 6, 6);
            ctx.fillStyle = "#6c7486";
            ctx.fillRect(wwX - 2, wwY - 2, 4, 4);
            ctx.fillStyle = "#9aa6b8";
            ctx.fillRect(wwX - 2, wwY - 2, 2, 1);
            ctx.fillStyle = "#f2c874";
            ctx.fillRect(wwX - 1, wwY - 1, 2, 2);

            // 5. Churning tailrace whitewater foam & pixel splash flecks at wheel base
            var foamOff = Math.floor(t * 10.0) % 5;
            ctx.fillStyle = "rgba(235, 252, 255, 0.92)";
            ctx.fillRect(wwX - 5 + foamOff, wwY + 12, 6, 2);
            ctx.fillRect(wwX + 1 - foamOff, wwY + 14, 5, 1);
            ctx.fillStyle = "rgba(154, 224, 248, 0.84)";
            ctx.fillRect(wwX - 2, wwY + 11 + (foamOff % 2), 4, 2);
            ctx.fillRect(wwX + 4, wwY + 10 + ((foamOff + 1) % 2), 2, 2);
            ctx.fillStyle = "#ffffff";
            ctx.fillRect(wwX - 6 + (foamOff % 3), wwY + 10, 1, 1);
            ctx.fillRect(wwX + 6 - (foamOff % 2), wwY + 11, 1, 1);

            // 7d. Crisp Pixel-Art Jumping Silver Trout Arcs in the Lake & South Pond
            for (var jfi = 0; jfi < root.jumpingFish.length; jfi++) {
                var jfItem = root.jumpingFish[jfi];
                var pArc = jfItem.progress;
                var d = jfItem.dir;
                var fx_j = Math.round(jfItem.startX + d * pArc * 10.0);
                var fy_j = Math.round(jfItem.startY - Math.sin(pArc * Math.PI) * 9.0);
                // Dark pixel outline / dorsal shadow
                ctx.fillStyle = "#1c384e";
                ctx.fillRect(fx_j, fy_j - 1, 3, 1);
                ctx.fillRect(fx_j - d, fy_j, 1, 1);
                // Silver-blue trout body + highlight belly
                ctx.fillStyle = "#4d8db8";
                ctx.fillRect(fx_j, fy_j, 3, 2);
                ctx.fillStyle = "#d8f0ff";
                ctx.fillRect(fx_j, fy_j + 1, 3, 1);
                // Eye & forked pixel tail
                ctx.fillStyle = "#1a2838";
                ctx.fillRect(fx_j + (d > 0 ? 2 : 0), fy_j, 1, 1);
                ctx.fillStyle = "#6cb2dc";
                ctx.fillRect(fx_j - d * 1, fy_j, 1, 2);
                ctx.fillRect(fx_j - d * 2, fy_j - 1, 1, 1);
                ctx.fillRect(fx_j - d * 2, fy_j + 2, 1, 1);
                // Splash droplets
                ctx.fillStyle = "rgba(240, 252, 255, 0.92)";
                ctx.fillRect(fx_j + d * 3, fy_j - 1, 1, 1);
                ctx.fillRect(fx_j - d * 1, fy_j + 3, 1, 1);
            }

            // 7e. Crisp Pixel-Art Archery Arrows (integer fillRect shaft, fletching & steel tip)
            for (var saIdx = 0; saIdx < root.stuckArrows.length; saIdx++) {
                var sa = root.stuckArrows[saIdx];
                var sax = Math.round(sa.x), say = Math.round(sa.y);
                drawPixelLine(ctx, sax - 5, say + 1, sax, say, 1, "#3a2414");
                drawPixelLine(ctx, sax - 5, say, sax, say - 1, 1, "#d8b46c");
                ctx.fillStyle = "#e23e36";
                ctx.fillRect(sax - 6, say, 2, 1);
                ctx.fillStyle = "#f4ece0";
                ctx.fillRect(sax - 6, say + 1, 2, 1);
            }
            for (var faIdx = 0; faIdx < root.flyingArrows.length; faIdx++) {
                var fa = root.flyingArrows[faIdx];
                var pA = fa.progress;
                var ax_f = Math.round(fa.startX + (fa.targetX - fa.startX) * pA);
                var ay_f = Math.round(fa.startY + (fa.targetY - fa.startY) * pA - Math.sin(pA * Math.PI) * 5.0);
                // Subtle shadow underneath shaft
                ctx.fillStyle = "rgba(28, 20, 14, 0.35)";
                ctx.fillRect(ax_f - 6, ay_f + 4, 7, 1);
                // Shaft outline + wooden shaft
                ctx.fillStyle = "#3a2414";
                ctx.fillRect(ax_f - 6, ay_f - 1, 9, 3);
                ctx.fillStyle = "#f2d892";
                ctx.fillRect(ax_f - 6, ay_f, 8, 1);
                // Red & white fletching feathers
                ctx.fillStyle = "#e8423a";
                ctx.fillRect(ax_f - 7, ay_f - 1, 2, 1);
                ctx.fillStyle = "#f8f4ec";
                ctx.fillRect(ax_f - 7, ay_f + 1, 2, 1);
                // Steel broadhead tip
                ctx.fillStyle = "#c8dce8";
                ctx.fillRect(ax_f + 2, ay_f, 2, 1);
            }

            // 7f. Real Multi-Step Production Chains (outlined, highlighted & grounded with contact shadows)
            // 1) Sigurd's Boatwright Shipyard Skiff Hull Progression (868..902, 168..184)
            var skStage = root.skiffBuildStage;
            if (skStage >= 1) {
                // Ground contact shadow
                ctx.fillStyle = "rgba(26, 20, 16, 0.34)";
                ctx.fillRect(871, 178, 24, 2);
                // Stepped dark hull outline
                ctx.fillStyle = "#2c1a12";
                ctx.fillRect(870, 173, 26, 6);
                ctx.fillRect(871, 179, 24, 1);
                // Lower clinker strakes & keel shadow
                ctx.fillStyle = "#8a5228";
                ctx.fillRect(871, 176, 24, 2);
                ctx.fillStyle = "#b8763e";
                ctx.fillRect(871, 174, 24, 2);
                ctx.fillStyle = "#e2a462";
                ctx.fillRect(872, 173, 22, 1);
                // Oak rib marks
                ctx.fillStyle = "#5c341a";
                ctx.fillRect(875, 174, 1, 4);
                ctx.fillRect(882, 174, 1, 4);
                ctx.fillRect(889, 174, 1, 4);
            }
            if (skStage >= 2) {
                // Full clinker-built upper strakes with stepped bow/stern outline
                ctx.fillStyle = "#2c1a12";
                ctx.fillRect(868, 169, 30, 6);
                ctx.fillRect(867, 170, 1, 4);
                ctx.fillRect(898, 170, 1, 4);
                // Inner hull shadow & planking
                ctx.fillStyle = "#965d30";
                ctx.fillRect(869, 172, 28, 2);
                ctx.fillStyle = "#c8864b";
                ctx.fillRect(869, 170, 28, 2);
                // Highlighted gunwale
                ctx.fillStyle = "#f0be7a";
                ctx.fillRect(869, 170, 28, 1);
                // Wooden thwarts (benches)
                ctx.fillStyle = "#5e361c";
                ctx.fillRect(876, 171, 2, 3);
                ctx.fillRect(883, 171, 2, 3);
                ctx.fillRect(890, 171, 2, 3);
                ctx.fillStyle = "#d99e60";
                ctx.fillRect(876, 171, 2, 1);
                ctx.fillRect(883, 171, 2, 1);
                ctx.fillRect(890, 171, 2, 1);
            }
            if (skStage >= 3) {
                // Tarred waterproof bottom hull trim, brass oarlocks & finished oak oars
                ctx.fillStyle = "#241610";
                ctx.fillRect(870, 177, 26, 2);
                ctx.fillStyle = "#483024";
                ctx.fillRect(871, 177, 24, 1);
                ctx.fillStyle = "#f2c858";
                ctx.fillRect(880, 169, 2, 1);
                ctx.fillRect(886, 169, 2, 1);
                ctx.fillStyle = "#4a2c16";
                ctx.fillRect(873, 168, 20, 1);
                ctx.fillStyle = "#f6d492";
                ctx.fillRect(874, 169, 18, 1);
                // Oar blades
                ctx.fillStyle = "#d9a458";
                ctx.fillRect(872, 168, 2, 2);
                ctx.fillRect(892, 168, 2, 2);
            }

            // 2) Oskar's Monumental Windmill Flour Sack Stack (1088..1110, 753..761)
            for (var flIdx = 0; flIdx < Math.min(5, root.flourSackCount); flIdx++) {
                var flx = 1088 + (flIdx % 3) * 6 + (flIdx >= 3 ? 3 : 0);
                var fly = (flIdx < 3) ? 757 : 753;
                // Contact shadow under bottom-row sacks
                if (flIdx < 3) {
                    ctx.fillStyle = "rgba(24, 18, 14, 0.38)";
                    ctx.fillRect(flx - 1, fly + 5, 6, 1);
                }
                // Stepped pixel outline (tucked bag corners)
                ctx.fillStyle = "#2c1a14";
                ctx.fillRect(flx, fly - 2, 4, 1);
                ctx.fillRect(flx - 1, fly, 6, 4);
                ctx.fillRect(flx, fly - 1, 4, 6);
                // Burlap bag body, shaded bottom, highlight shoulder & twine tie
                ctx.fillStyle = "#c4b082";
                ctx.fillRect(flx, fly, 4, 4);
                ctx.fillStyle = "#ece0be";
                ctx.fillRect(flx, fly, 4, 3);
                ctx.fillStyle = "#fff8e4";
                ctx.fillRect(flx, fly, 2, 2);
                ctx.fillStyle = "#926236";
                ctx.fillRect(flx + 1, fly - 1, 2, 1);
                ctx.fillStyle = "#e6d2a4";
                ctx.fillRect(flx + 1, fly - 2, 2, 1);
            }

            // 3) Astrid's Outdoor Bakery Cooling Rack Warm Sourdough Loaves (437..451, 526..539)
            for (var brIdx = 0; brIdx < Math.min(6, root.bakeryLoafCount); brIdx++) {
                var brx = 438 + (brIdx % 3) * 5;
                var bry = 526 + Math.floor(brIdx / 3) * 7;
                // Contact shadow under loaf
                ctx.fillStyle = "rgba(30, 18, 12, 0.36)";
                ctx.fillRect(brx, bry + 3, 4, 1);
                // Dark stepped outline
                ctx.fillStyle = "#341d12";
                ctx.fillRect(brx - 1, bry, 6, 3);
                ctx.fillRect(brx, bry - 1, 4, 4);
                // Crust base, golden dome, highlight & slash score
                ctx.fillStyle = "#8a4822";
                ctx.fillRect(brx, bry, 4, 3);
                ctx.fillStyle = "#e69c46";
                ctx.fillRect(brx, bry, 3, 2);
                ctx.fillStyle = "#ffd684";
                ctx.fillRect(brx + 1, bry, 2, 1);
                ctx.fillStyle = "#b8682c";
                ctx.fillRect(brx + 1, bry + 1, 1, 1);
            }

            // 4) Hakon's Outdoor Forge Anvil Rack Glowing Forged Ingots & Bars (344..360, 309)
            for (var fgIdx = 0; fgIdx < Math.min(5, root.forgeIngotCount); fgIdx++) {
                var igx = 345 + fgIdx * 3;
                // Contact shadow
                ctx.fillStyle = "rgba(18, 14, 14, 0.42)";
                ctx.fillRect(igx - 1, 312, 4, 1);
                // Dark pixel outline
                ctx.fillStyle = "#201616";
                ctx.fillRect(igx - 1, 308, 4, 5);
                if (fgIdx === 0) {
                    // Freshly glowing red-hot bar
                    ctx.fillStyle = "#d94e1a";
                    ctx.fillRect(igx, 309, 2, 3);
                    ctx.fillStyle = "#ff9c38";
                    ctx.fillRect(igx, 309, 2, 2);
                    ctx.fillStyle = "#ffe880";
                    ctx.fillRect(igx, 309, 1, 1);
                } else {
                    // Cooled beveled steel ingot
                    ctx.fillStyle = "#5a6478";
                    ctx.fillRect(igx, 309, 2, 3);
                    ctx.fillStyle = "#9aa4b8";
                    ctx.fillRect(igx, 309, 2, 2);
                    ctx.fillStyle = "#d6e0f0";
                    ctx.fillRect(igx, 309, 1, 1);
                }
            }

            // 7g. Dynamic Weather Ground States (Rain Puddles, Wet Cobblestone Sheens, Lake/Creek Mist & Wind-Bent Wheat)
            // Subtle wind-bent wheat wave ripples across Thorfinn's East Wheat Field (598..724, 268..410)
            var windSpeed = root.isRaining ? 4.2 : (1.8 * root.windBoost);
            ctx.fillStyle = root.isRaining ? "rgba(255, 224, 118, 0.42)" : "rgba(255, 238, 148, 0.35)";
            for (var wy_w = 274; wy_w <= 404; wy_w += 22) {
                var waveX = 602 + Math.round(((t * windSpeed * 12.0 + wy_w * 1.7) % 106));
                ctx.fillRect(waveX, wy_w, 12, 1);
                ctx.fillRect(waveX + 3, wy_w + 1, 8, 1);
            }
            if (root.isRaining) {
                // Irregular stepped pixel-dithered rain puddles with sky/lantern glints
                var puddles = [
                    { x: 186, y: 196, w: 12, h: 4, lit: true },
                    { x: 256, y: 214, w: 14, h: 4, lit: true },
                    { x: 224, y: 238, w: 10, h: 4, lit: false },
                    { x: 432, y: 220, w: 14, h: 4, lit: false },
                    { x: 642, y: 221, w: 12, h: 4, lit: false },
                    { x: 368, y: 441, w: 14, h: 4, lit: true },
                    { x: 912, y: 441, w: 12, h: 4, lit: true },
                    { x: 696, y: 659, w: 14, h: 4, lit: true },
                    // East District avenues
                    { x: 1060, y: 222, w: 14, h: 4, lit: false },
                    { x: 1280, y: 222, w: 12, h: 4, lit: false },
                    { x: 1150, y: 441, w: 14, h: 4, lit: false },
                    { x: 1360, y: 386, w: 12, h: 4, lit: true },
                    // South Village avenues
                    { x: 272,  y: 659, w: 14, h: 4, lit: true },
                    { x: 480,  y: 659, w: 12, h: 4, lit: true },
                    { x: 960,  y: 659, w: 14, h: 4, lit: true },
                    { x: 1220, y: 659, w: 12, h: 4, lit: true },
                    { x: 720,  y: 784, w: 14, h: 4, lit: true },
                    { x: 1080, y: 784, w: 12, h: 4, lit: false }
                ];
                for (var pi = 0; pi < puddles.length; pi++) {
                    var pud = puddles[pi];
                    var shift = (pi % 2 === 0) ? 1 : -1;
                    // Darker wet rim step
                    ctx.fillStyle = "rgba(28, 46, 68, 0.34)";
                    ctx.fillRect(pud.x + 2, pud.y, pud.w - 4, 1);
                    ctx.fillRect(pud.x + 1, pud.y + 3, pud.w - 3, 1);
                    // Main irregular puddle body
                    ctx.fillStyle = "rgba(42, 68, 96, 0.38)";
                    ctx.fillRect(pud.x, pud.y + 1, pud.w - 1, 2);
                    ctx.fillRect(pud.x + 2 + (shift > 0 ? 1 : 0), pud.y + 2, pud.w - 3, 1);
                    // Crisp sky-blue pixel-dithered glint dashes
                    ctx.fillStyle = "rgba(182, 224, 248, 0.44)";
                    ctx.fillRect(pud.x + 2, pud.y + 1, 3, 1);
                    ctx.fillRect(pud.x + pud.w - 5, pud.y + 2, 2, 1);
                    // Warm amber lantern glint at night near lit avenues
                    if (root.isNight && pud.lit) {
                        var lGlow = 0.28 + 0.16 * Math.sin(t * 3.0 + pi);
                        ctx.fillStyle = "rgba(255, 204, 112, " + lGlow.toFixed(2) + ")";
                        ctx.fillRect(pud.x + Math.floor(pud.w * 0.5) - 1, pud.y + 1, 2, 1);
                    }
                }
                // Drifting stepped translucent silver mist wisps rising over the Lake, Creek & South Pond
                for (var ms = 0; ms < 5; ms++) {
                    var mx_m = Math.round(390 + ((ms * 92 + t * 8.0) % 380));
                    var my_m = 42 + (ms % 3) * 26;
                    ctx.fillStyle = "rgba(224, 240, 252, 0.16)";
                    ctx.fillRect(mx_m, my_m, 34, 3);
                    ctx.fillRect(mx_m + 5, my_m - 2, 22, 2);
                    ctx.fillRect(mx_m + 8, my_m + 3, 18, 1);
                }
                var smx = Math.round(544 + Math.sin(t * 0.9) * 8);
                ctx.fillStyle = "rgba(224, 240, 252, 0.18)";
                ctx.fillRect(smx, 804, 28, 3);
                ctx.fillRect(smx + 5, 802, 18, 2);
            }

            // 8. Carved Stone Shrine Swinging Bronze Bell Glint, Votive Flame & Pixel Soundwave Rings (800, 670)
            var bellSwing = Math.round(Math.sin(t * (root.bellRings.length > 0 ? 11.0 : 2.4)) * (root.bellRings.length > 0 ? 2.0 : 1.0));
            ctx.fillStyle = "#ffe88a";
            ctx.fillRect(800 + bellSwing, 668, 2, 3);
            ctx.fillStyle = "rgba(255, 212, 84, 0.90)";
            ctx.fillRect(800, 674, 1, 1);
            for (var bri = 0; bri < root.bellRings.length; bri++) {
                var bring = root.bellRings[bri];
                drawPixelRing(ctx, bring.x, bring.y, bring.r, bring.r, "rgba(255, 224, 108, " + bring.alpha.toFixed(2) + ")");
            }

            // 8b. Live Pixel-Stepped Raindrop Splash Ripples on Lake, South Pond & Flagstone Plaza
            for (var rni = 0; rni < root.rainRipples.length; rni++) {
                var rrip = root.rainRipples[rni];
                drawPixelRing(ctx, rrip.x, rrip.y, rrip.r, rrip.r * 0.65, "rgba(204, 236, 255, " + rrip.alpha.toFixed(2) + ")");
            }

            // Connected River & South Pond Shimmer Glints
            var spGlow = 0.35 + 0.45 * (Math.sin(t * 2.1) + 1.0) * 0.5;
            ctx.fillStyle = "rgba(219, 247, 255, " + spGlow.toFixed(2) + ")";
            ctx.fillRect(495, 165 + Math.round(Math.sin(t * 1.5) * 3), 4, 1);
            ctx.fillRect(494, 310 + Math.round(Math.cos(t * 1.3) * 3), 4, 1);
            ctx.fillRect(558 + Math.round(Math.sin(t * 1.4) * 2), 806, 8, 1);
            ctx.fillRect(564 - Math.round(Math.cos(t * 1.6) * 2), 813, 7, 1);

            // Monumental 3-Story Rotating Pixel-Art Windmill Sails at (1136, 678) (integer fillRect only)
            var wmX = 1136;
            var wmY = 678;
            var baseAng = root.windmillAngle;
            for (var bIdx = 0; bIdx < 4; bIdx++) {
                var ang = baseAng + bIdx * (Math.PI * 0.5);
                var cosA = Math.cos(ang);
                var sinA = Math.sin(ang);
                var perpX = -sinA;
                var perpY = cosA;
                // Cream canvas sail vane rendered with crisp integer-snapped pixel rects
                for (var rStep = 11; rStep <= 47; rStep++) {
                    var sxBase = wmX + cosA * rStep;
                    var syBase = wmY + sinA * rStep;
                    var isCrossBar = (rStep === 17 || rStep === 26 || rStep === 35 || rStep === 44 || rStep === 47 || rStep === 11);
                    for (var wStep = 2; wStep <= 9; wStep++) {
                        var pxS = Math.round(sxBase + perpX * wStep);
                        var pyS = Math.round(syBase + perpY * wStep);
                        if (wStep === 9 || isCrossBar) {
                            ctx.fillStyle = (wStep === 9) ? "#5c3e26" : "#8a5834";
                        } else if (wStep === 8) {
                            ctx.fillStyle = "#e0caa0";
                        } else {
                            ctx.fillStyle = "rgba(246, 238, 214, 0.96)";
                        }
                        ctx.fillRect(pxS, pyS, 1, 1);
                    }
                }
                // Heavy oak main stock spar (pixel-snapped dark outline + lit timber)
                var tipX = wmX + cosA * 48;
                var tipY = wmY + sinA * 48;
                drawPixelLine(ctx, wmX, wmY, tipX, tipY, 3, "#361e12");
                drawPixelLine(ctx, wmX, wmY, tipX, tipY, 1, "#8c5a36");
            }
            // Crisp iron-banded windmill hub & brass cap
            ctx.fillStyle = "#26160e";
            ctx.fillRect(wmX - 4, wmY - 4, 8, 8);
            ctx.fillStyle = "#4e301e";
            ctx.fillRect(wmX - 3, wmY - 3, 6, 6);
            ctx.fillStyle = "#d6a456";
            ctx.fillRect(wmX - 1, wmY - 1, 2, 2);

            // Tove's Apiary Bees (daytime only; butterflies moved to VillageAmbientOverlay)
            if (!root.isNight) {
                for (var bei = 0; bei < root.bees.length; bei++) {
                    var bee = root.bees[bei];
                    var bex = Math.round(bee.cx + Math.sin(t * bee.speed + bee.phase) * bee.rx);
                    var bey = Math.round(bee.cy + Math.cos(t * bee.speed * 1.4 + bee.phase) * bee.ry);
                    ctx.fillStyle = "#ffd644";
                    ctx.fillRect(bex, bey, 2, 1);
                    ctx.fillStyle = "#2b1d14";
                    ctx.fillRect(bex + 1, bey, 1, 1);
                }
            }

            // ── 9. Twinkling Lake Starlight Reflections (fireflies/moths/shooting stars moved to VillageLightingOverlay) ──
            if (root.isNight) {
                var lakeStars = [
                    { x: 412, y: 26, p: 0.2 }, { x: 468, y: 48, p: 1.4 }, { x: 524, y: 22, p: 2.6 },
                    { x: 576, y: 62, p: 3.8 }, { x: 618, y: 34, p: 0.9 }, { x: 716, y: 24, p: 2.1 },
                    { x: 752, y: 58, p: 4.3 }, { x: 448, y: 84, p: 3.1 }, { x: 642, y: 78, p: 5.0 }
                ];
                for (var si = 0; si < lakeStars.length; si++) {
                    var st = lakeStars[si];
                    var tw = 0.20 + 0.55 * ((Math.sin(t * 2.4 + st.p) + 1.0) * 0.5);
                    ctx.fillStyle = "rgba(220, 238, 255, " + tw.toFixed(2) + ")";
                    ctx.fillRect(st.x, st.y, 1, 1);
                    if (tw > 0.62) {
                        ctx.fillStyle = "rgba(220, 238, 255, 0.25)";
                        ctx.fillRect(st.x - 1, st.y, 3, 1);
                    }
                }
            }

            // ── 10. Real-Calendar Seasonal Drifting Particles (Petals / Leaves / Motes / Frost) ──
            if (!root.isRaining) {
                var mo = (new Date()).getMonth(); // 0=Jan .. 11=Dec
                var sColors;
                if (mo >= 2 && mo <= 4) {
                    sColors = ["#f8b4c8", "#ffd4e0", "#f096b2"]; // Spring orchard petals
                } else if (mo >= 5 && mo <= 7) {
                    sColors = ["#fff2b2", "#f6e696", "#ffffff"]; // Summer golden dandelion motes
                } else if (mo >= 8 && mo <= 10) {
                    sColors = ["#e27a34", "#c8462c", "#e8b43c"]; // Autumn leaves (Sep-Nov)
                } else {
                    sColors = ["#dceeff", "#ffffff", "#b8daf8"]; // Winter frost glints
                }
                for (var li = 0; li < 14; li++) {
                    var lx_s = ((li * 127 + t * (10 + (li % 3) * 4)) % 1560) - 12;
                    var ly_s = ((li * 79 + t * (7 + (li % 2) * 3) + Math.sin(t * 1.4 + li) * 14) % 864);
                    ctx.fillStyle = sColors[li % sColors.length];
                    ctx.globalAlpha = root.isNight ? 0.35 : 0.72;
                    ctx.fillRect(Math.round(lx_s), Math.round(ly_s), (mo >= 8 && mo <= 10) ? 2 : 1, 2);
                }
                ctx.globalAlpha = 1.0;
            }

            // ── 11. Interactive Campfire Stoke Burst Embers (136, 303; flame sprite handled in VillageScene) ──
            for (var ei = 0; ei < root.campfireEmbers.length; ei++) {
                var emb = root.campfireEmbers[ei];
                var ea = Math.max(0, Math.min(1, emb.life / emb.maxLife));
                ctx.fillStyle = "rgba(255, 198, 72, " + ea.toFixed(2) + ")";
                ctx.fillRect(Math.round(emb.x), Math.round(emb.y), 2, 2);
            }

            // ── 13. Villager-Scale Swaying Weaver's Clotheslines (north of Freya's Weaver Cottage: x=882..938, y=296..312) ──
            var clWind = (root.isRaining ? 2.4 : 1.0) * root.windBoost;
            var clLines = [
                {
                    x0: 882, y0: 296, x1: 934, y1: 296, sag: 3,
                    items: [
                        { u: 0.18, kind: "tunic",    col: "#ebe2cf", sh: "#c8bca4", w: 5, h: 6 },
                        { u: 0.40, kind: "apron",    col: "#b84642", sh: "#842c2a", w: 4, h: 6 },
                        { u: 0.62, kind: "trousers", col: "#4c6c8e", sh: "#324a64", w: 5, h: 6 },
                        { u: 0.84, kind: "sheet",    col: "#f4efe4", sh: "#d4ccb8", w: 7, h: 6 }
                    ]
                },
                {
                    x0: 886, y0: 312, x1: 938, y1: 312, sag: 3,
                    items: [
                        { u: 0.18, kind: "scarf",    col: "#4e8e5c", sh: "#32623e", w: 3, h: 6 },
                        { u: 0.42, kind: "tunic",    col: "#d89c4c", sh: "#a46e2c", w: 5, h: 6 },
                        { u: 0.66, kind: "sheet",    col: "#e6edf4", sh: "#bcc8d8", w: 6, h: 6 },
                        { u: 0.86, kind: "apron",    col: "#82528e", sh: "#583464", w: 4, h: 5 }
                    ]
                }
            ];
            for (var cli = 0; cli < clLines.length; cli++) {
                var cl = clLines[cli];
                ctx.strokeStyle = "#8a6e4c";
                ctx.lineWidth = 1;
                ctx.beginPath();
                ctx.moveTo(cl.x0, cl.y0);
                ctx.quadraticCurveTo((cl.x0 + cl.x1) * 0.5, cl.y0 + cl.sag * 2, cl.x1, cl.y1);
                ctx.stroke();

                for (var gi = 0; gi < cl.items.length; gi++) {
                    var gm = cl.items[gi];
                    var gx = cl.x0 + (cl.x1 - cl.x0) * gm.u;
                    var gy = cl.y0 + 4 * gm.u * (1 - gm.u) * cl.sag;
                    var sway = Math.sin(t * (2.2 * clWind) + gi * 1.4 + cli * 2.1) * (0.9 * Math.min(2.0, clWind));
                    var hw = gm.w * 0.5;

                    // Soft ground shadow beneath garment
                    ctx.fillStyle = "rgba(26, 56, 34, 0.32)";
                    ctx.fillRect(Math.round(gx - hw + sway * 0.5), Math.round(gy + gm.h + 2), gm.w, 2);

                    // 1px dark outline
                    ctx.fillStyle = "#2a1a16";
                    ctx.beginPath();
                    ctx.moveTo(gx - hw - 1, gy);
                    ctx.lineTo(gx + hw + 1, gy);
                    ctx.lineTo(gx + hw + 1 + sway, gy + gm.h + 1);
                    ctx.lineTo(gx - hw - 1 + sway, gy + gm.h + 1);
                    ctx.closePath();
                    ctx.fill();

                    // Main cloth fill
                    ctx.fillStyle = gm.col;
                    ctx.beginPath();
                    ctx.moveTo(gx - hw, gy + 1);
                    ctx.lineTo(gx + hw, gy + 1);
                    ctx.lineTo(gx + hw + sway, gy + gm.h);
                    ctx.lineTo(gx - hw + sway, gy + gm.h);
                    ctx.closePath();
                    ctx.fill();

                    // Subtle shaded fold on right edge
                    ctx.fillStyle = gm.sh;
                    ctx.beginPath();
                    ctx.moveTo(gx + hw * 0.3, gy + 1);
                    ctx.lineTo(gx + hw, gy + 1);
                    ctx.lineTo(gx + hw + sway, gy + gm.h);
                    ctx.lineTo(gx + hw * 0.3 + sway, gy + gm.h);
                    ctx.closePath();
                    ctx.fill();

                    if (gm.kind === "trousers") {
                        ctx.fillStyle = "#3a7838";
                        ctx.fillRect(Math.round(gx + sway * 0.7), Math.round(gy + gm.h - 2), 1, 3);
                    } else if (gm.kind === "tunic") {
                        ctx.fillStyle = gm.col;
                        ctx.fillRect(Math.round(gx - hw - 1), Math.round(gy + 1), 1, 2);
                        ctx.fillRect(Math.round(gx + hw), Math.round(gy + 1), 1, 2);
                    }

                    // Tiny wooden clothespins
                    ctx.fillStyle = "#c89658";
                    ctx.fillRect(Math.round(gx - hw), Math.round(gy - 1), 1, 1);
                    ctx.fillRect(Math.round(gx + hw - 1), Math.round(gy - 1), 1, 1);
                }
            }

            // ── 14. Living Crop Cycle Overlay (West Vegetable Beds & East Wheat Furrows) ──
            if (!root.isSnowing) {
                var cStage = root.cropStage;
                // East Golden Wheat Field rows (x: 604..716, y: 288..404)
                var wheatRows = [
                    { x: 612, y: 292 }, { x: 646, y: 292 }, { x: 682, y: 292 },
                    { x: 612, y: 326 }, { x: 650, y: 326 }, { x: 688, y: 326 },
                    { x: 616, y: 362 }, { x: 656, y: 362 }, { x: 696, y: 362 },
                    { x: 620, y: 396 }, { x: 662, y: 396 }, { x: 702, y: 396 }
                ];
                for (var wi = 0; wi < wheatRows.length; wi++) {
                    var wr = wheatRows[wi];
                    var wSway = Math.sin(t * 2.1 + wi * 0.7) * 1.0;
                    if (cStage === 0) {
                        // Fresh morning sprouts
                        ctx.fillStyle = "#62a644";
                        ctx.fillRect(wr.x, wr.y, 2, 2);
                        ctx.fillRect(wr.x + 6, wr.y + 1, 2, 2);
                        ctx.fillRect(wr.x + 12, wr.y, 2, 2);
                    } else if (cStage === 1) {
                        // Midday tall green stalks
                        ctx.fillStyle = "#4d8e36";
                        for (var s1 = 0; s1 < 4; s1++) {
                            ctx.fillRect(Math.round(wr.x + s1 * 4 + wSway * 0.4), wr.y - 3, 2, 5);
                        }
                        ctx.fillStyle = "#88c456";
                        ctx.fillRect(Math.round(wr.x + 2 + wSway * 0.6), wr.y - 4, 2, 2);
                    } else if (cStage === 2) {
                        // Afternoon golden ripe swaying wheat
                        ctx.fillStyle = "#b88424";
                        for (var s2 = 0; s2 < 4; s2++) {
                            ctx.fillRect(Math.round(wr.x + s2 * 4 + wSway * 0.5), wr.y - 4, 2, 6);
                        }
                        ctx.fillStyle = "#ebd062";
                        for (var s2b = 0; s2b < 4; s2b++) {
                            ctx.fillRect(Math.round(wr.x + s2b * 4 + wSway), wr.y - 6, 2, 3);
                        }
                    } else {
                        // Evening / night: neatly tied harvested wheat sheaves
                        ctx.fillStyle = "#9c6e26";
                        ctx.fillRect(wr.x + 2, wr.y - 2, 6, 5);
                        ctx.fillStyle = "#d9b44a";
                        ctx.fillRect(wr.x + 3, wr.y - 3, 4, 4);
                        ctx.fillStyle = "#6a3c1e";
                        ctx.fillRect(wr.x + 2, wr.y, 6, 1);
                    }
                }

                // West Vegetable / Sprout Beds (x: 526..564, y: 348..406)
                var vegBeds = [
                    { x: 528, y: 352 }, { x: 550, y: 352 },
                    { x: 528, y: 378 }, { x: 550, y: 378 },
                    { x: 528, y: 404 }, { x: 550, y: 404 }
                ];
                for (var vi = 0; vi < vegBeds.length; vi++) {
                    var vb = vegBeds[vi];
                    if (cStage === 0) {
                        ctx.fillStyle = "#76b850";
                        ctx.fillRect(vb.x + 2, vb.y, 2, 2);
                        ctx.fillRect(vb.x + 8, vb.y + 1, 2, 2);
                    } else if (cStage === 1) {
                        ctx.fillStyle = "#3f7e34";
                        ctx.fillRect(vb.x + 1, vb.y - 1, 4, 3);
                        ctx.fillRect(vb.x + 7, vb.y - 1, 4, 3);
                    } else if (cStage === 2) {
                        // Ripe pumpkins / cabbages ready for harvest
                        ctx.fillStyle = (vi % 2 === 0) ? "#d87a24" : "#5ea84c";
                        ctx.fillRect(vb.x + 1, vb.y - 1, 5, 4);
                        ctx.fillStyle = (vi % 2 === 0) ? "#f0a442" : "#8cd06e";
                        ctx.fillRect(vb.x + 2, vb.y - 1, 2, 2);
                    } else {
                        // Harvest basket resting by the furrow
                        ctx.fillStyle = "#7c522c";
                        ctx.fillRect(vb.x + 3, vb.y - 1, 5, 4);
                        ctx.fillStyle = "#b88248";
                        ctx.fillRect(vb.x + 4, vb.y - 1, 3, 2);
                    }
                }
            }

            // ── 15. Resource Pile: Thorold's Stacked Firewood / Timber Pile (x: 1336..1358, y: 152..164) ──
            var wpCount = Math.max(0, Math.min(6, root.woodpileCount));
            for (var wp = 0; wp < wpCount; wp++) {
                var row = Math.floor(wp / 3);
                var col = wp % 3;
                var lx = 1338 + col * 6 + row * 3;
                var ly = 160 - row * 4;
                // Contact shadow beneath bottom-row logs
                if (row === 0) {
                    ctx.fillStyle = "rgba(24, 16, 12, 0.40)";
                    ctx.fillRect(lx - 1, ly + 4, 8, 1);
                }
                // Stepped dark outline
                ctx.fillStyle = "#2c180e";
                ctx.fillRect(lx, ly - 1, 6, 5);
                ctx.fillRect(lx - 1, ly, 8, 3);
                // Bark cylinder body + sunlit ridge + underside shadow
                ctx.fillStyle = "#5c361c";
                ctx.fillRect(lx, ly + 2, 5, 1);
                ctx.fillStyle = "#7e4d28";
                ctx.fillRect(lx, ly + 1, 5, 1);
                ctx.fillStyle = "#a66c3c";
                ctx.fillRect(lx, ly, 5, 1);
                // Cut wood end grain & heartwood ring
                ctx.fillStyle = "#d8b07a";
                ctx.fillRect(lx + 4, ly, 2, 3);
                ctx.fillStyle = "#966436";
                ctx.fillRect(lx + 5, ly + 1, 1, 1);
            }

            // ── 16. Market Setup / Teardown (Stall display wares open 07:00-19:00, tarped at dusk) ──
            var stalls = [
                { x: 174, y: 168, colA: "#d8483c", hiA: "#ff8c78", colB: "#e8b43c", hiB: "#fff09c" }, // Produce & Honey
                { x: 254, y: 168, colA: "#d89a48", hiA: "#ffd68a", colB: "#78a8c4", hiB: "#d0ecfa" }, // Bakery & Fish
                { x: 174, y: 254, colA: "#4c9662", hiA: "#8ee09e", colB: "#b66898", hiB: "#f0b4d8" }  // Crafts & Textiles
            ];
            for (var si = 0; si < stalls.length; si++) {
                var st = stalls[si];
                if (root.marketOpen) {
                    // Grounded contact shadow under pair of crates
                    ctx.fillStyle = "rgba(24, 16, 12, 0.36)";
                    ctx.fillRect(st.x, st.y + 6, 10, 1);
                    ctx.fillRect(st.x + 14, st.y + 6, 10, 1);
                    // Dark pixel-outlined wooden crates with plank slat shading
                    ctx.fillStyle = "#26160e";
                    ctx.fillRect(st.x - 1, st.y - 1, 12, 7);
                    ctx.fillRect(st.x + 13, st.y - 1, 12, 7);
                    ctx.fillStyle = "#5a3820";
                    ctx.fillRect(st.x, st.y, 10, 5);
                    ctx.fillRect(st.x + 14, st.y, 10, 5);
                    ctx.fillStyle = "#7c502e";
                    ctx.fillRect(st.x, st.y + 4, 10, 1);
                    ctx.fillRect(st.x + 14, st.y + 4, 10, 1);
                    // Distinct pixel-art wares + top highlights
                    ctx.fillStyle = st.colA;
                    ctx.fillRect(st.x + 1, st.y + 1, 3, 2);
                    ctx.fillRect(st.x + 5, st.y + 1, 4, 2);
                    ctx.fillStyle = st.hiA;
                    ctx.fillRect(st.x + 1, st.y + 1, 1, 1);
                    ctx.fillRect(st.x + 6, st.y + 1, 2, 1);
                    ctx.fillStyle = st.colB;
                    ctx.fillRect(st.x + 15, st.y + 1, 3, 2);
                    ctx.fillRect(st.x + 19, st.y + 1, 4, 2);
                    ctx.fillStyle = st.hiB;
                    ctx.fillRect(st.x + 15, st.y + 1, 1, 1);
                    ctx.fillRect(st.x + 20, st.y + 1, 2, 1);
                } else {
                    // Packed-up canvas-tarped crates with dark outline, fold highlight & rope tie
                    ctx.fillStyle = "rgba(18, 14, 12, 0.38)";
                    ctx.fillRect(st.x + 1, st.y + 6, 10, 1);
                    ctx.fillStyle = "#221a14";
                    ctx.fillRect(st.x, st.y, 11, 6);
                    ctx.fillStyle = "#544a40";
                    ctx.fillRect(st.x + 1, st.y + 1, 9, 4);
                    ctx.fillStyle = "#827668";
                    ctx.fillRect(st.x + 1, st.y + 1, 7, 2);
                    ctx.fillStyle = "#b0a292";
                    ctx.fillRect(st.x + 2, st.y + 1, 4, 1);
                    // Rope cross-tie
                    ctx.fillStyle = "#3a281c";
                    ctx.fillRect(st.x + 5, st.y + 1, 1, 4);
                }
            }

            // ── 17. Lake Breadcrumbs (dropped when clicking the lake) ──
            for (var bri = 0; bri < root.breadcrumbs.length; bri++) {
                var crumb = root.breadcrumbs[bri];
                var bob = Math.sin(t * 3.0 + crumb.phase) * 0.8;
                var ba = Math.min(1.0, crumb.life / 2.0);
                ctx.fillStyle = "rgba(244, 214, 148, " + ba.toFixed(2) + ")";
                ctx.fillRect(Math.round(crumb.x), Math.round(crumb.y + bob), 2, 2);
                ctx.fillStyle = "rgba(220, 240, 255, " + (ba * 0.45).toFixed(2) + ")";
                ctx.fillRect(Math.round(crumb.x - 1), Math.round(crumb.y + bob + 2), 4, 1);
            }
        }
    }
}
