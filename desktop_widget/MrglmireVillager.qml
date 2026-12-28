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
        && !isPossessed && !inSmiteTask && !isRepairing && bucketState.length === 0 && carriedItemIndex < 0 && actionSpriteSource.length > 0

    moveSpeed: isSwimming
        ? 54.0
        : ((isNightWatch ? 34 : 44) * (isRaining && !isSleeping ? 0.95 : 1.0))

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

    // Crisp pixel-art tapered crescent waterline foam / bioluminescent collar at the clipped waist
    extraVisuals: [
        Item {
            visible: root.isSwimming
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: -1
            width: 24
            height: 7

            // Dark water contact shadow under foam
            Rectangle {
                x: 4; y: 4; width: 16; height: 2
                color: "#5209222a"
                antialiasing: false
            }
            // Main tapered foam crescent
            Rectangle {
                x: 3; y: 2; width: 18; height: 1
                color: root.isNightGlow ? "#c052f4ec" : (root.currentX < 620 ? "#b48fae62" : "#c8dcf8fe")
                antialiasing: false
            }
            Rectangle {
                x: 5; y: 3; width: 14; height: 1
                color: root.isNightGlow ? "#d880faf4" : (root.currentX < 620 ? "#c8b2ce84" : "#e4f2feff")
                antialiasing: false
            }
            // Bright central crest highlight
            Rectangle {
                x: 7; y: 2; width: 10; height: 1
                color: root.isNightGlow ? "#f0c2fffc" : "#f4fbffff"
                antialiasing: false
            }
            // Animated trailing side ripple pixels
            Rectangle {
                x: Math.round(1 + Math.sin(root.swimBobPhase) * 1); y: 3; width: 2; height: 1
                color: root.isNightGlow ? "#8846e6ee" : "#88a4e4ee"
                antialiasing: false
            }
            Rectangle {
                x: Math.round(21 - Math.sin(root.swimBobPhase) * 1); y: 3; width: 2; height: 1
                color: root.isNightGlow ? "#8846e6ee" : "#88a4e4ee"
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
        var canDive = allowDive && !(villagerData && villagerData.noSwimShortcut);
        if (canDive && typeof root.dataModule.findPathWithSwimShortcut === "function" && Math.random() < 0.58) {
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
        } else if (pts === null) {
            root.navigateTo(tx, ty, endDir);
        }
    }

    function chooseNextDestination() {
        if (!villagerData || isAway || inDialogue || waitingForMeetup || isPossessed || isDragging || busyWithEvent || inSmiteTask || hasTaskOverride || carriedItemIndex >= 0) return;

        if (isSleeping) {
            var bed = villagerData.bed || villagerData.home;
            if (bed && Math.hypot(bed.x - currentX, bed.y - currentY) > 6) {
                pendingWorkOnArrival = false;
                _routeWithOptionalDive(bed.x, bed.y, 0, false);
            }
            return;
        }
        if (isStargazing) {
            var gaze = villagerData.stargazeSpot || villagerData.hall || villagerData.home;
            if (gaze && Math.hypot(gaze.x - currentX, gaze.y - currentY) > 14) {
                pendingWorkOnArrival = false;
                _routeWithOptionalDive(gaze.x, gaze.y, gaze.dir !== undefined ? gaze.dir : 0, true);
            } else if (Math.random() < 0.45) {
                showEmote("note", 2000);
            }
            return;
        }
        if ((isLateStragglerActive || (currentHour >= 19 && currentHour < 23 && !villagerData.keepWorkingEvening)) && villagerData.hall) {
            if (Math.hypot(villagerData.hall.x - currentX, villagerData.hall.y - currentY) > 18) {
                pendingWorkOnArrival = false;
                _routeWithOptionalDive(villagerData.hall.x, villagerData.hall.y,
                    villagerData.hall.dir !== undefined ? villagerData.hall.dir : 0, true);
            } else if (isLateStragglerActive && Math.random() < 0.35) {
                showEmote("toast", 1800);
            }
            return;
        }
        if (villagerData.nightOwlBuddy && (currentHour >= 23 || currentHour < sleepStartHour) && villagerData.nightSpot) {
            var ns = villagerData.nightSpot;
            if (Math.hypot(ns.x - currentX, ns.y - currentY) > 14) {
                pendingWorkOnArrival = false;
                _routeWithOptionalDive(ns.x, ns.y, ns.dir !== undefined ? ns.dir : 0, true);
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
