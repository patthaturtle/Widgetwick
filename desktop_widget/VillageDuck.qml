import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    property string duckName: "Pip"
    property string duckRole: "Mallard Duck"
    property string spriteSource: Config.assetUrl("duck_mallard.png")
    property real currentX: 450
    property real currentY: 55
    property real targetX: 450
    property real targetY: 55
    property int facingDirection: 2 // 0: down, 1: left, 2: right, 3: up
    property int currentFrame: 0    // 0: float, 1: paddle A, 2: paddle B
    property bool isSwimming: false
    property bool isPanicking: false
    property bool isChasingCrumbs: false
    property bool showHappyHeart: false
    property var eatCrumbsFn: null
    property bool simRunning: true
    readonly property bool _parentEco: !!(root.parent && root.parent.ecoActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 72)
            && root.currentX <= (root.parent.viewRight + 72)
            && root.currentY >= (root.parent.viewTop - 72)
            && root.currentY <= (root.parent.viewBottom + 72))
    property int currentHour: (new Date()).getHours()
    property bool isRaining: false
    property real swimSpeed: 14.0 // pixels/sec
    property real shelterX: 432
    property real shelterY: 38

    readonly property bool isSleeping: !isPanicking && (currentHour >= 22 || currentHour < 6)
    readonly property bool shouldShelter: isRaining || currentHour >= 19 || currentHour < 6

    function fleeFrom(fx, fy) {
        var dx = root.currentX - fx;
        var dy = root.currentY - fy;
        var len = Math.max(1.0, Math.hypot(dx, dy));
        root.isChasingCrumbs = false;
        root.targetX = Math.max(385, Math.min(760, root.currentX + (dx / len) * 110));
        root.targetY = Math.max(22, Math.min(102, root.currentY + (dy / len) * 38));
        root.isPanicking = true;
        root.isSwimming = true;
        root.currentFrame = 1;
        panicTimer.restart();
    }

    function swimToBreadcrumbs(tx, ty) {
        if (root.isSleeping) return;
        root.targetX = Math.max(385, Math.min(760, tx));
        root.targetY = Math.max(22, Math.min(102, ty));
        root.isChasingCrumbs = true;
        root.isSwimming = true;
        root.currentFrame = 1;
    }

    onShouldShelterChanged: {
        if (root.shouldShelter) {
            root.targetX = root.shelterX;
            root.targetY = root.shelterY;
            root.isSwimming = true;
            root.currentFrame = 1;
        }
    }

    Component.onCompleted: {
        if (root.shouldShelter) {
            root.currentX = root.shelterX;
            root.currentY = root.shelterY;
            root.targetX = root.shelterX;
            root.targetY = root.shelterY;
        }
    }

    signal duckClicked(string name, string role, real sceneX, real sceneY)

    x: currentX - width / 2
    y: currentY - height / 2
    width: 18
    height: 18
    z: Math.round(currentY)

    property int bobStep: 0

    // Lightweight stepped bob & ripple pulse (avoids forcing 60 FPS GPU repaints of the whole village!)
    Timer {
        id: bobTimer
        interval: 260
        running: root.simRunning
        repeat: true
        onTriggered: root.bobStep = (root.bobStep + 1) % 8
    }

    // Soft gentle water ripple ellipse beneath duck
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: -1
        width: root.isSwimming ? 16 : 13
        height: 6
        radius: 3
        color: "#20ffffff"
        border.width: 1
        border.color: "#35a0d8ef"
        scale: [0.92, 0.98, 1.06, 1.13, 1.15, 1.09, 1.01, 0.94][root.bobStep]
    }

    // 16x16 Pixel Sprite Frame from 48x64 Sheet
    Item {
        id: spriteBox
        width: 16
        height: 16
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.verticalCenter: parent.verticalCenter
        anchors.verticalCenterOffset: root.isSwimming ? 0 : [0, -1, -1, 0, 1, 1, 0, 0][root.bobStep]
        clip: true
        scale: Config.VILLAGER_SCALE

        Image {
            id: spriteSheet
            source: root.spriteSource
            smooth: false // Nearest-neighbor pixel art
            fillMode: Image.Pad
            // 3 columns * 16px
            x: -root.currentFrame * 16
            // 4 rows * 16px
            y: -root.facingDirection * 16
        }
    }

    // Sleepy "z Z z" indicator at night
    Item {
        id: sleepZ
        visible: root.isSleeping
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 1
        z: 10

        Text {
            text: "z Z z"
            color: "#b0d2f0"
            font.family: Theme.font
            font.pixelSize: 8
            font.bold: true
            y: (root.simRunning && root.isSleeping && root.parent && root.parent.simTime !== undefined)
                ? (-2.0 + 2.0 * Math.cos(root.parent.simTime * 1.848))
                : 0
            opacity: (root.simRunning && root.isSleeping && root.parent && root.parent.simTime !== undefined)
                ? (0.575 - 0.275 * Math.cos(root.parent.simTime * 1.848))
                : 0.3
        }
    }

    // Paddle animation while swimming
    Timer {
        id: paddleTimer
        interval: 220
        running: root.simRunning && root.inViewport && root.isSwimming && !root.isSleeping
        repeat: true
        onTriggered: {
            root.currentFrame = (root.currentFrame === 1) ? 2 : 1;
        }
    }

    // Happy heart emote when duck gobbles breadcrumbs
    Text {
        visible: root.showHappyHeart
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        text: "♥"
        color: "#ff9eb2"
        font.pixelSize: 9
        font.bold: true
        z: 12
    }

    Timer {
        id: happyHeartTimer
        interval: 1500
        repeat: false
        onTriggered: root.showHappyHeart = false
    }

    // Smooth swim position update (shared world clock)
    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning || !root.isSwimming) return;
            if (root._parentEco && !root.inViewport && !root.isPanicking && !root.isChasingCrumbs) return;
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);

            if (root.isChasingCrumbs && root.eatCrumbsFn && dist < 24.0) {
                var eatenNow = root.eatCrumbsFn(root.currentX, root.currentY, 18.0);
                if (eatenNow > 0) {
                    root.showHappyHeart = true;
                    happyHeartTimer.restart();
                }
            }

            if (dist < 2.0) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                if (root.isChasingCrumbs && root.eatCrumbsFn) {
                    var eatenAtTarget = root.eatCrumbsFn(root.currentX, root.currentY, 24.0);
                    if (eatenAtTarget > 0) {
                        root.showHappyHeart = true;
                        happyHeartTimer.restart();
                    }
                }
                root.isChasingCrumbs = false;
                root.isSwimming = false;
                root.currentFrame = 0;
                return;
            }

            var activeSpeed = root.isPanicking ? 32.0 : (root.isChasingCrumbs ? Math.max(28.0, root.swimSpeed * 2.0) : root.swimSpeed);
            var step = activeSpeed * dt;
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

    // Lake paddling roaming timer
    Timer {
        id: lakeRoamTimer
        interval: 7000 + Math.floor(Math.random() * 8000)
        running: root.simRunning && !root.isPanicking && (!root._parentEco || root.inViewport)
        repeat: true
        onTriggered: {
            if (!root.simRunning || root.isSwimming) return;

            // When raining or dark: rest tucked in the sheltered northern reeds
            if (root.shouldShelter) {
                var ds = Math.hypot(root.shelterX - root.currentX, root.shelterY - root.currentY);
                if (ds > 8) {
                    root.targetX = root.shelterX;
                    root.targetY = root.shelterY;
                    root.isSwimming = true;
                    root.currentFrame = 1;
                } else {
                    root.currentFrame = 0;
                }
                return;
            }

            // Pick a new serene lake spot: lake water is x: 410..635, y: 35..85
            var nx = 410 + Math.random() * 220;
            var ny = 36 + Math.random() * 50;

            root.targetX = nx;
            root.targetY = ny;
            root.isSwimming = true;
            root.currentFrame = 1;
        }
    }

    // Hover tooltip
    Rectangle {
        id: duckTooltip
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: duckText.implicitWidth + 8
        height: duckText.implicitHeight + 4
        radius: 3
        color: "#dd142028"
        border.width: 1
        border.color: "#40a0d8"
        opacity: duckMouse.containsMouse ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: duckText
            anchors.centerIn: parent
            text: root.duckName + " (" + root.duckRole + ")" + (root.isSleeping ? " · Asleep in Reeds" : (root.shouldShelter ? " · Sheltering in Reeds" : ""))
            color: "#d0f0ff"
            font.family: Theme.font
            font.pixelSize: 9
            font.bold: true
        }
    }

    MouseArea {
        id: duckMouse
        anchors.fill: parent
        anchors.margins: -4
        hoverEnabled: true
        acceptedButtons: Qt.NoButton
        cursorShape: Qt.ArrowCursor
    }
}
