import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    property string critterName: "Pippin"
    property string critterKind: "Bunny"
    property string spriteSource: Config.assetUrl("animal_bunny.png")
    property real minX: 980
    property real maxX: 1120
    property real minY: 140
    property real maxY: 205
    property real currentX: 1020
    property real currentY: 180
    property real targetX: 1020
    property real targetY: 180
    property int facingDirection: 0 // 0: down, 1: left, 2: right, 3: up
    property int currentFrame: 0
    property bool isMoving: false
    property bool simRunning: true
    property real moveSpeed: 22.0
    property int currentHour: 12
    property bool isRaining: false
    property bool isNocturnal: false
    property bool hasShelter: true
    property real shelterX: minX + 6
    property real shelterY: minY + 6

    readonly property bool shouldShelter: isNocturnal ? isRaining : (isRaining || currentHour >= 19 || currentHour < 6)
    readonly property bool isSettledSheltered: hasShelter && shouldShelter && !isMoving

    onShouldShelterChanged: {
        if (!root.hasShelter) return;
        if (root.shouldShelter) {
            root.targetX = root.shelterX;
            root.targetY = root.shelterY;
            root.isMoving = true;
        } else {
            root.targetX = root.minX + Math.random() * Math.max(10, root.maxX - root.minX);
            root.targetY = root.minY + Math.random() * Math.max(10, root.maxY - root.minY);
            root.isMoving = true;
        }
    }

    Component.onCompleted: {
        if (root.hasShelter && root.shouldShelter) {
            root.currentX = root.shelterX;
            root.currentY = root.shelterY;
            root.targetX = root.shelterX;
            root.targetY = root.shelterY;
            root.isMoving = false;
        }
    }

    signal critterClicked(string name, string kind, real sceneX, real sceneY)

    x: currentX - width / 2
    y: currentY - height + 4
    width: 16
    height: 20
    z: Math.round(currentY)

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 2
        width: 10
        height: 4
        radius: 2
        color: "#22000000"
    }

    Item {
        width: 16
        height: 20
        anchors.centerIn: parent
        clip: true
        scale: Config.VILLAGER_SCALE
        transformOrigin: Item.Bottom

        Image {
            source: root.spriteSource
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * 16
            y: -root.facingDirection * 20
        }
    }

    property int animStep: 0
    readonly property bool isBird: spriteSource.indexOf("bird") !== -1 || spriteSource.indexOf("owl") !== -1

    Timer {
        interval: root.isBird ? 135 : 170
        running: root.simRunning && root.isMoving
        repeat: true
        onTriggered: {
            root.animStep = (root.animStep + 1) % 4;
            root.currentFrame = [0, 1, 2, 1][root.animStep];
        }
    }

    Timer {
        interval: 420
        running: root.simRunning && !root.isMoving && root.isBird
        repeat: true
        onTriggered: root.currentFrame = (root.currentFrame === 0) ? 1 : 0
    }

    Timer {
        interval: 40
        running: root.simRunning && root.isMoving
        repeat: true
        onTriggered: {
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 2.0) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                root.isMoving = false;
                root.currentFrame = 0;
                return;
            }
            var step = root.moveSpeed * 0.040;
            if (step > dist) step = dist;
            root.currentX += (dx / dist) * step;
            root.currentY += (dy / dist) * step;
            if (Math.abs(dx) >= Math.abs(dy)) {
                root.facingDirection = (dx > 0) ? 2 : 1;
            } else {
                root.facingDirection = (dy > 0) ? 0 : 3;
            }
        }
    }

    Timer {
        interval: 3200 + Math.floor(Math.random() * 4000)
        running: root.simRunning && !(root.hasShelter && root.shouldShelter)
        repeat: true
        onTriggered: {
            if (root.isMoving || (root.hasShelter && root.shouldShelter)) return;
            root.targetX = root.minX + Math.random() * Math.max(10, root.maxX - root.minX);
            root.targetY = root.minY + Math.random() * Math.max(10, root.maxY - root.minY);
            root.isMoving = true;
        }
    }

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: lbl.implicitWidth + 8
        height: lbl.implicitHeight + 4
        radius: 3
        color: "#dd1b140e"
        border.width: 1
        border.color: "#845e3c"
        opacity: hoverArea.containsMouse ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: lbl
            anchors.centerIn: parent
            text: root.critterName + " (" + root.critterKind + ")" + (root.isSettledSheltered ? " · Sheltered" : "")
            color: "#f6e2b6"
            font.family: Theme.font
            font.pixelSize: 9
            font.bold: true
        }
    }

    MouseArea {
        id: hoverArea
        anchors.fill: parent
        anchors.margins: -4
        hoverEnabled: true
        acceptedButtons: Qt.NoButton
        cursorShape: Qt.ArrowCursor
    }
}
