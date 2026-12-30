import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    // species: "bull" | "calf" | "rooster" | "chick" | "piglet" | "turkey" | "lamb" | "sheep"
    property string species: "rooster"
    property string animalName: ""
    property real minX: 100
    property real maxX: 200
    property real minY: 460
    property real maxY: 530
    property real currentX: 150
    property real currentY: 500
    property real targetX: currentX
    property real targetY: currentY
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
    property int currentHour: 12
    property bool isRaining: false
    property int animalIndex: 0
    property bool hasShelter: false
    property real sleepX: currentX
    property real sleepY: currentY
    property int sleepDir: 0
    property string shelterLabel: "Warm Barn"
    property var sleepEntryPath: []
    property var wakeExitPath: []
    property var pathQueue: []

    readonly property bool isDark: (currentHour >= 19 || currentHour < 6)
    readonly property bool isSleeping: (currentHour >= 22 || currentHour < 6)
    readonly property bool shouldShelter: isRaining || isDark
    readonly property bool isWalkingToShelter: (pathQueue.length > 0)
    readonly property bool isSettledSheltered: shouldShelter && !isWalkingToShelter
    readonly property bool isSettledAsleep: isSleeping && !isWalkingToShelter
    readonly property int fw: species === "bull" ? 48 : (species === "calf" ? 40 : (species === "chick" ? 16 : 32))
    readonly property int fh: species === "bull" ? 40 : (species === "calf" ? 32 : (species === "chick" ? 16 : 32))
    readonly property real moveSpeed: (isPanicking ? 2.2 : (isWalkingToShelter ? 1.45 : 1.0)) * (species === "bull" ? 9.5 : (species === "calf" ? 12.0 : (species === "chick" ? 15.0 : 13.0)))
    readonly property string spriteSrc: Config.assetUrl("craftpix_" + species + ".png")

    x: Math.round(currentX - fw / 2)
    y: Math.round(currentY - fh + 2)
    width: fw
    height: fh
    z: Math.round(currentY)

    Component.onCompleted: {
        if (root.shouldShelter && root.hasShelter) {
            root.currentX = root.sleepX;
            root.currentY = root.sleepY;
            root.targetX = root.sleepX;
            root.targetY = root.sleepY;
            root.facingDirection = root.sleepDir;
            root.isMoving = false;
            root.currentFrame = 0;
        }
    }

    onShouldShelterChanged: {
        if (root.hasShelter) {
            if (root.shouldShelter) {
                var q = [];
                for (var i = 0; i < root.sleepEntryPath.length; i++) q.push(root.sleepEntryPath[i]);
                q.push({ x: root.sleepX, y: root.sleepY });
                root.pathQueue = q;
                root.targetX = q[0].x;
                root.targetY = q[0].y;
                root.isMoving = true;
            } else {
                var wq = [];
                for (var j = 0; j < root.wakeExitPath.length; j++) wq.push(root.wakeExitPath[j]);
                wq.push({
                    x: root.minX + Math.random() * Math.max(1, root.maxX - root.minX),
                    y: root.minY + Math.random() * Math.max(1, root.maxY - root.minY)
                });
                root.pathQueue = wq;
                root.targetX = wq[0].x;
                root.targetY = wq[0].y;
                root.isMoving = true;
            }
        } else if (root.shouldShelter) {
            root.isMoving = false;
            root.currentFrame = 0;
        }
    }

    Item {
        id: spriteBox
        width: root.fw
        height: root.fh
        anchors.centerIn: parent
        clip: true

        Image {
            id: spriteSheet
            source: root.spriteSrc
            smooth: false
            fillMode: Image.Pad
            x: -(root.isMoving ? (root.currentFrame % 6) : (root.currentFrame % 4)) * root.fw
            y: -(root.facingDirection + (root.isMoving ? 0 : 4)) * root.fh
        }
    }

    function fleeFrom(fx, fy) {
        root.pathQueue = [];
        root.isPanicking = true;
        panicTimer.restart();
        // Stay inside the barn/coop if sheltering — never clip through barn walls!
        if (root.shouldShelter && root.hasShelter) {
            var sdx = (root.currentX >= fx) ? 1 : -1;
            var sdy = (root.currentY >= fy) ? 1 : -1;
            root.targetX = Math.max(root.sleepX - 10, Math.min(root.sleepX + 10, root.currentX + sdx * 8));
            root.targetY = Math.max(root.sleepY - 6, Math.min(root.sleepY + 6, root.currentY + sdy * 5));
            root.isMoving = true;
            return;
        }
        var dx = root.currentX - fx;
        var dy = root.currentY - fy;
        var len = Math.max(1.0, Math.hypot(dx, dy));
        var dist = 56 + Math.random() * 40;
        root.targetX = Math.max(root.minX, Math.min(root.maxX, root.currentX + (dx / len) * dist));
        root.targetY = Math.max(root.minY, Math.min(root.maxY, root.currentY + (dy / len) * dist));
        root.isMoving = true;
    }

    Timer {
        id: panicTimer
        interval: 3800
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
        id: wanderTimer
        interval: 2200 + ((root.animalIndex * 730) % 2800)
        running: root.simRunning && !root.shouldShelter && !root.isWalkingToShelter && !root.isPanicking && (!root._parentEco || root.inViewport)
        repeat: true
        onTriggered: {
            if (Math.random() < 0.32) {
                root.isMoving = false;
                root.currentFrame = 0;
                return;
            }
            root.targetX = root.minX + Math.random() * Math.max(1, root.maxX - root.minX);
            root.targetY = root.minY + Math.random() * Math.max(1, root.maxY - root.minY);
            root.isMoving = true;
        }
    }

    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            var vis = root.inViewport;
            if (root._parentEco && !vis && !root.isPanicking && !root.isWalkingToShelter) return;
            if (!(root.isMoving && (!root.shouldShelter || root.isWalkingToShelter || root.isPanicking))) {
                root._animAccum = 0;
                return;
            }
            if (vis) {
                root._animAccum += dt;
                if (root._animAccum >= 0.13) {
                    root._animAccum -= 0.13;
                    if (root._animAccum >= 0.13) root._animAccum = 0;
                    root.currentFrame = (root.currentFrame + 1) % 6;
                }
            }
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            var step = root.moveSpeed * dt;
            if (dist <= step) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                if (root.pathQueue.length > 0) {
                    var nextQ = root.pathQueue.slice(1);
                    root.pathQueue = nextQ;
                    if (nextQ.length > 0) {
                        root.targetX = nextQ[0].x;
                        root.targetY = nextQ[0].y;
                        return;
                    }
                }
                root.isMoving = false;
                root.currentFrame = 0;
                if (root.shouldShelter && root.hasShelter) {
                    root.facingDirection = root.sleepDir;
                }
                return;
            }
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
        id: idleAnimTimer
        interval: 240
        running: root.simRunning && root.inViewport && !root._parentEco && !root.isMoving && !root.isSettledAsleep
        repeat: true
        onTriggered: root.currentFrame = (root.currentFrame + 1) % 4
    }

    readonly property string speciesTitle: species.length > 0 ? (species.charAt(0).toUpperCase() + species.slice(1)) : "Animal"

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: nameLbl.implicitWidth + 8
        height: nameLbl.implicitHeight + 4
        radius: 3
        color: "#ee1b140e"
        border.width: 1
        border.color: "#845e3c"
        opacity: hoverArea.containsMouse ? 1 : 0
        visible: opacity > 0
        z: 50
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: nameLbl
            anchors.centerIn: parent
            text: (root.animalName.length > 0 ? root.animalName : root.speciesTitle)
                  + (root.isSettledAsleep ? " · Asleep" : (root.isSettledSheltered ? " · Sheltering" : ""))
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
        acceptedButtons: Qt.NoButton
        cursorShape: Qt.ArrowCursor
    }
}
