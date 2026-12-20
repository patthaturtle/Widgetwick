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

    readonly property bool minesOnShift: (root.currentHour >= 8 && root.currentHour < 18)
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
                root.showMineInterior ? "⛏️ Opening the deep caverns of Kragdûr!" : "⛰️ Sealing the granite mountain face.",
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
        newsProbability: root.newsChance
        realmName: "Kragdûr"
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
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
            { x: 140, y: 246, dir: 2 }, { x: 376, y: 246, dir: 2 }, { x: 562, y: 246, dir: 2 },
            { x: 724, y: 246, dir: 0 }, { x: 960, y: 246, dir: 2 }, { x: 1120, y: 246, dir: 2 },
            { x: 1038, y: 424, dir: 1 }, { x: 724, y: 424, dir: 1 }, { x: 376, y: 424, dir: 0 },
            { x: 426, y: 606, dir: 2 }, { x: 724, y: 606, dir: 2 }, { x: 1038, y: 606, dir: 0 }
        ]
        deliveryErrands: [
            { carrierId: "orin",   recipientId: "hrothgar", itemIcon: 2, lineCarrier: "⛏️ Fresh iron ingots from the West Adit for your blast furnace, Hrothgar!" },
            { carrierId: "helva",  recipientId: "thorv",    itemIcon: 1, lineCarrier: "🍺 Hauling fresh hearth provisions to the Great Mead Hall, Thorv!" },
            { carrierId: "kelda",  recipientId: "valka",    itemIcon: 4, lineCarrier: "💎 Sorted glow-crystals from the East Cavern for your cutting bench, Valka!" },
            { carrierId: "borik",  recipientId: "morran",   itemIcon: 2, lineCarrier: "🔧 Freshly tempered minecart axles straight from the foundry, Mórran!" },
            { carrierId: "kaeld",  recipientId: "sigrun",   itemIcon: 3, lineCarrier: "🪵 Heavy oak timbers for the stamp-mill waterwheel, Sigrún!" }
        ]
        homeLightMap: ({
            thorv: "mead_hearth_w", hvedra: "mead_hearth_e", hrothgar: "cot_1",
            undin: "cot_2", sigrun: "cot_3", orik: "cot_4", aldis: "cot_5",
            morran: "cot_6", korgan: "cot_7", valka: "cot_8", helva: "cot_9",
            dondar: "cot_10", kaeld: "cot_11", borik: "cot_12"
        })
        bellConfig: ({
            title: "Great Mead Hall Horn",
            role: "Kragdûr Shift Signal",
            x: 352, y: 520,
            lines: [
                "📯 BRAAAM! The bronze shift horn echoes down the granite fjord!",
                "📯 Hear the Clan Horn! Mead barrels are tapped and forge bellows roar!",
                "📯 Shift change across Kragdûr Hold — raise a foaming tankard, kin!"
            ]
        })
    }

    worldContent: [
        // 1. Live Animated Mountain Cliff Waterfall, Plunge Mist, Mill-Flume & Spinning Waterwheel
        Canvas {
            id: waterfallAnim
            x: 806; y: 0; width: 118; height: 250; z: 242
            property real phase: 0.0

            Timer {
                interval: 85
                running: root.simRunning
                repeat: true
                onTriggered: {
                    waterfallAnim.phase += 0.22;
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

                for (var p = 0; p < 6; p++) {
                    var puff = Math.sin(ph * 1.8 + p * 1.15);
                    ctx.fillStyle = "rgba(232, 248, 255, " + (0.42 + 0.24 * Math.abs(puff)).toFixed(2) + ")";
                    ctx.save();
                    ctx.translate(Math.round(28 + p * 7 + puff * 1.5), Math.round(212 + (p % 2) * 3 - Math.abs(puff) * 2.5));
                    ctx.scale(1.0, 0.55);
                    ctx.beginPath(); ctx.arc(0, 0, 4 + (p % 3) + Math.round((puff + 1.0) * 1.2), 0, Math.PI * 2); ctx.fill();
                    ctx.restore();
                }

                ctx.fillStyle = "rgba(238, 252, 255, 0.85)";
                for (var f = 0; f < 4; f++) {
                    var fu = (ph * 0.65 + f * 0.25) % 1.0;
                    ctx.fillRect(Math.round(57 + fu * 30), Math.round(182 + fu * 7), 4, 2);
                }

                // Spinning timber waterwheel
                var wcx = 86, wcy = 213;
                ctx.save();
                ctx.translate(wcx, wcy);
                ctx.fillStyle = "#1a3042";
                ctx.beginPath(); ctx.arc(0, 0, 17, 0, Math.PI * 2); ctx.fill();
                ctx.rotate(ph * 0.52);
                for (var sp = 0; sp < 12; sp++) {
                    var ang = sp * (Math.PI / 6.0);
                    ctx.strokeStyle = (sp % 2 === 0) ? "#c88e5c" : "#9c683e";
                    ctx.lineWidth = 2;
                    ctx.beginPath(); ctx.moveTo(Math.cos(ang) * 4, Math.sin(ang) * 4); ctx.lineTo(Math.cos(ang) * 23, Math.sin(ang) * 23); ctx.stroke();
                }
                ctx.strokeStyle = "#40261c"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(0, 0, 24, 0, Math.PI * 2); ctx.stroke();
                ctx.strokeStyle = "#804e32"; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(0, 0, 21, 0, Math.PI * 2); ctx.stroke();
                ctx.restore();
                ctx.fillStyle = "#4a525e"; ctx.beginPath(); ctx.arc(wcx, wcy, 5.5, 0, Math.PI * 2); ctx.fill();
                ctx.fillStyle = "#f8d662"; ctx.fillRect(wcx - 2, wcy - 2, 4, 4);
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
                Image {
                    source: Config.assetUrl("krag_dungeon_torch.png")
                    smooth: false; fillMode: Image.Pad
                    x: -((dungeonFireClock.frame + modelData.phase) % 6) * 24
                }
            }
        },
        Repeater {
            model: [{ cx: 141, by: 209, zVal: 249, phase: 1 }, { cx: 479, by: 368, zVal: 368, phase: 4 }]
            delegate: Item {
                required property var modelData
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
        Image {
            source: Config.assetUrl("krag_ore_barge.png")
            smooth: false
            readonly property real drift: root.minesOnShift ? Math.sin(root.vehicleClock * 0.22) * 26.0 : Math.sin(root.vehicleClock * 0.15) * 3.0
            x: Math.round(752 + drift)
            y: Math.round(814 + Math.sin(root.vehicleClock * 1.4) * (root.minesOnShift ? 2.5 : 1.0))
            z: 820
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: root.bubble.show("Kragdûr Ore Barge", "Lake Trade Vessel", "⛵ Loaded with iron ingots & alpine crystals bound for Widgetwick Pier!", 768, 804)
            }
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
                    onClicked: root.bubble.show(modelData.name, modelData.role + (shiftNow ? " · Deep Shift" : " · Break"),
                        shiftNow ? "⛏️ Clang-clang! Chipping fresh veins deep inside the mountain!" : "🍺 Taking a breather by the underground lanterns.", mx, my)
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
            onClicked: root.bubble.show("Crystal Arch Cavern", "Luminescent Seam", "💎 Cyan and violet quartz hum softly inside Kragdûr's eastern ridge.", 1248, 186)
        },
        MouseArea {
            x: 170; y: 322; width: 162; height: 96; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Grand Blast Foundry", "Clan Hearth", "🔥 Molten iron pours bright — tools & rails forged for all five realms!", 252, 360)
        },

        // 6. Latrines & Livestock
        VillageLatrine { style: "kragdur"; doorX: 76; doorY: 424; villagerRepeater: kragRepeater; simRunning: root.simRunning; sendFn: function(v, dx, dy) { v.goToSpot(dx, dy, 3, false, false, ""); } },
        VillageLatrine { style: "kragdur"; doorX: 1444; doorY: 514; villagerRepeater: kragRepeater; simRunning: root.simRunning; sendFn: function(v, dx, dy) { v.goToSpot(dx, dy, 3, false, false, ""); } },

        Repeater {
            id: sheepRepeater
            model: KragData.SHEEP
            delegate: KragdurLivestock {
                required property var modelData; required property int index
                kind: "sheep"; animalName: modelData.name || "Flint"
                pastureX: modelData.x; pastureY: modelData.y; stallX: modelData.stallX; stallY: modelData.stallY
                animalIndex: index; simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            }
        },
        Repeater {
            id: muleRepeater
            model: KragData.MULES
            delegate: KragdurLivestock {
                required property var modelData; required property int index
                kind: "mule"; animalName: modelData.name || "Anvil"
                pastureX: modelData.x; pastureY: modelData.y; stallX: modelData.stallX; stallY: modelData.stallY
                animalIndex: index + 4; simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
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
                showMineInterior: root.showMineInterior
                currentHour: root.currentHour
                currentMinute: root.currentMinute
                isRaining: root.isRaining
                isSnowing: root.isSnowing
                spreadDestinationFn: root.spreadDestination
                isAway: !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway("kragdur", modelData.id))
                onClicked: function(data, sx, sy) {
                    if (data.id === "vermund") {
                        root.bubble.show(data.name, data.role + " · Gate Dispatch", "🛡️ Gatehouse Scout Report: Checking fresh free PC game drops from the lowland caravans...", sx, sy);
                        root.scoutClicked(data);
                        return;
                    }
                    if (isSleeping) {
                        root.bubble.show(data.name, data.role + " · Sleeping", "z Z z... Fast asleep in Kragdûr's stone halls.", sx, sy);
                    } else {
                        var pool = data.thoughts || ["Barûk Khazâd! Rich iron ore today!"];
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
                    root.bubble.show(trip.name, trip.role + " · Visiting from " + org, "🧺 " + trip.tradeLine + (gossip.length > 0 ? ("\n" + gossip) : ""), sx, sy);
                }
                onVisitorTradeChatter: function(trip, sx, sy) {
                    if (!root.bubble.active) {
                        var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                        root.bubble.show(trip.name, "Trading " + trip.goods + " · From " + org, "🧺 " + trip.tradeLine, sx, sy);
                    }
                }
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
