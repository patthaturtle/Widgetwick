import QtQuick
import "../Singletons"
import "VillageConfig.js" as Config
import "VillageSimEngine.js" as SimEngine

// Unified BaseVillageScene shared across all 5 Widgetwick villages.
// Centralizes camera/zoom/panning, crisp pixel-art scaling, 1536x864 + south extension
// world & snow & Y-sorted depth layers, snow trails, ambient particles, precipitation,
// speech bubbles, WASD villager possession, and core villager query/focus/crowd helpers.
Item {
    id: root
    clip: true
    focus: root.possessingVagrant

    // Biome identity & data modules
    property string biomeId: "main"
    property string assetPrefix: Config.getRealm(biomeId).assetPrefix
    property var dataModule: null
    property var depthData: null
    property var villagerRepeater: null
    property bool hasMineCutaway: Config.getRealm(biomeId).hasMineCutaway
    property var mountainMaskFn: null
    property string possessTargetId: Config.getRealm(biomeId).possessTargetId
    property var onCustomPossessInteract: null

    // Shared services & widget toggles
    property var weatherService: null
    property var travelService: null
    property var newsService: null
    property var freeGamesService: null
    property var pcHealthService: null
    property var ambientHub: null
    property bool simRunning: true
    property bool ecoActive: false
    signal simTick(real dtSec)
    property bool showRoofs: false
    property bool showMineInterior: false
    property bool showBubbles: true
    property bool smiteMode: false
    property real bubbleScale: 1.0
    property real bubbleTransparency: 0.10
    property real newsChance: 0.35
    property string artPalette: "glade"
    property bool possessingVagrant: false
    property bool overviewMode: false
    property real bottomHudInset: 0

    // Shared weather & clock state (underground realms automatically exclude outdoor rain/snow/clouds!)
    readonly property bool isUnderground: !!(Config.getRealm(biomeId).isUnderground)
    property int currentHour: (new Date()).getHours()
    property int currentMinute: (new Date()).getMinutes()
    readonly property bool isRaining: isUnderground ? false : !!(weatherService && weatherService.isRaining)
    readonly property bool isSnowing: isUnderground ? false : !!(weatherService && (weatherService.isSnowing || weatherService.forceSnow))
    readonly property bool hasGroundSnow: isUnderground ? false : !!(weatherService && (weatherService.hasGroundSnow || weatherService.forceSnow))
    readonly property bool isCloudy: isUnderground ? false : !!(weatherService && weatherService.isCloudy)

    // Unified camera & continuous viewport zoom (pixel-consistent across all 6 villages)
    // "All" view (overviewMode, zoom 1.0x) is the maximum zoom-out: it cover-fits the
    // 1536x864 playable village so zooming out never exposes empty borders.
    property real cameraX: Config.getRealm(biomeId).defaultCamera.cx
    property real cameraY: Config.getRealm(biomeId).defaultCamera.cy
    property bool isPanning: false
    property bool isZooming: false
    property bool wheelZoomEnabled: true
    property real minZoom: 1.0
    property real maxZoom: 3.0
    property real zoomLevel: 1.6
    property real _lastCloseZoom: 1.6
    readonly property real effectiveHeight: Math.max(1.0, height - bottomHudInset)
    readonly property real coverWorldScale: Math.max(width / Config.WORLD_W, effectiveHeight / Config.WORLD_H)
    readonly property real defaultCloseZoom: Math.max(1.0, Math.max(width / Config.VIEW_W, effectiveHeight / Config.VIEW_H) / Math.max(0.0001, coverWorldScale))
    readonly property real effectiveZoom: overviewMode ? 1.0 : SimEngine.clamp(zoomLevel, minZoom, maxZoom)
    readonly property real sceneScale: coverWorldScale * effectiveZoom
    readonly property real maxCamX: Math.max(0.0, Config.WORLD_W - (sceneScale > 0 ? width / sceneScale : Config.VIEW_W))
    readonly property real maxCamY: Math.max(0.0, Config.WORLD_H - (sceneScale > 0 ? effectiveHeight / sceneScale : Config.VIEW_H))
    readonly property real mapBottomScreenY: worldContainer.y + Config.WORLD_H * root.sceneScale
    readonly property real lowerStripeHeight: Math.max(0.0, root.height - mapBottomScreenY)

    onOverviewModeChanged: {
        if (!overviewMode && zoomLevel <= 1.02) {
            zoomLevel = SimEngine.clamp(Math.max(defaultCloseZoom, _lastCloseZoom), 1.2, maxZoom);
        }
    }

    Timer {
        id: zoomSettleTimer
        interval: 150
        repeat: false
        onTriggered: root.isZooming = false
    }

    // External hover name tag state (rendered cleanly above canopy & lighting)
    property var hoveredVillager: null

    // Ambient wildlife / particle presets (configured per biome)
    property var ambientButterflies: []
    property var ambientSongbirds: []
    property var ambientCampfires: []
    property var ambientPixelFx: []
    property var snowExtraEntitiesFn: null

    // Extension slots for biome-specific entities, lighting, effects, and directors
    // NOTE: worldContent targets worldContainer.data directly so villagers, animals,
    // and Y-sorted DepthData wall/tree/roof slices share ONE stacking context!
    property alias worldLayer: worldContainer
    property alias worldContent: worldContainer.data
    property alias overlayContent: overlayContentSlot.data
    property alias bubble: speechBubble
    property alias possessionController: possessCtrl
    property alias snowTrails: snowTrailsLayer
    property alias smiteOverlay: smiteOverlay
    readonly property bool hasActiveFire: smiteOverlay.hasActiveFire
    readonly property int activeFireCount: smiteOverlay.activeFireCount
    readonly property bool hasDamagedBuildings: smiteOverlay.hasDamagedBuildings

    function fireClickLineFor(v) {
        if (!v) return null;
        var baseRole = (v.villagerData && v.villagerData.role) ? v.villagerData.role : "Villager";
        if (v.isZapped) {
            return { role: baseRole + " · Zapped", line: "Bzzzt! My hair is still smoking from that lightning bolt!" };
        }
        if (v.isTrappedByFire) {
            return { role: baseRole + " · Trapped!", line: "Help! The flames are blocking my way out—someone bring water!" };
        }
        if (v.smiteRole === "alarm_runner") {
            return { role: baseRole + " · Fire Alarm", line: "Out of the way—I'm ringing the fire alarm!" };
        }
        if (v.smiteRole === "firefighter") {
            var n = root.activeFireCount;
            var linesF = n > 1
                ? ["No time to chat—" + n + " fires are burning! Grab a bucket!", "Still fighting the blaze! Keep water coming!"]
                : ["Hauling water as fast as I can! Stay clear of the flames!", "Stand back—we're putting this fire out!"];
            return { role: baseRole + " · Firefighting", line: linesF[Math.floor(Math.random() * linesF.length)] };
        }
        if (v.smiteRole === "repairer") {
            return { role: baseRole + " · Repairing", line: "Patching up the scorched timber while it's still fresh!" };
        }
        if (v.smiteRole === "fleeing") {
            return { role: baseRole + " · Fleeing Fire", line: "There's a fire! I'm getting somewhere safe!" };
        }
        if (v.smiteRole === "evacuating") {
            return { role: baseRole + " · Evacuating", line: "Had to clear out before the smoke caught us! Hope the brigade holds it." };
        }
        if (root.hasActiveFire) {
            var zones = smiteOverlay.activeFireZones || [];
            for (var i = 0; i < zones.length; i++) {
                if (Math.hypot(v.currentX - zones[i].x, v.currentY - zones[i].y) <= 280) {
                    var cnt = root.activeFireCount;
                    var nearLines = cnt > 1
                        ? ["The fire's spreading—there are " + cnt + " blazes going!", "Everyone stay back from the flames!"]
                        : ["Watch out! There's a fire burning right over there!", "Can't stop to talk—the village is on fire!"];
                    return { role: baseRole + " · Fire Alert", line: nearLines[Math.floor(Math.random() * nearLines.length)] };
                }
            }
        }
        return null;
    }

    // Unified inter-realm & widget signals
    signal releasePossessionRequested()
    signal exitSmiteRequested()
    signal scoutClicked(var data)
    signal cartographerMapClicked()
    signal marketBoardClicked()
    signal toggleMineInteriorRequested()
    signal travelToMainVillage()
    signal travelToElvenVillage()
    signal travelToUnderCanopy()
    signal travelToDuskhollow()
    signal travelToKragdur()
    signal travelToVilewick()
    signal travelToMrglmire()

    // Shared scene methods (zero duplication across the 6 villages!)
    function setZoom(targetZoom, anchorScreenX, anchorScreenY) {
        var nz = SimEngine.clamp(Number(targetZoom), root.minZoom, root.maxZoom);
        root.isZooming = true;
        zoomSettleTimer.restart();

        if (nz <= 1.02) {
            root.zoomLevel = 1.0;
            root.overviewMode = true;
            return;
        }

        var ax = (anchorScreenX !== undefined && anchorScreenX !== null) ? anchorScreenX : (root.width * 0.5);
        var ay = (anchorScreenY !== undefined && anchorScreenY !== null) ? anchorScreenY : (root.effectiveHeight * 0.5);
        var oldScale = root.sceneScale > 0 ? root.sceneScale : root.coverWorldScale;
        var curOriginX = root.overviewMode
            ? (root.width - Config.WORLD_W * oldScale) * 0.5
            : -Math.min(root.cameraX, root.maxCamX) * oldScale;
        var curOriginY = root.overviewMode
            ? 0
            : -Math.min(root.cameraY, root.maxCamY) * oldScale;
        var worldAnchorX = (ax - curOriginX) / Math.max(0.0001, oldScale);
        var worldAnchorY = (ay - curOriginY) / Math.max(0.0001, oldScale);

        var newScale = root.coverWorldScale * nz;
        var newMaxX = Math.max(0.0, Config.WORLD_W - (newScale > 0 ? root.width / newScale : Config.VIEW_W));
        var newMaxY = Math.max(0.0, Config.WORLD_H - (newScale > 0 ? root.effectiveHeight / newScale : Config.VIEW_H));

        root.zoomLevel = nz;
        root._lastCloseZoom = nz;
        root.overviewMode = false;
        root.cameraX = SimEngine.clamp(worldAnchorX - ax / Math.max(0.0001, newScale), 0.0, newMaxX);
        root.cameraY = SimEngine.clamp(worldAnchorY - ay / Math.max(0.0001, newScale), 0.0, newMaxY);
    }

    function zoomIn(step) {
        var delta = (step !== undefined && step > 0) ? step : 0.25;
        root.setZoom(root.effectiveZoom + delta);
    }

    function zoomOut(step) {
        var delta = (step !== undefined && step > 0) ? step : 0.25;
        root.setZoom(root.effectiveZoom - delta);
    }

    function panTo(cx, cy) {
        if (root.overviewMode || root.zoomLevel <= 1.02) {
            root.zoomLevel = SimEngine.clamp(Math.max(root.defaultCloseZoom, root._lastCloseZoom), 1.2, root.maxZoom);
            root._lastCloseZoom = root.zoomLevel;
        }
        root.overviewMode = false;
        root.cameraX = SimEngine.clamp(cx, 0.0, root.maxCamX);
        root.cameraY = SimEngine.clamp(cy, 0.0, root.maxCamY);
    }

    function panBy(dxScreen, dyScreen) {
        if (root.overviewMode || root.sceneScale <= 0) return;
        root.cameraX = SimEngine.clamp(root.cameraX + dxScreen / root.sceneScale, 0.0, root.maxCamX);
        root.cameraY = SimEngine.clamp(root.cameraY + dyScreen / root.sceneScale, 0.0, root.maxCamY);
    }

    function showPreviewBubble() {
        if (!root.showBubbles) return;
        if (speechBubble.active) return;
        var sc = root.sceneScale > 0 ? root.sceneScale : 1.0;
        var wx = root.overviewMode ? (Config.WORLD_W * 0.5) : (root.cameraX + (root.width * 0.5) / sc);
        var wy = root.overviewMode ? (Config.WORLD_H * 0.55) : (root.cameraY + (root.effectiveHeight * 0.58) / sc);
        speechBubble.show("Village Preview", "Bubble Style", "Adjust size & transparency to your liking — crisp at any zoom!", wx, wy, 4200);
    }

    function getVillagerItem(vid) {
        return SimEngine.getVillagerItem(root.villagerRepeater, vid);
    }

    function getVillagerStatus(vid) {
        return SimEngine.getVillagerStatus(root.villagerRepeater, vid, root.currentHour, root.isRaining, root.biomeId, root.travelService);
    }

    function isCrowded(excludeId, tx, ty) {
        return SimEngine.isCrowded(root.villagerRepeater, excludeId, tx, ty, 20.0);
    }

    function spreadDestination(excludeId, tx, ty) {
        return SimEngine.spreadDestination(root.villagerRepeater, root.dataModule, excludeId, tx, ty);
    }

    function focusVillager(vid) {
        var v = root.getVillagerItem(vid);
        if (!v) return;
        root.overviewMode = false;
        var sc = root.sceneScale > 0 ? root.sceneScale : 1.0;
        var viewW = root.width / sc;
        var viewH = root.height / sc;
        root.panTo(v.currentX - viewW * 0.5, v.currentY - viewH * 0.5);
        v.showEmote("wave", 2200);
        if (root.showBubbles && v.villagerData) {
            speechBubble.show(v.villagerData.name, v.villagerData.role,
                v.villagerData.jobLabel || ("Tending duties in " + Config.getRealm(root.biomeId).label + "."),
                v.currentX, v.currentY);
        }
    }

    // Overrideable dialogue hooks (wired by VillageDialogueDirector or biome custom director)
    property var dialogueDirector: null
    function startImmediateDialogue(vA, vB) {
        if (root.dialogueDirector && typeof root.dialogueDirector.startImmediateDialogue === "function") {
            root.dialogueDirector.startImmediateDialogue(vA, vB);
        }
    }
    function cancelMeetup() {
        if (root.dialogueDirector && typeof root.dialogueDirector.cancelMeetup === "function") {
            root.dialogueDirector.cancelMeetup();
        }
    }

    // ── Optional Ambient Integration Reactions (zero work when disabled) ──
    function _pickAwakeVillager(roleRegex) {
        var rep = root.villagerRepeater;
        if (!rep || rep.count <= 0) return null;
        var matched = [];
        var fallback = [];
        for (var i = 0; i < rep.count; i++) {
            var v = rep.itemAt(i);
            if (!v || !v.visible || !v.villagerData || v.villagerData.id === "vagrant") continue;
            if (v.isSleeping || v.isDragging || v.isPossessed || v.inDialogue || v.busyWithEvent || v.isUnderMountain) continue;
            fallback.push(v);
            var role = String(v.villagerData.role || "");
            if (roleRegex && roleRegex.test(role)) matched.push(v);
        }
        var pool = matched.length > 0 ? matched : fallback;
        if (pool.length === 0) return null;
        return pool[Math.floor(Math.random() * pool.length)];
    }

    function _reactVillagersToSky(kind, info) {
        if (root.hasActiveFire) return;
        var rep = root.villagerRepeater;
        if (!rep || rep.count <= 0) return;
        var picked = [];
        for (var i = 0; i < rep.count && picked.length < 3; i++) {
            var v = rep.itemAt(i);
            if (!v || !v.visible || !v.villagerData || v.villagerData.id === "vagrant") continue;
            if (v.isSleeping || v.isDragging || v.isPossessed || v.inDialogue || v.busyWithEvent || v.isUnderMountain) continue;
            if (Math.random() < 0.35 || picked.length === 0) {
                v.facingDirection = 3; // look skyward
                v.showEmote("alert", 2200);
                picked.push(v);
            }
        }
        if (picked.length > 0 && root.showBubbles && !speechBubble.active && info && info.label) {
            var watcher = picked[0];
            var rmSky = Config.getRealm(root.biomeId);
            var pfx = (rmSky && rmSky.skyPrefix) ? rmSky.skyPrefix : "";
            var line = (kind === "iss")
                ? (pfx + "Look up! That bright moving star is the space station (" + info.label + ").")
                : (pfx + "Whoa, an airship crossing overhead — " + info.label + "!");
            speechBubble.show(watcher.villagerData.name, "Sky Watch", line, watcher.currentX, watcher.currentY, 5200);
        }
    }

    Connections {
        target: (root.ambientHub && root.ambientHub.market) ? root.ambientHub.market : null
        function onNotableMove(entry) {
            if (root.hasActiveFire || !root.showBubbles || speechBubble.active || !entry) return;
            var merchant = root._pickAwakeVillager(/merchant|trader|jewelsmith|bazaar|banker|peddler|clockmaker|clam|assay/i);
            if (!merchant) return;
            var verb = entry.isUp ? "jumped" : "dipped";
            var rmMkt = Config.getRealm(root.biomeId);
            var lead = (rmMkt && rmMkt.marketLead) ? rmMkt.marketLead : "Heard from the guild ledger — ";
            speechBubble.show(
                merchant.villagerData.name,
                "Merchant Guild",
                lead + entry.symbol + " " + verb + " " + entry.changeStr + " (" + entry.priceStr + ")!",
                merchant.currentX,
                merchant.currentY,
                6500
            );
        }
    }

    Connections {
        target: (root.ambientHub && root.ambientHub.dadJokes) ? root.ambientHub.dadJokes : null
        function onJokeReady(jokeText) {
            if (root.hasActiveFire || !root.showBubbles || !jokeText) return;
            if (speechBubble.active) return;
            if (root.dialogueDirector && root.dialogueDirector.activeConv) return;
            var teller = root._pickAwakeVillager(/bartender|innkeeper|tavern|bard|harpist|cook|storyteller|mead|alchemist/i);
            if (!teller) return;
            teller.showEmote("heart", 2600);
            var near = SimEngine.pickNearestVillager(root.villagerRepeater, teller.currentX, teller.currentY, teller.villagerData.id, 80.0);
            if (near && !near.isSleeping && !near.inDialogue && near.villagerData && near.villagerData.id !== "vagrant") {
                near.showEmote("dots", 2600);
            }
            speechBubble.show(teller.villagerData.name, teller.villagerData.role || "Jest", jokeText, teller.currentX, teller.currentY);
        }
    }

    Keys.onPressed: function(event) {
        if (event.key === Qt.Key_Escape && root.smiteMode) {
            root.smiteMode = false;
            root.exitSmiteRequested();
            event.accepted = true;
            return;
        }
        if (event.key === Qt.Key_PageUp) {
            root.zoomIn(0.22);
            event.accepted = true;
            return;
        }
        if (event.key === Qt.Key_PageDown) {
            root.zoomOut(0.22);
            event.accepted = true;
            return;
        }
        possessCtrl.handleKeyPressed(event);
    }
    Keys.onReleased: function(event) {
        possessCtrl.handleKeyReleased(event);
    }

    // Real-time wall clock updater (15s cadence — minimal CPU usage)
    Timer {
        interval: 15000
        running: root.simRunning
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            var now = new Date();
            root.currentHour = now.getHours();
            root.currentMinute = now.getMinutes();
        }
    }

    // Drag-to-pan background MouseArea
    MouseArea {
        id: panArea
        anchors.fill: parent
        acceptedButtons: Qt.LeftButton
        property real pressX: 0
        property real pressY: 0
        property real origCamX: 0
        property real origCamY: 0

        onPressed: function(mouse) {
            if (root.possessingVagrant) root.forceActiveFocus();
            pressX = mouse.x;
            pressY = mouse.y;
            origCamX = root.cameraX;
            origCamY = root.cameraY;
            root.isPanning = false;
        }
        onPositionChanged: function(mouse) {
            if (!pressed || root.overviewMode) return;
            var dx = mouse.x - pressX;
            var dy = mouse.y - pressY;
            if (!root.isPanning && Math.hypot(dx, dy) > 4) root.isPanning = true;
            if (root.isPanning && root.sceneScale > 0) {
                root.cameraX = SimEngine.clamp(origCamX - dx / root.sceneScale, 0.0, root.maxCamX);
                root.cameraY = SimEngine.clamp(origCamY - dy / root.sceneScale, 0.0, root.maxCamY);
            }
        }
        onReleased: root.isPanning = false
        onCanceled: root.isPanning = false
        onDoubleClicked: root.overviewMode = !root.overviewMode
    }

    // Smooth cursor-centered scroll-wheel & touchpad zoom (works everywhere over the village,
    // even when hovering over villagers, animals, or interactive landmarks)
    WheelHandler {
        id: zoomWheelHandler
        enabled: root.wheelZoomEnabled
        acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
        onWheel: function(event) {
            var dy = event.angleDelta ? event.angleDelta.y : 0;
            if (dy === 0 && event.pixelDelta) dy = event.pixelDelta.y * 2.0;
            if (dy === 0) return;
            var ticks = dy / 120.0;
            var step = SimEngine.clamp(ticks * 0.22, -0.45, 0.45);
            if (Math.abs(step) < 0.03) step = dy > 0 ? 0.03 : -0.03;
            root.setZoom(root.effectiveZoom + step, event.x, event.y);
            event.accepted = true;
        }
    }

    // Scaled & Panned World Container
    Item {
        id: worldContainer
        width: Config.WORLD_W
        height: Config.WORLD_H + Config.SOUTH_EXT_H
        property var activeFireZones: smiteOverlay.activeFireZones
        readonly property bool ecoActive: root.ecoActive
        property int simTickCount: 0
        property real simTime: 0.0
        signal simTick(real dtSec)

        Timer {
            id: worldSimTimer
            interval: root.ecoActive ? 85 : 33 // ~30 FPS normal, ~11.8 FPS eco (coalesced world clock)
            running: root.simRunning
            repeat: true
            onTriggered: {
                var dt = interval / 1000.0;
                worldContainer.simTime += dt;
                worldContainer.simTickCount = (worldContainer.simTickCount + 1) % 1000000;
                worldContainer.simTick(dt);
                root.simTick(dt);
            }
        }
        scale: root.sceneScale
        transformOrigin: Item.TopLeft
        x: (root.overviewMode
            ? Math.round((root.width - Config.WORLD_W * root.sceneScale) * 0.5)
            : Math.round(-Math.min(root.cameraX, root.maxCamX) * root.sceneScale)) + smiteOverlay.shakeX
        y: (root.overviewMode
            ? 0
            : Math.round(-Math.min(root.cameraY, root.maxCamY) * root.sceneScale)) + smiteOverlay.shakeY
        Behavior on scale { NumberAnimation { duration: root.isZooming ? 95 : 260; easing.type: Easing.OutCubic } }

        Behavior on x { enabled: !root.isPanning && !root.possessingVagrant; NumberAnimation { duration: root.isZooming ? 95 : 300; easing.type: Easing.OutCubic } }
        Behavior on y { enabled: !root.isPanning && !root.possessingVagrant; NumberAnimation { duration: root.isZooming ? 95 : 300; easing.type: Easing.OutCubic } }

        readonly property string paletteSuffix: (root.artPalette === "sunlit") ? "_sunlit" : ""
        readonly property string depthDir: (root.depthData && root.depthData.ASSET_DIR)
            ? root.depthData.ASSET_DIR
            : Config.assetUrl("depth_" + root.assetPrefix)

        // 1. Primary 1536x864 Ground Composite + Seamless 1536x256 South Extension
        Image {
            x: 0; y: 0; width: Config.WORLD_W; height: Config.WORLD_H
            source: Config.assetUrl(root.assetPrefix + "_composite_base" + worldContainer.paletteSuffix + ".png")
            smooth: false; cache: true; z: 0
        }
        readonly property real southExtOverlap: (Config.getRealm(root.biomeId).southExtOverlap !== undefined) ? Config.getRealm(root.biomeId).southExtOverlap : 0
        Image {
            x: 0; y: Config.WORLD_H - worldContainer.southExtOverlap; width: Config.WORLD_W; height: Config.SOUTH_EXT_H
            source: Config.assetUrl(root.assetPrefix + "_south_ext" + worldContainer.paletteSuffix + ".png")
            smooth: false; cache: true; z: worldContainer.southExtOverlap > 0 ? 2 : 0
        }

        // 1b. Seasonal Ground Snow + South Extension Snow
        Image {
            x: 0; y: 0; width: Config.WORLD_W; height: Config.WORLD_H
            source: Config.assetUrl(root.assetPrefix + "_snow_ground.png")
            smooth: false; visible: opacity > 0.01; opacity: root.hasGroundSnow ? 1.0 : 0.0
            Behavior on opacity { NumberAnimation { duration: 900 } }
            z: 4
        }
        Image {
            x: 0; y: Config.WORLD_H - worldContainer.southExtOverlap; width: Config.WORLD_W; height: Config.SOUTH_EXT_H
            source: Config.assetUrl(root.assetPrefix + "_south_ext_snow.png")
            smooth: false; visible: opacity > 0.01; opacity: root.hasGroundSnow ? 1.0 : 0.0
            Behavior on opacity { NumberAnimation { duration: 900 } }
            z: worldContainer.southExtOverlap > 0 ? 5 : 4
        }

        // 1c. Optional Mountain Interior Cutaway Layer (Kragdûr)
        Image {
            visible: root.hasMineCutaway && opacity > 0.01
            x: 0; y: 0; width: Config.WORLD_W; height: Config.WORLD_H
            source: root.hasMineCutaway ? Config.assetUrl(root.assetPrefix + "_mountain_interior" + worldContainer.paletteSuffix + ".png") : ""
            smooth: false; opacity: root.showMineInterior ? 1.0 : 0.0
            Behavior on opacity { NumberAnimation { duration: 280; easing.type: Easing.InOutQuad } }
            z: 145
        }

        // 1d. Y-Sorted Foreground Walls, Trees & Props (directly inside worldContainer for exact Y-sort interleaving!)
        Repeater {
            model: (root.depthData && root.depthData.WORLD) ? root.depthData.WORLD : []
            delegate: Item {
                required property var modelData
                readonly property bool hiddenByMineCutaway: root.hasMineCutaway && root.showMineInterior
                    && root.mountainMaskFn
                    && root.mountainMaskFn(modelData.x + modelData.w * 0.5, Math.min(modelData.z - 4, modelData.y + modelData.h * 0.5))
                x: modelData.x; y: modelData.y; width: modelData.w; height: modelData.h; z: modelData.z
                visible: !hiddenByMineCutaway

                Image {
                    anchors.fill: parent
                    source: worldContainer.depthDir + "/" + root.artPalette + "/" + modelData.id + ".png"
                    smooth: false; asynchronous: true
                }
                Image {
                    anchors.fill: parent
                    visible: !!modelData.snow && root.hasGroundSnow
                    source: (!!modelData.snow && root.hasGroundSnow) ? (worldContainer.depthDir + "/snow/" + modelData.id + ".png") : ""
                    smooth: false; asynchronous: true
                }
            }
        }

        // 1e. Y-Sorted Building Roofs + Snow Roof Caps (interleaves cleanly with villagers & trees!)
        Repeater {
            model: (root.depthData && root.depthData.ROOFS) ? root.depthData.ROOFS : []
            delegate: Item {
                required property var modelData
                x: modelData.x; y: modelData.y; width: modelData.w; height: modelData.h; z: modelData.z
                visible: !root.isUnderground && opacity > 0.01
                opacity: (!root.isUnderground && root.showRoofs) ? 1.0 : 0.0
                Behavior on opacity { NumberAnimation { duration: 280; easing.type: Easing.OutCubic } }

                Image {
                    anchors.fill: parent
                    source: worldContainer.depthDir + "/roofs/" + modelData.id + ".png"
                    smooth: false; asynchronous: true
                }
                Image {
                    anchors.fill: parent
                    visible: !!modelData.snow && root.hasGroundSnow
                    source: (!!modelData.snow && root.hasGroundSnow) ? (worldContainer.depthDir + "/snow/" + modelData.id + ".png") : ""
                    smooth: false; asynchronous: true
                }
            }
        }

        // 1f. Full-Map Snow Roofs & Snow Canopy Overlays (ALL 5 villages!)
        Image {
            x: 0; y: 0; width: Config.WORLD_W; height: Config.WORLD_H
            source: Config.assetUrl(root.assetPrefix + "_snow_roofs.png")
            smooth: false; visible: root.showRoofs && opacity > 0.01
            opacity: (root.showRoofs && root.hasGroundSnow) ? 0.92 : 0.0
            Behavior on opacity { NumberAnimation { duration: 600 } }
            z: 1180
        }
        Image {
            x: 0; y: 0; width: Config.WORLD_W; height: Config.WORLD_H
            source: Config.assetUrl(root.assetPrefix + "_snow_canopy.png")
            smooth: false; visible: opacity > 0.01
            opacity: root.hasGroundSnow ? 0.85 : 0.0
            Behavior on opacity { NumberAnimation { duration: 750 } }
            z: 1210
        }

        // 2. Unified Snow Footprints Layer (ALL 5 villages!)
        VillageSnowTrails {
            id: snowTrailsLayer
            z: 6
            simRunning: root.simRunning
            snowActive: root.hasGroundSnow
            isSnowing: root.isSnowing
            snowMaskSource: Config.assetUrl(root.assetPrefix + "_snow_trail_mask.png")
            sampleEntitiesFn: function() {
                var out = [];
                if (root.villagerRepeater) {
                    for (var i = 0; i < root.villagerRepeater.count; i++) {
                        var v = root.villagerRepeater.itemAt(i);
                        if (!v || !v.visible || v.isSleeping || v.isUnderMountain) continue;
                        out.push({ key: "v_" + i, x: v.currentX, y: v.currentY, r: 4.5, step: 3.6 });
                    }
                }
                if (root.snowExtraEntitiesFn && typeof root.snowExtraEntitiesFn === "function") {
                    var extra = root.snowExtraEntitiesFn();
                    if (extra) {
                        for (var k = 0; k < extra.length; k++) out.push(extra[k]);
                    }
                }
                return out;
            }
        }

        // 4. Unified Ambient Atmosphere (butterflies, songbirds, animated campfires)
        // 4a. Single half-res static Canvas for ALL pixel scorch/soot decals (zero Repeater churn!)
        Canvas {
            id: scorchCanvas
            x: 0; y: 0
            width: Math.round(Config.WORLD_W * 0.5)
            height: Math.round(Config.WORLD_H * 0.5)
            scale: 2.0
            transformOrigin: Item.TopLeft
            z: 5
            visible: smiteOverlay.scorchDecals.length > 0
            property int ver: smiteOverlay.scorchVersion
            onVerChanged: if (visible) requestPaint()
            onVisibleChanged: if (visible) requestPaint()
            onPaint: {
                var ctx = getContext("2d");
                ctx.clearRect(0, 0, width, height);
                var decals = smiteOverlay.scorchDecals;
                if (!decals || decals.length === 0) return;
                var colors = ["#0c0908", "#171210", "#221b17", "#2e2520", "#110d0b"];
                for (var di = 0; di < decals.length; di++) {
                    var d = decals[di];
                    if (!d || d.alpha <= 0.02) continue;
                    var seed = (d.id || 1) * 97 + 13;
                    var dw = Math.max(12, Math.round(d.w * 0.5));
                    var dh = Math.max(8, Math.round(d.h * 0.5));
                    var ox = Math.round((d.x - d.w * 0.5) * 0.5);
                    var oy = Math.round((d.y - d.h * 0.5) * 0.5);
                    var cx = dw * 0.5;
                    var cy = dh * 0.55;
                    ctx.globalAlpha = d.alpha;
                    for (var gy = 0; gy < dh; gy++) {
                        for (var gx = 0; gx < dw; gx++) {
                            seed = (seed * 1664525 + 1013904223) & 0x7fffffff;
                            var r = seed / 0x7fffffff;
                            var dx = (gx - cx) / Math.max(3, dw * 0.42);
                            var dy = (gy - cy) / Math.max(3, dh * 0.42);
                            var ang = Math.atan2(dy, dx);
                            var warp = 0.55 + 0.35 * Math.sin(ang * 3 + (d.id || 1)) + 0.25 * Math.cos(ang * 5 - (d.id || 1) * 1.7);
                            var dist = Math.hypot(dx, dy) / Math.max(0.25, warp);
                            var chance = dist < 0.35 ? 0.85 : (dist < 0.65 ? 0.48 : (dist < 1.05 ? 0.20 : (dist < 1.3 ? 0.06 : 0.0)));
                            if (r < chance) {
                                seed = (seed * 1664525 + 1013904223) & 0x7fffffff;
                                ctx.fillStyle = colors[Math.floor((seed / 0x7fffffff) * colors.length)];
                                ctx.fillRect(ox + gx, oy + gy, 1, 1);
                            }
                        }
                    }
                }
                ctx.globalAlpha = 1.0;
            }
        }

        // 4b. Unified Smite, Fire, Bucket-Brigade & Repair System (above villagers)
        VillageSmiteOverlay {
            id: smiteOverlay
            z: 1320
            simRunning: root.simRunning
            biomeId: root.biomeId
            dataModule: root.dataModule
            villagerRepeater: root.villagerRepeater
            isRaining: root.isRaining
            showBubbles: root.showBubbles
            bubbleItem: speechBubble
            sceneRoot: root
        }

        VillageAmbientOverlay {
            z: 1220
            worldTarget: worldContainer
            simRunning: root.simRunning
            ecoActive: root.ecoActive
            isNight: (root.currentHour >= 20 || root.currentHour < 6)
            isRaining: root.isRaining
            isSnowing: root.isSnowing
            butterflies: root.ambientButterflies
            songbirds: root.ambientSongbirds
            campfires: root.ambientCampfires
            pixelFx: root.ambientPixelFx
        }

        // 5. Unified Rain & Snow Precipitation (disabled automatically for underground realms)
        VillagePrecipitation {
            z: 1240
            simRunning: root.simRunning && !root.isUnderground
            ecoActive: root.ecoActive
            isRaining: root.isRaining
            isSnowing: root.isSnowing
        }

        // 5b. Optional Ambient Sky Effects (Aurora, ISS, Pixel Airship)
        VillageSkyOverlay {
            id: skyOverlay
            z: 1235
            simRunning: root.simRunning
            ecoActive: root.ecoActive
            isUnderground: root.isUnderground
            hasMineCutaway: root.hasMineCutaway
            showMineInterior: root.showMineInterior
            mountainMaskFn: root.mountainMaskFn
            isRaining: root.isRaining
            nightIntensity: (root.currentHour >= 20 || root.currentHour < 6) ? 1.0 : ((root.currentHour >= 18 || root.currentHour < 7) ? 0.5 : 0.0)
            auroraService: root.ambientHub ? root.ambientHub.aurora : null
            skyTrafficService: root.ambientHub ? root.ambientHub.skyTraffic : null
            onFlyoverStarted: function(kind, info) { root._reactVillagersToSky(kind, info); }
        }

        // 5c. Optional Live Stream Lantern Courier (strictly follows realm roads, realm-native sprite)
        VillageLiveCourier {
            id: liveCourier
            readonly property var rm: Config.getRealm(root.biomeId)
            simRunning: root.simRunning
            liveService: root.ambientHub ? root.ambientHub.liveCheck : null
            bubbleItem: speechBubble
            spriteSource: Config.assetUrl((rm && rm.courierSprite) ? rm.courierSprite : "villager_ragnar.png")
            courierTitle: (rm && rm.courierTitle) ? rm.courierTitle : "Herald"
            frameW: (rm && rm.courierFrameW) ? rm.courierFrameW : 16
            frameH: (rm && rm.courierFrameH) ? rm.courierFrameH : 20
            entryPoint: (rm && rm.courierEntry) ? rm.courierEntry : ({ x: 616, y: 868 })
            targetPoint: (rm && rm.courierPost) ? rm.courierPost : ({ x: 246, y: 204 })
            pathFn: function(a, b) {
                if (!root.dataModule) return [b];
                if (typeof root.dataModule.getPath === "function") return root.dataModule.getPath(a, b);
                if (typeof root.dataModule.findPath === "function") return root.dataModule.findPath(a.x, a.y, b.x, b.y);
                return [b];
            }
        }

        // 5d. Optional In-World Merchant Guild Exchange Noticeboard (biome-themed)
        VillageMarketBoard {
            id: marketBoard
            readonly property var spot: Config.getRealm(root.biomeId).marketBoardSpot
            visible: !!(root.ambientHub && root.ambientHub.market.enabled && root.ambientHub.market.showBadge)
            marketService: root.ambientHub ? root.ambientHub.market : null
            boardX: spot ? spot.x : 326
            boardY: spot ? spot.y : 256
            boardStyle: (spot && spot.style) ? spot.style : root.biomeId
            useExistingProp: !!(spot && spot.useExistingProp)
            propW: (spot && spot.w) ? spot.w : 34
            propH: (spot && spot.h) ? spot.h : 38
            onBoardClicked: root.marketBoardClicked()
        }

        // 6. Unified External Top-Layer Hover Name Tag (never clipped by roofs or plants!)
        Rectangle {
            visible: root.hoveredVillager !== null && root.hoveredVillager.hoverLabel.length > 0 && !root.hoveredVillager.isDragging
            x: root.hoveredVillager ? SimEngine.clamp(root.hoveredVillager.currentX - width * 0.5, 6, Config.WORLD_W - width - 6) : 0
            y: root.hoveredVillager ? Math.max(6, root.hoveredVillager.currentY - root.hoveredVillager.drawH - height - 4) : 0
            width: extNameText.implicitWidth + 8
            height: extNameText.implicitHeight + 4
            radius: 3
            color: "#e218120d"
            border.width: 1
            border.color: "#b0845e3c"
            z: 9998

            Text {
                id: extNameText
                anchors.centerIn: parent
                text: root.hoveredVillager ? root.hoveredVillager.hoverLabel : ""
                color: "#fff2df"
                font.family: Theme.font
                font.pixelSize: 8
                font.bold: true
            }
        }
    }

    // 7. Unified Screen-Space Speech Bubble (razor-sharp native pixels at every zoom level,
    //    never clipped by viewport edges, dynamically scaled & translucent per user settings!)
    VillageBubble {
        id: speechBubble
        z: 165
        visible: root.showBubbles && active
        bubblesEnabled: root.showBubbles
        bubbleScale: root.bubbleScale
        bubbleTransparency: root.bubbleTransparency
        worldOriginX: worldContainer.x
        worldOriginY: worldContainer.y
        worldScale: worldContainer.scale
        viewportWidth: root.width
        viewportHeight: root.effectiveHeight
        instantTrack: root.isPanning || root.isZooming || root.possessingVagrant
    }

    // 8. Unified Screen-Space Possession Controller & HUD Hint Pill (ALL 5 villages!)
    VillagePossessionController {
        id: possessCtrl
        anchors.fill: parent
        z: 160
        active: root.possessingVagrant
        simRunning: root.simRunning
        targetVillagerId: root.possessTargetId
        sceneRoot: root
        villagerRepeater: root.villagerRepeater
        dataModule: root.dataModule
        bubbleItem: speechBubble
        onCustomInteract: root.onCustomPossessInteract
        onReleaseRequested: root.releasePossessionRequested()
    }

    // 9. Screen-Space Biome Overlay Slot
    Item {
        id: overlayContentSlot
        anchors.fill: parent
        z: 170
    }

    // 10. Screen-Space Lightning Flash Pulse
    Rectangle {
        anchors.fill: parent
        color: "#e6f6ff"
        opacity: smiteOverlay.flashOpacity
        visible: opacity > 0.01
        z: 175
    }

    // 11. Smite Aiming MouseArea (intercepts clicks above villagers so you can zap anyone!)
    MouseArea {
        id: smiteClickArea
        anchors.fill: parent
        enabled: root.smiteMode
        visible: root.smiteMode
        hoverEnabled: true
        cursorShape: Qt.CrossCursor
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        z: 185
        onPressed: function(mouse) {
            if (mouse.button === Qt.RightButton) {
                root.smiteMode = false;
                root.exitSmiteRequested();
                mouse.accepted = true;
                return;
            }
            var pt = worldContainer.mapFromItem(smiteClickArea, mouse.x, mouse.y);
            smiteOverlay.triggerSmite(pt.x, pt.y);
            mouse.accepted = true;
        }
    }
}
