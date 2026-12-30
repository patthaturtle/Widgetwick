import QtQuick
import "VillageConfig.js" as Config

// Signature bespoke feature plugin for Mrglmire Cove (V2 Continuous Coastline & Dense Swamp):
//  1. Living Tide: clock + swell-driven ocean surf & estuary shore tidal wash along the true mainland coast
//  2. Dive-Shortcut & Swim Wakes: expanding water ripple rings (bioluminescent cyan at night!)
//  3. Alchemy Cauldron & Mud-Pool Bubbles + Smokehouse Kiln Smoke + Bioluminescent Shrine/Fungus Glow
//  4. Tadpole Parade: 4 hatchlings waddling single-file behind Caretaker Grrlgl
//  5. Twin-Pier Outrigger Canoes & Scuttling Coastal Crabs + Chieftain Rrlglug's Tribal Rally
Item {
    id: featureRoot
    property var scene: null
    anchors.fill: parent

    readonly property bool simActive: !!(scene && scene.simRunning)
    readonly property int curHour: scene ? scene.currentHour : 12
    readonly property int curMin: scene ? scene.currentMinute : 0
    readonly property bool isNight: (curHour >= 19 || curHour < 6)
    readonly property bool isDuskOrNight: (curHour >= 18 || curHour < 7)

    property real animTime: 0.0
    readonly property real tideLevel: {
        var clockPhase = ((curHour % 6) * 60 + curMin) / 360.0;
        return 0.5 - 0.5 * Math.cos(clockPhase * Math.PI * 2.0);
    }

    property var ripples: []
    property var conchBubbles: []
    property var grrlglTrail: []

    property var tadpoleStates: [
        { x: 382, y: 252, dir: 2, frame: 1, swim: false },
        { x: 368, y: 252, dir: 2, frame: 0, swim: false },
        { x: 354, y: 252, dir: 2, frame: 2, swim: false },
        { x: 340, y: 252, dir: 2, frame: 1, swim: false }
    ]

    property real patrolCanoeX: 780.0
    property real patrolCanoeY: 836.0
    property int patrolCanoeDir: 1
    property int crabFrame: 0

    readonly property var crabDefs: [
        { baseX: 1164, baseY: 604, span: 26, speed: 0.75, phase: 0.0 },
        { baseX: 1334, baseY: 598, span: 34, speed: 0.62, phase: 2.1 },
        { baseX: 1032, baseY: 798, span: 22, speed: 0.88, phase: 4.0 },
        { baseX: 1396, baseY: 234, span: 28, speed: 0.70, phase: 1.2 }
    ]

    function getExtraSnowEntities() {
        var out = [];
        var tads = featureRoot.tadpoleStates;
        if (tads) {
            for (var ti = 0; ti < tads.length; ti++) {
                if (!tads[ti].swim) {
                    out.push({ key: "tad_" + ti, x: tads[ti].x, y: tads[ti].y, r: 2.8, step: 3.2 });
                }
            }
        }
        var crabs = featureRoot.crabDefs;
        for (var ci = 0; ci < crabs.length; ci++) {
            var cd = crabs[ci];
            var cx = cd.baseX + Math.sin(featureRoot.animTime * cd.speed + cd.phase) * cd.span;
            out.push({ key: "crab_" + ci, x: cx, y: cd.baseY, r: 2.2, step: 3.2 });
        }
        return out;
    }

    function spawnSplash(wx, wy, big) {
        var list = featureRoot.ripples.slice();
        if (list.length > 38) list.splice(0, list.length - 38);
        list.push({
            x: wx,
            y: wy,
            r: big ? 4.0 : 2.5,
            maxR: big ? 17.0 : 12.0,
            alpha: big ? 0.88 : 0.68,
            cyan: featureRoot.isNight || wx >= 610
        });
        featureRoot.ripples = list;
    }

    function triggerTribalRally(vItem) {
        if (!vItem || !scene) return false;
        if (!vItem.villagerData || vItem.villagerData.id !== "rrlglug") return false;
        var closeNeighbor = false;
        if (scene.villagerRepeater) {
            for (var i = 0; i < scene.villagerRepeater.count; i++) {
                var nb = scene.villagerRepeater.itemAt(i);
                if (!nb || nb === vItem || nb.isSleeping) continue;
                if (Math.hypot(nb.currentX - vItem.currentX, nb.currentY - vItem.currentY) < 54) {
                    closeNeighbor = true;
                    break;
                }
            }
        }
        if (closeNeighbor) return false;

        vItem.showEmote("toast", 2200);
        var rallied = 0;
        if (scene.villagerRepeater) {
            for (var k = 0; k < scene.villagerRepeater.count; k++) {
                var m = scene.villagerRepeater.itemAt(k);
                if (!m || m === vItem || m.isSleeping) continue;
                if (Math.hypot(m.currentX - vItem.currentX, m.currentY - vItem.currentY) <= 210) {
                    m.faceTowards(vItem.currentX, vItem.currentY);
                    m.showEmote((k % 2 === 0) ? "wave" : "heart", 2000);
                    rallied++;
                }
            }
        }
        if (scene.bubble && !scene.hasActiveFire) {
            var nm = (vItem.villagerData && vItem.villagerData.name) ? vItem.villagerData.name : "Chieftain Rrlglug";
            scene.bubble.show(nm, "Tribal Rally",
                rallied > 0
                    ? ("Mrrglglgl. " + rallied + " nearby finfolk look over from the planks.")
                    : "Mrrglglgl. Echoes back across the cove.",
                vItem.currentX, vItem.currentY);
        }
        return true;
    }

    Component.onCompleted: {
        if (scene && scene.worldLayer) {
            sandTrailsLayer.parent = scene.worldLayer;
            waterCanvas.parent = scene.worldLayer;
            glowCanvas.parent = scene.worldLayer;
            mooredCanoe.parent = scene.worldLayer;
            lagoonCanoe.parent = scene.worldLayer;
        }
    }

    // 0. Pixel-Art Sand Footsteps Layer (z: 6 — above beach sand, below Living Tide surf at z: 9 & all entities; disabled in Eco Mode)
    VillageSandTrails {
        id: sandTrailsLayer
        z: 6
        simRunning: featureRoot.simActive && !(featureRoot.scene && featureRoot.scene.ecoActive)
        sandActive: !(featureRoot.scene && featureRoot.scene.hasGroundSnow) && !(featureRoot.scene && featureRoot.scene.ecoActive)
        isRaining: !!(featureRoot.scene && featureRoot.scene.isRaining)
        sandMaskSource: Config.assetUrl("mrglmire_sand_trail_mask.png")
        sampleEntitiesFn: function() {
            var out = [];
            var sc = featureRoot.scene;
            if (!sc) return out;
            if (sc.villagerRepeater) {
                for (var i = 0; i < sc.villagerRepeater.count; i++) {
                    var v = sc.villagerRepeater.itemAt(i);
                    if (!v || !v.visible || v.isSleeping || v.isSwimming) continue;
                    out.push({ key: "v_" + i, x: v.currentX, y: v.currentY, kind: "foot" });
                }
            }
            if (sc.visitorRepeater) {
                for (var vi = 0; vi < sc.visitorRepeater.count; vi++) {
                    var vis = sc.visitorRepeater.itemAt(vi);
                    if (!vis || !vis.visible) continue;
                    out.push({ key: "vis_" + vi, x: vis.currentX, y: vis.currentY, kind: "foot" });
                }
            }
            if (sc.sandFoxItem && sc.sandFoxItem.visible) {
                out.push({ key: "fox_saltpaw", x: sc.sandFoxItem.currentX, y: sc.sandFoxItem.currentY, kind: "paw" });
            }
            var tads = featureRoot.tadpoleStates;
            if (tads) {
                for (var ti = 0; ti < tads.length; ti++) {
                    if (!tads[ti].swim) {
                        out.push({ key: "tad_" + ti, x: tads[ti].x, y: tads[ti].y, kind: "tiny" });
                    }
                }
            }
            var crabs = featureRoot.crabDefs;
            for (var ci = 0; ci < crabs.length; ci++) {
                var cd = crabs[ci];
                var cx = cd.baseX + Math.sin(featureRoot.animTime * cd.speed + cd.phase) * cd.span;
                out.push({ key: "crab_" + ci, x: cx, y: cd.baseY, kind: "crab" });
            }
            return out;
        }
    }

    // 1. Water-Surface Layer (z: 9 — Living Tide along continuous coast, Mud Bubbles & Swim Ripples)
    Canvas {
        id: waterCanvas
        x: 0; y: 0
        width: Config.WORLD_W
        height: Config.WORLD_H
        z: 9

        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);

            var t = featureRoot.animTime;
            var night = featureRoot.isNight;
            var dusk = featureRoot.isDuskOrNight;
            var swell = Math.sin(t * 0.85) * 2.6;
            var tideShift = featureRoot.tideLevel * 9.5 + swell;

            // Helper: pixel-crisp stepped ellipse ring (no smooth vector anti-aliasing)
            function drawPixelRing(cx, cy, rx, ry, col, skipGap) {
                ctx.fillStyle = col;
                var steps = Math.max(12, Math.round((rx + ry) * 2.4));
                var lastX = -9999, lastY = -9999;
                for (var s = 0; s < steps; s++) {
                    if (skipGap && ((s * 7 + Math.floor(cx)) % 5 === 0)) continue;
                    var ang = (s / steps) * Math.PI * 2.0;
                    var px = Math.round(cx + Math.cos(ang) * rx);
                    var py = Math.round(cy + Math.sin(ang) * ry);
                    if (px !== lastX || py !== lastY) {
                        ctx.fillRect(px, py, 1, 1);
                        lastX = px; lastY = py;
                    }
                }
            }

            // Exact plank/bridge/stilt-deck exclusion rects so waves NEVER draw over wooden boardwalks!
            var plankRects = [
                [1072, 118, 1118, 260], // Sea-Stack rope bridge & landing
                [1028, 246, 1300, 278], // North Headland boardwalk
                [944,  308, 1038, 436], // hut_tide_1 & north-south connector planks
                [900,  426, 1254, 462], // Main Boardwalk Spine
                [944,  486, 1038, 588], // hut_reef_1 & stilt deck
                [910,  558, 1200, 588], // Reefclaw horizontal boardwalk
                [810,  642, 1088, 672], // Estuary East Bridge
                [1052, 578, 1088, 818], // East estuary vertical walkway
                [952,  662, 986,  802], // Lagoon vertical dock walkway
                [938,  780, 1130, 818]  // Twin Canoe Dock & south boardwalk
            ];
            function hitsPlank(px, py, pw, ph) {
                var x2 = px + pw, y2 = py + ph;
                for (var k = 0; k < plankRects.length; k++) {
                    var r = plankRects[k];
                    if (x2 > r[0] && px < r[2] && y2 > r[1] && py < r[3]) return true;
                }
                return false;
            }

            // A0. Animated Offshore Rolling Swell Arcs across the Northern Bay (replaces frozen baked crests!)
            for (var wv = 0; wv < 3; wv++) {
                var wPhase = (t * 0.16 + wv / 3.0) % 1.0; // 0 = far offshore, 1 = breaking near shore
                var wAlpha = Math.sin(wPhase * Math.PI);  // smooth fade in & out
                if (wAlpha < 0.08) continue;
                var distOffshore = 72.0 * (1.0 - wPhase) + 8.0;
                var crestCol = night
                    ? ("rgba(96, 236, 236, " + (wAlpha * 0.42).toFixed(2) + ")")
                    : ("rgba(218, 248, 252, " + (wAlpha * 0.56).toFixed(2) + ")");
                var troughCol = night
                    ? ("rgba(14, 58, 76, " + (wAlpha * 0.30).toFixed(2) + ")")
                    : ("rgba(24, 108, 128, " + (wAlpha * 0.28).toFixed(2) + ")");
                for (var wx = 950; wx < 1474; wx += 2) {
                    // Break swell into natural organic wave segments (skip sea-stack, rope bridge & rocks)
                    if (wx >= 1070 && wx <= 1120) continue; // always clear Sea-Stack rope bridge
                    if (wx >= 1036 && wx <= 1154 && distOffshore > 34) continue;
                    if (wx >= 1326 && wx <= 1386 && distOffshore > 48) continue;
                    var segEnv = Math.sin(wx * 0.022 + wv * 2.1 + t * 0.25);
                    if (segEnv < -0.15) continue;
                    var baseY = 206.0 + 18.0 * Math.sin((wx - 960.0) / 95.0) - 0.055 * Math.max(0.0, wx - 960.0);
                    var wy = Math.round(baseY - distOffshore + Math.sin(wx * 0.05 + wv * 1.7) * 2.5);
                    if (wy < 16 || wy > 230 || hitsPlank(wx, wy - 1, 2, 4)) continue;
                    ctx.fillStyle = troughCol;
                    ctx.fillRect(wx, wy + 1, 2, 2);
                    ctx.fillStyle = crestCol;
                    ctx.fillRect(wx, wy, 2, 1);
                    if (segEnv > 0.55 && ((wx + wv * 5) % 6 === 0)) {
                        ctx.fillRect(wx, wy - 1, 2, 1);
                    }
                }
            }

            // A. Living Tide along the Northern Mainland Beach Coastline (2px-stepped organic surf)
            var wetCol = "rgba(116, 94, 62, 0.32)";
            var washCol = night ? "rgba(38, 178, 198, 0.36)" : "rgba(66, 196, 212, 0.40)";
            var foamBright = night ? "rgba(128, 252, 248, 0.80)" : "rgba(240, 253, 255, 0.86)";
            var foamMid = night ? "rgba(74, 224, 232, 0.48)" : "rgba(182, 236, 244, 0.56)";
            for (var bx = 1034; bx < 1478; bx += 2) {
                if (bx >= 1070 && bx <= 1120) continue; // skip under Sea-Stack rope bridge landing
                if (bx >= 1272 && bx <= 1320) continue; // skip coastal rock outcrop
                var baseSurfY = 206.0 + 18.0 * Math.sin((bx - 960.0) / 95.0) - 0.055 * Math.max(0.0, bx - 960.0);
                var waveCurl = Math.sin(bx * 0.042 + t * 1.45) * 2.2
                             + Math.sin(bx * 0.11 - t * 1.9) * 1.0;
                var reach = Math.max(0.0, tideShift + waveCurl);
                var startY = Math.round(baseSurfY - 2);
                var reachY = Math.round(baseSurfY + reach);
                // Wet sand darken slightly ahead of the surf crest
                var wetY = Math.round(baseSurfY + Math.max(reach + 2, featureRoot.tideLevel * 10.0 + 2));
                if (hitsPlank(bx, startY, 2, Math.max(4, wetY - startY + 2))) continue;
                if (wetY > startY) {
                    ctx.fillStyle = wetCol;
                    ctx.fillRect(bx, startY, 2, wetY - startY);
                }
                if (reachY > startY) {
                    ctx.fillStyle = washCol;
                    ctx.fillRect(bx, startY, 2, reachY - startY);
                }
                // Connected 2px stepped lacy foam crest (organic, zero strobe blink)
                ctx.fillStyle = foamBright;
                ctx.fillRect(bx, reachY, 2, 1);
                if (waveCurl > 0.2) {
                    ctx.fillRect(bx, reachY - 1, 2, 1);
                }
                // Trailing lacy back-wash foam flecks behind the crest
                if (reachY - startY > 4) {
                    var laceHash = Math.sin(bx * 0.37 + Math.floor(t * 2.5) * 0.7);
                    if (laceHash > 0.35) {
                        ctx.fillStyle = foamMid;
                        ctx.fillRect(bx, reachY - 3 - (bx % 3), 2, 1);
                    }
                }
            }

            // B. Living Tide along the Continuous Estuary Sandy Shoreline (2px-stepped organic wash)
            for (var ly = 256; ly < 854; ly += 2) {
                var baseEstX = 1018.0 - 36.0 * Math.sin((ly - 210.0) / 145.0) + (ly > 520 ? (ly - 520.0) * 0.22 : 0.0);
                var estWave = Math.sin(ly * 0.048 + t * 1.25) * 1.8 + Math.sin(ly * 0.12 - t * 1.7) * 0.8;
                var estReach = Math.max(0.0, tideShift * 0.65 + estWave);
                var startX = Math.round(baseEstX - 2);
                var reachX = Math.round(baseEstX + estReach);
                if (reachX > startX && !hitsPlank(startX, ly, reachX - startX + 3, 2)) {
                    ctx.fillStyle = wetCol;
                    ctx.fillRect(startX, ly, reachX - startX + 2, 2);
                    ctx.fillStyle = washCol;
                    ctx.fillRect(startX, ly, reachX - startX, 2);
                    ctx.fillStyle = foamBright;
                    ctx.fillRect(reachX, ly, 1, 2);
                    if (estWave > 0.35 && (ly % 4 === 0)) {
                        ctx.fillStyle = foamMid;
                        ctx.fillRect(reachX - 3, ly, 2, 1);
                    }
                }
            }

            // B2. Subtle Dusk/Night Lantern & Bioluminescent Shimmer Streaks on the Estuary
            if (dusk) {
                var shimmers = [
                    { x: 766, y: 696, c: "96, 250, 244", w: 14 },
                    { x: 874, y: 468, c: "255, 206, 118", w: 10 },
                    { x: 938, y: 678, c: "255, 196, 104", w: 10 },
                    { x: 814, y: 760, c: "110, 246, 238", w: 12 },
                    { x: 1094, y: 152, c: "102, 248, 242", w: 12 }
                ];
                for (var sh = 0; sh < shimmers.length; sh++) {
                    var sm = shimmers[sh];
                    for (var sr = 0; sr < 3; sr++) {
                        var sw = Math.max(4, Math.round(sm.w - sr * 3 + Math.sin(t * 2.1 + sh + sr * 1.9) * 2));
                        var sx = Math.round(sm.x - sw * 0.5 + Math.sin(t * 1.6 + sr * 2.3 + sh) * 2.5);
                        var sy = sm.y + sr * 4;
                        var sa = (0.30 - sr * 0.08) * (0.7 + 0.3 * Math.sin(t * 2.4 + sh * 1.7 + sr));
                        ctx.fillStyle = "rgba(" + sm.c + ", " + sa.toFixed(2) + ")";
                        ctx.fillRect(sx, sy, sw, 1);
                    }
                }
            }

            // C. Warm Fenced Mud Spawning Pool Bubbles (pixel-crisp domes with specular glint & pop ring)
            var pools = [{ x: 152, y: 194 }, { x: 272, y: 194 }];
            for (var p = 0; p < pools.length; p++) {
                for (var b = 0; b < 3; b++) {
                    var ph = (t * 0.85 + p * 1.7 + b * 2.1) % 2.6;
                    var bx2 = Math.round(pools[p].x + Math.sin(p * 3.1 + b * 2.3) * 22);
                    var by2 = Math.round(pools[p].y + Math.cos(p * 2.2 + b * 1.9) * 10);
                    if (ph < 1.9) {
                        var rad = (ph < 0.7) ? 1 : ((ph < 1.35) ? 2 : 3);
                        // Dark mud rim
                        ctx.fillStyle = "rgba(74, 54, 34, 0.80)";
                        ctx.fillRect(bx2 - rad, by2 - rad + 1, rad * 2 + 1, rad * 2 - 1);
                        ctx.fillRect(bx2 - rad + 1, by2 - rad, rad * 2 - 1, rad * 2 + 1);
                        // Warm mud dome fill
                        ctx.fillStyle = "rgba(148, 118, 76, 0.88)";
                        ctx.fillRect(bx2 - rad + 1, by2 - rad + 1, Math.max(1, rad * 2 - 1), Math.max(1, rad * 2 - 1));
                        // 1px bright specular highlight top-left
                        ctx.fillStyle = "rgba(232, 206, 156, 0.92)";
                        ctx.fillRect(bx2 - Math.max(0, rad - 1), by2 - Math.max(0, rad - 1), 1, 1);
                    } else {
                        // Popping broken pixel ring
                        var popAlpha = Math.max(0, 1.0 - (ph - 1.9) / 0.7);
                        var popR = 3 + Math.round((ph - 1.9) * 3.5);
                        drawPixelRing(bx2, by2, popR, Math.max(2, Math.round(popR * 0.6)),
                            "rgba(196, 166, 118, " + (popAlpha * 0.75).toFixed(2) + ")", true);
                    }
                }
            }

            // D. Swim Shortcut, WASD Swim & Canoe Expanding Water Ripples (pixel-stepped rings!)
            var rips = featureRoot.ripples;
            for (var i = 0; i < rips.length; i++) {
                var rp = rips[i];
                if (rp.alpha <= 0.03) continue;
                var rx = Math.max(2, Math.round(rp.r));
                var ry = Math.max(2, Math.round(rp.r * 0.52));
                var colStr;
                if (night) {
                    colStr = "rgba(96, 252, 244, " + (rp.alpha * 0.90).toFixed(2) + ")";
                } else if (rp.cyan) {
                    colStr = "rgba(222, 250, 255, " + (rp.alpha * 0.80).toFixed(2) + ")";
                } else {
                    colStr = "rgba(176, 208, 138, " + (rp.alpha * 0.74).toFixed(2) + ")";
                }
                drawPixelRing(Math.round(rp.x), Math.round(rp.y), rx, ry, colStr, rp.alpha < 0.35);
                if (rx >= 7) {
                    var innerCol = night
                        ? ("rgba(154, 255, 252, " + (rp.alpha * 0.45).toFixed(2) + ")")
                        : ("rgba(236, 254, 255, " + (rp.alpha * 0.42).toFixed(2) + ")");
                    drawPixelRing(Math.round(rp.x), Math.round(rp.y), rx - 3, Math.max(1, ry - 2), innerCol, true);
                }
            }

            // E. Paddling Canoe V-Wake behind lagoonCanoe
            var cDir = featureRoot.patrolCanoeDir;
            var sternX = Math.round(featureRoot.patrolCanoeX - cDir * 22);
            var sternY = Math.round(featureRoot.patrolCanoeY + 2);
            for (var wk = 0; wk < 4; wk++) {
                var wDist = 4 + wk * 5 + Math.round((t * 8) % 5);
                var wSpread = 2 + wk * 2;
                var wa = Math.max(0.10, 0.52 - wk * 0.11);
                ctx.fillStyle = night
                    ? ("rgba(104, 250, 244, " + wa.toFixed(2) + ")")
                    : ("rgba(224, 248, 252, " + wa.toFixed(2) + ")");
                ctx.fillRect(sternX - cDir * wDist, sternY - wSpread, 3, 1);
                ctx.fillRect(sternX - cDir * wDist, sternY + wSpread, 3, 1);
            }
        }
    }

    // 2. Overhead Particle Layer (z: 1195 — Conch Rune-Bubbles, Alchemy Steam, Smokehouse Smoke & Fungus Spores)
    Canvas {
        id: glowCanvas
        x: 0; y: 0
        width: Config.WORLD_W
        height: Config.WORLD_H
        z: 1195

        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);
            var t = featureRoot.animTime;

            // A. Rising cyan pixel-ring glyph-bubbles from the Oracle Conch Sanctuary (768, 638)
            var bubs = featureRoot.conchBubbles;
            for (var i = 0; i < bubs.length; i++) {
                var cb = bubs[i];
                var bx = Math.round(cb.x + Math.sin(t * 2.2 + cb.wobble) * 4.0);
                var by = Math.round(cb.y);
                var r = Math.max(2, Math.round(cb.r));
                var al = cb.alpha * (featureRoot.isDuskOrNight ? 0.95 : 0.52);
                // Soft translucent core
                ctx.fillStyle = "rgba(86, 244, 240, " + (al * 0.28).toFixed(2) + ")";
                ctx.fillRect(bx - r + 1, by - r + 1, r * 2 - 1, r * 2 - 1);
                // Rounded pixel rim (no square corners)
                ctx.fillStyle = "rgba(116, 252, 248, " + (al * 0.85).toFixed(2) + ")";
                ctx.fillRect(bx - r + 1, by - r, r * 2 - 1, 1);
                ctx.fillRect(bx - r + 1, by + r, r * 2 - 1, 1);
                ctx.fillRect(bx - r, by - r + 1, 1, r * 2 - 1);
                ctx.fillRect(bx + r, by - r + 1, 1, r * 2 - 1);
                // 1px bright specular glint top-left
                ctx.fillStyle = "rgba(232, 255, 254, " + al.toFixed(2) + ")";
                ctx.fillRect(bx - r + 1, by - r + 1, 1, 1);
            }

            // B. Outlined emerald potion bubbles rising from Wartgl's Swamp Alchemy Cauldron (172, 334)
            for (var c = 0; c < 4; c++) {
                var cph = (t * 0.92 + c * 0.65) % 2.4;
                var cxp = Math.round(172 + Math.sin(t * 2.0 + c * 2.4) * 5);
                var cyp = Math.round(334 - cph * 10);
                var ca = Math.max(0, 0.85 - cph * 0.34);
                if (cph < 2.0) {
                    var cr = (cph < 0.9) ? 1 : 2;
                    ctx.fillStyle = "rgba(42, 92, 36, " + (ca * 0.85).toFixed(2) + ")";
                    ctx.fillRect(cxp - cr, cyp - cr + 1, cr * 2 + 1, Math.max(1, cr * 2 - 1));
                    ctx.fillRect(cxp - cr + 1, cyp - cr, Math.max(1, cr * 2 - 1), cr * 2 + 1);
                    ctx.fillStyle = "rgba(142, 252, 102, " + ca.toFixed(2) + ")";
                    ctx.fillRect(cxp - cr + 1, cyp - cr + 1, Math.max(1, cr * 2 - 1), Math.max(1, cr * 2 - 1));
                    ctx.fillStyle = "rgba(236, 255, 192, " + ca.toFixed(2) + ")";
                    ctx.fillRect(cxp - cr + 1, cyp - cr + 1, 1, 1);
                } else {
                    // Tiny 4-pixel pop burst
                    ctx.fillStyle = "rgba(176, 255, 138, " + (ca * 0.9).toFixed(2) + ")";
                    ctx.fillRect(cxp - 2, cyp, 1, 1);
                    ctx.fillRect(cxp + 2, cyp, 1, 1);
                    ctx.fillRect(cxp, cyp - 2, 1, 1);
                    ctx.fillRect(cxp, cyp + 2, 1, 1);
                }
            }

            // C. Multi-puff clustered driftwood smoke from Skrrk's Beach Smokehouse Kiln chimney (1451, 250)
            for (var s = 0; s < 5; s++) {
                var sph = (t * 0.58 + s * 0.72) % 3.6;
                var sxp = Math.round(1451 + sph * 4.8 + Math.sin(t * 1.1 + s * 1.8) * 2.5);
                var syp = Math.round(250 - sph * 8.2);
                var sa = Math.max(0, 0.46 - sph * 0.12);
                var rad = 2 + Math.floor(sph * 0.85);
                // Warm-to-cool transition as smoke cools
                var smCol = (sph < 1.2)
                    ? ("rgba(218, 206, 188, " + sa.toFixed(2) + ")")
                    : ("rgba(222, 228, 234, " + sa.toFixed(2) + ")");
                var smHi = "rgba(244, 246, 248, " + (sa * 0.65).toFixed(2) + ")";
                ctx.fillStyle = smCol;
                // Clustered rounded pixel cloud (cross + center, never a hard square)
                ctx.fillRect(sxp - rad, syp - rad + 1, rad * 2 + 1, Math.max(2, rad * 2 - 1));
                ctx.fillRect(sxp - rad + 1, syp - rad, Math.max(2, rad * 2 - 1), rad * 2 + 1);
                ctx.fillStyle = smHi;
                ctx.fillRect(sxp - rad + 1, syp - rad + 1, Math.max(1, rad), Math.max(1, rad - 1));
            }

            // D. Bioluminescent spore motes (soft cross halo + 1px bright core) above Lantern-Fungus Terraces
            if (featureRoot.isDuskOrNight) {
                var groves = [
                    { x: 164, y: 684, c: "152, 255, 108" },
                    { x: 304, y: 678, c: "88, 250, 234" },
                    { x: 414, y: 684, c: "144, 252, 132" },
                    { x: 184, y: 792, c: "96, 250, 228" },
                    { x: 512, y: 778, c: "152, 255, 108" }
                ];
                for (var g = 0; g < groves.length; g++) {
                    for (var m = 0; m < 3; m++) {
                        var pulse = 0.28 + 0.56 * (0.5 + 0.5 * Math.sin(t * 2.1 + g * 1.6 + m * 2.2));
                        var mx = Math.round(groves[g].x + Math.sin(t * 0.85 + g * 2 + m * 2.1) * 16);
                        var my = Math.round(groves[g].y - 6 - ((t * 6.5 + m * 9 + g * 5) % 24));
                        // Soft 3x3 cross glow
                        ctx.fillStyle = "rgba(" + groves[g].c + ", " + (pulse * 0.35).toFixed(2) + ")";
                        ctx.fillRect(mx - 1, my, 3, 1);
                        ctx.fillRect(mx, my - 1, 1, 3);
                        // Crisp 1px core
                        ctx.fillStyle = "rgba(232, 255, 240, " + pulse.toFixed(2) + ")";
                        ctx.fillRect(mx, my, 1, 1);
                    }
                }
            }
        }
    }

    // 3. Moored & Paddling Outrigger Canoes in the Central Estuary Lagoon
    Item {
        id: mooredCanoe
        x: 892
        y: Math.round(788 + Math.sin(featureRoot.animTime * 1.7) * 1.5)
        width: 48; height: 24
        z: 800
        // Pixel-crisp water contact shadow & waterline sheen
        Rectangle {
            x: 5; y: 18; width: 38; height: 4
            color: "#440a242c"
            antialiasing: false
        }
        Rectangle {
            x: 8; y: 21; width: 32; height: 2
            color: "#2c06181e"
            antialiasing: false
        }
        Rectangle {
            x: 6; y: 17; width: 36; height: 1
            color: featureRoot.isNight ? "#5868f6ee" : "#58d4f4f8"
            antialiasing: false
        }
        Image {
            anchors.fill: parent
            source: Config.assetUrl("mrgl_canoe.png")
            smooth: false
        }
        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                featureRoot.spawnRipple(916, 800);
                if (featureRoot.scene && featureRoot.scene.bubble) {
                    featureRoot.scene.bubble.show("Moored Outrigger", "Twin Canoe Dock", "Salt-worn cedar hull ready for the next tide run.", 916, 784);
                }
            }
        }
    }

    Item {
        id: lagoonCanoe
        x: Math.round(featureRoot.patrolCanoeX - 24)
        y: Math.round(featureRoot.patrolCanoeY - 14 + Math.sin(featureRoot.animTime * 2.1 + 1.0) * 1.5)
        width: 48; height: 24
        z: Math.round(featureRoot.patrolCanoeY)

        // Pixel-crisp water contact shadow & waterline highlight
        Rectangle {
            x: 5; y: 18; width: 38; height: 4
            color: "#480a242c"
            antialiasing: false
        }
        Rectangle {
            x: 8; y: 21; width: 32; height: 2
            color: "#3006181e"
            antialiasing: false
        }
        Rectangle {
            x: 6; y: 17; width: 36; height: 1
            color: featureRoot.isNight ? "#6668f6ee" : "#66dcf6fa"
            antialiasing: false
        }
        Image {
            anchors.fill: parent
            source: Config.assetUrl("mrgl_canoe.png")
            smooth: false
            mirror: featureRoot.patrolCanoeDir < 0
        }
        Item {
            x: 12; y: -12
            width: 24; height: 18
            clip: true
            scale: Config.VILLAGER_SCALE
            transformOrigin: Item.Bottom
            Image {
                source: Config.assetUrl("mrgl_reefclaw.png")
                smooth: false
                fillMode: Image.Pad
                x: -24
                y: -(featureRoot.patrolCanoeDir > 0 ? 2 : 1) * 24
            }
        }
        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                featureRoot.spawnRipple(featureRoot.patrolCanoeX, featureRoot.patrolCanoeY);
                if (featureRoot.scene && featureRoot.scene.bubble) {
                    featureRoot.scene.bubble.show("Paddle-Fin", "Estuary Patrol Canoe", "Mrgl! Watching the tide-channel for drifting shiny bottles.", featureRoot.patrolCanoeX, featureRoot.patrolCanoeY - 16);
                }
            }
        }
    }

    // 4. Tadpole Parade (4 Y-sorted hatchlings following Caretaker Grrlgl!)
    Instantiator {
        id: tadpoleInstantiator
        model: 4
        delegate: Item {
            id: tadItem
            required property int index
            readonly property var st: featureRoot.tadpoleStates[index] || ({ x: 152, y: 252, dir: 2, frame: 1, swim: false })
            parent: (featureRoot.scene && featureRoot.scene.worldLayer) ? featureRoot.scene.worldLayer : featureRoot
            x: Math.round(st.x - 15)
            y: Math.round(st.y - 29 + (st.swim ? 6 : 0))
            width: 30
            height: 30
            z: Math.round(st.y)

            Item {
                width: 24
                height: tadItem.st.swim ? 18 : 24
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.bottom: parent.bottom
                clip: true
                scale: Config.VILLAGER_SCALE
                transformOrigin: Item.Bottom

                Image {
                    source: Config.assetUrl("mrgl_tadpole.png")
                    smooth: false
                    fillMode: Image.Pad
                    x: -(tadItem.st.frame || 0) * 24
                    y: -(tadItem.st.dir || 0) * 24
                }
            }

            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (featureRoot.scene && featureRoot.scene.bubble) {
                        var names = ["Pip-Mrgl", "Bloop", "Squirt", "Wigglefin"];
                        var roles = ["Mirefin Hatchling", "Tidefin Hatchling", "Reefclaw Hatchling", "Deepfin Hatchling"];
                        var perTad = [
                            ["Mrrgl-pip! Keeping everyone in a neat line behind Grrlgl.", "Counting lilypads as we waddle past."],
                            ["*Bloop!* Just sneezed a glowing cyan bubble!", "Wanna see me splash bigger than Sir Bubbles?"],
                            ["Pinched a beach crab right on the toe! Almost!", "My back-spikes are coming in extra sharp."],
                            ["Wartgl's cauldron smells like minty moss today.", "Staring at the glowing mushrooms makes my fins wiggle."]
                        ];
                        var idx = tadItem.index % 4;
                        var tLines = perTad[idx];
                        featureRoot.scene.bubble.show(
                            names[idx],
                            roles[idx],
                            tLines[Math.floor(Math.random() * tLines.length)],
                            tadItem.st.x, tadItem.st.y
                        );
                    }
                }
            }
        }
    }

    // 5. Scuttling Reef Crabs across the Mainland Beach Coastline & Twin Canoe Dock
    Instantiator {
        model: featureRoot.crabDefs
        delegate: Item {
            required property var modelData
            parent: (featureRoot.scene && featureRoot.scene.worldLayer) ? featureRoot.scene.worldLayer : featureRoot
            readonly property real cx: modelData.baseX + Math.sin(featureRoot.animTime * modelData.speed + modelData.phase) * modelData.span
            x: Math.round(cx - 8)
            y: Math.round(modelData.baseY - 14)
            width: 16
            height: 16
            z: Math.round(modelData.baseY)

            Item {
                width: 16; height: 16
                clip: true
                scale: 1.0
                Image {
                    source: Config.assetUrl("mrgl_crab.png")
                    smooth: false
                    fillMode: Image.Pad
                    x: -featureRoot.crabFrame * 16
                    y: 0
                }
            }
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (featureRoot.scene && featureRoot.scene.bubble) {
                        var lines = ["*Snap-snap!* Guards its shiny shell fiercely.", "Scuttles sideways faster than a Tidefin bargain.", "Clicks both claws in polite disapproval."];
                        featureRoot.scene.bubble.show("Reef Crab", "Mrglmire Beach", lines[Math.floor(Math.random() * lines.length)], cx, modelData.baseY - 12);
                    }
                }
            }
        }
    }

    // 5b. Coastal GenericFauna (Sea-Gulls & Shipwreck Hermit Crab)
    GenericFauna {
        parent: (featureRoot.scene && featureRoot.scene.worldLayer) ? featureRoot.scene.worldLayer : featureRoot
        faunaName: "Gully"
        faunaRole: "Coastal Sea-Gull"
        spriteAsset: "animal_bird.png"
        minX: 1180; maxX: 1410; minY: 360; maxY: 490
        currentX: 1292; currentY: 422
        moveSpeed: 28.0; bobAmp: 2.5
        shelterOnRain: true; shelterAtNight: true
        simRunning: featureRoot.simActive
        ecoActive: !!(featureRoot.scene && featureRoot.scene.ecoActive)
        currentHour: featureRoot.scene ? featureRoot.scene.currentHour : 12
        isRaining: !!(featureRoot.scene && featureRoot.scene.isRaining)
        clickLines: [
            "Eyes the Clam Bazaar for stray kelp crisps.",
            "*Skree!* Circles high above the tide pools.",
            "Ruffles salt-dusted wings on the warm sand."
        ]
        onFaunaClicked: function(n, r, l, sx, sy) {
            if (featureRoot.scene && featureRoot.scene.bubble) featureRoot.scene.bubble.show(n, r, l, sx, sy);
        }
    }
    GenericFauna {
        parent: (featureRoot.scene && featureRoot.scene.worldLayer) ? featureRoot.scene.worldLayer : featureRoot
        faunaName: "Pip-Gull"
        faunaRole: "Dockside Sea-Gull"
        spriteAsset: "animal_bird.png"
        minX: 940; maxX: 1150; minY: 620; maxY: 720
        currentX: 1044; currentY: 668
        moveSpeed: 26.0; bobAmp: 2.5
        shelterOnRain: true; shelterAtNight: true
        simRunning: featureRoot.simActive
        ecoActive: !!(featureRoot.scene && featureRoot.scene.ecoActive)
        currentHour: featureRoot.scene ? featureRoot.scene.currentHour : 12
        isRaining: !!(featureRoot.scene && featureRoot.scene.isRaining)
        clickLines: [
            "Perched watchfully near the outrigger canoes.",
            "Hops along the planks waiting for smoked reef-fish.",
            "Bobs its tail in time with the estuary tide."
        ]
        onFaunaClicked: function(n, r, l, sx, sy) {
            if (featureRoot.scene && featureRoot.scene.bubble) featureRoot.scene.bubble.show(n, r, l, sx, sy);
        }
    }
    GenericFauna {
        parent: (featureRoot.scene && featureRoot.scene.worldLayer) ? featureRoot.scene.worldLayer : featureRoot
        faunaName: "Bramble-Pinch"
        faunaRole: "Shipwreck Hermit Crab"
        spriteAsset: "mrgl_crab.png"
        frameW: 16; frameH: 16; frameCount: 2; hasDirRows: false; spriteScale: 1.0
        minX: 1235; maxX: 1375; minY: 675; maxY: 735
        currentX: 1304; currentY: 706
        moveSpeed: 12.0; shelterOnRain: false
        simRunning: featureRoot.simActive
        ecoActive: !!(featureRoot.scene && featureRoot.scene.ecoActive)
        currentHour: featureRoot.scene ? featureRoot.scene.currentHour : 12
        isRaining: !!(featureRoot.scene && featureRoot.scene.isRaining)
        clickLines: [
            "*Clack-clack!* Claims this whole caravel hull as property.",
            "Hides behind a splintered barrel whenever the tide splashes.",
            "Defends a remarkably shiny brass buckle."
        ]
        onFaunaClicked: function(n, r, l, sx, sy) {
            if (featureRoot.scene && featureRoot.scene.bubble) featureRoot.scene.bubble.show(n, r, l, sx, sy);
        }
    }

    Timer {
        readonly property bool isEco: !!(featureRoot.scene && featureRoot.scene.ecoActive)
        interval: isEco ? 180 : 55
        running: featureRoot.simActive
        repeat: true
        onTriggered: {
            var dt = isEco ? 0.180 : 0.055;
            featureRoot.animTime += dt;
            if (Math.floor(featureRoot.animTime * 5) % 2 !== featureRoot.crabFrame) {
                featureRoot.crabFrame = 1 - featureRoot.crabFrame;
            }

            // 1. Patrol Outrigger Canoe in the open Estuary Channel (x: 748..922, y: 794..804)
            featureRoot.patrolCanoeX += featureRoot.patrolCanoeDir * 18.0 * dt;
            featureRoot.patrolCanoeY = 798.0 + Math.sin(featureRoot.patrolCanoeX * 0.03) * 4.0;
            if (featureRoot.patrolCanoeX > 916) featureRoot.patrolCanoeDir = -1;
            else if (featureRoot.patrolCanoeX < 752) featureRoot.patrolCanoeDir = 1;

            // 2. Swim & Canoe Wake Ripples
            var nextRipples = [];
            for (var i = 0; i < featureRoot.ripples.length; i++) {
                var rp = featureRoot.ripples[i];
                rp.r += 11.5 * dt;
                rp.alpha -= 0.52 * dt;
                if (rp.alpha > 0.03 && rp.r < rp.maxR) nextRipples.push(rp);
            }
            if (Math.random() < 0.28) {
                nextRipples.push({
                    x: featureRoot.patrolCanoeX - featureRoot.patrolCanoeDir * 14,
                    y: featureRoot.patrolCanoeY + 2,
                    r: 3.0, maxR: 13.0, alpha: 0.55, cyan: true
                });
            }
            if (featureRoot.scene && featureRoot.scene.villagerRepeater) {
                var rep = featureRoot.scene.villagerRepeater;
                for (var vIdx = 0; vIdx < rep.count; vIdx++) {
                    var v = rep.itemAt(vIdx);
                    if (!v || !v.visible || !v.isSwimming) continue;
                    if (Math.random() < (v.isMoving ? 0.42 : 0.14)) {
                        nextRipples.push({
                            x: v.currentX,
                            y: v.currentY + 1,
                            r: 3.5,
                            maxR: v.isMoving ? 15.0 : 11.0,
                            alpha: 0.78,
                            cyan: v.currentX >= 600
                        });
                    }
                }
            }
            if (nextRipples.length > 44) nextRipples.splice(0, nextRipples.length - 44);
            featureRoot.ripples = nextRipples;

            // 3. Tadpole Parade behind Caretaker Grrlgl (true arc-length spacing, stays squarely on the road!)
            var nanny = featureRoot.scene ? featureRoot.scene.getVillagerItem("grrlgl") : null;
            var nextTads = [];
            if (nanny && !nanny.isSleeping && nanny.visible) {
                var tr = featureRoot.grrlglTrail.slice();
                if (tr.length === 0 || Math.hypot(nanny.currentX - tr[0].x, nanny.currentY - tr[0].y) >= 2.5) {
                    tr.unshift({
                        x: nanny.currentX,
                        y: nanny.currentY,
                        dir: nanny.facingDirection,
                        swim: !!nanny.isSwimming
                    });
                    if (tr.length > 96) tr.length = 96;
                    featureRoot.grrlglTrail = tr;
                }
                var dataMod = featureRoot.scene ? featureRoot.scene.dataModule : null;
                var backX = (nanny.facingDirection === 1) ? 1 : ((nanny.facingDirection === 2) ? -1 : 0);
                var backY = (nanny.facingDirection === 0) ? -1 : ((nanny.facingDirection === 3) ? 1 : 0);
                if (backX === 0 && backY === 0) backX = -1;
                var stepPhase = Math.floor(featureRoot.animTime * 6.5);
                for (var ti = 0; ti < 4; ti++) {
                    var targetDist = 14 + ti * 13;
                    var acc = 0.0;
                    var pt = null;
                    for (var si = 1; si < tr.length; si++) {
                        var seg = Math.hypot(tr[si].x - tr[si - 1].x, tr[si].y - tr[si - 1].y);
                        if (acc + seg >= targetDist) {
                            var frac = seg > 0.001 ? (targetDist - acc) / seg : 0.0;
                            pt = {
                                x: tr[si - 1].x + (tr[si].x - tr[si - 1].x) * frac,
                                y: tr[si - 1].y + (tr[si].y - tr[si - 1].y) * frac,
                                dir: tr[si].dir,
                                swim: !!tr[si].swim
                            };
                            break;
                        }
                        acc += seg;
                    }
                    if (!pt) {
                        var tailPt = tr.length > 0 ? tr[tr.length - 1] : { x: nanny.currentX, y: nanny.currentY, dir: nanny.facingDirection, swim: !!nanny.isSwimming };
                        var rem = targetDist - acc;
                        var fx = tailPt.x + backX * rem;
                        var fy = tailPt.y + backY * rem;
                        if (dataMod && typeof dataMod.isWalkable === "function" && !tailPt.swim && !dataMod.isWalkable(fx, fy)) {
                            // Keep hatchlings on the nearest walkable boardwalk/road cell instead of over water
                            if (dataMod.isWalkable(tailPt.x, tailPt.y)) {
                                fx = tailPt.x;
                                fy = tailPt.y;
                            } else if (typeof dataMod.pushOutsideSolidProps === "function") {
                                var sn = dataMod.pushOutsideSolidProps(fx, fy);
                                fx = sn.x; fy = sn.y;
                            }
                        }
                        pt = { x: fx, y: fy, dir: tailPt.dir, swim: !!tailPt.swim };
                    }
                    var wig = Math.sin(featureRoot.animTime * 4.5 + ti * 1.4) * (nanny.isMoving ? 1.1 : 0.4);
                    var wx = pt.x + (pt.dir === 0 || pt.dir === 3 ? wig : 0);
                    var wy = pt.y + (pt.dir === 1 || pt.dir === 2 ? wig : 0);
                    if (!pt.swim && dataMod && typeof dataMod.isWalkable === "function" && !dataMod.isWalkable(wx, wy)) {
                        wx = pt.x;
                        wy = pt.y;
                    }
                    var moving = nanny.isMoving;
                    var fr = moving ? (((stepPhase + ti) % 2 === 0) ? 0 : 2) : 1;
                    nextTads.push({
                        x: wx,
                        y: wy,
                        dir: pt.dir,
                        frame: fr,
                        swim: !!pt.swim
                    });
                }
            } else {
                for (var pi = 0; pi < 4; pi++) {
                    var poolX = (pi < 2) ? 152 : 272;
                    var ang = featureRoot.animTime * 0.9 + pi * 1.6;
                    nextTads.push({
                        x: poolX + Math.cos(ang) * 18,
                        y: 194 + Math.sin(ang) * 7,
                        dir: (Math.sin(ang) > 0) ? 1 : 2,
                        frame: (Math.floor(featureRoot.animTime * 4 + pi) % 2 === 0) ? 0 : 2,
                        swim: true
                    });
                }
            }
            featureRoot.tadpoleStates = nextTads;

            // 4. Oracle Conch Rising Rune-Bubbles
            var nextBubs = [];
            for (var bi = 0; bi < featureRoot.conchBubbles.length; bi++) {
                var cb = featureRoot.conchBubbles[bi];
                cb.y -= cb.vy * dt;
                cb.alpha -= 0.24 * dt;
                if (cb.alpha > 0.04) nextBubs.push(cb);
            }
            if (Math.random() < (featureRoot.isDuskOrNight ? 0.30 : 0.12) && nextBubs.length < 14) {
                nextBubs.push({
                    x: 768 + (Math.random() - 0.5) * 18,
                    y: 636,
                    vy: 12 + Math.random() * 8,
                    r: (Math.random() < 0.45) ? 2 : 1,
                    alpha: 0.90,
                    wobble: Math.random() * 6.28
                });
            }
            featureRoot.conchBubbles = nextBubs;

            waterCanvas.requestPaint();
            glowCanvas.requestPaint();
        }
    }
}
