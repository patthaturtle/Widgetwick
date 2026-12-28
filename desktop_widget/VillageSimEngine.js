.pragma library
.import "VillageConfig.js" as Config

// Shared simulation utilities used by BaseVillageScene, BaseVillager, and BaseLightingOverlay.

function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
}

function isWeekendLanternFestival(hour) {
    var d = (new Date()).getDay();
    var h = (hour !== undefined && hour !== null) ? hour : (new Date()).getHours();
    return (d === 5 || d === 6) && (h >= 18 || h < 1);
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

// Unified pathfinding adapter supporting both graph-based (getPath) and grid-based (findPath) biome data modules
function computePath(dataMod, sx, sy, ex, ey) {
    if (!dataMod) return [{ x: ex, y: ey }];
    var pts = null;
    if (typeof dataMod.getPath === "function") {
        pts = dataMod.getPath({ x: sx, y: sy }, { x: ex, y: ey });
    } else if (typeof dataMod.findPath === "function") {
        pts = dataMod.findPath(sx, sy, ex, ey);
    }
    if (!pts || pts.length === 0) return [{ x: ex, y: ey }];
    var clean = [];
    for (var i = 0; i < pts.length; i++) {
        var p = pts[i];
        if (p && typeof p.x === "number" && typeof p.y === "number" && !isNaN(p.x) && !isNaN(p.y)) {
            clean.push(p);
        }
    }
    return clean.length > 0 ? clean : [{ x: ex, y: ey }];
}

function isWalkablePoint(dataMod, x, y) {
    if (!dataMod) return true;
    if (typeof dataMod.isWalkableManual === "function") return !!dataMod.isWalkableManual(x, y);
    if (typeof dataMod.isWalkable === "function") return !!dataMod.isWalkable(x, y);
    if (typeof dataMod.isInsideSolidProp === "function") return !dataMod.isInsideSolidProp(x, y);
    return true;
}

function isCrowded(repeater, excludeId, tx, ty, minDist) {
    var rad = (minDist !== undefined) ? minDist : 20.0;
    if (!repeater) return false;
    for (var i = 0; i < repeater.count; i++) {
        var v = repeater.itemAt(i);
        if (!v || !v.villagerData || v.villagerData.id === excludeId) continue;
        var dx = v.currentX - tx;
        var dy = v.currentY - ty;
        if (dx * dx + dy * dy < rad * rad) return true;
    }
    return false;
}

function spreadDestination(repeater, dataMod, excludeId, tx, ty) {
    if (!isCrowded(repeater, excludeId, tx, ty, 19.0)) return { x: tx, y: ty };
    var offsets = [
        [20, 0], [-20, 0], [0, 18], [0, -18],
        [16, 14], [-16, 14], [16, -14], [-16, -14],
        [28, 6], [-28, 6], [6, 26], [-6, -26]
    ];
    for (var k = 0; k < offsets.length; k++) {
        var nx = clamp(tx + offsets[k][0], 24, Config.WORLD_W - 24);
        var ny = clamp(ty + offsets[k][1], 24, Config.WORLD_H - 24);
        if (isWalkablePoint(dataMod, nx, ny) && !isCrowded(repeater, excludeId, nx, ny, 18.0)) {
            return { x: nx, y: ny };
        }
    }
    return { x: tx, y: ty };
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
    var item = getVillagerItem(repeater, vid);
    if (!item || !item.villagerData) {
        return { status: "In " + realm.label, district: realm.label, location: realm.label, activity: "Wandering", x: 768, y: 432 };
    }
    var status = "At leisure";
    if (item.isPossessed) status = "Player Controlled (WASD)";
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
