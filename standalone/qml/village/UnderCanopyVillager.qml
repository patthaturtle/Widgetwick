import QtQuick
import "UnderCanopyData.js" as UnderCanopyData

// Village 3 (Under-Canopy) villager — extends BaseVillager with cross-race schedule & forge/lute/spore hooks.
BaseVillager {
    id: root

    dataModule: UnderCanopyData
    idleCol: (villagerData && villagerData.id === "vagrant") ? 0 : 1
    actionSpriteSource: (villagerData && villagerData.actionSprite) ? villagerData.actionSprite : ""

    readonly property bool isChild: !!(villagerData && villagerData.isChild)
    readonly property bool isLanternWatch: !!(villagerData && villagerData.isLanternKeeper && (currentHour >= 18 || currentHour < 6))
    readonly property string villagerRace: (villagerData && villagerData.race) ? villagerData.race : "mycelin"
    readonly property bool vagrantNeedsShelter: !!(villagerData && villagerData.id === "vagrant" && villagerData.shelter && !isPossessed && (isRaining || isSnowing || currentHour >= 19 || currentHour < 6))

    onVagrantNeedsShelterChanged: {
        if (vagrantNeedsShelter && simRunning && !isDragging && !isPossessed) {
            var vShelters = [
                villagerData.shelter,
                { x: 764, y: 234, dir: 0 },
                { x: 824, y: 234, dir: 0 },
                { x: 850, y: 234, dir: 0 }
            ];
            if (!isAtAnySpot(vShelters, 18) || isSpotCrowded(currentX, currentY, 18.0)) {
                var sh = pickFreeSpot(vShelters, 0, 22.0);
                if (sh) {
                    targetFacingDir = (sh.dir !== undefined) ? sh.dir : 0;
                    navigateTo(UnderCanopyData.getPath({ x: currentX, y: currentY }, sh));
                }
            }
        }
    }

    function _sendChildHomeIfNeeded() {
        if (!root.isChild || !root.simRunning || root.isSleeping || root.isPossessed || root.isDragging || root.inDialogue || root.waitingForMeetup || root.busyWithEvent || root.inSmiteTask || root.hasTaskOverride || !root.villagerData || !root.villagerData.home) return false;
        if (!(root.isRaining || root.isSnowing)) return false;
        var home = root.villagerData.home;
        var homeB = UnderCanopyData.getBuilding(home.x, home.y);
        var curB = UnderCanopyData.getBuilding(root.currentX, root.currentY);
        var alreadyHome = homeB ? (curB && curB.id === homeB.id) : (Math.hypot(home.x - root.currentX, home.y - root.currentY) <= 18);
        if (alreadyHome && !root.isSpotCrowded(root.currentX, root.currentY, 18.0)) return true;
        root.targetFacingDir = 0;
        root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, home));
        return true;
    }

    onIsRainingChanged: { if (isRaining) _sendChildHomeIfNeeded(); }
    onIsSnowingChanged: { if (isSnowing) _sendChildHomeIfNeeded(); }

    isNightWatch: isLanternWatch
    blanketColor: villagerRace === "felyne" ? "#7a3832" : (villagerRace === "goblin" ? "#685234" : "#3a5e44")
    blanketBorderColor: villagerRace === "felyne" ? "#d6a45c" : (villagerRace === "goblin" ? "#b68e50" : "#8fc48a")
    sleepOffsetY: 6
    sleepClipRows: 13
    sleepCuffW: 13

    readonly property bool isNocturnalHarvester: !!(villagerData && (villagerData.id === "glimmer" || villagerData.id === "puffkin"))
    readonly property bool isKettleStraggler: !!(villagerData && (villagerData.id === "bento" || villagerData.id === "clover_f"))
    readonly property bool isEarlyRiser: !!(villagerData && villagerData.id === "pipmew")

    isSleeping: {
        if (isPossessed || isLanternWatch || inSmiteTask || hasTaskOverride || (villagerData && villagerData.neverSleeps)) return false;
        if (isNocturnalHarvester) return (currentHour >= 3 && currentHour < 9);
        if (isKettleStraggler) return (currentHour >= 1 && (currentHour < 6 || (currentHour === 6 && currentMinute < 30)));
        if (isEarlyRiser) return (currentHour >= 23 || currentHour < 4);
        return (currentHour >= 23 || currentHour < 6 || (currentHour === 6 && currentMinute < 30));
    }
    moveSpeed: (isLanternWatch ? 36 : 46) * (isRaining && !isSleeping ? 1.28 : 1.0)
    property int lanternWatchIdx: 0

    signal forgeSparkFired(real sx, real sy)
    signal luteNotePlayed(real sx, real sy)
    signal sporePuffFired(real sx, real sy, string colorHex)

    onActionFrameAdvanced: function(frame) {
        if (frame !== 2 || !villagerData) return;
        var vid = villagerData.id;
        if (vid === "cog" || vid === "flint" || vid === "clank" || vid === "sprocket") forgeSparkFired(currentX, currentY - 6);
        else if (vid === "clover_f") luteNotePlayed(currentX, currentY - 12);
        else if (vid === "glimmer") sporePuffFired(currentX, currentY - 10, "#86f4f8");
        else if (vid === "fizz") sporePuffFired(currentX, currentY - 10, "#68f29c");
    }

    isActionSpot: {
        if (!villagerData || actionSpriteSource.length === 0) return false;
        if (isMoving || inDialogue || isSleeping || carriedItemIndex >= 0 || inBoat || isPossessed || inSmiteTask || isRepairing || bucketState.length > 0) return false;
        var vid = villagerData.id;
        if (vid === "clover_f") {
            return (currentHour >= 7 && currentHour < 23 && (
                (currentX >= 700 && currentX <= 835 && currentY >= 400 && currentY <= 540) ||
                (currentX >= 1090 && currentX <= 1180 && currentY >= 365 && currentY <= 430)));
        }
        if (vid === "nibble" || vid === "miso" || vid === "pippin") return (currentHour >= 17 || currentHour < 7);
        if (currentHour < 7 || currentHour >= 22) return false;
        if (vid === "pipmew" || vid === "bento" || vid === "skillet") {
            return ((currentX >= 710 && currentX <= 830 && currentY >= 410 && currentY <= 525) ||
                    (currentX >= 1020 && currentX <= 1150 && currentY >= 195 && currentY <= 270) ||
                    (currentX >= 365 && currentX <= 465 && currentY >= 710 && currentY <= 775));
        }
        if (vid === "cog" || vid === "flint" || vid === "clank" || vid === "sprocket") {
            return (currentX >= 390 && currentX <= 515 && currentY >= 545 && currentY <= 645);
        }
        if (vid === "glimmer" || vid === "fizz") {
            return ((currentX >= 348 && currentX <= 452 && currentY >= 175 && currentY <= 255) ||
                    (currentX >= 145 && currentX <= 250 && currentY >= 545 && currentY <= 620));
        }
        if (vid === "barley" || vid === "twig") return (currentX >= 1045 && currentX <= 1095 && currentY >= 580 && currentY <= 635);
        if (vid === "puffkin") {
            return ((currentX >= 365 && currentX <= 415 && currentY >= 330 && currentY <= 395) ||
                    (currentX >= 1320 && currentX <= 1410 && currentY >= 640 && currentY <= 730));
        }
        return false;
    }

    function pickLocalWorkSpot(spots) {
        var comm = UnderCanopyData.COMMUNITY_SPOTS || [];
        if (comm.length > 0 && Math.random() < 0.25) {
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
        interval: 2600 + ((root.villagerIndex % 10) * 900) + Math.floor(Math.random() * 4200)
        running: root.simRunning
        repeat: true
        onTriggered: {
            roamTimer.interval = (root.isLanternWatch ? 9500 : 8000) + Math.floor(Math.random() * (root.isLanternWatch ? 5500 : 8000));
            if (!root.simRunning || root.isPossessed || root.isDragging || root.isMoving || !root.villagerData || root.inDialogue || root.waitingForMeetup || root.carriedItemIndex >= 0 || root.inBoat || root.busyWithEvent || root.inSmiteTask || root.hasTaskOverride) return;

            var h = root.currentHour;
            var data = root.villagerData;

            if (root.vagrantNeedsShelter) {
                var vShelters = [
                    data.shelter,
                    { x: 764, y: 234, dir: 0 },
                    { x: 824, y: 234, dir: 0 },
                    { x: 850, y: 234, dir: 0 }
                ];
                if (!root.isAtAnySpot(vShelters, 18) || root.isSpotCrowded(root.currentX, root.currentY, 18.0)) {
                    var vSh = root.pickFreeSpot(vShelters, 0, 22.0);
                    if (vSh) {
                        root.targetFacingDir = (vSh.dir !== undefined) ? vSh.dir : 0;
                        root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, vSh));
                    }
                }
                return;
            }

            if (root.isLanternWatch) {
                var lRoute = UnderCanopyData.LANTERN_ROUTE || [];
                if (lRoute.length > 0) {
                    root.lanternWatchIdx = (root.lanternWatchIdx + 1) % lRoute.length;
                    var ls = lRoute[root.lanternWatchIdx];
                    root.targetFacingDir = (ls.dir !== undefined) ? ls.dir : 0;
                    root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, ls));
                }
                return;
            }
            if (root.isSleeping) {
                var tb = data.bed || data.home;
                if (Math.hypot(tb.x - root.currentX, tb.y - root.currentY) > 4) {
                    root.targetFacingDir = 0;
                    root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, tb));
                } else {
                    root.setLocation(root.currentX, root.currentY, 0);
                }
                return;
            }
            if (root._sendChildHomeIfNeeded()) return;
            if (root.isNocturnalHarvester && (h >= 23 || h < 3)) {
                var sporeSpots = [
                    { x: 476, y: 342, dir: 0 }, // Fairy Ring
                    { x: 340, y: 356, dir: 1 }  // NW Spore-Garden
                ];
                var sp = sporeSpots[(Math.random() < 0.5) ? 0 : 1];
                if (Math.hypot(sp.x - root.currentX, sp.y - root.currentY) > 14) {
                    root.targetFacingDir = sp.dir;
                    root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, sp));
                } else if (Math.random() < 0.35) {
                    root.showEmote(Math.random() < 0.5 ? "heart" : "note", 1800);
                }
                return;
            }
            if (root.isKettleStraggler && h === 0) {
                var kettleSpot = (data.id === "bento")
                    ? { x: 768, y: 486, dir: 3 }
                    : { x: 744, y: 518, dir: 3 };
                if (Math.hypot(kettleSpot.x - root.currentX, kettleSpot.y - root.currentY) > 14) {
                    root.targetFacingDir = kettleSpot.dir;
                    root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, kettleSpot));
                } else if (Math.random() < 0.35) {
                    root.showEmote(data.id === "bento" ? "toast" : "note", 1800);
                }
                return;
            }
            if (root.isEarlyRiser && h >= 4 && h < 6) {
                var dawnKettle = { x: 744, y: 462, dir: 2 };
                if (Math.hypot(dawnKettle.x - root.currentX, dawnKettle.y - root.currentY) > 12) {
                    root.targetFacingDir = dawnKettle.dir;
                    root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, dawnKettle));
                }
                return;
            }
            if ((root.isRaining || root.isSnowing) && h >= 7 && h < 20) {
                var shelters = [
                    // Crossroads Pavilion (public)
                    { x: 764, y: 234, dir: 0 }, { x: 794, y: 234, dir: 0 }, { x: 824, y: 234, dir: 0 }, { x: 850, y: 234, dir: 0 },
                    // Canteen Hall (public)
                    { x: 1036, y: 242, dir: 3 }, { x: 1068, y: 242, dir: 3 }, { x: 1100, y: 242, dir: 3 }, { x: 1132, y: 242, dir: 3 },
                    // Hearth Lodge (public)
                    { x: 1110, y: 406, dir: 0 }, { x: 1142, y: 406, dir: 0 }, { x: 1170, y: 406, dir: 0 },
                    // Shiny Bazaar (public)
                    { x: 168, y: 748, dir: 0 }, { x: 196, y: 748, dir: 0 }, { x: 224, y: 748, dir: 0 },
                    // SE Berry Greenhouse (public)
                    { x: 1206, y: 745, dir: 0 }, { x: 1244, y: 745, dir: 0 }
                ];
                if (data.home && UnderCanopyData.getBuilding(data.home.x, data.home.y)) {
                    shelters.push({ x: data.home.x, y: data.home.y, dir: 0 });
                }
                if (root.isAtAnySpot(shelters, 22) && !root.isSpotCrowded(root.currentX, root.currentY, 18.0)) {
                    return;
                }
                var sh = root.pickClosestFreeSpot(shelters, 22.0);
                if (sh && Math.hypot(sh.x - root.currentX, sh.y - root.currentY) > 12) {
                    root.targetFacingDir = sh.dir;
                    root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, sh));
                }
                return;
            }
            if (h >= 19 && h < 23) {
                var eSpot = (root.eveningTarget && root.eveningTarget.spot) ? root.eveningTarget.spot : data.hall;
                if (eSpot && Math.hypot(eSpot.x - root.currentX, eSpot.y - root.currentY) > 8) {
                    root.targetFacingDir = (eSpot.dir !== undefined) ? eSpot.dir : 0;
                    root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, eSpot));
                }
                return;
            }
            var atWork = root.isActionSpot || root.isAtAnySpot(data.workSpots, 20);
            if (atWork && Math.random() < (root.isActionSpot ? 0.42 : 0.35)) return;

            if (data.workSpots && data.workSpots.length > 0) {
                var ws = root.pickLocalWorkSpot(data.workSpots);
                root.targetFacingDir = (ws.dir !== undefined) ? ws.dir : 0;
                root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, ws));
            } else if (data.work) {
                root.targetFacingDir = 0;
                root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, data.work));
            }
        }
    }
}
