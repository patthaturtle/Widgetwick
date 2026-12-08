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
    property bool bubblesEnabled: true
    property int emoteFrame: 3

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
    Behavior on opacity { NumberAnimation { duration: 250; easing.type: Easing.OutCubic } }

    // Position centered above target point
    x: Math.max(10, Math.min(parent.width - width - 10, targetX - width / 2))
    y: Math.max(8, targetY - height - 16)
    Behavior on x { NumberAnimation { duration: 320; easing.type: Easing.OutCubic } }
    Behavior on y { NumberAnimation { duration: 320; easing.type: Easing.OutCubic } }
    z: 9999

    width: Math.min(276, Math.max(150, Math.max(textItem.implicitWidth, actionBtnText.implicitWidth + 16) + 24))
    height: contentColumn.implicitHeight + 16

    // Speech bubble card
    Rectangle {
        id: card
        anchors.fill: parent
        radius: 6
        color: "#1e1510"
        border.width: 1
        border.color: "#845e3c"

        // Inner subtle parchment glow
        Rectangle {
            anchors.fill: parent
            anchors.margins: 1
            radius: 5
            color: "transparent"
            border.width: 1
            border.color: "#3a281c"
        }

        // Pointer triangle pointing to character
        Canvas {
            id: tail
            width: 12
            height: 6
            anchors.top: parent.bottom
            anchors.horizontalCenter: parent.horizontalCenter
            onPaint: {
                var ctx = getContext("2d");
                ctx.reset();
                ctx.fillStyle = "#1e1510";
                ctx.strokeStyle = "#845e3c";
                ctx.lineWidth = 1;
                ctx.beginPath();
                ctx.moveTo(0, 0);
                ctx.lineTo(6, 6);
                ctx.lineTo(12, 0);
                ctx.closePath();
                ctx.fill();
                ctx.stroke();
            }
        }

        Column {
            id: contentColumn
            anchors.fill: parent
            anchors.margins: 8
            spacing: 3

            // Speaker Header
            Row {
                spacing: 4
                visible: root.speakerName.length > 0

                // Crisp 16x16 CC0 OGA animated pixel emote badge
                Item {
                    width: 14
                    height: 14
                    clip: true
                    anchors.verticalCenter: parent.verticalCenter

                    Image {
                        source: Config.addonUrl("OGA_Emotes/emote_bubbles_16x16.png")
                        smooth: false
                        fillMode: Image.Pad
                        x: -root.emoteFrame * 16 - 1
                        y: -root.emoteRow * 16 - 1
                    }
                }

                Text {
                    text: root.speakerName
                    color: "#f6d89e"
                    font.family: Theme.font
                    font.pixelSize: 11
                    font.bold: true
                }

                Text {
                    text: root.speakerRole.length > 0 ? "· " + root.speakerRole : ""
                    color: "#a48a72"
                    font.family: Theme.font
                    font.pixelSize: 10
                }
            }

            // Dialogue text
            Text {
                id: textItem
                width: card.width - 16
                text: root.bubbleText
                color: "#fffaee"
                font.family: Theme.font
                font.pixelSize: 11
                wrapMode: Text.WordWrap
                lineHeight: 1.15
            }

            // Optional interactive action pill (e.g. "Ride along to Imladris Glade →")
            Rectangle {
                id: actionPill
                visible: root.actionLabel.length > 0
                width: actionBtnText.implicitWidth + 14
                height: 20
                radius: 10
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
                    font.pixelSize: 10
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
        onTriggered: root.active = false
    }

    MouseArea {
        anchors.fill: parent
        z: -1
        cursorShape: Qt.PointingHandCursor
        onClicked: root.active = false
    }

    function show(name, role, text, tx, ty, durationMs) {
        if (!root.bubblesEnabled) return;
        root.speakerName = name;
        root.speakerRole = role;
        root.bubbleText = text;
        root.actionLabel = "";
        root.actionCallback = null;
        root.targetX = tx;
        root.targetY = ty;
        root.active = true;

        var d = (durationMs !== undefined && durationMs > 0) ? durationMs : calculateReadingDuration(text);
        dismissTimer.interval = d;
        dismissTimer.restart();
    }

    function showWithAction(name, role, text, tx, ty, btnLabel, callback, durationMs) {
        if (!root.bubblesEnabled) return;
        root.speakerName = name;
        root.speakerRole = role;
        root.bubbleText = text;
        root.actionLabel = btnLabel || "";
        root.actionCallback = callback || null;
        root.targetX = tx;
        root.targetY = ty;
        root.active = true;

        var d = (durationMs !== undefined && durationMs > 0) ? durationMs : Math.max(8500, calculateReadingDuration(text) + 2000);
        dismissTimer.interval = d;
        dismissTimer.restart();
    }

    function hide() {
        dismissTimer.stop();
        root.active = false;
        root.actionLabel = "";
        root.actionCallback = null;
    }
}
