import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    property string sheepName: "Woolly"
    property real minX: 266
    property real maxX: 482
    property real minY: 712
    property real maxY: 756
    property real currentX: 330
    property real currentY: 742
    property real targetX: 330
    property real targetY: 742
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
    property int flockIndex: 0
    property real moveSpeed: isPanicking ? 32.0 : (isMigrating ? 22.0 : 12.0)
    property var pathQueue: []

    readonly property bool isMeadowHours: (currentHour >= 9 && currentHour < 17)
    readonly property bool isMigrating: (pathQueue.length > 0)
    readonly property bool isDark: (currentHour >= 19 || currentHour < 6)
    readonly property bool isSleeping: (currentHour >= 22 || currentHour < 6)
    readonly property bool shouldShelter: isRaining || isDark
    readonly property bool isSettledSheltered: shouldShelter && !isMigrating
    readonly property bool isSettledAsleep: isSleeping && !isMigrating

    readonly property var barnSleepSpots: [
        { x: 124, y: 718 }, { x: 144, y: 720 }, { x: 166, y: 718 }, { x: 186, y: 720 },
        { x: 126, y: 734 }, { x: 146, y: 736 }, { x: 168, y: 734 }, { x: 186, y: 736 }
    ]

    onShouldShelterChanged: {
        updateGrazingZone(true);
    }

    // Dynamic bounds: Daytime Center-Left Grassland (54..252, 462..546) | Evening South Pasture (266..482, 712..756) | Rain/Night Warm Barn (120..192, 714..740)
    onIsMeadowHoursChanged: {
        if (!root.shouldShelter) {
            updateGrazingZone(true);
        }
    }

    Component.onCompleted: {
        updateGrazingZone(false);
    }

    function updateGrazingZone(shouldDrive) {
        if (root.shouldShelter) {
            var bs = root.barnSleepSpots[root.flockIndex % root.barnSleepSpots.length];
            root.minX = 120;
            root.maxX = 192;
            root.minY = 714;
            root.maxY = 740;
            if (shouldDrive) {
                if (root.currentY < 620) {
                    // Walking down from daytime Center-Left Grassland into Warm Livestock Barn!
                    root.pathQueue = [
                        { x: 272, y: 530 },
                        { x: 272, y: 660 },
                        { x: 224, y: 660 },
                        { x: 248, y: 734 },
                        { x: 206, y: 732 },
                        { x: bs.x, y: bs.y }
                    ];
                } else {
                    // Walk cleanly out South Pasture West Gate across Shepherd's Lane into the Warm Livestock Barn!
                    root.pathQueue = [
                        { x: 282, y: 746 },
                        { x: 248, y: 734 },
                        { x: 206, y: 732 },
                        { x: bs.x, y: bs.y }
                    ];
                }
                root.targetX = root.pathQueue[0].x;
                root.targetY = root.pathQueue[0].y;
                root.isMoving = true;
            } else {
                root.currentX = bs.x;
                root.currentY = bs.y;
                root.targetX = bs.x;
                root.targetY = bs.y;
                root.facingDirection = 0;
                root.isMoving = false;
                root.currentFrame = 0;
            }
            return;
        }
        if (root.isMeadowHours) {
            root.minX = 54;
            root.maxX = 250;
            root.minY = 464;
            root.maxY = 546;
            var destX = 72 + (root.flockIndex % 4) * 44;
            var destY = 482 + Math.floor(root.flockIndex / 4) * 34;
            if (shouldDrive) {
                // Transhumance drive out South Pasture West Gate -> South Meadow Lane -> Mid-West Ave
                root.pathQueue = [
                    { x: 248, y: 728 },
                    { x: 224, y: 660 },
                    { x: 272, y: 660 },
                    { x: 272, y: 530 },
                    { x: destX, y: destY }
                ];
                root.targetX = root.pathQueue[0].x;
                root.targetY = root.pathQueue[0].y;
                root.isMoving = true;
            } else {
                root.currentX = destX;
                root.currentY = destY;
                root.targetX = destX;
                root.targetY = destY;
            }
        } else {
            root.minX = 266;
            root.maxX = 482;
            root.minY = 714;
            root.maxY = 758;
            var openHomeSpots = [
                { x: 326, y: 726 }, { x: 344, y: 746 }, { x: 282, y: 748 }, { x: 388, y: 748 },
                { x: 440, y: 726 }, { x: 438, y: 750 }, { x: 312, y: 754 }, { x: 472, y: 752 }
            ];
            var hs = openHomeSpots[root.flockIndex % openHomeSpots.length];
            var homeX = hs.x;
            var homeY = hs.y;
            if (shouldDrive) {
                if (root.currentX < 230 && root.currentY > 680) {
                    // Dawn walk out of the Warm Livestock Barn back into South Pasture!
                    root.pathQueue = [
                        { x: 206, y: 732 },
                        { x: 248, y: 734 },
                        { x: 282, y: 746 },
                        { x: homeX, y: homeY }
                    ];
                } else {
                    // Late-afternoon drive back via Mid-West Ave -> South Meadow Lane -> South Pasture West Gate
                    root.pathQueue = [
                        { x: 272, y: 530 },
                        { x: 272, y: 660 },
                        { x: 224, y: 660 },
                        { x: 248, y: 738 },
                        { x: 282, y: 746 },
                        { x: homeX, y: homeY }
                    ];
                }
                root.targetX = root.pathQueue[0].x;
                root.targetY = root.pathQueue[0].y;
                root.isMoving = true;
            } else {
                root.currentX = homeX;
                root.currentY = homeY;
                root.targetX = homeX;
                root.targetY = homeY;
            }
        }
    }

    // Solid obstacles inside South Sheep Pasture (Water Trough, Shelter/Hay Feeder, Washing Tub & Hay Bales)
    readonly property var penObstacles: [
        { x1: 258, y1: 704, x2: 306, y2: 733 }, // Water trough
        { x1: 358, y1: 694, x2: 426, y2: 731 }, // Shelter & hay feeder
        { x1: 460, y1: 704, x2: 528, y2: 742 }  // Washing tub & hay bales stack
    ]

    function isBlockedInPen(px, py) {
        for (var i = 0; i < root.penObstacles.length; i++) {
            var ob = root.penObstacles[i];
            if (px >= ob.x1 && px <= ob.x2 && py >= ob.y1 && py <= ob.y2) return true;
        }
        return false;
    }

    function segmentHitsObstacle(x1, y1, x2, y2) {
        for (var s = 1; s <= 10; s++) {
            var u = s / 10.0;
            if (root.isBlockedInPen(x1 + (x2 - x1) * u, y1 + (y2 - y1) * u)) return true;
        }
        return false;
    }

    signal sheepClicked(string name, real sceneX, real sceneY)

    x: currentX - width / 2
    y: currentY - height + 3
    width: 16
    height: 20
    z: Math.round(currentY)

    // Soft grounded shadow
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: 13
        height: 4
        radius: 2
        color: "#28000000"
    }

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
            source: Config.assetUrl("animal_sheep.png")
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * 16
            y: -root.facingDirection * 20
        }
    }

    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            var vis = root.inViewport;
            if (root._parentEco && !vis && !root.isPanicking && !root.isMigrating) return;
            if (!root.isMoving) {
                root._animAccum = 0;
                return;
            }
            if (vis) {
                root._animAccum += dt;
                if (root._animAccum >= 0.22) {
                    root._animAccum -= 0.22;
                    if (root._animAccum >= 0.22) root._animAccum = 0;
                    root.currentFrame = (root.currentFrame === 1) ? 2 : 1;
                }
            }
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 2.2) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                if (root.pathQueue.length > 0) {
                    root.pathQueue.shift();
                    if (root.pathQueue.length > 0) {
                        root.targetX = root.pathQueue[0].x;
                        root.targetY = root.pathQueue[0].y;
                        return;
                    }
                }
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
        root.isPanicking = true;
        panicTimer.restart();
        // Stay inside Warm Livestock Barn when sheltering
        if (root.shouldShelter) {
            var bdx = root.currentX - fx;
            var bdy = root.currentY - fy;
            var bLen = Math.max(1.0, Math.hypot(bdx, bdy));
            root.pathQueue = [];
            root.targetX = Math.max(120, Math.min(192, root.currentX + (bdx / bLen) * 32));
            root.targetY = Math.max(714, Math.min(740, root.currentY + (bdy / bLen) * 18));
            root.isMoving = true;
            return;
        }
        var dx = root.currentX - fx;
        var dy = root.currentY - fy;
        var len = Math.max(1.0, Math.hypot(dx, dy));
        var tx = Math.max(root.minX, Math.min(root.maxX, root.currentX + (dx / len) * (58 + Math.random() * 34)));
        var ty = Math.max(root.minY, Math.min(root.maxY, root.currentY + (dy / len) * (44 + Math.random() * 24)));
        if (root.minY >= 700) {
            if (root.isBlockedInPen(tx, ty)) {
                tx = (fx < (root.minX + root.maxX) * 0.5) ? root.maxX - 8 : root.minX + 8;
                ty = Math.min(root.maxY, 748);
            }
            // Route around trough, shelter & hay bales via the clear south lane (y=748)!
            if (root.segmentHitsObstacle(root.currentX, root.currentY, tx, ty)) {
                root.pathQueue = [
                    { x: root.currentX, y: 748 },
                    { x: tx, y: 748 },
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
        id: roamTimer
        interval: 4500 + Math.floor(Math.random() * 4500)
        running: root.simRunning && !root.shouldShelter && !root.isPanicking && (!root._parentEco || root.inViewport)
        repeat: true
        onTriggered: {
            if (root.isMoving || root.shouldShelter) return;
            var inPen = (root.minY >= 700);
            var tx = root.minX + Math.random() * (root.maxX - root.minX);
            var ty = root.minY + Math.random() * (root.maxY - root.minY);
            if (inPen) {
                for (var tries = 0; tries < 14 && root.isBlockedInPen(tx, ty); tries++) {
                    tx = root.minX + Math.random() * (root.maxX - root.minX);
                    ty = root.minY + Math.random() * (root.maxY - root.minY);
                }
                if (root.isBlockedInPen(tx, ty)) {
                    tx = 326 + Math.random() * 116;
                    ty = 744 + Math.random() * 12;
                }
                if (root.segmentHitsObstacle(root.currentX, root.currentY, tx, ty)) {
                    // Route cleanly around the south side of the trough, shelter & hay bales!
                    root.pathQueue = [
                        { x: root.currentX, y: 748 },
                        { x: tx, y: 748 },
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
            text: root.sheepName + (root.isSettledAsleep ? " · Asleep" : (root.isSettledSheltered ? " · Sheltering" : ""))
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
            root.sheepClicked(root.sheepName, root.currentX, root.currentY);
        }
    }
}
