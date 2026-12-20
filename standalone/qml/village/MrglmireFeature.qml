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
        { x: 162, y: 252, dir: 2, frame: 1, swim: false },
        { x: 148, y: 252, dir: 2, frame: 0, swim: false },
        { x: 134, y: 252, dir: 2, frame: 2, swim: false },
        { x: 120, y: 252, dir: 2, frame: 1, swim: false }
    ]

    property real patrolCanoeX: 780.0
    property real patrolCanoeY: 836.0
    property int patrolCanoeDir: 1
    property int crabFrame: 0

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
        if (scene.bubble) {
            var nm = (vItem.villagerData && vItem.villagerData.name) ? vItem.villagerData.name : "Chieftain Rrlglug";
            scene.bubble.show(nm, "Tribal Rally!",
                rallied > 0
                    ? ("🐚 MRRGLGLGL! (" + rallied + " nearby finfolk cheer across the planks!)")
                    : "🐚 MRRGLGLGL! The cove echoes back from bog to beach!",
                vItem.currentX, vItem.currentY);
        }
        return true;
    }

    Component.onCompleted: {
        if (scene && scene.worldLayer) {
            waterCanvas.parent = scene.worldLayer;
            glowCanvas.parent = scene.worldLayer;
            mooredCanoe.parent = scene.worldLayer;
            lagoonCanoe.parent = scene.worldLayer;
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
            var swell = Math.sin(t * 0.9) * 2.4;
            var tideShift = featureRoot.tideLevel * 10.5 + swell;

            // A. Living Tide along the Northern Mainland Beach Coastline (x: 1036..1532)
            for (var bx = 1036; bx < 1532; bx += 6) {
                if (bx >= 1078 && bx <= 1108) continue; // skip under Sea-Stack rope bridge landing
                if (bx >= 1272 && bx <= 1320) continue; // skip coastal rock outcrop
                if (bx >= 1476) continue;               // skip NE headland rock
                var baseSurfY = 206.0 + 18.0 * Math.sin((bx - 960.0) / 95.0) - 0.055 * Math.max(0.0, bx - 960.0);
                var waveLocal = Math.sin(bx * 0.055 + t * 1.6) * 2.2;
                var reachY = Math.round(baseSurfY + Math.max(0.0, tideShift + waveLocal));
                var startY = Math.round(baseSurfY - 1);
                if (reachY > startY) {
                    ctx.fillStyle = "rgba(134, 112, 74, 0.34)";
                    ctx.fillRect(bx, startY, 6, reachY - startY + 3);
                    ctx.fillStyle = night ? "rgba(42, 188, 208, 0.36)" : "rgba(68, 198, 212, 0.42)";
                    ctx.fillRect(bx, startY, 6, reachY - startY);
                }
                if (((bx + Math.floor(t * 8)) % 12) < 9) {
                    ctx.fillStyle = night ? "rgba(104, 252, 246, 0.72)" : "rgba(236, 252, 255, 0.78)";
                    ctx.fillRect(bx, reachY, 5, 2);
                }
            }

            // B. Living Tide along the Continuous Estuary Sandy Shoreline (y: 256..856)
            for (var ly = 256; ly < 856; ly += 8) {
                if (ly >= 320 && ly <= 396) continue; // skip under hut_tide_1 stilts
                if (ly >= 426 && ly <= 460) continue; // skip under Main Boardwalk Spine
                if (ly >= 490 && ly <= 586) continue; // skip under hut_reef_1 & Reefclaw deck
                if (ly >= 642 && ly <= 670) continue; // skip under Estuary East Bridge
                if (ly >= 730 && ly <= 814) continue; // skip under Twin Canoe Dock & Shipwreck walk
                var baseEstX = 1018.0 - 36.0 * Math.sin((ly - 210.0) / 145.0) + (ly > 520 ? (ly - 520.0) * 0.22 : 0.0);
                var reachX = Math.round(baseEstX + Math.max(0.0, tideShift * 0.70 + Math.sin(ly * 0.06 + t * 1.3) * 1.8));
                var startX = Math.round(baseEstX - 1);
                if (reachX > startX) {
                    ctx.fillStyle = night ? "rgba(48, 198, 214, 0.30)" : "rgba(74, 202, 214, 0.36)";
                    ctx.fillRect(startX, ly, reachX - startX, 7);
                    ctx.fillStyle = night ? "rgba(112, 252, 246, 0.58)" : "rgba(232, 250, 252, 0.62)";
                    ctx.fillRect(reachX, ly + 1, 2, 5);
                }
            }

            // C. Warm Fenced Mud Spawning Pool Bubbles (152, 194) & (272, 194)
            var pools = [{ x: 152, y: 194 }, { x: 272, y: 194 }];
            for (var p = 0; p < pools.length; p++) {
                for (var b = 0; b < 3; b++) {
                    var ph = (t * 0.85 + p * 1.7 + b * 2.1) % 2.4;
                    var br = Math.round(1 + ph * 2.2);
                    var bx2 = Math.round(pools[p].x + Math.sin(p * 3 + b * 2.3) * 22);
                    var by2 = Math.round(pools[p].y + Math.cos(p * 2 + b * 1.9) * 10);
                    ctx.strokeStyle = "rgba(186, 154, 104, " + Math.max(0, (0.72 - ph * 0.28)).toFixed(2) + ")";
                    ctx.lineWidth = 1;
                    ctx.strokeRect(bx2 - br, by2 - Math.max(1, Math.round(br * 0.6)), br * 2, Math.max(2, Math.round(br * 1.2)));
                }
            }

            // D. Swim Shortcut, WASD Swim & Canoe Expanding Water Ripples
            var rips = featureRoot.ripples;
            for (var i = 0; i < rips.length; i++) {
                var rp = rips[i];
                if (rp.alpha <= 0.02) continue;
                var rx = Math.round(rp.r);
                var ry = Math.max(2, Math.round(rp.r * 0.52));
                if (night) {
                    ctx.strokeStyle = "rgba(92, 252, 244, " + (rp.alpha * 0.92).toFixed(2) + ")";
                } else if (rp.cyan) {
                    ctx.strokeStyle = "rgba(218, 250, 255, " + (rp.alpha * 0.80).toFixed(2) + ")";
                } else {
                    ctx.strokeStyle = "rgba(168, 198, 132, " + (rp.alpha * 0.72).toFixed(2) + ")";
                }
                ctx.lineWidth = 1;
                ctx.beginPath();
                ctx.ellipse(Math.round(rp.x) - rx, Math.round(rp.y) - ry, rx * 2, ry * 2);
                ctx.stroke();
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

            // A. Rising cyan glyph-bubbles from the Oracle Conch Sanctuary (768, 638)
            var bubs = featureRoot.conchBubbles;
            for (var i = 0; i < bubs.length; i++) {
                var cb = bubs[i];
                var bx = Math.round(cb.x + Math.sin(t * 2.2 + cb.wobble) * 4.0);
                var by = Math.round(cb.y);
                var al = cb.alpha * (featureRoot.isDuskOrNight ? 0.95 : 0.48);
                ctx.fillStyle = "rgba(96, 250, 246, " + (al * 0.35).toFixed(2) + ")";
                ctx.fillRect(bx - cb.r, by - cb.r, cb.r * 2 + 1, cb.r * 2 + 1);
                ctx.fillStyle = "rgba(210, 255, 252, " + al.toFixed(2) + ")";
                ctx.fillRect(bx - 1, by - 1, 2, 2);
            }

            // B. Emerald potion bubbles rising from Wartgl's Swamp Alchemy Cauldron (172, 334)
            for (var c = 0; c < 3; c++) {
                var cph = (t * 0.95 + c * 1.1) % 2.2;
                var cxp = Math.round(172 + Math.sin(t * 2.0 + c * 2.4) * 5);
                var cyp = Math.round(334 - cph * 9);
                ctx.fillStyle = "rgba(154, 255, 112, " + Math.max(0, (0.78 - cph * 0.34)).toFixed(2) + ")";
                ctx.fillRect(cxp, cyp, 2, 2);
            }

            // C. Gentle driftwood smoke puffs drifting from Skrrk's Beach Smokehouse Kiln chimney (1451, 250)
            for (var s = 0; s < 4; s++) {
                var sph = (t * 0.65 + s * 0.8) % 3.2;
                var sxp = Math.round(1451 + sph * 4.5 + Math.sin(t + s) * 2);
                var syp = Math.round(250 - sph * 8.5);
                var sr = 2 + Math.floor(sph);
                ctx.fillStyle = "rgba(226, 222, 214, " + Math.max(0, (0.42 - sph * 0.12)).toFixed(2) + ")";
                ctx.fillRect(sxp - Math.floor(sr * 0.5), syp - Math.floor(sr * 0.5), sr, sr);
            }

            // D. Bioluminescent spore motes above the Lantern-Fungus Terraces at dusk & night
            if (featureRoot.isDuskOrNight) {
                var groves = [
                    { x: 164, y: 684, c: "152, 255, 108" },
                    { x: 304, y: 678, c: "88, 250, 234" },
                    { x: 414, y: 684, c: "144, 252, 132" },
                    { x: 184, y: 792, c: "96, 250, 228" },
                    { x: 512, y: 778, c: "152, 255, 108" }
                ];
                for (var g = 0; g < groves.length; g++) {
                    var pulse = 0.35 + 0.45 * (0.5 + 0.5 * Math.sin(t * 1.9 + g * 1.6));
                    for (var m = 0; m < 3; m++) {
                        var mx = Math.round(groves[g].x + Math.sin(t * 0.9 + g * 2 + m * 2.1) * 16);
                        var my = Math.round(groves[g].y - 6 - ((t * 7 + m * 9 + g * 5) % 22));
                        ctx.fillStyle = "rgba(" + groves[g].c + ", " + pulse.toFixed(2) + ")";
                        ctx.fillRect(mx, my, 2, 2);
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
        Image {
            anchors.fill: parent
            source: Config.assetUrl("mrgl_canoe.png")
            smooth: false
        }
    }

    Item {
        id: lagoonCanoe
        x: Math.round(featureRoot.patrolCanoeX - 24)
        y: Math.round(featureRoot.patrolCanoeY - 14 + Math.sin(featureRoot.animTime * 2.1 + 1.0) * 1.5)
        width: 48; height: 24
        z: Math.round(featureRoot.patrolCanoeY)

        Image {
            anchors.fill: parent
            source: Config.assetUrl("mrgl_canoe.png")
            smooth: false
            mirror: featureRoot.patrolCanoeDir < 0
        }
        Item {
            x: 14; y: -10
            width: 24; height: 18
            clip: true
            scale: 1.0
            Image {
                source: Config.assetUrl("mrgl_reefclaw.png")
                smooth: false
                fillMode: Image.Pad
                x: -24
                y: -(featureRoot.patrolCanoeDir > 0 ? 2 : 1) * 24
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
            y: Math.round(st.y - 27 + (st.swim ? 6 : 0))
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
                        var lines = [
                            "🫧 Mrrgl-pip! Staying right in line behind Nanny Grrlgl!",
                            "🫧 Look at my stubby yellow back-spikes—almost a full-grown Mirefin!",
                            "🫧 *Splash!* I definitely didn't inhale Wartgl's glowing cauldron steam!"
                        ];
                        featureRoot.scene.bubble.show(
                            names[tadItem.index % 4],
                            "Tadpole Hatchling #" + (tadItem.index + 1),
                            lines[(tadItem.index + Math.floor(featureRoot.animTime)) % lines.length],
                            tadItem.st.x, tadItem.st.y
                        );
                    }
                }
            }
        }
    }

    // 5. Scuttling Reef Crabs across the Mainland Beach Coastline & Twin Canoe Dock
    Instantiator {
        model: [
            { baseX: 1164, baseY: 604, span: 26, speed: 0.75, phase: 0.0 },
            { baseX: 1334, baseY: 598, span: 34, speed: 0.62, phase: 2.1 },
            { baseX: 1032, baseY: 798, span: 22, speed: 0.88, phase: 4.0 },
            { baseX: 1396, baseY: 234, span: 28, speed: 0.70, phase: 1.2 }
        ]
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
        }
    }

    Timer {
        interval: 55
        running: featureRoot.simActive
        repeat: true
        onTriggered: {
            var dt = 0.055;
            featureRoot.animTime += dt;
            if (Math.floor(featureRoot.animTime * 5) % 2 !== featureRoot.crabFrame) {
                featureRoot.crabFrame = 1 - featureRoot.crabFrame;
            }

            // 1. Patrol Outrigger Canoe in the open South-Central Estuary Mouth (x: 748..922, y: 836)
            featureRoot.patrolCanoeX += featureRoot.patrolCanoeDir * 18.0 * dt;
            featureRoot.patrolCanoeY = 836.0 + Math.sin(featureRoot.patrolCanoeX * 0.03) * 4.0;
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

            // 3. Tadpole Parade behind Caretaker Grrlgl
            var nanny = featureRoot.scene ? featureRoot.scene.getVillagerItem("grrlgl") : null;
            var nextTads = [];
            if (nanny && !nanny.isSleeping && nanny.visible) {
                var tr = featureRoot.grrlglTrail.slice();
                if (tr.length === 0 || Math.hypot(nanny.currentX - tr[0].x, nanny.currentY - tr[0].y) >= 3.5) {
                    tr.unshift({
                        x: nanny.currentX,
                        y: nanny.currentY,
                        dir: nanny.facingDirection,
                        swim: !!nanny.isSwimming
                    });
                    if (tr.length > 64) tr.length = 64;
                    featureRoot.grrlglTrail = tr;
                }
                var stepPhase = Math.floor(featureRoot.animTime * 6.5);
                for (var ti = 0; ti < 4; ti++) {
                    var sampleIdx = Math.min(tr.length - 1, (ti + 1) * 5);
                    var pt = tr.length > 0 ? tr[sampleIdx] : { x: nanny.currentX - (ti + 1) * 14, y: nanny.currentY, dir: 2, swim: false };
                    var wig = Math.sin(featureRoot.animTime * 4.5 + ti * 1.4) * 2.2;
                    var moving = nanny.isMoving || sampleIdx < (ti + 1) * 5;
                    var fr = moving ? (((stepPhase + ti) % 2 === 0) ? 0 : 2) : 1;
                    nextTads.push({
                        x: pt.x + (pt.dir === 0 || pt.dir === 3 ? wig : 0),
                        y: pt.y + (pt.dir === 1 || pt.dir === 2 ? wig : 0),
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
