import QtQuick
import "VillageData.js" as VillageData

// Village 1 (Widgetwick) villager — extends BaseVillager with Widgetwick's daily schedule & action zones.
BaseVillager {
    id: root

    dataModule: VillageData
    idleCol: 0
    sleepOffsetY: 1
    actionSpriteSource: (villagerData && villagerData.actionSprite) ? villagerData.actionSprite : ""

    readonly property bool isChild: !!(villagerData && villagerData.isChild)
    readonly property bool neverSleeps: !!(villagerData && villagerData.neverSleeps)
    readonly property bool worksLate: !!(villagerData && villagerData.worksLate)
    readonly property bool isEarlyBaker: !!(villagerData && villagerData.id === "astrid" && currentHour >= 4 && currentHour < 6)
    readonly property bool isClosingTavern: !!(villagerData && villagerData.id === "leif" && currentHour === 0)
    readonly property bool isLateTavernStraggler: !!(villagerData && currentHour === 0 && (villagerData.id === "soren" || villagerData.id === "ragnar" || villagerData.id === "gunnar"))
    property bool isStargazing: false
    readonly property bool isNightInsomniac: !!(villagerData && (villagerData.id === "vera" || villagerData.id === "fenn"))
    readonly property bool inInsomniacWindow: (currentHour >= 0 && (currentHour < 4 || (currentHour === 4 && currentMinute <= 30)))
    readonly property bool vagrantNeedsShelter: !!(villagerData && villagerData.id === "vagrant" && villagerData.shelter && !isPossessed && (isRaining || isSnowing || currentHour >= 19 || currentHour < 6))

    onVagrantNeedsShelterChanged: {
        if (vagrantNeedsShelter && simRunning && !isDragging && !isPossessed) {
            var vShelters = [
                villagerData.shelter,
                { x: 160, y: 92, dir: 0 },
                { x: 280, y: 92, dir: 0 },
                { x: 214, y: 84, dir: 0 },
                { x: 142, y: 66, dir: 0 }
            ];
            if (!isAtAnySpot(vShelters, 18) || isSpotCrowded(currentX, currentY, 18.0)) {
                var sh = pickFreeSpot(vShelters, 0, 22.0);
                if (sh) {
                    targetFacingDir = (sh.dir !== undefined) ? sh.dir : 0;
                    navigateTo(VillageData.getPath({ x: currentX, y: currentY }, sh));
                }
            }
        }
    }

    function _sendChildHomeIfNeeded() {
        if (!root.isChild || !root.simRunning || root.isSleeping || root.isPossessed || root.isDragging || root.inDialogue || root.waitingForMeetup || root.busyWithEvent || root.inSmiteTask || root.hasTaskOverride || !root.villagerData || !root.villagerData.home) return false;
        if (!(root.isRaining || root.isSnowing)) return false;
        var home = root.villagerData.home;
        var homeB = VillageData.getBuilding(home.x, home.y);
        var curB = VillageData.getBuilding(root.currentX, root.currentY);
        var alreadyHome = homeB ? (curB && curB.id === homeB.id) : (Math.hypot(home.x - root.currentX, home.y - root.currentY) <= 18);
        if (alreadyHome && !root.isSpotCrowded(root.currentX, root.currentY, 18.0)) return true;
        root.targetFacingDir = 0;
        root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, home));
        return true;
    }

    onIsRainingChanged: { if (isRaining) _sendChildHomeIfNeeded(); }
    onIsSnowingChanged: { if (isSnowing) _sendChildHomeIfNeeded(); }

    isNightWatch: !!(villagerData && villagerData.id === "lina" && (currentHour >= 19 || currentHour < 6))
    isSleeping: (neverSleeps || isPossessed || inSmiteTask || hasTaskOverride || isEarlyBaker || isClosingTavern || isLateTavernStraggler || isStargazing)
        ? false
        : (worksLate
            ? (currentHour >= (villagerData.sleepStartHour || 2) && currentHour < (villagerData.sleepEndHour || 6))
            : (isChild
                ? (currentHour > 20 || (currentHour === 20 && currentMinute >= 30) || currentHour < 7 || (currentHour === 7 && currentMinute < 30))
                : (isNightWatch ? false : (currentHour >= 23 || currentHour < 6 || (currentHour === 6 && currentMinute < 30)))))

    moveSpeed: (isMounted ? 68 : (isNightWatch ? 32 : (isChild ? 54 : 44))) * (isRaining && !isSleeping ? 1.32 : 1.0)
    property int nightWatchIdx: 0

    signal archeryShotFired(real sx, real sy)

    onActionFrameAdvanced: function(frame) {
        if (frame === 2 && villagerData && villagerData.id === "ragnar") {
            archeryShotFired(currentX + 6, currentY - 10);
        }
    }

    isActionSpot: {
        if (!villagerData || actionSpriteSource.length === 0) return false;
        if (isMoving || inDialogue || isSleeping || carriedItemIndex >= 0 || isMounted || inBoat || isPossessed || inSmiteTask || isRepairing || bucketState.length > 0) return false;
        var vid = villagerData.id;
        if (vid === "soren") {
            return (currentHour >= 7 && currentHour < 23 && currentHour !== 12) && (
                (currentX >= 694 && currentX <= 746 && currentY >= 584 && currentY <= 622) ||
                (currentX >= 190 && currentX <= 245 && currentY >= 174 && currentY <= 226) ||
                (currentX >= 120 && currentX <= 156 && currentY >= 280 && currentY <= 316));
        }
        if (vid === "lina") {
            return (currentHour >= 17 && currentHour < 23) || (currentX >= 254 && currentX <= 294 && currentY >= 230 && currentY <= 258);
        }
        if (currentHour < 7 || currentHour >= 20 || currentHour === 12) return false;
        var zones = {
            einar:   [505, 582, 332, 425], thorfinn: [585, 738, 256, 425],
            thorold: [1326, 1368, 146, 206], gunnar: [688, 718, 50, 160],
            hakon:   [290, 380, 294, 394], sigurd:   [804, 914, 152, 208],
            malik:   [424, 506, 588, 624], bram:     [1154, 1236, 376, 422],
            astrid:  [342, 456, 464, 546], arnheid:  [52, 120, 160, 250],
            freya:   [814, 930, 368, 422], rowan:    [1332, 1444, 536, 594],
            tove:    [1112, 1188, 144, 198], maren:  [984, 1128, 468, 582],
            felyne_peaches: [984, 1128, 468, 582], bryn: [788, 948, 474, 548],
            alden:   [254, 530, 698, 760], oskar:    [1084, 1168, 724, 772],
            henrik:  [640, 708, 696, 748], ragnar:   [1316, 1368, 416, 468]
        };
        var z = zones[vid];
        return z ? (currentX >= z[0] && currentX <= z[1] && currentY >= z[2] && currentY <= z[3]) : false;
    }

    function pickLocalWorkSpot(spots) {
        if (!spots || spots.length === 0) return villagerData.work || villagerData.home;
        if (spots.length === 1) return spots[0];
        var local = [];
        for (var i = 0; i < spots.length; i++) {
            var d = Math.hypot(spots[i].x - currentX, spots[i].y - currentY);
            if (d > 6 && d <= 180) local.push(spots[i]);
        }
        if (local.length > 0 && Math.random() < 0.70) return local[Math.floor(Math.random() * local.length)];
        return spots[Math.floor(Math.random() * spots.length)];
    }

    Timer {
        id: roamTimer
        interval: 9000 + ((root.villagerIndex % 10) * 1800) + Math.floor(Math.random() * 8000)
        running: root.simRunning
        repeat: true
        onTriggered: {
            var nextBase = root.isNightWatch ? 15000 : ((root.villagerData && (root.villagerData.id === "einar" || root.villagerData.id === "thorfinn" || root.villagerData.id === "thorold")) ? 26000 : 20000);
            roamTimer.interval = nextBase + Math.floor(Math.random() * (root.isNightWatch ? 7000 : 18000));

            if (!root.simRunning || root.isPossessed || root.isDragging || root.isMoving || !root.villagerData || root.inDialogue || root.waitingForMeetup || root.carriedItemIndex >= 0 || root.isMounted || root.inBoat || root.busyWithEvent || root.inSmiteTask || root.hasTaskOverride) return;

            var h = root.currentHour;
            var data = root.villagerData;

            if (root.vagrantNeedsShelter) {
                var vShelters = [
                    data.shelter,
                    { x: 160, y: 92, dir: 0 },
                    { x: 280, y: 92, dir: 0 },
                    { x: 214, y: 84, dir: 0 },
                    { x: 142, y: 66, dir: 0 }
                ];
                if (!root.isAtAnySpot(vShelters, 18) || root.isSpotCrowded(root.currentX, root.currentY, 18.0)) {
                    var vSh = root.pickFreeSpot(vShelters, 0, 22.0);
                    if (vSh) {
                        root.targetFacingDir = (vSh.dir !== undefined) ? vSh.dir : 0;
                        root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, vSh));
                    }
                }
                return;
            }

            if (root.isEarlyBaker) {
                var bakerSpots = [
                    { x: 380, y: 506, dir: 3 },
                    { x: 444, y: 530, dir: 3 }
                ];
                var ovenSpot = (Math.random() < 0.5) ? bakerSpots[0] : bakerSpots[1];
                if (Math.hypot(ovenSpot.x - root.currentX, ovenSpot.y - root.currentY) > 10) {
                    root.targetFacingDir = ovenSpot.dir;
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, ovenSpot));
                }
                return;
            }
            if (root.isClosingTavern) {
                var barSpot = { x: 212, y: 50, dir: 0 };
                if (Math.hypot(barSpot.x - root.currentX, barSpot.y - root.currentY) > 10) {
                    root.targetFacingDir = barSpot.dir;
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, barSpot));
                }
                return;
            }
            if (root.isLateTavernStraggler) {
                var stragglerSpots = [
                    { x: 226, y: 77, dir: 0 },
                    { x: 230, y: 92, dir: 3 }
                ];
                var stSpot = (data.id === "soren") ? stragglerSpots[0]
                    : ((data.id === "gunnar") ? stragglerSpots[1] : stragglerSpots[Math.floor(Math.random() * stragglerSpots.length)]);
                if (Math.hypot(stSpot.x - root.currentX, stSpot.y - root.currentY) > 10) {
                    root.targetFacingDir = stSpot.dir;
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, stSpot));
                } else if (Math.random() < 0.45) {
                    root.showEmote("toast", 1800);
                }
                return;
            }
            if (root.isStargazing) {
                return;
            }
            if (root.isNightWatch) {
                var nwRoute = VillageData.NIGHT_WATCH_ROUTE || [];
                if (nwRoute.length > 0) {
                    root.nightWatchIdx = (root.nightWatchIdx + 1) % nwRoute.length;
                    var nwSpot = nwRoute[root.nightWatchIdx];
                    root.targetFacingDir = (nwSpot.dir !== undefined) ? nwSpot.dir : 0;
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, nwSpot));
                }
                return;
            }
            if (root.isSleeping) {
                var targetBed = data.bed || data.home;
                if (Math.hypot(targetBed.x - root.currentX, targetBed.y - root.currentY) > 4) {
                    root.targetFacingDir = 0;
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, targetBed));
                } else {
                    root.setLocation(root.currentX, root.currentY, 0);
                }
                return;
            }
            if (root._sendChildHomeIfNeeded()) return;
            if ((root.isRaining || root.isSnowing) && h >= 7 && h < 20) {
                var vid = data.id;
                if (vid === "einar" || vid === "thorfinn" || vid === "bryn" || vid === "maren" || vid === "alden" || vid === "tove") {
                    var rainShelters = [
                        // Leif's Tavern (public)
                        { x: 160, y: 66, dir: 0 }, { x: 214, y: 84, dir: 0 }, { x: 248, y: 92, dir: 0 },
                        { x: 280, y: 66, dir: 0 }, { x: 186, y: 92, dir: 0 },
                        // Barn (public)
                        { x: 432, y: 382, dir: 0 }, { x: 460, y: 382, dir: 0 },
                        // Meadow Lodge (public)
                        { x: 966, y: 386, dir: 3 }, { x: 996, y: 386, dir: 3 }, { x: 1026, y: 386, dir: 3 },
                        // Schoolhouse (public)
                        { x: 184, y: 388, dir: 0 }, { x: 216, y: 388, dir: 0 },
                        // Outskirt Stables (public)
                        { x: 1396, y: 328, dir: 0 }, { x: 1432, y: 328, dir: 0 }, { x: 1460, y: 328, dir: 0 }
                    ];
                    if (data.home && VillageData.getBuilding(data.home.x, data.home.y)) {
                        rainShelters.push({ x: data.home.x, y: data.home.y, dir: 0 });
                    }
                    if (root.isAtAnySpot(rainShelters, 22) && !root.isSpotCrowded(root.currentX, root.currentY, 18.0)) {
                        return;
                    }
                    var shelter = root.pickClosestFreeSpot(rainShelters, 22.0);
                    if (shelter && Math.hypot(shelter.x - root.currentX, shelter.y - root.currentY) > 10) {
                        root.targetFacingDir = shelter.dir;
                        root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, shelter));
                    }
                    return;
                }
            }
            if (h === 12 && !root.worksLate) {
                var strollSpots = [
                    { x: 168, y: 184, dir: 0 }, { x: 196, y: 180, dir: 3 }, { x: 224, y: 174, dir: 0 },
                    { x: 268, y: 174, dir: 0 }, { x: 298, y: 180, dir: 3 }, { x: 326, y: 184, dir: 1 },
                    { x: 210, y: 204, dir: 2 }, { x: 282, y: 204, dir: 1 }, { x: 248, y: 236, dir: 3 },
                    { x: 136, y: 296, dir: 2 }, { x: 498, y: 222, dir: 0 }, { x: 700, y: 222, dir: 3 }
                ];
                if (root.isAtAnySpot(strollSpots, 24) && !root.isSpotCrowded(root.currentX, root.currentY, 18.0) && Math.random() < 0.82) return;
                var sSpot = root.pickFreeSpot(strollSpots, undefined, 22.0);
                if (sSpot) {
                    root.targetFacingDir = sSpot.dir;
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, sSpot));
                }
                return;
            }
            if (h >= 20 && h < 23 && !root.worksLate) {
                if (root.eveningTarget && root.eveningTarget.mode === "watch" && VillageData.NIGHT_WATCH_ROUTE && VillageData.NIGHT_WATCH_ROUTE.length > 0) {
                    if (Math.random() < 0.45) return;
                    var wRoute = VillageData.NIGHT_WATCH_ROUTE;
                    var wSpot = wRoute[Math.floor(Math.random() * wRoute.length)];
                    root.targetFacingDir = (wSpot.dir !== undefined) ? wSpot.dir : 0;
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, wSpot));
                    return;
                }
                var eSpot = (root.eveningTarget && root.eveningTarget.spot) ? root.eveningTarget.spot : data.tavern;
                if (eSpot && Math.hypot(eSpot.x - root.currentX, eSpot.y - root.currentY) > 8) {
                    root.targetFacingDir = (eSpot.dir !== undefined) ? eSpot.dir : ((eSpot.y < 80) ? 0 : 3);
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, eSpot));
                }
                return;
            }
            var atWork = root.isActionSpot || root.isAtAnySpot(data.workSpots, 20);
            if (atWork && Math.random() < (root.isActionSpot ? 0.68 : 0.58)) return;

            if (h >= 8 && h < 11 && !root.worksLate && data.id !== "ingrid" && VillageData.MORNING_MARKET_SPOTS && Math.random() < 0.18) {
                if (root.isAtAnySpot(VillageData.MORNING_MARKET_SPOTS, 22) && !root.isSpotCrowded(root.currentX, root.currentY, 18.0) && Math.random() < 0.70) return;
                var mSpot = root.pickFreeSpot(VillageData.MORNING_MARKET_SPOTS, undefined, 22.0);
                if (mSpot) {
                    root.targetFacingDir = (mSpot.dir !== undefined) ? mSpot.dir : 3;
                    root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, mSpot));
                }
                return;
            }
            if (data.workSpots && data.workSpots.length > 0) {
                var wSpot = root.pickLocalWorkSpot(data.workSpots);
                root.targetFacingDir = (wSpot.dir !== undefined) ? wSpot.dir : 0;
                root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, wSpot));
            } else if (data.work) {
                root.targetFacingDir = 0;
                root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, data.work));
            }
        }
    }

    onInInsomniacWindowChanged: {
        if (!inInsomniacWindow && isStargazing) {
            insomniacReturnTimer.stop();
            isStargazing = false;
        }
    }

    Timer {
        id: insomniacTimer
        interval: 42000
        running: root.simRunning && root.isNightInsomniac && root.inInsomniacWindow && !root.isPossessed && !root.isDragging && !root.inSmiteTask && !root.hasTaskOverride
        repeat: true
        onTriggered: {
            if (!root.villagerData || root.inDialogue || root.busyWithEvent || root.isMounted || root.inBoat) return;
            if (!root.isStargazing) {
                root.isStargazing = true;
                var spot = (root.villagerData.id === "vera")
                    ? { x: 661, y: 68, dir: 3 }
                    : { x: 444, y: 530, dir: 3 };
                root.targetFacingDir = spot.dir;
                root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, spot));
                insomniacReturnTimer.restart();
            }
        }
    }

    Timer {
        id: insomniacReturnTimer
        interval: 18000
        running: false
        repeat: false
        onTriggered: {
            root.isStargazing = false;
            if (!root.villagerData || root.isPossessed || root.isDragging || root.inSmiteTask || root.hasTaskOverride) return;
            var targetBed = root.villagerData.bed || root.villagerData.home;
            if (targetBed && Math.hypot(targetBed.x - root.currentX, targetBed.y - root.currentY) > 4) {
                root.targetFacingDir = 0;
                root.navigateTo(VillageData.getPath({ x: root.currentX, y: root.currentY }, targetBed));
            }
        }
    }
}
