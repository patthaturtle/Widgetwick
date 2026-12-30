import QtQuick
import "VillageSimEngine.js" as SimEngine

// Reusable Village Activity Director bringing full Village 1 passive/interactive feature parity
// to ALL Widgetwick realms:
//   1. Multi-Concurrent Supply-Chain Delivery Errands (up to 3 simultaneous haulers + instant startup burst!)
//   2. Progressive Dusk Lamplighting Rounds (lights street lamps along route at dusk)
//   3. Sleeping House Light Dimming Sync (dims indoor cottage hearths while residents sleep)
//   4. Scheduled Evening Ambient Events / Bell / Chorus
Item {
    id: root

    property bool simRunning: true
    property var sceneRoot: null
    property var villagerRepeater: null
    property var lightingOverlay: null
    property var bubbleItem: null
    property int currentHour: (new Date()).getHours()
    property bool showBubbles: true

    // Declarative biome tables (accepts both {carrierId, recipientId, itemIcon, lineCarrier}
    // and {fromId, toId, cargo, giveText, recvText}!)
    property var deliveryErrands: []
    property string lamplighterId: ""
    property var lamplightRoute: []
    property var homeLightMap: ({})
    property var bellConfig: null

    property var activeDeliveries: []
    property int maxConcurrentDeliveries: 3
    property int _lampStepIdx: -1
    property bool _duskTriggeredToday: false

    function _routeVillager(v, tx, ty, dir) {
        if (!v) return;
        if (typeof v._routeWithOptionalDive === "function") {
            v._routeWithOptionalDive(tx, ty, dir !== undefined ? dir : 0, false);
        } else {
            v.navigateTo(tx, ty, dir !== undefined ? dir : 0);
        }
    }

    function syncSleepingHouses() {
        if (!root.lightingOverlay || !root.villagerRepeater) return;
        var rep = root.villagerRepeater;
        var map = root.homeLightMap || {};
        var lightToSleepers = {};
        for (var i = 0; i < rep.count; i++) {
            var v = rep.itemAt(i);
            if (!v || !v.villagerData || !v.visible || v.isAway) continue;
            var lid = map[v.villagerData.id];
            if (!lid) continue;
            if (!lightToSleepers[lid]) lightToSleepers[lid] = { total: 0, sleeping: 0 };
            lightToSleepers[lid].total += 1;
            if (v.isTuckedIn) lightToSleepers[lid].sleeping += 1;
        }
        var dimMap = {};
        for (var k in lightToSleepers) {
            if (lightToSleepers[k].total > 0 && lightToSleepers[k].sleeping === lightToSleepers[k].total) {
                dimMap[k] = true;
            }
        }
        root.lightingOverlay.sleepingHouseIds = dimMap;
    }

    function _isVillagerHauling(v) {
        for (var i = 0; i < root.activeDeliveries.length; i++) {
            var ad = root.activeDeliveries[i];
            if (ad.carrier === v || ad.recipient === v) return true;
        }
        return false;
    }

    function dispatchDeliveryErrand() {
        if (!root.deliveryErrands || root.deliveryErrands.length === 0 || !root.sceneRoot) return false;
        if (root.sceneRoot.hasActiveFire) return false;
        if (root.activeDeliveries.length >= root.maxConcurrentDeliveries) return false;

        var startIdx = Math.floor(Math.random() * root.deliveryErrands.length);
        for (var k = 0; k < root.deliveryErrands.length; k++) {
            var err = root.deliveryErrands[(startIdx + k) % root.deliveryErrands.length];
            var cId = err.carrierId || err.fromId || err.villagerId || "";
            var rId = err.recipientId || err.toId || "";
            if (!cId || !rId) continue;

            var carrier = root.sceneRoot.getVillagerItem(cId);
            var recipient = root.sceneRoot.getVillagerItem(rId);
            if (!carrier || !recipient || !carrier.visible || !recipient.visible) continue;
            if (carrier.isSleeping || recipient.isSleeping || carrier.isPossessed || carrier.inDialogue || carrier.isDragging || carrier.busyWithEvent || carrier.inSmiteTask || recipient.inSmiteTask) continue;
            if (root._isVillagerHauling(carrier) || carrier.carriedItemIndex >= 0) continue;

            var iconIdx = (err.itemIcon !== undefined) ? err.itemIcon
                        : ((err.cargo !== undefined) ? err.cargo
                        : ((err.itemIndex !== undefined) ? err.itemIndex : 0));
            carrier.carriedItemIndex = iconIdx;
            carrier.busyWithEvent = true;
            carrier.isWorking = false;
            root._routeVillager(carrier, recipient.currentX, recipient.currentY + 10, 3);

            var nextList = root.activeDeliveries.slice();
            nextList.push({
                carrier: carrier,
                recipient: recipient,
                errand: err,
                startedMs: Date.now()
            });
            root.activeDeliveries = nextList;
            return true;
        }
        return false;
    }

    function startLamplightingRound() {
        if (!root.lamplighterId || !root.lamplightRoute || root.lamplightRoute.length === 0 || !root.sceneRoot || !root.lightingOverlay) return;
        var keeper = root.sceneRoot.getVillagerItem(root.lamplighterId);
        if (!keeper || !keeper.visible || keeper.isAway || keeper.isSleeping || keeper.isPossessed) return;
        root.lightingOverlay.resetDuskLamps();
        root._lampStepIdx = 0;
        keeper.busyWithEvent = true;
        var pt = root.lamplightRoute[0];
        root._routeVillager(keeper, pt.x, pt.y, pt.dir !== undefined ? pt.dir : 0);
    }

    function ringLandmarkBell() {
        if (!root.bellConfig || !root.bubbleItem) return;
        var lines = root.bellConfig.lines || (root.bellConfig.text ? [root.bellConfig.text] : ["The signal rings clear across the halls."]);
        var msg = lines[Math.floor(Math.random() * lines.length)];
        root.bubbleItem.show(root.bellConfig.title || "Signal Bell", root.bellConfig.role || "Landmark", msg, root.bellConfig.x, root.bellConfig.y);
    }

    // Immediate startup hauling burst so the village feels alive on the very first glance!
    Timer {
        interval: 1350
        running: root.simRunning && root.deliveryErrands.length > 0
        repeat: false
        onTriggered: {
            root.dispatchDeliveryErrand();
            root.dispatchDeliveryErrand();
        }
    }

    // Monitor active deliveries & lamplighting progression (1s lightweight tick)
    Timer {
        interval: 1000
        running: root.simRunning
        repeat: true
        onTriggered: {
            // 1. Track all concurrent cargo deliveries
            if (root.activeDeliveries.length > 0) {
                var survivors = [];
                var nowMs = Date.now();
                for (var i = 0; i < root.activeDeliveries.length; i++) {
                    var d = root.activeDeliveries[i];
                    var c = d.carrier;
                    var r = d.recipient;
                    var elapsed = nowMs - d.startedMs;
                    var timedOut = elapsed > 42000;
                    if (!c || !r || c.isSleeping || c.isPossessed || c.inSmiteTask || timedOut) {
                        if (c) { c.carriedItemIndex = -1; if (!c.inSmiteTask) c.busyWithEvent = false; }
                    } else if (Math.hypot(c.currentX - r.currentX, c.currentY - r.currentY) < 28 || (!c.isMoving && elapsed > 2200)) {
                        c.carriedItemIndex = -1;
                        c.busyWithEvent = false;
                        c.faceTowards(r.currentX, r.currentY);
                        r.faceTowards(c.currentX, c.currentY);
                        var fireOn = !!(root.sceneRoot && root.sceneRoot.hasActiveFire);
                        if (!fireOn) {
                            c.showEmote("heart", 1900);
                            r.showEmote("heart", 2100);
                            var lineText = d.errand.lineCarrier || d.errand.giveText || ("Delivered fresh supplies to " + r.villagerData.name + "!");
                            if (root.showBubbles && root.bubbleItem && !root.bubbleItem.active && c.villagerData && Math.random() < 0.65) {
                                root.bubbleItem.show(c.villagerData.name, "Supply Delivery", lineText, c.currentX, c.currentY);
                            }
                        }
                    } else {
                        survivors.push(d);
                    }
                }
                if (survivors.length !== root.activeDeliveries.length) {
                    root.activeDeliveries = survivors;
                }
            }

            // 2. Track dusk lamplighting steps
            if (root._lampStepIdx >= 0 && root.lamplighterId && root.sceneRoot && root.lightingOverlay) {
                var k = root.sceneRoot.getVillagerItem(root.lamplighterId);
                if (!k || k.isPossessed || k.isSleeping) {
                    root.lightingOverlay.lightAllLamps();
                    if (k) k.busyWithEvent = false;
                    root._lampStepIdx = -1;
                } else {
                    var target = root.lamplightRoute[root._lampStepIdx];
                    if (Math.hypot(k.currentX - target.x, k.currentY - target.y) < 28 || !k.isMoving) {
                        root.lightingOverlay.lightNearestLamp(target.x, target.y, 120);
                        root._lampStepIdx += 1;
                        if (root._lampStepIdx >= root.lamplightRoute.length) {
                            root.lightingOverlay.lightAllLamps();
                            k.busyWithEvent = false;
                            root._lampStepIdx = -1;
                        } else {
                            var nxt = root.lamplightRoute[root._lampStepIdx];
                            root._routeVillager(k, nxt.x, nxt.y, nxt.dir !== undefined ? nxt.dir : 0);
                        }
                    }
                }
            }

            // Trigger progressive dusk lamplighting at 17:30
            if (root.currentHour === 17 && !root._duskTriggeredToday) {
                root._duskTriggeredToday = true;
                root.startLamplightingRound();
            } else if (root.currentHour < 16) {
                root._duskTriggeredToday = false;
            }
        }
    }

    // Brisk delivery errand dispatcher (keeps 2-3 supply haulers actively traversing the village!)
    Timer {
        interval: 8500
        running: root.simRunning && root.deliveryErrands.length > 0
        repeat: true
        onTriggered: root.dispatchDeliveryErrand()
    }

    // Periodic sleeping-house dimmer sync (every 12s)
    Timer {
        interval: 12000
        running: root.simRunning && root.lightingOverlay !== null
        repeat: true
        triggeredOnStart: true
        onTriggered: root.syncSleepingHouses()
    }
}
