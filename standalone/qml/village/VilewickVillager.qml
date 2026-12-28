import QtQuick
import "VillageSimEngine.js" as SimEngine

// Lively Hooded Minion & Skeleton for Vilewick (extends BaseVillager).
// Features: brisk corridor errands, color-matched animated working actions (broom, cooking,
// forging, watering, butterfly net, slime pellets, soapy dish-scrubbing), midnight skeleton
// card games, occasional sleepwalking, neon cape-dye mishap aura, and Overlord salutes!
BaseVillager {
    id: root

    idleCol: 1
    sleepOffsetY: 6
    sleepClipRows: 12
    sleepCuffW: 11
    actionSpriteSource: (villagerData && villagerData.actionSprite) ? villagerData.actionSprite : ""
    property bool pendingWorkOnArrival: false
    property bool initialized: false
    property int sleepStartHour: (villagerData && villagerData.sleepStartHour !== undefined) ? villagerData.sleepStartHour : 23
    property int sleepEndHour: (villagerData && villagerData.sleepEndHour !== undefined) ? villagerData.sleepEndHour : 6
    property int workAnimTick: 0
    readonly property bool keepWorkingEvening: !!(villagerData && villagerData.keepWorkingEvening)
    readonly property bool isSkeleton: !!(villagerData && (villagerData.id === "rattles" || villagerData.id === "clatter" || villagerData.id === "marrow"))
    readonly property bool isInsomniac: !!(villagerData && villagerData.isInsomniac)
    property bool isStargazing: false

    // Special comedic runtime states triggered by VilewickFeature!
    property bool neonDyeActive: false
    property bool isSleepwalking: false
    property bool saluting: false

    isNightWatch: !!(villagerData && villagerData.isNightWatch && (currentHour >= 19 || currentHour < 6))
    isSleeping: (isPossessed || isNightWatch || inSmiteTask || hasTaskOverride || isSleepwalking || isStargazing)
        ? false
        : (sleepStartHour > sleepEndHour
            ? (currentHour >= sleepStartHour || currentHour < sleepEndHour)
            : (currentHour >= sleepStartHour && currentHour < sleepEndHour))

    isActionSpot: (isWorking || keepWorkingEvening) && !isMoving && !isSleeping && !isSleepwalking && !saluting && !inDialogue && !isPossessed && !inSmiteTask && !isRepairing && bucketState.length === 0 && carriedItemIndex < 0 && actionSpriteSource.length > 0
    moveSpeed: isSleepwalking ? 18 : (isNightWatch ? 42 : 50)
    extraBobY: (!isSleeping && !isDragging && !isActionSpot)
        ? (saluting ? -3
            : (isMoving
                ? (currentFrame !== idleCol ? -1 : 0)
                : (isWorking ? ((workAnimTick % 4 === 1) ? -2 : 0) : 0)))
        : 0

    // Extra visual overlays: animated Neon-Pink/Cyan dye sparkles + pixel-art Sleepwalker zZ glyphs!
    extraVisuals: [
        Item {
            id: neonDyeAura
            visible: root.neonDyeActive
            anchors.centerIn: parent
            width: Math.round(root.drawW + 10)
            height: Math.round(root.drawH + 8)
            z: 6
            readonly property int phase: root.workAnimTick % 4
            readonly property bool alt: root.workAnimTick % 2 === 0
            // Top-left orbiting sparkle cross
            Item {
                x: Math.round([1, 4, 2, 0][neonDyeAura.phase])
                y: Math.round([4, 1, 0, 2][neonDyeAura.phase])
                width: 3; height: 3
                Rectangle { x: 1; y: 0; width: 1; height: 3; color: neonDyeAura.alt ? "#ff48d8" : "#38f6ff"; antialiasing: false }
                Rectangle { x: 0; y: 1; width: 3; height: 1; color: neonDyeAura.alt ? "#ff48d8" : "#38f6ff"; antialiasing: false }
                Rectangle { x: 1; y: 1; width: 1; height: 1; color: "#ffffff"; antialiasing: false }
            }
            // Top-right orbiting sparkle cross
            Item {
                x: Math.round(neonDyeAura.width - [4, 2, 5, 3][neonDyeAura.phase])
                y: Math.round([1, 3, 5, 2][neonDyeAura.phase])
                width: 3; height: 3
                Rectangle { x: 1; y: 0; width: 1; height: 3; color: neonDyeAura.alt ? "#38f6ff" : "#ff48d8"; antialiasing: false }
                Rectangle { x: 0; y: 1; width: 3; height: 1; color: neonDyeAura.alt ? "#38f6ff" : "#ff48d8"; antialiasing: false }
                Rectangle { x: 1; y: 1; width: 1; height: 1; color: "#ffffff"; antialiasing: false }
            }
            // Mid-left pixel dye splatter droplet
            Rectangle {
                x: Math.round([0, 2, 1, 3][neonDyeAura.phase])
                y: Math.round(neonDyeAura.height * 0.5 + [-2, 1, 3, -1][neonDyeAura.phase])
                width: 2; height: 2
                color: neonDyeAura.alt ? "#38f6ff" : "#ff48d8"
                antialiasing: false
            }
            // Mid-right pixel dye splatter droplet
            Rectangle {
                x: Math.round(neonDyeAura.width - [2, 4, 2, 3][neonDyeAura.phase])
                y: Math.round(neonDyeAura.height * 0.5 + [2, -2, 0, 3][neonDyeAura.phase])
                width: 2; height: 2
                color: neonDyeAura.alt ? "#ff48d8" : "#38f6ff"
                antialiasing: false
            }
            // Tiny floating 1px dye flecks (lower hem & crown)
            Rectangle {
                x: Math.round(neonDyeAura.width * 0.25 + [0, 3, 2, -1][neonDyeAura.phase])
                y: Math.round(neonDyeAura.height - 4 - [0, 2, 1, 3][neonDyeAura.phase])
                width: 1; height: 1; color: "#ff96ea"; antialiasing: false
            }
            Rectangle {
                x: Math.round(neonDyeAura.width * 0.72 + [-2, 0, 2, 1][neonDyeAura.phase])
                y: Math.round(neonDyeAura.height - 3 - [2, 0, 3, 1][neonDyeAura.phase])
                width: 1; height: 1; color: "#b8fbff"; antialiasing: false
            }
            Rectangle {
                x: Math.round(neonDyeAura.width * 0.5 + [-4, 3, -2, 4][neonDyeAura.phase])
                y: Math.round([1, 0, 2, 1][neonDyeAura.phase])
                width: 1; height: 1; color: neonDyeAura.alt ? "#ff48d8" : "#38f6ff"; antialiasing: false
            }
        },
        Item {
            visible: root.isSleepwalking
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.top
            anchors.bottomMargin: Math.round(2 + (root.workAnimTick % 2))
            width: 12; height: 9
            z: 14
            // Lowercase pixel 'z' (4x4) with 1px dark shadow
            Item {
                x: 0; y: 4; width: 4; height: 5
                Rectangle { x: 0; y: 1; width: 4; height: 1; color: "#b00c1422"; antialiasing: false }
                Rectangle { x: 2; y: 2; width: 1; height: 1; color: "#b00c1422"; antialiasing: false }
                Rectangle { x: 1; y: 3; width: 1; height: 1; color: "#b00c1422"; antialiasing: false }
                Rectangle { x: 0; y: 4; width: 4; height: 1; color: "#b00c1422"; antialiasing: false }
                Rectangle { x: 0; y: 0; width: 4; height: 1; color: "#eef8ff"; antialiasing: false }
                Rectangle { x: 2; y: 1; width: 1; height: 1; color: "#c8e0ff"; antialiasing: false }
                Rectangle { x: 1; y: 2; width: 1; height: 1; color: "#c8e0ff"; antialiasing: false }
                Rectangle { x: 0; y: 3; width: 4; height: 1; color: "#c8e0ff"; antialiasing: false }
            }
            // Uppercase pixel 'Z' (5x5) with 1px dark shadow
            Item {
                x: 6; y: 0; width: 5; height: 6
                Rectangle { x: 0; y: 1; width: 5; height: 1; color: "#b00c1422"; antialiasing: false }
                Rectangle { x: 3; y: 2; width: 1; height: 1; color: "#b00c1422"; antialiasing: false }
                Rectangle { x: 2; y: 3; width: 1; height: 1; color: "#b00c1422"; antialiasing: false }
                Rectangle { x: 1; y: 4; width: 1; height: 1; color: "#b00c1422"; antialiasing: false }
                Rectangle { x: 0; y: 5; width: 5; height: 1; color: "#b00c1422"; antialiasing: false }
                Rectangle { x: 0; y: 0; width: 5; height: 1; color: "#eef8ff"; antialiasing: false }
                Rectangle { x: 3; y: 1; width: 1; height: 1; color: "#c8e0ff"; antialiasing: false }
                Rectangle { x: 2; y: 2; width: 1; height: 1; color: "#c8e0ff"; antialiasing: false }
                Rectangle { x: 1; y: 3; width: 1; height: 1; color: "#c8e0ff"; antialiasing: false }
                Rectangle { x: 0; y: 4; width: 5; height: 1; color: "#c8e0ff"; antialiasing: false }
            }
        }
    ]

    function saluteOverlord(ox, oy) {
        if (isSleeping || isAway || isPossessed) return;
        faceTowards(ox, oy);
        saluting = true;
        showEmote("wave", 2400);
        saluteResetTimer.restart();
    }

    Timer {
        id: saluteResetTimer
        interval: 900
        repeat: false
        onTriggered: root.saluting = false
    }

    onReachedDestination: {
        if (isSleepwalking) {
            // Reached midnight snack spot in Kitchen -> pause briefly then drift back to bed!
            sleepwalkReturnTimer.restart();
            return;
        }
        if (pendingWorkOnArrival) {
            isWorking = true;
            if (villagerData && villagerData.workEmote && Math.random() < 0.45) {
                showEmote(villagerData.workEmote, 2200);
            }
        }
        pendingWorkOnArrival = false;
    }

    Timer {
        id: sleepwalkReturnTimer
        interval: 3500
        repeat: false
        onTriggered: {
            if (!root.isSleepwalking || !root.villagerData) return;
            var bed = root.villagerData.bed || root.villagerData.home;
            if (bed && Math.hypot(bed.x - root.currentX, bed.y - root.currentY) > 16) {
                root.navigateTo(bed.x, bed.y, 0);
            } else {
                root.isSleepwalking = false;
            }
        }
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
            } else if (!isSkeleton && !isNightWatch && currentHour >= 19 && currentHour < 23 && villagerData.hall) {
                setLocation(villagerData.hall.x, villagerData.hall.y, villagerData.hall.dir !== undefined ? villagerData.hall.dir : 0);
                isWorking = false;
            } else if (villagerData.workSpots && villagerData.workSpots.length > 0) {
                var ws = villagerData.workSpots[0];
                setLocation(ws.x, ws.y, ws.dir !== undefined ? ws.dir : 0);
                isWorking = true;
            } else if (villagerData.home) {
                setLocation(villagerData.home.x, villagerData.home.y, 0);
            }
        }
        initialized = true;
        scheduleTimer.interval = 1200 + ((villagerIndex * 430) % 5200);
        scheduleTimer.start();
    }

    function chooseNextDestination() {
        if (!villagerData || isAway || inDialogue || waitingForMeetup || isPossessed || isDragging || busyWithEvent || inSmiteTask || hasTaskOverride || isSleepwalking || carriedItemIndex >= 0) return;

        // Midnight Skeleton Card Game in the empty Minion Canteen (23:00 - 05:00)!
        if (isSkeleton && (currentHour >= 23 || currentHour < 5) && villagerData.midnightCardSpot) {
            var cs = villagerData.midnightCardSpot;
            if (Math.hypot(cs.x - currentX, cs.y - currentY) > 12) {
                pendingWorkOnArrival = false;
                isWorking = false;
                navigateTo(cs.x, cs.y, cs.dir !== undefined ? cs.dir : 0);
            } else if (Math.random() < 0.4) {
                showEmote("note", 2000);
            }
            return;
        }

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
                isWorking = false;
                navigateTo(gaze.x, gaze.y, gaze.dir !== undefined ? gaze.dir : 0);
            } else if (Math.random() < 0.45) {
                showEmote("note", 2000);
            }
            return;
        }
        if (!isSkeleton && !isNightWatch && currentHour >= 19 && currentHour < 23 && villagerData.hall) {
            if (Math.hypot(villagerData.hall.x - currentX, villagerData.hall.y - currentY) > 10) {
                pendingWorkOnArrival = false;
                navigateTo(villagerData.hall.x, villagerData.hall.y, villagerData.hall.dir !== undefined ? villagerData.hall.dir : 0);
            } else if (Math.random() < 0.35) {
                showEmote(keepWorkingEvening ? "wave" : "toast", 2000);
            }
            return;
        }
        if (isWorking && Math.random() < 0.22) {
            if (villagerData.workEmote && Math.random() < 0.55) showEmote(villagerData.workEmote, 2000);
            return;
        }
        if (villagerData.workSpots && villagerData.workSpots.length > 0) {
            var ws = pickWorkSpot();
            if (Math.hypot(ws.x - currentX, ws.y - currentY) < 10 && villagerData.workSpots.length > 1) {
                ws = villagerData.workSpots[(Math.floor(Math.random() * villagerData.workSpots.length) + 1) % villagerData.workSpots.length];
            }
            var dst = spreadDestinationFn ? spreadDestinationFn(villagerData.id, ws.x, ws.y) : ws;
            pendingWorkOnArrival = true;
            navigateTo(dst.x, dst.y, ws.dir !== undefined ? ws.dir : 0);
        } else if (villagerData.home) {
            pendingWorkOnArrival = false;
            navigateTo(villagerData.home.x, villagerData.home.y, 0);
        }
    }

    Timer {
        id: scheduleTimer
        interval: 6000
        running: root.simRunning && !root.isAway
        repeat: true
        onTriggered: {
            interval = 4500 + Math.floor(Math.random() * 5200);
            root.chooseNextDestination();
        }
    }

    Timer {
        interval: 520 + (root.villagerIndex % 5) * 90
        running: root.simRunning && (root.isWorking || root.neonDyeActive) && !root.isMoving && !root.isSleeping && !root.inDialogue && !root.isPossessed
        repeat: true
        onTriggered: {
            root.workAnimTick = (root.workAnimTick + 1) % 16;
            if (root.workAnimTick === 8 && root.villagerData && root.villagerData.workEmote && Math.random() < 0.28) {
                root.showEmote(root.villagerData.workEmote, 1900);
            }
        }
    }

    // Insomniac stargazer loop: occasionally steps out for ~42s between 00:00 and 04:30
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
