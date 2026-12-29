import QtQuick
import "VillageConfig.js" as Config

// Signature Biome Plugin for Vilewick — Full Wave 1 + Wave 2 Living Evil Lair!
// Features:
//  - Luminous Summoning Sanctum (wax candles + scheduled rituals + 4 summons)
//  - PC-Load Reactive Mad Alchemy Tesla Coils & Grand Doom Cauldron
//  - Structured 15-Plant Plantation (click-to-toss beetle!) & Mossy Slime Corral (click-to-feed stampede!)
//  - Holding Cells (Sir Cedric's "Open Cell" gag, Cell #2 Slime, Cell #3 Max-Security Pie + Pie Heist!)
//  - Ossuary & Bone Crypt (Skeleton Collapse mishap, Mr. Bones, Biscuit the Skeletal Puppy!)
//  - Pet Mimic Chest, Dungeon Mice, Dangling Ceiling Spider, Interactive Lever/Boxing-Glove & Secret Shelf
//  - Animated Hearths/Brick Oven/Forge Sparks/Scullery Soap Bubbles + Room-Specific Ambient Particles
//  - Evil Laugh Practice, Overlord Daily Briefing, Dramatic Spotlight, Code Jiggle Escape,
//    Cape-Dye Mix-Up, Midnight Sleepwalker, Dynamic Evil Scheme Chalkboard & Overlord Salute!
Item {
    id: featureRoot
    property var scene: null
    anchors.fill: parent
    z: 20

    // Crisp pixel-art "zZ" sleep glyph (zero TTF / anti-aliasing slop).
    component PixelZzz: Item {
        id: zGlyph
        property color tint: "#b8e6ff"
        property color hiColor: "#eaf7ff"
        property color shadowColor: "#b00c1422"
        property bool large: false
        width: large ? 12 : 10
        height: large ? 9 : 8
        // Lowercase 'z' (4x4) bottom-left
        Item {
            x: 0; y: zGlyph.large ? 4 : 3; width: 4; height: 5
            Rectangle { x: 0; y: 1; width: 4; height: 1; color: zGlyph.shadowColor; antialiasing: false }
            Rectangle { x: 2; y: 2; width: 1; height: 1; color: zGlyph.shadowColor; antialiasing: false }
            Rectangle { x: 1; y: 3; width: 1; height: 1; color: zGlyph.shadowColor; antialiasing: false }
            Rectangle { x: 0; y: 4; width: 4; height: 1; color: zGlyph.shadowColor; antialiasing: false }
            Rectangle { x: 0; y: 0; width: 4; height: 1; color: zGlyph.hiColor; antialiasing: false }
            Rectangle { x: 2; y: 1; width: 1; height: 1; color: zGlyph.tint; antialiasing: false }
            Rectangle { x: 1; y: 2; width: 1; height: 1; color: zGlyph.tint; antialiasing: false }
            Rectangle { x: 0; y: 3; width: 4; height: 1; color: zGlyph.tint; antialiasing: false }
        }
        // Uppercase 'Z' (5x5) upper-right
        Item {
            x: zGlyph.large ? 6 : 5; y: 0; width: 5; height: 6
            Rectangle { x: 0; y: 1; width: 5; height: 1; color: zGlyph.shadowColor; antialiasing: false }
            Rectangle { x: 3; y: 2; width: 1; height: 1; color: zGlyph.shadowColor; antialiasing: false }
            Rectangle { x: 2; y: 3; width: 1; height: 1; color: zGlyph.shadowColor; antialiasing: false }
            Rectangle { x: 1; y: 4; width: 1; height: 1; color: zGlyph.shadowColor; antialiasing: false }
            Rectangle { x: 0; y: 5; width: 5; height: 1; color: zGlyph.shadowColor; antialiasing: false }
            Rectangle { x: 0; y: 0; width: 5; height: 1; color: zGlyph.hiColor; antialiasing: false }
            Rectangle { x: 3; y: 1; width: 1; height: 1; color: zGlyph.tint; antialiasing: false }
            Rectangle { x: 2; y: 2; width: 1; height: 1; color: zGlyph.tint; antialiasing: false }
            Rectangle { x: 1; y: 3; width: 1; height: 1; color: zGlyph.tint; antialiasing: false }
            Rectangle { x: 0; y: 4; width: 5; height: 1; color: zGlyph.tint; antialiasing: false }
        }
    }

    // Crisp pixel-art "0" digit (5x9) built from 1px segments for the Safety Board.
    component PixelZeroDigit: Item {
        id: zeroDigit
        property color fgColor: "#ff8e76"
        property color hiColor: "#ffc4b4"
        property color dimColor: "#331418"
        width: 5; height: 9
        // Unlit center cell backdrop
        Rectangle { x: 1; y: 1; width: 3; height: 7; color: zeroDigit.dimColor; antialiasing: false }
        // Corner-clipped 1px LED segments
        Rectangle { x: 1; y: 0; width: 3; height: 1; color: zeroDigit.hiColor; antialiasing: false }
        Rectangle { x: 1; y: 8; width: 3; height: 1; color: zeroDigit.fgColor; antialiasing: false }
        Rectangle { x: 0; y: 1; width: 1; height: 7; color: zeroDigit.fgColor; antialiasing: false }
        Rectangle { x: 4; y: 1; width: 1; height: 7; color: zeroDigit.fgColor; antialiasing: false }
        // Crisp 1px top-left edge glint & subtle stencil diagonal slash pixel
        Rectangle { x: 0; y: 1; width: 1; height: 2; color: zeroDigit.hiColor; antialiasing: false }
        Rectangle { x: 2; y: 4; width: 1; height: 1; color: zeroDigit.fgColor; opacity: 0.45; antialiasing: false }
    }

    readonly property bool simRunning: scene ? scene.simRunning : true
    readonly property var worldLayer: scene ? scene.worldLayer : featureRoot
    readonly property bool ecoActive: !!(featureRoot.scene && featureRoot.scene.ecoActive)
    readonly property int curHour: scene ? scene.currentHour : 12
    readonly property bool plantsSleepTime: (curHour >= 22 || curHour < 6)
    readonly property bool slimesSleepTime: (curHour >= 23 || curHour < 6)
    readonly property var slimeMossNests: [
        { x: 1170, y: 482 }, { x: 1372, y: 482 }, { x: 1272, y: 516 },
        { x: 1182, y: 540 }, { x: 1364, y: 540 }
    ]
    readonly property real pcLoad: scene && scene.pcLoad !== undefined ? scene.pcLoad : 0.2
    readonly property bool pcIsWarm: !!(scene && scene.pcIsWarm)
    readonly property bool pcIsHot: !!(scene && scene.pcIsHot)

    readonly property int daysSinceIncident: 0
    property bool incidentFlashing: false
    property string activeMishap: "" // "" | "plant" | "slime" | "spikes" | "cauldron" | "lab" | "skel_collapse"
    property int mishapTick: 0
    property int lastMishapKind: -1
    property int fireFrame: 0
    property int animTick: 0

    // Live Evil Scheme Chalkboard stats
    property int ritualsCompleted: 1
    property int slimesFedCount: 0
    property int beetlesTossed: 0
    property int salutesGiven: 0

    // Interactive Secrets & Toys state
    property bool leverPulled: false
    property int boxingGloveFrame: 0
    property bool secretShelfOpen: false
    property bool beetleActive: false
    property real beetleX: 168
    property real beetleY: 336
    property int salutePulseTick: 0
    property real saluteX: 760
    property real saluteY: 336

    // Ongoing Comedy Event States
    property bool pieHeistActive: false
    property bool cedricSteppedOut: false
    property bool codeJiggleActive: false
    property real escapedSlimeX: 1266
    property real escapedSlimeY: 576
    property bool spotlightOnMalkor: false
    property real spotlightX: 700
    property real spotlightY: 336
    property int lastLaughHour: -1
    property int lastBriefingHour: -1

    // Scheduled Summoning Ritual state (centered at 736, 120)
    property bool ritualActive: false
    property int ritualTick: 0
    property int summonedIdx: -1
    property int lastRitualHour: -1
    readonly property var summonCatalog: [
        { name: "Lord Quackmort",   role: "Summoned Demon-Duck",    line: "Quack of doom. Got any breadcrumbs?" },
        { name: "Cinder-Bean",      role: "Summoned Fire-Imp",      line: "Back from the pit. Kettle still on?" },
        { name: "Prickles the Hex", role: "Cursed Potted Cactus",   line: "Water me twice a week. Do not overdo it." },
        { name: "Cluck-Wraith",     role: "Spectral Fowl",          line: "Another successful summoning. Same time next Tuesday?" }
    ]

    // Fast fire & animation ticker (speeds up subtly when PC is under heavy load, throttled in Eco Mode)
    Timer {
        interval: featureRoot.ecoActive ? 280 : (featureRoot.pcIsHot ? 95 : (featureRoot.pcIsWarm ? 120 : 150))
        running: featureRoot.simRunning
        repeat: true
        onTriggered: {
            featureRoot.fireFrame = (featureRoot.fireFrame + 1) % 6;
            featureRoot.animTick = (featureRoot.animTick + 1) % 3600;
            // Track Overlord Malkor for Dramatic Spotlight when he pauses in Grand Hub or Sanctum!
            if (featureRoot.scene && (featureRoot.animTick % 6 === 0)) {
                var mk = featureRoot.scene.getVillagerItem("malkor");
                if (mk && !mk.isMoving && !mk.isSleeping && !mk.isAway) {
                    var inHub = (mk.currentX > 640 && mk.currentX < 880 && mk.currentY > 240 && mk.currentY < 432);
                    var inSanctum = (mk.currentX > 624 && mk.currentX < 848 && mk.currentY > 64 && mk.currentY < 176);
                    featureRoot.spotlightOnMalkor = inHub || inSanctum;
                    featureRoot.spotlightX = mk.currentX;
                    featureRoot.spotlightY = mk.currentY;
                } else {
                    featureRoot.spotlightOnMalkor = false;
                }
            }
        }
    }

    // Scheduled Lair Events (Summonings 12/18/22, Briefing 9/20, Laugh Practice 17, Midnight Sleepwalker 23-05)
    Timer {
        interval: 15000
        running: featureRoot.simRunning
        repeat: true
        onTriggered: {
            if (!featureRoot.scene || featureRoot.scene.hasActiveFire) return;
            var h = featureRoot.scene.currentHour;
            if ((h === 12 || h === 18 || h === 22) && h !== featureRoot.lastRitualHour && !featureRoot.ritualActive) {
                featureRoot.lastRitualHour = h;
                featureRoot.startSummoningRitual();
            } else if ((h === 9 || h === 20) && h !== featureRoot.lastBriefingHour) {
                featureRoot.lastBriefingHour = h;
                featureRoot.triggerOverlordBriefing();
            } else if (h === 17 && h !== featureRoot.lastLaughHour) {
                featureRoot.lastLaughHour = h;
                featureRoot.triggerEvilLaughPractice();
            } else if ((h >= 23 || h < 5) && Math.random() < 0.25) {
                featureRoot.triggerMidnightSleepwalker();
            }
        }
    }

    Timer {
        interval: 115000
        running: featureRoot.simRunning
        repeat: true
        onTriggered: {
            interval = 95000 + Math.floor(Math.random() * 45000);
            if (!featureRoot.ritualActive) featureRoot.startSummoningRitual();
        }
    }

    function showBubble(title, role, text, x, y) {
        if (scene && scene.hasActiveFire) return;
        if (scene && scene.bubble && scene.showBubbles) {
            scene.bubble.show(title, role, text, x, y);
        }
    }

    function flashIncidentZero(alertGribble) {
        incidentFlashing = true;
        incidentFlashResetTimer.restart();
        if (alertGribble && scene) {
            var grib = scene.getVillagerItem("gribble");
            if (grib && !grib.isSleeping && !grib.isAway) grib.showEmote("sweat", 3500);
        }
    }

    // Possessed Overlord Malkor "MWAHAHA!" Cape-Swirl Salute (Space / E)!
    function triggerOverlordSalute(vItem) {
        if (!scene || !vItem) return false;
        saluteX = vItem.currentX;
        saluteY = vItem.currentY;
        salutePulseTick = 12;
        salutesGiven += 1;
        saluteTimer.restart();
        var count = 0;
        if (scene.villagerRepeater) {
            for (var i = 0; i < scene.villagerRepeater.count; i++) {
                var m = scene.villagerRepeater.itemAt(i);
                if (!m || m === vItem || m.isSleeping || m.isAway) continue;
                if (Math.hypot(m.currentX - saluteX, m.currentY - saluteY) <= 250) {
                    if (typeof m.saluteOverlord === "function") m.saluteOverlord(saluteX, saluteY);
                    count += 1;
                }
            }
        }
        var lines = [
            "Mwahahaha. (" + count + " minions straighten up.)",
            "At ease, lot. Look busy. (" + count + " minions salute.)"
        ];
        showBubble("Overlord Malkor", "Dramatic Cape Swirl", lines[salutesGiven % lines.length], saluteX, saluteY - 12);
        return true;
    }

    Timer {
        id: saluteTimer
        interval: featureRoot.ecoActive ? 180 : 65
        repeat: true
        onTriggered: {
            if (featureRoot.salutePulseTick > 0) featureRoot.salutePulseTick -= 1;
            else stop();
        }
    }

    function startSummoningRitual() {
        if (!scene || ritualActive) return;
        ritualActive = true;
        ritualTick = 0;
        summonedIdx = -1;
        var spots = [
            { id: "malakor",  x: 736, y: 72,  dir: 0 },
            { id: "vesperis", x: 790, y: 120, dir: 1 },
            { id: "cinder",   x: 682, y: 120, dir: 2 },
            { id: "vexia",    x: 736, y: 168, dir: 3 }
        ];
        for (var i = 0; i < spots.length; i++) {
            var v = scene.getVillagerItem(spots[i].id);
            if (v && !v.isSleeping && !v.isAway && !v.isPossessed) {
                v.navigateTo(spots[i].x, spots[i].y, spots[i].dir);
            }
        }
        showBubble("Grand Summoning Ritual", "Summoning Sanctum", "Low chanting rolls down the stone hall. Someone lights the circle.", 736, 98);
        ritualAnimTimer.restart();
    }

    Timer {
        id: ritualAnimTimer
        interval: 240
        repeat: true
        onTriggered: {
            featureRoot.ritualTick += 1;
            if (featureRoot.ritualTick === 16) {
                var pick = Math.floor(Math.random() * featureRoot.summonCatalog.length);
                featureRoot.summonedIdx = pick;
                featureRoot.ritualsCompleted += 1;
                var info = featureRoot.summonCatalog[pick];
                featureRoot.showBubble(info.name, info.role, info.line, 736, 102);
            } else if (featureRoot.ritualTick >= 68) {
                featureRoot.ritualActive = false;
                featureRoot.summonedIdx = -1;
                stop();
            }
        }
    }

    // ------------------------------------------------------------------
    // EXTRA COMEDY DIRECTORS (Briefing, Evil Laugh, Pie Heist, Sir Cedric, Code Jiggle, Cape Dye, Sleepwalker)
    // ------------------------------------------------------------------
    function triggerOverlordBriefing() {
        if (!scene) return;
        var mk = scene.getVillagerItem("malkor");
        if (mk && !mk.isSleeping && !mk.isAway && !mk.isPossessed) mk.navigateTo(978, 144, 3);
        var crew = ["vorn", "gribble", "quill"];
        var pts = [{ x: 936, y: 110, d: 2 }, { x: 1018, y: 110, d: 1 }, { x: 978, y: 76, d: 0 }];
        for (var i = 0; i < crew.length; i++) {
            var m = scene.getVillagerItem(crew[i]);
            if (m && !m.isSleeping && !m.isAway && !m.isPossessed) m.navigateTo(pts[i].x, pts[i].y, pts[i].d);
        }
        var speeches = [
            "Briefing. Item one: acquire Widgetwick's left socks. Item two: scones at three.",
            "Remember, posture is half the glare. The other half is lighting."
        ];
        showBubble("Overlord Malkor", "Daily Evil Briefing", speeches[Math.floor(Math.random() * speeches.length)], 978, 106);
    }

    function triggerEvilLaughPractice() {
        if (!scene) return;
        var candidates = ["sable", "pips", "gribble", "stitch"];
        var lines = [
            "Mwahahaha. Needs to sit lower in the chest.",
            "Mwaha... cough. One more pass.",
            "Checking the eyebrow raise. Still a little polite."
        ];
        for (var i = 0; i < 2; i++) {
            var m = scene.getVillagerItem(candidates[i]);
            if (m && !m.isSleeping && !m.isAway && !m.isPossessed) {
                m.navigateTo(1174 - i * 24, 774, 2);
                m.showEmote("note", 3000);
            }
        }
        showBubble("Evil Laugh Practice", "Training Dojo Mirror", lines[Math.floor(Math.random() * lines.length)], 1196, 756);
    }

    function triggerPieHeist() {
        if (!scene || pieHeistActive) return;
        pieHeistActive = true;
        pieHeistTimer.restart();
        var lt = scene.getVillagerItem("latch");
        if (lt && !lt.isSleeping && !lt.isAway && !lt.isPossessed) {
            lt.navigateTo(1432, 146, 3);
            lt.showEmote("wave", 3500);
        }
        showBubble("The Great Pie Heist", "Holding Cell #3", "A mouse just bolted past Cell #3 toward the pie. Latch, head it off.", 1438, 118);
    }

    Timer { id: pieHeistTimer; interval: 9000; repeat: false; onTriggered: featureRoot.pieHeistActive = false }

    function triggerCedricOpenCellGag() {
        if (cedricSteppedOut) return;
        cedricSteppedOut = true;
        showBubble("Sir Cedric the Polite", "Holding Cell #1", "Oh, the latch is open. Terrible draft out here. Better close it again.", 1286, 112);
        cedricReturnTimer.restart();
    }

    Timer { id: cedricReturnTimer; interval: 5200; repeat: false; onTriggered: featureRoot.cedricSteppedOut = false }

    function triggerCodeJiggle() {
        if (!scene || codeJiggleActive) return;
        codeJiggleActive = true;
        escapedSlimeX = 1266;
        escapedSlimeY = 584;
        var ooz = scene.getVillagerItem("oozbert");
        if (ooz && !ooz.isSleeping && !ooz.isAway && !ooz.isPossessed) {
            ooz.navigateTo(1264, 656, 1);
            ooz.showEmote("sweat", 4000);
        }
        showBubble("Code Jiggle", "Slime Escape Drill", "A stray slime slipped under the South Gate. Oozbert, grab the bucket.", 1266, 616);
        codeJiggleTimer.restart();
    }

    Timer {
        id: codeJiggleTimer
        interval: 160
        repeat: true
        property int steps: 0
        onTriggered: {
            steps += 1;
            if (steps < 24) {
                featureRoot.escapedSlimeY = Math.min(654, featureRoot.escapedSlimeY + 3.2);
                featureRoot.escapedSlimeX -= 2.4;
            } else if (steps < 48) {
                featureRoot.escapedSlimeX += 2.4;
                featureRoot.escapedSlimeY = Math.max(560, featureRoot.escapedSlimeY - 3.6);
            } else {
                steps = 0;
                featureRoot.codeJiggleActive = false;
                stop();
            }
        }
    }

    function triggerCapeDyeMixup() {
        if (!scene) return;
        var victimIds = ["gribble", "quill", "fizz", "bramble"];
        var vid = victimIds[Math.floor(Math.random() * victimIds.length)];
        var v = scene.getVillagerItem(vid);
        if (!v || v.isSleeping || v.isAway || v.isPossessed) return;
        v.neonDyeActive = true;
        v.showEmote("dizzy", 3500);
        var st = scene.getVillagerItem("stitch");
        if (st && !st.isSleeping && !st.isAway && !st.isPossessed) {
            st.navigateTo(v.currentX, v.currentY, 0);
        }
        showBubble(v.villagerData.name, "Cape-Dye Mix-Up", "Fell straight into the pink dye vat. Stitch, fetch the brush.", v.currentX, v.currentY - 10);
        dyeVictimId = vid;
        capeDyeResetTimer.restart();
    }

    property string dyeVictimId: ""
    Timer {
        id: capeDyeResetTimer
        interval: 18000
        repeat: false
        onTriggered: {
            if (featureRoot.scene && featureRoot.dyeVictimId.length > 0) {
                var v = featureRoot.scene.getVillagerItem(featureRoot.dyeVictimId);
                if (v) v.neonDyeActive = false;
            }
            featureRoot.dyeVictimId = "";
        }
    }

    function triggerMidnightSleepwalker() {
        if (!scene) return;
        var pick = (Math.random() < 0.5) ? "gloop" : "crump";
        var v = scene.getVillagerItem(pick);
        if (!v || !v.isSleeping || v.isSleepwalking || v.isPossessed) return;
        v.isSleepwalking = true;
        v.navigateTo(514, 496, 3); // Slowly drifts toward the Dungeon Kitchen pastry table!
    }

    // Periodic Ambient Comedy Director (Pie Heist / Cedric / Code Jiggle / Cape Dye — tasteful ~95-145s!)
    Timer {
        interval: 105000
        running: featureRoot.simRunning
        repeat: true
        onTriggered: {
            interval = 95000 + Math.floor(Math.random() * 50000);
            var r = Math.floor(Math.random() * 4);
            if (r === 0) featureRoot.triggerPieHeist();
            else if (r === 1) featureRoot.triggerCedricOpenCellGag();
            else if (r === 2) featureRoot.triggerCodeJiggle();
            else featureRoot.triggerCapeDyeMixup();
        }
    }

    // ------------------------------------------------------------------
    // SPECS: 15 PLANTS, 14 SLIMES, 8 BRAZIERS, 8 TORCHES, 6 CANDLES, 6 FIREPLACES, 3 BATS
    // ------------------------------------------------------------------
    readonly property var plantSpecs: [
        { x: 76,  y: 264, variant: "flytrap", phase: 0, heroPlant: false, name: "Snapper" },
        { x: 111, y: 264, variant: "snapmaw", phase: 2, heroPlant: false, name: "Violetooth" },
        { x: 146, y: 264, variant: "flytrap", phase: 4, heroPlant: false, name: "Nibbles" },
        { x: 181, y: 264, variant: "snapmaw", phase: 1, heroPlant: false, name: "Cruncher" },
        { x: 216, y: 264, variant: "flytrap", phase: 5, heroPlant: false, name: "Sprout" },
        { x: 78,  y: 312, variant: "snapmaw", phase: 3, heroPlant: false, name: "Bitey" },
        { x: 113, y: 312, variant: "flytrap", phase: 6, heroPlant: false, name: "Jawbone" },
        { x: 148, y: 312, variant: "snapmaw", phase: 0, heroPlant: false, name: "Lady Maw" },
        { x: 183, y: 312, variant: "flytrap", phase: 2, heroPlant: false, name: "Munchkin" },
        { x: 218, y: 312, variant: "flytrap", phase: 1, heroPlant: true,  name: "Chompers" },
        { x: 76,  y: 360, variant: "flytrap", phase: 5, heroPlant: false, name: "Gulp" },
        { x: 111, y: 360, variant: "snapmaw", phase: 1, heroPlant: false, name: "Fang" },
        { x: 146, y: 360, variant: "flytrap", phase: 3, heroPlant: false, name: "Venus" },
        { x: 181, y: 360, variant: "snapmaw", phase: 4, heroPlant: false, name: "Snappy" },
        { x: 216, y: 360, variant: "flytrap", phase: 2, heroPlant: false, name: "Audrey" }
    ]

    readonly property var slimeSpecs: [
        { sprite: "vile_slime_lime.png",   name: "Bloop",    x: 1162, y: 478, phase: 0 },
        { sprite: "vile_slime_purple.png", name: "Plump",    x: 1206, y: 496, phase: 2 },
        { sprite: "vile_slime_cyan.png",   name: "Squish",   x: 1252, y: 480, phase: 4 },
        { sprite: "vile_slime_amber.png",  name: "Sizzle",   x: 1304, y: 494, phase: 6 },
        { sprite: "vile_slime_lime.png",   name: "Wobble",   x: 1368, y: 482, phase: 1 },
        { sprite: "vile_slime_purple.png", name: "Gummy",    x: 1166, y: 522, phase: 3 },
        { sprite: "vile_slime_cyan.png",   name: "Drizzle",  x: 1218, y: 544, phase: 5 },
        { sprite: "vile_slime_amber.png",  name: "Pudding",  x: 1282, y: 528, phase: 7 },
        { sprite: "vile_slime_lime.png",   name: "Jello",    x: 1344, y: 520, phase: 2 },
        { sprite: "vile_slime_purple.png", name: "Mochi",    x: 1392, y: 506, phase: 4 },
        { sprite: "vile_slime_cyan.png",   name: "Glop",     x: 1180, y: 550, phase: 6 },
        { sprite: "vile_slime_amber.png",  name: "Nugget",   x: 1248, y: 552, phase: 0 },
        { sprite: "vile_slime_lime.png",   name: "Squirt",   x: 1318, y: 548, phase: 3 },
        { sprite: "vile_slime_purple.png", name: "Bouncy",   x: 1384, y: 546, phase: 5 }
    ]

    // Click-to-Feed Slime Stampede signal (sets target trough for all 14 slimes!)
    property real stampedeX: -1
    property real stampedeY: -1
    property int stampedeNonce: 0
    function feedSlimeTrough(tx, ty) {
        stampedeX = tx;
        stampedeY = ty + 20;
        stampedeNonce += 1;
        slimesFedCount += 1;
        stampedeClearTimer.restart();
        showBubble("Slime Feeding Trough", "Slime Stampede", "Moss pellets hit the trough. All fourteen slimes make a break for it.", tx, ty - 4);
    }
    Timer { id: stampedeClearTimer; interval: 8000; repeat: false; onTriggered: { featureRoot.stampedeX = -1; featureRoot.stampedeY = -1; } }

    // Click-to-Toss Beetle in Plantation!
    property int beetleSnapNonce: 0
    function tossPlantBeetle(bx, by) {
        beetleX = bx;
        beetleY = by;
        beetleActive = true;
        beetlesTossed += 1;
        beetleSnapNonce += 1;
        beetleHideTimer.restart();
        showBubble("Cave-Beetle Snack", "Carnivorous Plantation", "The nearest plants snap awake and lunge for the beetle.", bx, by - 10);
    }
    Timer { id: beetleHideTimer; interval: 1100; repeat: false; onTriggered: featureRoot.beetleActive = false }

    readonly property var brazierSpecs: [
        { x: 716, y: 266, off: 0 }, { x: 804, y: 266, off: 2 },
        { x: 696, y: 422, off: 4 }, { x: 824, y: 422, off: 5 },
        { x: 728, y: 492, off: 2 }, { x: 776, y: 492, off: 4 },
        { x: 728, y: 624, off: 1 }, { x: 776, y: 624, off: 3 }
    ]

    readonly property var wallTorchSpecs: [
        { x: 84,   y: 56,  off: 0 }, { x: 168,  y: 56,  off: 2 },
        { x: 700,  y: 56,  off: 4 }, { x: 772,  y: 56,  off: 1 },
        { x: 944,  y: 56,  off: 3 }, { x: 1296, y: 56,  off: 5 },
        { x: 168,  y: 232, off: 2 }, { x: 1284, y: 424, off: 0 }
    ]

    readonly property var ritualCandleSpecs: [
        { x: 736, y: 74,  off: 0 }, { x: 786, y: 96,  off: 1 }, { x: 786, y: 144, off: 2 },
        { x: 736, y: 166, off: 3 }, { x: 686, y: 144, off: 4 }, { x: 686, y: 96,  off: 5 }
    ]

    // Live Animated Hearth Flame Centers (All 5 Fireplaces + Brick Oven + Stew Stove + Forge Coals!)
    readonly property var liveHearthFlames: [
        { x: 182,  y: 718, r: 8,  kind: "fire" },  // Dorm A Fireplace
        { x: 390,  y: 718, r: 8,  kind: "fire" },  // Dorm B Fireplace
        { x: 656,  y: 718, r: 8,  kind: "fire" },  // Canteen Fireplace
        { x: 1424, y: 718, r: 8,  kind: "fire" },  // Dorm C Fireplace
        { x: 1210, y: 242, r: 8,  kind: "fire" },  // Trap Workshop Fireplace
        { x: 472,  y: 412, r: 10, kind: "oven" },  // Kitchen Brick Baking Oven
        { x: 514,  y: 422, r: 7,  kind: "fire" },  // Kitchen Stew Stove
        { x: 944,  y: 244, r: 9,  kind: "forge" }  // Dungeon Smithy Forge
    ]

    readonly property var batSpecs: [
        { cx: 168,  cy: 340, rx: 92,  ry: 40, speed: 0.022, phase: 0.0 },
        { cx: 760,  cy: 336, rx: 102, ry: 42, speed: 0.018, phase: 2.1 },
        { cx: 1284, cy: 512, rx: 104, ry: 38, speed: 0.025, phase: 4.2 }
    ]

    Timer { id: incidentFlashResetTimer; interval: 6500; onTriggered: featureRoot.incidentFlashing = false }

    // ------------------------------------------------------------------
    // OCCASIONAL MISHAP DIRECTOR (Every ~80-130s, 6 Slapstick Mishaps incl. Skeleton Collapse!)
    // ------------------------------------------------------------------
    Timer {
        id: occasionalMishapTimer
        interval: 86000
        running: featureRoot.simRunning
        repeat: true
        onTriggered: {
            interval = 80000 + Math.floor(Math.random() * 50000);
            if (featureRoot.activeMishap !== "" || !featureRoot.scene) return;
            var pick = Math.floor(Math.random() * 6);
            if (pick === featureRoot.lastMishapKind) pick = (pick + 1) % 6;
            featureRoot.lastMishapKind = pick;
            if (pick === 0) featureRoot.triggerPlantMishap(false);
            else if (pick === 1) featureRoot.triggerSlimeMishap(false);
            else if (pick === 2) featureRoot.triggerSpikeMishap(false);
            else if (pick === 3) featureRoot.triggerCauldronMishap(false);
            else if (pick === 4) featureRoot.triggerLabMishap(false);
            else featureRoot.triggerSkeletonCollapseMishap(false);
        }
    }

    function triggerPlantMishap(forceBubble) {
        if (!scene || activeMishap !== "") return;
        var bramble = scene.getVillagerItem("bramble");
        if (!bramble || bramble.isSleeping || bramble.isAway || bramble.isPossessed) {
            if (forceBubble) showBubble("Chompers", "Carnivorous Plant", "Snap. Bramble is off-duty right now.", 236, 320);
            return;
        }
        activeMishap = "plant"; mishapTick = 0;
        bramble.busyWithEvent = true; bramble.visible = false; bramble.setLocation(274, 332, 1);
        flashIncidentZero(true);
        showBubble("Bramble", "Plant Mishap", "Chompers, let go of the hood.", 236, 314);
        mishapAnimTimer.restart();
    }

    function triggerSlimeMishap(forceBubble) {
        if (!scene || activeMishap !== "") return;
        var ooz = scene.getVillagerItem("oozbert");
        if (!ooz || ooz.isSleeping || ooz.isAway || ooz.isPossessed) {
            if (forceBubble) showBubble("Big Jiggle", "Mega-Slime", "Wobbles quietly. Oozbert is away.", megaSlimeItem.x + 16, megaSlimeItem.y);
            return;
        }
        activeMishap = "slime"; mishapTick = 0;
        ooz.busyWithEvent = true; ooz.visible = false; ooz.setLocation(megaSlimeItem.x + 16, megaSlimeItem.y + 18, 0);
        flashIncidentZero(true);
        showBubble("Oozbert", "Slime Mishap", "Big Jiggle, not again.", megaSlimeItem.x + 16, megaSlimeItem.y - 4);
        mishapAnimTimer.restart();
    }

    function triggerSpikeMishap(forceBubble) {
        if (!scene || activeMishap !== "") return;
        var clank = scene.getVillagerItem("clank");
        activeMishap = "spikes"; mishapTick = 0;
        flashIncidentZero(false);
        if (clank && !clank.isSleeping && !clank.isAway && !clank.isPossessed) {
            clank.setLocation(1130, 336, 3); clank.showEmote("dizzy", 2800);
            showBubble("Clank", "Trap Test", "Spring tension confirmed.", 1130, 294);
        } else if (forceBubble) {
            showBubble("Spike-Trap Pad", "Lair Hazard", "Steel spikes tested and reset.", 1130, 294);
        }
        mishapAnimTimer.restart();
    }

    function triggerCauldronMishap(forceBubble) {
        if (!scene || activeMishap !== "") return;
        var vex = scene.getVillagerItem("vexia");
        activeMishap = "cauldron"; mishapTick = 0;
        flashIncidentZero(false);
        if (vex && !vex.isSleeping && !vex.isAway && !vex.isPossessed) {
            vex.setLocation(760, 404, 3); vex.showEmote("dizzy", 2800);
            showBubble("Vexia", "Brew Backfire", "One newt spleen too many.", 760, 322);
        } else if (forceBubble) {
            showBubble("Grand Doom Cauldron", "Evil Brew", "A thick cloud of mint-sulfur rolls over the rim.", 760, 322);
        }
        mishapAnimTimer.restart();
    }

    function triggerLabMishap(forceBubble) {
        if (!scene || activeMishap !== "") return;
        var zapp = scene.getVillagerItem("zapp");
        activeMishap = "lab"; mishapTick = 0;
        flashIncidentZero(false);
        var cpuNote = scene ? (" [CPU " + scene.pcCpu + "% · RAM " + scene.pcRamPct + "%]") : "";
        if (zapp && !zapp.isSleeping && !zapp.isAway && !zapp.isPossessed) {
            zapp.setLocation(128, 118, 3); zapp.showEmote("dizzy", 2800);
            showBubble("Zapp", "Lab Overload", "My hood is standing straight up." + cpuNote, 128, 102);
        } else if (forceBubble) {
            showBubble("Arcane Tesla Coil", "Mad Lab Telemetry", "High-voltage arcs jumping between the coils." + cpuNote, 128, 102);
        }
        mishapAnimTimer.restart();
    }

    function triggerSkeletonCollapseMishap(forceBubble) {
        if (!scene || activeMishap !== "") return;
        var rat = scene.getVillagerItem("rattles");
        if (!rat || rat.isAway || rat.isPossessed) {
            if (forceBubble) showBubble("Ossuary Bones", "Bone Crypt", "Rattles is out on an errand.", 964, 504);
            return;
        }
        activeMishap = "skel_collapse"; mishapTick = 0;
        rat.busyWithEvent = true; rat.visible = false; rat.setLocation(954, 512, 0);
        flashIncidentZero(true);
        showBubble("Rattles", "Skeleton Mishap", "Tripped over my own tibia. Give me a second.", 958, 498);
        mishapAnimTimer.restart();
    }

    Timer {
        id: mishapAnimTimer
        interval: 185
        repeat: true
        onTriggered: {
            featureRoot.mishapTick += 1;
            var limit = (featureRoot.activeMishap === "plant" || featureRoot.activeMishap === "slime" || featureRoot.activeMishap === "skel_collapse") ? 24 : 16;
            if (featureRoot.mishapTick >= limit) {
                var kind = featureRoot.activeMishap;
                featureRoot.activeMishap = "";
                featureRoot.mishapTick = 0;
                stop();
                if (kind === "plant" && featureRoot.scene) {
                    var br = featureRoot.scene.getVillagerItem("bramble");
                    if (br) { br.visible = true; br.busyWithEvent = false; br.setLocation(274, 332, 1); br.showEmote("dizzy", 2800); }
                    featureRoot.showBubble("Bramble", "Head Plant Botanist", "Third time this week, Chompers.", 274, 322);
                } else if (kind === "slime" && featureRoot.scene) {
                    var ooz = featureRoot.scene.getVillagerItem("oozbert");
                    if (ooz) {
                        ooz.visible = true; ooz.busyWithEvent = false;
                        ooz.setLocation(Math.min(1400, megaSlimeItem.x + 34), megaSlimeItem.y + 14, 1);
                        ooz.showEmote("dizzy", 2800);
                        featureRoot.showBubble("Oozbert", "Head Slime Herder", "I'm fine. At least it smells like mint.", ooz.currentX, ooz.currentY - 10);
                    }
                } else if (kind === "skel_collapse" && featureRoot.scene) {
                    var rat = featureRoot.scene.getVillagerItem("rattles");
                    if (rat) { rat.visible = true; rat.busyWithEvent = false; rat.setLocation(954, 512, 0); rat.showEmote("wave", 2400); }
                    featureRoot.showBubble("Rattles", "Skeleton Intern", "All back together. Left foot might be backwards.", 954, 498);
                }
            }
        }
    }

    // ------------------------------------------------------------------
    // 1. LIVE ANIMATED HEARTHS, OVEN GLOW, FORGE SPARKS, SINK SUDS & ROOM AMBIENT PARTICLES!
    // ------------------------------------------------------------------
    Canvas {
        id: ambientFxCanvas
        parent: featureRoot.worldLayer
        x: 0; y: 0; width: 1536; height: 864; z: 1105
        smooth: false
        antialiasing: false
        property int tick: featureRoot.animTick
        onTickChanged: if (tick % 2 === 0) requestPaint()
        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);
            var t = tick * 0.25;

            // A. Live flickering hearth flames, Brick Oven bake glow & Smithy Forge sparks!
            for (var hi = 0; hi < featureRoot.liveHearthFlames.length; hi++) {
                var hf = featureRoot.liveHearthFlames[hi];
                var flk = 0.72 + 0.28 * Math.sin(t * 2.4 + hi * 1.7);
                var g = ctx.createRadialGradient(hf.x, hf.y, 1, hf.x, hf.y, hf.r * (1.2 + flk * 0.35));
                g.addColorStop(0, "rgba(255, 224, 118, " + (0.42 * flk) + ")");
                g.addColorStop(0.55, "rgba(248, 128, 38, " + (0.24 * flk) + ")");
                g.addColorStop(1, "rgba(248, 96, 24, 0)");
                ctx.fillStyle = g;
                ctx.beginPath(); ctx.arc(hf.x, hf.y, hf.r * 1.5, 0, Math.PI * 2); ctx.fill();
            }

            // B. Smithy Anvil Sparks (958, 250)
            for (var sp = 0; sp < 4; sp++) {
                var ph = (tick + sp * 5) % 20;
                if (ph < 10) {
                    var sx = Math.round(958 + Math.cos(sp * 1.6) * ph * 1.4);
                    var sy = Math.round(248 - ph * 1.2 + ph * ph * 0.08);
                    ctx.fillStyle = "rgba(255, 228, 102, " + (1.0 - ph / 10.0) + ")";
                    ctx.fillRect(sx, sy, 2, 2);
                }
            }

            // C. Scullery Sink Rising Pixel Soap Bubbles (Marrow's sink at 466, 532)
            for (var sb = 0; sb < 4; sb++) {
                var sph = (tick + sb * 7) % 28;
                var sbx = Math.round(462 + (sb * 4) + Math.sin(t + sb) * 2);
                var sby = Math.round(532 - sph * 0.85);
                var sa = Math.max(0, 0.90 - sph / 30.0);
                // Translucent interior wash
                ctx.fillStyle = "rgba(200, 240, 255, " + (sa * 0.25) + ")";
                ctx.fillRect(sbx - 1, sby - 1, 2, 2);
                // Crisp 4x4 corner-clipped pixel rim
                ctx.fillStyle = "rgba(176, 232, 255, " + sa + ")";
                ctx.fillRect(sbx - 1, sby - 2, 2, 1);
                ctx.fillRect(sbx - 1, sby + 1, 2, 1);
                ctx.fillRect(sbx - 2, sby - 1, 1, 2);
                ctx.fillRect(sbx + 1, sby - 1, 1, 2);
                // Specular white pixel rim highlight
                ctx.fillStyle = "rgba(255, 255, 255, " + sa + ")";
                ctx.fillRect(sbx - 1, sby - 1, 1, 1);
            }

            // D. Room-Specific Ambient Particles:
            //    1. Warm embers rising in Grand Hub & Smithy
            for (var ei = 0; ei < 6; ei++) {
                var eph = (tick + ei * 11) % 44;
                var ex = Math.round(700 + (ei * 24) + Math.sin(t * 0.7 + ei) * 6);
                var ey = Math.round(420 - eph * 2.4);
                ctx.fillStyle = "rgba(255, 178, 72, " + (0.65 * (1.0 - eph / 44.0)) + ")";
                ctx.fillRect(ex, ey, 2, 2);
                ctx.fillStyle = "rgba(255, 236, 152, " + (0.75 * (1.0 - eph / 44.0)) + ")";
                ctx.fillRect(ex, ey, 1, 1);
            }
            //    2. Glowing green pixel botanical spores over Plantation & Compost Cellar
            for (var gi = 0; gi < 8; gi++) {
                var gx = Math.round(78 + (gi * 23) + Math.sin(t * 0.45 + gi * 1.3) * 10);
                var gy = Math.round((gi < 5 ? 340 : 534) + Math.cos(t * 0.35 + gi * 1.9) * 26);
                var ga = 0.38 + 0.3 * Math.sin(t + gi);
                ctx.fillStyle = "rgba(130, 240, 96, " + (ga * 0.55) + ")";
                ctx.fillRect(gx - 1, gy, 3, 1);
                ctx.fillRect(gx, gy - 1, 1, 3);
                ctx.fillStyle = "rgba(220, 255, 180, " + ga + ")";
                ctx.fillRect(gx, gy, 1, 1);
            }
            //    3. Faint cyan necromantic soul-wisps with soft pixel cross-glow halos in the Ossuary
            for (var wi = 0; wi < 5; wi++) {
                var wx = Math.round(910 + wi * 28 + Math.sin(t * 0.38 + wi * 1.8) * 14);
                var wy = Math.round(485 + Math.cos(t * 0.30 + wi * 2.2) * 32);
                var wa = 0.42 + 0.25 * Math.sin(t * 0.8 + wi);
                // Outer pixel cross-glow halo
                ctx.fillStyle = "rgba(72, 232, 204, " + (wa * 0.28) + ")";
                ctx.fillRect(wx - 3, wy, 7, 1);
                ctx.fillRect(wx, wy - 3, 1, 7);
                ctx.fillRect(wx - 2, wy - 1, 5, 3);
                ctx.fillRect(wx - 1, wy - 2, 3, 5);
                // Mid glow
                ctx.fillStyle = "rgba(132, 252, 232, " + (wa * 0.58) + ")";
                ctx.fillRect(wx - 1, wy - 1, 3, 3);
                // Bright soul-wisp core
                ctx.fillStyle = "rgba(232, 255, 251, " + wa + ")";
                ctx.fillRect(wx, wy, 1, 1);
                // Trailing 1px wisp tail
                var tailDx = Math.sin(t * 0.38 + wi * 1.8) >= 0 ? -2 : 2;
                ctx.fillStyle = "rgba(116, 248, 224, " + (wa * 0.45) + ")";
                ctx.fillRect(wx + tailDx, wy + 2, 1, 1);
            }

            // E. Overlord Malkor's Dramatic Theatrical Ceiling Spotlight!
            if (featureRoot.spotlightOnMalkor) {
                var mx = featureRoot.spotlightX, my = featureRoot.spotlightY;
                var grad = ctx.createRadialGradient(mx, my - 6, 3, mx, my - 6, 34);
                grad.addColorStop(0, "rgba(255, 240, 174, 0.32)");
                grad.addColorStop(0.65, "rgba(208, 134, 255, 0.16)");
                grad.addColorStop(1, "rgba(208, 134, 255, 0)");
                ctx.fillStyle = grad;
                ctx.beginPath(); ctx.arc(mx, my - 6, 34, 0, Math.PI * 2); ctx.fill();
            }

            // F. Possessed Overlord "MWAHAHA!" Salute Shockwave Ring!
            if (featureRoot.salutePulseTick > 0) {
                var prog = (12 - featureRoot.salutePulseTick) / 12.0;
                ctx.strokeStyle = "rgba(255, 206, 86, " + (0.85 * (1.0 - prog)) + ")";
                ctx.lineWidth = 3;
                ctx.beginPath(); ctx.arc(featureRoot.saluteX, featureRoot.saluteY - 6, 12 + prog * 110, 0, Math.PI * 2); ctx.stroke();
            }
        }
    }

    // ------------------------------------------------------------------
    // 2. GRAND SUMMONING SANCTUM (736, 120): REAL WAX CANDLES + PORTAL + SUMMONS!
    // ------------------------------------------------------------------
    Repeater {
        parent: featureRoot.worldLayer
        model: featureRoot.ritualCandleSpecs
        delegate: Item {
            required property var modelData
            x: modelData.x - 8; y: modelData.y - 20; width: 16; height: 24; z: Math.round(modelData.y); clip: true
            Image { source: Config.assetUrl("vile_ritual_candle.png"); x: -((featureRoot.fireFrame + modelData.off) % 6) * 16; y: 0; smooth: false }
        }
    }

    Item {
        id: summoningPortal
        parent: featureRoot.worldLayer
        x: 682; y: 74; width: 108; height: 94; z: 126
        Canvas {
            anchors.fill: parent
            visible: featureRoot.ritualActive
            property int tick: featureRoot.ritualTick
            onTickChanged: requestPaint()
            onPaint: {
                var ctx = getContext("2d");
                ctx.clearRect(0, 0, width, height);
                if (!featureRoot.ritualActive) return;
                var pulse = 0.45 + 0.35 * Math.sin(tick * 0.45);
                var grad = ctx.createRadialGradient(54, 46, 4, 54, 46, 44);
                grad.addColorStop(0, "rgba(255, 240, 186, " + (pulse * 0.88) + ")");
                grad.addColorStop(0.55, "rgba(218, 128, 255, " + (pulse * 0.52) + ")");
                grad.addColorStop(1, "rgba(154, 62, 236, 0)");
                ctx.fillStyle = grad;
                ctx.beginPath(); ctx.arc(54, 46, 44, 0, Math.PI * 2); ctx.fill();
            }
        }
        Item {
            visible: featureRoot.summonedIdx >= 0
            x: 42; y: 28 + Math.round(Math.sin(featureRoot.ritualTick * 0.5) * 3)
            width: 24; height: 24; clip: true
            Image { source: Config.assetUrl("vile_summons.png"); x: -Math.max(0, featureRoot.summonedIdx) * 24; y: 0; smooth: false }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                if (!featureRoot.ritualActive) featureRoot.startSummoningRitual();
                else if (featureRoot.summonedIdx >= 0) {
                    var info = featureRoot.summonCatalog[featureRoot.summonedIdx];
                    featureRoot.showBubble(info.name, info.role, info.line, 736, 102);
                }
            }
        }
    }

    // ------------------------------------------------------------------
    // 3. PC-LOAD REACTIVE MAD ALCHEMY LAB TESLA COILS + OVERLOAD ARCS!
    // ------------------------------------------------------------------
    Repeater {
        parent: featureRoot.worldLayer
        model: [{ x: 84, y: 74, off: 0 }, { x: 148, y: 74, off: 2 }]
        delegate: Item {
            required property var modelData
            x: modelData.x; y: modelData.y; width: 24; height: 32; z: Math.round(y + height); clip: true
            Image { source: Config.assetUrl("vile_tesla_coil.png"); x: -((featureRoot.fireFrame + modelData.off) % 4) * 24; y: 0; smooth: false }
            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: featureRoot.triggerLabMishap(true) }
        }
    }

    Canvas {
        parent: featureRoot.worldLayer
        x: 78; y: 64; width: 108; height: 72; z: 180
        smooth: false
        antialiasing: false
        visible: featureRoot.activeMishap === "lab" || featureRoot.pcIsWarm || featureRoot.pcIsHot
        property int tick: featureRoot.activeMishap === "lab" ? featureRoot.mishapTick : featureRoot.fireFrame
        onTickChanged: requestPaint()
        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);

            // Pixel-stepped line helper (integer fillRect, zero AA stroke slop)
            function drawPixelSeg(x0, y0, x1, y1, sz, col) {
                var dx = Math.abs(x1 - x0), sx = x0 < x1 ? 1 : -1;
                var dy = -Math.abs(y1 - y0), sy = y0 < y1 ? 1 : -1;
                var err = dx + dy, cx = x0, cy = y0;
                var off = Math.floor(sz / 2);
                ctx.fillStyle = col;
                for (var step = 0; step < 200; step++) {
                    ctx.fillRect(cx - off, cy - off, sz, sz);
                    if (cx === x1 && cy === y1) break;
                    var e2 = err * 2;
                    if (e2 >= dy) { err += dy; cx += sx; }
                    if (e2 <= dx) { err += dx; cy += sy; }
                }
            }

            // Pixel-clustered smoke/spark puff helper
            function drawPixelPuff(cx, cy, r, edgeCol, bodyCol, hiCol) {
                var ir = Math.round(r);
                ctx.fillStyle = edgeCol;
                ctx.fillRect(cx - ir, cy - ir + 2, ir * 2, ir * 2 - 4);
                ctx.fillRect(cx - ir + 2, cy - ir, ir * 2 - 4, ir * 2);
                var mr = Math.max(2, ir - 2);
                ctx.fillStyle = bodyCol;
                ctx.fillRect(cx - mr, cy - mr + 1, mr * 2, mr * 2 - 2);
                ctx.fillRect(cx - mr + 1, cy - mr, mr * 2 - 2, mr * 2);
                var hr = Math.max(1, Math.floor(ir / 2));
                ctx.fillStyle = hiCol;
                ctx.fillRect(cx - mr + 2, cy - mr + 1, hr + 1, hr);
            }

            if (featureRoot.activeMishap === "lab") {
                var p = tick % 3;
                // Outer dark smoke & cyan overload clusters
                drawPixelPuff(34, 34 - p, 11 + p, "rgba(28, 34, 48, 0.72)", "rgba(74, 92, 118, 0.62)", "rgba(134, 244, 255, 0.65)");
                drawPixelPuff(72, 32 + (p === 1 ? -2 : 0), 11 + ((tick + 1) % 3), "rgba(28, 34, 48, 0.72)", "rgba(74, 92, 118, 0.62)", "rgba(134, 244, 255, 0.65)");
                drawPixelPuff(54, 26 - p, 14 + p, "rgba(38, 128, 168, 0.52)", "rgba(122, 232, 255, 0.64)", "rgba(242, 254, 255, 0.85)");
                drawPixelPuff(46, 36, 10, "rgba(184, 112, 28, 0.48)", "rgba(255, 206, 86, 0.68)", "rgba(255, 248, 198, 0.88)");
                drawPixelPuff(62, 35, 9, "rgba(184, 112, 28, 0.48)", "rgba(255, 206, 86, 0.68)", "rgba(255, 248, 198, 0.88)");
                // Crackling mini pixel arcs inside overload cloud
                drawPixelSeg(32, 30, 54, 22 + p * 3, 2, "#86f4ff");
                drawPixelSeg(54, 22 + p * 3, 74, 28, 2, "#ffec72");
                drawPixelSeg(32, 30, 54, 22 + p * 3, 1, "#ffffff");
                drawPixelSeg(54, 22 + p * 3, 74, 28, 1, "#ffffff");
                // Flying pixel sparks
                var sparks = [
                    [20 - p * 2, 18 + p, "#ffec72"], [84 + p * 2, 16 + p, "#86f4ff"],
                    [26, 46 + p * 2, "#86f4ff"], [80 - p, 48 + p, "#ffec72"],
                    [52 + (p - 1) * 6, 10 - p, "#ffffff"], [40 - p, 14, "#ffec72"],
                    [66 + p, 12, "#86f4ff"]
                ];
                for (var si = 0; si < sparks.length; si++) {
                    ctx.fillStyle = sparks[si][2];
                    ctx.fillRect(Math.round(sparks[si][0]), Math.round(sparks[si][1]), si < 4 ? 2 : 1, si < 4 ? 2 : 1);
                }
            } else if (featureRoot.pcIsWarm || featureRoot.pcIsHot) {
                // High-voltage pixel arc jumping between the two Tesla coils under real CPU load!
                var pts = [
                    [18, 22],
                    [34, 15 + ((tick % 2) * 8)],
                    [48, 26 - ((tick % 3) * 4)],
                    [64, 17 + (((tick + 1) % 3) * 4)],
                    [82, 22]
                ];
                var glowCol = featureRoot.pcIsHot ? "rgba(255, 192, 64, 0.34)" : "rgba(64, 224, 255, 0.34)";
                var midCol = featureRoot.pcIsHot ? "#ffdc64" : "#68eeff";
                for (var i = 0; i < pts.length - 1; i++) {
                    drawPixelSeg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], featureRoot.pcIsHot ? 5 : 4, glowCol);
                }
                for (var j = 0; j < pts.length - 1; j++) {
                    drawPixelSeg(pts[j][0], pts[j][1], pts[j + 1][0], pts[j + 1][1], 2, midCol);
                }
                for (var k = 0; k < pts.length - 1; k++) {
                    drawPixelSeg(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], 1, "#ffffff");
                }
                // Terminal pixel sparks at both coil tips
                var spOff = (tick % 2 === 0) ? 1 : 0;
                var tips = [[18, 22], [82, 22]];
                for (var ti = 0; ti < tips.length; ti++) {
                    var tx = tips[ti][0], ty = tips[ti][1];
                    ctx.fillStyle = glowCol;
                    ctx.fillRect(tx - 3, ty - 3, 7, 7);
                    ctx.fillStyle = "#ffffff";
                    ctx.fillRect(tx - 1, ty - 1, 3, 3);
                    ctx.fillStyle = midCol;
                    ctx.fillRect(tx - 4 - spOff, ty - 3, 2, 1);
                    ctx.fillRect(tx + 3 + spOff, ty + 2, 2, 1);
                    ctx.fillRect(tx + (spOff ? -2 : 1), ty - 5, 1, 2);
                    ctx.fillRect(tx + (spOff ? 2 : -1), ty + 4, 1, 2);
                }
            }
        }
    }

    // ------------------------------------------------------------------
    // 4. FORBIDDEN ARCHIVES: FLAPPING GRIMOIRES + SECRET GLOWING BOOKSHELF NOOK!
    // ------------------------------------------------------------------
    Repeater {
        parent: featureRoot.worldLayer
        model: [{ cx: 472, cy: 100, rx: 36, ry: 18, phase: 0.0 }, { cx: 504, cy: 112, rx: 34, ry: 20, phase: 3.1 }]
        delegate: Item {
            id: bookNode
            required property var modelData
            property real ang: modelData.phase
            property int flap: 0
            x: modelData.cx + Math.cos(ang) * modelData.rx
            y: modelData.cy + Math.sin(ang * 1.6) * modelData.ry
            width: 20; height: 20; z: 180; clip: true
            Timer { interval: (featureRoot.scene && featureRoot.scene.ecoActive) ? 280 : 120; running: featureRoot.simRunning; repeat: true; onTriggered: { bookNode.ang += 0.09; bookNode.flap = (bookNode.flap + 1) % 4; } }
            Image { source: Config.assetUrl("vile_flapping_book.png"); x: -bookNode.flap * 20; y: 0; smooth: false }
            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: featureRoot.showBubble("Runaway Grimoire", "Forbidden Archives", "Flaps just out of reach. Refuses to return to Shelf B.", bookNode.x + 10, bookNode.y) }
        }
    }

    // Secret Sliding Bookshelf Relic Nook (496, 56)!
    Item {
        parent: featureRoot.worldLayer
        x: 496; y: 56; width: 18; height: 24; z: 95
        Item {
            id: secretNookInner
            visible: featureRoot.secretShelfOpen
            anchors.fill: parent
            readonly property bool orbGold: featureRoot.fireFrame % 2 === 0
            readonly property int orbBob: (featureRoot.fireFrame % 4 < 2) ? 0 : -1
            // Recessed stone alcove outline & pillars
            Rectangle { x: 0; y: 2; width: 18; height: 22; color: "#0f0d14"; antialiasing: false }
            Rectangle { x: 2; y: 0; width: 14; height: 3; color: "#0f0d14"; antialiasing: false }
            // Beveled stone arch pillars
            Rectangle { x: 1; y: 3; width: 2; height: 18; color: "#524d5e"; antialiasing: false }
            Rectangle { x: 1; y: 3; width: 1; height: 18; color: "#6c667a"; antialiasing: false }
            Rectangle { x: 15; y: 3; width: 2; height: 18; color: "#3d3948"; antialiasing: false }
            Rectangle { x: 16; y: 3; width: 1; height: 18; color: "#2b2833"; antialiasing: false }
            // Stepped stone arch lintel + keystone
            Rectangle { x: 2; y: 1; width: 14; height: 2; color: "#5c5669"; antialiasing: false }
            Rectangle { x: 1; y: 2; width: 2; height: 2; color: "#4c4758"; antialiasing: false }
            Rectangle { x: 15; y: 2; width: 2; height: 2; color: "#3d3948"; antialiasing: false }
            Rectangle { x: 7; y: 0; width: 4; height: 3; color: "#787088"; antialiasing: false }
            Rectangle { x: 7; y: 0; width: 4; height: 1; color: "#9c94ad"; antialiasing: false }
            // Deep shadowed alcove recess
            Rectangle { x: 3; y: 3; width: 12; height: 18; color: "#120f1a"; antialiasing: false }
            Rectangle { x: 3; y: 3; width: 12; height: 3; color: "#09070e"; antialiasing: false }
            Rectangle { x: 3; y: 6; width: 2; height: 15; color: "#0b0912"; antialiasing: false }
            Rectangle { x: 13; y: 6; width: 2; height: 15; color: "#0b0912"; antialiasing: false }
            // Subtle inner glow cast on alcove back wall
            Rectangle {
                x: 4; y: 6; width: 10; height: 10; antialiasing: false
                color: secretNookInner.orbGold ? "#22ffea82" : "#227cf6ff"
            }
            // Beveled stone sill
            Rectangle { x: 0; y: 21; width: 18; height: 3; color: "#3c3747"; antialiasing: false }
            Rectangle { x: 0; y: 21; width: 18; height: 1; color: "#706a7e"; antialiasing: false }
            Rectangle { x: 1; y: 23; width: 16; height: 1; color: "#1a1722"; antialiasing: false }
            // Brass pedestal
            Rectangle { x: 5; y: 19; width: 8; height: 2; color: "#8c6b26"; antialiasing: false }
            Rectangle { x: 5; y: 19; width: 8; height: 1; color: "#c8a048"; antialiasing: false }
            Rectangle { x: 7; y: 16; width: 4; height: 3; color: "#b68e34"; antialiasing: false }
            Rectangle { x: 9; y: 16; width: 2; height: 3; color: "#6e521b"; antialiasing: false }
            Rectangle { x: 5; y: 15; width: 8; height: 1; color: "#deb856"; antialiasing: false }
            Rectangle { x: 6; y: 16; width: 6; height: 1; color: "#8c6b26"; antialiasing: false }
            // Multi-layered pixel Orb of Mild Inconvenience
            Item {
                x: 6; y: 8 + secretNookInner.orbBob; width: 6; height: 6
                // Outer pixel cross halo
                Rectangle { x: -1; y: 1; width: 8; height: 4; antialiasing: false; color: secretNookInner.orbGold ? "#44ffea82" : "#447cf6ff" }
                Rectangle { x: 1; y: -1; width: 4; height: 8; antialiasing: false; color: secretNookInner.orbGold ? "#44ffea82" : "#447cf6ff" }
                // Rim
                Rectangle { x: 0; y: 1; width: 6; height: 4; antialiasing: false; color: secretNookInner.orbGold ? "#6e5018" : "#1c4a5e" }
                Rectangle { x: 1; y: 0; width: 4; height: 6; antialiasing: false; color: secretNookInner.orbGold ? "#6e5018" : "#1c4a5e" }
                // Orb body
                Rectangle { x: 1; y: 1; width: 4; height: 4; antialiasing: false; color: secretNookInner.orbGold ? "#f4c84a" : "#3ed6f2" }
                // Bright inner core
                Rectangle { x: 1; y: 1; width: 3; height: 3; antialiasing: false; color: secretNookInner.orbGold ? "#fff0a6" : "#a8fcff" }
                // Specular pixel
                Rectangle { x: 1; y: 1; width: 1; height: 1; antialiasing: false; color: "#ffffff" }
            }
            // Orbiting 1px arcane motes
            Rectangle {
                width: 1; height: 1; antialiasing: false
                color: "#7cf6ff"
                x: [4, 6, 12, 13][featureRoot.fireFrame % 4]
                y: [11, 6, 7, 12][featureRoot.fireFrame % 4]
            }
            Rectangle {
                width: 1; height: 1; antialiasing: false
                color: "#ffea82"
                x: [13, 10, 5, 4][featureRoot.fireFrame % 4]
                y: [8, 13, 13, 7][featureRoot.fireFrame % 4]
            }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                featureRoot.secretShelfOpen = !featureRoot.secretShelfOpen;
                featureRoot.showBubble("Secret Archives Nook", featureRoot.secretShelfOpen ? "Hidden Relic Discovered" : "Bookshelf Closed",
                    featureRoot.secretShelfOpen ? "Pulled '101 Evil Puns' and found a glowing orb tucked behind it." : "The bookshelf slid shut.", 505, 64);
            }
        }
    }

    // ------------------------------------------------------------------
    // 5. DYNAMIC EVIL SCHEME CHALKBOARD (War Room 1034, 116)
    // ------------------------------------------------------------------
    MouseArea {
        parent: featureRoot.worldLayer
        x: 1032; y: 114; width: 32; height: 38; z: 165
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            var plan = "MASTER PLAN:\n"
                + "1. Acquire Cinnamon Pie [x] Locked in Cell #3\n"
                + "2. Slimes Fed: " + featureRoot.slimesFedCount + " · Rituals: " + featureRoot.ritualsCompleted + " · Safe Days: 000\n"
                + "3. World Domination [Pending sign-off]";
            featureRoot.showBubble("Evil Strategy Chalkboard", "Live Lair Status", plan, 1048, 120);
        }
    }

    // ------------------------------------------------------------------
    // 6. DEAD-END HOLDING CELLS: SIR CEDRIC ("OPEN CELL" GAG!), SLIME & STEAMING PIE!
    // ------------------------------------------------------------------
    Item {
        id: captiveKnight
        parent: featureRoot.worldLayer
        x: 1274
        y: featureRoot.cedricSteppedOut ? 122 : 74
        Behavior on y { NumberAnimation { duration: 900; easing.type: Easing.InOutQuad } }
        width: 20 * Config.VILLAGER_SCALE; height: 24 * Config.VILLAGER_SCALE
        z: featureRoot.cedricSteppedOut ? 138 : 116
        property int teaFrame: 0
        Timer { interval: 1100; running: featureRoot.simRunning; repeat: true; onTriggered: captiveKnight.teaFrame = (captiveKnight.teaFrame + 1) % 3 }
        Item {
            width: 20; height: 24; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_captive_knight.png"); x: -captiveKnight.teaFrame * 20; y: 0; smooth: false }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                if (!featureRoot.cedricSteppedOut && Math.random() < 0.45) featureRoot.triggerCedricOpenCellGag();
                else featureRoot.showBubble("Sir Cedric the Polite", "Holding Cell #1", "Fine Earl Grey today, Latch. Give my regards to the Overlord.", 1286, 76);
            }
        }
    }

    Item {
        id: jailSlime
        parent: featureRoot.worldLayer
        x: 1358; y: 72; width: 14 * Config.VILLAGER_SCALE; height: 14 * Config.VILLAGER_SCALE; z: 116
        property int hop: 0
        property int wakeTicks: 0
        readonly property bool isSleeping: featureRoot.slimesSleepTime && wakeTicks <= 0
        Timer {
            interval: jailSlime.isSleeping ? 700 : 180
            running: featureRoot.simRunning; repeat: true
            onTriggered: {
                if (jailSlime.wakeTicks > 0) jailSlime.wakeTicks -= 1;
                if (jailSlime.isSleeping) jailSlime.hop = (jailSlime.hop === 8) ? 9 : 8;
                else jailSlime.hop = (jailSlime.hop + 1) % 8;
            }
        }
        Item {
            width: 14; height: 14; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_slime_purple.png"); x: -jailSlime.hop * 14; y: 0; smooth: false }
        }
        PixelZzz {
            visible: jailSlime.isSleeping
            x: 10; y: -7 - (jailSlime.hop === 9 ? 2 : 0)
            Behavior on y { NumberAnimation { duration: 600 } }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                if (jailSlime.isSleeping) {
                    jailSlime.wakeTicks = 18;
                    featureRoot.showBubble("Naughty Slime", "Holding Cell #2 · Sleepy", "zZz. Dreaming of bouncing on the war table.", 1366, 74);
                } else {
                    featureRoot.showBubble("Naughty Slime", "Holding Cell #2 (Timeout)", "Sitting quietly behind bars. Bounced on the War Room map.", 1366, 74);
                }
            }
        }
    }

    Item {
        id: captivePie
        parent: featureRoot.worldLayer
        x: 1431; y: 68; width: 20 * Config.VILLAGER_SCALE; height: 20 * Config.VILLAGER_SCALE; z: 116
        property int steamFrame: 0
        Timer { interval: 420; running: featureRoot.simRunning; repeat: true; onTriggered: captivePie.steamFrame = (captivePie.steamFrame + 1) % 3 }
        Item {
            width: 20; height: 20; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_captive_pie.png"); x: -captivePie.steamFrame * 20; y: 0; smooth: false }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                if (!featureRoot.pieHeistActive && Math.random() < 0.4) featureRoot.triggerPieHeist();
                else featureRoot.showBubble("Captured Widgetwick Pie", "Holding Cell #3 (Max Security)", "Still warm behind the bars. Taken during Vorn's bakery raid.", 1442, 74);
            }
        }
    }

    // ------------------------------------------------------------------
    // 7. TREASURY VAULT PET MIMIC CHEST (1384, 248)!
    // ------------------------------------------------------------------
    Item {
        id: petMimic
        parent: featureRoot.worldLayer
        x: 1380; y: 244; width: 20 * Config.VILLAGER_SCALE; height: 20 * Config.VILLAGER_SCALE; z: 267
        property int mimicFrame: 0
        property int yawnSeqStep: -1
        readonly property var yawnSeq: [1, 2, 3, 2, 3, 1, 0]
        Timer {
            interval: 6800; running: featureRoot.simRunning && petMimic.yawnSeqStep < 0; repeat: true
            onTriggered: if (Math.random() < 0.55) { petMimic.yawnSeqStep = 0; mimicAnim.restart(); }
        }
        Timer {
            id: mimicAnim; interval: 260; repeat: true
            onTriggered: {
                if (petMimic.yawnSeqStep < petMimic.yawnSeq.length) {
                    petMimic.mimicFrame = petMimic.yawnSeq[petMimic.yawnSeqStep];
                    petMimic.yawnSeqStep += 1;
                } else { petMimic.yawnSeqStep = -1; petMimic.mimicFrame = 0; stop(); }
            }
        }
        Item {
            width: 20; height: 20; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_pet_mimic.png"); x: -petMimic.mimicFrame * 20; y: 0; smooth: false }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                petMimic.mimicFrame = 0; petMimic.yawnSeqStep = -1; mimicAnim.stop();
                featureRoot.showBubble("Chomp-Chest (Pet Mimic)", "Treasury Vault", "Snaps shut. Just an ordinary chest, nothing to see here.", 1392, 248);
            }
        }
    }

    // ------------------------------------------------------------------
    // 8. TRAINING DOJO: STUFFED STRAW DUMMY + CLICKABLE EVIL LAUGH PRACTICE MIRROR!
    // ------------------------------------------------------------------
    Item {
        id: paladinDummy
        parent: featureRoot.worldLayer
        x: 1122; y: 748; width: 24 * Config.VILLAGER_SCALE; height: 28 * Config.VILLAGER_SCALE; z: Math.round(y + height)
        property int wobbleStep: 0
        readonly property var wobbleSeq: [0, 1, 2, 1, 2, 0]
        Timer { interval: 5400; running: featureRoot.simRunning; repeat: true; onTriggered: if (paladinDummy.wobbleStep === 0 && Math.random() < 0.6) { paladinDummy.wobbleStep = 1; dummyTimer.restart(); } }
        Timer { id: dummyTimer; interval: 135; repeat: true; onTriggered: { if (paladinDummy.wobbleStep < paladinDummy.wobbleSeq.length - 1) paladinDummy.wobbleStep += 1; else { paladinDummy.wobbleStep = 0; stop(); } } }
        Item {
            width: 24; height: 28; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_paladin_dummy.png"); x: -paladinDummy.wobbleSeq[paladinDummy.wobbleStep] * 24; y: 0; smooth: false }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: { paladinDummy.wobbleStep = 1; dummyTimer.restart(); featureRoot.showBubble("Sir Straw-Man", "Paladin Training Dummy", "A few stray stalks of straw drift onto the floor.", 1136, 750); }
        }
    }

    // 2nd Dojo Training Mannequin (from Guild Hall pack!)
    Item {
        id: guildMannequin
        parent: featureRoot.worldLayer
        x: 1152; y: 752; width: 32; height: 32; z: Math.round(y + height - 4)
        property int hitStep: 0
        readonly property var hitSeq: [0, 1, 2, 3, 1, 0]
        Timer { interval: 7200; running: featureRoot.simRunning; repeat: true; onTriggered: if (guildMannequin.hitStep === 0 && Math.random() < 0.5) { guildMannequin.hitStep = 1; mannequinTimer.restart(); } }
        Timer { id: mannequinTimer; interval: 115; repeat: true; onTriggered: { if (guildMannequin.hitStep < guildMannequin.hitSeq.length - 1) guildMannequin.hitStep += 1; else { guildMannequin.hitStep = 0; stop(); } } }
        Item {
            width: 32; height: 32; clip: true
            Image { source: Config.assetUrl("vile_guild_mannequin.png"); x: -guildMannequin.hitSeq[guildMannequin.hitStep] * 32; y: 0; smooth: false }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: { guildMannequin.hitStep = 1; mannequinTimer.restart(); featureRoot.showBubble("Practice Mannequin", "Training Dojo", "Rocks back on its stand after a brisk jab.", 1168, 756); }
        }
    }

    // Animated Waving Crimson-Gold Overlord Banners (Summoning Sanctum & Grand Hub!)
    Repeater {
        parent: featureRoot.worldLayer
        model: [
            { x: 676, y: 36, off: 0 }, { x: 774, y: 36, off: 3 },
            { x: 664, y: 214, off: 1 }, { x: 848, y: 214, off: 4 }
        ]
        delegate: Item {
            required property var modelData
            x: modelData.x; y: modelData.y; width: 24; height: 36; z: Math.round(modelData.y + 18); clip: true
            Image {
                source: Config.assetUrl("vile_wave_banner.png")
                x: -((Math.floor(featureRoot.animTick / 2) + modelData.off) % 6) * 24
                y: 0; smooth: false
            }
        }
    }

    // Clickable Evil Overlord Pipe Organ in the Grand Summoning Sanctum!
    MouseArea {
        parent: featureRoot.worldLayer
        x: 626; y: 34; width: 44; height: 28; z: 72
        cursorShape: Qt.PointingHandCursor
        onClicked: featureRoot.showBubble("Doomsday Pipe Organ", "Grand Summoning Sanctum", "A heavy D-minor chord rolls down the stone hall and shakes the dust loose.", 648, 44)
    }

    MouseArea {
        parent: featureRoot.worldLayer
        x: 1194; y: 740; width: 28; height: 58; z: 802
        cursorShape: Qt.PointingHandCursor
        onClicked: featureRoot.triggerEvilLaughPractice()
    }

    // ------------------------------------------------------------------
    // 9. OSSUARY: MR. BONES + SKELETON COLLAPSE MISHAP + BISCUIT THE SKELETAL PUPPY!
    // ------------------------------------------------------------------
    Item {
        id: ossuarySkeleton
        parent: featureRoot.worldLayer
        x: 966; y: 516; width: 20 * Config.VILLAGER_SCALE; height: 24 * Config.VILLAGER_SCALE; z: Math.round(y + height)
        property int skelFrame: 0
        Timer { interval: 280; running: featureRoot.simRunning; repeat: true; onTriggered: ossuarySkeleton.skelFrame = (ossuarySkeleton.skelFrame + 1) % 4 }
        Item {
            width: 20; height: 24; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_skel_rattle_prop.png"); x: -ossuarySkeleton.skelFrame * 20; y: 0; smooth: false }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                if (featureRoot.activeMishap === "" && Math.random() < 0.5) featureRoot.triggerSkeletonCollapseMishap(true);
                else featureRoot.showBubble("Mr. Bones", "Ossuary Assembly Model", "Somebody bolted the left femur on backwards again.", 978, 518);
            }
        }
    }

    // Rattles Collapse & Magnetic Reassembly Animation Overlay!
    Item {
        id: skelCollapseItem
        parent: featureRoot.worldLayer
        visible: featureRoot.activeMishap === "skel_collapse"
        x: 940; y: 492; width: 28 * Config.VILLAGER_SCALE; height: 24 * Config.VILLAGER_SCALE; z: 522
        readonly property int frameIdx: featureRoot.mishapTick < 4 ? 0 : (featureRoot.mishapTick > 18 ? 3 : (1 + (featureRoot.mishapTick % 2)))
        Item {
            width: 28; height: 24; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_skel_collapse.png"); x: -skelCollapseItem.frameIdx * 28; y: 0; smooth: false }
        }
    }

    // Biscuit the Skeletal Puppy trotting between Ossuary <-> Grand Avenue <-> Dungeon Kitchen!
    Item {
        id: skelPuppy
        parent: featureRoot.worldLayer
        x: 924; y: 508; width: 16 * Config.VILLAGER_SCALE; height: 16 * Config.VILLAGER_SCALE; z: Math.round(y + height)
        property int trotFrame: 0
        property bool facingLeft: false
        property int wpIdx: 0
        readonly property var route: [
            { x: 924, y: 512 }, { x: 752, y: 512 }, { x: 524, y: 512 },
            { x: 496, y: 536 }, { x: 524, y: 512 }, { x: 752, y: 512 }, { x: 968, y: 518 }
        ]
        property int pauseTicks: 0
        Timer {
            interval: (featureRoot.scene && featureRoot.scene.ecoActive) ? 300 : 120; running: featureRoot.simRunning; repeat: true
            onTriggered: {
                skelPuppy.trotFrame = (skelPuppy.trotFrame + 1) % 4;
                if (skelPuppy.pauseTicks > 0) {
                    skelPuppy.pauseTicks -= 1;
                    // Chase own detached tail!
                    if (skelPuppy.pauseTicks % 3 === 0) skelPuppy.facingLeft = !skelPuppy.facingLeft;
                    return;
                }
                var dst = skelPuppy.route[skelPuppy.wpIdx];
                var dx = dst.x - skelPuppy.x, dy = dst.y - skelPuppy.y;
                var d = Math.hypot(dx, dy);
                if (d > 4) {
                    skelPuppy.x += (dx / d) * 3.4;
                    skelPuppy.y += (dy / d) * 3.4;
                    skelPuppy.facingLeft = dx < 0;
                } else {
                    skelPuppy.wpIdx = (skelPuppy.wpIdx + 1) % skelPuppy.route.length;
                    if (Math.random() < 0.45) skelPuppy.pauseTicks = 14;
                }
            }
        }
        Item {
            width: 16; height: 16; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_skel_puppy.png"); x: -skelPuppy.trotFrame * 16; y: -(skelPuppy.facingLeft ? 16 : 0); smooth: false }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: { skelPuppy.pauseTicks = 12; featureRoot.showBubble("Biscuit", "Skeletal Puppy", "Tapping its claws on the flagstones, still chasing its own tail.", skelPuppy.x + 8, skelPuppy.y); }
        }
    }

    // ------------------------------------------------------------------
    // 10. DUNGEON MICE (2 — INCL. GREAT PIE HEIST!) & DANGLING CEILING SPIDER!
    // ------------------------------------------------------------------
    Item {
        id: kitchenMouse
        parent: featureRoot.worldLayer
        x: 508; y: 518; width: 12; height: 12; z: Math.round(y + height)
        property int mFrame: 0
        property bool leftDir: false
        property real tx: 550
        property real ty: 518
        Timer {
            interval: 110; running: featureRoot.simRunning; repeat: true
            onTriggered: {
                kitchenMouse.mFrame = (kitchenMouse.mFrame + 1) % 4;
                var dx = kitchenMouse.tx - kitchenMouse.x, dy = kitchenMouse.ty - kitchenMouse.y;
                var d = Math.hypot(dx, dy);
                if (d > 3) {
                    kitchenMouse.x += (dx / d) * 3.2; kitchenMouse.y += (dy / d) * 3.2;
                    kitchenMouse.leftDir = dx < 0;
                } else if (Math.random() < 0.15) {
                    kitchenMouse.tx = 468 + Math.random() * 116;
                    kitchenMouse.ty = 472 + Math.random() * 76;
                }
            }
        }
        Item { width: 12; height: 12; clip: true; Image { source: Config.assetUrl("vile_mouse.png"); x: -kitchenMouse.mFrame * 12; y: -(kitchenMouse.leftDir ? 12 : 0); smooth: false } }
        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: featureRoot.showBubble("Crumbs", "Kitchen Dungeon Mouse", "Nose twitching over a trail of scone crumbs.", kitchenMouse.x + 6, kitchenMouse.y) }
    }

    Item {
        id: pieBanditMouse
        parent: featureRoot.worldLayer
        x: 1320; y: 158; width: 12; height: 12; z: Math.round(y + height)
        property int mFrame: 0
        property bool leftDir: false
        Timer {
            interval: 105; running: featureRoot.simRunning; repeat: true
            onTriggered: {
                pieBanditMouse.mFrame = (pieBanditMouse.mFrame + 1) % 4;
                var gx = featureRoot.pieHeistActive ? 1436 : 1272;
                var gy = featureRoot.pieHeistActive ? 130 : 162;
                var dx = gx - pieBanditMouse.x, dy = gy - pieBanditMouse.y;
                var d = Math.hypot(dx, dy);
                if (d > 4) {
                    pieBanditMouse.x += (dx / d) * 3.8; pieBanditMouse.y += (dy / d) * 3.8;
                    pieBanditMouse.leftDir = dx < 0;
                }
            }
        }
        Item { width: 12; height: 12; clip: true; Image { source: Config.assetUrl("vile_mouse.png"); x: -pieBanditMouse.mFrame * 12; y: -(pieBanditMouse.leftDir ? 12 : 0); smooth: false } }
        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: featureRoot.triggerPieHeist() }
    }

    // Cute Dangling Ceiling Spider lowering on a silver silk thread from the Grand Avenue arch!
    Item {
        id: danglingSpider
        parent: featureRoot.worldLayer
        x: 744; y: 432; width: 16; height: 64; z: 1115
        property real dropPx: 0
        property int phase: 0
        Timer {
            interval: 150; running: featureRoot.simRunning; repeat: true
            onTriggered: {
                danglingSpider.phase = (danglingSpider.phase + 1) % 90;
                if (danglingSpider.phase < 16) danglingSpider.dropPx = danglingSpider.phase * 2.5;
                else if (danglingSpider.phase < 32) danglingSpider.dropPx = 40;
                else if (danglingSpider.phase < 48) danglingSpider.dropPx = (48 - danglingSpider.phase) * 2.5;
                else danglingSpider.dropPx = 0;
            }
        }
        visible: dropPx > 2
        Rectangle { x: 7; y: 0; width: 1; height: danglingSpider.dropPx + 4; color: "#a8d8e6f0" }
        Item {
            x: 0; y: danglingSpider.dropPx; width: 16; height: 16; clip: true
            Image { source: Config.assetUrl("vile_spider.png"); x: -(danglingSpider.phase % 2) * 16; y: 0; smooth: false }
            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: featureRoot.showBubble("Webber", "Ceiling Spider", "Zips back up its silk thread toward the archway.", 752, 432 + danglingSpider.dropPx) }
        }
    }

    // ------------------------------------------------------------------
    // 11. REAL ANIMATED CRAFTPIX IRON BRAZIERS & WALL TORCHES!
    // ------------------------------------------------------------------
    Repeater {
        parent: featureRoot.worldLayer
        model: featureRoot.brazierSpecs
        delegate: Item {
            required property var modelData
            x: modelData.x - 16; y: modelData.y - 34; width: 32; height: 36; z: Math.round(modelData.y); clip: true
            Image { source: Config.assetUrl("krag_dungeon_brazier.png"); x: -((featureRoot.fireFrame + modelData.off) % 6) * 32; y: 0; smooth: false }
        }
    }

    Repeater {
        parent: featureRoot.worldLayer
        model: featureRoot.wallTorchSpecs
        delegate: Item {
            required property var modelData
            x: modelData.x - 12; y: modelData.y - 24; width: 24; height: 32; z: Math.round(modelData.y + 4); clip: true
            Image { source: Config.assetUrl("krag_dungeon_torch.png"); x: -((featureRoot.fireFrame + modelData.off) % 6) * 24; y: 0; smooth: false }
        }
    }

    // ------------------------------------------------------------------
    // 12. ONE STRUCTURED PLANTATION — 15 ELONGATED PLANTS + CLICK-TO-TOSS BEETLE!
    // ------------------------------------------------------------------
    MouseArea {
        parent: featureRoot.worldLayer
        x: 72; y: 268; width: 188; height: 144; z: 260
        cursorShape: Qt.PointingHandCursor
        onClicked: function(mouse) { featureRoot.tossPlantBeetle(72 + mouse.x, 268 + mouse.y); }
    }

    // Pixel-art iridescent emerald cave-beetle snack
    Item {
        parent: featureRoot.worldLayer
        visible: featureRoot.beetleActive
        x: Math.round(featureRoot.beetleX - 5); y: Math.round(featureRoot.beetleY - 4)
        width: 10; height: 8; z: 425
        // Ground shadow
        Rectangle { x: 2; y: 6; width: 6; height: 2; color: "#5c090e0a"; antialiasing: false }
        // Antennae
        Rectangle { x: 3; y: 0; width: 1; height: 1; color: "#365c40"; antialiasing: false }
        Rectangle { x: 6; y: 0; width: 1; height: 1; color: "#365c40"; antialiasing: false }
        // Tiny pixel legs
        Rectangle { x: 1; y: 2; width: 1; height: 1; color: "#121c14"; antialiasing: false }
        Rectangle { x: 1; y: 4; width: 1; height: 1; color: "#121c14"; antialiasing: false }
        Rectangle { x: 2; y: 6; width: 1; height: 1; color: "#121c14"; antialiasing: false }
        Rectangle { x: 8; y: 2; width: 1; height: 1; color: "#121c14"; antialiasing: false }
        Rectangle { x: 8; y: 4; width: 1; height: 1; color: "#121c14"; antialiasing: false }
        Rectangle { x: 7; y: 6; width: 1; height: 1; color: "#121c14"; antialiasing: false }
        // Dark shell outline
        Rectangle { x: 2; y: 2; width: 6; height: 4; color: "#101812"; antialiasing: false }
        Rectangle { x: 3; y: 1; width: 4; height: 5; color: "#101812"; antialiasing: false }
        // Head + iridescent glint
        Rectangle { x: 4; y: 1; width: 2; height: 1; color: "#1b4432"; antialiasing: false }
        Rectangle { x: 4; y: 1; width: 1; height: 1; color: "#68f0b8"; antialiasing: false }
        // Emerald wing-case + seam + shadow + specular glint
        Rectangle { x: 3; y: 2; width: 4; height: 3; color: "#22b862"; antialiasing: false }
        Rectangle { x: 5; y: 3; width: 2; height: 2; color: "#127642"; antialiasing: false }
        Rectangle { x: 4; y: 2; width: 1; height: 3; color: "#0e3c24"; antialiasing: false }
        Rectangle { x: 3; y: 2; width: 1; height: 2; color: "#5ef89e"; antialiasing: false }
        Rectangle { x: 3; y: 2; width: 1; height: 1; color: "#d8ffe6"; antialiasing: false }
    }

    Repeater {
        parent: featureRoot.worldLayer
        model: featureRoot.plantSpecs
        delegate: Item {
            id: plantNode
            required property var modelData
            required property int index
            x: modelData.x; y: modelData.y; width: 36; height: 36; z: Math.round(y + 32)

            readonly property bool isSwallowing: modelData.heroPlant && featureRoot.activeMishap === "plant"
            property int animFrame: 0
            property int snapSeqStep: -1
            property int wakeTicks: 0
            property int sleepBreath: index % 2
            readonly property bool isSleeping: featureRoot.plantsSleepTime && !isSwallowing && snapSeqStep < 0 && wakeTicks <= 0
            readonly property int displayFrame: isSleeping ? (7 + sleepBreath) : animFrame
            readonly property var snapSeq: [2, 2, 3, 3, 4, 5, 4, 6, 6]

            Connections {
                target: featureRoot
                function onBeetleSnapNonceChanged() {
                    if (Math.hypot((plantNode.x + 18) - featureRoot.beetleX, (plantNode.y + 18) - featureRoot.beetleY) < 62) {
                        plantNode.wakeTicks = 6;
                        plantNode.snapSeqStep = 0;
                        snapTimer.restart();
                    }
                }
            }

            Timer {
                interval: plantNode.isSleeping ? (820 + (plantNode.index * 97) % 320) : (500 + (plantNode.index * 87) % 340)
                running: featureRoot.simRunning && plantNode.snapSeqStep < 0 && !plantNode.isSwallowing
                repeat: true
                onTriggered: {
                    if (plantNode.wakeTicks > 0) plantNode.wakeTicks -= 1;
                    if (plantNode.isSleeping) {
                        plantNode.sleepBreath = (plantNode.sleepBreath === 0) ? 1 : 0;
                    } else if (Math.random() < 0.14) {
                        plantNode.snapSeqStep = 0; snapTimer.restart();
                    } else {
                        plantNode.animFrame = (plantNode.animFrame === 0) ? 1 : 0;
                    }
                }
            }
            Timer {
                id: snapTimer; interval: 155; running: featureRoot.simRunning && plantNode.snapSeqStep >= 0; repeat: true
                onTriggered: {
                    if (plantNode.snapSeqStep < plantNode.snapSeq.length) { plantNode.animFrame = plantNode.snapSeq[plantNode.snapSeqStep]; plantNode.snapSeqStep += 1; }
                    else { plantNode.snapSeqStep = -1; plantNode.animFrame = 0; stop(); }
                }
            }

            Item {
                visible: !plantNode.isSwallowing; width: 36; height: 36; clip: true
                Image { source: Config.assetUrl(plantNode.modelData.variant === "flytrap" ? "vile_plant_flytrap.png" : "vile_plant_snapmaw.png"); x: -plantNode.displayFrame * 36; y: 0; smooth: false }
            }
            PixelZzz {
                visible: plantNode.isSleeping && ((plantNode.index + Math.floor(featureRoot.animTick / 4)) % 3 === 0)
                x: 20; y: 6 - (plantNode.sleepBreath * 3); z: 5
                Behavior on y { NumberAnimation { duration: 680 } }
            }
            Item {
                visible: plantNode.isSwallowing; x: 0; y: -4; width: 44; height: 40; clip: true
                Image { source: Config.assetUrl("vile_plant_swallow.png"); x: -(featureRoot.mishapTick % 4) * 44; y: 0; smooth: false }
            }
            MouseArea {
                anchors.fill: parent; cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (plantNode.isSleeping) {
                        plantNode.wakeTicks = 6;
                        plantNode.snapSeqStep = 0; snapTimer.restart();
                        featureRoot.showBubble(plantNode.modelData.name, "Carnivorous Plant · Sleepy", "Five more minutes, Bramble. Curls back into its leaves.", plantNode.x + 18, plantNode.y + 4);
                    } else if (plantNode.modelData.heroPlant && featureRoot.activeMishap === "" && Math.random() < 0.65) {
                        featureRoot.triggerPlantMishap(true);
                    } else {
                        plantNode.snapSeqStep = 0; snapTimer.restart();
                        var quips = ["Snaps shut on empty air.", "Needs more garlic next feeding.", "Keep cloaks clear of the pot."];
                        featureRoot.showBubble(plantNode.modelData.name, "Giant Carnivorous Plant", quips[Math.floor(Math.random() * quips.length)], plantNode.x + 18, plantNode.y + 4);
                    }
                }
            }
        }
    }

    // ------------------------------------------------------------------
    // 13. ONE STRUCTURED MOSSY SLIME CORRAL — 14 SLIMES + BIG JIGGLE + CLICK-TO-FEED TROUGHS + CODE JIGGLE!
    // ------------------------------------------------------------------
    Repeater {
        parent: featureRoot.worldLayer
        model: [{ x: 1204, y: 460 }, { x: 1326, y: 460 }]
        delegate: MouseArea {
            required property var modelData
            x: modelData.x; y: modelData.y; width: 34; height: 18; z: 472
            cursorShape: Qt.PointingHandCursor
            onClicked: featureRoot.feedSlimeTrough(modelData.x + 17, modelData.y + 8)
        }
    }

    Repeater {
        parent: featureRoot.worldLayer
        model: featureRoot.slimeSpecs
        delegate: Item {
            id: slimeItem
            required property var modelData
            required property int index
            x: modelData.x; y: modelData.y; width: 14 * Config.VILLAGER_SCALE; height: 14 * Config.VILLAGER_SCALE; z: Math.round(y + height)

            property int hopFrame: modelData.phase % 8
            property int sleepBreath: index % 2
            property int wakeTicks: 0
            property real targetX: modelData.x
            property real targetY: modelData.y
            property bool facingRight: true
            readonly property var myNest: featureRoot.slimeMossNests[index % featureRoot.slimeMossNests.length]
            readonly property real nestX: myNest.x + ((index % 3) - 1) * 14
            readonly property real nestY: myNest.y + (Math.floor(index / 5) - 1) * 9
            readonly property bool wantsSleep: featureRoot.slimesSleepTime && featureRoot.stampedeX < 0 && wakeTicks <= 0
            readonly property bool isSleeping: wantsSleep && Math.hypot(nestX - x, nestY - y) <= 18
            readonly property int displayFrame: isSleeping ? (8 + sleepBreath) : hopFrame

            Component.onCompleted: {
                if (featureRoot.slimesSleepTime) {
                    x = nestX;
                    y = nestY;
                }
            }

            Connections {
                target: featureRoot
                function onStampedeNonceChanged() {
                    if (featureRoot.stampedeX > 0) {
                        slimeItem.wakeTicks = 30;
                        slimeItem.targetX = Math.max(1154, Math.min(1398, featureRoot.stampedeX + (Math.random() - 0.5) * 44));
                        slimeItem.targetY = Math.max(478, Math.min(548, featureRoot.stampedeY + (Math.random() - 0.5) * 24));
                    }
                }
            }

            Timer {
                interval: slimeItem.isSleeping ? (720 + (slimeItem.index * 73) % 260) : 135
                running: featureRoot.simRunning; repeat: true
                onTriggered: {
                    if (slimeItem.wakeTicks > 0) slimeItem.wakeTicks -= 1;
                    if (slimeItem.isSleeping) {
                        slimeItem.sleepBreath = (slimeItem.sleepBreath === 0) ? 1 : 0;
                        return;
                    }
                    slimeItem.hopFrame = (slimeItem.hopFrame + 1) % 8;
                    if (slimeItem.hopFrame >= 2 && slimeItem.hopFrame <= 4) {
                        var gx = slimeItem.wantsSleep ? slimeItem.nestX : slimeItem.targetX;
                        var gy = slimeItem.wantsSleep ? slimeItem.nestY : slimeItem.targetY;
                        var dx = gx - slimeItem.x;
                        var dy = gy - slimeItem.y;
                        var dist = Math.hypot(dx, dy);
                        if (dist > 3) {
                            var step = Math.min(dist, featureRoot.stampedeX > 0 ? 6.0 : (slimeItem.wantsSleep ? 3.2 : 4.0));
                            slimeItem.x += (dx / dist) * step; slimeItem.y += (dy / dist) * step;
                            slimeItem.facingRight = dx >= 0;
                        } else if (!slimeItem.wantsSleep && featureRoot.stampedeX < 0) {
                            var ooz = featureRoot.scene ? featureRoot.scene.getVillagerItem("oozbert") : null;
                            if (ooz && !ooz.isSleeping && ooz.currentX > 1140 && ooz.currentY > 450 && ooz.currentY < 580 && Math.random() < 0.55) {
                                slimeItem.targetX = Math.max(1154, Math.min(1398, ooz.currentX + (Math.random() - 0.5) * 84));
                                slimeItem.targetY = Math.max(478, Math.min(554, ooz.currentY + (Math.random() - 0.5) * 44));
                            } else {
                                slimeItem.targetX = 1154 + Math.random() * 244;
                                slimeItem.targetY = 478 + Math.random() * 76;
                            }
                        }
                    }
                }
            }

            // Stepped pixel slime shadow
            Item {
                x: 2; y: slimeItem.isSleeping ? 14 : 13; width: 14; height: 4
                Rectangle { x: 0; y: 1; width: 14; height: 2; color: "#480a0a0c"; antialiasing: false }
                Rectangle { x: 2; y: 0; width: 10; height: 4; color: "#380a0a0c"; antialiasing: false }
            }
            Item {
                width: 14; height: 14; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
                transform: Scale { origin.x: 7; xScale: slimeItem.facingRight ? 1 : -1 }
                Image { source: Config.assetUrl(slimeItem.modelData.sprite); x: -slimeItem.displayFrame * 14; y: 0; smooth: false }
            }
            PixelZzz {
                visible: slimeItem.isSleeping && ((slimeItem.index + Math.floor(featureRoot.animTick / 4)) % 3 === 0)
                x: 10; y: -4 - (slimeItem.sleepBreath * 2); z: 5
                Behavior on y { NumberAnimation { duration: 600 } }
            }
            MouseArea {
                anchors.fill: parent; cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (slimeItem.isSleeping) {
                        slimeItem.wakeTicks = 24;
                        slimeItem.hopFrame = 2;
                        featureRoot.showBubble(slimeItem.modelData.name, "Dungeon Slime · Sleepy", "zZz. Did someone drop moss pellets?", slimeItem.x + 8, slimeItem.y);
                    } else {
                        slimeItem.hopFrame = 2;
                        featureRoot.showBubble(slimeItem.modelData.name, "Dungeon Slime", "Bloops softly near the moss nests.", slimeItem.x + 8, slimeItem.y);
                    }
                }
            }
        }
    }

    // Escaped Mini-Slime ("Code Jiggle"!)
    Item {
        parent: featureRoot.worldLayer
        visible: featureRoot.codeJiggleActive
        x: featureRoot.escapedSlimeX; y: featureRoot.escapedSlimeY
        width: 14 * Config.VILLAGER_SCALE; height: 14 * Config.VILLAGER_SCALE; z: Math.round(y + height)
        Item {
            width: 14; height: 14; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_slime_cyan.png"); x: -(featureRoot.fireFrame % 8) * 14; y: 0; smooth: false }
        }
    }

    // Lair GenericFauna (Doom-Kitten, Archives Owl & Vault Spider)
    GenericFauna {
        parent: featureRoot.worldLayer
        faunaName: "Hex"
        faunaRole: "Overlord's Doom-Kitten"
        spriteAsset: "animal_cat_gray.png"
        minX: 670; maxX: 835; minY: 295; maxY: 385
        currentX: 748; currentY: 342
        moveSpeed: 20.0; shelterOnRain: false
        simRunning: featureRoot.simRunning
        ecoActive: !!(featureRoot.scene && featureRoot.scene.ecoActive)
        currentHour: featureRoot.curHour
        clickLines: [
            "Purrs sinisterly and refuses to leave Malkor's cloak.",
            "Knocked a scroll of dark prophecy off the table. On purpose.",
            "Stares into the void — mostly waiting for tuna."
        ]
        onFaunaClicked: function(n, r, l, sx, sy) { featureRoot.showBubble(n, r, l, sx, sy); }
    }
    GenericFauna {
        parent: featureRoot.worldLayer
        faunaName: "Quill"
        faunaRole: "Forbidden Archives Owl"
        spriteAsset: "animal_owl.png"
        minX: 395; maxX: 585; minY: 148; maxY: 190
        currentX: 492; currentY: 170
        moveSpeed: 22.0; bobAmp: 1.5; shelterOnRain: false
        simRunning: featureRoot.simRunning
        ecoActive: !!(featureRoot.scene && featureRoot.scene.ecoActive)
        currentHour: featureRoot.curHour
        clickLines: [
            "Hoots softly whenever someone skips a footnote.",
            "Guards the dusty shelves with stern golden eyes.",
            "Definitely did NOT shred the HR policy binder."
        ]
        onFaunaClicked: function(n, r, l, sx, sy) { featureRoot.showBubble(n, r, l, sx, sy); }
    }
    GenericFauna {
        parent: featureRoot.worldLayer
        faunaName: "Scuttle"
        faunaRole: "Vault Spider"
        spriteAsset: "vile_spider.png"
        frameW: 16; frameH: 16; frameCount: 2; hasDirRows: false; spriteScale: 1.0
        minX: 905; maxX: 1035; minY: 445; maxY: 510
        currentX: 970; currentY: 478
        moveSpeed: 15.0; shelterOnRain: false
        simRunning: featureRoot.simRunning
        ecoActive: !!(featureRoot.scene && featureRoot.scene.ecoActive)
        currentHour: featureRoot.curHour
        clickLines: [
            "Maintains the Ossuary's load-bearing cobwebs.",
            "Has eight legs and still files paperwork faster than Gribble.",
            "*Tip-tap-tip-tap* across the flagstones."
        ]
        onFaunaClicked: function(n, r, l, sx, sy) { featureRoot.showBubble(n, r, l, sx, sy); }
    }

    Item {
        id: megaSlimeItem
        parent: featureRoot.worldLayer
        x: 1264; y: 504; width: 28 * Config.VILLAGER_SCALE; height: 26 * Config.VILLAGER_SCALE; z: Math.round(y + height)
        readonly property bool engulfing: featureRoot.activeMishap === "slime"
        property int wobbleFrame: 0
        property int sleepBreath: 0
        property int wakeTicks: 0
        property real targetX: 1264
        property real targetY: 504
        readonly property bool wantsSleep: featureRoot.slimesSleepTime && !engulfing && featureRoot.stampedeX < 0 && wakeTicks <= 0
        readonly property bool isSleeping: wantsSleep && Math.hypot(1264 - x, 504 - y) <= 18
        readonly property int displayFrame: engulfing ? (4 + wobbleFrame) : (isSleeping ? (8 + sleepBreath) : wobbleFrame)

        Timer {
            interval: megaSlimeItem.isSleeping ? 820 : 170
            running: featureRoot.simRunning; repeat: true
            onTriggered: {
                if (megaSlimeItem.wakeTicks > 0) megaSlimeItem.wakeTicks -= 1;
                if (megaSlimeItem.isSleeping) {
                    megaSlimeItem.sleepBreath = (megaSlimeItem.sleepBreath === 0) ? 1 : 0;
                    return;
                }
                megaSlimeItem.wobbleFrame = (megaSlimeItem.wobbleFrame + 1) % 4;
                if (!megaSlimeItem.engulfing) {
                    var gx = megaSlimeItem.wantsSleep ? 1264 : megaSlimeItem.targetX;
                    var gy = megaSlimeItem.wantsSleep ? 504 : megaSlimeItem.targetY;
                    var dx = gx - megaSlimeItem.x;
                    var dy = gy - megaSlimeItem.y;
                    var dist = Math.hypot(dx, dy);
                    if (dist > 3) { megaSlimeItem.x += (dx / dist) * 2.0; megaSlimeItem.y += (dy / dist) * 2.0; }
                    else if (!megaSlimeItem.wantsSleep && Math.random() < 0.12) {
                        megaSlimeItem.targetX = 1170 + Math.random() * 204; megaSlimeItem.targetY = 480 + Math.random() * 58;
                    }
                }
            }
        }
        // Stepped pixel mega-slime shadow
        Item {
            x: 3; y: 26; width: 28; height: 6
            Rectangle { x: 0; y: 2; width: 28; height: 2; color: "#4a0a0a0c"; antialiasing: false }
            Rectangle { x: 2; y: 1; width: 24; height: 4; color: "#3d0a0a0c"; antialiasing: false }
            Rectangle { x: 5; y: 0; width: 18; height: 6; color: "#300a0a0c"; antialiasing: false }
        }
        Item {
            width: 28; height: 26; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_megaslime.png"); x: -megaSlimeItem.displayFrame * 28; y: 0; smooth: false }
        }
        PixelZzz {
            visible: megaSlimeItem.isSleeping
            large: true
            x: 22; y: -4 - (megaSlimeItem.sleepBreath * 3); z: 6
            Behavior on y { NumberAnimation { duration: 700 } }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                if (megaSlimeItem.isSleeping) {
                    megaSlimeItem.wakeTicks = 24;
                    featureRoot.showBubble("Big Jiggle", "Mega-Slime · Asleep", "zZz. Dreaming of moss pellets.", megaSlimeItem.x + 16, megaSlimeItem.y);
                } else if (featureRoot.activeMishap === "") {
                    featureRoot.triggerSlimeMishap(true);
                }
            }
        }
    }

    // ------------------------------------------------------------------
    // 14. BATS, PC-REACTIVE CAULDRON, SPIKE PAD, SPRING BOXING-GLOVE TRAPDOOR & SAFETY BOARD!
    // ------------------------------------------------------------------
    Repeater {
        parent: featureRoot.worldLayer
        model: featureRoot.batSpecs
        delegate: Item {
            id: batItem
            required property var modelData
            property real ang: modelData.phase
            property int flapCol: 0
            property int dirRow: 2
            x: modelData.cx + Math.cos(ang) * modelData.rx
            y: modelData.cy + Math.sin(ang * 2.0) * modelData.ry
            width: 16; height: 20; z: 1120
            Timer { interval: (featureRoot.scene && featureRoot.scene.ecoActive) ? 240 : 95; running: featureRoot.simRunning; repeat: true; onTriggered: { var px = batItem.x; batItem.ang += batItem.modelData.speed; batItem.flapCol = (batItem.flapCol + 1) % 3; batItem.dirRow = (batItem.x >= px) ? 2 : 1; } }
            Item { width: 16; height: 20; clip: true; Image { source: Config.assetUrl("goblin_bat.png"); x: -batItem.flapCol * 16; y: -batItem.dirRow * 20; smooth: false } }
        }
    }

    Item {
        id: cauldronFx
        parent: featureRoot.worldLayer
        x: 726; y: 288; width: 68; height: 64; z: 360
        property int tick: 0
        readonly property bool backfiring: featureRoot.activeMishap === "cauldron"
        Timer { interval: featureRoot.ecoActive ? 420 : (featureRoot.pcIsHot ? 115 : (featureRoot.pcIsWarm ? 160 : 220)); running: featureRoot.simRunning; repeat: true; onTriggered: cauldronFx.tick = (cauldronFx.tick + 1) % 24 }
        Canvas {
            anchors.fill: parent
            smooth: false
            antialiasing: false
            property int frame: cauldronFx.tick
            property bool boom: cauldronFx.backfiring
            onFrameChanged: requestPaint()
            onBoomChanged: requestPaint()
            onPaint: {
                var ctx = getContext("2d");
                ctx.clearRect(0, 0, width, height);
                // Crisp rising pixel brew bubbles with rim & specular highlights
                var bubCount = featureRoot.pcIsHot ? 8 : (featureRoot.pcIsWarm ? 6 : 4);
                for (var i = 0; i < bubCount; i++) {
                    var p = (frame + i * 5) % 24;
                    var bx = Math.round(18 + ((i * 8) % 32) + Math.sin(p * 0.6) * 2);
                    var by = Math.round(38 - p * 1.25);
                    var ba = Math.max(0.1, (featureRoot.pcIsHot ? 0.92 : 0.88) - p / 28.0);
                    var rimCol = featureRoot.pcIsHot
                        ? ("rgba(255, 198, 72, " + ba + ")")
                        : ("rgba(154, 255, 96, " + ba + ")");
                    var fillCol = featureRoot.pcIsHot
                        ? ("rgba(255, 152, 42, " + (ba * 0.35) + ")")
                        : ("rgba(96, 212, 64, " + (ba * 0.35) + ")");
                    var hiCol = featureRoot.pcIsHot
                        ? ("rgba(255, 248, 200, " + ba + ")")
                        : ("rgba(232, 255, 196, " + ba + ")");
                    if (i % 2 === 0) {
                        // 5x5 corner-clipped pixel bubble
                        ctx.fillStyle = fillCol;
                        ctx.fillRect(bx - 1, by - 1, 3, 3);
                        ctx.fillStyle = rimCol;
                        ctx.fillRect(bx - 1, by - 2, 3, 1);
                        ctx.fillRect(bx - 1, by + 2, 3, 1);
                        ctx.fillRect(bx - 2, by - 1, 1, 3);
                        ctx.fillRect(bx + 2, by - 1, 1, 3);
                        ctx.fillStyle = hiCol;
                        ctx.fillRect(bx - 1, by - 1, 1, 1);
                    } else {
                        // 3x3 pixel mini-bubble
                        ctx.fillStyle = rimCol;
                        ctx.fillRect(bx - 1, by - 1, 3, 3);
                        ctx.fillStyle = fillCol;
                        ctx.fillRect(bx, by, 1, 1);
                        ctx.fillStyle = hiCol;
                        ctx.fillRect(bx - 1, by - 1, 1, 1);
                    }
                }
                if (boom) {
                    var step = featureRoot.mishapTick % 3;
                    function drawSmokePuff(cx, cy, r, edgeCol, bodyCol, hiCol) {
                        var ir = Math.round(r);
                        ctx.fillStyle = edgeCol;
                        ctx.fillRect(cx - ir, cy - ir + 2, ir * 2, ir * 2 - 4);
                        ctx.fillRect(cx - ir + 2, cy - ir, ir * 2 - 4, ir * 2);
                        var mr = Math.max(2, ir - 2);
                        ctx.fillStyle = bodyCol;
                        ctx.fillRect(cx - mr, cy - mr + 1, mr * 2, mr * 2 - 2);
                        ctx.fillRect(cx - mr + 1, cy - mr, mr * 2 - 2, mr * 2);
                        var hr = Math.max(1, Math.floor(ir / 2));
                        ctx.fillStyle = hiCol;
                        ctx.fillRect(cx - mr + 2, cy - mr + 1, hr + 1, hr);
                    }
                    // Multi-puff pixel-clustered backfire cloud
                    drawSmokePuff(22, 24 - step, 10 + (step === 1 ? 1 : 0), "rgba(116, 78, 30, 0.56)", "rgba(218, 152, 62, 0.58)", "rgba(255, 224, 134, 0.65)");
                    drawSmokePuff(46, 24 - step, 10 + (step === 2 ? 1 : 0), "rgba(116, 78, 30, 0.56)", "rgba(218, 152, 62, 0.58)", "rgba(255, 224, 134, 0.65)");
                    drawSmokePuff(34, 26, 13 + step, "rgba(72, 102, 34, 0.62)", "rgba(138, 224, 78, 0.68)", "rgba(212, 255, 136, 0.80)");
                    drawSmokePuff(24, 17 - step, 9, "rgba(64, 128, 38, 0.64)", "rgba(148, 255, 96, 0.72)", "rgba(226, 255, 168, 0.86)");
                    drawSmokePuff(44, 17 - (step === 0 ? 1 : 0), 9, "rgba(64, 128, 38, 0.64)", "rgba(148, 255, 96, 0.72)", "rgba(226, 255, 168, 0.86)");
                    drawSmokePuff(34, 12 - step, 11 + (step % 2), "rgba(68, 132, 42, 0.68)", "rgba(164, 255, 104, 0.76)", "rgba(240, 255, 198, 0.90)");
                    // Fizzing pixel droplets & sparks around the plume
                    var drops = [
                        [12 - step, 14, "#b8ff7a"], [54 + step, 12, "#ffe278"],
                        [16, 8 - step, "#e8ffbe"], [49, 6 - step, "#9aff60"],
                        [34 + (step - 1) * 5, 2, "#ffffff"]
                    ];
                    for (var di = 0; di < drops.length; di++) {
                        ctx.fillStyle = drops[di][2];
                        ctx.fillRect(Math.round(drops[di][0]), Math.round(drops[di][1]), di < 2 ? 2 : 1, di < 2 ? 2 : 1);
                    }
                }
            }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                if (featureRoot.activeMishap === "" && Math.random() < 0.35) featureRoot.triggerCauldronMishap(true);
                else {
                    var cpuStr = featureRoot.scene ? (" [CPU " + featureRoot.scene.pcCpu + "% · RAM " + featureRoot.scene.pcRamPct + "%]") : "";
                    var brews = ["Today's brew: Potion of Slightly Damp Socks.", "Today's brew: Lukewarm Tea Elixir.", "Today's brew: Mint-Sulfur Brimstone Cider."];
                    featureRoot.showBubble("Grand Doom Cauldron", "PC-Reactive Brew", brews[Math.floor(Math.random() * brews.length)] + cpuStr, 760, 320);
                }
            }
        }
    }

    Item {
        id: spikePad
        parent: featureRoot.worldLayer
        x: 1098; y: 274; width: 66; height: 46; z: 320
        readonly property bool sprung: featureRoot.activeMishap === "spikes"
        Canvas {
            anchors.fill: parent
            smooth: false
            antialiasing: false
            property bool isSprung: spikePad.sprung
            onIsSprungChanged: requestPaint()
            onPaint: {
                var ctx = getContext("2d");
                ctx.clearRect(0, 0, width, height);
                // Recessed dark iron floor grate panel
                ctx.fillStyle = isSprung ? "rgba(16, 18, 24, 0.78)" : "rgba(16, 18, 24, 0.42)";
                ctx.fillRect(3, 6, 56, 34);
                ctx.fillStyle = isSprung ? "#3a3f4a" : "rgba(62, 68, 80, 0.52)";
                ctx.fillRect(3, 6, 56, 1);
                ctx.fillRect(3, 6, 1, 34);
                ctx.fillStyle = isSprung ? "#101218" : "rgba(16, 18, 24, 0.52)";
                ctx.fillRect(3, 39, 56, 1);
                ctx.fillRect(58, 6, 1, 34);
                for (var sy = 12; sy <= 36; sy += 12) {
                    for (var sx = 10; sx <= 52; sx += 14) {
                        // Recessed spike floor slot shadow + iron collar lip
                        ctx.fillStyle = "#2b303a";
                        ctx.fillRect(sx - 4, sy, 9, 4);
                        ctx.fillStyle = "#0b0d12";
                        ctx.fillRect(sx - 3, sy + 1, 7, 2);
                        ctx.fillStyle = "#484f5e";
                        ctx.fillRect(sx - 3, sy + 3, 7, 1);
                        if (!isSprung) continue;
                        // Pixel-snapped beveled steel spike (dark outline, dark right side, mid face, silver-white edge)
                        var rows = [
                            [sx - 3, 6], [sx - 3, 6],
                            [sx - 2, 5], [sx - 2, 4],
                            [sx - 2, 4], [sx - 1, 3],
                            [sx - 1, 2], [sx - 1, 2],
                            [sx, 1], [sx, 1]
                        ];
                        for (var r = 0; r < rows.length; r++) {
                            var rx = rows[r][0], rw = rows[r][1], ry = sy + 1 - r;
                            // Dark outline around spike row
                            ctx.fillStyle = "#14171e";
                            ctx.fillRect(rx - 1, ry, rw + 2, 1);
                            // Dark steel body / right bevel shadow
                            ctx.fillStyle = "#424956";
                            ctx.fillRect(rx, ry, rw, 1);
                            // Mid steel face
                            if (rw >= 3) {
                                ctx.fillStyle = "#8894a6";
                                ctx.fillRect(rx, ry, Math.max(1, rw - 2), 1);
                            } else if (rw === 2) {
                                ctx.fillStyle = "#9aa6b8";
                                ctx.fillRect(rx, ry, 1, 1);
                            }
                            // Gleaming silver-white left edge
                            ctx.fillStyle = r >= 7 ? "#ffffff" : "#dce8f4";
                            ctx.fillRect(rx, ry, 1, 1);
                        }
                    }
                }
            }
        }
        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: featureRoot.triggerSpikeMishap(true) }
    }

    // Interactive Trap Workshop Lever & Spring-Loaded Boxing Glove Trapdoor!
    Item {
        id: boxingGlovePop
        parent: featureRoot.worldLayer
        visible: featureRoot.leverPulled
        x: 1171; y: 266; width: 20 * Config.VILLAGER_SCALE; height: 24 * Config.VILLAGER_SCALE; z: 330
        Item {
            width: 20; height: 24; scale: Config.VILLAGER_SCALE; transformOrigin: Item.TopLeft; clip: true
            Image { source: Config.assetUrl("vile_boxing_glove.png"); x: -featureRoot.boxingGloveFrame * 20; y: 0; smooth: false }
        }
    }
    Timer {
        id: gloveAnimTimer
        interval: 140; repeat: true
        property int st: 0
        onTriggered: {
            st += 1;
            if (st === 1) featureRoot.boxingGloveFrame = 0;
            else if (st === 2) featureRoot.boxingGloveFrame = 1;
            else if (st <= 10) featureRoot.boxingGloveFrame = (st % 2 === 0) ? 2 : 1;
            else { st = 0; featureRoot.leverPulled = false; stop(); }
        }
    }

    MouseArea {
        parent: featureRoot.worldLayer
        x: 1168; y: 278; width: 54; height: 38; z: 322
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            featureRoot.leverPulled = true;
            gloveAnimTimer.st = 0;
            gloveAnimTimer.restart();
            featureRoot.showBubble("Suspicious Trapdoor Lever", "Sprung", "A spring-loaded boxing glove pops out. Sign reads: Do not pull.", 1188, 286);
        }
    }

    // Pixel-art riveted iron/slate Lair Safety Board with pulsing lamp & pixel "000" digits
    Item {
        id: incidentSign
        parent: featureRoot.worldLayer
        x: 820; y: 262; width: 48; height: 42; z: 304
        // Grounded stepped pixel shadow
        Rectangle { x: 15; y: 37; width: 18; height: 3; color: "#5c08090d"; antialiasing: false }
        Rectangle { x: 17; y: 36; width: 14; height: 5; color: "#3c08090d"; antialiasing: false }
        // Iron-capped post & flange base
        Rectangle { x: 18; y: 35; width: 12; height: 3; color: "#14161c"; antialiasing: false }
        Rectangle { x: 19; y: 35; width: 10; height: 2; color: "#3e424c"; antialiasing: false }
        Rectangle { x: 19; y: 35; width: 10; height: 1; color: "#686f7e"; antialiasing: false }
        Rectangle { x: 21; y: 25; width: 6; height: 11; color: "#121419"; antialiasing: false }
        Rectangle { x: 22; y: 25; width: 4; height: 10; color: "#363a44"; antialiasing: false }
        Rectangle { x: 22; y: 25; width: 1; height: 10; color: "#5d6473"; antialiasing: false }
        Rectangle { x: 25; y: 25; width: 1; height: 10; color: "#1f2229"; antialiasing: false }
        // Post bracket collar beneath board
        Rectangle { x: 19; y: 26; width: 10; height: 2; color: "#121419"; antialiasing: false }
        Rectangle { x: 20; y: 26; width: 8; height: 1; color: "#565d6b"; antialiasing: false }
        // Top iron finial cap
        Rectangle { x: 20; y: 0; width: 8; height: 2; color: "#121419"; antialiasing: false }
        Rectangle { x: 21; y: 0; width: 6; height: 1; color: "#6e7688"; antialiasing: false }
        // Hanging iron bracket straps
        Rectangle { x: 9; y: 1; width: 2; height: 3; color: "#4e5462"; antialiasing: false }
        Rectangle { x: 37; y: 1; width: 2; height: 3; color: "#4e5462"; antialiasing: false }
        // Beveled dark-slate hanging signboard frame
        Rectangle { x: 2; y: 2; width: 44; height: 24; color: "#121419"; antialiasing: false }
        Rectangle {
            x: 3; y: 3; width: 42; height: 22; antialiasing: false
            color: featureRoot.incidentFlashing ? "#6e262b" : "#444954"
        }
        Rectangle {
            x: 4; y: 4; width: 40; height: 20; antialiasing: false
            color: featureRoot.incidentFlashing ? "#3a161a" : "#262a33"
        }
        // Dark-slate inner plate + subtle top bevel
        Rectangle { x: 5; y: 5; width: 38; height: 18; color: "#181b22"; antialiasing: false }
        Rectangle { x: 5; y: 5; width: 38; height: 1; color: featureRoot.incidentFlashing ? "#582226" : "#2d323d"; antialiasing: false }
        Rectangle { x: 5; y: 22; width: 38; height: 1; color: "#101217"; antialiasing: false }
        // Vertical slate divider between warning lamp and digit window
        Rectangle { x: 17; y: 7; width: 1; height: 14; color: "#282c36"; antialiasing: false }
        // 4 corner rivets (bright highlight + dark shadow pixel)
        Rectangle { x: 4; y: 4; width: 1; height: 1; color: "#9098a8"; antialiasing: false }
        Rectangle { x: 4; y: 5; width: 1; height: 1; color: "#121419"; antialiasing: false }
        Rectangle { x: 43; y: 4; width: 1; height: 1; color: "#9098a8"; antialiasing: false }
        Rectangle { x: 43; y: 5; width: 1; height: 1; color: "#121419"; antialiasing: false }
        Rectangle { x: 4; y: 22; width: 1; height: 1; color: "#9098a8"; antialiasing: false }
        Rectangle { x: 4; y: 23; width: 1; height: 1; color: "#121419"; antialiasing: false }
        Rectangle { x: 43; y: 22; width: 1; height: 1; color: "#9098a8"; antialiasing: false }
        Rectangle { x: 43; y: 23; width: 1; height: 1; color: "#121419"; antialiasing: false }
        // Pulsing pixel red warning lamp with rim glow
        Item {
            x: 8; y: 10; width: 7; height: 7
            // Stepped pixel rim glow halo
            Rectangle { x: -2; y: 0; width: 11; height: 7; antialiasing: false; color: featureRoot.incidentFlashing ? "#48ff2a2a" : "#1ea83030" }
            Rectangle { x: 0; y: -2; width: 7; height: 11; antialiasing: false; color: featureRoot.incidentFlashing ? "#48ff2a2a" : "#1ea83030" }
            Rectangle { x: -1; y: -1; width: 9; height: 9; antialiasing: false; color: featureRoot.incidentFlashing ? "#66ff3c30" : "#28b83a34" }
            // Dark iron socket bezel
            Rectangle { x: 0; y: 1; width: 7; height: 5; color: "#101218"; antialiasing: false }
            Rectangle { x: 1; y: 0; width: 5; height: 7; color: "#101218"; antialiasing: false }
            // Red pixel lamp dome
            Rectangle { x: 1; y: 2; width: 5; height: 3; antialiasing: false; color: featureRoot.incidentFlashing ? "#ff2626" : "#b83232" }
            Rectangle { x: 2; y: 1; width: 3; height: 5; antialiasing: false; color: featureRoot.incidentFlashing ? "#ff2626" : "#b83232" }
            // Inner glowing core + specular glint
            Rectangle { x: 2; y: 2; width: 3; height: 3; antialiasing: false; color: featureRoot.incidentFlashing ? "#ff8070" : "#de5448" }
            Rectangle { x: 2; y: 2; width: 1; height: 1; antialiasing: false; color: "#ffe6de" }
        }
        // Recessed counter readout panel with crisp pixel "000" digits
        Rectangle { x: 19; y: 8; width: 22; height: 12; color: "#0d0f14"; antialiasing: false }
        Rectangle { x: 19; y: 19; width: 22; height: 1; color: "#282d38"; antialiasing: false }
        Row {
            x: 21; y: 9; spacing: 2
            PixelZeroDigit {
                fgColor: featureRoot.incidentFlashing ? "#ff5248" : "#f28e76"
                hiColor: featureRoot.incidentFlashing ? "#ffb4a8" : "#ffc8b8"
            }
            PixelZeroDigit {
                fgColor: featureRoot.incidentFlashing ? "#ff5248" : "#f28e76"
                hiColor: featureRoot.incidentFlashing ? "#ffb4a8" : "#ffc8b8"
            }
            PixelZeroDigit {
                fgColor: featureRoot.incidentFlashing ? "#ff5248" : "#f28e76"
                hiColor: featureRoot.incidentFlashing ? "#ffb4a8" : "#ffc8b8"
            }
        }
        MouseArea {
            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
            onClicked: {
                featureRoot.showBubble("Lair Safety Board", "Safety Compliance",
                    "Days since lair incident: 000. All-time record: 000. Gribble stopped buying chalk.", 844, 274);
            }
        }
    }
}
