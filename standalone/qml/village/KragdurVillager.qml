import QtQuick
import "KragdurData.js" as KragData

// Village 4 (Kragdûr Hold) villager — extends BaseVillager.
// Now inherits unified 1.25x canonical scale, drag-and-drop, WASD possession,
// delivery cargo icons, and watch lantern while preserving mine cutaway & Mead Hall feast animations.
BaseVillager {
    id: root

    dataModule: KragData
    idleCol: (villagerData && villagerData.id === "vagrant") ? 0 : 1
    actionSpriteSource: (villagerData && villagerData.actionSprite) ? villagerData.actionSprite : ""

    property bool pendingWorkOnArrival: false
    property bool isInsideMine: false
    property bool pendingMineOnArrival: false
    property string activeMineLabel: ""
    property bool initialized: false

    readonly property bool isChild: !!(villagerData && villagerData.isChild)
    readonly property string vid: villagerData ? villagerData.id : ""
    readonly property int timeMins: currentHour * 60 + currentMinute
    readonly property bool isLamplighter: (vid === "gob_wick" && (currentHour >= 18 || currentHour < 2))
    readonly property bool isNightMiner: (vid === "undin" || vid === "sigrun" || vid === "kaeld" || vid === "dondar" || vid === "gob_clank" || vid === "gob_ratchet")
    readonly property bool isLateHallCrew: (vid === "thorv" || vid === "hvedra" || vid === "brevik")
    readonly property bool isEarlyRiser: (vid === "hrothgar")
    readonly property bool isNightShiftActive: isNightMiner && (currentHour >= 22 || currentHour < 2)
    readonly property bool isDawnForgeActive: isEarlyRiser && (currentHour >= 4 && currentHour < 7)
    readonly property string jobType: (villagerData && villagerData.jobType) ? villagerData.jobType : "mine"
    readonly property string jobLabel: (villagerData && villagerData.jobLabel) ? villagerData.jobLabel : "Working the mines"
    readonly property bool vagrantNeedsShelter: !!(villagerData && villagerData.id === "vagrant" && villagerData.shelter && !isPossessed && (isRaining || isSnowing || currentHour >= 19 || currentHour < 6))

    onVagrantNeedsShelterChanged: {
        if (!initialized) return;
        chooseNextDestination();
    }

    isUnderMountain: KragData.isInsideMountain(currentX, currentY) || isInsideMine
    isNightWatch: (vid === "vermund" && (currentHour >= 21 || currentHour < 5)) || isLamplighter
    isSleeping: (isPossessed || inSmiteTask || hasTaskOverride || (villagerData && villagerData.neverSleeps)) ? false : (vid === "vermund"
        ? (currentHour >= 6 && currentHour < 13)
        : (vid === "gob_wick" ? (currentHour >= 3 && currentHour < 10)
        : (isNightMiner ? (currentHour >= 2 && currentHour < 9)
        : (isLateHallCrew ? (currentHour >= 2 && currentHour < 8)
        : (isEarlyRiser ? (currentHour >= 0 && currentHour < 4)
        : (currentHour < 7))))))

    readonly property bool isMorningPrep: (!isSleeping && !isNightWatch && timeMins >= 420 && timeMins < 480)
    readonly property bool isMiddayBreak: (!isSleeping && !isNightWatch && timeMins >= 720 && timeMins < 810)
    readonly property bool isEveningSocial: (!isSleeping && !isNightWatch && !isNightShiftActive && !isDawnForgeActive
        && (currentHour >= 18 || (isLateHallCrew && currentHour >= 0 && currentHour < 2)))
    readonly property string routinePhase: isSleeping ? "sleep"
        : (isNightWatch ? "watch" : (isNightShiftActive ? "nightshift" : (isDawnForgeActive ? "dawnforge" : (isMorningPrep ? "morning" : (isMiddayBreak ? "midday" : (isEveningSocial ? "feast" : "work"))))))

    isActionSpot: isWorking && !isMoving && !isSleeping && !inDialogue && !isPossessed && !inSmiteTask && !isRepairing && bucketState.length === 0 && carriedItemIndex < 0 && actionSpriteSource.length > 0 && jobType !== "guard" && jobType !== "watch"
    moveSpeed: (isNightWatch ? 34 : 42) * (isRaining && !isSleeping ? 1.25 : 1.0)

    // Great Mead Hall evening feast animation state
    readonly property bool isAtFeast: isEveningSocial && !isMoving && !isSleeping && !isAway && !isPossessed
                                      && currentX >= 238 && currentX <= 534 && currentY >= 486 && currentY <= 608
    property string feastPose: "idle"
    property int feastTick: 0
    property int feastBobY: 0
    readonly property bool holdingTankard: isAtFeast && !isActionSpot
                                           && (feastPose === "toast" || feastPose === "drink")
                                           && !(villagerData && villagerData.isChild && villagerData.species === "dwarf")

    extraBobY: feastBobY
    blanketColor: "#4c4654"
    blanketBorderColor: "#8c8296"

    extraVisuals: [
        Canvas {
            id: tankardCanvas
            visible: root.holdingTankard
            x: (root.facingDirection === 1) ? 0 : (root.drawW - 9)
            y: (root.feastPose === "toast") ? 4 : 9
            width: 9
            height: 9
            onPaint: {
                var ctx = getContext("2d");
                ctx.clearRect(0, 0, width, height);
                if (!root.holdingTankard) return;
                ctx.fillStyle = "#3a2210";
                ctx.fillRect(1, 2, 6, 7);
                ctx.fillStyle = "#c88628";
                ctx.fillRect(2, 3, 4, 5);
                ctx.fillStyle = "#e8ad48";
                ctx.fillRect(3, 3, 2, 5);
                ctx.fillStyle = "#fff5d8";
                ctx.fillRect(2, 1, 4, 2);
                ctx.fillStyle = "#7a4a1c";
                ctx.fillRect(6, 4, 2, 3);
            }
        }
    ]

    onReachedDestination: {
        if (pendingWorkOnArrival) {
            isWorking = true;
            if (pendingMineOnArrival) isInsideMine = true;
        }
        pendingWorkOnArrival = false;
        pendingMineOnArrival = false;
    }

    onIsRainingChanged: { if (initialized && isChild && isRaining && !isSleeping) chooseNextDestination(); }
    onIsSnowingChanged: { if (initialized && isChild && isSnowing && !isSleeping) chooseNextDestination(); }

    onRoutinePhaseChanged: {
        if (!initialized) return;
        if (isSleeping) { isWorking = false; isInsideMine = false; }
        chooseNextDestination();
    }

    Component.onCompleted: {
        if (villagerData) {
            if (vagrantNeedsShelter) {
                currentX = villagerData.shelter.x; currentY = villagerData.shelter.y; facingDirection = villagerData.shelter.dir || 0; isWorking = false;
            } else if (isSleeping && villagerData.bed) {
                currentX = villagerData.bed.x; currentY = villagerData.bed.y; facingDirection = 0; isWorking = false;
            } else if (isNightShiftActive) {
                var nsSpawn = (villagerIndex % 2 === 0) ? { x: 252, y: 372, dir: 3 } : { x: 724, y: 196, dir: 3 };
                currentX = nsSpawn.x; currentY = nsSpawn.y; facingDirection = nsSpawn.dir; isWorking = true;
            } else if (isDawnForgeActive) {
                currentX = 252; currentY = 372; facingDirection = 3; isWorking = true;
            } else if (isEveningSocial && villagerData.hall) {
                currentX = villagerData.hall.x; currentY = villagerData.hall.y;
                facingDirection = villagerData.hall.dir !== undefined ? villagerData.hall.dir : 3;
                isWorking = (jobType === "music" || jobType === "tavern" || jobType === "brew");
            } else if (isMiddayBreak && villagerData.lunch) {
                currentX = villagerData.lunch.x; currentY = villagerData.lunch.y;
                facingDirection = villagerData.lunch.dir !== undefined ? villagerData.lunch.dir : 3;
                isWorking = (jobType === "tavern" || jobType === "bake" || jobType === "market");
            } else if (isMorningPrep && villagerData.home) {
                currentX = villagerData.home.x; currentY = villagerData.home.y; facingDirection = 0;
                isWorking = (jobType === "bake" || jobType === "tavern");
            } else if (villagerData.workSpots && villagerData.workSpots.length > 0) {
                var ws = villagerData.workSpots[villagerIndex % villagerData.workSpots.length];
                if (ws.inMine && villagerData.workSpots.length > 1) ws = villagerData.workSpots[villagerData.workSpots.length - 1];
                if ((villagerIndex % 3 === 1) && villagerData.home) {
                    currentX = villagerData.home.x; currentY = villagerData.home.y; facingDirection = 0; isWorking = false;
                    Qt.callLater(function() { root.chooseNextDestination(); });
                } else {
                    currentX = ws.x; currentY = ws.y; facingDirection = ws.dir || 0;
                    isWorking = true; isInsideMine = !!ws.inMine; activeMineLabel = ws.mineLabel || "";
                }
            } else if (villagerData.home) {
                currentX = villagerData.home.x; currentY = villagerData.home.y;
            }
        }
        initialized = true;
        decisionTimer.interval = 3200 + ((villagerIndex * 820) % 8500);
        decisionTimer.start();
    }

    function pickLocalSpot(spots) {
        if (!spots || spots.length === 0) return null;
        if (spots.length === 1) return spots[0];
        var local = [];
        for (var i = 0; i < spots.length; i++) {
            var d = Math.hypot(spots[i].x - currentX, spots[i].y - currentY);
            if (d > 6 && d <= 220) local.push(spots[i]);
        }
        if (local.length > 0 && Math.random() < 0.72) return local[Math.floor(Math.random() * local.length)];
        return spots[Math.floor(Math.random() * spots.length)];
    }

    function goToSpot(tx, ty, endDir, startWorkOnArrival, enterMineOnArrival, mineLabel) {
        isWorking = false;
        isInsideMine = false;
        pendingWorkOnArrival = !!startWorkOnArrival;
        pendingMineOnArrival = !!enterMineOnArrival;
        activeMineLabel = mineLabel || "";
        navigateTo(tx, ty, endDir !== undefined ? endDir : 0);
        if (!isMoving && pendingWorkOnArrival) {
            isWorking = true;
            if (pendingMineOnArrival) isInsideMine = true;
        }
    }

    function chooseNextDestination() {
        if (!villagerData || isAway || inDialogue || waitingForMeetup || isPossessed || isDragging || busyWithEvent || inSmiteTask || hasTaskOverride || carriedItemIndex >= 0) return;

        if (vagrantNeedsShelter) {
            var vSh = villagerData.shelter;
            if (Math.hypot(vSh.x - currentX, vSh.y - currentY) > 10) goToSpot(vSh.x, vSh.y, vSh.dir || 0, false, false, "");
            return;
        }

        if (isSleeping) {
            isInsideMine = false;
            var bed = villagerData.bed || villagerData.home;
            if (Math.hypot(bed.x - currentX, bed.y - currentY) > 5) goToSpot(bed.x, bed.y, 0, false, false, "");
            else { setLocation(currentX, currentY, 0); isWorking = false; }
            return;
        }
        if (isChild && (isRaining || isSnowing) && !isUnderMountain && villagerData.home) {
            var ch = villagerData.home;
            if (Math.hypot(ch.x - currentX, ch.y - currentY) > 18 || isSpotCrowded(currentX, currentY, 18.0)) {
                goToSpot(ch.x, ch.y, 0, false, false, "");
            }
            return;
        }
        if (isNightShiftActive) {
            if (isWorking && !isMoving && Math.random() < 0.55) return;
            var nsChoice = Math.random();
            if (nsChoice < 0.30) {
                goToSpot(252, 372, 3, true, false, "");
            } else if (nsChoice < 0.60) {
                goToSpot(724, 196, 3, true, false, "");
            } else if (villagerData.workSpots && villagerData.workSpots.length > 0) {
                var nws = pickLocalSpot(villagerData.workSpots);
                goToSpot(nws.x, nws.y, nws.dir !== undefined ? nws.dir : 0, true, !!nws.inMine, nws.mineLabel || "");
            }
            return;
        }
        if (isDawnForgeActive) {
            if (Math.hypot(252 - currentX, 372 - currentY) > 16) goToSpot(252, 372, 3, true, false, "");
            else isWorking = true;
            return;
        }
        if (isMorningPrep) {
            if (jobType === "bake" || jobType === "tavern") {
                var es = villagerData.workSpots[0];
                goToSpot(es.x, es.y, es.dir, true, false, "");
                return;
            }
            var mDest = (villagerIndex % 3 === 0) ? { x: 865, y: 392, dir: 3 }
                      : ((villagerIndex % 3 === 1) ? villagerData.hall : villagerData.home);
            if (mDest && Math.hypot(mDest.x - currentX, mDest.y - currentY) > 22) goToSpot(mDest.x, mDest.y, mDest.dir !== undefined ? mDest.dir : 0, false, false, "");
            return;
        }
        if (isMiddayBreak) {
            var lpt = villagerData.lunch || villagerData.hall;
            if (!lpt || (Math.hypot(lpt.x - currentX, lpt.y - currentY) < 20 && Math.random() < 0.78)) return;
            goToSpot(lpt.x, lpt.y, lpt.dir !== undefined ? lpt.dir : 3, (jobType === "tavern" || jobType === "bake" || jobType === "market"), false, "");
            return;
        }
        if (isEveningSocial) {
            var hpt = (eveningTarget && eveningTarget.spot) ? eveningTarget.spot : (villagerData.hall || { x: 365, y: 560, dir: 3 });
            var keepWork = (jobType === "tavern" || jobType === "music" || jobType === "brew");
            if (jobType === "tavern" || jobType === "brew") {
                var barSpots = [{ x: 268, y: 516, dir: 0 }, { x: 296, y: 516, dir: 0 }, { x: 324, y: 516, dir: 0 }, { x: 344, y: 516, dir: 0 }];
                var bs = pickFreeSpot(barSpots, undefined, 20.0);
                if (bs) goToSpot(bs.x, bs.y, bs.dir, true, false, "");
                return;
            }
            var inMeadHall = (currentX >= 242 && currentX <= 530 && currentY >= 490 && currentY <= 604);
            if (inMeadHall) {
                if (!isSpotCrowded(currentX, currentY, 18.0) && Math.random() < 0.62) { isWorking = keepWork; return; }
                if (Math.random() < 0.45) { goToSpot(hpt.x, hpt.y, hpt.dir !== undefined ? hpt.dir : 3, keepWork, false, ""); return; }
                var mingle = [
                    { x: 276, y: 534, dir: 3 }, { x: 312, y: 534, dir: 3 }, { x: 402, y: 548, dir: 3 },
                    { x: 460, y: 548, dir: 3 }, { x: 356, y: 574, dir: 3 }, { x: 422, y: 574, dir: 3 }
                ];
                var ms = pickFreeSpot(mingle, undefined, 22.0);
                if (ms) goToSpot(ms.x, ms.y, ms.dir, keepWork, false, "");
                return;
            }
            goToSpot(hpt.x, hpt.y, hpt.dir !== undefined ? hpt.dir : 3, keepWork, false, "");
            return;
        }
        if (isWorking && Math.random() < (isInsideMine ? 0.38 : (isNightWatch ? 0.28 : 0.40))) return;
        var kComm = KragData.COMMUNITY_SPOTS || [];
        if (kComm.length > 0 && Math.random() < 0.24) {
            var kc = kComm[Math.floor(Math.random() * kComm.length)];
            goToSpot(kc.x, kc.y, kc.dir !== undefined ? kc.dir : 0, true, false, "");
        } else if (Math.random() < 0.88 && villagerData.workSpots && villagerData.workSpots.length > 0) {
            var ws = pickLocalSpot(villagerData.workSpots);
            goToSpot(ws.x, ws.y, ws.dir, true, !!ws.inMine, ws.mineLabel || "");
        } else if (villagerData.lunch) {
            goToSpot(villagerData.lunch.x, villagerData.lunch.y, villagerData.lunch.dir || 3, false, false, "");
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

    Timer {
        interval: 340 + ((root.villagerIndex * 43) % 120)
        running: root.simRunning && root.isAtFeast
        repeat: true
        onRunningChanged: {
            if (!running) { root.feastBobY = 0; root.feastPose = "idle"; if (!root.isMoving) root.currentFrame = 1; }
        }
        onTriggered: {
            root.feastTick = (root.feastTick + 1) % 24;
            var phase = (root.feastTick + root.villagerIndex * 3) % 16;
            if (root.jobType === "music") {
                root.feastPose = "dance"; root.feastBobY = (root.feastTick % 2 === 0) ? -1 : 0;
                if (root.feastTick % 7 === 0) root.showEmote("note", 2200);
            } else if (root.jobType === "tavern" || root.jobType === "brew") {
                root.feastPose = (phase < 8) ? "toast" : "chat"; root.feastBobY = (root.feastTick % 2 === 0) ? -1 : 0;
                if (root.feastTick % 9 === 0) root.showEmote("mug", 2000);
            } else {
                if (phase === 0) {
                    var r = Math.random();
                    root.feastPose = r < 0.34 ? "toast" : (r < 0.60 ? "drink" : (r < 0.84 ? "dance" : "chat"));
                    if (Math.random() < 0.24 && root.activeEmote.length === 0) {
                        if (root.feastPose === "toast") root.showEmote("mug", 1900);
                        else if (root.feastPose === "dance") root.showEmote("note", 1900);
                        else if (root.feastPose === "chat") root.showEmote("heart", 1800);
                    }
                }
                root.feastBobY = (root.feastPose === "dance" || root.feastPose === "toast") ? ((root.feastTick % 2 === 0) ? -2 : 0) : 0;
            }
            tankardCanvas.requestPaint();
        }
    }
}
