import QtQuick
import "VillageConfig.js" as Config

// MrglmireVillager — Slim 24x24 finfolk villager with open-water dive shortcuts,
// waist-deep water clipping, bioluminescent night swim ripples, and plank climbing!
GenericVillager {
    id: root

    frameW: (villagerData && villagerData.frameW) ? villagerData.frameW : 24
    frameH: (villagerData && villagerData.frameH) ? villagerData.frameH : 24
    sleepTopCropRows: 6
    sleepClipRows: 10
    sleepOffsetY: 11
    sleepCuffW: 14
    swimClipRows: 16

    readonly property bool isNightGlow: (root.currentHour >= 19 || root.currentHour < 6)
    property real swimBobPhase: 0.0

    signal splashEntered(real wx, real wy)

    isSwimming: !isSleeping && !isDragging && (
        (pathQueue.length > 0 && !!pathQueue[0].swim)
        || !!(dataModule && typeof dataModule.isWaterPoint === "function" && dataModule.isWaterPoint(currentX, currentY))
    )

    isActionSpot: !isSwimming && isWorking && !isMoving && !isSleeping && !inDialogue
        && !isPossessed && carriedItemIndex < 0 && actionSpriteSource.length > 0

    moveSpeed: isSwimming
        ? 54.0
        : ((isNightWatch ? 34 : 44) * (isRaining && !isSleeping ? 1.25 : 1.0))

    extraBobY: isSwimming ? Math.round(Math.sin(swimBobPhase) * 1.2) : 0

    onIsSwimmingChanged: {
        if (isSwimming && initialized) {
            root.splashEntered(root.currentX, root.currentY);
            if (Math.random() < 0.35) root.showEmote("drop", 1400);
        }
    }

    Timer {
        interval: 90
        running: root.simRunning && root.isSwimming
        repeat: true
        onTriggered: root.swimBobPhase += 0.48
    }

    // Crisp pixel-art waterline foam / bioluminescent ripple collar right at the clipped waist!
    extraVisuals: [
        Item {
            visible: root.isSwimming
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 0
            width: 22
            height: 6

            Rectangle {
                x: 2; y: 2; width: 18; height: 2
                color: root.isNightGlow ? "#c856f6ee" : (root.currentX < 620 ? "#b896b468" : "#cce0faff")
                antialiasing: false
            }
            Rectangle {
                x: 5; y: 1; width: 12; height: 1
                color: root.isNightGlow ? "#e8b4fffc" : "#eef8ffff"
                antialiasing: false
            }
            Rectangle {
                x: Math.round(4 + Math.sin(root.swimBobPhase) * 2); y: 4; width: 14; height: 1
                color: root.isNightGlow ? "#903ad8e8" : "#888ce0ea"
                antialiasing: false
            }
        }
    ]

    function _routeWithOptionalDive(tx, ty, endDir, allowDive) {
        if (!root.dataModule) {
            root.navigateTo(tx, ty, endDir);
            return;
        }
        var pts = null;
        if (allowDive && typeof root.dataModule.findPathWithSwimShortcut === "function" && Math.random() < 0.58) {
            pts = root.dataModule.findPathWithSwimShortcut(root.currentX, root.currentY, tx, ty);
        } else if (typeof root.dataModule.findPath === "function") {
            pts = root.dataModule.findPath(root.currentX, root.currentY, tx, ty);
        }
        if (pts && pts.length > 0) {
            // If currently floating in open water (e.g. after drag-and-drop), swim cleanly to first plank!
            if (typeof root.dataModule.isWaterPoint === "function" && root.dataModule.isWaterPoint(root.currentX, root.currentY)) {
                pts[0] = { x: pts[0].x, y: pts[0].y, swim: true };
            }
            pts[pts.length - 1].dir = (endDir !== undefined) ? endDir : 0;
            root.navigateTo(pts);
        } else {
            root.navigateTo(tx, ty, endDir);
        }
    }

    function chooseNextDestination() {
        if (!villagerData || isAway || inDialogue || waitingForMeetup || isPossessed || isDragging || busyWithEvent || carriedItemIndex >= 0) return;

        if (isSleeping) {
            var bed = villagerData.bed || villagerData.home;
            if (bed && Math.hypot(bed.x - currentX, bed.y - currentY) > 6) {
                pendingWorkOnArrival = false;
                _routeWithOptionalDive(bed.x, bed.y, 0, false);
            }
            return;
        }
        if (currentHour >= 19 && currentHour < 23 && villagerData.hall && !villagerData.keepWorkingEvening) {
            if (Math.hypot(villagerData.hall.x - currentX, villagerData.hall.y - currentY) > 18) {
                pendingWorkOnArrival = false;
                _routeWithOptionalDive(villagerData.hall.x, villagerData.hall.y,
                    villagerData.hall.dir !== undefined ? villagerData.hall.dir : 0, true);
            }
            return;
        }
        if (isWorking && Math.random() < 0.36) {
            if (villagerData.workEmote && Math.random() < 0.35) showEmote(villagerData.workEmote, 1800);
            return;
        }
        if ((villagerData.workSpots && villagerData.workSpots.length > 0) || (dataModule && dataModule.COMMUNITY_SPOTS)) {
            var ws = pickCommunityOrWorkSpot();
            isWorking = false;
            pendingWorkOnArrival = true;
            _routeWithOptionalDive(ws.x, ws.y, ws.dir !== undefined ? ws.dir : 0, true);
        } else if (villagerData.home) {
            pendingWorkOnArrival = false;
            _routeWithOptionalDive(villagerData.home.x, villagerData.home.y, 0, false);
        }
    }
}
