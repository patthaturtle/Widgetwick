import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    // style: "widgetwick" | "elven" | "undercanopy" | "duskhollow" | "kragdur"
    property string style: "widgetwick"
    property real doorX: 672
    property real doorY: 482
    property var villagerRepeater: null
    // sendFn(villager, doorX, doorY) -> routes the villager cleanly along roads to the latrine door
    property var sendFn: null
    property bool simRunning: true
    property string labelText: "Village Latrine"

    property var activeVisitor: null
    property int phase: 0 // 0=idle, 1=walking to door, 2=inside
    property int walkElapsedMs: 0
    property var lastVisitTime: ({})

    x: Math.round(doorX - 13)
    y: Math.round(doorY - 32)
    width: 26
    height: 34
    z: Math.round(doorY)

    Image {
        anchors.fill: parent
        source: Config.assetUrl("prop_latrine_" + root.style + ".png")
        smooth: false
    }

    // Unified short, crisp Widgetwick hover nameplate
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: latLbl.implicitWidth + 8
        height: latLbl.implicitHeight + 4
        radius: 3
        color: "#ee1b140e"
        border.width: 1
        border.color: "#845e3c"
        opacity: hoverArea.containsMouse ? 1 : 0
        visible: opacity > 0
        z: 50
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: latLbl
            anchors.centerIn: parent
            text: root.labelText + (root.phase === 2 ? " · Occupied" : "")
            color: "#f6e2b6"
            font.family: Theme.font
            font.pixelSize: 9
            font.bold: true
        }
    }

    MouseArea {
        id: hoverArea
        anchors.fill: parent
        hoverEnabled: true
        acceptedButtons: Qt.NoButton
        cursorShape: Qt.ArrowCursor
    }

    function releaseVisitor() {
        if (root.activeVisitor) {
            root.activeVisitor.opacity = 1.0;
            if (root.activeVisitor.facingDirection !== undefined) {
                root.activeVisitor.facingDirection = 0;
            }
        }
        root.activeVisitor = null;
        root.phase = 0;
        root.walkElapsedMs = 0;
    }

    // Occasional, non-spammy random latrine visit scheduler (~2 to 3.5 minutes between visits per outhouse)
    Timer {
        id: scheduleTimer
        interval: 120000 + Math.floor(Math.random() * 90000)
        running: root.simRunning && root.villagerRepeater !== null && root.sendFn !== null
        repeat: true
        onTriggered: {
            interval = 120000 + Math.floor(Math.random() * 90000);
            if (root.phase !== 0 || !root.villagerRepeater) return;
            var now = Date.now();
            var candidates = [];
            for (var i = 0; i < root.villagerRepeater.count; i++) {
                var v = root.villagerRepeater.itemAt(i);
                if (!v || !v.visible) continue;
                if (v.isSleeping || v.inDialogue || v.isMoving) continue;
                if (v.isPossessed || v.isMounted || v.inBoat || v.isAway) continue;
                if (v.isInsideMine) continue;
                if (v.carriedItemIndex !== undefined && v.carriedItemIndex >= 0) continue;
                var vid = (v.villagerData && v.villagerData.id) ? v.villagerData.id : ("v_" + i);
                if (root.lastVisitTime[vid] && (now - root.lastVisitTime[vid]) < 480000) continue; // 8-min per-villager cooldown
                candidates.push({ item: v, id: vid });
            }
            if (candidates.length === 0) return;
            var pick = candidates[Math.floor(Math.random() * candidates.length)];
            root.activeVisitor = pick.item;
            root.phase = 1;
            root.walkElapsedMs = 0;
            root.lastVisitTime[pick.id] = now;
            root.sendFn(pick.item, root.doorX, root.doorY);
        }
    }

    // Monitor walking arrival at the latrine door (with 28s safety timeout)
    Timer {
        id: arrivalTimer
        interval: 450
        running: root.simRunning && root.phase === 1 && root.activeVisitor !== null
        repeat: true
        onTriggered: {
            root.walkElapsedMs += 450;
            var v = root.activeVisitor;
            if (!v || v.isSleeping || v.inDialogue || root.walkElapsedMs > 28000) {
                root.releaseVisitor();
                return;
            }
            var dist = Math.hypot(v.currentX - root.doorX, v.currentY - root.doorY);
            if (dist <= 12.0 && !v.isMoving) {
                root.phase = 2;
                v.opacity = 0.0;
                stayTimer.restart();
            }
        }
    }

    // Stay inside for ~4.5 seconds, then step back out
    Timer {
        id: stayTimer
        interval: 4500
        running: false
        repeat: false
        onTriggered: root.releaseVisitor()
    }
}
