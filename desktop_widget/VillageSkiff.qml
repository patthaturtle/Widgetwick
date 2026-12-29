import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    property string spriteSource: Config.assetUrl("prop_lake_skiff.png")
    property real dockX: 768
    property real dockY: 66
    property real currentX: 768
    property real currentY: 66
    property real targetX: 768
    property real targetY: 66
    property int skiffRow: 0 // 0: moored empty, 1: rowing left, 2: rowing right, 3: fishing
    property int currentFrame: 0
    property bool onExcursion: false
    property bool isRowing: false
    property bool simRunning: true
    property real moveSpeed: 22.0
    property int waypointIdx: 0
    // Strictly open-water route: circles NORTH of the wooden pier deck (y <= 24, well above PY0=42)
    property var waypoints: [
        { x: 768, y: 24, fishMs: 0 },     // Clear north of pier east edge
        { x: 622, y: 24, fishMs: 0 },     // Cross north of pier over open water
        { x: 615, y: 62, fishMs: 7000 },  // Fish open water west of pier
        { x: 505, y: 48, fishMs: 8500 },  // Fish mid-lake
        { x: 425, y: 74, fishMs: 8000 },  // Fish west cove (clear of tavern deck)
        { x: 560, y: 82, fishMs: 7000 },  // Fish south-central lake
        { x: 622, y: 24, fishMs: 0 },     // Return north of pier
        { x: 768, y: 24, fishMs: 0 },     // Clear east of pier
        { x: 768, y: 66, fishMs: 0 }      // Return to mooring beside east pier edge
    ]

    signal skiffClicked(real sceneX, real sceneY, bool active)
    signal excursionStarted()
    signal excursionFinished()

    x: currentX - width / 2
    y: currentY - height + 4
    width: 32
    height: 24
    z: Math.round(currentY)

    function startExcursion() {
        if (root.onExcursion) return;
        root.onExcursion = true;
        root.waypointIdx = 0;
        root.targetX = root.waypoints[0].x;
        root.targetY = root.waypoints[0].y;
        root.isRowing = true;
        root.skiffRow = (root.targetX < root.currentX) ? 1 : 2;
        root.excursionStarted();
    }

    function stopExcursion() {
        fishPauseTimer.stop();
        root.onExcursion = false;
        root.isRowing = false;
        root.currentX = root.dockX;
        root.currentY = root.dockY;
        root.targetX = root.dockX;
        root.targetY = root.dockY;
        root.skiffRow = 0;
        root.currentFrame = 0;
        root.excursionFinished();
    }

    Item {
        id: spriteBox
        width: 32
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
            x: -root.currentFrame * 32
            y: -root.skiffRow * 24
        }
    }

    // Gentle water bobbing / rowing / casting frame animation
    Timer {
        id: animTimer
        interval: root.isRowing ? 240 : (root.onExcursion ? 420 : 760)
        running: root.simRunning
        repeat: true
        onTriggered: {
            root.currentFrame = (root.currentFrame + 1) % 3;
        }
    }

    // Fishing pause timer at open-lake waypoints
    Timer {
        id: fishPauseTimer
        interval: 7500
        repeat: false
        onTriggered: {
            if (!root.onExcursion) return;
            root.waypointIdx += 1;
            if (root.waypointIdx >= root.waypoints.length) {
                root.stopExcursion();
                return;
            }
            var wp = root.waypoints[root.waypointIdx];
            root.targetX = wp.x;
            root.targetY = wp.y;
            root.isRowing = true;
            root.skiffRow = (root.targetX < root.currentX) ? 1 : 2;
        }
    }

    // Rowing movement across the lake (shared world clock)
    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning || !root.onExcursion || !root.isRowing) return;
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 2.2) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                var wp = root.waypoints[root.waypointIdx];
                if (!wp || root.waypointIdx >= root.waypoints.length - 1) {
                    root.isRowing = false;
                    root.stopExcursion();
                } else if (wp.fishMs <= 0) {
                    // Intermediate open-water transit waypoint (keep rowing around pier without stopping)
                    root.waypointIdx += 1;
                    var nextWp = root.waypoints[root.waypointIdx];
                    root.targetX = nextWp.x;
                    root.targetY = nextWp.y;
                    root.skiffRow = (root.targetX < root.currentX) ? 1 : 2;
                } else {
                    root.isRowing = false;
                    root.skiffRow = 3; // Gunnar casting bamboo fishing rod from skiff
                    fishPauseTimer.interval = wp.fishMs;
                    fishPauseTimer.restart();
                }
                return;
            }
            var step = root.moveSpeed * dt;
            if (step > dist) step = dist;
            root.currentX += (dx / dist) * step;
            root.currentY += (dy / dist) * step;
            root.skiffRow = (dx < 0) ? 1 : 2;
        }
    }

    MouseArea {
        anchors.fill: parent
        anchors.margins: -4
        cursorShape: Qt.PointingHandCursor
        onClicked: (mouse) => {
            mouse.accepted = true;
            root.skiffClicked(root.currentX, root.currentY - 14, root.onExcursion);
        }
    }
}
