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
    property string graphicsMode: "auto"
    property string graphicsTier: "normal"
    property bool ecoActive: false
    property bool ultraActive: false
    property bool ultraBatteryFallback: false
    property string currentVillage: "main"
    property bool showRoofs: false
    property bool smiteMode: false
    property bool showMineInterior: false
    property bool showBubbles: true
    property var hiddenVillagersByRealm: ({})
    readonly property var currentHiddenVillagers: (host.hiddenVillagersByRealm && host.hiddenVillagersByRealm[host.currentVillage]) ? host.hiddenVillagersByRealm[host.currentVillage] : ({})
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
    property var ambientHub: null

    signal toggleWindowedRequested()
    signal toggleRoofsRequested()
    signal toggleMineInteriorRequested()
    signal toggleBubblesRequested()
    signal toggleVillagerHiddenRequested(string realmId, string villagerId)
    signal setAllVillagersHiddenRequested(string realmId, bool hideAll, var villagersList)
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
    signal setGraphicsModeRequested(string mode)
    signal resetDisplaySettingsRequested()
    signal snapAspect16by9Requested()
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

    readonly property bool hasOpenModalOrPopup: villagersModal.open
        || gamesModal.open
        || worldMapModal.open
        || helpModal.open
        || ambientModal.open
        || marketModal.open
        || host.weatherPopupOpen
        || host.updatePopupOpen
        || host.settingsPopupOpen

    function closeAllModals() {
        villagersModal.open = false;
        gamesModal.open = false;
        worldMapModal.open = false;
        helpModal.open = false;
        ambientModal.open = false;
        marketModal.open = false;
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
    Shortcut {
        sequence: "L"
        enabled: host.activeHost && !host.possessVagrant && !host.weatherPopupOpen
            && !host.settingsPopupOpen && !host.updatePopupOpen
            && !helpModal.open && !villagersModal.open && !gamesModal.open && !worldMapModal.open
            && !ambientModal.open && !marketModal.open
        onActivated: host.smiteMode = !host.smiteMode
    }

    // Arrow-Key Camera Panning (active when zoomed in and not in Walk/Possession mode)
    readonly property bool _arrowPanEnabled: host.activeHost && !host.possessVagrant && !host.weatherPopupOpen
        && !host.settingsPopupOpen && !host.updatePopupOpen
        && !helpModal.open && !villagersModal.open && !gamesModal.open && !worldMapModal.open && !ambientModal.open && !marketModal.open
    readonly property bool _wheelZoomEnabled: host.activeHost && !host.settingsPopupOpen && !host.weatherPopupOpen
        && !host.updatePopupOpen && !helpModal.open && !villagersModal.open && !gamesModal.open && !worldMapModal.open && !ambientModal.open && !marketModal.open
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
        property string iconName: ""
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

        width: host.isWindowHost ? host.dockOptionW : host.pillSize
        height: host.isWindowHost ? host.dockBtnH : host.pillSize

        // Grounded drop shadow beneath carved wooden tile
        Rectangle {
            anchors.fill: parent
            anchors.topMargin: optHov.pressed ? 0 : 2
            anchors.bottomMargin: optHov.pressed ? 0 : -2
            radius: Math.max(4, Math.round(6 * (host.isWindowHost ? host.dockFitScale : host.cardFitScale)))
            color: "#68080402"
        }

        // Hand-painted 4-state carved wooden tile button (9-slice scales cleanly for tall dock tiles & square card tiles)
        BorderImage {
            id: cap
            anchors.fill: parent
            anchors.topMargin: optHov.pressed ? 1 : 0
            anchors.bottomMargin: optHov.pressed ? -1 : 0
            border.left: 12
            border.right: 12
            border.top: 12
            border.bottom: 12
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
            source: {
                if (optHov.pressed) return Config.assetUrl("ui/btn_tile_pressed.png");
                if (optBtn.isActive) return Config.assetUrl("ui/btn_tile_active.png");
                if (optHov.containsMouse) return Config.assetUrl("ui/btn_tile_hover.png");
                return Config.assetUrl("ui/btn_tile_idle.png");
            }

            Column {
                anchors.centerIn: parent
                spacing: host.dockTallTiles ? 1 : 0

                CraftIcon {
                    visible: optBtn.iconName.length > 0
                    anchors.horizontalCenter: parent.horizontalCenter
                    iconName: optBtn.iconName
                    width: host.isWindowHost
                        ? Math.max(14, Math.round((host.dockTallTiles ? 20 : 18) * host.dockFitScale))
                        : Math.max(13, Math.round(host.pillSize * 0.62))
                    height: width
                    opacity: optBtn.dimmed ? 0.42 : (optBtn.isActive || optHov.containsMouse ? 1.0 : 0.92)
                }

                Text {
                    visible: optBtn.iconName.length === 0
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: optBtn.iconText
                    color: (optHov.containsMouse || optBtn.isActive) ? CraftTheme.woodGoldBright : CraftTheme.woodInk
                    opacity: optBtn.dimmed ? 0.42 : 1.0
                    font.pixelSize: host.isWindowHost
                        ? Math.max(10, Math.round(((host.dockTallTiles ? 15 : 13) + optBtn.iconBump) * host.dockFitScale))
                        : (host.pillFont + optBtn.iconBump)
                }

                Text {
                    visible: host.dockTallTiles && optBtn.tileLabel.length > 0
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: optBtn.tileLabel
                    color: (optHov.containsMouse || optBtn.isActive) ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                    opacity: optBtn.dimmed ? 0.55 : 0.95
                    font.family: CraftTheme.serifFont
                    font.pixelSize: Math.max(8, Math.round(8.5 * host.dockFitScale))
                    font.bold: optBtn.isActive
                }
            }
        }

        // Stamped crimson wax-seal corner badge (e.g. "+3h" or "!")
        Item {
            visible: optBtn.badgeText.length > 0
            anchors.top: parent.top
            anchors.right: parent.right
            anchors.topMargin: host.isWindowHost ? -3 : -4
            anchors.rightMargin: host.isWindowHost ? -3 : -4
            width: Math.max(host.isWindowHost ? 16 : 14, badgeLbl.implicitWidth + 6)
            height: host.isWindowHost ? 16 : 14
            z: 5

            Image {
                anchors.fill: parent
                source: Config.assetUrl("ui/wax_seal_plain.png")
                fillMode: Image.PreserveAspectFit
                mipmap: true
            }

            Text {
                id: badgeLbl
                anchors.centerIn: parent
                text: optBtn.badgeText
                color: "#fff6e5"
                font.family: CraftTheme.bodyFont
                font.pixelSize: host.isWindowHost ? 8 : 7
                font.bold: true
            }
        }

        // Handcrafted carved tooltip above icon buttons in fullscreen dock
        Rectangle {
            visible: host.isWindowHost && optHov.containsMouse && optBtn.tileLabel.length > 0
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.top
            anchors.bottomMargin: 8
            width: tipLbl.implicitWidth + 16
            height: 22
            radius: 4
            color: "#f222150c"
            border.width: 1
            border.color: "#c89d60"
            z: 200

            Text {
                id: tipLbl
                anchors.centerIn: parent
                text: optBtn.tileLabel
                color: CraftTheme.woodInk
                font.family: CraftTheme.serifFont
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
            ambientHub: host.ambientHub
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            hiddenVillagers: host.currentHiddenVillagers
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            graphicsTier: host.graphicsTier
            ecoActive: host.ecoActive
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onMarketBoardClicked: marketModal.open = true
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
            ambientHub: host.ambientHub
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            hiddenVillagers: host.currentHiddenVillagers
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            graphicsTier: host.graphicsTier
            ecoActive: host.ecoActive
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onMarketBoardClicked: marketModal.open = true
            onCartographerMapClicked: worldMapModal.open = true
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
            ambientHub: host.ambientHub
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            hiddenVillagers: host.currentHiddenVillagers
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            graphicsTier: host.graphicsTier
            ecoActive: host.ecoActive
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onMarketBoardClicked: marketModal.open = true
            onCartographerMapClicked: worldMapModal.open = true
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
            ambientHub: host.ambientHub
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            hiddenVillagers: host.currentHiddenVillagers
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            graphicsTier: host.graphicsTier
            ecoActive: host.ecoActive
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onMarketBoardClicked: marketModal.open = true
            onCartographerMapClicked: worldMapModal.open = true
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
            ambientHub: host.ambientHub
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showMineInterior: host.showMineInterior
            showBubbles: host.showBubbles
            hiddenVillagers: host.currentHiddenVillagers
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            graphicsTier: host.graphicsTier
            ecoActive: host.ecoActive
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onMarketBoardClicked: marketModal.open = true
            onCartographerMapClicked: worldMapModal.open = true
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
            ambientHub: host.ambientHub
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            hiddenVillagers: host.currentHiddenVillagers
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            graphicsTier: host.graphicsTier
            ecoActive: host.ecoActive
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onMarketBoardClicked: marketModal.open = true
            onCartographerMapClicked: worldMapModal.open = true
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
            ambientHub: host.ambientHub
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            smiteMode: host.smiteMode
            onExitSmiteRequested: host.smiteMode = false
            showBubbles: host.showBubbles
            hiddenVillagers: host.currentHiddenVillagers
            wheelZoomEnabled: host._wheelZoomEnabled
            bubbleScale: host.effectiveBubbleScale
            bubbleTransparency: host.bubbleTransparency
            graphicsTier: host.graphicsTier
            ecoActive: host.ecoActive
            newsChance: host.newsChance
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onScoutClicked: gamesModal.open = true
            onMarketBoardClicked: marketModal.open = true
            onCartographerMapClicked: worldMapModal.open = true
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    // ── Battery-Friendly "Stopped Diorama" Pause Overlay (0% idle cost) ──
    // Strictly static after a short ~240ms one-shot settle transition on toggle.
    readonly property bool isSimPaused: !(host.powerService && host.powerService.running)

    function togglePauseWithFx() {
        if (!host.powerService) return;
        host.powerService.toggleRunning();
        if (pauseRippleAnim.running) pauseRippleAnim.stop();
        pauseRipple.visible = true;
        pauseRippleAnim.start();
        if (pauseBtnPunch.running) pauseBtnPunch.stop();
        pauseBtnPunch.start();
    }

    Item {
        id: pausedDioramaOverlay
        x: 0
        y: 0
        width: host.width
        height: host.isWindowHost ? host.dockTopY : host.height
        z: 88
        opacity: host.isSimPaused ? 1.0 : 0.0
        visible: opacity > 0.005
        Behavior on opacity {
            NumberAnimation {
                duration: host.isSimPaused ? 240 : 180
                easing.type: Easing.OutCubic
            }
        }

        // Gentle warm-charcoal storybook tint (keeps pixel art readable)
        Rectangle {
            anchors.fill: parent
            color: "#331a1510"
        }

        // Soft 4-edge vignette framing the village like a painted postcard
        Rectangle {
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.right: parent.right
            height: Math.round(parent.height * 0.24)
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#72140e09" }
                GradientStop { position: 1.0; color: "#00140e09" }
            }
        }
        Rectangle {
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.right: parent.right
            height: Math.round(parent.height * 0.26)
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#00140e09" }
                GradientStop { position: 1.0; color: "#7a140e09" }
            }
        }
        Rectangle {
            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            width: Math.round(parent.width * 0.16)
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0.0; color: "#5e140e09" }
                GradientStop { position: 1.0; color: "#00140e09" }
            }
        }
        Rectangle {
            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.right: parent.right
            width: Math.round(parent.width * 0.16)
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0.0; color: "#00140e09" }
                GradientStop { position: 1.0; color: "#5e140e09" }
            }
        }

        // Subtle engraved brass inner frame rule
        Rectangle {
            anchors.fill: parent
            anchors.margins: host.isWindowHost ? 8 : 4
            color: "transparent"
            radius: host.isWindowHost ? 6 : 8
            border.width: 1
            border.color: "#44e0bc7a"
        }
    }

    // One-shot forged-brass "Time-Stop" ripple (stops immediately after 280ms; 0% idle cost)
    Rectangle {
        id: pauseRipple
        visible: false
        z: 89
        readonly property real viewH: host.isWindowHost ? host.dockTopY : host.height
        x: (host.width - width) * 0.5
        y: (viewH - height) * 0.5
        width: 48
        height: 48
        radius: width * 0.5
        color: "transparent"
        border.width: 2
        border.color: host.isSimPaused ? "#e8c47a" : "#9ec480"
        opacity: 0.0

        ParallelAnimation {
            id: pauseRippleAnim
            onFinished: pauseRipple.visible = false
            NumberAnimation {
                target: pauseRipple
                property: "width"
                from: 42
                to: Math.max(host.width, host.isWindowHost ? host.dockTopY : host.height) * 0.72
                duration: 280
                easing.type: Easing.OutCubic
            }
            NumberAnimation {
                target: pauseRipple
                property: "height"
                from: 42
                to: Math.max(host.width, host.isWindowHost ? host.dockTopY : host.height) * 0.72
                duration: 280
                easing.type: Easing.OutCubic
            }
            SequentialAnimation {
                NumberAnimation { target: pauseRipple; property: "opacity"; from: 0.62; to: 0.0; duration: 280; easing.type: Easing.OutQuad }
            }
        }
    }

    // ── Option C: Dedicated Hand-Painted Carved Walnut & Iron Fullscreen Dock ──
    // Strictly below the village viewport (sceneLoader ends at fullscreenDockBackdrop.top) — never overlaps or turns see-through!
    Item {
        id: fullscreenDockBackdrop
        visible: host.isWindowHost
        x: 0
        y: host.dockTopY
        width: host.width
        height: host.fullscreenDockHeight
        z: 100

        HoverHandler { id: dockHover }

        BorderImage {
            anchors.fill: parent
            source: Config.assetUrl("ui/plank_walnut_9s.png")
            border.left: 10
            border.right: 10
            border.top: 10
            border.bottom: 10
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
        }

        // Warm forged brass molding along the top seam separating village & timber dock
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
            color: "#6b4724"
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

    // Recessed carved dark-oak trough framing the center controls + weather plaque in fullscreen
    Rectangle {
        visible: host.isWindowHost
        x: host.midStartX - Math.round(8 * host.dockFitScale)
        y: host.dockTopY + (host.fullscreenDockHeight - height) * 0.5 + 1
        width: host.midTotalW + Math.round(16 * host.dockFitScale)
        height: host.dockBtnH + Math.round(10 * host.dockFitScale)
        radius: Math.max(6, Math.round(8 * host.dockFitScale))
        color: "#620e0704"
        border.width: 1
        border.color: "#78865e36"
        z: 103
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

        // 1. Pause / Play (tactile brass rim + static status ember + one-shot latch punch)
        OptionBtn {
            id: pausePlayBtn
            iconName: (host.powerService && host.powerService.running) ? "pause" : "play"
            tileLabel: (host.powerService && host.powerService.running) ? "Pause" : "Play"
            isActive: host.isSimPaused
            onClicked: host.togglePauseWithFx()

            SequentialAnimation {
                id: pauseBtnPunch
                NumberAnimation { target: pausePlayBtn; property: "scale"; from: 1.0; to: 0.90; duration: 75; easing.type: Easing.OutQuad }
                NumberAnimation { target: pausePlayBtn; property: "scale"; from: 0.90; to: 1.0; duration: 120; easing.type: Easing.OutBack }
            }

            // Crisp forged-brass rim highlight when paused (static, zero idle cost)
            Rectangle {
                anchors.fill: parent
                radius: Math.max(4, Math.round(6 * (host.isWindowHost ? host.dockFitScale : host.cardFitScale)))
                color: "transparent"
                border.width: host.isSimPaused ? 1.5 : 0
                border.color: "#f0cc8c"
                visible: host.isSimPaused
                z: 4
            }

            // Tiny corner ember pip: soft sage when live, warm wax-amber when paused (static)
            Rectangle {
                anchors.top: parent.top
                anchors.right: parent.right
                anchors.topMargin: host.isWindowHost ? 3 : 2
                anchors.rightMargin: host.isWindowHost ? 3 : 2
                width: host.isWindowHost ? 6 : 5
                height: width
                radius: width * 0.5
                color: host.isSimPaused ? "#f0b84e" : "#8fb86e"
                border.width: 1
                border.color: host.isSimPaused ? "#5a2b08" : "#263b19"
                opacity: host.isSimPaused ? 1.0 : 0.85
                z: 5
            }
        }

        // 2. Reload Village (Left-click = instant in-process reload; Right/Shift-click = full QML/shell reload)
        OptionBtn {
            iconName: "reload"
            tileLabel: "Reload"
            onClicked: host.reloadWidgetRequested()
            onAltClicked: host.hardReloadWidgetRequested()
        }

        // 3. Fullscreen / Collapse Window
        OptionBtn {
            iconName: "expand"
            tileLabel: host.isWindowHost ? "Widget" : "Full"
            onClicked: host.toggleWindowedRequested()
        }

        // 4. Villagers Roster Modal
        OptionBtn {
            iconName: "villagers"
            tileLabel: "Folk"
            isActive: villagersModal.open
            onClicked: {
                host.weatherPopupOpen = false;
                host.settingsPopupOpen = false;
                host.updatePopupOpen = false;
                villagersModal.open = !villagersModal.open;
            }
        }

        // 5. Speech Bubbles Toggle (default ON = idle; checked when muted/OFF)
        OptionBtn {
            iconName: "scroll"
            tileLabel: host.showBubbles ? "Speech" : "Muted"
            isActive: !host.showBubbles
            dimmed: !host.showBubbles
            onClicked: host.toggleBubblesRequested()
        }

        // 6. Possess Guide/Vagrant
        OptionBtn {
            iconName: "boots"
            tileLabel: "Walk"
            isActive: host.possessVagrant
            onClicked: host.togglePossessRequested()
        }

        // 7. Weather Forecast Button (compact card pill; in fullscreen the clickable Weather Badge replaces it cleanly!)
        OptionBtn {
            id: weatherOptionBtn
            visible: !host.isWindowHost
            iconName: "weather"
            tileLabel: host.activeWeatherOffset > 0 ? ("+" + host.activeWeatherOffset + "h") : "Weather"
            badgeText: (!host.dockTallTiles && host.activeWeatherOffset > 0) ? ("+" + host.activeWeatherOffset) : ""
            isActive: host.weatherPopupOpen || host.activeWeatherOffset > 0 || !!(host.weatherService && host.weatherService.forceSnow)
            onClicked: {
                host.settingsPopupOpen = false;
                host.updatePopupOpen = false;
                host.weatherPopupOpen = !host.weatherPopupOpen;
            }
        }

        // 8. Roofs Cutaway Toggle (hidden for underground realms)
        OptionBtn {
            visible: !host.realmMeta.isUnderground
            iconName: "cottage"
            tileLabel: "Roofs"
            isActive: host.showRoofs
            onClicked: host.toggleRoofsRequested()
        }

        // 8b. Smite Toggle (throw lightning, start fires, trigger bucket brigade & 60s repairs!)
        OptionBtn {
            iconName: "lightning"
            tileLabel: "Smite"
            isActive: host.smiteMode
            onClicked: host.smiteMode = !host.smiteMode
        }

        // 9. Village-Specific Buttons (Mountain Interior Cutaway in 5th village — Kragdûr)
        OptionBtn {
            visible: !!host.realmMeta.hasMineCutaway
            iconName: "pickaxe"
            tileLabel: "Mines"
            isActive: host.showMineInterior
            onClicked: host.toggleMineInteriorRequested()
        }

        // 10. Concise Settings (UI Size, Transparency, Bubbles, Zoom, Shade, Update, Quit)
        OptionBtn {
            id: settingsOptionBtn
            iconName: "gear"
            tileLabel: "Settings"
            badgeText: (host._host && host._host.updateAvailable) ? "!" : ""
            isActive: host.settingsPopupOpen || host.updatePopupOpen
            onClicked: {
                host.weatherPopupOpen = false;
                host.updatePopupOpen = false;
                host.settingsPopupOpen = !host.settingsPopupOpen;
            }
        }
    }

    // ── Weather Badge (Hand-Painted Carved Wood Sky Plaque in Both Card & Fullscreen!) ──
    Item {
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
            ? Math.max(Math.round((host.dockTallTiles ? 86 : 68) * host.dockFitScale), weatherBadgeCol.implicitWidth + Math.round((host.dockTallTiles ? 20 : 18) * host.dockFitScale))
            : (weatherBadgeCol.implicitWidth + Math.round(18 * host.cardFitScale))
        height: host.isWindowHost ? host.dockBtnH : host.cardBarH

        BorderImage {
            anchors.fill: parent
            border.left: 12
            border.right: 12
            border.top: 10
            border.bottom: 10
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
            source: (host.weatherPopupOpen || host.activeWeatherOffset > 0)
                ? Config.assetUrl("ui/btn_tile_active.png")
                : (wbHov.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png"))
        }

        Column {
            id: weatherBadgeCol
            anchors.centerIn: parent
            spacing: host.dockTallTiles ? 1 : 0

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: host.realmMeta.isUnderground
                    ? (host.dockTallTiles ? "Underground" : "Underground · Dry")
                    : (host.weatherService ? host.weatherService.weatherBadge : "")
                color: CraftTheme.woodInk
                font.family: CraftTheme.serifFont
                font.pixelSize: host.isWindowHost ? Math.max(8, Math.round((host.dockTallTiles ? 11.5 : 10) * host.dockFitScale)) : host.cardBadgeFont
                font.bold: true
            }

            Text {
                visible: host.dockTallTiles
                anchors.horizontalCenter: parent.horizontalCenter
                text: host.realmMeta.isUnderground
                    ? "Dry"
                    : (host.weatherService ? host.weatherService.activeForecastTimeLabel : "Now")
                color: host.activeWeatherOffset > 0 ? CraftTheme.woodGoldBright : CraftTheme.woodInkDim
                font.family: CraftTheme.bodyFont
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

    // ── Basic 5 Camera Options (Carved Walnut & Iron Side Tray, Minimizable!) ──
    Item {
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
            : (host.isWindowHost ? (districtRow.implicitWidth + Math.round(14 * host.dockFitScale)) : (districtRow.implicitWidth + Math.round(14 * host.cardFitScale)))
        Behavior on width { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
        height: host.isWindowHost ? (host.dockBtnH + Math.round(10 * host.dockFitScale)) : host.cardBarH

        BorderImage {
            anchors.fill: parent
            source: Config.assetUrl("ui/plank_walnut_9s.png")
            border.left: 10
            border.right: 10
            border.top: 10
            border.bottom: 10
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
        }

        HoverHandler { id: districtHover }

        Row {
            id: districtRow
            anchors.verticalCenter: parent.verticalCenter
            anchors.left: parent.left
            anchors.leftMargin: host.cameraBarCollapsed
                ? Math.round((districtBar.width - districtToggleBtn.width) * 0.5)
                : (host.isWindowHost ? Math.round(6 * host.dockFitScale) : Math.round(6 * host.cardFitScale))
            spacing: host.isWindowHost ? Math.max(2, Math.round(3 * host.dockFitScale)) : Math.max(2, Math.round(4 * host.cardFitScale))

            // Corner collapse / expand toggle (stays in the exact same bottom-left spot!)
            Item {
                id: districtToggleBtn
                width: host.isWindowHost
                    ? (host.cameraBarCollapsed ? host.dockBtnH : Math.max(18, Math.round(22 * host.dockFitScale)))
                    : (host.cameraBarCollapsed ? (host.cardChipH + Math.round(8 * host.cardFitScale)) : Math.max(13, Math.round(15 * host.cardFitScale)))
                height: host.isWindowHost ? host.dockBtnH : host.cardChipH

                Rectangle {
                    anchors.fill: parent
                    radius: 4
                    color: dtHov.containsMouse ? "#558a5e36" : "transparent"
                }

                CraftIcon {
                    visible: host.cameraBarCollapsed
                    anchors.centerIn: parent
                    iconName: "compass"
                    width: Math.max(13, Math.round(parent.height * 0.68))
                    height: width
                }

                Text {
                    visible: !host.cameraBarCollapsed
                    anchors.centerIn: parent
                    text: "‹"
                    color: dtHov.containsMouse ? CraftTheme.woodGoldBright : CraftTheme.woodInkDim
                    font.family: CraftTheme.displayFont
                    font.pixelSize: host.isWindowHost ? Math.max(11, Math.round(14 * host.dockFitScale)) : Math.max(9, Math.round(11 * host.cardFitScale))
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
                delegate: Item {
                    required property var modelData
                    readonly property real targetCx: host.activeScene ? Math.min(modelData.cx, host.activeScene.maxCamX) : modelData.cx
                    readonly property real targetCy: host.activeScene ? Math.min(modelData.cy, host.activeScene.maxCamY) : modelData.cy
                    readonly property real activeThresholdX: host.activeScene ? Math.min(90, Math.max(12, host.activeScene.maxCamX * 0.45)) : 90
                    readonly property real activeThresholdY: host.activeScene ? Math.min(90, Math.max(12, host.activeScene.maxCamY * 0.45)) : 90
                    readonly property bool isActive: host.activeScene
                        ? (modelData.all
                            ? host.activeScene.overviewMode
                            : (!host.activeScene.overviewMode
                                && Math.abs(host.activeScene.cameraX - targetCx) < activeThresholdX
                                && Math.abs(host.activeScene.cameraY - targetCy) < activeThresholdY))
                        : false

                    width: host.isWindowHost ? (dLbl.implicitWidth + Math.round(14 * host.dockFitScale)) : (dLbl.implicitWidth + Math.round(10 * host.cardFitScale))
                    height: host.isWindowHost ? host.dockBtnH : host.cardChipH

                    BorderImage {
                        visible: isActive || dHov.containsMouse
                        anchors.fill: parent
                        border.left: 8; border.right: 8; border.top: 8; border.bottom: 8
                        source: isActive ? Config.assetUrl("ui/btn_tile_active.png") : Config.assetUrl("ui/btn_tile_hover.png")
                        opacity: isActive ? 1.0 : 0.72
                    }

                    Column {
                        anchors.centerIn: parent
                        spacing: host.dockTallTiles ? 1 : 0

                        Text {
                            visible: host.dockTallTiles
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: modelData.icon || ""
                            color: isActive ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                            font.pixelSize: Math.max(10, Math.round(12 * host.dockFitScale))
                            font.bold: isActive
                        }

                        Text {
                            id: dLbl
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: modelData.label
                            color: isActive ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                            font.family: CraftTheme.serifFont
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

    // ── Village / Realm Switcher (Carved Walnut & Iron Side Tray, Minimizable!) ──
    Item {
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
            : (host.isWindowHost ? (realmRow.implicitWidth + Math.round(14 * host.dockFitScale)) : (realmRow.implicitWidth + Math.round(14 * host.cardFitScale)))
        Behavior on width { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
        height: host.isWindowHost ? (host.dockBtnH + Math.round(10 * host.dockFitScale)) : host.cardBarH

        BorderImage {
            anchors.fill: parent
            source: Config.assetUrl("ui/plank_walnut_9s.png")
            border.left: 10
            border.right: 10
            border.top: 10
            border.bottom: 10
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
        }

        HoverHandler { id: realmHover }

        Row {
            id: realmRow
            anchors.verticalCenter: parent.verticalCenter
            anchors.right: parent.right
            anchors.rightMargin: host.realmBarCollapsed
                ? Math.round((realmBar.width - realmToggleBtn.width) * 0.5)
                : (host.isWindowHost ? Math.round(6 * host.dockFitScale) : Math.round(6 * host.cardFitScale))
            spacing: host.isWindowHost ? Math.max(2, Math.round(3 * host.dockFitScale)) : Math.max(2, Math.round(4 * host.cardFitScale))

            Repeater {
                model: host.realmBarCollapsed ? [] : Config.REALMS
                delegate: Item {
                    required property var modelData
                    readonly property bool isActive: host.currentVillage === modelData.id
                    readonly property string shortLabel: modelData.id === "undercanopy" ? "Canopy"
                        : (modelData.id === "duskhollow" ? "Dusk"
                        : (modelData.id === "mrglmire" ? "Cove"
                        : (modelData.id === "main" ? "Village" : modelData.label)))

                    width: rLbl.implicitWidth + (host.isWindowHost ? Math.round(14 * host.dockFitScale) : Math.round(10 * host.cardFitScale))
                    height: host.isWindowHost ? host.dockBtnH : host.cardChipH

                    BorderImage {
                        visible: isActive || rHov.containsMouse
                        anchors.fill: parent
                        border.left: 8; border.right: 8; border.top: 8; border.bottom: 8
                        source: isActive ? Config.assetUrl("ui/btn_tile_active.png") : Config.assetUrl("ui/btn_tile_hover.png")
                        opacity: isActive ? 1.0 : 0.72
                    }

                    Text {
                        id: rLbl
                        anchors.centerIn: parent
                        text: ((host.isWindowHost && host.dockCompactRealmLabels) || (!host.isWindowHost && host.width < 680)) ? shortLabel : modelData.label
                        color: isActive ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                        font.family: CraftTheme.serifFont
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
            Item {
                id: realmToggleBtn
                width: host.isWindowHost
                    ? (host.realmBarCollapsed ? host.dockBtnH : Math.max(18, Math.round(22 * host.dockFitScale)))
                    : (host.realmBarCollapsed ? (host.cardChipH + Math.round(8 * host.cardFitScale)) : Math.max(13, Math.round(15 * host.cardFitScale)))
                height: host.isWindowHost ? host.dockBtnH : host.cardChipH

                Rectangle {
                    anchors.fill: parent
                    radius: 4
                    color: rtHov.containsMouse ? "#558a5e36" : "transparent"
                }

                CraftIcon {
                    visible: host.realmBarCollapsed
                    anchors.centerIn: parent
                    iconName: "map"
                    width: Math.max(13, Math.round(parent.height * 0.68))
                    height: width
                }

                Text {
                    visible: !host.realmBarCollapsed
                    anchors.centerIn: parent
                    text: "›"
                    color: rtHov.containsMouse ? CraftTheme.woodGoldBright : CraftTheme.woodInkDim
                    font.family: CraftTheme.displayFont
                    font.pixelSize: host.isWindowHost ? Math.max(11, Math.round(14 * host.dockFitScale)) : Math.max(9, Math.round(11 * host.cardFitScale))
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

    // ── Weather Forecast Slider Popup (Carved Walnut & Iron Tray) ──
    Item {
        id: weatherPopup
        visible: host.weatherPopupOpen
        z: 150
        opacity: host.popupOpacity
        width: host.isWindowHost ? 392 : Math.min(340, host.width - 16)
        height: weatherPopupCol.implicitHeight + 48
        transformOrigin: Item.TopLeft
        scale: Math.max(0.75, Math.min(host.popupScale, (host.width - 16) / Math.max(1, width), (host.height - 20) / Math.max(1, height)))

        Rectangle {
            anchors.fill: parent
            anchors.topMargin: 4
            anchors.margins: 2
            radius: 8
            color: "#66080402"
        }

        BorderImage {
            anchors.fill: parent
            source: Config.assetUrl("ui/frame_walnut_iron_9s.png")
            border.left: 30
            border.right: 30
            border.top: 30
            border.bottom: 30
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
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

        CraftWaxSealButton {
            z: 10
            variant: "close"
            uiScale: 0.78
            anchors.top: parent.top
            anchors.right: parent.right
            anchors.topMargin: -5
            anchors.rightMargin: -5
            onClicked: host.weatherPopupOpen = false
        }

        Column {
            id: weatherPopupCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 24
            spacing: 9

            // Header: Current / Forecasted Condition + Time Offset
            Item {
                width: parent.width
                height: 22

                Row {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 6

                    CraftIcon {
                        anchors.verticalCenter: parent.verticalCenter
                        iconName: "weather"
                        width: 18
                        height: 18
                    }

                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        text: host.weatherService
                            ? (host.weatherService.currentCondition + " · " + host.weatherService.currentTemp
                               + (host.weatherService.activePrecipProb > 0 ? (" · " + host.weatherService.activePrecipProb + "% precip") : ""))
                            : "Weather Forecast"
                        color: CraftTheme.woodInk
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: 11
                        font.bold: true
                    }
                }

                Rectangle {
                    anchors.right: parent.right
                    anchors.rightMargin: 12
                    anchors.verticalCenter: parent.verticalCenter
                    width: timeChipLbl.implicitWidth + 12
                    height: 18
                    radius: 4
                    color: host.activeWeatherOffset > 0 ? "#66365c7e" : "#44140b06"
                    border.width: 1
                    border.color: host.activeWeatherOffset > 0 ? "#b098cef8" : "#78866038"

                    Text {
                        id: timeChipLbl
                        anchors.centerIn: parent
                        text: host.weatherService ? host.weatherService.activeForecastTimeLabel : "Now"
                        color: host.activeWeatherOffset > 0 ? "#e8f6ff" : CraftTheme.woodGold
                        font.family: CraftTheme.serifFont
                        font.pixelSize: 9
                        font.bold: true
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
                            color: selected ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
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

            // Interactive 0h..+8h Carved Wood Forecast Slider
            Item {
                id: sliderArea
                width: parent.width
                height: 36

                CraftWoodSlider {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    from: 0
                    to: 8
                    stepSize: 1
                    value: host.activeWeatherOffset
                    uiScale: 0.95
                    onMoved: function(newVal) {
                        if (host.weatherService) host.weatherService.setForecastOffset(Math.round(newVal));
                    }
                }

                // 9 Discrete Hour Labels (Now, +1h .. +8h)
                Repeater {
                    model: 9
                    delegate: Item {
                        required property int index
                        readonly property bool selected: host.activeWeatherOffset === index
                        x: Math.round(9 + (sliderArea.width - 18) * (index / 8.0)) - 14
                        y: 22
                        width: 28
                        height: 14

                        Text {
                            anchors.centerIn: parent
                            text: index === 0 ? "Now" : ("+" + index + "h")
                            color: selected ? CraftTheme.woodGoldBright : CraftTheme.woodInkDim
                            font.family: CraftTheme.serifFont
                            font.pixelSize: 8
                            font.bold: selected
                        }

                        MouseArea {
                            anchors.fill: parent
                            cursorShape: Qt.PointingHandCursor
                            onClicked: if (host.weatherService) host.weatherService.setForecastOffset(index)
                        }
                    }
                }
            }

            // Footer: Reset to Now + Force Snow override (+ underground note if applicable)
            Item {
                width: parent.width
                height: 28

                CraftActionButton {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Current Time"
                    uiScale: 0.92
                    minWidth: 112
                    enabled: host.activeWeatherOffset > 0
                    onClicked: if (host.weatherService) host.weatherService.setForecastOffset(0)
                }

                CraftActionButton {
                    visible: !host.realmMeta.isUnderground
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    text: (host.weatherService && host.weatherService.forceSnow) ? "Snow: On" : "Force Snow"
                    uiScale: 0.92
                    minWidth: 108
                    onClicked: if (host.weatherService) host.weatherService.forceSnow = !host.weatherService.forceSnow
                }

                Text {
                    visible: !!host.realmMeta.isUnderground
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Underground (sky hidden)"
                    color: CraftTheme.woodInkDim
                    font.family: CraftTheme.serifFont
                    font.italic: true
                    font.pixelSize: 9
                }
            }

            // Unified Lunar Cycle & Sun Arc parchment plaque (consistent with handcrafted UI)
            CraftParchmentCard {
                visible: !!host.weatherService
                width: parent.width
                height: 26

                Text {
                    anchors.centerIn: parent
                    width: parent.width - 16
                    horizontalAlignment: Text.AlignHCenter
                    elide: Text.ElideRight
                    text: host.weatherService ? host.weatherService.celestialSummary : ""
                    color: (host.weatherService && host.weatherService.isFullMoon) ? CraftTheme.skyInk : CraftTheme.inkDark
                    font.family: CraftTheme.serifFont
                    font.pixelSize: 9
                    font.bold: true
                }
            }

            // Standalone Weather City Picker
            Item {
                visible: !!host._host && !host.realmMeta.isUnderground
                width: parent.width
                height: 28

                CraftParchmentCard {
                    anchors.left: parent.left
                    anchors.right: citySetBtn.left
                    anchors.rightMargin: 6
                    anchors.verticalCenter: parent.verticalCenter
                    height: 26

                    TextInput {
                        id: cityInput
                        anchors.fill: parent
                        anchors.leftMargin: 10
                        anchors.rightMargin: 10
                        verticalAlignment: TextInput.AlignVCenter
                        text: host._host ? host._host.weatherLocationName : ""
                        color: CraftTheme.inkDark
                        selectionColor: "#88c49a5c"
                        font.family: CraftTheme.serifFont
                        font.pixelSize: 10
                        clip: true
                        onAccepted: if (host._host && text.trim().length > 0) host._host.searchWeatherCity(text.trim())
                    }
                }

                CraftActionButton {
                    id: citySetBtn
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Set City"
                    uiScale: 0.92
                    minWidth: 92
                    onClicked: if (host._host && cityInput.text.trim().length > 0) host._host.searchWeatherCity(cityInput.text.trim())
                }
            }
        }
    }

    // ── Update Popover (Carved Walnut & Iron Tray) ──
    Item {
        id: updatePopup
        visible: host.updatePopupOpen && !!host._host
        z: 150
        opacity: host.popupOpacity
        width: host.isWindowHost ? 372 : Math.min(340, host.width - 16)
        height: updatePopupCol.implicitHeight + 48
        transformOrigin: Item.TopLeft
        scale: Math.max(0.75, Math.min(host.popupScale, (host.width - 16) / Math.max(1, width), (host.height - 20) / Math.max(1, height)))

        Rectangle {
            anchors.fill: parent
            anchors.topMargin: 4
            anchors.margins: 2
            radius: 8
            color: "#66080402"
        }

        BorderImage {
            anchors.fill: parent
            source: Config.assetUrl("ui/frame_walnut_iron_9s.png")
            border.left: 30
            border.right: 30
            border.top: 30
            border.bottom: 30
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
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

        CraftWaxSealButton {
            z: 10
            variant: "close"
            uiScale: 0.78
            anchors.top: parent.top
            anchors.right: parent.right
            anchors.topMargin: -5
            anchors.rightMargin: -5
            onClicked: host.updatePopupOpen = false
        }

        Column {
            id: updatePopupCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 24
            spacing: 9

            Row {
                spacing: 7

                CraftIcon {
                    anchors.verticalCenter: parent.verticalCenter
                    iconName: "reload"
                    width: 16
                    height: 16
                }

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Widgetwick Updates"
                    color: CraftTheme.woodInk
                    font.family: CraftTheme.bodyFont
                    font.pixelSize: 12
                    font.bold: true
                }

                Rectangle {
                    anchors.verticalCenter: parent.verticalCenter
                    width: verLbl.implicitWidth + 10
                    height: 16
                    radius: 4
                    color: "#44140b06"
                    border.width: 1
                    border.color: "#78c8a274"
                    Text {
                        id: verLbl
                        anchors.centerIn: parent
                        text: host._host ? ("v" + host._host.appVersion) : ""
                        color: CraftTheme.woodGold
                        font.family: CraftTheme.serifFont
                        font.pixelSize: 9
                        font.bold: true
                    }
                }
            }

            Text {
                width: parent.width
                wrapMode: Text.WordWrap
                text: host._host ? host._host.updateStatusText : ""
                color: (host._host && host._host.updateAvailable) ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                font.family: CraftTheme.bodyFont
                font.pixelSize: 11
            }

            // Carved Wood Groove Progress Bar while downloading
            Item {
                visible: !!(host._host && host._host.updateInstalling)
                width: parent.width
                height: 12

                BorderImage {
                    anchors.fill: parent
                    source: Config.assetUrl("ui/slider_groove_9s.png")
                    border.left: 14; border.right: 14; border.top: 4; border.bottom: 4
                }

                Rectangle {
                    anchors.left: parent.left
                    anchors.leftMargin: 5
                    anchors.verticalCenter: parent.verticalCenter
                    height: 4
                    width: Math.max(8, (parent.width - 10) * ((host._host ? host._host.updateProgress : 0) / 100.0))
                    radius: 2
                    color: CraftTheme.woodGold
                    Behavior on width { NumberAnimation { duration: 120 } }
                }
            }

            Row {
                width: parent.width
                spacing: 6

                CraftActionButton {
                    visible: !!(host._host && host._host.updateAvailable)
                    uiScale: 0.88
                    enabled: !!(host._host && !host._host.updateInstalling)
                    text: (host._host && host._host.updateInstalling)
                        ? ("Installing " + host._host.updateProgress + "%")
                        : ("Update v" + (host._host ? host._host.latestVersion : ""))
                    onClicked: if (host._host) host._host.installUpdate()
                }

                CraftActionButton {
                    uiScale: 0.88
                    enabled: !!(host._host && !host._host.updateChecking && !host._host.updateInstalling)
                    text: (host._host && host._host.updateChecking) ? "Checking..." : "Check Now"
                    onClicked: if (host._host) host._host.checkForUpdates()
                }

                CraftActionButton {
                    uiScale: 0.88
                    text: "Releases"
                    onClicked: if (host._host) host._host.openReleasePage()
                }
            }
        }
    }

    // ── Reusable Handcrafted Setting Slider Row (used inside Settings Popover) ──
    component SettingSliderRow: Item {
        id: sRow
        property string iconName: ""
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

        readonly property bool compact: host.height < 420

        width: parent ? parent.width : 260
        height: compact ? 32 : 36

        function nudge(delta) {
            var finalVal = Math.max(minVal, Math.min(maxVal, Number((currentVal + delta).toFixed(3))));
            sRow.valueEdited(finalVal);
        }

        // Top label + live value
        Item {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            height: sRow.compact ? 14 : 16

            Row {
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                spacing: 5

                CraftIcon {
                    visible: sRow.iconName.length > 0
                    anchors.verticalCenter: parent.verticalCenter
                    iconName: sRow.iconName
                    width: sRow.compact ? 11 : 13
                    height: width
                }

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: sRow.labelText
                    color: CraftTheme.woodInk
                    font.family: CraftTheme.serifFont
                    font.pixelSize: sRow.compact ? 10 : 11
                    font.bold: true
                }
            }

            Text {
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                text: sRow.valueText
                color: CraftTheme.woodGoldBright
                font.family: CraftTheme.bodyFont
                font.pixelSize: sRow.compact ? 9 : 10
                font.bold: true
            }
        }

        // Bottom carved wood slider + optional carved - / + steppers
        Item {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            height: sRow.compact ? 18 : 20

            Item {
                id: minusBtn
                visible: sRow.showSteppers
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                width: sRow.compact ? 18 : 20
                height: sRow.compact ? 16 : 18

                Image {
                    anchors.fill: parent
                    mipmap: true
                    source: minusHov.pressed
                        ? Config.assetUrl("ui/btn_tile_pressed.png")
                        : (minusHov.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png"))
                }

                Text {
                    anchors.centerIn: parent
                    text: "−"
                    color: CraftTheme.woodInk
                    font.family: CraftTheme.displayFont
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

            Item {
                id: plusBtn
                visible: sRow.showSteppers
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                width: sRow.compact ? 18 : 20
                height: sRow.compact ? 16 : 18

                Image {
                    anchors.fill: parent
                    mipmap: true
                    source: plusHov.pressed
                        ? Config.assetUrl("ui/btn_tile_pressed.png")
                        : (plusHov.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png"))
                }

                Text {
                    anchors.centerIn: parent
                    text: "+"
                    color: CraftTheme.woodInk
                    font.family: CraftTheme.displayFont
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

            CraftWoodSlider {
                anchors.left: sRow.showSteppers ? minusBtn.right : parent.left
                anchors.right: sRow.showSteppers ? plusBtn.left : parent.right
                anchors.leftMargin: sRow.showSteppers ? 6 : 0
                anchors.rightMargin: sRow.showSteppers ? 6 : 0
                anchors.verticalCenter: parent.verticalCenter
                from: sRow.minVal
                to: sRow.maxVal
                stepSize: sRow.stepVal
                value: sRow.currentVal
                uiScale: sRow.compact ? 0.84 : 0.92
                onMoved: function(v) { sRow.valueEdited(Number(v.toFixed(3))); }
            }
        }
    }

    // ── Handcrafted Display & View Settings Popover (Carved Walnut & Iron Tray) ──
    Item {
        id: settingsPopup
        visible: host.settingsPopupOpen
        z: 150
        opacity: host.popupOpacity
        readonly property bool compact: host.height < 420
        width: host.isWindowHost ? 344 : Math.min(318, host.width - 16)
        height: settingsPopupCol.implicitHeight + (settingsPopup.compact ? 36 : 48)
        transformOrigin: Item.TopLeft
        scale: Math.max(0.50, Math.min(
            host.popupScale,
            (host.width - 16) / Math.max(1, width),
            (host.isWindowHost ? (host.dockTopY - 20) : (host.height - 20)) / Math.max(1, height)
        ))

        Rectangle {
            anchors.fill: parent
            anchors.topMargin: 4
            anchors.margins: 2
            radius: 8
            color: "#66080402"
        }

        BorderImage {
            anchors.fill: parent
            source: Config.assetUrl("ui/frame_walnut_iron_9s.png")
            border.left: 30
            border.right: 30
            border.top: 30
            border.bottom: 30
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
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

        CraftWaxSealButton {
            z: 10
            variant: "close"
            uiScale: 0.78
            anchors.top: parent.top
            anchors.right: parent.right
            anchors.topMargin: -5
            anchors.rightMargin: -5
            onClicked: host.settingsPopupOpen = false
        }

        Column {
            id: settingsPopupCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: settingsPopup.compact ? 18 : 24
            spacing: settingsPopup.compact ? 4 : 7

            // Header: Title + Guide + Reset
            Item {
                width: parent.width
                height: 22

                Row {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 6

                    CraftIcon {
                        anchors.verticalCenter: parent.verticalCenter
                        iconName: "gear"
                        width: 16
                        height: 16
                    }

                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        text: "Display & View"
                        color: CraftTheme.woodInk
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: host.height < 310 ? 11 : 12
                        font.bold: true
                    }
                }

                Row {
                    anchors.right: parent.right
                    anchors.rightMargin: 12
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 5

                    Item {
                        anchors.verticalCenter: parent.verticalCenter
                        width: guideLbl.implicitWidth + 14
                        height: 20

                        BorderImage {
                            anchors.fill: parent
                            border.left: 8; border.right: 8; border.top: 6; border.bottom: 6
                            source: guideHov.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png")
                        }
                        Text {
                            id: guideLbl
                            anchors.centerIn: parent
                            text: "Guide"
                            color: CraftTheme.woodGoldBright
                            font.family: CraftTheme.serifFont
                            font.pixelSize: 9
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

                    Item {
                        anchors.verticalCenter: parent.verticalCenter
                        width: resetLbl.implicitWidth + 14
                        height: 20

                        BorderImage {
                            anchors.fill: parent
                            border.left: 8; border.right: 8; border.top: 6; border.bottom: 6
                            source: resetHov.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png")
                        }
                        Text {
                            id: resetLbl
                            anchors.centerIn: parent
                            text: "Reset"
                            color: CraftTheme.woodInkSoft
                            font.family: CraftTheme.serifFont
                            font.pixelSize: 9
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
                }
            }

            // Carved divider
            Rectangle {
                width: parent.width
                height: 1
                color: CraftTheme.woodRule
            }

            // 1. UI Size
            SettingSliderRow {
                iconName: "expand"
                labelText: "UI Size"
                valueText: Math.round(host.effHudScale * 100) + "%"
                minVal: 0.75
                maxVal: 2.0
                stepVal: 0.05
                currentVal: host.effHudScale
                onValueEdited: function(v) { host.setHudScaleRequested(v); }
            }

            // 2. UI Transparency
            SettingSliderRow {
                iconName: "gear"
                labelText: "UI Transparency"
                valueText: Math.round(host.hudTransparency * 100) + "%"
                minVal: 0.0
                maxVal: 0.80
                stepVal: 0.05
                currentVal: host.hudTransparency
                onValueEdited: function(v) { host.setHudTransparencyRequested(v); }
            }

            // 3. Chat Bubble Size
            SettingSliderRow {
                iconName: "scroll"
                labelText: "Chat Bubble Size"
                valueText: Math.round(host.bubbleScale * 100) + "%"
                minVal: 0.65
                maxVal: 2.0
                stepVal: 0.05
                currentVal: host.bubbleScale
                onValueEdited: function(v) {
                    host.setBubbleScaleRequested(v);
                    if (host.activeScene) host.activeScene.showPreviewBubble();
                }
            }

            // 4. Chat Bubble Transparency
            SettingSliderRow {
                iconName: "scroll"
                labelText: "Chat Bubble Transparency"
                valueText: Math.round(host.bubbleTransparency * 100) + "%"
                minVal: 0.0
                maxVal: 0.80
                stepVal: 0.05
                currentVal: host.bubbleTransparency
                onValueEdited: function(v) {
                    host.setBubbleTransparencyRequested(v);
                    if (host.activeScene) host.activeScene.showPreviewBubble();
                }
            }

            // 5. Camera Zoom In / Out
            SettingSliderRow {
                iconName: "spyglass"
                labelText: "Zoom"
                valueText: host.activeZoom <= 1.02
                    ? "All (1.0×)"
                    : (host.activeZoom.toFixed(2).replace(/\.00$/, ".0") + "×")
                minVal: 1.0
                maxVal: 3.0
                stepVal: 0.10
                currentVal: host.activeZoom
                showSteppers: true
                onValueEdited: function(v) {
                    if (host.activeScene) host.activeScene.setZoom(v);
                }
            }

            // 6. News vs. Everyday Talk Probability
            SettingSliderRow {
                iconName: "scroll"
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
                onValueEdited: function(v) { host.setNewsChanceRequested(v); }
            }

            // 7. Window Size quick actions (16:9 snap & Default size reset)
            Item {
                width: parent.width
                height: settingsPopup.compact ? 22 : 24

                Text {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Window Size"
                    color: CraftTheme.woodInk
                    font.family: CraftTheme.serifFont
                    font.pixelSize: 10
                    font.bold: true
                }

                Row {
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 4

                    Item {
                        width: aspectBtnLbl.implicitWidth + 14
                        height: host.height < 310 ? 19 : 21

                        BorderImage {
                            anchors.fill: parent
                            border.left: 8; border.right: 8; border.top: 6; border.bottom: 6
                            source: aspectBtnArea.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png")
                        }
                        Text {
                            id: aspectBtnLbl
                            anchors.centerIn: parent
                            text: "16:9"
                            color: aspectBtnArea.containsMouse ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                            font.family: CraftTheme.serifFont
                            font.pixelSize: 9
                            font.bold: true
                        }
                        MouseArea {
                            id: aspectBtnArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: host.snapAspect16by9Requested()
                        }
                    }

                    Item {
                        width: defSizeBtnLbl.implicitWidth + 14
                        height: host.height < 310 ? 19 : 21

                        BorderImage {
                            anchors.fill: parent
                            border.left: 8; border.right: 8; border.top: 6; border.bottom: 6
                            source: defSizeBtnArea.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png")
                        }
                        Text {
                            id: defSizeBtnLbl
                            anchors.centerIn: parent
                            text: "Default"
                            color: defSizeBtnArea.containsMouse ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                            font.family: CraftTheme.serifFont
                            font.pixelSize: 9
                            font.bold: true
                        }
                        MouseArea {
                            id: defSizeBtnArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                if (typeof Host !== "undefined" && Host && typeof Host.resetWindowSize === "function") {
                                    Host.resetWindowSize();
                                }
                            }
                        }
                    }
                }
            }

            // 8. Graphics Quality (Auto / Eco / Normal / Ultra)
            Item {
                width: parent.width
                height: settingsPopup.compact ? 22 : 24

                Text {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Graphics"
                    color: (host.ecoActive || host.ultraActive) ? CraftTheme.woodGoldBright : CraftTheme.woodInk
                    font.family: CraftTheme.serifFont
                    font.pixelSize: 10
                    font.bold: true
                }

                Row {
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 3

                    Repeater {
                        model: [
                            { id: "auto",   label: "Auto" },
                            { id: "eco",    label: "Eco" },
                            { id: "normal", label: "Normal" },
                            { id: "ultra",  label: "Ultra" }
                        ]

                        Item {
                            required property var modelData
                            readonly property bool selected: host.graphicsMode === modelData.id
                            width: gfxLbl.implicitWidth + 10
                            height: host.height < 310 ? 19 : 21

                            BorderImage {
                                anchors.fill: parent
                                border.left: 8; border.right: 8; border.top: 6; border.bottom: 6
                                source: selected
                                    ? Config.assetUrl("ui/btn_tile_active.png")
                                    : (gfxBtnArea.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png"))
                            }

                            Text {
                                id: gfxLbl
                                anchors.centerIn: parent
                                text: modelData.label
                                color: selected ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                                font.family: CraftTheme.serifFont
                                font.pixelSize: 9
                                font.bold: selected
                            }

                            MouseArea {
                                id: gfxBtnArea
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: host.setGraphicsModeRequested(modelData.id)
                            }
                        }
                    }
                }
            }

            // Compact status note for Auto resolution or Ultra battery fallback
            Text {
                visible: host.graphicsMode === "auto" || host.ultraBatteryFallback
                width: parent.width
                height: visible ? 13 : 0
                horizontalAlignment: Text.AlignRight
                verticalAlignment: Text.AlignVCenter
                text: host.ultraBatteryFallback
                    ? "Plug in for Ultra · running Normal on battery"
                    : (host.ecoActive ? "Auto · Eco (battery)" : "Auto · Normal (plugged in)")
                color: host.ultraBatteryFallback ? "#e8b86a" : CraftTheme.woodInkSoft
                font.family: CraftTheme.serifFont
                font.pixelSize: 8
                elide: Text.ElideRight
            }

            // Carved divider before System Telemetry & Quick Actions
            Rectangle {
                width: parent.width
                height: 1
                color: CraftTheme.woodRule
            }

            // Unified Live PC Health Telemetry (handcrafted parchment inset strip)
            CraftParchmentCard {
                visible: !!host.pcHealthService
                width: parent.width
                height: settingsPopup.compact ? 22 : 24

                Text {
                    anchors.centerIn: parent
                    width: parent.width - 14
                    horizontalAlignment: Text.AlignHCenter
                    elide: Text.ElideRight
                    text: host.pcHealthService ? host.pcHealthService.summaryLine : ""
                    color: (host.pcHealthService && host.pcHealthService.isHot)
                        ? CraftTheme.waxRed
                        : ((host.pcHealthService && host.pcHealthService.isWarm) ? "#7d4a14" : CraftTheme.inkDark)
                    font.family: CraftTheme.serifFont
                    font.pixelSize: 9
                    font.bold: true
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
                height: settingsPopup.compact ? 22 : 24

                Row {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 5

                    // Shade / Art Palette Toggle (Glade / Sunlit)
                    Item {
                        width: shadeBtnLbl.implicitWidth + 14
                        height: host.height < 310 ? 21 : 23

                        BorderImage {
                            anchors.fill: parent
                            border.left: 8; border.right: 8; border.top: 6; border.bottom: 6
                            source: host.artPalette === "sunlit"
                                ? Config.assetUrl("ui/btn_tile_active.png")
                                : (shadeBtnHov.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png"))
                        }

                        Text {
                            id: shadeBtnLbl
                            anchors.centerIn: parent
                            text: host.artPalette === "glade" ? "Glade" : "Sunlit"
                            color: host.artPalette === "sunlit" ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                            font.family: CraftTheme.serifFont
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

                    // Free PC Games Modal
                    Item {
                        visible: !!host.gamesService
                        width: gamesRow.implicitWidth + 14
                        height: host.height < 310 ? 21 : 23

                        BorderImage {
                            anchors.fill: parent
                            border.left: 8; border.right: 8; border.top: 6; border.bottom: 6
                            source: gamesBtnHov.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png")
                        }

                        Row {
                            id: gamesRow
                            anchors.centerIn: parent
                            spacing: 4

                            CraftIcon {
                                anchors.verticalCenter: parent.verticalCenter
                                iconName: "gift"
                                width: 12
                                height: 12
                            }
                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: (host.gamesService && host.gamesService.deals && host.gamesService.deals.length > 0)
                                    ? String(host.gamesService.deals.length)
                                    : "Games"
                                color: CraftTheme.woodInkSoft
                                font.family: CraftTheme.serifFont
                                font.pixelSize: 9
                                font.bold: true
                            }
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

                    // Live Feeds Modal (6 optional ambient integrations)
                    Item {
                        visible: !!host.ambientHub
                        width: liveBtnLbl.implicitWidth + 14
                        height: host.height < 310 ? 21 : 23

                        BorderImage {
                            anchors.fill: parent
                            border.left: 8; border.right: 8; border.top: 6; border.bottom: 6
                            source: (host.ambientHub && host.ambientHub.activeCount > 0)
                                ? Config.assetUrl("ui/btn_tile_active.png")
                                : (liveBtnHov.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png"))
                        }

                        Text {
                            id: liveBtnLbl
                            anchors.centerIn: parent
                            text: (host.ambientHub && host.ambientHub.activeCount > 0)
                                ? ("Live (" + host.ambientHub.activeCount + ")")
                                : "Live Feeds"
                            color: (host.ambientHub && host.ambientHub.activeCount > 0) ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                            font.family: CraftTheme.serifFont
                            font.pixelSize: 9
                            font.bold: true
                        }

                        MouseArea {
                            id: liveBtnHov
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                host.settingsPopupOpen = false;
                                host.weatherPopupOpen = false;
                                host.updatePopupOpen = false;
                                ambientModal.open = true;
                            }
                        }
                    }

                    // Update Check / Installer (Standalone Only)
                    Item {
                        visible: !!host._host
                        width: updBtnLbl.implicitWidth + 14
                        height: host.height < 310 ? 21 : 23

                        BorderImage {
                            anchors.fill: parent
                            border.left: 8; border.right: 8; border.top: 6; border.bottom: 6
                            source: (host._host && host._host.updateAvailable)
                                ? Config.assetUrl("ui/btn_tile_active.png")
                                : (updBtnHov.containsMouse ? Config.assetUrl("ui/btn_tile_hover.png") : Config.assetUrl("ui/btn_tile_idle.png"))
                        }

                        Text {
                            id: updBtnLbl
                            anchors.centerIn: parent
                            text: (host._host && host._host.updateInstalling)
                                ? (host._host.updateProgress + "%")
                                : ((host._host && host._host.updateAvailable)
                                    ? ("v" + host._host.latestVersion)
                                    : "Update")
                            color: (host._host && host._host.updateAvailable) ? CraftTheme.woodGoldBright : CraftTheme.woodInkSoft
                            font.family: CraftTheme.serifFont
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

                // Quit Button (Standalone Only — stamped wax-crimson accent)
                Rectangle {
                    visible: !!host._host
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    width: quitBtnLbl.implicitWidth + 14
                    height: host.height < 310 ? 21 : 23
                    radius: 4
                    color: quitBtnHov.containsMouse ? "#9e2d22" : "#702018"
                    border.width: 1
                    border.color: quitBtnHov.containsMouse ? "#e89888" : "#a85648"
                    Behavior on color { ColorAnimation { duration: 120 } }

                    Text {
                        id: quitBtnLbl
                        anchors.centerIn: parent
                        text: "Quit"
                        color: "#fff2e8"
                        font.family: CraftTheme.serifFont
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

            // Subtle hint footer (hidden on short widget cards to keep Quit clear)
            Text {
                visible: host.height >= 380
                width: parent.width
                horizontalAlignment: Text.AlignHCenter
                text: "Scroll wheel zooms · Double-click toggles All · Hover reveals faded UI"
                color: CraftTheme.woodInkDim
                font.family: CraftTheme.serifFont
                font.italic: true
                font.pixelSize: 8
            }
        }
    }

    // ── Modals ──
    VillageFreeGamesModal {
        id: gamesModal
        deals: host.gamesService ? host.gamesService.deals : []
        gamesService: host.gamesService
        s: Math.max(0.75, Math.min(2.0, host.popupScale))
    }

    VillageVillagersModal {
        id: villagersModal
        scene: host.activeScene
        villagersList: host._villagersListFor(host.currentVillage)
        hiddenVillagers: host.currentHiddenVillagers
        modalTitle: host.realmMeta.modalTitle
        s: Math.max(0.75, Math.min(2.0, host.popupScale))
        onVillagerSelected: function(vid) {
            if (host.activeScene) host.activeScene.focusVillager(vid);
        }
        onToggleVillagerVisibility: function(vid) {
            host.toggleVillagerHiddenRequested(host.currentVillage, vid);
        }
        onSetAllVillagersVisible: function(showAll) {
            host.setAllVillagersHiddenRequested(host.currentVillage, !showAll, host._villagersListFor(host.currentVillage));
        }
    }

    VillageWorldMapModal {
        id: worldMapModal
        currentRealm: host.currentVillage
        travelService: host.travelService
        simRunning: host.simRunning
        ecoActive: !!(host.activeScene && host.activeScene.ecoActive)
        s: Math.max(0.75, Math.min(2.0, host.popupScale))
        onTravelRequested: function(realmId) {
            host.switchVillageRequested(realmId, host.isWindowHost);
        }
    }

    VillageAmbientModal {
        id: ambientModal
        ambientHub: host.ambientHub
        s: Math.max(0.78, Math.min(2.0, host.popupScale))
    }

    VillageMarketModal {
        id: marketModal
        marketService: host.ambientHub ? host.ambientHub.market : null
        s: Math.max(0.78, Math.min(2.0, host.popupScale))
    }

    VillageHelpModal {
        id: helpModal
        s: Math.max(0.85, Math.min(1.75, host.popupScale))
    }
}
