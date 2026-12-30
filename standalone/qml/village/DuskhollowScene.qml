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
        { name: "spirit_flame", x: 1304, y: 704, scale: 0.5, opacity: 0.82, nightOnly: true, offset: 0 },
        { name: "wisp",         x: 1248, y: 696, scale: 0.5, opacity: 0.72, nightOnly: true, offset: 7 },
        { name: "bat",          x: 148,  y: 122, scale: 0.5, opacity: 0.78, nightOnly: true, offset: 4 },
        { name: "ghost",        x: 1349, y: 296, scale: 0.5, opacity: 0.62, nightOnly: true, offset: 9 }
    ]

    snowExtraEntitiesFn: function() {
        var out = [];
        for (var i = 0; i < duskCattleRepeater.count; i++) {
            var cow = duskCattleRepeater.itemAt(i);
            if (cow) out.push({ key: "cow_" + i, x: cow.currentX, y: cow.currentY, r: 5.5, step: 3.6 });
        }
        var extra = [
            { key: "ram_0", item: ramBramble, r: 4.5, step: 3.2 },
            { key: "ram_1", item: ramHeather, r: 4.5, step: 3.2 },
            { key: "rooster_0", item: roosterEmber, r: 2.8, step: 2.6 },
            { key: "turkey_0", item: turkeyRustle, r: 3.2, step: 2.8 },
            { key: "fox_0", item: foxSilverpaw, r: 3.6, step: 3.2 },
            { key: "fox_1", item: foxCopper, r: 3.6, step: 3.2 }
        ];
        for (var k = 0; k < extra.length; k++) {
            var e = extra[k];
            if (e.item && e.item.visible) out.push({ key: e.key, x: e.item.currentX, y: e.item.currentY, r: e.r, step: e.step });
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
                    ? "Moonlight marks the stones. The pack gathers after dark."
                    : "Mossy standing stones, quiet until moonrise.",
                1304, 706);
            return true;
        }
        if (Math.hypot(v.currentX - 274, v.currentY - 260) < 72) {
            root.bubble.show("Night-Market Bonfire", "Duskhollow Plaza", "Tossed a fresh pine log onto the fire — sparks curl into the gorge!", 274, 248);
            return true;
        }
        if (Math.hypot(v.currentX - 1349, v.currentY - 324) < 88) {
            var cel = root.weatherService ? root.weatherService.celestialSummary : "Waxing Gibbous";
            root.bubble.show("Lunar Observatory", "Starlight Dome", cel + "\nBrass telescope hums quietly beneath the glass dome.", 1349, 320);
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
        ambientHub: root.ambientHub
        newsProbability: root.newsChance
        realmName: "Duskhollow"
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
        fireEmergency: root.hasActiveFire
        smiteOverlay: root.smiteOverlay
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
            { x: 174, y: 228, dir: 2 }, { x: 382, y: 228, dir: 2 }, { x: 492, y: 228, dir: 2 },
            { x: 724, y: 228, dir: 2 }, { x: 880, y: 228, dir: 2 }, { x: 1092, y: 228, dir: 0 },
            { x: 1064, y: 436, dir: 1 }, { x: 724, y: 436, dir: 1 }, { x: 492, y: 436, dir: 0 },
            { x: 492, y: 676, dir: 2 }, { x: 724, y: 676, dir: 2 }, { x: 1064, y: 676, dir: 0 }
        ]
        deliveryErrands: [
            { carrierId: "talia",   recipientId: "sylvi",   itemIcon: 4, lineCarrier: "Left the silver-leaf and moonroot bundles by the cauldron, Sylvi." },
            { carrierId: "rurik",   recipientId: "kestrel", itemIcon: 3, lineCarrier: "Brought over the seasoned pine planks from the gorge, Kestrel." },
            { carrierId: "mirek",   recipientId: "sable",   itemIcon: 1, lineCarrier: "Got tonight's Moon-Lake trout for the stew pot, Sable." },
            { carrierId: "doran",   recipientId: "torin",   itemIcon: 2, lineCarrier: "Fresh charcoal and iron bars are stacked by the anvil, Torin." },
            { carrierId: "bastian", recipientId: "alder",   itemIcon: 1, lineCarrier: "Spiced cider's ready for the evening music, Alder." }
        ]
        homeLightMap: ({
            torin: "dh_cot_1",   doran: "dh_cot_1",
            kael: "dh_cot_2",    corvus: "dh_cot_2",
            mirek: "dh_cot_3",   cedric: "dh_cot_3",   bram: "dh_cot_3",
            orin: "dh_cot_4",    finn: "dh_cot_4",
            sylvi: "dh_cot_5",   talia: "dh_cot_5",   lumi: "dh_cot_5",
            pip: "dh_cot_6",     freya_w: "dh_cot_6",
            alder: "dh_cot_7",   astrid_d: "dh_cot_7",
            kestrel: "dh_cot_8", rurik: "dh_cot_8",    torvi: "dh_cot_8",
            sable: "dh_cot_9",   bastian: "dh_cot_9",
            freydis: "dh_cot_10", tamsin: "dh_cot_10",
            garrick: "dh_cot_11", ulric: "dh_cot_11",
            vesper: "dh_cot_12",  mira: "dh_cot_12",  bjorn_w: "dh_cot_12",
            linnea: "dh_cot_13",  yrsa: "dh_cot_13",
            fenris: "dh_cot_14",  wren: "dh_cot_14",
            nyx: "dh_cot_15",     selene: "dh_cot_15",
            orrin: "dh_cot_16",   halvar: "dh_cot_16"
        })
        bellConfig: ({
            title: "Moon-Bell Watchtower",
            role: "Duskhollow Sentinel Belfry",
            x: 124, y: 146,
            lines: [
                "The Moon-Bell tolls softly across the pine gorge.",
                "Watchtower bell rings. Lanterns go up along the lanes.",
                "Silver chime from the belfry. Time for the plaza fire."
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
            onClicked: {
                for (var bi = 0; bi < duskRepeater.count; bi++) {
                    var bv = duskRepeater.itemAt(bi);
                    if (bv && !bv.isSleeping && Math.hypot(bv.currentX - 274, bv.currentY - 260) < 120) bv.showEmote("heart", 1800);
                }
                root.bubble.show("Night-Market Bonfire", "Duskhollow Plaza", "Stoked the pine fire — warm embers crackle over the cobblestones!", 274, 260);
            }
        },
        MouseArea {
            x: 184; y: 540; width: 196; height: 108; z: 85; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("The Silver Pail Tavern", "Cider & Hearth", "Warm spiced cider on tap and Alder's fiddle tuned for dusk.", 284, 595)
        },
        MouseArea {
            x: 294; y: 336; width: 132; height: 84; z: 85; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Torin's Night-Smithy", "Moon-Silver Forge", "Glowing coals and fresh iron ingots awaiting moonrise.", 352, 378)
        },
        MouseArea {
            x: 620; y: 24; width: 120; height: 64; z: 85; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Moon-Lake Pier", "North Timber Dock", "Calm silver water — trout rise as soon as the stars reflect.", 664, 52)
        },
        MouseArea {
            x: 544; y: 296; width: 92; height: 74; z: 85; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Waterwheel Gristmill", "Gorge Creek", "Cold creek water turns the rye millstones steady through the night.", 590, 336)
        },
        MouseArea {
            x: 736; y: 128; width: 118; height: 76; z: 85; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Duskhollow Bakery", "Honey-Loaf Oven", "Warm honey-loaves and rye crust cooling by the brick oven.", 792, 164)
        },
        MouseArea {
            x: 922; y: 278; width: 122; height: 92; z: 85; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Sylvi's Apothecary", "Botanical Cauldron", "Silver-sage tea and luminous moonroot salve simmering softly.", 982, 326)
        },
        MouseArea {
            x: 1226; y: 664; width: 156; height: 108; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: root.bubble.show("Ancient Howling Ring", "Lunar Stone Circle",
                (root.currentHour >= 20 || root.currentHour < 5)
                    ? "Moonlight over the ring. The pack meets here at midnight."
                    : "Carved granite monoliths, quiet until dark.", 1304, 718)
        },
        MouseArea {
            x: 1288; y: 280; width: 122; height: 96; z: 90; cursorShape: Qt.PointingHandCursor
            onClicked: {
                var cel = root.weatherService ? root.weatherService.celestialSummary : "Waxing Gibbous";
                var fullNote = (root.weatherService && root.weatherService.isFullMoon)
                    ? "\nFull moon tonight. Clear sky above the gorge."
                    : "\nCharts moonrise and mountain weather.";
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
                sleepEntryPath: [{ x: 1348, y: 188 }, { x: 1298, y: 188 }]; wakeExitPath: [{ x: 1298, y: 188 }, { x: 1348, y: 188 }]
                simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            }
        },
        DuskhollowRam {
            id: ramBramble
            ramName: "Bramble"; ramIndex: 0
            minX: 1352; maxX: 1394; minY: 158; maxY: 194
            currentX: 1362; currentY: 174; facingDirection: 2
            shelterX: 1280; shelterY: 152
            sleepEntryPath: [{ x: 1348, y: 188 }, { x: 1298, y: 188 }]; wakeExitPath: [{ x: 1298, y: 188 }, { x: 1348, y: 188 }]
            simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            onRamClicked: function(name, sx, sy) { root.bubble.show(name, "Highland Ram", "Gives a gentle headbutt and sniffs for alpine clover.", sx, sy); }
        },
        DuskhollowRam {
            id: ramHeather
            ramName: "Heather"; ramIndex: 1
            minX: 1352; maxX: 1394; minY: 158; maxY: 194
            currentX: 1386; currentY: 168; facingDirection: 1
            shelterX: 1314; shelterY: 152
            sleepEntryPath: [{ x: 1348, y: 188 }, { x: 1298, y: 188 }]; wakeExitPath: [{ x: 1298, y: 188 }, { x: 1348, y: 188 }]
            simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            onRamClicked: function(name, sx, sy) { root.bubble.show(name, "Highland Ram", "Thick silver wool keeps the gorge frost away.", sx, sy); }
        },
        VillageFarmAnimal {
            id: roosterEmber
            species: "rooster"; animalName: "Ember"; animalIndex: 11
            minX: 808; maxX: 884; minY: 594; maxY: 634; currentX: 822; currentY: 612; facingDirection: 2
            hasShelter: true; sleepX: 766; sleepY: 610; sleepDir: 0; shelterLabel: "Warm Coop"
            sleepEntryPath: [{ x: 775, y: 626 }]; wakeExitPath: [{ x: 775, y: 626 }]
            currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing; simRunning: root.simRunning
        },
        VillageFarmAnimal {
            id: turkeyRustle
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
                ecoActive: root.ecoActive
                currentHour: root.currentHour
                currentMinute: root.currentMinute
                isRaining: root.isRaining
                isSnowing: root.isSnowing
                spreadDestinationFn: root.spreadDestination
                isUserHidden: root.isVillagerHidden(modelData.id)
                isAway: isUserHidden || !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway("duskhollow", modelData.id))
                onClicked: function(data, sx, sy) {
                    var fc = root.fireClickLineFor(this);
                    if (fc) {
                        root.bubble.showEmergency(data.name, fc.role, fc.line, sx, sy, 3600);
                        return;
                    }
                    if (data.id === "corvus") {
                        root.bubble.show(data.name, data.role + " · Watch Dispatch", "Moon-Bell Scout Report: Checking tonight's free PC game drops across the range...", sx, sy);
                        root.scoutClicked(data);
                        return;
                    }
                    if (isSleeping) {
                        root.bubble.show(data.name, data.role + " · Sleeping", "z Z z... Sleeping off the sunrise behind heavy shutters.", sx, sy);
                    } else if (isWerewolf && (root.currentHour >= 23 || root.currentHour < 5) && (data.id === "nyx" || data.id === "vesper" || data.id === "sable")) {
                        var latePack = (data.id === "nyx")
                            ? ["Up at this hour too? You'd fit right in with the pack.", "The alpine stars shine sharpest past midnight."]
                            : (data.id === "vesper")
                                ? ["Fresh moon-bread just came out. Best eaten at 2 AM.", "Nothing beats a warm crust under the silver moon."]
                                : ["Spiced cider and pine-coffee on tap till sunrise. Stay awhile.", "Night owls always drink half-off at The Silver Pail."];
                        root.bubble.show(data.name, data.role + " · Night Owl", latePack[Math.floor(Math.random() * latePack.length)], sx, sy);
                    } else if (isWerewolf) {
                        var wt = data.wolfThoughts || ["Out under the silver moon."];
                        root.bubble.show(data.name, data.role + " · " + (data.nightSpeciesLabel || "Werewolf"), wt[Math.floor(Math.random() * wt.length)], sx, sy);
                    } else if (root.currentHour >= 9 && root.currentHour < 12 && (data.id === "talia" || data.id === "garrick" || data.id === "pip" || data.id === "nyx")) {
                        var mornLines = (data.id === "talia")
                            ? ["Someone has to weed the wolfsbane while the pack snores.", "Quiet morning sun. Good for tending the alpine roots."]
                            : (data.id === "garrick")
                                ? ["Checking the alder coals and the cattle byre before noon.", "The smokehouse smells best in the crisp morning air."]
                                : ["Too bright out here. Need pine-coffee.", "Stretching out on the porch before the pack wakes at noon."];
                        root.bubble.show(data.name, data.role + " · Morning Watch", mornLines[Math.floor(Math.random() * mornLines.length)], sx, sy);
                    } else {
                        var ht = data.thoughts || ["Slow afternoon in Duskhollow..."];
                        root.bubble.show(data.name, data.role ? (data.role + " · " + (data.speciesLabel || "Human")) : "", ht[Math.floor(Math.random() * ht.length)], sx, sy);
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
                    root.bubble.show(trip.name, trip.role + " · Visiting from " + org, trip.tradeLine + (gossip.length > 0 ? ("\n" + gossip) : ""), sx, sy);
                }
                onVisitorTradeChatter: function(trip, sx, sy) {
                    if (!root.bubble.active) {
                        var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                        var line = (Math.random() < 0.5 && root.travelService)
                            ? root.travelService.getRealmGossip(trip.origin, root.weatherService) : trip.tradeLine;
                        root.bubble.show(trip.name, "Trading " + trip.goods + " · From " + org, line, sx, sy);
                    }
                }
            }
        },

        // 5b. Full-Moon & Midnight Howling Ring Pixel-Art Lunar Rune Resonance
        Canvas {
            id: howlingRingLunar
            readonly property bool isNightLunar: (root.currentHour >= 20 || root.currentHour < 5)
            readonly property bool isPeakHowl: (root.currentHour === 0) || !!(root.weatherService && root.weatherService.isFullMoon)
            property int pulseStep: 0

            visible: isNightLunar
            x: 1216
            y: 642
            width: 176
            height: 152
            z: 68
            smooth: false
            antialiasing: false

            onVisibleChanged: if (visible) requestPaint()
            onIsPeakHowlChanged: if (visible) requestPaint()
            onPulseStepChanged: if (visible) requestPaint()
            Component.onCompleted: if (visible) requestPaint()

            Timer {
                interval: 220
                running: root.simRunning && howlingRingLunar.isNightLunar
                repeat: true
                onTriggered: howlingRingLunar.pulseStep = (howlingRingLunar.pulseStep + 1) % 16
            }

            onPaint: {
                var ctx = getContext("2d");
                if (!ctx) return;
                ctx.reset();

                var ocx = 88;
                var ocy = 76;
                var step = pulseStep;
                var wave = step * (Math.PI * 2 / 16);
                var peak = isPeakHowl;

                function px(x, y, color, alpha) {
                    ctx.globalAlpha = alpha;
                    ctx.fillStyle = color;
                    ctx.fillRect(Math.round(x), Math.round(y), 1, 1);
                }

                // Pixel-stepped ellipse helper (integer deduplicated, zero AA paths)
                function pixelRing(rx, ry, colorBase, colorHi, baseAlpha, hiAlpha, dashPeriod, phaseOffset) {
                    var seen = {};
                    var steps = 256;
                    for (var s = 0; s < steps; s++) {
                        var ang = (s / steps) * Math.PI * 2;
                        var ix = ocx + Math.round(rx * Math.cos(ang));
                        var iy = ocy + Math.round(ry * Math.sin(ang));
                        var key = ix + "," + iy;
                        if (seen[key]) continue;
                        seen[key] = true;
                        var glow = 0.5 + 0.5 * Math.sin(ang * 4 - wave + phaseOffset);
                        var isDash = (dashPeriod <= 1) || ((s % dashPeriod) < (dashPeriod - 3));
                        if (!isDash) continue;
                        if (glow > 0.72) {
                            px(ix, iy, colorHi, hiAlpha);
                        } else {
                            px(ix, iy, colorBase, baseAlpha + glow * 0.16);
                        }
                    }
                }

                // Subtle silver-cyan moon-ring aligned to the carved stone mid-ring (56 x 35.5)
                var ringAlpha = peak ? 0.52 : 0.30;
                pixelRing(56, 35, "#78b8e0", "#d8f4ff", ringAlpha, peak ? 0.88 : 0.62, peak ? 1 : 10, 0);

                // Inner dais lunar crescent-ring halo (27 x 17.5)
                var innerPulse = 0.5 + 0.5 * Math.sin(wave);
                pixelRing(27, 17, "#92d0f2", "#e8fbff",
                    (peak ? 0.34 : 0.18) + innerPulse * 0.18,
                    peak ? 0.90 : 0.62,
                    peak ? 1 : 12,
                    Math.PI * 0.5);

                // Faint outer shimmer ring on midnight / full moon
                if (peak) {
                    pixelRing(64, 39, "#5ea4d4", "#b8e6ff", 0.16, 0.42, 16, -wave);
                }

                // 8 pulsing pixel rune sparks synced to the exact 8 standing menhirs
                // Matches draw_howling_ring() in art/build_duskhollow_world.py
                for (var i = 0; i < 8; i++) {
                    var deg = i * 45 + 15;
                    var rad = deg * Math.PI / 180;
                    var mxRaw = 64 * Math.cos(rad);
                    var myRaw = 39 * Math.sin(rad);
                    var mx = mxRaw < 0 ? Math.ceil(mxRaw) : Math.floor(mxRaw);
                    var my = myRaw < 0 ? Math.ceil(myRaw) : Math.floor(myRaw);
                    var sh = 25 + ((i * 5) % 8);
                    var lean = (i % 3 === 0) ? -1 : ((i % 3 === 1) ? 1 : 0);

                    var rx = ocx + mx + lean;
                    var ry = ocy + my - Math.floor(sh / 2);

                    var p = 0.5 + 0.5 * Math.sin(wave + i * (Math.PI / 4));
                    var bright = peak ? (0.48 + p * 0.52) : (0.28 + p * 0.56);

                    // Crisp 1px rune core + vertical stem glow on the carved stone rune
                    px(rx, ry, "#eefcff", bright);
                    px(rx, ry - 1, "#a8e2ff", bright * 0.85);
                    px(rx, ry + 1, "#82caf2", bright * 0.75);
                    px(rx, ry - 2, "#8ad6ff", bright * 0.48);
                    px(rx, ry + 2, "#6ebae8", bright * 0.40);

                    // Expanding pixel-cross spark arms at pulse peak (or full moon)
                    if (p > 0.55 || peak) {
                        px(rx - 1, ry, "#b4e8ff", bright * 0.72);
                        px(rx + 1, ry, "#b4e8ff", bright * 0.72);
                    }
                    if (peak && p > 0.65) {
                        px(rx - 2, ry, "#7ec8f2", bright * 0.45);
                        px(rx + 2, ry, "#7ec8f2", bright * 0.45);
                        px(rx, ry - 3, "#c8f2ff", bright * 0.55);
                        px(rx, ry + 3, "#7ec8f2", bright * 0.42);
                        // Tiny rising pixel lunar mote
                        var drift = (step + i * 2) % 4;
                        px(rx + ((i % 2 === 0) ? 1 : -1), ry - 4 - drift, "#e2f8ff", (0.72 - drift * 0.14));
                    }

                    // Synced pixel rune step connecting each menhir base inward to the ring
                    var bx = ocx + mx;
                    var by = ocy + my;
                    var tx = ocx + Math.round(56 * Math.cos(rad));
                    var ty = ocy + Math.round(35 * Math.sin(rad));
                    px(bx, by, "#8cd2f6", bright * 0.34);
                    px(Math.round((bx + tx) * 0.5), Math.round((by + ty) * 0.5), "#9ee0ff", bright * (peak ? 0.52 : 0.24));
                }

                ctx.globalAlpha = 1.0;
            }
        },

        // 5c. Nocturnal Lunar Fox (Observatory <-> Howling Ring) & Morning Plaza Fox (owns empty streets 06:00-12:00)
        VillageNightCritter {
            id: foxSilverpaw
            critterName: "Silverpaw"
            critterRole: "Lunar Mountain Fox"
            spriteAsset: "animal_fox.png"
            glowColor: "#44b8dcff"
            moveSpeed: 28
            startHour: 20
            endHour: 6
            simRunning: root.simRunning
            currentHour: root.currentHour
            isRaining: root.isRaining
            waypoints: [
                { x: 1349, y: 392 }, { x: 1260, y: 520 },
                { x: 1248, y: 696 }, { x: 1368, y: 672 }
            ]
            clickLines: [
                "Ears perked toward the Howling Ring.",
                "Trotting quietly below the Observatory."
            ]
            onCritterClicked: function(n, r, l, sx, sy) { root.bubble.show(n, r, l, sx, sy); }
        },
        VillageNightCritter {
            id: foxCopper
            critterName: "Copper"
            critterRole: "Morning Plaza Fox"
            spriteAsset: "animal_fox.png"
            moveSpeed: 26
            startHour: 6
            endHour: 12
            simRunning: root.simRunning
            currentHour: root.currentHour
            isRaining: root.isRaining
            waypoints: [
                { x: 224, y: 242 }, { x: 326, y: 242 },
                { x: 274, y: 298 }, { x: 450, y: 380 }
            ]
            clickLines: [
                "Sniffing around the quiet market stalls.",
                "Darts across the sun-warmed cobblestones."
            ]
            onCritterClicked: function(n, r, l, sx, sy) { root.bubble.show(n, r, l, sx, sy); }
        },
        GenericFauna {
            faunaName: "Onyx"
            faunaRole: "Watchtower Raven"
            spriteAsset: "animal_owl.png"
            minX: 125; maxX: 285; minY: 185; maxY: 272
            currentX: 204; currentY: 228
            moveSpeed: 26.0; bobAmp: 2.0; shelterOnRain: false
            simRunning: root.simRunning; ecoActive: root.ecoActive
            currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            clickLines: [
                "Watches every lantern blink awake down the gorge.",
                "Gives a low, knowing croak from the plaza eaves."
            ]
            onFaunaClicked: function(n, r, l, sx, sy) { root.bubble.show(n, r, l, sx, sy); }
        },
        GenericFauna {
            faunaName: "Moon-Moth"
            faunaRole: "Moon-Lake Lantern Moth"
            spriteAsset: "mycelin_moth.png"
            frameW: 16; frameH: 16; glowColor: "#44b8dcff"
            minX: 615; maxX: 735; minY: 68; maxY: 126
            currentX: 676; currentY: 96
            moveSpeed: 18.0; bobAmp: 2.0; activeStartHour: 20; activeEndHour: 6; shelterOnRain: true
            simRunning: root.simRunning; ecoActive: root.ecoActive
            currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            clickLines: [
                "Dances in the silver reflection above Moon-Lake Pier.",
                "Pale wings flicker past the dock lanterns."
            ]
            onFaunaClicked: function(n, r, l, sx, sy) { root.bubble.show(n, r, l, sx, sy); }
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
