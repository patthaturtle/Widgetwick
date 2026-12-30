import QtQuick
import "../Singletons"
import "VillageConfig.js" as Config
import "VillageSimEngine.js" as SimEngine

// Reusable WASD / Arrow-Key Possession & Interaction Controller shared across ALL 5 villages.
// Lets the player control a designated realm guide/vagrant, smoothly tracks the camera,
// and triggers [E]/[Space] conversations with nearby villagers or landmarks.
Item {
    id: root

    property bool active: false
    property bool simRunning: true
    property string graphicsTier: "normal"
    readonly property bool ultraActive: graphicsTier === "ultra"
    property string targetVillagerId: "vagrant"
    property var sceneRoot: null          // parent scene providing getVillagerItem, cameraX/Y, maxCamX/Y, startImmediateDialogue, etc.
    property var villagerRepeater: null
    property var dataModule: null
    property var bubbleItem: null
    property var onCustomInteract: null   // optional function(vItem) -> bool for biome-specific landmark interactions

    signal releaseRequested()

    property bool keyUp: false
    property bool keyDown: false
    property bool keyLeft: false
    property bool keyRight: false
    property bool keyShift: false
    property real moveSpeed: keyShift ? 102.0 : 66.0
    property var controlledItem: null

    function clearKeys() {
        root.keyUp = false;
        root.keyDown = false;
        root.keyLeft = false;
        root.keyRight = false;
        root.keyShift = false;
    }

    function _syncControlledItem() {
        var prev = root.controlledItem;
        if (prev && (!root.active || prev.isAway || prev.isUserHidden || !prev.villagerData || prev.villagerData.id !== root.targetVillagerId)) {
            prev.isPossessed = false;
            prev.isMoving = false;
            prev.currentFrame = prev.idleCol;
            root.controlledItem = null;
        }
        if (root.active && root.sceneRoot) {
            var v = root.sceneRoot.getVillagerItem(root.targetVillagerId);
            if (v && (v.isAway || v.isUserHidden)) v = null;
            if (!v && root.villagerRepeater && root.villagerRepeater.count > 0) {
                for (var pi = 0; pi < root.villagerRepeater.count; pi++) {
                    var cand = root.villagerRepeater.itemAt(pi);
                    if (cand && !cand.isAway && !cand.isUserHidden) {
                        v = cand;
                        break;
                    }
                }
            }
            if (v) {
                root.controlledItem = v;
                v.isPossessed = true;
                v.pathQueue = [];
                v.isMoving = false;
                v.inDialogue = false;
                v.isSpeaking = false;
                v.waitingForMeetup = false;
                root._centerCameraOn(v.currentX, v.currentY);
            } else {
                root.releaseRequested();
            }
        }
        if (!root.active) {
            root.keyUp = false;
            root.keyDown = false;
            root.keyLeft = false;
            root.keyRight = false;
            root.keyShift = false;
        }
    }

    function _centerCameraOn(wx, wy) {
        if (!root.sceneRoot || root.sceneRoot.overviewMode) return;
        var sc = root.sceneRoot.sceneScale > 0 ? root.sceneRoot.sceneScale : 1.0;
        var viewW = root.sceneRoot.width / sc;
        var viewH = (root.sceneRoot.effectiveHeight !== undefined ? root.sceneRoot.effectiveHeight : root.sceneRoot.height) / sc;
        root.sceneRoot.cameraX = SimEngine.clamp(wx - viewW * 0.5, 0.0, root.sceneRoot.maxCamX);
        root.sceneRoot.cameraY = SimEngine.clamp(wy - viewH * 0.5, 0.0, root.sceneRoot.maxCamY);
    }

    function handleKeyPressed(event) {
        if (!root.active) return false;
        if (event.key === Qt.Key_Escape) {
            root.releaseRequested();
            event.accepted = true;
            return true;
        }
        if (event.key === Qt.Key_W || event.key === Qt.Key_Up)    { root.keyUp = true;    event.accepted = true; return true; }
        if (event.key === Qt.Key_S || event.key === Qt.Key_Down)  { root.keyDown = true;  event.accepted = true; return true; }
        if (event.key === Qt.Key_A || event.key === Qt.Key_Left)  { root.keyLeft = true;  event.accepted = true; return true; }
        if (event.key === Qt.Key_D || event.key === Qt.Key_Right) { root.keyRight = true; event.accepted = true; return true; }
        if (event.key === Qt.Key_Shift)                           { root.keyShift = true; event.accepted = true; return true; }
        if ((event.key === Qt.Key_E || event.key === Qt.Key_Space || event.key === Qt.Key_Return) && !event.isAutoRepeat) {
            root.interact();
            event.accepted = true;
            return true;
        }
        return false;
    }

    function handleKeyReleased(event) {
        if (event.key === Qt.Key_W || event.key === Qt.Key_Up)    { root.keyUp = false;    return true; }
        if (event.key === Qt.Key_S || event.key === Qt.Key_Down)  { root.keyDown = false;  return true; }
        if (event.key === Qt.Key_A || event.key === Qt.Key_Left)  { root.keyLeft = false;  return true; }
        if (event.key === Qt.Key_D || event.key === Qt.Key_Right) { root.keyRight = false; return true; }
        if (event.key === Qt.Key_Shift)                           { root.keyShift = false; return true; }
        return false;
    }

    function interact() {
        var v = root.controlledItem;
        if (!v || !v.villagerData) return;

        // 1. Biome-specific landmark interaction hook (if any)
        if (root.onCustomInteract && typeof root.onCustomInteract === "function") {
            if (root.onCustomInteract(v)) return;
        }

        // 2. Talk to nearest villager within 68px (never start paired villager dialogue with Vagrant)
        var near = SimEngine.pickNearestVillager(root.villagerRepeater, v.currentX, v.currentY, v.villagerData.id, 68.0);
        if (near && near.villagerData && near.villagerData.id !== "vagrant") {
            v.faceTowards(near.currentX, near.currentY);
            near.faceTowards(v.currentX, v.currentY);
            near.showEmote("wave", 1800);
            if (v.villagerData.id === "vagrant") {
                if (root.bubbleItem) {
                    root.bubbleItem.show(near.villagerData.name, near.villagerData.role,
                        "Hey " + v.villagerData.name + ", good to see you wandering through!",
                        near.currentX, near.currentY);
                }
            } else if (root.sceneRoot && typeof root.sceneRoot.startImmediateDialogue === "function") {
                root.sceneRoot.startImmediateDialogue(v, near);
            } else if (root.bubbleItem) {
                root.bubbleItem.show(near.villagerData.name, near.villagerData.role,
                    "Hey " + v.villagerData.name + ", good to see you out and about.",
                    near.currentX, near.currentY);
            }
            return;
        }

        // 3. Friendly self-comment when no neighbor is nearby
        if (root.bubbleItem) {
            root.bubbleItem.show(v.villagerData.name, v.villagerData.role,
                "A peaceful view from here. Let's walk closer to someone to chat!",
                v.currentX, v.currentY);
        }
    }

    onActiveChanged: _syncControlledItem()
    onTargetVillagerIdChanged: _syncControlledItem()
    Component.onDestruction: {
        if (root.controlledItem) root.controlledItem.isPossessed = false;
    }

    Timer {
        interval: root.ultraActive ? 16 : ((root.sceneRoot && root.sceneRoot.ecoActive) ? 55 : 33)
        running: root.simRunning && root.active
        repeat: true
        property double _lastTickMs: 0
        onRunningChanged: if (!running) _lastTickMs = 0
        onTriggered: {
            var now = Date.now();
            var dt = (_lastTickMs > 0) ? ((now - _lastTickMs) / 1000.0) : (interval / 1000.0);
            _lastTickMs = now;
            if (dt < 0.004) dt = 0.004;
            else if (dt > 0.08) dt = 0.08;
            if (!root.controlledItem) {
                root._syncControlledItem();
                if (!root.controlledItem) return;
            }
            var v = root.controlledItem;
            var dx = (root.keyRight ? 1 : 0) - (root.keyLeft ? 1 : 0);
            var dy = (root.keyDown ? 1 : 0) - (root.keyUp ? 1 : 0);
            if (dx === 0 && dy === 0) {
                if (v.isMoving) {
                    v.isMoving = false;
                    v.currentFrame = v.idleCol;
                }
                return;
            }
            var prevX = v.currentX;
            var prevY = v.currentY;
            var len = Math.hypot(dx, dy);
            var step = root.moveSpeed * dt;
            var nx = SimEngine.clamp(v.currentX + (dx / len) * step, 18, Config.WORLD_W - 18);
            var ny = SimEngine.clamp(v.currentY + (dy / len) * step, 22, Config.WORLD_H - 18);

            if (SimEngine.isWalkablePoint(root.dataModule, nx, ny)) {
                v.currentX = nx;
                v.currentY = ny;
            } else if (SimEngine.isWalkablePoint(root.dataModule, nx, v.currentY)) {
                v.currentX = nx;
            } else if (SimEngine.isWalkablePoint(root.dataModule, v.currentX, ny)) {
                v.currentY = ny;
            }

            var moved = (Math.abs(v.currentX - prevX) > 0.01 || Math.abs(v.currentY - prevY) > 0.01);
            v.isMoving = moved;
            if (!moved) v.currentFrame = v.idleCol;
            if (Math.abs(dx) >= Math.abs(dy)) {
                v.facingDirection = (dx > 0) ? 2 : 1;
            } else {
                v.facingDirection = (dy > 0) ? 0 : 3;
            }
            v.targetFacingDir = v.facingDirection;
            if (moved) {
                if (root.sceneRoot && root.sceneRoot.snowTrails && root.sceneRoot.snowTrails.snowActive) {
                    root.sceneRoot.snowTrails.stampEntity("possess_" + root.targetVillagerId, v.currentX, v.currentY, 5.4, 3.6);
                }
                root._centerCameraOn(v.currentX, v.currentY);
            }
        }
    }

    // Unified Floating Handcrafted Walnut HUD Bar while possessing a villager
    // Moves cleanly above the bottom dock when in fullscreen mode so top of map stays unobstructed.
    CraftWalnutTray {
        visible: root.active
        readonly property bool dockAtBottom: !!(root.sceneRoot && root.sceneRoot.bottomHudInset > 0)
        anchors.top: dockAtBottom ? undefined : parent.top
        anchors.topMargin: dockAtBottom ? 0 : 8
        anchors.bottom: dockAtBottom ? parent.bottom : undefined
        anchors.bottomMargin: dockAtBottom ? (root.sceneRoot.bottomHudInset + 8) : 0
        anchors.horizontalCenter: parent.horizontalCenter
        z: 180
        uiScale: 1.0
        usePlank: true
        trayOpacity: 0.96
        width: hintRow.implicitWidth + 24
        height: 30

        Row {
            id: hintRow
            anchors.centerIn: parent
            spacing: 7

            CraftIcon {
                iconName: "boots"
                width: 16
                height: 16
                anchors.verticalCenter: parent.verticalCenter
            }

            Text {
                anchors.verticalCenter: parent.verticalCenter
                text: root.controlledItem && root.controlledItem.villagerData ? root.controlledItem.villagerData.name : "Guide"
                color: CraftTheme.woodGoldBright
                font.family: CraftTheme.displayFont
                font.pixelSize: 10
                font.bold: true
            }

            Rectangle {
                anchors.verticalCenter: parent.verticalCenter
                width: 1
                height: 14
                color: CraftTheme.woodRule
            }

            Row {
                anchors.verticalCenter: parent.verticalCenter
                spacing: 4

                Rectangle {
                    anchors.verticalCenter: parent.verticalCenter
                    width: keyWasd.implicitWidth + 8
                    height: 15
                    radius: 3
                    color: "#2b1c12"
                    border.width: 1
                    border.color: CraftTheme.woodGold
                    Text {
                        id: keyWasd
                        anchors.centerIn: parent
                        text: "WASD"
                        color: CraftTheme.woodGoldBright
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: 8
                        font.bold: true
                    }
                }
                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Move"
                    color: CraftTheme.woodInkSoft
                    font.family: CraftTheme.bodyFont
                    font.pixelSize: 9
                }
            }

            Row {
                anchors.verticalCenter: parent.verticalCenter
                spacing: 4

                Rectangle {
                    anchors.verticalCenter: parent.verticalCenter
                    width: keyShift.implicitWidth + 8
                    height: 15
                    radius: 3
                    color: "#2b1c12"
                    border.width: 1
                    border.color: CraftTheme.woodGold
                    Text {
                        id: keyShift
                        anchors.centerIn: parent
                        text: "Shift"
                        color: CraftTheme.woodGoldBright
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: 8
                        font.bold: true
                    }
                }
                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Run"
                    color: CraftTheme.woodInkSoft
                    font.family: CraftTheme.bodyFont
                    font.pixelSize: 9
                }
            }

            Row {
                anchors.verticalCenter: parent.verticalCenter
                spacing: 4

                Rectangle {
                    anchors.verticalCenter: parent.verticalCenter
                    width: keyTalk.implicitWidth + 8
                    height: 15
                    radius: 3
                    color: "#2b1c12"
                    border.width: 1
                    border.color: CraftTheme.woodGold
                    Text {
                        id: keyTalk
                        anchors.centerIn: parent
                        text: "E"
                        color: CraftTheme.woodGoldBright
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: 8
                        font.bold: true
                    }
                }
                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Talk"
                    color: CraftTheme.woodInkSoft
                    font.family: CraftTheme.bodyFont
                    font.pixelSize: 9
                }
            }

            Row {
                anchors.verticalCenter: parent.verticalCenter
                spacing: 4

                Rectangle {
                    anchors.verticalCenter: parent.verticalCenter
                    width: keyEsc.implicitWidth + 8
                    height: 15
                    radius: 3
                    color: "#2b1c12"
                    border.width: 1
                    border.color: CraftTheme.woodGold
                    Text {
                        id: keyEsc
                        anchors.centerIn: parent
                        text: "Esc"
                        color: CraftTheme.woodGoldBright
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: 8
                        font.bold: true
                    }
                }
            }

            CraftActionButton {
                anchors.verticalCenter: parent.verticalCenter
                text: "Exit"
                uiScale: 0.78
                minWidth: 42
                onClicked: root.releaseRequested()
            }
        }
    }
}
