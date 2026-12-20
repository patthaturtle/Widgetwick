import QtQuick
import "VillageConfig.js" as Config
import "DuskhollowData.js" as DuskData
import "DuskhollowDepthData.js" as DepthData

// Village 5 (Duskhollow) — Extends BaseVillageScene.
// Zero duplicated camera, snow, depth-slice, dialogue, delivery, lamplighting, or possession logic.
BaseVillageScene {
    id: root

    biomeId: "duskhollow"
    dataModule: DuskData
    depthData: DepthData
    villagerRepeater: duskRepeater
    dialogueDirector: duskDialogue

    ambientButterflies: [
        { x: 452, y: 310, rx: 20, ry: 12, speed: 0.85, phase: 0.2 },
        { x: 810, y: 340, rx: 24, ry: 14, speed: 0.9,  phase: 1.7 }
    ]
    ambientSongbirds: [
        { x: 448, y: 514, col: 2, row: 0, hopRange: 10, phase: 0.8 },
        { x: 1220, y: 650, col: 0, row: 1, hopRange: 12, phase: 2.3 }
    ]
    ambientPixelFx: [
        { name: "spirit_flame", x: 1304, y: 704, scale: 0.34, opacity: 0.82, nightOnly: true, offset: 0 },
        { name: "wisp",         x: 1248, y: 696, scale: 0.28, opacity: 0.72, nightOnly: true, offset: 7 },
        { name: "bat",          x: 148,  y: 122, scale: 0.32, opacity: 0.78, nightOnly: true, offset: 4 },
        { name: "ghost",        x: 1349, y: 296, scale: 0.32, opacity: 0.62, nightOnly: true, offset: 9 }
    ]

    snowExtraEntitiesFn: function() {
        var out = [];
        for (var i = 0; i < duskCattleRepeater.count; i++) {
            var cow = duskCattleRepeater.itemAt(i);
            if (cow) out.push({ key: "cow_" + i, x: cow.currentX, y: cow.currentY, r: 5.5, step: 3.6 });
        }
        for (var j = 0; j < duskVisitorRepeater.count; j++) {
            var vis = duskVisitorRepeater.itemAt(j);
            if (vis && vis.visible) out.push({ key: "dv_" + j, x: vis.currentX, y: vis.currentY, r: 4.5, step: 3.6 });
        }
        return out;
    }

    onCustomPossessInteract: function(v) {
        if (Math.hypot(v.currentX - 124, v.currentY - 190) < 76) {
            duskActivities.ringLandmarkBell();
            return true;
        }
        if (Math.hypot(v.currentX - 1304, v.currentY - 718) < 90) {
            root.bubble.show("Ancient Howling Ring", "Sacred Stone Altar",
                (root.currentHour >= 20 || root.currentHour < 5)
                    ? "🌕 Silver moonlight bathes the runestones — the pack's howl answers from the pines!"
                    : "🪨 Moss-carved lunar stones rest quietly until moonrise at 20:00.",
                1304, 706);
            return true;
        }
        return false;
    }

    // Unified Dialogue, Meetup & Passing Micro-Emote Director
    VillageDialogueDirector {
        id: duskDialogue
        simRunning: root.simRunning
        villagerRepeater: duskRepeater
        dataModule: DuskData
        weatherService: root.weatherService
        newsService: root.newsService
        newsProbability: root.newsChance
        realmName: "Duskhollow"
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
    }

    // Unified Supply-Chain Deliveries, Progressive Dusk Lamplighting (Pip!), Sleeping Dimming & Moon-Bell
    VillageActivityDirector {
        id: duskActivities
        simRunning: root.simRunning
        sceneRoot: root
        villagerRepeater: duskRepeater
        lightingOverlay: duskLighting
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
        lamplighterId: "pip"
        lamplightRoute: [
            { x: 174, y: 204, dir: 2 }, { x: 382, y: 204, dir: 2 }, { x: 548, y: 204, dir: 2 },
            { x: 724, y: 204, dir: 2 }, { x: 880, y: 204, dir: 2 }, { x: 1092, y: 204, dir: 0 },
            { x: 1064, y: 412, dir: 1 }, { x: 724, y: 412, dir: 1 }, { x: 450, y: 412, dir: 0 },
            { x: 450, y: 652, dir: 2 }, { x: 724, y: 652, dir: 2 }, { x: 1064, y: 652, dir: 0 }
        ]
        deliveryErrands: [
            { carrierId: "talia",   recipientId: "sylvi",   itemIcon: 4, lineCarrier: "🌿 Fresh silver-leaf & moonroot bundles for your apothecary cauldron, Sylvi!" },
            { carrierId: "rurik",   recipientId: "kestrel", itemIcon: 3, lineCarrier: "🪵 Seasoned pine timber from the gorge for your joinery bench, Kestrel!" },
            { carrierId: "mirek",   recipientId: "sable",   itemIcon: 1, lineCarrier: "🐟 Freshly caught Moon-Lake trout for tonight's tavern stew, Sable!" },
            { carrierId: "doran",   recipientId: "torin",   itemIcon: 2, lineCarrier: "⚒️ Fresh charcoal and iron bars stoked for the Night-Smithy, Torin!" },
            { carrierId: "bastian", recipientId: "alder",   itemIcon: 1, lineCarrier: "🍺 Spiced cider flagons for the evening skald gathering, Alder!" }
        ]
        homeLightMap: ({
            torin: "dh_cot_1", doran: "dh_cot_2", kael: "dh_cot_3", corvus: "dh_cot_4",
            mirek: "dh_cot_5", cedric: "dh_cot_6", sylvi: "dh_cot_7", talia: "dh_cot_8",
            pip: "dh_cot_9", alder: "dh_cot_10", astrid_d: "dh_cot_11", kestrel: "dh_cot_12",
            rurik: "dh_cot_13", torvi: "dh_cot_14", sable: "dh_cot_15", bastian: "dh_cot_16"
        })
        bellConfig: ({
            title: "Moon-Bell Watchtower",
            role: "Duskhollow Sentinel Belfry",
            x: 124, y: 146,
            lines: [
                "🔔 DONG... The silver Moon-Bell tolls gently across the misty pine gorge.",
                "🔔 Corvus sounds the Moon-Bell — lanterns kindle along every cobblestone lane!",
                "🔔 Hear the silver chime! Pack kin gather by the Bonfire Plaza and Silver Pail Tavern."
            ]
        })
    }

    worldContent: [
        // 1. Live 6-Frame Animated Bonfire & Watchtower Signal Brazier Flames
        Item {
            id: duskFireClock
            property int frame: 0
            Timer {
                interval: 135
                running: root.simRunning
                repeat: true
                onTriggered: duskFireClock.frame = (duskFireClock.frame + 1) % 6
            }
        },
        Item {
            x: 260; y: 236; width: 28; height: 30; z: 266; clip: true
            Image {
                source: Config.assetUrl("craftpix_flame_lg.png")
                smooth: false; fillMode: Image.Pad
                x: -(duskFireClock.frame % 6) * 28
            }
        },
        Item {
            x: 74; y: 174; width: 20; height: 24; z: 215; clip: true
            Image {
                source: Config.assetUrl("craftpix_flame_sm.png")
                smooth: false; fillMode: Image.Pad
                x: -((duskFireClock.frame + 3) % 6) * 20
            }
        },

        // 2. Interactive Landmarks (Moon-Bell Watchtower, Bonfire Plaza, Howling Ring, Lunar Observatory, Tavern)
        MouseArea {
            x: 92; y: 120; width: 68; height: 96; z: 220; cursorShape: Qt.PointingHandCursor
            onClicked: duskActivities.ringLandmarkBell()
        },
        MouseArea {
            x: 242; y: 232; width: 64; height: 56; z: 270; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Night-Market Bonfire", "Duskhollow Plaza", "🔥 Sparks drift up toward the alpine canopy as traders warm their paws.", 274, 260)
        },
        MouseArea {
            x: 1226; y: 664; width: 156; height: 108; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Ancient Howling Ring", "Lunar Stone Circle",
                (root.currentHour >= 20 || root.currentHour < 5)
                    ? "🌕 The silver moon stands high — the pack gathers here at midnight!"
                    : "🪨 Quiet granite monoliths etched with lunar phases await nightfall.", 1304, 718)
        },
        MouseArea {
            x: 1288; y: 280; width: 122; height: 96; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: {
                var cel = root.weatherService ? root.weatherService.celestialSummary : "🌔 Waxing Gibbous";
                var fullNote = (root.weatherService && root.weatherService.isFullMoon)
                    ? "\n✨ Tonight's Full Moon floods the alpine gorge with bright silver light!"
                    : "\n🔭 Charting moonrise, mist tides, and distant valleys across the range.";
                root.bubble.show("Lunar Observatory", "Starlight Dome · Sky Chart", cel + fullNote, 1349, 324);
            }
        },

        // 3. Latrines & Highland Livestock
        VillageLatrine { style: "duskhollow"; doorX: 1426; doorY: 396; villagerRepeater: duskRepeater; simRunning: root.simRunning; sendFn: function(v, dx, dy) { v.goToSpot(dx, dy, 3, false); } },
        VillageLatrine { style: "duskhollow"; doorX: 76;   doorY: 326; villagerRepeater: duskRepeater; simRunning: root.simRunning; sendFn: function(v, dx, dy) { v.goToSpot(dx, dy, 3, false); } },

        Repeater {
            id: duskCattleRepeater
            model: DuskData.CATTLE
            delegate: VillageFarmAnimal {
                required property var modelData; required property int index
                species: modelData.species; animalName: modelData.name; animalIndex: index
                minX: 1348; maxX: 1412; minY: 164; maxY: 196
                currentX: Math.max(1348, modelData.x); currentY: Math.max(168, modelData.y)
                facingDirection: modelData.dir
                hasShelter: true
                sleepX: 1272 + (index % 2) * 38; sleepY: 152 + Math.floor(index / 2) * 16; sleepDir: 0
                shelterLabel: "Warm Byre"
                sleepEntryPath: [{ x: 1298, y: 184 }]; wakeExitPath: [{ x: 1298, y: 184 }]
                simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            }
        },
        VillageFarmAnimal {
            species: "rooster"; animalName: "Ember"; animalIndex: 11
            minX: 808; maxX: 884; minY: 594; maxY: 634; currentX: 822; currentY: 612; facingDirection: 2
            hasShelter: true; sleepX: 766; sleepY: 610; sleepDir: 0; shelterLabel: "Warm Coop"
            sleepEntryPath: [{ x: 775, y: 626 }]; wakeExitPath: [{ x: 775, y: 626 }]
            currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing; simRunning: root.simRunning
        },
        VillageFarmAnimal {
            species: "turkey"; animalName: "Rustle"; animalIndex: 12
            minX: 808; maxX: 884; minY: 594; maxY: 634; currentX: 856; currentY: 616; facingDirection: 1
            hasShelter: true; sleepX: 786; sleepY: 610; sleepDir: 1; shelterLabel: "Warm Coop"
            sleepEntryPath: [{ x: 775, y: 626 }]; wakeExitPath: [{ x: 775, y: 626 }]
            currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing; simRunning: root.simRunning
        },

        // 4. All Duskhollow Villagers (now unified 1.25x scale + drag-and-drop + WASD possession + cargo!)
        Repeater {
            id: duskRepeater
            model: DuskData.VILLAGERS
            delegate: DuskhollowVillager {
                required property var modelData
                required property int index
                villagerData: modelData
                villagerIndex: index
                simRunning: root.simRunning
                currentHour: root.currentHour
                currentMinute: root.currentMinute
                isRaining: root.isRaining
                isSnowing: root.isSnowing
                spreadDestinationFn: root.spreadDestination
                isAway: !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway("duskhollow", modelData.id))
                onClicked: function(data, sx, sy) {
                    if (data.id === "corvus") {
                        root.bubble.show(data.name, data.role + " · Watch Dispatch", "🏮 Moon-Bell Scout Report: Checking tonight's free PC game drops across the range...", sx, sy);
                        root.scoutClicked(data);
                        return;
                    }
                    if (isSleeping) {
                        root.bubble.show(data.name, data.role + " · Sleeping", "z Z z... Sleeping off the sunrise behind heavy shutters.", sx, sy);
                    } else if (isWerewolf) {
                        var wt = data.wolfThoughts || ["Howling under the silver moon!"];
                        root.bubble.show(data.name, data.role + " · Werewolf", wt[Math.floor(Math.random() * wt.length)], sx, sy);
                    } else {
                        var ht = data.thoughts || ["Slow afternoon in Duskhollow..."];
                        root.bubble.show(data.name, data.role ? (data.role + " · Human") : "", ht[Math.floor(Math.random() * ht.length)], sx, sy);
                    }
                }
                onHoveredChanged: function(v, hov) {
                    if (hov) root.hoveredVillager = v;
                    else if (root.hoveredVillager === v) root.hoveredVillager = null;
                }
            }
        },

        // 5. Visiting Traders from Neighboring Realms
        Repeater {
            id: duskVisitorRepeater
            model: (root.travelService && root.travelService.version >= 0) ? root.travelService.visitorsFor("duskhollow") : []
            delegate: VillageVisitor {
                required property var modelData
                tripData: modelData; travelService: root.travelService; simRunning: root.simRunning
                originLabel: root.travelService ? root.travelService.realmLabel(modelData.origin) : "Neighboring Valley"
                entryPoint: ({ x: 1544, y: 436 })
                pathFn: function(a, b) { return DuskData.findPath(a.x, a.y, b.x, b.y); }
                onVisitorDeparted: function(trip) { if (root.travelService) root.travelService.completeTrip(trip.origin, trip.id); }
                tradeSpots: [
                    { x: 224, y: 242, dir: 0 }, { x: 326, y: 242, dir: 0 },
                    { x: 274, y: 298, dir: 3 }, { x: 284, y: 676, dir: 3 }, { x: 820, y: 590, dir: 3 }
                ]
                onVisitorClicked: function(trip, sx, sy) {
                    var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                    var gossip = root.travelService ? root.travelService.getRealmGossip(trip.origin, root.weatherService) : "";
                    root.bubble.show(trip.name, trip.role + " · Visiting from " + org, "🧺 " + trip.tradeLine + (gossip.length > 0 ? ("\n" + gossip) : ""), sx, sy);
                }
                onVisitorTradeChatter: function(trip, sx, sy) {
                    if (!root.bubble.active) {
                        var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                        var line = (Math.random() < 0.5 && root.travelService)
                            ? root.travelService.getRealmGossip(trip.origin, root.weatherService) : trip.tradeLine;
                        root.bubble.show(trip.name, "Trading " + trip.goods + " · From " + org, "🧺 " + line, sx, sy);
                    }
                }
            }
        },

        // 6. Unified Duskhollow Lighting Overlay (powered by BaseLightingOverlay!)
        DuskhollowLightingOverlay {
            id: duskLighting
            z: 1230
            simRunning: root.simRunning
            showRoofs: root.showRoofs
            isCloudy: root.isCloudy
            isSnowing: root.isSnowing
            currentHour: root.currentHour
            currentMinute: root.currentMinute
            readonly property var watchItem: root.getVillagerItem("corvus")
            watchActive: !!(watchItem && watchItem.isNightWatch && !watchItem.isSleeping)
            watchX: watchItem ? watchItem.currentX : 128
            watchY: watchItem ? watchItem.currentY : 218
        }
    ]
}
