import QtQuick
import "VillageSimEngine.js" as SimEngine

// Reusable Data-Driven Villager extending BaseVillager for new biomes.
// Handles standard daily sleep / work / evening gathering routines out of the box
// while allowing bespoke biomes to override or add custom animations & schedules.
BaseVillager {
    id: root

    idleCol: 1
    actionSpriteSource: (villagerData && villagerData.actionSprite) ? villagerData.actionSprite : ""
    property bool pendingWorkOnArrival: false
    property bool initialized: false
    property int sleepStartHour: (villagerData && villagerData.sleepStartHour !== undefined) ? villagerData.sleepStartHour : 23
    property int sleepEndHour: (villagerData && villagerData.sleepEndHour !== undefined) ? villagerData.sleepEndHour : 6

    isNightWatch: !!(villagerData && villagerData.isNightWatch && (currentHour >= 19 || currentHour < 6))
    isSleeping: (isPossessed || isNightWatch || hasTaskOverride)
        ? false
        : (sleepStartHour > sleepEndHour
            ? (currentHour >= sleepStartHour || currentHour < sleepEndHour)
            : (currentHour >= sleepStartHour && currentHour < sleepEndHour))

    isActionSpot: isWorking && !isMoving && !isSleeping && !inDialogue && !isPossessed && carriedItemIndex < 0 && actionSpriteSource.length > 0
    moveSpeed: (isNightWatch ? 34 : 44) * (isRaining && !isSleeping ? 1.25 : 1.0)

    onReachedDestination: {
        if (pendingWorkOnArrival) isWorking = true;
        pendingWorkOnArrival = false;
    }

    onIsSleepingChanged: {
        if (!initialized) return;
        if (isSleeping) isWorking = false;
        chooseNextDestination();
    }

    Component.onCompleted: {
        if (villagerData) {
            if (isSleeping && villagerData.bed) {
                setLocation(villagerData.bed.x, villagerData.bed.y, 0);
            } else if (villagerData.workSpots && villagerData.workSpots.length > 0) {
                var ws = villagerData.workSpots[0];
                setLocation(ws.x, ws.y, ws.dir !== undefined ? ws.dir : 0);
                isWorking = true;
            } else if (villagerData.home) {
                setLocation(villagerData.home.x, villagerData.home.y, 0);
            }
        }
        initialized = true;
        scheduleTimer.interval = 7000 + ((villagerIndex * 1050) % 14000);
        scheduleTimer.start();
    }

    function chooseNextDestination() {
        if (!villagerData || isAway || inDialogue || waitingForMeetup || isPossessed || isDragging || busyWithEvent || carriedItemIndex >= 0) return;

        if (isSleeping) {
            var bed = villagerData.bed || villagerData.home;
            if (bed && Math.hypot(bed.x - currentX, bed.y - currentY) > 6) {
                pendingWorkOnArrival = false;
                navigateTo(bed.x, bed.y, 0);
            }
            return;
        }
        if (currentHour >= 19 && currentHour < 23 && villagerData.hall) {
            if (Math.hypot(villagerData.hall.x - currentX, villagerData.hall.y - currentY) > 18) {
                pendingWorkOnArrival = false;
                navigateTo(villagerData.hall.x, villagerData.hall.y, villagerData.hall.dir !== undefined ? villagerData.hall.dir : 0);
            }
            return;
        }
        if (isWorking && Math.random() < 0.62) return;
        if (villagerData.workSpots && villagerData.workSpots.length > 0) {
            var ws = pickWorkSpot();
            pendingWorkOnArrival = true;
            navigateTo(ws.x, ws.y, ws.dir !== undefined ? ws.dir : 0);
        } else if (villagerData.home) {
            pendingWorkOnArrival = false;
            navigateTo(villagerData.home.x, villagerData.home.y, 0);
        }
    }

    Timer {
        id: scheduleTimer
        interval: 12000
        running: root.simRunning && !root.isAway
        repeat: true
        onTriggered: {
            interval = 9000 + Math.floor(Math.random() * 14000);
            root.chooseNextDestination();
        }
    }
}
