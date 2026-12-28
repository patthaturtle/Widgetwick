import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    signal ramClicked(string name, real sx, real sy)
    property string ramName: "Bramble"
    property real currentX: 1320
    property real currentY: 174
    property real minX: 1266
    property real maxX: 1412
    property real minY: 162
    property real maxY: 192
    property int ramIndex: 0
    property bool simRunning: true
    property int currentHour: (new Date()).getHours()
    property bool isRaining: false
    property real shelterX: 1298
    property real shelterY: 150
    property var sleepEntryPath: []
    property var wakeExitPath: []
    property var _waypointQueue: []

    property int facingDirection: 0 // 0: down, 1: left, 2: right, 3: up
    property int currentFrame: 1
    property int animStep: 0
    property bool isMoving: false
    property real targetX: currentX
    property real targetY: currentY

    readonly property bool isResting: (currentHour >= 23 || currentHour < 5)
    readonly property bool shouldShelter: isRaining || currentHour >= 19 || currentHour < 6

    function _navigateQueue(pts) {
        if (!pts || pts.length === 0) return;
        root._waypointQueue = pts.slice();
        var first = root._waypointQueue.shift();
        root.targetX = first.x;
        root.targetY = first.y;
        root.isMoving = true;
    }

    onShouldShelterChanged: {
        if (root.shouldShelter) {
            var enterPts = (root.sleepEntryPath && root.sleepEntryPath.length > 0)
                ? root.sleepEntryPath.concat([{ x: root.shelterX, y: root.shelterY }])
                : [{ x: root.shelterX, y: root.shelterY }];
            root._navigateQueue(enterPts);
        } else {
            var gx = root.minX + Math.random() * (root.maxX - root.minX);
            var gy = root.minY + Math.random() * (root.maxY - root.minY);
            var exitPts = (root.wakeExitPath && root.wakeExitPath.length > 0)
                ? root.wakeExitPath.concat([{ x: gx, y: gy }])
                : [{ x: gx, y: gy }];
            root._navigateQueue(exitPts);
        }
    }

    x: Math.round(currentX - 16)
    y: Math.round(currentY - 30)
    width: 32
    height: 32
    z: Math.round(currentY)

    Component.onCompleted: {
        if (root.shouldShelter) {
            root.currentX = root.shelterX;
            root.currentY = root.shelterY;
            root.targetX = root.shelterX;
            root.targetY = root.shelterY;
        }
        wanderTimer.interval = 2000 + (ramIndex * 900) % 3500;
        wanderTimer.start();
    }

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 2
        width: 14
        height: 4
        radius: 2
        color: "#2c000000"
    }

    Item {
        anchors.fill: parent
        clip: true
        Image {
            source: Config.assetUrl("craftpix_highland_ram.png")
            smooth: false
            fillMode: Image.Pad
            x: -(root.isMoving ? (root.currentFrame % 6) : (root.currentFrame % 4)) * 32
            y: -(root.facingDirection + (root.isMoving ? 0 : 4)) * 32
        }
    }

    Timer {
        interval: 50
        running: root.simRunning && root.isMoving
        repeat: true
        onTriggered: {
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            var step = 14.0 * 0.05;
            if (Math.abs(dx) > Math.abs(dy)) {
                root.facingDirection = dx < 0 ? 1 : 2;
            } else {
                root.facingDirection = dy < 0 ? 3 : 0;
            }
            if (dist <= step) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                if (root._waypointQueue && root._waypointQueue.length > 0) {
                    var nxt = root._waypointQueue.shift();
                    root.targetX = nxt.x;
                    root.targetY = nxt.y;
                    root.isMoving = true;
                } else {
                    root.isMoving = false;
                    root.currentFrame = 1;
                }
            } else {
                root.currentX += (dx / dist) * step;
                root.currentY += (dy / dist) * step;
            }
        }
    }

    Timer {
        interval: 145
        running: root.simRunning && root.isMoving
        repeat: true
        onTriggered: {
            root.currentFrame = (root.currentFrame + 1) % 6;
        }
    }

    Timer {
        interval: 360
        running: root.simRunning && !root.isMoving && !root.isResting
        repeat: true
        onTriggered: {
            root.currentFrame = (root.currentFrame + 1) % 4;
        }
    }

    Timer {
        id: wanderTimer
        interval: 4200
        running: root.simRunning && !root.shouldShelter
        repeat: true
        onTriggered: {
            if (root.shouldShelter) {
                return;
            }
            if (!root.isMoving) {
                root.targetX = root.minX + Math.random() * (root.maxX - root.minX);
                root.targetY = root.minY + Math.random() * (root.maxY - root.minY);
                root.isMoving = true;
            }
            interval = 3500 + Math.floor(Math.random() * 4500);
        }
    }

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: ramLbl.implicitWidth + 8
        height: ramLbl.implicitHeight + 4
        radius: 3
        color: "#ee1b140e"
        border.width: 1
        border.color: "#845e3c"
        opacity: hoverArea.containsMouse ? 1 : 0
        visible: opacity > 0
        z: 50
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: ramLbl
            anchors.centerIn: parent
            text: root.ramName + " (Highland Ram)" + (root.isResting ? " · Asleep" : "")
            color: "#f6e2b6"
            font.family: Theme.font
            font.pixelSize: 9
            font.bold: true
        }
    }

    MouseArea {
        id: hoverArea
        anchors.fill: parent
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.PointingHandCursor
        onClicked: root.ramClicked(root.ramName, root.currentX, root.currentY)
    }
}
