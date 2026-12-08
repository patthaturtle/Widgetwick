import QtQuick
import "VillageSimEngine.js" as SimEngine

// Reusable Village Activity Director bringing full Village 1 passive/interactive feature parity
// to ALL 5 villages:
//   1. Supply-Chain Delivery Errands (carrier picks up cargo icon -> walks to recipient -> delivers!)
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

    // Declarative biome tables
    property var deliveryErrands: []     // [{ carrierId, recipientId, itemIcon, lineCarrier, lineRecipient }]
    property string lamplighterId: ""
    property var lamplightRoute: []      // [{ x, y, dir }]
    property var homeLightMap: ({})      // { villagerId: "indoor_light_id" }
    property var bellConfig: null        // { title, role, x, y, lines: [...] }

    property var activeDelivery: null    // { carrier, recipient, errand, phase }
    property int _lampStepIdx: -1
    property bool _duskTriggeredToday: false

    function syncSleepingHouses() {
        if (!root.lightingOverlay || !root.villagerRepeater) return;
        var rep = root.villagerRepeater;
        var map = root.homeLightMap || {};
        var lightToSleepers = {};
        for (var i = 0; i < rep.count; i++) {
            var v = rep.itemAt(i);
            if (!v || !v.villagerData) continue;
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

    function dispatchDeliveryErrand() {
        if (root.activeDelivery || !root.deliveryErrands || root.deliveryErrands.length === 0 || !root.sceneRoot) return false;
        var startIdx = Math.floor(Math.random() * root.deliveryErrands.length);
        for (var k = 0; k < root.deliveryErrands.length; k++) {
            var err = root.deliveryErrands[(startIdx + k) % root.deliveryErrands.length];
            var carrier = root.sceneRoot.getVillagerItem(err.carrierId);
            var recipient = root.sceneRoot.getVillagerItem(err.recipientId);
            if (!carrier || !recipient || !carrier.visible || !recipient.visible) continue;
            if (carrier.isSleeping || recipient.isSleeping || carrier.isPossessed || carrier.inDialogue || carrier.isDragging || carrier.busyWithEvent) continue;

            carrier.carriedItemIndex = (err.itemIcon !== undefined) ? err.itemIcon : 0;
            carrier.busyWithEvent = true;
            carrier.navigateTo(recipient.currentX, recipient.currentY + 12, 3);
            root.activeDelivery = {
                carrier: carrier,
                recipient: recipient,
                errand: err,
                startedMs: Date.now()
            };
            return true;
        }
        return false;
    }

    function startLamplightingRound() {
        if (!root.lamplighterId || !root.lamplightRoute || root.lamplightRoute.length === 0 || !root.sceneRoot || !root.lightingOverlay) return;
        var keeper = root.sceneRoot.getVillagerItem(root.lamplighterId);
        if (!keeper || keeper.isSleeping || keeper.isPossessed) return;
        root.lightingOverlay.resetDuskLamps();
        root._lampStepIdx = 0;
        keeper.busyWithEvent = true;
        var pt = root.lamplightRoute[0];
        keeper.navigateTo(pt.x, pt.y, pt.dir !== undefined ? pt.dir : 0);
    }

    function ringLandmarkBell() {
        if (!root.bellConfig || !root.bubbleItem) return;
        var lines = root.bellConfig.lines || (root.bellConfig.text ? [root.bellConfig.text] : ["The signal rings clear across the halls."]);
        var msg = lines[Math.floor(Math.random() * lines.length)];
        root.bubbleItem.show(root.bellConfig.title || "Signal Bell", root.bellConfig.role || "Landmark", msg, root.bellConfig.x, root.bellConfig.y);
    }

    // Monitor active delivery arrival & lamplighting progression (1s lightweight tick)
    Timer {
        interval: 1000
        running: root.simRunning
        repeat: true
        onTriggered: {
            // 1. Track active cargo delivery
            if (root.activeDelivery) {
                var d = root.activeDelivery;
                var c = d.carrier;
                var r = d.recipient;
                var timedOut = (Date.now() - d.startedMs) > 45000;
                if (!c || !r || c.isSleeping || c.isPossessed || timedOut) {
                    if (c) { c.carriedItemIndex = -1; c.busyWithEvent = false; }
                    root.activeDelivery = null;
                } else if (Math.hypot(c.currentX - r.currentX, c.currentY - r.currentY) < 28 || !c.isMoving) {
                    c.carriedItemIndex = -1;
                    c.busyWithEvent = false;
                    c.faceTowards(r.currentX, r.currentY);
                    r.faceTowards(c.currentX, c.currentY);
                    c.showEmote("heart", 2000);
                    r.showEmote("heart", 2200);
                    if (root.showBubbles && root.bubbleItem && !root.bubbleItem.active && c.villagerData) {
                        root.bubbleItem.show(c.villagerData.name, "Delivery Complete",
                            d.errand.lineCarrier || ("Delivered fresh supplies to " + r.villagerData.name + "!"),
                            c.currentX, c.currentY);
                    }
                    root.activeDelivery = null;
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
                            k.navigateTo(nxt.x, nxt.y, nxt.dir !== undefined ? nxt.dir : 0);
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

    // Periodic delivery errand dispatcher (every ~42s during active hours)
    Timer {
        interval: 42000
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
