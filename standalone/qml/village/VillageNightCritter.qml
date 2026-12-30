import QtQuick
import "VillageConfig.js" as Config

// Reusable Y-sorted nocturnal critter / spirit (fox, alley cat, spirit deer, giant moth, bat).
// Emerges during night hours, prowls declarative waypoints, pauses under lamps, and hops on click.
Item {
    id: root

    property string critterName: "Night Fox"
    property string critterRole: "Nocturnal Visitor"
    property string spriteAsset: "animal_fox.png"
    property int frameW: 16
    property int frameH: 20
    property real moveSpeed: 26
    property real renderOpacity: 1.0
    property string glowColor: ""          // Optional soft aura (e.g. "#44a8e6ff" for spirit deer)
    property int startHour: 20
    property int endHour: 6
    property bool simRunning: true
    readonly property bool _parentEco: !!(root.parent && root.parent.ecoActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 72)
            && root.currentX <= (root.parent.viewRight + 72)
            && root.currentY >= (root.parent.viewTop - 72)
            && root.currentY <= (root.parent.viewBottom + 72))
    property int currentHour: (new Date()).getHours()
    property bool isRaining: false
    property var waypoints: []             // Array of { x, y }
    property var clickLines: [
        "*ears twitch in the lamplight*",
        "*quietly pads along the cobblestones*"
    ]

    signal critterClicked(string name, string role, string line, real sx, real sy)

    readonly property bool isNightActive: (startHour > endHour)
        ? (currentHour >= startHour || currentHour < endHour)
        : (currentHour >= startHour && currentHour < endHour)

    property real currentX: (waypoints && waypoints.length > 0) ? waypoints[0].x : 400
    property real currentY: (waypoints && waypoints.length > 0) ? waypoints[0].y : 400
    property int wpIndex: 0
    property int facingDirection: 0 // 0: down, 1: left, 2: right, 3: up
    property int currentFrame: 0    // 0: idle, 1: stepA, 2: stepB
    property bool isMoving: false
    property bool isPanicking: false
    property real hopY: 0

    function fleeFrom(fx, fy) {
        if (!root.waypoints || root.waypoints.length === 0) return;
        var bestIdx = root.wpIndex;
        var bestD = -1;
        for (var i = 0; i < root.waypoints.length; i++) {
            var wp = root.waypoints[i];
            var d = Math.hypot(wp.x - fx, wp.y - fy);
            if (d > bestD) { bestD = d; bestIdx = i; }
        }
        root.wpIndex = bestIdx;
        root.isPanicking = true;
        root.isMoving = true;
        hopAnim.restart();
        panicTimer.restart();
    }

    x: Math.round(currentX - width / 2)
    y: Math.round(currentY - height + 4 + hopY)
    width: Math.round(frameW * Config.VILLAGER_SCALE)
    height: Math.round(frameH * Config.VILLAGER_SCALE)
    z: Math.round(currentY)
    visible: opacity > 0.02
    opacity: isNightActive ? renderOpacity : 0.0

    Behavior on opacity { NumberAnimation { duration: 1400; easing.type: Easing.InOutQuad } }

    Component.onCompleted: {
        if (waypoints && waypoints.length > 0) {
            currentX = waypoints[0].x;
            currentY = waypoints[0].y;
        }
    }

    // Soft ground shadow
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: Math.round(root.frameW * 0.72)
        height: 4
        radius: 2
        color: "#28000000"
        visible: root.glowColor.length === 0
    }

    // Optional spirit/bioluminescent glow
    Rectangle {
        anchors.centerIn: parent
        width: root.width + 10
        height: root.height + 6
        radius: width * 0.5
        color: root.glowColor
        visible: root.glowColor.length > 0
        opacity: 0.45
    }

    // Pixel-art sprite at canonical Config.VILLAGER_SCALE (1.25x)
    Item {
        width: root.frameW
        height: root.frameH
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        clip: true
        scale: Config.VILLAGER_SCALE
        transformOrigin: Item.Bottom

        Image {
            source: Config.assetUrl(root.spriteAsset)
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * root.frameW
            y: -root.facingDirection * root.frameH
        }
    }

    SequentialAnimation {
        id: hopAnim
        NumberAnimation { target: root; property: "hopY"; to: -6; duration: 140; easing.type: Easing.OutQuad }
        NumberAnimation { target: root; property: "hopY"; to: 0;  duration: 160; easing.type: Easing.InQuad }
    }

    MouseArea {
        anchors.fill: parent
        enabled: root.isNightActive
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            hopAnim.restart();
            var line = (root.clickLines && root.clickLines.length > 0)
                ? root.clickLines[Math.floor(Math.random() * root.clickLines.length)]
                : "*blinks softly in the dark*";
            root.critterClicked(root.critterName, root.critterRole, line, root.currentX, root.currentY - 14);
        }
    }

    // Movement & walk animation driven by shared world clock
    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        property real animAccum: 0.0
        function onSimTick(dt) {
            if (!(root.simRunning && root.isNightActive && root.isMoving)) return;
            var vis = root.inViewport;
            if (root._parentEco && !vis && !root.isPanicking) return;
            if (!root.waypoints || root.waypoints.length === 0) {
                root.isMoving = false;
                return;
            }
            var target = root.waypoints[root.wpIndex % root.waypoints.length];
            var dx = target.x - root.currentX;
            var dy = target.y - root.currentY;
            var dist = Math.hypot(dx, dy);
            var step = root.moveSpeed * (root.isPanicking ? 2.1 : 1.0) * (root.isRaining ? 1.2 : 1.0) * dt;
            if (dist <= step + 1.5) {
                root.currentX = target.x;
                root.currentY = target.y;
                root.isMoving = false;
                root.currentFrame = 0;
                pauseTimer.interval = 3200 + Math.floor(Math.random() * 5200);
                pauseTimer.restart();
                return;
            }
            root.currentX += (dx / dist) * step;
            root.currentY += (dy / dist) * step;
            if (Math.abs(dx) > Math.abs(dy)) {
                root.facingDirection = (dx < 0) ? 1 : 2;
            } else {
                root.facingDirection = (dy < 0) ? 3 : 0;
            }
            if (vis) {
                animAccum += dt;
                if (animAccum >= 0.15) {
                    animAccum %= 0.15;
                    root.currentFrame = (root.currentFrame === 1) ? 2 : 1;
                }
            }
        }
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

    // Pause between prowling hops
    Timer {
        id: pauseTimer
        interval: 4000
        running: root.simRunning && root.isNightActive && !root.isMoving && !root.isPanicking && (!root._parentEco || root.inViewport) && root.waypoints.length > 1
        repeat: false
        onTriggered: {
            root.wpIndex = (root.wpIndex + 1) % root.waypoints.length;
            root.isMoving = true;
        }
    }
}
