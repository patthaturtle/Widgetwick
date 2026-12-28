import QtQuick
import "../Singletons"
import "VillageConfig.js" as Config
import "VillageSimEngine.js" as SimEngine

// Unified Smite, Fire, Bucket-Brigade & Repair system shared across all realms.
// Handles lightning bolts, scorch decals, burning ground/structures, villager
// zap reactions, nearest-water bucket brigades, and 60s building repairs.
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

    // Exposed to BaseVillageScene for ground-layer scorch marks & camera shake
    property var scorchDecals: []
    property real flashOpacity: 0.0
    property real shakeX: 0.0
    property real shakeY: 0.0

    // Internal state lists (replaced cleanly on updates so Repeaters react)
    property var strikes: []
    property var fires: []
    property var splashes: []
    property var smokePuffs: []
    property var _firefighters: ({})   // vid -> { fireId, phase, timer, wx, wy, tx, ty, slot }
    property var _fleeingKids: ({})    // vid -> { fireId, tx, ty, timer }
    property var _repairers: ({})      // vid -> { fireId, phase, timer }
    property var _postFireHold: ({})   // vid -> remainingSeconds (10s return to routine)
    property int _extinguishCommentCount: 0
    property int _nextId: 1
    property int _animTick: 0

    // Curated fallback water sources per realm (combined with villager fountain spots)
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
                if (vs[i] && vs[i].fountain) {
                    addSpot(vs[i].fountain.x, vs[i].fountain.y);
                }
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
        var bestD = 1e9;
        for (var i = 0; i < spots.length; i++) {
            var d = Math.hypot(spots[i].x - tx, spots[i].y - ty);
            if (d < bestD) {
                bestD = d;
                best = spots[i];
            }
        }
        return best;
    }

    function findHitBuilding(wx, wy) {
        if (!root.dataModule || !root.dataModule.BUILDINGS) return null;
        var list = root.dataModule.BUILDINGS;
        for (var i = 0; i < list.length; i++) {
            var b = list[i];
            if (!b || !b.bounds) continue;
            var r = b.bounds;
            if (wx >= r.x1 - 10 && wx <= r.x2 + 10 && wy >= r.y1 - 24 && wy <= r.y2 + 10) {
                return b;
            }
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
        // Snap onto the realm's street/road node graph so villagers never cut through fences or walls
        if (dm.NODES && typeof dm.closestNode === "function") {
            var nid = dm.closestNode(x, y);
            var node = dm.NODES[nid];
            if (node && typeof node.x === "number" && typeof node.y === "number") {
                return { x: node.x, y: node.y };
            }
        }
        if (Array.isArray(dm.NODES) && dm.NODES.length > 0) {
            var best = dm.NODES[0];
            var bestD = 1e9;
            for (var i = 0; i < dm.NODES.length; i++) {
                var n = dm.NODES[i];
                if (!n || typeof n.x !== "number" || typeof n.y !== "number") continue;
                var d = Math.hypot(n.x - x, n.y - y);
                if (d < bestD) { bestD = d; best = n; }
            }
            if (best && typeof best.x === "number") return { x: best.x, y: best.y };
        }
        return { x: x, y: y };
    }

    function _getSafeFleeSpot(kv, fireObj) {
        // 1. Prefer the kid's own home doorstep if far enough from the fire
        if (kv.villagerData && kv.villagerData.home &&
            Math.hypot(kv.villagerData.home.x - fireObj.x, kv.villagerData.home.y - fireObj.y) >= 180) {
            return { x: kv.villagerData.home.x, y: kv.villagerData.home.y };
        }
        // 2. Otherwise pick a valid walkable node far from the fire (no cutting through fences!)
        var dm = root.dataModule;
        if (dm && dm.NODES) {
            var keys = Object.keys(dm.NODES);
            var best = null;
            var bestScore = -1e9;
            for (var i = 0; i < keys.length; i++) {
                var n = dm.NODES[keys[i]];
                if (!n || typeof n.x !== "number" || typeof n.y !== "number") continue;
                var dFire = Math.hypot(n.x - fireObj.x, n.y - fireObj.y);
                var dKid = Math.hypot(n.x - kv.currentX, n.y - kv.currentY);
                if (dFire < 180 || dFire > 460) continue;
                // Prefer safely far from fire, reasonably reachable by the kid
                var score = dFire * 0.6 - dKid * 0.5;
                if (score > bestScore) { bestScore = score; best = n; }
            }
            if (best) return { x: best.x, y: best.y };
        }
        var dx = kv.currentX - fireObj.x;
        var dy = kv.currentY - fireObj.y;
        var len = Math.max(1, Math.hypot(dx, dy));
        return _snapToWalkable(fireObj.x + (dx / len) * 240, fireObj.y + (dy / len) * 200);
    }

    function _isWater(wx, wy) {
        var dm = root.dataModule;
        if (dm) {
            if (typeof dm.isWater === "function" && dm.isWater(wx, wy)) return true;
            if (typeof dm.isWaterPoint === "function" && dm.isWaterPoint(wx, wy)) return true;
        }
        var spots = getAllWaterSpots();
        for (var i = 0; i < spots.length; i++) {
            if (Math.hypot(spots[i].x - wx, spots[i].y - wy) <= 22) return true;
        }
        return false;
    }

    function _classifySurface(wx, wy, bldg) {
        if (bldg) return "wood";
        // Check if near any farm/wheat/mill/harvest workSpot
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

    function _scareNearbyAnimals(fx, fy, radius) {
        if (!root.parent || !root.parent.children) return;
        var rad = radius || 240;
        var kids = root.parent.children;
        for (var i = 0; i < kids.length; i++) {
            var it = kids[i];
            if (!it || it === root || it.villagerData !== undefined) continue;
            if (typeof it.currentX !== "number" || typeof it.currentY !== "number") continue;
            // Only touch items that look like movable animals (have targetX/targetY or fleeFrom)
            var hasTarget = (typeof it.targetX === "number" && typeof it.targetY === "number");
            var hasFlee = (typeof it.fleeFrom === "function");
            if (!hasTarget && !hasFlee) continue;
            var dx = it.currentX - fx;
            var dy = it.currentY - fy;
            var d = Math.hypot(dx, dy);
            if (d > rad) continue;
            if (hasFlee) {
                it.fleeFrom(fx, fy);
                continue;
            }
            var len = Math.max(1, d);
            var fleeDist = 110 + Math.random() * 55;
            var tx = SimEngine.clamp(it.currentX + (dx / len) * fleeDist, 32, Config.WORLD_W - 32);
            var ty = SimEngine.clamp(it.currentY + (dy / len) * fleeDist, 36, Config.WORLD_H - 32);
            // Respect pasture/pen bounds if the animal exposes them
            if (typeof it.minX === "number" && typeof it.maxX === "number") tx = SimEngine.clamp(tx, it.minX, it.maxX);
            if (typeof it.minY === "number" && typeof it.maxY === "number") ty = SimEngine.clamp(ty, it.minY, it.maxY);
            it.targetX = tx;
            it.targetY = ty;
            if (typeof it.isMoving === "boolean") it.isMoving = true;
        }
    }

    function _releaseAfterPostFire(vid, v) {
        if (!vid || !v) return;
        v.bucketState = "";
        v.taskOverrideUntilMs = Date.now() + 12000;
        var pm = Object.assign({}, root._postFireHold);
        pm[vid] = 10.0;
        root._postFireHold = pm;
    }

    function _onFireExtinguished(fireObj, speakerV) {
        _spawnSmoke(fireObj.x, fireObj.y - 8, 5);
        if (root._extinguishCommentCount < 2 && speakerV && root.showBubbles && root.bubbleItem) {
            var lines = [
                "Phew, that was close! Fire's out.",
                "Good bucket work, everyone — we got it!",
                "Whew... glad that didn't burn the whole place down."
            ];
            var line = lines[root._extinguishCommentCount % lines.length];
            root._extinguishCommentCount++;
            root.bubbleItem.show(
                speakerV.villagerData.name,
                speakerV.villagerData.role || "Villager",
                line,
                speakerV.currentX,
                speakerV.currentY,
                3400
            );
        }
        if (fireObj.isStructure) {
            _assignRepairer(fireObj);
        }
    }

    function _findHitBuildingOrNull(wx, wy) { return findHitBuilding(wx, wy); }

    function _getApproachPoint(fireObj, angleIdx) {
        if (fireObj.isStructure) {
            if (fireObj.doorstep && typeof fireObj.doorstep.x === "number") {
                return { x: fireObj.doorstep.x, y: fireObj.doorstep.y };
            }
            if (fireObj.bounds) {
                var b = fireObj.bounds;
                var bx = (fireObj.doorX !== undefined) ? fireObj.doorX : ((b.x1 + b.x2) * 0.5);
                return _snapToWalkable(bx, b.y2 + 16);
            }
        }
        return _snapToWalkable(fireObj.x, fireObj.y);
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

    function _syncScorchDecals() {
        var decals = [];
        for (var i = 0; i < root.fires.length; i++) {
            var f = root.fires[i];
            if (f.sootAlpha > 0.02) {
                decals.push({
                    id: f.id,
                    x: f.x,
                    y: f.y,
                    w: f.isStructure ? Math.max(46, Math.min(110, f.decalW)) : 34,
                    h: f.isStructure ? Math.max(26, Math.min(64, f.decalH)) : 20,
                    alpha: f.sootAlpha
                });
            }
        }
        root.scorchDecals = decals;
    }

    function _spawnSmoke(px, py, count) {
        var list = root.smokePuffs.slice();
        var n = count || 1;
        for (var i = 0; i < n; i++) {
            list.push({
                id: root._nextId++,
                x: px + (Math.random() - 0.5) * 18,
                y: py - 4 - Math.random() * 8,
                vy: 12 + Math.random() * 14,
                vx: (Math.random() - 0.5) * 8,
                life: 1.0,
                size: 5 + Math.floor(Math.random() * 6)
            });
        }
        if (list.length > 48) list.splice(0, list.length - 48);
        root.smokePuffs = list;
    }

    function _spawnSplash(px, py) {
        var list = root.splashes.slice();
        list.push({
            id: root._nextId++,
            x: px,
            y: py,
            life: 1.0
        });
        root.splashes = list;
    }

    function _clearVillagerTask(vid) {
        if (!root.sceneRoot || typeof root.sceneRoot.getVillagerItem !== "function") return;
        var v = root.sceneRoot.getVillagerItem(vid);
        if (v) {
            v.bucketState = "";
            v.isRepairing = false;
        }
    }

    function _assignFirefighters(fireObj) {
        var items = _allVillagerItems();
        var adults = [];
        var kids = [];
        for (var i = 0; i < items.length; i++) {
            var v = items[i];
            var vid = v.villagerData.id;
            if (v.isSleeping || v.isZapped || v.isPossessed || v.isDragging || v.inBoat || v.isSwimming) continue;
            var d = Math.hypot(v.currentX - fireObj.x, v.currentY - fireObj.y);
            if (v.villagerData.isChild) {
                if (d <= 420 && !root._fleeingKids[vid]) kids.push({ v: v, vid: vid, d: d });
            } else {
                if (!root._firefighters[vid] && !root._repairers[vid]) adults.push({ v: v, vid: vid, d: d });
            }
        }

        // Kids flee away from the fire to safety!
        if (kids.length > 0) {
            var fkMap = Object.assign({}, root._fleeingKids);
            for (var ki = 0; ki < kids.length; ki++) {
                var kc = kids[ki];
                var kv = kc.v;
                var safe = _getSafeFleeSpot(kv, fireObj);
                var safeX = safe.x;
                var safeY = safe.y;
                kv.taskOverrideUntilMs = Date.now() + 25000;
                kv.bucketState = "";
                kv.isRepairing = false;
                kv.showEmote("alert", 3000);
                kv.navigateTo(safeX, safeY, 0, 66);
                fkMap[kc.vid] = { fireId: fireObj.id, tx: safeX, ty: safeY, timer: 14.0 };
            }
            root._fleeingKids = fkMap;
        }

        // Adults rush to the closest water source for the bucket brigade!
        adults.sort(function(a, b) { return a.d - b.d; });
        var maxFF = 5;
        var currentFF = 0;
        var ffKeys = Object.keys(root._firefighters);
        for (var fi = 0; fi < ffKeys.length; fi++) {
            if (root._firefighters[ffKeys[fi]].fireId === fireObj.id) currentFF++;
        }
        var need = Math.max(0, maxFF - currentFF);
        var ffMap = Object.assign({}, root._firefighters);
        var assigned = 0;
        var firstAssigned = null;
        for (var k = 0; k < adults.length && assigned < need; k++) {
            if (currentFF + assigned > 0 && adults[k].d > 620) break;
            var c = adults[k];
            var ws = findClosestWaterSpot(c.v.currentX, c.v.currentY);
            var app = _getApproachPoint(fireObj, currentFF + assigned);
            c.v.taskOverrideUntilMs = Date.now() + 90000;
            c.v.bucketState = "empty";
            c.v.isRepairing = false;
            c.v.showEmote("alert", 2600);
            c.v.navigateTo(ws.x, ws.y, 0, 60);
            ffMap[c.vid] = {
                fireId: fireObj.id,
                phase: "to_water",
                timer: 0,
                wx: ws.x,
                wy: ws.y,
                tx: app.x,
                ty: app.y,
                slot: currentFF + assigned
            };
            if (!firstAssigned) firstAssigned = c.v;
            assigned++;
        }
        root._firefighters = ffMap;

        if (firstAssigned && root.showBubbles && root.bubbleItem) {
            var bn = (fireObj.buildingName && fireObj.buildingName !== "Structure") ? fireObj.buildingName : "";
            var alarmLines = bn
                ? ["Fire at " + bn + "! Grab buckets!", "Quick, " + bn + " is burning! Get water!", "To the water! " + bn + " caught fire!"]
                : ["Fire! Quick, grab buckets!", "Get water—we've got a fire!", "To the water! Hurry!"];
            root.bubbleItem.show(
                firstAssigned.villagerData.name,
                firstAssigned.villagerData.role || "Villager",
                alarmLines[Math.floor(Math.random() * alarmLines.length)],
                firstAssigned.currentX,
                firstAssigned.currentY,
                3400
            );
        } else if (kids.length > 0 && root.showBubbles && root.bubbleItem) {
            var kv0 = kids[0].v;
            root.bubbleItem.show(
                kv0.villagerData.name,
                kv0.villagerData.role || "Child",
                "Fire! Run away!",
                kv0.currentX,
                kv0.currentY,
                2800
            );
        }
    }

    // Curated craftsmen/builders per realm — ONLY these roles may repair damaged structures!
    function _craftsmanRolesForBiome() {
        var b = root.biomeId;
        if (b === "main") return [
            "blacksmith", "carpenter", "felyne carpenter assistant", "craftsman",
            "woodcarver", "woodland tinker", "clockmaker", "lumberjack", "potter"
        ];
        if (b === "elven") return [
            "master jewelsmith", "star-lantern keeper", "silvan weaver"
        ];
        if (b === "undercanopy") return [
            "goblin salvage forger", "goblin scrap-tinkerer", "lynx hearth-smith", "mycelin root-tinker"
        ];
        if (b === "duskhollow") return [
            "master carpenter", "master night-smith", "bellows & quench-keeper",
            "cooper & cider brewer", "gorge woodcutter", "dock ferryman & net-wright"
        ];
        if (b === "kragdur") return [
            "master blacksmith & clan elder", "toolsmith & minecart wright",
            "high stonecutter & rune-mason", "stone-arch engraver",
            "ore-cart track foreman", "goblin cart-track tinker",
            "goblin cave-shoring helper", "waterwheel stamp-mill engineer",
            "bellows & ingot-pourer"
        ];
        if (b === "vilewick") return [
            "dungeon blacksmith", "trap engineer", "spring calibrator"
        ];
        if (b === "mrglmire") return [
            "master plankwright", "master outrigger canoewright",
            "kelp-rope bridge lasher", "coral-spear armorer",
            "shipwreck salvage quartermaster"
        ];
        return ["blacksmith", "carpenter", "craftsman"];
    }

    function _isCraftsman(v) {
        if (!v || !v.villagerData || v.villagerData.isChild) return false;
        var role = String(v.villagerData.role || "").toLowerCase().trim();
        var allowed = _craftsmanRolesForBiome();
        return allowed.indexOf(role) >= 0;
    }

    function _findNearestRepairer(fireObj) {
        var items = _allVillagerItems();
        var best = null;
        var bestD = 1e9;
        for (var i = 0; i < items.length; i++) {
            var v = items[i];
            var vid = v.villagerData.id;
            if (v.isSleeping || v.isZapped || v.isPossessed || v.isDragging || v.inBoat || v.isSwimming) continue;
            if (!_isCraftsman(v)) continue;
            if (root._firefighters[vid] || root._repairers[vid]) continue;
            var d = Math.hypot(v.currentX - fireObj.x, v.currentY - fireObj.y);
            if (d < bestD) {
                bestD = d;
                best = v;
            }
        }
        return best;
    }

    function _assignRepairer(fireObj) {
        if (!fireObj.isStructure || !fireObj.damaged || fireObj.burning) return;
        if (fireObj.assignedRepairerId && root._repairers[fireObj.assignedRepairerId]) return;
        var v = _findNearestRepairer(fireObj);
        if (!v) return;
        var vid = v.villagerData.id;
        var app = _getApproachPoint(fireObj, 1);
        v.taskOverrideUntilMs = Date.now() + 90000;
        v.bucketState = "";
        v.isRepairing = false;
        v.showEmote("repair", 2600);
        v.navigateTo(app.x, app.y, 3, 44);
        var rm = Object.assign({}, root._repairers);
        rm[vid] = { fireId: fireObj.id, phase: "to_repair", timer: 0, tx: app.x, ty: app.y };
        root._repairers = rm;
        fireObj.assignedRepairerId = vid;

        if (root.showBubbles && root.bubbleItem) {
            var rName = (fireObj.buildingName && fireObj.buildingName !== "Structure") ? fireObj.buildingName : "the place";
            var startLines = [
                "Grabbing my hammer—I'll patch up " + rName + ".",
                "Looks like a few scorched boards. I'm on it!",
                "Leave " + rName + " to me. Just needs fresh timber.",
                "What a mess... give me a minute with the tools.",
                "Good thing the soot washes off. Time to fix this up!"
            ];
            root.bubbleItem.show(
                v.villagerData.name,
                v.villagerData.role || "Villager",
                startLines[Math.floor(Math.random() * startLines.length)],
                v.currentX,
                v.currentY,
                3400
            );
        }
    }

    function _findFireById(fid) {
        for (var i = 0; i < root.fires.length; i++) {
            if (root.fires[i].id === fid) return root.fires[i];
        }
        return null;
    }

    // Public entry point called when user clicks in smite mode
    function triggerSmite(wx, wy) {
        var x = SimEngine.clamp(wx, 18, Config.WORLD_W - 18);
        var y = SimEngine.clamp(wy, 24, Config.WORLD_H - 18);

        // 1. Spawn lightning bolt visual
        var seed = Math.random() * 1000;
        var segs = [];
        var topY = Math.max(0, y - 260);
        var steps = 9;
        for (var s = 0; s <= steps; s++) {
            var t = s / steps;
            var px = x + (s === 0 || s === steps ? 0 : (Math.sin(seed + s * 2.7) * 18 * (1 - t * 0.45) + (Math.random() - 0.5) * 14));
            var py = topY + (y - topY) * t;
            segs.push({ x: px, y: py });
        }
        var st = root.strikes.slice();
        st.push({ id: root._nextId++, x: x, y: y, life: 1.0, segs: segs });
        root.strikes = st;

        // 2. Flash & camera micro-shake
        root.flashOpacity = 0.72;
        root.shakeX = (Math.random() - 0.5) * 10;
        root.shakeY = (Math.random() - 0.5) * 8;
        shakeResetTimer.restart();
        _spawnSmoke(x, y, 5);

        // 3. Check direct & nearby villager hits
        var items = _allVillagerItems();
        var zappedAny = false;
        for (var i = 0; i < items.length; i++) {
            var v = items[i];
            var vid = v.villagerData.id;
            var dx = v.currentX - x;
            var dy = (v.currentY - 12) - y;
            var dist = Math.hypot(dx, dy);
            if (dist <= 30) {
                zappedAny = true;
                v.triggerZap(2800);
                // Cancel any bucket/repair assignment if zapped
                if (root._firefighters[vid]) {
                    var ffm = Object.assign({}, root._firefighters);
                    delete ffm[vid];
                    root._firefighters = ffm;
                    v.bucketState = "";
                }
                if (root._repairers[vid]) {
                    var rm = Object.assign({}, root._repairers);
                    delete rm[vid];
                    root._repairers = rm;
                    v.isRepairing = false;
                }
                if (root.showBubbles && root.bubbleItem) {
                    var lines = ["YOWCH! My eyebrows!", "ZAP! What was that?!", "By the sky—I'm toasted!", "Bzzzt! Ow!"];
                    root.bubbleItem.show(
                        v.villagerData.name,
                        v.villagerData.role || "Villager",
                        lines[Math.floor(Math.random() * lines.length)],
                        v.currentX,
                        v.currentY,
                        3000
                    );
                }
            } else if (dist <= 130 && !v.isSleeping && !v.isPossessed && !v.isDragging) {
                v.faceTowards(x, y);
                v.showEmote("alert", 2400);
            }
        }

        // 4. Water hits create a splash & steam hiss — never fire or dark soot!
        if (_isWater(x, y) && !findHitBuilding(x, y)) {
            _spawnSplash(x, y - 4);
            _spawnSmoke(x, y - 8, 4);
            return;
        }

        // 5. Spawn scorch + fire (building/structure if hit, otherwise ground patch)
        var bldg = findHitBuilding(x, y);
        var fireList = root.fires.slice();
        // Avoid stacking duplicate fires on the exact same building
        var existing = null;
        for (var fi = 0; fi < fireList.length; fi++) {
            var ef = fireList[fi];
            if (bldg && ef.isStructure && ef.buildingName === (bldg.name || bldg.label || "")) {
                existing = ef;
                break;
            }
            if (!bldg && Math.hypot(ef.x - x, ef.y - y) < 28) {
                existing = ef;
                break;
            }
        }

        if (existing) {
            existing.burning = true;
            existing.health = existing.maxHealth || 100;
            existing.damaged = true;
            existing.sootAlpha = 0.85;
            existing.repairProgress = 0;
            existing.spreadTimer = 0;
            existing.regrowTimer = 0;
            root._extinguishCommentCount = 0;
            root.fires = fireList;
            _syncScorchDecals();
            _scareNearbyAnimals(x, y, 250);
            _assignFirefighters(existing);
        } else {
            var isStruct = !!bldg;
            var surface = _classifySurface(x, y, bldg);
            var decalW = isStruct ? Math.max(46, bldg.bounds.x2 - bldg.bounds.x1) : 34;
            var decalH = isStruct ? Math.max(26, (bldg.bounds.y2 - bldg.bounds.y1) * 0.75) : 20;
            var newFire = {
                id: root._nextId++,
                x: x,
                y: y,
                surface: surface,
                isStructure: isStruct,
                buildingName: isStruct ? (bldg.name || bldg.label || "Structure") : "",
                bounds: isStruct ? bldg.bounds : null,
                doorX: isStruct ? bldg.doorX : x,
                doorstep: (isStruct && bldg.doorstep) ? bldg.doorstep : null,
                decalW: decalW,
                decalH: decalH,
                burning: !zappedAny || isStruct,
                health: isStruct ? 100 : 75,
                maxHealth: isStruct ? 100 : 75,
                damaged: true,
                sootAlpha: 0.78,
                repairProgress: 0,
                repairDuration: 60.0,
                spreadTimer: 0,
                spreadInterval: (surface === "wood") ? 10.0 : 5.0,
                spreadCount: 0,
                regrowTimer: 0,
                regrowDelay: 150.0,
                assignedRepairerId: ""
            };
            fireList.push(newFire);
            if (fireList.length > 14) fireList.shift();
            root._extinguishCommentCount = 0;
            root.fires = fireList;
            _syncScorchDecals();
            if (newFire.burning) {
                _scareNearbyAnimals(x, y, 250);
                _assignFirefighters(newFire);
            }
        }
    }

    Timer {
        id: shakeResetTimer
        interval: 90
        repeat: true
        property int count: 0
        onTriggered: {
            count++;
            if (count >= 3) {
                root.shakeX = 0;
                root.shakeY = 0;
                count = 0;
                stop();
            } else {
                root.shakeX = (Math.random() - 0.5) * (6 - count * 2);
                root.shakeY = (Math.random() - 0.5) * (5 - count * 2);
            }
        }
    }

    // Fast visual animation timer (bolts, flash, splashes, smoke, flames)
    Timer {
        interval: 60
        running: root.simRunning && (root.strikes.length > 0 || root.fires.length > 0 || root.splashes.length > 0 || root.smokePuffs.length > 0 || root.flashOpacity > 0.01)
        repeat: true
        onTriggered: {
            root._animTick++;
            if (root.flashOpacity > 0.01) {
                root.flashOpacity = Math.max(0.0, root.flashOpacity - 0.14);
            }
            if (root.strikes.length > 0) {
                var st = [];
                for (var i = 0; i < root.strikes.length; i++) {
                    var s = root.strikes[i];
                    s.life -= 0.16;
                    if (s.life > 0) st.push(s);
                }
                root.strikes = st;
            }
            if (root.splashes.length > 0) {
                var sp = [];
                for (var j = 0; j < root.splashes.length; j++) {
                    var p = root.splashes[j];
                    p.life -= 0.12;
                    if (p.life > 0) sp.push(p);
                }
                root.splashes = sp;
            }
            if (root.smokePuffs.length > 0) {
                var sm = [];
                for (var k = 0; k < root.smokePuffs.length; k++) {
                    var pf = root.smokePuffs[k];
                    pf.y -= pf.vy * 0.06;
                    pf.x += pf.vx * 0.06;
                    pf.life -= 0.035;
                    if (pf.life > 0) sm.push(pf);
                }
                root.smokePuffs = sm;
            }
            // Emit ambient smoke over burning or damaged structures
            if (root._animTick % 5 === 0) {
                for (var fi = 0; fi < root.fires.length; fi++) {
                    var f = root.fires[fi];
                    if (f.burning) {
                        _spawnSmoke(f.x, f.y - 10, 1);
                    } else if (f.isStructure && f.damaged && Math.random() < 0.35) {
                        _spawnSmoke(f.x, f.y - 6, 1);
                    }
                }
            }
        }
    }

    // Gameplay simulation timer (bucket brigade, rain extinguishing, 60s repairs)
    Timer {
        interval: 250
        running: root.simRunning && (root.fires.length > 0 || Object.keys(root._postFireHold).length > 0)
        repeat: true
        onTriggered: {
            var dt = 0.25;
            var changed = false;
            var decalDirty = false;
            var fireList = root.fires.slice();
            var toSpread = [];

            // 1. Update active fires (rain, spreading, soot persistence & regrowth)
            for (var i = fireList.length - 1; i >= 0; i--) {
                var f = fireList[i];
                if (f.burning) {
                    if (root.isRaining) {
                        f.health -= 2.2 * dt;
                        if (f.health <= 0) {
                            f.health = 0;
                            f.burning = false;
                            changed = true;
                            _onFireExtinguished(f, null);
                            continue;
                        }
                    }
                    // Fire spreading: 5s on grass/wheat, 10s on wood/structures
                    if (fireList.length + toSpread.length < 14 && (f.spreadCount || 0) < 2) {
                        f.spreadTimer = (f.spreadTimer || 0) + dt;
                        if (f.spreadTimer >= (f.spreadInterval || 5.0)) {
                            f.spreadTimer = 0;
                            f.spreadCount = (f.spreadCount || 0) + 1;
                            toSpread.push(f);
                        }
                    }
                } else if (!f.isStructure) {
                    // Grass/wheat: stay dark soot for ~2.5 min (150s), then regrow cleanly
                    f.regrowTimer = (f.regrowTimer || 0) + dt;
                    if (f.regrowTimer >= (f.regrowDelay || 150.0)) {
                        f.sootAlpha -= 0.03 * dt;
                        decalDirty = true;
                        if (f.sootAlpha <= 0.02) {
                            fireList.splice(i, 1);
                            changed = true;
                        }
                    }
                }
                // Structures stay marked with dark soot until repaired (only on structures!)
                if (!f.burning && f.isStructure && f.damaged) {
                    if (!f.assignedRepairerId || !root._repairers[f.assignedRepairerId]) {
                        _assignRepairer(f);
                    }
                }
            }

            // 1b. Spawn newly spread fire patches
            for (var spIdx = 0; spIdx < toSpread.length && fireList.length < 14; spIdx++) {
                var src = toSpread[spIdx];
                var ang = Math.random() * Math.PI * 2;
                var distS = (src.surface === "wood") ? (40 + Math.random() * 14) : (28 + Math.random() * 16);
                var nx = SimEngine.clamp(src.x + Math.cos(ang) * distS, 28, Config.WORLD_W - 28);
                var ny = SimEngine.clamp(src.y + Math.sin(ang) * distS, 32, Config.WORLD_H - 28);
                if (_isWater(nx, ny) && !findHitBuilding(nx, ny)) continue;
                var overlap = false;
                for (var oi = 0; oi < fireList.length; oi++) {
                    if (Math.hypot(fireList[oi].x - nx, fireList[oi].y - ny) < 22) { overlap = true; break; }
                }
                if (overlap) continue;
                var nBldg = findHitBuilding(nx, ny);
                var nStruct = !!nBldg;
                var nSurf = _classifySurface(nx, ny, nBldg);
                var spreadFire = {
                    id: root._nextId++,
                    x: nx,
                    y: ny,
                    surface: nSurf,
                    isStructure: nStruct,
                    buildingName: nStruct ? (nBldg.name || nBldg.label || "Structure") : "",
                    bounds: nStruct ? nBldg.bounds : null,
                    doorX: nStruct ? nBldg.doorX : nx,
                    doorstep: (nStruct && nBldg.doorstep) ? nBldg.doorstep : null,
                    decalW: nStruct ? Math.max(46, nBldg.bounds.x2 - nBldg.bounds.x1) : 32,
                    decalH: nStruct ? Math.max(26, (nBldg.bounds.y2 - nBldg.bounds.y1) * 0.75) : 18,
                    burning: true,
                    health: nStruct ? 90 : 60,
                    maxHealth: nStruct ? 90 : 60,
                    damaged: true,
                    sootAlpha: 0.76,
                    repairProgress: 0,
                    repairDuration: 60.0,
                    spreadTimer: 0,
                    spreadInterval: (nSurf === "wood") ? 10.0 : 5.0,
                    spreadCount: (src.spreadCount || 1),
                    regrowTimer: 0,
                    regrowDelay: 150.0,
                    assignedRepairerId: ""
                };
                fireList.push(spreadFire);
                _scareNearbyAnimals(nx, ny, 200);
                _assignFirefighters(spreadFire);
                changed = true;
                decalDirty = true;
            }

            // 1c. Release villagers 10 seconds after fire extinguishes back to daily routine
            var pm = Object.assign({}, root._postFireHold);
            var pmKeys = Object.keys(pm);
            for (var pmi = 0; pmi < pmKeys.length; pmi++) {
                var pvid = pmKeys[pmi];
                pm[pvid] -= dt;
                if (pm[pvid] <= 0) {
                    var pv = (root.sceneRoot && typeof root.sceneRoot.getVillagerItem === "function")
                        ? root.sceneRoot.getVillagerItem(pvid) : null;
                    if (pv) {
                        pv.bucketState = "";
                        pv.taskOverrideUntilMs = 0;
                    }
                    delete pm[pvid];
                }
            }
            root._postFireHold = pm;

            // 2. Advance fleeing kids
            var fkMap = Object.assign({}, root._fleeingKids);
            var fkKeys = Object.keys(fkMap);
            for (var kfi = 0; kfi < fkKeys.length; kfi++) {
                var kvid = fkKeys[kfi];
                var kjob = fkMap[kvid];
                var kv = (root.sceneRoot && typeof root.sceneRoot.getVillagerItem === "function")
                    ? root.sceneRoot.getVillagerItem(kvid) : null;
                var kFire = null;
                for (var kti = 0; kti < fireList.length; kti++) {
                    if (fireList[kti].id === kjob.fireId) { kFire = fireList[kti]; break; }
                }
                if (!kv || kv.isZapped || kv.isAway) {
                    delete fkMap[kvid];
                    continue;
                }
                kjob.timer -= dt;
                var distSafe = Math.hypot(kv.currentX - kjob.tx, kv.currentY - kjob.ty);
                if (kFire && kFire.burning && distSafe > 24 && !kv.isMoving) {
                    kv.navigateTo(kjob.tx, kjob.ty, 0, 66);
                }
                if ((!kFire || !kFire.burning) && (distSafe <= 28 || kjob.timer <= 0)) {
                    kv.taskOverrideUntilMs = 0;
                    delete fkMap[kvid];
                } else if (kjob.timer <= 0) {
                    kv.taskOverrideUntilMs = 0;
                    delete fkMap[kvid];
                } else {
                    kv.taskOverrideUntilMs = Date.now() + 8000;
                }
            }
            root._fleeingKids = fkMap;

            // 2b. Advance firefighters (bucket brigade state machine)
            var ffMap = Object.assign({}, root._firefighters);
            var ffKeys = Object.keys(ffMap);
            for (var fk = 0; fk < ffKeys.length; fk++) {
                var vid = ffKeys[fk];
                var job = ffMap[vid];
                var v = (root.sceneRoot && typeof root.sceneRoot.getVillagerItem === "function")
                    ? root.sceneRoot.getVillagerItem(vid) : null;
                var targetFire = null;
                for (var tf = 0; tf < fireList.length; tf++) {
                    if (fireList[tf].id === job.fireId) { targetFire = fireList[tf]; break; }
                }
                if (!v || v.isZapped || v.isAway || !targetFire || !targetFire.burning) {
                    if (v) {
                        if (targetFire && !targetFire.burning) _releaseAfterPostFire(vid, v);
                        else { v.bucketState = ""; v.taskOverrideUntilMs = 0; }
                    }
                    delete ffMap[vid];
                    continue;
                }
                v.taskOverrideUntilMs = Date.now() + 15000;
                if (job.phase === "to_water") {
                    var dw = Math.hypot(v.currentX - job.wx, v.currentY - job.wy);
                    if (dw <= 44 || (!v.isMoving && dw <= 95)) {
                        job.phase = "filling";
                        job.timer = 0.85;
                        v.faceTowards(job.wx, job.wy);
                    } else if (!v.isMoving) {
                        v.navigateTo(job.wx, job.wy, 0, 60);
                    }
                } else if (job.phase === "filling") {
                    job.timer -= dt;
                    if (job.timer <= 0) {
                        v.bucketState = "full";
                        job.phase = "to_fire";
                        var app = _getApproachPoint(targetFire, job.slot);
                        job.tx = app.x;
                        job.ty = app.y;
                        v.navigateTo(app.x, app.y, 3, 56);
                    }
                } else if (job.phase === "to_fire") {
                    var df = Math.hypot(v.currentX - job.tx, v.currentY - job.ty);
                    if (df <= 52 || (!v.isMoving && df <= 120)) {
                        job.phase = "throwing";
                        job.timer = 0.45;
                        v.faceTowards(targetFire.x, targetFire.y);
                        _spawnSplash(targetFire.x, targetFire.y - 6);
                        _spawnSmoke(targetFire.x, targetFire.y - 10, 2);
                        targetFire.health = Math.max(0, targetFire.health - 28);
                        v.bucketState = "empty";
                        changed = true;
                        if (targetFire.health <= 0) {
                            targetFire.burning = false;
                            _onFireExtinguished(targetFire, v);
                        }
                    } else if (!v.isMoving) {
                        v.navigateTo(job.tx, job.ty, 3, 56);
                    }
                } else if (job.phase === "throwing") {
                    job.timer -= dt;
                    if (job.timer <= 0) {
                        if (targetFire.burning) {
                            var ws = findClosestWaterSpot(v.currentX, v.currentY);
                            job.wx = ws.x;
                            job.wy = ws.y;
                            job.phase = "to_water";
                            v.navigateTo(ws.x, ws.y, 0, 60);
                        } else {
                            v.showEmote("wave", 1600);
                            _releaseAfterPostFire(vid, v);
                            delete ffMap[vid];
                        }
                    }
                }
            }
            root._firefighters = ffMap;

            // 3. Advance structure repairs (60 seconds per damaged piece)
            var rm = Object.assign({}, root._repairers);
            var rmKeys = Object.keys(rm);
            for (var rk = 0; rk < rmKeys.length; rk++) {
                var rvid = rmKeys[rk];
                var rjob = rm[rvid];
                var rv = (root.sceneRoot && typeof root.sceneRoot.getVillagerItem === "function")
                    ? root.sceneRoot.getVillagerItem(rvid) : null;
                var rFire = null;
                for (var rfi = 0; rfi < fireList.length; rfi++) {
                    if (fireList[rfi].id === rjob.fireId) { rFire = fireList[rfi]; break; }
                }
                if (!rv || rv.isZapped || rv.isAway || !rFire || !rFire.damaged || rFire.burning) {
                    if (rv) { rv.isRepairing = false; rv.taskOverrideUntilMs = 0; }
                    if (rFire && rFire.assignedRepairerId === rvid) rFire.assignedRepairerId = "";
                    delete rm[rvid];
                    continue;
                }
                rv.taskOverrideUntilMs = Date.now() + 15000;
                if (rjob.phase === "to_repair") {
                    if (Math.hypot(rv.currentX - rjob.tx, rv.currentY - rjob.ty) <= 38 || !rv.isMoving) {
                        rjob.phase = "repairing";
                        rv.isRepairing = true;
                        rv.faceTowards(rFire.x, rFire.y);
                        rv.showEmote("repair", 2200);
                    }
                } else if (rjob.phase === "repairing") {
                    rFire.repairProgress += dt;
                    rFire.sootAlpha = Math.max(0.0, 0.78 * (1.0 - rFire.repairProgress / rFire.repairDuration));
                    decalDirty = true;
                    changed = true;
                    if (root._animTick % 12 === 0) {
                        rv.showEmote("repair", 1400);
                    }
                    if (rFire.repairProgress >= rFire.repairDuration) {
                        rFire.damaged = false;
                        rFire.sootAlpha = 0;
                        rv.isRepairing = false;
                        rv.taskOverrideUntilMs = 0;
                        rv.showEmote("heart", 2200);
                        if (root.showBubbles && root.bubbleItem) {
                            var dName = (rFire.buildingName && rFire.buildingName !== "Structure") ? rFire.buildingName : "it";
                            var doneLines = [
                                "There—hardly a scorch mark left!",
                                "Fresh planks, tight nails. That'll hold.",
                                "All patched up. Better than before!",
                                "Done! Hopefully the sky takes a break now.",
                                "All set. Good as new—I kept " + dName + " standing!"
                            ];
                            root.bubbleItem.show(
                                rv.villagerData.name,
                                rv.villagerData.role || "Villager",
                                doneLines[Math.floor(Math.random() * doneLines.length)],
                                rv.currentX,
                                rv.currentY,
                                3200
                            );
                        }
                        var idx = fireList.indexOf(rFire);
                        if (idx >= 0) fireList.splice(idx, 1);
                        delete rm[rvid];
                    }
                }
            }
            root._repairers = rm;

            if (changed) root.fires = fireList;
            if (decalDirty || changed) _syncScorchDecals();
        }
    }

    // ── Lightning Bolt Visuals ──
    Repeater {
        model: root.strikes
        Canvas {
            required property var modelData
            anchors.fill: parent
            opacity: modelData.life
            onPaint: {
                var ctx = getContext("2d");
                ctx.clearRect(0, 0, width, height);
                var segs = modelData.segs;
                if (!segs || segs.length < 2) return;
                // Outer electric cyan glow
                ctx.strokeStyle = "#70c8ff";
                ctx.lineWidth = 7;
                ctx.lineCap = "round";
                ctx.beginPath();
                ctx.moveTo(segs[0].x, segs[0].y);
                for (var i = 1; i < segs.length; i++) ctx.lineTo(segs[i].x, segs[i].y);
                ctx.stroke();
                // Bright white core
                ctx.strokeStyle = "#f4fbff";
                ctx.lineWidth = 3;
                ctx.beginPath();
                ctx.moveTo(segs[0].x, segs[0].y);
                for (var j = 1; j < segs.length; j++) ctx.lineTo(segs[j].x, segs[j].y);
                ctx.stroke();
                // Impact star ring
                var ex = modelData.x;
                var ey = modelData.y;
                ctx.fillStyle = "#c8f0ff";
                ctx.fillRect(ex - 14, ey - 3, 28, 6);
                ctx.fillRect(ex - 3, ey - 10, 6, 20);
                ctx.fillStyle = "#ffffff";
                ctx.fillRect(ex - 8, ey - 2, 16, 4);
            }
            Component.onCompleted: requestPaint()
        }
    }

    // ── Active Fires & Damaged Structure Progress Bars ──
    Repeater {
        model: root.fires
        Item {
            required property var modelData
            x: Math.round(modelData.x - 24)
            y: Math.round(modelData.y - 36)
            width: 48
            height: 44

            // Animated crisp pixel-grid multi-tongue fire
            Canvas {
                id: flameCanvas
                visible: modelData.burning
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 2
                width: 48
                height: 44
                property int animTick: root._animTick
                property real intensity: Math.max(0.35, Math.min(1.0, modelData.health / Math.max(1, modelData.maxHealth)))
                onAnimTickChanged: if (visible) requestPaint()
                onPaint: {
                    var ctx = getContext("2d");
                    ctx.clearRect(0, 0, width, height);
                    var t = animTick * 0.65 + (modelData.id || 1) * 1.9;
                    var px = 2;
                    var cols = Math.floor(width / px);
                    var rows = Math.floor(height / px);
                    var sc = intensity;
                    // Base flickering embers bed
                    for (var ex = 6; ex < cols - 6; ex++) {
                        if (((ex + animTick) % 3) === 0) continue;
                        ctx.fillStyle = ((ex + animTick) % 2 === 0) ? "#ff6e14" : "#8f1d0e";
                        ctx.fillRect(ex * px, (rows - 2) * px, px, px);
                    }
                    // Three dancing flame tongues (left, center tall, right)
                    var tongues = [
                        { cx: 8.5,  baseW: 3.6 * sc, h: (10 + Math.sin(t * 1.7) * 2.8) * sc, sway: Math.sin(t * 1.3) * 1.6 },
                        { cx: 12.0, baseW: 4.8 * sc, h: (15 + Math.cos(t * 1.4) * 3.4) * sc, sway: Math.cos(t * 1.1) * 1.8 },
                        { cx: 15.5, baseW: 3.4 * sc, h: (9.5 + Math.sin(t * 2.1 + 1.2) * 2.5) * sc, sway: Math.sin(t * 1.6 + 0.7) * 1.4 }
                    ];
                    for (var gy = rows - 2; gy >= 0; gy--) {
                        var hFromBase = (rows - 2) - gy;
                        for (var gx = 0; gx < cols; gx++) {
                            var bestHeat = 0;
                            for (var ti = 0; ti < tongues.length; ti++) {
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
                                if (bestHeat > 0.62) ctx.fillStyle = "#fff4b8";
                                else if (bestHeat > 0.40) ctx.fillStyle = "#ffae24";
                                else if (bestHeat > 0.22) ctx.fillStyle = "#e85614";
                                else ctx.fillStyle = "#9e1e0e";
                                ctx.fillRect(gx * px, gy * px, px, px);
                            }
                        }
                    }
                    // Detached rising pixel ember sparks
                    for (var sp = 0; sp < 4; sp++) {
                        var p = ((animTick * 0.14 + sp * 0.27 + (modelData.id || 1) * 0.11) % 1.0);
                        var sx = Math.round(8 + sp * 2.7 + Math.sin(t + sp * 2.1) * 2.2);
                        var sy = Math.round((rows - 5) - p * 14 * sc);
                        if (sy >= 0 && sy < rows) {
                            ctx.fillStyle = p < 0.45 ? "#ffe375" : "#ff6b1a";
                            ctx.fillRect(sx * px, sy * px, px, px);
                        }
                    }
                }
                Component.onCompleted: requestPaint()
            }

            // Fire extinguish progress bar (shown while burning)
            Rectangle {
                visible: modelData.burning
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.top: parent.top
                anchors.topMargin: -4
                width: 28
                height: 4
                color: "#cc1a110d"
                border.width: 1
                border.color: "#7a3b1e"
                Rectangle {
                    x: 1; y: 1
                    height: 2
                    width: Math.max(0, Math.round(26 * (modelData.health / Math.max(1, modelData.maxHealth))))
                    color: "#ff6a22"
                }
            }

            // Repair progress bar (shown on damaged structure after fire is extinguished)
            Rectangle {
                visible: !modelData.burning && modelData.isStructure && modelData.damaged
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 12
                width: 34
                height: 5
                color: "#cc1a1510"
                border.width: 1
                border.color: "#a88d5a"
                Rectangle {
                    x: 1; y: 1
                    height: 3
                    width: Math.max(0, Math.round(32 * Math.min(1, modelData.repairProgress / Math.max(1, modelData.repairDuration))))
                    color: "#6ad17a"
                }
            }
        }
    }

    // ── Water Splash Bursts ──
    Repeater {
        model: root.splashes
        Item {
            required property var modelData
            x: modelData.x - 16
            y: modelData.y - 16
            width: 32
            height: 32
            opacity: modelData.life
            Rectangle { x: 4  - (1 - modelData.life) * 8;  y: 14 - (1 - modelData.life) * 8; width: 4; height: 4; color: "#7ad7ff" }
            Rectangle { x: 14;                              y: 8  - (1 - modelData.life) * 10; width: 5; height: 5; color: "#c4f0ff" }
            Rectangle { x: 24 + (1 - modelData.life) * 8;  y: 14 - (1 - modelData.life) * 6; width: 4; height: 4; color: "#5cbef2" }
            Rectangle { x: 10 - (1 - modelData.life) * 5;  y: 20; width: 4; height: 3; color: "#9ee3ff" }
            Rectangle { x: 20 + (1 - modelData.life) * 5;  y: 19; width: 4; height: 3; color: "#ffffff" }
        }
    }

    // ── Rising Pixel Smoke Puffs ──
    Repeater {
        model: root.smokePuffs
        Rectangle {
            required property var modelData
            x: Math.round(modelData.x - modelData.size * 0.5)
            y: Math.round(modelData.y - modelData.size * 0.5)
            width: modelData.size
            height: modelData.size
            color: "#3b3533"
            opacity: Math.max(0, modelData.life * 0.62)
        }
    }
}
