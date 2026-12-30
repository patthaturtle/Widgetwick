import QtQuick
import Quickshell.Io
import "VillageConfig.js" as Config
import "UnderCanopyData.js" as UnderCanopyData
import "UnderCanopyDepthData.js" as DepthData

// Village 3 (The Under-Canopy) — Extends BaseVillageScene.
// Zero duplicated camera, snow, depth-slice, dialogue, possession, or bubble plumbing.
BaseVillageScene {
    id: root

    biomeId: "undercanopy"
    dataModule: UnderCanopyData
    depthData: DepthData
    villagerRepeater: ucRepeater
    dialogueDirector: ucDialogue

    readonly property bool isNight: (currentHour >= 18 || currentHour < 6)
    property var eveningAssignments: ({})
    property int lastKettleBellHour: -1
    property int lastSkiffHour: -1
    property int lastLanternHour: -1
    property bool nibbleLighting: false
    property int nibbleLampIdx: 0
    property var activeBoatFolk: null

    ambientButterflies: [
        { x: 340, y: 356, rx: 28, ry: 14, speed: 0.72, phase: 0.3 },
        { x: 768, y: 465, rx: 32, ry: 16, speed: 0.68, phase: 2.1 },
        { x: 1120, y: 660, rx: 26, ry: 14, speed: 0.75, phase: 4.0 }
    ]
    ambientSongbirds: [
        { x: 640, y: 310, col: 0, row: 0, hopRange: 12, phase: 0.9 },
        { x: 1085, y: 310, col: 2, row: 1, hopRange: 14, phase: 2.7 }
    ]
    ambientPixelFx: [
        { name: "wisp", x: 476, y: 332, scale: 0.30, opacity: 0.76, nightOnly: true, offset: 2 },
        { name: "frog", x: 312, y: 492, scale: 0.34, opacity: 0.90, offset: 6 }
    ]

    snowExtraEntitiesFn: function() {
        var out = [];
        var pets = [
            { item: poogieBacon, r: 4.8 }, { item: poogieTruffle, r: 4.8 },
            { item: poogieSnuffle, r: 4.8 }, { item: poogieMaple, r: 4.8 },
            { item: boarBristle, r: 4.8 }, { item: boarSnout, r: 4.8 }, { item: boarNugget, r: 4.8 },
            { item: snailMossy, r: 3.4 }, { item: snailDewdrop, r: 3.4 },
            { item: snailPebble, r: 3.4 }, { item: snailLichen, r: 3.4 },
            { item: cloverHop, r: 3.2 }
        ];
        for (var i = 0; i < pets.length; i++) {
            var pt = pets[i];
            if (pt.item && pt.item.visible) out.push({ key: "up_" + i, x: pt.item.currentX, y: pt.item.currentY, r: pt.r, step: 3.8 });
        }
        for (var j = 0; j < ucVisitorRepeater.count; j++) {
            var vis = ucVisitorRepeater.itemAt(j);
            if (vis && vis.visible) out.push({ key: "uv_" + j, x: vis.currentX, y: vis.currentY, r: 4.8, step: 3.8 });
        }
        return out;
    }

    onCustomPossessInteract: function(v) {
        if (Math.hypot(v.currentX - 768, v.currentY - 458) < 76) {
            root.ringKettleBell(true);
            return true;
        }
        if (Math.hypot(v.currentX - 445, v.currentY - 582) < 76) {
            root.showPcHealthReadout("Cog", "Scrapwick Forge · PC Health", 445, 582);
            return true;
        }
        return false;
    }

    function assignEveningFeast() {
        var asgn = {};
        var seats = UnderCanopyData.PLAZA_SEATS || [];
        asgn["pipmew"]   = { mode: "feast", spot: { x: 744, y: 462, dir: 2 } };
        asgn["bento"]    = { mode: "feast", spot: { x: 794, y: 462, dir: 1 } };
        asgn["skillet"]  = { mode: "feast", spot: { x: 768, y: 492, dir: 3 } };
        asgn["clover_f"] = { mode: "feast", spot: { x: 768, y: 516, dir: 3 } };

        var pool = [];
        for (var i = 0; i < UnderCanopyData.VILLAGERS.length; i++) {
            var v = UnderCanopyData.VILLAGERS[i];
            if (!asgn[v.id] && !v.isLanternKeeper) pool.push(v);
        }
        for (var j = pool.length - 1; j > 0; j--) {
            var r = Math.floor(Math.random() * (j + 1));
            var tmp = pool[j]; pool[j] = pool[r]; pool[r] = tmp;
        }
        var p = 0;
        for (var s = 0; s < seats.length && p < pool.length; s++) asgn[pool[p++].id] = { mode: "feast", spot: seats[s] };
        while (p < pool.length) {
            var hv = pool[p++];
            asgn[hv.id] = { mode: "feast", spot: { x: hv.hall.x, y: hv.hall.y, dir: 0 } };
        }
        root.eveningAssignments = asgn;
    }

    function syncSleepingHouses() {
        var homeLightMap = {
            "in_elder": ["bramble", "sprocket"], "in_apoth": ["glimmer"],
            "in_chef": ["pipmew", "nibble"],     "in_cloudcap": ["puffkin", "inky"],
            "in_canteen1": ["bento"],            "in_canteen2": ["bento"],
            "in_bell": ["nyx", "chai"],          "in_scout": ["miso", "barley"],
            "in_lodge": ["flint", "clover_f"],   "in_forge": ["cog", "clank"],
            "in_fizz": ["fizz"],                 "in_bazaar": ["grumble", "pippin"],
            "in_skillet": ["skillet", "twig"]
        };
        var sleepingMap = {};
        for (var lid in homeLightMap) {
            var res = homeLightMap[lid];
            var allAsleep = true;
            for (var i = 0; i < res.length; i++) {
                var uv = root.getVillagerItem(res[i]);
                if (!uv || !uv.isSleeping) { allAsleep = false; break; }
            }
            if (allAsleep) sleepingMap[lid] = true;
        }
        ucLighting.sleepingHouseIds = sleepingMap;
    }

    Component.onCompleted: {
        assignEveningFeast();
        syncSleepingHouses();
        if (root.simRunning) pcHealthProc.running = true;
    }

    onCurrentHourChanged: {
        if (currentHour >= 19 && currentHour < 23) {
            if (Object.keys(root.eveningAssignments).length === 0) assignEveningFeast();
        } else if (Object.keys(root.eveningAssignments).length > 0) {
            root.eveningAssignments = {};
        }
        syncSleepingHouses();
    }

    // Unified Dialogue & Passing Micro-Emote Director
    VillageDialogueDirector {
        id: ucDialogue
        simRunning: root.simRunning
        villagerRepeater: ucRepeater
        dataModule: UnderCanopyData
        weatherService: root.weatherService
        newsService: root.newsService
        ambientHub: root.ambientHub
        newsProbability: root.newsChance
        realmName: "The Under-Canopy"
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
        fireEmergency: root.hasActiveFire
        smiteOverlay: root.smiteOverlay
    }

    worldContent: [
        // 1. Latrine & Interactive Landmarks (Great Kettle, Scrapwick PC-Health Boiler, Fairy Ring)
        VillageLatrine {
            style: "undercanopy"; doorX: 868; doorY: 136; villagerRepeater: ucRepeater; simRunning: root.simRunning
            sendFn: function(v, dx, dy) { var p = UnderCanopyData.getPath({ x: v.currentX, y: v.currentY }, { x: dx, y: dy }); if (p && p.length > 0) v.navigateTo(p); }
        },
        MouseArea { x: 736; y: 428; width: 64; height: 60; z: 12; cursorShape: Qt.PointingHandCursor; onClicked: root.ringKettleBell(true) },
        MouseArea { x: 400; y: 544; width: 92; height: 74; z: 12; cursorShape: Qt.PointingHandCursor; onClicked: root.showPcHealthReadout("Cog", "Scrapwick Forge · PC Health", 445, 582) },
        MouseArea {
            x: 444; y: 312; width: 64; height: 58; z: 12; cursorShape: Qt.PointingHandCursor
            onClicked: {
                ucEffects.burstSporePuff(476, 342, "#86f4f8");
                ucEffects.triggerSporeRing(476, 342, "#8cf6f6");
                root.bubble.show("Bioluminescent Fairy Ring", "Bramblecap Glade", "Pale cyan spores glow along the toadstool ring.", 476, 336);
            }
        },
        MouseArea {
            x: 590; y: 754; width: 88; height: 64; z: 12; cursorShape: Qt.PointingHandCursor
            onClicked: {
                if (!ucEffects.oreCartActive) ucEffects.triggerOreCartRun();
                root.bubble.show("Goblin Mine Portal", "Deep-Root Shaft", "Ore cart rattled down the iron spur!", 633, 787);
            }
        },
        MouseArea {
            x: 486; y: 526; width: 64; height: 60; z: 12; cursorShape: Qt.PointingHandCursor
            onClicked: {
                ucEffects.burstForgeSparks(516, 555, 8);
                root.bubble.show("Creek Waterwheel", "Scrapwick Mill", "Turning at " + Math.max(12, Math.round(12 + root.pcCpu * 0.45)) + " RPM (synced to PC load)!", 516, 555);
            }
        },
        MouseArea {
            x: 300; y: 320; width: 84; height: 70; z: 12; cursorShape: Qt.PointingHandCursor
            onClicked: {
                ucEffects.triggerSporeRing(340, 356, "#8cf6f6");
                root.bubble.show("NW Spore-Garden", "Mycelin Beds", "Tapped the glow-caps — shimmering rings ripple through the moss!", 340, 356);
            }
        },
        MouseArea {
            x: 1185; y: 700; width: 80; height: 68; z: 12; cursorShape: Qt.PointingHandCursor
            onClicked: {
                ucEffects.burstSporePuff(1225, 735, "#f4a4c8");
                root.bubble.show("Berry Greenhouse", "Warm Glasshouse", "Fresh dew-berries and honeyed moss buds ripening under glass.", 1225, 735);
            }
        },
        MouseArea {
            x: 564; y: 344; width: 58; height: 48; z: 12; cursorShape: Qt.PointingHandCursor
            onClicked: { ucEffects.dropScraps(592, 376); root.bubble.show("Jam Stall", "Market Square", "Dropped a sticky berry crumb for the poogies!", 592, 368); }
        },
        MouseArea {
            x: 900; y: 320; width: 58; height: 48; z: 12; cursorShape: Qt.PointingHandCursor
            onClicked: { ucEffects.dropScraps(928, 356); root.bubble.show("Skewer Stall", "Market Square", "Tossed a grilled trout nibble toward the plaza!", 928, 344); }
        },
        MouseArea {
            x: 658; y: 554; width: 58; height: 48; z: 12; cursorShape: Qt.PointingHandCursor
            onClicked: { ucEffects.burstForgeSparks(686, 578, 6); root.bubble.show("Shiny Button Stall", "Grumble's Bazaar", "Found a glinty brass button worth two mushroom pies!", 686, 578); }
        },
        MouseArea {
            x: 1030; y: 590; width: 82; height: 62; z: 12; cursorShape: Qt.PointingHandCursor
            onClicked: {
                ucEffects.spawnCreekFish(mouse.x + 1030, mouse.y + 590);
                root.bubble.show("Angler's Dock", "Lily-Pad Creek", "Splashed the surface — a creek trout leaped after the ripple!", 1070, 622);
            }
        },

        // 2. All 21 Villagers (7 Mycelin · 7 Felynes · 7 Goblins)
        Repeater {
            id: ucRepeater
            model: UnderCanopyData.VILLAGERS
            delegate: UnderCanopyVillager {
                id: ucItem
                required property var modelData
                required property int index
                villagerData: modelData
                villagerIndex: index
                isUserHidden: root.isVillagerHidden(modelData.id)
                isAway: isUserHidden || !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway("undercanopy", modelData.id))
                simRunning: root.simRunning && !isAway
                ecoActive: root.ecoActive
                currentHour: root.currentHour
                currentMinute: root.currentMinute
                eveningTarget: root.eveningAssignments[modelData.id] || null
                isRaining: root.isRaining
                isSnowing: root.isSnowing
                spreadDestinationFn: root.spreadDestination
                useExternalNameTag: true

                onIsHoveredChanged: {
                    if (isHovered) root.hoveredVillager = ucItem;
                    else if (root.hoveredVillager === ucItem) root.hoveredVillager = null;
                }
                onVillagerClicked: function(data, sx, sy) {
                    var fc = root.fireClickLineFor(ucItem);
                    if (fc) {
                        root.bubble.showEmergency(data.name, fc.role, fc.line, sx, sy, 3600);
                        return;
                    }
                    if (data.id === "miso") {
                        root.bubble.show(data.name, data.role + " · Scout Report", "Checking the latest free game drops from across the northern valleys.", sx, sy);
                        root.scoutClicked(data);
                        return;
                    }
                    if (ucItem.isSleeping) {
                        var msg = data.race === "mycelin" ? "Curled up inside a moss-nest."
                            : (data.race === "felyne" ? "Fast asleep in a plaid basket." : "Snoozing in a canvas hammock.");
                        root.bubble.show(data.name, data.role + " · Resting", msg, sx, sy);
                    } else if ((root.currentHour >= 23 || root.currentHour < 5) &&
                               (data.id === "glimmer" || data.id === "puffkin" || data.id === "bento" ||
                                data.id === "clover_f" || data.id === "pipmew" || data.id === "nibble")) {
                        var lateLines = {
                            "glimmer": [
                                "The night-blooming spores only open after midnight.",
                                "Still up? The Fairy Ring is bright at this hour."
                            ],
                            "puffkin": [
                                "Night dew keeps the glowcaps fresh. Wait and watch them open.",
                                "The night-blooming spores only open after midnight."
                            ],
                            "bento": [
                                "Broth tastes best at 1 AM. Pull up a stool.",
                                "Still awake? I left a ladle of stew simmering just in case."
                            ],
                            "clover_f": [
                                "A quiet tune by the Kettle keeps the night from feeling too long.",
                                "Still up? Stick around while the kettle steams."
                            ],
                            "pipmew": [
                                "Up early to stoke the fire before dawn. Broth needs a slow start.",
                                "Coals are warm. Breakfast will be ready once the canopy brightens."
                            ],
                            "nibble": [
                                "Still up? All the trail lanterns are lit on my watch.",
                                "Quiet night on the stepping stones. Just the moths and me."
                            ]
                        };
                        var pool = lateLines[data.id] || ["Still up under the canopy?"];
                        root.bubble.show(data.name, data.role + " · Late Night", pool[Math.floor(Math.random() * pool.length)], sx, sy);
                    } else if (data.id === "cog" || data.id === "sprocket" || data.id === "clank") {
                        root.showPcHealthReadout(data.name, data.role + " · PC Health", sx, sy);
                    } else {
                        var thoughts = data.thoughts || ["Welcome to The Under-Canopy."];
                        root.bubble.show(data.name, data.role, thoughts[Math.floor(Math.random() * thoughts.length)], sx, sy);
                    }
                }
                onForgeSparkFired: function(sx, sy) { ucEffects.burstForgeSparks(sx, sy, 10); }
                onLuteNotePlayed: function(sx, sy) { ucEffects.emitLuteNotes(sx, sy, 2); }
                onSporePuffFired: function(sx, sy, col) { ucEffects.burstSporePuff(sx, sy, col); }

                Component.onCompleted: {
                    var h = root.currentHour, m = root.currentMinute;
                    if (modelData.id === "vagrant" && modelData.shelter && (root.isRaining || root.isSnowing || h >= 19 || h < 6)) {
                        setLocation(modelData.shelter.x, modelData.shelter.y, modelData.shelter.dir || 0);
                        return;
                    }
                    if (modelData.isLanternKeeper && (h >= 18 || h < 6)) {
                        var l0 = (UnderCanopyData.LANTERN_ROUTE && UnderCanopyData.LANTERN_ROUTE.length > 0) ? UnderCanopyData.LANTERN_ROUTE[0] : modelData.work;
                        setLocation(l0.x, l0.y, l0.dir !== undefined ? l0.dir : 0);
                        return;
                    }
                    var vid0 = modelData.id;
                    var sleepingNow = false;
                    if (vid0 === "glimmer" || vid0 === "puffkin") {
                        sleepingNow = (h >= 3 && h < 9);
                    } else if (vid0 === "bento" || vid0 === "clover_f") {
                        sleepingNow = (h >= 1 && (h < 6 || (h === 6 && m < 30)));
                    } else if (vid0 === "pipmew") {
                        sleepingNow = (h >= 23 || h < 4);
                    } else {
                        sleepingNow = (h >= 23 || h < 6 || (h === 6 && m < 30));
                    }
                    if (sleepingNow) {
                        var b = modelData.bed || modelData.home;
                        setLocation(b.x, b.y, 0);
                    } else if (modelData.isChild && (root.isRaining || root.isSnowing) && modelData.home) {
                        var safeCh = UnderCanopyData.pushOutsideSolidProps ? UnderCanopyData.pushOutsideSolidProps(modelData.home.x, modelData.home.y) : modelData.home;
                        setLocation(safeCh.x, safeCh.y, 0);
                    } else if (h >= 7 && h < 20) {
                        var spots0 = modelData.workSpots || [];
                        var w0 = (spots0.length > 0) ? spots0[index % spots0.length] : (modelData.work || modelData.home);
                        var d0 = (w0 && w0.dir !== undefined) ? w0.dir : 0;
                        if ((index % 3 === 1) && modelData.home) {
                            var sh0 = UnderCanopyData.pushOutsideSolidProps ? UnderCanopyData.pushOutsideSolidProps(modelData.home.x, modelData.home.y) : modelData.home;
                            setLocation(sh0.x, sh0.y, 0);
                            var dest0 = UnderCanopyData.pushOutsideSolidProps ? UnderCanopyData.pushOutsideSolidProps(w0.x, w0.y) : w0;
                            targetFacingDir = d0;
                            Qt.callLater(function() { navigateTo(UnderCanopyData.getPath({ x: sh0.x, y: sh0.y }, dest0)); });
                        } else {
                            var sw = UnderCanopyData.pushOutsideSolidProps ? UnderCanopyData.pushOutsideSolidProps(w0.x, w0.y) : w0;
                            setLocation(sw.x, sw.y, d0);
                        }
                    } else if (h >= 20 && h < 23) {
                        if (Object.keys(root.eveningAssignments).length === 0) root.assignEveningFeast();
                        var ev = root.eveningAssignments[modelData.id];
                        var es = (ev && ev.spot) ? ev.spot : (modelData.hall || modelData.home);
                        var safeEv = UnderCanopyData.pushOutsideSolidProps ? UnderCanopyData.pushOutsideSolidProps(es.x, es.y) : es;
                        setLocation(safeEv.x, safeEv.y, es.dir !== undefined ? es.dir : 0);
                    } else {
                        var safeH = UnderCanopyData.pushOutsideSolidProps ? UnderCanopyData.pushOutsideSolidProps(modelData.home.x, modelData.home.y) : modelData.home;
                        setLocation(safeH.x, safeH.y, 0);
                    }
                }
            }
        },

        // 3. Visiting Traders
        Repeater {
            id: ucVisitorRepeater
            model: (root.travelService && root.travelService.version >= 0) ? root.travelService.visitorsFor("undercanopy") : []
            delegate: VillageVisitor {
                required property var modelData
                tripData: modelData; travelService: root.travelService; simRunning: root.simRunning
                originLabel: root.travelService ? root.travelService.realmLabel(modelData.origin) : "Neighboring Valley"
                entryPoint: ({ x: 805, y: -8 }); pathFn: UnderCanopyData.getPath
                onVisitorDeparted: function(trip) { if (root.travelService) root.travelService.completeTrip(trip.origin, trip.id); }
                tradeSpots: [{ x: 805, y: 281, dir: 3 }, { x: 768, y: 392, dir: 0 }, { x: 718, y: 465, dir: 2 }, { x: 1085, y: 290, dir: 3 }, { x: 195, y: 790, dir: 3 }]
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

        // 4a. Dedicated Open-Front Pixel-Art Animal Shelters — Floor, Bedding, Back Wall & Posts (0% per-frame CPU)
        Repeater {
            model: [
                { x: 356,  y: 392, w: 80,  h: 32, kind: "snail" },
                { x: 1168, y: 622, w: 80,  h: 32, kind: "snail" },
                { x: 916,  y: 476, w: 120, h: 34, kind: "pig"   },
                { x: 504,  y: 664, w: 92,  h: 34, kind: "boar"  }
            ]
            delegate: Canvas {
                required property var modelData
                x: modelData.x - 4
                y: modelData.y - 4
                width: modelData.w + 8
                height: modelData.h + 10
                z: modelData.y + 1
                antialiasing: false
                onPaint: {
                    var ctx = getContext("2d");
                    ctx.clearRect(0, 0, width, height);
                    var ox = 4, oy = 4, w = modelData.w, h = modelData.h;
                    var kind = modelData.kind;

                    // Soft grounded shadow under shelter & eaves
                    ctx.fillStyle = "rgba(10, 18, 12, 0.34)";
                    ctx.fillRect(ox - 3, oy + h - 4, w + 6, 8);

                    // Bedding / floor pad (open south front so critters stay visible)
                    if (kind === "snail") {
                        ctx.fillStyle = "#2b4228";
                        ctx.fillRect(ox + 3, oy + 12, w - 6, h - 12);
                        ctx.fillStyle = "#3f6036";
                        ctx.fillRect(ox + 5, oy + 14, w - 10, h - 16);
                        ctx.fillStyle = "#5b8248";
                        for (var sx = ox + 8; sx < ox + w - 10; sx += 10) {
                            ctx.fillRect(sx, oy + h - 9, 4, 2);
                            ctx.fillRect(sx + 5, oy + h - 13, 3, 2);
                        }
                    } else if (kind === "pig") {
                        ctx.fillStyle = "#7a5b28";
                        ctx.fillRect(ox + 3, oy + 12, w - 6, h - 12);
                        ctx.fillStyle = "#b88f42";
                        ctx.fillRect(ox + 5, oy + 14, w - 10, h - 16);
                        ctx.fillStyle = "#d9b45e";
                        for (var px = ox + 8; px < ox + w - 12; px += 9) {
                            ctx.fillRect(px, oy + h - 10, 5, 2);
                            ctx.fillRect(px + 3, oy + h - 14, 4, 1);
                        }
                        // Small water trough inside left edge
                        ctx.fillStyle = "#4c321d";
                        ctx.fillRect(ox + 6, oy + 15, 12, 6);
                        ctx.fillStyle = "#4ea4be";
                        ctx.fillRect(ox + 8, oy + 17, 8, 2);
                    } else {
                        ctx.fillStyle = "#4a3926";
                        ctx.fillRect(ox + 3, oy + 12, w - 6, h - 12);
                        ctx.fillStyle = "#6c5234";
                        ctx.fillRect(ox + 5, oy + 14, w - 10, h - 16);
                        ctx.fillStyle = "#a38343";
                        for (var bx = ox + 10; bx < ox + w - 12; bx += 11) {
                            ctx.fillRect(bx, oy + h - 9, 5, 2);
                            ctx.fillRect(bx + 4, oy + h - 13, 4, 2);
                        }
                    }

                    // Timber back wall & recessed interior shadow
                    ctx.fillStyle = "#241911";
                    ctx.fillRect(ox + 2, oy + 6, w - 4, 12);
                    ctx.fillStyle = kind === "boar" ? "#454a52" : "#543a24";
                    ctx.fillRect(ox + 4, oy + 8, w - 8, 8);
                    ctx.fillStyle = "rgba(0, 0, 0, 0.30)";
                    ctx.fillRect(ox + 4, oy + 14, w - 8, 5);

                    // Left & right corner posts (open front!)
                    ctx.fillStyle = "#3a2718";
                    ctx.fillRect(ox + 2, oy + 10, 3, h - 10);
                    ctx.fillRect(ox + w - 5, oy + 10, 3, h - 10);
                    ctx.fillStyle = "#6a4a30";
                    ctx.fillRect(ox + 3, oy + 11, 1, h - 12);
                    ctx.fillRect(ox + w - 4, oy + 11, 1, h - 12);
                    if (kind === "boar") {
                        ctx.fillStyle = "#9aa4b0";
                        ctx.fillRect(ox + 2, oy + h - 4, 3, 2);
                        ctx.fillRect(ox + w - 5, oy + h - 4, 3, 2);
                    }
                }
                Component.onCompleted: requestPaint()
            }
        },

        // 4b. Dedicated Animal Shelters — Full Pitched Pixel-Art Roofs (layered ABOVE stabled critters, fades with showRoofs!)
        Repeater {
            model: [
                { x: 356,  y: 392, w: 80,  h: 32, kind: "snail" },
                { x: 1168, y: 622, w: 80,  h: 32, kind: "snail" },
                { x: 916,  y: 476, w: 120, h: 34, kind: "pig"   },
                { x: 504,  y: 664, w: 92,  h: 34, kind: "boar"  }
            ]
            delegate: Canvas {
                required property var modelData
                property bool snowy: root.hasGroundSnow
                onSnowyChanged: requestPaint()
                x: modelData.x - 6
                y: modelData.y - 12
                width: modelData.w + 12
                height: modelData.h + 8
                z: modelData.y + modelData.h + 2
                opacity: root.showRoofs ? 1.0 : 0.0
                Behavior on opacity { NumberAnimation { duration: 280; easing.type: Easing.OutCubic } }
                visible: opacity > 0.01
                antialiasing: false
                onPaint: {
                    var ctx = getContext("2d");
                    ctx.clearRect(0, 0, width, height);
                    var w = modelData.w;
                    var rw = w + 12;
                    var rh = modelData.h + 2; // full pitched canopy from py=1 down to overhanging fascia
                    var kind = modelData.kind;

                    // Soft drop shadow cast underneath the overhanging front eave onto the open shelter interior
                    ctx.fillStyle = "rgba(8, 12, 10, 0.34)";
                    ctx.fillRect(4, rh, rw - 8, 4);

                    if (kind === "snail") {
                        // Rounded stepped mossy mushroom-cap canopy roof
                        ctx.fillStyle = "#1e381e";
                        ctx.fillRect(10, 1, rw - 20, 3);
                        ctx.fillRect(6, 3, rw - 12, 3);
                        ctx.fillRect(3, 6, rw - 6, 4);
                        ctx.fillRect(1, 10, rw - 2, rh - 10);

                        // Deep moss body
                        ctx.fillStyle = "#335e30";
                        ctx.fillRect(11, 2, rw - 22, 3);
                        ctx.fillRect(7, 4, rw - 14, 3);
                        ctx.fillRect(4, 7, rw - 8, 4);
                        ctx.fillRect(2, 11, rw - 4, rh - 14);

                        // Layered moss & fern shingle bands
                        for (var my = 6; my < rh - 6; my += 6) {
                            var inset = (my < 10) ? 7 : 4;
                            ctx.fillStyle = "#4b7f3e";
                            ctx.fillRect(inset, my, rw - inset * 2, 3);
                            ctx.fillStyle = "#6ca352";
                            for (var mx = inset + 2; mx < rw - inset - 6; mx += 10) {
                                ctx.fillRect(mx, my, 5, 2);
                            }
                            ctx.fillStyle = "#264724";
                            ctx.fillRect(inset, my + 4, rw - inset * 2, 1);
                        }
                        // Warm cream/amber mushroom-cap speckles
                        ctx.fillStyle = "#d8d09e";
                        ctx.fillRect(14, 8, 3, 2);
                        ctx.fillRect(rw - 22, 10, 4, 2);
                        ctx.fillRect(Math.floor(rw * 0.42), 14, 3, 2);
                        ctx.fillRect(Math.floor(rw * 0.68), 18, 3, 2);
                        ctx.fillRect(18, 22, 3, 2);
                        ctx.fillRect(rw - 18, 23, 3, 2);

                        // Timber front eave beam
                        ctx.fillStyle = "#4b331e";
                        ctx.fillRect(2, rh - 4, rw - 4, 3);
                        ctx.fillStyle = "#1e381e";
                        ctx.fillRect(1, rh - 1, rw - 2, 2);
                    } else if (kind === "pig") {
                        // Full pitched cedar-shingled gable roof
                        ctx.fillStyle = "#462214";
                        ctx.fillRect(2, 1, rw - 4, rh);
                        ctx.fillStyle = "#84462a";
                        ctx.fillRect(3, 3, rw - 6, rh - 5);

                        // Warm horizontal ridge beam
                        ctx.fillStyle = "#d8a066";
                        ctx.fillRect(3, 2, rw - 6, 3);
                        ctx.fillStyle = "#64321c";
                        ctx.fillRect(3, 5, rw - 6, 1);

                        // Alternating cedar shingle rows with vertical tile seams
                        var rowIdx = 0;
                        for (var py = 6; py < rh - 5; py += 5) {
                            var off = (rowIdx % 2 === 0) ? 4 : 8;
                            ctx.fillStyle = (rowIdx % 2 === 0) ? "#a9603a" : "#965332";
                            ctx.fillRect(4, py, rw - 8, 3);
                            ctx.fillStyle = "#c67a4e";
                            for (var sx = off; sx < rw - 8; sx += 10) {
                                ctx.fillRect(sx, py, 6, 1);
                                ctx.fillStyle = "#462214";
                                ctx.fillRect(sx + 7, py, 1, 4);
                                ctx.fillStyle = "#c67a4e";
                            }
                            ctx.fillStyle = "#592b18";
                            ctx.fillRect(4, py + 4, rw - 8, 1);
                            rowIdx++;
                        }

                        // Front timber fascia & lower edge
                        ctx.fillStyle = "#7a4a26";
                        ctx.fillRect(2, rh - 4, rw - 4, 3);
                        ctx.fillStyle = "#a86d3b";
                        ctx.fillRect(3, rh - 4, rw - 6, 1);
                        ctx.fillStyle = "#3a1b0e";
                        ctx.fillRect(2, rh - 1, rw - 4, 2);
                    } else {
                        // Heavy slate & iron-braced goblin pitched roof
                        ctx.fillStyle = "#222730";
                        ctx.fillRect(2, 1, rw - 4, rh);
                        ctx.fillStyle = "#454e5c";
                        ctx.fillRect(3, 3, rw - 6, rh - 5);

                        // Riveted iron ridge strip
                        ctx.fillStyle = "#788494";
                        ctx.fillRect(3, 2, rw - 6, 3);
                        ctx.fillStyle = "#b0bccb";
                        for (var ix = 6; ix < rw - 6; ix += 10) {
                            ctx.fillRect(ix, 3, 2, 1);
                        }

                        // Slate shingle rows
                        var sRow = 0;
                        for (var by = 6; by < rh - 5; by += 5) {
                            var boff = (sRow % 2 === 0) ? 5 : 10;
                            ctx.fillStyle = (sRow % 2 === 0) ? "#535f70" : "#495362";
                            ctx.fillRect(4, by, rw - 8, 3);
                            ctx.fillStyle = "#6e7c8f";
                            for (var bx = boff; bx < rw - 10; bx += 11) {
                                ctx.fillRect(bx, by, 7, 1);
                                ctx.fillStyle = "#222730";
                                ctx.fillRect(bx + 8, by, 1, 4);
                                ctx.fillStyle = "#6e7c8f";
                            }
                            ctx.fillStyle = "#2c333f";
                            ctx.fillRect(4, by + 4, rw - 8, 1);
                            sRow++;
                        }

                        // Corner iron brackets & heavy timber front beam
                        ctx.fillStyle = "#9aa6b4";
                        ctx.fillRect(2, 1, 4, 3);
                        ctx.fillRect(rw - 6, 1, 4, 3);
                        ctx.fillRect(2, rh - 5, 4, 4);
                        ctx.fillRect(rw - 6, rh - 5, 4, 4);
                        ctx.fillStyle = "#3c322b";
                        ctx.fillRect(6, rh - 4, rw - 12, 3);
                        ctx.fillStyle = "#1c2028";
                        ctx.fillRect(2, rh - 1, rw - 4, 2);
                    }

                    // Crisp winter snow cap along ridge & upper shingle ledges
                    if (snowy) {
                        var snPad = (kind === "snail") ? 11 : 4;
                        ctx.fillStyle = "#eef6ff";
                        ctx.fillRect(snPad, 2, rw - snPad * 2, 4);
                        ctx.fillRect(snPad - 1, 6, Math.floor((rw - snPad * 2) * 0.6), 2);
                        ctx.fillRect(Math.floor(rw * 0.56), 6, Math.floor((rw - snPad * 2) * 0.36), 3);
                        ctx.fillStyle = "#c7ddf2";
                        ctx.fillRect(snPad, 5, rw - snPad * 2, 1);
                        for (var wx = 8; wx < rw - 12; wx += 14) {
                            ctx.fillStyle = "#eef6ff";
                            ctx.fillRect(wx, 12, 7, 2);
                            ctx.fillRect(wx + 4, 20, 6, 2);
                            ctx.fillStyle = "#c7ddf2";
                            ctx.fillRect(wx, 14, 7, 1);
                        }
                    }
                }
                Component.onCompleted: requestPaint()
            }
        },

        // 5. Companion Critters & Carved Leaf-Skiff
        VillageHorse {
            id: snailMossy
            horseName: "Mossy"; horseRole: "Dappled Moss-Snail"; spriteSource: Config.assetUrl("mycelin_snail.png")
            minX: 332; maxX: 468; minY: 432; maxY: 454; currentX: 366; currentY: 442; facingDirection: 2; moveSpeed: 9.0
            stallX: 378; stallY: 416; stallEntryX: 378; stallEntryY: 432
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { ucEffects.burstSporePuff(sx, sy - 6, "#8af8f8"); root.bubble.show(name, role, "Hauling dew-berries across the glade.", sx, sy - 6); }
        },
        VillageHorse {
            id: snailDewdrop
            horseName: "Dewdrop-Shell"; horseRole: "Spore-Glade Moss-Snail"; spriteSource: Config.assetUrl("mycelin_snail.png")
            minX: 332; maxX: 468; minY: 432; maxY: 454; currentX: 426; currentY: 446; facingDirection: 1; moveSpeed: 8.2
            stallX: 414; stallY: 416; stallEntryX: 414; stallEntryY: 432
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { ucEffects.burstSporePuff(sx, sy - 6, "#8af8f8"); root.bubble.show(name, role, "Gliding calmly under the mossy cap shelter.", sx, sy - 6); }
        },
        VillageHorse {
            id: snailPebble
            horseName: "Pebble"; horseRole: "Garden Moss-Snail"; spriteSource: Config.assetUrl("mycelin_snail.png")
            minX: 1135; maxX: 1290; minY: 662; maxY: 684; currentX: 1184; currentY: 672; facingDirection: 1; moveSpeed: 8.5
            stallX: 1190; stallY: 646; stallEntryX: 1190; stallEntryY: 662
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Creeping along the mossy stones.", sx, sy - 6); }
        },
        VillageHorse {
            id: snailLichen
            horseName: "Lichen"; horseRole: "Berry-Glade Moss-Snail"; spriteSource: Config.assetUrl("mycelin_snail.png")
            minX: 1135; maxX: 1290; minY: 662; maxY: 684; currentX: 1246; currentY: 676; facingDirection: 2; moveSpeed: 8.0
            stallX: 1226; stallY: 646; stallEntryX: 1226; stallEntryY: 662
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { ucEffects.burstSporePuff(sx, sy - 6, "#9af4c4"); root.bubble.show(name, role, "Nibbling damp ferns beside the berry glade.", sx, sy - 6); }
        },
        VillageHorse {
            id: poogieBacon; horseName: "Bacon-Puff"; horseRole: "Striped Hearth-Piglet"; spriteSource: Config.assetUrl("felyne_poogie.png")
            minX: 896; maxX: 1052; minY: 518; maxY: 556; currentX: 928; currentY: 534; facingDirection: 1; moveSpeed: 16.0
            stallX: 934; stallY: 502; stallEntryX: 934; stallEntryY: 518
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { ucEffects.emitLuteNotes(sx, sy - 8, 2); root.bubble.show(name, role, "Trotting by the piglet lean-to in striped pajamas.", sx, sy - 6); }
        },
        VillageHorse {
            id: poogieTruffle; horseName: "Truffle-Pop"; horseRole: "Plaza Hearth-Piglet"; spriteSource: Config.assetUrl("felyne_poogie.png")
            minX: 896; maxX: 1052; minY: 518; maxY: 556; currentX: 964; currentY: 544; facingDirection: 2; moveSpeed: 15.0
            stallX: 962; stallY: 502; stallEntryX: 962; stallEntryY: 518
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Waiting near the kettle for dropped crumbs.", sx, sy - 6); }
        },
        VillageHorse {
            id: poogieSnuffle; horseName: "Snuffle-Bun"; horseRole: "Meadow Hearth-Piglet"; spriteSource: Config.assetUrl("felyne_poogie.png")
            minX: 896; maxX: 1052; minY: 518; maxY: 556; currentX: 1002; currentY: 530; facingDirection: 1; moveSpeed: 15.5
            stallX: 990; stallY: 502; stallEntryX: 990; stallEntryY: 518
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { ucEffects.emitLuteNotes(sx, sy - 8, 2); root.bubble.show(name, role, "Rooting around in the warm golden straw.", sx, sy - 6); }
        },
        VillageHorse {
            id: poogieMaple; horseName: "Maple-Oink"; horseRole: "Cozy Hearth-Piglet"; spriteSource: Config.assetUrl("felyne_poogie.png")
            minX: 896; maxX: 1052; minY: 518; maxY: 556; currentX: 1034; currentY: 548; facingDirection: 2; moveSpeed: 14.8
            stallX: 1018; stallY: 502; stallEntryX: 1018; stallEntryY: 518
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Snuggling dry under the cedar roof when it drizzles.", sx, sy - 6); }
        },
        VillageHorse {
            id: boarBristle; horseName: "Bristle"; horseRole: "Scruffy Pack-Boar"; spriteSource: Config.assetUrl("goblin_boar.png")
            minX: 496; maxX: 610; minY: 706; maxY: 752; currentX: 520; currentY: 724; facingDirection: 2; moveSpeed: 14.5
            stallX: 522; stallY: 690; stallEntryX: 522; stallEntryY: 706
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Saddlebags packed with copper rivets.", sx, sy - 6); }
        },
        VillageHorse {
            id: boarSnout
            horseName: "Snout"; horseRole: "Bazaar Pack-Boar"; spriteSource: Config.assetUrl("goblin_boar.png")
            minX: 496; maxX: 610; minY: 706; maxY: 752; currentX: 556; currentY: 738; facingDirection: 1; moveSpeed: 13.5
            stallX: 550; stallY: 690; stallEntryX: 550; stallEntryY: 706
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Standing guard over a crate of brass buttons.", sx, sy - 6); }
        },
        VillageHorse {
            id: boarNugget
            horseName: "Tusk-Nugget"; horseRole: "Forge Pack-Boar"; spriteSource: Config.assetUrl("goblin_boar.png")
            minX: 496; maxX: 610; minY: 706; maxY: 752; currentX: 590; currentY: 718; facingDirection: 1; moveSpeed: 14.0
            stallX: 578; stallY: 690; stallEntryX: 578; stallEntryY: 706
            stabled: root.isRaining || root.isSnowing || root.currentHour >= 19 || root.currentHour < 6
            simRunning: root.simRunning
            onHorseClicked: function(name, role, sx, sy) { root.bubble.show(name, role, "Chomping acorns beneath the iron-braced lean-to.", sx, sy - 6); }
        },
        GenericFauna {
            faunaName: "Hoot-Mail"; faunaRole: "Plump Delivery Owlet"; spriteAsset: "felyne_owlet.png"
            minX: 770; maxX: 1260; minY: 240; maxY: 360; currentX: 980; currentY: 278
            moveSpeed: 30.0; bobAmp: 2.0; shelterOnRain: true
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining
            clickLines: ["Carrying mail between the neighboring villages.", "Huffs proudly with a tiny wax-sealed letter."]
            onFaunaClicked: function(name, role, line, sx, sy) { root.bubble.show(name, role, line, sx, sy - 6); }
        },
        GenericFauna {
            faunaName: "Glint"; faunaRole: "Glitter-Winged Cave-Bat"; spriteAsset: "goblin_bat.png"
            minX: 140; maxX: 500; minY: 540; maxY: 740; currentX: 312; currentY: 618
            moveSpeed: 28.0; bobAmp: 2.0; shelterOnRain: false
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining
            clickLines: ["Swooping over the burrow with a shiny button.", "*Squeak!* Dodges forge sparks on quick wings."]
            onFaunaClicked: function(name, role, line, sx, sy) { ucEffects.burstForgeSparks(sx, sy - 4, 6); root.bubble.show(name, role, line, sx, sy - 6); }
        },
        GenericFauna {
            id: cloverHop
            faunaName: "Clover-Hop"; faunaRole: "Canopy Meadow Bunny"; spriteAsset: "animal_bunny.png"
            minX: 320; maxX: 470; minY: 340; maxY: 415; currentX: 392; currentY: 378
            moveSpeed: 22.0; shelterOnRain: true
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining
            clickLines: ["Nibbles a tender glow-cap stem.", "Thumps one hind foot and hops behind the moss."]
            onFaunaClicked: function(name, role, line, sx, sy) { ucEffects.burstSporePuff(sx, sy - 6, "#b8f4d4"); root.bubble.show(name, role, line, sx, sy - 6); }
        },
        GenericFauna {
            faunaName: "Bramble-Owl"; faunaRole: "Canopy Lantern-Owl"; spriteAsset: "animal_owl.png"
            minX: 1040; maxX: 1240; minY: 625; maxY: 720; currentX: 1138; currentY: 672
            moveSpeed: 24.0; bobAmp: 2.0; activeStartHour: 18; activeEndHour: 7; shelterOnRain: true
            simRunning: root.simRunning; ecoActive: root.ecoActive; currentHour: root.currentHour; isRaining: root.isRaining
            clickLines: ["Blinks amber eyes at the berry greenhouse lamps.", "Glides silently above the lily-pad creek."]
            onFaunaClicked: function(name, role, line, sx, sy) { root.bubble.show(name, role, line, sx, sy - 6); }
        },
        VillageNightCritter {
            critterName: "Lumina"; critterRole: "Bioluminescent Moth"; spriteAsset: "mycelin_moth.png"
            frameW: 16; frameH: 16; glowColor: "#5568ffe8"; moveSpeed: 24
            startHour: 20; endHour: 6; simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining
            waypoints: [{ x: 476, y: 342 }, { x: 340, y: 356 }, { x: 520, y: 440 }, { x: 768, y: 458 }]
            clickLines: [
                "Circling the fairy ring in the dark.",
                "Sipping nectar from the night-blooming spores."
            ]
            onCritterClicked: function(name, role, line, sx, sy) {
                ucEffects.burstSporePuff(sx, sy - 4, "#86f4f8");
                root.bubble.show(name, role, line, sx, sy);
            }
        },
        VillageNightCritter {
            critterName: "Pip"; critterRole: "Canopy Bat"; spriteAsset: "goblin_bat.png"
            frameW: 16; frameH: 20; moveSpeed: 32
            startHour: 20; endHour: 6; simRunning: root.simRunning; currentHour: root.currentHour; isRaining: root.isRaining
            waypoints: [{ x: 633, y: 760 }, { x: 840, y: 680 }, { x: 1070, y: 622 }, { x: 960, y: 520 }]
            clickLines: [
                "Gliding over the creek above the lily pads.",
                "Flitting past the mine lantern toward the dock."
            ]
            onCritterClicked: function(name, role, line, sx, sy) {
                root.bubble.show(name, role, line, sx, sy);
            }
        },
        VillageSkiff {
            id: leafSkiff; spriteSource: Config.assetUrl("undercanopy_leaf_skiff.png")
            dockX: 1100; dockY: 606; currentX: 1100; currentY: 606; targetX: 1100; targetY: 606; moveSpeed: 21.0; simRunning: root.simRunning
            waypoints: [{ x: 1175, y: 582, fishMs: 0 }, { x: 1270, y: 564, fishMs: 4200 }, { x: 1395, y: 548, fishMs: 4200 }, { x: 1245, y: 568, fishMs: 0 }, { x: 1100, y: 606, fishMs: 0 }]
            onSkiffClicked: root.startLeafSkiffExcursion(false)
            onExcursionFinished: {
                if (root.activeBoatFolk) {
                    root.activeBoatFolk.inBoat = false; root.activeBoatFolk.busyWithEvent = false;
                    root.activeBoatFolk.setLocation(1070, 616, 0); root.activeBoatFolk.showEmote("heart", 2200);
                    root.activeBoatFolk = null;
                }
            }
        },

        // 5. Under-Canopy Ambient Effects & Unified Bioluminescent Lighting Overlay
        UnderCanopyEffects {
            id: ucEffects
            z: 15
            simRunning: root.simRunning
            isNight: root.isNight
            isRaining: root.isRaining
            isSnowing: root.isSnowing
            pcCpu: root.pcCpu
        },
        UnderCanopyLightingOverlay {
            id: ucLighting
            z: 1230
            simRunning: root.simRunning
            showRoofs: root.showRoofs
            isCloudy: root.isCloudy
            isSnowing: root.isSnowing
            currentHour: root.currentHour
            currentMinute: root.currentMinute
            readonly property var watchFolk: root.getVillagerItem("nibble")
            watchActive: !!(watchFolk && watchFolk.isLanternWatch && !watchFolk.isSleeping)
            watchX: watchFolk ? watchFolk.currentX : 768
            watchY: watchFolk ? watchFolk.currentY : 465
        }
    ]

    // ── Live PC Health Monitor (Cog, Sprocket & Clank react to real CPU / RAM / Temps!) ──
    property int pcCpu: 0
    property real pcRamUsedGb: 0.0
    property real pcRamTotalGb: 0.0
    property int pcRamPct: 0
    property int pcCpuTemp: -1
    property int pcGpuTemp: -1
    property int pcNvmeTemp: -1
    property real lastHotAlertMs: 0
    readonly property bool pcIsWarm: (pcCpu >= 58 || pcCpuTemp >= 70 || pcGpuTemp >= 72)
    readonly property bool pcIsHot: (pcCpu >= 84 || pcCpuTemp >= 80 || pcGpuTemp >= 80)

    function formatPcHealthLine() {
        var cpuStr = "CPU " + root.pcCpu + "%" + (root.pcCpuTemp >= 0 ? (" (" + root.pcCpuTemp + "°C)") : "");
        var ramStr = "RAM " + root.pcRamUsedGb.toFixed(1) + "/" + root.pcRamTotalGb.toFixed(1) + " GB (" + root.pcRamPct + "%)";
        var extra = (root.pcGpuTemp >= 0) ? (" · GPU " + root.pcGpuTemp + "°C") : ((root.pcNvmeTemp >= 0) ? (" · NVMe " + root.pcNvmeTemp + "°C") : "");
        return cpuStr + " · " + ramStr + extra;
    }

    function showPcHealthReadout(speaker, role, sx, sy) {
        if (!pcHealthProc.running) pcHealthProc.running = true;
        var mood = root.pcIsHot ? "Boiler's running hot. Clank, crank the waterwheel bellows."
            : (root.pcIsWarm ? "Gears are spinning briskly down here in the forge."
                : "Boiler's running cool and steady. No loose rivets in sight.");
        ucEffects.burstForgeSparks(sx, sy - 6, root.pcIsHot ? 18 : 10);
        root.bubble.show(speaker, role, root.formatPcHealthLine() + "\n" + mood, sx, sy);
    }

    Process {
        id: pcHealthProc
        command: ["python3", "/home/turtyl/Village/desktop_widget/pc_health.py"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var d = JSON.parse(text);
                    if (!d) return;
                    root.pcCpu = d.cpu !== undefined ? d.cpu : root.pcCpu;
                    root.pcRamUsedGb = d.ramUsedGb !== undefined ? d.ramUsedGb : root.pcRamUsedGb;
                    root.pcRamTotalGb = d.ramTotalGb !== undefined ? d.ramTotalGb : root.pcRamTotalGb;
                    root.pcRamPct = d.ramPct !== undefined ? d.ramPct : root.pcRamPct;
                    root.pcCpuTemp = d.cpuTemp !== undefined ? d.cpuTemp : -1;
                    root.pcGpuTemp = d.gpuTemp !== undefined ? d.gpuTemp : -1;
                    root.pcNvmeTemp = d.nvmeTemp !== undefined ? d.nvmeTemp : -1;

                    // Visual forge reaction when CPU/GPU load or temperatures rise!
                    if (root.pcIsHot) {
                        ucEffects.burstForgeSparks(445, 582, 16);
                        ucEffects.burstSporePuff(445, 574, "#ff8c42");
                        var nowMs = Date.now();
                        if (!bubble.active && (nowMs - root.lastHotAlertMs) > 90000) {
                            root.lastHotAlertMs = nowMs;
                            var cog = root.getVillagerItem("cog");
                            var cx = cog ? cog.currentX : 445;
                            var cy = cog ? cog.currentY : 582;
                            bubble.show("Cog", "Scrapwick Boiler Alert", "Boiler's running hot: CPU " + root.pcCpu + "%" + (root.pcCpuTemp >= 0 ? (" / " + root.pcCpuTemp + "°C") : "") + ". Pump the bellows.", cx, cy);
                        }
                    } else if (root.pcIsWarm) {
                        ucEffects.burstForgeSparks(445, 582, 9);
                    }
                } catch (e) {}
            }
        }
    }

    Timer {
        interval: 5000 // Lightweight 5s sampler — ONLY runs while Under-Canopy is active!
        running: root.simRunning
        repeat: true
        onTriggered: {
            if (!pcHealthProc.running) pcHealthProc.running = true;
        }
    }

    // ── Great Kettle Bell, Leaf-Skiff, Cross-Quarter Deliveries & Dusk Spore-Lantern Rounds ──
    function ringKettleBell(showBubble) {
        var seats = [{ x: 718, y: 465, dir: 2 }, { x: 818, y: 465, dir: 1 }, { x: 768, y: 404, dir: 0 }, { x: 768, y: 526, dir: 3 }, { x: 616, y: 382, dir: 2 }, { x: 912, y: 368, dir: 1 }];
        var invited = 0;
        for (var i = 0; i < ucRepeater.count && invited < seats.length; i++) {
            var uv = ucRepeater.itemAt(i);
            if (uv && !uv.isSleeping && !uv.isAway && !uv.inDialogue && !uv.isMoving && !uv.busyWithEvent && uv.carriedItemIndex < 0) {
                var sp = seats[invited++];
                uv.targetFacingDir = sp.dir; uv.showEmote("note", 1800);
                uv.navigateTo(UnderCanopyData.getPath({ x: uv.currentX, y: uv.currentY }, sp));
            }
        }
        if (typeof ucEffects !== "undefined" && ucEffects) {
            if (typeof ucEffects.stokeKettleFire === "function") ucEffects.stokeKettleFire();
            if (typeof ucEffects.dropScraps === "function") ucEffects.dropScraps(952, 472);
            if (typeof ucEffects.triggerSporeRing === "function") ucEffects.triggerSporeRing(768, 458, "#8cf6f6");
        }
        if (showBubble) root.bubble.show("The Great Kettle", "Communal Hearth", "Dinner bell. Chanterelle broth, trout skewers, and root-fritters at the plaza.", 768, 440);
    }

    function startLeafSkiffExcursion(showBubble) {
        if (leafSkiff.onExcursion) return;
        var pool = ["barley", "twig", "miso", "puffkin", "nyx"];
        for (var i = 0; i < pool.length; i++) {
            var cand = root.getVillagerItem(pool[i]);
            if (cand && !cand.isSleeping && !cand.isAway && !cand.inDialogue && !cand.busyWithEvent && cand.carriedItemIndex < 0) {
                root.activeBoatFolk = cand; cand.busyWithEvent = true; cand.inBoat = true; break;
            }
        }
        leafSkiff.startExcursion();
    }

    property var activeDeliveries: []

    function dispatchCanopyDelivery() {
        if (root.hasActiveFire || root.activeDeliveries.length >= 2 || root.currentHour < 7 || root.currentHour >= 21) return;
        var routes = [
            { who: "pipmew",   item: 3, dest: { x: 768, y: 404, dir: 0 } },
            { who: "bento",    item: 5, dest: { x: 768, y: 404, dir: 0 } },
            { who: "skillet",  item: 0, dest: { x: 768, y: 522, dir: 3 } },
            { who: "cog",      item: 4, dest: { x: 686, y: 562, dir: 0 } },
            { who: "puffkin",  item: 1, dest: { x: 592, y: 388, dir: 3 } },
            { who: "barley",   item: 5, dest: { x: 928, y: 368, dir: 3 } },
            { who: "pippin",   item: 2, dest: { x: 572, y: 432, dir: 0 } },
            { who: "sprocket", item: 4, dest: { x: 916, y: 446, dir: 0 } }
        ];
        var startIdx = Math.floor(Math.random() * routes.length);
        for (var k = 0; k < routes.length; k++) {
            var pick = routes[(startIdx + k) % routes.length];
            var uv = root.getVillagerItem(pick.who);
            if (!uv || uv.isSleeping || uv.isAway || uv.inDialogue || uv.busyWithEvent || uv.inBoat || uv.carriedItemIndex >= 0) continue;
            if (Math.hypot(uv.currentX - pick.dest.x, uv.currentY - pick.dest.y) < 55) continue;
            uv.carriedItemIndex = pick.item; uv.busyWithEvent = true; uv.showEmote("spark", 1800);
            uv.targetFacingDir = pick.dest.dir;
            uv.navigateTo(UnderCanopyData.getPath({ x: uv.currentX, y: uv.currentY }, pick.dest));
            var nxt = root.activeDeliveries.slice();
            nxt.push({ folk: uv, dest: pick.dest, startMs: Date.now() });
            root.activeDeliveries = nxt;
            canopyDeliveryCheckTimer.start();
            return;
        }
    }

    Timer { interval: 1400; running: root.simRunning && root.currentHour >= 7 && root.currentHour < 21; repeat: false; onTriggered: { root.dispatchCanopyDelivery(); root.dispatchCanopyDelivery(); } }
    Timer { interval: 9800; running: root.simRunning && root.currentHour >= 7 && root.currentHour < 21; repeat: true; onTriggered: root.dispatchCanopyDelivery() }
    Timer {
        id: canopyDeliveryCheckTimer; interval: 1100; repeat: true; running: false
        onTriggered: {
            if (root.activeDeliveries.length === 0) { stop(); return; }
            var keep = [];
            for (var i = 0; i < root.activeDeliveries.length; i++) {
                var d = root.activeDeliveries[i]; var uv = d.folk;
                if (!uv || (!uv.isMoving && Math.hypot(uv.currentX - d.dest.x, uv.currentY - d.dest.y) < 38) || (Date.now() - d.startMs) > 28000) {
                    if (uv) { uv.carriedItemIndex = -1; uv.busyWithEvent = false; uv.showEmote("heart", 2000); }
                } else {
                    keep.push(d);
                }
            }
            root.activeDeliveries = keep;
            if (keep.length === 0) stop();
        }
    }

    Timer { interval: 28000; running: root.simRunning && root.currentHour >= 8 && root.currentHour < 19; repeat: true; onTriggered: if (!ucEffects.oreCartActive) ucEffects.triggerOreCartRun() }

    function startNibbleLanternRounds() {
        var nib = root.getVillagerItem("nibble");
        if (!nib || nib.isAway || root.nibbleLighting) return;
        root.nibbleLighting = true; root.nibbleLampIdx = 0;
        ucLighting.resetDuskLamps();
        nib.busyWithEvent = true; nib.showEmote("spark", 2000);
        var route = UnderCanopyData.LANTERN_ROUTE || [];
        if (route.length > 0) nib.navigateTo(UnderCanopyData.getPath({ x: nib.currentX, y: nib.currentY }, route[0]));
        nibbleLanternTimer.restart();
    }

    Timer {
        id: nibbleLanternTimer; interval: 2600; repeat: true; running: false
        onTriggered: {
            var nib = root.getVillagerItem("nibble");
            var route = UnderCanopyData.LANTERN_ROUTE || [];
            if (!nib || !root.nibbleLighting || route.length === 0) { ucLighting.lightAllLamps(); root.nibbleLighting = false; stop(); return; }
            if (!nib.isMoving) {
                ucLighting.lightNearestLamp(nib.currentX, nib.currentY, 160);
                ucEffects.burstSporePuff(nib.currentX, nib.currentY - 8, "#8af8f8");
                root.nibbleLampIdx += 1;
                if (root.nibbleLampIdx >= route.length) { ucLighting.lightAllLamps(); nib.busyWithEvent = false; root.nibbleLighting = false; stop(); }
                else nib.navigateTo(UnderCanopyData.getPath({ x: nib.currentX, y: nib.currentY }, route[root.nibbleLampIdx]));
            }
        }
    }

    Timer {
        interval: 18000; running: root.simRunning; repeat: true
        onTriggered: {
            var h = root.currentHour;
            if ((h === 12 || h === 19) && root.lastKettleBellHour !== h) { root.lastKettleBellHour = h; root.ringKettleBell(!root.bubble.active); }
            if ((h === 14 || h === 16) && root.lastSkiffHour !== h && !leafSkiff.onExcursion) { root.lastSkiffHour = h; root.startLeafSkiffExcursion(!root.bubble.active); }
            if ((h === 17 || h === 18) && root.lastLanternHour !== h && !root.nibbleLighting) { root.lastLanternHour = h; root.startNibbleLanternRounds(); }
            if (h >= 19 && ucLighting.progressiveDuskActive) ucLighting.lightAllLamps();
        }
    }
}
