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
    property var newsService: null
    property var ambientHub: null
    property real newsProbability: 0.35
    property string realmName: "Widgetwick"
    property var bubbleItem: null
    property int currentHour: (new Date()).getHours()
    property bool showBubbles: true
    property int socialIntervalMs: 14000
    property int emoteIntervalMs: 5500
    property bool fireEmergency: false
    property var smiteOverlay: null

    property var activeConv: null // { a, b, lines: [{speaker, text}], idx }
    property var pendingMeetup: null // { a, b, mx, my, expiresMs }
    property string _lastNewsHeadline: ""

    function _isVagrant(v) {
        return !!(v && v.villagerData && v.villagerData.id === "vagrant");
    }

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
        var out = [];

        // Support object format: { speakerA, line1, speakerB, line2, [line3], [line4] }
        // and news format: { speaker, listener, line1, line2, [line3] }
        if (!Array.isArray(raw) && !raw.lines && raw.line1) {
            var first = a;
            var second = b;
            if (raw.speakerA && b && b.villagerData && raw.speakerA === b.villagerData.name) {
                first = b;
                second = a;
            } else if (raw.speaker && b && b.villagerData && raw.speaker === b.villagerData.name) {
                first = b;
                second = a;
            }
            out.push({ item: first, text: raw.line1 });
            if (raw.line2) out.push({ item: second, text: raw.line2 });
            if (raw.line3) out.push({ item: first, text: raw.line3 });
            if (raw.line4) out.push({ item: second, text: raw.line4 });
            return out;
        }

        var list = Array.isArray(raw) ? raw : (raw.lines || []);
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
        // Never allow trivial conversations during an active fire emergency or while busy with smite tasks
        if (root.fireEmergency) return;
        if (vA.inSmiteTask || vB.inSmiteTask || vA.hasTaskOverride || vB.hasTaskOverride || vA.isZapped || vB.isZapped) return;
        // Never allow conversations between Vagrant and other characters
        if (_isVagrant(vA) || _isVagrant(vB)) return;
        endDialogue();
        cancelMeetup();

        var ctx = SimEngine.detectContext(root.weatherService, root.currentHour);
        var raw = null;

        // Share optional Wikipedia "On This Day" chronicle blurbs when enabled
        var otd = (root.ambientHub && root.ambientHub.onThisDay) ? root.ambientHub.onThisDay : null;
        if (!raw && otd && otd.enabled && otd.events && otd.events.length > 0 && otd.gossipWeight > 0 && Math.random() < otd.gossipWeight) {
            var chron = otd.generateChronicleGossip(vA.villagerData.name, vB.villagerData.name, root.realmName, root.currentHour);
            if (chron && chron.line1) {
                raw = chron;
            }
        }

        // Share live world news across ALL villages (user-configurable 0%..100%, default 35%),
        // with realm-tailored & time-of-day-aware gossip phrasing!
        var newsProb = Math.max(0.0, Math.min(1.0, root.newsProbability));
        if (!raw && root.newsService && root.newsService.newsCount > 0 && typeof root.newsService.generateNewsGossip === "function" && newsProb > 0 && Math.random() < newsProb) {
            var newsGossip = root.newsService.generateNewsGossip(vA.villagerData.name, vB.villagerData.name, root.realmName, root.currentHour);
            if (newsGossip && newsGossip.headline && newsGossip.headline === root._lastNewsHeadline && root.newsService.newsCount > 1) {
                newsGossip = root.newsService.generateNewsGossip(vA.villagerData.name, vB.villagerData.name, root.realmName, root.currentHour);
            }
            if (newsGossip && newsGossip.line1) {
                root._lastNewsHeadline = newsGossip.headline || "";
                raw = newsGossip;
            }
        }

        if (!raw && SimEngine.isWeekendLanternFestival(root.currentHour) && Math.random() < 0.15) {
            var festLines = [
                {
                    speakerA: vA.villagerData.name,
                    line1: "Every road from Widgetwick through Imladris, Kragdûr, Duskhollow, and Mrglmire has lanterns up tonight.",
                    speakerB: vB.villagerData.name,
                    line2: "Even Vilewick and the Under-Canopy joined in — feels like the whole Seven Realms share one hearth."
                },
                {
                    speakerA: vA.villagerData.name,
                    line1: "Happy Lantern Festival, " + vB.villagerData.name + "! Heard the paper lanterns glow all the way to Kragdûr's fjord pier.",
                    speakerB: vB.villagerData.name,
                    line2: "Hard not to smile when all seven villages light up together on the weekend."
                }
            ];
            raw = festLines[Math.floor(Math.random() * festLines.length)];
        }

        if (!raw) {
            var isWolf = !!(vA.isWerewolf || vB.isWerewolf);
            raw = SimEngine.getDialogueForPair(root.dataModule, vA.villagerData, vB.villagerData, ctx, root.currentHour, isWolf);
        }
        var lines = _normalizeLines(raw, vA, vB);
        if (lines.length === 0) {
            var fbA = vA.villagerData.name;
            var fbB = vB.villagerData.name;
            var fallbacks = [
                [
                    { item: vA, text: "Hey " + fbB + ", taking a quick breather?" },
                    { item: vB, text: "Just for a minute, " + fbA + ". It's been a full day already." }
                ],
                [
                    { item: vA, text: "Fancy running into you here, " + fbB + ". Everything holding up?" },
                    { item: vB, text: "Can't complain, " + fbA + "—quiet stretch so far, knock on wood." }
                ],
                [
                    { item: vA, text: "Long shift today, " + fbB + "?" },
                    { item: vB, text: "A bit, yeah. Should be winding down before long though." }
                ]
            ];
            lines = fallbacks[Math.floor(Math.random() * fallbacks.length)];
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

    onFireEmergencyChanged: {
        if (fireEmergency) {
            cancelMeetup();
            endDialogue();
        }
    }

    // Periodic proximity conversation scheduler
    Timer {
        interval: root.socialIntervalMs
        running: root.simRunning && root.villagerRepeater !== null
        repeat: true
        onTriggered: {
            var rep = root.villagerRepeater;
            if (!rep || rep.count < 2) return;

            // During active fire emergencies, suppress ALL trivial chatter & occasionally shout a fire remark!
            if (root.fireEmergency) {
                if (root.activeConv) root.endDialogue();
                if (!root.showBubbles || !root.bubbleItem || root.bubbleItem.active) return;
                if (root.smiteOverlay && typeof root.smiteOverlay.emitAmbientFireShout === "function") {
                    root.smiteOverlay.emitAmbientFireShout();
                }
                return;
            }

            if (root.activeConv || (root.bubbleItem && root.bubbleItem.active)) return;

            var candidates = [];
            for (var i = 0; i < rep.count; i++) {
                var vi = rep.itemAt(i);
                if (!vi || !vi.villagerData || !vi.visible || root._isVagrant(vi) || vi.isSleeping || vi.isDragging || vi.isPossessed || vi.inDialogue || vi.busyWithEvent || vi.inSmiteTask || vi.hasTaskOverride || vi.isZapped) continue;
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

    // Passing neighbor micro-emote reactions (waves & warm greetings; alarm during fires!)
    Timer {
        interval: root.emoteIntervalMs
        running: root.simRunning && root.villagerRepeater !== null
        repeat: true
        onTriggered: {
            var rep = root.villagerRepeater;
            if (!rep || rep.count < 2) return;
            var idx = Math.floor(Math.random() * rep.count);
            var v = rep.itemAt(idx);
            if (!v || !v.visible || root._isVagrant(v) || v.isSleeping || v.inDialogue || v.activeEmote.length > 0) return;

            if (root.fireEmergency) {
                var zones = (root.smiteOverlay && root.smiteOverlay.activeFireZones) ? root.smiteOverlay.activeFireZones : [];
                var nearest = null;
                var bestD = 320;
                for (var fi = 0; fi < zones.length; fi++) {
                    var d = Math.hypot(zones[fi].x - v.currentX, zones[fi].y - v.currentY);
                    if (d < bestD) { bestD = d; nearest = zones[fi]; }
                }
                if (nearest) {
                    if (!v.isMoving) v.faceTowards(nearest.x, nearest.y);
                    v.showEmote((Math.random() < 0.65) ? "alert" : "drop", 2000);
                }
                return;
            }

            var near = SimEngine.pickNearestVillager(rep, v.currentX, v.currentY, v.villagerData ? v.villagerData.id : "", 46.0);
            if (near && !root._isVagrant(near) && !near.isSleeping && !near.inDialogue && !near.inSmiteTask) {
                v.showEmote("wave", 1700);
                if (Math.random() < 0.5 && near.activeEmote.length === 0) near.showEmote("heart", 1700);
            }
        }
    }
}
