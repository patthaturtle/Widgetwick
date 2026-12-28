import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    property string speakerName: ""
    property string speakerRole: ""
    property string bubbleText: ""
    property string actionLabel: ""
    property var actionCallback: null
    property real targetX: 0
    property real targetY: 0
    property bool active: false
    property bool activeIsEmergency: false
    property bool bubblesEnabled: true
    property int emoteFrame: 3

    // Screen-space projection & user customization
    property real worldOriginX: 0
    property real worldOriginY: 0
    property real worldScale: 1.0
    property real viewportWidth: parent ? parent.width : 640
    property real viewportHeight: parent ? parent.height : 360
    property bool instantTrack: false
    property real bubbleScale: 1.0
    property real bubbleTransparency: 0.10

    readonly property real effScale: Math.max(0.65, Math.min(3.6, bubbleScale))
    readonly property real bgAlpha: Math.max(0.14, Math.min(1.0, 1.0 - bubbleTransparency))
    readonly property real borderAlpha: Math.max(0.28, Math.min(1.0, 1.0 - bubbleTransparency * 0.65))
    readonly property real innerBorderAlpha: Math.max(0.12, Math.min(1.0, (1.0 - bubbleTransparency) * 0.75))
    readonly property real contentAlpha: Math.max(0.45, Math.min(1.0, 1.0 - bubbleTransparency * 0.42))

    readonly property real screenTargetX: worldOriginX + targetX * worldScale
    readonly property real screenTargetY: worldOriginY + targetY * worldScale
    readonly property int pad: Math.max(5, Math.round(8 * effScale))
    readonly property int maxCardW: Math.round(Math.min(Math.max(180, viewportWidth - 24), 296 * effScale))
    readonly property int minCardW: Math.round(Math.min(maxCardW, 148 * effScale))

    onBgAlphaChanged: tail.requestPaint()
    onBorderAlphaChanged: tail.requestPaint()
    onEffScaleChanged: tail.requestPaint()

    // Pick crisp 16x16 OGA emote row based on dialogue tone: 0=heart, 1=dots, 2=!, 3=?
    property int emoteRow: {
        var t = root.bubbleText || "";
        if (t.indexOf("?") >= 0) return 3;
        if (t.indexOf("!") >= 0) return 2;
        if (/♥|❤|🌸|🎶|🎵|✨|warm|cozy|happy|thank|love|welcome|friend|bloss/i.test(t)) return 0;
        return 1;
    }

    Timer {
        interval: 220
        running: root.active && root.bubblesEnabled
        repeat: true
        onTriggered: root.emoteFrame = 3 + ((root.emoteFrame - 3 + 1) % 4)
    }

    onBubblesEnabledChanged: {
        if (!bubblesEnabled) hide();
    }

    visible: opacity > 0
    opacity: (active && bubblesEnabled) ? 1 : 0
    Behavior on opacity { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }

    // Position centered above target point in crisp screen coordinates, always clamped inside viewport
    x: Math.max(10, Math.min(Math.max(10, viewportWidth - width - 10), screenTargetX - width * 0.5))
    y: Math.max(8, Math.min(Math.max(8, viewportHeight - height - 14), screenTargetY - height - Math.max(12, Math.round(14 * worldScale + 6 * effScale))))
    Behavior on x { enabled: !root.instantTrack; NumberAnimation { duration: 240; easing.type: Easing.OutCubic } }
    Behavior on y { enabled: !root.instantTrack; NumberAnimation { duration: 240; easing.type: Easing.OutCubic } }
    z: 9999

    width: Math.min(maxCardW, Math.max(minCardW, Math.max(headerRow.implicitWidth, textItem.implicitWidth, actionBtnText.implicitWidth + Math.round(18 * effScale)) + pad * 2 + 8))
    height: contentColumn.implicitHeight + pad * 2

    // Speech bubble card
    Rectangle {
        id: card
        anchors.fill: parent
        radius: Math.max(4, Math.round(6 * root.effScale))
        color: Qt.rgba(30 / 255, 21 / 255, 16 / 255, root.bgAlpha)
        border.width: 1
        border.color: Qt.rgba(132 / 255, 94 / 255, 60 / 255, root.borderAlpha)

        // Inner subtle parchment glow
        Rectangle {
            anchors.fill: parent
            anchors.margins: 1
            radius: Math.max(3, card.radius - 1)
            color: "transparent"
            border.width: 1
            border.color: Qt.rgba(58 / 255, 40 / 255, 28 / 255, root.innerBorderAlpha)
        }

        // Pointer triangle dynamically pointing toward speaker
        Canvas {
            id: tail
            width: Math.max(10, Math.round(12 * root.effScale))
            height: Math.max(5, Math.round(6 * root.effScale))
            anchors.top: parent.bottom
            anchors.topMargin: -1
            x: Math.max(10, Math.min(card.width - width - 10, (root.screenTargetX - root.x) - width * 0.5))
            onPaint: {
                var ctx = getContext("2d");
                ctx.reset();
                ctx.fillStyle = "rgba(30, 21, 16, " + root.bgAlpha.toFixed(3) + ")";
                ctx.strokeStyle = "rgba(132, 94, 60, " + root.borderAlpha.toFixed(3) + ")";
                ctx.lineWidth = 1;
                ctx.beginPath();
                ctx.moveTo(0, 0);
                ctx.lineTo(width * 0.5, height);
                ctx.lineTo(width, 0);
                ctx.closePath();
                ctx.fill();
                ctx.beginPath();
                ctx.moveTo(0, 0);
                ctx.lineTo(width * 0.5, height);
                ctx.lineTo(width, 0);
                ctx.stroke();
            }
        }

        Column {
            id: contentColumn
            anchors.fill: parent
            anchors.margins: root.pad
            spacing: Math.max(2, Math.round(3 * root.effScale))
            opacity: root.contentAlpha

            // Speaker Header
            Row {
                id: headerRow
                spacing: Math.max(3, Math.round(4 * root.effScale))
                visible: root.speakerName.length > 0

                // Crisp 16x16 CC0 OGA animated pixel emote badge
                Item {
                    readonly property real iconS: Math.max(0.75, Math.min(3.2, root.effScale))
                    width: Math.round(14 * iconS)
                    height: Math.round(14 * iconS)
                    clip: true
                    anchors.verticalCenter: parent.verticalCenter

                    Image {
                        source: Config.addonUrl("OGA_Emotes/emote_bubbles_16x16.png")
                        smooth: false
                        fillMode: Image.Pad
                        scale: parent.iconS
                        transformOrigin: Item.TopLeft
                        x: (-root.emoteFrame * 16 - 1) * parent.iconS
                        y: (-root.emoteRow * 16 - 1) * parent.iconS
                    }
                }

                Text {
                    text: root.speakerName
                    color: "#f6d89e"
                    font.family: Theme.font
                    font.pixelSize: Math.max(8, Math.round(11 * root.effScale))
                    font.bold: true
                    anchors.verticalCenter: parent.verticalCenter
                }

                Text {
                    text: root.speakerRole.length > 0 ? "· " + root.speakerRole : ""
                    color: "#a48a72"
                    font.family: Theme.font
                    font.pixelSize: Math.max(7, Math.round(10 * root.effScale))
                    anchors.verticalCenter: parent.verticalCenter
                }
            }

            // Dialogue text
            Text {
                id: textItem
                width: card.width - root.pad * 2
                text: root.bubbleText
                color: "#fffaee"
                font.family: Theme.font
                font.pixelSize: Math.max(8, Math.round(11 * root.effScale))
                wrapMode: Text.WordWrap
                lineHeight: 1.15
            }

            // Optional interactive action pill (e.g. "Ride along to Imladris Glade →")
            Rectangle {
                id: actionPill
                visible: root.actionLabel.length > 0
                width: actionBtnText.implicitWidth + Math.round(14 * root.effScale)
                height: Math.max(16, Math.round(20 * root.effScale))
                radius: height * 0.5
                color: actionHover.containsMouse ? "#4d3822" : "#352618"
                border.width: 1
                border.color: actionHover.containsMouse ? "#f6d89e" : "#b88d52"
                Behavior on color { ColorAnimation { duration: 130 } }
                Behavior on border.color { ColorAnimation { duration: 130 } }

                Text {
                    id: actionBtnText
                    anchors.centerIn: parent
                    text: root.actionLabel
                    color: "#fff4d6"
                    font.family: Theme.font
                    font.pixelSize: Math.max(8, Math.round(10 * root.effScale))
                    font.bold: true
                }

                MouseArea {
                    id: actionHover
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: function(mouse) {
                        mouse.accepted = true;
                        var cb = root.actionCallback;
                        root.hide();
                        if (typeof cb === "function") cb();
                    }
                }
            }
        }
    }

    // Dynamic reading duration: short text remains comfortable (~5.5s), while longer bubbles gain 1.5 - 3.5 extra seconds
    function calculateReadingDuration(text) {
        var len = text ? text.length : 0;
        // Base perception window: 4800ms
        // Reading pace: +40ms per character
        // e.g. 20 chars -> ~5600ms; 65 chars -> ~7400ms (+1.5s); 100 chars -> ~8800ms (+2.5s); 130 chars -> ~10000ms (+3.5s)
        var ms = 4800 + (len * 40);
        return Math.max(5500, Math.min(10500, ms));
    }

    Timer {
        id: dismissTimer
        interval: 6500
        running: root.active
        onTriggered: {
            root.active = false;
            root.activeIsEmergency = false;
        }
    }

    MouseArea {
        anchors.fill: parent
        z: -1
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            root.active = false;
            root.activeIsEmergency = false;
        }
    }

    function show(name, role, text, tx, ty, durationMs) {
        if (!root.bubblesEnabled) return;
        if (root.active && root.activeIsEmergency) return;
        root.speakerName = name;
        root.speakerRole = role;
        root.bubbleText = text;
        root.actionLabel = "";
        root.actionCallback = null;
        root.targetX = tx;
        root.targetY = ty;
        root.activeIsEmergency = false;
        root.active = true;

        var d = (durationMs !== undefined && durationMs > 0) ? durationMs : calculateReadingDuration(text);
        dismissTimer.interval = d;
        dismissTimer.restart();
    }

    function showEmergency(name, role, text, tx, ty, durationMs) {
        if (!root.bubblesEnabled) return;
        root.speakerName = name;
        root.speakerRole = role;
        root.bubbleText = text;
        root.actionLabel = "";
        root.actionCallback = null;
        root.targetX = tx;
        root.targetY = ty;
        root.activeIsEmergency = true;
        root.active = true;

        var d = (durationMs !== undefined && durationMs > 0) ? durationMs : Math.min(4800, Math.max(3000, calculateReadingDuration(text) - 1000));
        dismissTimer.interval = d;
        dismissTimer.restart();
    }

    function showWithAction(name, role, text, tx, ty, btnLabel, callback, durationMs) {
        if (!root.bubblesEnabled) return;
        if (root.active && root.activeIsEmergency) return;
        root.speakerName = name;
        root.speakerRole = role;
        root.bubbleText = text;
        root.actionLabel = btnLabel || "";
        root.actionCallback = callback || null;
        root.targetX = tx;
        root.targetY = ty;
        root.activeIsEmergency = false;
        root.active = true;

        var d = (durationMs !== undefined && durationMs > 0) ? durationMs : Math.max(8500, calculateReadingDuration(text) + 2000);
        dismissTimer.interval = d;
        dismissTimer.restart();
    }

    function hide() {
        dismissTimer.stop();
        root.active = false;
        root.activeIsEmergency = false;
        root.actionLabel = "";
        root.actionCallback = null;
    }
}
