import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons
import "ElvenData.js" as ElvenData

Item {
    id: root

    property string entName: "Fangornis"
    property string entRole: "Elder Oak Ent"
    property string spriteSource: Config.assetUrl("elven_ent_oak.png")
    property bool isJuvenile: false
    property real currentX: 754
    property real currentY: 496
    property int facingDirection: 0 // 0: down, 1: left, 2: right, 3: up
    property int currentFrame: 0    // 0: idle, 1: stepA, 2: stepB
    property int stridePhase: 0
    property real _animAccum: 0
    property bool isMoving: false
    property bool isPanicking: false
    property bool inEvent: false
    property bool simRunning: true
    readonly property bool _parentEco: !!(root.parent && root.parent.ecoActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 88)
            && root.currentX <= (root.parent.viewRight + 88)
            && root.currentY >= (root.parent.viewTop - 88)
            && root.currentY <= (root.parent.viewBottom + 88))
    property real moveSpeed: isPanicking ? 24.0 : (isJuvenile ? 15.0 : 10.2)
    property var patrolNodes: []
    property var meadowPoints: []   // Open-grassland roam points (off roads!)
    property var quotes: ["Hoom, hom... The forest sings softly today."]
    property var waypoints: []
    property string lastNodeKey: ""
    property int lastMeadowIdx: -1

    // Occasional Forest-Edge Visitor mode (emerges slowly between border trees, lingers, then drifts back)
    property bool isEdgeVisitor: false
    property string edgePhase: "hidden" // "hidden" | "emerging" | "lingering" | "strolling" | "retreating"
    property int activeNookIndex: -1
    property var activeNook: null
    property real edgeOpacity: isEdgeVisitor ? 0.0 : 1.0

    signal entClicked(string name, string role, string quote, real sceneX, real sceneY)

    x: currentX - width / 2
    y: currentY - height + 3
    width: 32
    height: 36
    z: Math.round(currentY)
    opacity: isEdgeVisitor ? edgeOpacity : 1.0
    visible: !isEdgeVisitor || opacity > 0.01

    Behavior on opacity {
        NumberAnimation { duration: 1700; easing.type: Easing.InOutQuad }
    }

    function goToPoint(tx, ty) {
        root.waypoints = [{ x: tx, y: ty }];
        root.isMoving = true;
    }

    function goToNode(nodeKey) {
        var dest = ElvenData.NODES[nodeKey];
        if (!dest) return;
        var path = ElvenData.getPath({ x: root.currentX, y: root.currentY }, dest);
        if (path && path.length > 0) {
            root.lastNodeKey = nodeKey;
            root.waypoints = path;
            root.isMoving = true;
        }
    }

    function faceTowards(tx, ty) {
        var dx = tx - root.currentX;
        var dy = ty - root.currentY;
        if (Math.abs(dx) >= Math.abs(dy)) root.facingDirection = (dx > 0) ? 2 : 1;
        else root.facingDirection = (dy > 0) ? 0 : 3;
    }

    function startEdgeVisit(nookIdx, nook, name, role, sprite, juvenile, quoteList) {
        if (!nook) return;
        edgeStayTimer.stop();
        root.activeNookIndex = nookIdx;
        root.activeNook = nook;
        root.entName = name;
        root.entRole = role;
        root.spriteSource = sprite;
        root.isJuvenile = !!juvenile;
        root.moveSpeed = juvenile ? 13.5 : 8.8;
        root.quotes = quoteList;
        root.currentX = nook.hidden.x;
        root.currentY = nook.hidden.y;
        root.currentFrame = 0;
        root.edgePhase = "emerging";
        root.edgeOpacity = 1.0;
        root.waypoints = [{ x: nook.peek.x, y: nook.peek.y }];
        root.isMoving = true;
    }

    function fleeFrom(fx, fy) {
        if (root.isEdgeVisitor && root.edgePhase === "hidden") return;
        root.faceTowards(fx, fy);
        root.isPanicking = true;
        panicTimer.restart();
        // Only move to verified meadowPoints or road-routed patrolNodes — never invent off-grid coordinates!
        if (root.meadowPoints && root.meadowPoints.length > 0) {
            var best = null;
            var bestD = -1;
            for (var i = 0; i < root.meadowPoints.length; i++) {
                var pt = root.meadowPoints[i];
                var d = Math.hypot(pt.x - fx, pt.y - fy);
                if (d > bestD) { bestD = d; best = pt; }
            }
            if (best) {
                root.waypoints = [{ x: best.x, y: best.y }];
                root.isMoving = true;
                return;
            }
        }
        if (root.patrolNodes && root.patrolNodes.length > 0) {
            var bestKey = "";
            var bestNodeD = -1;
            for (var j = 0; j < root.patrolNodes.length; j++) {
                var k = root.patrolNodes[j];
                var nd = ElvenData.NODES[k];
                if (!nd) continue;
                var ndD = Math.hypot(nd.x - fx, nd.y - fy);
                if (ndD > bestNodeD) { bestNodeD = ndD; bestKey = k; }
            }
            if (bestKey.length > 0) {
                root.goToNode(bestKey);
            }
        }
    }

    function pickNextDestination() {
        if (root.isEdgeVisitor) return;
        // 1. Prefer open-grassland meadow roaming (direct gentle strolls across grass, staying off villager roads!)
        if (root.meadowPoints && root.meadowPoints.length > 0) {
            var mCands = [];
            for (var m = 0; m < root.meadowPoints.length; m++) {
                if (m !== root.lastMeadowIdx) mCands.push(m);
            }
            if (mCands.length === 0) mCands.push(0);
            var nextIdx = mCands[Math.floor(Math.random() * mCands.length)];
            var pt = root.meadowPoints[nextIdx];
            root.lastMeadowIdx = nextIdx;
            // Subtle organic grass jitter (±6px) so root-steps feel natural and alive
            var jx = pt.x + (Math.random() * 12 - 6);
            var jy = pt.y + (Math.random() * 10 - 5);
            root.waypoints = [{ x: jx, y: jy }];
            root.isMoving = true;
            return;
        }
        // 2. Fallback node patrol
        if (!root.patrolNodes || root.patrolNodes.length === 0) return;
        var candidates = [];
        for (var i = 0; i < root.patrolNodes.length; i++) {
            var k = root.patrolNodes[i];
            if (k !== root.lastNodeKey && ElvenData.NODES[k]) candidates.push(k);
        }
        if (candidates.length === 0) candidates = root.patrolNodes;
        var nextKey = candidates[Math.floor(Math.random() * candidates.length)];
        var dest = ElvenData.NODES[nextKey];
        if (!dest) return;

        var path = ElvenData.getPath({ x: root.currentX, y: root.currentY }, dest);
        if (path && path.length > 0) {
            root.lastNodeKey = nextKey;
            root.waypoints = path;
            root.isMoving = true;
        }
    }

    // Grounded woodland shadow beneath root-feet
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: root.isJuvenile ? 16 : 22
        height: root.isJuvenile ? 5 : 6
        radius: 3
        color: "#36000000"
    }

    Item {
        id: spriteBox
        width: 32
        height: 36
        anchors.centerIn: parent
        clip: true

        Image {
            id: spriteSheet
            source: root.spriteSource
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * 32
            y: -root.facingDirection * 36
        }
    }

    // Smooth path-following along verified mossy forest trails & bridges
    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            var vis = root.inViewport;
            if (root._parentEco && !vis && !root.isPanicking && !root.inEvent) return;
            if (!root.isMoving) {
                root._animAccum = 0;
                return;
            }
            if (vis) {
                var stepInterval = root.isJuvenile ? 0.185 : 0.26;
                root._animAccum += dt;
                if (root._animAccum >= stepInterval) {
                    root._animAccum -= stepInterval;
                    if (root._animAccum >= stepInterval) root._animAccum = 0;
                    var seq = [1, 0, 2, 0];
                    root.stridePhase = (root.stridePhase + 1) % 4;
                    root.currentFrame = seq[root.stridePhase];
                }
            }
            if (!root.waypoints || root.waypoints.length === 0) {
                root.isMoving = false;
                root.currentFrame = 0;
                root.facingDirection = 0;
                return;
            }
            var tgt = root.waypoints[0];
            var dx = tgt.x - root.currentX;
            var dy = tgt.y - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 2.2) {
                root.currentX = tgt.x;
                root.currentY = tgt.y;
                root.waypoints.shift();
                if (root.waypoints.length === 0) {
                    root.isMoving = false;
                    root.currentFrame = 0;
                    if (root.isEdgeVisitor) {
                        if (root.edgePhase === "emerging") {
                            root.edgePhase = "lingering";
                            root.faceTowards(768, 432); // Gaze calmly into the valley glade
                            edgeStayTimer.interval = 16000 + Math.floor(Math.random() * 14000);
                            edgeStayTimer.restart();
                        } else if (root.edgePhase === "strolling") {
                            root.edgePhase = "lingering_2";
                            root.faceTowards(768, 432);
                            edgeStayTimer.interval = 12000 + Math.floor(Math.random() * 12000);
                            edgeStayTimer.restart();
                        } else if (root.edgePhase === "retreating") {
                            root.edgePhase = "hidden";
                            root.activeNookIndex = -1;
                            root.activeNook = null;
                        }
                    } else {
                        // Face toward viewer or gently look around when pausing in a grassy meadow
                        root.facingDirection = (Math.random() < 0.65) ? 0 : root.facingDirection;
                    }
                }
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

    // Forest-Edge Visitor pause / tree-line stroll / retreat scheduler
    Timer {
        id: edgeStayTimer
        repeat: false
        onTriggered: {
            if (!root.isEdgeVisitor || !root.activeNook) return;
            if (root.edgePhase === "lingering" && root.activeNook.stroll && Math.random() < 0.65) {
                root.edgePhase = "strolling";
                root.waypoints = [{ x: root.activeNook.stroll.x, y: root.activeNook.stroll.y }];
                root.isMoving = true;
            } else {
                root.edgePhase = "retreating";
                root.edgeOpacity = 0.0;
                root.waypoints = [{ x: root.activeNook.hidden.x, y: root.activeNook.hidden.y }];
                root.isMoving = true;
            }
        }
    }

    Timer {
        id: panicTimer
        interval: 4600
        repeat: false
        onTriggered: root.isPanicking = false
    }

    Item {
        visible: root.isPanicking
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: root.isJuvenile ? -4 : 1
        width: 7
        height: 9
        z: 55
        Rectangle { x: 0; y: 0; width: 7; height: 9; color: "#e82b1e"; border.width: 1; border.color: "#fff4d8"; antialiasing: false }
        Rectangle { x: 3; y: 2; width: 1; height: 3; color: "#ffffff"; antialiasing: false }
        Rectangle { x: 3; y: 6; width: 1; height: 1; color: "#ffffff"; antialiasing: false }
    }

    // Unhurried ancient woodland roam cadence (peaceful pauses in the grass between slow strides)
    Timer {
        id: roamTimer
        interval: root.isJuvenile
            ? (7500 + Math.floor(Math.random() * 6500))
            : (13500 + Math.floor(Math.random() * 12500))
        running: root.simRunning && !root.isMoving && !root.inEvent && !root.isEdgeVisitor && !root.isPanicking
        repeat: true
        onTriggered: {
            roamTimer.interval = root.isJuvenile
                ? (7500 + Math.floor(Math.random() * 6500))
                : (13500 + Math.floor(Math.random() * 12500));
            if (!root.isMoving && !root.inEvent && !root.isEdgeVisitor) root.pickNextDestination();
        }
    }

    Component.onCompleted: {
        if (!root.isEdgeVisitor) {
            // Stagger initial meadow strolls so Ents don't all step at once
            initialDelay.interval = 2200 + Math.floor(Math.random() * 7500);
            initialDelay.start();
        }
    }

    Timer {
        id: initialDelay
        repeat: false
        onTriggered: {
            if (root.simRunning && !root.isMoving && !root.inEvent && !root.isEdgeVisitor) root.pickNextDestination();
        }
    }

    // Rivendell forest-styled hover nameplate
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: root.isJuvenile ? -4 : 1
        width: nameLabel.implicitWidth + 10
        height: nameLabel.implicitHeight + 4
        radius: 3
        color: "#e213201b"
        border.width: 1
        border.color: "#8eb88a"
        opacity: hoverArea.containsMouse ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: nameLabel
            anchors.centerIn: parent
            text: root.entName + " (" + root.entRole + ")"
            color: "#edf6df"
            font.family: Theme.font
            font.pixelSize: 9
            font.bold: true
        }
    }

    MouseArea {
        id: hoverArea
        anchors.fill: parent
        anchors.margins: -3
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            var q = (root.quotes && root.quotes.length > 0)
                ? root.quotes[Math.floor(Math.random() * root.quotes.length)]
                : "Hoom... Peace to the woodland glade.";
            root.entClicked(root.entName, root.entRole, q, root.currentX, root.currentY - (root.isJuvenile ? 16 : 22));
        }
    }
}
