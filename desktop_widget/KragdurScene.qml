import QtQuick
import "VillageConfig.js" as Config
import "KragdurData.js" as KragData
import "KragdurDepthData.js" as DepthData

// Village 4 (Kragdûr Hold) — Extends BaseVillageScene.
// Zero duplicated camera, snow, depth-slice, dialogue, delivery, lamplighting, or possession logic.
BaseVillageScene {
    id: root

    biomeId: "kragdur"
    dataModule: KragData
    depthData: DepthData
    villagerRepeater: kragRepeater
    dialogueDirector: kragDialogue
    hasMineCutaway: true
    mountainMaskFn: function(mx, my) { return KragData.isInsideMountain(mx, my); }

    readonly property bool isNightMineShift: (root.currentHour >= 22 || root.currentHour < 2)
    readonly property bool minesOnShift: (root.currentHour >= 8 && root.currentHour < 18) || root.isNightMineShift
    property real vehicleClock: 0.0
    property real minecartU: 0.35

    ambientButterflies: [
        { x: 642, y: 314, rx: 22, ry: 12, speed: 0.9, phase: 0.4 },
        { x: 960, y: 520, rx: 26, ry: 14, speed: 0.8, phase: 2.1 }
    ]
    ambientSongbirds: [
        { x: 722, y: 344, col: 0, row: 0, hopRange: 10, phase: 0.5 },
        { x: 1026, y: 728, col: 1, row: 0, hopRange: 12, phase: 1.9 }
    ]
    ambientPixelFx: [
        { name: "crystal_shard", x: 1248, y: 184, scale: 0.38, opacity: 0.85, offset: 0 },
        { name: "crystal_shard", x: 1188, y: 196, scale: 0.28, opacity: 0.72, mirrorX: true, offset: 11 }
    ]

    snowExtraEntitiesFn: function() {
        var out = [];
        for (var i = 0; i < sheepRepeater.count; i++) {
            var s = sheepRepeater.itemAt(i);
            if (s && s.visible) out.push({ key: "ks_" + i, x: s.currentX, y: s.currentY, r: 4.5, step: 3.6 });
        }
        for (var j = 0; j < muleRepeater.count; j++) {
            var m = muleRepeater.itemAt(j);
            if (m && m.visible) out.push({ key: "km_" + j, x: m.currentX, y: m.currentY, r: 5.5, step: 3.8 });
        }
        if (typeof cragGoat !== "undefined" && cragGoat && cragGoat.visible) {
            out.push({ key: "kcg_0", x: cragGoat.currentX, y: cragGoat.currentY, r: 4.0, step: 3.4 });
        }
        for (var k = 0; k < kragVisitorRepeater.count; k++) {
            var vis = kragVisitorRepeater.itemAt(k);
            if (vis && vis.visible) out.push({ key: "kv_" + k, x: vis.currentX, y: vis.currentY, r: 4.5, step: 3.6 });
        }
        return out;
    }

    onCustomPossessInteract: function(v) {
        if (Math.hypot(v.currentX - 724, v.currentY - 196) < 70) {
            root.toggleMineInteriorRequested();
            root.bubble.show("Gold Vault Portal", "Mountain Cutaway",
                root.showMineInterior ? "Mine cutaway open." : "Mountain face closed.",
                724, 196);
            return true;
        }
        if (Math.hypot(v.currentX - 352, v.currentY - 540) < 82) {
            kragActivities.ringLandmarkBell();
            return true;
        }
        return false;
    }

    // Vehicle clock (minecart & ore barge)
    Timer {
        interval: 60
        running: root.simRunning
        repeat: true
        onTriggered: {
            root.vehicleClock += 0.06;
            if (root.minesOnShift) {
                root.minecartU = 0.5 + 0.5 * Math.sin(root.vehicleClock * 0.28);
            }
        }
    }

    // Unified Dialogue, Meetup & Passing Micro-Emote Director
    VillageDialogueDirector {
        id: kragDialogue
        simRunning: root.simRunning
        villagerRepeater: kragRepeater
        dataModule: KragData
        weatherService: root.weatherService
        newsService: root.newsService
        ambientHub: root.ambientHub
        newsProbability: root.newsChance
        realmName: "Kragdûr"
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
        fireEmergency: root.hasActiveFire
        smiteOverlay: root.smiteOverlay
    }

    // Unified Supply-Chain Deliveries, Progressive Dusk Lamplighting, Sleeping Dimming & Landmark Horn
    VillageActivityDirector {
        id: kragActivities
        simRunning: root.simRunning
        sceneRoot: root
        villagerRepeater: kragRepeater
        lightingOverlay: kragLighting
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
        lamplighterId: "gob_wick"
        lamplightRoute: [
            { x: 140, y: 246, dir: 2 }, { x: 376, y: 246, dir: 2 }, { x: 568, y: 272, dir: 2 },
            { x: 724, y: 246, dir: 0 }, { x: 960, y: 246, dir: 2 }, { x: 1120, y: 246, dir: 2 },
            { x: 1038, y: 424, dir: 1 }, { x: 724, y: 424, dir: 1 }, { x: 376, y: 424, dir: 0 },
            { x: 426, y: 632, dir: 2 }, { x: 724, y: 606, dir: 2 }, { x: 1038, y: 606, dir: 0 }
        ]
        deliveryErrands: [
            { carrierId: "orin",   recipientId: "hrothgar", itemIcon: 2, lineCarrier: "Brought up a load of iron ingots from the West Adit, Hrothgar." },
            { carrierId: "helva",  recipientId: "thorv",    itemIcon: 1, lineCarrier: "Got the kitchen crate for the Mead Hall, Thorv." },
            { carrierId: "kelda",  recipientId: "valka",    itemIcon: 4, lineCarrier: "Here's the sorted crystal tray from the East Cavern, Valka." },
            { carrierId: "borik",  recipientId: "morran",   itemIcon: 2, lineCarrier: "Foundry finished those minecart axles, Mórran." },
            { carrierId: "kaeld",  recipientId: "sigrun",   itemIcon: 3, lineCarrier: "Dropped off the oak timbers for the waterwheel, Sigrún." }
        ]
        homeLightMap: ({
            thorv: "mead_hearth_w", hvedra: "mead_hearth_w", bofur: "mead_hearth_w",
            undin: "cot_1", sigrun: "cot_1", kaeld: "cot_1",
            dondar: "cot_2", helva: "cot_2",
            orik: "cot_3", aldis: "cot_3", orin: "cot_3",
            hrothgar: "cot_4", morran: "cot_4", borik: "cot_4",
            korgan: "cot_5", valka: "cot_5", kelda: "cot_5",
            havard: "cot_6", iorunn: "cot_6", vira: "cot_6",
            vermund: "cot_7", gerd: "cot_7", rurik: "cot_7",
            brevik: "cot_8", brenna: "cot_8", thrain: "cot_8",
            nado: "cot_9", dis: "cot_9", torg: "cot_9",
            thorgir: "cot_10", thri: "cot_10", balin: "cot_10",
            gannel: "cot_11", keldra: "cot_11", dori: "cot_11",
            runa: "cot_12", nissa: "cot_12", nori: "cot_12"
        })
        bellConfig: ({
            title: "Great Mead Hall Horn",
            role: "Kragdûr Shift Signal",
            x: 352, y: 520,
            lines: [
                "The bronze horn echoes across the fjord.",
                "Shift horn sounds. Time to tap the casks.",
                "Shift change at Kragdûr Hold. Drinks are waiting."
            ]
        })
    }

    worldContent: [
        // 1. Live Animated Mountain Cliff Waterfall, Plunge Mist, Mill-Flume & Spinning Waterwheel
        Canvas {
            id: waterfallAnim
            x: 806; y: 0; width: 118; height: 250; z: 242
            smooth: false
            antialiasing: false
            property real phase: 0.0

            Timer {
                interval: root.ecoActive ? 260 : (root.ultraActive ? 45 : 85)
                running: root.simRunning
                repeat: true
                onTriggered: {
                    waterfallAnim.phase += root.ecoActive ? 0.44 : (root.ultraActive ? 0.116 : 0.22);
                    waterfallAnim.requestPaint();
                }
            }

            onPaint: {
                var ctx = getContext("2d");
                ctx.clearRect(0, 0, width, height);
                var ph = waterfallAnim.phase;

                if (root.showMineInterior) {
                    ctx.fillStyle = "rgba(32, 126, 166, 0.44)";
                    ctx.beginPath(); ctx.moveTo(30, 0); ctx.lineTo(60, 0); ctx.lineTo(67, 212); ctx.lineTo(23, 212); ctx.closePath(); ctx.fill();
                    ctx.fillStyle = "rgba(74, 184, 214, 0.36)";
                    ctx.beginPath(); ctx.moveTo(34, 0); ctx.lineTo(56, 0); ctx.lineTo(62, 212); ctx.lineTo(28, 212); ctx.closePath(); ctx.fill();
                    ctx.fillStyle = "rgba(156, 232, 246, 0.24)";
                    ctx.beginPath(); ctx.moveTo(39, 0); ctx.lineTo(51, 0); ctx.lineTo(55, 212); ctx.lineTo(35, 212); ctx.closePath(); ctx.fill();
                }

                var ribbons = [
                    { dx: -10, sp: 14.5, len: 14, col: "rgba(186, 236, 246, 0.72)", w: 2 },
                    { dx:  -6, sp: 18.0, len: 18, col: "rgba(240, 252, 255, 0.85)", w: 2 },
                    { dx:  -2, sp: 16.0, len: 16, col: "rgba(218, 246, 252, 0.80)", w: 3 },
                    { dx:   2, sp: 20.0, len: 18, col: "rgba(246, 254, 255, 0.88)", w: 2 },
                    { dx:   6, sp: 15.5, len: 14, col: "rgba(186, 236, 246, 0.72)", w: 2 },
                    { dx:  10, sp: 17.0, len: 12, col: "rgba(226, 248, 254, 0.76)", w: 2 }
                ];
                for (var r = 0; r < ribbons.length; r++) {
                    var rb = ribbons[r];
                    ctx.fillStyle = rb.col;
                    var offset = (ph * rb.sp + r * 23) % 34;
                    for (var y = -16 + offset; y < 210; y += 34) {
                        var y0 = Math.max(0, Math.round(y));
                        var y1 = Math.min(212, Math.round(y + rb.len));
                        if (y1 <= y0) continue;
                        var spread = 1.0 + (y0 / 214.0) * 0.42;
                        var sx = Math.round(45 + rb.dx * spread + Math.sin(y0 * 0.08 + ph * 0.5) * 1.1);
                        ctx.fillRect(sx, y0, rb.w, y1 - y0);
                    }
                }

                if (!root.showMineInterior) {
                    ctx.fillStyle = "rgba(248, 254, 255, 0.86)";
                    for (var b = 0; b < 5; b++) {
                        ctx.fillRect(Math.round(35 + b * 5), Math.round(53 + ((ph * 9.0 + b * 4.5) % 12)), 2, 2);
                        ctx.fillRect(Math.round(33 + b * 6), Math.round(113 + ((ph * 10.5 + b * 3.7) % 12)), 2, 2);
                        ctx.fillRect(Math.round(32 + b * 6), Math.round(165 + ((ph * 11.0 + b * 2.9) % 12)), 2, 2);
                    }
                }

                // Crisp pixel-clustered plunge mist foam puffs + rising spray droplets
                for (var p = 0; p < 6; p++) {
                    var puff = Math.sin(ph * 1.8 + p * 1.15);
                    var bob = Math.round(Math.abs(puff) * 2.0);
                    var px = Math.round(28 + p * 7 + puff * 1.2);
                    var py = Math.round(212 + (p % 2) * 2 - bob);
                    var rad = 4 + (p % 3) + (puff > 0.25 ? 1 : 0);
                    var alphaBase = (0.62 + 0.24 * Math.abs(puff)).toFixed(2);
                    // Lower & mid pale aqua pixel cluster (#c4eef8)
                    ctx.fillStyle = "rgba(196, 238, 248, " + alphaBase + ")";
                    ctx.fillRect(px - rad - 1, py + 1, rad * 2 + 2, 2);
                    ctx.fillRect(px - rad, py - 1, rad * 2, 2);
                    var topHalf = Math.max(2, rad - 2);
                    ctx.fillRect(px - topHalf, py - 3, topHalf * 2, 2);
                    // Bright white stepped foam crest (#f4fcff)
                    ctx.fillStyle = "rgba(244, 252, 255, " + (0.76 + 0.20 * Math.abs(puff)).toFixed(2) + ")";
                    var crestW = Math.max(4, rad * 2 - 4);
                    ctx.fillRect(px - rad + 2, py - 2, crestW, 2);
                    if (puff > -0.25) {
                        var capHalf = Math.max(1, rad - 3);
                        ctx.fillRect(px - capHalf, py - 4, capHalf * 2, 2);
                    }
                    // Subtle waterline foam dashes below puff
                    ctx.fillStyle = "rgba(196, 238, 248, 0.58)";
                    ctx.fillRect(px - rad + 1, py + 3, 4, 1);
                    ctx.fillRect(px + rad - 4, py + 3, 3, 1);
                }
                // Rising pixel spray droplets from plunge base
                for (var sd = 0; sd < 8; sd++) {
                    var su = (ph * 0.85 + sd * 0.13) % 1.0;
                    var sdx = Math.round(25 + (sd * 6) % 41 + Math.sin(ph * 1.4 + sd) * 1.5);
                    var sdy = Math.round(210 - su * (10 + (sd % 3) * 4));
                    var sz = (sd % 3 === 0 && su < 0.65) ? 2 : 1;
                    ctx.fillStyle = (sd % 2 === 0)
                        ? "rgba(244, 252, 255, " + (0.90 * (1.0 - su)).toFixed(2) + ")"
                        : "rgba(196, 238, 248, " + (0.85 * (1.0 - su)).toFixed(2) + ")";
                    ctx.fillRect(sdx, sdy, sz, sz);
                }

                ctx.fillStyle = "rgba(238, 252, 255, 0.85)";
                for (var f = 0; f < 4; f++) {
                    var fu = (ph * 0.65 + f * 0.25) % 1.0;
                    ctx.fillRect(Math.round(57 + fu * 30), Math.round(182 + fu * 7), 4, 2);
                }

                // Pixel-crisp stepped timber waterwheel (pure integer fillRect, no ctx.rotate/arc/lineTo)
                var wcx = 86, wcy = 213;
                var wheelAng = ph * 0.52;

                // 1) Dark recessed mill-pit backing (stepped pixel disc r=19, flush with inner rim)
                ctx.fillStyle = "#1a3042";
                for (var bdy = -19; bdy <= 19; bdy++) {
                    var hw = Math.floor(Math.sqrt(361 - bdy * bdy));
                    ctx.fillRect(wcx - hw, wcy + bdy, hw * 2 + 1, 1);
                }

                // 2) 8 stepped wooden spokes (solid inverse-projected shadow + oak beam, zero diagonal gaps)
                for (var sp = 0; sp < 8; sp++) {
                    var ang = wheelAng + sp * (Math.PI / 4.0);
                    var ca = Math.cos(ang), sa = Math.sin(ang);
                    var litSpoke = (ca < 0.45 && sa < 0.35);
                    for (var sdy = -20; sdy <= 20; sdy++) {
                        for (var sdx = -20; sdx <= 20; sdx++) {
                            var projR = sdx * ca + sdy * sa;
                            if (projR < 5.0 || projR > 19.6) continue;
                            var projT = -sdx * sa + sdy * ca;
                            if (projT < -1.1 || projT > 1.55) continue;
                            if (projT > 0.75) {
                                ctx.fillStyle = "#382018";
                            } else if (litSpoke && projT < -0.25 && projR > 7.5 && projR < 17.5 && (Math.floor(projR) % 3 === 0)) {
                                ctx.fillStyle = "#dfb080";
                            } else {
                                ctx.fillStyle = litSpoke ? "#c88e5c" : "#9c683e";
                            }
                            ctx.fillRect(wcx + sdx, wcy + sdy, 1, 1);
                        }
                    }
                }

                // 3) Outer pixel-stepped wooden rim (r=19..24.5 with dark outline & upper-left wet highlight)
                for (var rdy = -24; rdy <= 24; rdy++) {
                    for (var rdx = -24; rdx <= 24; rdx++) {
                        var d2 = rdx * rdx + rdy * rdy;
                        if (d2 < 361 || d2 > 600) continue;
                        if (d2 < 400 || d2 >= 552) {
                            ctx.fillStyle = "#382018";
                        } else if (rdx + rdy < -11 && rdy < 5 && rdx < 6 && d2 >= 432 && d2 < 508) {
                            ctx.fillStyle = "#a8744e";
                        } else if (rdx + rdy > 16) {
                            ctx.fillStyle = "#5a3522";
                        } else {
                            ctx.fillStyle = "#7c4c30";
                        }
                        ctx.fillRect(wcx + rdx, wcy + rdy, 1, 1);
                    }
                }

                // 4) 8 chunky wooden paddle buckets mounted on the outer rim (inverse-projected, zero gaps)
                for (var bk = 0; bk < 8; bk++) {
                    var bang = wheelAng + bk * (Math.PI / 4.0);
                    var bca = Math.cos(bang), bsa = Math.sin(bang);
                    var bcx = Math.round(bca * 23.0), bcy = Math.round(bsa * 23.0);
                    var isWetFall = (bca > 0.15 && bsa > -0.45);
                    for (var pdy = -4; pdy <= 4; pdy++) {
                        for (var pdx = -4; pdx <= 4; pdx++) {
                            var rx = bcx + pdx, ry = bcy + pdy;
                            var pr = rx * bca + ry * bsa;
                            var pt = -rx * bsa + ry * bca;
                            if (pr < 20.6 || pr > 25.4 || pt < -2.4 || pt > 2.4) continue;
                            var bx = wcx + rx, by = wcy + ry;
                            if (bx < 0 || by < 0 || bx >= width || by >= height) continue;
                            if (Math.abs(pt) > 1.65 || pr < 21.3 || pr > 24.7) {
                                ctx.fillStyle = "#382018";
                            } else if (pr > 23.6 && pt < 0.0) {
                                ctx.fillStyle = "#dfb080";
                            } else if (pt < -0.25) {
                                ctx.fillStyle = "#c88e5c";
                            } else {
                                ctx.fillStyle = "#9c683e";
                            }
                            ctx.fillRect(bx, by, 1, 1);
                        }
                    }
                    // Water foam glint catching inside descending right-side paddles
                    if (isWetFall) {
                        var wx = Math.round(wcx + bca * 23.0 + bsa);
                        var wy = Math.round(wcy + bsa * 23.0 - bca);
                        ctx.fillStyle = (bk % 2 === 0) ? "#f4fcff" : "#c4eef8";
                        ctx.fillRect(wx, wy, 2, 1);
                    }
                }

                // 5) Octagonal pixel iron hub + steel specular + brass center axle bolt
                ctx.fillStyle = "#343a44";
                ctx.fillRect(wcx - 2, wcy - 5, 5, 11);
                ctx.fillRect(wcx - 4, wcy - 4, 9, 9);
                ctx.fillRect(wcx - 5, wcy - 3, 11, 7);
                ctx.fillStyle = "#56606e";
                ctx.fillRect(wcx - 2, wcy - 4, 5, 9);
                ctx.fillRect(wcx - 3, wcy - 3, 7, 7);
                ctx.fillRect(wcx - 4, wcy - 2, 9, 5);
                // Lower-right iron bevel shade
                ctx.fillStyle = "#434b57";
                ctx.fillRect(wcx - 1, wcy + 3, 4, 1);
                ctx.fillRect(wcx + 1, wcy + 2, 3, 1);
                ctx.fillRect(wcx + 3, wcy + 1, 1, 1);
                // Upper-left specular steel highlight & dark rim rivets
                ctx.fillStyle = "#9aa6b4";
                ctx.fillRect(wcx - 2, wcy - 3, 2, 1);
                ctx.fillRect(wcx - 3, wcy - 2, 2, 1);
                ctx.fillRect(wcx - 3, wcy - 1, 1, 2);
                ctx.fillStyle = "#343a44";
                ctx.fillRect(wcx - 3, wcy, 1, 1);
                ctx.fillRect(wcx + 3, wcy, 1, 1);
                ctx.fillRect(wcx, wcy - 3, 1, 1);
                ctx.fillRect(wcx, wcy + 3, 1, 1);
                // Brass center axle bolt (#d8b454)
                ctx.fillStyle = "#d8b454";
                ctx.fillRect(wcx - 1, wcy - 1, 3, 3);
                ctx.fillStyle = "#f8e48c";
                ctx.fillRect(wcx - 1, wcy - 1, 1, 1);
                ctx.fillStyle = "#9e7b2b";
                ctx.fillRect(wcx, wcy + 1, 2, 1);

                // 6) Animated pixel water droplets flinging off lower-right paddles into mill race
                for (var wd = 0; wd < 6; wd++) {
                    var du = (ph * 0.95 + wd * 0.166) % 1.0;
                    var wdx = Math.round(wcx + 15 + (wd % 3) * 2 + du * (8 + (wd % 2) * 3));
                    var wdy = Math.round(wcy + 6 + (wd % 3) * 4 + du * du * 13 - du * 2);
                    if (wdx < width - 2 && wdy < height - 2) {
                        ctx.fillStyle = (wd % 2 === 0) ? "#f4fcff" : "#c4eef8";
                        ctx.fillRect(wdx, wdy, (wd % 3 === 0) ? 2 : 1, 2);
                    }
                }
                // Tiny mill-race splash ticks right under the lower-right wheel edge
                ctx.fillStyle = "rgba(196, 238, 248, 0.72)";
                var spOff = Math.round(Math.sin(ph * 2.6));
                ctx.fillRect(wcx + 16 + spOff, wcy + 21, 3, 1);
                ctx.fillRect(wcx + 21 - spOff, wcy + 23, 2, 1);
                ctx.fillRect(wcx + 12, wcy + 24, 3, 1);
            }
        },

        // 2. Animated Dungeon Braziers, Torches & Plaza Bonfire Flames
        Item {
            id: dungeonFireClock
            property int frame: 0
            Timer {
                interval: 135
                running: root.simRunning
                repeat: true
                onTriggered: dungeonFireClock.frame = (dungeonFireClock.frame + 1) % 6
            }
        },
        Repeater {
            model: [
                { cx: 58, by: 226, phase: 0 }, { cx: 446, by: 166, phase: 2 },
                { cx: 702, by: 126, phase: 1 }, { cx: 746, by: 126, phase: 4 }, { cx: 1272, by: 164, phase: 3 }
            ]
            delegate: Item {
                required property var modelData
                x: Math.round(modelData.cx - 16); y: Math.round(modelData.by - 36)
                width: 32; height: 36; z: 147; clip: true
                visible: root.showMineInterior
                Image {
                    source: Config.assetUrl("krag_dungeon_brazier.png")
                    smooth: false; fillMode: Image.Pad
                    x: -((dungeonFireClock.frame + modelData.phase) % 6) * 32
                }
            }
        },
        Repeater {
            model: [{ cx: 673, by: 192, phase: 0 }, { cx: 775, by: 192, phase: 3 }]
            delegate: Item {
                required property var modelData
                x: Math.round(modelData.cx - 12); y: Math.round(modelData.by - 32)
                width: 24; height: 32; z: 222; clip: true
                visible: !root.showMineInterior
                Image {
                    source: Config.assetUrl("krag_dungeon_torch.png")
                    smooth: false; fillMode: Image.Pad
                    x: -((dungeonFireClock.frame + modelData.phase) % 6) * 24
                }
            }
        },
        Repeater {
            model: [{ cx: 141, by: 209, zVal: 249, phase: 1, hideInMine: true }, { cx: 479, by: 368, zVal: 368, phase: 4, hideInMine: false }]
            delegate: Item {
                required property var modelData
                visible: !(modelData.hideInMine && root.showMineInterior)
                x: Math.round(modelData.cx - 14); y: Math.round(modelData.by - 30)
                width: 28; height: 30; z: modelData.zVal; clip: true
                Image {
                    source: Config.assetUrl("craftpix_flame_lg.png")
                    smooth: false; fillMode: Image.Pad
                    x: -((dungeonFireClock.frame + modelData.phase) % 6) * 28
                }
            }
        },

        // 3. Underground & Surface Minecarts + Ore Trade Barge
        Image {
            source: Config.assetUrl("krag_minecart.png")
            smooth: false
            readonly property real u: root.minesOnShift ? (0.5 + 0.5 * Math.sin(root.vehicleClock * 0.24)) : 0.72
            x: Math.round(-12 + u * 524 - 14); y: 100; z: 177
            visible: root.showMineInterior
        },
        Image {
            source: Config.assetUrl("krag_minecart.png")
            smooth: false
            readonly property real u: root.minecartU
            readonly property real posX: u < 0.06 ? 254.0 : (u < 0.30 ? (Math.pow(1 - (u - 0.06) / 0.24, 2) * 254.0 + 2 * (1 - (u - 0.06) / 0.24) * ((u - 0.06) / 0.24) * 254.0 + Math.pow((u - 0.06) / 0.24, 2) * 316.0) : (316.0 + ((u - 0.30) / 0.70) * 236.0))
            readonly property real posY: u < 0.06 ? (204.0 + (u / 0.06) * 8.0) : (u < 0.30 ? (Math.pow(1 - (u - 0.06) / 0.24, 2) * 212.0 + 2 * (1 - (u - 0.06) / 0.24) * ((u - 0.06) / 0.24) * 244.0 + Math.pow((u - 0.06) / 0.24, 2) * 244.0) : 244.0)
            x: Math.round(posX - 14); y: Math.round(posY - 14); z: 246
        },
        Item {
            id: oreBargeGroup
            width: 68; height: 36; z: 820
            readonly property real driftFreq: root.minesOnShift ? 0.22 : 0.15
            readonly property real driftAmp: root.minesOnShift ? 26.0 : 3.0
            readonly property real drift: Math.sin(root.vehicleClock * driftFreq) * driftAmp
            readonly property bool movingRight: Math.cos(root.vehicleClock * driftFreq) >= 0.0
            readonly property int shimmerShift: Math.round(Math.sin(root.vehicleClock * 2.1))
            x: Math.round(752 + drift)
            y: Math.round(814 + Math.sin(root.vehicleClock * 1.4) * (root.minesOnShift ? 2.5 : 1.0))

            // Stepped pixel dark water contact shadow underneath hull (sprite hull bottom: y=28, x=12..56)
            Rectangle { x: 10; y: 28; width: 48; height: 2; color: "#0d1f2d"; opacity: 0.56; antialiasing: false }
            Rectangle { x: 14; y: 30; width: 40; height: 1; color: "#0d1f2d"; opacity: 0.36; antialiasing: false }
            Rectangle { x: 19; y: 31; width: 30; height: 1; color: "#0d1f2d"; opacity: 0.20; antialiasing: false }

            // Animated pixel wake / ripple dashes trailing behind the stern
            Repeater {
                model: [
                    { dy: 27, w: 6, speed: 1.0, phase: 0.00, baseAlpha: 0.52 },
                    { dy: 29, w: 5, speed: 1.0, phase: 0.34, baseAlpha: 0.44 },
                    { dy: 31, w: 4, speed: 1.0, phase: 0.68, baseAlpha: 0.34 }
                ]
                delegate: Rectangle {
                    required property var modelData
                    readonly property real wakeSpan: root.minesOnShift ? 15.0 : 6.0
                    readonly property real u: (root.vehicleClock * (root.minesOnShift ? 1.5 : 0.6) * modelData.speed + modelData.phase) % 1.0
                    readonly property int trailPx: Math.round(u * wakeSpan)
                    x: oreBargeGroup.movingRight ? (7 - trailPx - modelData.w) : (61 + trailPx)
                    y: modelData.dy + Math.round(Math.sin(u * Math.PI * 2.0) * 0.6)
                    width: Math.max(2, modelData.w - Math.round(u * 2))
                    height: 1
                    color: modelData.dy === 29 ? "#f4fcff" : "#a8e4f4"
                    opacity: modelData.baseAlpha * (1.0 - u) * (root.minesOnShift ? 1.0 : 0.65)
                    antialiasing: false
                }
            }

            Image {
                source: Config.assetUrl("krag_ore_barge.png")
                smooth: false
            }

            // Subtle pixel waterline reflection highlight along hull seam
            Rectangle { x: 15 + oreBargeGroup.shimmerShift; y: 29; width: 12; height: 1; color: "#a4e4f4"; opacity: 0.44; antialiasing: false }
            Rectangle { x: 31 - oreBargeGroup.shimmerShift; y: 29; width: 10; height: 1; color: "#dcf6fc"; opacity: 0.36; antialiasing: false }
            Rectangle { x: 45 + oreBargeGroup.shimmerShift; y: 29; width: 8; height: 1; color: "#a4e4f4"; opacity: 0.34; antialiasing: false }
            Rectangle { x: 24 + oreBargeGroup.shimmerShift; y: 31; width: 8; height: 1; color: "#60483e"; opacity: 0.24; antialiasing: false }
            Rectangle { x: 22 - oreBargeGroup.shimmerShift; y: 32; width: 18; height: 1; color: "#7ecae0"; opacity: 0.20; antialiasing: false }

            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: root.bubble.show("Kragdûr Ore Barge", "Lake Trade Vessel", "Loaded with iron and quartz for Widgetwick Pier.", 768, 804)
            }
        },

        MouseArea {
            x: 444; y: 332; width: 68; height: 60; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Central Plaza Brazier", "Kragdûr Square", "Stoked the anthracite coals — warm amber light fills the terrace.", 478, 362)
        },
        MouseArea {
            x: 866; y: 148; width: 68; height: 84; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Waterwheel Stamp-Mill", "Beor Waterfall", "Snowmelt drives the oak wheel steady, crushing fresh ore seams.", 898, 186)
        },
        MouseArea {
            x: 816; y: 336; width: 96; height: 82; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Hearth Bakery", "Rúna's Ovens", "Mushroom pies and rye oatcakes cooling beside the brick flue.", 864, 376)
        },
        MouseArea {
            x: 1068; y: 318; width: 138; height: 102; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Council Hall", "Hold Archives", "Iron-bound ledgers track every ingot shipped across the fjord.", 1137, 366)
        },
        MouseArea {
            x: 1272; y: 318; width: 134; height: 102; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Assay Office", "Crystal Scales", "Sorting glowing cyan quartz and violet amethyst inclusions.", 1340, 366)
        },
        MouseArea {
            x: 192; y: 756; width: 108; height: 74; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Hold Brewery", "Copper Vats", "Honey-mead and stout aging in oak barrels for the Mead Hall.", 246, 792)
        },
        // 4. Deep Underground Miners (visible when Mountain Cutaway is open)
        Repeater {
            model: KragData.DEEP_MINERS
            delegate: Item {
                required property var modelData
                required property int index
                readonly property bool shiftNow: root.minesOnShift
                readonly property real mx: shiftNow ? modelData.x : modelData.restX
                readonly property real my: shiftNow ? modelData.y : modelData.restY
                property int swingFrame: 0
                x: Math.round(mx - 20); y: Math.round(my - 32)
                width: 40; height: 40; z: 200 + Math.round(my)
                visible: root.showMineInterior
                Behavior on x { NumberAnimation { duration: 600; easing.type: Easing.InOutQuad } }
                Behavior on y { NumberAnimation { duration: 600; easing.type: Easing.InOutQuad } }

                Timer {
                    interval: 210 + (index * 37) % 110
                    running: root.simRunning && root.showMineInterior && shiftNow
                    repeat: true
                    onTriggered: swingFrame = (swingFrame + 1) % 3
                }
                Item {
                    width: 32; height: 32; scale: Config.VILLAGER_SCALE; transformOrigin: Item.Bottom
                    anchors.horizontalCenter: parent.horizontalCenter; anchors.bottom: parent.bottom
                    clip: true
                    Image {
                        source: modelData.sprite
                        x: -(shiftNow ? swingFrame : 0) * 32
                        y: -(shiftNow ? modelData.dir : 0) * 32
                        smooth: false
                    }
                }
                MouseArea {
                    anchors.fill: parent; cursorShape: Qt.PointingHandCursor
                    onClicked: root.bubble.show(modelData.name, modelData.role + (shiftNow ? (root.isNightMineShift ? " · Night Shift" : " · Deep Shift") : " · Break"),
                        shiftNow ? "Working the deep ore seams." : "Taking a breather by the lanterns.", mx, my)
                }
            }
        },

        // 5. Interactive Landmarks (Mine Portal Cutaway + Mead Hall Horn + Crystal Cavern + Blast Foundry)
        MouseArea {
            x: 688; y: 158; width: 72; height: 52; z: 215; cursorShape: Qt.PointingHandCursor
            onClicked: root.toggleMineInteriorRequested()
        },
        MouseArea {
            x: 244; y: 492; width: 280; height: 112; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: kragActivities.ringLandmarkBell()
        },
        MouseArea {
            x: 1150; y: 156; width: 196; height: 64; z: 215; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Crystal Arch Cavern", "Luminescent Seam", "Cyan and violet quartz runs along the eastern ridge.", 1248, 186)
        },
        MouseArea {
            x: 170; y: 322; width: 162; height: 96; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Grand Blast Foundry", "Clan Hearth", "Molten iron poured for tools and minecart rails.", 252, 360)
        },

        // 6. Latrines & Livestock
        VillageLatrine { style: "kragdur"; doorX: 76; doorY: 424; villagerRepeater: kragRepeater; simRunning: root.simRunning; sendFn: function(v, dx, dy) { v.goToSpot(dx, dy, 3, false, false, ""); } },
        VillageLatrine { style: "kragdur"; doorX: 1444; doorY: 514; villagerRepeater: kragRepeater; simRunning: root.simRunning; sendFn: function(v, dx, dy) { v.goToSpot(dx, dy, 3, false, false, ""); } },

        Repeater {
            id: sheepRepeater
            model: KragData.SHEEP
            delegate: KragdurLivestock {
                required property var modelData; required property int index
                kind: "goat"; animalName: modelData.name || "Flint"
                pastureX: modelData.x; pastureY: modelData.y; stallX: modelData.stallX; stallY: modelData.stallY
                animalIndex: index; simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
                onAnimalClicked: function(name, k, sx, sy) {
                    root.bubble.show(name, "Mountain Goat", "Baa! Chews tough ridge clover without blinking.", sx, sy);
                }
            }
        },
        GenericFauna {
            id: cragGoat
            faunaName: "Crag"; faunaRole: "Highland Cliff Kid"; spriteAsset: "krag_goat.png"
            minX: 1085; maxX: 1210; minY: 325; maxY: 365; currentX: 1146; currentY: 344
            moveSpeed: 18.0; shelterOnRain: true
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            clickLines: ["Balances calmly on the crystal ridge ledge.", "Bleats cheerfully at the minecart whistle."]
            onFaunaClicked: function(n, r, l, sx, sy) { root.bubble.show(n, r, l, sx, sy); }
        },
        GenericFauna {
            faunaName: "Fjord-Wing"; faunaRole: "Fjord Sea-Bird"; spriteAsset: "animal_bird.png"
            minX: 690; maxX: 900; minY: 742; maxY: 808; currentX: 794; currentY: 774
            moveSpeed: 28.0; bobAmp: 2.5; shelterOnRain: true; shelterAtNight: true
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            clickLines: ["Glides alongside the incoming ore barge.", "Rides the cool spray rising off the fjord."]
            onFaunaClicked: function(n, r, l, sx, sy) { root.bubble.show(n, r, l, sx, sy); }
        },
        GenericFauna {
            faunaName: "Spark-Moth"; faunaRole: "Crystal Cavern Moth"; spriteAsset: "mycelin_moth.png"
            frameW: 16; frameH: 16; glowColor: "#4478eeff"
            minX: 1055; maxX: 1195; minY: 355; maxY: 425; currentX: 1126; currentY: 392
            moveSpeed: 20.0; bobAmp: 2.0; activeStartHour: 19; activeEndHour: 6; shelterOnRain: true
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            clickLines: ["Wings glint like chipped sapphire near the vein.", "Circles lazily between the glowing quartz spires."]
            onFaunaClicked: function(n, r, l, sx, sy) { root.bubble.show(n, r, l, sx, sy); }
        },
        Repeater {
            id: muleRepeater
            model: KragData.MULES
            delegate: KragdurLivestock {
                required property var modelData; required property int index
                kind: "mule"; animalName: modelData.name || "Anvil"
                pastureX: modelData.x; pastureY: modelData.y; stallX: modelData.stallX; stallY: modelData.stallY
                animalIndex: index + 4; simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
                onAnimalClicked: function(name, k, sx, sy) {
                    root.bubble.show(name, "Pack-Mule", "Snorts and stamps an iron shoe against the stone.", sx, sy);
                }
            }
        },

        // 7. All 50 Kragdûr Residents (now unified 1.25x scale + drag-and-drop + WASD possession + cargo!)
        Repeater {
            id: kragRepeater
            model: KragData.VILLAGERS
            delegate: KragdurVillager {
                required property var modelData
                required property int index
                villagerData: modelData
                villagerIndex: index
                simRunning: root.simRunning
                ecoActive: root.ecoActive
                showMineInterior: root.showMineInterior
                currentHour: root.currentHour
                currentMinute: root.currentMinute
                isRaining: root.isRaining
                isSnowing: root.isSnowing
                spreadDestinationFn: root.spreadDestination
                isUserHidden: root.isVillagerHidden(modelData.id)
                isAway: isUserHidden || !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway("kragdur", modelData.id))
                onClicked: function(data, sx, sy) {
                    var fc = root.fireClickLineFor(this);
                    if (fc) {
                        root.bubble.showEmergency(data.name, fc.role, fc.line, sx, sy, 3600);
                        return;
                    }
                    var lateNightIds = ["thorv", "hvedra", "brevik", "undin", "sigrun", "hrothgar", "vermund", "gob_wick"];
                    var isLateNightCompanion = (root.currentHour >= 23 || root.currentHour < 5) && !isSleeping && lateNightIds.indexOf(data.id) >= 0;
                    if (data.id === "vermund") {
                        var vMsg = isLateNightCompanion
                            ? "Still awake? Good, the gatehouse likes company. Checking fresh free PC game drops from the lowland caravans..."
                            : "Gatehouse Scout Report: Checking fresh free PC game drops from the lowland caravans...";
                        root.bubble.show(data.name, data.role + " · Gate Dispatch", vMsg, sx, sy);
                        root.scoutClicked(data);
                        return;
                    }
                    if (isSleeping) {
                        root.bubble.show(data.name, data.role + " · Sleeping", "z Z z... Fast asleep in Kragdûr's stone halls.", sx, sy);
                    } else if (isLateNightCompanion) {
                        var nightPool = [
                            "The deep seams don't know night from day.",
                            "Pull up a stool. The mead's still warm.",
                            "Still awake? Good, the forge likes company.",
                            "Granite holds the hearth's warmth till dawn. Glad you're up with us.",
                            "A quiet shift, steady lanterns, and a warm mug. Can't ask for more."
                        ];
                        root.bubble.show(data.name, data.role + " · Late Night", nightPool[Math.floor(Math.random() * nightPool.length)], sx, sy);
                    } else {
                        var pool = data.thoughts || ["Barûk Khazâd. Rich iron ore today."];
                        root.bubble.show(data.name, data.role, pool[Math.floor(Math.random() * pool.length)], sx, sy);
                    }
                }
                onHoveredChanged: function(v, hov) {
                    if (hov) root.hoveredVillager = v;
                    else if (root.hoveredVillager === v) root.hoveredVillager = null;
                }
            }
        },

        // 8. Visiting Traders from Neighboring Realms
        Repeater {
            id: kragVisitorRepeater
            model: (root.travelService && root.travelService.version >= 0) ? root.travelService.visitorsFor("kragdur") : []
            delegate: VillageVisitor {
                required property var modelData
                tripData: modelData
                travelService: root.travelService
                simRunning: root.simRunning
                originLabel: root.travelService ? root.travelService.realmLabel(modelData.origin) : "Neighboring Valley"
                entryPoint: ({ x: 760, y: 740 })
                pathFn: function(a, b) { return KragData.findPath(a.x, a.y, b.x, b.y); }
                onVisitorDeparted: function(trip) { if (root.travelService) root.travelService.completeTrip(trip.origin, trip.id); }
                tradeSpots: [{ x: 478, y: 382, dir: 3 }, { x: 704, y: 734, dir: 0 }, { x: 352, y: 560, dir: 3 }]
                onVisitorClicked: function(trip, sx, sy) {
                    var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                    var gossip = root.travelService ? root.travelService.getRealmGossip(trip.origin, root.weatherService) : "";
                    root.bubble.show(trip.name, trip.role + " · Visiting from " + org, trip.tradeLine + (gossip.length > 0 ? ("\n" + gossip) : ""), sx, sy);
                }
                onVisitorTradeChatter: function(trip, sx, sy) {
                    if (!root.bubble.active) {
                        var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                        root.bubble.show(trip.name, "Trading " + trip.goods + " · From " + org, trip.tradeLine, sx, sy);
                    }
                }
            }
        },

        // 8b. Nocturnal Critter (Y-sorted beneath lighting overlay)
        VillageNightCritter {
            id: nightBatSootwing
            critterName: "Sootwing"
            critterRole: "Mine-Mouth Bat"
            spriteAsset: "goblin_bat.png"
            frameW: 16
            frameH: 20
            moveSpeed: 30
            startHour: 20
            endHour: 6
            simRunning: root.simRunning
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            waypoints: [
                { x: 724, y: 210 },
                { x: 478, y: 340 },
                { x: 865, y: 330 },
                { x: 1248, y: 200 }
            ]
            clickLines: [
                "Drifting through the warm air by the mine portal.",
                "Circling the lit crystal arch.",
                "Soot-dusted wings resting near the brazier."
            ]
            onCritterClicked: function(n, r, l, sx, sy) {
                root.bubble.show(n, r, l, sx, sy);
            }
        },

        // 9. Unified Kragdûr Lighting Overlay (powered by BaseLightingOverlay!)
        KragdurLightingOverlay {
            id: kragLighting
            z: 1230
            simRunning: root.simRunning
            showRoofs: root.showRoofs
            showMineInterior: root.showMineInterior
            isCloudy: root.isCloudy
            isSnowing: root.isSnowing
            currentHour: root.currentHour
            currentMinute: root.currentMinute
            readonly property var watchItem: root.getVillagerItem("vermund")
            watchActive: !!(watchItem && watchItem.isNightWatch && !watchItem.isSleeping)
            watchX: watchItem ? watchItem.currentX : 724
            watchY: watchItem ? watchItem.currentY : 224
        }
    ]
}
