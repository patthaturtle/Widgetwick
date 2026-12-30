import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons
import "VillageData.js" as VillageData
import "VillageSimEngine.js" as SimEngine

Item {
    id: root

    property string catName: "Milo"
    property real currentX: 242
    property real currentY: 144
    property int facingDirection: 0 // 0: down, 1: left, 2: right, 3: up
    property int targetFacingDir: 0
    property int currentFrame: 0   // 0: idle/sit, 1: stepA, 2: stepB
    property real _animAccum: 0
    property bool isMoving: false
    property bool simRunning: true
    readonly property bool _parentEco: !!(root.parent && root.parent.ecoActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 72)
            && root.currentX <= (root.parent.viewRight + 72)
            && root.currentY >= (root.parent.viewTop - 72)
            && root.currentY <= (root.parent.viewBottom + 72))
    property int currentHour: (new Date()).getHours()
    property int currentMinute: (new Date()).getMinutes()
    property bool isRaining: false

    readonly property bool shouldShelter: isRaining || currentHour >= 19 || currentHour < 7
    property var indoorWarmSpots: [
        { x: 156, y: 56 },  // Beside the roaring Tavern hearth
        { x: 390, y: 512 }  // Beside Astrid's warm Bakery brick oven
    ]
    property var chosenWarmSpot: indoorWarmSpots[Math.floor(Math.random() * indoorWarmSpots.length)]

    onShouldShelterChanged: {
        if (root.shouldShelter && root.chosenWarmSpot) {
            var d = Math.hypot(root.chosenWarmSpot.x - root.currentX, root.chosenWarmSpot.y - root.currentY);
            if (d > 6) {
                root.targetFacingDir = 0;
                root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, root.chosenWarmSpot));
            }
        }
    }

    Component.onCompleted: {
        if (root.shouldShelter && root.chosenWarmSpot) {
            root.currentX = root.chosenWarmSpot.x;
            root.currentY = root.chosenWarmSpot.y;
        }
    }

    property var pathQueue: []
    property bool isPanicking: false
    property real moveSpeed: isPanicking ? 56 : 28 // gentle cat stroll, bolts from fire!

    readonly property bool isSleeping: !isPanicking && (currentHour >= 21 || currentHour < 7)

    signal catClicked(real sceneX, real sceneY)

    x: currentX - width / 2
    y: currentY - height + 4
    width: 20
    height: 22
    z: Math.round(currentY)

    // Soft grounded shadow (hidden when sleeping)
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: 12
        height: 4
        radius: 2
        color: "#25000000"
        visible: !root.isSleeping
    }

    // 16x20 Sprite Frame from 48x80 Sheet
    Item {
        id: spriteBox
        width: 16
        height: 20
        anchors.centerIn: parent
        clip: true
        scale: Config.VILLAGER_SCALE
        transformOrigin: Item.Bottom

        Image {
            id: spriteSheet
            source: Config.assetUrl("animal_cat_ginger.png")
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * 16
            y: -root.facingDirection * 20
        }
    }

    // Sleepy "z Z z" floating indicator
    Item {
        id: sleepZ
        visible: root.isSleeping
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        z: 10

        Text {
            text: "z Z z"
            color: "#e2d2ba"
            font.family: Theme.font
            font.pixelSize: 8
            font.bold: true
            y: (root.simRunning && root.isSleeping && root.parent && root.parent.simTime !== undefined)
                ? (-2.5 + 2.5 * Math.cos(root.parent.simTime * 1.7453))
                : 0
            opacity: (root.simRunning && root.isSleeping && root.parent && root.parent.simTime !== undefined)
                ? (0.6 - 0.3 * Math.cos(root.parent.simTime * 1.7453))
                : 0.3
        }
    }

    // Idle cat behaviors: pawing, head tilt, grooming (skipped off-screen and in Eco Mode)
    Timer {
        id: groomTimer
        interval: 3200 + Math.floor(Math.random() * 2000)
        running: root.simRunning && root.inViewport && !root._parentEco && !root.isMoving && !root.isSleeping
        repeat: true
        onTriggered: {
            if (root.currentFrame === 0) {
                root.currentFrame = (Math.random() > 0.4) ? 1 : 2;
                resetFrameTimer.restart();
            }
        }
    }

    Timer {
        id: resetFrameTimer
        interval: 600
        onTriggered: {
            if (!root.isMoving) root.currentFrame = 0;
        }
    }

    // Movement (shared world clock)
    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            var vis = root.inViewport;
            if (root._parentEco && !vis && !root.isPanicking) return;
            if (vis && root.isMoving && !root.isSleeping) {
                root._animAccum += dt;
                if (root._animAccum >= 0.18) {
                    root._animAccum -= 0.18;
                    if (root._animAccum >= 0.18) root._animAccum = 0;
                    root.currentFrame = (root.currentFrame === 1) ? 2 : 1;
                }
            } else {
                root._animAccum = 0;
            }
            if (root.pathQueue.length === 0) return;
            if (root.isSleeping && !root.isPanicking) {
                root.pathQueue = [];
                root.isMoving = false;
                root.currentFrame = 0;
                return;
            }

            var target = root.pathQueue[0];
            var dx = target.x - root.currentX;
            var dy = target.y - root.currentY;
            var dist = Math.hypot(dx, dy);

            if (dist < 2.5) {
                root.currentX = target.x;
                root.currentY = target.y;
                root.pathQueue.shift();
                if (root.pathQueue.length === 0) {
                    root.isMoving = false;
                    root.currentFrame = 0;
                    root.facingDirection = root.targetFacingDir;
                }
                return;
            }

            root.isMoving = true;
            var step = root.moveSpeed * dt;
            if (step > dist) step = dist;

            root.currentX += (dx / dist) * step;
            root.currentY += (dy / dist) * step;

            if (Math.abs(dx) > Math.abs(dy)) {
                root.facingDirection = (dx > 0) ? 2 : 1;
            } else {
                root.facingDirection = (dy > 0) ? 0 : 3;
            }
        }
    }

    function fleeFrom(fx, fy) {
        var safeSpots = [
            { x: 258, y: 204 }, { x: 96, y: 280 }, { x: 390, y: 552 },
            { x: 430, y: 224 }, { x: 156, y: 56 }, { x: 390, y: 512 }, { x: 700, y: 222 }
        ];
        safeSpots.sort(function(a, b) {
            return Math.hypot(b.x - fx, b.y - fy) - Math.hypot(a.x - fx, a.y - fy);
        });
        root.isPanicking = true;
        panicTimer.restart();
        var fireZones = (root.parent && root.parent.activeFireZones) ? root.parent.activeFireZones : [];
        for (var i = 0; i < safeSpots.length; i++) {
            var p = (fireZones && fireZones.length > 0)
                ? SimEngine.computeFireSafePath(VillageData, root.currentX, root.currentY, safeSpots[i].x, safeSpots[i].y, fireZones, -1)
                : VillageData.getPath({ x: root.currentX, y: root.currentY }, safeSpots[i]);
            if (p && p.length > 0) {
                root.navigateTo(p);
                root.isMoving = true;
                return;
            }
        }
        // All routes blocked by fire — stop safely and stay alerted instead of crossing flames/walls!
        root.pathQueue = [];
        root.isMoving = false;
        root.currentFrame = 0;
    }

    Timer {
        id: panicTimer
        interval: 4500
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

    // Autonomous wandering between warm sunspots and porches
    Timer {
        id: catRoamTimer
        interval: 12000 + Math.floor(Math.random() * 8000)
        running: root.simRunning && !root.isPanicking && (!root._parentEco || root.inViewport)
        repeat: true
        onTriggered: {
            if (!root.simRunning || root.isMoving || root.isSleeping) return;

            // When raining or dark: curl up indoors beside the tavern hearth or bakery oven
            if (root.shouldShelter) {
                var nightSpot = root.chosenWarmSpot || { x: 156, y: 56 };
                var dNight = Math.hypot(nightSpot.x - root.currentX, nightSpot.y - root.currentY);
                if (dNight > 6) {
                    root.targetFacingDir = 0;
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, nightSpot));
                } else {
                    root.isMoving = false;
                    root.currentFrame = 0;
                    root.facingDirection = 0;
                }
                return;
            }

            // Daytime sunny lounging spots
            var sunSpots = [
                { x: 258, y: 204, dir: 1 }, // Fountain plaza sunbeam (east)
                { x: 202, y: 204, dir: 2 }, // Fountain plaza edge (west)
                { x: 230, y: 142, dir: 0 }, // Tavern doorstep
                { x: 96,  y: 280, dir: 3 }, // Herbalist porch lavender pots
                { x: 390, y: 552, dir: 0 }, // Bakery doorstep (smells like warm bread)
                { x: 430, y: 224, dir: 0 }  // Center cabin porch
            ];

            var spot = sunSpots[Math.floor(Math.random() * sunSpots.length)];
            root.targetFacingDir = spot.dir;
            var p = VillageData.getPath({ x: root.currentX, y: root.currentY }, spot);
            if (p && p.length > 0) {
                root.navigateTo(p);
            }
        }
    }

    // Hover tooltip
    Rectangle {
        id: catTooltip
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: catText.implicitWidth + 8
        height: catText.implicitHeight + 4
        radius: 3
        color: "#dd1b140e"
        border.width: 1
        border.color: "#d88c3a"
        opacity: catMouse.containsMouse ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: catText
            anchors.centerIn: parent
            text: root.catName + (root.isSleeping ? " · Napping" : (root.shouldShelter ? " · Indoors" : ""))
            color: "#ffdba4"
            font.family: Theme.font
            font.pixelSize: 9
            font.bold: true
        }
    }

    MouseArea {
        id: catMouse
        anchors.fill: parent
        anchors.margins: -4
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.PointingHandCursor
        onClicked: function(mouse) {
            mouse.accepted = true;
            root.catClicked(root.currentX, root.currentY);
        }
    }

    function navigateTo(waypoints) {
        if (!waypoints || waypoints.length === 0) return;
        root.pathQueue = waypoints.slice();
    }

    function setLocation(x, y, dir) {
        root.pathQueue = [];
        root.isMoving = false;
        root.currentFrame = 0;
        root.currentX = x;
        root.currentY = y;
        if (dir !== undefined) {
            root.facingDirection = dir;
            root.targetFacingDir = dir;
        }
    }
}
