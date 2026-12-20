import QtQuick
import "UnderCanopyData.js" as UnderCanopyData

// Village 3 (Under-Canopy) villager — extends BaseVillager with cross-race schedule & forge/lute/spore hooks.
BaseVillager {
    id: root

    dataModule: UnderCanopyData
    idleCol: (villagerData && villagerData.id === "vagrant") ? 0 : 1
    actionSpriteSource: (villagerData && villagerData.actionSprite) ? villagerData.actionSprite : ""

    readonly property bool isLanternWatch: !!(villagerData && villagerData.isLanternKeeper && (currentHour >= 18 || currentHour < 6))
    readonly property string villagerRace: (villagerData && villagerData.race) ? villagerData.race : "mycelin"
    readonly property bool vagrantNeedsShelter: !!(villagerData && villagerData.id === "vagrant" && villagerData.shelter && !isPossessed && (isRaining || isSnowing || currentHour >= 19 || currentHour < 6))

    onVagrantNeedsShelterChanged: {
        if (vagrantNeedsShelter && simRunning && !isDragging && !isPossessed) {
            var sh = villagerData.shelter;
            if (Math.hypot(sh.x - currentX, sh.y - currentY) > 10) {
                targetFacingDir = (sh.dir !== undefined) ? sh.dir : 0;
                navigateTo(UnderCanopyData.getPath({ x: currentX, y: currentY }, sh));
            }
        }
    }

    isNightWatch: isLanternWatch
    blanketColor: villagerRace === "felyne" ? "#7a3832" : (villagerRace === "goblin" ? "#685234" : "#3a5e44")
    blanketBorderColor: villagerRace === "felyne" ? "#d6a45c" : (villagerRace === "goblin" ? "#b68e50" : "#8fc48a")
    sleepOffsetY: 6
    sleepClipRows: 13
    sleepCuffW: 13

    isSleeping: (isPossessed || isLanternWatch || (villagerData && villagerData.neverSleeps)) ? false : (currentHour >= 23 || currentHour < 6 || (currentHour === 6 && currentMinute < 30))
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
        if (isMoving || inDialogue || isSleeping || carriedItemIndex >= 0 || inBoat || isPossessed) return false;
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
            if (!root.simRunning || root.isPossessed || root.isDragging || root.isMoving || !root.villagerData || root.inDialogue || root.waitingForMeetup || root.carriedItemIndex >= 0 || root.inBoat || root.busyWithEvent) return;

            var h = root.currentHour;
            var data = root.villagerData;

            if (root.vagrantNeedsShelter) {
                var vSh = data.shelter;
                if (Math.hypot(vSh.x - root.currentX, vSh.y - root.currentY) > 10) {
                    root.targetFacingDir = (vSh.dir !== undefined) ? vSh.dir : 0;
                    root.navigateTo(UnderCanopyData.getPath({ x: root.currentX, y: root.currentY }, vSh));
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
            if ((root.isRaining || root.isSnowing) && h >= 7 && h < 20) {
                var shelters = [
                    { x: 785, y: 234, dir: 0 }, { x: 825, y: 234, dir: 0 },
                    { x: 1085, y: 242, dir: 3 }, { x: 215, y: 234, dir: 0 }
                ];
                var sh = shelters[root.villagerIndex % shelters.length];
                if (Math.hypot(sh.x - root.currentX, sh.y - root.currentY) > 12) {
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
