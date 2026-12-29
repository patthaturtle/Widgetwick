import QtQuick
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    property var tripData: null
    property var travelService: null
    property var entryPoint: ({ x: 626, y: -8 })
    property var tradeSpots: []
    property var pathFn: null
    property string originLabel: "Neighboring Valley"
    property bool simRunning: true
    property bool isDeparting: false

    property real currentX: entryPoint ? entryPoint.x : 626
    property real currentY: entryPoint ? entryPoint.y : -8
    property int facingDirection: 0
    property int targetFacingDir: 0
    property int currentFrame: 1
    property bool isMoving: false
    property var pathQueue: []
    property real moveSpeed: 38.0
    property int spotIdx: 0

    signal visitorClicked(var trip, real sx, real sy)
    signal visitorTradeChatter(var trip, real sx, real sy)
    signal visitorDeparted(var trip)

    readonly property int frameW: (root.tripData && root.tripData.frameW) ? root.tripData.frameW : 16
    readonly property int frameH: (root.tripData && root.tripData.frameH) ? root.tripData.frameH : 20

    x: currentX - width / 2
    y: currentY - height + 4
    width: Math.round(frameW * 1.25)
    height: Math.round(frameH * 1.25)
    z: Math.round(currentY)

    function navigateToPoint(destPt, dir) {
        if (!destPt) return;
        root.targetFacingDir = (dir !== undefined) ? dir : 0;
        if (typeof root.pathFn === "function") {
            var pts = root.pathFn({ x: root.currentX, y: root.currentY }, destPt);
            if (pts && pts.length > 0) {
                root.pathQueue = pts.slice();
                return;
            }
        }
        root.pathQueue = [{ x: destPt.x, y: destPt.y }];
    }

    function beginDeparture() {
        if (root.isDeparting || !root.entryPoint) return;
        root.isDeparting = true;
        root.navigateToPoint(root.entryPoint, 0);
    }

    Connections {
        target: root.travelService
        function onTripDeparting(origin, vid) {
            if (root.tripData && root.tripData.origin === origin && root.tripData.id === vid) {
                root.beginDeparture();
            }
        }
    }

    Component.onCompleted: {
        if (entryPoint) {
            currentX = entryPoint.x;
            currentY = entryPoint.y;
        }
        if (tripData && tripData.departing) {
            beginDeparture();
            return;
        }
        if (tradeSpots && tradeSpots.length > 0) {
            spotIdx = Math.floor(Math.random() * tradeSpots.length);
            var sp = tradeSpots[spotIdx];
            navigateToPoint(sp, sp.dir);
        }
    }

    // Soft shadow + subtle golden trade-pack marker
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: 14
        height: 5
        radius: 3
        color: "#26000000"
    }

    Item {
        width: root.frameW
        height: root.frameH
        anchors.centerIn: parent
        clip: true
        scale: 1.25
        transformOrigin: Item.Bottom

        Image {
            source: root.tripData ? root.tripData.sprite : ""
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * root.frameW
            y: -root.facingDirection * root.frameH
        }
    }

    // Tiny golden trade-coin sparkle badge above head when hovering
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 3
        width: vLabel.implicitWidth + 10
        height: vLabel.implicitHeight + 4
        radius: 4
        color: "#ee1a140e"
        border.width: 1
        border.color: "#d8b464"
        visible: vHover.containsMouse
        z: 1800

        Text {
            id: vLabel
            anchors.centerIn: parent
            text: root.tripData ? (root.tripData.name + " · " + root.tripData.role + " (" + root.originLabel + ")") : ""
            color: "#fff2cf"
            font.family: Theme.font
            font.pixelSize: 8
            font.bold: true
        }
    }

    property int stepToggle: 0
    property real _animAccum: 0

    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            if (root.isMoving) {
                root._animAccum += dt;
                if (root._animAccum >= 0.18) {
                    root._animAccum -= 0.18;
                    if (root._animAccum >= 0.18) root._animAccum = 0;
                    root.stepToggle = (root.stepToggle + 1) % 4;
                    root.currentFrame = (root.stepToggle === 0) ? 0 : ((root.stepToggle === 2) ? 2 : 1);
                }
            } else {
                root._animAccum = 0;
            }
            if (root.pathQueue.length === 0) return;
            if (root.pathQueue.length === 0) {
                root.isMoving = false;
                root.currentFrame = 1;
                return;
            }
            root.isMoving = true;
            var wp = root.pathQueue[0];
            var dx = wp.x - root.currentX;
            var dy = wp.y - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 2.4) {
                root.currentX = wp.x;
                root.currentY = wp.y;
                root.pathQueue.shift();
                if (root.pathQueue.length === 0) {
                    root.isMoving = false;
                    root.currentFrame = 1;
                    root.facingDirection = root.targetFacingDir;
                    if (root.isDeparting && root.tripData) {
                        root.visitorDeparted(root.tripData);
                    }
                }
                return;
            }
            var step = Math.min(dist, root.moveSpeed * dt);
            root.currentX += (dx / dist) * step;
            root.currentY += (dy / dist) * step;
            if (Math.abs(dx) > Math.abs(dy)) root.facingDirection = (dx > 0) ? 2 : 1;
            else root.facingDirection = (dy > 0) ? 0 : 3;
        }
    }

    // Prolonged road-roaming loop: stroll calmly between roads & plazas until departing
    Timer {
        interval: 12000 + Math.floor(Math.random() * 8000)
        running: root.simRunning && !root.isMoving && !root.isDeparting
        repeat: true
        onTriggered: {
            if (root.isDeparting || !root.tripData || !root.tradeSpots || root.tradeSpots.length === 0) return;
            if (root.tripData.departing) {
                root.beginDeparture();
                return;
            }
            if (Math.random() < 0.35) {
                root.visitorTradeChatter(root.tripData, root.currentX, root.currentY);
            }
            root.spotIdx = (root.spotIdx + 1) % root.tradeSpots.length;
            var sp = root.tradeSpots[root.spotIdx];
            root.navigateToPoint(sp, sp.dir);
        }
    }

    MouseArea {
        id: vHover
        anchors.fill: parent
        anchors.margins: -6
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            if (root.tripData) root.visitorClicked(root.tripData, root.currentX, root.currentY);
        }
    }
}
