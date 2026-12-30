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

    readonly property bool isChild: !!(villagerData && villagerData.isChild)
    readonly property bool isWerewolf: !(villagerData && villagerData.neverWerewolf) && (currentHour >= 20 || currentHour < 5)
    readonly property string jobType: (villagerData && villagerData.jobType) ? villagerData.jobType : "market"
    readonly property string jobLabel: (villagerData && villagerData.jobLabel) ? villagerData.jobLabel : "Working craft"
    readonly property bool vagrantNeedsShelter: !!(villagerData && villagerData.id === "vagrant" && villagerData.shelter && !isPossessed && (isRaining || isSnowing || currentHour >= 19 || currentHour < 6))

    onVagrantNeedsShelterChanged: {
        if (!initialized) return;
        chooseNextDestination();
    }

    readonly property bool isMorningCaretaker: !!(villagerData && (villagerData.id === "talia" || villagerData.id === "garrick"))
    readonly property bool isPreNoonStirrer: !!(villagerData && (villagerData.id === "pip" || villagerData.id === "nyx"))

    isSleeping: {
        if (isPossessed || inSmiteTask || hasTaskOverride || (villagerData && villagerData.neverSleeps)) return false;
        if (isMorningCaretaker) return (currentHour >= 5 && currentHour < 9);
        if (isPreNoonStirrer) return (currentHour >= 5 && (currentHour < 10 || (currentHour === 10 && currentMinute < 30)));
        return (currentHour >= 5 && currentHour < 12);
    }
    isNightWatch: (jobType === "watch") && (currentHour >= 18 || currentHour < 6)

    // Unified 1.25x scale across BOTH human (16x20 -> 20x25) and werewolf/golem/corvid (24x24 -> 30x30) forms!
    frameW: (villagerData && villagerData.frameW) ? villagerData.frameW : (isWerewolf ? 24 : 16)
    frameH: (villagerData && villagerData.frameH) ? villagerData.frameH : (isWerewolf ? 24 : 20)
    spriteSource: !villagerData ? "" : (isWerewolf ? villagerData.werewolfSprite : villagerData.humanSprite)
    actionSpriteSource: !villagerData ? "" : (isWerewolf ? (villagerData.wolfActionSprite || "") : (villagerData.humanActionSprite || ""))
    isActionSpot: isWorking && !isMoving && !isSleeping && !inDialogue && !isPossessed && !inSmiteTask && !isRepairing && bucketState.length === 0 && carriedItemIndex < 0 && actionSpriteSource.length > 0
    moveSpeed: (isWerewolf ? 46 : 36) * (isRaining && !isSleeping ? 1.22 : 1.0)

    blanketColor: "#3e3a4c"
    blanketBorderColor: "#8a82a4"

    SequentialAnimation {
        id: transformAnim
        NumberAnimation { target: root; property: "transformGlow"; from: 0.95; to: 0.0; duration: 950; easing.type: Easing.OutCubic }
    }

    onIsRainingChanged: { if (initialized && isChild && isRaining && !isSleeping) chooseNextDestination(); }
    onIsSnowingChanged: { if (initialized && isChild && isSnowing && !isSleeping) chooseNextDestination(); }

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
                var ang = (villagerIndex / Math.max(1, DuskData.VILLAGERS.length)) * Math.PI * 2;
                currentX = 1304 + Math.cos(ang) * (20 + (villagerIndex % 3) * 10);
                currentY = 718 + Math.sin(ang) * (14 + (villagerIndex % 3) * 7);
                facingDirection = (currentY < 718) ? 0 : 3; isWorking = false;
            } else if (villagerData.workSpots && villagerData.workSpots.length > 0) {
                var ws = villagerData.workSpots[villagerIndex % villagerData.workSpots.length];
                if ((villagerIndex % 3 === 1) && villagerData.home) {
                    currentX = villagerData.home.x; currentY = villagerData.home.y; facingDirection = 0; isWorking = false;
                    Qt.callLater(function() { root.chooseNextDestination(); });
                } else {
                    currentX = ws.x; currentY = ws.y; facingDirection = ws.dir || 0; isWorking = true;
                }
            } else if (villagerData.home) {
                currentX = villagerData.home.x; currentY = villagerData.home.y; facingDirection = 0; isWorking = false;
            }
        }
        initialized = true;
        decisionTimer.interval = 3200 + ((villagerIndex * 830) % 8500);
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
        isWorking = false;
        pendingWorkOnArrival = !!startWorkOnArrival;
        navigateTo(tx, ty, endDir !== undefined ? endDir : 0);
        if (!isMoving && pendingWorkOnArrival) isWorking = true;
    }

    function chooseNextDestination() {
        if (!villagerData || isAway || inDialogue || waitingForMeetup || isPossessed || isDragging || busyWithEvent || inSmiteTask || hasTaskOverride || carriedItemIndex >= 0) return;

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
        if (isChild && (isRaining || isSnowing) && villagerData.home) {
            var ch = villagerData.home;
            if (Math.hypot(ch.x - currentX, ch.y - currentY) > 18 || isSpotCrowded(currentX, currentY, 18.0)) {
                goToSpot(ch.x, ch.y, 0, false);
            }
            return;
        }
        if (isWerewolf) {
            var r = Math.random();
            if (currentHour === 0 && jobType !== "watch") {
                if (Math.hypot(1304 - currentX, 718 - currentY) < 62) {
                    if (Math.random() < 0.52) showEmote("note", 2200);
                    return;
                }
                if (r < 0.48) {
                    var ang = (villagerIndex / Math.max(1, DuskData.VILLAGERS.length)) * Math.PI * 2;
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
                var pick = pickFreeSpot(spots, undefined, 22.0);
                if (pick) goToSpot(pick.x, pick.y, pick.dir, false);
            }
            return;
        }
        if (isWorking && Math.random() < 0.38) return;
        var p = Math.random();
        var commSpots = DuskData.COMMUNITY_SPOTS || [
            { x: 268, y: 286, dir: 3 }, { x: 548, y: 298, dir: 3 },
            { x: 742, y: 298, dir: 3 }, { x: 642, y: 416, dir: 0 }, { x: 892, y: 416, dir: 3 }
        ];
        var dayWorkChance = (jobType === "watch") ? 0.82 : 0.68;
        if (p < dayWorkChance && villagerData.workSpots && villagerData.workSpots.length > 0) {
            var spot = pickLocalSpot(villagerData.workSpots);
            goToSpot(spot.x, spot.y, spot.dir, true);
        } else {
            var cPick = pickFreeSpot(commSpots, undefined, 22.0);
            if (cPick) goToSpot(cPick.x, cPick.y, cPick.dir !== undefined ? cPick.dir : 0, true);
        }
    }

    Timer {
        id: decisionTimer
        interval: 8000
        running: root.simRunning && !root.isAway
        repeat: true
        onTriggered: {
            interval = 5800 + Math.floor(Math.random() * 8800);
            root.chooseNextDestination();
        }
    }
}
