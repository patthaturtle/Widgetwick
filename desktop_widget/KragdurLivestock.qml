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
    readonly property bool _parentEco: !!(root.parent && root.parent.ecoActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 72)
            && root.currentX <= (root.parent.viewRight + 72)
            && root.currentY >= (root.parent.viewTop - 72)
            && root.currentY <= (root.parent.viewBottom + 72))
    property int currentHour: 12
    signal animalClicked(string name, string kind, real sx, real sy)
    property bool isRaining: false

    readonly property bool isNight: (currentHour >= 19 || currentHour < 6)
    readonly property bool shouldShelter: isRaining || isNight
    readonly property bool isSettledSheltered: shouldShelter && !isMoving

    property int facingDirection: shouldShelter ? 0 : 2
    property int currentFrame: 0
    property bool isMoving: false
    property bool isPanicking: false
    property real targetX: currentX
    property real targetY: currentY
    property int animStep: 0

    function fleeFrom(fx, fy) {
        root.isPanicking = true;
        panicTimer.restart();
        // Stay inside stable when sheltering — never clip through stable walls!
        if (root.shouldShelter) {
            var sdx = (root.currentX >= fx) ? 1 : -1;
            var sdy = (root.currentY >= fy) ? 1 : -1;
            root.targetX = Math.max(root.stallX - 10, Math.min(root.stallX + 10, root.currentX + sdx * 8));
            root.targetY = Math.max(root.stallY - 6, Math.min(root.stallY + 6, root.currentY + sdy * 5));
            root.isMoving = true;
            return;
        }
        var dx = root.currentX - fx;
        var dy = root.currentY - fy;
        var len = Math.max(1.0, Math.hypot(dx, dy));
        root.targetX = Math.max(root.minX, Math.min(root.maxX, root.currentX + (dx / len) * (58 + Math.random() * 34)));
        root.targetY = Math.max(root.minY, Math.min(root.maxY, root.currentY + (dy / len) * (40 + Math.random() * 24)));
        root.isMoving = true;
    }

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
        id: panicTimer
        interval: 4000
        repeat: false
        onTriggered: root.isPanicking = false
    }

    Item {
        visible: root.isPanicking
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: 7
        height: 9
        z: 55
        Rectangle { x: 0; y: 0; width: 7; height: 9; color: "#e82b1e"; border.width: 1; border.color: "#fff4d8"; antialiasing: false }
        Rectangle { x: 3; y: 2; width: 1; height: 3; color: "#ffffff"; antialiasing: false }
        Rectangle { x: 3; y: 6; width: 1; height: 1; color: "#ffffff"; antialiasing: false }
    }

    Timer {
        interval: 3400 + ((root.animalIndex * 970) % 4200)
        running: root.simRunning && !root.shouldShelter && !root.isPanicking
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

    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        property real _animAccum: 0.0
        function onSimTick(dt) {
            if (!(root.simRunning && root.isMoving)) return;
            var vis = root.inViewport;
            if (root._parentEco && !vis && !root.isPanicking && !root.shouldShelter) return;
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            var spd = (root.isPanicking ? 2.2 : (root.shouldShelter ? 1.35 : 1.0)) * (root.kind === "mule" ? 0.95 : 1.2) * (dt / 0.070);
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
                if (vis) {
                    _animAccum += dt;
                    var steps = Math.floor(_animAccum / 0.070);
                    if (steps > 0) {
                        _animAccum -= steps * 0.070;
                        root.animStep = (root.animStep + steps) % 12;
                        if (root.kind === "mule") {
                            root.currentFrame = [0, 1, 2, 1][Math.floor(root.animStep / 3)];
                        } else {
                            root.currentFrame = (Math.floor(root.animStep / 3) % 2 === 0) ? 1 : 2;
                        }
                    }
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
