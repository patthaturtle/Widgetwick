import QtQuick
import QtQuick.Window
import "village"

Window {
    id: widgetWindow

    readonly property int defaultW: Math.max(640, Math.min(1280, Math.round(Math.max(1920, Screen.desktopAvailableWidth) / 3.0)))
    readonly property int defaultH: Math.round(defaultW * 9.0 / 16.0)

    width: Math.max(384, Math.round(Number(Host.loadSetting("window/width", defaultW))))
    height: Math.max(216, Math.round(Number(Host.loadSetting("window/height", defaultH))))
    minimumWidth: 384
    minimumHeight: 216
    x: Number(Host.loadSetting("window/x", 80))
    y: Number(Host.loadSetting("window/y", 80))

    visible: true
    color: "transparent"
    title: "Widgetwick"
    // On Windows, keep flags static so Qt does not clobber WS_EX_TOOLWINDOW when pinning toggles
    flags: Host.isWindows
        ? (Qt.FramelessWindowHint | Qt.Window)
        : (Qt.FramelessWindowHint | Qt.Window | (Host.pinnedToDesktop ? Qt.WindowStaysOnBottomHint : 0))

    function clampToDesktop() {
        // Wait until Screen metrics are populated before clamping saved geometry;
        // otherwise startup clamps width/height down to 480x320 and persists it.
        if (Screen.desktopAvailableWidth <= 0 || Screen.desktopAvailableHeight <= 0) {
            return;
        }
        var availW = Math.max(480, Screen.desktopAvailableWidth);
        var availH = Math.max(320, Screen.desktopAvailableHeight);
        if (widgetWindow.width > availW) widgetWindow.width = availW;
        if (widgetWindow.height > availH) widgetWindow.height = availH;

        var minX = Screen.virtualX;
        var minY = Screen.virtualY;
        var maxX = Screen.virtualX + Math.max(availW, Screen.width) - 80;
        var maxY = Screen.virtualY + Math.max(availH, Screen.height) - 80;
        if (widgetWindow.x + widgetWindow.width < minX + 40 || widgetWindow.x > maxX) {
            widgetWindow.x = minX + 80;
        }
        if (widgetWindow.y + widgetWindow.height < minY + 40 || widgetWindow.y > maxY) {
            widgetWindow.y = minY + 80;
        }
    }

    Component.onCompleted: {
        clampToDesktop();
        Host.applyDesktopPinning();
    }

    onXChanged: saveGeomTimer.restart()
    onYChanged: saveGeomTimer.restart()
    onWidthChanged: saveGeomTimer.restart()
    onHeightChanged: saveGeomTimer.restart()

    Timer {
        id: saveGeomTimer
        interval: 400
        repeat: false
        onTriggered: {
            Host.saveSetting("window/x", widgetWindow.x);
            Host.saveSetting("window/y", widgetWindow.y);
            Host.saveSetting("window/width", widgetWindow.width);
            Host.saveSetting("window/height", widgetWindow.height);
        }
    }

    Connections {
        target: Host
        function onToggleVisibleRequested() {
            if (widgetWindow.visible) {
                widgetWindow.hide();
            } else {
                widgetWindow.show();
                Host.applyDesktopPinning();
            }
        }
        function onToggleExpandedRequested() {
            villageWidget.isWindowed = !villageWidget.isWindowed;
        }
        function onResetWindowPositionRequested() {
            widgetWindow.width = widgetWindow.defaultW;
            widgetWindow.height = widgetWindow.defaultH;
            widgetWindow.x = Screen.virtualX + 80;
            widgetWindow.y = Screen.virtualY + 80;
            widgetWindow.show();
            Host.applyDesktopPinning();
        }
        function onResetWindowSizeRequested() {
            widgetWindow.width = widgetWindow.defaultW;
            widgetWindow.height = widgetWindow.defaultH;
            widgetWindow.clampToDesktop();
            Host.saveSetting("window/width", widgetWindow.width);
            Host.saveSetting("window/height", widgetWindow.height);
        }
        function onSnapAspect16by9Requested() {
            var availW = Math.max(480, Screen.desktopAvailableWidth);
            var availH = Math.max(320, Screen.desktopAvailableHeight);
            var targetW = Math.max(384, Math.min(availW, widgetWindow.width));
            var targetH = Math.round(targetW * 9.0 / 16.0);
            if (targetH > availH) {
                targetH = Math.max(216, availH);
                targetW = Math.max(384, Math.round(targetH * 16.0 / 9.0));
            }
            if (targetH < 216) {
                targetH = 216;
                targetW = Math.max(384, Math.round(targetH * 16.0 / 9.0));
            }
            widgetWindow.width = targetW;
            widgetWindow.height = targetH;
            widgetWindow.clampToDesktop();
            Host.saveSetting("window/width", widgetWindow.width);
            Host.saveSetting("window/height", widgetWindow.height);
        }
        function onOpenWeatherSettingsRequested() {
            if (villageWidget.isWindowed && villageWidget._activeWinHost) {
                villageWidget._activeWinHost.weatherPopupOpen = true;
            } else {
                widgetWindow.show();
                villageWidget.cardViewportHost.weatherPopupOpen = true;
            }
        }
    }

    VillageWidget {
        id: villageWidget
        anchors.fill: parent
        style: "card"
        s: Math.max(0.75, Math.min(2.2, widgetWindow.width / 640.0))
        onIsWindowedChanged: Host.setExpandedOpen(isWindowed)
    }

    // Subtle top drag strip (move widget on desktop when unlocked)
    Item {
        visible: !Host.lockedPosition && !villageWidget.isWindowed
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.min(parent.width * 0.36, 180)
        height: 12
        z: 500

        Rectangle {
            anchors.centerIn: parent
            width: 38
            height: 3
            radius: 2
            color: dragArea.containsMouse ? "#90f0d8b0" : "#35c8a878"
            Behavior on color { ColorAnimation { duration: 140 } }
        }

        MouseArea {
            id: dragArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.SizeAllCursor
            onPressed: widgetWindow.startSystemMove()
        }
    }

    // Subtle bottom-right resize grip (resize widget when unlocked)
    Item {
        visible: !Host.lockedPosition && !villageWidget.isWindowed
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        width: 16
        height: 16
        z: 500

        Canvas {
            anchors.fill: parent
            opacity: resizeArea.containsMouse ? 0.85 : 0.25
            Behavior on opacity { NumberAnimation { duration: 140 } }
            onPaint: {
                var ctx = getContext("2d");
                ctx.reset();
                ctx.strokeStyle = "#d4af7e";
                ctx.lineWidth = 1.5;
                ctx.beginPath();
                ctx.moveTo(6, 14); ctx.lineTo(14, 6);
                ctx.moveTo(10, 14); ctx.lineTo(14, 10);
                ctx.stroke();
            }
        }

        MouseArea {
            id: resizeArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.SizeFDiagCursor
            onPressed: widgetWindow.startSystemResize(Qt.RightEdge | Qt.BottomEdge)
        }
    }
}
