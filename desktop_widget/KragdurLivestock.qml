import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    // kind: "sheep" (Widgetwick-style 16x20 fluffy white sheep, 1.25x) | "mule" (24x24 Pack-Mule)
    property string kind: "sheep"
    property string animalName: "Flint"
    property real pastureX: 1320
    property real pastureY: 576
    property real stallX: 1390
    property real stallY: 516
    property real currentX: shouldShelter ? stallX : pastureX
    property real currentY: shouldShelter ? stallY : pastureY
    property real minX: 1280
    property real maxX: 1412
    property real minY: 546
    property real maxY: 604
    property int animalIndex: 0
    property bool simRunning: true
    property int currentHour: 12
    signal animalClicked(string name, string kind, real sx, real sy)
    property bool isRaining: false

    readonly property bool isNight: (currentHour >= 19 || currentHour < 6)
    readonly property bool shouldShelter: isRaining || isNight
    readonly property bool isSettledSheltered: shouldShelter && !isMoving

    property int facingDirection: shouldShelter ? 0 : 2
    property int currentFrame: 0
    property bool isMoving: false
    property real targetX: currentX
    property real targetY: currentY
    property int animStep: 0

    readonly property int fw: kind === "mule" ? 24 : 16
    readonly property int fh: kind === "mule" ? 24 : 20
    readonly property real spriteScale: kind === "mule" ? 1.0 : 1.25
    readonly property string spriteSrc: kind === "mule"
        ? Config.assetUrl("krag_mule.png")
        : (kind === "goat" ? Config.assetUrl("krag_goat.png") : Config.assetUrl("animal_sheep.png"))

    x: Math.round(currentX - fw / 2)
    y: Math.round(currentY - fh + 3)
    width: fw
    height: fh
    z: Math.round(currentY)

    onShouldShelterChanged: {
        if (shouldShelter) {
            targetX = stallX;
            targetY = stallY;
            isMoving = true;
        } else {
            targetX = pastureX;
            targetY = pastureY;
            isMoving = true;
        }
    }

    Component.onCompleted: {
        if (shouldShelter) {
            currentX = stallX;
            currentY = stallY;
            targetX = stallX;
            targetY = stallY;
            facingDirection = 0;
        } else {
            currentX = pastureX;
            currentY = pastureY;
            targetX = pastureX;
            targetY = pastureY;
        }
        currentFrame = kind === "mule" ? 1 : 0;
    }

    Timer {
        interval: 3400 + ((root.animalIndex * 970) % 4200)
        running: root.simRunning && !root.shouldShelter
        repeat: true
        onTriggered: {
            if (Math.random() < 0.45) {
                root.isMoving = false;
                root.currentFrame = root.kind === "mule" ? 1 : 0;
                return;
            }
            root.targetX = root.minX + Math.random() * (root.maxX - root.minX);
            root.targetY = root.minY + Math.random() * (root.maxY - root.minY);
            root.isMoving = true;
        }
    }

    Timer {
        interval: 70
        running: root.simRunning && root.isMoving
        repeat: true
        onTriggered: {
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            var spd = (root.shouldShelter ? 1.35 : 1.0) * (root.kind === "mule" ? 0.95 : 1.2);
            if (dist <= spd) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                root.isMoving = false;
                root.currentFrame = root.kind === "mule" ? 1 : 0;
                if (root.shouldShelter) root.facingDirection = 0;
            } else {
                root.currentX += (dx / dist) * spd;
                root.currentY += (dy / dist) * spd;
                if (Math.abs(dx) >= Math.abs(dy)) root.facingDirection = dx > 0 ? 2 : 1;
                else root.facingDirection = dy > 0 ? 0 : 3;
                root.animStep = (root.animStep + 1) % 12;
                if (root.kind === "mule") {
                    root.currentFrame = [0, 1, 2, 1][Math.floor(root.animStep / 3)];
                } else {
                    root.currentFrame = (Math.floor(root.animStep / 3) % 2 === 0) ? 1 : 2;
                }
            }
        }
    }

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.fh - 4
        width: root.kind === "mule" ? 20 : 13
        height: 4
        radius: 2
        color: "#4a0c0a0e"
    }

    Item {
        width: root.fw
        height: root.fh
        anchors.centerIn: parent
        clip: true
        scale: root.spriteScale
        transformOrigin: Item.Bottom
        Image {
            source: root.spriteSrc
            x: -root.currentFrame * root.fw
            y: -root.facingDirection * root.fh
            smooth: false
            fillMode: Image.Pad
        }
    }

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: lsLbl.implicitWidth + 8
        height: lsLbl.implicitHeight + 4
        radius: 3
        color: "#ee1b140e"
        border.width: 1
        border.color: "#845e3c"
        opacity: hoverArea.containsMouse ? 1 : 0
        visible: opacity > 0
        z: 50
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: lsLbl
            anchors.centerIn: parent
            text: root.animalName + " (" + (root.kind === "mule" ? "Pack-Mule" : (root.kind === "goat" ? "Mountain Goat" : "Mountain Sheep")) + ")" + (root.isSettledSheltered ? " · Stabled" : "")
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
        onClicked: root.animalClicked(root.animalName, root.kind, root.currentX, root.currentY)
    }
}
