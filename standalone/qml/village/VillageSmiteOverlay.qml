import QtQuick
import "../Singletons"
import "VillageConfig.js" as Config
import "VillageSimEngine.js" as SimEngine

// Unified Smite, Fire, Alarm-Bell, Spread, Evacuation, Animal-Panic, Bucket-Brigade & Repair system
// shared across all 7 Widgetwick realms.
// Uses ONLY two half-res (768x432, scale: 2.0) Canvas layers — ZERO Repeaters or per-frame QML churn!
Item {
    id: root
    width: Config.WORLD_W
    height: Config.WORLD_H

    property bool simRunning: true
    property string biomeId: "main"
    property var dataModule: null
    property var villagerRepeater: null
    property bool isRaining: false
    property bool showBubbles: true
    property var bubbleItem: null
    property var sceneRoot: null

    // Exposed to BaseVillageScene & BaseVillager (event-driven updates only!)
    property var scorchDecals: []
    property int scorchVersion: 0
    property var activeFireZones: []
    property bool hasActiveFire: false
    property int activeFireCount: 0
    property bool hasDamagedBuildings: false
    property bool hasVisualFx: false
    property bool hasSimWork: false
    property real flashOpacity: 0.0
    property real shakeX: 0.0
    property real shakeY: 0.0
    property real windAngle: 0.4

    // Tuning constants (balanced so villagers reliably catch up & win!)
    readonly property int maxBurningFires: 10
    readonly property int maxGroundScorches: 32
    readonly property real burnoutAgeSec: 105.0

    // Internal JS arrays mutated in place (no Repeater diffing / QML item churn!)
    property var _strikes: []
    property var _fires: []
    property var _groundScorches: []
    property var _splashes: []
    property var _smokePuffs: []
    property var _embers: []
    property var _alarmRings: []
    property var _firefighters: ({})   // vid -> { fireId, phase, timer, wx, wy, tx, ty, slot, retries, nextRetrySec }
    property var _fleeingKids: ({})    // vid -> { fireId, tx, ty, nextRetrySec }
    property var _evacuees: ({})       // vid -> { fireId, tx, ty, retries, nextRetrySec }
    property var _repairers: ({})      // vid -> { fireId, phase, tx, ty, slot, retries, nextRetrySec }
    property var _postFireHold: ({})   // vid -> remainingSeconds
    property var _lastScorchAlphas: ({}) // id -> last pushed alpha (avoids redundant scorchCanvas repaints)

    // Alarm Bell / Gong / Horn / Chime state
    property string _alarmState: ""    // "" | "running" | "rung"
    property string _alarmRunnerId: ""
    property real _alarmRunElapsed: 0
    property real _alarmRetryCooldown: 0

    property real _simClockSec: 0
    property real _lastEmergencyBubbleMs: 0
    property real _lastPanicTickSec: 0
    property real _lastBrigadeCheckSec: 0
    property real _lastTrappedTickSec: 0
    property real _lastTrappedShoutMs: 0
    property int _nextId: 1
    property int _animTick: 0

    function _alarmLandmarkForBiome() {
        var b = root.biomeId;
        if (b === "main") return { x: 800, y: 668, standX: 800, standY: 678, name: "Shrine Bronze Bell", sound: "CLANG! CLANG! CLANG!" };
        if (b === "elven") return { x: 845, y: 505, standX: 845, standY: 518, name: "Starlight Council Chime", sound: "CHIME! CHIME! CHIME!" };
        if (b === "undercanopy") return { x: 768, y: 458, standX: 768, standY: 492, name: "Great Kettle Bell", sound: "CLANG! CLANG! CLANG!" };
        if (b === "duskhollow") return { x: 124, y: 146, standX: 124, standY: 228, name: "Moon-Bell Watchtower", sound: "TOLL! TOLL! TOLL!" };
        if (b === "kragdur") return { x: 352, y: 520, standX: 352, standY: 544, name: "Great Mead Hall Horn", sound: "HOOOORN! HOOOORN!" };
        if (b === "vilewick") return { x: 674, y: 278, standX: 674, standY: 314, name: "Doomsday Gong", sound: "BONG! BONG! BONG!" };
        if (b === "mrglmire") return { x: 678, y: 420, standX: 714, standY: 434, name: "Giant Pearl Shell-Gong", sound: "GONG! GONG! GONG!" };
        return { x: 768, y: 432, standX: 768, standY: 452, name: "Village Alarm Bell", sound: "CLANG! CLANG! CLANG!" };
    }

    function _fallbackWaterSpots() {
        var b = root.biomeId;
        if (b === "main") return [{ x: 230, y: 226 }, { x: 520, y: 660 }, { x: 701, y: 96 }, { x: 1340, y: 706 }];
        if (b === "elven") return [{ x: 626, y: 224 }, { x: 654, y: 418 }, { x: 760, y: 668 }, { x: 1095, y: 214 }];
        if (b === "undercanopy") return [{ x: 516, y: 555 }, { x: 768, y: 465 }, { x: 1070, y: 622 }, { x: 340, y: 356 }];
        if (b === "duskhollow") return [{ x: 664, y: 124 }, { x: 590, y: 372 }, { x: 700, y: 436 }, { x: 700, y: 676 }];
        if (b === "kragdur") return [{ x: 210, y: 240 }, { x: 482, y: 384 }, { x: 760, y: 740 }, { x: 1080, y: 380 }];
        if (b === "vilewick") return [{ x: 260, y: 340 }, { x: 560, y: 480 }, { x: 768, y: 440 }, { x: 1180, y: 520 }];
        if (b === "mrglmire") return [{ x: 420, y: 360 }, { x: 768, y: 520 }, { x: 1060, y: 640 }, { x: 1240, y: 460 }];
        return [{ x: 768, y: 432 }];
    }

    function _buildingKey(bldg) {
        if (!bldg) return "";
        return String(bldg.id || bldg.name || bldg.label || "");
    }

    function _buildingDisplayName(bldg) {
        if (!bldg) return "the building";
        if (bldg.name && String(bldg.name).trim().length > 0) return String(bldg.name).trim();
        if (bldg.label && String(bldg.label).trim().length > 0) return String(bldg.label).trim();
        if (bldg.id) {
            var parts = String(bldg.id).replace(/_/g, " ").split(" ");
            for (var i = 0; i < parts.length; i++) {
                if (parts[i].length > 0) parts[i] = parts[i].charAt(0).toUpperCase() + parts[i].slice(1);
            }
            return parts.join(" ");
        }
        return "the building";
    }

    function _countBurningFires(list) {
        var arr = list || root._fires;
        var cnt = 0;
        for (var i = 0; i < arr.length; i++) {
            if (arr[i] && arr[i].burning) cnt++;
        }
        return cnt;
    }

    function _findNearestBurningFire(px, py, list) {
        var arr = list || root._fires;
        var items = _allVillagerItems();
        var trapped = [];
        for (var ti = 0; ti < items.length; ti++) {
            if (items[ti] && items[ti].isTrappedByFire) trapped.push(items[ti]);
        }
        var best = null;
        var bestScore = 1e9;
        for (var i = 0; i < arr.length; i++) {
            var f = arr[i];
            if (!f || !f.burning) continue;
            var d = Math.hypot(f.x - px, f.y - py);
            var rescueBonus = 0;
            for (var tj = 0; tj < trapped.length; tj++) {
                if (Math.hypot(f.x - trapped[tj].currentX, f.y - trapped[tj].currentY) <= 130) {
                    rescueBonus = 260;
                    break;
                }
            }
            var score = d - rescueBonus;
            if (score < bestScore) { bestScore = score; best = f; }
        }
        return best;
    }

    function _minDistToBurningFire(px, py, list, excludeId) {
        var arr = list || root._fires;
        var bestD = 1e9;
        for (var i = 0; i < arr.length; i++) {
            var f = arr[i];
            if (!f || !f.burning) continue;
            if (excludeId !== undefined && excludeId !== null && f.id === excludeId) continue;
            var d = Math.hypot(f.x - px, f.y - py);
            if (d < bestD) bestD = d;
        }
        return bestD;
    }

    function _syncFlags() {
        var hasFx = (root._strikes.length > 0 || root._fires.length > 0 || root._splashes.length > 0 ||
                     root._smokePuffs.length > 0 || root._embers.length > 0 || root._alarmRings.length > 0 ||
                     root.flashOpacity > 0.01);
        root.hasVisualFx = hasFx;
        var hasTrapped = false;
        var items = _allVillagerItems();
        for (var i = 0; i < items.length; i++) {
            if (items[i] && items[i].isTrappedByFire) { hasTrapped = true; break; }
        }
        root.hasSimWork = (root._fires.length > 0 || root._groundScorches.length > 0 ||
                           root._alarmState === "running" || hasTrapped ||
                           Object.keys(root._postFireHold).length > 0 ||
                           Object.keys(root._firefighters).length > 0 ||
                           Object.keys(root._repairers).length > 0);
    }

    function _syncEmergencyState(fireListOverride) {
        var arr = fireListOverride || root._fires;
        var zones = [];
        var burningCount = 0;
        var damagedCount = 0;
        for (var i = 0; i < arr.length; i++) {
            var f = arr[i];
            if (!f) continue;
            if (f.burning) {
                burningCount++;
                zones.push({ id: f.id, x: f.x, y: f.y, r: f.isStructure ? 32 : 24 });
            }
            if (f.isStructure && f.damaged) damagedCount++;
        }
        root.activeFireZones = zones;
        root.activeFireCount = burningCount;
        root.hasActiveFire = (burningCount > 0);
        root.hasDamagedBuildings = (damagedCount > 0);
        _syncFlags();
    }

    function _syncScorchDecals(force) {
        var decals = [];
        var dirty = !!force;
        var seen = {};
        var prev = root._lastScorchAlphas;
        var nextAlphas = {};
        function pushDecal(id, x, y, w, h, alpha) {
            if (alpha <= 0.02) return;
            decals.push({ id: id, x: x, y: y, w: w, h: h, alpha: alpha });
            seen[id] = true;
            nextAlphas[id] = alpha;
            if (prev[id] === undefined || Math.abs(prev[id] - alpha) >= 0.06) dirty = true;
        }
        for (var i = 0; i < root._fires.length; i++) {
            var f = root._fires[i];
            if (f && f.sootAlpha > 0.02) {
                pushDecal(f.id, f.x, f.y,
                    f.isStructure ? Math.max(46, Math.min(116, f.decalW)) : 34,
                    f.isStructure ? Math.max(26, Math.min(68, f.decalH)) : 20,
                    f.sootAlpha);
            }
        }
        for (var j = 0; j < root._groundScorches.length; j++) {
            var g = root._groundScorches[j];
            if (g && g.sootAlpha > 0.02) {
                pushDecal(g.id, g.x, g.y, g.w || 34, g.h || 20, g.sootAlpha);
            }
        }
        if (!dirty) {
            var pk = Object.keys(prev);
            for (var k = 0; k < pk.length; k++) {
                if (!seen[pk[k]]) { dirty = true; break; }
            }
        }
        if (dirty) {
            root._lastScorchAlphas = nextAlphas;
            root.scorchDecals = decals;
            root.scorchVersion++;
        }
    }

    function _sayEmergency(v, roleSuffix, line, durationMs, force) {
        if (!root.showBubbles || !root.bubbleItem || !v || !v.villagerData) return false;
        var now = Date.now();
        if (!force && (now - root._lastEmergencyBubbleMs) < 3500) return false;
        root._lastEmergencyBubbleMs = now;
        var r = (v.villagerData.role || "Villager") + (roleSuffix ? (" · " + roleSuffix) : "");
        if (typeof root.bubbleItem.showEmergency === "function") {
            root.bubbleItem.showEmergency(v.villagerData.name, r, line, v.currentX, v.currentY, durationMs || 3800);
        } else {
            root.bubbleItem.show(v.villagerData.name, r, line, v.currentX, v.currentY, durationMs || 3800);
        }
        return true;
    }

    function _sayAtPoint(title, role, line, px, py, durationMs) {
        if (!root.showBubbles || !root.bubbleItem) return;
        root._lastEmergencyBubbleMs = Date.now();
        if (typeof root.bubbleItem.showEmergency === "function") {
            root.bubbleItem.showEmergency(title, role, line, px, py, durationMs || 4400);
        } else {
            root.bubbleItem.show(title, role, line, px, py, durationMs || 4400);
        }
    }

    function emitAmbientFireShout() {
        if (!root.hasActiveFire || !root.showBubbles || !root.bubbleItem) return false;
        var now = Date.now();
        if ((now - root._lastEmergencyBubbleMs) < 9500) return false;
        var items = _allVillagerItems();
        var pool = [];
        for (var i = 0; i < items.length; i++) {
            var v = items[i];
            if (!v || v.isSleeping || v.isZapped || v.isAway || v.isUnderMountain) continue;
            var dFire = _minDistToBurningFire(v.currentX, v.currentY, root._fires);
            if (v.smiteRole === "firefighter" || v.smiteRole === "alarm_runner" || v.smiteRole === "evacuating" || v.smiteRole === "fleeing" || dFire <= 260) {
                pool.push(v);
            }
        }
        if (pool.length === 0) return false;
        var speaker = pool[Math.floor(Math.random() * pool.length)];
        var nearest = _findNearestBurningFire(speaker.currentX, speaker.currentY, root._fires);
        if (!nearest) return false;
        var bn = (nearest.buildingName && nearest.buildingName !== "the building") ? nearest.buildingName : "";
        var cnt = root.activeFireCount;
        var lines;
        if (speaker.smiteRole === "alarm_runner") {
            lines = ["Out of the way—ringing the alarm!", "Keep it contained till I reach the bell!"];
        } else if (speaker.smiteRole === "firefighter") {
            lines = cnt > 1
                ? ["Keep hauling water—" + cnt + " fires are still burning!", "Don't let up! Another blaze is spreading!", "Buckets to " + (bn || "the flames") + "! Hurry!"]
                : [(bn ? (bn + " is still burning! ") : "") + "More water, keep it moving!", "Stay back—we're drowning these flames!"];
        } else if (speaker.smiteRole === "fleeing") {
            lines = ["Stay away from the fire!", "Too smoky—keep running!", "Somebody put " + (bn || "it") + " out!"];
        } else {
            lines = cnt > 1
                ? ["Look—it's jumped to " + cnt + " spots now!", "Someone stop it before it takes the whole row!", "Help the bucket brigade!"]
                : [(bn ? (bn + " is on fire! ") : "") + "Grab a bucket if you can!", "Watch the sparks—wind's blowing them sideways!"];
        }
        var roleTag = speaker.smiteRole === "firefighter" ? "Firefighting" : (speaker.smiteRole === "fleeing" ? "Fleeing" : (speaker.smiteRole === "alarm_runner" ? "Fire Alarm" : "Fire Alert"));
        return _sayEmergency(speaker, roleTag, lines[Math.floor(Math.random() * lines.length)], 3600, false);
    }

    function getAllWaterSpots() {
        var spots = [];
        var seen = {};
        function addSpot(px, py) {
            if (typeof px !== "number" || typeof py !== "number") return;
            var key = Math.round(px / 18) + "," + Math.round(py / 18);
            if (seen[key]) return;
            seen[key] = true;
            spots.push({ x: px, y: py });
        }
        if (root.dataModule && root.dataModule.VILLAGERS) {
            var vs = root.dataModule.VILLAGERS;
            for (var i = 0; i < vs.length; i++) {
                if (vs[i] && vs[i].fountain) addSpot(vs[i].fountain.x, vs[i].fountain.y);
            }
        }
        var fb = _fallbackWaterSpots();
        for (var j = 0; j < fb.length; j++) addSpot(fb[j].x, fb[j].y);
        return spots;
    }

    function findClosestWaterSpot(tx, ty) {
        var spots = getAllWaterSpots();
        if (spots.length === 0) return { x: 230, y: 226 };
        var best = spots[0];
        var bestScore = 1e9;
        for (var i = 0; i < spots.length; i++) {
            var d = Math.hypot(spots[i].x - tx, spots[i].y - ty);
            var fireD = _minDistToBurningFire(spots[i].x, spots[i].y, root._fires);
            var score = d + (fireD < 32 ? 220 : 0);
            if (score < bestScore) { bestScore = score; best = spots[i]; }
        }
        return best;
    }

    function _routeToAnyWaterSpot(v, speed) {
        if (!v) return null;
        var spots = getAllWaterSpots().slice();
        spots.sort(function(a, b) {
            var da = Math.hypot(a.x - v.currentX, a.y - v.currentY) + (_minDistToBurningFire(a.x, a.y, root._fires) < 32 ? 220 : 0);
            var db = Math.hypot(b.x - v.currentX, b.y - v.currentY) + (_minDistToBurningFire(b.x, b.y, root._fires) < 32 ? 220 : 0);
            return da - db;
        });
        for (var i = 0; i < spots.length; i++) {
            if (v.navigateTo(spots[i].x, spots[i].y, 0, speed || 66)) return spots[i];
        }
        return null;
    }

    function findHitBuilding(wx, wy) {
        if (!root.dataModule || !root.dataModule.BUILDINGS) return null;
        var list = root.dataModule.BUILDINGS;
        for (var i = 0; i < list.length; i++) {
            var b = list[i];
            if (!b || !b.bounds) continue;
            if (b.open || /plaza/i.test([b.id, b.name, b.label].join(" "))) continue;
            var r = b.bounds;
            if (wx >= r.x1 - 10 && wx <= r.x2 + 10 && wy >= r.y1 - 24 && wy <= r.y2 + 10) return b;
        }
        return null;
    }

    function _snapToWalkable(px, py) {
        var x = SimEngine.clamp(px, 24, Config.WORLD_W - 24);
        var y = SimEngine.clamp(py, 28, Config.WORLD_H - 24);
        var dm = root.dataModule;
        if (!dm) return { x: x, y: y };
        if (typeof dm.pushOutsideSolidProps === "function") {
            var p = dm.pushOutsideSolidProps(x, y);
            if (p && typeof p.x === "number" && typeof p.y === "number") { x = p.x; y = p.y; }
        }
        if (dm.NODES && typeof dm.closestNode === "function") {
            var nid = dm.closestNode(x, y);
            var node = dm.NODES[nid];
            if (node && typeof node.x === "number" && typeof node.y === "number") return { x: node.x, y: node.y };
        }
        return { x: x, y: y };
    }

    function _getSafeFleeSpot(kv, fireList) {
        var arr = fireList || root._fires;
        if (kv.villagerData && kv.villagerData.home &&
            _minDistToBurningFire(kv.villagerData.home.x, kv.villagerData.home.y, arr) >= 220) {
            return { x: kv.villagerData.home.x, y: kv.villagerData.home.y };
        }
        var dm = root.dataModule;
        if (dm && dm.NODES) {
            var keys = Object.keys(dm.NODES);
            var best = null;
            var bestScore = -1e9;
            for (var i = 0; i < keys.length; i++) {
                var n = dm.NODES[keys[i]];
                if (!n || typeof n.x !== "number" || typeof n.y !== "number") continue;
                var dFire = _minDistToBurningFire(n.x, n.y, arr);
                var dKid = Math.hypot(n.x - kv.currentX, n.y - kv.currentY);
                if (dFire < 220 || dFire > 520) continue;
                var score = dFire * 0.7 - dKid * 0.45;
                if (score > bestScore) { bestScore = score; best = n; }
            }
            if (best) return { x: best.x, y: best.y };
        }
        var nearest = _findNearestBurningFire(kv.currentX, kv.currentY, arr);
        var fx = nearest ? nearest.x : (Config.WORLD_W * 0.5);
        var fy = nearest ? nearest.y : (Config.WORLD_H * 0.5);
        var dx = kv.currentX - fx;
        var dy = kv.currentY - fy;
        var len = Math.max(1, Math.hypot(dx, dy));
        return _snapToWalkable(fx + (dx / len) * 260, fy + (dy / len) * 220);
    }

    function _getEvacuateSpot(ev, fireObj, fireList) {
        var arr = fireList || root._fires;
        var dx = ev.currentX - fireObj.x;
        var dy = ev.currentY - fireObj.y;
        if (Math.hypot(dx, dy) < 4) {
            var ang = Math.random() * Math.PI * 2;
            dx = Math.cos(ang);
            dy = Math.sin(ang);
        }
        var baseAng = Math.atan2(dy, dx);
        var radii = [108, 128, 148];
        for (var ri = 0; ri < radii.length; ri++) {
            for (var ai = 0; ai < 8; ai++) {
                var a = baseAng + (ai % 2 === 0 ? 1 : -1) * Math.ceil(ai / 2) * (Math.PI / 5);
                var cx = SimEngine.clamp(fireObj.x + Math.cos(a) * radii[ri], 28, Config.WORLD_W - 28);
                var cy = SimEngine.clamp(fireObj.y + Math.sin(a) * radii[ri], 32, Config.WORLD_H - 28);
                if (SimEngine.isWalkablePoint(root.dataModule, cx, cy) && !_isWater(cx, cy) &&
                    _minDistToBurningFire(cx, cy, arr) >= 92) {
                    return { x: cx, y: cy };
                }
            }
        }
        return _snapToWalkable(fireObj.x + Math.cos(baseAng) * 125, fireObj.y + Math.sin(baseAng) * 125);
    }

    function _tryRescueEscape(v, fireList) {
        if (!v) return false;
        var arr = fireList || root._fires;
        var cands = [];
        if (v.villagerData && v.villagerData.home && _minDistToBurningFire(v.villagerData.home.x, v.villagerData.home.y, arr) >= 160) {
            cands.push({ x: v.villagerData.home.x, y: v.villagerData.home.y, d: 0 });
        }
        if (root.dataModule && root.dataModule.NODES) {
            var keys = Object.keys(root.dataModule.NODES);
            for (var i = 0; i < keys.length; i++) {
                var n = root.dataModule.NODES[keys[i]];
                if (!n || typeof n.x !== "number" || typeof n.y !== "number") continue;
                if (_minDistToBurningFire(n.x, n.y, arr) >= 140) {
                    cands.push({ x: n.x, y: n.y, d: Math.hypot(n.x - v.currentX, n.y - v.currentY) });
                }
            }
            cands.sort(function(a, b) { return a.d - b.d; });
        }
        var nearestF = _findNearestBurningFire(v.currentX, v.currentY, arr);
        if (nearestF) cands.push(_getEvacuateSpot(v, nearestF, arr));
        var tries = Math.min(6, cands.length);
        for (var k = 0; k < tries; k++) {
            if (v.navigateTo(cands[k].x, cands[k].y, 0, v.villagerData && v.villagerData.isChild ? 68 : 56)) {
                return true;
            }
        }
        return false;
    }

    function _isWater(wx, wy) {
        var dm = root.dataModule;
        if (dm) {
            if (typeof dm.isWater === "function" && dm.isWater(wx, wy)) return true;
            if (typeof dm.isWaterPoint === "function" && dm.isWaterPoint(wx, wy)) return true;
            if (dm.VILLAGERS) {
                for (var i = 0; i < dm.VILLAGERS.length; i++) {
                    var fn = dm.VILLAGERS[i] && dm.VILLAGERS[i].fountain;
                    if (fn && typeof fn.x === "number" && typeof fn.y === "number" && Math.hypot(fn.x - wx, fn.y - wy) <= 20) return true;
                }
            }
        }
        return false;
    }

    function _classifySurface(wx, wy, bldg) {
        if (bldg) return "wood";
        if (root.dataModule && root.dataModule.VILLAGERS) {
            var vs = root.dataModule.VILLAGERS;
            for (var i = 0; i < vs.length; i++) {
                var vd = vs[i];
                if (!vd) continue;
                var role = String(vd.role || "").toLowerCase();
                var isFarmRole = (role.indexOf("farm") >= 0 || role.indexOf("mill") >= 0 ||
                    role.indexOf("wheat") >= 0 || role.indexOf("harvest") >= 0 || role.indexOf("orchard") >= 0);
                if (!isFarmRole || !vd.workSpots) continue;
                for (var j = 0; j < vd.workSpots.length; j++) {
                    var ws = vd.workSpots[j];
                    if (ws && Math.hypot(ws.x - wx, ws.y - wy) <= 95) return "wheat";
                }
            }
        }
        return "grass";
    }

    function _collectAnimals(container, out, depth) {
        if (!container || depth > 4) return;
        var kids = container.children;
        if (!kids) return;
        for (var i = 0; i < kids.length; i++) {
            var it = kids[i];
            if (!it || it === root || it.villagerData !== undefined) continue;
            if (it.sourceComponent !== undefined || (it.item !== undefined && it.item !== null)) {
                if (it.item) _collectAnimals(it.item, out, depth + 1);
                continue;
            }
            var hasFlee = (typeof it.fleeFrom === "function");
            var hasCoords = (typeof it.currentX === "number" && typeof it.currentY === "number");
            var hasTarget = (typeof it.targetX === "number" && typeof it.targetY === "number");
            if (hasFlee && hasCoords) { out.push(it); continue; }
            if (hasCoords && hasTarget && it.activeFireZones === undefined && it.lightSources === undefined) { out.push(it); continue; }
            if (it.children && it.children.length > 0 && it.lightSources === undefined && it.activeFireZones === undefined) {
                _collectAnimals(it, out, depth + 1);
            }
        }
    }

    function _scareAnimalsFromFireList(fireList, radius) {
        if (!root.parent) return;
        var rad = radius || 190;
        var animals = [];
        _collectAnimals(root.parent, animals, 0);
        for (var i = 0; i < animals.length; i++) {
            var it = animals[i];
            var nearest = null;
            var bestD = rad;
            for (var fi = 0; fi < fireList.length; fi++) {
                var f = fireList[fi];
                if (!f || !f.burning) continue;
                var d = Math.hypot(it.currentX - f.x, it.currentY - f.y);
                if (d <= bestD) { bestD = d; nearest = f; }
            }
            if (!nearest) continue;
            if (typeof it.fleeFrom === "function") {
                it.fleeFrom(nearest.x, nearest.y);
            } else {
                var dx = it.currentX - nearest.x;
                var dy = it.currentY - nearest.y;
                var len = Math.max(1, Math.hypot(dx, dy));
                var tx = SimEngine.clamp(it.currentX + (dx / len) * 110, 32, Config.WORLD_W - 32);
                var ty = SimEngine.clamp(it.currentY + (dy / len) * 110, 36, Config.WORLD_H - 32);
                if (typeof it.minX === "number" && typeof it.maxX === "number") tx = SimEngine.clamp(tx, it.minX, it.maxX);
                if (typeof it.minY === "number" && typeof it.maxY === "number") ty = SimEngine.clamp(ty, it.minY, it.maxY);
                it.targetX = tx;
                it.targetY = ty;
                if (typeof it.isMoving === "boolean") it.isMoving = true;
            }
        }
    }

    function _scareNearbyAnimals(fx, fy, radius) {
        _scareAnimalsFromFireList([{ burning: true, x: fx, y: fy }], radius || 260);
    }

    function _releaseVillagerSmiteState(v) {
        if (!v) return;
        v.bucketState = "";
        v.isRepairing = false;
        v.smiteRole = "";
        v.smiteTargetFireId = -1;
        v.isTrappedByFire = false;
        v.busyWithEvent = false;
        v.taskOverrideUntilMs = 0;
    }

    function _releaseAfterAllClear(vid, v) {
        if (!vid || !v) return;
        v.bucketState = "";
        v.isRepairing = false;
        v.smiteRole = "";
        v.smiteTargetFireId = -1;
        v.isTrappedByFire = false;
        v.busyWithEvent = false;
        v.taskOverrideUntilMs = Date.now() + 4500;
        root._postFireHold[vid] = 4.0;
    }

    // ── Alarm Bell / Gong / Horn / Chime Witness & Mobilization ──
    function _dispatchAlarmRunner(fireObj, fireList) {
        var bell = _alarmLandmarkForBiome();
        var items = _allVillagerItems();
        var awake = [];
        var sleeping = [];
        for (var i = 0; i < items.length; i++) {
            var v = items[i];
            var vid = v.villagerData.id;
            if (v.villagerData.isChild || vid === "vagrant") continue;
            if (v.isZapped || v.isPossessed || v.isDragging || v.inBoat || v.isSwimming || v.isUnderMountain) continue;
            var d = Math.hypot(v.currentX - fireObj.x, v.currentY - fireObj.y);
            if (v.isSleeping && !v.inSmiteTask) sleeping.push({ v: v, vid: vid, d: d });
            else awake.push({ v: v, vid: vid, d: d });
        }
        awake.sort(function(a, b) { return a.d - b.d; });
        sleeping.sort(function(a, b) { return a.d - b.d; });
        var pool = awake.concat(sleeping);

        for (var k = 0; k < pool.length; k++) {
            var cand = pool[k];
            var cv = cand.v;
            if (root._firefighters[cand.vid] || root._repairers[cand.vid]) continue;
            var prevRole = cv.smiteRole;
            var prevTarget = cv.smiteTargetFireId;
            cv.smiteRole = "alarm_runner";
            cv.smiteTargetFireId = -1;
            if (cv.navigateTo(bell.standX, bell.standY, 3, 68)) {
                cv.carriedItemIndex = -1;
                cv.isWorking = false;
                cv.isRepairing = false;
                cv.bucketState = "";
                cv.busyWithEvent = true;
                cv.taskOverrideUntilMs = Date.now() + 30000;
                cv.showEmote("alert", 3000);
                root._alarmState = "running";
                root._alarmRunnerId = cand.vid;
                root._alarmRunElapsed = 0;
                root._alarmRetryCooldown = 0;
                if (root._evacuees[cand.vid]) delete root._evacuees[cand.vid];
                var bn = (fireObj.buildingName && fireObj.buildingName !== "the building") ? fireObj.buildingName : "";
                var line = bn
                    ? ("Fire at " + bn + "! I'm running to ring the " + bell.name + "!")
                    : ("Fire! I'm running to ring the " + bell.name + "!");
                _sayEmergency(cv, "Fire Alarm", line, 3600, true);
                return true;
            }
            cv.smiteRole = prevRole;
            cv.smiteTargetFireId = prevTarget;
        }
        // No unobstructed witness could reach the bell — shout alarm immediately!
        _soundFireAlarm(null, fireList);
        return false;
    }

    function _soundFireAlarm(runnerV, fireList) {
        var arr = fireList || root._fires;
        var bell = _alarmLandmarkForBiome();
        root._alarmState = "rung";
        root._alarmRunnerId = "";
        root._alarmRunElapsed = 0;

        // Spawn 3 staggered expanding golden-amber alarm sound-wave rings!
        for (var r = 0; r < 3; r++) {
            root._alarmRings.push({ x: bell.x, y: bell.y, radius: 4 - r * 14, maxR: 130, life: 1.0 });
        }
        _sayAtPoint(bell.name, "Fire Alarm", bell.sound + " FIRE ALARM! Everyone wake up and grab buckets!", bell.x, bell.y, 4400);

        if (runnerV) {
            _releaseVillagerSmiteState(runnerV);
            runnerV.showEmote("alert", 2400);
        }

        // Wake the village & mobilize the full brigade across ALL burning fires!
        for (var i = 0; i < arr.length; i++) {
            if (arr[i] && arr[i].burning) {
                _assignFirefighters(arr[i], true, false, arr, false);
            }
        }
        _syncFlags();
    }

    function _onFireExtinguished(fireObj, speakerV, fireList) {
        var arr = fireList || root._fires;
        // FIRST update activeFireZones immediately so the extinguished space is walkable again!
        _syncEmergencyState(arr);
        var remaining = root.activeFireCount;
        _spawnSmoke(fireObj.x, fireObj.y - 8, 6, true);

        // Immediately unblock trapped villagers near the extinguished fire (or ALL when remaining === 0)!
        var allV = _allVillagerItems();
        for (var ti = 0; ti < allV.length; ti++) {
            var tv = allV[ti];
            if (!tv || !tv.isTrappedByFire) continue;
            if (remaining === 0) {
                tv.isTrappedByFire = false;
            } else if (Math.hypot(tv.currentX - fireObj.x, tv.currentY - fireObj.y) <= 180) {
                tv.isTrappedByFire = false;
            }
        }

        if (remaining > 0) {
            var pivotSpeaker = speakerV;
            if (!pivotSpeaker) {
                for (var i = 0; i < allV.length; i++) {
                    if (allV[i].smiteRole === "firefighter" && !allV[i].isZapped) { pivotSpeaker = allV[i]; break; }
                }
            }
            if (pivotSpeaker) {
                var pivotLines = [
                    "One down—" + remaining + " more still burning! Move!",
                    "Keep hauling buckets, there's another blaze!",
                    "Don't stop yet—the fire spread!"
                ];
                _sayEmergency(pivotSpeaker, "Firefighting", pivotLines[Math.floor(Math.random() * pivotLines.length)], 3200, false);
            }
        } else {
            // TRUE village all-clear! Reset alarm state & release everyone cleanly.
            root._alarmState = "";
            root._alarmRunnerId = "";
            root._alarmRunElapsed = 0;

            var clearSpeaker = speakerV;
            if (!clearSpeaker) {
                var nearD = 1e9;
                for (var j = 0; j < allV.length; j++) {
                    var cand = allV[j];
                    if (cand.isSleeping || cand.isZapped || cand.isUnderMountain) continue;
                    var dc = Math.hypot(cand.currentX - fireObj.x, cand.currentY - fireObj.y);
                    if (dc < nearD) { nearD = dc; clearSpeaker = cand; }
                }
            }
            if (clearSpeaker) {
                var clearLines = [
                    "Phew—every last flame is out! Well done, everyone!",
                    "The whole blaze is finally doused. Check for damaged roofs!",
                    "That was a close call... glad the village held!"
                ];
                _sayEmergency(clearSpeaker, "All Clear", clearLines[Math.floor(Math.random() * clearLines.length)], 4200, true);
            }

            var fkKeys = Object.keys(root._fleeingKids);
            for (var ki = 0; ki < fkKeys.length; ki++) {
                var kv = _getVillager(fkKeys[ki]);
                if (kv) _releaseVillagerSmiteState(kv);
            }
            root._fleeingKids = ({});

            var evKeys = Object.keys(root._evacuees);
            for (var ei = 0; ei < evKeys.length; ei++) {
                var ev = _getVillager(evKeys[ei]);
                if (ev) _releaseVillagerSmiteState(ev);
            }
            root._evacuees = ({});

            // Immediately dispatch craftsmen to ALL damaged buildings
            for (var bi = 0; bi < arr.length; bi++) {
                if (arr[bi] && arr[bi].isStructure && arr[bi].damaged && !arr[bi].burning) {
                    _assignRepairersForBuilding(arr[bi], arr);
                }
            }
        }

        // Convert extinguished non-structure fire into passive groundScorches (decoupled from fire cap!)
        if (!fireObj.isStructure) {
            root._groundScorches.push({
                id: fireObj.id,
                x: fireObj.x,
                y: fireObj.y,
                w: fireObj.decalW || 34,
                h: fireObj.decalH || 20,
                sootAlpha: Math.min(0.82, fireObj.sootAlpha || 0.72),
                regrowTimer: 0,
                regrowDelay: fireObj.regrowDelay || 150.0
            });
            if (root._groundScorches.length > root.maxGroundScorches) {
                root._groundScorches.splice(0, root._groundScorches.length - root.maxGroundScorches);
            }
            var idx = arr.indexOf(fireObj);
            if (idx >= 0) arr.splice(idx, 1);
        }
    }

    function _getVillager(vid) {
        if (!vid || !root.sceneRoot || typeof root.sceneRoot.getVillagerItem !== "function") return null;
        return root.sceneRoot.getVillagerItem(vid);
    }

    function _getApproachPoint(fireObj, slot, fireList) {
        var arr = fireList || root._fires;
        var candidates = [];
        var s = slot || 0;
        if (fireObj.isStructure && fireObj.bounds) {
            var b = fireObj.bounds;
            var cx = (fireObj.doorX !== undefined) ? fireObj.doorX : ((b.x1 + b.x2) * 0.5);
            if (fireObj.doorstep && typeof fireObj.doorstep.x === "number") {
                candidates.push({ x: fireObj.doorstep.x, y: fireObj.doorstep.y + 10 });
                candidates.push({ x: fireObj.doorstep.x - 24, y: fireObj.doorstep.y + 10 });
                candidates.push({ x: fireObj.doorstep.x + 24, y: fireObj.doorstep.y + 10 });
            }
            candidates.push({ x: cx, y: b.y2 + 22 });
            candidates.push({ x: b.x1 - 18, y: (b.y1 + b.y2) * 0.5 });
            candidates.push({ x: b.x2 + 18, y: (b.y1 + b.y2) * 0.5 });
            candidates.push({ x: b.x1 - 14, y: b.y2 + 18 });
            candidates.push({ x: b.x2 + 14, y: b.y2 + 18 });
            candidates.push({ x: cx, y: b.y1 - 18 });
        } else {
            var baseAng = s * 1.18 + 0.35;
            var radii = [40, 48, 36];
            for (var ri = 0; ri < radii.length; ri++) {
                for (var ai = 0; ai < 8; ai++) {
                    var ang = baseAng + (ai * Math.PI) / 4;
                    candidates.push({
                        x: SimEngine.clamp(fireObj.x + Math.cos(ang) * radii[ri], 28, Config.WORLD_W - 28),
                        y: SimEngine.clamp(fireObj.y + Math.sin(ang) * radii[ri], 32, Config.WORLD_H - 28)
                    });
                }
            }
        }
        for (var i = 0; i < candidates.length; i++) {
            var c = candidates[(i + s) % candidates.length];
            var px = SimEngine.clamp(c.x, 26, Config.WORLD_W - 26);
            var py = SimEngine.clamp(c.y, 28, Config.WORLD_H - 26);
            if (!SimEngine.isWalkablePoint(root.dataModule, px, py) || _isWater(px, py)) continue;
            if (_minDistToBurningFire(px, py, arr) >= 32) return { x: px, y: py };
        }
        for (var j = 0; j < candidates.length; j++) {
            var c2 = candidates[(j + s) % candidates.length];
            var px2 = SimEngine.clamp(c2.x, 26, Config.WORLD_W - 26);
            var py2 = SimEngine.clamp(c2.y, 28, Config.WORLD_H - 26);
            if (Math.hypot(px2 - fireObj.x, py2 - fireObj.y) >= 28 && SimEngine.isWalkablePoint(root.dataModule, px2, py2)) {
                return { x: px2, y: py2 };
            }
        }
        var fbAng = s * 1.18 + 0.35;
        return _snapToWalkable(fireObj.x + Math.cos(fbAng) * 44, fireObj.y + Math.sin(fbAng) * 44);
    }

    function _getRepairPoint(fireObj, slot) {
        var s = slot || 0;
        var offset = (s === 0) ? 0 : (s % 2 === 1 ? -18 : 18);
        if (fireObj.doorstep && typeof fireObj.doorstep.x === "number") {
            var rx = SimEngine.clamp(fireObj.doorstep.x + offset, 26, Config.WORLD_W - 26);
            var ry = SimEngine.clamp(fireObj.doorstep.y + 4, 28, Config.WORLD_H - 26);
            if (SimEngine.isWalkablePoint(root.dataModule, rx, ry)) return { x: rx, y: ry };
            return { x: fireObj.doorstep.x, y: fireObj.doorstep.y };
        }
        if (fireObj.bounds) {
            var b = fireObj.bounds;
            var bx = ((fireObj.doorX !== undefined) ? fireObj.doorX : ((b.x1 + b.x2) * 0.5)) + offset;
            var by = b.y2 + 16;
            if (SimEngine.isWalkablePoint(root.dataModule, bx, by)) return { x: bx, y: by };
            return _snapToWalkable(bx, by);
        }
        return _getApproachPoint(fireObj, slot, root._fires);
    }

    function _allVillagerItems() {
        var out = [];
        if (!root.villagerRepeater) return out;
        var n = root.villagerRepeater.count || 0;
        for (var i = 0; i < n; i++) {
            var it = root.villagerRepeater.itemAt(i);
            if (it && it.villagerData && !it.isAway) out.push(it);
        }
        return out;
    }

    function _spawnSmoke(px, py, count, isSteam) {
        var n = count || 1;
        var wCos = Math.cos(root.windAngle);
        for (var i = 0; i < n; i++) {
            root._smokePuffs.push({
                x: px + (Math.random() - 0.5) * 18,
                y: py - 4 - Math.random() * 8,
                vy: (isSteam ? 18 : 13) + Math.random() * 14,
                vx: wCos * (isSteam ? 6 : 14) + (Math.random() - 0.5) * 6,
                life: 1.0,
                size: 5 + Math.floor(Math.random() * 5),
                steam: !!isSteam
            });
        }
        if (root._smokePuffs.length > 36) root._smokePuffs.splice(0, root._smokePuffs.length - 36);
    }

    function _spawnEmbers(px, py, count) {
        var n = count || 2;
        var wCos = Math.cos(root.windAngle);
        var wSin = Math.sin(root.windAngle);
        for (var i = 0; i < n; i++) {
            root._embers.push({
                x: px + (Math.random() - 0.5) * 14,
                y: py - 8 - Math.random() * 6,
                vx: wCos * (20 + Math.random() * 18) + (Math.random() - 0.5) * 10,
                vy: -22 - Math.random() * 20 + wSin * 6,
                life: 1.0,
                hot: Math.random() < 0.45
            });
        }
        if (root._embers.length > 28) root._embers.splice(0, root._embers.length - 28);
    }

    function _spawnSplash(px, py) {
        root._splashes.push({ x: px, y: py, life: 1.0 });
        if (root._splashes.length > 16) root._splashes.shift();
    }

    function _evacuateNearFire(fireObj, fireList) {
        var arr = fireList || root._fires;
        var items = _allVillagerItems();
        for (var i = 0; i < items.length; i++) {
            var v = items[i];
            var vid = v.villagerData.id;
            if (v.isZapped || v.isPossessed || v.isDragging || v.inBoat || v.isSwimming || v.isUnderMountain) continue;
            if (v.smiteRole === "alarm_runner") continue;

            var d = Math.hypot(v.currentX - fireObj.x, v.currentY - fireObj.y);
            var insideBuilding = false;
            if (fireObj.isStructure && fireObj.bounds) {
                var b = fireObj.bounds;
                insideBuilding = (v.currentX >= b.x1 - 4 && v.currentX <= b.x2 + 4 && v.currentY >= b.y1 - 4 && v.currentY <= b.y2 + 4);
            }
            if (!insideBuilding && d > 85) continue;

            if (d < 22 && !v.isSleeping && typeof v.triggerSinge === "function") {
                v.triggerSinge(fireObj.x, fireObj.y);
            }

            if (v.villagerData.isChild) {
                if (!root._fleeingKids[vid]) {
                    var safeK = _getSafeFleeSpot(v, arr);
                    v.carriedItemIndex = -1;
                    v.isRepairing = false;
                    v.bucketState = "";
                    v.busyWithEvent = true;
                    v.smiteRole = "fleeing";
                    v.smiteTargetFireId = -1;
                    v.taskOverrideUntilMs = Date.now() + 90000;
                    v.showEmote("alert", 3000);
                    v.navigateTo(safeK.x, safeK.y, 0, 68);
                    root._fleeingKids[vid] = { fireId: fireObj.id, tx: safeK.x, ty: safeK.y, nextRetrySec: root._simClockSec + 2.5 };
                }
            } else if (!root._firefighters[vid] && !root._repairers[vid] && !root._evacuees[vid]) {
                var safeE = _getEvacuateSpot(v, fireObj, arr);
                v.carriedItemIndex = -1;
                v.isRepairing = false;
                v.bucketState = "";
                v.busyWithEvent = true;
                v.smiteRole = "evacuating";
                v.smiteTargetFireId = -1;
                v.taskOverrideUntilMs = Date.now() + 90000;
                v.showEmote(insideBuilding ? "alert" : "drop", 2600);
                v.navigateTo(safeE.x, safeE.y, 0, 56);
                root._evacuees[vid] = { fireId: fireObj.id, tx: safeE.x, ty: safeE.y, retries: 0, nextRetrySec: root._simClockSec + 2.5 };
            }
        }
    }

    function _interruptCasualActivity() {
        if (root.sceneRoot && root.sceneRoot.dialogueDirector) {
            if (typeof root.sceneRoot.dialogueDirector.cancelMeetup === "function") root.sceneRoot.dialogueDirector.cancelMeetup();
            if (typeof root.sceneRoot.dialogueDirector.endDialogue === "function") root.sceneRoot.dialogueDirector.endDialogue();
        }
    }

    function _assignFirefighters(fireObj, allowWake, announceAlarm, fireList, limitedWitnesses) {
        var arr = fireList || root._fires;
        var items = _allVillagerItems();
        var adults = [];
        var sleepingAdults = [];
        var kids = [];
        for (var i = 0; i < items.length; i++) {
            var v = items[i];
            var vid = v.villagerData.id;
            if (v.isZapped || v.isPossessed || v.isDragging || v.inBoat || v.isSwimming || v.isUnderMountain) continue;
            if (vid === "vagrant" || v.smiteRole === "alarm_runner") continue;
            var d = Math.hypot(v.currentX - fireObj.x, v.currentY - fireObj.y);
            if (v.villagerData.isChild) {
                if (d <= 440 && !root._fleeingKids[vid]) kids.push({ v: v, vid: vid, d: d });
            } else {
                if (root._firefighters[vid]) continue;
                if (v.isSleeping && !v.inSmiteTask) {
                    if (allowWake && d <= 480) sleepingAdults.push({ v: v, vid: vid, d: d });
                } else {
                    if (!limitedWitnesses || d <= 165) adults.push({ v: v, vid: vid, d: d });
                }
            }
        }

        if (kids.length > 0) {
            for (var ki = 0; ki < kids.length; ki++) {
                var kc = kids[ki];
                var kv = kc.v;
                var safe = _getSafeFleeSpot(kv, arr);
                kv.carriedItemIndex = -1;
                kv.bucketState = "";
                kv.isRepairing = false;
                kv.busyWithEvent = true;
                kv.smiteRole = "fleeing";
                kv.smiteTargetFireId = -1;
                kv.taskOverrideUntilMs = Date.now() + 90000;
                kv.showEmote("alert", 3000);
                kv.navigateTo(safe.x, safe.y, 0, 68);
                root._fleeingKids[kc.vid] = { fireId: fireObj.id, tx: safe.x, ty: safe.y, nextRetrySec: root._simClockSec + 2.5 };
            }
        }

        var totalBurning = Math.max(1, _countBurningFires(arr));
        var maxTotal = limitedWitnesses ? 2 : Math.min(8, Math.max(4, totalBurning * 2 + 2));
        var currentTotalFF = Object.keys(root._firefighters).length;
        var currentForFire = 0;
        var ffKeys = Object.keys(root._firefighters);
        for (var fi = 0; fi < ffKeys.length; fi++) {
            if (root._firefighters[ffKeys[fi]].fireId === fireObj.id) currentForFire++;
        }
        var perFireCap = limitedWitnesses ? 2 : 4;
        var need = Math.min(Math.max(0, perFireCap - currentForFire), Math.max(0, maxTotal - currentTotalFF));
        if (need <= 0) return;

        adults.sort(function(a, b) { return a.d - b.d; });
        sleepingAdults.sort(function(a, b) { return a.d - b.d; });
        var pool = limitedWitnesses ? adults : adults.concat(sleepingAdults);

        var assigned = 0;
        var firstAssigned = null;
        for (var k = 0; k < pool.length && assigned < need; k++) {
            if (currentTotalFF + assigned >= 2 && pool[k].d > 720) break;
            var c = pool[k];
            var cv = c.v;
            if (root._repairers[c.vid]) delete root._repairers[c.vid];
            if (root._evacuees[c.vid]) delete root._evacuees[c.vid];
            var app = _getApproachPoint(fireObj, currentForFire + assigned, arr);
            cv.carriedItemIndex = -1;
            cv.isWorking = false;
            cv.isRepairing = false;
            cv.busyWithEvent = true;
            cv.bucketState = "empty";
            cv.smiteRole = "firefighter";
            cv.smiteTargetFireId = fireObj.id;
            cv.taskOverrideUntilMs = Date.now() + 120000;
            cv.showEmote("alert", 2600);
            var ws = _routeToAnyWaterSpot(cv, 66) || findClosestWaterSpot(cv.currentX, cv.currentY);
            root._firefighters[c.vid] = {
                fireId: fireObj.id,
                phase: "to_water",
                timer: 0,
                wx: ws.x, wy: ws.y,
                tx: app.x, ty: app.y,
                slot: currentForFire + assigned,
                retries: 0,
                nextRetrySec: root._simClockSec + 2.5
            };
            if (!firstAssigned) firstAssigned = cv;
            assigned++;
        }

        if (announceAlarm && firstAssigned) {
            var bn = (fireObj.buildingName && fireObj.buildingName !== "the building") ? fireObj.buildingName : "";
            var alarmLines = bn
                ? ["Fire at " + bn + "! Grab buckets!", "Quick, " + bn + " is burning! Get water!"]
                : ["Fire! Quick, grab buckets!", "Get water—we've got a fire!"];
            _sayEmergency(firstAssigned, "Fire Alarm", alarmLines[Math.floor(Math.random() * alarmLines.length)], 3600, true);
        }
    }

    function _craftsmanRolesForBiome() {
        var b = root.biomeId;
        if (b === "main") return ["blacksmith", "carpenter", "felyne carpenter assistant", "craftsman", "woodcarver", "woodland tinker", "clockmaker", "lumberjack", "potter"];
        if (b === "elven") return ["master jewelsmith", "star-lantern keeper", "silvan weaver"];
        if (b === "undercanopy") return ["goblin salvage forger", "goblin scrap-tinkerer", "lynx hearth-smith", "mycelin root-tinker"];
        if (b === "duskhollow") return ["master carpenter", "master night-smith", "bellows & quench-keeper", "cooper & cider brewer", "gorge woodcutter", "dock ferryman & net-wright"];
        if (b === "kragdur") return ["master blacksmith & clan elder", "toolsmith & minecart wright", "high stonecutter & rune-mason", "stone-arch engraver", "ore-cart track foreman", "goblin cart-track tinker", "goblin cave-shoring helper", "waterwheel stamp-mill engineer", "bellows & ingot-pourer"];
        if (b === "vilewick") return ["dungeon blacksmith", "trap engineer", "spring calibrator"];
        if (b === "mrglmire") return ["master plankwright", "master outrigger canoewright", "kelp-rope bridge lasher", "coral-spear armorer", "shipwreck salvage quartermaster", "plankwright timber yard"];
        return ["blacksmith", "carpenter", "craftsman"];
    }

    function _isCraftsman(v) {
        if (!v || !v.villagerData || v.villagerData.isChild || v.villagerData.id === "vagrant") return false;
        if (v.isAway || v.isZapped || v.isPossessed || v.isDragging || v.inBoat || v.isSwimming || v.isUnderMountain) return false;
        var role = String(v.villagerData.role || "").toLowerCase().trim();
        if (_craftsmanRolesForBiome().indexOf(role) >= 0) return true;
        return /(smith|carpenter|wright|tinker|mason|stonecutter|engineer|forger|carver|craftsman|cooper|potter|lumberjack|lasher|shoring|calibrator|armorer|clockmaker|builder|foreman|woodcutter|weaver)/i.test(role);
    }

    function _countRepairersForFire(fid) {
        var cnt = 0;
        var keys = Object.keys(root._repairers);
        for (var i = 0; i < keys.length; i++) {
            if (root._repairers[keys[i]].fireId === fid) cnt++;
        }
        return cnt;
    }

    function _findNearestCraftsman(fireObj) {
        var items = _allVillagerItems();
        var bestAwake = null, bestAwakeD = 1e9;
        var bestSleep = null, bestSleepD = 1e9;
        for (var i = 0; i < items.length; i++) {
            var v = items[i];
            var vid = v.villagerData.id;
            if (!_isCraftsman(v)) continue;
            if (root._firefighters[vid] || root._repairers[vid] || v.smiteRole === "alarm_runner") continue;
            var d = Math.hypot(v.currentX - fireObj.x, v.currentY - fireObj.y);
            if (v.isSleeping && !v.inSmiteTask) {
                if (d < bestSleepD) { bestSleepD = d; bestSleep = v; }
            } else {
                if (d < bestAwakeD) { bestAwakeD = d; bestAwake = v; }
            }
        }
        return bestAwake || bestSleep;
    }

    function _assignRepairersForBuilding(fireObj, fireList) {
        if (!fireObj || !fireObj.isStructure || !fireObj.damaged || fireObj.burning) return;
        var arr = fireList || root._fires;
        if (_minDistToBurningFire(fireObj.x, fireObj.y, arr) < 180) return;

        var maxSlots = ((fireObj.damageLevel || 0.35) >= 0.6) ? 2 : 1;
        var curSlots = _countRepairersForFire(fireObj.id);
        var firstV = null;

        while (curSlots < maxSlots) {
            var v = _findNearestCraftsman(fireObj);
            if (!v) break;
            var vid = v.villagerData.id;
            var rpt = _getRepairPoint(fireObj, curSlots);
            v.carriedItemIndex = -1;
            v.isWorking = false;
            v.bucketState = "";
            v.isRepairing = false;
            v.busyWithEvent = true;
            v.smiteRole = "repairer";
            v.smiteTargetFireId = fireObj.id;
            v.taskOverrideUntilMs = Date.now() + 120000;
            v.showEmote("repair", 2600);
            v.navigateTo(rpt.x, rpt.y, 3, 46);
            root._repairers[vid] = {
                fireId: fireObj.id,
                phase: "to_repair",
                tx: rpt.x, ty: rpt.y,
                slot: curSlots,
                retries: 0,
                nextRetrySec: root._simClockSec + 2.5
            };
            if (!firstV) firstV = v;
            curSlots++;
        }

        if (firstV) {
            var rName = (fireObj.buildingName && fireObj.buildingName !== "the building") ? fireObj.buildingName : "the building";
            var startLines = [
                "Grabbing my hammer—I'll patch up " + rName + ".",
                "Looks like scorched timber on " + rName + ". I'm on it!",
                "Leave " + rName + " to me. Just needs fresh boards."
            ];
            _sayEmergency(firstV, "Repairing", startLines[Math.floor(Math.random() * startLines.length)], 3600, false);
        }
    }

    function _spawnFireObject(x, y, bldg, generation) {
        var isStruct = !!bldg;
        var surface = _classifySurface(x, y, bldg);
        var maxHp = isStruct ? 95 : (surface === "wheat" ? 65 : 60);
        var spreadInt = (surface === "wheat") ? 11.0 : ((surface === "wood") ? 18.0 : 14.5);
        return {
            id: root._nextId++,
            x: x,
            y: y,
            surface: surface,
            isStructure: isStruct,
            buildingKey: isStruct ? _buildingKey(bldg) : "",
            buildingName: isStruct ? _buildingDisplayName(bldg) : "",
            bounds: isStruct ? bldg.bounds : null,
            doorX: isStruct ? bldg.doorX : x,
            doorstep: (isStruct && bldg.doorstep) ? bldg.doorstep : null,
            decalW: isStruct ? Math.max(46, bldg.bounds.x2 - bldg.bounds.x1) : 34,
            decalH: isStruct ? Math.max(26, (bldg.bounds.y2 - bldg.bounds.y1) * 0.75) : 20,
            burning: true,
            intensity: 0.48,
            health: maxHp * 0.80,
            maxHealth: maxHp,
            damageLevel: isStruct ? 0.35 : 0.0,
            damaged: true,
            sootAlpha: 0.80,
            repairProgress: 0,
            repairDuration: isStruct ? (20 + Math.round(0.35 * 28)) : 40,
            spreadTimer: 0,
            spreadInterval: spreadInt,
            spreadCount: 0,
            generation: generation || 0,
            burnAge: 0,
            lastHitAge: 99,
            regrowTimer: 0,
            regrowDelay: 150.0
        };
    }

    function _trySpreadFromFire(src, fireList) {
        if ((src.generation || 0) >= 2 || (src.spreadCount || 0) >= 2) return null;
        if (_countBurningFires(fireList) >= root.maxBurningFires) return null;
        if (root.isRaining && (src.surface !== "wood" || Math.random() >= 0.08)) return null;

        var candidates = [];
        if (root.dataModule && root.dataModule.BUILDINGS && Math.random() < 0.28) {
            var bldgs = root.dataModule.BUILDINGS;
            for (var bi = 0; bi < bldgs.length; bi++) {
                var b = bldgs[bi];
                if (!b || !b.bounds) continue;
                var r = b.bounds;
                var cx = SimEngine.clamp(src.x, r.x1, r.x2);
                var cy = SimEngine.clamp(src.y, r.y1, r.y2);
                var distB = Math.hypot(src.x - cx, src.y - cy);
                if (distB > 6 && distB <= 85) {
                    var bk = _buildingKey(b);
                    var alreadyBurning = false;
                    for (var check = 0; check < fireList.length; check++) {
                        if (fireList[check].burning && fireList[check].buildingKey === bk) { alreadyBurning = true; break; }
                    }
                    if (!alreadyBurning) { candidates.push({ x: cx, y: cy, bldg: b }); break; }
                }
            }
        }

        for (var a = 0; a < 5; a++) {
            var ang = root.windAngle + (Math.random() - 0.5) * 2.0;
            var distS = (src.surface === "wood") ? (42 + Math.random() * 26) : (28 + Math.random() * 24);
            var nx = SimEngine.clamp(src.x + Math.cos(ang) * distS, 28, Config.WORLD_W - 28);
            var ny = SimEngine.clamp(src.y + Math.sin(ang) * distS, 32, Config.WORLD_H - 28);
            candidates.push({ x: nx, y: ny, bldg: findHitBuilding(nx, ny) });
        }

        for (var ci = 0; ci < candidates.length; ci++) {
            var cand = candidates[ci];
            if (_isWater(cand.x, cand.y) && !cand.bldg) continue;
            var nKey = cand.bldg ? _buildingKey(cand.bldg) : "";
            var existingDamagedBldg = null;
            var overlap = false;
            for (var oi = 0; oi < fireList.length; oi++) {
                var ef = fireList[oi];
                if (nKey && ef.buildingKey === nKey) {
                    if (ef.burning) { overlap = true; break; }
                    existingDamagedBldg = ef;
                } else if (ef.burning && Math.hypot(ef.x - cand.x, ef.y - cand.y) < 26) {
                    overlap = true;
                    break;
                }
            }
            if (overlap) continue;

            if (existingDamagedBldg) {
                existingDamagedBldg.burning = true;
                existingDamagedBldg.health = Math.max(existingDamagedBldg.health, (existingDamagedBldg.maxHealth || 95) * 0.72);
                existingDamagedBldg.intensity = 0.56;
                existingDamagedBldg.damaged = true;
                existingDamagedBldg.sootAlpha = 0.86;
                existingDamagedBldg.repairProgress = 0;
                existingDamagedBldg.spreadTimer = 0;
                existingDamagedBldg.burnAge = 0;
                src.spreadCount = (src.spreadCount || 0) + 1;
                _spawnEmbers(src.x, src.y, 3);
                _evacuateNearFire(existingDamagedBldg, fireList);
                if (root._alarmState === "rung") _assignFirefighters(existingDamagedBldg, true, false, fireList, false);
                return existingDamagedBldg;
            }

            var spreadFire = _spawnFireObject(cand.x, cand.y, cand.bldg, (src.generation || 0) + 1);
            fireList.push(spreadFire);
            src.spreadCount = (src.spreadCount || 0) + 1;
            _spawnEmbers(src.x, src.y, 3);
            _evacuateNearFire(spreadFire, fireList);
            if (root._alarmState === "rung") _assignFirefighters(spreadFire, true, false, fireList, false);
            return spreadFire;
        }
        return null;
    }

    function triggerSmite(wx, wy) {
        var x = SimEngine.clamp(wx, 18, Config.WORLD_W - 18);
        var y = SimEngine.clamp(wy, 24, Config.WORLD_H - 18);

        if (!root.hasActiveFire) {
            root.windAngle = Math.random() * Math.PI * 2;
        }

        // 1. Spawn lightning bolt visual
        var seed = Math.random() * 1000;
        var segs = [];
        var topY = Math.max(0, y - 260);
        for (var s = 0; s <= 9; s++) {
            var t = s / 9;
            var px = x + (s === 0 || s === 9 ? 0 : (Math.sin(seed + s * 2.7) * 18 * (1 - t * 0.45) + (Math.random() - 0.5) * 14));
            var py = topY + (y - topY) * t;
            segs.push({ x: px, y: py });
        }
        root._strikes.push({ x: x, y: y, life: 1.0, segs: segs });

        // 2. Flash & camera micro-shake
        root.flashOpacity = 0.72;
        root.shakeX = (Math.random() - 0.5) * 10;
        root.shakeY = (Math.random() - 0.5) * 8;
        shakeResetTimer.restart();
        _spawnSmoke(x, y, 4, false);
        _spawnEmbers(x, y, 5);

        // 3. Check direct & nearby villager hits
        var items = _allVillagerItems();
        var zappedAny = false;
        for (var i = 0; i < items.length; i++) {
            var v = items[i];
            if (v.isUnderMountain) continue;
            var vid = v.villagerData.id;
            var dist = Math.hypot(v.currentX - x, (v.currentY - 12) - y);
            if (dist <= 30) {
                zappedAny = true;
                v.triggerZap(2800);
                if (root._alarmRunnerId === vid) {
                    root._alarmRunnerId = "";
                }
                if (root._firefighters[vid]) delete root._firefighters[vid];
                if (root._repairers[vid]) delete root._repairers[vid];
                if (root._evacuees[vid]) delete root._evacuees[vid];
                var zLines = ["YOWCH! My eyebrows!", "ZAP! What was that?!", "By the sky—I'm toasted!", "Bzzzt! Ow!"];
                _sayEmergency(v, "Zapped", zLines[Math.floor(Math.random() * zLines.length)], 3000, true);
            } else if (dist <= 150 && !v.isSleeping && !v.isPossessed && !v.isDragging) {
                v.faceTowards(x, y);
                v.showEmote("alert", 2400);
            }
        }

        // 4. Water hits create a splash & steam hiss — never fire or dark soot!
        var hitBldg = findHitBuilding(x, y);
        if (_isWater(x, y) && !hitBldg) {
            _spawnSplash(x, y - 4);
            _spawnSmoke(x, y - 8, 4, true);
            _scareNearbyAnimals(x, y, 210);
            _syncFlags();
            smiteFxCanvas.requestPaint();
            return;
        }

        // 5. Spawn scorch + fire
        var fireList = root._fires;
        var hitKey = hitBldg ? _buildingKey(hitBldg) : "";
        var existing = null;
        for (var fi = 0; fi < fireList.length; fi++) {
            var ef = fireList[fi];
            if (hitBldg && ef.isStructure && ef.buildingKey === hitKey) { existing = ef; break; }
            if (!hitBldg && ef.burning && Math.hypot(ef.x - x, ef.y - y) < 28) { existing = ef; break; }
        }

        var wasAlreadyEmergency = root.hasActiveFire;
        var activeObj = null;
        if (existing) {
            existing.burning = true;
            existing.health = existing.maxHealth || 95;
            existing.intensity = Math.min(1.0, (existing.intensity || 0.5) + 0.30);
            existing.damaged = true;
            existing.damageLevel = Math.min(1.0, (existing.damageLevel || 0.35) + 0.22);
            existing.repairDuration = existing.isStructure ? (20 + Math.round(existing.damageLevel * 28)) : 40;
            existing.sootAlpha = 0.88;
            existing.repairProgress = 0;
            existing.spreadTimer = 0;
            existing.burnAge = 0;
            existing.lastHitAge = 99;
            activeObj = existing;
        } else {
            if (_countBurningFires(fireList) >= root.maxBurningFires) {
                for (var oi = 0; oi < fireList.length; oi++) {
                    if (fireList[oi].burning && !fireList[oi].isStructure) { fireList.splice(oi, 1); break; }
                }
            }
            var newFire = _spawnFireObject(x, y, hitBldg, 0);
            if (zappedAny && !hitBldg) {
                root._groundScorches.push({ id: newFire.id, x: x, y: y, w: 34, h: 20, sootAlpha: 0.78, regrowTimer: 0, regrowDelay: 150.0 });
                if (root._groundScorches.length > root.maxGroundScorches) root._groundScorches.shift();
                _syncScorchDecals(true);
                _scareNearbyAnimals(x, y, 260);
                _syncFlags();
                smiteFxCanvas.requestPaint();
                return;
            }
            fireList.push(newFire);
            activeObj = newFire;
        }

        _syncEmergencyState(fireList);
        _syncScorchDecals(true);
        _interruptCasualActivity();
        _scareNearbyAnimals(x, y, 260);
        if (activeObj && activeObj.burning) {
            _evacuateNearFire(activeObj, fireList);
            if (!wasAlreadyEmergency && root._alarmState !== "rung" && root._alarmState !== "running") {
                _dispatchAlarmRunner(activeObj, fireList);
                // At most 1–2 awake immediate eyewitnesses start grabbing water while runner hits the bell
                _assignFirefighters(activeObj, false, false, fireList, true);
            } else if (root._alarmState === "rung") {
                _assignFirefighters(activeObj, true, false, fireList, false);
            } else {
                _assignFirefighters(activeObj, false, false, fireList, true);
            }
        }
        _syncFlags();
        smiteFxCanvas.requestPaint();
        if (root.hasActiveFire) fireGlowCanvas.requestPaint();
    }

    Timer {
        id: shakeResetTimer
        interval: 90
        repeat: true
        property int count: 0
        onTriggered: {
            count++;
            if (count >= 3) {
                root.shakeX = 0; root.shakeY = 0; count = 0; stop();
            } else {
                root.shakeX = (Math.random() - 0.5) * (6 - count * 2);
                root.shakeY = (Math.random() - 0.5) * (5 - count * 2);
            }
        }
    }

    // 10 FPS single-canvas FX animation timer (stops completely to 0% CPU when idle!)
    Timer {
        interval: 100
        running: root.simRunning && root.hasVisualFx
        repeat: true
        onTriggered: {
            root._animTick++;
            if (root.flashOpacity > 0.01) root.flashOpacity = Math.max(0.0, root.flashOpacity - 0.22);

            for (var i = root._strikes.length - 1; i >= 0; i--) {
                root._strikes[i].life -= 0.24;
                if (root._strikes[i].life <= 0) root._strikes.splice(i, 1);
            }
            for (var j = root._splashes.length - 1; j >= 0; j--) {
                root._splashes[j].life -= 0.18;
                if (root._splashes[j].life <= 0) root._splashes.splice(j, 1);
            }
            for (var k = root._smokePuffs.length - 1; k >= 0; k--) {
                var pf = root._smokePuffs[k];
                pf.y -= pf.vy * 0.10;
                pf.x += pf.vx * 0.10;
                pf.life -= 0.052;
                if (pf.life <= 0) root._smokePuffs.splice(k, 1);
            }
            for (var e = root._embers.length - 1; e >= 0; e--) {
                var em = root._embers[e];
                em.x += em.vx * 0.10;
                em.y += em.vy * 0.10;
                em.life -= 0.072;
                if (em.life <= 0) root._embers.splice(e, 1);
            }
            for (var ar = root._alarmRings.length - 1; ar >= 0; ar--) {
                var rg = root._alarmRings[ar];
                rg.radius += 11.5;
                if (rg.radius > 0) rg.life = Math.max(0.0, 1.0 - rg.radius / rg.maxR);
                if (rg.radius >= rg.maxR) root._alarmRings.splice(ar, 1);
            }
            if (root._animTick % 4 === 0) {
                for (var fi = 0; fi < root._fires.length; fi++) {
                    var f = root._fires[fi];
                    if (f.burning) {
                        _spawnSmoke(f.x, f.y - 10, 1, root.isRaining && Math.random() < 0.55);
                        if (!root.isRaining && (f.intensity || 0.5) >= 0.65 && Math.random() < 0.40) {
                            _spawnEmbers(f.x, f.y - 6, 1);
                        }
                    } else if (f.isStructure && f.damaged && Math.random() < 0.25) {
                        _spawnSmoke(f.x, f.y - 6, 1, false);
                    }
                }
            }
            smiteFxCanvas.requestPaint();
            if (root.hasActiveFire && (root._animTick % 3 === 0)) fireGlowCanvas.requestPaint();
            _syncFlags();
        }
    }

    // Gameplay simulation timer (250ms tick; stops completely when idle!)
    Timer {
        interval: 250
        running: root.simRunning && root.hasSimWork
        repeat: true
        onTriggered: {
            var dt = 0.25;
            root._simClockSec += dt;
            var changed = false;
            var decalDirty = false;
            var fireList = root._fires;
            var newlyExtinguished = [];
            var toSpread = [];

            // 1. Update active fires (rain, gentle growth, burnout failsafe, spread)
            for (var i = fireList.length - 1; i >= 0; i--) {
                var f = fireList[i];
                if (!f) { fireList.splice(i, 1); changed = true; continue; }
                if (f.burning) {
                    f.burnAge = (f.burnAge || 0) + dt;
                    f.lastHitAge = (f.lastHitAge || 99) + dt;
                    if (root.isRaining) {
                        f.health -= 9.0 * dt;
                        f.intensity = Math.max(0.35, (f.intensity || 0.6) - 0.12 * dt);
                        if (f.health <= 0) {
                            f.health = 0; f.burning = false; changed = true;
                            newlyExtinguished.push({ fire: f, speaker: null });
                            continue;
                        }
                    } else if (f.burnAge >= root.burnoutAgeSec) {
                        // Natural fuel burnout failsafe so unreachable fires never drain battery forever
                        f.health -= 12.0 * dt;
                        f.intensity = Math.max(0.28, f.health / Math.max(1, f.maxHealth || 60));
                        if (f.health <= 0) {
                            f.health = 0; f.burning = false; changed = true;
                            newlyExtinguished.push({ fire: f, speaker: null });
                            continue;
                        }
                    } else {
                        f.intensity = Math.min(1.0, (f.intensity || 0.48) + 0.032 * dt);
                        // Only grow slightly if untouched by water for >= 6s so bucket hits stick!
                        if (f.lastHitAge >= 6.0) {
                            f.health = Math.min(f.maxHealth || 95, f.health + 0.35 * dt);
                        }
                        if (f.isStructure) {
                            f.damageLevel = Math.min(1.0, (f.damageLevel || 0.35) + 0.015 * dt);
                            f.repairDuration = 20 + Math.round(f.damageLevel * 28);
                            f.sootAlpha = Math.min(0.92, 0.58 + f.damageLevel * 0.34);
                            decalDirty = true;
                        }
                    }
                    if ((f.spreadCount || 0) < 2 && (f.generation || 0) < 2) {
                        f.spreadTimer = (f.spreadTimer || 0) + dt;
                        if (f.spreadTimer >= (f.spreadInterval || 14.5)) {
                            f.spreadTimer = 0;
                            toSpread.push(f);
                        }
                    }
                } else if (f.isStructure && f.damaged) {
                    if (_countRepairersForFire(f.id) === 0 && _minDistToBurningFire(f.x, f.y, fireList) >= 180) {
                        _assignRepairersForBuilding(f, fireList);
                    }
                }
            }

            for (var spIdx = 0; spIdx < toSpread.length; spIdx++) {
                if (_trySpreadFromFire(toSpread[spIdx], fireList)) { changed = true; decalDirty = true; }
            }
            for (var ne = 0; ne < newlyExtinguished.length; ne++) {
                _onFireExtinguished(newlyExtinguished[ne].fire, newlyExtinguished[ne].speaker, fireList);
                changed = true; decalDirty = true;
            }

            // 1d. Fade passive groundScorches
            for (var gi = root._groundScorches.length - 1; gi >= 0; gi--) {
                var g = root._groundScorches[gi];
                g.regrowTimer = (g.regrowTimer || 0) + dt;
                if (g.regrowTimer >= (g.regrowDelay || 150.0)) {
                    g.sootAlpha -= 0.03 * dt;
                    decalDirty = true;
                    if (g.sootAlpha <= 0.02) root._groundScorches.splice(gi, 1);
                }
            }

            // 1e. Advance Alarm Bell runner if active
            var burningNow = _countBurningFires(fireList);
            if (root._alarmState === "running") {
                if (burningNow === 0) {
                    var rClr = _getVillager(root._alarmRunnerId);
                    if (rClr) _releaseVillagerSmiteState(rClr);
                    root._alarmState = "";
                    root._alarmRunnerId = "";
                } else {
                    var bell = _alarmLandmarkForBiome();
                    root._alarmRunElapsed += dt;
                    var rv = _getVillager(root._alarmRunnerId);
                    if (!rv || rv.isZapped || rv.isAway || rv.isTrappedByFire || root._alarmRunElapsed >= 14.0) {
                        if (rv && !rv.isZapped && rv.smiteRole === "alarm_runner") _releaseVillagerSmiteState(rv);
                        root._alarmRunnerId = "";
                        root._alarmState = "";
                        if (root._alarmRunElapsed >= 14.0) {
                            _soundFireAlarm(null, fireList);
                        } else {
                            var nfA = _findNearestBurningFire(bell.standX, bell.standY, fireList);
                            if (nfA) _dispatchAlarmRunner(nfA, fireList);
                            else _soundFireAlarm(null, fireList);
                        }
                    } else {
                        var dStand = Math.hypot(rv.currentX - bell.standX, rv.currentY - bell.standY);
                        var dBell = Math.hypot(rv.currentX - bell.x, rv.currentY - bell.y);
                        if (dStand <= 46 || dBell <= 78) {
                            _soundFireAlarm(rv, fireList);
                        } else if (!rv.isMoving && root._alarmRunElapsed >= root._alarmRetryCooldown) {
                            root._alarmRetryCooldown = root._alarmRunElapsed + 2.0;
                            if (!rv.navigateTo(bell.standX, bell.standY, 3, 68)) {
                                _soundFireAlarm(rv, fireList);
                            }
                        }
                    }
                }
            }

            // 1f. Periodic single-pass animal panic, brigade scaling & trapped villager checks
            if (burningNow > 0) {
                root._lastPanicTickSec += dt;
                root._lastBrigadeCheckSec += dt;
                root._lastTrappedTickSec += dt;
                if (root._lastPanicTickSec >= 1.5) {
                    root._lastPanicTickSec = 0;
                    _scareAnimalsFromFireList(fireList, 190);
                }
                if (root._lastBrigadeCheckSec >= 2.0) {
                    root._lastBrigadeCheckSec = 0;
                    var isFullAlarm = (root._alarmState === "rung");
                    for (var bi = 0; bi < fireList.length; bi++) {
                        if (fireList[bi].burning) {
                            _assignFirefighters(fireList[bi], isFullAlarm, false, fireList, !isFullAlarm);
                        }
                    }
                }
                if (root._lastTrappedTickSec >= 1.5) {
                    root._lastTrappedTickSec = 0;
                    var allV = _allVillagerItems();
                    var nowMs = Date.now();
                    for (var tvi = 0; tvi < allV.length; tvi++) {
                        var tv = allV[tvi];
                        if (!tv || !tv.isTrappedByFire || tv.isZapped || tv.isAway) continue;
                        if (_tryRescueEscape(tv, fireList)) {
                            tv.isTrappedByFire = false;
                            continue;
                        }
                        var nf = _findNearestBurningFire(tv.currentX, tv.currentY, fireList);
                        if (nf) tv.faceTowards(nf.x, nf.y);
                        tv.showEmote("alert", 2200);
                        if ((nowMs - root._lastTrappedShoutMs) >= 6500) {
                            root._lastTrappedShoutMs = nowMs;
                            var bHit = (root.dataModule && typeof root.dataModule.getBuilding === "function")
                                ? root.dataModule.getBuilding(tv.currentX, tv.currentY) : null;
                            var helpLines = bHit
                                ? ["Help! Fire's blocking the door of " + _buildingDisplayName(bHit) + "!"]
                                : ["Help! I'm trapped by the fire—can't get through!", "Somebody put that blaze out—my way is blocked!"];
                            _sayEmergency(tv, "Trapped!", helpLines[Math.floor(Math.random() * helpLines.length)], 3800, true);
                        }
                    }
                }
            } else {
                var allClr = _allVillagerItems();
                for (var tci = 0; tci < allClr.length; tci++) {
                    var cv = allClr[tci];
                    if (cv && cv.isTrappedByFire) {
                        cv.isTrappedByFire = false;
                        _sayEmergency(cv, "Safe", "Phew—the flames are gone! Thought I was trapped!", 3600, false);
                    }
                }
            }

            // 1g. Brief post-all-clear hold release
            var pmKeys = Object.keys(root._postFireHold);
            for (var pmi = 0; pmi < pmKeys.length; pmi++) {
                var pvid = pmKeys[pmi];
                root._postFireHold[pvid] -= dt;
                if (root._postFireHold[pvid] <= 0) {
                    var pv = _getVillager(pvid);
                    if (pv && !pv.smiteRole) { pv.bucketState = ""; pv.taskOverrideUntilMs = 0; }
                    delete root._postFireHold[pvid];
                }
            }

            // 2a. Advance fleeing kids
            var fkKeys = Object.keys(root._fleeingKids);
            for (var kfi = 0; kfi < fkKeys.length; kfi++) {
                var kvid = fkKeys[kfi];
                var kjob = root._fleeingKids[kvid];
                var kv = _getVillager(kvid);
                if (!kv || kv.isZapped || kv.isAway) { delete root._fleeingKids[kvid]; continue; }
                if (burningNow > 0) {
                    kv.smiteRole = "fleeing";
                    kv.taskOverrideUntilMs = Date.now() + 30000;
                    var distSafe = Math.hypot(kv.currentX - kjob.tx, kv.currentY - kjob.ty);
                    var safeFireDist = _minDistToBurningFire(kjob.tx, kjob.ty, fireList);
                    if (safeFireDist < 200 && root._simClockSec >= (kjob.nextRetrySec || 0)) {
                        var newSafe = _getSafeFleeSpot(kv, fireList);
                        kjob.tx = newSafe.x; kjob.ty = newSafe.y;
                        kjob.nextRetrySec = root._simClockSec + 2.5;
                        kv.navigateTo(kjob.tx, kjob.ty, 0, 68);
                    } else if (distSafe > 24 && !kv.isMoving && root._simClockSec >= (kjob.nextRetrySec || 0)) {
                        kjob.nextRetrySec = root._simClockSec + 2.5;
                        kv.navigateTo(kjob.tx, kjob.ty, 0, 68);
                    }
                } else {
                    _releaseVillagerSmiteState(kv);
                    delete root._fleeingKids[kvid];
                }
            }

            // 2b. Advance evacuees
            var evKeys = Object.keys(root._evacuees);
            for (var evi = 0; evi < evKeys.length; evi++) {
                var evid = evKeys[evi];
                var ejob = root._evacuees[evid];
                var ev = _getVillager(evid);
                if (!ev || ev.isZapped || ev.isAway || root._firefighters[evid] || root._repairers[evid] || root._alarmRunnerId === evid) {
                    delete root._evacuees[evid];
                    continue;
                }
                if (burningNow > 0) {
                    ev.smiteRole = "evacuating";
                    ev.taskOverrideUntilMs = Date.now() + 30000;
                    var dEv = Math.hypot(ev.currentX - ejob.tx, ev.currentY - ejob.ty);
                    var fireNearEv = _minDistToBurningFire(ejob.tx, ejob.ty, fireList);
                    var nearestB = _findNearestBurningFire(ev.currentX, ev.currentY, fireList);
                    if (fireNearEv < 82 && nearestB && root._simClockSec >= (ejob.nextRetrySec || 0)) {
                        var nextEv = _getEvacuateSpot(ev, nearestB, fireList);
                        ejob.tx = nextEv.x; ejob.ty = nextEv.y;
                        ejob.nextRetrySec = root._simClockSec + 2.5;
                        ev.navigateTo(ejob.tx, ejob.ty, 0, 56);
                    } else if (dEv > 26 && !ev.isMoving && (ejob.retries || 0) < 3 && root._simClockSec >= (ejob.nextRetrySec || 0)) {
                        ejob.retries = (ejob.retries || 0) + 1;
                        ejob.nextRetrySec = root._simClockSec + 2.5;
                        ev.navigateTo(ejob.tx, ejob.ty, 0, 56);
                    } else if (!ev.isMoving && nearestB) {
                        ev.faceTowards(nearestB.x, nearestB.y);
                    }
                } else {
                    _releaseVillagerSmiteState(ev);
                    delete root._evacuees[evid];
                }
            }

            // 2c. Advance firefighters (throttled retries, instant multi-fire retargeting!)
            var ffKeys = Object.keys(root._firefighters);
            for (var fk = 0; fk < ffKeys.length; fk++) {
                var vid = ffKeys[fk];
                var job = root._firefighters[vid];
                var v = _getVillager(vid);
                if (!v || v.isZapped || v.isAway) {
                    if (v && !v.isZapped) _releaseVillagerSmiteState(v);
                    delete root._firefighters[vid];
                    continue;
                }
                var targetFire = null;
                for (var tf = 0; tf < fireList.length; tf++) {
                    if (fireList[tf].id === job.fireId) { targetFire = fireList[tf]; break; }
                }
                if (!targetFire || !targetFire.burning) {
                    var nextFire = _findNearestBurningFire(v.currentX, v.currentY, fireList);
                    if (nextFire) {
                        job.fireId = nextFire.id;
                        v.smiteRole = "firefighter";
                        v.smiteTargetFireId = nextFire.id;
                        job.retries = 0;
                        job.nextRetrySec = root._simClockSec + 2.5;
                        if (v.bucketState === "full") {
                            var nApp = _getApproachPoint(nextFire, job.slot, fireList);
                            job.tx = nApp.x; job.ty = nApp.y; job.phase = "to_fire";
                            v.navigateTo(nApp.x, nApp.y, 3, 62);
                        } else {
                            var nWs = _routeToAnyWaterSpot(v, 66) || findClosestWaterSpot(v.currentX, v.currentY);
                            job.wx = nWs.x; job.wy = nWs.y; job.phase = "to_water"; v.bucketState = "empty";
                        }
                        continue;
                    }
                    v.showEmote("wave", 1600);
                    _releaseAfterAllClear(vid, v);
                    delete root._firefighters[vid];
                    continue;
                }

                v.smiteRole = "firefighter";
                v.smiteTargetFireId = targetFire.id;
                v.taskOverrideUntilMs = Date.now() + 30000;

                if (job.phase === "to_water") {
                    var dw = Math.hypot(v.currentX - job.wx, v.currentY - job.wy);
                    if (dw <= 44 || (!v.isMoving && dw <= 95)) {
                        job.phase = "filling"; job.timer = 0.5; job.retries = 0;
                        v.faceTowards(job.wx, job.wy);
                    } else if (!v.isMoving && root._simClockSec >= (job.nextRetrySec || 0)) {
                        job.nextRetrySec = root._simClockSec + 2.5;
                        job.retries = (job.retries || 0) + 1;
                        if (job.retries > 5) {
                            _releaseAfterAllClear(vid, v);
                            delete root._firefighters[vid];
                            continue;
                        }
                        var okW = _routeToAnyWaterSpot(v, 66);
                        if (okW) { job.wx = okW.x; job.wy = okW.y; }
                    }
                } else if (job.phase === "filling") {
                    job.timer -= dt;
                    if (job.timer <= 0) {
                        v.bucketState = "full";
                        job.phase = "to_fire";
                        var app = _getApproachPoint(targetFire, job.slot, fireList);
                        job.tx = app.x; job.ty = app.y; job.retries = 0;
                        job.nextRetrySec = root._simClockSec + 2.5;
                        v.navigateTo(app.x, app.y, 3, 62);
                    }
                } else if (job.phase === "to_fire") {
                    var df = Math.hypot(v.currentX - job.tx, v.currentY - job.ty);
                    var dfCore = Math.hypot(v.currentX - targetFire.x, v.currentY - targetFire.y);
                    if (df <= 50 || dfCore <= 70 || (!v.isMoving && dfCore <= 105)) {
                        job.phase = "throwing"; job.timer = 0.4; job.retries = 0;
                        v.faceTowards(targetFire.x, targetFire.y);
                        _spawnSplash(targetFire.x, targetFire.y - 6);
                        _spawnSmoke(targetFire.x, targetFire.y - 10, 2, true);
                        targetFire.health = Math.max(0, targetFire.health - 40);
                        targetFire.lastHitAge = 0;
                        targetFire.intensity = Math.max(0.32, targetFire.health / Math.max(1, targetFire.maxHealth || 60));
                        v.bucketState = "empty";
                        changed = true;
                        if (targetFire.health <= 0) {
                            targetFire.burning = false;
                            _onFireExtinguished(targetFire, v, fireList);
                        }
                    } else if (!v.isMoving && root._simClockSec >= (job.nextRetrySec || 0)) {
                        job.nextRetrySec = root._simClockSec + 2.5;
                        job.retries = (job.retries || 0) + 1;
                        var reApp = _getApproachPoint(targetFire, (job.slot || 0) + job.retries, fireList);
                        job.tx = reApp.x; job.ty = reApp.y;
                        if (!v.navigateTo(reApp.x, reApp.y, 3, 62)) {
                            var reApp2 = _getApproachPoint(targetFire, (job.slot || 0) + job.retries + 3, fireList);
                            job.tx = reApp2.x; job.ty = reApp2.y;
                            v.navigateTo(reApp2.x, reApp2.y, 3, 62);
                        }
                    }
                } else if (job.phase === "throwing") {
                    job.timer -= dt;
                    if (job.timer <= 0) {
                        if (targetFire.burning) {
                            var ws = _routeToAnyWaterSpot(v, 66) || findClosestWaterSpot(v.currentX, v.currentY);
                            job.wx = ws.x; job.wy = ws.y; job.phase = "to_water"; job.retries = 0;
                            job.nextRetrySec = root._simClockSec + 2.5;
                        } else {
                            var altFire = _findNearestBurningFire(v.currentX, v.currentY, fireList);
                            if (altFire) {
                                var aws = _routeToAnyWaterSpot(v, 66) || findClosestWaterSpot(v.currentX, v.currentY);
                                job.fireId = altFire.id; v.smiteTargetFireId = altFire.id;
                                job.wx = aws.x; job.wy = aws.y; job.phase = "to_water"; job.retries = 0;
                                job.nextRetrySec = root._simClockSec + 2.5;
                            } else {
                                v.showEmote("wave", 1600);
                                _releaseAfterAllClear(vid, v);
                                delete root._firefighters[vid];
                            }
                        }
                    }
                }
            }

            // 3. Advance structure repairs
            var rmKeys = Object.keys(root._repairers);
            var repairedBuildings = [];
            for (var rk = 0; rk < rmKeys.length; rk++) {
                var rvid = rmKeys[rk];
                var rjob = root._repairers[rvid];
                var rv2 = _getVillager(rvid);
                var rFire = null;
                for (var rfi = 0; rfi < fireList.length; rfi++) {
                    if (fireList[rfi].id === rjob.fireId) { rFire = fireList[rfi]; break; }
                }
                if (!rv2 || rv2.isZapped || rv2.isAway || !rFire || !rFire.damaged || rFire.burning) {
                    if (rv2 && !rv2.isZapped) _releaseVillagerSmiteState(rv2);
                    delete root._repairers[rvid];
                    continue;
                }
                rv2.smiteRole = "repairer";
                rv2.smiteTargetFireId = rFire.id;
                rv2.taskOverrideUntilMs = Date.now() + 30000;

                if (rjob.phase === "to_repair") {
                    var dr = Math.hypot(rv2.currentX - rjob.tx, rv2.currentY - rjob.ty);
                    if (dr <= 44 || ((rjob.retries || 0) >= 3 && dr <= 72)) {
                        rjob.phase = "repairing"; rv2.isRepairing = true;
                        rv2.pathQueue = []; rv2.isMoving = false;
                        rv2.faceTowards(rFire.x, rFire.y);
                        rv2.showEmote("repair", 2200);
                    } else if (!rv2.isMoving && root._simClockSec >= (rjob.nextRetrySec || 0)) {
                        rjob.nextRetrySec = root._simClockSec + 2.5;
                        rjob.retries = (rjob.retries || 0) + 1;
                        if (rjob.retries > 5) {
                            _releaseVillagerSmiteState(rv2);
                            delete root._repairers[rvid];
                        } else {
                            rv2.navigateTo(rjob.tx, rjob.ty, 3, 46);
                        }
                    }
                } else if (rjob.phase === "repairing") {
                    rv2.isRepairing = true; rv2.isMoving = false;
                    rv2.faceTowards(rFire.x, rFire.y);
                    rFire.repairProgress += dt;
                    var frac = Math.min(1.0, rFire.repairProgress / Math.max(1.0, rFire.repairDuration || 30));
                    rFire.sootAlpha = Math.max(0.0, 0.85 * (1.0 - frac));
                    rFire.damageLevel = Math.max(0.0, (1.0 - frac) * 0.8);
                    decalDirty = true;
                    changed = true;
                    if (root._animTick % 12 === 0) rv2.showEmote("repair", 1400);
                    if (rFire.repairProgress >= (rFire.repairDuration || 30)) {
                        rFire.damaged = false; rFire.sootAlpha = 0; rFire.damageLevel = 0;
                        if (repairedBuildings.indexOf(rFire) < 0) repairedBuildings.push(rFire);
                        _releaseVillagerSmiteState(rv2);
                        rv2.showEmote("heart", 2200);
                        var dName = (rFire.buildingName && rFire.buildingName !== "the building") ? rFire.buildingName : "the building";
                        _sayEmergency(rv2, "Repaired", "All patched up—kept " + dName + " standing!", 3400, false);
                        delete root._repairers[rvid];
                    }
                }
            }

            if (repairedBuildings.length > 0) {
                for (var rbi = 0; rbi < repairedBuildings.length; rbi++) {
                    var targetB = repairedBuildings[rbi];
                    var bIdx = fireList.indexOf(targetB);
                    if (bIdx >= 0) fireList.splice(bIdx, 1);
                    var rm2Keys = Object.keys(root._repairers);
                    for (var rk2 = 0; rk2 < rm2Keys.length; rk2++) {
                        if (root._repairers[rm2Keys[rk2]].fireId === targetB.id) {
                            var coV = _getVillager(rm2Keys[rk2]);
                            if (coV) _releaseVillagerSmiteState(coV);
                            delete root._repairers[rm2Keys[rk2]];
                        }
                    }
                }
                for (var nextBi = 0; nextBi < fireList.length; nextBi++) {
                    var remB = fireList[nextBi];
                    if (remB && remB.isStructure && remB.damaged && !remB.burning) {
                        _assignRepairersForBuilding(remB, fireList);
                    }
                }
                changed = true; decalDirty = true;
            }

            if (changed) _syncEmergencyState(fireList);
            else _syncFlags();
            if (decalDirty || changed) _syncScorchDecals(false);
        }
    }

    // ── Layer 1: Half-res Unified Soft Firelight Glow Canvas (~3.3 FPS, zero seams!) ──
    Canvas {
        id: fireGlowCanvas
        x: 0; y: 0
        width: Math.round(Config.WORLD_W * 0.5)
        height: Math.round(Config.WORLD_H * 0.5)
        scale: 2.0
        transformOrigin: Item.TopLeft
        smooth: false
        antialiasing: false
        z: -2
        visible: root.hasActiveFire
        opacity: 0.25
        onVisibleChanged: if (visible) requestPaint()
        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);
            var list = root._fires;
            if (!list || list.length === 0) return;
            for (var i = 0; i < list.length; i++) {
                var f = list[i];
                if (!f || !f.burning) continue;
                var fx = f.x * 0.5;
                var fy = (f.y - 6) * 0.5;
                var pulse = Math.sin(root._animTick * 0.45 + (f.id || 1) * 1.3) * 1.25;
                var r = 14 + Math.max(0.4, f.intensity || 0.5) * 11 + pulse;
                var grad = ctx.createRadialGradient(fx, fy, 1, fx, fy, r);
                grad.addColorStop(0.0, "rgba(255, 200, 95, 0.72)");
                grad.addColorStop(0.45, "rgba(255, 118, 28, 0.30)");
                grad.addColorStop(1.0, "rgba(255, 70, 10, 0.0)");
                ctx.fillStyle = grad;
                ctx.beginPath();
                ctx.arc(fx, fy, r, 0, Math.PI * 2);
                ctx.fill();
            }
        }
    }

    // ── Layer 2: Single Half-res Pixel-Art FX Canvas (bolts, flames, damage, bars, smoke, embers, splashes, alarm rings!) ──
    Canvas {
        id: smiteFxCanvas
        x: 0; y: 0
        width: Math.round(Config.WORLD_W * 0.5)
        height: Math.round(Config.WORLD_H * 0.5)
        scale: 2.0
        transformOrigin: Item.TopLeft
        smooth: false
        antialiasing: false
        z: 0
        visible: root.hasVisualFx
        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);
            ctx.globalAlpha = 1.0;

            var tick = root._animTick;
            var windBias = Math.cos(root.windAngle) * 1.1;

            // 1. Damaged structure charred timber marks & flickering ember cracks
            for (var fi = 0; fi < root._fires.length; fi++) {
                var f = root._fires[fi];
                if (!f) continue;
                if (f.isStructure && f.damaged && f.bounds) {
                    var bx = Math.round(f.bounds.x1 * 0.5);
                    var by = Math.round(f.bounds.y1 * 0.5);
                    var bw = Math.max(12, Math.round((f.bounds.x2 - f.bounds.x1) * 0.5));
                    var bh = Math.max(10, Math.round((f.bounds.y2 - f.bounds.y1) * 0.5));
                    ctx.globalAlpha = Math.max(0.0, Math.min(0.72, (f.damageLevel || 0.35) * 0.78));
                    ctx.fillStyle = "#1c120d"; ctx.fillRect(bx + 2, by + 2, Math.round(bw * 0.42), 2);
                    ctx.fillStyle = "#261912"; ctx.fillRect(bx + Math.round(bw * 0.48), by + Math.round(bh * 0.35), Math.round(bw * 0.38), 2);
                    ctx.fillStyle = "#160e0a"; ctx.fillRect(bx + 4, by + Math.round(bh * 0.65), Math.round(bw * 0.55), 1);
                    if (f.burning) {
                        ctx.fillStyle = ((tick + (f.id || 1)) % 4 < 2) ? "#ff6b1a" : "#ffa828";
                        ctx.fillRect(bx + Math.round(bw * 0.28), by + Math.round(bh * 0.42), 3, 1);
                    }
                    ctx.globalAlpha = 1.0;
                }
            }

            // 2. Multi-tongue crisp pixel flames (1px in half-res = 2x2 world pixels!)
            for (var fj = 0; fj < root._fires.length; fj++) {
                var ff = root._fires[fj];
                if (!ff || !ff.burning) continue;
                var fx0 = Math.round((ff.x - 24) * 0.5);
                var fy0 = Math.round((ff.y - 36) * 0.5);
                var sc = Math.max(0.35, Math.min(1.0, Math.max(ff.intensity || 0.5, ff.health / Math.max(1, ff.maxHealth || 60))));
                var t = tick * 0.9 + (ff.id || 1) * 1.9;
                var rows = 21;
                var cols = 24;
                for (var ex = 6; ex < cols - 6; ex++) {
                    if (((ex + tick) % 3) === 0) continue;
                    ctx.fillStyle = ((ex + tick) % 2 === 0) ? "#ff6e14" : "#8f1d0e";
                    ctx.fillRect(fx0 + ex, fy0 + rows - 2, 1, 1);
                }
                var tongues = [
                    { cx: 8.5,  baseW: 3.6 * sc, h: (10 + Math.sin(t * 1.7) * 2.8) * sc, sway: Math.sin(t * 1.3) * 1.6 + windBias },
                    { cx: 12.0, baseW: 4.8 * sc, h: (15 + Math.cos(t * 1.4) * 3.4) * sc, sway: Math.cos(t * 1.1) * 1.8 + windBias },
                    { cx: 15.5, baseW: 3.4 * sc, h: (9.5 + Math.sin(t * 2.1 + 1.2) * 2.5) * sc, sway: Math.sin(t * 1.6 + 0.7) * 1.4 + windBias }
                ];
                for (var gy = rows - 2; gy >= 0; gy--) {
                    var hFromBase = (rows - 2) - gy;
                    for (var gx = 3; gx < cols - 3; gx++) {
                        var bestHeat = 0;
                        for (var ti = 0; ti < 3; ti++) {
                            var tg = tongues[ti];
                            if (hFromBase > tg.h) continue;
                            var frac = hFromBase / Math.max(1, tg.h);
                            var centerX = tg.cx + tg.sway * frac * frac;
                            var halfW = tg.baseW * (1 - frac * 0.88) + 0.35 * Math.sin(t * 3.0 + gy * 0.9 + ti);
                            var dx = Math.abs(gx - centerX);
                            if (dx <= halfW) {
                                var heat = (1 - frac * 0.78) * (1 - dx / Math.max(0.5, halfW + 0.35));
                                if (heat > bestHeat) bestHeat = heat;
                            }
                        }
                        if (bestHeat > 0.08) {
                            ctx.fillStyle = bestHeat > 0.62 ? "#fff4b8" : (bestHeat > 0.40 ? "#ffae24" : (bestHeat > 0.22 ? "#e85614" : "#9e1e0e"));
                            ctx.fillRect(fx0 + gx, fy0 + gy, 1, 1);
                        }
                    }
                }
                for (var sp = 0; sp < 3; sp++) {
                    var p = ((tick * 0.18 + sp * 0.33 + (ff.id || 1) * 0.11) % 1.0);
                    var sx = Math.round(8 + sp * 3.2 + Math.sin(t + sp * 2.1) * 2.0 + windBias * p * 2.0);
                    var sy = Math.round((rows - 5) - p * 13 * sc);
                    if (sy >= 0 && sy < rows) {
                        ctx.fillStyle = p < 0.45 ? "#ffe375" : "#ff6b1a";
                        ctx.fillRect(fx0 + sx, fy0 + sy, 1, 1);
                    }
                }
            }

            // 3. Pixel smoke / rain-steam puffs
            for (var k = 0; k < root._smokePuffs.length; k++) {
                var pf = root._smokePuffs[k];
                var sz = Math.max(2, Math.round(pf.size * 0.5));
                ctx.globalAlpha = Math.max(0, pf.life * (pf.steam ? 0.50 : 0.62));
                ctx.fillStyle = pf.steam ? "#c8d0d6" : "#3b3533";
                ctx.fillRect(Math.round(pf.x * 0.5 - sz * 0.5), Math.round(pf.y * 0.5 - sz * 0.5), sz, sz);
            }
            ctx.globalAlpha = 1.0;

            // 4. Wind-drifted pixel embers
            for (var emi = 0; emi < root._embers.length; emi++) {
                var em = root._embers[emi];
                ctx.globalAlpha = Math.max(0, em.life);
                ctx.fillStyle = em.hot ? "#ffe678" : "#ff6e14";
                ctx.fillRect(Math.round(em.x * 0.5), Math.round(em.y * 0.5), 1, 1);
            }
            ctx.globalAlpha = 1.0;

            // 5. Water splash bursts
            for (var si = 0; si < root._splashes.length; si++) {
                var s = root._splashes[si];
                var slx = Math.round(s.x * 0.5);
                var sly = Math.round(s.y * 0.5);
                var off = (1 - s.life) * 4;
                ctx.globalAlpha = Math.max(0, s.life);
                ctx.fillStyle = "#7ad7ff"; ctx.fillRect(Math.round(slx - 5 - off), Math.round(sly - off), 2, 2);
                ctx.fillStyle = "#c4f0ff"; ctx.fillRect(slx, Math.round(sly - 4 - off), 2, 2);
                ctx.fillStyle = "#5cbef2"; ctx.fillRect(Math.round(slx + 4 + off), Math.round(sly - off), 2, 2);
                ctx.fillStyle = "#ffffff"; ctx.fillRect(slx + 2, sly + 1, 2, 1);
            }
            ctx.globalAlpha = 1.0;

            // 6. Expanding Alarm Bell / Gong / Horn sound-wave rings
            for (var ari = 0; ari < root._alarmRings.length; ari++) {
                var rg = root._alarmRings[ari];
                if (rg.radius <= 1) continue;
                ctx.globalAlpha = Math.max(0, rg.life * 0.85);
                ctx.strokeStyle = "#ffd66b";
                ctx.lineWidth = 1.5;
                ctx.beginPath();
                ctx.arc(rg.x * 0.5, rg.y * 0.5, rg.radius * 0.5, 0, Math.PI * 2);
                ctx.stroke();
            }
            ctx.globalAlpha = 1.0;

            // 7. Lightning bolts & impact stars
            for (var li = 0; li < root._strikes.length; li++) {
                var st = root._strikes[li];
                var segs = st.segs;
                if (!segs || segs.length < 2) continue;
                ctx.globalAlpha = Math.max(0, st.life);
                ctx.lineCap = "round";
                ctx.strokeStyle = "#70c8ff"; ctx.lineWidth = 3.5;
                ctx.beginPath();
                ctx.moveTo(segs[0].x * 0.5, segs[0].y * 0.5);
                for (var sg1 = 1; sg1 < segs.length; sg1++) ctx.lineTo(segs[sg1].x * 0.5, segs[sg1].y * 0.5);
                ctx.stroke();
                ctx.strokeStyle = "#f4fbff"; ctx.lineWidth = 1.5;
                ctx.beginPath();
                ctx.moveTo(segs[0].x * 0.5, segs[0].y * 0.5);
                for (var sg2 = 1; sg2 < segs.length; sg2++) ctx.lineTo(segs[sg2].x * 0.5, segs[sg2].y * 0.5);
                ctx.stroke();
                var ix = Math.round(st.x * 0.5);
                var iy = Math.round(st.y * 0.5);
                ctx.fillStyle = "#c8f0ff"; ctx.fillRect(ix - 7, iy - 1, 14, 3); ctx.fillRect(ix - 1, iy - 5, 3, 10);
                ctx.fillStyle = "#ffffff"; ctx.fillRect(ix - 4, iy - 1, 8, 2);
            }
            ctx.globalAlpha = 1.0;

            // 8. Crisp pixel extinguish / repair progress bars
            for (var bi = 0; bi < root._fires.length; bi++) {
                var bf = root._fires[bi];
                if (!bf) continue;
                if (bf.burning) {
                    var bx0 = Math.round((bf.x - 14) * 0.5);
                    var by0 = Math.round((bf.y - 40) * 0.5);
                    ctx.fillStyle = "#1a110d"; ctx.fillRect(bx0, by0, 14, 2);
                    var fw = Math.max(0, Math.round(12 * (bf.health / Math.max(1, bf.maxHealth || 60))));
                    ctx.fillStyle = "#ff6a22"; ctx.fillRect(bx0 + 1, by0 + 1, fw, 1);
                } else if (bf.isStructure && bf.damaged) {
                    var rx0 = Math.round((bf.x - 17) * 0.5);
                    var ry0 = Math.round((bf.y - 8) * 0.5);
                    ctx.fillStyle = "#1a1510"; ctx.fillRect(rx0, ry0, 17, 3);
                    var rw = Math.max(0, Math.round(15 * Math.min(1, bf.repairProgress / Math.max(1, bf.repairDuration || 30))));
                    ctx.fillStyle = "#6ad17a"; ctx.fillRect(rx0 + 1, ry0 + 1, rw, 1);
                }
            }
        }
    }
}
