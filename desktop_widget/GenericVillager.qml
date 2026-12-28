import QtQuick
import "VillageSimEngine.js" as SimEngine

// Reusable Data-Driven Villager extending BaseVillager for new biomes.
// Handles brisk daily sleep / work / community-errand / evening gathering routines out of the box
// while allowing bespoke biomes to override or add custom animations & schedules.
BaseVillager {
    id: root

    idleCol: 1
    actionSpriteSource: (villagerData && villagerData.actionSprite) ? villagerData.actionSprite : ""
    property bool pendingWorkOnArrival: false
    property bool initialized: false
    property int sleepStartHour: (villagerData && villagerData.sleepStartHour !== undefined)
        ? villagerData.sleepStartHour
        : ((villagerData && villagerData.lateStragglerHour !== undefined)
            ? villagerData.lateStragglerHour
            : ((villagerData && villagerData.nightOwlBuddy) ? 3 : 23))
    property int sleepEndHour: (villagerData && villagerData.sleepEndHour !== undefined)
        ? villagerData.sleepEndHour
        : ((villagerData && villagerData.earlyRiserHour !== undefined) ? villagerData.earlyRiserHour : 6)

    readonly property bool isInsomniac: !!(villagerData && villagerData.isInsomniac)
    property bool isStargazing: false
    readonly property bool isLateStragglerActive: !!(villagerData && villagerData.lateStragglerHour !== undefined && (currentHour >= 23 || currentHour < villagerData.lateStragglerHour))

    isNightWatch: !!(villagerData && villagerData.isNightWatch && (currentHour >= 19 || currentHour < 6))
    isSleeping: (isPossessed || isNightWatch || inSmiteTask || hasTaskOverride || isStargazing)
        ? false
        : (sleepStartHour > sleepEndHour
            ? (currentHour >= sleepStartHour || currentHour < sleepEndHour)
            : (currentHour >= sleepStartHour && currentHour < sleepEndHour))

    isActionSpot: isWorking && !isMoving && !isSleeping && !inDialogue && !isPossessed && !inSmiteTask && !isRepairing && bucketState.length === 0 && carriedItemIndex < 0 && actionSpriteSource.length > 0
    moveSpeed: (isNightWatch ? 36 : 46) * (isRaining && !isSleeping ? 1.25 : 1.0)

    onReachedDestination: {
        if (pendingWorkOnArrival) {
            isWorking = true;
            if (villagerData && villagerData.workEmote && Math.random() < 0.36) {
                showEmote(villagerData.workEmote, 1900);
            }
        }
        pendingWorkOnArrival = false;
    }

    onIsSleepingChanged: {
        if (!initialized) return;
        if (isSleeping) isWorking = false;
        chooseNextDestination();
    }

    Component.onCompleted: {
        var walkImmediately = false;
        if (villagerData) {
            if (isSleeping && villagerData.bed) {
                setLocation(villagerData.bed.x, villagerData.bed.y, 0);
            } else if (villagerData.workSpots && villagerData.workSpots.length > 0) {
                var idx0 = villagerIndex % villagerData.workSpots.length;
                var ws = villagerData.workSpots[idx0];
                if ((villagerIndex % 3 === 1) && villagerData.home) {
                    setLocation(villagerData.home.x, villagerData.home.y, 0);
                    walkImmediately = true;
                } else {
                    setLocation(ws.x, ws.y, ws.dir !== undefined ? ws.dir : 0);
                    isWorking = true;
                }
            } else if (villagerData.home) {
                setLocation(villagerData.home.x, villagerData.home.y, 0);
            }
        }
        initialized = true;
        if (walkImmediately) {
            Qt.callLater(function() { root.chooseNextDestination(); });
        }
        scheduleTimer.interval = 3200 + ((villagerIndex * 790) % 8500);
        scheduleTimer.start();
    }

    function pickCommunityOrWorkSpot() {
        var comm = (dataModule && dataModule.COMMUNITY_SPOTS) ? dataModule.COMMUNITY_SPOTS : null;
        if (comm && comm.length > 0 && Math.random() < 0.24) {
            return comm[Math.floor(Math.random() * comm.length)];
        }
        var spots = (villagerData && villagerData.workSpots) ? villagerData.workSpots : [];
        if (spots.length > 1) {
            var cands = [];
            for (var i = 0; i < spots.length; i++) {
                if (Math.hypot(spots[i].x - currentX, spots[i].y - currentY) > 12) cands.push(spots[i]);
            }
            if (cands.length > 0) return cands[Math.floor(Math.random() * cands.length)];
        }
        return pickWorkSpot();
    }

    function chooseNextDestination() {
        if (!villagerData || isAway || inDialogue || waitingForMeetup || isPossessed || isDragging || busyWithEvent || inSmiteTask || hasTaskOverride || carriedItemIndex >= 0) return;

        if (isSleeping) {
            var bed = villagerData.bed || villagerData.home;
            if (bed && Math.hypot(bed.x - currentX, bed.y - currentY) > 6) {
                pendingWorkOnArrival = false;
                navigateTo(bed.x, bed.y, 0);
            }
            return;
        }
        if (isStargazing) {
            var gaze = villagerData.stargazeSpot || villagerData.hall || villagerData.home;
            if (gaze && Math.hypot(gaze.x - currentX, gaze.y - currentY) > 14) {
                pendingWorkOnArrival = false;
                navigateTo(gaze.x, gaze.y, gaze.dir !== undefined ? gaze.dir : 0);
            } else if (Math.random() < 0.45) {
                showEmote("note", 2000);
            }
            return;
        }
        if (((currentHour >= 19 && currentHour < 23) || isLateStragglerActive) && villagerData.hall && !villagerData.keepWorkingEvening) {
            if (Math.hypot(villagerData.hall.x - currentX, villagerData.hall.y - currentY) > 18) {
                pendingWorkOnArrival = false;
                navigateTo(villagerData.hall.x, villagerData.hall.y, villagerData.hall.dir !== undefined ? villagerData.hall.dir : 0);
            } else if (isLateStragglerActive && Math.random() < 0.35) {
                showEmote("toast", 1800);
            }
            return;
        }
        if (villagerData.nightOwlBuddy && (currentHour >= 23 || currentHour < sleepStartHour) && villagerData.nightSpot) {
            var ns = villagerData.nightSpot;
            if (Math.hypot(ns.x - currentX, ns.y - currentY) > 14) {
                pendingWorkOnArrival = false;
                navigateTo(ns.x, ns.y, ns.dir !== undefined ? ns.dir : 0);
            }
            return;
        }
        if (isWorking && Math.random() < 0.38) {
            if (villagerData.workEmote && Math.random() < 0.32) showEmote(villagerData.workEmote, 1800);
            return;
        }
        if ((villagerData.workSpots && villagerData.workSpots.length > 0) || (dataModule && dataModule.COMMUNITY_SPOTS)) {
            var ws = pickCommunityOrWorkSpot();
            isWorking = false;
            pendingWorkOnArrival = true;
            navigateTo(ws.x, ws.y, ws.dir !== undefined ? ws.dir : 0);
        } else if (villagerData.home) {
            pendingWorkOnArrival = false;
            navigateTo(villagerData.home.x, villagerData.home.y, 0);
        }
    }

    Timer {
        id: scheduleTimer
        interval: 8000
        running: root.simRunning && !root.isAway
        repeat: true
        onTriggered: {
            interval = 5800 + Math.floor(Math.random() * 8800);
            root.chooseNextDestination();
        }
    }

    // Insomniac stargazer loop: occasionally steps outside for ~42s between 00:00 and 04:30
    Timer {
        id: insomniacTimer
        interval: 55000 + ((root.villagerIndex * 9100) % 45000)
        running: root.simRunning && !root.isAway && root.isInsomniac && root.currentHour >= 0 && root.currentHour < 5
        repeat: true
        onTriggered: {
            if (!root.isStargazing && !root.inDialogue && !root.isPossessed && Math.random() < 0.55) {
                root.isStargazing = true;
                root.chooseNextDestination();
                stargazeEndTimer.restart();
            }
        }
    }

    Timer {
        id: stargazeEndTimer
        interval: 42000
        repeat: false
        onTriggered: {
            root.isStargazing = false;
            root.chooseNextDestination();
        }
    }
}
