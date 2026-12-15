import QtQuick
import QtQuick.Window
import org.kde.layershell as LayerShell
import "village"

Window {
    id: widgetWindow

    property int posX: Math.max(0, Math.round(Number(Host.loadSetting("window/x", 80))))
    property int posY: Math.max(0, Math.round(Number(Host.loadSetting("window/y", 80))))

    // Smooth placement overlay state (avoids Wayland async margin feedback oscillation & buffer thrashing!)
    property bool placingMode: false
    property string placingAction: "move" // "move" | "resize"
    property int previewX: posX
    property int previewY: posY
    property int previewW: width
    property int previewH: height

    readonly property int defaultW: Math.max(640, Math.min(1280, Math.round(Math.max(1920, Screen.desktopAvailableWidth) / 3.0)))
    readonly property int defaultH: Math.round(defaultW * 9.0 / 16.0)

    width: Math.max(384, Math.round(Number(Host.loadSetting("window/width", defaultW))))
    height: Math.max(216, Math.round(Number(Host.loadSetting("window/height", defaultH))))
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
    // Never use KeyboardInteractivityExclusive on the desktop card — it steals keyboard from
    // the fullscreen window and every other app on Wayland/Hyprland!
    LayerShell.Window.keyboardInteractivity: villageWidget.isWindowed
        ? LayerShell.Window.KeyboardInteractivityNone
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

    function beginPlacement(action) {
        widgetWindow.previewX = widgetWindow.posX;
        widgetWindow.previewY = widgetWindow.posY;
        widgetWindow.previewW = widgetWindow.width;
        widgetWindow.previewH = widgetWindow.height;
        widgetWindow.placingAction = action;
        widgetWindow.placingMode = true;
    }

    function commitPlacement() {
        widgetWindow.placingMode = false;
        widgetWindow.posX = widgetWindow.previewX;
        widgetWindow.posY = widgetWindow.previewY;
        widgetWindow.width = widgetWindow.previewW;
        widgetWindow.height = widgetWindow.previewH;
        Host.saveSetting("window/x", widgetWindow.posX);
        Host.saveSetting("window/y", widgetWindow.posY);
        Host.saveSetting("window/width", widgetWindow.width);
        Host.saveSetting("window/height", widgetWindow.height);
    }

    Component.onCompleted: clampToDesktop()

    Connections {
        target: Host
        function onToggleVisibleRequested() {
            widgetWindow.visible = !widgetWindow.visible;
        }
        function onToggleExpandedRequested() {
            villageWidget.isWindowed = !villageWidget.isWindowed;
        }
        function onResetWindowPositionRequested() {
            widgetWindow.width = widgetWindow.defaultW;
            widgetWindow.height = widgetWindow.defaultH;
            widgetWindow.posX = 80;
            widgetWindow.posY = 80;
            widgetWindow.visible = true;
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

    VillageWidget {
        id: villageWidget
        anchors.fill: parent
        style: "card"
        s: Math.max(0.75, Math.min(2.2, widgetWindow.width / 640.0))
        onIsWindowedChanged: Host.setExpandedOpen(isWindowed)
    }

    // Subtle top drag handle — clicks into zero-jitter 60fps Placement Overlay
    Item {
        visible: !Host.lockedPosition && !villageWidget.isWindowed && !widgetWindow.placingMode
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.min(parent.width * 0.36, 180)
        height: 14
        z: 500

        Rectangle {
            anchors.centerIn: parent
            width: 44
            height: 4
            radius: 2
            color: dragArea.containsMouse ? "#d0f0d8b0" : "#55c8a878"
            Behavior on color { ColorAnimation { duration: 140 } }
        }

        MouseArea {
            id: dragArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.SizeAllCursor
            onPressed: widgetWindow.beginPlacement("move")
        }
    }

    // Subtle bottom-right resize grip — clicks into zero-jitter 60fps Placement Overlay
    Item {
        visible: !Host.lockedPosition && !villageWidget.isWindowed && !widgetWindow.placingMode
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        width: 18
        height: 18
        z: 500

        Canvas {
            anchors.fill: parent
            opacity: resizeArea.containsMouse ? 0.95 : 0.35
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
            onPressed: widgetWindow.beginPlacement("resize")
        }
    }

    // ── Zero-Jitter 60 FPS Full-Monitor Placement & Resize Overlay ──────────
    // Fixed screen-space coordinates eliminate Wayland layer-shell margin feedback loops
    // and EGL swapchain reallocation stutter during drag/resize.
    Window {
        id: placementOverlayWin
        visible: widgetWindow.placingMode
        color: "#22080a0c"
        flags: Qt.FramelessWindowHint

        LayerShell.Window.scope: "widgetwick-placement"
        LayerShell.Window.layer: LayerShell.Window.LayerOverlay
        LayerShell.Window.anchors: LayerShell.Window.AnchorTop | LayerShell.Window.AnchorBottom
                                 | LayerShell.Window.AnchorLeft | LayerShell.Window.AnchorRight
        LayerShell.Window.exclusionZone: 0
        LayerShell.Window.keyboardInteractivity: LayerShell.Window.KeyboardInteractivityExclusive

        Shortcut {
            sequence: "Escape"
            enabled: widgetWindow.placingMode
            onActivated: widgetWindow.placingMode = false
        }
        Shortcut {
            sequence: "Return"
            enabled: widgetWindow.placingMode
            onActivated: widgetWindow.commitPlacement()
        }
        Shortcut {
            sequence: "Left"
            enabled: widgetWindow.placingMode
            onActivated: widgetWindow.previewX = Math.max(0, widgetWindow.previewX - 4)
        }
        Shortcut {
            sequence: "Right"
            enabled: widgetWindow.placingMode
            onActivated: widgetWindow.previewX = Math.min(Math.max(0, placementOverlayWin.width - widgetWindow.previewW), widgetWindow.previewX + 4)
        }
        Shortcut {
            sequence: "Up"
            enabled: widgetWindow.placingMode
            onActivated: widgetWindow.previewY = Math.max(0, widgetWindow.previewY - 4)
        }
        Shortcut {
            sequence: "Down"
            enabled: widgetWindow.placingMode
            onActivated: widgetWindow.previewY = Math.min(Math.max(0, placementOverlayWin.height - widgetWindow.previewH), widgetWindow.previewY + 4)
        }

        // Click outside to commit placement
        MouseArea {
            anchors.fill: parent
            onClicked: widgetWindow.commitPlacement()
        }

        // Crisp 60fps draggable/resizable golden preview frame
        Rectangle {
            id: ghostFrame
            x: widgetWindow.previewX
            y: widgetWindow.previewY
            width: widgetWindow.previewW
            height: widgetWindow.previewH
            radius: 14
            color: "#381c140e"
            border.width: 2
            border.color: "#f0d4af7e"

            // Drag whole frame smoothly in fixed screen coordinates!
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.SizeAllCursor
                property real grabOffX: 0
                property real grabOffY: 0
                onPressed: function(mouse) {
                    grabOffX = mouse.x;
                    grabOffY = mouse.y;
                }
                onPositionChanged: function(mouse) {
                    if (!pressed) return;
                    var nx = Math.round(ghostFrame.x + mouse.x - grabOffX);
                    var ny = Math.round(ghostFrame.y + mouse.y - grabOffY);
                    var maxX = Math.max(0, placementOverlayWin.width - ghostFrame.width);
                    var maxY = Math.max(0, placementOverlayWin.height - ghostFrame.height);
                    widgetWindow.previewX = Math.max(0, Math.min(maxX, nx));
                    widgetWindow.previewY = Math.max(0, Math.min(maxY, ny));
                }
            }

            // Center instructions + Apply / Cancel buttons
            Column {
                anchors.centerIn: parent
                spacing: 8

                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: widgetWindow.previewW + " × " + widgetWindow.previewH + "  ·  (" + widgetWindow.previewX + ", " + widgetWindow.previewY + ")"
                    color: "#fff4e0"
                    font.pixelSize: 14
                    font.bold: true
                }

                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Drag box to move · Drag corner to resize"
                    color: "#d8c4a6"
                    font.pixelSize: 11
                }

                Row {
                    anchors.horizontalCenter: parent.horizontalCenter
                    spacing: 8

                    Rectangle {
                        width: 78; height: 28; radius: 7
                        color: doneHov.containsMouse ? "#c0387c4c" : "#a0285a38"
                        border.width: 1; border.color: "#c888e8a2"
                        Text { anchors.centerIn: parent; text: "✓ Place"; color: "#f6fff8"; font.pixelSize: 11; font.bold: true }
                        MouseArea {
                            id: doneHov; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                            onClicked: widgetWindow.commitPlacement()
                        }
                    }

                    Rectangle {
                        width: 54; height: 28; radius: 7
                        color: ratioHov.containsMouse ? "#905a4630" : "#7036281c"
                        border.width: 1; border.color: "#90d4af7e"
                        Text { anchors.centerIn: parent; text: "16:9"; color: "#f8ecd8"; font.pixelSize: 11; font.bold: true }
                        MouseArea {
                            id: ratioHov; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                var maxH = Math.max(216, placementOverlayWin.height - widgetWindow.previewY);
                                widgetWindow.previewH = Math.max(216, Math.min(maxH, Math.round(widgetWindow.previewW * 9.0 / 16.0)));
                            }
                        }
                    }

                    Rectangle {
                        width: 72; height: 28; radius: 7
                        color: cancelHov.containsMouse ? "#90542824" : "#70381e1a"
                        border.width: 1; border.color: "#90c88878"
                        Text { anchors.centerIn: parent; text: "Cancel"; color: "#f2e2d8"; font.pixelSize: 11 }
                        MouseArea {
                            id: cancelHov; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                            onClicked: widgetWindow.placingMode = false
                        }
                    }
                }
            }

            // Smooth corner resize handle (holds 16:9 smoothly with Shift, or free-resizes)
            Rectangle {
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                anchors.margins: 4
                width: 24
                height: 24
                radius: 6
                color: ghostResizeArea.containsMouse ? "#c8d4af7e" : "#80d4af7e"

                Text {
                    anchors.centerIn: parent
                    text: "⤡"
                    color: "#1a120c"
                    font.pixelSize: 13
                    font.bold: true
                }

                MouseArea {
                    id: ghostResizeArea
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.SizeFDiagCursor
                    property real startGlobalX: 0
                    property real startGlobalY: 0
                    property int startW: 640
                    property int startH: 360
                    onPressed: function(mouse) {
                        var pt = mapToItem(null, mouse.x, mouse.y);
                        startGlobalX = pt.x;
                        startGlobalY = pt.y;
                        startW = widgetWindow.previewW;
                        startH = widgetWindow.previewH;
                    }
                    onPositionChanged: function(mouse) {
                        if (!pressed) return;
                        var pt = mapToItem(null, mouse.x, mouse.y);
                        var maxW = Math.max(384, placementOverlayWin.width - widgetWindow.previewX);
                        var maxH = Math.max(216, placementOverlayWin.height - widgetWindow.previewY);
                        var nw = Math.max(384, Math.min(maxW, Math.round(startW + (pt.x - startGlobalX))));
                        var nh = (mouse.modifiers & Qt.ShiftModifier)
                            ? Math.max(216, Math.min(maxH, Math.round(nw * 9.0 / 16.0)))
                            : Math.max(216, Math.min(maxH, Math.round(startH + (pt.y - startGlobalY))));
                        widgetWindow.previewW = nw;
                        widgetWindow.previewH = nh;
                    }
                }
            }
        }
    }
}
