import QtQuick
import "VillageConfig.js" as Config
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
        if (originRealm === "main") {
            var wCond = (weatherSvc && weatherSvc.currentCondition) ? weatherSvc.currentCondition.toLowerCase() : "";
            var poolM = [
                "Over in Widgetwick, Astrid's sourdough ovens are filling the whole plaza with cinnamon warmth!",
                "The Widgetwick market stalls are bustling—Ragnar and Stormhoof were trotting along the lakeside road!",
                "Word from Widgetwick: folks are already saving seats at the Lakeside Tavern for tonight's gathering!"
            ];
            if (wCond.length > 0) {
                poolM.push("We left Widgetwick under " + wCond + " skies—the river trail makes a lovely walk!");
            }
            return poolM[Math.floor(Math.random() * poolM.length)];
        }
        if (originRealm === "elven") {
            var poolE = [
                "Back in Imladris Glade, the Forest Ents were gathering for a very unhurried Entmoot around the Council Ring!",
                "Alqualondë and Vingilot were gliding right up to the bank of Swan Lagoon as I left Imladris!",
                "Caelumir and Taurielis were holding an archery contest in the woodland glade—silver arrows everywhere!",
                "Lindirion's golden harp echoed all the way past the mossy timber bridges of Imladris today."
            ];
            return poolE[Math.floor(Math.random() * poolE.length)];
        }
        if (originRealm === "duskhollow") {
            var poolD = [
                "Up in Duskhollow Village, Corvus has been keeping watch from the Moon-Bell Tower since noon!",
                "Vesper's brick bread oven and Garrick's smokehouse are already warming up for moonrise in Duskhollow!",
                "Orrin and Yrsa just finished curing a fresh batch of alpine hides in Duskhollow's tanning yard!"
            ];
            return poolD[Math.floor(Math.random() * poolD.length)];
        }
        if (originRealm === "kragdur") {
            var poolK = [
                "Up north across Widgetwick Lake in Kragdûr, Orik's iron minecarts have been rolling non-stop all morning!",
                "Hrothgar's blast furnace and Soot's bellows are lighting up the whole granite cliffside in Kragdûr!",
                "Captain Dís and Barnacle just loaded a fresh ore barge on Kragdûr's Widgetwick Lake pier!",
                "Valka and Sparkle uncovered a glittering new sapphire seam in Kragdûr's East Crystal Vein!"
            ];
            return poolK[Math.floor(Math.random() * poolK.length)];
        }
        if (originRealm === "vilewick") {
            var poolV = [
                "Down in Vilewick Under-Lair, Chompers tried to swallow Bramble's boots again—days-since-incident is back to 000!",
                "Oozbert's bouncy slimes are thriving in Vilewick's mossy pasture—Big Jiggle tried to hug him whole!",
                "Vexia's Doom Cauldron brewed a lovely batch of Mint-Sulfur Brimstone Cider in Vilewick today!"
            ];
            return poolV[Math.floor(Math.random() * poolV.length)];
        }
        if (originRealm === "mrglmire") {
            var poolMg = [
                "Out at Mrglmire Cove, Chieftain Rrlglug slipped off the main boardwalk into the lagoon and pretended it was an inspection!",
                "Grrlgl counted eighteen tadpoles in the Mud Spawning Pools at Mrglmire Cove—though one might be an ordinary frog!",
                "The Tidefin fishers hauled a crate of shiny pearls onto the Clam Market sand at Mrglmire Cove this morning!"
            ];
            return poolMg[Math.floor(Math.random() * poolMg.length)];
        }
        var poolU = [
            "Down in The Under-Canopy, Pip-Mew, Bento, and Skillet are having a three-race Great Kettle cook-off!",
            "Elder Grumble was counting his shiny brass button hoard in Scrapwick Burrow before I set out!",
            "Fizz's latest potion puffed bright purple smoke right out the brewery doorway—classic Under-Canopy!",
            "Barley and Twig were arguing over who caught the bigger creek-trout down at Angler's Dock!"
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
            { id: "ingrid", goods: "spices & woven cloth",  line: "Brought crisp Widgetwick linen and market spices to trade today!" },
            { id: "astrid", goods: "warm honey-bread",      line: "Freshly baked Widgetwick sourdough & cinnamon loaves for our neighbors!" },
            { id: "tove",   goods: "wildflower honey jars", line: "Pure golden Widgetwick honey—sweetest jar in the three valleys!" },
            { id: "maren",  goods: "orchard cider & apples", line: "Trading crisp autumn apples and warm spiced cider from Widgetwick!" },
            { id: "hakon",  goods: "forged iron hinges",    line: "Delivering sturdy Widgetwick ironwork and trading for woodland herbs." },
            { id: "felyne_ginger", goods: "cinnamon buns",  line: "*Purr!* Brought fresh Widgetwick bakery buns to share with everyone!" }
        ],
        "elven": [
            { id: "idril",     goods: "honey-lembas wafers", line: "Warm lembas wafers from Imladris Glade for our good neighbors!" },
            { id: "thalorien", goods: "silver leaf clasps",  line: "Trading hand-forged river-silver clasps from the Elven valley." },
            { id: "miriel",    goods: "star-woven silk",     line: "Brought bolts of luminous elven silk to barter in the daylight." },
            { id: "elanor",    goods: "athelas herbal tea",  line: "Sharing fragrant healing herbs gathered beside the Bruinen falls." },
            { id: "calenon",   goods: "golden pear nectar",  line: "Trading bottles of chilled golden orchard nectar from Imladris!" },
            { id: "mycelin_dewdrop", goods: "mint-dew vials", line: "Brought cool Mirror-Pool dew tonics from Imladris Glade!" }
        ],
        "undercanopy": [
            { id: "nyx",    goods: "brass bells & ribbons",  line: "*Jingle!* Finest Under-Canopy brass bells—fair daytime Melynx barter!" },
            { id: "pipmew", goods: "chanterelle spice jars", line: "*Mrrp!* Trading golden chanterelle broth spice from The Under-Canopy!" },
            { id: "bento",  goods: "smoked creek trout",     line: "Order up, meowster! Freshly smoked trout skewers from Meowstead!" },
            { id: "pippin", goods: "polished brass buttons", line: "Heheh! Got gleaming buttons and sturdy goblin twine to trade!" },
            { id: "glimmer", goods: "glowcap lantern oil",   line: "Brought luminous blue spore-oil so your evening lanterns shine bright!" },
            { id: "cog",    goods: "tinkered brass gears",   line: "Delivered precision goblin hinges & gears—works like magic!" }
        ],
        "duskhollow": [
            { id: "freydis", goods: "smoked alpine venison", line: "Freshly cured alpine venison and silver-pine wool from Duskhollow!" },
            { id: "sylvi",   goods: "moonmint & night-sage", line: "Trading glowing moonmint bundles harvested in the Duskhollow gorge!" },
            { id: "linnea",  goods: "nocturnal beeswax",     line: "Golden beeswax tapers from Duskhollow—burns bright till dawn!" },
            { id: "orrin",   goods: "fur-lined cloaks",      line: "Brought warm mountain cloaks tanned in Duskhollow's craft row!" }
        ],
        "kragdur": [
            { id: "havard",      goods: "refined iron & steel ingots", line: "Freshly smelted Kragdûr steel ingots straight from the north mines!" },
            { id: "valka",       goods: "cut sapphires & silver ore",  line: "Assayed Beor silver and faceted sapphires from Kragdûr's crystal vein!" },
            { id: "orik",        goods: "anthracite forge-coal",       line: "Clean-burning mountain coal and raw iron ore hauled off the West Gantry!" },
            { id: "brenna",      goods: "copper & brass bars",         line: "Sturdy Kragdûr copper and brass ingots—fair Knurla weight for every neighbor!" },
            { id: "gob_ratchet", goods: "resonant quartz & gears",     line: "Heheh! Trading shiny Kragdûr quartz crystals for Under-Canopy glowcap oil!" }
        ],
        "vilewick": [
            { id: "rattles", goods: "definitely normal human groceries", forceDest: "main", disguiseSprite: Config.assetUrl("vile_mustache_rattles.png"), line: "🥸 Hello fellow skin-havers! Just casually inspecting Widgetwick's cinnamon pies!" },
            { id: "pips",    goods: "top-secret bakery reconnaissance",  forceDest: "main", line: "🥧 Totally not scouting Astrid's cinnamon pie oven for Commander Vorn! Carry on!" },
            { id: "gribble", goods: "sinister parchment & wax seals",    line: "Polite greetings from Vilewick! Brought evil-grade wax seals and mint slime jelly!" },
            { id: "sable",   goods: "glowing cave-crystals",             line: "Freshly polished crystals from Vilewick's Under-Lair—strictly non-cursed!" },
            { id: "bramble", goods: "exotic carnivorous seedlings",      line: "Trading baby snap-ferns from Vilewick! Just don't dangle fingers near the pot!" }
        ],
        "mrglmire": [
            { id: "mmrrsh",   goods: "lagoon pearls & Giant Clams",      line: "Mrrgl! Three shiny clams for one dry-lander trinket—fair Mrglmire Cove bargain!" },
            { id: "skrrk",    goods: "sun-dried kelp & smoked reef-fish", line: "Freshly cured reef-fish straight off the driftwood racks of Mrglmire Cove!" },
            { id: "gulgurgl", goods: "singing spiral conches",           line: "Hold this conch to your ear—hears the tide all the way from Mrglmire Cove!" }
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
                root.tripDeparting(tr.origin, tr.id);
            }
            if (tr.departing && (nowMs - tr.departStartedMs) >= 75000) {
                removedAny = true;
            } else {
                kept.push(tr);
            }
        }
        if (removedAny) {
            activeTrips = kept;
            nextLaunchMs = nowMs + (15 + Math.random() * 15) * 60 * 1000;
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
