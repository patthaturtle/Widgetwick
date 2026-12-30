import QtQuick
import "VillageConfig.js" as Config
import "ElvenData.js" as ElvenData
import "ElvenDepthData.js" as DepthData

// Village 2 (Imladris Glade) — Extends BaseVillageScene.
// Zero duplicated camera, snow, depth-slice, dialogue, possession, or bubble plumbing.
BaseVillageScene {
    id: root

    biomeId: "elven"
    dataModule: ElvenData
    depthData: DepthData
    villagerRepeater: elvenRepeater
    dialogueDirector: elvenDialogue

    property var eveningAssignments: ({})
    property bool concertActive: false
    property int lastConcertHour: -1
    property int lastLanternHour: -1
    property int lastSkiffHour: -1
    property bool vanyaLighting: false
    property int vanyaLampIdx: 0
    property var activeBoatElf: null
    property var activeDeliveries: []

    ambientButterflies: [
        { x: 1170, y: 668, rx: 32, ry: 16, speed: 0.70, phase: 0.2 },
        { x: 772,  y: 476, rx: 26, ry: 14, speed: 0.76, phase: 1.9 },
        { x: 294,  y: 412, rx: 28, ry: 14, speed: 0.66, phase: 3.5 },
        { x: 1020, y: 564, rx: 24, ry: 12, speed: 0.78, phase: 5.1 }
    ]
    ambientSongbirds: [
        { x: 780, y: 686, col: 0, row: 0, hopRange: 14, phase: 1.2 },
        { x: 392, y: 232, col: 1, row: 1, hopRange: 14, phase: 3.8 }
    ]
    ambientPixelFx: [
        { name: "wisp", x: 1095, y: 152, scale: 0.5, opacity: 0.72, nightOnly: true, offset: 0 },
        { name: "wisp", x: 740,  y: 518, scale: 0.5, opacity: 0.65, nightOnly: true, mirrorX: true, offset: 11 }
    ]

    snowExtraEntitiesFn: function() {
        var out = [];
        var ents = [entFangornis, entBregalad, entAldalome, entLasselanta, entMalleth];
        for (var e = 0; e < ents.length; e++) {
            out.push({ key: "ent_" + e, x: ents[e].currentX, y: ents[e].currentY, r: 6.0, step: 4.5 });
        }
        out.push({ key: "hart_e", x: hartElen.currentX, y: hartElen.currentY, r: 4.5, step: 3.6 });
        out.push({ key: "hart_c", x: hartCala.currentX, y: hartCala.currentY, r: 4.5, step: 3.6 });
        if (typeof brambleKit !== "undefined" && brambleKit && brambleKit.visible) {
            out.push({ key: "ekit_0", x: brambleKit.currentX, y: brambleKit.currentY, r: 3.6, step: 3.2 });
        }
        for (var j = 0; j < elvenVisitorRepeater.count; j++) {
            var vis = elvenVisitorRepeater.itemAt(j);
            if (vis && vis.visible) out.push({ key: "ev_" + j, x: vis.currentX, y: vis.currentY, r: 4.5, step: 3.6 });
        }
        return out;
    }

    onCustomPossessInteract: function(v) {
        if (Math.hypot(v.currentX - 1095, v.currentY - 190) < 68) {
            root.showCelestialReading(1095, 168);
            return true;
        }
        if (Math.hypot(v.currentX - 1066, v.currentY - 514) < 68) {
            root.startHarpConcert(true);
            return true;
        }
        if (Math.hypot(v.currentX - 290, v.currentY - 218) < 68) {
            root.showWellbeingStatus("Elanor", "House of Healing · Break Reminders", 290, 214);
            return true;
        }
        return false;
    }

    function assignEveningGatherings() {
        var asgn = {};
        var cSeats = ElvenData.COUNCIL_SEATS || [];
        var sSeats = ElvenData.SONG_BENCHES || [];
        var lSeats = ElvenData.LORE_SEATS || [];

        asgn["lindirion"] = { mode: "concert", spot: { x: 1066, y: 514, dir: 0 } };
        asgn["aelindor"]  = { mode: "council", spot: cSeats[1] || { x: 845, y: 482, dir: 0 } };
        asgn["silmariel"] = { mode: "council", spot: cSeats[2] || { x: 868, y: 492, dir: 1 } };
        asgn["fingolwen"] = { mode: "lore",    spot: lSeats[0] || { x: 1204, y: 234, dir: 3 } };
        asgn["nimloth"]   = { mode: "lore",    spot: lSeats[1] || { x: 1222, y: 234, dir: 3 } };

        var pool = [];
        for (var i = 0; i < ElvenData.VILLAGERS.length; i++) {
            var v = ElvenData.VILLAGERS[i];
            if (!asgn[v.id] && !v.worksLate && !v.isLanternKeeper) pool.push(v);
        }
        for (var j = pool.length - 1; j > 0; j--) {
            var r = Math.floor(Math.random() * (j + 1));
            var tmp = pool[j]; pool[j] = pool[r]; pool[r] = tmp;
        }
        var p = 0;
        for (var s = 0; s < sSeats.length && p < pool.length; s++) asgn[pool[p++].id] = { mode: "concert", spot: sSeats[s] };
        for (var c = 3; c < cSeats.length && p < pool.length; c++) asgn[pool[p++].id] = { mode: "council", spot: cSeats[c] };
        while (p < pool.length) {
            var hv = pool[p++];
            asgn[hv.id] = { mode: "hall", spot: { x: hv.hall.x, y: hv.hall.y, dir: 3 } };
        }
        root.eveningAssignments = asgn;
    }

    function syncSleepingHouses() {
        var homeLightMap = {
            "healing_lamp": ["elanor"],              "nw_hearth": ["thalorien", "miriel", "faelar"],
            "ne_hearth": ["fingolwen", "nimloth", "tinnu"], "obs_star": ["orophin"],
            "forge_crucible": ["thalorien"],         "ranger_hearth": ["caelumir", "taurielis"],
            "fern_hearth": ["vanya"],                "bakery_hearth": ["idril"],
            "weaver_lamp": ["miriel"],               "song_brazier": ["lindirion"],
            "cons_lantern": ["aredhel", "calenon"],  "willow_hearth": ["calenon", "aredhel", "elowen"],
            "dewdrop_glow": ["mycelin_dewdrop"],     "biscuit_glow": ["mycelin_biscuit"],
            "clover_glow": ["mycelin_clover"]
        };
        var sleepingMap = {};
        for (var lid in homeLightMap) {
            var res = homeLightMap[lid];
            var allAsleep = true;
            for (var i = 0; i < res.length; i++) {
                var ev = root.getVillagerItem(res[i]);
                if (!ev || !ev.isSleeping) { allAsleep = false; break; }
            }
            if (allAsleep) sleepingMap[lid] = true;
        }
        lightingOverlay.sleepingHouseIds = sleepingMap;
    }

    Component.onCompleted: {
        assignEveningGatherings();
        syncSleepingHouses();
    }

    onCurrentHourChanged: {
        if (currentHour >= 20 && currentHour < 23) {
            if (Object.keys(root.eveningAssignments).length === 0) assignEveningGatherings();
        } else if (Object.keys(root.eveningAssignments).length > 0) {
            root.eveningAssignments = {};
        }
        syncSleepingHouses();
    }

    // Unified Dialogue & Passing Micro-Emote Director
    VillageDialogueDirector {
        id: elvenDialogue
        simRunning: root.simRunning
        villagerRepeater: elvenRepeater
        dataModule: ElvenData
        weatherService: root.weatherService
        newsService: root.newsService
        ambientHub: root.ambientHub
        newsProbability: root.newsChance
        realmName: "Imladris"
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
        fireEmergency: root.hasActiveFire
        smiteOverlay: root.smiteOverlay
    }

    worldContent: [
        // 1. Live Waterfalls, River Shimmer, Autumn Leaves, Fireflies, Music Notes & Archery Arrows
        ElvenEffects {
            id: elvenEffects
            x: 0; y: 0; width: Config.WORLD_W; height: Config.WORLD_H
            z: 8
            simRunning: root.simRunning
            isNight: root.currentHour >= 18 || root.currentHour < 6
            isRaining: root.isRaining
            isSnowing: root.isSnowing
        },

        // 2. Interactive Elven Landmarks
        MouseArea {
            x: 1060; y: 146; width: 70; height: 58; z: 5; cursorShape: Qt.PointingHandCursor
            onClicked: {
                elvenEffects.triggerMirrorRipple(1095, 174);
                var cel = root.weatherService ? root.weatherService.celestialSummary : "Reading the night sky.";
                var fullNote = (root.weatherService && root.weatherService.isFullMoon)
                    ? "\nThe full moon hangs over the water."
                    : "\nStill water reflecting the canopy.";
                root.bubble.show("Sacred Mirror Pool", "Lunar Reflection", cel + fullNote, 1095, 160);
            }
        },
        MouseArea { x: 1341; y: 324; width: 88; height: 82; z: 5; cursorShape: Qt.PointingHandCursor; onClicked: root.showCelestialReading(1385, 360) },
        MouseArea { x: 239;  y: 180; width: 102; height: 76; z: 5; cursorShape: Qt.PointingHandCursor; onClicked: root.showWellbeingStatus("Elanor", "House of Healing · Break Reminders", 290, 214) },
        MouseArea { x: 1032; y: 482; width: 68; height: 56; z: 5; cursorShape: Qt.PointingHandCursor; onClicked: root.startHarpConcert(true) },
        MouseArea { x: 314;  y: 546; width: 116; height: 58; z: 5; cursorShape: Qt.PointingHandCursor; onClicked: elvenEffects.fireElvenArrow(332, 572) },
        MouseArea { x: 374;  y: 424; width: 58; height: 40; z: 5; cursorShape: Qt.PointingHandCursor; onClicked: elvenEffects.burstStarSparks(395, 440, 18) },
        MouseArea {
            x: 806; y: 472; width: 78; height: 66; z: 5; cursorShape: Qt.PointingHandCursor
            onClicked: {
                elvenEffects.triggerChimeRing(845, 505);
                var seats = ElvenData.COUNCIL_SEATS || [];
                var invited = 0;
                for (var i = 0; i < elvenRepeater.count && invited < seats.length; i++) {
                    var ev = elvenRepeater.itemAt(i);
                    if (ev && !ev.isSleeping && !ev.isAway && !ev.inDialogue && !ev.isMoving && !ev.busyWithEvent && Math.hypot(ev.currentX - 845, ev.currentY - 505) < 360) {
                        var sp = seats[invited++];
                        ev.targetFacingDir = sp.dir;
                        ev.navigateTo(ElvenData.getPath({ x: ev.currentX, y: ev.currentY }, sp));
                    }
                }
            }
        },
        MouseArea {
            x: 616; y: 662; width: 146; height: 94; z: 4; cursorShape: Qt.PointingHandCursor
            onClicked: function(mouse) {
                var wx = x + mouse.x; var wy = y + mouse.y;
                elvenEffects.dropBreadcrumbs(wx, wy);
                swanAlqualonde.swimTo(wx - 8, wy);
                swanVingilot.swimTo(wx + 8, wy);
            }
        },
        MouseArea {
            x: 744; y: 696; width: 64; height: 42; z: 5; cursorShape: Qt.PointingHandCursor
            onClicked: { elvenEffects.spawnJumpingTrout(712, 712); root.startSwanSkiffExcursion(false); }
        },
        MouseArea {
            x: 726; y: 472; width: 56; height: 50; z: 5; cursorShape: Qt.PointingHandCursor
            onClicked: { elvenEffects.triggerChimeRing(754, 496); root.bubble.show("Birch Swing", "Central Glade", "Gave the silver-birch swing a gentle push into the falling petals.", 754, 496); }
        },
        MouseArea {
            x: 1068; y: 678; width: 120; height: 84; z: 5; cursorShape: Qt.PointingHandCursor
            onClicked: { elvenEffects.burstStarSparks(1126, 720, 10); root.bubble.show("Golden Orchard", "Pear & Mallorn Grove", "Ripe golden pears rustle beneath the autumn leaves.", 1126, 720); }
        },
        MouseArea {
            x: 1044; y: 398; width: 62; height: 50; z: 5; cursorShape: Qt.PointingHandCursor
            onClicked: { elvenEffects.burstStarSparks(1068, 422, 8); root.bubble.show("Star-Silk Trellis", "Miriel's Dye Yard", "Teal and silver ribbons ripple cleanly in the valley breeze.", 1068, 422); }
        },
        MouseArea {
            x: 540; y: 84; width: 64; height: 68; z: 5; cursorShape: Qt.PointingHandCursor
            onClicked: { elvenEffects.spawnJumpingTrout(568, 152); root.bubble.show("Great North Waterfall", "Bruinen Headwaters", "Cool mist sparkles across the mossy grotto stones.", 568, 128); }
        },
        MouseArea {
            x: 410; y: 720; width: 68; height: 56; z: 5; cursorShape: Qt.PointingHandCursor
            onClicked: { elvenEffects.burstStarSparks(440, 744, 6); root.bubble.show("Lembas Bakery", "Idril's Oven", "Warm honey-lembas and acorn biscuits cooling on the sill.", 440, 744); }
        },

        // 3. The 23 Active Villagers (20 Elves + 3 Mycelin Assistants)
        Repeater {
            id: elvenRepeater
            model: ElvenData.VILLAGERS
            delegate: ElvenVillager {
                id: elfItem
                required property var modelData
                required property int index
                villagerData: modelData
                villagerIndex: index
                isUserHidden: root.isVillagerHidden(modelData.id)
                isAway: isUserHidden || !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway("elven", modelData.id))
                simRunning: root.simRunning && !isAway
                ecoActive: root.ecoActive
                currentHour: root.currentHour
                currentMinute: root.currentMinute
                isRaining: root.isRaining
                isSnowing: root.isSnowing
                eveningTarget: root.eveningAssignments[modelData.id] || null
                spreadDestinationFn: root.spreadDestination
                useExternalNameTag: true

                onIsHoveredChanged: {
                    if (isHovered) root.hoveredVillager = elfItem;
                    else if (root.hoveredVillager === elfItem) root.hoveredVillager = null;
                }
                onArcheryShotFired: function(sx, sy) { elvenEffects.fireElvenArrow(sx, sy); }
                onForgeSparkFired: function(sx, sy) { elvenEffects.burstStarSparks(sx, sy, 10); }
                onHarpNotePlayed: function(sx, sy) { elvenEffects.emitHarpNotes(sx, sy, 2); }

                Component.onCompleted: {
                    var h = root.currentHour, m = root.currentMinute;
                    if (modelData.id === "vagrant" && modelData.shelter && (root.isRaining || root.isSnowing || h >= 19 || h < 6)) {
                        setLocation(modelData.shelter.x, modelData.shelter.y, modelData.shelter.dir || 0);
                        return;
                    }
                    if (modelData.isLanternKeeper && (h >= 18 || h < 6)) {
                        var l0 = ElvenData.LANTERN_ROUTE[0];
                        setLocation(l0.x, l0.y, l0.dir);
                        return;
                    }
                    var isReverie = (modelData.id === "silmariel" || modelData.id === "lindirion");
                    var isEarly = (modelData.id === "idril");
                    var sleepingNow = modelData.worksLate
                        ? (h >= (modelData.sleepStartHour || 3) && h < (modelData.sleepEndHour || 9))
                        : (modelData.isChild
                            ? (h > 20 || (h === 20 && m >= 30) || h < 7 || (h === 7 && m < 30))
                            : (isReverie
                                ? (h >= 2 && (h < 6 || (h === 6 && m < 30)))
                                : (isEarly
                                    ? (h >= 23 || h < 4)
                                    : (h >= 23 || h < 6 || (h === 6 && m < 30)))));
                    if (sleepingNow) {
                        var b = modelData.bed || modelData.home;
                        setLocation(b.x, b.y, 0);
                    } else if (modelData.isChild && (root.isRaining || root.isSnowing) && modelData.home) {
                        var safeCh = ElvenData.pushOutsideSolidProps(modelData.home.x, modelData.home.y);
                        setLocation(safeCh.x, safeCh.y, 0);
                    } else if (modelData.worksLate || (h >= 7 && h < 20)) {
                        var spots0 = modelData.workSpots || [];
                        var wPick = (spots0.length > 0) ? spots0[index % spots0.length] : modelData.work;
                        var d0 = (wPick && wPick.dir !== undefined) ? wPick.dir : 0;
                        if ((index % 3 === 1) && modelData.home) {
                            var sh0 = ElvenData.pushOutsideSolidProps(modelData.home.x, modelData.home.y);
                            setLocation(sh0.x, sh0.y, 0);
                            var dest0 = ElvenData.pushOutsideSolidProps(wPick.x, wPick.y);
                            targetFacingDir = d0;
                            Qt.callLater(function() { navigateTo(ElvenData.getPath({ x: sh0.x, y: sh0.y }, dest0)); });
                        } else {
                            var sw = ElvenData.pushOutsideSolidProps(wPick.x, wPick.y);
                            setLocation(sw.x, sw.y, d0);
                        }
                    } else if (h >= 20 && h < 23) {
                        if (Object.keys(root.eveningAssignments).length === 0) root.assignEveningGatherings();
                        var ev = root.eveningAssignments[modelData.id];
                        var es = (ev && ev.spot) ? ev.spot : modelData.hall;
                        var safeEv = ElvenData.pushOutsideSolidProps(es.x, es.y);
                        setLocation(safeEv.x, safeEv.y, es.dir !== undefined ? es.dir : 0);
                    } else {
                        var sh = ElvenData.pushOutsideSolidProps(modelData.home.x, modelData.home.y);
                        setLocation(sh.x, sh.y, 0);
                    }
                }

                onVillagerClicked: function(data, sx, sy) {
                    var fc = root.fireClickLineFor(elfItem);
                    if (fc) {
                        root.bubble.showEmergency(data.name, fc.role, fc.line, sx, sy, 3600);
                        return;
                    }
                    if (elfItem.isSleeping) { root.bubble.show(data.name, data.role + " · Resting", "Resting quietly until morning.", sx, sy); return; }
                    if (data.id === "caelumir") {
                        root.bubble.show(data.name, data.role + " · Scout Report", "Checking the latest free game dispatches from beyond the valley.", sx, sy);
                        root.scoutClicked(data);
                        return;
                    }
                    if (data.id === "orophin") { root.showCelestialReading(sx, sy); return; }
                    if ((root.currentHour >= 23 || root.currentHour < 5) && (data.id === "vanya" || data.id === "silmariel" || data.id === "lindirion" || data.id === "idril")) {
                        var nightLines = [
                            "Still awake at this hour?",
                            "Quiet watch along the river tonight.",
                            "The pool clears nicely once the valley sleeps."
                        ];
                        root.bubble.show(data.name, data.role + " · Night Watch", nightLines[Math.floor(Math.random() * nightLines.length)], sx, sy);
                        return;
                    }
                    if (data.id === "elanor" || data.id === "silmariel") { root.showWellbeingStatus(data.name, data.role, sx, sy); return; }
                    var thoughts = data.thoughts || ["Mae govannen, traveler."];
                    root.bubble.show(data.name, data.role, thoughts[Math.floor(Math.random() * thoughts.length)], sx, sy);
                }
            }
        },

        // 4. Visiting Daytime Traders
        Repeater {
            id: elvenVisitorRepeater
            model: (root.travelService && root.travelService.version >= 0) ? root.travelService.visitorsFor("elven") : []
            delegate: VillageVisitor {
                required property var modelData
                tripData: modelData; travelService: root.travelService; simRunning: root.simRunning
                originLabel: root.travelService ? root.travelService.realmLabel(modelData.origin) : "Neighboring Valley"
                entryPoint: (modelData && modelData.origin === "undercanopy") ? ({ x: 1142, y: 868 }) : ({ x: 626, y: -8 })
                pathFn: ElvenData.getPath
                onVisitorDeparted: function(trip) { if (root.travelService) root.travelService.completeTrip(trip.origin, trip.id); }
                tradeSpots: [{ x: 845, y: 528, dir: 3 }, { x: 895, y: 412, dir: 3 }, { x: 440, y: 754, dir: 3 }, { x: 1155, y: 444, dir: 3 }]
                onVisitorClicked: function(trip, sx, sy) {
                    var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                    var gossip = root.travelService ? root.travelService.getRealmGossip(trip.origin, root.weatherService) : "";
                    root.bubble.show(trip.name, trip.role + " · Visiting from " + org, trip.tradeLine + (gossip.length > 0 ? ("\n" + gossip) : ""), sx, sy);
                }
                onVisitorTradeChatter: function(trip, sx, sy) {
                    if (!root.bubble.active) {
                        var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                        var line = (Math.random() < 0.5 && root.travelService) ? root.travelService.getRealmGossip(trip.origin, root.weatherService) : trip.tradeLine;
                        root.bubble.show(trip.name, "Trading " + trip.goods + " · From " + org, line, sx, sy);
                    }
                }
            }
        },

        // 5. Steeds, Swan Skiff, Swans, White Harts, Nightingale & Latrine
        VillageHorse {
            horseName: "Asfaloth"; horseRole: "Elven Silver-White Steed"
            spriteSource: Config.assetUrl("elven_steed_white.png")
            minX: 268; maxX: 396; minY: 376; maxY: 406; currentX: 312; currentY: 394; facingDirection: 2; moveSpeed: 18.0; detourY: 398
            obstacles: [{ x1: 262, y1: 346, x2: 320, y2: 372 }, { x1: 328, y1: 340, x2: 412, y2: 364 }]
            stallX: 352; stallY: 376
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Shakes his silver mane softly beside the steed pavilion.", sx, sy - 6); }
        },
        VillageHorse {
            horseName: "Rochallor"; horseRole: "Elven Meadow Steed"
            spriteSource: Config.assetUrl("elven_steed_white.png")
            minX: 268; maxX: 396; minY: 376; maxY: 406; currentX: 356; currentY: 400; facingDirection: 1; moveSpeed: 15.0; detourY: 398
            obstacles: [{ x1: 262, y1: 346, x2: 320, y2: 372 }, { x1: 328, y1: 340, x2: 412, y2: 364 }]
            stallX: 388; stallY: 376
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Trots calmly along the sunlit paddock fence.", sx, sy - 6); }
        },
        VillageSkiff {
            id: swanSkiff
            spriteSource: Config.assetUrl("elven_swan_skiff.png")
            dockX: 762; dockY: 728; currentX: 762; currentY: 728; targetX: 762; targetY: 728; moveSpeed: 20.0; simRunning: root.simRunning
            waypoints: [
                { x: 724, y: 734, fishMs: 0 }, { x: 658, y: 722, fishMs: 4200 }, { x: 646, y: 686, fishMs: 0 },
                { x: 706, y: 678, fishMs: 4200 }, { x: 752, y: 700, fishMs: 0 }, { x: 762, y: 728, fishMs: 0 }
            ]
            onSkiffClicked: root.startSwanSkiffExcursion(false)
            onExcursionFinished: {
                if (root.activeBoatElf) {
                    root.activeBoatElf.inBoat = false; root.activeBoatElf.busyWithEvent = false;
                    root.activeBoatElf.setLocation(774, 710, 1); root.activeBoatElf.showEmote("heart", 2200);
                    root.activeBoatElf = null;
                }
            }
        },
        ElvenSwan {
            id: swanAlqualonde; swanName: "Alqualondë"; currentX: 662; currentY: 702; targetX: 748; targetY: 712
            shelterX: 644; shelterY: 676; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing; simRunning: root.simRunning
            onSwanClicked: function(name, sx, sy) { root.bubble.show(name, "White Lagoon Swan", "Drifting beneath the willows.", sx, sy - 6); }
        },
        ElvenSwan {
            id: swanVingilot; swanName: "Vingilot"; currentX: 742; currentY: 724; targetX: 646; targetY: 696
            shelterX: 668; shelterY: 678; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing; simRunning: root.simRunning
            onSwanClicked: function(name, sx, sy) { root.bubble.show(name, "White Lagoon Swan", "Paddling past the reeds.", sx, sy - 6); }
        },
        VillageHorse {
            id: hartElen; horseName: "Elen"; horseRole: "Royal White Hart"
            spriteSource: Config.assetUrl("elven_deer.png")
            minX: 774; maxX: 862; minY: 566; maxY: 624; currentX: 818; currentY: 596; facingDirection: 1; moveSpeed: 16.0; simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Grazing on the ridge above the lagoon.", sx, sy - 6); }
        },
        VillageHorse {
            id: hartCala; horseName: "Cala"; horseRole: "White Forest Hart"
            spriteSource: Config.assetUrl("elven_deer.png")
            minX: 1084; maxX: 1210; minY: 678; maxY: 736; currentX: 1148; currentY: 706; facingDirection: 2; moveSpeed: 17.0; simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Browsing the orchard edge.", sx, sy - 6); }
        },
        GenericFauna {
            faunaName: "Lómelindë"; faunaRole: "Rivendell Nightingale"; spriteAsset: "animal_bird.png"
            minX: 710; maxX: 790; minY: 460; maxY: 530; currentX: 746; currentY: 492
            moveSpeed: 28.0; bobAmp: 2.0; shelterOnRain: true
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            clickLines: ["Trills a silver note echoing off the birch arbor.", "Hops beside the council stones humming softly."]
            onFaunaClicked: function(name, role, line, sx, sy) {
                elvenEffects.emitHarpNotes(sx, sy - 8, 2);
                root.bubble.show(name, role, line, sx, sy - 6);
            }
        },
        GenericFauna {
            faunaName: "Nimloth-Dove"; faunaRole: "Silver-Glade Dove"; spriteAsset: "animal_bird.png"
            minX: 945; maxX: 1075; minY: 452; maxY: 524; currentX: 1008; currentY: 486
            moveSpeed: 26.0; bobAmp: 2.0; shelterOnRain: true; shelterAtNight: true
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            clickLines: ["Settles softly near the Song-Shell lawn.", "Preens white feathers in a patch of sunlit leaves."]
            onFaunaClicked: function(name, role, line, sx, sy) {
                elvenEffects.emitHarpNotes(sx, sy - 8, 1);
                root.bubble.show(name, role, line, sx, sy - 6);
            }
        },
        GenericFauna {
            id: brambleKit
            faunaName: "Bramble-Kit"; faunaRole: "Golden Orchard Fox"; spriteAsset: "animal_fox.png"
            minX: 1078; maxX: 1212; minY: 682; maxY: 742; currentX: 1144; currentY: 716
            moveSpeed: 22.0; shelterOnRain: true
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining || root.isSnowing
            clickLines: ["Sniffs beneath the pear trees for fallen fruit.", "Flicks a bright russet tail along the garden wall."]
            onFaunaClicked: function(name, role, line, sx, sy) {
                root.bubble.show(name, role, line, sx, sy - 6);
            }
        },
        VillageNightCritter {
            critterName: "Aurelion"; critterRole: "Starlight Spirit"
            spriteAsset: "elven_deer.png"; frameW: 24; frameH: 24
            renderOpacity: 0.78; glowColor: "#55a8e6ff"; moveSpeed: 22
            startHour: 20; endHour: 6
            currentHour: root.currentHour; isRaining: root.isRaining; simRunning: root.simRunning
            waypoints: [
                { x: 1095, y: 214 }, { x: 940, y: 360 }, { x: 845, y: 482 },
                { x: 720, y: 620 }, { x: 580, y: 480 }
            ]
            clickLines: [
                "A pale stag walking the night trail.",
                "Pauses beside the Mirror Pool.",
                "Quiet hooves across the damp grass."
            ]
            onCritterClicked: function(name, role, line, sx, sy) { root.bubble.show(name, role, line, sx, sy); }
        },
        VillageNightCritter {
            critterName: "Silvawisp"; critterRole: "Moon Moth"
            spriteAsset: "mycelin_moth.png"; frameW: 16; frameH: 16
            renderOpacity: 0.9; glowColor: "#44c8fff0"; moveSpeed: 24
            startHour: 20; endHour: 6
            currentHour: root.currentHour; isRaining: root.isRaining; simRunning: root.simRunning
            waypoints: [
                { x: 1084, y: 230 }, { x: 1160, y: 380 }, { x: 1066, y: 524 },
                { x: 980, y: 510 }
            ]
            clickLines: [
                "Pale wings circling the lantern glass.",
                "Hovering near the birch arbor.",
                "A moth dusted with faint pollen."
            ]
            onCritterClicked: function(name, role, line, sx, sy) { root.bubble.show(name, role, line, sx, sy); }
        },
        VillageLatrine {
            style: "elven"; doorX: 1426; doorY: 524; villagerRepeater: elvenRepeater; simRunning: root.simRunning
            sendFn: function(v, dx, dy) { var p = ElvenData.getPath({ x: v.currentX, y: v.currentY }, { x: dx, y: dy }); if (p && p.length > 0) v.navigateTo(p); }
        },

        // 6. Five Roaming Forest Ents
        ElvenEnt {
            id: entFangornis; entName: "Fangornis"; entRole: "Elder Oak Ent"; spriteSource: Config.assetUrl("elven_ent_oak.png")
            isJuvenile: false; currentX: 754; currentY: 496; lastNodeKey: "birch_swing"; facingDirection: 0; moveSpeed: 9.8; simRunning: root.simRunning
            patrolNodes: ["birch_swing", "council_w", "council_s", "bridge3_e", "se_lagoon_shore", "council_e", "bridge2_e"]
            quotes: ["Hoom, hom. The Bruinen runs steady over the stones today.", "Do not be hasty. Good roots take centuries to settle."]
            onEntClicked: function(name, role, quote, sx, sy) { root.bubble.show(name, role, quote, sx, sy); }
        },
        ElvenEnt {
            id: entBregalad; entName: "Bregalad"; entRole: "Young Oak Ent"; spriteSource: Config.assetUrl("elven_ent_oak_young.png")
            isJuvenile: true; currentX: 455; currentY: 616; lastNodeKey: "sw_clearing"; facingDirection: 2; moveSpeed: 15.2; simRunning: root.simRunning
            patrolNodes: ["sw_clearing", "sw_river_bend", "bridge3_w", "bridge3_e", "council_w", "bridge2_e", "bridge2_w", "forge_door"]
            quotes: ["Hoo. The swans are out on the lagoon early today.", "The elders say I walk too fast. I just want to cross every bridge before dusk."]
            onEntClicked: function(name, role, quote, sx, sy) { root.bubble.show(name, role, quote, sx, sy); }
        },
        ElvenEnt {
            id: entAldalome; entName: "Aldalómë"; entRole: "Elder Autumn-Beech Ent"; spriteSource: Config.assetUrl("elven_ent_beech.png")
            isJuvenile: false; currentX: 1095; currentY: 242; lastNodeKey: "mirror_overlook"; facingDirection: 0; moveSpeed: 10.4; simRunning: root.simRunning
            patrolNodes: ["north_junc", "ne_villa_door", "mirror_overlook", "lore_door", "east_loop_mid", "silk_trellis", "council_n"]
            quotes: ["Hoom. Beech leaves are turning early along the north ridge.", "The pool up here holds the same sky it held in the first springs."]
            onEntClicked: function(name, role, quote, sx, sy) { root.bubble.show(name, role, quote, sx, sy); }
        },
        ElvenEnt {
            id: entLasselanta; entName: "Lasselanta"; entRole: "Young Autumn-Beech Ent"; spriteSource: Config.assetUrl("elven_ent_beech_young.png")
            isJuvenile: true; currentX: 1126; currentY: 726; lastNodeKey: "golden_orchard"; facingDirection: 1; moveSpeed: 15.6; simRunning: root.simRunning
            patrolNodes: ["golden_orchard", "cons_door", "se_lagoon_shore", "council_e", "east_crossroad", "weaver_door", "east_loop_mid"]
            quotes: ["Catching falling leaves beats standing still all afternoon.", "The orchard pears are ripe. Cala has been eyeing them too."]
            onEntClicked: function(name, role, quote, sx, sy) { root.bubble.show(name, role, quote, sx, sy); }
        },
        ElvenEnt {
            id: entMalleth; entName: "Malleth"; entRole: "Elder Silver Mallorn Ent"; spriteSource: Config.assetUrl("elven_ent_mallorn.png")
            isJuvenile: false; currentX: 460; currentY: 250; lastNodeKey: "nw_villa_door"; facingDirection: 2; moveSpeed: 10.0; simRunning: root.simRunning
            patrolNodes: ["north_junc", "bridge1_w", "nw_villa_door", "healing_door", "west_mid_junc", "paddock_gate", "bridge2_w", "bridge2_e"]
            quotes: ["Walk easy, friend. The dew makes the mossy stones slick.", "Asfaloth and Rochallor always nod when I pass the paddock."]
            onEntClicked: function(name, role, quote, sx, sy) { root.bubble.show(name, role, quote, sx, sy); }
        },

        // 7. Unified Elven Lighting Overlay
        ElvenLightingOverlay {
            id: lightingOverlay
            z: 1230
            simRunning: root.simRunning
            showRoofs: root.showRoofs
            isCloudy: root.isCloudy
            isSnowing: root.isSnowing
            moonFactor: (root.weatherService && root.weatherService.moonFactor !== undefined) ? root.weatherService.moonFactor : 0.5
            currentHour: root.currentHour
            currentMinute: root.currentMinute
            readonly property var watchElf: root.getVillagerItem("vanya")
            watchActive: !!(watchElf && watchElf.isLanternWatch && !watchElf.isSleeping)
            watchX: watchElf ? watchElf.currentX : 725
            watchY: watchElf ? watchElf.currentY : 492
        }
    ]

    // ── Living Imladris Spectacles: Harp Concert · Lantern Rounds · Tag · Entmoot · Swan Feeding · Archery Duel ──
    property var concertParticipants: []
    property var _vanyaOnReach: null
    function startHarpConcert(showBubble) {
        var lin = root.getVillagerItem("lindirion");
        if (!lin || lin.isSleeping) return;
        root.concertActive = true; lin.busyWithEvent = true; lin.targetFacingDir = 0;
        var participants = [lin];
        lin.navigateTo(ElvenData.getPath({ x: lin.currentX, y: lin.currentY }, { x: 1066, y: 514 }));
        var benches = ElvenData.SONG_BENCHES || [];
        var seated = 0;
        for (var i = 0; i < elvenRepeater.count && seated < benches.length; i++) {
            var ev = elvenRepeater.itemAt(i);
            if (!ev || !ev.villagerData || ev.isSleeping || ev.isAway || ev.inDialogue || ev.inBoat || ev.carriedItemIndex >= 0 || ev.villagerData.id === "lindirion" || ev.villagerData.isLanternKeeper) continue;
            var seat = benches[seated++];
            ev.busyWithEvent = true; ev.targetFacingDir = seat.dir;
            participants.push(ev);
            ev.navigateTo(ElvenData.getPath({ x: ev.currentX, y: ev.currentY }, seat));
        }
        root.concertParticipants = participants;
        elvenEffects.emitHarpNotes(1066, 504, 5);
        if (showBubble) root.bubble.show("Lindirion's Song-Shell Concert", "Harp Ballad", "Harp notes drifting out from the birch arbor.", 1066, 504);
        concertEndTimer.restart();
    }

    Timer {
        id: concertEndTimer; interval: 38000; repeat: false
        onTriggered: {
            root.concertActive = false;
            var list = root.concertParticipants || [];
            for (var i = 0; i < list.length; i++) {
                var ev = list[i];
                if (ev && ev.busyWithEvent && !ev.inBoat && ev.carriedItemIndex < 0 && ev.villagerData && !ev.villagerData.isLanternKeeper) {
                    ev.busyWithEvent = false;
                }
            }
            root.concertParticipants = [];
        }
    }

    function startVanyaLanternRounds() {
        if (root.vanyaLighting) return;
        var vanya = root.getVillagerItem("vanya");
        if (!vanya || vanya.isSleeping) return;
        root.vanyaLighting = true; root.vanyaLampIdx = 0; vanya.busyWithEvent = true;
        lightingOverlay.resetDuskLamps();
        vanyaStepTimer.restart();
    }

    Timer {
        id: vanyaStepTimer; interval: 1200; repeat: false
        onTriggered: {
            var vanya = root.getVillagerItem("vanya");
            var route = ElvenData.LANTERN_ROUTE || [];
            if (!vanya || !root.vanyaLighting || route.length === 0) return;
            if (root.vanyaLampIdx >= route.length) {
                lightingOverlay.lightAllLamps(); root.vanyaLighting = false; vanya.busyWithEvent = false; return;
            }
            var stop = route[root.vanyaLampIdx];
            vanya.targetFacingDir = stop.dir !== undefined ? stop.dir : 0;
            var path = ElvenData.getPath({ x: vanya.currentX, y: vanya.currentY }, stop);
            if (!path || path.length === 0) {
                lightingOverlay.lightNearestLamp(stop.x, stop.y, 160); root.vanyaLampIdx += 1; vanyaStepTimer.restart(); return;
            }
            if (root._vanyaOnReach) {
                try { vanya.reachedDestination.disconnect(root._vanyaOnReach); } catch (e) {}
                root._vanyaOnReach = null;
            }
            var onReach = function() {
                if (root._vanyaOnReach) {
                    try { vanya.reachedDestination.disconnect(root._vanyaOnReach); } catch (e) {}
                    root._vanyaOnReach = null;
                }
                lightingOverlay.lightNearestLamp(vanya.currentX, vanya.currentY, 180);
                root.vanyaLampIdx += 1; vanyaStepTimer.restart();
            };
            root._vanyaOnReach = onReach;
            vanya.reachedDestination.connect(onReach);
            if (!vanya.navigateTo(path)) {
                try { vanya.reachedDestination.disconnect(onReach); } catch (e) {}
                root._vanyaOnReach = null;
                lightingOverlay.lightNearestLamp(stop.x, stop.y, 160);
                root.vanyaLampIdx += 1;
                vanyaStepTimer.restart();
            }
        }
    }

    property bool entmootActive: false
    property int entmootPhase: 0
    function startEntmoot() {
        if (root.entmootActive) return;
        root.entmootActive = true; root.entmootPhase = 0;
        entFangornis.inEvent = true; entAldalome.inEvent = true; entMalleth.inEvent = true; entBregalad.inEvent = true; entLasselanta.inEvent = true;
        entFangornis.goToNode("council_w"); entAldalome.goToNode("council_n"); entMalleth.goToNode("council_e");
        entBregalad.goToNode("council_s"); entLasselanta.goToNode("birch_swing");
        entmootTimer.restart();
    }

    Timer {
        interval: 145000; running: root.simRunning && root.currentHour >= 8 && root.currentHour < 22; repeat: true
        onTriggered: if (!root.hasActiveFire && !root.entmootActive && Math.random() < 0.72) root.startEntmoot()
    }
    Timer {
        id: entmootTimer; interval: 7500; repeat: true; running: false
        onTriggered: {
            root.entmootPhase += 1;
            var ringLoop = ["council_s", "council_e", "council_n", "council_w"];
            entBregalad.goToNode(ringLoop[root.entmootPhase % 4]);
            entLasselanta.goToNode(ringLoop[(root.entmootPhase + 2) % 4]);
            if (root.entmootPhase === 2) {
                entFangornis.faceTowards(845, 505); entAldalome.faceTowards(845, 505); entMalleth.faceTowards(845, 505);
                if (!root.bubble.active) root.bubble.show("Fangornis", "Entmoot · Council Ring", "Hoom, hom. Good morning, old friends. Or is it afternoon already?", entFangornis.currentX, entFangornis.currentY - 22);
            } else if (root.entmootPhase === 3 && !root.bubble.active) {
                root.bubble.show("Aldalómë", "Entmoot · Council Ring", "Do not be hasty, Fangornis. We have only just finished saying hello.", entAldalome.currentX, entAldalome.currentY - 22);
            } else if (root.entmootPhase === 4 && !root.bubble.active) {
                root.bubble.show("Bregalad", "Impatient Young Ent", "Hoo. While you elders were greeting each other, Lasselanta and I lapped the ring twice.", entBregalad.currentX, entBregalad.currentY - 16);
            } else if (root.entmootPhase >= 5) {
                entFangornis.inEvent = false; entAldalome.inEvent = false; entMalleth.inEvent = false; entBregalad.inEvent = false; entLasselanta.inEvent = false;
                root.entmootActive = false; entmootTimer.stop();
            }
        }
    }

    property bool breakRemindersEnabled: true
    property int activeMinutesSinceBreak: 0
    property int breakPromptIdx: 0

    function showCelestialReading(sx, sy) {
        var ws = root.weatherService;
        var summary = ws ? ws.celestialSummary : "Observing the constellations.";
        var note = (ws && ws.isFullMoon) ? "Full moon tonight. The Mirror Pool is bright."
            : "The astrolabe matches tonight's lunar phase.";
        elvenEffects.triggerMirrorRipple(1095, 174);
        root.bubble.show("Orophin", "Master Astromancer · Sky Chart", summary + "\n" + note, sx, sy);
    }

    function showWellbeingStatus(speaker, role, sx, sy) {
        var stateTxt = root.breakRemindersEnabled
            ? ("Gentle posture & break reminders are ON (" + root.activeMinutesSinceBreak + " min since last break).")
            : "Gentle posture & break reminders are paused.";
        var refs = ElvenData.SILMARIEL_REFLECTIONS;
        var tip = refs[Math.floor(Math.random() * refs.length)];
        var btn = root.breakRemindersEnabled ? "Reset Break Timer" : "Enable Break Reminders";
        root.bubble.showWithAction(speaker, role, tip + "\n" + stateTxt, sx, sy, btn, function() {
            root.breakRemindersEnabled = true; root.activeMinutesSinceBreak = 0;
            root.bubble.show(speaker, role, "Break timer refreshed. Take things at your own pace.", sx, sy);
        });
    }

    Timer {
        interval: 60000; running: root.simRunning && root.breakRemindersEnabled; repeat: true
        onTriggered: {
            root.activeMinutesSinceBreak += 1;
            if (root.activeMinutesSinceBreak >= 55) {
                root.activeMinutesSinceBreak = 0;
                var prompts = [
                    { who: "elanor", title: "Posture Check", msg: "Drop your shoulders, unclench your jaw, and sit tall for a moment." },
                    { who: "silmariel", title: "20-20-20 Eye Rest", msg: "Look at something distant for 20 seconds and give your eyes a break from the screen." },
                    { who: "elanor", title: "Hydration Pause", msg: "Good time for a sip of water and a quick stretch." }
                ];
                var p = prompts[root.breakPromptIdx++ % prompts.length];
                var v = root.getVillagerItem(p.who);
                var bx = v ? v.currentX : 845; var by = v ? v.currentY : 505;
                elvenEffects.emitHarpNotes(bx, by - 12, 2);
                root.bubble.showWithAction(v ? v.villagerData.name : "Elanor", "Gentle Wellbeing · " + p.title, p.msg, bx, by, "Pause Reminders", function() {
                    root.breakRemindersEnabled = false;
                }, 10500);
            }
        }
    }

    function startSwanSkiffExcursion(showBubble) {
        if (swanSkiff.onExcursion) return;
        var pool = ["calenon", "aredhel", "elowen", "lirien", "belegorn", "fingolwen"];
        for (var i = 0; i < pool.length; i++) {
            var cand = root.getVillagerItem(pool[i]);
            if (cand && !cand.isSleeping && !cand.isAway && !cand.inDialogue && !cand.busyWithEvent && cand.carriedItemIndex < 0) {
                root.activeBoatElf = cand; cand.busyWithEvent = true; cand.inBoat = true; break;
            }
        }
        swanSkiff.startExcursion();
    }

    function dispatchElvenDelivery() {
        if (root.hasActiveFire || root.activeDeliveries.length >= 2 || root.currentHour < 7 || root.currentHour >= 20) return;
        var routes = [
            { who: "idril",     item: 0, dest: { x: 895, y: 398, dir: 3 }, kind: "lembas"  },
            { who: "elanor",    item: 3, dest: { x: 845, y: 486, dir: 0 }, kind: "herbs"   },
            { who: "thalorien", item: 4, dest: { x: 845, y: 528, dir: 3 }, kind: "mithril" },
            { who: "miriel",    item: 2, dest: { x: 895, y: 398, dir: 3 }, kind: "cloak"   },
            { who: "aredhel",   item: 1, dest: { x: 762, y: 416, dir: 3 }, kind: "fruit"   },
            { who: "faelar",    item: 3, dest: { x: 526, y: 404, dir: 2 }, kind: "herbs"   },
            { who: "belegorn",  item: 5, dest: { x: 845, y: 486, dir: 0 }, kind: "scroll"  }
        ];
        var startIdx = Math.floor(Math.random() * routes.length);
        for (var k = 0; k < routes.length; k++) {
            var pick = routes[(startIdx + k) % routes.length];
            var ev = root.getVillagerItem(pick.who);
            if (!ev || ev.isSleeping || ev.isAway || ev.inDialogue || ev.busyWithEvent || ev.inBoat || ev.carriedItemIndex >= 0) continue;
            if (Math.hypot(ev.currentX - pick.dest.x, ev.currentY - pick.dest.y) < 55) continue;
            ev.carriedItemIndex = pick.item; ev.busyWithEvent = true; ev.showEmote("spark", 1800);
            ev.targetFacingDir = pick.dest.dir;
            ev.navigateTo(ElvenData.getPath({ x: ev.currentX, y: ev.currentY }, pick.dest));
            var nxt = root.activeDeliveries.slice();
            nxt.push({ elf: ev, kind: pick.kind, dest: pick.dest, startMs: Date.now() });
            root.activeDeliveries = nxt;
            elvenDeliveryCheckTimer.start();
            return;
        }
    }

    Timer { interval: 1400; running: root.simRunning && root.currentHour >= 7 && root.currentHour < 20; repeat: false; onTriggered: { root.dispatchElvenDelivery(); root.dispatchElvenDelivery(); } }
    Timer { interval: 10500; running: root.simRunning && root.currentHour >= 7 && root.currentHour < 20; repeat: true; onTriggered: root.dispatchElvenDelivery() }
    Timer {
        id: elvenDeliveryCheckTimer; interval: 1100; repeat: true; running: false
        onTriggered: {
            if (root.activeDeliveries.length === 0) { stop(); return; }
            var keep = [];
            for (var i = 0; i < root.activeDeliveries.length; i++) {
                var d = root.activeDeliveries[i]; var ev = d.elf;
                if (!ev || (!ev.isMoving && Math.hypot(ev.currentX - d.dest.x, ev.currentY - d.dest.y) < 36) || (Date.now() - d.startMs) > 28000) {
                    if (ev) { ev.carriedItemIndex = -1; ev.busyWithEvent = false; ev.showEmote("heart", 2000); }
                    if (d.kind === "lembas") elvenEffects.lembasLoafCount = Math.min(5, elvenEffects.lembasLoafCount + 1);
                    if (d.kind === "mithril") elvenEffects.mithrilIngotCount = Math.min(5, elvenEffects.mithrilIngotCount + 1);
                } else {
                    keep.push(d);
                }
            }
            root.activeDeliveries = keep;
            if (keep.length === 0) stop();
        }
    }

    // Daily Event Scheduler
    Timer {
        interval: 18000; running: root.simRunning; repeat: true
        onTriggered: {
            var h = root.currentHour;
            if ((h === 13 || h === 16) && root.lastSkiffHour !== h && !swanSkiff.onExcursion) { root.lastSkiffHour = h; root.startSwanSkiffExcursion(!root.bubble.active); }
            if ((h === 15 || h === 19) && root.lastConcertHour !== h && !root.concertActive) { root.lastConcertHour = h; root.startHarpConcert(!root.bubble.active); }
            if (h === 17 && root.lastLanternHour !== h && !root.vanyaLighting) { root.lastLanternHour = h; root.startVanyaLanternRounds(); }
            if (h >= 19 && lightingOverlay.progressiveDuskActive) lightingOverlay.lightAllLamps();
        }
    }
}
