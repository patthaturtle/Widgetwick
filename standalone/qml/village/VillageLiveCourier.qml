import QtQuick
import "VillageConfig.js" as Config

// Lantern messenger that trots in from the realm entry point when a watched Twitch/YouTube channel goes live.
// Uses the existing scout sprite at canonical Config.VILLAGER_SCALE with smooth: false.
Item {
    id: root

    property bool simRunning: true
    property var liveService: null
    property var bubbleItem: null
    property var entryPoint: ({ x: 616, y: 868 })
    property var targetPoint: ({ x: 246, y: 204 })
    property var pathFn: null
    property var pathQueue: []
    property string spriteSource: Config.assetUrl("villager_ragnar.png")
    property string courierTitle: "Herald"
    property int frameW: 16
    property int frameH: 20

    property bool active: false
    property bool departing: false
    property bool waitingAtPost: false
    property real currentX: entryPoint ? entryPoint.x : 616
    property real currentY: entryPoint ? entryPoint.y : 868
    property int facingDirection: 3
    property int stepFrame: 1
    property real _animAccum: 0
    property var pendingStream: null

    width: Math.round(root.frameW * Config.VILLAGER_SCALE)
    height: Math.round(root.frameH * Config.VILLAGER_SCALE)
    x: Math.round(currentX - width * 0.5)
    y: Math.round(currentY - height + 4)
    z: Math.round(currentY)
    visible: root.active

    function navigateToPoint(destPt) {
        if (!destPt) return;
        if (typeof root.pathFn === "function") {
            var pts = root.pathFn({ x: root.currentX, y: root.currentY }, destPt);
            if (pts && pts.length > 0) {
                root.pathQueue = pts.slice();
                return;
            }
        }
        root.pathQueue = [{ x: destPt.x, y: destPt.y }];
    }

    function _dispatch(info) {
        if (!info || !info.url) return;
        root.pendingStream = info;
        root.currentX = root.entryPoint ? root.entryPoint.x : 616;
        root.currentY = root.entryPoint ? root.entryPoint.y : 868;
        root.departing = false;
        root.waitingAtPost = false;
        root.active = true;
        root.navigateToPoint(root.targetPoint);
    }

    function _openStreamSafe(url) {
        var s = String(url || "");
        if (s.indexOf("https://www.twitch.tv/") === 0 || s.indexOf("https://www.youtube.com/watch?v=") === 0) {
            Qt.openUrlExternally(s);
        }
    }

    function _showAlertBubble() {
        var info = root.pendingStream;
        if (!info || !root.bubbleItem) return;
        var headline = info.isConfirmedLive
            ? (info.channel + " is LIVE on " + info.platform + " — " + info.title)
            : ("New from " + info.channel + " (" + info.platform + "): " + info.title);
        var btn = info.isConfirmedLive ? "Watch Stream →" : "Open Video →";
        root.bubbleItem.showWithAction(
            root.courierTitle || "Herald",
            info.platform + " Dispatch",
            headline,
            root.currentX,
            root.currentY,
            btn,
            function() { root._openStreamSafe(info.url); },
            14000
        );
    }

    Connections {
        target: root.liveService
        function onStreamWentLive(info) { root._dispatch(info); }
    }

    // Soft ground shadow
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: 14
        height: 5
        radius: 3
        color: "#2c000000"
    }

    // Warm handheld lantern glow halo
    Rectangle {
        x: root.width - 5
        y: root.height * 0.45 - 6
        width: 14
        height: 14
        radius: 7
        color: "#44ffc966"
    }
    Rectangle {
        x: root.width - 1
        y: root.height * 0.45 - 1
        width: 3
        height: 3
        color: "#fff3c2"
    }

    Item {
        width: root.frameW
        height: root.frameH
        anchors.centerIn: parent
        clip: true
        scale: Config.VILLAGER_SCALE
        transformOrigin: Item.Bottom

        Image {
            source: root.spriteSource
            smooth: false
            fillMode: Image.Pad
            x: -root.stepFrame * root.frameW
            y: -root.facingDirection * root.frameH
        }
    }

    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            if (root.active && !root.waitingAtPost) {
                root._animAccum += dt;
                if (root._animAccum >= 0.16) {
                    root._animAccum -= 0.16;
                    if (root._animAccum >= 0.16) root._animAccum = 0;
                    root.stepFrame = (root.stepFrame + 1) % 3;
                }
            } else {
                root._animAccum = 0;
            }
            if (!(root.active && !root.waitingAtPost && root.pathQueue.length > 0)) return;
            var wp = root.pathQueue[0];
            var dx = wp.x - root.currentX;
            var dy = wp.y - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 3.0) {
                root.currentX = wp.x;
                root.currentY = wp.y;
                root.pathQueue.shift();
                if (root.pathQueue.length === 0) {
                    if (root.departing) {
                        root.active = false;
                        root.departing = false;
                        root.pendingStream = null;
                    } else {
                        root.waitingAtPost = true;
                        root.facingDirection = 0;
                        root.stepFrame = 1;
                        root._showAlertBubble();
                        departTimer.restart();
                    }
                }
                return;
            }
            var step = Math.min(dist, 58.0 * dt);
            root.currentX += (dx / dist) * step;
            root.currentY += (dy / dist) * step;
            if (Math.abs(dx) > Math.abs(dy)) root.facingDirection = dx > 0 ? 2 : 1;
            else root.facingDirection = dy > 0 ? 0 : 3;
        }
    }

    Timer {
        id: departTimer
        interval: 15000
        repeat: false
        onTriggered: {
            root.waitingAtPost = false;
            root.departing = true;
            root.navigateToPoint(root.entryPoint);
        }
    }

    MouseArea {
        anchors.fill: parent
        anchors.margins: -5
        cursorShape: Qt.PointingHandCursor
        onClicked: root._showAlertBubble()
    }
}
