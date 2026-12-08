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
    property bool simRunning: true
    property bool showRoofs: false
    property bool showMineInterior: false
    property bool showBubbles: true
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

    // Unified camera & viewport scaling (pixel-consistent across all 6 villages)
    // "All" view (overviewMode) is the maximum zoom-out: it cover-fits the 1536x864
    // playable village so stretching the widget never exposes the bottom edge —
    // stretching simply continues zooming cleanly into the village!
    property real cameraX: Config.getRealm(biomeId).defaultCamera.cx
    property real cameraY: Config.getRealm(biomeId).defaultCamera.cy
    property bool isPanning: false
    readonly property real effectiveHeight: Math.max(1.0, height - bottomHudInset)
    readonly property real coverWorldScale: Math.max(width / Config.WORLD_W, effectiveHeight / Config.WORLD_H)
    readonly property real sceneScale: overviewMode
        ? coverWorldScale
        : Math.max(coverWorldScale, Math.max(width / Config.VIEW_W, effectiveHeight / Config.VIEW_H))
    readonly property real maxCamX: Math.max(0.0, Config.WORLD_W - (sceneScale > 0 ? width / sceneScale : Config.VIEW_W))
    readonly property real maxCamY: Math.max(0.0, Config.WORLD_H - (sceneScale > 0 ? effectiveHeight / sceneScale : Config.VIEW_H))
    readonly property real mapBottomScreenY: worldContainer.y + Config.WORLD_H * root.sceneScale
    readonly property real lowerStripeHeight: Math.max(0.0, root.height - mapBottomScreenY)

    // External hover name tag state (rendered cleanly above canopy & lighting)
    property var hoveredVillager: null

    // Ambient wildlife / particle presets (configured per biome)
    property var ambientButterflies: []
    property var ambientSongbirds: []
    property var ambientCampfires: []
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

    // Unified inter-realm & widget signals
    signal releasePossessionRequested()
    signal scoutClicked(var data)
    signal cartographerMapClicked()
    signal toggleMineInteriorRequested()
    signal travelToMainVillage()
    signal travelToElvenVillage()
    signal travelToUnderCanopy()
    signal travelToDuskhollow()
    signal travelToKragdur()
    signal travelToVilewick()

    // Shared scene methods (zero duplication across the 5 villages!)
    function panTo(cx, cy) {
        root.overviewMode = false;
        root.cameraX = SimEngine.clamp(cx, 0.0, root.maxCamX);
        root.cameraY = SimEngine.clamp(cy, 0.0, root.maxCamY);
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

    Keys.onPressed: function(event) {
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

    // Scaled & Panned World Container
    Item {
        id: worldContainer
        width: Config.WORLD_W
        height: Config.WORLD_H + Config.SOUTH_EXT_H
        scale: root.sceneScale
        transformOrigin: Item.TopLeft
        x: root.overviewMode
            ? Math.round((root.width - Config.WORLD_W * root.sceneScale) * 0.5)
            : Math.round(-Math.min(root.cameraX, root.maxCamX) * root.sceneScale)
        y: root.overviewMode
            ? 0
            : Math.round(-Math.min(root.cameraY, root.maxCamY) * root.sceneScale)
        Behavior on scale { NumberAnimation { duration: 320; easing.type: Easing.OutCubic } }

        Behavior on x { enabled: !root.isPanning && !root.possessingVagrant; NumberAnimation { duration: 360; easing.type: Easing.OutCubic } }
        Behavior on y { enabled: !root.isPanning && !root.possessingVagrant; NumberAnimation { duration: 360; easing.type: Easing.OutCubic } }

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
        Image {
            x: 0; y: Config.WORLD_H; width: Config.WORLD_W; height: Config.SOUTH_EXT_H
            source: Config.assetUrl(root.assetPrefix + "_south_ext" + worldContainer.paletteSuffix + ".png")
            smooth: false; cache: true; z: 0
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
            x: 0; y: Config.WORLD_H; width: Config.WORLD_W; height: Config.SOUTH_EXT_H
            source: Config.assetUrl(root.assetPrefix + "_south_ext_snow.png")
            smooth: false; visible: opacity > 0.01; opacity: root.hasGroundSnow ? 1.0 : 0.0
            Behavior on opacity { NumberAnimation { duration: 900 } }
            z: 4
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
                    && root.mountainMaskFn(modelData.x + modelData.w * 0.5, modelData.z - 4)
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
        VillageAmbientOverlay {
            z: 1220
            simRunning: root.simRunning
            isNight: (root.currentHour >= 20 || root.currentHour < 6)
            isRaining: root.isRaining
            isSnowing: root.isSnowing
            butterflies: root.ambientButterflies
            songbirds: root.ambientSongbirds
            campfires: root.ambientCampfires
        }

        // 5. Unified Rain & Snow Precipitation (disabled automatically for underground realms)
        VillagePrecipitation {
            z: 1240
            simRunning: root.simRunning && !root.isUnderground
            isRaining: root.isRaining
            isSnowing: root.isSnowing
        }

        // 6. Unified Top-Layer Speech Bubble (strictly above plants, roofs, canopy & lighting!)
        VillageBubble {
            id: speechBubble
            z: 9999
            visible: root.showBubbles && active
        }

        // 7. Unified External Top-Layer Hover Name Tag (never clipped by roofs or plants!)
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
}
