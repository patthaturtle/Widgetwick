import QtQuick
import "ElvenData.js" as ElvenData

// Village 2 (Imladris) villager — extends BaseVillager with Rivendell daily schedule & action hooks.
BaseVillager {
    id: root

    dataModule: ElvenData
    idleCol: (villagerData && villagerData.id === "vagrant") ? 0 : 1
    actionSpriteSource: (villagerData && villagerData.actionSprite) ? villagerData.actionSprite : ""

    readonly property bool isChild: !!(villagerData && villagerData.isChild)
    readonly property bool worksLate: !!(villagerData && villagerData.worksLate)
    readonly property bool isLanternWatch: !!(villagerData && villagerData.isLanternKeeper && (currentHour >= 18 || currentHour < 6))
    readonly property bool isStarlightReverie: !!(villagerData && (villagerData.id === "silmariel" || villagerData.id === "lindirion") && (currentHour >= 23 || currentHour < 2))
    readonly property bool isEarlyRiser: !!(villagerData && villagerData.id === "idril")
    readonly property bool isMycelin: !!(villagerData && villagerData.gender === "mycelin")
    readonly property bool vagrantNeedsShelter: !!(villagerData && villagerData.id === "vagrant" && villagerData.shelter && !isPossessed && (isRaining || isSnowing || currentHour >= 19 || currentHour < 6))

    onVagrantNeedsShelterChanged: {
        if (vagrantNeedsShelter && simRunning && !isDragging && !isPossessed) {
            var vShelters = [
                villagerData.shelter,
                { x: 1196, y: 234, dir: 3 },
                { x: 1252, y: 234, dir: 3 },
                { x: 1278, y: 234, dir: 3 }
            ];
            if (!isAtAnySpot(vShelters, 18) || isSpotCrowded(currentX, currentY, 18.0)) {
                var sh = pickFreeSpot(vShelters, 0, 22.0);
                if (sh) {
                    targetFacingDir = (sh.dir !== undefined) ? sh.dir : 0;
                    navigateTo(ElvenData.getPath({ x: currentX, y: currentY }, sh));
                }
            }
        }
    }

    function _sendChildHomeIfNeeded() {
        if (!root.isChild || !root.simRunning || root.isSleeping || root.isPossessed || root.isDragging || root.inDialogue || root.waitingForMeetup || root.busyWithEvent || root.inSmiteTask || root.hasTaskOverride || !root.villagerData || !root.villagerData.home) return false;
        if (!(root.isRaining || root.isSnowing)) return false;
        var home = root.villagerData.home;
        var homeB = ElvenData.getBuilding(home.x, home.y);
        var curB = ElvenData.getBuilding(root.currentX, root.currentY);
        var alreadyHome = homeB ? (curB && curB.id === homeB.id) : (Math.hypot(home.x - root.currentX, home.y - root.currentY) <= 18);
        if (alreadyHome && !root.isSpotCrowded(root.currentX, root.currentY, 18.0)) return true;
        root.targetFacingDir = 0;
        root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, home));
        return true;
    }

    onIsRainingChanged: { if (isRaining) _sendChildHomeIfNeeded(); }
    onIsSnowingChanged: { if (isSnowing) _sendChildHomeIfNeeded(); }

    isNightWatch: isLanternWatch
    blanketColor: isMycelin ? "#5c4d38" : "#2e5b4e"
    blanketBorderColor: isMycelin ? "#947852" : "#78b498"

    isSleeping: (isPossessed || inSmiteTask || hasTaskOverride || (villagerData && villagerData.neverSleeps)) ? false : (worksLate
        ? (currentHour >= (villagerData.sleepStartHour || 3) && currentHour < (villagerData.sleepEndHour || 9))
        : (isChild
            ? (currentHour > 20 || (currentHour === 20 && currentMinute >= 30) || currentHour < 7 || (currentHour === 7 && currentMinute < 30))
            : ((isLanternWatch || isStarlightReverie) ? false
                : (isEarlyRiser
                    ? (currentHour >= 23 || currentHour < 4)
                    : ((villagerData && (villagerData.id === "silmariel" || villagerData.id === "lindirion"))
                        ? (currentHour >= 2 && (currentHour < 6 || (currentHour === 6 && currentMinute < 30)))
                        : (currentHour >= 23 || currentHour < 6 || (currentHour === 6 && currentMinute < 30)))))))

    moveSpeed: (isLanternWatch ? 34 : (isChild ? 54 : 44)) * ((isRaining || isSnowing) && !isSleeping ? 1.28 : 1.0)
    property int lanternWatchIdx: 0

    signal archeryShotFired(real sx, real sy)
    signal forgeSparkFired(real sx, real sy)
    signal harpNotePlayed(real sx, real sy)

    onActionFrameAdvanced: function(frame) {
        if (frame !== 2 || !villagerData) return;
        var vid = villagerData.id;
        if (vid === "caelumir" || vid === "taurielis") archeryShotFired(currentX + 6, currentY - 8);
        else if (vid === "thalorien") forgeSparkFired(currentX, currentY - 6);
        else if (vid === "lindirion") harpNotePlayed(currentX, currentY - 12);
    }

    isActionSpot: {
        if (!villagerData || actionSpriteSource.length === 0) return false;
        if (isMoving || inDialogue || isSleeping || carriedItemIndex >= 0 || inBoat || isPossessed || inSmiteTask || isRepairing || bucketState.length > 0) return false;
        var vid = villagerData.id;
        if (vid === "lindirion") {
            return (((currentHour >= 7 && currentHour < 23) || isStarlightReverie) && (
                (currentX >= 1036 && currentX <= 1100 && currentY >= 488 && currentY <= 544) ||
                (currentX >= 1288 && currentX <= 1360 && currentY >= 544 && currentY <= 606) ||
                (currentX >= 1126 && currentX <= 1196 && currentY >= 526 && currentY <= 582) ||
                (currentX >= 910 && currentX <= 964 && currentY >= 326 && currentY <= 372) ||
                (currentX >= 814 && currentX <= 876 && currentY >= 476 && currentY <= 534)));
        }
        if (vid === "vanya") return (currentHour >= 17 || currentHour < 6);
        var isEarlyBaking = (isEarlyRiser && currentHour >= 4 && currentHour < 7);
        if (!isEarlyBaking && (currentHour < 7 || currentHour >= 20 || currentHour === 12)) return false;
        var zones = {
            caelumir: [312, 360, 546, 604], taurielis: [312, 360, 546, 604],
            thalorien: [376, 530, 390, 468], elanor: [150, 224, 192, 260],
            miriel: [1030, 1200, 366, 426], idril: [398, 474, 678, 732],
            aredhel: [926, 1230, 664, 748], calenon: [926, 1230, 664, 748]
        };
        var z = zones[vid];
        return z ? (currentX >= z[0] && currentX <= z[1] && currentY >= z[2] && currentY <= z[3]) : false;
    }

    function pickLocalWorkSpot(spots) {
        var comm = ElvenData.COMMUNITY_SPOTS || [];
        if (comm.length > 0 && Math.random() < 0.24) {
            return comm[Math.floor(Math.random() * comm.length)];
        }
        if (!spots || spots.length === 0) return villagerData.work || villagerData.home;
        if (spots.length === 1) return spots[0];
        var away = [];
        for (var i = 0; i < spots.length; i++) {
            var d = Math.hypot(spots[i].x - currentX, spots[i].y - currentY);
            if (d > 10) away.push(spots[i]);
        }
        if (away.length > 0) return away[Math.floor(Math.random() * away.length)];
        return spots[Math.floor(Math.random() * spots.length)];
    }

    Timer {
        id: roamTimer
        interval: 2800 + ((root.villagerIndex % 10) * 950) + Math.floor(Math.random() * 4500)
        running: root.simRunning
        repeat: true
        onTriggered: {
            roamTimer.interval = (root.isLanternWatch ? 9500 : 8500) + Math.floor(Math.random() * (root.isLanternWatch ? 5500 : 8500));
            if (!root.simRunning || root.isPossessed || root.isDragging || root.isMoving || !root.villagerData || root.inDialogue || root.waitingForMeetup || root.carriedItemIndex >= 0 || root.inBoat || root.busyWithEvent || root.inSmiteTask || root.hasTaskOverride) return;

            var h = root.currentHour;
            var data = root.villagerData;

            if (root.vagrantNeedsShelter) {
                var vShelters = [
                    data.shelter,
                    { x: 1196, y: 234, dir: 3 },
                    { x: 1252, y: 234, dir: 3 },
                    { x: 1278, y: 234, dir: 3 }
                ];
                if (!root.isAtAnySpot(vShelters, 18) || root.isSpotCrowded(root.currentX, root.currentY, 18.0)) {
                    var vSh = root.pickFreeSpot(vShelters, 0, 22.0);
                    if (vSh) {
                        root.targetFacingDir = (vSh.dir !== undefined) ? vSh.dir : 0;
                        root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, vSh));
                    }
                }
                return;
            }

            if (root.isLanternWatch) {
                var lRoute = ElvenData.LANTERN_ROUTE || [];
                if (lRoute.length > 0) {
                    root.lanternWatchIdx = (root.lanternWatchIdx + 1) % lRoute.length;
                    var ls = lRoute[root.lanternWatchIdx];
                    root.targetFacingDir = (ls.dir !== undefined) ? ls.dir : 0;
                    root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, ls));
                }
                return;
            }
            if (root.isStarlightReverie) {
                var reverieSpots = [
                    { x: 1095, y: 214, dir: 3 },
                    { x: 1066, y: 514, dir: 0 }
                ];
                if (root.isAtAnySpot(reverieSpots, 24)) {
                    if (Math.random() < 0.35) root.showEmote("note", 2000);
                    if (Math.random() < 0.72) return;
                }
                var rs = (data.id === "silmariel")
                    ? reverieSpots[Math.random() < 0.65 ? 0 : 1]
                    : reverieSpots[Math.random() < 0.65 ? 1 : 0];
                root.targetFacingDir = rs.dir;
                root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, rs));
                return;
            }
            if (root.isSleeping) {
                var tb = data.bed || data.home;
                if (Math.hypot(tb.x - root.currentX, tb.y - root.currentY) > 4) {
                    root.targetFacingDir = 0;
                    root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, tb));
                } else {
                    root.setLocation(root.currentX, root.currentY, 0);
                }
                return;
            }
            if (root._sendChildHomeIfNeeded()) return;
            if ((root.isRaining || root.isSnowing) && h >= 7 && h < 20) {
                var shelters = [
                    // Grand Hall (public)
                    { x: 816, y: 356, dir: 0 }, { x: 846, y: 356, dir: 0 }, { x: 874, y: 356, dir: 0 }, { x: 916, y: 356, dir: 0 },
                    { x: 948, y: 356, dir: 0 }, { x: 974, y: 356, dir: 0 }, { x: 846, y: 328, dir: 0 }, { x: 916, y: 328, dir: 0 },
                    // Hall of Lore (public)
                    { x: 1196, y: 234, dir: 3 }, { x: 1222, y: 234, dir: 3 }, { x: 1252, y: 234, dir: 3 }, { x: 1278, y: 234, dir: 3 },
                    // Conservatory (public)
                    { x: 946, y: 704, dir: 3 }, { x: 975, y: 704, dir: 3 }, { x: 1004, y: 704, dir: 3 },
                    // House of Song (public)
                    { x: 1300, y: 574, dir: 0 }, { x: 1338, y: 574, dir: 0 },
                    // Healing House (public)
                    { x: 274, y: 228, dir: 0 }, { x: 308, y: 228, dir: 0 },
                    // Steed Pavilion (public)
                    { x: 170, y: 384, dir: 0 }, { x: 200, y: 384, dir: 0 }
                ];
                if (data.home && ElvenData.getBuilding(data.home.x, data.home.y)) {
                    shelters.push({ x: data.home.x, y: data.home.y, dir: 0 });
                }
                if (root.isAtAnySpot(shelters, 22) && !root.isSpotCrowded(root.currentX, root.currentY, 18.0)) {
                    return;
                }
                var sh = root.pickClosestFreeSpot(shelters, 22.0);
                if (sh && Math.hypot(sh.x - root.currentX, sh.y - root.currentY) > 12) {
                    root.targetFacingDir = sh.dir;
                    root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, sh));
                }
                return;
            }
            if (h === 12 && !root.worksLate) {
                var strolls = [
                    { x: 822, y: 492, dir: 2 }, { x: 868, y: 492, dir: 1 }, { x: 845, y: 528, dir: 3 },
                    { x: 625, y: 582, dir: 0 }, { x: 654, y: 418, dir: 0 }, { x: 572, y: 224, dir: 0 },
                    { x: 1095, y: 214, dir: 3 }, { x: 868, y: 666, dir: 1 }, { x: 626, y: 120, dir: 3 }
                ];
                if (root.isAtAnySpot(strolls, 24) && !root.isSpotCrowded(root.currentX, root.currentY, 18.0) && Math.random() < 0.82) return;
                var st = root.pickFreeSpot(strolls, undefined, 22.0);
                if (st) {
                    root.targetFacingDir = st.dir;
                    root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, st));
                }
                return;
            }
            if (h >= 20 && h < 23 && !root.worksLate) {
                var eSpot = (root.eveningTarget && root.eveningTarget.spot) ? root.eveningTarget.spot : data.hall;
                if (eSpot && Math.hypot(eSpot.x - root.currentX, eSpot.y - root.currentY) > 8) {
                    root.targetFacingDir = (eSpot.dir !== undefined) ? eSpot.dir : 0;
                    root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, eSpot));
                }
                return;
            }
            var atWork = root.isActionSpot || root.isAtAnySpot(data.workSpots, 20);
            if (atWork && Math.random() < (root.isActionSpot ? 0.44 : 0.36)) return;

            if (data.workSpots && data.workSpots.length > 0) {
                var ws = root.pickLocalWorkSpot(data.workSpots);
                root.targetFacingDir = (ws.dir !== undefined) ? ws.dir : 0;
                root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, ws));
            } else if (data.work) {
                root.targetFacingDir = 0;
                root.navigateTo(ElvenData.getPath({ x: root.currentX, y: root.currentY }, data.work));
            }
        }
    }
}
