import QtQuick
import QtQuick.Window
import org.kde.layershell as LayerShell
import "village"

Window {
    id: widgetWindow

    property int posX: Math.max(0, Math.round(Number(Host.loadSetting("window/x", 80))))
    property int posY: Math.max(0, Math.round(Number(Host.loadSetting("window/y", 80))))

    width: Math.max(384, Math.round(Number(Host.loadSetting("window/width", 640))))
    height: Math.max(216, Math.round(Number(Host.loadSetting("window/height", 360))))
    minimumWidth: 384
    minimumHeight: 216

    visible: true
    color: "transparent"
    title: "Widgetwick"
    flags: Qt.FramelessWindowHint

    // Native wlr-layer-shell (Hyprland, Sway, Niri, River, Wayfire):
    // sits directly on the desktop wallpaper layer behind all tiled & floating windows!
    LayerShell.Window.scope: "widgetwick"
    LayerShell.Window.layer: Host.pinnedToDesktop
        ? LayerShell.Window.LayerBottom
        : LayerShell.Window.LayerTop
    LayerShell.Window.anchors: LayerShell.Window.AnchorTop | LayerShell.Window.AnchorLeft
    LayerShell.Window.exclusionZone: 0
    LayerShell.Window.keyboardInteractivity: (villageWidget.possessVagrant || villageWidget.cardViewportHost.weatherPopupOpen)
        ? LayerShell.Window.KeyboardInteractivityExclusive
        : LayerShell.Window.KeyboardInteractivityOnDemand
    LayerShell.Window.margins.left: widgetWindow.posX
    LayerShell.Window.margins.top: widgetWindow.posY

    function clampToDesktop() {
        var availW = Math.max(480, Screen.desktopAvailableWidth);
        var availH = Math.max(320, Screen.desktopAvailableHeight);
        if (widgetWindow.width > availW) widgetWindow.width = availW;
        if (widgetWindow.height > availH) widgetWindow.height = availH;
        widgetWindow.posX = Math.max(0, Math.min(Math.max(0, availW - widgetWindow.width), widgetWindow.posX));
        widgetWindow.posY = Math.max(0, Math.min(Math.max(0, availH - widgetWindow.height), widgetWindow.posY));
    }

    Component.onCompleted: clampToDesktop()

    onPosXChanged: saveGeomTimer.restart()
    onPosYChanged: saveGeomTimer.restart()
    onWidthChanged: saveGeomTimer.restart()
    onHeightChanged: saveGeomTimer.restart()

    Timer {
        id: saveGeomTimer
        interval: 400
        repeat: false
        onTriggered: {
            Host.saveSetting("window/x", widgetWindow.posX);
            Host.saveSetting("window/y", widgetWindow.posY);
            Host.saveSetting("window/width", widgetWindow.width);
            Host.saveSetting("window/height", widgetWindow.height);
        }
    }

    Connections {
        target: Host
        function onToggleVisibleRequested() {
            widgetWindow.visible = !widgetWindow.visible;
        }
        function onToggleExpandedRequested() {
            villageWidget.isWindowed = !villageWidget.isWindowed;
        }
        function onResetWindowPositionRequested() {
            widgetWindow.width = 640;
            widgetWindow.height = 360;
            widgetWindow.posX = 80;
            widgetWindow.posY = 80;
            widgetWindow.visible = true;
        }
        function onOpenWeatherSettingsRequested() {
            if (villageWidget.isWindowed) {
                layerWinHost.weatherPopupOpen = true;
            } else {
                widgetWindow.visible = true;
                villageWidget.cardViewportHost.weatherPopupOpen = true;
            }
        }
    }

    VillageWidget {
        id: villageWidget
        anchors.fill: parent
        style: "card"
        s: Math.max(0.75, Math.min(1.5, widgetWindow.width / 640.0))
        externalWindowHost: true
        externalWinHost: layerWinHost
    }

    // Native layer-shell top drag handle (updates LayerShell margins directly!)
    Item {
        visible: !Host.lockedPosition && !villageWidget.isWindowed
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.min(parent.width * 0.36, 180)
        height: 14
        z: 500

        Rectangle {
            anchors.centerIn: parent
            width: 38
            height: 3
            radius: 2
            color: (dragArea.containsMouse || dragArea.pressed) ? "#c0f0d8b0" : "#45c8a878"
            Behavior on color { ColorAnimation { duration: 140 } }
        }

        MouseArea {
            id: dragArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.SizeAllCursor
            property real pressLocalX: 0
            property real pressLocalY: 0
            onPressed: function(mouse) {
                pressLocalX = mouse.x;
                pressLocalY = mouse.y;
            }
            onPositionChanged: function(mouse) {
                if (!pressed) return;
                var dx = Math.round(mouse.x - pressLocalX);
                var dy = Math.round(mouse.y - pressLocalY);
                if (dx === 0 && dy === 0) return;
                var maxX = Math.max(0, Screen.desktopAvailableWidth - widgetWindow.width);
                var maxY = Math.max(0, Screen.desktopAvailableHeight - widgetWindow.height);
                widgetWindow.posX = Math.max(0, Math.min(maxX, widgetWindow.posX + dx));
                widgetWindow.posY = Math.max(0, Math.min(maxY, widgetWindow.posY + dy));
            }
        }
    }

    // Native layer-shell bottom-right resize grip
    Item {
        visible: !Host.lockedPosition && !villageWidget.isWindowed
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        width: 18
        height: 18
        z: 500

        Canvas {
            anchors.fill: parent
            opacity: (resizeArea.containsMouse || resizeArea.pressed) ? 0.9 : 0.28
            Behavior on opacity { NumberAnimation { duration: 140 } }
            onPaint: {
                var ctx = getContext("2d");
                ctx.reset();
                ctx.strokeStyle = "#d4af7e";
                ctx.lineWidth = 1.5;
                ctx.beginPath();
                ctx.moveTo(6, 15); ctx.lineTo(15, 6);
                ctx.moveTo(10, 15); ctx.lineTo(15, 10);
                ctx.stroke();
            }
        }

        MouseArea {
            id: resizeArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.SizeFDiagCursor
            property real startX: 0
            property real startY: 0
            property int startW: 640
            property int startH: 360
            onPressed: function(mouse) {
                startX = mouse.x;
                startY = mouse.y;
                startW = widgetWindow.width;
                startH = widgetWindow.height;
            }
            onPositionChanged: function(mouse) {
                if (!pressed) return;
                var maxW = Math.max(384, Screen.desktopAvailableWidth - widgetWindow.posX);
                var maxH = Math.max(216, Screen.desktopAvailableHeight - widgetWindow.posY);
                widgetWindow.width = Math.max(384, Math.min(maxW, Math.round(startW + (mouse.x - startX))));
                widgetWindow.height = Math.max(216, Math.min(maxH, Math.round(startH + (mouse.y - startY))));
            }
        }
    }

    // Full-monitor LayerOverlay expanded workspace window for Hyprland / Sway / Wayland
    Window {
        id: expandedLayerWin
        visible: villageWidget.isWindowed
        title: villageWidget.realmMeta.windowTitle
        color: "#080c10"
        flags: Qt.FramelessWindowHint

        LayerShell.Window.scope: "widgetwick-fullscreen"
        LayerShell.Window.layer: LayerShell.Window.LayerOverlay
        LayerShell.Window.anchors: LayerShell.Window.AnchorTop | LayerShell.Window.AnchorBottom
                                 | LayerShell.Window.AnchorLeft | LayerShell.Window.AnchorRight
        LayerShell.Window.exclusionZone: -1
        LayerShell.Window.keyboardInteractivity: LayerShell.Window.KeyboardInteractivityExclusive

        Shortcut {
            sequence: "Escape"
            enabled: villageWidget.isWindowed
            onActivated: villageWidget.isWindowed = false
        }

        VillageViewportHost {
            id: layerWinHost
            anchors.fill: parent
            activeHost: villageWidget.isWindowed
            isWindowHost: true
            uiScale: 1.5
            currentVillage: villageWidget.currentVillage
            showRoofs: villageWidget.showRoofs
            showMineInterior: villageWidget.showMineInterior
            showBubbles: villageWidget.showBubbles
            possessVagrant: villageWidget.possessVagrant
            artPalette: villageWidget.artPalette
            openRealmInAllView: villageWidget.openRealmInAllView
            gamesService: villageWidget.gamesService
            weatherService: villageWidget.weatherService
            powerService: villageWidget.powerService
            newsService: villageWidget.newsService
            travelService: villageWidget.travelService
            onToggleWindowedRequested: villageWidget.isWindowed = false
            onToggleRoofsRequested: villageWidget.showRoofs = !villageWidget.showRoofs
            onToggleMineInteriorRequested: villageWidget.showMineInterior = !villageWidget.showMineInterior
            onToggleBubblesRequested: villageWidget.showBubbles = !villageWidget.showBubbles
            onToggleArtPaletteRequested: villageWidget.toggleArtPalette()
            onTogglePossessRequested: villageWidget.setPossessVagrant(!villageWidget.possessVagrant)
            onReloadWidgetRequested: villageWidget.reloadVillage()
            onHardReloadWidgetRequested: villageWidget.hardReloadWidget()
            onSwitchVillageRequested: function(target, openAll) { villageWidget.switchVillage(target, openAll); }
        }
    }
}
