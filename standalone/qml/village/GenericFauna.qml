import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"

// Reusable lightweight biome fauna helper: grounded shadow, wander/waypoint patrol,
// rain & night sheltering, eco-throttling, hover tooltip, click hop + bubble signal,
// and Smite fleeFrom() support. Renders strictly at canonical Config.VILLAGER_SCALE or 1.0.
Item {
    id: root

    property string faunaName: "Critter"
    property string faunaRole: "Wildlife"
    property string spriteAsset: "animal_bird.png"
    property int frameW: 16
    property int frameH: 20
    property int frameCount: 3
    property bool hasDirRows: true
    property real spriteScale: Config.VILLAGER_SCALE

    property real minX: 400
    property real maxX: 520
    property real minY: 400
    property real maxY: 500
    property var waypoints: []

    property real currentX: 450
    property real currentY: 450
    property real targetX: 450
    property real targetY: 450
    property int facingDirection: 0 // 0: down, 1: left, 2: right, 3: up
    property int currentFrame: 0
    property real _animAccum: 0
    property int _wpIdx: 0
    property bool isMoving: false

    property real moveSpeed: 20.0
    property bool isPanicking: false
    property real bobAmp: 0.0
    property real _bobPhase: 0.0
    property real hopY: 0.0
    property bool showShadow: true
    property string glowColor: ""
    property real renderOpacity: 1.0

    property int activeStartHour: 0
    property int activeEndHour: 24
    property bool shelterOnRain: true
    property bool shelterAtNight: false
    property real shelterX: -1
    property real shelterY: -1

    property bool simRunning: true
    property bool ecoActive: false
    readonly property bool _isEco: ecoActive || !!(root.parent && root.parent.ecoActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 72)
            && root.currentX <= (root.parent.viewRight + 72)
            && root.currentY >= (root.parent.viewTop - 72)
            && root.currentY <= (root.parent.viewBottom + 72))
    property int currentHour: (new Date()).getHours()
    property bool isRaining: false

    property var clickLines: ["*tilts head curiously*"]

    signal faunaClicked(string name, string role, string line, real sx, real sy)

    readonly property bool isTimeActive: (activeStartHour === 0 && activeEndHour === 24)
        ? true
        : (activeStartHour > activeEndHour
            ? (currentHour >= activeStartHour || currentHour < activeEndHour)
            : (currentHour >= activeStartHour && currentHour < activeEndHour))

    readonly property bool shouldShelter: (shelterOnRain && isRaining)
        || (shelterAtNight && (currentHour >= 21 || currentHour < 6))

    readonly property real drawW: Math.round(frameW * spriteScale)
    readonly property real drawH: Math.round(frameH * spriteScale)

    x: Math.round(currentX - drawW * 0.5)
    y: Math.round(currentY - drawH + 4 + hopY + (bobAmp > 0 && isMoving ? Math.sin(_bobPhase) * bobAmp : 0))
    width: drawW
    height: drawH
    z: Math.round(currentY)
    visible: opacity > 0.02
    opacity: isTimeActive ? (shouldShelter && shelterX < 0 ? renderOpacity * 0.72 : renderOpacity) : 0.0

    Behavior on opacity { NumberAnimation { duration: 1000; easing.type: Easing.InOutQuad } }

    onShouldShelterChanged: {
        if (shouldShelter) {
            if (shelterX >= 0 && shelterY >= 0) {
                root.targetX = shelterX;
                root.targetY = shelterY;
                root.isMoving = true;
            } else {
                root.isMoving = false;
                root.currentFrame = 0;
            }
        } else {
            root._pickNextTarget();
        }
    }

    function fleeFrom(fx, fy) {
        root.isPanicking = true;
        hopAnim.restart();
        panicTimer.restart();
        // Stay inside shelter instead of bolting through shelter walls
        if (root.shouldShelter && root.shelterX >= 0 && root.shelterY >= 0) {
            root.targetX = root.shelterX;
            root.targetY = root.shelterY;
            root.isMoving = false;
            return;
        }
        // Waypoint-bound fauna pick the farthest valid waypoint instead of clamping to default box
        if (root.waypoints && root.waypoints.length > 0) {
            var best = root.waypoints[0];
            var bestD = -1;
            for (var i = 0; i < root.waypoints.length; i++) {
                var wp = root.waypoints[i];
                var d = Math.hypot(wp.x - fx, wp.y - fy);
                if (d > bestD) { bestD = d; best = wp; }
            }
            root.targetX = best.x;
            root.targetY = best.y;
            root.isMoving = true;
            return;
        }
        var dx = root.currentX - fx;
        var dy = root.currentY - fy;
        var len = Math.max(1.0, Math.hypot(dx, dy));
        var dist = 72 + Math.random() * 48;
        root.targetX = Math.max(root.minX, Math.min(root.maxX, root.currentX + (dx / len) * dist));
        root.targetY = Math.max(root.minY, Math.min(root.maxY, root.currentY + (dy / len) * dist));
        root.isMoving = true;
    }

    function _pickNextTarget() {
        if (root.waypoints && root.waypoints.length > 0) {
            root._wpIdx = (root._wpIdx + 1) % root.waypoints.length;
            var wp = root.waypoints[root._wpIdx];
            root.targetX = wp.x;
            root.targetY = wp.y;
            root.isMoving = true;
            return;
        }
        root.targetX = root.minX + Math.random() * Math.max(8, root.maxX - root.minX);
        root.targetY = root.minY + Math.random() * Math.max(8, root.maxY - root.minY);
        root.isMoving = true;
    }

    // Grounded contact shadow
    Rectangle {
        visible: root.showShadow
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: Math.max(8, Math.round(root.drawW * 0.65))
        height: 4
        radius: 2
        color: "#28000000"
    }

    // Optional soft spirit/bioluminescent glow
    Rectangle {
        visible: root.glowColor.length > 0
        anchors.centerIn: parent
        width: root.drawW + 10
        height: root.drawH + 6
        radius: width * 0.5
        color: root.glowColor
        opacity: 0.45
    }

    // Pixel-art sprite sheet slice (nearest-neighbor, canonical scale)
    Item {
        width: root.frameW
        height: root.frameH
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        clip: true
        scale: root.spriteScale
        transformOrigin: Item.Bottom

        Image {
            source: Config.assetUrl(root.spriteAsset)
            smooth: false
            fillMode: Image.Pad
            x: -(root.currentFrame % Math.max(1, root.frameCount)) * root.frameW
            y: root.hasDirRows ? (-root.facingDirection * root.frameH) : 0
        }
    }

    SequentialAnimation {
        id: hopAnim
        NumberAnimation { target: root; property: "hopY"; to: -5; duration: 120; easing.type: Easing.OutQuad }
        NumberAnimation { target: root; property: "hopY"; to: 0;  duration: 150; easing.type: Easing.InQuad }
    }

    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            var vis = root.inViewport;
            if (root._isEco && !vis && !root.isPanicking) return;
            if (!(root.isTimeActive && root.isMoving)) {
                root._animAccum = 0;
                return;
            }
            if (vis) {
                var frameInterval = root._isEco ? 0.26 : 0.145;
                root._animAccum += dt;
                if (root._animAccum >= frameInterval) {
                    root._animAccum -= frameInterval;
                    if (root._animAccum >= frameInterval) root._animAccum = 0;
                    root.currentFrame = (root.currentFrame + 1) % Math.max(1, root.frameCount);
                }
                root._bobPhase += dt * 7.5;
            }
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            var step = root.moveSpeed * (root.isPanicking ? 2.2 : 1.0) * dt;
            if (dist <= step + 1.0) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                root.isMoving = false;
                root.currentFrame = 0;
                return;
            }
            root.currentX += (dx / dist) * step;
            root.currentY += (dy / dist) * step;
            if (Math.abs(dx) >= Math.abs(dy)) root.facingDirection = (dx > 0) ? 2 : 1;
            else root.facingDirection = (dy > 0) ? 0 : 3;
        }
    }

    Timer {
        id: panicTimer
        interval: 3800
        repeat: false
        onTriggered: root.isPanicking = false
    }

    Timer {
        interval: 3000 + Math.floor(Math.random() * 4200)
        running: root.simRunning && root.isTimeActive && !root.shouldShelter && !root.isPanicking && (!root._isEco || root.inViewport)
        repeat: true
        onTriggered: {
            if (!root.isMoving) root._pickNextTarget();
        }
    }

    // Crisp pixel '!' panic badge above startled fauna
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

    // Hover name tooltip
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: tipLbl.implicitWidth + 8
        height: tipLbl.implicitHeight + 4
        radius: 3
        color: "#e21b140e"
        border.width: 1
        border.color: "#845e3c"
        opacity: clickArea.containsMouse ? 1 : 0
        visible: opacity > 0
        z: 50
        Behavior on opacity { NumberAnimation { duration: 140 } }

        Text {
            id: tipLbl
            anchors.centerIn: parent
            text: root.faunaName + " (" + root.faunaRole + ")" + (root.shouldShelter ? " · Sheltering" : "")
            color: "#f6e2b6"
            font.family: Theme.font
            font.pixelSize: 9
            font.bold: true
        }
    }

    MouseArea {
        id: clickArea
        anchors.fill: parent
        anchors.margins: -4
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton
        enabled: root.isTimeActive
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            hopAnim.restart();
            var line = (root.clickLines && root.clickLines.length > 0)
                ? root.clickLines[Math.floor(Math.random() * root.clickLines.length)]
                : "*tilts head curiously*";
            root.faunaClicked(root.faunaName, root.faunaRole, line, root.currentX, root.currentY - 10);
        }
    }
}
