import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    property string horseName: "Stormhoof"
    property string horseRole: "Scout Steed"
    property string spriteSource: Config.assetUrl("animal_horse_chestnut.png")
    property real minX: 1378
    property real maxX: 1468
    property real minY: 236
    property real maxY: 278
    property real currentX: 1410
    property real currentY: 258
    property real targetX: 1410
    property real targetY: 258
    property int facingDirection: 2 // 0: down, 1: left, 2: right, 3: up
    property int currentFrame: 0
    property real _animAccum: 0
    property bool isMoving: false
    property bool isPanicking: false
    property bool simRunning: true
    readonly property bool _parentEco: !!(root.parent && root.parent.ecoActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 72)
            && root.currentX <= (root.parent.viewRight + 72)
            && root.currentY >= (root.parent.viewTop - 72)
            && root.currentY <= (root.parent.viewBottom + 72))
    property real moveSpeed: isPanicking ? 42.0 : 18.0
    property bool stabled: false
    property real stallX: 1418
    property real stallY: 330
    property real stallEntryX: -1
    property real stallEntryY: -1
    property var obstacles: []
    property real detourY: 0
    property var pathQueue: []

    function isBlocked(px, py) {
        if (!root.obstacles || root.obstacles.length === 0) return false;
        for (var i = 0; i < root.obstacles.length; i++) {
            var ob = root.obstacles[i];
            if (px >= ob.x1 && px <= ob.x2 && py >= ob.y1 && py <= ob.y2) return true;
        }
        return false;
    }

    function segmentHitsObstacle(x1, y1, x2, y2) {
        if (!root.obstacles || root.obstacles.length === 0) return false;
        for (var s = 1; s <= 10; s++) {
            var u = s / 10.0;
            if (root.isBlocked(x1 + (x2 - x1) * u, y1 + (y2 - y1) * u)) return true;
        }
        return false;
    }

    onStabledChanged: {
        if (root.stabled) {
            if (root.stallEntryX >= 0 && root.stallEntryY >= 0) {
                root.pathQueue = [
                    { x: root.stallEntryX, y: root.stallEntryY },
                    { x: root.stallX, y: root.stallY }
                ];
                root.targetX = root.pathQueue[0].x;
                root.targetY = root.pathQueue[0].y;
            } else {
                root.pathQueue = [];
                root.targetX = root.stallX;
                root.targetY = root.stallY;
            }
            root.isMoving = true;
        } else {
            var cx = (root.minX + root.maxX) * 0.5;
            var cy = (root.minY + root.maxY) * 0.5;
            if (root.stallEntryX >= 0 && root.stallEntryY >= 0) {
                root.pathQueue = [
                    { x: root.stallEntryX, y: root.stallEntryY },
                    { x: cx, y: cy }
                ];
                root.targetX = root.pathQueue[0].x;
                root.targetY = root.pathQueue[0].y;
            } else {
                root.pathQueue = [];
                root.targetX = cx;
                root.targetY = cy;
            }
            root.isMoving = true;
        }
    }

    Component.onCompleted: {
        if (root.stabled) {
            root.currentX = root.stallX;
            root.currentY = root.stallY;
            root.targetX = root.stallX;
            root.targetY = root.stallY;
            root.facingDirection = 0;
        }
    }

    signal horseClicked(string name, string role, real sceneX, real sceneY)

    x: currentX - width / 2
    y: currentY - height + 3
    width: 24
    height: 24
    z: Math.round(currentY)

    // Soft grounded shadow under hooves
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: 18
        height: 5
        radius: 2.5
        color: "#2c000000"
    }

    Item {
        id: spriteBox
        width: 24
        height: 24
        anchors.centerIn: parent
        clip: true
        scale: Config.VILLAGER_SCALE
        transformOrigin: Item.Bottom

        Image {
            id: spriteSheet
            source: root.spriteSource
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * 24
            y: -root.facingDirection * 24
        }
    }

    // Subtle idle tail-swish / head-nod micro-animation while grazing
    Timer {
        id: idleSwishTimer
        interval: 3400 + Math.floor(Math.random() * 2200)
        running: root.simRunning && root.inViewport && !root._parentEco && !root.isMoving
        repeat: true
        onTriggered: {
            if (root.currentFrame === 0) {
                root.currentFrame = 2;
                swishReset.restart();
            }
        }
    }

    Timer {
        id: swishReset
        interval: 360
        repeat: false
        onTriggered: {
            if (!root.isMoving) root.currentFrame = 0;
        }
    }

    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            var vis = root.inViewport;
            if (root._parentEco && !vis && !root.isPanicking) return;
            if (!root.isMoving) {
                root._animAccum = 0;
                return;
            }
            if (vis) {
                root._animAccum += dt;
                if (root._animAccum >= 0.19) {
                    root._animAccum -= 0.19;
                    if (root._animAccum >= 0.19) root._animAccum = 0;
                    root.currentFrame = (root.currentFrame === 1) ? 2 : 1;
                }
            }
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 2.0) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                if (root.pathQueue && root.pathQueue.length > 0) {
                    root.pathQueue.shift();
                    if (root.pathQueue.length > 0) {
                        root.targetX = root.pathQueue[0].x;
                        root.targetY = root.pathQueue[0].y;
                        return;
                    }
                }
                root.isMoving = false;
                root.currentFrame = 0;
                if (root.stabled) root.facingDirection = 0;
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
        root.isPanicking = true;
        panicTimer.restart();
        // Stay inside stall when stabled — never bolt through stable walls!
        if (root.stabled) {
            var sdx = (root.currentX >= fx) ? 1 : -1;
            var sdy = (root.currentY >= fy) ? 1 : -1;
            root.pathQueue = [];
            root.targetX = Math.max(root.stallX - 5, Math.min(root.stallX + 5, root.currentX + sdx * 4));
            root.targetY = Math.max(root.stallY - 3, Math.min(root.stallY + 3, root.currentY + sdy * 3));
            root.isMoving = true;
            return;
        }
        var tx = Math.max(root.minX, Math.min(root.maxX, (fx < (root.minX + root.maxX) * 0.5) ? (root.maxX - 4) : (root.minX + 4)));
        var ty = Math.max(root.minY, Math.min(root.maxY, (fy < (root.minY + root.maxY) * 0.5) ? (root.maxY - 4) : (root.minY + 4)));
        if (root.obstacles && root.obstacles.length > 0) {
            if (root.isBlocked(tx, ty)) {
                ty = (root.detourY > 0) ? root.detourY : root.maxY;
            }
            if (root.detourY > 0 && root.segmentHitsObstacle(root.currentX, root.currentY, tx, ty)) {
                root.pathQueue = [
                    { x: root.currentX, y: root.detourY },
                    { x: tx, y: root.detourY },
                    { x: tx, y: ty }
                ];
                root.targetX = root.pathQueue[0].x;
                root.targetY = root.pathQueue[0].y;
                root.isMoving = true;
                return;
            }
        }
        root.pathQueue = [];
        root.targetX = tx;
        root.targetY = ty;
        root.isMoving = true;
    }

    Timer {
        id: panicTimer
        interval: 4200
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
        id: roamTimer
        interval: 5200 + Math.floor(Math.random() * 4800)
        running: root.simRunning && !root.stabled && !root.isPanicking && (!root._parentEco || root.inViewport) && (root.maxX > root.minX + 4 || root.maxY > root.minY + 4)
        repeat: true
        onTriggered: {
            if (root.isMoving || root.stabled) return;
            var tx = root.minX + Math.random() * Math.max(4, root.maxX - root.minX);
            var ty = root.minY + Math.random() * Math.max(4, root.maxY - root.minY);
            if (root.obstacles && root.obstacles.length > 0) {
                for (var tries = 0; tries < 14 && root.isBlocked(tx, ty); tries++) {
                    tx = root.minX + Math.random() * Math.max(4, root.maxX - root.minX);
                    ty = root.minY + Math.random() * Math.max(4, root.maxY - root.minY);
                }
                if (root.isBlocked(tx, ty)) {
                    tx = root.minX + Math.random() * Math.max(4, root.maxX - root.minX);
                    ty = root.detourY > 0 ? root.detourY : root.maxY;
                }
                if (root.detourY > 0 && root.segmentHitsObstacle(root.currentX, root.currentY, tx, ty)) {
                    root.pathQueue = [
                        { x: root.currentX, y: root.detourY },
                        { x: tx, y: root.detourY },
                        { x: tx, y: ty }
                    ];
                    root.targetX = root.pathQueue[0].x;
                    root.targetY = root.pathQueue[0].y;
                    root.isMoving = true;
                    return;
                }
            }
            root.pathQueue = [];
            root.targetX = tx;
            root.targetY = ty;
            root.isMoving = true;
        }
    }

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: nameLabel.implicitWidth + 8
        height: nameLabel.implicitHeight + 4
        radius: 3
        color: "#dd1b140e"
        border.width: 1
        border.color: "#845e3c"
        opacity: hoverArea.containsMouse ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: nameLabel
            anchors.centerIn: parent
            text: root.horseName + " (" + root.horseRole + ")" + (root.stabled && !root.isMoving ? " · Sheltered" : "")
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
            root.horseClicked(root.horseName, root.horseRole, root.currentX, root.currentY);
        }
    }
}
