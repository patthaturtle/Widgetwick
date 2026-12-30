.pragma library
.import "VillageConfig.js" as Config

// Shared simulation utilities used by BaseVillageScene, BaseVillager, and BaseLightingOverlay.

function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
}

function isWeekendLanternFestival(hour) {
    var d = (new Date()).getDay();
    var h = (hour !== undefined && hour !== null) ? hour : (new Date()).getHours();
    return (d === 5 && h >= 18) || (d === 6 && (h < 1 || h >= 18)) || (d === 0 && h < 1);
}

function calculateTurnDuration(text) {
    if (!text) return 3800;
    return clamp(2400 + String(text).length * 44, 3400, 7600);
}

function detectContext(weatherService, currentHour) {
    if (weatherService) {
        if (weatherService.isSnowing || weatherService.forceSnow) return "snow";
        if (weatherService.isRaining) return "rain";
    }
    if (currentHour >= 19 || currentHour < 6) return "night";
    if (currentHour >= 6 && currentHour < 11) return "morning";
    return "afternoon";
}

function computeLightingState(h, m, biomeId) {
    var prof = Config.getLightingProfile(biomeId);
    var totalM = h * 60 + m;

    // 1. Dawn Twilight: 05:45 - 07:15
    if (totalM >= 345 && totalM < 435) {
        var pDawn = (totalM - 345) / 90.0;
        var aDawn = 0.54 * (1.0 - pDawn);
        var d = prof.dawnRgb;
        return {
            ambientRgba: "rgba(" + d[0] + ", " + d[1] + ", " + d[2] + ", " + aDawn.toFixed(2) + ")",
            ambientAlpha: aDawn,
            lightIntensity: 0.72 * (1.0 - pDawn)
        };
    }
    // 2. Daytime Work Hours: 07:15 - 16:30
    if (totalM >= 435 && totalM < 990) {
        return {
            ambientRgba: "rgba(0, 0, 0, 0.0)",
            ambientAlpha: 0.0,
            lightIntensity: 0.0
        };
    }
    // 3. Golden Sunset: 16:30 - 17:30
    if (totalM >= 990 && totalM < 1050) {
        var pSet = (totalM - 990) / 60.0;
        var aSet = 0.04 + 0.18 * pSet;
        var s = prof.sunsetRgb;
        return {
            ambientRgba: "rgba(" + s[0] + ", " + s[1] + ", " + s[2] + ", " + aSet.toFixed(2) + ")",
            ambientAlpha: aSet,
            lightIntensity: 0.36 * pSet
        };
    }
    // 4. Dusk / Blue Hour: 17:30 - 18:45
    if (totalM >= 1050 && totalM < 1125) {
        var pDusk = (totalM - 1050) / 75.0;
        var s0 = prof.sunsetRgb;
        var e0 = prof.eveningRgb;
        var rD = Math.round(s0[0] + (e0[0] - s0[0]) * pDusk);
        var gD = Math.round(s0[1] + (e0[1] - s0[1]) * pDusk);
        var bD = Math.round(s0[2] + (e0[2] - s0[2]) * pDusk);
        var aD = 0.22 + (prof.eveningAlpha - 0.22) * pDusk;
        return {
            ambientRgba: "rgba(" + rD + ", " + gD + ", " + bD + ", " + aD.toFixed(2) + ")",
            ambientAlpha: aD,
            lightIntensity: 0.36 + 0.64 * pDusk
        };
    }
    // 5. Cozy Evening & Gathering Hours: 18:45 - 22:30
    if (totalM >= 1125 && totalM < 1350) {
        var ev = prof.eveningRgb;
        return {
            ambientRgba: "rgba(" + ev[0] + ", " + ev[1] + ", " + ev[2] + ", " + prof.eveningAlpha.toFixed(2) + ")",
            ambientAlpha: prof.eveningAlpha,
            lightIntensity: 1.0
        };
    }
    // 6. Deep Moonlit Midnight: 22:30 - 05:45
    var md = prof.midnightRgb;
    return {
        ambientRgba: "rgba(" + md[0] + ", " + md[1] + ", " + md[2] + ", " + prof.midnightAlpha.toFixed(2) + ")",
        ambientAlpha: prof.midnightAlpha,
        lightIntensity: 0.88
    };
}

// Fire-avoidance geometry helpers
function pointToSegmentDist(px, py, x1, y1, x2, y2) {
    var dx = x2 - x1;
    var dy = y2 - y1;
    var lenSq = dx * dx + dy * dy;
    if (lenSq <= 0.0001) return Math.hypot(px - x1, py - y1);
    var t = clamp(((px - x1) * dx + (py - y1) * dy) / lenSq, 0.0, 1.0);
    return Math.hypot(px - (x1 + t * dx), py - (y1 + t * dy));
}

function isPointInFire(x, y, fireZones, margin, excludeFireId) {
    if (!fireZones || fireZones.length === 0) return null;
    var m = (margin !== undefined && margin !== null) ? margin : 0;
    var best = null;
    var bestD = 1e9;
    for (var i = 0; i < fireZones.length; i++) {
        var f = fireZones[i];
        if (!f) continue;
        if (excludeFireId !== undefined && excludeFireId !== null && f.id === excludeFireId) continue;
        var d = Math.hypot(x - f.x, y - f.y);
        if (d < (f.r + m) && d < bestD) {
            bestD = d;
            best = f;
        }
    }
    return best;
}
function segmentHitsFire(x1, y1, x2, y2, fireZones, margin, excludeFireId) {
    if (!fireZones || fireZones.length === 0) return null;
    var m = (margin !== undefined && margin !== null) ? margin : 0;
    for (var i = 0; i < fireZones.length; i++) {
        var f = fireZones[i];
        if (!f) continue;
        if (excludeFireId !== undefined && excludeFireId !== null && f.id === excludeFireId) continue;
        if (pointToSegmentDist(f.x, f.y, x1, y1, x2, y2) < (f.r + m)) {
            return f;
        }
    }
    return null;
}

function isWalkablePoint(dataMod, x, y) {
    if (!dataMod) return true;
    if (typeof dataMod.isWalkableManual === "function") return !!dataMod.isWalkableManual(x, y);
    if (typeof dataMod.isWalkable === "function") return !!dataMod.isWalkable(x, y);
    if (typeof dataMod.isInsideSolidProp === "function" && dataMod.isInsideSolidProp(x, y)) return false;
    if (dataMod.BUILDINGS) {
        if (x < 24 || x > Config.WORLD_W - 24 || y < 24 || y > Config.WORLD_H - 24) return false;
        for (var i = 0; i < dataMod.BUILDINGS.length; i++) {
            var b = dataMod.BUILDINGS[i];
            if (!b || !b.bounds) continue;
            var r = b.bounds;
            if (x >= r.x1 - 3 && x <= r.x2 + 3 && y >= r.y1 - 2 && y <= r.y2 + 2) {
                if (x > r.x1 + 7 && x < r.x2 - 7 && y > r.y1 + 15 && y < r.y2 - 9) return true;
                if (b.door && Math.abs(x - b.door.x) <= 13 && y >= r.y2 - 14 && y <= r.y2 + 6) return true;
                return false;
            }
        }
    }
    return true;
}

function segmentIsWalkable(dataMod, x1, y1, x2, y2) {
    if (!dataMod) return true;
    var dist = Math.hypot(x2 - x1, y2 - y1);
    var steps = clamp(Math.ceil(dist / 6.0), 2, 24);
    for (var i = 1; i <= steps; i++) {
        var t = i / steps;
        if (!isWalkablePoint(dataMod, x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)) return false;
    }
    return true;
}

function pathHitsFire(sx, sy, pts, fireZones, excludeFireId) {
    if (!pts || pts.length === 0 || !fireZones || fireZones.length === 0) return false;
    var cx = sx;
    var cy = sy;
    for (var i = 0; i < pts.length; i++) {
        var p = pts[i];
        if (!p || typeof p.x !== "number" || typeof p.y !== "number") continue;
        if (segmentHitsFire(cx, cy, p.x, p.y, fireZones, 6, excludeFireId)) return true;
        cx = p.x;
        cy = p.y;
    }
    return false;
}

function _strictDijkstraNoFire(dataMod, startKey, endKey, fireZones, excludeFireId) {
    if (startKey === endKey) return [dataMod.NODES[startKey]];
    var nodes = dataMod.NODES;
    var adj = dataMod.ADJ;
    var keys = Object.keys(nodes);
    var dist = {};
    var prev = {};
    var visited = {};
    for (var i = 0; i < keys.length; i++) dist[keys[i]] = 1e9;
    dist[startKey] = 0;

    while (true) {
        var u = null;
        var minDist = 1e9;
        for (var j = 0; j < keys.length; j++) {
            var k = keys[j];
            if (!visited[k] && dist[k] < minDist) {
                minDist = dist[k];
                u = k;
            }
        }
        if (u === null || u === endKey) break;
        visited[u] = true;
        var neighbors = adj[u];
        if (!neighbors) continue;
        var pu = nodes[u];
        for (var n = 0; n < neighbors.length; n++) {
            var edge = neighbors[n];
            var pv = nodes[edge.node];
            if (!pv) continue;
            // Hard-block any street edge crossing a burning fire!
            if (segmentHitsFire(pu.x, pu.y, pv.x, pv.y, fireZones, 6, excludeFireId)) {
                continue;
            }
            var alt = dist[u] + edge.weight;
            if (alt < dist[edge.node]) {
                dist[edge.node] = alt;
                prev[edge.node] = u;
            }
        }
    }
    if (prev[endKey] === undefined) return null;
    var path = [];
    var cur = endKey;
    while (cur !== undefined) {
        path.push(nodes[cur]);
        if (cur === startKey) break;
        cur = prev[cur];
    }
    path.reverse();
    return path;
}

function _closestClearStreetNode(dataMod, px, py, fireZones, excludeFireId) {
    var nodes = dataMod.NODES;
    var keys = Object.keys(nodes);
    var bestClearKey = null;
    var bestClearDist = 1e9;
    var bestNoFireKey = null;
    var bestNoFireDist = 1e9;
    var hasLOS = (typeof dataMod.hasLineOfSight === "function");
    for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var p = nodes[k];
        if (!p || typeof p.x !== "number" || typeof p.y !== "number") continue;
        if (segmentHitsFire(px, py, p.x, p.y, fireZones, 6, excludeFireId)) continue;
        var d = Math.hypot(p.x - px, p.y - py);
        if (d < bestNoFireDist) {
            bestNoFireDist = d;
            bestNoFireKey = k;
        }
        var clearLOS = hasLOS ? dataMod.hasLineOfSight(px, py, p.x, p.y) : segmentIsWalkable(dataMod, px, py, p.x, p.y);
        if (clearLOS && d < bestClearDist) {
            bestClearDist = d;
            bestClearKey = k;
        }
    }
    return bestClearKey || bestNoFireKey;
}

function computeFireSafePath(dataMod, sx, sy, ex, ey, fireZones, excludeFireId) {
    if (!dataMod) return [];
    if (!fireZones || fireZones.length === 0) return computePath(dataMod, sx, sy, ex, ey);

    // 1. Grid-based A* realms (Duskhollow, Kragdur, Mrglmire)
    if (typeof dataMod.findPath === "function") {
        var gPts = dataMod.findPath(sx, sy, ex, ey, fireZones, excludeFireId);
        if (!gPts || gPts.length === 0) return [];
        var cleanG = [];
        for (var gi = 0; gi < gPts.length; gi++) {
            var gp = gPts[gi];
            if (gp && typeof gp.x === "number" && typeof gp.y === "number" && !isNaN(gp.x) && !isNaN(gp.y)) {
                cleanG.push(gp);
            }
        }
        return cleanG;
    }

    // 2. Corridor-graph realm (Vilewick: NAV_NODES)
    if (dataMod.NAV_NODES && typeof dataMod.getPath === "function") {
        var vPts = dataMod.getPath({ x: sx, y: sy }, { x: ex, y: ey }, fireZones, excludeFireId);
        if (!vPts || vPts.length === 0) return [];
        return vPts;
    }

    // 3. Street-graph + Building-doorway realms (Widgetwick, Imladris, Under-Canopy)
    if (dataMod.NODES && dataMod.ADJ && typeof dataMod.getBuilding === "function") {
        var safeEnd = (typeof dataMod.pushOutsideSolidProps === "function")
            ? dataMod.pushOutsideSolidProps(ex, ey)
            : { x: ex, y: ey };
        var tx = safeEnd.x;
        var ty = safeEnd.y;
        var bStart = dataMod.getBuilding(sx, sy);
        var bEnd = dataMod.getBuilding(tx, ty);

        // Same building: direct interior walk only if clear of fire
        if (bStart && bEnd && bStart.id === bEnd.id) {
            if (segmentHitsFire(sx, sy, tx, ty, fireZones, 4, excludeFireId)) return [];
            return [{ x: tx, y: ty }];
        }

        var raw = [];
        var startKey = null;
        var endKey = null;

        if (bStart) {
            var curX = sx, curY = sy;
            if (bStart.aisle && Math.hypot(bStart.aisle.x - curX, bStart.aisle.y - curY) > 18) {
                if (segmentHitsFire(curX, curY, bStart.aisle.x, bStart.aisle.y, fireZones, 4, excludeFireId)) return [];
                raw.push({ x: bStart.aisle.x, y: bStart.aisle.y });
                curX = bStart.aisle.x; curY = bStart.aisle.y;
            }
            if (bStart.door) {
                if (segmentHitsFire(curX, curY, bStart.door.x, bStart.door.y, fireZones, 4, excludeFireId)) return [];
                raw.push({ x: bStart.door.x, y: bStart.door.y });
                curX = bStart.door.x; curY = bStart.door.y;
            }
            if (bStart.doorstep) {
                if (segmentHitsFire(curX, curY, bStart.doorstep.x, bStart.doorstep.y, fireZones, 4, excludeFireId)) return [];
                raw.push({ x: bStart.doorstep.x, y: bStart.doorstep.y });
            }
            startKey = bStart.node;
        } else {
            startKey = _closestClearStreetNode(dataMod, sx, sy, fireZones, excludeFireId);
            if (!startKey || !dataMod.NODES[startKey]) return [];
            raw.push({ x: dataMod.NODES[startKey].x, y: dataMod.NODES[startKey].y });
        }

        if (bEnd) {
            endKey = bEnd.node;
        } else {
            endKey = _closestClearStreetNode(dataMod, tx, ty, fireZones, excludeFireId);
            if (!endKey || !dataMod.NODES[endKey]) return [];
        }

        var streetPts = _strictDijkstraNoFire(dataMod, startKey, endKey, fireZones, excludeFireId);
        if (!streetPts || streetPts.length === 0) return [];
        for (var s = 0; s < streetPts.length; s++) {
            raw.push({ x: streetPts[s].x, y: streetPts[s].y });
        }

        if (bEnd) {
            var eCurX = dataMod.NODES[endKey].x, eCurY = dataMod.NODES[endKey].y;
            if (bEnd.doorstep) {
                if (segmentHitsFire(eCurX, eCurY, bEnd.doorstep.x, bEnd.doorstep.y, fireZones, 4, excludeFireId)) return [];
                raw.push({ x: bEnd.doorstep.x, y: bEnd.doorstep.y });
                eCurX = bEnd.doorstep.x; eCurY = bEnd.doorstep.y;
            }
            if (bEnd.door) {
                if (segmentHitsFire(eCurX, eCurY, bEnd.door.x, bEnd.door.y, fireZones, 4, excludeFireId)) return [];
                raw.push({ x: bEnd.door.x, y: bEnd.door.y });
                eCurX = bEnd.door.x; eCurY = bEnd.door.y;
            }
            if (bEnd.aisle && Math.hypot(bEnd.door.x - tx, bEnd.door.y - ty) > 24) {
                if (segmentHitsFire(eCurX, eCurY, bEnd.aisle.x, bEnd.aisle.y, fireZones, 4, excludeFireId)) return [];
                raw.push({ x: bEnd.aisle.x, y: bEnd.aisle.y });
                eCurX = bEnd.aisle.x; eCurY = bEnd.aisle.y;
            }
            if (segmentHitsFire(eCurX, eCurY, tx, ty, fireZones, 4, excludeFireId)) return [];
            raw.push({ x: tx, y: ty });
        } else {
            raw.push({ x: tx, y: ty });
        }

        var filtered = [];
        for (var p = 0; p < raw.length; p++) {
            var pt = raw[p];
            if (filtered.length === 0 || Math.hypot(filtered[filtered.length - 1].x - pt.x, filtered[filtered.length - 1].y - pt.y) > 2.5) {
                filtered.push(pt);
            }
        }
        return filtered;
    }

    // Fallback: normal path, reject if it crosses fire
    var fb = computePath(dataMod, sx, sy, ex, ey);
    if (pathHitsFire(sx, sy, fb, fireZones, excludeFireId)) return [];
    return fb;
}

// Unified pathfinding adapter supporting both graph-based (getPath) and grid-based (findPath) biome data modules
function computePath(dataMod, sx, sy, ex, ey, fireZones, excludeFireId) {
    if (!dataMod) return [{ x: ex, y: ey }];
    if (fireZones && fireZones.length > 0) {
        return computeFireSafePath(dataMod, sx, sy, ex, ey, fireZones, excludeFireId);
    }
    var pts = null;
    if (typeof dataMod.getPath === "function") {
        pts = dataMod.getPath({ x: sx, y: sy }, { x: ex, y: ey });
    } else if (typeof dataMod.findPath === "function") {
        pts = dataMod.findPath(sx, sy, ex, ey);
    }
    if (!pts || pts.length === 0) return segmentIsWalkable(dataMod, sx, sy, ex, ey) ? [{ x: ex, y: ey }] : [];
    var clean = [];
    for (var i = 0; i < pts.length; i++) {
        var p = pts[i];
        if (p && typeof p.x === "number" && typeof p.y === "number" && !isNaN(p.x) && !isNaN(p.y)) {
            clean.push(p);
        }
    }
    return clean.length > 0 ? clean : (segmentIsWalkable(dataMod, sx, sy, ex, ey) ? [{ x: ex, y: ey }] : []);
}

function isCrowded(repeater, excludeId, tx, ty, minDist) {
    var rad = (minDist !== undefined) ? minDist : 20.0;
    if (!repeater) return false;
    var radSq = rad * rad;
    for (var i = 0; i < repeater.count; i++) {
        var v = repeater.itemAt(i);
        if (!v || !v.villagerData || v.villagerData.id === excludeId || v.isAway || v.inBoat) continue;
        var vx = v.currentX;
        var vy = v.currentY;
        if (v.isMoving && v.pathQueue && v.pathQueue.length > 0) {
            var last = v.pathQueue[v.pathQueue.length - 1];
            if (last && typeof last.x === "number" && typeof last.y === "number") {
                vx = last.x;
                vy = last.y;
            }
        }
        var dx = vx - tx;
        var dy = vy - ty;
        if (dx * dx + dy * dy < radSq) return true;
    }
    return false;
}

function spreadDestination(repeater, dataMod, excludeId, tx, ty, minDist) {
    var rad = (minDist !== undefined) ? minDist : 19.0;
    if (!isCrowded(repeater, excludeId, tx, ty, rad)) return { x: tx, y: ty };
    var origB = (dataMod && typeof dataMod.getBuilding === "function") ? dataMod.getBuilding(tx, ty) : null;
    var checkRad = Math.max(16.0, rad - 1.0);
    var offsets = [
        [22, 0], [-22, 0], [0, 20], [0, -20],
        [18, 16], [-18, 16], [18, -16], [-18, -16],
        [32, 0], [-32, 0], [0, 28], [0, -28],
        [28, 20], [-28, 20], [28, -20], [-28, -20],
        [44, 0], [-44, 0], [40, 18], [-40, 18], [40, -18], [-40, -18],
        [0, 40], [0, -40], [22, 36], [-22, 36], [22, -36], [-22, -36]
    ];
    for (var k = 0; k < offsets.length; k++) {
        var nx = clamp(tx + offsets[k][0], 24, Config.WORLD_W - 24);
        var ny = clamp(ty + offsets[k][1], 24, Config.WORLD_H - 24);
        if (!isWalkablePoint(dataMod, nx, ny)) continue;
        if (!segmentIsWalkable(dataMod, tx, ty, nx, ny)) continue;
        if (origB) {
            var candB = dataMod.getBuilding(nx, ny);
            if (!candB || candB.id !== origB.id) continue;
        }
        if (!isCrowded(repeater, excludeId, nx, ny, checkRad)) {
            return { x: nx, y: ny };
        }
    }
    return { x: tx, y: ty };
}

function pickFreeSpot(repeater, dataMod, excludeId, candidates, curX, curY, minDist, preferredIndex) {
    if (!candidates || candidates.length === 0) return null;
    var rad = (minDist !== undefined) ? minDist : 20.0;
    var n = candidates.length;
    var startIdx = (preferredIndex !== undefined && preferredIndex !== null)
        ? (((preferredIndex % n) + n) % n)
        : Math.floor(Math.random() * n);

    // Pass 1: exact free walkable candidate
    for (var i = 0; i < n; i++) {
        var c = candidates[(startIdx + i) % n];
        if (!c || typeof c.x !== "number" || typeof c.y !== "number") continue;
        if (isWalkablePoint(dataMod, c.x, c.y) && !isCrowded(repeater, excludeId, c.x, c.y, rad)) {
            return { x: c.x, y: c.y, dir: (c.dir !== undefined ? c.dir : 0) };
        }
    }

    // Pass 2: spread around a candidate (wall-safe & stays indoors when inside a building)
    var spreadRad = Math.max(16.0, rad - 2.0);
    for (var j = 0; j < n; j++) {
        var c2 = candidates[(startIdx + j) % n];
        if (!c2 || typeof c2.x !== "number" || typeof c2.y !== "number") continue;
        var sp = spreadDestination(repeater, dataMod, excludeId, c2.x, c2.y, rad);
        if (!isCrowded(repeater, excludeId, sp.x, sp.y, spreadRad)) {
            return { x: sp.x, y: sp.y, dir: (c2.dir !== undefined ? c2.dir : 0) };
        }
    }

    // Pass 3: least-crowded fallback
    var best = null;
    var bestMinD = -1.0;
    for (var m = 0; m < n; m++) {
        var c3 = candidates[(startIdx + m) % n];
        if (!c3 || typeof c3.x !== "number" || typeof c3.y !== "number") continue;
        var minD = 1e9;
        if (repeater) {
            for (var r = 0; r < repeater.count; r++) {
                var v = repeater.itemAt(r);
                if (!v || !v.villagerData || v.villagerData.id === excludeId || v.isAway || v.inBoat) continue;
                var vx = v.currentX;
                var vy = v.currentY;
                if (v.isMoving && v.pathQueue && v.pathQueue.length > 0) {
                    var last = v.pathQueue[v.pathQueue.length - 1];
                    if (last && typeof last.x === "number" && typeof last.y === "number") {
                        vx = last.x;
                        vy = last.y;
                    }
                }
                var d = Math.hypot(vx - c3.x, vy - c3.y);
                if (d < minD) minD = d;
            }
        }
        if (minD > bestMinD) {
            bestMinD = minD;
            best = { x: c3.x, y: c3.y, dir: (c3.dir !== undefined ? c3.dir : 0) };
        }
    }
    return best;
}

function pickClosestFreeSpot(repeater, dataMod, excludeId, candidates, curX, curY, minDist) {
    if (!candidates || candidates.length === 0) return null;
    var rad = (minDist !== undefined) ? minDist : 20.0;
    var sorted = [];
    for (var i = 0; i < candidates.length; i++) {
        var c = candidates[i];
        if (!c || typeof c.x !== "number" || typeof c.y !== "number") continue;
        sorted.push({
            x: c.x,
            y: c.y,
            dir: (c.dir !== undefined ? c.dir : 0),
            dist: Math.hypot(c.x - curX, c.y - curY)
        });
    }
    if (sorted.length === 0) return null;
    sorted.sort(function(a, b) { return a.dist - b.dist; });

    // Pass 1: closest exact free walkable candidate
    for (var j = 0; j < sorted.length; j++) {
        var c1 = sorted[j];
        if (isWalkablePoint(dataMod, c1.x, c1.y) && !isCrowded(repeater, excludeId, c1.x, c1.y, rad)) {
            return { x: c1.x, y: c1.y, dir: c1.dir };
        }
    }

    // Pass 2: closest candidate with a wall-safe indoor-preserving spread spot
    var spreadRad = Math.max(16.0, rad - 2.0);
    for (var k = 0; k < sorted.length; k++) {
        var c2 = sorted[k];
        var sp = spreadDestination(repeater, dataMod, excludeId, c2.x, c2.y, rad);
        if (!isCrowded(repeater, excludeId, sp.x, sp.y, spreadRad)) {
            return { x: sp.x, y: sp.y, dir: c2.dir };
        }
    }

    // Pass 3: least-crowded fallback
    var best = null;
    var bestMinD = -1.0;
    for (var m = 0; m < sorted.length; m++) {
        var c3 = sorted[m];
        var minD = 1e9;
        if (repeater) {
            for (var r = 0; r < repeater.count; r++) {
                var v = repeater.itemAt(r);
                if (!v || !v.villagerData || v.villagerData.id === excludeId || v.isAway || v.inBoat) continue;
                var vx = v.currentX;
                var vy = v.currentY;
                if (v.isMoving && v.pathQueue && v.pathQueue.length > 0) {
                    var last = v.pathQueue[v.pathQueue.length - 1];
                    if (last && typeof last.x === "number" && typeof last.y === "number") {
                        vx = last.x;
                        vy = last.y;
                    }
                }
                var d = Math.hypot(vx - c3.x, vy - c3.y);
                if (d < minD) minD = d;
            }
        }
        if (minD > bestMinD) {
            bestMinD = minD;
            best = { x: c3.x, y: c3.y, dir: c3.dir };
        }
    }
    return best;
}

function getVillagerItem(repeater, vid) {
    if (!repeater || !vid) return null;
    for (var i = 0; i < repeater.count; i++) {
        var item = repeater.itemAt(i);
        if (item && item.villagerData && item.villagerData.id === vid) return item;
    }
    return null;
}

function getVillagerStatus(repeater, vid, currentHour, isRaining, biomeId, travelService) {
    var item = getVillagerItem(repeater, vid);
    if (item && item.isUserHidden) {
        return {
            status: "Hidden",
            district: "Hidden from village",
            location: "Hidden",
            activity: "Hidden"
        };
    }
    if (travelService && travelService.version >= 0 && biomeId) {
        var awayTrip = travelService.isVillagerAway(biomeId, vid);
        if (awayTrip) {
            return {
                status: "Trading (" + awayTrip.goods + ")",
                district: "Visiting " + travelService.realmLabel(awayTrip.dest),
                location: "Visiting " + travelService.realmLabel(awayTrip.dest),
                activity: "Trading (" + awayTrip.goods + ")"
            };
        }
    }
    var realm = Config.getRealm(biomeId || "main");
    if (!item || !item.villagerData) {
        return { status: "In " + realm.label, district: realm.label, location: realm.label, activity: "Wandering", x: 768, y: 432 };
    }
    var status = "At leisure";
    if (item.isZapped) status = "Dazed by lightning";
    else if (item.isTrappedByFire) status = "Trapped by fire — calling for help!";
    else if (item.smiteRole === "alarm_runner") status = "Running to sound the alarm!";
    else if (item.smiteRole === "firefighter") status = "Fighting fire!";
    else if (item.smiteRole === "repairer") status = "Repairing fire damage";
    else if (item.smiteRole === "fleeing") status = "Fleeing fire!";
    else if (item.smiteRole === "evacuating") status = "Evacuating fire!";
    else if (item.isPossessed) status = "Player Controlled (WASD)";
    else if (item.carriedItemIndex >= 0) status = "Delivering supplies";
    else if (item.isNightWatch) status = "Night Watch Patrol";
    else if (item.inDialogue) status = "Chatting";
    else if (item.isSleeping) status = "Resting";
    else if (item.isSwimming) status = "Swimming shortcut";
    else if (item.isActionSpot || item.isWorking) status = item.villagerData.jobLabel || "At craft";
    else if (item.isMoving) status = "Strolling";
    else if (currentHour >= 18 && currentHour < 23) status = "Evening gathering";
    else if (isRaining) status = "Sheltering from rain";

    var vx = item.currentX;
    var vy = item.currentY;
    var district = realm.label;
    if (realm.districtZones && realm.districtZones.length > 0) {
        for (var zi = 0; zi < realm.districtZones.length; zi++) {
            var z = realm.districtZones[zi];
            if (vx >= z.x1 && vx <= z.x2 && vy >= z.y1 && vy <= z.y2) {
                district = z.name;
                break;
            }
        }
    } else if (biomeId === "kragdur") {
        if (item.isUnderMountain) district = "Deep Mountain Mines";
        else if (vx < 560 && vy >= 460) district = "Great Mead Hall";
        else if (vx > 1020 && vy < 460) district = "Crystal Terrace";
        else if (vy > 680) district = "Fjord Ore Pier";
        else district = "Blast Foundry Plaza";
    } else if (biomeId === "duskhollow") {
        if (vx > 1120 && vy > 580) district = "Howling Ring";
        else if (vx < 460 && vy > 500) district = "Silver Pail Tavern";
        else if (vx > 540 && vy < 420) district = "Craftsman Row";
        else district = "Bonfire Plaza";
    } else if (biomeId === "vilewick") {
        if (vy < 196) {
            if (vx < 224) district = "Mad Alchemy Lab";
            else if (vx < 384) district = "Apothecary Store";
            else if (vx < 600) district = "Forbidden Archives";
            else if (vx < 872) district = "Summoning Sanctum";
            else if (vx < 1088) district = "Evil War Room";
            else if (vx < 1232) district = "Guardhouse";
            else district = "Holding Cells";
        } else if (vy >= 690) {
            if (vx < 240) district = "Dormitory A";
            else if (vx < 448) district = "Dormitory B";
            else if (vx < 700) district = "Minion Canteen";
            else if (vx > 810 && vx < 1024) district = "Cape Dye Studio";
            else if (vx >= 1024 && vx < 1248) district = "Training Dojo";
            else if (vx >= 1248) district = "Dormitory C";
            else district = "Grand Avenue";
        } else if (vx < 304 && vy < 460) {
            district = "Carnivorous Plantation";
        } else if (vx < 260 && vy >= 460) {
            district = "Compost Cellar";
        } else if (vx < 448 && vy < 360) {
            district = "Botany Tool Shed";
        } else if (vx < 620 && vy < 360) {
            district = "Evil HR Office";
        } else if (vx < 432 && vy >= 390) {
            district = "Brewery Cellar";
        } else if (vx < 630 && vy >= 390) {
            district = "Dungeon Kitchen";
        } else if (vx > 900 && vy < 370) {
            if (vx < 1072) district = "Dungeon Smithy";
            else if (vx < 1248) district = "Trap Workshop";
            else district = "Treasury Vault";
        } else if (vx > 860 && vx < 1080 && vy >= 390) {
            district = "Ossuary & Bone Crypt";
        } else if (vx >= 1080 && vy >= 390) {
            district = "Slime Farm";
        } else {
            district = "Grand Lair Hub";
        }
    } else if (biomeId === "mrglmire") {
        if (vx < 620) {
            if (vy < 275) district = "Spawning-Pool Nursery";
            else if (vy < 410) {
                if (vx < 220) district = "Swamp Alchemy Deck";
                else if (vx < 360) district = "Plankwright Timber Yard";
                else district = "Eel-Weir Channel";
            } else if (vy > 630) district = "Lantern-Fungus Terraces";
            else district = "Mirefin Stilt Row";
        } else if (vx < 925) {
            if (vy < 130) district = "North Reef-Harpoon Outpost";
            else if (vy < 300) district = "Mangrove Rootwalk";
            else if (vy > 585) district = "Oracle Conch Sanctuary";
            else district = "Great Mrgl Longhouse";
        } else {
            if (vy < 210) district = "Sea-Stack Watchtower";
            else if (vy < 335 && vx > 1270) district = "Beach Smokehouse & Racks";
            else if (vy > 620 && vx > 1200) district = "Caravel Shipwreck & Galley";
            else if (vy > 620) district = "Twin-Pier Canoe Shipyard";
            else if (vx > 1230) district = "Clam Bazaar & Bonfire";
            else district = "Tidefin Coastal Row";
        }
    }
    return {
        status: status,
        district: district,
        location: district,
        activity: status,
        x: Math.round(vx),
        y: Math.round(vy)
    };
}

function pickNearestVillager(repeater, px, py, excludeId, maxDist) {
    if (!repeater) return null;
    var best = null;
    var bestD = (maxDist !== undefined) ? maxDist : 58.0;
    for (var i = 0; i < repeater.count; i++) {
        var v = repeater.itemAt(i);
        if (!v || !v.villagerData || v.villagerData.id === excludeId) continue;
        if (!v.visible) continue;
        var d = Math.hypot(v.currentX - px, v.currentY - py);
        if (d < bestD) {
            bestD = d;
            best = v;
        }
    }
    return best;
}
function getDialogueForPair(dataMod, vA, vB, context, hour, extra) {
    if (!dataMod || !vA || !vB) return null;
    var idA = (typeof vA === "string") ? vA : vA.id;
    var idB = (typeof vB === "string") ? vB : vB.id;
    if (!idA || !idB || idA === "vagrant" || idB === "vagrant") return null;
    if (typeof dataMod.getDialogue === "function") {
        return dataMod.getDialogue(vA, vB, context, hour, extra);
    }
    if (typeof dataMod.buildConversation === "function") {
        return dataMod.buildConversation(vA, vB, context, hour, extra);
    }
    return null;
}
