import QtQuick
import "../Singletons"
import "VillageConfig.js" as Config
import "VillageData.js" as VillageData
import "ElvenData.js" as ElvenData
import "UnderCanopyData.js" as UnderCanopyData
import "DuskhollowData.js" as DuskhollowData
import "KragdurData.js" as KragdurData
import "VilewickData.js" as VilewickData
import "MrglmireData.js" as MrglmireData

// Reusable Viewport + Floating HUD / Fullscreen Bottom-Stripe Dock + Lazy Realm Loader + Modals.
Item {
    id: host

    property bool activeHost: true
    property bool isWindowHost: false
    property real uiScale: 1.0
    property real hudScale: 1.0
    property real hudTransparency: 0.0
    property real bubbleScale: 1.0
    property real bubbleTransparency: 0.10
    property real newsChance: 0.35
    property string currentVillage: "main"
    property bool showRoofs: false
    property bool smiteMode: false
    property bool showMineInterior: false
    property bool showBubbles: true
    property bool possessVagrant: false
    property string artPalette: "glade"
    property bool openRealmInAllView: false
    property bool cameraBarCollapsed: false
    property bool realmBarCollapsed: false
    property bool weatherPopupOpen: false
    property bool updatePopupOpen: false
    property bool settingsPopupOpen: false
    readonly property var _host: typeof Host !== "undefined" ? Host : null
    property var gamesService: null
    property var weatherService: null
    property var powerService: null
    property var newsService: null
    property var travelService: null
    property var pcHealthService: null

    signal toggleWindowedRequested()
    signal toggleRoofsRequested()
    signal toggleMineInteriorRequested()
    signal toggleBubblesRequested()
    signal toggleArtPaletteRequested()
    signal togglePossessRequested()
    signal reloadWidgetRequested()
    signal hardReloadWidgetRequested()
    signal switchVillageRequested(string target, bool openAll)
    signal setHudScaleRequested(real value)
    signal setHudTransparencyRequested(real value)
    signal setBubbleScaleRequested(real value)
    signal setBubbleTransparencyRequested(real value)
    signal setNewsChanceRequested(real value)
    signal resetDisplaySettingsRequested()
    signal toggleCameraBarCollapsedRequested()
    signal toggleRealmBarCollapsedRequested()
    signal quitAppRequested()

    property bool _reloadingScene: false
    property var _pendingRestoreCamera: null

    readonly property var realmMeta: Config.getRealm(host.currentVillage)
    readonly property var activeScene: sceneLoader.item
    readonly property real effHudScale: Math.max(0.75, Math.min(2.0, host.hudScale))
    readonly property real hudBaseOpacity: Math.max(0.18, Math.min(1.0, 1.0 - host.hudTransparency))
    readonly property real popupOpacity: Math.max(0.86, Math.min(1.0, 1.0 - host.hudTransparency * 0.22))

    // Resolution-aware baseline scale (1.0x on 1080p fullscreen / 640px card, ~1.28x on 2K @ 1x, ~1.85x on 4K @ 1x;
    // when Windows/Wayland DPI scaling is active, logical width is already normalized so this never double-scales!)
    readonly property real autoViewportScale: host.isWindowHost
        ? (host.width >= 1920
            ? Math.min(2.0, 1.0 + ((Math.min(host.width / 1920.0, host.height / 1080.0) - 1.0) * 0.85))
            : Math.max(0.86, Math.min(1.0, host.width / 1600.0)))
        : Math.max(0.85, Math.min(1.85, Math.min(host.width / 640.0, host.height / 360.0) * 0.72 + 0.28))

    readonly property real totalHudScale: Math.max(0.70, Math.min(3.20, host.effHudScale * host.autoViewportScale))
    readonly property real cardFitScale: !host.isWindowHost
        ? Math.min(host.totalHudScale, Math.max(0.72, host.width / 460.0))
        : host.totalHudScale
    readonly property real dockFitScale: host.isWindowHost
        ? Math.min(host.totalHudScale, Math.max(0.74, host.width / 1220.0))
        : host.totalHudScale
    readonly property real popupScale: Math.max(0.85, Math.min(2.40, host.autoViewportScale * (0.65 + host.effHudScale * 0.35)))
    readonly property real effectiveBubbleScale: Math.max(0.65, Math.min(3.60, host.bubbleScale * host.autoViewportScale))

    readonly property int pillSize: Math.max(15, Math.round(20 * host.cardFitScale))
    readonly property int pillFont: Math.max(7, Math.round(9 * host.cardFitScale))
    readonly property int cardBarH: Math.max(14, Math.round(18 * host.cardFitScale))
    readonly property int cardChipH: Math.max(11, Math.round(14 * host.cardFitScale))
    readonly property int cardBarFont: Math.max(7, Math.round(8 * host.cardFitScale))
    readonly property int cardBadgeFont: Math.max(7, Math.round(9 * host.cardFitScale))
    readonly property int hudMargin: Math.max(5, Math.round(8 * host.cardFitScale))

    // Clean, consistent fullscreen bottom dock geometry scaled smoothly across 1080p, 2K & 4K
    readonly property int dockBtnH: Math.max(24, Math.round(34 * host.dockFitScale))
    readonly property int dockOptionW: host.dockBtnH
    readonly property real fullscreenDockHeight: host.isWindowHost ? Math.round(host.dockBtnH + Math.round(20 * host.dockFitScale)) : 0
    readonly property real dockTopY: host.height - host.fullscreenDockHeight
    readonly property bool dockTallTiles: false
    readonly property int dockPadX: Math.max(8, Math.round(14 * host.dockFitScale))
    readonly property int dockGap: Math.max(4, Math.round(7 * host.dockFitScale))
    readonly property int dockCamW: Math.max(34, Math.round(46 * host.dockFitScale))
    readonly property bool dockCompactRealmLabels: host.width < Math.round(1560 * host.dockFitScale)

    readonly property int activeWeatherOffset: host.weatherService ? host.weatherService.forecastOffsetHours : 0
    readonly property string activeWeatherGlyph: host.weatherService ? host.weatherService.weatherGlyph : "⛅"
    readonly property real activeZoom: host.activeScene ? host.activeScene.effectiveZoom : 1.0

    function closeAllModals() {
        villagersModal.open = false;
        gamesModal.open = false;
        worldMapModal.open = false;
        helpModal.open = false;
        host.weatherPopupOpen = false;
        host.updatePopupOpen = false;
        host.settingsPopupOpen = false;
    }

    // Keyboard Zoom Shortcuts (Page Up / Page Down)
    Shortcut {
        sequence: "PgUp"
        enabled: host.activeHost && !host.weatherPopupOpen
        onActivated: if (host.activeScene) host.activeScene.zoomIn(0.22)
    }
    Shortcut {
        sequence: "PgDown"
        enabled: host.activeHost && !host.weatherPopupOpen
        onActivated: if (host.activeScene) host.activeScene.zoomOut(0.22)
    }

    // Arrow-Key Camera Panning (active when zoomed in and not in Walk/Possession mode)
    readonly property bool _arrowPanEnabled: host.activeHost && !host.possessVagrant && !host.weatherPopupOpen
        && !helpModal.open && !villagersModal.open && !gamesModal.open && !worldMapModal.open
    readonly property bool _wheelZoomEnabled: host.activeHost && !host.settingsPopupOpen && !host.weatherPopupOpen
        && !host.updatePopupOpen && !helpModal.open && !villagersModal.open && !gamesModal.open && !worldMapModal.open
    Shortcut {
        sequence: "Left"
        enabled: host._arrowPanEnabled
        onActivated: if (host.activeScene) host.activeScene.panBy(-Math.round(host.width * 0.09), 0)
    }
    Shortcut {
        sequence: "Right"
        enabled: host._arrowPanEnabled
        onActivated: if (host.activeScene) host.activeScene.panBy(Math.round(host.width * 0.09), 0)
    }
    Shortcut {
        sequence: "Up"
        enabled: host._arrowPanEnabled
        onActivated: if (host.activeScene) host.activeScene.panBy(0, -Math.round(host.height * 0.11))
    }
    Shortcut {
        sequence: "Down"
        enabled: host._arrowPanEnabled
        onActivated: if (host.activeScene) host.activeScene.panBy(0, Math.round(host.height * 0.11))
    }

    function reloadScene() {
        var sc = sceneLoader.item;
        if (sc) {
            host._pendingRestoreCamera = {
                overviewMode: !!sc.overviewMode,
                zoomLevel: sc.zoomLevel,
                cameraX: sc.cameraX,
                cameraY: sc.cameraY
            };
        }
        host.closeAllModals();
        host._reloadingScene = true;
        Qt.callLater(function() {
            host._reloadingScene = false;
        });
    }

    function _villagersListFor(realmId) {
        if (realmId === "mrglmire") return MrglmireData.VILLAGERS;
        if (realmId === "vilewick") return VilewickData.VILLAGERS;
        if (realmId === "kragdur") return KragdurData.VILLAGERS;
        if (realmId === "duskhollow") return DuskhollowData.VILLAGERS;
        if (realmId === "undercanopy") return UnderCanopyData.VILLAGERS;
        if (realmId === "elven") return ElvenData.VILLAGERS;
        return VillageData.VILLAGERS;
    }

    // Reusable carved timber & brass option key: tactile beveled medallion in card mode,
    // embossed wooden-and-brass squircle key on the dedicated timber dock in fullscreen.
    component OptionBtn: Item {
        id: optBtn
        property string iconText: ""
        property string tileLabel: ""
        property string badgeText: ""
        property bool isActive: false
        property bool dimmed: false
        property color activeFill: host.isWindowHost ? "#8a5c2a" : "#784c22"
        property color activeBorder: host.isWindowHost ? "#f0cc8c" : "#d8b478"
        property color hoverFill: host.isWindowHost ? "#583c26" : "#4a3220"
        property color idleFill: host.isWindowHost ? "#3c281a" : "#d8261a12"
        property color idleBorder: host.isWindowHost ? "#7c5a38" : "#68845e3c"
        property int iconBump: 0
        signal clicked()
        signal altClicked()

        readonly property color faceTop: optBtn.isActive
            ? Qt.lighter(optBtn.activeFill, 1.24)
            : (optHov.containsMouse ? Qt.lighter(optBtn.hoverFill, 1.22) : Qt.lighter(optBtn.idleFill, 1.20))
        readonly property color faceMid: optBtn.isActive
            ? optBtn.activeFill
            : (optHov.containsMouse ? optBtn.hoverFill : optBtn.idleFill)
        readonly property color faceBot: optBtn.isActive
            ? Qt.darker(optBtn.activeFill, 1.38)
            : (optHov.containsMouse ? Qt.darker(optBtn.hoverFill, 1.38) : Qt.darker(optBtn.idleFill, 1.42))

        width: host.isWindowHost ? host.dockOptionW : host.pillSize
        height: host.isWindowHost ? host.dockBtnH : host.pillSize

        // Grounded drop shadow beneath carved key
        Rectangle {
            anchors.fill: parent
            anchors.topMargin: optHov.pressed ? 0 : 2
            anchors.bottomMargin: optHov.pressed ? 0 : -2
            radius: host.isWindowHost ? Math.max(7, Math.round(9 * host.dockFitScale)) : (host.pillSize * 0.5)
            color: "#6a080402"
        }

        // Tactile 3D beveled timber/brass cap (presses down 1px on click!)
        Rectangle {
            id: cap
            anchors.fill: parent
            anchors.topMargin: optHov.pressed ? 1 : 0
            anchors.bottomMargin: optHov.pressed ? -1 : 0
            radius: host.isWindowHost ? Math.max(7, Math.round(9 * host.dockFitScale)) : (host.pillSize * 0.5)
            border.width: 1
            border.color: (optHov.containsMouse || optBtn.isActive) ? optBtn.activeBorder : optBtn.idleBorder

            gradient: Gradient {
                GradientStop { position: 0.0; color: optBtn.faceTop }
                GradientStop { position: 0.52; color: optBtn.faceMid }
                GradientStop { position: 1.0; color: optBtn.faceBot }
            }

            // Soft top specular bevel highlight (warm brass/wood sheen)
            Rectangle {
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.margins: 2
                height: Math.max(2, Math.round(parent.height * 0.34))
                radius: Math.max(4, parent.radius - 2)
                gradient: Gradient {
                    GradientStop { position: 0.0; color: optBtn.isActive ? "#48fff0cc" : "#2affebc8" }
                    GradientStop { position: 1.0; color: "#00ffebc8" }
                }
            }

            // Inner bottom bevel shade for carved depth
            Rectangle {
                anchors.fill: parent
                anchors.margins: 1
                radius: Math.max(5, parent.radius - 1)
                color: "transparent"
                border.width: 1
                border.color: optBtn.isActive ? "#38ffd896" : "#220a0502"
            }

            Column {
                anchors.centerIn: parent
                spacing: host.dockTallTiles ? 2 : 0

                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: optBtn.iconText
                    color: (optHov.containsMouse || optBtn.isActive) ? "#fff8ec" : "#e4d0ba"
                    opacity: optBtn.dimmed ? 0.42 : 1.0
                    font.pixelSize: host.isWindowHost
                        ? Math.max(10, Math.round(((host.dockTallTiles ? 16 : 13) + optBtn.iconBump) * host.dockFitScale))
                        : (host.pillFont + optBtn.iconBump)
                }

                Text {
                    visible: host.dockTallTiles && optBtn.tileLabel.length > 0
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: optBtn.tileLabel
                    color: (optHov.containsMouse || optBtn.isActive) ? "#fff2df" : "#cbb49c"
                    opacity: optBtn.dimmed ? 0.55 : 0.92
                    font.family: Theme.font
                    font.pixelSize: Math.max(8, Math.round(9 * host.dockFitScale))
                    font.bold: optBtn.isActive
                }
            }
        }

        // Small corner badge (e.g. "+3h" when future weather forecast is active)
        Rectangle {
            visible: optBtn.badgeText.length > 0
            anchors.top: parent.top
            anchors.right: parent.right
            anchors.topMargin: host.isWindowHost ? 2 : -2
            anchors.rightMargin: host.isWindowHost ? 2 : -3
            width: badgeLbl.implicitWidth + 5
            height: host.isWindowHost ? 12 : 10
            radius: height * 0.5
            color: "#d82c5884"
            border.width: 1
            border.color: "#c098cef8"

            Text {
                id: badgeLbl
                anchors.centerIn: parent
                text: optBtn.badgeText
                color: "#eef8ff"
                font.family: Theme.font
                font.pixelSize: host.isWindowHost ? 8 : 7
                font.bold: true
            }
        }

        // Crisp hover tooltip above icon buttons in fullscreen dock
        Rectangle {
            visible: host.isWindowHost && optHov.containsMouse && optBtn.tileLabel.length > 0
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.top
            anchors.bottomMargin: 8
            width: tipLbl.implicitWidth + 14
            height: 20
            radius: 6
            color: "#ea140e0a"
            border.width: 1
            border.color: "#88c8a274"
            z: 200

            Text {
                id: tipLbl
                anchors.centerIn: parent
                text: optBtn.tileLabel
                color: "#fff2df"
                font.family: Theme.font
                font.pixelSize: 10
                font.bold: true
            }
        }

        MouseArea {
            id: optHov
            anchors.fill: parent
            hoverEnabled: true
            acceptedButtons: Qt.LeftButton | Qt.RightButton
            cursorShape: Qt.PointingHandCursor
            onClicked: function(mouse) {
                if (mouse.button === Qt.RightButton || (mouse.modifiers & Qt.ShiftModifier)) {
                    optBtn.altClicked();
                } else {
                    optBtn.clicked();
                }
            }
        }
    }

    // Single zero-drain lazy Loader — ONLY the active village exists in memory!
    // In fullscreen (Option C), strictly sits above the dedicated Timber & Brass dock bar (zero overlap!).
    Loader {
        id: sceneLoader
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.bottomMargin: host.isWindowHost ? host.fullscreenDockHeight : 0
        focus: host.activeHost && host.possessVagrant
        active: host.activeHost && !host._reloadingScene
        sourceComponent: {
            if (host.currentVillage === "elven") return elvenComp;
            if (host.currentVillage === "undercanopy") return underCanopyComp;
            if (host.currentVillage === "duskhollow") return duskhollowComp;
            if (host.currentVillage === "kragdur") return kragdurComp;
            if (host.currentVillage === "vilewick") return vilewickComp;
            if (host.currentVillage === "mrglmire") return mrglmireComp;
            return mainComp;
        }
        onLoaded: {
            if (host._pendingRestoreCamera && item) {
                var cam = host._pendingRestoreCamera;
                host._pendingRestoreCamera = null;
                if (cam.overviewMode) {
                    item.overviewMode = true;
                } else {
                    if (cam.zoomLevel !== undefined && cam.zoomLevel > 1.02) {
                        item.zoomLevel = cam.zoomLevel;
                        item._lastCloseZoom = cam.zoomLevel;
                    }
                    item.panTo(cam.cameraX, cam.cameraY);
                }
            } else if ((host.isWindowHost || host.openRealmInAllView) && item) {
                item.overviewMode = true;
            }
            if (host.possessVagrant && item) Qt.callLater(function() { if (item) item.forceActiveFocus(); });
        }
    }

    Component {
        id: mainComp
        VillageScene {
            anchors.fill: parent
            bottomHudInset: 0
            freeGamesService: host.gamesService
            weatherService: host.weatherService
            newsService: host.newsService
            travelService: host.travelService
            pcHealthService: host.pcHealthService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onCartographerMapClicked: worldMapModal.open = true
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
            onTravelToUnderCanopy: host.switchVillageRequested("undercanopy", host.isWindowHost)
        }
    }

    Component {
        id: elvenComp
        ElvenScene {
            anchors.fill: parent
            bottomHudInset: 0
            freeGamesService: host.gamesService
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            pcHealthService: host.pcHealthService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToUnderCanopy: host.switchVillageRequested("undercanopy", host.isWindowHost)
        }
    }

    Component {
        id: underCanopyComp
        UnderCanopyScene {
            anchors.fill: parent
            bottomHudInset: 0
            freeGamesService: host.gamesService
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            pcHealthService: host.pcHealthService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    Component {
        id: duskhollowComp
        DuskhollowScene {
            anchors.fill: parent
            bottomHudInset: 0
            freeGamesService: host.gamesService
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            pcHealthService: host.pcHealthService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    Component {
        id: kragdurComp
        KragdurScene {
            anchors.fill: parent
            bottomHudInset: 0
            freeGamesService: host.gamesService
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            pcHealthService: host.pcHealthService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showMineInterior: host.showMineInterior
            showBubbles: host.showBubbles
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onToggleMineInteriorRequested: host.toggleMineInteriorRequested()
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    Component {
        id: vilewickComp
        VilewickScene {
            anchors.fill: parent
            bottomHudInset: 0
            freeGamesService: host.gamesService
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            pcHealthService: host.pcHealthService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    Component {
        id: mrglmireComp
        MrglmireScene {
            anchors.fill: parent
            bottomHudInset: 0
            freeGamesService: host.gamesService
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            pcHealthService: host.pcHealthService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    // ── Option C: Dedicated Hand-Carved Timber & Hammered-Brass Fullscreen Dock ──
    // Strictly below the village viewport (sceneLoader ends at fullscreenDockBackdrop.top) — never overlaps or turns see-through!
    Rectangle {
        id: fullscreenDockBackdrop
        visible: host.isWindowHost
        x: 0
        y: host.dockTopY
        width: host.width
        height: host.fullscreenDockHeight
        z: 100

        HoverHandler { id: dockHover }

        // Rich carved dark-walnut timber plank gradient
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#3c281a" }
            GradientStop { position: 0.14; color: "#2d1d13" }
            GradientStop { position: 0.72; color: "#21140d" }
            GradientStop { position: 1.0; color: "#150c07" }
        }

        // Triple-layered forged brass molding along the top seam
        Rectangle {
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.right: parent.right
            height: 1
            color: "#deb87a"
        }
        Rectangle {
            anchors.top: parent.top
            anchors.topMargin: 1
            anchors.left: parent.left
            anchors.right: parent.right
            height: 1
            color: "#865e34"
        }
        Rectangle {
            anchors.top: parent.top
            anchors.topMargin: 2
            anchors.left: parent.left
            anchors.right: parent.right
            height: 3
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#90080402" }
                GradientStop { position: 1.0; color: "#00080402" }
            }
        }

        // Subtle warm bottom catch-light lip
        Rectangle {
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.right: parent.right
            height: 1
            color: "#28ffdcb0"
        }

        // Decorative hammered brass corner studs on left & right timber ends
        Repeater {
            model: [
                { rx: 6, ry: 8 },
                { rx: 6, ry: -12 },
                { rx: -10, ry: 8 },
                { rx: -10, ry: -12 }
            ]
            delegate: Rectangle {
                required property var modelData
                x: modelData.rx >= 0 ? modelData.rx : (fullscreenDockBackdrop.width + modelData.rx)
                y: modelData.ry >= 0 ? modelData.ry : (fullscreenDockBackdrop.height + modelData.ry)
                width: 4
                height: 4
                radius: 2
                color: "#c8a064"
                border.width: 1
                border.color: "#52361c"
            }
        }

        // Absorb stray clicks on the timber bar
        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.LeftButton
            onClicked: {
                host.weatherPopupOpen = false;
                host.updatePopupOpen = false;
                host.settingsPopupOpen = false;
            }
        }
    }

    // ── Responsive Center Positioning for Middle Group in Fullscreen Dock ──
    readonly property real midTotalW: optionsRow.width + host.dockGap + weatherBadge.width
    readonly property real midStartX: {
        var minX = districtBar.x + districtBar.width + 10;
        var maxX = realmBar.x - host.midTotalW - 10;
        var idealX = (host.width - host.midTotalW) * 0.5;
        if (maxX <= minX) return minX;
        return Math.max(minX, Math.min(maxX, idealX));
    }

    // Recessed carved dark-oak & brass tray framing the center controls + weather badge in fullscreen
    Rectangle {
        visible: host.isWindowHost
        x: host.midStartX - Math.round(8 * host.dockFitScale)
        y: host.dockTopY + (host.fullscreenDockHeight - height) * 0.5 + 1
        width: host.midTotalW + Math.round(16 * host.dockFitScale)
        height: host.dockBtnH + Math.round(10 * host.dockFitScale)
        radius: Math.max(9, Math.round(13 * host.dockFitScale))
        border.width: 1
        border.color: "#866038"
        z: 103

        gradient: Gradient {
            GradientStop { position: 0.0; color: "#150c07" }
            GradientStop { position: 0.35; color: "#1f130c" }
            GradientStop { position: 1.0; color: "#2b1c12" }
        }

        // Recessed top inner shadow + warm bottom bevel highlight
        Rectangle {
            anchors.fill: parent
            anchors.margins: 1
            radius: Math.max(8, parent.radius - 1)
            color: "transparent"
            border.width: 1
            border.color: "#34ffdfb4"
        }
    }

    // ── Unified Options Row (ALL Villages, EXACT Order!) ──
    // 1. Pause  2. Reload  3. Fullscreen  4. Villagers  5. Speech  6. Shade  7. Possession
    // 8. Weather (0h..+8h slider)  9. Roof  10. Village-Specific  11. Settings  12. Update
    Row {
        id: optionsRow
        x: host.isWindowHost ? host.midStartX : host.hudMargin
        y: host.isWindowHost
            ? (host.dockTopY + (host.fullscreenDockHeight - height) * 0.5 + 1)
            : host.hudMargin
        spacing: host.isWindowHost ? Math.max(3, Math.round(5 * host.dockFitScale)) : Math.max(3, Math.round(5 * host.cardFitScale))
        z: 105
        opacity: host.isWindowHost
            ? 1.0
            : ((optRowHover.hovered || host.settingsPopupOpen || host.weatherPopupOpen) ? Math.max(host.hudBaseOpacity, 0.96) : host.hudBaseOpacity)
        Behavior on opacity { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }

        HoverHandler { id: optRowHover }

        // 1. Pause / Play
        OptionBtn {
            iconText: (host.powerService && host.powerService.running) ? "⏸" : "▶"
            tileLabel: (host.powerService && host.powerService.running) ? "Pause" : "Play"
            isActive: !(host.powerService && host.powerService.running)
            onClicked: if (host.powerService) host.powerService.toggleRunning()
        }

        // 2. Reload Village (Left-click = instant in-process reload; Right/Shift-click = full QML/shell reload)
        OptionBtn {
            iconText: "↻"
            tileLabel: "Reload"
            iconBump: 1
            onClicked: host.reloadWidgetRequested()
            onAltClicked: host.hardReloadWidgetRequested()
        }

        // 3. Fullscreen / Collapse Window
        OptionBtn {
            iconText: host.isWindowHost ? "🗗" : "⛶"
            tileLabel: host.isWindowHost ? "Widget" : "Full"
            iconBump: 1
            onClicked: host.toggleWindowedRequested()
        }

        // 4. Villagers Roster Modal
        OptionBtn {
            iconText: "👥"
            tileLabel: "Folk"
            isActive: villagersModal.open
            onClicked: {
                host.weatherPopupOpen = false;
                host.settingsPopupOpen = false;
                host.updatePopupOpen = false;
                villagersModal.open = !villagersModal.open;
            }
        }

        // 5. Speech Bubbles Toggle
        OptionBtn {
            iconText: "💬"
            tileLabel: "Speech"
            isActive: host.showBubbles
            activeFill: host.isWindowHost ? "#76261b13" : "#78140e0a"
            activeBorder: host.isWindowHost ? "#88c8a274" : "#55d4af7e"
            dimmed: !host.showBubbles
            onClicked: host.toggleBubblesRequested()
        }

        // 6. Possess Guide/Vagrant
        OptionBtn {
            iconText: "🎮"
            tileLabel: "Walk"
            isActive: host.possessVagrant
            activeFill: "#94285436"
            activeBorder: "#a888e296"
            onClicked: host.togglePossessRequested()
        }

        // 7. Weather Forecast Button (compact card pill; in fullscreen the clickable Weather Badge replaces it cleanly!)
        OptionBtn {
            id: weatherOptionBtn
            visible: !host.isWindowHost
            iconText: host.activeWeatherGlyph
            tileLabel: host.activeWeatherOffset > 0 ? ("+" + host.activeWeatherOffset + "h") : "Weather"
            badgeText: (!host.dockTallTiles && host.activeWeatherOffset > 0) ? ("+" + host.activeWeatherOffset) : ""
            isActive: host.weatherPopupOpen || host.activeWeatherOffset > 0 || !!(host.weatherService && host.weatherService.forceSnow)
            activeFill: "#8c284c6e"
            activeBorder: "#a898cef8"
            onClicked: {
                host.settingsPopupOpen = false;
                host.updatePopupOpen = false;
                host.weatherPopupOpen = !host.weatherPopupOpen;
            }
        }

        // 8. Roofs Cutaway Toggle (hidden for underground realms)
        OptionBtn {
            visible: !host.realmMeta.isUnderground
            iconText: "🏠"
            tileLabel: "Roofs"
            isActive: host.showRoofs
            onClicked: host.toggleRoofsRequested()
        }

        // 8b. Smite Toggle (throw lightning, start fires, trigger bucket brigade & 60s repairs!)
        OptionBtn {
            iconText: "⚡"
            tileLabel: "Smite"
            isActive: host.smiteMode
            activeFill: "#8c2b4a78"
            activeBorder: "#c890d8ff"
            onClicked: host.smiteMode = !host.smiteMode
        }

        // 9. Village-Specific Buttons (Mountain Interior Cutaway in 5th village — Kragdûr)
        OptionBtn {
            visible: !!host.realmMeta.hasMineCutaway
            iconText: "⛰"
            tileLabel: "Mines"
            isActive: host.showMineInterior
            onClicked: host.toggleMineInteriorRequested()
        }

        // 10. Concise Settings (UI Size, Transparency, Bubbles, Zoom, Shade, Update, Quit)
        OptionBtn {
            id: settingsOptionBtn
            iconText: "⚙"
            tileLabel: "Settings"
            badgeText: (host._host && host._host.updateAvailable) ? "!" : ""
            iconBump: 1
            isActive: host.settingsPopupOpen || host.updatePopupOpen
            activeFill: "#8c4a3420"
            activeBorder: (host._host && host._host.updateAvailable) ? "#c888e8a2" : "#c8e4c288"
            onClicked: {
                host.weatherPopupOpen = false;
                host.updatePopupOpen = false;
                host.settingsPopupOpen = !host.settingsPopupOpen;
            }
        }
    }

    // ── Weather Badge (Carved Brass-Rimmed Sky Plaque in Both Card & Fullscreen!) ──
    Rectangle {
        id: weatherBadge
        x: host.isWindowHost
            ? (optionsRow.x + optionsRow.width + host.dockGap)
            : (host.width - width - host.hudMargin)
        y: host.isWindowHost
            ? (host.dockTopY + (host.fullscreenDockHeight - height) * 0.5 + 1)
            : host.hudMargin
        z: 105
        opacity: host.isWindowHost
            ? 1.0
            : ((wbHov.containsMouse || host.weatherPopupOpen) ? Math.max(host.hudBaseOpacity, 0.96) : host.hudBaseOpacity)
        Behavior on opacity { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }
        width: host.isWindowHost
            ? Math.max(Math.round((host.dockTallTiles ? 82 : 64) * host.dockFitScale), weatherBadgeCol.implicitWidth + Math.round((host.dockTallTiles ? 18 : 16) * host.dockFitScale))
            : (weatherBadgeCol.implicitWidth + Math.round(16 * host.cardFitScale))
        height: host.isWindowHost ? host.dockBtnH : host.cardBarH
        radius: host.isWindowHost ? Math.max(7, Math.round(9 * host.dockFitScale)) : (height * 0.5)
        border.width: 1
        border.color: (wbHov.containsMouse || host.weatherPopupOpen || host.activeWeatherOffset > 0)
            ? "#b498cef8"
            : (host.isWindowHost ? "#8c663e" : "#70845e3c")

        gradient: Gradient {
            GradientStop {
                position: 0.0
                color: (wbHov.containsMouse || host.weatherPopupOpen) ? "#3b5f84" : (host.isWindowHost ? "#483121" : "#cc322217")
            }
            GradientStop {
                position: 0.55
                color: (wbHov.containsMouse || host.weatherPopupOpen) ? "#274464" : (host.isWindowHost ? "#312015" : "#cc20150e")
            }
            GradientStop {
                position: 1.0
                color: (wbHov.containsMouse || host.weatherPopupOpen) ? "#1a2f46" : (host.isWindowHost ? "#20140d" : "#cc150d08")
            }
        }

        // Top specular bevel highlight
        Rectangle {
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.margins: 2
            height: Math.max(2, Math.round(parent.height * 0.34))
            radius: Math.max(3, parent.radius - 2)
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#2effebc8" }
                GradientStop { position: 1.0; color: "#00ffebc8" }
            }
        }

        Column {
            id: weatherBadgeCol
            anchors.centerIn: parent
            spacing: host.dockTallTiles ? 2 : 0

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: host.realmMeta.isUnderground
                    ? (host.dockTallTiles ? "🕯️ Dry" : "🕯️ Underground · Dry")
                    : (host.weatherService ? host.weatherService.weatherBadge : "")
                color: "#efe0ce"
                font.family: Theme.font
                font.pixelSize: host.isWindowHost ? Math.max(8, Math.round((host.dockTallTiles ? 12 : 10) * host.dockFitScale)) : host.cardBadgeFont
                font.bold: true
            }

            Text {
                visible: host.dockTallTiles
                anchors.horizontalCenter: parent.horizontalCenter
                text: host.realmMeta.isUnderground
                    ? "Underground"
                    : (host.weatherService ? host.weatherService.activeForecastTimeLabel : "Now")
                color: host.activeWeatherOffset > 0 ? "#a8d8ff" : "#bfa88e"
                font.family: Theme.font
                font.pixelSize: Math.max(7, Math.round(8 * host.dockFitScale))
                font.bold: host.activeWeatherOffset > 0
            }
        }

        MouseArea {
            id: wbHov
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                host.settingsPopupOpen = false;
                host.updatePopupOpen = false;
                host.weatherPopupOpen = !host.weatherPopupOpen;
            }
        }
    }

    // ── Basic 5 Camera Options (Carved Oak & Brass Recessed Plaque, Minimizable!) ──
    Rectangle {
        id: districtBar
        x: host.isWindowHost ? host.dockPadX : host.hudMargin
        y: host.isWindowHost
            ? (host.dockTopY + (host.fullscreenDockHeight - height) * 0.5 + 1)
            : (host.height - height - host.hudMargin)
        z: 105
        clip: true
        opacity: host.isWindowHost
            ? 1.0
            : (districtHover.hovered ? Math.max(host.hudBaseOpacity, 0.96) : host.hudBaseOpacity)
        Behavior on opacity { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }
        width: host.cameraBarCollapsed
            ? (host.isWindowHost ? (host.dockBtnH + Math.round(10 * host.dockFitScale)) : (host.cardBarH + Math.round(8 * host.cardFitScale)))
            : (host.isWindowHost ? (districtRow.implicitWidth + Math.round(12 * host.dockFitScale)) : (districtRow.implicitWidth + Math.round(12 * host.cardFitScale)))
        Behavior on width { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
        height: host.isWindowHost ? (host.dockBtnH + Math.round(10 * host.dockFitScale)) : host.cardBarH
        radius: host.isWindowHost ? Math.max(9, Math.round(13 * host.dockFitScale)) : (height * 0.5)
        border.width: 1
        border.color: host.isWindowHost ? "#866038" : "#68845e3c"

        gradient: Gradient {
            GradientStop { position: 0.0; color: host.isWindowHost ? "#150c07" : "#cc281b12" }
            GradientStop { position: 0.5; color: host.isWindowHost ? "#20140d" : "#cc1d130d" }
            GradientStop { position: 1.0; color: host.isWindowHost ? "#2b1c12" : "#cc140c08" }
        }

        // Subtle warm inner bevel trim
        Rectangle {
            anchors.fill: parent
            anchors.margins: 1
            radius: Math.max(6, parent.radius - 1)
            color: "transparent"
            border.width: 1
            border.color: host.isWindowHost ? "#2effdfb4" : "#22ffdfb4"
        }

        HoverHandler { id: districtHover }

        Row {
            id: districtRow
            anchors.verticalCenter: parent.verticalCenter
            anchors.left: parent.left
            anchors.leftMargin: host.cameraBarCollapsed
                ? Math.round((districtBar.width - districtToggleBtn.width) * 0.5)
                : (host.isWindowHost ? Math.round(5 * host.dockFitScale) : Math.round(6 * host.cardFitScale))
            spacing: host.isWindowHost ? Math.max(2, Math.round(3 * host.dockFitScale)) : Math.max(2, Math.round(4 * host.cardFitScale))

            // Corner collapse / expand toggle (stays in the exact same bottom-left spot!)
            Rectangle {
                id: districtToggleBtn
                width: host.isWindowHost
                    ? (host.cameraBarCollapsed ? host.dockBtnH : Math.max(18, Math.round(22 * host.dockFitScale)))
                    : (host.cameraBarCollapsed ? (host.cardChipH + Math.round(8 * host.cardFitScale)) : Math.max(13, Math.round(15 * host.cardFitScale)))
                height: host.isWindowHost ? host.dockBtnH : host.cardChipH
                radius: host.isWindowHost ? 8 : (height * 0.5)
                color: dtHov.containsMouse ? (host.isWindowHost ? "#7034251a" : "#55845e3c") : "transparent"

                Text {
                    anchors.centerIn: parent
                    text: host.cameraBarCollapsed ? "🧭" : "‹"
                    color: dtHov.containsMouse ? "#fff6e8" : "#cbb49c"
                    font.family: Theme.font
                    font.pixelSize: host.cameraBarCollapsed
                        ? (host.isWindowHost ? Math.max(10, Math.round(13 * host.dockFitScale)) : host.pillFont)
                        : (host.isWindowHost ? Math.max(10, Math.round(13 * host.dockFitScale)) : Math.max(8, Math.round(10 * host.cardFitScale)))
                    font.bold: true
                }

                MouseArea {
                    id: dtHov
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: host.toggleCameraBarCollapsedRequested()
                }
            }

            Repeater {
                model: host.cameraBarCollapsed ? [] : host.realmMeta.districts
                delegate: Rectangle {
                    required property var modelData
                    readonly property real targetCx: host.activeScene ? Math.min(modelData.cx, host.activeScene.maxCamX) : modelData.cx
                    readonly property real targetCy: host.activeScene ? Math.min(modelData.cy, host.activeScene.maxCamY) : modelData.cy
                    readonly property bool isActive: host.activeScene
                        ? (modelData.all
                            ? host.activeScene.overviewMode
                            : (!host.activeScene.overviewMode
                                && Math.abs(host.activeScene.cameraX - targetCx) < 90
                                && Math.abs(host.activeScene.cameraY - targetCy) < 90))
                        : false

                    width: host.isWindowHost ? (dLbl.implicitWidth + Math.round(12 * host.dockFitScale)) : (dLbl.implicitWidth + Math.round(8 * host.cardFitScale))
                    height: host.isWindowHost ? host.dockBtnH : host.cardChipH
                    radius: host.isWindowHost ? Math.max(6, Math.round(8 * host.dockFitScale)) : (height * 0.5)
                    border.width: isActive ? 1 : 0
                    border.color: "#f0cc8c"
                    gradient: Gradient {
                        GradientStop {
                            position: 0.0
                            color: isActive ? "#a87436" : (dHov.containsMouse ? "#5a3d26" : "transparent")
                        }
                        GradientStop {
                            position: 1.0
                            color: isActive ? "#6e461c" : (dHov.containsMouse ? "#382416" : "transparent")
                        }
                    }

                    Column {
                        anchors.centerIn: parent
                        spacing: host.dockTallTiles ? 2 : 0

                        Text {
                            visible: host.dockTallTiles
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: modelData.icon || ""
                            color: isActive ? "#fff6e8" : "#d8c4ae"
                            font.pixelSize: Math.max(10, Math.round(13 * host.dockFitScale))
                            font.bold: isActive
                        }

                        Text {
                            id: dLbl
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: modelData.label
                            color: isActive ? "#fff2df" : "#cbb49c"
                            font.family: Theme.font
                            font.pixelSize: host.isWindowHost ? Math.max(8, Math.round(10 * host.dockFitScale)) : host.cardBarFont
                            font.bold: isActive
                        }
                    }

                    MouseArea {
                        id: dHov
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            if (!host.activeScene) return;
                            if (modelData.all) host.activeScene.overviewMode = !host.activeScene.overviewMode;
                            else host.activeScene.panTo(modelData.cx, modelData.cy);
                        }
                    }
                }
            }
        }
    }

    // ── Village / Realm Switcher (Carved Oak & Brass Recessed Plaque, Minimizable!) ──
    Rectangle {
        id: realmBar
        x: host.width - width - (host.isWindowHost ? host.dockPadX : host.hudMargin)
        y: host.isWindowHost
            ? (host.dockTopY + (host.fullscreenDockHeight - height) * 0.5 + 1)
            : (host.height - height - host.hudMargin)
        z: 105
        clip: true
        opacity: host.isWindowHost
            ? 1.0
            : (realmHover.hovered ? Math.max(host.hudBaseOpacity, 0.96) : host.hudBaseOpacity)
        Behavior on opacity { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }
        width: host.realmBarCollapsed
            ? (host.isWindowHost ? (host.dockBtnH + Math.round(10 * host.dockFitScale)) : (host.cardBarH + Math.round(8 * host.cardFitScale)))
            : (host.isWindowHost ? (realmRow.implicitWidth + Math.round(12 * host.dockFitScale)) : (realmRow.implicitWidth + Math.round(12 * host.cardFitScale)))
        Behavior on width { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
        height: host.isWindowHost ? (host.dockBtnH + Math.round(10 * host.dockFitScale)) : host.cardBarH
        radius: host.isWindowHost ? Math.max(9, Math.round(13 * host.dockFitScale)) : (height * 0.5)
        border.width: 1
        border.color: host.isWindowHost ? "#866038" : "#68845e3c"

        gradient: Gradient {
            GradientStop { position: 0.0; color: host.isWindowHost ? "#150c07" : "#cc281b12" }
            GradientStop { position: 0.5; color: host.isWindowHost ? "#20140d" : "#cc1d130d" }
            GradientStop { position: 1.0; color: host.isWindowHost ? "#2b1c12" : "#cc140c08" }
        }

        // Subtle warm inner bevel trim
        Rectangle {
            anchors.fill: parent
            anchors.margins: 1
            radius: Math.max(6, parent.radius - 1)
            color: "transparent"
            border.width: 1
            border.color: host.isWindowHost ? "#2effdfb4" : "#22ffdfb4"
        }

        HoverHandler { id: realmHover }

        Row {
            id: realmRow
            anchors.verticalCenter: parent.verticalCenter
            anchors.right: parent.right
            anchors.rightMargin: host.realmBarCollapsed
                ? Math.round((realmBar.width - realmToggleBtn.width) * 0.5)
                : (host.isWindowHost ? Math.round(5 * host.dockFitScale) : Math.round(6 * host.cardFitScale))
            spacing: host.isWindowHost ? Math.max(2, Math.round(3 * host.dockFitScale)) : Math.max(2, Math.round(4 * host.cardFitScale))

            Repeater {
                model: host.realmBarCollapsed ? [] : Config.REALMS
                delegate: Rectangle {
                    required property var modelData
                    readonly property bool isActive: host.currentVillage === modelData.id
                    readonly property string shortLabel: modelData.id === "undercanopy" ? "Canopy"
                        : (modelData.id === "duskhollow" ? "Dusk"
                        : (modelData.id === "mrglmire" ? "Cove"
                        : (modelData.id === "main" ? "Village" : modelData.label)))

                    width: rLbl.implicitWidth + (host.isWindowHost ? Math.round(12 * host.dockFitScale) : Math.round(8 * host.cardFitScale))
                    height: host.isWindowHost ? host.dockBtnH : host.cardChipH
                    radius: host.isWindowHost ? Math.max(6, Math.round(8 * host.dockFitScale)) : (height * 0.5)
                    border.width: isActive ? 1 : 0
                    border.color: "#f0cc8c"
                    gradient: Gradient {
                        GradientStop {
                            position: 0.0
                            color: isActive ? "#a87436" : (rHov.containsMouse ? "#5a3d26" : "transparent")
                        }
                        GradientStop {
                            position: 1.0
                            color: isActive ? "#6e461c" : (rHov.containsMouse ? "#382416" : "transparent")
                        }
                    }

                    Text {
                        id: rLbl
                        anchors.centerIn: parent
                        text: ((host.isWindowHost && host.dockCompactRealmLabels) || (!host.isWindowHost && host.width < 680)) ? shortLabel : modelData.label
                        color: isActive ? "#fff2df" : "#cbb49c"
                        font.family: Theme.font
                        font.pixelSize: host.isWindowHost ? Math.max(8, Math.round(10.5 * host.dockFitScale)) : host.cardBarFont
                        font.bold: isActive
                    }

                    MouseArea {
                        id: rHov
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: host.switchVillageRequested(modelData.id, host.isWindowHost)
                    }
                }
            }

            // Corner collapse / expand toggle (stays in the exact same bottom-right spot!)
            Rectangle {
                id: realmToggleBtn
                width: host.isWindowHost
                    ? (host.realmBarCollapsed ? host.dockBtnH : Math.max(18, Math.round(22 * host.dockFitScale)))
                    : (host.realmBarCollapsed ? (host.cardChipH + Math.round(8 * host.cardFitScale)) : Math.max(13, Math.round(15 * host.cardFitScale)))
                height: host.isWindowHost ? host.dockBtnH : host.cardChipH
                radius: host.isWindowHost ? 8 : (height * 0.5)
                color: rtHov.containsMouse ? (host.isWindowHost ? "#7034251a" : "#55845e3c") : "transparent"

                Text {
                    anchors.centerIn: parent
                    text: host.realmBarCollapsed ? "🗺" : "›"
                    color: rtHov.containsMouse ? "#fff6e8" : "#cbb49c"
                    font.family: Theme.font
                    font.pixelSize: host.realmBarCollapsed
                        ? (host.isWindowHost ? Math.max(10, Math.round(13 * host.dockFitScale)) : host.pillFont)
                        : (host.isWindowHost ? Math.max(10, Math.round(13 * host.dockFitScale)) : Math.max(8, Math.round(10 * host.cardFitScale)))
                    font.bold: true
                }

                MouseArea {
                    id: rtHov
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: host.toggleRealmBarCollapsedRequested()
                }
            }
        }
    }

    // ── Click-Outside Backdrop for Weather, Settings & Update Popups ──
    MouseArea {
        visible: host.weatherPopupOpen || host.updatePopupOpen || host.settingsPopupOpen
        anchors.fill: parent
        z: 145
        onClicked: {
            host.weatherPopupOpen = false;
            host.updatePopupOpen = false;
            host.settingsPopupOpen = false;
        }
    }

    // ── Weather Forecast Slider Popup (Current Time to +8 Hours in 1-Hour Increments) ──
    Rectangle {
        id: weatherPopup
        visible: host.weatherPopupOpen
        z: 150
        opacity: host.popupOpacity
        width: host.isWindowHost ? 356 : Math.min(308, host.width - 16)
        height: weatherPopupCol.implicitHeight + 22
        transformOrigin: Item.TopLeft
        scale: Math.max(0.75, Math.min(host.popupScale, (host.width - 16) / Math.max(1, width), (host.height - 20) / Math.max(1, height)))
        radius: 12
        border.width: 1
        border.color: "#b48850"
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#f4332217" }
            GradientStop { position: 0.45; color: "#f423160f" }
            GradientStop { position: 1.0; color: "#f6170e09" }
        }
        Rectangle {
            anchors.fill: parent
            anchors.margins: 2
            radius: 10
            color: "transparent"
            border.width: 1
            border.color: "#36ffdfb4"
        }

        // Anchor right above the fullscreen bottom dock, or below the compact top bar in card mode
        x: {
            var visW = width * scale;
            var anchorCenter = host.isWindowHost
                ? (weatherBadge.x + weatherBadge.width * 0.5)
                : (optionsRow.x + weatherOptionBtn.x + weatherOptionBtn.width * 0.5);
            var desired = anchorCenter - visW * 0.5;
            var pad = host.isWindowHost ? 12 : 8;
            return Math.max(pad, Math.min(host.width - visW - pad, desired));
        }
        y: host.isWindowHost
            ? Math.max(12, host.dockTopY - height * scale - 8)
            : Math.min(Math.max(8, host.height - height * scale - 8), host.hudMargin + host.pillSize + 6)

        // Prevent clicks inside popup from closing it
        MouseArea { anchors.fill: parent }

        Column {
            id: weatherPopupCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 11
            spacing: 9

            // Header: Current / Forecasted Condition + Time Offset + Close
            Item {
                width: parent.width
                height: 22

                Row {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 6

                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        text: host.activeWeatherGlyph
                        color: "#fff2df"
                        font.pixelSize: 15
                    }

                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        text: host.weatherService
                            ? (host.weatherService.currentCondition + " · " + host.weatherService.currentTemp
                               + (host.weatherService.activePrecipProb > 0 ? (" · 💧" + host.weatherService.activePrecipProb + "%") : ""))
                            : "Weather Forecast"
                        color: "#fff2df"
                        font.family: Theme.font
                        font.pixelSize: 11
                        font.bold: true
                    }
                }

                Row {
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 6

                    Rectangle {
                        anchors.verticalCenter: parent.verticalCenter
                        width: timeChipLbl.implicitWidth + 10
                        height: 18
                        radius: 9
                        color: host.activeWeatherOffset > 0 ? "#88284c6e" : "#44845e3c"
                        border.width: 1
                        border.color: host.activeWeatherOffset > 0 ? "#9098cef8" : "#60845e3c"

                        Text {
                            id: timeChipLbl
                            anchors.centerIn: parent
                            text: host.weatherService ? host.weatherService.activeForecastTimeLabel : "Now"
                            color: host.activeWeatherOffset > 0 ? "#e8f6ff" : "#efe0ce"
                            font.family: Theme.font
                            font.pixelSize: 9
                            font.bold: true
                        }
                    }

                    Rectangle {
                        anchors.verticalCenter: parent.verticalCenter
                        width: 18; height: 18; radius: 9
                        color: wpCloseHov.containsMouse ? "#88844236" : "#44302218"
                        border.width: 1; border.color: "#55845e3c"
                        Text { anchors.centerIn: parent; text: "✕"; color: "#e6d2bc"; font.pixelSize: 9; font.bold: true }
                        MouseArea { id: wpCloseHov; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: host.weatherPopupOpen = false }
                    }
                }
            }

            // Hourly forecast glyph preview strip (0h..+8h)
            Item {
                width: parent.width
                height: 18

                Repeater {
                    model: 9
                    delegate: Item {
                        required property int index
                        readonly property var slot: (host.weatherService && host.weatherService.hourlyForecast && index < host.weatherService.hourlyForecast.length)
                            ? host.weatherService.hourlyForecast[index]
                            : null
                        readonly property bool selected: host.activeWeatherOffset === index
                        x: Math.round((parent.width - 24) * (index / 8.0))
                        width: 24
                        height: 18

                        Text {
                            anchors.centerIn: parent
                            text: slot ? slot.glyph : "·"
                            color: selected ? "#fff6e5" : "#d8c4ae"
                            font.pixelSize: selected ? 13 : 10
                            opacity: selected ? 1.0 : 0.78
                        }

                        MouseArea {
                            anchors.fill: parent
                            cursorShape: Qt.PointingHandCursor
                            onClicked: if (host.weatherService) host.weatherService.setForecastOffset(index)
                        }
                    }
                }
            }

            // Interactive 0h..+8h Discrete 1-Hour Slider
            Item {
                id: sliderArea
                width: parent.width
                height: 36

                readonly property real padX: 12
                readonly property real trackW: Math.max(1, width - padX * 2)
                readonly property real frac: host.activeWeatherOffset / 8.0

                function updateFromX(mx) {
                    if (!host.weatherService) return;
                    var f = Math.max(0.0, Math.min(1.0, (mx - padX) / trackW));
                    host.weatherService.setForecastOffset(Math.round(f * 8));
                }

                // Track background
                Rectangle {
                    x: sliderArea.padX
                    y: 9
                    width: sliderArea.trackW
                    height: 4
                    radius: 2
                    color: "#55503e30"
                }

                // Active filled track
                Rectangle {
                    x: sliderArea.padX
                    y: 9
                    width: Math.round(sliderArea.trackW * sliderArea.frac)
                    height: 4
                    radius: 2
                    color: "#c898cef8"
                }

                // 9 Discrete Hour Ticks & Labels (Now, +1 .. +8)
                Repeater {
                    model: 9
                    delegate: Item {
                        required property int index
                        readonly property bool selected: host.activeWeatherOffset === index
                        readonly property bool passed: index <= host.activeWeatherOffset
                        x: Math.round(sliderArea.padX + sliderArea.trackW * (index / 8.0)) - 14
                        y: 0
                        width: 28
                        height: 36

                        Rectangle {
                            anchors.horizontalCenter: parent.horizontalCenter
                            y: 7
                            width: selected ? 10 : 6
                            height: selected ? 10 : 6
                            radius: width * 0.5
                            color: selected ? "#fff4dc" : (passed ? "#98cef8" : "#70845e3c")
                            border.width: selected ? 2 : 0
                            border.color: "#4a8ac8"
                        }

                        Text {
                            anchors.horizontalCenter: parent.horizontalCenter
                            y: 21
                            text: index === 0 ? "Now" : ("+" + index + "h")
                            color: selected ? "#fff2df" : "#a8927c"
                            font.family: Theme.font
                            font.pixelSize: 8
                            font.bold: selected
                        }
                    }
                }

                // Draggable thumb highlight
                Rectangle {
                    x: Math.round(sliderArea.padX + sliderArea.trackW * sliderArea.frac) - 7
                    y: 4
                    width: 14
                    height: 14
                    radius: 7
                    color: "#fff6e5"
                    border.width: 2
                    border.color: "#76b8f2"
                }

                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onPressed: function(mouse) { sliderArea.updateFromX(mouse.x); }
                    onPositionChanged: function(mouse) { if (pressed) sliderArea.updateFromX(mouse.x); }
                }
            }

            // Footer: Reset to Now + Force Snow override (+ underground note if applicable)
            Item {
                width: parent.width
                height: 22

                Rectangle {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    width: nowBtnLbl.implicitWidth + 14
                    height: 20
                    radius: 10
                    color: host.activeWeatherOffset > 0
                        ? (nowHov.containsMouse ? "#98845e3c" : "#68845e3c")
                        : "#3030241a"
                    border.width: 1
                    border.color: host.activeWeatherOffset > 0 ? "#a0d4af7e" : "#30845e3c"

                    Text {
                        id: nowBtnLbl
                        anchors.centerIn: parent
                        text: "↺ Current Time"
                        color: host.activeWeatherOffset > 0 ? "#fff2df" : "#8c7a68"
                        font.family: Theme.font
                        font.pixelSize: 9
                        font.bold: host.activeWeatherOffset > 0
                    }

                    MouseArea {
                        id: nowHov
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: if (host.weatherService) host.weatherService.setForecastOffset(0)
                    }
                }

                Rectangle {
                    visible: !host.realmMeta.isUnderground
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    width: snowToggleLbl.implicitWidth + 14
                    height: 20
                    radius: 10
                    color: (host.weatherService && host.weatherService.forceSnow)
                        ? "#90284c6e"
                        : (snowHov.containsMouse ? "#60284c6e" : "#401e1610")
                    border.width: 1
                    border.color: (host.weatherService && host.weatherService.forceSnow) ? "#9098cef8" : "#45845e3c"

                    Text {
                        id: snowToggleLbl
                        anchors.centerIn: parent
                        text: "❄ Force Snow"
                        color: (host.weatherService && host.weatherService.forceSnow) ? "#eaf6ff" : "#b8c8d8"
                        font.family: Theme.font
                        font.pixelSize: 9
                        font.bold: !!(host.weatherService && host.weatherService.forceSnow)
                    }

                    MouseArea {
                        id: snowHov
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: if (host.weatherService) host.weatherService.forceSnow = !host.weatherService.forceSnow
                    }
                }

                Text {
                    visible: !!host.realmMeta.isUnderground
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    text: "🕯️ Underground (sky hidden)"
                    color: "#9c8874"
                    font.family: Theme.font
                    font.pixelSize: 8
                }
            }

            // Unified Lunar Cycle & Sun Arc strip (visible across ALL 6 villages!)
            Rectangle {
                visible: !!host.weatherService
                width: parent.width
                height: 22
                radius: 6
                color: (host.weatherService && host.weatherService.isFullMoon) ? "#442c3448" : "#341e1610"
                border.width: 1
                border.color: (host.weatherService && host.weatherService.isFullMoon) ? "#88b8d4ff" : "#44845e3c"

                Text {
                    anchors.centerIn: parent
                    width: parent.width - 12
                    horizontalAlignment: Text.AlignHCenter
                    elide: Text.ElideRight
                    text: host.weatherService ? host.weatherService.celestialSummary : ""
                    color: (host.weatherService && host.weatherService.isFullMoon) ? "#e8f2ff" : "#dfd0bc"
                    font.family: Theme.font
                    font.pixelSize: 9
                    font.bold: !!(host.weatherService && host.weatherService.isFullMoon)
                }
            }

            // Standalone Weather City Picker (works on Windows, Linux, and Hyprland Layer-Shell!)
            Item {
                visible: !!host._host && !host.realmMeta.isUnderground
                width: parent.width
                height: 24

                Rectangle {
                    anchors.left: parent.left
                    anchors.right: citySetBtn.left
                    anchors.rightMargin: 6
                    anchors.verticalCenter: parent.verticalCenter
                    height: 22
                    radius: 6
                    color: "#441c140e"
                    border.width: 1
                    border.color: cityInput.activeFocus ? "#b8e4c288" : "#55845e3c"

                    TextInput {
                        id: cityInput
                        anchors.fill: parent
                        anchors.leftMargin: 7
                        anchors.rightMargin: 7
                        verticalAlignment: TextInput.AlignVCenter
                        text: host._host ? host._host.weatherLocationName : ""
                        color: "#efe0ce"
                        selectionColor: "#88845e3c"
                        font.family: Theme.font
                        font.pixelSize: 10
                        clip: true
                        onAccepted: if (host._host && text.trim().length > 0) host._host.searchWeatherCity(text.trim())
                    }
                }

                Rectangle {
                    id: citySetBtn
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    width: citySetLbl.implicitWidth + 14
                    height: 22
                    radius: 6
                    color: citySetHov.containsMouse ? "#884a3622" : "#55281c14"
                    border.width: 1
                    border.color: "#78845e3c"

                    Text {
                        id: citySetLbl
                        anchors.centerIn: parent
                        text: "Set City"
                        color: "#efe0ce"
                        font.family: Theme.font
                        font.pixelSize: 9
                        font.bold: true
                    }

                    MouseArea {
                        id: citySetHov
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: if (host._host && cityInput.text.trim().length > 0) host._host.searchWeatherCity(cityInput.text.trim())
                    }
                }
            }
        }
    }

    // ── Update Popover (Windows & Linux Standalone Self-Updater — Card & Fullscreen) ──
    Rectangle {
        id: updatePopup
        visible: host.updatePopupOpen && !!host._host
        z: 150
        opacity: host.popupOpacity
        width: host.isWindowHost ? 340 : Math.min(316, host.width - 16)
        height: updatePopupCol.implicitHeight + 22
        transformOrigin: Item.TopLeft
        scale: Math.max(0.75, Math.min(host.popupScale, (host.width - 16) / Math.max(1, width), (host.height - 20) / Math.max(1, height)))
        radius: 12
        border.width: 1
        border.color: (host._host && host._host.updateAvailable) ? "#a888e8a2" : "#b48850"
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#f4332217" }
            GradientStop { position: 0.45; color: "#f423160f" }
            GradientStop { position: 1.0; color: "#f6170e09" }
        }
        Rectangle {
            anchors.fill: parent
            anchors.margins: 2
            radius: 10
            color: "transparent"
            border.width: 1
            border.color: "#36ffdfb4"
        }

        x: {
            var visW = width * scale;
            var anchorCenter = optionsRow.x + settingsOptionBtn.x + settingsOptionBtn.width * 0.5;
            var desired = anchorCenter - visW * 0.5;
            var pad = host.isWindowHost ? 12 : 8;
            return Math.max(pad, Math.min(host.width - visW - pad, desired));
        }
        y: host.isWindowHost
            ? Math.max(12, host.dockTopY - height * scale - 8)
            : Math.min(Math.max(8, host.height - height * scale - 8), host.hudMargin + host.pillSize + 6)

        MouseArea { anchors.fill: parent }

        Column {
            id: updatePopupCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 11
            spacing: 9

            Item {
                width: parent.width
                height: 22

                Row {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 6

                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        text: "⬇ Widgetwick Updates"
                        color: "#fff2df"
                        font.family: Theme.font
                        font.pixelSize: 12
                        font.bold: true
                    }

                    Rectangle {
                        anchors.verticalCenter: parent.verticalCenter
                        width: verLbl.implicitWidth + 10
                        height: 16
                        radius: 8
                        color: "#44845e3c"
                        border.width: 1
                        border.color: "#70c8a274"
                        Text {
                            id: verLbl
                            anchors.centerIn: parent
                            text: host._host ? ("v" + host._host.appVersion) : ""
                            color: "#e8cfa8"
                            font.family: Theme.font
                            font.pixelSize: 9
                            font.bold: true
                        }
                    }
                }

                Rectangle {
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    width: 20
                    height: 20
                    radius: 10
                    color: upCloseHov.containsMouse ? "#55845e3c" : "#22845e3c"
                    Text {
                        anchors.centerIn: parent
                        text: "✕"
                        color: "#e6d2bc"
                        font.pixelSize: 10
                    }
                    MouseArea {
                        id: upCloseHov
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: host.updatePopupOpen = false
                    }
                }
            }

            Text {
                width: parent.width
                wrapMode: Text.WordWrap
                text: host._host ? host._host.updateStatusText : ""
                color: (host._host && host._host.updateAvailable) ? "#a8f2b8" : "#d8c4ae"
                font.family: Theme.font
                font.pixelSize: 11
            }

            // Progress Bar while downloading
            Rectangle {
                visible: !!(host._host && host._host.updateInstalling)
                width: parent.width
                height: 8
                radius: 4
                color: "#381e1610"
                border.width: 1
                border.color: "#66845e3c"

                Rectangle {
                    anchors.left: parent.left
                    anchors.top: parent.top
                    anchors.bottom: parent.bottom
                    width: Math.max(8, parent.width * ((host._host ? host._host.updateProgress : 0) / 100.0))
                    radius: 4
                    color: "#6cd88a"
                    Behavior on width { NumberAnimation { duration: 120 } }
                }
            }

            Row {
                width: parent.width
                spacing: 6

                // Install & Restart button (when update is available)
                Rectangle {
                    visible: !!(host._host && host._host.updateAvailable)
                    width: installLbl.implicitWidth + 18
                    height: 26
                    radius: 7
                    color: (host._host && host._host.updateInstalling)
                        ? "#55285a38"
                        : (installHov.containsMouse ? "#b8367a4a" : "#96285a38")
                    border.width: 1
                    border.color: "#c888e8a2"

                    Text {
                        id: installLbl
                        anchors.centerIn: parent
                        text: (host._host && host._host.updateInstalling)
                            ? ("Installing " + host._host.updateProgress + "%")
                            : ("Update to v" + (host._host ? host._host.latestVersion : ""))
                        color: "#f4fff6"
                        font.family: Theme.font
                        font.pixelSize: 10
                        font.bold: true
                    }

                    MouseArea {
                        id: installHov
                        anchors.fill: parent
                        hoverEnabled: true
                        enabled: !!(host._host && !host._host.updateInstalling)
                        cursorShape: Qt.PointingHandCursor
                        onClicked: if (host._host) host._host.installUpdate()
                    }
                }

                // Check Again button
                Rectangle {
                    width: chkLbl.implicitWidth + 16
                    height: 26
                    radius: 7
                    color: chkHov.containsMouse ? "#7838281c" : "#55241a12"
                    border.width: 1
                    border.color: "#78845e3c"
                    opacity: (host._host && (host._host.updateChecking || host._host.updateInstalling)) ? 0.55 : 1.0

                    Text {
                        id: chkLbl
                        anchors.centerIn: parent
                        text: (host._host && host._host.updateChecking) ? "Checking..." : "Check Now"
                        color: "#efe0ce"
                        font.family: Theme.font
                        font.pixelSize: 10
                        font.bold: true
                    }

                    MouseArea {
                        id: chkHov
                        anchors.fill: parent
                        hoverEnabled: true
                        enabled: !!(host._host && !host._host.updateChecking && !host._host.updateInstalling)
                        cursorShape: Qt.PointingHandCursor
                        onClicked: if (host._host) host._host.checkForUpdates()
                    }
                }

                // GitHub Releases page button
                Rectangle {
                    width: ghLbl.implicitWidth + 14
                    height: 26
                    radius: 7
                    color: ghHov.containsMouse ? "#7838281c" : "#40241a12"
                    border.width: 1
                    border.color: "#55845e3c"

                    Text {
                        id: ghLbl
                        anchors.centerIn: parent
                        text: "GitHub ↗"
                        color: "#cbb49c"
                        font.family: Theme.font
                        font.pixelSize: 10
                    }

                    MouseArea {
                        id: ghHov
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: if (host._host) host._host.openReleasePage()
                    }
                }
            }
        }
    }

    // ── Reusable Concise Setting Slider Row (used inside Settings Popover) ──
    component SettingSliderRow: Item {
        id: sRow
        property string iconText: ""
        property string labelText: ""
        property string valueText: ""
        property real minVal: 0.0
        property real maxVal: 1.0
        property real stepVal: 0.05
        property real currentVal: 0.5
        property color accentColor: "#d4af7e"
        property bool showSteppers: false
        signal valueEdited(real newVal)

        readonly property bool compact: host.height < 310
        readonly property real frac: Math.max(0.0, Math.min(1.0, (currentVal - minVal) / Math.max(0.0001, maxVal - minVal)))

        width: parent ? parent.width : 260
        height: compact ? 30 : 34

        function applyFraction(f) {
            var clamped = Math.max(0.0, Math.min(1.0, f));
            var raw = minVal + clamped * (maxVal - minVal);
            var stepped = stepVal > 0 ? (Math.round(raw / stepVal) * stepVal) : raw;
            var finalVal = Math.max(minVal, Math.min(maxVal, Number(stepped.toFixed(3))));
            sRow.valueEdited(finalVal);
        }

        function nudge(delta) {
            var finalVal = Math.max(minVal, Math.min(maxVal, Number((currentVal + delta).toFixed(3))));
            sRow.valueEdited(finalVal);
        }

        // Top label + live value chip
        Item {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            height: sRow.compact ? 13 : 15

            Row {
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                spacing: 5

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: sRow.iconText
                    color: "#e6cfa8"
                    font.pixelSize: sRow.compact ? 9 : 10
                }

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: sRow.labelText
                    color: "#efe0ce"
                    font.family: Theme.font
                    font.pixelSize: sRow.compact ? 9 : 10
                    font.bold: true
                }
            }

            Text {
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                text: sRow.valueText
                color: "#f6d89e"
                font.family: Theme.font
                font.pixelSize: sRow.compact ? 9 : 10
                font.bold: true
            }
        }

        // Bottom track + optional - / + steppers
        Item {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            height: sRow.compact ? 16 : 18

            // Optional "-" button
            Rectangle {
                id: minusBtn
                visible: sRow.showSteppers
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                width: sRow.compact ? 18 : 20
                height: sRow.compact ? 15 : 17
                radius: 5
                color: minusHov.containsMouse ? "#8860442a" : "#55281c14"
                border.width: 1
                border.color: minusHov.containsMouse ? "#c8e4c288" : "#60845e3c"

                Text {
                    anchors.centerIn: parent
                    text: "−"
                    color: "#fff2df"
                    font.family: Theme.font
                    font.pixelSize: 11
                    font.bold: true
                }

                MouseArea {
                    id: minusHov
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: sRow.nudge(-sRow.stepVal)
                }
            }

            // Optional "+" button
            Rectangle {
                id: plusBtn
                visible: sRow.showSteppers
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                width: sRow.compact ? 18 : 20
                height: sRow.compact ? 15 : 17
                radius: 5
                color: plusHov.containsMouse ? "#8860442a" : "#55281c14"
                border.width: 1
                border.color: plusHov.containsMouse ? "#c8e4c288" : "#60845e3c"

                Text {
                    anchors.centerIn: parent
                    text: "+"
                    color: "#fff2df"
                    font.family: Theme.font
                    font.pixelSize: 11
                    font.bold: true
                }

                MouseArea {
                    id: plusHov
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: sRow.nudge(sRow.stepVal)
                }
            }

            // Interactive track area
            Item {
                id: trackBox
                anchors.left: sRow.showSteppers ? minusBtn.right : parent.left
                anchors.right: sRow.showSteppers ? plusBtn.left : parent.right
                anchors.leftMargin: sRow.showSteppers ? 7 : 0
                anchors.rightMargin: sRow.showSteppers ? 7 : 0
                anchors.top: parent.top
                anchors.bottom: parent.bottom

                readonly property real padX: 6
                readonly property real usableW: Math.max(1, width - padX * 2)

                // Carved recessed wood groove track
                Rectangle {
                    x: trackBox.padX
                    anchors.verticalCenter: parent.verticalCenter
                    width: trackBox.usableW
                    height: 6
                    radius: 3
                    color: "#120a06"
                    border.width: 1
                    border.color: "#4a3322"
                }

                Rectangle {
                    x: trackBox.padX + 1
                    anchors.verticalCenter: parent.verticalCenter
                    width: Math.max(0, Math.round((trackBox.usableW - 2) * sRow.frac))
                    height: 4
                    radius: 2
                    gradient: Gradient {
                        GradientStop { position: 0.0; color: Qt.lighter(sRow.accentColor, 1.2) }
                        GradientStop { position: 1.0; color: Qt.darker(sRow.accentColor, 1.15) }
                    }
                }

                // Faceted brass & ivory knob thumb
                Rectangle {
                    x: Math.round(trackBox.padX + trackBox.usableW * sRow.frac) - width * 0.5
                    anchors.verticalCenter: parent.verticalCenter
                    width: trackMouse.containsMouse || trackMouse.pressed ? 14 : 12
                    height: width
                    radius: width * 0.5
                    border.width: 2
                    border.color: sRow.accentColor
                    gradient: Gradient {
                        GradientStop { position: 0.0; color: "#fffaf0" }
                        GradientStop { position: 1.0; color: "#d8c2a0" }
                    }
                    Behavior on width { NumberAnimation { duration: 90 } }
                }

                MouseArea {
                    id: trackMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onPressed: function(mouse) { sRow.applyFraction((mouse.x - trackBox.padX) / trackBox.usableW); }
                    onPositionChanged: function(mouse) { if (pressed) sRow.applyFraction((mouse.x - trackBox.padX) / trackBox.usableW); }
                    onWheel: function(wheel) {
                        if (!wheel.angleDelta || wheel.angleDelta.y === 0) return;
                        sRow.nudge(wheel.angleDelta.y > 0 ? sRow.stepVal : -sRow.stepVal);
                        wheel.accepted = true;
                    }
                }
            }
        }
    }

    // ── Concise Display & View Settings Popover ──
    Rectangle {
        id: settingsPopup
        visible: host.settingsPopupOpen
        z: 150
        opacity: host.popupOpacity
        width: host.isWindowHost ? 304 : Math.min(286, host.width - 16)
        height: settingsPopupCol.implicitHeight + (host.height < 310 ? 16 : 20)
        transformOrigin: Item.TopLeft
        scale: Math.max(0.75, Math.min(host.popupScale, (host.width - 16) / Math.max(1, width), (host.height - 20) / Math.max(1, height)))
        radius: 12
        border.width: 1
        border.color: "#b48850"
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#f4332217" }
            GradientStop { position: 0.45; color: "#f423160f" }
            GradientStop { position: 1.0; color: "#f6170e09" }
        }
        Rectangle {
            anchors.fill: parent
            anchors.margins: 2
            radius: 10
            color: "transparent"
            border.width: 1
            border.color: "#36ffdfb4"
        }

        x: {
            var visW = width * scale;
            var anchorCenter = optionsRow.x + settingsOptionBtn.x + settingsOptionBtn.width * 0.5;
            var desired = anchorCenter - visW * 0.5;
            var pad = host.isWindowHost ? 12 : 8;
            return Math.max(pad, Math.min(host.width - visW - pad, desired));
        }
        y: host.isWindowHost
            ? Math.max(12, host.dockTopY - height * scale - 8)
            : Math.min(Math.max(8, host.height - height * scale - 8), host.hudMargin + host.pillSize + 6)

        MouseArea { anchors.fill: parent }

        Column {
            id: settingsPopupCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: host.height < 310 ? 8 : 10
            spacing: host.height < 310 ? 5 : 7

            // Header: Title + Reset + Close
            Item {
                width: parent.width
                height: 20

                Text {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    text: "⚙ Display & View"
                    color: "#fff2df"
                    font.family: Theme.font
                    font.pixelSize: host.height < 310 ? 10 : 11
                    font.bold: true
                }

                Row {
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 5

                    Rectangle {
                        anchors.verticalCenter: parent.verticalCenter
                        width: guideLbl.implicitWidth + 10
                        height: 18
                        radius: 9
                        color: guideHov.containsMouse ? "#78425e7a" : "#4024384c"
                        border.width: 1
                        border.color: guideHov.containsMouse ? "#c898cef8" : "#606a9ac4"

                        Text {
                            id: guideLbl
                            anchors.centerIn: parent
                            text: "? Guide"
                            color: "#e6f2ff"
                            font.family: Theme.font
                            font.pixelSize: 8
                            font.bold: true
                        }

                        MouseArea {
                            id: guideHov
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                host.settingsPopupOpen = false;
                                host.weatherPopupOpen = false;
                                host.updatePopupOpen = false;
                                helpModal.open = true;
                            }
                        }
                    }

                    Rectangle {
                        anchors.verticalCenter: parent.verticalCenter
                        width: resetLbl.implicitWidth + 10
                        height: 18
                        radius: 9
                        color: resetHov.containsMouse ? "#785a4028" : "#40302218"
                        border.width: 1
                        border.color: resetHov.containsMouse ? "#c8e4c288" : "#55845e3c"

                        Text {
                            id: resetLbl
                            anchors.centerIn: parent
                            text: "↺ Reset"
                            color: "#e6d2bc"
                            font.family: Theme.font
                            font.pixelSize: 8
                            font.bold: true
                        }

                        MouseArea {
                            id: resetHov
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                host.resetDisplaySettingsRequested();
                                if (host.activeScene) {
                                    if (host.isWindowHost) host.activeScene.overviewMode = true;
                                    else host.activeScene.setZoom(host.activeScene.defaultCloseZoom);
                                }
                            }
                        }
                    }

                    Rectangle {
                        anchors.verticalCenter: parent.verticalCenter
                        width: 18
                        height: 18
                        radius: 9
                        color: spCloseHov.containsMouse ? "#88844236" : "#44302218"
                        border.width: 1
                        border.color: "#55845e3c"
                        Text { anchors.centerIn: parent; text: "✕"; color: "#e6d2bc"; font.pixelSize: 9; font.bold: true }
                        MouseArea {
                            id: spCloseHov
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: host.settingsPopupOpen = false
                        }
                    }
                }
            }

            // Thin divider
            Rectangle {
                width: parent.width
                height: 1
                color: "#38845e3c"
            }

            // 1. UI Size
            SettingSliderRow {
                iconText: "⊞"
                labelText: "UI Size"
                valueText: Math.round(host.effHudScale * 100) + "%"
                minVal: 0.75
                maxVal: 2.0
                stepVal: 0.05
                currentVal: host.effHudScale
                accentColor: "#d4af7e"
                onValueEdited: function(v) { host.setHudScaleRequested(v); }
            }

            // 2. UI Transparency
            SettingSliderRow {
                iconText: "◐"
                labelText: "UI Transparency"
                valueText: Math.round(host.hudTransparency * 100) + "%"
                minVal: 0.0
                maxVal: 0.80
                stepVal: 0.05
                currentVal: host.hudTransparency
                accentColor: "#d4af7e"
                onValueEdited: function(v) { host.setHudTransparencyRequested(v); }
            }

            // 3. Chat Bubble Size
            SettingSliderRow {
                iconText: "💬"
                labelText: "Chat Bubble Size"
                valueText: Math.round(host.bubbleScale * 100) + "%"
                minVal: 0.65
                maxVal: 2.0
                stepVal: 0.05
                currentVal: host.bubbleScale
                accentColor: "#98cef8"
                onValueEdited: function(v) {
                    host.setBubbleScaleRequested(v);
                    if (host.activeScene) host.activeScene.showPreviewBubble();
                }
            }

            // 4. Chat Bubble Transparency
            SettingSliderRow {
                iconText: "◌"
                labelText: "Chat Bubble Transparency"
                valueText: Math.round(host.bubbleTransparency * 100) + "%"
                minVal: 0.0
                maxVal: 0.80
                stepVal: 0.05
                currentVal: host.bubbleTransparency
                accentColor: "#98cef8"
                onValueEdited: function(v) {
                    host.setBubbleTransparencyRequested(v);
                    if (host.activeScene) host.activeScene.showPreviewBubble();
                }
            }

            // 5. Camera Zoom In / Out
            SettingSliderRow {
                iconText: "🔍"
                labelText: "Zoom"
                valueText: host.activeZoom <= 1.02
                    ? "All (1.0×)"
                    : (host.activeZoom.toFixed(2).replace(/\.00$/, ".0") + "×")
                minVal: 1.0
                maxVal: 3.0
                stepVal: 0.10
                currentVal: host.activeZoom
                accentColor: "#88e296"
                showSteppers: true
                onValueEdited: function(v) {
                    if (host.activeScene) host.activeScene.setZoom(v);
                }
            }

            // 6. News vs. Everyday Talk Probability (0% = Everyday Only .. 100% = News Only)
            SettingSliderRow {
                iconText: "📰"
                labelText: "News Talk"
                valueText: host.newsChance <= 0.001
                    ? "0% (Everyday)"
                    : (host.newsChance >= 0.999
                        ? "100% (News)"
                        : (Math.round(host.newsChance * 100) + "% News"))
                minVal: 0.0
                maxVal: 1.0
                stepVal: 0.05
                currentVal: host.newsChance
                accentColor: "#f0c278"
                onValueEdited: function(v) { host.setNewsChanceRequested(v); }
            }

            // Thin divider before System Telemetry & Quick Actions
            Rectangle {
                width: parent.width
                height: 1
                color: "#38845e3c"
            }

            // Unified Live PC Health Telemetry (CPU / RAM / Temps — available in ALL 6 villages!)
            Rectangle {
                visible: !!host.pcHealthService
                width: parent.width
                height: host.height < 310 ? 19 : 21
                radius: 6
                color: (host.pcHealthService && host.pcHealthService.isHot)
                    ? "#55642218"
                    : ((host.pcHealthService && host.pcHealthService.isWarm) ? "#484a3216" : "#341e1610")
                border.width: 1
                border.color: (host.pcHealthService && host.pcHealthService.isHot)
                    ? "#98f07858"
                    : ((host.pcHealthService && host.pcHealthService.isWarm) ? "#78e0a858" : "#44845e3c")

                Text {
                    anchors.centerIn: parent
                    width: parent.width - 10
                    horizontalAlignment: Text.AlignHCenter
                    elide: Text.ElideRight
                    text: host.pcHealthService ? ("🖥 " + host.pcHealthService.summaryLine) : ""
                    color: (host.pcHealthService && host.pcHealthService.isHot)
                        ? "#ffd6c8"
                        : ((host.pcHealthService && host.pcHealthService.isWarm) ? "#ffebc8" : "#d8c6b2")
                    font.family: Theme.font
                    font.pixelSize: 9
                    font.bold: !!(host.pcHealthService && (host.pcHealthService.isWarm || host.pcHealthService.isHot))
                }

                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: if (host.pcHealthService) host.pcHealthService.refresh()
                }
            }

            // Quick Actions: Shade (Glade/Sunlit), Free Games, Update, Quit
            Item {
                width: parent.width
                height: host.height < 310 ? 22 : 24

                Row {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 5

                    // Shade / Art Palette Toggle (Glade / Sunlit)
                    Rectangle {
                        width: shadeBtnLbl.implicitWidth + 11
                        height: host.height < 310 ? 21 : 23
                        radius: 7
                        color: host.artPalette === "sunlit"
                            ? (shadeBtnHov.containsMouse ? "#9c6d4a26" : "#805a3c1e")
                            : (shadeBtnHov.containsMouse ? "#783c2c1e" : "#4a241a12")
                        border.width: 1
                        border.color: host.artPalette === "sunlit" ? "#c8e4c288" : "#68845e3c"
                        Behavior on color { ColorAnimation { duration: 120 } }

                        Text {
                            id: shadeBtnLbl
                            anchors.centerIn: parent
                            text: host.artPalette === "glade" ? "🌲 Glade" : "☀ Sunlit"
                            color: host.artPalette === "sunlit" ? "#fff6e5" : "#e2ceb8"
                            font.family: Theme.font
                            font.pixelSize: 9
                            font.bold: true
                        }

                        MouseArea {
                            id: shadeBtnHov
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: host.toggleArtPaletteRequested()
                        }
                    }

                    // Free PC Games Modal (quick access alongside each village's designated Scout!)
                    Rectangle {
                        visible: !!host.gamesService
                        width: gamesBtnLbl.implicitWidth + 11
                        height: host.height < 310 ? 21 : 23
                        radius: 7
                        color: gamesBtnHov.containsMouse ? "#783c2c1e" : "#4a241a12"
                        border.width: 1
                        border.color: "#68845e3c"
                        Behavior on color { ColorAnimation { duration: 120 } }

                        Text {
                            id: gamesBtnLbl
                            anchors.centerIn: parent
                            text: (host.gamesService && host.gamesService.deals && host.gamesService.deals.length > 0)
                                ? ("🎁 " + host.gamesService.deals.length)
                                : "🎁 Games"
                            color: "#e2ceb8"
                            font.family: Theme.font
                            font.pixelSize: 9
                            font.bold: true
                        }

                        MouseArea {
                            id: gamesBtnHov
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                host.settingsPopupOpen = false;
                                host.weatherPopupOpen = false;
                                host.updatePopupOpen = false;
                                gamesModal.open = true;
                            }
                        }
                    }

                    // Update Check / Installer (Standalone Only)
                    Rectangle {
                        visible: !!host._host
                        width: updBtnLbl.implicitWidth + 11
                        height: host.height < 310 ? 21 : 23
                        radius: 7
                        color: (host._host && host._host.updateAvailable)
                            ? (updBtnHov.containsMouse ? "#b0326e44" : "#90285a38")
                            : (updBtnHov.containsMouse ? "#783c2c1e" : "#4a241a12")
                        border.width: 1
                        border.color: (host._host && host._host.updateAvailable) ? "#c888e8a2" : "#68845e3c"
                        Behavior on color { ColorAnimation { duration: 120 } }

                        Text {
                            id: updBtnLbl
                            anchors.centerIn: parent
                            text: (host._host && host._host.updateInstalling)
                                ? ("⏳ " + host._host.updateProgress + "%")
                                : ((host._host && host._host.updateAvailable)
                                    ? ("⬇ v" + host._host.latestVersion)
                                    : "⬇ Update")
                            color: (host._host && host._host.updateAvailable) ? "#eaffef" : "#e2ceb8"
                            font.family: Theme.font
                            font.pixelSize: 9
                            font.bold: true
                        }

                        MouseArea {
                            id: updBtnHov
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                host.settingsPopupOpen = false;
                                host.weatherPopupOpen = false;
                                host.updatePopupOpen = true;
                                if (host._host && !host._host.updateChecking && !host._host.updateInstalling && !host._host.updateAvailable) {
                                    host._host.checkForUpdates();
                                }
                            }
                        }
                    }
                }

                // Quit Button (Standalone Only — right-aligned)
                Rectangle {
                    visible: !!host._host
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    width: quitBtnLbl.implicitWidth + 11
                    height: host.height < 310 ? 21 : 23
                    radius: 7
                    color: quitBtnHov.containsMouse ? "#a8722824" : "#68421c1a"
                    border.width: 1
                    border.color: quitBtnHov.containsMouse ? "#e89888" : "#90c8786e"
                    Behavior on color { ColorAnimation { duration: 120 } }

                    Text {
                        id: quitBtnLbl
                        anchors.centerIn: parent
                        text: "✕ Quit"
                        color: quitBtnHov.containsMouse ? "#fff4f2" : "#f2d6d0"
                        font.family: Theme.font
                        font.pixelSize: 9
                        font.bold: true
                    }

                    MouseArea {
                        id: quitBtnHov
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: host.quitAppRequested()
                    }
                }
            }

            // Subtle hint footer (hidden on very short widget cards)
            Text {
                visible: host.height >= 335
                width: parent.width
                horizontalAlignment: Text.AlignHCenter
                text: "Scroll wheel zooms · Double-click toggles All · Hover reveals faded UI"
                color: "#8e7b68"
                font.family: Theme.font
                font.pixelSize: 8
            }
        }
    }

    // ── Modals ──
    VillageFreeGamesModal {
        id: gamesModal
        deals: host.gamesService ? host.gamesService.deals : []
        gamesService: host.gamesService
        s: Math.max(0.75, Math.min(2.6, (host.isWindowHost ? 1.5 : host.uiScale) * host.totalHudScale))
    }

    VillageVillagersModal {
        id: villagersModal
        scene: host.activeScene
        villagersList: host._villagersListFor(host.currentVillage)
        modalTitle: host.realmMeta.modalTitle
        s: Math.max(0.75, Math.min(2.6, (host.isWindowHost ? 1.5 : host.uiScale) * host.totalHudScale))
        onVillagerSelected: function(vid) {
            if (host.activeScene) host.activeScene.focusVillager(vid);
        }
    }

    VillageWorldMapModal {
        id: worldMapModal
        currentRealm: host.currentVillage
        s: Math.max(0.75, Math.min(2.4, (host.isWindowHost ? 1.4 : host.uiScale) * host.totalHudScale))
        onTravelRequested: function(realmId) {
            host.switchVillageRequested(realmId, host.isWindowHost);
        }
    }

    VillageHelpModal {
        id: helpModal
        s: Math.max(0.85, Math.min(1.75, host.popupScale))
    }
}
