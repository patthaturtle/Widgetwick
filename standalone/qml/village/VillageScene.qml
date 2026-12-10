import QtQuick
import "../Singletons"
import "VillageConfig.js" as Config
import "VillageData.js" as VillageData
import "VillageDepthData.js" as DepthData

// Village 1 (Widgetwick) — Extends BaseVillageScene.
// Zero duplicated camera, panning, possession, depth-slice, snow-trail, precipitation,
// speech-bubble, hover-tag, or proximity-dialogue boilerplate.
BaseVillageScene {
    id: root

    biomeId: "main"
    dataModule: VillageData
    depthData: DepthData
    villagerRepeater: villagerRepeater
    dialogueDirector: mainDialogue

    property var eveningAssignments: ({})
    property bool ragnarMounted: false
    property int ragnarPatrolIdx: 0
    property bool linaLamplighting: false
    property int linaLampIdx: 0
    property bool concertActive: false
    property int lastMarketBellHour: -1
    property int lastConcertHour: -1
    property int lastPatrolHour: -1
    property int lastSkiffHour: -1
    property int lastLamplightHour: -1
    property double nextCargoCartAtMs: Date.now() + (30 + Math.random() * 20) * 60 * 1000
    property double nextMerchantAtMs: Date.now() + (35 + Math.random() * 30) * 60 * 1000
    property bool frostmaneHauling: false

    ambientCampfires: [{ x: 136, y: 304, scale: 1.0 }]
    ambientButterflies: [
        { x: 846,  y: 316, rx: 28, ry: 14, speed: 0.72, phase: 0.4 },
        { x: 1142, y: 540, rx: 24, ry: 12, speed: 0.80, phase: 2.3 },
        { x: 614,  y: 520, rx: 22, ry: 12, speed: 0.68, phase: 4.1 }
    ]
    ambientSongbirds: [
        { x: 686,  y: 108, col: 1, row: 0, hopRange: 14, phase: 0.5 },
        { x: 218,  y: 224, col: 0, row: 0, hopRange: 16, phase: 2.4 },
        { x: 1120, y: 620, col: 1, row: 1, hopRange: 14, phase: 4.2 }
    ]

    snowExtraEntitiesFn: function() {
        var out = [];
        for (var j = 0; j < visitorRepeater.count; j++) {
            var vis = visitorRepeater.itemAt(j);
            if (vis && vis.visible) out.push({ key: "vis_" + j, x: vis.currentX, y: vis.currentY, r: 5.0, step: 3.8 });
        }
        if (catMilo && !catMilo.isSleeping) out.push({ key: "cat", x: catMilo.currentX, y: catMilo.currentY, r: 3.4, step: 3.2 });
        var flock = [sheepWoolly, sheepClover, sheepBramble, sheepMeadow, sheepDaisy, sheepThistle, sheepFern, sheepCloud];
        for (var s = 0; s < flock.length; s++) {
            if (flock[s]) out.push({ key: "sh_" + s, x: flock[s].currentX, y: flock[s].currentY, r: 4.8, step: 3.6 });
        }
        if (horseStormhoof && !horseStormhoof.stabled) out.push({ key: "h0", x: horseStormhoof.currentX, y: horseStormhoof.currentY, r: 6.6 });
        if (horseFrostmane && !horseFrostmane.stabled) out.push({ key: "h1", x: horseFrostmane.currentX, y: horseFrostmane.currentY, r: 6.6 });
        if (cargoCart && cargoCart.isHauling) out.push({ key: "cart", x: cargoCart.currentX, y: cargoCart.currentY, r: 8.2 });
        if (travelingMerchant && travelingMerchant.active) out.push({ key: "merch", x: travelingMerchant.curX, y: travelingMerchant.curY, r: 8.2 });
        return out;
    }

    onCustomPossessInteract: function(v) {
        if (Math.hypot(v.currentX - 800, v.currentY - 678) < 56) {
            root.ringShrineBell(true);
            return true;
        }
        if (Math.hypot(v.currentX - 330, v.currentY - 310) < 56) {
            lakeEffects.burstForgeSparks(336, 310, 18, "#ffd75f");
            return true;
        }
        if (Math.hypot(v.currentX - 1418, v.currentY - 554) < 56) {
            lakeEffects.burstForgeSparks(1418, 554, 16, "#ff9e44");
            return true;
        }
        return false;
    }

    function scheduleNextCargoCart() {
        root.nextCargoCartAtMs = Date.now() + (30 + Math.random() * 25) * 60 * 1000;
    }

    function assignEveningGatherings() {
        var assignments = {};
        var cfSeats = VillageData.CAMPFIRE_SEATS || [];
        var libSeats = VillageData.LIBRARY_STUDY_SEATS || [];
        var concertSeats = VillageData.CONCERT_BENCHES || [];
        var watchRoute = VillageData.NIGHT_WATCH_ROUTE || [];

        // 1. Leif always tends the Lakeside Tavern bar
        assignments["leif"] = { mode: "tavern", spot: { x: 212, y: 50, dir: 0 } };

        // 2. Night Watchman & Lantern Patrol: Ragnar & Lina walk the lit village avenues
        if (watchRoute.length > 0) {
            assignments["ragnar"] = { mode: "watch", spot: watchRoute[0] };
            assignments["lina"]   = { mode: "watch", spot: watchRoute[Math.min(4, watchRoute.length - 1)] };
        }

        // 3. Soren's Twilight Amphitheater Lute Concert (stage at 720, 602)
        assignments["soren"] = { mode: "concert", spot: { x: 720, y: 602, dir: 0 } };

        // 4. Town Hall & Library Candlelight Study Salon (Vera, Klara, Arnheid, Rowan + 1 guest)
        var libScholars = ["vera", "klara", "arnheid", "rowan"];
        var libIdx = 0;
        for (var s = 0; s < libScholars.length && libIdx < libSeats.length; s++) {
            assignments[libScholars[s]] = { mode: "library", spot: libSeats[libIdx++] };
        }

        // Collect remaining villagers and shuffle so evening groups vary naturally each night
        var pool = [];
        for (var i = 0; i < VillageData.VILLAGERS.length; i++) {
            var v = VillageData.VILLAGERS[i];
            if (!assignments[v.id]) {
                pool.push(v);
            }
        }
        for (var j = pool.length - 1; j > 0; j--) {
            var r = Math.floor(Math.random() * (j + 1));
            var tmp = pool[j];
            pool[j] = pool[r];
            pool[r] = tmp;
        }

        var pCursor = 0;
        // Fill 1 more seat in Library Study Salon if available
        if (libIdx < libSeats.length && pCursor < pool.length) {
            assignments[pool[pCursor++].id] = { mode: "library", spot: libSeats[libIdx++] };
        }
        // Assign 4 villagers to the Amphitheater wooden benches for Soren's Evening Concert
        for (var cIdx = 0; cIdx < concertSeats.length && pCursor < pool.length; cIdx++) {
            assignments[pool[pCursor++].id] = { mode: "concert", spot: concertSeats[cIdx] };
        }
        // Assign 4-5 villagers to Campfire Storytelling near the western woods
        var cfCount = Math.min(cfSeats.length, 4 + (Math.random() < 0.5 ? 1 : 0));
        for (var fIdx = 0; fIdx < cfCount && pCursor < pool.length; fIdx++) {
            assignments[pool[pCursor++].id] = { mode: "campfire", spot: cfSeats[fIdx] };
        }
        // Remaining villagers gather inside the Lakeside Tavern around the 3 feast tables
        while (pCursor < pool.length) {
            var tv = pool[pCursor++];
            assignments[tv.id] = { mode: "tavern", spot: { x: tv.tavern.x, y: tv.tavern.y, dir: (tv.tavern.y < 80) ? 0 : 3 } };
        }

        root.eveningAssignments = assignments;
    }

    function syncSleepingHouses() {
        if (!lightingOverlay) return;
        var map = {};
        var houseOwners = [
            { vid: "leif",    lights: ["tavern_bar", "tavern_w_table", "tavern_c_table", "tavern_e_table"] },
            { vid: "gunnar",  lights: ["center_cabin_lan"] },
            { vid: "sigurd",  lights: ["carpenter_lan"] },
            { vid: "thorold", lights: ["lumberjack_hearth"] },
            { vid: "malik",   lights: ["craftsman_lan"] },
            { vid: "soren",   lights: ["bard_candle"] },
            { vid: "astrid",  lights: ["bakery_oven"] },
            { vid: "hakon",   lights: ["forge_table_lan"] },
            { vid: "arnheid", lights: ["herbalist_table"] },
            { vid: "freya",   lights: ["weaver_candle"] },
            { vid: "ragnar",  lights: ["scout_candle"] },
            { vid: "oskar",   lights: ["windmill_lan"] }
        ];
        for (var i = 0; i < houseOwners.length; i++) {
            var ho = houseOwners[i];
            var v = root.getVillagerItem(ho.vid);
            if (v && v.isSleeping) {
                for (var j = 0; j < ho.lights.length; j++) {
                    map[ho.lights[j]] = true;
                }
            }
        }
        lightingOverlay.sleepingHouseIds = map;
    }


    Component.onCompleted: {
        assignEveningGatherings();
        Qt.callLater(function() { root.syncSleepingHouses(); });
    }

    onCurrentHourChanged: {
        if (currentHour >= 20 && currentHour < 23) {
            if (Object.keys(root.eveningAssignments).length === 0) assignEveningGatherings();
        } else if (Object.keys(root.eveningAssignments).length > 0) {
            root.eveningAssignments = {};
        }
        root.syncSleepingHouses();
        if (root.currentHour >= 8 && root.currentHour < 18) {
            lakeEffects.woodpileCount = Math.min(6, Math.max(2, Math.floor((root.currentHour - 6) / 2)));
        } else {
            lakeEffects.woodpileCount = Math.max(1, 3 - Math.floor((root.currentHour % 6) / 2));
        }
    }

    // Unified Dialogue & Proximity Conversation Director
    VillageDialogueDirector {
        id: mainDialogue
        simRunning: root.simRunning
        villagerRepeater: villagerRepeater
        dataModule: VillageData
        weatherService: root.weatherService
        newsService: root.newsService
        realmName: "Widgetwick"
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
    }

    worldContent: [
        VillageLakeEffects {
            id: lakeEffects
            anchors.fill: parent
            z: 8
            simRunning: root.simRunning
            currentHour: root.currentHour
            isNight: root.currentHour >= 18 || root.currentHour < 6
            isRaining: root.weatherService ? root.weatherService.isRaining : false
            isSnowing: root.weatherService ? root.weatherService.isSnowing : false
        },

        // Interactive Lake Surface (Click to toss breadcrumbs for the ducks)
        MouseArea {
            x: 370; y: 14; width: 410; height: 96; z: 4
            cursorShape: Qt.PointingHandCursor
            onClicked: function(mouse) {
                var lx = x + mouse.x;
                var ly = y + mouse.y;
                lakeEffects.dropBreadcrumbs(lx, ly);
                if (duckPip) {
                    duckPip.targetX = Math.max(385, Math.min(760, lx - 6));
                    duckPip.targetY = Math.max(22, Math.min(102, ly));
                    duckPip.isMoving = true;
                }
                if (duckDilly) {
                    duckDilly.targetX = Math.max(385, Math.min(760, lx + 8));
                    duckDilly.targetY = Math.max(22, Math.min(102, ly + 4));
                    duckDilly.isMoving = true;
                }
            }
        },

        // 2b. Interactive Village Landmarks & Market Stalls (Click to trigger live village actions!)
        // NW Crimson Produce & Honey Stall
        MouseArea {
            x: 170; y: 138; width: 40; height: 34; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                root.inviteShoppersToMarket();
            }
        },
        // NE Cobalt Bakery & Fishmonger Stall
        MouseArea {
            x: 250; y: 138; width: 40; height: 34; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                root.inviteShoppersToMarket();
            }
        },
        // SW Emerald Artisan Crafts & Textiles Stall
        MouseArea {
            x: 170; y: 224; width: 40; height: 34; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                root.inviteShoppersToMarket();
            }
        },
        // Monumental 3-Story Windmill & Revolving Sails
        MouseArea {
            x: 1094; y: 636; width: 84; height: 120; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                lakeEffects.windBoost = 2.85;
                if (!cargoCart.isHauling && root.currentHour >= 7 && root.currentHour < 20) {
                    cargoCart.startTradeCircuit(0);
                }
            }
        },
        // Carved Stone Shrine & Bronze Bell
        MouseArea {
            x: 786; y: 656; width: 28; height: 32; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                root.ringShrineBell(true);
            }
        },
        // Klara's Drafting Table: Clickable Parchment Map of the Known Lands (inside Cartography Studio at 1272, 154)
        Item {
            id: cartographerTableMap
            x: 1272
            y: 152
            width: 24
            height: 16
            z: 162
            visible: !root.showRoofs

            // Miniature unfurled parchment map drawn on Klara's drafting table
            Canvas {
                anchors.fill: parent
                onPaint: {
                    var ctx = getContext("2d");
                    ctx.reset();
                    ctx.clearRect(0, 0, width, height);
                    // Parchment sheet with dark ink border
                    ctx.fillStyle = "#3a2518";
                    ctx.fillRect(2, 2, 18, 12);
                    ctx.fillStyle = "#ebd8b0";
                    ctx.fillRect(3, 3, 16, 10);
                    // Tiny rolled scroll edges
                    ctx.fillStyle = "#c8ab76";
                    ctx.fillRect(3, 3, 2, 10);
                    ctx.fillRect(17, 3, 2, 10);
                    // Tiny ink lake, land & red pin dots
                    ctx.fillStyle = "#6d95a4";
                    ctx.fillRect(8, 5, 4, 2);
                    ctx.fillRect(6, 9, 3, 2);
                    ctx.fillStyle = "#9e382c";
                    ctx.fillRect(10, 7, 2, 2);
                    ctx.fillRect(14, 9, 2, 2);
                }
            }

            // Subtle warm hover highlight
            Rectangle {
                anchors.fill: parent
                anchors.margins: 1
                radius: 2
                color: "transparent"
                border.width: 1
                border.color: mapTableArea.containsMouse ? "#f6d98c" : "transparent"
            }

            // Hover tooltip
            Rectangle {
                visible: mapTableArea.containsMouse
                anchors.bottom: parent.top
                anchors.bottomMargin: 3
                anchors.horizontalCenter: parent.horizontalCenter
                width: mapTipLbl.implicitWidth + 8
                height: mapTipLbl.implicitHeight + 4
                radius: 3
                color: "#eb1b140e"
                border.width: 1
                border.color: "#b48a58"
                z: 20

                Text {
                    id: mapTipLbl
                    anchors.centerIn: parent
                    text: "Klara's Map of the Known Lands"
                    color: "#f6e6c4"
                    font.family: Theme.font
                    font.pixelSize: 8
                    font.bold: true
                }
            }

            MouseArea {
                id: mapTableArea
                anchors.fill: parent
                anchors.margins: -3
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.cartographerMapClicked()
            }
        },
        // Amphitheater Timber Bard Stage
        MouseArea {
            x: 694; y: 582; width: 52; height: 38; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                root.startBardConcert(true);
            }
        },
        // Outdoor Blacksmith Blast Forge & Anvil
        MouseArea {
            x: 294; y: 294; width: 56; height: 34; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                lakeEffects.burstForgeSparks(336, 310, 18, "#ffd75f");
            }
        },
        // Outdoor Beehive Dome Brick Pottery Kiln
        MouseArea {
            x: 1396; y: 534; width: 42; height: 42; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                lakeEffects.burstForgeSparks(1418, 554, 16, "#ff9e44");
            }
        },
        // Interactive Plaza Campfire (Click to stoke flames & burst warm embers!)
        MouseArea {
            x: 118; y: 288; width: 36; height: 30; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                lakeEffects.stokeCampfire();
                // Invite up to 3 awake nearby villagers to gather closer to the warm fire
                var seats = [
                    { x: 118, y: 302, dir: 2 },
                    { x: 154, y: 302, dir: 1 },
                    { x: 136, y: 286, dir: 0 }
                ];
                var invited = 0;
                for (var ci = 0; ci < villagerRepeater.count && invited < seats.length; ci++) {
                    var vc = villagerRepeater.itemAt(ci);
                    if (vc && !vc.isSleeping && !vc.inDialogue && !vc.isMoving && !vc.busyWithEvent && !vc.isMounted && !vc.inBoat) {
                        if (Math.hypot(vc.currentX - 136, vc.currentY - 303) < 280) {
                            var sp = seats[invited];
                            var path = VillageData.getPath({ x: vc.currentX, y: vc.currentY }, sp);
                            if (path && path.length > 0) {
                                vc.targetFacingDir = sp.dir;
                                vc.navigateTo(path);
                                invited++;
                            }
                        }
                    }
                }
            }
        },
        // Creek Timber Waterwheel & Sluice House
        MouseArea {
            x: 470; y: 540; width: 68; height: 48; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                lakeEffects.waterwheelBoost = 2.8;
            }
        },
        // Town Hall & Library Study Salon
        MouseArea {
            x: 938; y: 314; width: 116; height: 112; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                var isEve = (root.currentHour >= 20 && root.currentHour < 23);
            }
        },
        // Ragnar's Outskirts Archery & Scout Training Range (South of East Highway, safe timber backstop!)
        MouseArea {
            x: 1318; y: 414; width: 132; height: 56; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                lakeEffects.fireArcheryArrow(1342, 436);
            }
        },
        // Sigurd's Boatwright Shipyard (Multi-Stage Skiff Construction)
        MouseArea {
            x: 854; y: 152; width: 62; height: 54; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                lakeEffects.skiffBuildStage = (lakeEffects.skiffBuildStage + 1) % 4;
                var stageNames = [
                    "Stage 1/4: Bare oak keel & steam-bent ribs framed on trestles.",
                    "Stage 2/4: Lower pine strakes fitted from Thorold's timber delivery.",
                    "Stage 3/4: Full clinker-built hull planks & seated oak thwarts complete!",
                    "Stage 4/4: Tarred waterproof hull, brass oarlocks & finished oars ready to launch!"
                ];
            }
        },
        // Lakeside Tavern Beer-Garden Pergola Deck
        MouseArea {
            x: 336; y: 50; width: 34; height: 68; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
            }
        },
        // East Apple Orchard Grove & Harvest Ladders
        MouseArea {
            x: 990; y: 454; width: 128; height: 32; z: 5
            cursorShape: Qt.PointingHandCursor
            onClicked: {
            }
        },

        // 2c. Live Animated Lake Skiff (Moored at Fishing Pier & Rowing/Fishing Excursions)
        VillageSkiff {
            id: lakeSkiff
            simRunning: root.simRunning
            onSkiffClicked: function(sx, sy, active) {
                if (active) {
                } else {
                    root.startLakeExcursion(true);
                }
            }
            onExcursionStarted: {
                var gunnar = root.getVillagerItem("gunnar");
                if (gunnar && !gunnar.isSleeping) {
                    gunnar.inBoat = true;
                    gunnar.pathQueue = [];
                    gunnar.isMoving = false;
                }
            }
            onExcursionFinished: {
                var gunnar = root.getVillagerItem("gunnar");
                if (gunnar) {
                    gunnar.inBoat = false;
                    if (!gunnar.isSleeping) {
                        gunnar.setLocation(701, 66, 3);
                    }
                }
            }
        },

        // 3. The 28 Active Villagers (25 Widgetwick + 3 Resident Felyne Assistants)
        Repeater {
            id: villagerRepeater
            model: VillageData.VILLAGERS

            delegate: VillageVillager {
                id: villagerItem
                villagerData: modelData
                villagerIndex: index
                isPossessed: root.possessingVagrant && modelData.id === "vagrant"
                isAway: !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway("main", modelData.id))
                simRunning: root.simRunning && !isAway
                currentHour: root.currentHour
                currentMinute: root.currentMinute
                isRaining: root.weatherService ? root.weatherService.isRaining : false
            isSnowing: root.weatherService ? root.weatherService.isSnowing : false
                eveningTarget: root.eveningAssignments[modelData.id] || null
                spreadDestinationFn: root.spreadDestination
                useExternalNameTag: true

                onIsHoveredChanged: {
                    if (isHovered) {
                        root.hoveredVillager = villagerItem;
                    } else if (root.hoveredVillager === villagerItem) {
                        root.hoveredVillager = null;
                    }
                }

                onArcheryShotFired: function(sx, sy) {
                    lakeEffects.fireArcheryArrow(sx, sy);
                }

                onVillagerDropped: function(data, sx, sy) {
                    if (data.id === "lina") return;
                    var dropLines = [
                        "Whoa! Easy there—my boots barely touched the ground.",
                        "Well, that is one way to cross the village.",
                        "Careful now! Let me catch my breath first.",
                        "A sudden gust? No, just you moving me around."
                    ];
                    bubble.show(data.name, data.role, dropLines[Math.floor(Math.random() * dropLines.length)], sx, sy);
                }

                Component.onCompleted: {
                    var h = root.currentHour;
                    var m = root.currentMinute;
                    if (modelData.id === "vagrant" && modelData.shelter && (root.isRaining || root.isSnowing || h >= 19 || h < 6)) {
                        setLocation(modelData.shelter.x, modelData.shelter.y, modelData.shelter.dir || 0);
                        return;
                    }
                    if (modelData.id === "lina" && (h >= 19 || h < 6)) {
                        var nwStart = (VillageData.NIGHT_WATCH_ROUTE && VillageData.NIGHT_WATCH_ROUTE.length > 0)
                            ? VillageData.NIGHT_WATCH_ROUTE[0]
                            : { x: 230, y: 218, dir: 0 };
                        setLocation(nwStart.x, nwStart.y, nwStart.dir || 0);
                        return;
                    }
                    var sleepingNow = modelData.neverSleeps
                        ? false
                        : (modelData.worksLate
                            ? (h >= (modelData.sleepStartHour || 2) && h < (modelData.sleepEndHour || 6))
                            : (modelData.isChild
                                ? (h > 20 || (h === 20 && m >= 30) || h < 7 || (h === 7 && m < 30))
                                : (h >= 23 || h < 6 || (h === 6 && m < 30))));
                    if (sleepingNow) {
                        var b = modelData.bed ? modelData.bed : modelData.home;
                        setLocation(b.x, b.y, 0);
                    } else if (modelData.worksLate || (h >= 7 && h < 20)) {
                        var initialDir = (modelData.workSpots && modelData.workSpots.length > 0 && modelData.workSpots[0].dir !== undefined) ? modelData.workSpots[0].dir : 0;
                        var safeW = VillageData.pushOutsideSolidProps ? VillageData.pushOutsideSolidProps(modelData.work.x, modelData.work.y) : modelData.work;
                        setLocation(safeW.x, safeW.y, initialDir);
                    } else if (h >= 20 && h < 23) {
                        if (Object.keys(root.eveningAssignments).length === 0) root.assignEveningGatherings();
                        var ev = root.eveningAssignments[modelData.id];
                        var evSpot = (ev && ev.spot) ? ev.spot : modelData.tavern;
                        var evDir = (evSpot.dir !== undefined) ? evSpot.dir : ((evSpot.y < 80) ? 0 : 3);
                        var safeEv = VillageData.pushOutsideSolidProps ? VillageData.pushOutsideSolidProps(evSpot.x, evSpot.y) : evSpot;
                        setLocation(safeEv.x, safeEv.y, evDir);
                    } else {
                        var safeH = VillageData.pushOutsideSolidProps ? VillageData.pushOutsideSolidProps(modelData.home.x, modelData.home.y) : modelData.home;
                        setLocation(safeH.x, safeH.y, 0);
                    }
                }

                onVillagerClicked: function(data, sx, sy) {
                    if (villagerItem.isSleeping) {
                        var sleepThoughts = [
                            "z Z z... Fast asleep under the warm woolen blanket.",
                            "Zzz... Resting up for tomorrow's work in the village.",
                            "z Z z... Shh, let them sleep peacefully until morning.",
                            "Zzz... Dreaming peacefully by the quiet embers."
                        ];
                        var sText = sleepThoughts[Math.floor(Math.random() * sleepThoughts.length)];
                        bubble.show(data.name, data.role + " · Sleeping", sText, sx, sy);
                        return;
                    }

                    // If clicked on Ragnar, announce Night Watch or daytime Scout report and open Scout UI window
                    if (data.id === "ragnar") {
                        if (villagerItem.isNightWatch) {
                            var nwThoughts = [
                                "🏮 Night Watch: All quiet across the village avenues. Checking the midnight scout dispatches...",
                                "🏮 Night Watch: Lantern's burning steady and the bridges are clear. Opening the night scout report...",
                                "🏮 Night Watch: Keeping watch while Widgetwick sleeps. Here's tonight's frontier intel..."
                            ];
                            bubble.show(data.name, data.role + " · Night Watch", nwThoughts[Math.floor(Math.random() * nwThoughts.length)], sx, sy);
                        } else {
                            bubble.show(data.name, data.role, "🏹 Scout Report: Checking intel on free PC game drops...", sx, sy);
                        }
                        root.scoutClicked(data);
                        return;
                    }

                    // If clicked on Aldric the Grumpy Mage: genuinely rude, abrasive & foul-tempered!
                    if (data.id === "aldric") {
                        var grumpyLines = [
                            "💢 Piss off! Do you have ANY damn idea what happens if you jostle me mid-incantation?!",
                            "💢 Get the hell out of my tower before I turn your boots into biting toads!",
                            "💢 Oh, fantastic—another nosy little pest poking me while I'm trying to work. Screw off!",
                            "💢 Are you deaf or just thick?! Leave me the hell alone!",
                            "💢 One more poke and I'm hexing your eyebrows clean off. Now beat it, you absolute nuisance!",
                            "💢 Bloody villagers! Can't a mage distill moonstone in peace without some idiot barging in?!"
                        ];
                        bubble.show(data.name, data.role + " · Keep Out!", grumpyLines[Math.floor(Math.random() * grumpyLines.length)], sx, sy);
                        return;
                    }

                    // If clicked on Linus the Stone Golem: silent—never speaks (quietly starts dusk rounds if daytime/dusk)
                    if (data.id === "lina") {
                        if (!villagerItem.isNightWatch && !root.linaLamplighting) {
                            root.startLinaLamplighting(false);
                        }
                        return;
                    }

                    // If clicked on Arnheid: restorative mindfulness prompt
                    if (data.id === "arnheid") {
                        var prompts = VillageData.MINDFULNESS_PROMPTS;
                        var pText = prompts[Math.floor(Math.random() * prompts.length)];
                        bubble.show(data.name, data.role + " · Mindfulness", "🌿 \"" + pText + "\"", sx, sy);
                        return;
                    }

                    // Pick random thought
                    var thoughts = data.thoughts || ["Greetings, traveler!"];
                    var text = thoughts[Math.floor(Math.random() * thoughts.length)];
                    bubble.show(data.name, data.role, text, sx, sy);
                }
            }
        },

        // 3b. Visiting Daytime Traders from Neighboring Villages (max 1-2 per origin)
        Repeater {
            id: visitorRepeater
            model: (root.travelService && root.travelService.version >= 0) ? root.travelService.visitorsFor("main") : []

            delegate: VillageVisitor {
                required property var modelData
                tripData: modelData
                travelService: root.travelService
                simRunning: root.simRunning
                originLabel: root.travelService ? root.travelService.realmLabel(modelData.origin) : "Neighboring Valley"
                entryPoint: (modelData && modelData.origin === "duskhollow") ? ({ x: -8, y: 660 }) : ({ x: 616, y: 868 })
                pathFn: VillageData.getPath
                onVisitorDeparted: function(trip) {
                    if (root.travelService) root.travelService.completeTrip(trip.origin, trip.id);
                }
                tradeSpots: [
                    { x: 168, y: 174, dir: 2 },
                    { x: 264, y: 174, dir: 1 },
                    { x: 246, y: 204, dir: 0 },
                    { x: 390, y: 552, dir: 3 },
                    { x: 230, y: 140, dir: 3 }
                ]
                onVisitorClicked: function(trip, sx, sy) {
                    var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                    var gossip = root.travelService ? root.travelService.getRealmGossip(trip.origin, root.weatherService) : "";
                    var msg = "🧺 " + trip.tradeLine + (gossip.length > 0 ? ("\n" + gossip) : "");
                    bubble.show(trip.name, trip.role + " · Visiting from " + org, msg, sx, sy);
                }
                onVisitorTradeChatter: function(trip, sx, sy) {
                    if (!bubble.active) {
                        var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                        var line = (Math.random() < 0.5 && root.travelService)
                            ? root.travelService.getRealmGossip(trip.origin, root.weatherService)
                            : trip.tradeLine;
                        bubble.show(trip.name, "Trading " + trip.goods + " · From " + org, "🧺 " + line, sx, sy);
                    }
                }
            }
        },

        // Lake Ducks (Pip & Dilly paddling on the water)
        VillageDuck {
            id: duckPip
            duckName: "Pip"
            duckRole: "Mallard Duck"
            spriteSource: Config.assetUrl("duck_mallard.png")
            currentX: 460
            currentY: 55
            shelterX: 432; shelterY: 38
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
        },

        VillageDuck {
            id: duckDilly
            duckName: "Dilly"
            duckRole: "White Duck"
            spriteSource: Config.assetUrl("duck_white.png")
            currentX: 550
            currentY: 72
            shelterX: 462; shelterY: 40
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
        },

        // Milo the Village Cat (patrols plaza, naps, purrs)
        VillageCat {
            id: catMilo
            currentHour: root.currentHour
            currentMinute: root.currentMinute
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
            onCatClicked: function(sx, sy) {
                var h = root.currentHour;
                if (h >= 22 || h < 7) {
                } else {
                    var purrs = [
                        "(=^･ω･^=) *purrrrr* Milo nudges his warm head against your hand and slowly blinks.",
                        "(=^･ω･^=) *prrrbt?* Milo does a big stretch and flicks his orange tail.",
                        "(=^･ω･^=) *mrrp!* Milo rolls onto his side in a sunny patch and purrs happily.",
                        "(=^･ω･^=) *slow blink* Milo watches a leaf drift past the tavern garden."
                    ];
                    var p = purrs[Math.floor(Math.random() * purrs.length)];
                }
            }
        },

        // Live 6-Frame Animated CraftPix Flame on the Village Campfire (cx=136, cy=304)
        Item {
            id: villageCampfireClock
            property int frame: 0
            Timer {
                interval: 140
                running: root.simRunning
                repeat: true
                onTriggered: villageCampfireClock.frame = (villageCampfireClock.frame + 1) % 6
            }
        },
        Item {
            x: Math.round(136 - 10)
            y: Math.round(306 - 24)
            width: 20
            height: 24
            z: 306
            clip: true
            Image {
                source: Config.assetUrl("craftpix_flame_sm.png")
                smooth: false
                fillMode: Image.Pad
                x: -(villageCampfireClock.frame % 6) * 20
                y: 0
            }
        },

        // Village Latrines (two quiet edge-of-town outhouses — far from the archery range!)
        VillageLatrine {
            style: "widgetwick"
            doorX: 1148
            doorY: 126
            villagerRepeater: villagerRepeater
            simRunning: root.simRunning
            sendFn: function(v, dx, dy) {
                var path = VillageData.getPath({ x: v.currentX, y: v.currentY }, { x: dx, y: dy });
                if (path && path.length > 0) v.navigateTo(path);
            }
        },
        VillageLatrine {
            style: "widgetwick"
            doorX: 76
            doorY: 368
            villagerRepeater: villagerRepeater
            simRunning: root.simRunning
            sendFn: function(v, dx, dy) {
                var path = VillageData.getPath({ x: v.currentX, y: v.currentY }, { x: dx, y: dy });
                if (path && path.length > 0) v.navigateTo(path);
            }
        },

        // Grazing Sheep Flock (8 Sheep driven between the South Home Pasture & Center-Left Grassland Expanse by Bran & Pippa)
        VillageSheep {
            id: sheepWoolly
            sheepName: "Woolly"
            flockIndex: 0
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            facingDirection: 2
            simRunning: root.simRunning
            onSheepClicked: function(name, sx, sy) {
            }
        },
        VillageSheep {
            id: sheepClover
            sheepName: "Clover"
            flockIndex: 1
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            facingDirection: 1
            simRunning: root.simRunning
            onSheepClicked: function(name, sx, sy) {
            }
        },
        VillageSheep {
            id: sheepBramble
            sheepName: "Bramble"
            flockIndex: 2
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            facingDirection: 0
            simRunning: root.simRunning
            onSheepClicked: function(name, sx, sy) {
            }
        },
        VillageSheep {
            id: sheepMeadow
            sheepName: "Meadow"
            flockIndex: 3
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            facingDirection: 2
            simRunning: root.simRunning
            onSheepClicked: function(name, sx, sy) {
            }
        },
        VillageSheep {
            id: sheepDaisy
            sheepName: "Daisy"
            flockIndex: 4
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            facingDirection: 1
            simRunning: root.simRunning
            onSheepClicked: function(name, sx, sy) {
            }
        },
        VillageSheep {
            id: sheepThistle
            sheepName: "Thistle"
            flockIndex: 5
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            facingDirection: 2
            simRunning: root.simRunning
            onSheepClicked: function(name, sx, sy) {
            }
        },
        VillageSheep {
            id: sheepFern
            sheepName: "Fern"
            flockIndex: 6
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            facingDirection: 0
            simRunning: root.simRunning
            onSheepClicked: function(name, sx, sy) {
            }
        },
        VillageSheep {
            id: sheepCloud
            sheepName: "Cloud"
            flockIndex: 7
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            facingDirection: 1
            simRunning: root.simRunning
            onSheepClicked: function(name, sx, sy) {
            }
        },

        // CraftPix Farm Animals: Piglets (sleep in Warm Livestock Barn) & Rooster/Chicks/Turkey (roost in Warm Poultry Coop)
        VillageFarmAnimal {
            species: "piglet"
            animalName: "Truffle"
            animalIndex: 2
            minX: 282; maxX: 468; minY: 718; maxY: 754
            currentX: 356; currentY: 738
            facingDirection: 2
            hasShelter: true
            sleepX: 132; sleepY: 754; sleepDir: 2
            shelterLabel: "Warm Barn"
            sleepEntryPath: [{ x: 248, y: 734 }, { x: 206, y: 732 }]
            wakeExitPath: [{ x: 206, y: 732 }, { x: 248, y: 734 }]
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
        },
        VillageFarmAnimal {
            species: "piglet"
            animalName: "Snout"
            animalIndex: 3
            minX: 282; maxX: 468; minY: 718; maxY: 754
            currentX: 416; currentY: 742
            facingDirection: 1
            hasShelter: true
            sleepX: 164; sleepY: 754; sleepDir: 1
            shelterLabel: "Warm Barn"
            sleepEntryPath: [{ x: 248, y: 734 }, { x: 206, y: 732 }]
            wakeExitPath: [{ x: 206, y: 732 }, { x: 248, y: 734 }]
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
        },
        VillageFarmAnimal {
            species: "rooster"
            animalName: "Chanticleer"
            animalIndex: 4
            minX: 866; maxX: 944; minY: 266; maxY: 318
            currentX: 884; currentY: 288
            facingDirection: 2
            hasShelter: true
            sleepX: 816; sleepY: 280; sleepDir: 0
            shelterLabel: "Warm Coop"
            sleepEntryPath: [{ x: 832, y: 298 }]
            wakeExitPath: [{ x: 832, y: 298 }]
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
        },
        VillageFarmAnimal {
            species: "chick"
            animalName: "Peep"
            animalIndex: 5
            minX: 868; maxX: 946; minY: 268; maxY: 318
            currentX: 896; currentY: 296
            facingDirection: 1
            hasShelter: true
            sleepX: 828; sleepY: 274; sleepDir: 0
            shelterLabel: "Warm Coop"
            sleepEntryPath: [{ x: 832, y: 298 }]
            wakeExitPath: [{ x: 832, y: 298 }]
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
        },
        VillageFarmAnimal {
            species: "chick"
            animalName: "Sunny"
            animalIndex: 6
            minX: 868; maxX: 946; minY: 268; maxY: 318
            currentX: 912; currentY: 300
            facingDirection: 0
            hasShelter: true
            sleepX: 838; sleepY: 274; sleepDir: 0
            shelterLabel: "Warm Coop"
            sleepEntryPath: [{ x: 832, y: 298 }]
            wakeExitPath: [{ x: 832, y: 298 }]
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
        },
        VillageFarmAnimal {
            species: "turkey"
            animalName: "Gobbles"
            animalIndex: 7
            minX: 866; maxX: 944; minY: 266; maxY: 318
            currentX: 928; currentY: 286
            facingDirection: 1
            hasShelter: true
            sleepX: 846; sleepY: 282; sleepDir: 1
            shelterLabel: "Warm Coop"
            sleepEntryPath: [{ x: 832, y: 298 }]
            wakeExitPath: [{ x: 832, y: 298 }]
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
        },

        // Herding Sheepdogs (Bran & Pippa) driving the 8-sheep flock to the Center-Left Grassland by day & South Pasture by evening
        VillageSheepdog {
            id: dogBran
            dogName: "Bran"
            dogRole: "Border Collie · Lead Herding Dog"
            spriteSource: Config.assetUrl("animal_sheepdog.png")
            dogIndex: 0
            hearthX: 192; hearthY: 608
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
            sheepTargets: [sheepWoolly, sheepClover, sheepBramble, sheepMeadow, sheepDaisy, sheepThistle, sheepFern, sheepCloud]
            onDogClicked: function(name, role, sx, sy) {
                if (root.currentHour >= 21 || root.currentHour < 6) {
                } else if (root.currentHour >= 9 && root.currentHour < 17) {
                } else {
                }
            }
        },
        VillageSheepdog {
            id: dogPippa
            dogName: "Pippa"
            dogRole: "Sable Collie · Flank Herding Dog"
            spriteSource: Config.assetUrl("animal_sheepdog_sable.png")
            dogIndex: 1
            hearthX: 208; hearthY: 610
            facingDirection: 1
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
            sheepTargets: [sheepWoolly, sheepClover, sheepBramble, sheepMeadow, sheepDaisy, sheepThistle, sheepFern, sheepCloud]
            onDogClicked: function(name, role, sx, sy) {
                if (root.currentHour >= 21 || root.currentHour < 6) {
                } else if (root.currentHour >= 9 && root.currentHour < 17) {
                } else {
                }
            }
        },

        // Live Animated Horses in the Grand Outskirt Stables & Enclosed Paddock
        VillageHorse {
            id: horseStormhoof
            horseName: "Stormhoof"
            horseRole: "Ragnar's Chestnut Steed"
            spriteSource: Config.assetUrl("animal_horse_chestnut.png")
            minX: 1380; maxX: 1435; minY: 242; maxY: 278
            currentX: 1404; currentY: 262
            facingDirection: 2
            stallX: 1418; stallY: 330
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            visible: !root.ragnarMounted
            simRunning: root.simRunning && !root.ragnarMounted
            onHorseClicked: function(name, role, sx, sy) {
                root.startRagnarMountedPatrol(true);
            }
        },
        VillageHorse {
            id: horseFrostmane
            horseName: "Frostmane"
            horseRole: "Dapple-Grey Pack Mare"
            spriteSource: Config.assetUrl("animal_horse_dapple.png")
            minX: 1412; maxX: 1468; minY: 244; maxY: 280
            currentX: 1446; currentY: 256
            facingDirection: 1
            stallX: 1448; stallY: 330
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            visible: !root.frostmaneHauling
            simRunning: root.simRunning && !root.frostmaneHauling
            onHorseClicked: function(name, role, sx, sy) {
                cargoCart.startTradeCircuit();
            }
        },

        // Pack-Horse Cargo Cart (Frostmane hauling flour, cider & goods along the stone roads)
        VillageCargoCart {
            id: cargoCart
            simRunning: root.simRunning
            currentHour: root.currentHour
            onHaulingChanged: function(active) {
                root.frostmaneHauling = active;
                if (active) {
                    root.scheduleNextCargoCart();
                }
            }
            onCartClicked: function(sx, sy, cargoLabel) {
            }
        },
        VillageHorse {
            horseName: "Starlight"
            horseRole: "Stabled Bay Filly"
            spriteSource: Config.assetUrl("animal_horse_chestnut.png")
            minX: 1382; maxX: 1390; minY: 326; maxY: 334
            currentX: 1386; currentY: 330
            facingDirection: 0
            moveSpeed: 8.0
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) {
            }
        },

        // Wild Bunnies, Fox & Birds across the woods, meadows, and creek
        VillageWildlife {
            critterName: "Pippin"
            critterKind: "Meadow Bunny"
            spriteSource: Config.assetUrl("animal_bunny.png")
            minX: 980; maxX: 1110; minY: 235; maxY: 290
            currentX: 1030; currentY: 260
            shelterX: 992; shelterY: 242
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
            onCritterClicked: function(name, kind, sx, sy) {
            }
        },
        VillageWildlife {
            critterName: "Hazel"
            critterKind: "Orchard Bunny"
            spriteSource: Config.assetUrl("animal_bunny.png")
            minX: 1180; maxX: 1245; minY: 455; maxY: 530
            currentX: 1210; currentY: 488
            shelterX: 1186; shelterY: 462
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
            onCritterClicked: function(name, kind, sx, sy) {
            }
        },
        VillageWildlife {
            critterName: "Rusty"
            critterKind: "Pine Fox"
            spriteSource: Config.assetUrl("animal_fox.png")
            minX: 1180; maxX: 1315; minY: 88; maxY: 125
            currentX: 1240; currentY: 108
            shelterX: 1192; shelterY: 92
            moveSpeed: 28.0
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            simRunning: root.simRunning
            onCritterClicked: function(name, kind, sx, sy) {
            }
        },
        VillageWildlife {
            critterName: "Robin"
            critterKind: "Songbird"
            spriteSource: Config.assetUrl("animal_bird.png")
            minX: 160; maxX: 202; minY: 185; maxY: 245
            currentX: 188; currentY: 210
            shelterX: 166; shelterY: 188
            moveSpeed: 30.0
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            visible: root.currentHour >= 6 && root.currentHour < 19
            simRunning: root.simRunning && visible
            onCritterClicked: function(name, kind, sx, sy) {
            }
        },
        VillageWildlife {
            critterName: "Wren"
            critterKind: "Creek Bird"
            spriteSource: Config.assetUrl("animal_bird.png")
            minX: 520; maxX: 605; minY: 675; maxY: 745
            currentX: 545; currentY: 700
            shelterX: 526; shelterY: 682
            moveSpeed: 28.0
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            visible: root.currentHour >= 6 && root.currentHour < 19
            simRunning: root.simRunning && visible
            onCritterClicked: function(name, kind, sx, sy) {
            }
        },
        // Nocturnal Wildlife Shift (18:00 - 06:00): Barn & Pine Owls emerging at Dusk
        VillageWildlife {
            critterName: "Strix"
            critterKind: "Nocturnal Barn Owl"
            spriteSource: Config.assetUrl("animal_owl.png")
            minX: 1072; maxX: 1210; minY: 644; maxY: 696
            currentX: 1084; currentY: 664
            shelterX: 1080; shelterY: 650
            isNocturnal: true
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            moveSpeed: 24.0
            visible: root.currentHour >= 18 || root.currentHour < 6
            simRunning: root.simRunning && visible
            // Smoothly pass BEHIND the 3-story stone Windmill tower silhouette (x: 1108..1164, y: 642..756)
            opacity: (currentX >= 1108 && currentX <= 1164 && currentY >= 642 && currentY <= 756) ? 0.0 : 1.0
            Behavior on opacity { NumberAnimation { duration: 120 } }
            onCritterClicked: function(name, kind, sx, sy) {
            }
        },
        VillageWildlife {
            critterName: "Nyx"
            critterKind: "Tawny Pine Owl"
            spriteSource: Config.assetUrl("animal_owl.png")
            minX: 1290; maxX: 1410; minY: 86; maxY: 135
            currentX: 1348; currentY: 104
            shelterX: 1300; shelterY: 92
            isNocturnal: true
            currentHour: root.currentHour
            isRaining: root.isRaining || root.isSnowing
            moveSpeed: 22.0
            visible: root.currentHour >= 18 || root.currentHour < 6
            simRunning: root.simRunning && visible
            onCritterClicked: function(name, kind, sx, sy) {
            }
        },

        // 3c. Roof-Chimney Smoke Layer (rises above roofsImage when Roofs mode is enabled)
        Item {
            id: roofSmokeLayer
            anchors.fill: parent
            z: 1450
            visible: root.simRunning && root.showRoofs

            Repeater {
                model: [
                    { x: 146,  y: 44 },  // Tavern
                    { x: 604,  y: 148 }, // Bakery
                    { x: 375,  y: 306 }, // Blacksmith Forge chimney tower
                    { x: 118,  y: 204 }, // Herbalist
                    { x: 1458, y: 144 }, // Lumberjack
                    { x: 932,  y: 578 }, // Farmhouse
                    { x: 1052, y: 708 }, // Windmill Cottage
                    { x: 1372, y: 538 }, // Potter
                    { x: 238,  y: 360 }  // Village Schoolhouse
                ]
                delegate: Item {
                    required property var modelData
                    required property int index
                    x: modelData.x
                    y: modelData.y

                    Repeater {
                        model: 3
                        delegate: Rectangle {
                            id: puff
                            required property int index
                            property real phaseOffset: (index * 1100) + (parent.index * 370)
                            width: 5
                            height: 4
                            radius: 2
                            color: "#99e4e8ee"
                            x: -2
                            y: 0
                            opacity: 0

                            SequentialAnimation {
                                running: root.simRunning && roofSmokeLayer.visible
                                loops: Animation.Infinite
                                PauseAnimation { duration: puff.phaseOffset % 2400 }
                                ParallelAnimation {
                                    NumberAnimation { target: puff; property: "y"; from: 0; to: -26; duration: 2800; easing.type: Easing.OutSine }
                                    NumberAnimation { target: puff; property: "x"; from: -2; to: 8; duration: 2800; easing.type: Easing.InOutSine }
                                    NumberAnimation { target: puff; property: "scale"; from: 0.7; to: 1.9; duration: 2800 }
                                    SequentialAnimation {
                                        NumberAnimation { target: puff; property: "opacity"; from: 0.0; to: 0.55; duration: 500 }
                                        NumberAnimation { target: puff; property: "opacity"; from: 0.55; to: 0.0; duration: 2300 }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },

        // 3d. Visiting Traveling Peddler Caravan (horse-drawn covered wagon with seated peddler rolling into Market Square!)
        Item {
            id: travelingMerchant
            property bool active: false
            property string phase: "idle" // idle | arriving | vending | departing
            property real curX: 1510
            property real curY: 372
            property var pathQueue: []
            property int facing: 1 // 0: down, 1: left, 2: right, 3: up
            property int currentFrame: 0
            property bool isMoving: active && pathQueue.length > 0

            visible: active
            x: curX - width / 2
            y: curY - height + 4
            width: 48
            height: 28
            z: Math.round(curY)

            function startVisit() {
                if (active) return;
                active = true;
                phase = "arriving";
                curX = 1510;
                curY = 372;
                facing = 1;
                currentFrame = 1;
                var p = VillageData.getPath({ x: 1510, y: 372 }, { x: 246, y: 240 });
                pathQueue = p ? p.slice() : [{ x: 246, y: 240 }];
            }

            // Soft grounded shadow under horse & caravan wheels
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 1
                width: 38
                height: 6
                radius: 3
                color: "#2c000000"
            }

            // Animated 4-direction horse-drawn peddler caravan spritesheet
            Item {
                id: peddlerSpriteBox
                width: 48
                height: 28
                anchors.centerIn: parent
                clip: true
                scale: Config.VILLAGER_SCALE
                transformOrigin: Item.Bottom

                Image {
                    source: Config.assetUrl("prop_peddler_wagon.png")
                    smooth: false
                    fillMode: Image.Pad
                    x: -travelingMerchant.currentFrame * 48
                    y: -travelingMerchant.facing * 28
                }
            }

            // Horse trotting & wheel rotation stride timer
            Timer {
                interval: 175
                running: root.simRunning && travelingMerchant.isMoving
                repeat: true
                onTriggered: travelingMerchant.currentFrame = (travelingMerchant.currentFrame === 1) ? 2 : 1
            }

            Timer {
                interval: 40
                running: root.simRunning && travelingMerchant.active && travelingMerchant.pathQueue.length > 0
                repeat: true
                onTriggered: {
                    var wp = travelingMerchant.pathQueue[0];
                    if (!wp || wp.x === undefined || wp.y === undefined) {
                        travelingMerchant.pathQueue.shift();
                        return;
                    }
                    var dx = wp.x - travelingMerchant.curX;
                    var dy = wp.y - travelingMerchant.curY;
                    var dist = Math.hypot(dx, dy);
                    if (dist < 2.5) {
                        travelingMerchant.curX = wp.x;
                        travelingMerchant.curY = wp.y;
                        travelingMerchant.pathQueue.shift();
                        if (travelingMerchant.pathQueue.length === 0) {
                            travelingMerchant.currentFrame = 0;
                            if (travelingMerchant.phase === "arriving") {
                                travelingMerchant.phase = "vending";
                                travelingMerchant.facing = 0; // face south toward Market Square shoppers
                                root.inviteShoppersToMarket();
                                if (!bubble.active) {
                                    bubble.show("Traveling Peddler", "Rare Caravan Wares", "🎪 Fresh spices, brass spyglasses, and painted wooden toys in Market Square for a short stop!", 230, 210);
                                }
                                merchantVendTimer.restart();
                            } else if (travelingMerchant.phase === "departing") {
                                travelingMerchant.active = false;
                                travelingMerchant.phase = "idle";
                            }
                        }
                        return;
                    }
                    if (Math.abs(dx) >= Math.abs(dy)) {
                        travelingMerchant.facing = (dx >= 0) ? 2 : 1;
                    } else {
                        travelingMerchant.facing = (dy >= 0) ? 0 : 3;
                    }
                    var step = Math.min(dist, 34 * 0.04);
                    travelingMerchant.curX += (dx / dist) * step;
                    travelingMerchant.curY += (dy / dist) * step;
                }
            }

            Timer {
                id: merchantVendTimer
                interval: 42000
                repeat: false
                onTriggered: {
                    if (!travelingMerchant.active) return;
                    travelingMerchant.phase = "departing";
                    travelingMerchant.currentFrame = 1;
                    var p = VillageData.getPath({ x: travelingMerchant.curX, y: travelingMerchant.curY }, { x: 1510, y: 372 });
                    travelingMerchant.pathQueue = p ? p.slice() : [{ x: 1510, y: 372 }];
                }
            }

            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    bubble.show("Traveling Peddler", "Caravan Merchant", "🎪 Exotic southern spices, silk ribbons for Nora, and brass gears for the village!", travelingMerchant.curX, travelingMerchant.curY - 14);
                }
            }
        },

        // 5. Atmospheric Real-Time Darkness & Warm House / Street Lantern Lighting
        VillageLightingOverlay {
            id: lightingOverlay
            z: 1230
            simRunning: root.simRunning
            showRoofs: root.showRoofs
            isCloudy: root.weatherService ? (root.weatherService.isRaining || root.weatherService.isSnowing || (root.weatherService.currentCondition || "").toLowerCase().indexOf("cloud") >= 0 || (root.weatherService.currentCondition || "").toLowerCase().indexOf("overcast") >= 0) : false
            isSnowing: root.weatherService ? root.weatherService.isSnowing : false
            property var watchmanItem: root.getVillagerItem("lina")
            watchActive: watchmanItem ? watchmanItem.isNightWatch : false
            watchX: watchmanItem ? watchmanItem.currentX : 230
            watchY: watchmanItem ? watchmanItem.currentY : 218
            currentHour: root.currentHour
            currentMinute: root.currentMinute
        }
    ]

    // Lightweight Micro-Emote Reactions (passing greetings, music near Soren, fondness near Milo the cat)
    Timer {
        id: passingGreetingTimer
        interval: 4500
        running: root.simRunning
        repeat: true
        onTriggered: {
            var soren = root.getVillagerItem("soren");
            var sorenPlaying = !!(soren && soren.isActionSpot);
            var n = villagerRepeater.count;
            for (var i = 0; i < n; i++) {
                var a = villagerRepeater.itemAt(i);
                if (!a || a.isSleeping || a.inBoat || a.isAway || a.activeEmote.length > 0) continue;
                if (a.villagerData && a.villagerData.id === "lina") continue;

                // Heart emote when passing near Milo the cat
                if (catMilo && Math.hypot(a.currentX - catMilo.currentX, a.currentY - catMilo.currentY) < 24 && Math.random() < 0.35) {
                    a.showEmote("heart", 1800);
                    continue;
                }
                // Music note emote near Soren's concert
                if (sorenPlaying && a !== soren && Math.hypot(a.currentX - soren.currentX, a.currentY - soren.currentY) < 58 && Math.random() < 0.30) {
                    a.showEmote("note", 2000);
                    continue;
                }
                // Passing wave greeting between walking villagers
                if (!a.isMoving) continue;
                for (var j = i + 1; j < n; j++) {
                    var b = villagerRepeater.itemAt(j);
                    if (!b || b.isSleeping || !b.isMoving || b.inBoat || b.isAway || b.activeEmote.length > 0) continue;
                    if (b.villagerData && b.villagerData.id === "lina") continue;
                    if (Math.hypot(a.currentX - b.currentX, a.currentY - b.currentY) < 26) {
                        a.showEmote("wave", 1700);
                        b.showEmote("wave", 1700);
                        return;
                    }
                }
            }
        }
    }

    // Quiet Late-Night Moments (23:00 - 04:00): occasional midnight stargazer or Gunnar's late-night lantern fishing
    Timer {
        id: nightLifeTimer
        interval: 95000
        running: root.simRunning
        repeat: true
        onTriggered: {
            var h = root.currentHour;
            if (!(h >= 23 || h < 4)) return;
            if (Math.random() > 0.55) return;

            // 35% chance Gunnar does a quiet late-night lantern fishing session at the pier
            if (Math.random() < 0.35) {
                var gunnar = root.getVillagerItem("gunnar");
                if (gunnar && gunnar.isSleeping && !gunnar.hasTaskOverride) {
                    gunnar.taskOverrideUntilMs = Date.now() + 4 * 60 * 1000;
                    gunnar.targetFacingDir = 3;
                    var gp = VillageData.getPath({ x: gunnar.currentX, y: gunnar.currentY }, { x: 702, y: 120 });
                    if (gp && gp.length > 0) gunnar.navigateTo(gp);
                }
                return;
            }

            // Otherwise pick one sleeping adult for a brief midnight stroll to the campfire, well, or pier
            var candidates = ["einar", "thorfinn", "arnheid", "sigurd", "malik", "freya", "vera"];
            var pickId = candidates[Math.floor(Math.random() * candidates.length)];
            var v = root.getVillagerItem(pickId);
            if (v && v.isSleeping && !v.hasTaskOverride) {
                var nightSpots = [
                    { x: 148, y: 294, dir: 1 }, // Campfire embers
                    { x: 230, y: 214, dir: 0 }, // Moonlit fountain plaza
                    { x: 498, y: 222, dir: 3 }, // Lakeside stone bridge
                    { x: 660, y: 120, dir: 3 }  // Lake pier stargazing
                ];
                var ns = nightSpots[Math.floor(Math.random() * nightSpots.length)];
                v.taskOverrideUntilMs = Date.now() + 3 * 60 * 1000;
                v.targetFacingDir = ns.dir;
                var np = VillageData.getPath({ x: v.currentX, y: v.currentY }, ns);
                if (np && np.length > 0) v.navigateTo(np);
            }
        }
    }

    function triggerRagnarReport() {
        if (!root.freeGamesService) return;
        var deal = root.freeGamesService.getRandomDeal();
        if (!deal) return;

        for (var i = 0; i < villagerRepeater.count; i++) {
            var item = villagerRepeater.itemAt(i);
            if (item && item.villagerData && item.villagerData.id === "ragnar") {
                bubble.show("Ragnar", "Scout", "🏹 Free Game Alert: '" + deal.title + "' is currently 100% free on " + deal.platforms + "! (" + (deal.worth ? deal.worth : "Free") + ")", item.currentX, item.currentY);
                return;
            }
        }
    }

    // ── Daytime Delivery Errand Dispatcher (Up to 2 active cargo haulers across the village) ──
    Timer {
        id: deliveryErrandTimer
        interval: 36000 // Calm delivery rhythm every 36s so roads stay unhurried
        running: root.simRunning && (root.currentHour >= 7 && root.currentHour < 20)
        repeat: true
        onTriggered: {
            root.dispatchDeliveryErrand();
        }
    }

    function dispatchDeliveryErrand() {
        if (!VillageData.DELIVERY_ERRANDS || VillageData.DELIVERY_ERRANDS.length === 0) return;
        // Allow up to 2 villagers hauling cargo simultaneously
        var activeHaulers = 0;
        for (var c = 0; c < villagerRepeater.count; c++) {
            var vi = villagerRepeater.itemAt(c);
            if (vi && vi.carriedItemIndex >= 0) activeHaulers++;
        }
        if (activeHaulers >= 2) return;

        // Shuffle errands so we reliably pick an available idle villager
        var pool = VillageData.DELIVERY_ERRANDS.slice();
        for (var s = pool.length - 1; s > 0; s--) {
            var r = Math.floor(Math.random() * (s + 1));
            var tmp = pool[s];
            pool[s] = pool[r];
            pool[r] = tmp;
        }

        var chosenErrand = null;
        var targetVillager = null;
        for (var e = 0; e < pool.length; e++) {
            var cand = pool[e];
            for (var i = 0; i < villagerRepeater.count; i++) {
                var v = villagerRepeater.itemAt(i);
                if (v && v.villagerData && v.villagerData.id === cand.villagerId) {
                    if (!v.isMoving && !v.inDialogue && !v.waitingForMeetup && !v.isSleeping && v.carriedItemIndex < 0) {
                        chosenErrand = cand;
                        targetVillager = v;
                    }
                    break;
                }
            }
            if (targetVillager) break;
        }

        if (!targetVillager || !chosenErrand) return;

        // Start hauling cargo
        targetVillager.carriedItemIndex = chosenErrand.itemIndex;
        var path = VillageData.getPath({ x: targetVillager.currentX, y: targetVillager.currentY }, { x: chosenErrand.destX, y: chosenErrand.destY });
        if (!path || path.length === 0) {
            targetVillager.carriedItemIndex = -1;
            return;
        }

        targetVillager.navigateTo(path);

        var onArrive = function() {
            targetVillager.reachedDestination.disconnect(onArrive);
            unloadTimer.villager = targetVillager;
            unloadTimer.restart();
        };
        targetVillager.reachedDestination.connect(onArrive);
    }

    Timer {
        id: unloadTimer
        property var villager: null
        interval: 2200
        repeat: false
        onTriggered: {
            if (unloadTimer.villager) {
                var vid = unloadTimer.villager.villagerData ? unloadTimer.villager.villagerData.id : "";
                if (vid === "thorold") {
                    lakeEffects.skiffBuildStage = (lakeEffects.skiffBuildStage + 1) % 4;
                } else if (vid === "thorfinn" || vid === "oskar") {
                    lakeEffects.flourSackCount = Math.min(5, lakeEffects.flourSackCount + 1);
                    lakeEffects.bakeryLoafCount = Math.min(6, lakeEffects.bakeryLoafCount + 1);
                } else if (vid === "astrid") {
                    lakeEffects.bakeryLoafCount = Math.max(2, lakeEffects.bakeryLoafCount - 1);
                } else if (vid === "einar" || vid === "hakon") {
                    lakeEffects.forgeIngotCount = Math.min(5, (lakeEffects.forgeIngotCount % 5) + 1);
                }
                unloadTimer.villager.carriedItemIndex = -1;
                var retPath = VillageData.getPath({ x: unloadTimer.villager.currentX, y: unloadTimer.villager.currentY }, unloadTimer.villager.villagerData.work);
                if (retPath && retPath.length > 0) {
                    unloadTimer.villager.navigateTo(retPath);
                }
            }
            unloadTimer.villager = null;
        }
    }

    // ── Ambient Mindfulness Reflection from Arnheid ─────────────────────────
    Timer {
        id: mindfulnessTimer
        interval: 180000 // Every 3 minutes
        running: root.simRunning && (root.currentHour >= 8 && root.currentHour < 20)
        repeat: true
        onTriggered: {
            if (bubble.active) return;
            for (var i = 0; i < villagerRepeater.count; i++) {
                var v = villagerRepeater.itemAt(i);
                if (v && v.villagerData && v.villagerData.id === "arnheid" && !v.isSleeping && !v.inDialogue && !v.isMoving) {
                    var prompts = VillageData.MINDFULNESS_PROMPTS;
                    var p = prompts[Math.floor(Math.random() * prompts.length)];
                    bubble.show("Arnheid", "Herbalist · Gentle Pause", "🌿 " + p, v.currentX, v.currentY);
                    break;
                }
            }
        }
    }

    // ── Live Village Activities & Scheduled Events ──────────────────────────

    // 1. Invite Shoppers to the 3 Market Stalls
    function inviteShoppersToMarket() {
        if (!VillageData.MORNING_MARKET_SPOTS || VillageData.MORNING_MARKET_SPOTS.length === 0) return;
        var count = 0;
        for (var i = 0; i < villagerRepeater.count; i++) {
            var v = villagerRepeater.itemAt(i);
            if (!v || !v.villagerData || v.isSleeping || v.inDialogue || v.isMoving || v.isMounted || v.inBoat || v.busyWithEvent) continue;
            if (v.villagerData.id === "ingrid" || v.villagerData.id === "soren" || v.villagerData.id === "aldric" || v.villagerData.id === "lina" || v.villagerData.id === "vagrant") continue;
            var spot = VillageData.MORNING_MARKET_SPOTS[count % VillageData.MORNING_MARKET_SPOTS.length];
            v.targetFacingDir = spot.dir !== undefined ? spot.dir : 3;
            v.navigateTo(VillageData.getPath({ x: v.currentX, y: v.currentY }, spot));
            count++;
            if (count >= 3) break;
        }
    }

    // 2. Ring the Carved Stone Shrine Bronze Bell
    function ringShrineBell(showBubble) {
        lakeEffects.triggerBellRing(800, 668);
        var vera = root.getVillagerItem("vera");
        if (vera && !vera.isSleeping && !vera.inDialogue) {
            vera.targetFacingDir = 3;
            vera.navigateTo(VillageData.getPath({ x: vera.currentX, y: vera.currentY }, { x: 800, y: 678 }));
        }
        if (showBubble) {
        }
        root.inviteShoppersToMarket();
    }

    // 3. Gunnar's Lake Skiff Rowing & Fishing Excursion
    function startLakeExcursion(showBubble) {
        if (lakeSkiff.onExcursion) return;
        var gunnar = root.getVillagerItem("gunnar");
        if (gunnar && (gunnar.isSleeping || gunnar.inDialogue)) return;
        lakeSkiff.startExcursion();
        if (showBubble) {
            bubble.show("Gunnar", "Fisherman · Lake Skiff Excursion", "🚣 Casting off from the timber pier! Rowing out to the deep lake waters where the silver trout bite.", lakeSkiff.currentX, lakeSkiff.currentY - 10);
        }
    }

    // 4. Ragnar's Mounted Cavalry Patrol on Stormhoof
    function startRagnarMountedPatrol(showBubble) {
        if (root.ragnarMounted) {
            var rNow = root.getVillagerItem("ragnar");
            if (rNow && showBubble) {
                bubble.show("Ragnar & Stormhoof", "Mounted Cavalry Patrol", "🐎 Cantering along the village avenues on Stormhoof, keeping watch over every road and homestead!", rNow.currentX, rNow.currentY);
            }
            return;
        }
        var ragnar = root.getVillagerItem("ragnar");
        if (!ragnar || ragnar.isSleeping || ragnar.inDialogue) return;
        root.ragnarMounted = true;
        root.ragnarPatrolIdx = 0;
        ragnar.isMounted = true;
        ragnar.busyWithEvent = true;
        ragnar.carriedItemIndex = -1;
        var route = VillageData.MOUNTED_PATROL_ROUTE || [];
        if (route.length > 0) {
            ragnar.setLocation(route[0].x, route[0].y, route[0].dir);
            if (showBubble) {
                bubble.show("Ragnar & Stormhoof", "Mounted Cavalry Patrol", "🐎 *Whinny!* Ragnar vaults into Stormhoof's saddle and sets off on a mounted patrol across Widgetwick!", ragnar.currentX, ragnar.currentY);
            }
            ragnarPatrolTimer.restart();
        }
    }

    Timer {
        id: ragnarPatrolTimer
        interval: 1200
        repeat: false
        onTriggered: {
            var ragnar = root.getVillagerItem("ragnar");
            var route = VillageData.MOUNTED_PATROL_ROUTE || [];
            if (!ragnar || !root.ragnarMounted || route.length === 0) return;
            root.ragnarPatrolIdx += 1;
            if (root.ragnarPatrolIdx >= route.length) {
                ragnar.isMounted = false;
                ragnar.busyWithEvent = false;
                root.ragnarMounted = false;
                horseStormhoof.currentX = 1404;
                horseStormhoof.currentY = 262;
                horseStormhoof.targetX = 1404;
                horseStormhoof.targetY = 262;
                return;
            }
            var wp = route[root.ragnarPatrolIdx];
            ragnar.targetFacingDir = wp.dir !== undefined ? wp.dir : 0;
            var path = VillageData.getPath({ x: ragnar.currentX, y: ragnar.currentY }, wp);
            if (!path || path.length === 0) {
                ragnarPatrolTimer.restart();
                return;
            }
            var onStepDone = function() {
                ragnar.reachedDestination.disconnect(onStepDone);
                ragnarPatrolTimer.interval = (root.ragnarPatrolIdx === 4) ? 4500 : 1400;
                ragnarPatrolTimer.restart();
            };
            ragnar.reachedDestination.connect(onStepDone);
            ragnar.navigateTo(path);
        }
    }

    // 5. Bard Soren's Amphitheater Lute Concert & Seated Audience
    function startBardConcert(showBubble) {
        var soren = root.getVillagerItem("soren");
        if (!soren || soren.isSleeping) return;
        root.concertActive = true;
        soren.busyWithEvent = true;
        soren.targetFacingDir = 0;
        soren.navigateTo(VillageData.getPath({ x: soren.currentX, y: soren.currentY }, { x: 720, y: 602 }));

        var benches = VillageData.CONCERT_BENCHES || [];
        var seated = 0;
        for (var i = 0; i < villagerRepeater.count && seated < benches.length; i++) {
            var v = villagerRepeater.itemAt(i);
            if (!v || !v.villagerData || v.isSleeping || v.inDialogue || v.isMounted || v.inBoat) continue;
            var vid = v.villagerData.id;
            if (vid === "soren" || vid === "gunnar" || vid === "ragnar" || vid === "lina") continue;
            var seat = benches[seated];
            v.busyWithEvent = true;
            v.targetFacingDir = seat.dir;
            v.navigateTo(VillageData.getPath({ x: v.currentX, y: v.currentY }, seat));
            seated++;
        }
        if (showBubble) {
            bubble.show("Soren's Amphitheater Concert", "Live Lute Performance", "🎶 Soren takes the timber stage and strums a lively folk ballad while villagers gather on the wooden benches!", 720, 594);
        }
        concertEndTimer.restart();
    }

    Timer {
        id: concertEndTimer
        interval: 42000
        repeat: false
        onTriggered: {
            root.concertActive = false;
            for (var i = 0; i < villagerRepeater.count; i++) {
                var v = villagerRepeater.itemAt(i);
                if (v && v.busyWithEvent && !v.isMounted && v.villagerData.id !== "lina") {
                    v.busyWithEvent = false;
                }
            }
        }
    }

    // 6. Lina's Dusk Lamplighting Rounds (Progressive Street Lamp Ignition)
    function startLinaLamplighting(showBubble) {
        var lina = root.getVillagerItem("lina");
        if (!lina || lina.isSleeping) return;
        root.linaLamplighting = true;
        root.linaLampIdx = 0;
        lina.busyWithEvent = true;
        lightingOverlay.resetDuskLamps();
        linaLampStepTimer.interval = 400;
        linaLampStepTimer.restart();
    }

    Timer {
        id: linaLampStepTimer
        interval: 2200
        repeat: false
        onTriggered: {
            var lina = root.getVillagerItem("lina");
            var route = VillageData.LAMPLIGHT_ROUTE || [];
            if (!lina || !root.linaLamplighting || route.length === 0) return;
            if (root.linaLampIdx >= route.length) {
                lightingOverlay.lightAllLamps();
                root.linaLamplighting = false;
                lina.busyWithEvent = false;
                return;
            }
            var stop = route[root.linaLampIdx];
            lina.targetFacingDir = stop.dir !== undefined ? stop.dir : 3;
            var path = VillageData.getPath({ x: lina.currentX, y: lina.currentY }, stop);
            if (!path || path.length === 0) {
                lightingOverlay.lightNearestLamp(stop.x, stop.y, 120);
                root.linaLampIdx += 1;
                linaLampStepTimer.interval = 800;
                linaLampStepTimer.restart();
                return;
            }
            var onReachLamp = function() {
                lina.reachedDestination.disconnect(onReachLamp);
                lightingOverlay.lightNearestLamp(lina.currentX, lina.currentY, 120);
                root.linaLampIdx += 1;
                linaLampStepTimer.interval = 1800;
                linaLampStepTimer.restart();
            };
            lina.reachedDestination.connect(onReachLamp);
            lina.navigateTo(path);
        }
    }

    // 7. Master Daily Village Event Scheduler
    Timer {
        id: dailyEventScheduler
        interval: 15000
        running: root.simRunning
        repeat: true
        onTriggered: {
            var h = root.currentHour;
            var m = root.currentMinute;

            // 08:00 Morning Market Bell
            if (h === 8 && m < 25 && root.lastMarketBellHour !== h) {
                root.lastMarketBellHour = h;
                root.ringShrineBell(!bubble.active);
            }
            // 09:00 & 16:00 Ragnar's Mounted Cavalry Patrol on Stormhoof
            if ((h === 9 || h === 16) && root.lastPatrolHour !== h && !root.ragnarMounted) {
                root.lastPatrolHour = h;
                root.startRagnarMountedPatrol(!bubble.active);
            }
            // Randomized daytime Frostmane Pack-Horse Cargo Cart runs (at least 30 min apart)
            if (h >= 7 && h < 20 && !cargoCart.isHauling && Date.now() >= root.nextCargoCartAtMs) {
                cargoCart.startTradeCircuit();
            }
            // Rare daytime Traveling Peddler Caravan visit to Market Square (~45-75 min apart)
            if (h >= 9 && h < 18 && !travelingMerchant.active && Date.now() >= root.nextMerchantAtMs) {
                root.nextMerchantAtMs = Date.now() + (45 + Math.random() * 30) * 60 * 1000;
                travelingMerchant.startVisit();
            }
            // 14:00 - 16:59 Gunnar's Afternoon Lake Skiff Excursion
            if (h >= 14 && h < 17 && root.lastSkiffHour !== h && !lakeSkiff.onExcursion) {
                root.lastSkiffHour = h;
                root.startLakeExcursion(false);
            }
            // 15:00 Afternoon Amphitheater Bard Concert
            if (h === 15 && root.lastConcertHour !== h && !root.concertActive) {
                root.lastConcertHour = h;
                root.startBardConcert(!bubble.active);
            }
            // 17:00 - 18:59 Lina's Dusk Lamplighting Rounds
            if ((h === 17 || h === 18) && root.lastLamplightHour !== h && !root.linaLamplighting) {
                root.lastLamplightHour = h;
                root.startLinaLamplighting(!bubble.active);
            }
            // After 19:00 ensure all street lamps are fully lit for the evening
            if (h >= 19 && lightingOverlay.progressiveDuskActive) {
                lightingOverlay.lightAllLamps();
            }
        }
    }

    // ── Daytime Kids Playing Tag Around Fountain Plaza ──
    property var tagKidA: null
    property var tagKidB: null
    property int tagStep: 0

    Timer {
        id: kidsTagLauncher
        interval: 55000 // Every ~55s during daytime, check if 2 kids can play tag
        running: root.simRunning && root.currentHour >= 8 && root.currentHour < 20
        repeat: true
        onTriggered: {
            if (root.tagKidA || root.tagKidB || (root.weatherService && root.weatherService.isRaining)) return;
            var kidIds = ["toby", "pippa", "milo", "nora", "kip", "kit"];
            var freeKids = [];
            for (var i = 0; i < kidIds.length; i++) {
                var k = root.getVillagerItem(kidIds[i]);
                if (k && !k.isSleeping && !k.inDialogue && !k.busyWithEvent && !k.isDragging) {
                    freeKids.push(k);
                }
            }
            if (freeKids.length < 2) return;
            // Pick 2 random kids to play tag!
            var idxA = Math.floor(Math.random() * freeKids.length);
            var kidA = freeKids[idxA];
            freeKids.splice(idxA, 1);
            var kidB = freeKids[Math.floor(Math.random() * freeKids.length)];
            root.tagKidA = kidA;
            root.tagKidB = kidB;
            root.tagStep = 0;
            kidA.busyWithEvent = true;
            kidB.busyWithEvent = true;
            if (!bubble.active && Math.random() < 0.65) {
                bubble.show(kidA.villagerData.name, "Playing Tag!", "🏃 Tag, you're it, " + kidB.villagerData.name + "! Catch me around the fountain!", kidA.currentX, kidA.currentY);
            }
            kidsTagStepTimer.restart();
        }
    }

    Timer {
        id: kidsTagStepTimer
        interval: 4200
        repeat: true
        running: false
        onTriggered: {
            if (!root.tagKidA || !root.tagKidB || root.tagStep >= 4 || root.currentHour >= 20) {
                if (root.tagKidA) root.tagKidA.busyWithEvent = false;
                if (root.tagKidB) root.tagKidB.busyWithEvent = false;
                root.tagKidA = null;
                root.tagKidB = null;
                kidsTagStepTimer.stop();
                return;
            }
            var corners = [
                { x: 208, y: 204 },
                { x: 246, y: 174 },
                { x: 284, y: 204 },
                { x: 246, y: 234 }
            ];
            var runnerTarget = corners[(root.tagStep + 1) % corners.length];
            var chaserTarget = corners[root.tagStep % corners.length];
            var pRunner = VillageData.getPath({ x: root.tagKidA.currentX, y: root.tagKidA.currentY }, runnerTarget);
            var pChaser = VillageData.getPath({ x: root.tagKidB.currentX, y: root.tagKidB.currentY }, chaserTarget);
            if (pRunner && pRunner.length > 0) root.tagKidA.navigateTo(pRunner);
            if (pChaser && pChaser.length > 0) root.tagKidB.navigateTo(pChaser);
            root.tagStep += 1;
        }
    }
}
