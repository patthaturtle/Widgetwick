import QtQuick
import "VillageConfig.js" as Config
import "VillageSimEngine.js" as SimEngine
import "VillageData.js" as VillageData
import "ElvenData.js" as ElvenData
import "UnderCanopyData.js" as UnderCanopyData
import "DuskhollowData.js" as DuskhollowData
import "KragdurData.js" as KragdurData
import "VilewickData.js" as VilewickData
import "MrglmireData.js" as MrglmireData

Item {
    id: root

    property bool simRunning: true
    // Active cross-village trade trips:
    // [{ id, name, role, sprite, origin, dest, goods, tradeLine, startedMs, durationMs, departing, departStartedMs }]
    property var activeTrips: []
    property int version: 0
    // Rare visit scheduler: 1 visit every 15-30 minutes (ZERO immediate startup blip-in!)
    property double nextLaunchMs: Date.now() + (15 + Math.random() * 15) * 60 * 1000

    signal tripDeparting(string origin, string villagerId)

    // Hard cap: at most 1 rare cross-village visitor active at a time
    readonly property int hardMaxAwayPerOrigin: 1

    function realmLabel(realm) {
        if (realm === "elven") return "Imladris Glade";
        if (realm === "undercanopy") return "The Under-Canopy";
        if (realm === "duskhollow") return "Duskhollow Village";
        if (realm === "kragdur") return "Kragdûr Hold";
        if (realm === "vilewick") return "Vilewick Under-Lair";
        if (realm === "mrglmire") return "Mrglmire Cove";
        return "Widgetwick";
    }

    function getRealmGossip(originRealm, weatherSvc) {
        if (SimEngine.isWeekendLanternFestival((new Date()).getHours()) && Math.random() < 0.35) {
            return "Every road from " + realmLabel(originRealm) + " is strung with paper lanterns tonight — the whole Seven Realms glow!";
        }
        if (originRealm === "main") {
            var wCond = (weatherSvc && weatherSvc.currentCondition) ? weatherSvc.currentCondition.toLowerCase() : "";
            var poolM = [
                "Over in Widgetwick, Astrid's sourdough ovens have the whole plaza smelling like cinnamon.",
                "The Widgetwick market stalls are busy today. Ragnar and Stormhoof were out on the lakeside road.",
                "Folks in Widgetwick are already saving seats at the Lakeside Tavern for tonight."
            ];
            if (wCond.length > 0) {
                poolM.push("Left Widgetwick under " + wCond + " skies. The river trail makes a nice walk.");
            }
            return poolM[Math.floor(Math.random() * poolM.length)];
        }
        if (originRealm === "elven") {
            var poolE = [
                "Back in Imladris Glade, the Forest Ents were gathering for a slow Entmoot around the Council Ring.",
                "Alqualondë and Vingilot were gliding right up to the bank of Swan Lagoon as I left Imladris.",
                "Caelumir and Taurielis were holding an archery contest in the glade. Silver arrows everywhere.",
                "Lindirion's golden harp echoed all the way past the mossy timber bridges of Imladris today."
            ];
            return poolE[Math.floor(Math.random() * poolE.length)];
        }
        if (originRealm === "duskhollow") {
            var poolD = [
                "Up in Duskhollow Village, Corvus has been keeping watch from the Moon-Bell Tower since noon.",
                "Vesper's brick bread oven and Garrick's smokehouse are already warming up for moonrise in Duskhollow.",
                "Orrin and Yrsa just finished curing a fresh batch of alpine hides in Duskhollow's tanning yard."
            ];
            return poolD[Math.floor(Math.random() * poolD.length)];
        }
        if (originRealm === "kragdur") {
            var poolK = [
                "Up north across Widgetwick Lake in Kragdûr, Orik's iron minecarts have been rolling all morning.",
                "Hrothgar's blast furnace and Soot's bellows are lighting up the whole cliffside in Kragdûr.",
                "Captain Dís and Barnacle just loaded a fresh ore barge on Kragdûr's pier.",
                "Valka and Sparkle uncovered a new sapphire seam in Kragdûr's East Crystal Vein."
            ];
            return poolK[Math.floor(Math.random() * poolK.length)];
        }
        if (originRealm === "vilewick") {
            var poolV = [
                "Down in Vilewick Under-Lair, Chompers tried to swallow Bramble's boots again. The incident board is back to zero.",
                "Oozbert's slimes are thriving in Vilewick's pasture. Big Jiggle nearly hugged him whole.",
                "Vexia's cauldron brewed a fresh batch of mint-sulfur cider in Vilewick today."
            ];
            return poolV[Math.floor(Math.random() * poolV.length)];
        }
        if (originRealm === "mrglmire") {
            var poolMg = [
                "Out at Mrglmire Cove, Chieftain Rrlglug slipped off the boardwalk into the lagoon and called it an inspection.",
                "Grrlgl counted eighteen tadpoles in the Mud Spawning Pools at Mrglmire Cove. One might just be a frog.",
                "The Tidefin fishers hauled a crate of pearls onto the Clam Market sand this morning."
            ];
            return poolMg[Math.floor(Math.random() * poolMg.length)];
        }
        var poolU = [
            "Down in The Under-Canopy, Pip-Mew, Bento, and Skillet are holding a Great Kettle cook-off.",
            "Elder Grumble was counting his brass button hoard in Scrapwick Burrow before I set out.",
            "Fizz's latest potion puffed purple smoke right out the brewery door. Usual Under-Canopy morning.",
            "Barley and Twig were arguing over who caught the bigger creek-trout down at Angler's Dock."
        ];
        return poolU[Math.floor(Math.random() * poolU.length)];
    }

    function lookupVillager(origin, vid) {
        var list = origin === "mrglmire" ? MrglmireData.VILLAGERS
                 : (origin === "vilewick" ? VilewickData.VILLAGERS
                 : (origin === "kragdur" ? KragdurData.VILLAGERS
                 : (origin === "duskhollow" ? DuskhollowData.VILLAGERS
                 : (origin === "elven" ? ElvenData.VILLAGERS
                 : (origin === "undercanopy" ? UnderCanopyData.VILLAGERS : VillageData.VILLAGERS)))));
        for (var i = 0; i < list.length; i++) {
            if (list[i].id === vid) return list[i];
        }
        return null;
    }

    readonly property var traderCatalog: ({
        "main": [
            { id: "ingrid", goods: "spices & woven cloth",  line: "Brought Widgetwick linen and market spices to trade today." },
            { id: "astrid", goods: "warm honey-bread",      line: "Fresh Widgetwick sourdough and cinnamon loaves for our neighbors." },
            { id: "tove",   goods: "wildflower honey jars", line: "Wildflower honey from Widgetwick, straight off the comb." },
            { id: "maren",  goods: "orchard cider & apples", line: "Trading crisp apples and spiced cider from the Widgetwick orchard." },
            { id: "hakon",  goods: "forged iron hinges",    line: "Delivering sturdy Widgetwick ironwork and trading for woodland herbs." },
            { id: "felyne_ginger", goods: "cinnamon buns",  line: "Brought warm cinnamon buns from the bakery to share." }
        ],
        "elven": [
            { id: "idril",     goods: "honey-lembas wafers", line: "Warm lembas wafers from Imladris Glade for our neighbors." },
            { id: "thalorien", goods: "silver leaf clasps",  line: "Trading hand-forged river-silver clasps from the Elven valley." },
            { id: "miriel",    goods: "star-woven silk",     line: "Brought bolts of elven silk to barter in the daylight." },
            { id: "elanor",    goods: "athelas herbal tea",  line: "Sharing healing herbs gathered beside the Bruinen falls." },
            { id: "calenon",   goods: "golden pear nectar",  line: "Trading chilled golden orchard nectar from Imladris." },
            { id: "mycelin_dewdrop", goods: "mint-dew vials", line: "Brought cool Mirror-Pool dew tonics from Imladris Glade." }
        ],
        "undercanopy": [
            { id: "nyx",    goods: "brass bells & ribbons",  line: "Finest Under-Canopy brass bells. Fair daytime barter." },
            { id: "pipmew", goods: "chanterelle spice jars", line: "Trading chanterelle broth spice from The Under-Canopy." },
            { id: "bento",  goods: "smoked creek trout",     line: "Order up, meowster. Smoked trout skewers from Meowstead." },
            { id: "pippin", goods: "polished brass buttons", line: "Got polished buttons and sturdy goblin twine to trade." },
            { id: "glimmer", goods: "glowcap lantern oil",   line: "Brought blue spore-oil so your evening lanterns burn clean." },
            { id: "cog",    goods: "tinkered brass gears",   line: "Delivered precision goblin hinges and gears. Built to last." }
        ],
        "duskhollow": [
            { id: "freydis", goods: "smoked alpine venison", line: "Cured alpine venison and silver-pine wool from Duskhollow." },
            { id: "sylvi",   goods: "moonmint & night-sage", line: "Trading moonmint bundles harvested in the Duskhollow gorge." },
            { id: "linnea",  goods: "nocturnal beeswax",     line: "Golden beeswax tapers from Duskhollow. They burn till dawn." },
            { id: "orrin",   goods: "fur-lined cloaks",      line: "Brought warm mountain cloaks tanned in Duskhollow's craft row." }
        ],
        "kragdur": [
            { id: "havard",      goods: "refined iron & steel ingots", line: "Smelted Kragdûr steel ingots straight from the north mines." },
            { id: "valka",       goods: "cut sapphires & silver ore",  line: "Assayed Beor silver and cut sapphires from the crystal vein." },
            { id: "orik",        goods: "anthracite forge-coal",       line: "Clean-burning mountain coal and iron ore off the West Gantry." },
            { id: "brenna",      goods: "copper & brass bars",         line: "Kragdûr copper and brass ingots. Fair Knurla weight." },
            { id: "gob_ratchet", goods: "resonant quartz & gears",     line: "Trading Kragdûr quartz crystals for glowcap oil." }
        ],
        "vilewick": [
            { id: "rattles", goods: "ordinary dry-goods", forceDest: "main", disguiseSprite: Config.assetUrl("vile_mustache_rattles.png"), line: "Good day, neighbor. Just passing through for flour and a look at the pie rack." },
            { id: "pips",    goods: "bakery inquiries",   forceDest: "main", line: "Afternoon. I am merely admiring Astrid's oven for a friend. Carry on." },
            { id: "gribble", goods: "wax seals & parchment", line: "Greetings from Vilewick. Brought wax seals and mint slime jelly." },
            { id: "sable",   goods: "cave crystals",         line: "Polished crystals from the Under-Lair. Not cursed, this batch." },
            { id: "bramble", goods: "snap-fern seedlings",   line: "Trading baby snap-ferns from Vilewick. Keep fingers clear of the pot." }
        ],
        "mrglmire": [
            { id: "mmrrsh",   goods: "lagoon pearls & Giant Clams",      line: "Three shiny clams for one dry-lander trinket. Fair Cove bargain." },
            { id: "skrrk",    goods: "sun-dried kelp & smoked reef-fish", line: "Cured reef-fish straight off the driftwood racks of Mrglmire Cove." },
            { id: "gulgurgl", goods: "singing spiral conches",           line: "Hold this conch to your ear. You can still hear the tide from the Cove." }
        ]
    })

    function isVillagerAway(originRealm, villagerId) {
        for (var i = 0; i < activeTrips.length; i++) {
            var t = activeTrips[i];
            if (t.origin === originRealm && t.id === villagerId) return t;
        }
        return null;
    }

    function visitorsFor(destRealm) {
        var out = [];
        for (var i = 0; i < activeTrips.length; i++) {
            if (activeTrips[i].dest === destRealm) out.push(activeTrips[i]);
        }
        return out;
    }

    function countAwayFrom(originRealm) {
        var c = 0;
        for (var i = 0; i < activeTrips.length; i++) {
            if (activeTrips[i].origin === originRealm) c++;
        }
        return c;
    }

    function isDaytimeNow() {
        var d = new Date();
        var mins = d.getHours() * 60 + d.getMinutes();
        // Mainly daytime trade window: 07:30 - 18:30
        return (mins >= 450 && mins < 1110);
    }

    function launchTripFrom(origin) {
        if (countAwayFrom(origin) >= hardMaxAwayPerOrigin) return false;
        var pool = traderCatalog[origin] || [];
        var cands = [];
        for (var i = 0; i < pool.length; i++) {
            if (!isVillagerAway(origin, pool[i].id)) cands.push(pool[i]);
        }
        if (cands.length === 0) return false;
        var pick = cands[Math.floor(Math.random() * cands.length)];
        var vObj = lookupVillager(origin, pick.id);
        if (!vObj) return false;

        // Adjacent/connected destinations along the 6-village road & subterranean tunnel network!
        var dests = origin === "main" ? ["kragdur", "elven", "undercanopy", "duskhollow", "vilewick", "mrglmire"]
                  : (origin === "kragdur" ? ["main", "duskhollow", "elven", "undercanopy", "vilewick", "mrglmire"]
                  : (origin === "vilewick" ? ["main", "kragdur", "duskhollow", "undercanopy", "mrglmire"]
                  : (origin === "mrglmire" ? ["main", "kragdur", "undercanopy", "elven", "vilewick"]
                  : (origin === "elven" ? ["main", "undercanopy", "duskhollow", "kragdur", "mrglmire"]
                  : (origin === "duskhollow" ? ["main", "kragdur", "elven", "vilewick"] : ["elven", "main", "kragdur", "vilewick", "mrglmire"])))));
        var dest = pick.forceDest ? pick.forceDest : dests[Math.floor(Math.random() * dests.length)];

        var nowMs = Date.now();
        var next = activeTrips.slice();
        next.push({
            id: vObj.id,
            name: pick.disguiseSprite ? (vObj.name + " (In Disguise)") : vObj.name,
            role: vObj.role,
            sprite: pick.disguiseSprite ? pick.disguiseSprite : vObj.sprite,
            frameW: vObj.frameW || 16,
            frameH: vObj.frameH || 20,
            origin: origin,
            dest: dest,
            goods: pick.goods,
            tradeLine: pick.line,
            startedMs: nowMs,
            durationMs: 240000 + Math.floor(Math.random() * 120000), // 4-6 minutes of prolonged road roaming
            departing: false,
            departStartedMs: 0
        });
        activeTrips = next;
        version += 1;
        return true;
    }

    function completeTrip(originRealm, villagerId) {
        var kept = [];
        var changed = false;
        for (var i = 0; i < activeTrips.length; i++) {
            var tr = activeTrips[i];
            if (tr.origin === originRealm && tr.id === villagerId) {
                changed = true;
            } else {
                kept.push(tr);
            }
        }
        if (changed) {
            activeTrips = kept;
            // Schedule the next rare cross-village visit 15-30 minutes from now!
            nextLaunchMs = Date.now() + (15 + Math.random() * 15) * 60 * 1000;
            version += 1;
        }
    }

    function tickTradeSchedule() {
        var nowMs = Date.now();
        var daytime = isDaytimeNow();
        var hour = (new Date()).getHours();
        var removedAny = false;
        var anyDeparted = false;
        var kept = [];

        // 1. Transition completed visits to "departing" so the visitor walks out via the road
        //    (NEVER blip them out of existence! Only remove after they walk off-map or 75s off-screen fallback.)
        for (var i = 0; i < activeTrips.length; i++) {
            var tr = activeTrips[i];
            var expired = (nowMs - tr.startedMs) >= tr.durationMs;
            var tooLate = (hour >= 19 || hour < 7) && (nowMs - tr.startedMs) > 60000;
            if (!tr.departing && (expired || tooLate)) {
                tr.departing = true;
                tr.departStartedMs = nowMs;
                anyDeparted = true;
                root.tripDeparting(tr.origin, tr.id);
            }
            if (tr.departing && (nowMs - tr.departStartedMs) >= 75000) {
                removedAny = true;
            } else {
                kept.push(tr);
            }
        }
        if (removedAny || anyDeparted) {
            activeTrips = kept;
            if (removedAny) nextLaunchMs = nowMs + (15 + Math.random() * 15) * 60 * 1000;
            version += 1;
        }

        // 2. Rare structured cross-village visit: at most 1 active visit every 15-30 minutes
        if (!daytime || activeTrips.length > 0 || nowMs < nextLaunchMs) return;
        // Duskhollow villagers sleep 05:00-12:00, so only send Duskhollow traders during afternoon (12:00-18:30)
        var realms = (hour >= 12) ? ["main", "kragdur", "elven", "undercanopy", "duskhollow", "vilewick", "mrglmire"] : ["main", "kragdur", "elven", "undercanopy", "vilewick", "mrglmire"];
        var chosenOrigin = realms[Math.floor(Math.random() * realms.length)];
        if (launchTripFrom(chosenOrigin)) {
            nextLaunchMs = nowMs + (15 + Math.random() * 15) * 60 * 1000;
        }
    }

    Component.onCompleted: {
        // Do NOT blip visitors into existence on startup; wait for the natural 15-30 min cadence!
        nextLaunchMs = Date.now() + (15 + Math.random() * 15) * 60 * 1000;
    }

    Timer {
        interval: 15000
        running: root.simRunning
        repeat: true
        onTriggered: root.tickTradeSchedule()
    }
}
