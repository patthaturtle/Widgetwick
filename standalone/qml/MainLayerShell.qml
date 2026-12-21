import QtQuick
import QtQuick.Window
import org.kde.layershell as LayerShell
import "village"

Window {
    id: widgetWindow

    readonly property int defaultW: Math.max(640, Math.min(1280, Math.round(Math.max(1920, Screen.desktopAvailableWidth) / 3.0)))
    readonly property int defaultH: Math.round(defaultW * 9.0 / 16.0)

    property int cardX: Math.max(0, Math.round(Number(Host.loadSetting("window/x", 80))))
    property int cardY: Math.max(0, Math.round(Number(Host.loadSetting("window/y", 80))))
    property int cardW: Math.max(384, Math.round(Number(Host.loadSetting("window/width", defaultW))))
    property int cardH: Math.max(216, Math.round(Number(Host.loadSetting("window/height", defaultH))))

    // Live drag/resize state (fixed full-screen layer surface eliminates Wayland
    // margin feedback oscillation and EGL swapchain reallocation stutter)
    // Set true after Component.onCompleted so Qt's default 500x500 pre-configure
    // Window size never clamps the saved card geometry to a 500x500 cube.
    property bool _surfaceReady: false
    property bool dragging: false
    property bool resizing: false
    property int liveW: cardW
    property int liveH: cardH
    property bool _wheelScaling: false

    visible: true
    color: "transparent"
    title: "Widgetwick"
    flags: Qt.FramelessWindowHint

    // Full-output wlr-layer-shell surface (matches Ryoku desktop widgets).
    // Input mask restricts pointer events strictly to the card when idle so
    // clicks everywhere else pass straight through to the desktop & other widgets.
    LayerShell.Window.scope: "widgetwick"
    LayerShell.Window.layer: Host.pinnedToDesktop
        ? LayerShell.Window.LayerBottom
        : LayerShell.Window.LayerTop
    LayerShell.Window.anchors: LayerShell.Window.AnchorTop | LayerShell.Window.AnchorBottom
                             | LayerShell.Window.AnchorLeft | LayerShell.Window.AnchorRight
    // Respect taskbar/panel exclusive zones so the top drag handle can never slide under a top bar
    LayerShell.Window.exclusionZone: 0
    // Never use KeyboardInteractivityExclusive on the desktop card — it steals keyboard from
    // the fullscreen window and every other app on Wayland/Hyprland!
    LayerShell.Window.keyboardInteractivity: villageWidget.isWindowed
        ? LayerShell.Window.KeyboardInteractivityNone
        : LayerShell.Window.KeyboardInteractivityOnDemand

    function boundsW() {
        return widgetWindow.width > 0 ? widgetWindow.width : Math.max(480, Screen.desktopAvailableWidth);
    }

    function boundsH() {
        return widgetWindow.height > 0 ? widgetWindow.height : Math.max(320, Screen.desktopAvailableHeight);
    }

    function syncInputMask() {
        if (widgetWindow.dragging || widgetWindow.resizing) {
            Host.clearInputMask();
            return;
        }
        Host.setInputMask(widgetWindow.cardX, widgetWindow.cardY, widgetWindow.cardW, widgetWindow.cardH);
    }

    function clampToDesktop() {
        // Wait until the compositor configures the anchored full-output layer surface;
        // before that, Qt reports a 500x500 placeholder Window size.
        if (!widgetWindow._surfaceReady || widgetWindow.width <= 0 || widgetWindow.height <= 0) {
            return;
        }
        var availW = widgetWindow.boundsW();
        var availH = widgetWindow.boundsH();
        if (widgetWindow.cardW > availW) widgetWindow.cardW = Math.max(384, availW);
        if (widgetWindow.cardH > availH) widgetWindow.cardH = Math.max(216, availH);
        widgetWindow.cardX = Math.max(0, Math.min(Math.max(0, availW - widgetWindow.cardW), widgetWindow.cardX));
        widgetWindow.cardY = Math.max(0, Math.min(Math.max(0, availH - widgetWindow.cardH), widgetWindow.cardY));
        widgetWindow.liveW = widgetWindow.cardW;
        widgetWindow.liveH = widgetWindow.cardH;
        widgetWindow.syncInputMask();
    }

    function persistGeometry() {
        Host.saveSetting("window/x", widgetWindow.cardX);
        Host.saveSetting("window/y", widgetWindow.cardY);
        Host.saveSetting("window/width", widgetWindow.cardW);
        Host.saveSetting("window/height", widgetWindow.cardH);
    }

    Component.onCompleted: {
        // Do not clamp here: LayerShellQt hasn't received the compositor's real
        // configure size yet (Qt reports 500x500). Clamp on the first resize event.
        widgetWindow._surfaceReady = true;
        Qt.callLater(syncInputMask);
    }

    onVisibleChanged: {
        if (visible) Qt.callLater(syncInputMask);
    }
    onWidthChanged: if (widgetWindow._surfaceReady && width > 0 && height > 0 && !dragging && !resizing) clampToDesktop()
    onHeightChanged: if (widgetWindow._surfaceReady && width > 0 && height > 0 && !dragging && !resizing) clampToDesktop()

    Timer {
        id: wheelPersistTimer
        interval: 300
        repeat: false
        onTriggered: {
            widgetWindow._wheelScaling = false;
            widgetWindow.cardW = widgetWindow.liveW;
            widgetWindow.cardH = widgetWindow.liveH;
            widgetWindow.clampToDesktop();
            widgetWindow.persistGeometry();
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
            widgetWindow.cardW = widgetWindow.defaultW;
            widgetWindow.cardH = widgetWindow.defaultH;
            widgetWindow.cardX = 80;
            widgetWindow.cardY = 80;
            widgetWindow.visible = true;
            widgetWindow.clampToDesktop();
            widgetWindow.persistGeometry();
        }
        function onResetWindowSizeRequested() {
            widgetWindow.cardW = widgetWindow.defaultW;
            widgetWindow.cardH = widgetWindow.defaultH;
            widgetWindow.clampToDesktop();
            widgetWindow.persistGeometry();
        }
        function onSnapAspect16by9Requested() {
            var availW = widgetWindow.boundsW();
            var availH = widgetWindow.boundsH();
            var targetW = Math.max(384, Math.min(availW, widgetWindow.cardW));
            var targetH = Math.round(targetW * 9.0 / 16.0);
            if (targetH > availH) {
                targetH = Math.max(216, availH);
                targetW = Math.max(384, Math.round(targetH * 16.0 / 9.0));
            }
            if (targetH < 216) {
                targetH = 216;
                targetW = Math.max(384, Math.round(targetH * 16.0 / 9.0));
            }
            widgetWindow.cardW = targetW;
            widgetWindow.cardH = targetH;
            widgetWindow.clampToDesktop();
            widgetWindow.persistGeometry();
        }
        function onOpenWeatherSettingsRequested() {
            if (villageWidget.isWindowed && villageWidget._activeWinHost) {
                villageWidget._activeWinHost.weatherPopupOpen = true;
            } else {
                widgetWindow.visible = true;
                villageWidget.cardViewportHost.weatherPopupOpen = true;
            }
        }
    }

    // Draggable / resizable card container positioned in fixed screen space
    Item {
        id: cardContainer
        x: widgetWindow.cardX
        y: widgetWindow.cardY
        width: widgetWindow.cardW
        height: widgetWindow.cardH

        readonly property real previewScaleX: (widgetWindow.resizing || widgetWindow._wheelScaling)
            ? (widgetWindow.liveW / Math.max(1, widgetWindow.cardW)) : 1.0
        readonly property real previewScaleY: (widgetWindow.resizing || widgetWindow._wheelScaling)
            ? (widgetWindow.liveH / Math.max(1, widgetWindow.cardH)) : 1.0

        HoverHandler { id: cardHover }

        // Ctrl+Wheel scales proportionally from the top-left corner, matching Ryoku widgets
        WheelHandler {
            enabled: !Host.lockedPosition && !villageWidget.isWindowed
            acceptedModifiers: Qt.ControlModifier
            onWheel: function(event) {
                var step = event.angleDelta.y > 0 ? 1.06 : 0.94;
                var maxW = Math.max(384, widgetWindow.boundsW() - widgetWindow.cardX);
                var maxH = Math.max(216, widgetWindow.boundsH() - widgetWindow.cardY);
                var baseW = widgetWindow._wheelScaling ? widgetWindow.liveW : widgetWindow.cardW;
                var baseH = widgetWindow._wheelScaling ? widgetWindow.liveH : widgetWindow.cardH;
                var nw = Math.round(Math.max(384, Math.min(maxW, baseW * step)));
                var nh = Math.round(Math.max(216, Math.min(maxH, baseH * (nw / Math.max(1, baseW)))));
                widgetWindow._wheelScaling = true;
                widgetWindow.liveW = nw;
                widgetWindow.liveH = nh;
                wheelPersistTimer.restart();
            }
        }

        // Body scales smoothly during resize preview; real geometry commits once on release
        Item {
            id: cardBody
            width: cardContainer.width
            height: cardContainer.height
            transform: Scale {
                xScale: cardContainer.previewScaleX
                yScale: cardContainer.previewScaleY
            }

            VillageWidget {
                id: villageWidget
                anchors.fill: parent
                style: "card"
                s: Math.max(0.75, Math.min(2.2, widgetWindow.cardW / 640.0))
                onIsWindowedChanged: Host.setExpandedOpen(isWindowed)
            }
        }

        // Subtle top drag pill — immediately drags the live widget (no overlay)
        Item {
            visible: !Host.lockedPosition && !villageWidget.isWindowed
            anchors.top: parent.top
            anchors.horizontalCenter: parent.horizontalCenter
            width: Math.min(parent.width * 0.40, 220)
            height: 16
            z: 500

            Rectangle {
                anchors.centerIn: parent
                width: dragArea.containsMouse || widgetWindow.dragging ? 64 : 44
                height: 4
                radius: 2
                color: widgetWindow.dragging
                    ? "#f5e2c0"
                    : (dragArea.containsMouse ? "#e0f0d8b0" : (cardHover.hovered ? "#88c8a878" : "#40c8a878"))
                Behavior on width { NumberAnimation { duration: 120 } }
                Behavior on color { ColorAnimation { duration: 120 } }
            }

            MouseArea {
                id: dragArea
                anchors.fill: parent
                hoverEnabled: true
                acceptedButtons: Qt.LeftButton
                cursorShape: widgetWindow.dragging ? Qt.ClosedHandCursor : Qt.OpenHandCursor
                property real grabSceneX: 0
                property real grabSceneY: 0
                property int startCardX: 0
                property int startCardY: 0

                onPressed: function(mouse) {
                    var pt = dragArea.mapToItem(null, mouse.x, mouse.y);
                    grabSceneX = pt.x;
                    grabSceneY = pt.y;
                    startCardX = widgetWindow.cardX;
                    startCardY = widgetWindow.cardY;
                    widgetWindow.dragging = true;
                    Host.clearInputMask();
                }
                onPositionChanged: function(mouse) {
                    if (!widgetWindow.dragging) return;
                    var pt = dragArea.mapToItem(null, mouse.x, mouse.y);
                    var maxX = Math.max(0, widgetWindow.boundsW() - widgetWindow.cardW);
                    var maxY = Math.max(0, widgetWindow.boundsH() - widgetWindow.cardH);
                    widgetWindow.cardX = Math.max(0, Math.min(maxX, Math.round(startCardX + (pt.x - grabSceneX))));
                    widgetWindow.cardY = Math.max(0, Math.min(maxY, Math.round(startCardY + (pt.y - grabSceneY))));
                }
                onReleased: {
                    if (!widgetWindow.dragging) return;
                    widgetWindow.dragging = false;
                    widgetWindow.syncInputMask();
                    widgetWindow.persistGeometry();
                }
                onCanceled: {
                    widgetWindow.dragging = false;
                    widgetWindow.cardX = startCardX;
                    widgetWindow.cardY = startCardY;
                    widgetWindow.syncInputMask();
                }
            }
        }

        // Bottom-right corner resize handle — immediately resizes live (matches Ryoku widgets)
        // Hold Shift to lock 16:9; double-click to snap height to 16:9.
        Item {
            id: resizeHandle
            visible: !Host.lockedPosition && !villageWidget.isWindowed
            width: 24
            height: 24
            x: cardContainer.width * cardContainer.previewScaleX - resizeHandle.width
            y: cardContainer.height * cardContainer.previewScaleY - resizeHandle.height
            z: 500
            opacity: (cardHover.hovered || resizeArea.containsMouse || widgetWindow.resizing) ? 1.0 : 0.30
            Behavior on opacity { NumberAnimation { duration: 120 } }

            Rectangle {
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                anchors.margins: 2
                width: 14
                height: 2.5
                radius: 1
                color: (resizeArea.containsMouse || widgetWindow.resizing) ? "#f0d4af7e" : "#c8b494"
            }
            Rectangle {
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                anchors.margins: 2
                width: 2.5
                height: 14
                radius: 1
                color: (resizeArea.containsMouse || widgetWindow.resizing) ? "#f0d4af7e" : "#c8b494"
            }

            MouseArea {
                id: resizeArea
                anchors.fill: parent
                hoverEnabled: true
                acceptedButtons: Qt.LeftButton
                cursorShape: Qt.SizeFDiagCursor
                property real startSceneX: 0
                property real startSceneY: 0
                property int startW: 640
                property int startH: 360

                onPressed: function(mouse) {
                    var pt = resizeArea.mapToItem(null, mouse.x, mouse.y);
                    startSceneX = pt.x;
                    startSceneY = pt.y;
                    startW = widgetWindow.cardW;
                    startH = widgetWindow.cardH;
                    widgetWindow.liveW = startW;
                    widgetWindow.liveH = startH;
                    widgetWindow.resizing = true;
                    Host.clearInputMask();
                }
                onPositionChanged: function(mouse) {
                    if (!widgetWindow.resizing) return;
                    var pt = resizeArea.mapToItem(null, mouse.x, mouse.y);
                    var maxW = Math.max(384, widgetWindow.boundsW() - widgetWindow.cardX);
                    var maxH = Math.max(216, widgetWindow.boundsH() - widgetWindow.cardY);
                    var nw = Math.max(384, Math.min(maxW, Math.round(startW + (pt.x - startSceneX))));
                    var nh = (mouse.modifiers & Qt.ShiftModifier)
                        ? Math.max(216, Math.min(maxH, Math.round(nw * 9.0 / 16.0)))
                        : Math.max(216, Math.min(maxH, Math.round(startH + (pt.y - startSceneY))));
                    widgetWindow.liveW = nw;
                    widgetWindow.liveH = nh;
                }
                onReleased: {
                    if (!widgetWindow.resizing) return;
                    widgetWindow.resizing = false;
                    widgetWindow.cardW = widgetWindow.liveW;
                    widgetWindow.cardH = widgetWindow.liveH;
                    widgetWindow.clampToDesktop();
                    widgetWindow.persistGeometry();
                }
                onCanceled: {
                    widgetWindow.resizing = false;
                    widgetWindow.liveW = widgetWindow.cardW;
                    widgetWindow.liveH = widgetWindow.cardH;
                    widgetWindow.syncInputMask();
                }
                onDoubleClicked: {
                    var maxH = Math.max(216, widgetWindow.boundsH() - widgetWindow.cardY);
                    widgetWindow.cardH = Math.max(216, Math.min(maxH, Math.round(widgetWindow.cardW * 9.0 / 16.0)));
                    widgetWindow.clampToDesktop();
                    widgetWindow.persistGeometry();
                }
            }
        }

        // Crisp live dimension badge shown while resizing or Ctrl+wheel scaling
        Rectangle {
            visible: widgetWindow.resizing || widgetWindow._wheelScaling
            x: cardContainer.width * cardContainer.previewScaleX - width - 28
            y: cardContainer.height * cardContainer.previewScaleY - height - 28
            width: dimText.implicitWidth + 16
            height: 22
            radius: 6
            z: 501
            color: Qt.rgba(0.06, 0.05, 0.04, 0.78)
            border.width: 1
            border.color: "#80d4af7e"

            Text {
                id: dimText
                anchors.centerIn: parent
                text: widgetWindow.liveW + " × " + widgetWindow.liveH
                color: "#f8ecd8"
                font.pixelSize: 11
                font.bold: true
            }
        }
    }
}
