import QtQuick
import "VillageSimEngine.js" as SimEngine

// Reusable Dialogue, Proximity Chat, Meetup & Passing Micro-Emote Engine shared across ALL 5 villages.
// Brings full multi-turn conversations, natural face-to-face meetups, and neighborly waves to every realm.
Item {
    id: root

    property bool simRunning: true
    property var villagerRepeater: null
    property var dataModule: null
    property var weatherService: null
    property var bubbleItem: null
    property int currentHour: (new Date()).getHours()
    property bool showBubbles: true
    property int socialIntervalMs: 14000
    property int emoteIntervalMs: 5500

    property var activeConv: null // { a, b, lines: [{speaker, text}], idx }
    property var pendingMeetup: null // { a, b, mx, my, expiresMs }

    function cancelMeetup() {
        if (pendingMeetup) {
            if (pendingMeetup.a) pendingMeetup.a.waitingForMeetup = false;
            if (pendingMeetup.b) pendingMeetup.b.waitingForMeetup = false;
            pendingMeetup = null;
        }
    }

    function endDialogue() {
        turnTimer.stop();
        if (activeConv) {
            if (activeConv.a) {
                activeConv.a.inDialogue = false;
                activeConv.a.isSpeaking = false;
                activeConv.a.restorePostDialogueState();
            }
            if (activeConv.b) {
                activeConv.b.inDialogue = false;
                activeConv.b.isSpeaking = false;
                activeConv.b.restorePostDialogueState();
            }
            activeConv = null;
        }
        if (bubbleItem && bubbleItem.active) bubbleItem.hide();
    }

    function _normalizeLines(raw, a, b) {
        if (!raw) return [];
        var list = Array.isArray(raw) ? raw : (raw.lines || []);
        var out = [];
        for (var i = 0; i < list.length; i++) {
            var ln = list[i];
            if (typeof ln === "string") {
                var spk = (i % 2 === 0) ? a : b;
                out.push({ item: spk, text: ln });
            } else if (ln && ln.text) {
                var target = a;
                if (ln.speakerId && b && b.villagerData && ln.speakerId === b.villagerData.id) target = b;
                else if (ln.speaker && b && b.villagerData && ln.speaker === b.villagerData.name) target = b;
                else if (ln.speaker === 1 || ln.who === 1 || ln.who === "b") target = b;
                else if (!ln.speakerId && !ln.speaker && (i % 2 === 1)) target = b;
                out.push({ item: target || a, text: ln.text });
            }
        }
        return out;
    }

    function startImmediateDialogue(vA, vB) {
        if (!vA || !vB || !vA.villagerData || !vB.villagerData) return;
        endDialogue();
        cancelMeetup();

        var ctx = SimEngine.detectContext(root.weatherService, root.currentHour);
        var raw = SimEngine.getDialogueForPair(root.dataModule, vA.villagerData.id, vB.villagerData.id, ctx);
        var lines = _normalizeLines(raw, vA, vB);
        if (lines.length === 0) {
            lines = [
                { item: vA, text: "Fine day for our work, " + vB.villagerData.name + "!" },
                { item: vB, text: "Indeed, " + vA.villagerData.name + " — the village feels warm and lively." }
            ];
        }

        vA.pathQueue = []; vA.isMoving = false; vA.inDialogue = true; vA.faceTowards(vB.currentX, vB.currentY);
        vB.pathQueue = []; vB.isMoving = false; vB.inDialogue = true; vB.faceTowards(vA.currentX, vA.currentY);

        activeConv = { a: vA, b: vB, lines: lines, idx: 0 };
        _playCurrentTurn();
    }

    function _playCurrentTurn() {
        if (!activeConv || activeConv.idx >= activeConv.lines.length) {
            endDialogue();
            return;
        }
        var turn = activeConv.lines[activeConv.idx];
        var spk = turn.item || activeConv.a;
        var other = (spk === activeConv.a) ? activeConv.b : activeConv.a;
        if (spk) spk.isSpeaking = true;
        if (other) other.isSpeaking = false;

        if (root.showBubbles && root.bubbleItem && spk && spk.villagerData) {
            root.bubbleItem.show(spk.villagerData.name, spk.villagerData.role, turn.text, spk.currentX, spk.currentY);
        }
        activeConv.idx += 1;
        turnTimer.interval = SimEngine.calculateTurnDuration(turn.text);
        turnTimer.restart();
    }

    Timer {
        id: turnTimer
        interval: 4200
        repeat: false
        onTriggered: root._playCurrentTurn()
    }

    // Periodic proximity conversation scheduler
    Timer {
        interval: root.socialIntervalMs
        running: root.simRunning && root.villagerRepeater !== null
        repeat: true
        onTriggered: {
            if (root.activeConv || (root.bubbleItem && root.bubbleItem.active)) return;
            var rep = root.villagerRepeater;
            if (!rep || rep.count < 2) return;

            var candidates = [];
            for (var i = 0; i < rep.count; i++) {
                var vi = rep.itemAt(i);
                if (!vi || !vi.villagerData || !vi.visible || vi.isSleeping || vi.isDragging || vi.isPossessed || vi.inDialogue || vi.busyWithEvent) continue;
                candidates.push(vi);
            }
            if (candidates.length < 2) return;

            // Find a close neighbor pair within 84px
            var bestA = null;
            var bestB = null;
            var bestD = 84.0;
            var startOff = Math.floor(Math.random() * candidates.length);
            for (var aIdx = 0; aIdx < candidates.length; aIdx++) {
                var va = candidates[(startOff + aIdx) % candidates.length];
                for (var bIdx = aIdx + 1; bIdx < candidates.length; bIdx++) {
                    var vb = candidates[(startOff + bIdx) % candidates.length];
                    var d = Math.hypot(va.currentX - vb.currentX, va.currentY - vb.currentY);
                    if (d >= 12 && d < bestD) {
                        bestD = d;
                        bestA = va;
                        bestB = vb;
                    }
                }
            }
            if (bestA && bestB) {
                root.startImmediateDialogue(bestA, bestB);
            }
        }
    }

    // Passing neighbor micro-emote reactions (waves & warm greetings)
    Timer {
        interval: root.emoteIntervalMs
        running: root.simRunning && root.villagerRepeater !== null
        repeat: true
        onTriggered: {
            var rep = root.villagerRepeater;
            if (!rep || rep.count < 2) return;
            var idx = Math.floor(Math.random() * rep.count);
            var v = rep.itemAt(idx);
            if (!v || !v.visible || v.isSleeping || v.inDialogue || v.activeEmote.length > 0) return;
            var near = SimEngine.pickNearestVillager(rep, v.currentX, v.currentY, v.villagerData ? v.villagerData.id : "", 46.0);
            if (near && !near.isSleeping && !near.inDialogue) {
                v.showEmote("wave", 1700);
                if (Math.random() < 0.5 && near.activeEmote.length === 0) near.showEmote("heart", 1700);
            }
        }
    }
}
