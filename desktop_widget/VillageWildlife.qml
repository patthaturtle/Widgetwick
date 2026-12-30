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
    property bool isPanicking: false
    property bool simRunning: true
    readonly property bool _parentEco: !!(root.parent && root.parent.ecoActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 72)
            && root.currentX <= (root.parent.viewRight + 72)
            && root.currentY >= (root.parent.viewTop - 72)
            && root.currentY <= (root.parent.viewBottom + 72))
    property real moveSpeed: isPanicking ? 48.0 : 22.0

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
        running: root.simRunning && root.inViewport && root.isMoving
        repeat: true
        onTriggered: {
            root.animStep = (root.animStep + 1) % 4;
            root.currentFrame = [0, 1, 2, 1][root.animStep];
        }
    }

    Timer {
        interval: 420
        running: root.simRunning && root.inViewport && !root._parentEco && !root.isMoving && root.isBird
        repeat: true
        onTriggered: root.currentFrame = (root.currentFrame === 0) ? 1 : 0
    }

    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning || !root.isMoving) return;
            if (root._parentEco && !root.inViewport && !root.isPanicking) return;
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
            var step = root.moveSpeed * dt;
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

    function fleeFrom(fx, fy) {
        var dx = root.currentX - fx;
        var dy = root.currentY - fy;
        var len = Math.max(1.0, Math.hypot(dx, dy));
        root.targetX = Math.max(root.minX, Math.min(root.maxX, root.currentX + (dx / len) * (62 + Math.random() * 36)));
        root.targetY = Math.max(root.minY, Math.min(root.maxY, root.currentY + (dy / len) * (46 + Math.random() * 28)));
        root.isPanicking = true;
        root.isMoving = true;
        panicTimer.restart();
    }

    Timer {
        id: panicTimer
        interval: 3600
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
        interval: 3200 + Math.floor(Math.random() * 4000)
        running: root.simRunning && !root.isPanicking && (!root._parentEco || root.inViewport)
        repeat: true
        onTriggered: {
            if (root.isMoving) return;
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
            text: root.critterName + " (" + root.critterKind + ")"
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
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.PointingHandCursor
        onClicked: function(mouse) {
            mouse.accepted = true;
            root.critterClicked(root.critterName, root.critterKind, root.currentX, root.currentY);
        }
    }
}
