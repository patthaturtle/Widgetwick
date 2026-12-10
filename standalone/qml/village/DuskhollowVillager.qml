import QtQuick
import "DuskhollowData.js" as DuskData

// Village 5 (Duskhollow) villager — extends BaseVillager.
// Now unified at 1.25x canonical pixel scale (fixing the 20% undersize bug!),
// and inherits drag-and-drop, WASD possession, delivery cargo icons, and watch lantern
// while preserving the nocturnal human -> werewolf lunar transformation cycle.
BaseVillager {
    id: root

    dataModule: DuskData
    idleCol: (villagerData && villagerData.id === "vagrant") ? 0 : 1

    property bool pendingWorkOnArrival: false
    property bool initialized: false

    readonly property bool isWerewolf: !(villagerData && villagerData.neverWerewolf) && (currentHour >= 20 || currentHour < 5)
    readonly property string jobType: (villagerData && villagerData.jobType) ? villagerData.jobType : "market"
    readonly property string jobLabel: (villagerData && villagerData.jobLabel) ? villagerData.jobLabel : "Working craft"
    readonly property bool vagrantNeedsShelter: !!(villagerData && villagerData.id === "vagrant" && villagerData.shelter && !isPossessed && (isRaining || isSnowing || currentHour >= 19 || currentHour < 6))

    onVagrantNeedsShelterChanged: {
        if (!initialized) return;
        chooseNextDestination();
    }

    isSleeping: (isPossessed || (villagerData && villagerData.neverSleeps)) ? false : (currentHour >= 5 && currentHour < 12)
    isNightWatch: (jobType === "watch") && (currentHour >= 18 || currentHour < 6)

    // Unified 1.25x scale across BOTH human (16x20 -> 20x25) and werewolf (24x24 -> 30x30) forms!
    frameW: isWerewolf ? 24 : 16
    frameH: isWerewolf ? 24 : 20
    spriteSource: !villagerData ? "" : (isWerewolf ? villagerData.werewolfSprite : villagerData.humanSprite)
    actionSpriteSource: (villagerData && villagerData.wolfActionSprite) ? villagerData.wolfActionSprite : ""
    isActionSpot: isWerewolf && isWorking && !isMoving && !isSleeping && !inDialogue && !isPossessed && carriedItemIndex < 0 && actionSpriteSource.length > 0
    moveSpeed: (isWerewolf ? 46 : 36) * (isRaining && !isSleeping ? 1.22 : 1.0)

    blanketColor: "#3e3a4c"
    blanketBorderColor: "#8a82a4"

    SequentialAnimation {
        id: transformAnim
        NumberAnimation { target: root; property: "transformGlow"; from: 0.95; to: 0.0; duration: 950; easing.type: Easing.OutCubic }
    }

    onIsWerewolfChanged: {
        if (!initialized) return;
        transformAnim.restart();
        chooseNextDestination();
    }

    onIsSleepingChanged: {
        if (!initialized) return;
        if (isSleeping) isWorking = false;
        chooseNextDestination();
    }

    onReachedDestination: {
        if (pendingWorkOnArrival) isWorking = true;
        pendingWorkOnArrival = false;
    }

    Component.onCompleted: {
        if (villagerData) {
            var h = currentHour;
            if (vagrantNeedsShelter) {
                currentX = villagerData.shelter.x; currentY = villagerData.shelter.y; facingDirection = villagerData.shelter.dir || 0; isWorking = false;
            } else if (isSleeping && villagerData.bed) {
                currentX = villagerData.bed.x; currentY = villagerData.bed.y; facingDirection = 0; isWorking = false;
            } else if (h === 12) {
                currentX = villagerData.home.x; currentY = villagerData.home.y; facingDirection = 0; isWorking = false;
            } else if (h === 0 && jobType !== "watch" && (villagerIndex % 2 === 0)) {
                var ang = (villagerIndex / 36.0) * Math.PI * 2;
                currentX = 1304 + Math.cos(ang) * (20 + (villagerIndex % 3) * 10);
                currentY = 718 + Math.sin(ang) * (14 + (villagerIndex % 3) * 7);
                facingDirection = (currentY < 718) ? 0 : 3; isWorking = false;
            } else if (villagerData.workSpots && villagerData.workSpots.length > 0) {
                var ws = villagerData.workSpots[0];
                currentX = ws.x; currentY = ws.y; facingDirection = ws.dir || 0; isWorking = true;
            } else if (villagerData.home) {
                currentX = villagerData.home.x; currentY = villagerData.home.y; facingDirection = 0; isWorking = false;
            }
        }
        initialized = true;
        decisionTimer.interval = 8000 + ((villagerIndex * 1130) % 16000);
        decisionTimer.start();
    }

    function pickLocalSpot(spots) {
        if (!spots || spots.length === 0) return null;
        if (spots.length === 1) return spots[0];
        var local = [];
        for (var i = 0; i < spots.length; i++) {
            var d = Math.hypot(spots[i].x - currentX, spots[i].y - currentY);
            if (d > 6 && d <= 170) local.push(spots[i]);
        }
        if (local.length > 0 && Math.random() < 0.70) return local[Math.floor(Math.random() * local.length)];
        return spots[Math.floor(Math.random() * spots.length)];
    }

    function goToSpot(tx, ty, endDir, startWorkOnArrival) {
        if (spreadDestinationFn && !isSleeping && !startWorkOnArrival) {
            var sp = spreadDestinationFn(villagerData ? villagerData.id : "", tx, ty);
            if (DuskData.isWalkable(sp.x, sp.y)) { tx = sp.x; ty = sp.y; }
        }
        isWorking = false;
        pendingWorkOnArrival = !!startWorkOnArrival;
        navigateTo(tx, ty, endDir !== undefined ? endDir : 0);
        if (!isMoving && pendingWorkOnArrival) isWorking = true;
    }

    function chooseNextDestination() {
        if (!villagerData || isAway || inDialogue || waitingForMeetup || isPossessed || isDragging || busyWithEvent || carriedItemIndex >= 0) return;

        if (vagrantNeedsShelter) {
            var vSh = villagerData.shelter;
            if (Math.hypot(vSh.x - currentX, vSh.y - currentY) > 10) goToSpot(vSh.x, vSh.y, vSh.dir || 0, false);
            return;
        }

        if (isSleeping) {
            var bed = villagerData.bed || villagerData.home;
            if (Math.hypot(bed.x - currentX, bed.y - currentY) > 5) goToSpot(bed.x, bed.y, 0, false);
            else { setLocation(currentX, currentY, 0); isWorking = false; }
            return;
        }
        if (isWerewolf) {
            var r = Math.random();
            if (currentHour === 0 && jobType !== "watch") {
                if (Math.hypot(1304 - currentX, 718 - currentY) < 62) return;
                if (r < 0.48) {
                    var ang = (villagerIndex / 32.0) * Math.PI * 2;
                    goToSpot(1304 + Math.cos(ang) * (20 + (villagerIndex % 3) * 10),
                             718 + Math.sin(ang) * (14 + (villagerIndex % 3) * 7), 0, false);
                    return;
                }
            }
            if (isWorking && Math.random() < (jobType === "watch" ? 0.72 : 0.52)) return;
            var workChance = (jobType === "watch") ? 0.88 : 0.66;
            if (r < workChance && villagerData.workSpots && villagerData.workSpots.length > 0) {
                var ws = pickLocalSpot(villagerData.workSpots);
                goToSpot(ws.x, ws.y, ws.dir, true);
            } else if (r < 0.86 && villagerData.hall) {
                if (Math.hypot(villagerData.hall.x - currentX, villagerData.hall.y - currentY) < 22 && Math.random() < 0.60) return;
                goToSpot(villagerData.hall.x, villagerData.hall.y, 0, (jobType === "music" || jobType === "tavern" || jobType === "market" || jobType === "watch"));
            } else {
                var spots = [
                    { x: 268, y: 286, dir: 3 }, { x: 256, y: 612, dir: 3 },
                    { x: 820, y: 540, dir: 3 }, { x: 492, y: 436, dir: 0 }, { x: 286, y: 248, dir: 0 }
                ];
                var pick = spots[Math.floor(Math.random() * spots.length)];
                goToSpot(pick.x, pick.y, pick.dir, false);
            }
            return;
        }
        if (isWorking && Math.random() < 0.66) return;
        var p = Math.random();
        var dayWorkChance = (jobType === "watch") ? 0.85 : 0.64;
        if (p < dayWorkChance && villagerData.workSpots && villagerData.workSpots.length > 0) {
            var spot = pickLocalSpot(villagerData.workSpots);
            goToSpot(spot.x, spot.y, spot.dir, true);
        } else if (p < 0.88) {
            if (Math.hypot(villagerData.home.x - currentX, villagerData.home.y - currentY) < 18) return;
            goToSpot(villagerData.home.x, villagerData.home.y, 0, false);
        } else {
            goToSpot(256 + ((villagerIndex % 5) - 2) * 14, 616, 0, false);
        }
    }

    Timer {
        id: decisionTimer
        interval: 12000
        running: root.simRunning && !root.isAway
        repeat: true
        onTriggered: {
            interval = 9500 + Math.floor(Math.random() * 14000);
            root.chooseNextDestination();
        }
    }
}
