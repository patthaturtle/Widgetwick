import QtQuick
import "../Singletons"
import "VillageConfig.js" as Config
import "VillageData.js" as VillageData
import "ElvenData.js" as ElvenData
import "UnderCanopyData.js" as UnderCanopyData
import "DuskhollowData.js" as DuskhollowData
import "KragdurData.js" as KragdurData
import "VilewickData.js" as VilewickData

// Reusable Viewport + Floating HUD / Fullscreen Bottom-Stripe Dock + Lazy Realm Loader + Modals.
Item {
    id: host

    property bool activeHost: true
    property bool isWindowHost: false
    property real uiScale: 1.0
    property string currentVillage: "main"
    property bool showRoofs: false
    property bool showMineInterior: false
    property bool showBubbles: true
    property bool possessVagrant: false
    property string artPalette: "glade"
    property bool openRealmInAllView: false
    property bool weatherPopupOpen: false
    property bool updatePopupOpen: false
    readonly property var _host: typeof Host !== "undefined" ? Host : null
    property var gamesService: null
    property var weatherService: null
    property var powerService: null
    property var newsService: null
    property var travelService: null

    signal toggleWindowedRequested()
    signal toggleRoofsRequested()
    signal toggleMineInteriorRequested()
    signal toggleBubblesRequested()
    signal toggleArtPaletteRequested()
    signal togglePossessRequested()
    signal reloadWidgetRequested()
    signal hardReloadWidgetRequested()
    signal switchVillageRequested(string target, bool openAll)

    property bool _reloadingScene: false
    property var _pendingRestoreCamera: null

    readonly property var realmMeta: Config.getRealm(host.currentVillage)
    readonly property var activeScene: sceneLoader.item
    readonly property int pillSize: 20
    readonly property int pillFont: 9
    readonly property int hudMargin: 8

    // Clean, consistent fullscreen bottom dock geometry (never grows bloated or overlaps!)
    readonly property real fullscreenDockHeight: host.isWindowHost ? (host.width >= 1500 ? 58 : 50) : 0
    readonly property bool dockTallTiles: false
    readonly property int dockPadX: host.width >= 1500 ? 16 : 10
    readonly property int dockGap: host.width >= 1500 ? 8 : 5
    readonly property int dockBtnH: host.width >= 1500 ? 34 : 30
    readonly property int dockOptionW: host.width >= 1500 ? 34 : 30
    readonly property int dockCamW: host.width >= 1500 ? 48 : 40
    readonly property bool dockCompactRealmLabels: host.width < 1560

    readonly property int activeWeatherOffset: host.weatherService ? host.weatherService.forecastOffsetHours : 0
    readonly property string activeWeatherGlyph: host.weatherService ? host.weatherService.weatherGlyph : "⛅"

    function closeAllModals() {
        villagersModal.open = false;
        gamesModal.open = false;
        worldMapModal.open = false;
        host.weatherPopupOpen = false;
        host.updatePopupOpen = false;
    }

    function reloadScene() {
        var sc = sceneLoader.item;
        if (sc) {
            host._pendingRestoreCamera = {
                overviewMode: !!sc.overviewMode,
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
        if (realmId === "vilewick") return VilewickData.VILLAGERS;
        if (realmId === "kragdur") return KragdurData.VILLAGERS;
        if (realmId === "duskhollow") return DuskhollowData.VILLAGERS;
        if (realmId === "undercanopy") return UnderCanopyData.VILLAGERS;
        if (realmId === "elven") return ElvenData.VILLAGERS;
        return VillageData.VILLAGERS;
    }

    // Reusable unified option button: compact circle pill in widget card,
    // semi-transparent tile button covering the lower stripe in fullscreen mode.
    component OptionBtn: Rectangle {
        id: optBtn
        property string iconText: ""
        property string tileLabel: ""
        property string badgeText: ""
        property bool isActive: false
        property bool dimmed: false
        property color activeFill: host.isWindowHost ? "#886b4c30" : "#88140e0a"
        property color activeBorder: host.isWindowHost ? "#b8e4c28e" : "#60d4af7e"
        property color hoverFill: host.isWindowHost ? "#882a1e16" : "#88140e0a"
        property color idleFill: host.isWindowHost ? "#66140e0a" : "#60140e0a"
        property color idleBorder: host.isWindowHost ? "#48845e3c" : "#38845e3c"
        property int iconBump: 0
        signal clicked()
        signal altClicked()

        width: host.isWindowHost ? host.dockOptionW : host.pillSize
        height: host.isWindowHost ? host.dockBtnH : host.pillSize
        radius: host.isWindowHost ? 8 : (host.pillSize * 0.5)
        color: (optHov.containsMouse || optBtn.isActive)
            ? (optBtn.isActive ? optBtn.activeFill : optBtn.hoverFill)
            : optBtn.idleFill
        border.width: 1
        border.color: (optHov.containsMouse || optBtn.isActive) ? optBtn.activeBorder : optBtn.idleBorder

        Behavior on color { ColorAnimation { duration: 120 } }

        Column {
            anchors.centerIn: parent
            spacing: host.dockTallTiles ? 2 : 0

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: optBtn.iconText
                color: (optHov.containsMouse || optBtn.isActive) ? "#fff6e8" : "#d8c4ae"
                opacity: optBtn.dimmed ? 0.42 : 1.0
                font.pixelSize: host.isWindowHost
                    ? ((host.dockTallTiles ? 16 : 13) + optBtn.iconBump)
                    : (host.pillFont + optBtn.iconBump)
            }

            Text {
                visible: host.dockTallTiles && optBtn.tileLabel.length > 0
                anchors.horizontalCenter: parent.horizontalCenter
                text: optBtn.tileLabel
                color: (optHov.containsMouse || optBtn.isActive) ? "#fff2df" : "#cbb49c"
                opacity: optBtn.dimmed ? 0.55 : 0.92
                font.family: Theme.font
                font.pixelSize: host.width >= 1500 ? 9 : 8
                font.bold: optBtn.isActive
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
    Loader {
        id: sceneLoader
        anchors.fill: parent
        active: host.activeHost && !host._reloadingScene
        sourceComponent: {
            if (host.currentVillage === "elven") return elvenComp;
            if (host.currentVillage === "undercanopy") return underCanopyComp;
            if (host.currentVillage === "duskhollow") return duskhollowComp;
            if (host.currentVillage === "kragdur") return kragdurComp;
            if (host.currentVillage === "vilewick") return vilewickComp;
            return mainComp;
        }
        onLoaded: {
            if (host._pendingRestoreCamera && item) {
                var cam = host._pendingRestoreCamera;
                host._pendingRestoreCamera = null;
                if (cam.overviewMode) {
                    item.overviewMode = true;
                } else {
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
            bottomHudInset: host.fullscreenDockHeight
            freeGamesService: host.gamesService
            weatherService: host.weatherService
            newsService: host.newsService
            travelService: host.travelService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            showBubbles: host.showBubbles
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
            bottomHudInset: host.fullscreenDockHeight
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            showBubbles: host.showBubbles
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToUnderCanopy: host.switchVillageRequested("undercanopy", host.isWindowHost)
        }
    }

    Component {
        id: underCanopyComp
        UnderCanopyScene {
            anchors.fill: parent
            bottomHudInset: host.fullscreenDockHeight
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            showBubbles: host.showBubbles
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    Component {
        id: duskhollowComp
        DuskhollowScene {
            anchors.fill: parent
            bottomHudInset: host.fullscreenDockHeight
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            showBubbles: host.showBubbles
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    Component {
        id: kragdurComp
        KragdurScene {
            anchors.fill: parent
            bottomHudInset: host.fullscreenDockHeight
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            showMineInterior: host.showMineInterior
            showBubbles: host.showBubbles
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onToggleMineInteriorRequested: host.toggleMineInteriorRequested()
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    Component {
        id: vilewickComp
        VilewickScene {
            anchors.fill: parent
            bottomHudInset: host.fullscreenDockHeight
            weatherService: host.weatherService
            travelService: host.travelService
            newsService: host.newsService
            simRunning: !!(host.powerService && host.powerService.running) && host.activeHost
            showRoofs: host.showRoofs
            showBubbles: host.showBubbles
            artPalette: host.artPalette
            possessingVagrant: host.possessVagrant
            onReleasePossessionRequested: if (host.possessVagrant) host.togglePossessRequested()
            onTravelToMainVillage: host.switchVillageRequested("main", host.isWindowHost)
            onTravelToElvenVillage: host.switchVillageRequested("elven", host.isWindowHost)
        }
    }

    // ── Fullscreen Lower-Stripe Semi-Transparent Dock Backdrop ──
    // Aligns along the bottom map seam (y=864) so decorative trees show through behind the buttons.
    Rectangle {
        id: fullscreenDockBackdrop
        visible: host.isWindowHost
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: host.fullscreenDockHeight
        z: 100

        Behavior on height { NumberAnimation { duration: 320; easing.type: Easing.OutCubic } }

        gradient: Gradient {
            GradientStop { position: 0.0; color: "#42100b08" }
            GradientStop { position: 0.25; color: "#58100b08" }
            GradientStop { position: 1.0; color: "#780e0906" }
        }

        // Crisp subtle frame border right along the map/stripe seam
        Rectangle {
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.right: parent.right
            height: 1
            color: "#68845e3c"
        }

        // Absorb stray clicks on the stripe so dragging/double-clicking between buttons doesn't pan the map
        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.LeftButton
            onClicked: {
                host.weatherPopupOpen = false;
                host.updatePopupOpen = false;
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

    // Unified frosted pill container framing the center controls + weather badge in fullscreen
    Rectangle {
        visible: host.isWindowHost
        x: host.midStartX - 6
        y: fullscreenDockBackdrop.y + (fullscreenDockBackdrop.height - height) * 0.5
        width: host.midTotalW + 12
        height: host.dockBtnH + 8
        radius: 12
        color: "#8816100b"
        border.width: 1
        border.color: "#50845e3c"
        z: 103
    }

    // ── Unified Options Row (ALL Villages, EXACT Order!) ──
    // 1. Pause  2. Reload  3. Fullscreen  4. Villagers  5. Speech  6. Shade  7. Possession
    // 8. Weather (0h..+8h slider)  9. Roof  10. Village-Specific (Mountain View in Kragdûr)
    Row {
        id: optionsRow
        x: host.isWindowHost ? host.midStartX : host.hudMargin
        y: host.isWindowHost
            ? (fullscreenDockBackdrop.y + (fullscreenDockBackdrop.height - height) * 0.5)
            : host.hudMargin
        spacing: host.isWindowHost ? (host.width >= 1500 ? 6 : 4) : 5
        z: 105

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

        // 6. Shade / Art Palette Toggle (Glade / Sunlit)
        OptionBtn {
            iconText: host.artPalette === "glade" ? "🌲" : "☀"
            tileLabel: host.artPalette === "glade" ? "Glade" : "Sunlit"
            isActive: host.artPalette === "sunlit"
            onClicked: host.toggleArtPaletteRequested()
        }

        // 7. Possess Guide/Vagrant
        OptionBtn {
            iconText: "🎮"
            tileLabel: "Walk"
            isActive: host.possessVagrant
            activeFill: "#94285436"
            activeBorder: "#a888e296"
            onClicked: host.togglePossessRequested()
        }

        // 8. Weather Forecast Button (compact card pill; in fullscreen the clickable Weather Badge replaces it cleanly!)
        OptionBtn {
            id: weatherOptionBtn
            visible: !host.isWindowHost
            iconText: host.activeWeatherGlyph
            tileLabel: host.activeWeatherOffset > 0 ? ("+" + host.activeWeatherOffset + "h") : "Weather"
            badgeText: (!host.dockTallTiles && host.activeWeatherOffset > 0) ? ("+" + host.activeWeatherOffset) : ""
            isActive: host.weatherPopupOpen || host.activeWeatherOffset > 0 || !!(host.weatherService && host.weatherService.forceSnow)
            activeFill: "#8c284c6e"
            activeBorder: "#a898cef8"
            onClicked: host.weatherPopupOpen = !host.weatherPopupOpen
        }

        // 9. Roofs Cutaway Toggle (hidden for underground realms)
        OptionBtn {
            visible: !host.realmMeta.isUnderground
            iconText: "🏠"
            tileLabel: "Roofs"
            isActive: host.showRoofs
            onClicked: host.toggleRoofsRequested()
        }

        // 10. Village-Specific Buttons (Mountain Interior Cutaway in 5th village — Kragdûr)
        OptionBtn {
            visible: !!host.realmMeta.hasMineCutaway
            iconText: "⛰"
            tileLabel: "Mines"
            isActive: host.showMineInterior
            onClicked: host.toggleMineInteriorRequested()
        }

        // 11. Self-Updater Button (Fullscreen Standalone Windows & Linux Only)
        OptionBtn {
            id: updateOptionBtn
            visible: host.isWindowHost && !!host._host
            iconText: (host._host && host._host.updateInstalling) ? "⏳" : "⬇"
            tileLabel: (host._host && host._host.updateAvailable)
                ? ("v" + host._host.latestVersion)
                : "Update"
            badgeText: (host._host && host._host.updateAvailable && !host.dockTallTiles) ? "!" : ""
            isActive: host.updatePopupOpen || !!(host._host && (host._host.updateAvailable || host._host.updateInstalling))
            activeFill: (host._host && host._host.updateAvailable) ? "#96285a38" : "#8c3c2c1c"
            activeBorder: (host._host && host._host.updateAvailable) ? "#c888e8a2" : "#b8e4c288"
            onClicked: {
                host.weatherPopupOpen = false;
                host.updatePopupOpen = !host.updatePopupOpen;
                if (host.updatePopupOpen && host._host && !host._host.updateChecking && !host._host.updateInstalling && !host._host.updateAvailable) {
                    host._host.checkForUpdates();
                }
            }
        }
    }

    // ── Weather Badge (Top-Right in Card Mode, Middle Dock next to Options in Fullscreen!) ──
    Rectangle {
        id: weatherBadge
        x: host.isWindowHost
            ? (optionsRow.x + optionsRow.width + host.dockGap)
            : (host.width - width - host.hudMargin)
        y: host.isWindowHost
            ? (fullscreenDockBackdrop.y + (fullscreenDockBackdrop.height - height) * 0.5)
            : host.hudMargin
        z: 105
        width: host.isWindowHost
            ? Math.max(host.dockTallTiles ? 82 : 64, weatherBadgeCol.implicitWidth + (host.dockTallTiles ? 18 : 14))
            : (weatherBadgeCol.implicitWidth + 14)
        height: host.isWindowHost ? host.dockBtnH : 18
        radius: host.isWindowHost ? 8 : (height * 0.5)
        color: (wbHov.containsMouse || host.weatherPopupOpen)
            ? (host.isWindowHost ? "#88284c6e" : "#78140e0a")
            : (host.isWindowHost ? "#66140e0a" : "#45140e0a")
        border.width: 1
        border.color: (wbHov.containsMouse || host.weatherPopupOpen || host.activeWeatherOffset > 0)
            ? "#8098cef8"
            : (host.isWindowHost ? "#48845e3c" : "#25845e3c")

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
                font.pixelSize: host.isWindowHost ? (host.dockTallTiles ? 12 : 10) : 9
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
                font.pixelSize: 8
                font.bold: host.activeWeatherOffset > 0
            }
        }

        MouseArea {
            id: wbHov
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: host.weatherPopupOpen = !host.weatherPopupOpen
        }
    }

    // ── Basic 5 Camera Options (Bottom-Left in Both Card & Fullscreen Dock) ──
    Rectangle {
        id: districtBar
        x: host.isWindowHost ? host.dockPadX : host.hudMargin
        y: host.isWindowHost
            ? (fullscreenDockBackdrop.y + (fullscreenDockBackdrop.height - height) * 0.5)
            : (host.height - height - host.hudMargin)
        z: 105
        width: host.isWindowHost ? (districtRow.implicitWidth + 10) : (districtRow.implicitWidth + 12)
        height: host.isWindowHost ? (host.dockBtnH + 8) : 18
        radius: host.isWindowHost ? 12 : (height * 0.5)
        color: host.isWindowHost ? "#8816100b" : "#55140e0a"
        border.width: 1
        border.color: host.isWindowHost ? "#50845e3c" : "#28845e3c"

        Row {
            id: districtRow
            anchors.centerIn: parent
            spacing: host.isWindowHost ? 3 : 4

            Repeater {
                model: host.realmMeta.districts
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

                    width: host.isWindowHost ? (dLbl.implicitWidth + (host.width >= 1500 ? 14 : 10)) : (dLbl.implicitWidth + 8)
                    height: host.isWindowHost ? host.dockBtnH : 14
                    radius: host.isWindowHost ? 8 : (height * 0.5)
                    color: host.isWindowHost
                        ? (isActive ? "#98845e3c" : (dHov.containsMouse ? "#7034251a" : "transparent"))
                        : (isActive ? "#88845e3c" : (dHov.containsMouse ? "#40845e3c" : "transparent"))
                    border.width: host.isWindowHost && isActive ? 1 : 0
                    border.color: "#c0e8c896"

                    Column {
                        anchors.centerIn: parent
                        spacing: host.dockTallTiles ? 2 : 0

                        Text {
                            visible: host.dockTallTiles
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: modelData.icon || ""
                            color: isActive ? "#fff6e8" : "#d8c4ae"
                            font.pixelSize: 13
                            font.bold: isActive
                        }

                        Text {
                            id: dLbl
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: modelData.label
                            color: isActive ? "#fff2df" : "#cbb49c"
                            font.family: Theme.font
                            font.pixelSize: host.isWindowHost ? (host.dockTallTiles ? 10 : 10) : 8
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

    // ── Village / Realm Switcher (Bottom-Right in Both Card & Fullscreen Dock) ──
    Rectangle {
        id: realmBar
        x: host.width - width - (host.isWindowHost ? host.dockPadX : host.hudMargin)
        y: host.isWindowHost
            ? (fullscreenDockBackdrop.y + (fullscreenDockBackdrop.height - height) * 0.5)
            : (host.height - height - host.hudMargin)
        z: 105
        width: host.isWindowHost ? (realmRow.implicitWidth + 10) : (realmRow.implicitWidth + 12)
        height: host.isWindowHost ? (host.dockBtnH + 8) : 18
        radius: host.isWindowHost ? 12 : (height * 0.5)
        color: host.isWindowHost ? "#8816100b" : "#55140e0a"
        border.width: 1
        border.color: host.isWindowHost ? "#50845e3c" : "#28845e3c"

        Row {
            id: realmRow
            anchors.centerIn: parent
            spacing: host.isWindowHost ? 3 : 4

            Repeater {
                model: Config.REALMS
                delegate: Rectangle {
                    required property var modelData
                    readonly property bool isActive: host.currentVillage === modelData.id
                    readonly property string shortLabel: modelData.id === "undercanopy" ? "Canopy"
                        : (modelData.id === "duskhollow" ? "Dusk"
                        : (modelData.id === "main" ? "Village" : modelData.label))

                    width: rLbl.implicitWidth + (host.isWindowHost ? (host.width >= 1500 ? 14 : 10) : 8)
                    height: host.isWindowHost ? host.dockBtnH : 14
                    radius: host.isWindowHost ? 8 : (height * 0.5)
                    color: host.isWindowHost
                        ? (isActive ? "#98845e3c" : (rHov.containsMouse ? "#7034251a" : "transparent"))
                        : (isActive ? "#88845e3c" : (rHov.containsMouse ? "#40845e3c" : "transparent"))
                    border.width: host.isWindowHost && isActive ? 1 : 0
                    border.color: "#c0e8c896"

                    Text {
                        id: rLbl
                        anchors.centerIn: parent
                        text: (host.isWindowHost && host.dockCompactRealmLabels) ? shortLabel : modelData.label
                        color: isActive ? "#fff2df" : "#cbb49c"
                        font.family: Theme.font
                        font.pixelSize: host.isWindowHost ? (host.width >= 1500 ? 11 : 10) : 8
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
        }
    }

    // ── Click-Outside Backdrop for Weather & Update Popups ──
    MouseArea {
        visible: host.weatherPopupOpen || host.updatePopupOpen
        anchors.fill: parent
        z: 145
        onClicked: {
            host.weatherPopupOpen = false;
            host.updatePopupOpen = false;
        }
    }

    // ── Weather Forecast Slider Popup (Current Time to +8 Hours in 1-Hour Increments) ──
    Rectangle {
        id: weatherPopup
        visible: host.weatherPopupOpen
        z: 150
        width: host.isWindowHost ? 356 : Math.min(308, host.width - 16)
        height: weatherPopupCol.implicitHeight + 22
        radius: 11
        color: "#ea140e0a"
        border.width: 1
        border.color: "#88845e3c"

        // Anchor right above the fullscreen bottom dock, or below the compact top bar in card mode
        x: {
            var anchorCenter = host.isWindowHost
                ? (weatherBadge.x + weatherBadge.width * 0.5)
                : (optionsRow.x + weatherOptionBtn.x + weatherOptionBtn.width * 0.5);
            var desired = anchorCenter - width * 0.5;
            var pad = host.isWindowHost ? 12 : 8;
            return Math.max(pad, Math.min(host.width - width - pad, desired));
        }
        y: host.isWindowHost
            ? Math.max(12, fullscreenDockBackdrop.y - height - 8)
            : (host.hudMargin + host.pillSize + 6)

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

    // ── Fullscreen Update Popover (Windows & Linux Standalone Self-Updater) ──
    Rectangle {
        id: updatePopup
        visible: host.isWindowHost && host.updatePopupOpen && !!host._host
        z: 150
        width: 340
        height: updatePopupCol.implicitHeight + 22
        radius: 11
        color: "#ea140e0a"
        border.width: 1
        border.color: (host._host && host._host.updateAvailable) ? "#a888e8a2" : "#88845e3c"

        x: {
            var anchorCenter = optionsRow.x + updateOptionBtn.x + updateOptionBtn.width * 0.5;
            var desired = anchorCenter - width * 0.5;
            return Math.max(12, Math.min(host.width - width - 12, desired));
        }
        y: Math.max(12, fullscreenDockBackdrop.y - height - 8)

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

    // ── Modals ──
    VillageFreeGamesModal {
        id: gamesModal
        deals: host.gamesService ? host.gamesService.deals : []
        gamesService: host.gamesService
        s: host.isWindowHost ? 1.5 : host.uiScale
    }

    VillageVillagersModal {
        id: villagersModal
        scene: host.activeScene
        villagersList: host._villagersListFor(host.currentVillage)
        modalTitle: host.realmMeta.modalTitle
        s: host.isWindowHost ? 1.5 : host.uiScale
        onVillagerSelected: function(vid) {
            if (host.activeScene) host.activeScene.focusVillager(vid);
        }
    }

    VillageWorldMapModal {
        id: worldMapModal
        currentRealm: host.currentVillage
        s: host.isWindowHost ? 1.4 : host.uiScale
        onTravelRequested: function(realmId) {
            host.switchVillageRequested(realmId, host.isWindowHost);
        }
    }
}
