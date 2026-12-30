import QtQuick
import "../Singletons"
import "VillageConfig.js" as Config
import "VillageSimEngine.js" as SimEngine

// Unified Villager base component shared across all 5 Widgetwick villages.
// Standardizes 1.25x pixel-art scale, drag-and-drop, WASD possession indicator,
// delivery cargo icons, emote bubbles, sleeping Zzz, handheld watch lantern,
// 30 FPS path following, and dialogue/speech gesture timers.
Item {
    id: root

    // Core identity & world state
    property var villagerData: null
    property var dataModule: null
    property real currentX: (villagerData && villagerData.home) ? villagerData.home.x : 480
    property real currentY: (villagerData && villagerData.home) ? villagerData.home.y : 320
    property int facingDirection: 0 // 0: down, 1: left, 2: right, 3: up
    property int targetFacingDir: 0
    property int idleCol: 1         // 0 for V1 legacy sprites (0=idle, 1/2=steps), 1 for V2-V5 (1=idle, 0/2=steps)
    property int currentFrame: idleCol

    // Movement & interaction state
    property bool isMoving: false
    property bool isWorking: false
    property bool isDragging: false
    property bool dragMoved: false
    property real dragStartX: 0
    property real dragStartY: 0
    property real dragOffsetX: 0
    property real dragOffsetY: 0
    property bool inDialogue: false
    property bool isSpeaking: false
    property bool waitingForMeetup: false
    property bool simRunning: true
    property bool ecoActive: false
    readonly property bool ultraActive: !!(root.parent && root.parent.ultraActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 72)
            && root.currentX <= (root.parent.viewRight + 72)
            && root.currentY >= (root.parent.viewTop - 72)
            && root.currentY <= (root.parent.viewBottom + 72))
    property int villagerIndex: 0
    property int currentHour: (new Date()).getHours()
    property int currentMinute: (new Date()).getMinutes()
    property int carriedItemIndex: -1
    property var eveningTarget: null
    property bool isMounted: false
    property bool inBoat: false
    property bool isRaining: false
    property bool isSnowing: false
    property bool busyWithEvent: false
    property var spreadDestinationFn: null
    property bool useExternalNameTag: false
    property bool isAway: false
    property bool isUserHidden: false
    property bool isPossessed: false

    onIsUserHiddenChanged: {
        if (root.isUserHidden) {
            root.isMoving = false;
            root.pathQueue = [];
            root.inDialogue = false;
            root.isSpeaking = false;
            root.waitingForMeetup = false;
            root.activeEmote = "";
            root.isDragging = false;
            root.busyWithEvent = false;
        }
    }
    property bool isSleeping: false
    property bool isSwimming: false
    property int swimClipRows: 16
    property bool isNightWatch: false
    property bool isUnderMountain: false
    property bool showMineInterior: false
    property string activeEmote: ""

    // Visual & animation parameters (overrideable by biome subclasses)
    property int frameW: 16
    property int frameH: 20
    property real spriteScale: Config.VILLAGER_SCALE
    property real extraBobY: 0
    property string spriteSource: villagerData ? (villagerData.sprite || villagerData.humanSprite || "") : ""
    property string mountedSpriteSource: Config.assetUrl("villager_ragnar_mounted.png")
    property string actionSpriteSource: ""
    property bool isActionSpot: false
    property int actionFrame: Math.floor(Math.random() * 3)
    property int actionSwingCount: Math.floor(Math.random() * 3)
    property bool actionInBreather: (Math.random() < 0.45)
    property real actionTempoScale: 0.72 + Math.random() * 0.68
    property int actionJitterMs: Math.floor(Math.random() * 140)
    property int actionBreatherMs: 450 + Math.floor(Math.random() * 2400)
    property int actionMaxSwings: 2 + Math.floor(Math.random() * 4)
    property real moveSpeed: 28.0
    property real transformGlow: 0.0
    property color blanketColor: "#5c4838"
    property color blanketBorderColor: "#84654c"
    // Sleep tuck-in calibration: shifts head down onto the pillow & clips lower body under the bed's real painted quilt
    property real sleepOffsetY: 7
    property int sleepClipRows: 12
    property int sleepTopCropRows: 0
    property int sleepCuffW: 14
    readonly property real sleepBreathY: (root.simRunning && root.isTuckedIn && root.inViewport && !root.ecoActive && root.parent && root.parent.simTime !== undefined) ? (0.4 - 0.4 * Math.cos(root.parent.simTime * 2.327)) : 0
    property string hoverLabel: villagerData
        ? (villagerData.name + (villagerData.role ? (" (" + villagerData.role + ")") : "")
            + (root.isZapped ? " · Zapped"
                : (root.isTrappedByFire ? " · Trapped!"
                    : (root.smiteRole === "alarm_runner" ? " · Sounding Alarm!"
                        : (root.smiteRole === "firefighter" ? " · Fighting Fire"
                            : (root.smiteRole === "repairer" ? " · Repairing"
                                : (root.smiteRole === "fleeing" ? " · Fleeing Fire"
                                    : (root.smiteRole === "evacuating" ? " · Evacuating"
                                        : (root.isPossessed ? " · Controlled"
                                            : (root.isSleeping ? " · Asleep"
                                                : (root.inDialogue ? " · Chatting" : "")))))))))))
        : ""
    property bool enableInlineTooltip: false

    onIsActionSpotChanged: {
        if (!isActionSpot) {
            actionFrame = 0;
            actionSwingCount = 0;
            actionInBreather = false;
        } else {
            // Desynchronize working animations organically so groups never bob in lockstep!
            actionTempoScale = 0.72 + Math.random() * 0.68;
            actionJitterMs = Math.floor(Math.random() * 140);
            actionMaxSwings = 2 + Math.floor(Math.random() * 4);
            if (Math.random() < 0.45) {
                actionInBreather = true;
                actionBreatherMs = 350 + Math.floor(Math.random() * 2300);
                actionFrame = 0;
                actionSwingCount = 0;
            } else {
                actionInBreather = false;
                actionFrame = Math.floor(Math.random() * 3);
                actionSwingCount = Math.floor(Math.random() * actionMaxSwings);
            }
        }
    }

    // Extra biome visuals slot (e.g., Kragdûr ale tankard, Duskhollow moon aura)
    property alias extraVisuals: extraVisualsSlot.data

    readonly property bool isTuckedIn: root.isSleeping && !root.isMoving
    readonly property bool isHovered: mouseArea.containsMouse
    readonly property real drawW: Math.round(root.frameW * root.spriteScale)
    readonly property real drawH: Math.round(root.frameH * root.spriteScale)

    property var pathQueue: []
    property int _arrivalSpreadTries: 0

    // Smite / Fire / Bucket-brigade / Repair state
    property string smiteRole: ""       // "" | "firefighter" | "fleeing" | "repairer" | "evacuating"
    property int smiteTargetFireId: -1
    property bool isTrappedByFire: false
    property bool isSinged: false
    property bool isZapped: false
    property bool isCharred: false
    property bool zapFlashOn: false
    property real zapShakeX: 0
    property string bucketState: ""     // "" | "empty" | "full"
    property bool isRepairing: false
    property real repairBobY: 0
    property int repairSwingPhase: 0    // 0: idle, 1: raise, 2: strike, 3: recoil
    readonly property bool inSmiteTask: smiteRole.length > 0 || isZapped || isTrappedByFire

    function triggerZap(durationMs) {
        var dur = durationMs || 2600;
        root.isZapped = true;
        root.isCharred = true;
        root.zapFlashOn = true;
        root.pathQueue = [];
        root.isMoving = false;
        root.bucketState = "";
        root.isRepairing = false;
        root.smiteRole = "";
        root.smiteTargetFireId = -1;
        root.isTrappedByFire = false;
        root.busyWithEvent = false;
        root.taskOverrideUntilMs = Date.now() + dur + 600;
        root.showEmote("alert", dur);
        zapJitterTimer.remainingMs = dur;
        zapJitterTimer.restart();
        charFadeTimer.restart();
    }

    function triggerSinge(fx, fy) {
        if (root.isSleeping || root.isDragging) return;
        root.isSinged = true;
        root.isCharred = true;
        root.showEmote("alert", 2000);
        singeResetTimer.restart();
        charFadeTimer.restart();
        var dx = root.currentX - fx;
        var dy = root.currentY - fy;
        var len = Math.hypot(dx, dy);
        if (len < 0.5) {
            var ang = Math.random() * Math.PI * 2;
            dx = Math.cos(ang);
            dy = Math.sin(ang);
            len = 1.0;
        }
        var dist = 16 + Math.random() * 6;
        var rx = SimEngine.clamp(root.currentX + (dx / len) * dist, 20, Config.WORLD_W - 20);
        var ry = SimEngine.clamp(root.currentY + (dy / len) * dist, 24, Config.WORLD_H - 20);
        // Strictly respect walls and objects — never push a villager through solid geometry
        if (SimEngine.segmentIsWalkable(root.dataModule, root.currentX, root.currentY, rx, ry)) {
            root.currentX = rx;
            root.currentY = ry;
        }
        root.faceTowards(fx, fy);
    }

    // Unified signals (preserving both V1-V3 and V4-V5 signal names for full compatibility)
    signal villagerClicked(var data, real sceneX, real sceneY)
    signal clicked(var data, real sx, real sy)
    signal villagerDropped(var data, real sceneX, real sceneY)
    signal hoveredChanged(var villager, bool hovered)
    signal reachedDestination()
    signal actionFrameAdvanced(int frame, int swingCount)
    signal trappedByFire(var villager, real fx, real fy)

    visible: !root.isAway && !root.inBoat && opacity > 0.01
    opacity: (root.isUnderMountain && !root.showMineInterior) ? 0.0 : 1.0
    Behavior on opacity { NumberAnimation { duration: 280; easing.type: Easing.InOutQuad } }

    x: Math.round(currentX - drawW * 0.5 + zapShakeX)
    y: Math.round(currentY - drawH + 3 + extraBobY + repairBobY)
    width: drawW
    height: drawH
    z: root.isDragging
        ? 1450
        : (root.isUnderMountain ? (148 + Math.round(currentY * 0.25)) : Math.round(currentY))

    function _stepCols() {
        return (root.idleCol === 0) ? [1, 2] : [0, 2];
    }

    function showEmote(kind, durationMs) {
        if (!kind) return;
        root.activeEmote = kind;
        emoteCanvas.requestPaint();
        emoteHideTimer.interval = durationMs || 2200;
        emoteHideTimer.restart();
    }

    function faceTowards(tx, ty) {
        var dx = tx - root.currentX;
        var dy = ty - root.currentY;
        if (Math.abs(dx) >= Math.abs(dy) * 0.85) {
            root.facingDirection = (dx > 0) ? 2 : 1;
        } else {
            root.facingDirection = (dy > 0) ? 0 : 3;
        }
        root.targetFacingDir = root.facingDirection;
    }

    property real taskOverrideUntilMs: 0
    property bool _taskOverrideActive: false
    readonly property bool hasTaskOverride: inSmiteTask || _taskOverrideActive

    onTaskOverrideUntilMsChanged: {
        var rem = root.taskOverrideUntilMs - Date.now();
        if (root.taskOverrideUntilMs > 0 && rem > 0) {
            root._taskOverrideActive = true;
            taskOverrideTimer.interval = Math.max(50, Math.round(rem));
            taskOverrideTimer.restart();
        } else {
            taskOverrideTimer.stop();
            root._taskOverrideActive = false;
        }
    }

    function setLocation(nx, ny, dir) {
        root.currentX = SimEngine.clamp(nx, 16, Config.WORLD_W - 16);
        root.currentY = SimEngine.clamp(ny, 16, Config.WORLD_H - 16);
        if (dir !== undefined && dir !== null && typeof dir === "number") {
            root.facingDirection = dir;
            root.targetFacingDir = dir;
        }
        root.pathQueue = [];
        root.isMoving = false;
        root.currentFrame = root.idleCol;
    }

    function _villagerRepeater() {
        return (root.parent && root.parent.villagerRepeaterRef) ? root.parent.villagerRepeaterRef : null;
    }

    function isSpotCrowded(tx, ty, minDist) {
        var rep = _villagerRepeater();
        if (!rep) return false;
        return SimEngine.isCrowded(rep, root.villagerData ? root.villagerData.id : "", tx, ty, minDist !== undefined ? minDist : 20.0);
    }

    function pickFreeSpot(candidates, preferredIndex, minDist) {
        var rep = _villagerRepeater();
        return SimEngine.pickFreeSpot(rep, root.dataModule, root.villagerData ? root.villagerData.id : "", candidates, root.currentX, root.currentY, minDist !== undefined ? minDist : 20.0, preferredIndex);
    }

    function pickClosestFreeSpot(candidates, minDist) {
        var rep = _villagerRepeater();
        return SimEngine.pickClosestFreeSpot(rep, root.dataModule, root.villagerData ? root.villagerData.id : "", candidates, root.currentX, root.currentY, minDist !== undefined ? minDist : 20.0);
    }

    function navigateTo(targetOrWaypoints, ty, endDir, speedOverride) {
        if (root.isDragging || root.isPossessed) return false;
        root._arrivalSpreadTries = 0;
        var fireZones = (root.parent && root.parent.activeFireZones) ? root.parent.activeFireZones : [];
        var hasFires = !!(fireZones && fireZones.length > 0);
        var pts = null;
        var goalX = 0;
        var goalY = 0;
        var lastDir = (endDir !== undefined && endDir !== null) ? endDir : root.targetFacingDir;
        var isArrayInput = Array.isArray(targetOrWaypoints);

        if (isArrayInput) {
            if (targetOrWaypoints.length === 0) return false;
            var q = [];
            for (var i = 0; i < targetOrWaypoints.length; i++) q.push(targetOrWaypoints[i]);
            var last = q[q.length - 1];
            goalX = last.x;
            goalY = last.y;
            if (last && last.dir !== undefined) lastDir = last.dir;
            if (hasFires && SimEngine.pathHitsFire(root.currentX, root.currentY, q, fireZones, root.smiteTargetFireId)) {
                pts = SimEngine.computeFireSafePath(root.dataModule, root.currentX, root.currentY, goalX, goalY, fireZones, root.smiteTargetFireId);
            } else {
                pts = q;
            }
        } else {
            goalX = targetOrWaypoints;
            goalY = ty;
            if (hasFires) {
                pts = SimEngine.computeFireSafePath(root.dataModule, root.currentX, root.currentY, goalX, goalY, fireZones, root.smiteTargetFireId);
            } else {
                pts = SimEngine.computePath(root.dataModule, root.currentX, root.currentY, goalX, goalY);
            }
        }

        // Universal anti-overlap: if destination is occupied or claimed by another villager, spread to a nearby free spot
        if (!root.isSleeping && !root.inDialogue && !root.waitingForMeetup && !root.inSmiteTask) {
            var rep = _villagerRepeater();
            var vid = root.villagerData ? root.villagerData.id : "";
            if (rep && SimEngine.isCrowded(rep, vid, goalX, goalY, 19.0)) {
                var sp = SimEngine.spreadDestination(rep, root.dataModule, vid, goalX, goalY, 19.0);
                if (Math.hypot(sp.x - goalX, sp.y - goalY) > 2.0) {
                    goalX = sp.x;
                    goalY = sp.y;
                    if (isArrayInput && pts && pts.length > 0) {
                        pts.push({ x: sp.x, y: sp.y, dir: lastDir });
                    } else if (hasFires) {
                        pts = SimEngine.computeFireSafePath(root.dataModule, root.currentX, root.currentY, goalX, goalY, fireZones, root.smiteTargetFireId);
                    } else {
                        pts = SimEngine.computePath(root.dataModule, root.currentX, root.currentY, goalX, goalY);
                    }
                }
            }
        }

        if (hasFires && (!pts || pts.length === 0) && Math.hypot(goalX - root.currentX, goalY - root.currentY) > 16) {
            root.pathQueue = [];
            root.isMoving = false;
            root.currentFrame = root.idleCol;
            // Verify this empty path was genuinely caused by a burning fire before flagging trapped!
            var nearF = fireZones[0];
            var nearD = 1e9;
            for (var fi = 0; fi < fireZones.length; fi++) {
                var fd = Math.hypot(fireZones[fi].x - root.currentX, fireZones[fi].y - root.currentY);
                if (fd < nearD) { nearD = fd; nearF = fireZones[fi]; }
            }
            var causedByFire = (nearD <= 240);
            if (!causedByFire) {
                var unblocked = SimEngine.computePath(root.dataModule, root.currentX, root.currentY, goalX, goalY);
                causedByFire = !!(unblocked && unblocked.length > 0 && SimEngine.pathHitsFire(root.currentX, root.currentY, unblocked, fireZones, root.smiteTargetFireId));
            }
            if (causedByFire) {
                root.isTrappedByFire = true;
                if (nearF) root.faceTowards(nearF.x, nearF.y);
                root.showEmote("alert", 2600);
                if (nearF) root.trappedByFire(root, nearF.x, nearF.y);
            } else {
                root.isTrappedByFire = false;
            }
            return false;
        }

        root.isTrappedByFire = false;
        root.targetFacingDir = lastDir;
        root.pathQueue = pts || [];
        if (speedOverride !== undefined && speedOverride > 0) {
            root.moveSpeed = speedOverride;
        }
        root.isMoving = root.pathQueue.length > 0;
        return root.isMoving;
    }

    function isAtAnySpot(spots, tol) {
        if (!spots || spots.length === 0) return false;
        var t = (tol !== undefined) ? tol : 18.0;
        for (var i = 0; i < spots.length; i++) {
            if (Math.hypot(spots[i].x - root.currentX, spots[i].y - root.currentY) <= t) {
                return true;
            }
        }
        return false;
    }

    function pickWorkSpot() {
        if (!root.villagerData || !root.villagerData.workSpots || root.villagerData.workSpots.length === 0) {
            return (root.villagerData && root.villagerData.home) ? root.villagerData.home : { x: root.currentX, y: root.currentY, dir: 0 };
        }
        var spots = root.villagerData.workSpots;
        return spots[Math.floor(Math.random() * spots.length)];
    }

    function restorePostDialogueState() {
        root.currentFrame = root.idleCol;
        if (!root.villagerData) return;
        if (root.isSleeping) {
            root.facingDirection = 0;
            root.targetFacingDir = 0;
            return;
        }
        if (root.villagerData.workSpots && root.villagerData.workSpots.length > 0) {
            var bestDir = root.facingDirection;
            var bestDist = 1e9;
            for (var i = 0; i < root.villagerData.workSpots.length; i++) {
                var ws = root.villagerData.workSpots[i];
                var d = Math.hypot(ws.x - root.currentX, ws.y - root.currentY);
                if (d < bestDist) {
                    bestDist = d;
                    bestDir = (ws.dir !== undefined) ? ws.dir : 0;
                }
            }
            if (bestDist < 28) {
                root.facingDirection = bestDir;
                root.targetFacingDir = bestDir;
                root.isWorking = true;
            }
        }
    }

    Timer {
        id: emoteHideTimer
        interval: 2200
        repeat: false
        onTriggered: root.activeEmote = ""
    }

    // Player possession ring (visible when user possesses this villager in ANY of the 5 villages!)
    Rectangle {
        visible: root.isPossessed
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: -2
        width: Math.max(18, root.drawW)
        height: 7
        radius: 4
        color: "#3868e882"
        border.width: 1
        border.color: "#b896ffa8"
        z: -1
    }

    // Optional transformation glow halo (e.g. Duskhollow werewolf lunar shift)
    Rectangle {
        visible: root.transformGlow > 0.01
        anchors.centerIn: parent
        width: root.drawW * (0.9 + (1.0 - root.transformGlow) * 1.1)
        height: width
        radius: width * 0.5
        color: "transparent"
        border.width: 2
        border.color: Qt.rgba(0.68, 0.90, 1.0, root.transformGlow * 0.85)
        z: 18
    }

    // Emote Bubble (floating above head)
    Item {
        visible: root.activeEmote.length > 0 && !root.isSleeping
        width: 13
        height: 13
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        z: 16

        Canvas {
            id: emoteCanvas
            anchors.fill: parent
            onPaint: {
                var ctx = getContext("2d");
                ctx.clearRect(0, 0, width, height);
                var k = root.activeEmote;
                if (!k) return;
                ctx.fillStyle = "#fff8eb";
                ctx.fillRect(1, 1, 11, 10);
                ctx.fillStyle = "#3a2418";
                ctx.fillRect(1, 0, 11, 1);
                ctx.fillRect(1, 11, 11, 1);
                ctx.fillRect(0, 1, 1, 10);
                ctx.fillRect(12, 1, 1, 10);
                ctx.fillRect(5, 12, 3, 1);

                if (k === "heart") {
                    ctx.fillStyle = "#d9464f";
                    ctx.fillRect(3, 3, 2, 2); ctx.fillRect(8, 3, 2, 2);
                    ctx.fillRect(2, 4, 9, 2); ctx.fillRect(3, 6, 7, 2);
                    ctx.fillRect(5, 8, 3, 1); ctx.fillRect(6, 9, 1, 1);
                } else if (k === "note" || k === "music") {
                    ctx.fillStyle = "#2f5f8a";
                    ctx.fillRect(5, 2, 5, 1); ctx.fillRect(5, 3, 1, 5);
                    ctx.fillRect(9, 3, 1, 4); ctx.fillRect(3, 7, 3, 2);
                    ctx.fillRect(7, 6, 3, 2);
                } else if (k === "drop") {
                    ctx.fillStyle = "#3a7ec4";
                    ctx.fillRect(6, 2, 1, 2); ctx.fillRect(5, 4, 3, 2);
                    ctx.fillRect(4, 6, 5, 3); ctx.fillRect(5, 9, 3, 1);
                } else if (k === "wave") {
                    ctx.fillStyle = "#487c4e";
                    ctx.fillRect(3, 6, 2, 2); ctx.fillRect(6, 4, 2, 4);
                    ctx.fillRect(9, 3, 1, 4);
                } else if (k === "dizzy") {
                    ctx.fillStyle = "#9c6222";
                    ctx.fillRect(3, 3, 7, 1); ctx.fillRect(9, 4, 1, 5);
                    ctx.fillRect(4, 8, 5, 1); ctx.fillRect(4, 5, 1, 3);
                    ctx.fillRect(5, 5, 3, 1);
                } else if (k === "hammer" || k === "repair") {
                    ctx.fillStyle = "#5c4636"; ctx.fillRect(6, 5, 1, 5);
                    ctx.fillStyle = "#4b5563"; ctx.fillRect(3, 2, 7, 3);
                } else if (k === "toast" || k === "mug") {
                    ctx.fillStyle = "#c88628"; ctx.fillRect(4, 4, 5, 6);
                    ctx.fillStyle = "#fff5d8"; ctx.fillRect(4, 2, 5, 2);
                } else {
                    ctx.fillStyle = "#c87d28";
                    ctx.fillRect(6, 2, 1, 5); ctx.fillRect(6, 8, 1, 2);
                }
            }
        }
    }

    // Ultra-only dynamic directional sun shadow (shifts left in morning, right in afternoon/golden hour)
    Item {
        id: ultraSunShadow
        readonly property real totalM: root.currentHour * 60 + root.currentMinute
        readonly property real sunBias: Math.max(-1.0, Math.min(1.0, ((totalM - 390.0) / 720.0 - 0.5) * 2.0))
        readonly property int shiftX: Math.round(sunBias * 8)
        visible: root.ultraActive
            && !(root.parent && root.parent.isUnderground)
            && !root.isSleeping && !root.isSwimming && !root.isDragging
            && root.currentHour >= 7 && root.currentHour < 19
        x: Math.round((parent.width - width) * 0.5 + shiftX * 0.55)
        y: Math.round(parent.height - height)
        width: Math.max(8, footShadow.shadowW + Math.abs(shiftX))
        height: 4
        z: -1

        Rectangle { x: 2; y: 0; width: Math.max(4, parent.width - 4); height: 1; color: "#120c1420"; antialiasing: false }
        Rectangle { x: 1; y: 1; width: Math.max(6, parent.width - 2); height: 2; color: "#180c1420"; antialiasing: false }
        Rectangle { x: 2; y: 3; width: Math.max(4, parent.width - 4); height: 1; color: "#120c1420"; antialiasing: false }
    }

    // Crisp 1px Ultra-only rim highlight along sun/fire-facing silhouette edge
    Item {
        id: ultraRimLight
        readonly property real totalM: root.currentHour * 60 + root.currentMinute
        readonly property bool isGoldenRim: !(root.parent && root.parent.isUnderground) && totalM >= 990 && totalM < 1095
        readonly property bool isNearFireRim: {
            var fz = (root.parent && root.parent.activeFireZones) ? root.parent.activeFireZones : [];
            for (var i = 0; i < fz.length; i++) {
                if (fz[i] && Math.hypot(fz[i].x - root.currentX, fz[i].y - root.currentY) <= 90) return true;
            }
            return false;
        }
        visible: root.ultraActive && !root.isSleeping && !root.isDragging && !root.isZapped && (isGoldenRim || isNearFireRim)
        x: Math.round((parent.width - root.drawW) * 0.5)
        y: Math.round(parent.height - root.drawH + 3)
        width: root.drawW
        height: root.drawH
        z: 9
        readonly property color rimColor: isNearFireRim ? "#ffae52" : "#ffe4a4"

        Rectangle { x: 4; y: 3; width: 2; height: 1; color: ultraRimLight.rimColor; opacity: 0.72; antialiasing: false }
        Rectangle { x: 3; y: 5; width: 1; height: 3; color: ultraRimLight.rimColor; opacity: 0.65; antialiasing: false }
        Rectangle { x: 3; y: 9; width: 1; height: 4; color: ultraRimLight.rimColor; opacity: 0.52; antialiasing: false }
    }

    // Crisp 2-tier stepped pixel-art shadow at feet
    Item {
        id: footShadow
        readonly property int shadowW: root.isMounted ? 26 : (root.isDragging ? 10 : Math.max(8, Math.round((root.frameW * 0.88) / 2) * 2))
        readonly property int shadowH: root.isMounted ? 5 : (root.isDragging ? 3 : 4)
        readonly property int coreInset: root.isMounted ? 4 : 2
        readonly property color outerColor: root.isDragging ? "#28000000" : "#1c000000"
        readonly property color coreColor: root.isDragging ? "#3c000000" : "#2c000000"
        x: Math.round((parent.width - width) * 0.5)
        y: Math.round(parent.height - height - (root.isDragging ? -2 : 1))
        width: shadowW
        height: shadowH
        visible: !root.isSleeping && !root.isSwimming

        // Outer stepped faint ring (zero overlap with inner core)
        Rectangle { x: 2; y: 0; width: Math.max(4, parent.width - 4); height: 1; color: parent.outerColor; antialiasing: false }
        Rectangle { x: 0; y: 1; width: parent.coreInset; height: Math.max(1, parent.height - 2); color: parent.outerColor; antialiasing: false }
        Rectangle { x: parent.width - parent.coreInset; y: 1; width: parent.coreInset; height: Math.max(1, parent.height - 2); color: parent.outerColor; antialiasing: false }
        Rectangle { x: 2; y: parent.height - 1; width: Math.max(4, parent.width - 4); height: 1; color: parent.outerColor; antialiasing: false }
        // Inner darker core
        Rectangle { x: parent.coreInset; y: 1; width: Math.max(4, parent.width - parent.coreInset * 2); height: Math.max(1, parent.height - 2); color: parent.coreColor; antialiasing: false }
    }

    // Standard Walking/Idle Sprite (uniform 1.25x canonical pixel scale!)
    // When tucked in bed, shifts head onto the pillow and clips lower torso/legs cleanly under the bed's real quilt.
    // When swimming, clips lower body cleanly at the waterline (`swimClipRows`) and sinks torso flush to water!
    Item {
        id: spriteBox
        width: root.frameW
        height: root.isTuckedIn ? root.sleepClipRows : (root.isSwimming ? root.swimClipRows : root.frameH)
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.isTuckedIn
            ? Math.round(root.sleepOffsetY + root.sleepBreathY)
            : (root.isSwimming
                ? Math.round(parent.height - height * root.spriteScale + 2)
                : (parent.height - height - (root.isDragging ? 4 : 0)))
        clip: true
        scale: root.spriteScale
        transformOrigin: (root.isTuckedIn || root.isSwimming) ? Item.Top : Item.Bottom
        visible: !actionSpriteBox.visible && !mountedSpriteBox.visible
        opacity: (root.isZapped && !root.isSleeping) ? (root.zapFlashOn ? 0.58 : 1.0) : ((root.isCharred && !root.isSleeping) ? 0.84 : 1.0)

        Image {
            id: spriteSheet
            source: root.spriteSource
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * root.frameW
            y: -root.facingDirection * root.frameH - (root.isTuckedIn ? root.sleepTopCropRows : 0)
        }
    }

    // Optional 32x32 Mounted Cavalry Sprite (e.g. Ragnar on Stormhoof)
    Item {
        id: mountedSpriteBox
        width: 32
        height: 32
        visible: root.isMounted && !root.isSleeping
        opacity: (root.isZapped && !root.isSleeping) ? (root.zapFlashOn ? 0.58 : 1.0) : ((root.isCharred && !root.isSleeping) ? 0.84 : 1.0)
        scale: root.spriteScale
        transformOrigin: Item.Bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: -2
        clip: true

        Image {
            source: root.mountedSpriteSource
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * 32
            y: -root.facingDirection * 32
        }
    }

    // 32x32 Work Action Sprite (hoeing, chopping, forging, harp, archery, wolf craft)
    Item {
        id: actionSpriteBox
        width: 32
        height: 32
        visible: root.isActionSpot && !root.isMounted && root.actionSpriteSource.length > 0
        opacity: (root.isZapped && !root.isSleeping) ? (root.zapFlashOn ? 0.58 : 1.0) : ((root.isCharred && !root.isSleeping) ? 0.84 : 1.0)
        scale: root.spriteScale
        transformOrigin: Item.Bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: -6
        clip: true

        Image {
            source: root.actionSpriteSource
            smooth: false
            fillMode: Image.Pad
            x: -root.actionFrame * 32
            y: -root.facingDirection * 32
        }
    }

    // Biome-specific visual overlay hook (tankards, extra props)
    Item {
        id: extraVisualsSlot
        anchors.fill: parent
        z: 8
    }

    // Zapped electric crackle (silhouette-safe pixel sparks, no full-bounding-box rectangle)
    Item {
        id: zapCrackle
        visible: root.isZapped && !root.isSleeping
        x: Math.round((parent.width - width) * 0.5)
        y: Math.round((parent.height - height) * 0.5)
        width: root.drawW
        height: root.drawH
        z: 10

        // Spark 1: upper-left jagged bolt
        Rectangle { x: root.zapFlashOn ? 2 : 4; y: root.zapFlashOn ? 4 : 6; width: 1; height: 2; color: root.zapFlashOn ? "#f0fbff" : "#5ce1ff"; antialiasing: false }
        Rectangle { x: root.zapFlashOn ? 3 : 5; y: root.zapFlashOn ? 5 : 5; width: 2; height: 1; color: root.zapFlashOn ? "#5ce1ff" : "#f0fbff"; antialiasing: false }
        // Spark 2: upper-right crackling zip
        Rectangle { x: parent.width - (root.zapFlashOn ? 5 : 4); y: root.zapFlashOn ? 5 : 8; width: 2; height: 1; color: root.zapFlashOn ? "#f0fbff" : "#5ce1ff"; antialiasing: false }
        Rectangle { x: parent.width - (root.zapFlashOn ? 4 : 3); y: root.zapFlashOn ? 6 : 9; width: 1; height: 2; color: "#5ce1ff"; antialiasing: false }
        // Spark 3: mid-left horizontal snap
        Rectangle { x: root.zapFlashOn ? 1 : 3; y: Math.round(parent.height * 0.55) + (root.zapFlashOn ? 0 : -2); width: 2; height: 1; color: root.zapFlashOn ? "#8be9ff" : "#f0fbff"; antialiasing: false }
        Rectangle { x: root.zapFlashOn ? 2 : 2; y: Math.round(parent.height * 0.55) + (root.zapFlashOn ? 1 : -1); width: 1; height: 2; color: "#f0fbff"; antialiasing: false }
        // Spark 4: lower-right sharp spark
        Rectangle { x: parent.width - (root.zapFlashOn ? 6 : 4); y: Math.round(parent.height * 0.65) + (root.zapFlashOn ? -1 : 2); width: 1; height: 2; color: root.zapFlashOn ? "#5ce1ff" : "#f0fbff"; antialiasing: false }
        Rectangle { x: parent.width - (root.zapFlashOn ? 5 : 5); y: Math.round(parent.height * 0.65) + (root.zapFlashOn ? 0 : 3); width: 2; height: 1; color: "#f0fbff"; antialiasing: false }
    }

    // Lingering charred soot specks (silhouette-safe, no bounding-box rectangle)
    Item {
        id: charredWisps
        visible: root.isCharred && !root.isZapped && !root.isSleeping
        x: Math.round((parent.width - width) * 0.5)
        y: Math.round(parent.height * 0.2)
        width: 12
        height: 10
        z: 10

        Rectangle { x: 2; y: 5; width: 1; height: 1; color: "#a02a2320"; antialiasing: false }
        Rectangle { x: 6; y: 2; width: 2; height: 1; color: "#90362e2a"; antialiasing: false }
        Rectangle { x: 9; y: 6; width: 1; height: 1; color: "#88221b18"; antialiasing: false }
    }

    // Reuses MIT pixelfx spark_arc sprite while zapped!
    PixelFxSprite {
        visible: root.isZapped && !root.isSleeping
        fxName: "spark_arc"
        frameCount: 20
        frameWidth: 92
        frameHeight: 103
        fps: 18
        spriteScale: 0.32
        simRunning: root.simRunning && root.isZapped
        centerX: parent.width * 0.5
        centerY: parent.height * 0.52
        z: 14
    }

    // Handheld wooden water bucket during bucket-brigade firefighting
    Item {
        visible: root.bucketState.length > 0 && !root.isSleeping && !root.isZapped
        x: (root.facingDirection === 1) ? -2 : (root.drawW - 6)
        y: Math.round(root.drawH * 0.54) + (root.isMoving && root.currentFrame !== root.idleCol ? -1 : 0)
        width: 8
        height: 8
        z: 11
        // Handle
        Rectangle { x: 1; y: 0; width: 6; height: 1; color: "#4f3a29" }
        Rectangle { x: 1; y: 1; width: 1; height: 2; color: "#4f3a29" }
        Rectangle { x: 6; y: 1; width: 1; height: 2; color: "#4f3a29" }
        // Bucket body
        Rectangle { x: 1; y: 2; width: 6; height: 5; color: "#8c5f3b"; border.width: 1; border.color: "#4a311e" }
        Rectangle { x: 1; y: 4; width: 6; height: 1; color: "#5c6470" }
        // Water top when full
        Rectangle { visible: root.bucketState === "full"; x: 2; y: 2; width: 4; height: 2; color: "#4ab6f5" }
        Rectangle { visible: root.bucketState === "full"; x: 3; y: 2; width: 2; height: 1; color: "#c2efff" }
    }

    // Pixel-snapped repair hammer (2 crisp integer-aligned poses: raised vs strike)
    Item {
        id: repairHammer
        readonly property bool facingLeft: root.facingDirection === 1
        readonly property bool isStrikePose: root.repairSwingPhase === 2 || root.repairSwingPhase === 3
        visible: root.isRepairing && !root.isSleeping && !root.isZapped
        x: isStrikePose
            ? (facingLeft
                ? (-8 + (root.repairSwingPhase === 3 ? 2 : 0))
                : (root.drawW - 4 + (root.repairSwingPhase === 3 ? -2 : 0)))
            : (facingLeft ? -5 : (root.drawW - 7))
        y: isStrikePose
            ? Math.round(root.drawH * 0.34)
            : (Math.round(root.drawH * 0.24) + (root.repairSwingPhase === 1 ? -1 : 0))
        width: 12
        height: 12
        z: 13

        // Pose A: raised upright
        Item {
            anchors.fill: parent
            visible: !repairHammer.isStrikePose
            // Wooden handle
            Rectangle { x: 5; y: 4; width: 2; height: 8; color: "#7a5230"; antialiasing: false }
            Rectangle { x: 6; y: 4; width: 1; height: 8; color: "#5c3d22"; antialiasing: false }
            // Iron head (outline + fill + highlight)
            Rectangle { x: 2; y: 1; width: 8; height: 4; color: "#2b3036"; antialiasing: false }
            Rectangle { x: 3; y: 2; width: 6; height: 2; color: "#5e6873"; antialiasing: false }
            Rectangle { x: 3; y: 2; width: 6; height: 1; color: "#9aa5b1"; antialiasing: false }
        }

        // Pose B: crisp horizontal strike
        Item {
            anchors.fill: parent
            visible: repairHammer.isStrikePose
            // Wooden handle
            Rectangle { x: repairHammer.facingLeft ? 4 : 0; y: 5; width: 8; height: 2; color: "#7a5230"; antialiasing: false }
            Rectangle { x: repairHammer.facingLeft ? 4 : 0; y: 6; width: 8; height: 1; color: "#5c3d22"; antialiasing: false }
            // Iron head (outline + fill + highlight)
            Rectangle { x: repairHammer.facingLeft ? 1 : 7; y: 2; width: 4; height: 8; color: "#2b3036"; antialiasing: false }
            Rectangle { x: repairHammer.facingLeft ? 2 : 8; y: 3; width: 2; height: 6; color: "#5e6873"; antialiasing: false }
            Rectangle { x: repairHammer.facingLeft ? 2 : 9; y: 3; width: 1; height: 6; color: "#9aa5b1"; antialiasing: false }
        }
    }

    // Tiny crisp pixel sparks / wood chips popping off on hammer strike frame
    Item {
        visible: root.isRepairing && root.repairSwingPhase === 2 && !root.isSleeping && !root.isZapped
        x: (root.facingDirection === 1) ? -10 : (root.drawW + 2)
        y: Math.round(root.drawH * 0.36)
        width: 10
        height: 10
        z: 14
        Rectangle { x: 1; y: 2; width: 2; height: 2; color: "#ffe169"; antialiasing: false }
        Rectangle { x: 6; y: 0; width: 2; height: 2; color: "#ff9e2c"; antialiasing: false }
        Rectangle { x: 7; y: 6; width: 2; height: 2; color: "#c28f5c"; antialiasing: false }
        Rectangle { x: 3; y: 7; width: 2; height: 1; color: "#fff5c2"; antialiasing: false }
    }

    Timer {
        id: repairAnimTimer
        interval: 210
        running: root.simRunning && !root.isAway && root.inViewport && root.isRepairing && !root.isSleeping && !root.isZapped
        repeat: true
        onRunningChanged: {
            if (!running) {
                root.repairSwingPhase = 0;
                root.repairBobY = 0;
            }
        }
        onTriggered: {
            root.repairSwingPhase = (root.repairSwingPhase + 1) % 4;
            root.repairBobY = (root.repairSwingPhase === 2) ? 1 : ((root.repairSwingPhase === 1) ? -1 : 0);
        }
    }

    Timer {
        id: zapJitterTimer
        interval: 85
        repeat: true
        property int remainingMs: 0
        onTriggered: {
            remainingMs -= interval;
            if (remainingMs <= 0) {
                root.isZapped = false;
                root.zapFlashOn = false;
                root.zapShakeX = 0;
                stop();
                return;
            }
            root.zapFlashOn = !root.zapFlashOn;
            root.zapShakeX = (Math.random() - 0.5) * 4;
        }
    }

    Timer {
        id: singeResetTimer
        interval: 1800
        repeat: false
        onTriggered: root.isSinged = false
    }

    Timer {
        id: taskOverrideTimer
        repeat: false
        onTriggered: {
            root.taskOverrideUntilMs = 0;
            root._taskOverrideActive = false;
        }
    }

    Timer {
        id: charFadeTimer
        interval: 12000
        repeat: false
        onTriggered: root.isCharred = false
    }

    // Crisp 16-bit pixel-art turned-down linen sheet cuff bridging the tucked villager onto the bed's real quilt
    Item {
        id: sleepSheetCuff
        visible: root.isTuckedIn
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.round(root.sleepOffsetY + root.sleepBreathY + root.sleepClipRows * root.spriteScale) - 2
        width: root.sleepCuffW
        height: 4
        scale: root.spriteScale
        transformOrigin: Item.Top
        z: 5

        // Row 0: sunlit cream linen fold highlight
        Rectangle { x: 1; y: 0; width: parent.width - 2; height: 1; color: "#c4bcac"; antialiasing: false }
        Rectangle { x: 2; y: 0; width: Math.max(2, parent.width - 4); height: 1; color: "#eee8da"; antialiasing: false }
        // Row 1: warm linen body with soft rounded corner tabs & right-side fold shadow
        Rectangle { x: 0; y: 1; width: 1; height: 1; color: "#b6ae9e"; antialiasing: false }
        Rectangle { x: 1; y: 1; width: parent.width - 2; height: 1; color: "#e0d8c6"; antialiasing: false }
        Rectangle { x: parent.width - 3; y: 1; width: 2; height: 1; color: "#c0b6a2"; antialiasing: false }
        Rectangle { x: parent.width - 1; y: 1; width: 1; height: 1; color: "#a49a8c"; antialiasing: false }
        // Row 2: folded underside crease
        Rectangle { x: 1; y: 2; width: parent.width - 2; height: 1; color: "#b0a696"; antialiasing: false }
        Rectangle { x: Math.floor(parent.width * 0.35); y: 2; width: 1; height: 1; color: "#968c7e"; antialiasing: false }
        Rectangle { x: Math.floor(parent.width * 0.68); y: 2; width: 1; height: 1; color: "#968c7e"; antialiasing: false }
        // Row 3: soft contact shadow cast onto the bed's painted quilt underneath
        Rectangle { x: 1; y: 3; width: parent.width - 2; height: 1; color: "#582a2222"; antialiasing: false }
    }

    // Floating pixel-art sleepy "z Z z" indicator
    Item {
        id: sleepZzz
        visible: root.isSleeping
        x: Math.round((parent.width - width) * 0.5)
        y: Math.round(-height - (root.isTuckedIn ? (2 - root.sleepOffsetY) : 2))
        width: 17
        height: 12
        z: 10

        readonly property real floatPhase: (root.simRunning && root.isSleeping && root.inViewport && !root.ecoActive && root.parent && root.parent.simTime !== undefined) ? ((root.parent.simTime / 2.6) % 1.0) : 0

        function glyphOpacity(p) {
            if (p < 0.25) return 0.35 + (p / 0.25) * 0.6;
            if (p > 0.72) return 0.95 * (1.0 - (p - 0.72) / 0.28);
            return 0.95;
        }

        // First small 3x4 pixel "z"
        Item {
            readonly property real p: (sleepZzz.floatPhase + 0.0) % 1.0
            x: 0
            y: 6 - Math.round(p * 6)
            width: 3; height: 4
            opacity: sleepZzz.glyphOpacity(p)
            Rectangle { x: 0; y: 0; width: 3; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 2; y: 1; width: 1; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 1; y: 2; width: 1; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 0; y: 3; width: 3; height: 1; color: "#c2d8f2"; antialiasing: false }
        }

        // Center large 5x5 pixel "Z"
        Item {
            readonly property real p: (sleepZzz.floatPhase + 0.33) % 1.0
            x: 6
            y: 3 - Math.round(p * 6)
            width: 5; height: 5
            opacity: sleepZzz.glyphOpacity(p)
            Rectangle { x: 0; y: 0; width: 5; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 3; y: 1; width: 1; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 2; y: 2; width: 1; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 1; y: 3; width: 1; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 0; y: 4; width: 5; height: 1; color: "#c2d8f2"; antialiasing: false }
        }

        // Third small 3x4 pixel "z"
        Item {
            readonly property real p: (sleepZzz.floatPhase + 0.66) % 1.0
            x: 13
            y: 7 - Math.round(p * 6)
            width: 3; height: 4
            opacity: sleepZzz.glyphOpacity(p)
            Rectangle { x: 0; y: 0; width: 3; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 2; y: 1; width: 1; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 1; y: 2; width: 1; height: 1; color: "#c2d8f2"; antialiasing: false }
            Rectangle { x: 0; y: 3; width: 3; height: 1; color: "#c2d8f2"; antialiasing: false }
        }
    }

    // Handheld glowing brass watch lantern during Night Watch patrol
    Item {
        visible: root.isNightWatch && !root.isSleeping && !root.isMounted
        x: (root.facingDirection === 1) ? 0 : ((root.facingDirection === 2) ? (root.drawW - 6) : (root.drawW - 7))
        y: Math.round(root.drawH * 0.5) + (root.isMoving && root.currentFrame !== root.idleCol ? -1 : 0)
        width: 6
        height: 8
        z: 9

        Rectangle { anchors.centerIn: parent; width: 14; height: 14; radius: 7; color: "#38ffcf68" }
        Rectangle { x: 1; y: 0; width: 4; height: 2; color: "#2b221e" }
        Rectangle { x: 1; y: 6; width: 4; height: 2; color: "#2b221e" }
        Rectangle { x: 1; y: 2; width: 4; height: 4; color: "#ffcf5e"; border.width: 1; border.color: "#7a4a1e" }
        Rectangle { x: 2; y: 3; width: 2; height: 2; color: "#fff8d4" }
    }

    // Carried delivery cargo icon hovering above hands while hauling (ALL 5 villages!)
    Item {
        visible: root.carriedItemIndex >= 0 && !root.isSleeping
        width: 16
        height: 16
        clip: true
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: -2
        z: 12

        Image {
            source: Config.assetUrl("delivery_item_icons.png")
            smooth: false
            fillMode: Image.Pad
            x: -(root.carriedItemIndex >= 0 ? root.carriedItemIndex : 0) * 16
            y: (root.simRunning && root.inViewport && !root.ecoActive && root.isMoving && root.carriedItemIndex >= 0 && root.parent && root.parent.simTime !== undefined) ? Math.round(-1.0 + Math.cos(root.parent.simTime * 19.63)) : 0
        }
    }

    // Optional inline hover tooltip (when scene does not draw an external name tag)
    Rectangle {
        visible: root.enableInlineTooltip && !root.useExternalNameTag && root.isHovered && root.hoverLabel.length > 0 && !root.isDragging
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 4
        width: tipText.implicitWidth + 8
        height: tipText.implicitHeight + 4
        radius: 3
        color: "#dc16120e"
        border.width: 1
        border.color: "#b0845e3c"
        z: 25

        Text {
            id: tipText
            anchors.centerIn: parent
            text: root.hoverLabel
            color: "#fff2df"
            font.family: Theme.font
            font.pixelSize: 8
            font.bold: true
        }
    }

    property real _stepAccum: 0
    property real _actionAccum: 0
    property real _actionNextSec: 0.29
    property real _offscreenMoveAccum: 0

    // Idle Micro-Work Animation Timer (skipped off-screen in all modes and disabled in Eco Mode)
    Timer {
        interval: 1800 + (root.villagerIndex * 350)
        running: root.simRunning && !root.isAway && root.inViewport && !root.ecoActive && !root.isMoving && !root.inDialogue && !root.isSleeping && !root.isActionSpot && !root.isPossessed
        repeat: true
        onTriggered: {
            if (root.currentFrame === root.idleCol) {
                var cols = root._stepCols();
                root.currentFrame = (Math.random() > 0.5) ? cols[0] : cols[1];
                actionResetTimer.restart();
            }
        }
    }

    Timer {
        id: actionResetTimer
        interval: 450
        onTriggered: {
            if (!root.isMoving && !root.isSpeaking) root.currentFrame = root.idleCol;
        }
    }

    // Speaking Gesture Timer (only animate when visible on screen)
    Timer {
        interval: 320
        running: root.simRunning && !root.isAway && root.inViewport && root.isSpeaking
        repeat: true
        onTriggered: {
            if (root.currentFrame === root.idleCol) {
                var cols = root._stepCols();
                root.currentFrame = (Math.random() > 0.4) ? cols[0] : cols[1];
            } else {
                root.currentFrame = root.idleCol;
            }
        }
    }

    onIsSpeakingChanged: {
        if (!isSpeaking && inDialogue) {
            currentFrame = root.idleCol;
        }
    }

    // Path Movement + Step/Action Frame Update (driven by shared world clock; 30 FPS normal, ~11.8 FPS eco)
    // Off-screen: skips purely visual step/action sprite updates in all modes; in Eco Mode, drops off-screen
    // path stepping to ~1 Hz coarse ticks so deliveries/schedules stay in sync at near-zero CPU cost.
    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning || root.isAway) return;

            var vis = root.inViewport;

            // Eco Mode off-screen coarse tick (~1 Hz) for non-critical villagers
            if (root.ecoActive && !vis && !root.isPossessed && !root.isDragging && !root.inSmiteTask) {
                if (root.pathQueue.length === 0) {
                    root._offscreenMoveAccum = 0;
                    return;
                }
                root._offscreenMoveAccum += dt;
                if (root._offscreenMoveAccum < 1.0) return;
                dt = root._offscreenMoveAccum;
                root._offscreenMoveAccum = 0;
            } else if (root._offscreenMoveAccum > 0) {
                root._offscreenMoveAccum = 0;
            }

            if (vis) {
                // Coalesced walk-step frame toggle (~160 ms cadence)
                if (root.isMoving && !root.isSleeping) {
                    root._stepAccum += dt;
                    if (root._stepAccum >= 0.16) {
                        root._stepAccum = 0;
                        var cols = root._stepCols();
                        root.currentFrame = (root.currentFrame === cols[0]) ? cols[1] : cols[0];
                    }
                } else {
                    root._stepAccum = 0;
                }

                // Coalesced organic action-sprite animation (same tempo, jitter & breathers)
                if (root.isActionSpot && root.actionSpriteSource.length > 0 && !root.isMounted) {
                    root._actionAccum += dt;
                    if (root._actionAccum >= root._actionNextSec) {
                        root._actionAccum = 0;
                        root.actionJitterMs = Math.floor(Math.random() * 115);
                        if (root.actionInBreather) {
                            root.actionInBreather = false;
                            root.actionFrame = 0;
                            root.actionSwingCount = 0;
                            root.actionTempoScale = 0.72 + Math.random() * 0.68;
                            root.actionMaxSwings = 2 + Math.floor(Math.random() * 4);
                        } else if (root.actionFrame === 0) {
                            root.actionFrame = 1;
                        } else if (root.actionFrame === 1) {
                            root.actionFrame = 2;
                            root.actionSwingCount++;
                            root.actionFrameAdvanced(2, root.actionSwingCount);
                        } else {
                            if (root.actionSwingCount >= root.actionMaxSwings) {
                                root.actionInBreather = true;
                                root.actionBreatherMs = 1100 + Math.floor(Math.random() * 2900);
                                root.actionFrame = 0;
                            } else {
                                root.actionFrame = 0;
                            }
                        }
                        if (root.actionInBreather) {
                            root._actionNextSec = root.actionBreatherMs / 1000.0;
                        } else {
                            var baseMs = (root.actionFrame === 0) ? 290 : ((root.actionFrame === 1) ? 225 : 370);
                            root._actionNextSec = Math.max(0.12, (Math.round(baseMs * root.actionTempoScale) + root.actionJitterMs) / 1000.0);
                        }
                    }
                }
            }

            if (root.isPossessed || root.isDragging || root.pathQueue.length === 0) return;
            var target = root.pathQueue[0];
            var dx = target.x - root.currentX;
            var dy = target.y - root.currentY;
            var dist = Math.hypot(dx, dy);

            if (dist < 2.5) {
                root.currentX = target.x;
                root.currentY = target.y;
                root.pathQueue.shift();
                if (root.pathQueue.length === 0) {
                    if (vis && !root.isSleeping && !root.inDialogue && !root.waitingForMeetup && !root.inSmiteTask && !root.isPossessed && !root.isDragging && root._arrivalSpreadTries < 2) {
                        if (root.isSpotCrowded(root.currentX, root.currentY, 17.0)) {
                            var spArr = SimEngine.spreadDestination(_villagerRepeater(), root.dataModule, root.villagerData ? root.villagerData.id : "", root.currentX, root.currentY, 19.0);
                            if (Math.hypot(spArr.x - root.currentX, spArr.y - root.currentY) > 3.0) {
                                root._arrivalSpreadTries++;
                                root.pathQueue = [{ x: spArr.x, y: spArr.y }];
                                root.isMoving = true;
                                return;
                            }
                        }
                    }
                    root._arrivalSpreadTries = 0;
                    root.isMoving = false;
                    root.currentFrame = root.idleCol;
                    root.facingDirection = root.targetFacingDir;
                    root.reachedDestination();
                }
                return;
            }

            root.isMoving = true;
            var step = root.moveSpeed * dt;
            if (step > dist) step = dist;
            var moveDx = (dx / dist) * step;
            var moveDy = (dy / dist) * step;
            var nx = root.currentX + moveDx;
            var ny = root.currentY + moveDy;

            // Real-time fire steering: strictly respect walls/objects; re-route or stop & call for help!
            var fireZones = (root.parent && root.parent.activeFireZones) ? root.parent.activeFireZones : [];
            if (fireZones && fireZones.length > 0) {
                for (var fi = 0; fi < fireZones.length; fi++) {
                    var fz = fireZones[fi];
                    if (!fz) continue;
                    var curD = Math.hypot(root.currentX - fz.x, root.currentY - fz.y);
                    var newD = Math.hypot(nx - fz.x, ny - fz.y);
                    // Fire spawned literally on top of villager: step out ONLY along walkable ground
                    if (curD < 18) {
                        var ox = root.currentX - fz.x;
                        var oy = root.currentY - fz.y;
                        var oLen = Math.max(0.5, curD);
                        var px = SimEngine.clamp(root.currentX + (ox / oLen) * step, 16, Config.WORLD_W - 16);
                        var py = SimEngine.clamp(root.currentY + (oy / oLen) * step, 16, Config.WORLD_H - 16);
                        if (SimEngine.segmentIsWalkable(root.dataModule, root.currentX, root.currentY, px, py)) {
                            nx = px;
                            ny = py;
                        } else {
                            root.pathQueue = [];
                            root.isMoving = false;
                            root.currentFrame = root.idleCol;
                            root.isTrappedByFire = true;
                            root.faceTowards(fz.x, fz.y);
                            root.showEmote("alert", 2600);
                            root.trappedByFire(root, fz.x, fz.y);
                            return;
                        }
                        break;
                    }
                    var isOwnTarget = (root.smiteTargetFireId >= 0 && fz.id === root.smiteTargetFireId);
                    var avoidR = isOwnTarget ? 22 : 26;
                    if (newD < avoidR && newD < curD) {
                        var goal = root.pathQueue[root.pathQueue.length - 1];
                        var alt = goal ? SimEngine.computeFireSafePath(root.dataModule, root.currentX, root.currentY, goal.x, goal.y, fireZones, root.smiteTargetFireId) : [];
                        if (alt && alt.length > 0) {
                            root.pathQueue = alt;
                            root.isTrappedByFire = false;
                            return;
                        }
                        // No legal wall-safe path around the fire — stop safely and call for help!
                        root.pathQueue = [];
                        root.isMoving = false;
                        root.currentFrame = root.idleCol;
                        root.isTrappedByFire = true;
                        root.faceTowards(fz.x, fz.y);
                        root.showEmote("alert", 2600);
                        root.trappedByFire(root, fz.x, fz.y);
                        return;
                    }
                }
            }

            moveDx = nx - root.currentX;
            moveDy = ny - root.currentY;
            root.currentX = nx;
            root.currentY = ny;

            if (Math.abs(moveDx) >= Math.abs(moveDy)) {
                root.facingDirection = (moveDx > 0) ? 2 : 1;
            } else {
                root.facingDirection = (moveDy > 0) ? 0 : 3;
            }
        }
    }

    // Unified Click + Drag-and-Drop + Hover MouseArea (ALL 5 villages!)
    MouseArea {
        id: mouseArea
        anchors.fill: parent
        anchors.margins: -3
        hoverEnabled: true
        cursorShape: root.isDragging ? Qt.ClosedHandCursor : Qt.PointingHandCursor
        preventStealing: true
        property bool _pointerDown: false

        onContainsMouseChanged: root.hoveredChanged(root, containsMouse)

        onPressed: function(mouse) {
            if (root.isPossessed) return;
            var pt = mapToItem(root.parent, mouse.x, mouse.y);
            _pointerDown = true;
            root.dragStartX = pt.x;
            root.dragStartY = pt.y;
            root.dragOffsetX = root.currentX - pt.x;
            root.dragOffsetY = root.currentY - pt.y;
            root.dragMoved = false;
            mouse.accepted = true;
        }

        onPositionChanged: function(mouse) {
            if (!mouseArea._pointerDown) return;
            var pt = mapToItem(root.parent, mouse.x, mouse.y);
            if (!root.dragMoved && Math.hypot(pt.x - root.dragStartX, pt.y - root.dragStartY) > 4) {
                root.dragMoved = true;
                root.isDragging = true;
                root.pathQueue = [];
                root.isMoving = false;
            }
            if (root.dragMoved) {
                root.currentX = SimEngine.clamp(pt.x + root.dragOffsetX, 16, Config.WORLD_W - 16);
                root.currentY = SimEngine.clamp(pt.y + root.dragOffsetY, 16, Config.WORLD_H - 16);
            }
        }

        onCanceled: {
            mouseArea._pointerDown = false;
            root.isDragging = false;
            root.dragMoved = false;
        }

        onReleased: function(mouse) {
            mouseArea._pointerDown = false;
            var wasDragged = root.dragMoved;
            root.isDragging = false;
            root.dragMoved = false;
            if (!root.villagerData) return;
            if (wasDragged) {
                if (root.dataModule && typeof root.dataModule.pushOutsideSolidProps === "function") {
                    var safe = root.dataModule.pushOutsideSolidProps(root.currentX, root.currentY);
                    if (safe) {
                        root.currentX = safe.x;
                        root.currentY = safe.y;
                    }
                }
                if (!root.isSleeping && root.isSpotCrowded(root.currentX, root.currentY, 17.0)) {
                    var spDrop = SimEngine.spreadDestination(_villagerRepeater(), root.dataModule, root.villagerData ? root.villagerData.id : "", root.currentX, root.currentY, 19.0);
                    root.currentX = spDrop.x;
                    root.currentY = spDrop.y;
                }
                root.restorePostDialogueState();
                root.showEmote("dizzy", 2400);
                root.villagerDropped(root.villagerData, root.currentX, root.currentY);
            } else {
                root.villagerClicked(root.villagerData, root.currentX, root.currentY);
                root.clicked(root.villagerData, root.currentX, root.currentY);
            }
        }
    }
}
