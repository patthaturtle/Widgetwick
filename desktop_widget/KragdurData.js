// KragdurData.js - Kragdûr (All-Stone Dwarven Mining Village North of Widgetwick Lake)
// 38 residents: 32 Dwarves (12 M, 12 F, 8 Children) + 6 Goblin Miners & Assistants
// 27 stone & burrow structures (38 exact drawn beds/cots), live Sheep & Pack-Mules,
// automated Minecart & Widgetwick Lake Ore Barge, and exact 8px A* collision pathfinding.
.pragma library
.import "VillageConfig.js" as Config

var BUILDINGS = [
    // ── BESPOKE INDUSTRIAL & CIVIC STONE HALLS (Snug right beside main avenues!) ──
    { id: "foundry",   label: "Grand Blast Smeltery & Foundry",  bounds: { x1: 166,  y1: 320, x2: 336,  y2: 426 }, doorX: 251 },
    { id: "plaza",     label: "Ore Trade Plaza",                 bounds: { x1: 402,  y1: 290, x2: 556,  y2: 436 }, open: true },
    { id: "toolshop",  label: "Toolsmith & Minecart Wright",     bounds: { x1: 580,  y1: 332, x2: 704,  y2: 426 }, doorX: 642 },
    { id: "bakery",    label: "Dwarven Hearth Bakery",           bounds: { x1: 814,  y1: 334, x2: 916,  y2: 426 }, doorX: 865 },
    { id: "council",   label: "Clan Council & Guild Hall",       bounds: { x1: 1062, y1: 314, x2: 1212, y2: 426 }, doorX: 1137 },
    { id: "assay",     label: "Assay & Gem-Cutting Hall",        bounds: { x1: 1268, y1: 314, x2: 1412, y2: 426 }, doorX: 1340 },
    { id: "meadhall",  label: "Great Dwarven Mead Hall",         bounds: { x1: 166,  y1: 480, x2: 534,  y2: 612 }, doorX: 365 },
    { id: "stables",   label: "East Mule & Sheep Stables",       bounds: { x1: 1268, y1: 474, x2: 1426, y2: 536 }, doorX: 1347 },
    { id: "brewery",   label: "Dwarven Brewery & Cooperage",     bounds: { x1: 190,  y1: 756, x2: 302,  y2: 834 }, doorX: 246 },
    { id: "masonry",   label: "Stonecutter's Masonry Shop",      bounds: { x1: 1314, y1: 658, x2: 1426, y2: 748 }, doorX: 1370 },
    { id: "harbor",    label: "Harbor Master's Stone Depot",     bounds: { x1: 870,  y1: 650, x2: 950,  y2: 714 }, doorX: 910 },

    // ── 12 ALL-STONE DWARVEN CLAN COTTAGES (30 beds + 2 in Mead Hall = 32 real beds) ──
    { id: "home_01",   label: "Foreman's Stone House",           bounds: { x1: 192,  y1: 656, x2: 298,  y2: 734 }, doorX: 245 },
    { id: "home_02",   label: "West-Cliff Stone Cottage",        bounds: { x1: 46,   y1: 532, x2: 138,  y2: 610 }, doorX: 92 },
    { id: "home_03",   label: "East-Meadow Stone Cottage",       bounds: { x1: 924,  y1: 526, x2: 1030, y2: 610 }, doorX: 977 },
    { id: "home_04",   label: "Creek-West Stone Cottage",        bounds: { x1: 584,  y1: 526, x2: 698,  y2: 610 }, doorX: 641 },
    { id: "home_05",   label: "Creek-East Stone Cottage",        bounds: { x1: 806,  y1: 526, x2: 912,  y2: 610 }, doorX: 859 },
    { id: "home_06",   label: "Guild-South Stone Cottage",       bounds: { x1: 1062, y1: 526, x2: 1176, y2: 610 }, doorX: 1119 },
    { id: "home_07",   label: "SE Quarry-Lane Stone Cottage",    bounds: { x1: 1062, y1: 756, x2: 1166, y2: 834 }, doorX: 1114 },
    { id: "home_08",   label: "West-Cove Stone Cottage",         bounds: { x1: 310,  y1: 656, x2: 414,  y2: 734 }, doorX: 362 },
    { id: "home_10",   label: "South-Shore Stone Cottage",       bounds: { x1: 312,  y1: 756, x2: 418,  y2: 834 }, doorX: 365 },
    { id: "home_11",   label: "East-Cove Stone Cottage",         bounds: { x1: 1062, y1: 656, x2: 1168, y2: 734 }, doorX: 1115 },
    { id: "home_12",   label: "Quarry-Side Stone Cottage",       bounds: { x1: 1192, y1: 656, x2: 1298, y2: 734 }, doorX: 1245 },
    { id: "home_13",   label: "South-East Stone Cottage",        bounds: { x1: 1192, y1: 756, x2: 1298, y2: 834 }, doorX: 1245 },

    // ── SW GOBLIN DISTRICT (All 4 Miniature Goblin Burrow-Shacks clustered in bottom-left corner!) ──
    { id: "gob_shack_1", label: "Goblin District · Sapper Burrow",   bounds: { x1: 52,   y1: 678, x2: 102,  y2: 728 }, doorX: 77 },
    { id: "gob_shack_2", label: "Goblin District · Tinker Burrow",   bounds: { x1: 112,  y1: 678, x2: 162,  y2: 728 }, doorX: 137 },
    { id: "gob_shack_3", label: "Goblin District · Lantern Burrow",  bounds: { x1: 52,   y1: 772, x2: 102,  y2: 822 }, doorX: 77 },
    { id: "gob_shack_4", label: "Goblin District · Dockhand Burrow", bounds: { x1: 112,  y1: 772, x2: 162,  y2: 822 }, doorX: 137 }
];

// Live Mountain Sheep & Pack-Mules in the East Stables Pasture (1276..1416, 544..608)
var SHEEP = [
    { name: "Flint",   x: 1300, y: 584, stallX: 1384, stallY: 514 },
    { name: "Granite", x: 1348, y: 596, stallX: 1404, stallY: 516 },
    { name: "Pebble",  x: 1388, y: 580, stallX: 1394, stallY: 525 }
];
var MULES = [
    { name: "Anvil",   x: 1316, y: 556, stallX: 1296, stallY: 518 },
    { name: "Boulder", x: 1372, y: 558, stallX: 1348, stallY: 518 }
];

var JOB_MAP = {
    orik:         { type: "mine",    label: "Mining iron & coal" },
    hrothgar:     { type: "forge",   label: "Forging steel ingots" },
    gannel:       { type: "masonry", label: "Carving granite blocks" },
    undin:        { type: "mine",    label: "Mining gold veins" },
    dondar:       { type: "hoist",   label: "Cranking deep-shaft windlass" },
    korgan:       { type: "crystal", label: "Mining crystal veins" },
    havard:       { type: "market",  label: "Trading ore crates" },
    thorv:        { type: "tavern",  label: "Pouring dwarven stout" },
    nado:         { type: "pier",    label: "Loading Widgetwick Lake ore pier" },
    vermund:      { type: "watch",   label: "Patrolling mine gates" },
    thorgir:      { type: "stables", label: "Tending mules & sheep" },
    brevik:       { type: "music",   label: "Playing mountain cittern" },
    iorunn:       { type: "assay",   label: "Assaying gold & council ledgers" },
    hvedra:       { type: "brew",    label: "Brewing honey-mead & stout" },
    valka:        { type: "gem",     label: "Cutting mountain sapphires" },
    sigrun:       { type: "mill",    label: "Running waterwheel stamp-mill" },
    aldis:        { type: "forge",   label: "Pouring molten ingots" },
    morran:       { type: "tinker",  label: "Repairing minecart axles" },
    helva:        { type: "mine",    label: "Directing gantry ore-carts" },
    runa:         { type: "bake",    label: "Baking hearth loaves & mushrooms" },
    gerd:         { type: "guard",   label: "Guarding Gold Vault-Gate" },
    dis:          { type: "pier",    label: "Captaining Widgetwick Lake ore barge" },
    brenna:       { type: "market",  label: "Loading pack-mule ore wagon" },
    keldra:       { type: "masonry", label: "Engraving runic lintels" },
    orin:         { type: "errand",  label: "Hauling iron ore buckets" },
    borik:        { type: "forge",   label: "Apprenticing at foundry" },
    kaeld:        { type: "hoist",   label: "Coiling windlass ropes" },
    torg:         { type: "pier",    label: "Stacking pier ore crates" },
    kelda:        { type: "crystal", label: "Sorting turquoise crystals" },
    vira:         { type: "gem",     label: "Polishing raw gems" },
    nissa:        { type: "bake",    label: "Picking cave mushrooms" },
    thri:         { type: "stables", label: "Feeding sheep" },
    gob_clank:    { type: "mine",    label: "Sapping narrow iron seams" },
    gob_ratchet:  { type: "tinker",  label: "Greasing minecart rails" },
    gob_sparkle:  { type: "crystal", label: "Scavenging shiny quartz" },
    gob_soot:     { type: "forge",   label: "Pumping blast bellows" },
    gob_wick:     { type: "lamp",    label: "Refilling glowcap mine-lamps" },
    gob_barnacle: { type: "pier",    label: "Loading Widgetwick barge crates" },
    bofur:        { type: "mine",    label: "Mining NW cave iron veins" },
    rurik:        { type: "mine",    label: "Hauling deep iron-seam ore" },
    thrain:       { type: "mine",    label: "Mining deep gold seams" },
    balin:        { type: "guard",   label: "Guarding Grand Vault Hall" },
    dori:         { type: "crystal", label: "Harvesting upper crystal reefs" },
    nori:         { type: "crystal", label: "Mining deep NE amethyst veins" },
    gob_nib:      { type: "mine",    label: "Hauling underground minecarts" },
    gob_glim:     { type: "crystal", label: "Picking upper crystal clusters" },
    gob_brik:     { type: "mine",    label: "Shoring west cave timbers" },
    gob_fizz:     { type: "crystal", label: "Sorting glowing crystal shards" },
    gob_grub:     { type: "forge",   label: "Hauling foundry coal sacks" },
    gob_tink:     { type: "masonry", label: "Running quarry & pier crates" }
};

function _v(id, name, role, gender, isChild, species, homeX, homeY, bedX, bedY, workSpots, hallX, hallY, thoughts, hallDir, lunchPt, spriteId) {
    var base = Config.assetUrl("krag_") + (spriteId || id);
    var job = JOB_MAP[id] || { type: "mine", label: "Working the hold" };
    return {
        id: id, name: name, role: role, gender: gender, isChild: !!isChild, species: species,
        jobType: job.type, jobLabel: job.label,
        sprite: base + ".png", actionSprite: base + "_action.png",
        home: { x: homeX, y: homeY }, bed: { x: bedX, y: bedY },
        work: workSpots[0], workSpots: workSpots,
        hall: { x: hallX, y: hallY, dir: (hallDir !== undefined ? hallDir : 3) },
        lunch: lunchPt || { x: hallX, y: hallY, dir: 3 },
        thoughts: thoughts
    };
}

// All 38 Kragdûr residents (exact beds, Grand Mead Hall Evening Feast seats, Midday Lunch spots & work spots!)
// Miners with `inMine: true` walk into the dark mine mouths and disappear underground for a shift;
// Crystal-vein & outdoor quarry miners visibly swing their pickaxe directly at the crystal clusters & ore veins!
var VILLAGERS = [
    // ── GRAND MEAD HALL QUARTERS (166..534, 480..612) -> Beds (189,517) & (219,517) ──
    _v("thorv", "Thorv", "Tavernkeeper & Hearth-Master", "male", false, "dwarf", 268, 558, 189, 517,
        [{ x: 276, y: 516, dir: 0 }, { x: 320, y: 516, dir: 0 }, { x: 350, y: 554, dir: 3 }], 276, 516,
        ["Hot stone-brewed stout fresh from the cellar.", "Nothing warms a miner's bones like the Mead Hall hearth."], 0,
        { x: 298, y: 516, dir: 0 }),
    _v("hvedra", "Hvedra", "Master Mead-Brewer", "female", false, "dwarf", 258, 558, 219, 517,
        [{ x: 246, y: 812, dir: 3 }, { x: 228, y: 816, dir: 1 }, { x: 316, y: 516, dir: 0 }], 316, 516,
        ["Tapping honey-mead down in the SW Brewery.", "Barges brought Widgetwick wildflower honey for this batch."], 0,
        { x: 324, y: 516, dir: 0 }),

    // ── HOME_01 (192..298, 656..734) -> Beds (213,693), (277,693), Child (279,711) ──
    _v("undin", "Undin", "Chief Gold-Vein Miner", "male", false, "dwarf", 232, 718, 213, 693,
        [{ x: 492, y: 68, dir: 3, inMine: true, mineLabel: "West Cave Gold Seam" }, { x: 496, y: 146, dir: 3, inMine: true, mineLabel: "West Gold Ore Pile" }, { x: 534, y: 82, dir: 3, inMine: true, mineLabel: "Deep Gold Pocket" }], 284, 542,
        ["Good gold ribbon running deep inside the West Cave.", "Sigrún's stamp-mill crushes our ore twice as fast."], 3,
        { x: 454, y: 384, dir: 3 }),
    _v("sigrun", "Sigrún", "Waterwheel Stamp-Mill Engineer", "female", false, "dwarf", 260, 718, 277, 693,
        [{ x: 924, y: 266, dir: 3 }, { x: 954, y: 246, dir: 1 }, { x: 642, y: 394, dir: 3 }], 304, 570,
        ["The waterfall turns our stamp-mill steady.", "Ratchet greased the axle. Barely a creak today."], 2,
        { x: 864, y: 398, dir: 3 }),
    _v("kaeld", "Kaeld", "Windlass Rope-Boy", "male", true, "dwarf", 246, 720, 279, 711,
        [{ x: 192, y: 262, dir: 3 }, { x: 214, y: 264, dir: 1 }, { x: 804, y: 274, dir: 0 }], 422, 588,
        ["Helping Dóndar crank iron buckets up from the shaft.", "Watch me skip pebbles from Bridge One."], 3,
        { x: 462, y: 390, dir: 3 }),

    // ── HOME_02 (46..138, 532..610) -> Beds (67,569) & (117,569) ──
    _v("dondar", "Dóndar", "Deep-Shaft Windlass Operator", "male", false, "dwarf", 84, 594, 67, 569,
        [{ x: 192, y: 262, dir: 3 }, { x: 162, y: 260, dir: 2 }, { x: 218, y: 262, dir: 1 }], 306, 542,
        ["Hauling raw iron up the NW Deep-Shaft.", "Keep the brazier lit so night shift sees the winch."], 3,
        { x: 306, y: 542, dir: 3 }),
    _v("helva", "Helva", "Ore-Cart Track Foreman", "female", false, "dwarf", 104, 594, 117, 569,
        [{ x: 454, y: 262, dir: 3 }, { x: 528, y: 262, dir: 3 }, { x: 354, y: 260, dir: 3 }], 422, 548,
        ["Another cart of iron and coal rolled onto the gantry.", "Clank-K and Ratchet keep those rails clean."], 3,
        { x: 450, y: 334, dir: 3 }),

    // ── HOME_03 (924..1030, 526..610) -> Beds (945,563), (1009,563), Child (1011,587) ──
    _v("orik", "Orik", "Master Iron Miner", "male", false, "dwarf", 964, 592, 945, 563,
        [{ x: 256, y: 66, dir: 3, inMine: true, mineLabel: "West Iron Gallery" }, { x: 344, y: 66, dir: 3, inMine: true, mineLabel: "West Coal Gallery" }, { x: 422, y: 150, dir: 3, inMine: true, mineLabel: "Deep Ore Sorting Deck" }, { x: 422, y: 262, dir: 3 }], 262, 542,
        ["Solid iron veins in the West Gallery this week.", "Good pickaxe, solid helmet. That's all a miner needs."], 3,
        { x: 262, y: 542, dir: 3 }),
    _v("aldis", "Aldís", "Bellows & Ingot-Pourer", "female", false, "dwarf", 990, 592, 1009, 563,
        [{ x: 224, y: 390, dir: 3 }, { x: 268, y: 390, dir: 3 }, { x: 362, y: 386, dir: 1 }], 338, 570,
        ["Pouring steel bars alongside Hrothgar.", "Soot pumps the bellows faster than any two dwarves."], 1,
        { x: 432, y: 374, dir: 2 }),
    _v("orin", "Orin", "Ore-Runner Boy", "male", true, "dwarf", 978, 596, 1011, 587,
        [{ x: 368, y: 384, dir: 1 }, { x: 444, y: 266, dir: 3 }, { x: 454, y: 378, dir: 3 }], 382, 588,
        ["Running iron nuggets from Orik's gantry to the Foundry.", "My brass cap only slips when I sprint."], 3,
        { x: 866, y: 410, dir: 3 }),

    // ── HOME_04 (584..698, 526..610) -> Beds (605,563), (677,563), Child (679,587) ──
    _v("hrothgar", "Hrothgar", "Master Blacksmith & Clan Elder", "male", false, "dwarf", 624, 592, 605, 563,
        [{ x: 250, y: 378, dir: 3 }, { x: 200, y: 384, dir: 3 }, { x: 300, y: 384, dir: 3 }], 328, 542,
        ["Tempering steel for Widgetwick and Duskhollow.", "Three anvils. Every bar rings true as granite."], 3,
        { x: 476, y: 392, dir: 3 }),
    _v("morran", "Mórran", "Toolsmith & Minecart Wright", "female", false, "dwarf", 656, 592, 677, 563,
        [{ x: 616, y: 394, dir: 3 }, { x: 668, y: 394, dir: 3 }, { x: 642, y: 408, dir: 0 }], 402, 548,
        ["Riveting fresh pick-heads and iron cart wheels.", "If a cart jumps the rail, bring it to my bench."], 3,
        { x: 518, y: 372, dir: 1 }),
    _v("borik", "Borik", "Forge-Apprentice Boy", "male", true, "dwarf", 640, 596, 679, 587,
        [{ x: 294, y: 398, dir: 3 }, { x: 632, y: 404, dir: 3 }, { x: 492, y: 384, dir: 3 }], 402, 588,
        ["Hrothgar let me hammer my first iron nail today!", "Sparks off the anvils look like little stars."], 3,
        { x: 496, y: 390, dir: 3 }),

    // ── HOME_05 (806..912, 526..610) -> Beds (827,563), (891,563), Child (893,587) ──
    _v("korgan", "Korgan", "Gem-Vein Prospector", "male", false, "dwarf", 846, 592, 827, 563,
        [{ x: 1162, y: 222, dir: 3 }, { x: 1218, y: 74, dir: 3, inMine: true, mineLabel: "East Crystal Cavern" }, { x: 1450, y: 196, dir: 2, inMine: true, mineLabel: "NE Crystal Sanctuary" }], 382, 520,
        ["East Crystal Vein is clean this season.", "Sparkle turned up a fist-sized amethyst cluster in the NE cove."], 0,
        { x: 382, y: 520, dir: 0 }),
    _v("valka", "Valka", "Master Gemcutter", "female", false, "dwarf", 872, 592, 891, 563,
        [{ x: 1312, y: 372, dir: 3 }, { x: 1368, y: 372, dir: 3 }, { x: 1340, y: 400, dir: 3 }], 402, 520,
        ["Faceting sapphires for Thalorien's jewelsmithy in Imladris.", "Steady hands. Every raw stone cuts clean if you're patient."], 0,
        { x: 522, y: 334, dir: 3 }),
    _v("kelda", "Kelda", "Crystal-Sorter Girl", "female", true, "dwarf", 860, 596, 893, 587,
        [{ x: 1192, y: 222, dir: 3 }, { x: 1354, y: 230, dir: 3 }, { x: 1338, y: 408, dir: 3 }], 480, 588,
        ["Sorting turquoise and violet shards off the crystal spires.", "Sparkle knows which quartz glows brightest after dusk."], 3,
        { x: 506, y: 334, dir: 3 }),

    // ── HOME_06 (1062..1176, 526..610) -> Beds (1083,563), (1155,563), Child (1157,587) ──
    _v("havard", "Havard", "Clan Ore Merchant", "male", false, "dwarf", 1102, 592, 1083, 563,
        [{ x: 432, y: 330, dir: 0 }, { x: 526, y: 330, dir: 0 }, { x: 478, y: 396, dir: 3 }], 422, 520,
        ["Iron, gold, and sapphires. Fair weight for every valley.", "Widgetwick's flour barges always meet our ore halfway."], 0,
        { x: 432, y: 330, dir: 0 }),
    _v("iorunn", "Íorûnn", "Chief Assayer & Guild Steward", "female", false, "dwarf", 1134, 592, 1155, 563,
        [{ x: 1136, y: 386, dir: 3 }, { x: 1110, y: 386, dir: 2 }, { x: 1340, y: 386, dir: 3 }], 382, 548,
        ["Balancing Kragdûr's ore ledgers for the Clan Council.", "Every bar leaving our pier carries the guild purity stamp."], 3,
        { x: 454, y: 350, dir: 2 }),
    _v("vira", "Vira", "Gem-Polisher Apprentice", "female", true, "dwarf", 1118, 596, 1157, 587,
        [{ x: 1354, y: 398, dir: 3 }, { x: 1136, y: 404, dir: 3 }, { x: 524, y: 382, dir: 3 }], 500, 588,
        ["Polishing raw quartz till it catches the light.", "Íorûnn lets me weigh silver nuggets on the brass scales."], 3,
        { x: 434, y: 392, dir: 3 }),

    // ── HOME_07 (1062..1166, 756..834) -> Beds (1083,793) & (1145,793) ──
    _v("vermund", "Vermûnd", "Mine-Gate Warden · Night Watch", "male", false, "dwarf", 1100, 818, 1083, 793,
        [{ x: 176, y: 274, dir: 3 }, { x: 420, y: 274, dir: 3 }, { x: 724, y: 274, dir: 3 }, { x: 1244, y: 274, dir: 3 }, { x: 766, y: 634, dir: 0 }], 348, 542,
        ["North Mine Avenue and the bridges are quiet. All shafts clear.", "Nothing gets past the gatehouse watch."], 3,
        { x: 348, y: 542, dir: 3 }),
    _v("gerd", "Gerd", "Vault-Gate Shieldmaiden", "female", false, "dwarf", 1128, 818, 1145, 793,
        [{ x: 702, y: 248, dir: 0 }, { x: 748, y: 248, dir: 0 }, { x: 766, y: 452, dir: 0 }], 480, 520,
        ["Standing watch beside the Gold Vault-Gate.", "Kragdûr's vaults are locked tight day and night."], 0,
        { x: 480, y: 520, dir: 0 }),

    // ── HOME_08 (310..414, 656..734) -> Beds (331,693) & (393,693) ──
    _v("brevik", "Brevik", "Stone-Skald & Chronicler", "male", false, "dwarf", 350, 718, 331, 693,
        [{ x: 444, y: 360, dir: 2 }, { x: 366, y: 526, dir: 0 }, { x: 1136, y: 398, dir: 3 }], 366, 526,
        ["Rehearsing the Ballad of the Deep Veins by the hearths.", "Cittern sounds best when the Mead Hall's full."], 0,
        { x: 444, y: 360, dir: 2 }),
    _v("brenna", "Brenna", "Caravan Teamster", "female", false, "dwarf", 378, 718, 393, 693,
        [{ x: 658, y: 496, dir: 1 }, { x: 432, y: 420, dir: 3 }, { x: 94, y: 452, dir: 1 }], 480, 548,
        ["Hitching the mules to the wagon for the Duskhollow pass.", "Ingots stacked tight and strapped down."], 3,
        { x: 524, y: 392, dir: 3 }),

    // ── HOME_10 (312..418, 756..834) -> Beds (333,793), (397,793), Child (399,811) ──
    _v("nado", "Nado", "Harbor Master & Wharfinger", "male", false, "dwarf", 352, 818, 333, 793,
        [{ x: 910, y: 694, dir: 0 }, { x: 846, y: 766, dir: 1 }, { x: 774, y: 774, dir: 0 }], 348, 542,
        ["Checking manifests on the ore pier.", "Nothing beats a mug of Hvedra's stout after docking."], 3,
        { x: 432, y: 384, dir: 3 }),
    _v("dis", "Dís", "Ore-Barge Captain", "female", false, "dwarf", 382, 818, 397, 793,
        [{ x: 742, y: 786, dir: 0 }, { x: 822, y: 786, dir: 0 }, { x: 910, y: 702, dir: 3 }], 460, 520,
        ["Trimming the mooring lines on the ore barge.", "Three tons of iron bound south for Widgetwick's pier."], 0,
        { x: 460, y: 520, dir: 0 }),
    _v("torg", "Torg", "Pier Crate-Runner", "male", true, "dwarf", 366, 822, 399, 811,
        [{ x: 726, y: 774, dir: 2 }, { x: 846, y: 776, dir: 1 }, { x: 910, y: 706, dir: 3 }], 460, 588,
        ["Racing Barnacle to stack ore crates on the pier.", "You can see Widgetwick's bakery smoke across the lake."], 3,
        { x: 850, y: 392, dir: 3 }),

    // ── HOME_11 (1062..1168, 656..734) -> Beds (1083,693) & (1147,693) ──
    _v("thorgir", "Thorgir", "Sheep & Mule-Master", "male", false, "dwarf", 1102, 718, 1083, 693,
        [{ x: 1346, y: 520, dir: 0 }, { x: 1296, y: 572, dir: 2 }, { x: 1384, y: 572, dir: 1 }], 500, 520,
        ["Brushing down the pack-mules and sheep.", "Nothing climbs a rocky switchback like a Kragdûr mule."], 0,
        { x: 500, y: 520, dir: 0 }),
    _v("thri", "Thri", "Shepherd Girl", "female", true, "dwarf", 1130, 718, 1147, 693,
        [{ x: 1336, y: 584, dir: 2 }, { x: 1368, y: 592, dir: 1 }, { x: 1310, y: 592, dir: 0 }], 334, 588,
        ["Feeding clover to the sheep.", "The little lamb tried to nibble my braid again."], 3,
        { x: 878, y: 392, dir: 3 }),

    // ── HOME_12 (1192..1298, 656..734) -> Beds (1213,693) & (1277,693) ──
    _v("gannel", "Gannel", "High Stonecutter & Rune-Mason", "male", false, "dwarf", 1232, 718, 1213, 693,
        [{ x: 1354, y: 716, dir: 3 }, { x: 1348, y: 786, dir: 0 }, { x: 1386, y: 800, dir: 1 }], 254, 570,
        ["Dressing ashlar granite for the stone halls.", "Every corner quoin is squared to last."], 2,
        { x: 254, y: 570, dir: 2 }),
    _v("keldra", "Keldra", "Stone-Arch Engraver", "female", false, "dwarf", 1262, 718, 1277, 693,
        [{ x: 1384, y: 716, dir: 3 }, { x: 1332, y: 808, dir: 2 }, { x: 1370, y: 760, dir: 0 }], 288, 570,
        ["Carving knotwork along the lintels in the masonry yard.", "Granite keeps every chisel mark clean."], 1,
        { x: 288, y: 570, dir: 1 }),

    // ── HOME_13 (1192..1298, 756..834) -> Beds (1213,793) & (1277,793) ──
    _v("runa", "Rúna", "Hearth Baker & Mushroom Grower", "female", false, "dwarf", 1232, 818, 1213, 793,
        [{ x: 864, y: 394, dir: 3 }, { x: 960, y: 384, dir: 3 }, { x: 996, y: 408, dir: 3 }], 460, 548,
        ["Rye loaves and cave-mushrooms straight from the stone oven.", "Miners always grab a hand-pie before heading north."], 3,
        { x: 864, y: 394, dir: 3 }),
    _v("nissa", "Nissa", "Mushroom-Basket Helper", "female", true, "dwarf", 1260, 818, 1277, 793,
        [{ x: 952, y: 368, dir: 0 }, { x: 1004, y: 368, dir: 0 }, { x: 884, y: 406, dir: 3 }], 356, 588,
        ["Picking cave-mushrooms from the loam beds.", "You can smell Rúna's pies clear from Bridge Two."], 3,
        { x: 884, y: 406, dir: 3 }),

    // ── 6 GOBLIN MINERS & ASSISTANTS (ALL 4 Burrows in SW Goblin District = 6 exact cots!) ──
    // gob_shack_1 (52..102, 678..728) -> Cots (65,705) & (89,705)
    _v("gob_clank", "Clank-K", "Goblin Tunnel Sapper", "male", true, "goblin", 72, 716, 65, 705,
        [{ x: 492, y: 66, dir: 3, inMine: true, mineLabel: "West Gold Seam" }, { x: 132, y: 74, dir: 3, inMine: true, mineLabel: "NW Natural Mine Cave" }, { x: 438, y: 262, dir: 3 }], 256, 594,
        ["Dwarves are too broad for the side-seams. I squeeze right in.", "Best corner of Kragdûr, the Goblin District."], 3,
        { x: 436, y: 348, dir: 2 }),
    _v("gob_ratchet", "Ratchet", "Goblin Cart-Track Tinker", "male", true, "goblin", 84, 716, 89, 705,
        [{ x: 386, y: 260, dir: 3 }, { x: 492, y: 262, dir: 3 }, { x: 642, y: 414, dir: 3 }, { x: 916, y: 274, dir: 3 }], 280, 594,
        ["Oiled every rail spike from the West Adit to the gantry.", "Mórran gave me two brass gears for fixing the waterwheel pin."], 3,
        { x: 516, y: 352, dir: 1 }),

    // gob_shack_2 (112..162, 678..728) -> Cots (125,705) & (146,705)
    _v("gob_sparkle", "Sparkle", "Goblin Crystal Scavenger", "female", true, "goblin", 132, 716, 125, 705,
        [{ x: 1192, y: 222, dir: 3 }, { x: 1296, y: 92, dir: 3, inMine: true, mineLabel: "East Crystal Grotto" }, { x: 1474, y: 266, dir: 2, inMine: true, mineLabel: "NE Deep Sanctuary" }], 304, 594,
        ["Chipping blue and purple quartz off the upper reefs.", "Valka trades mushroom tarts for every cluster I bring back."], 3,
        { x: 494, y: 334, dir: 3 }),
    _v("gob_soot", "Soot", "Goblin Bellows-Pumper", "male", true, "goblin", 140, 716, 146, 705,
        [{ x: 248, y: 398, dir: 3 }, { x: 212, y: 398, dir: 3 }, { x: 362, y: 408, dir: 1 }], 442, 588,
        ["Pumping Hrothgar's bellows till the furnace roars.", "Soot on my nose just means I did my shift."], 3,
        { x: 442, y: 588, dir: 3 }),

    // gob_shack_3 (52..102, 772..822) -> Cot (65,799)
    _v("gob_wick", "Wick", "Goblin Lantern-Oil Alchemist", "male", true, "goblin", 77, 810, 65, 799,
        [{ x: 164, y: 274, dir: 3 }, { x: 478, y: 388, dir: 3 }, { x: 724, y: 274, dir: 3 }, { x: 1236, y: 274, dir: 3 }, { x: 706, y: 760, dir: 3 }], 478, 388,
        ["Refilling every brazier with Under-Canopy glowcap oil.", "Fair trade: our quartz for their lamp oil."], 3,
        { x: 478, y: 388, dir: 3 }),

    // gob_shack_4 (112..162, 772..822) -> Cots (125,799), (146,799), (125,808)
    _v("gob_barnacle", "Barnacle", "Goblin Ore-Dock Deckhand", "male", true, "goblin", 137, 810, 125, 799,
        [{ x: 804, y: 780, dir: 0 }, { x: 736, y: 780, dir: 0 }, { x: 910, y: 706, dir: 3 }], 500, 548,
        ["Loading iron crates onto Captain Dís's barge.", "Best part of dock shift is honey-mead supper afterward."], 3,
        { x: 500, y: 548, dir: 3 }),

    // ── 6 REAL VILLAGE-SLEEPING DEEP-MOUNTAIN DWARVEN MINERS (Real beds in Mead Hall Quarters & Village Cottages!) ──
    _v("bofur", "Bofur", "NW Cave Iron-Miner", "male", false, "dwarf", 206, 566, 189, 552,
        [{ x: 68, y: 74, dir: 3, inMine: true, mineLabel: "NW Natural Mine Cave" }, { x: 146, y: 84, dir: 3, inMine: true, mineLabel: "NW Cave Forge Anvil" }, { x: 46, y: 264, dir: 3, inMine: true, mineLabel: "NW Cave Break Area" }], 366, 550,
        ["Hot soup at the NW Cave table keeps us mining till evening.", "Then straight down to my bunk in the Mead Hall quarters."], 3,
        { x: 44, y: 266, dir: 3 }),
    _v("rurik", "Rurik", "Deep Iron-Seam Miner", "male", false, "dwarf", 1114, 818, 1147, 811,
        [{ x: 368, y: 66, dir: 3, inMine: true, mineLabel: "West Iron Cave" }, { x: 444, y: 150, dir: 3, inMine: true, mineLabel: "West Rail Sorting Deck" }], 386, 550,
        ["Iron rail runs clear out the west tunnel now. Carts roll smooth.", "Glad to have a warm bed in the SE quarter."], 3,
        { x: 58, y: 266, dir: 3 }),
    _v("thrain", "Thrain", "Deep Gold-Seam Miner", "male", false, "dwarf", 362, 718, 395, 711,
        [{ x: 454, y: 68, dir: 3, inMine: true, mineLabel: "West Cave Gold Seam" }, { x: 524, y: 146, dir: 3, inMine: true, mineLabel: "West Gold Ore Deck" }, { x: 966, y: 92, dir: 3, inMine: true, mineLabel: "East Crystal Threshold" }], 442, 550,
        ["Hauling raw gold from the West Cave to the smelter.", "Nice walking across the bridge behind the waterfall."], 3,
        { x: 454, y: 384, dir: 3 }),
    _v("balin", "Balin", "Vault-Hall Warden", "male", false, "dwarf", 1115, 718, 1149, 711,
        [{ x: 698, y: 148, dir: 0, inMine: true, mineLabel: "Grand Vault Hall" }, { x: 750, y: 148, dir: 0, inMine: true, mineLabel: "Grand Vault Hall" }, { x: 944, y: 104, dir: 2, inMine: true, mineLabel: "Waterfall Bridge Watch" }], 462, 550,
        ["Keeping watch over the Gold Vault and Waterfall Bridge.", "Meet you in the Mead Hall at six."], 3,
        { x: 496, y: 384, dir: 3 }),
    _v("dori", "Dori", "Upper Crystal-Reef Miner", "male", false, "dwarf", 1245, 718, 1279, 711,
        [{ x: 1044, y: 88, dir: 3, inMine: true, mineLabel: "Upper Cyan Crystal Reef" }, { x: 1138, y: 86, dir: 3, inMine: true, mineLabel: "Upper Amethyst Reef" }], 482, 550,
        ["Those upper reefs glow bright enough to read a map by.", "Easy with the pick. Valka pays double for unbroken prisms."], 3,
        { x: 864, y: 394, dir: 3 }),
    _v("nori", "Nori", "Deep Amethyst Prospector", "male", false, "dwarf", 1245, 818, 1279, 811,
        [{ x: 1456, y: 214, dir: 2, inMine: true, mineLabel: "NE Crystal Sanctuary" }, { x: 1384, y: 88, dir: 3, inMine: true, mineLabel: "Upper NE Crystal Reef" }], 502, 550,
        ["Whole wall of violet crystal curves down the NE cavern.", "Heading back to the SE cottages before nightfall."], 3,
        { x: 518, y: 382, dir: 3 }),

    // ── 6 ADDITIONAL SW GOBLIN DISTRICT WORKERS (3 cots per burrow = 12 bustling Goblins total!) ──
    _v("gob_nib", "Nib", "Goblin Rail-Deck Hauler", "male", true, "goblin", 77, 716, 65, 714,
        [{ x: 454, y: 136, dir: 1, inMine: true, mineLabel: "West Underground Rails" }, { x: 118, y: 136, dir: 2, inMine: true, mineLabel: "NW Rail Tunnel" }], 268, 594,
        ["Pushing full ore carts down the western tunnel.", "Three cots in our burrow. Warmest corner in town."], 3,
        { x: 50, y: 264, dir: 3 }),
    _v("gob_glim", "Glim", "Goblin Crystal-Reef Picker", "female", true, "goblin", 137, 716, 125, 710,
        [{ x: 1378, y: 88, dir: 3, inMine: true, mineLabel: "Upper Crystal Reef" }, { x: 1478, y: 274, dir: 2, inMine: true, mineLabel: "Deep NE Crystal Cove" }], 292, 594,
        ["Good crystal patches along the top cave wall today.", "Filling my basket with turquoise shards for Valka."], 3,
        { x: 494, y: 334, dir: 3 }),
    _v("gob_brik", "Brik", "Goblin Cave-Shoring Helper", "male", true, "goblin", 77, 810, 89, 799,
        [{ x: 286, y: 146, dir: 3, inMine: true, mineLabel: "West Mine Timber Props" }, { x: 64, y: 296, dir: 2, inMine: true, mineLabel: "NW Cave Tool-Crib" }], 316, 594,
        ["Stacking fresh oak shoring beams in the tool-crib.", "No loose timber on my watch."], 3,
        { x: 34, y: 266, dir: 3 }),
    _v("gob_fizz", "Fizz", "Kobold Crystal-Polisher", "female", true, "kobold", 84, 810, 65, 808,
        [{ x: 996, y: 92, dir: 3, inMine: true, mineLabel: "East Crystal Cave" }, { x: 1340, y: 386, dir: 3 }], 328, 594,
        ["Dusting cyan shards in the East Cave.", "Mossy burrow roofs smell like pine after it rains."], 3,
        { x: 436, y: 348, dir: 2 }),
    _v("gob_grub", "Grub", "Goblin Foundry Coal-Hauler", "male", true, "goblin", 137, 810, 146, 799,
        [{ x: 232, y: 388, dir: 3 }, { x: 356, y: 374, dir: 1 }, { x: 432, y: 262, dir: 3 }], 344, 594,
        ["Shoveling black coal into Hrothgar's furnace.", "Two mushroom pies every lunchtime for this work."], 3,
        { x: 884, y: 406, dir: 3 }),
    _v("gob_tink", "Tink", "Goblin Quarry & Pier Runner", "male", true, "goblin", 142, 810, 125, 804,
        [{ x: 1354, y: 786, dir: 3 }, { x: 822, y: 778, dir: 0 }, { x: 130, y: 742, dir: 0 }], 360, 594,
        ["Running between Gannel's yard, the ore pier, and the burrows.", "Nobody carries twice their weight like a Kragdûr goblin."], 3,
        { x: 846, y: 766, dir: 1 }),
    {
        id: "vagrant",
        name: "Vagrant",
        role: "Wandering Traveler",
        gender: "male",
        isChild: false,
        neverSleeps: true,
        species: "human",
        jobType: "guard",
        jobLabel: "Exploring Kragdûr",
        sprite: Config.assetUrl("villager_vagrant.png"),
        actionSprite: "",
        home: { x: 482, y: 384 },
        bed:  { x: 482, y: 384 },
        work: { x: 482, y: 384 },
        shelter: { x: 642, y: 379, dir: 0 }, // Toolsmith & Minecart Wright interior (no one sleeps here)
        workSpots: [
            { x: 482, y: 384, dir: 0 }, // Central Foundry Square
            { x: 350, y: 554, dir: 3 }, // Grand Mead Hall
            { x: 822, y: 778, dir: 0 }, // Mountain Lake Ore Pier
            { x: 884, y: 406, dir: 0 }  // East Market Terrace
        ],
        hall: { x: 350, y: 554, dir: 3 },
        lunch: { x: 482, y: 384, dir: 0 },
        thoughts: [
            "Strolling the stone terraces of Kragdûr Hold.",
            "Warm forge-light and lake breeze make the mountain feel welcoming.",
            "Always glad to wander between the villages and share a story."
        ]
    }
];

// All miners now live & sleep in real village beds/cots inside VILLAGERS (ZERO static cave-only sprites!)
var DEEP_MINERS = [];

// Matches exact rounded horseshoe mountain silhouette from build_kragdur_world.py!
function mountainFootY(x) {
    var base = 190.0 + 7.0 * Math.sin(x / 74.0) + 4.2 * Math.cos(x / 29.0 + 0.65);
    var tl = Math.max(0.0, Math.min(1.0, (275.0 - x) / 275.0));
    var tr = Math.max(0.0, Math.min(1.0, (x - 1220.0) / 316.0));
    var gorge = Math.max(0.0, Math.min(1.0, (36.0 - Math.abs(x - 850.0)) / 36.0)) * 18.0;
    return base
        + 216.0 * Math.pow(tl, 2.25) + 9.0 * Math.sin(tl * Math.PI * 2.5) * tl
        + 210.0 * Math.pow(tr, 2.20) + 9.0 * Math.sin(tr * Math.PI * 2.5 + 0.5) * tr
        - gorge;
}

function isInsideMountain(x, y) {
    return y < mountainFootY(x) - 4.0;
}

// ---------------------------------------------------------------------------
// 8px High-Resolution Exact A* Collision Grid (ZERO Wall Leaks + Real Underground Tunnels!)
// 0 = blocked (water, stone walls, fences, solid mountain bedrock, obstacles)
// 1 = cobblestone road/bridge/plaza/pier/doorway/portal (cost 1.0)
// 2 = grass/yard (cost 6.0)
// 3 = building interior floor & underground cavern floor (cost 1.5)
// ---------------------------------------------------------------------------
var GRID = 8;
var GW = 192; // 1536 / 8
var GH = 108; // 864 / 8
var _navGrid = null;

function _markRect(g, x0, y0, x1, y1, val) {
    var gx0 = Math.max(0, Math.floor(x0 / GRID));
    var gy0 = Math.max(0, Math.floor(y0 / GRID));
    var gx1 = Math.min(GW - 1, Math.floor(x1 / GRID));
    var gy1 = Math.min(GH - 1, Math.floor(y1 / GRID));
    for (var y = gy0; y <= gy1; y++) {
        for (var x = gx0; x <= gx1; x++) {
            g[y * GW + x] = val;
        }
    }
}

function _buildNavGrid() {
    if (_navGrid) return _navGrid;
    var g = new Uint8Array(GW * GH);

    // 1. Walkable alpine turf interior (clear of rounded north mountain & outer rocky borders)
    _markRect(g, 40, 200, 1484, 854, 2);
    // Block rounded NW & NE mountain shoulders so outdoor walkers never clip into the mountain face!
    for (var gy = 0; gy < GH; gy++) {
        for (var gx = 0; gx < GW; gx++) {
            var wx = gx * GRID + 4, wy = gy * GRID + 4;
            if (wy < mountainFootY(wx)) g[gy * GW + gx] = 0;
        }
    }

    // 1b. Carve REAL WALKABLE SPACIOUS UNDERGROUND CAVERNS inside the mountain (underground lake removed!)
    _markRect(g, 18,  48, 192, 166, 3);  // NW Natural Hoist Workshop Cave
    _markRect(g, 18, 160,  82, 336, 3);  // Expanded NW Organic Corner Cave (Miners' Bunk & Mess Cove!)
    _markRect(g, 186, 78, 224, 122, 1);  // Wide Cave Passage: NW Cave <-> West Iron Gallery
    _markRect(g, 218, 48, 568, 176, 3);  // West Grand Dual-Level Iron & Coal Mine Cave
    _markRect(g, 562, 86, 604, 126, 1);  // Wide Cave Passage: West Cave <-> Center Gold Treasury Hall
    _markRect(g, 600, 48, 802, 182, 3);  // Center Grand 6-Pillar Gold Treasury Hall
    _markRect(g, 796, 94, 922, 114, 1);  // Underground Aqueduct Stone Bridge (Gold Hall <-> East Crystal Cave)
    _markRect(g, 920, 48, 1496, 176, 3); // East Natural Crystal Geode Cave (open floor where lake used to be!)
    _markRect(g, 1384, 152, 1510, 244, 3); // Sweeping NE Corner Crystal Sanctuary (upper)
    _markRect(g, 1432, 236, 1510, 326, 3); // Sweeping NE Corner Crystal Sanctuary (deep cove)
    // Open the 4 REAL MINE PORTAL THROATS connecting underground tunnels <-> village surface!
    _markRect(g, 244, 166, 264, 214, 1); // West Adit 1 Portal
    _markRect(g, 326, 166, 346, 214, 1); // West Adit 2 Portal
    _markRect(g, 714, 172, 734, 232, 1); // Center Grand Gold Vault-Gate Portal
    _markRect(g, 1234, 166, 1254, 222, 1); // East Crystal Cavern Portal

    // 2. Paint fast cobblestone avenues, spines, feeder lanes & Ore Trade Plaza FIRST (BEFORE walls & water!)
    _markRect(g, 140, 264, 1254, 284, 1);  // Avenue 1
    _markRect(g, 0,   442, 1350, 462, 1);  // Avenue 2 + West Road
    _markRect(g, 84,  624, 1382, 644, 1);  // Avenue 3
    _markRect(g, 140, 264, 156, 644, 1);   // Upper West Spine
    _markRect(g, 168, 624, 184, 848, 1);   // SW Goblin-District Divider Street
    _markRect(g, 376, 264, 392, 462, 1);   // Foundry-Plaza Lane
    _markRect(g, 560, 264, 576, 644, 1);   // Central-West Spine
    _markRect(g, 1038, 264, 1054, 864, 1); // East-Center Spine -> South Exit
    _markRect(g, 1236, 212, 1252, 644, 1); // Crystal-to-Stables Spine
    _markRect(g, 426, 624, 442, 864, 1);   // SW Lakeside Road -> South Exit
    _markRect(g, 68,  736, 442, 748, 1);   // SW Upper Feeder (Goblin District + Home 01 + Home 08)
    _markRect(g, 1038, 736, 1378, 748, 1); // SE Upper Feeder
    _markRect(g, 68,  834, 442, 846, 1);   // SW Lower Feeder (Goblin District + Brewery + Home 10)
    _markRect(g, 1038, 834, 1254, 846, 1); // SE Lower Feeder (Home 07 + Home 13)
    _markRect(g, 404, 292, 554, 434, 1);   // Ore Trade Plaza
    _markRect(g, 836, 624, 858, 704, 1);   // Pier Approach Road
    _markRect(g, 836, 696, 916, 718, 1);   // Harbor Depot doorstep

    // 3. Block ALL water (plunge pool, creek, Widgetwick Lake), then re-open ONLY bridge decks & pier!
    _markRect(g, 804, 204, 916, 264, 0);
    for (var wy = 230; wy < 712; wy += 6) {
        var cx = wy < 304 ? (842 - (wy - 229) * 0.93) : (766 + 14 * Math.sin((wy - 304) / 398 * Math.PI * 1.8));
        _markRect(g, cx - 20, wy - 4, cx + 20, wy + 4, 0);
    }
    _markRect(g, 468, 712, 1020, 864, 0);
    // Re-open the 3 exact arched granite bridge decks (Bridge 1 extended east!)
    _markRect(g, 760, 264, 856, 284, 1);   // Bridge 1
    _markRect(g, 744, 442, 816, 462, 1);   // Bridge 2
    _markRect(g, 732, 624, 804, 644, 1);   // Bridge 3
    // Re-open Timber Pier Gangway, Harbor Depot shore apron & Wide Ore-Shipping Quay
    _markRect(g, 828, 696, 864, 750, 1);   // Pier Gangway
    _markRect(g, 858, 704, 926, 724, 1);   // Harbor Master's Depot dry shore doorway apron
    _markRect(g, 700, 748, 880, 802, 1);   // Ore-Shipping Quay

    // 4. SEAL EVERY CLOSED BUILDING AFTER ROADS (ZERO WALL LEAKS!)
    for (var i = 0; i < BUILDINGS.length; i++) {
        var b = BUILDINGS[i];
        if (b.open) continue;
        var r = b.bounds;
        var isGob = (b.id.indexOf("gob_") === 0);
        var sw = isGob ? 5 : 7;
        // Open walkable interior floor
        _markRect(g, r.x1 + sw + 1, r.y1 + 20, r.x2 - sw - 1, r.y2 - 10, 3);
        // Seal ALL FOUR perimeter walls solidly with 0!
        _markRect(g, r.x1,      r.y1,     r.x2,      r.y1 + 19, 0); // North back wall
        _markRect(g, r.x1,      r.y1,     r.x1 + sw, r.y2,      0); // West side wall
        _markRect(g, r.x2 - sw, r.y1,     r.x2,      r.y2,      0); // East side wall
        _markRect(g, r.x1,      r.y2 - 9, r.x2,      r.y2,      0); // South front wall
        // Cut ONLY the exact narrow front doorway!
        var dx = b.doorX || Math.round((r.x1 + r.x2) / 2);
        var dHalf = isGob ? 7 : 8;
        _markRect(g, dx - dHalf, r.y2 - 11, dx + dHalf, r.y2 + 6, 1);
    }
    // Seal Great Mead Hall interior stone partition wall (leaving open lower doorway y=574..600!)
    _markRect(g, 236, 496, 244, 574, 0);

    // 5. Seal Stables Paddock wooden fence perimeter (open ONLY paddock gate 1332..1362 & barn doorway!)
    _markRect(g, 1268, 536, 1274, 614, 0); // West fence
    _markRect(g, 1420, 536, 1426, 614, 0); // East fence
    _markRect(g, 1268, 610, 1332, 616, 0); // South-west fence
    _markRect(g, 1362, 610, 1426, 616, 0); // South-east fence
    _markRect(g, 1332, 608, 1362, 626, 1); // Paddock south gate onto Avenue 3

    // 6. Block deep shaft pit, gantry stilts/tracks, central plaza brazier & Ore Trade Wagon cleanly
    _markRect(g, 162, 204, 222, 248, 0); // NW Deep-Shaft pit
    _markRect(g, 418, 194, 568, 252, 0); // Elevated Gantry & live minecart track bay
    _markRect(g, 466, 352, 490, 376, 0); // Plaza Brazier
    _markRect(g, 592, 478, 642, 510, 0); // Parked Ore Trade Wagon

    _navGrid = g;
    return g;
}

function isWalkable(x, y) {
    var g = _buildNavGrid();
    var gx = Math.floor(x / GRID), gy = Math.floor(y / GRID);
    if (gx < 0 || gx >= GW || gy < 0 || gy >= GH) return false;
    return g[gy * GW + gx] > 0;
}

function _snapWalkable(g, gx, gy) {
    gx = Math.max(0, Math.min(GW - 1, gx));
    gy = Math.max(0, Math.min(GH - 1, gy));
    if (g[gy * GW + gx] > 0) return { x: gx, y: gy };
    for (var r = 1; r <= 6; r++) {
        for (var dy = -r; dy <= r; dy++) {
            for (var dx = -r; dx <= r; dx++) {
                var nx = gx + dx, ny = gy + dy;
                if (nx >= 0 && nx < GW && ny >= 0 && ny < GH && g[ny * GW + nx] > 0) {
                    return { x: nx, y: ny };
                }
            }
        }
    }
    return { x: gx, y: gy };
}

function findPath(x0, y0, x1, y1, fireZones, excludeFireId) {
    var g = _buildNavGrid();
    var hasFires = !!(fireZones && fireZones.length > 0);
    var s = _snapWalkable(g, Math.floor(x0 / GRID), Math.floor(y0 / GRID));
    var t = _snapWalkable(g, Math.floor(x1 / GRID), Math.floor(y1 / GRID));
    var startIdx = s.y * GW + s.x;
    var goalIdx = t.y * GW + t.x;
    if (startIdx === goalIdx) return [{ x: x1, y: y1 }];

    var gScore = new Float32Array(GW * GH);
    var fScore = new Float32Array(GW * GH);
    var cameFrom = new Int32Array(GW * GH);
    var closed = new Uint8Array(GW * GH);
    for (var i = 0; i < GW * GH; i++) { gScore[i] = 1e9; fScore[i] = 1e9; cameFrom[i] = -1; }

    // Binary min-heap for fast <1ms A* on the 8px high-res grid!
    var heap = [startIdx];
    function heapPush(node) {
        heap.push(node);
        var idx = heap.length - 1;
        while (idx > 0) {
            var par = (idx - 1) >> 1;
            if (fScore[heap[par]] <= fScore[heap[idx]]) break;
            var tmp = heap[par]; heap[par] = heap[idx]; heap[idx] = tmp;
            idx = par;
        }
    }
    function heapPop() {
        var top = heap[0];
        var last = heap.pop();
        if (heap.length > 0) {
            heap[0] = last;
            var idx = 0, len = heap.length;
            while (true) {
                var l = (idx << 1) + 1, r = l + 1, sm = idx;
                if (l < len && fScore[heap[l]] < fScore[heap[sm]]) sm = l;
                if (r < len && fScore[heap[r]] < fScore[heap[sm]]) sm = r;
                if (sm === idx) break;
                var tmp = heap[sm]; heap[sm] = heap[idx]; heap[idx] = tmp;
                idx = sm;
            }
        }
        return top;
    }

    gScore[startIdx] = 0;
    fScore[startIdx] = Math.hypot(t.x - s.x, t.y - s.y);

    var dirs = [
        [1, 0, 1.0], [-1, 0, 1.0], [0, 1, 1.0], [0, -1, 1.0],
        [1, 1, 1.414], [-1, 1, 1.414], [1, -1, 1.414], [-1, -1, 1.414]
    ];

    var found = false, iters = 0;
    while (heap.length > 0 && iters < 36000) {
        iters++;
        var cur = heapPop();
        if (closed[cur]) continue;
        if (cur === goalIdx) { found = true; break; }
        closed[cur] = 1;

        var cx = cur % GW, cy = (cur - cx) / GW;
        for (var d = 0; d < 8; d++) {
            var dx = dirs[d][0], dy = dirs[d][1];
            var nx = cx + dx, ny = cy + dy;
            if (nx < 0 || nx >= GW || ny < 0 || ny >= GH) continue;
            var nIdx = ny * GW + nx;
            if (closed[nIdx] || g[nIdx] === 0) continue;
            // Strict anti-corner-cutting: NEVER squeeze diagonally past a wall corner!
            if (dx !== 0 && dy !== 0 && (g[cy * GW + nx] === 0 || g[ny * GW + cx] === 0)) continue;
            if (hasFires) {
                var fwx = nx * GRID + GRID * 0.5;
                var fwy = ny * GRID + GRID * 0.5;
                var fBlocked = false;
                for (var fi = 0; fi < fireZones.length; fi++) {
                    var fz = fireZones[fi];
                    if (!fz) continue;
                    var fRad = (excludeFireId !== undefined && excludeFireId !== null && fz.id === excludeFireId) ? 18 : Math.max(24, (fz.r || 24) + 2);
                    if (Math.hypot(fwx - fz.x, fwy - fz.y) < fRad) { fBlocked = true; break; }
                }
                if (fBlocked) continue;
            }
            var ct = g[nIdx];
            var terrain = (ct === 1) ? 1.0 : ((ct === 3) ? 1.5 : 6.0);
            var ng = gScore[cur] + dirs[d][2] * terrain;
            if (ng < gScore[nIdx]) {
                cameFrom[nIdx] = cur;
                gScore[nIdx] = ng;
                fScore[nIdx] = ng + Math.hypot(t.x - nx, t.y - ny);
                heapPush(nIdx);
            }
        }
    }
    if (!found) return [];

    var raw = [];
    var p = goalIdx;
    while (p !== -1 && p !== startIdx) {
        var px = (p % GW) * GRID + GRID * 0.5;
        var py = ((p - (p % GW)) / GW) * GRID + GRID * 0.5;
        raw.push({ x: px, y: py });
        p = cameFrom[p];
    }
    raw.reverse();
    if (raw.length === 0) return isWalkable(x1, y1) ? [{ x: x1, y: y1 }] : [];
    var pts = [raw[0]];
    for (var j = 1; j < raw.length - 1; j++) {
        var a = pts[pts.length - 1], b = raw[j], c = raw[j + 1];
        if ((b.x - a.x) * (c.y - b.y) !== (b.y - a.y) * (c.x - b.x)) pts.push(b);
    }
    if (isWalkable(x1, y1)) pts.push({ x: x1, y: y1 });
    return pts;
}

function getBuilding(x, y) {
    for (var i = 0; i < BUILDINGS.length; i++) {
        var b = BUILDINGS[i].bounds;
        if (x >= b.x1 && x <= b.x2 && y >= b.y1 && y <= b.y2) return BUILDINGS[i];
    }
    return null;
}

// ── Handcrafted Kragdûr Pairwise Dialogues (Dwarves & Goblin Helpers!) ───────
var PAIRED_DIALOGUES = [
    { a: "orik", b: "hrothgar",
      line1: "Fresh iron and anthracite off the West Gantry, Hrothgar. Cleanest seam all season.",
      line2: "Good. Hakon in Widgetwick's been waiting on twenty bars of steel." },
    { a: "hrothgar", b: "gob_soot",
      line1: "Easy on the bellows, Soot. You'll melt the chimney cap off.",
      line2: "Hotter fire makes better steel, Master Hrothgar." },
    { a: "valka", b: "gob_sparkle",
      line1: "Another clean sapphire geode from the east vein, Sparkle. Sharp eyes.",
      line2: "Two of Rúna's mushroom pies and a brass button, same as last time." },
    { a: "nado", b: "dis",
      line1: "Manifest's stamped, Dís. Ten iron crates and two gem chests for Widgetwick Pier.",
      line2: "Cast off, Nado. Back before dusk with sourdough and cider." },
    { a: "dis", b: "gob_barnacle",
      line1: "Coal barrels tied down, Barnacle? Breeze is picking up off the lake.",
      line2: "Triple knots, Captain. Nothing's shifting." },
    { a: "orik", b: "gob_clank",
      line1: "Good haul out of the north fissure, Clank-K. Pot-helm took a knock though.",
      line2: "Thick iron pot keeps my ears safe and holds my candle." },
    { a: "sigrun", b: "gob_ratchet",
      line1: "Stamp-mill hasn't jammed once all morning. What did you do, Ratchet?",
      line2: "Brass pin, pine-tar grease, and a firm tap with the wrench." },
    { a: "iorunn", b: "havard",
      line1: "Did Duskhollow pay in smoked venison or wool cloaks this week, Havard?",
      line2: "Both. Torin needed silver ore, so we struck a good deal." },
    { a: "vermund", b: "gob_wick",
      line1: "Glowcap oil burning steady in the North Adit lamps tonight, Wick?",
      line2: "Steady all shift, Warden. Under-Canopy brews the best lamp oil." },
    { a: "runa", b: "thorv",
      line1: "Fresh tray of mushroom hand-pies for the Mead Hall crowd, Thorv.",
      line2: "Good timing, Rúna. Miners come off shift starving." },
    { a: "hvedra", b: "thorv",
      line1: "Tapped the heather-honey cask early tonight, Thorv.",
      line2: "Good. Half the foundry crew's already eyeing the door.",
      line3: "Let 'em come. Plenty of foam to go around." },
    { a: "orik", b: "valka",
      line1: "Hit a vein of quartz-flecked iron in the east gallery, Valka. Want a chunk?",
      line2: "Always, Orik. Clean inclusions like that sell well in Widgetwick." },
    { a: "hrothgar", b: "sigrun",
      line1: "Furnace is drawing cleaner since you tuned the damper, Sigrún.",
      line2: "Told you it wasn't the coal. Just needed a quarter-turn on the flue plate." },
    { a: "gob_sparkle", b: "gob_tink",
      line1: "Bet you a copper washer I haul more ore sacks before noon, Tink.",
      line2: "Deal. Loser buys one of Rúna's mushroom pies too." },
    { a: "bofur", b: "thorv",
      line1: "Brought two fresh barrels up from the deep cellar, Thorv.",
      line2: "Good man, Bofur — evening crowd'll drain 'em before midnight." },
    { a: "rurik", b: "vermund",
      line1: "Cart track past the Iron Gate is clear for the night ore run.",
      line2: "Appreciate it, Rurik. Keep your lantern high near the cliffs." },
    { a: "thrain", b: "undin",
      line1: "Struck a glittering blue vein three benches below the east seam.",
      line2: "Call Valka before we swing a pick — might be pure star-quartz." },
    { a: "balin", b: "hrothgar",
      line1: "Tested those reinforced iron hinges on the vault door — solid as bedrock.",
      line2: "That's proper Kragdûr craft right there, Balin." },
    { a: "dori", b: "korgan",
      line1: "Haul-chain on the windlass needs a fresh coat of grease before dawn.",
      line2: "Already set the bucket by the post, Dori." },
    { a: "nori", b: "gannel",
      line1: "Spotted three amethyst clusters glistening behind the crystal arch!",
      line2: "Save me a shard for the assay scale, Nori — I'll mark it in the ledger." },
    { a: "gob_nib", b: "gob_clank",
      line1: "Clank, the north rail switch clicked smooth after I wedged that shim in.",
      line2: "Ha! Told you brass shims beat wooden plugs any shift!" },
    { a: "gob_glim", b: "gob_fizz",
      line1: "Hey Fizz, think these blue crystals glow brighter when we hum?",
      line2: "Careful Glim — last time we hummed, Hrothgar thought the boiler was singing." },
    { a: "gob_brik", b: "gob_ratchet",
      line1: "Braced the south timber prop tight enough to hold a mountain troll.",
      line2: "Good! Means the carts can roll full speed till shift change." },
    { a: "gob_grub", b: "runa",
      line1: "Got any spare mushroom pie crusts before the night crew heads down?",
      line2: "Always a warm tray waiting on the corner rack, Grub!" },
    { a: "gob_wick", b: "vermund",
      line1: "All twelve brass avenue lanterns trimmed and lit for dusk.",
      line2: "Steady work, Wick. The whole hold reads warmer when your lamps come up." },
    { a: "gob_soot", b: "borik",
      line1: "Best anthracite coal yet from the lower tunnel, Borik!",
      line2: "Dump it right by the blast hopper — foundry's roaring tonight." },
    { a: "brevik", b: "hvedra",
      line1: "Tuned the cittern for tonight's Mead Hall set — got a new barge song.",
      line2: "Save the loud chorus till after I tap the honey-mead cask, Brevik!" },
    { a: "dis", b: "kelda",
      line1: "The ore barge is loaded with ingots for Widgetwick's spring trade.",
      line2: "Hope they send back another sack of Astrid's rosemary sourdough." }
];

var COMMUNITY_SPOTS = [
    { x: 478, y: 362, dir: 0 }, // Central Plaza Brazier
    { x: 352, y: 520, dir: 2 }, // Great Mead Hall Front
    { x: 760, y: 740, dir: 3 }, // South Ore Pier Quay
    { x: 856, y: 390, dir: 0 }, // Bakery Terrace
    { x: 1120, y: 424, dir: 0 } // Council Hall Steps
];

var VILLAGER_TOPICS = {
    hrothgar:    { craft: "Blast Foundry Smithing", workplace: "the Blast Foundry" },
    thorv:       { craft: "Mead Hall Keeping", workplace: "the Great Mead Hall" },
    hvedra:      { craft: "Honey-Mead Brewing", workplace: "the Mead Hall" },
    undin:       { craft: "Deep-Vein Mining", workplace: "the West Adit" },
    sigrun:      { craft: "Furnace Damper Tuning", workplace: "the Foundry" },
    orik:        { craft: "Gem Assessment", workplace: "the Assay Hall" },
    valka:       { craft: "Crystal Assaying", workplace: "the Crystal Reef" },
    borik:       { craft: "Minecart Axle Smithing", workplace: "the Foundry" },
    morran:      { craft: "Rail & Switch Repair", workplace: "the Gantry Track" },
    kaeld:       { craft: "Timber Shoring", workplace: "the Waterwheel" },
    runa:        { craft: "Mushroom-Pie Baking", workplace: "the Hearth Bakery" },
    brevik:      { craft: "Cittern Playing", workplace: "the Great Mead Hall" },
    vermund:     { craft: "Iron-Gate Watching", workplace: "the Gatehouse" },
    gannel:      { craft: "Ledger Accounting", workplace: "the Assay Hall" },
    kelda:       { craft: "Crystal Sorting", workplace: "the East Cavern" },
    dis:         { craft: "Ore Barge Loading", workplace: "the South Pier" },
    gob_wick:    { craft: "Dusk Lamplighting", workplace: "the Brass Lanes" },
    gob_clank:   { craft: "Track Tinkering", workplace: "the Goblin District" },
    gob_ratchet: { craft: "Cart Maintenance", workplace: "the Mine Spur" },
    gob_sparkle: { craft: "Crystal Scavenging", workplace: "the Crystal Reef" },
    gob_soot:    { craft: "Coal Hauling", workplace: "the Blast Foundry" },
    gob_tink:    { craft: "Ore Sack Running", workplace: "the Gantry" },
    gob_grub:    { craft: "Night-Shift Snacking", workplace: "the Hearth Bakery" },
    gob_brik:    { craft: "Tunnel Bracing", workplace: "the South Shaft" }
};

var MINDFULNESS_PROMPTS = [
    "Steady pick-strokes, steady breath. No mountain moves in one swing.",
    "Pause by the forge warmth and unclench your shoulders.",
    "Hydrate before the next shift bell — water beats coal dust every time.",
    "Listen to the waterfall plunge behind the mill wheel.",
    "Rest your eyes on the cool blue fjord for twenty seconds.",
    "Even the blast furnace banks down to glowing embers at night.",
    "Strong stone foundations come from taking care of yourself too.",
    "Pull up a bench by the brazier — you've earned a quiet breather."
];

var GOSSIP_DIALOGUES = [
    { a: "gob_tink", b: "orik", line1: "Heard Duskhollow wants another wagon of forge-iron before frost.", line2: "Tell 'em to trade us two kegs of their spiced silver-cider!" },
    { a: "hvedra", b: "kelda", line1: "Rumor says a skeleton in a mustache keeps buying sourdough in Widgetwick.", line2: "Ha! As long as he tips in gold coin, I'd serve him mead!" }
];

function getDialogue(vAOrId, vBOrId, context, hour) {
    return buildConversation(vAOrId, vBOrId, context, hour);
}

function _findVillager(vOrId) {
    if (!vOrId) return null;
    if (typeof vOrId === "object" && vOrId.id) return vOrId;
    for (var i = 0; i < VILLAGERS.length; i++) {
        if (VILLAGERS[i].id === vOrId) return VILLAGERS[i];
    }
    return null;
}

function _pick(arr) {
    return arr[Math.floor(Math.random() * arr.length)];
}

function buildConversation(vAOrId, vBOrId, context, hour) {
    var vA = _findVillager(vAOrId);
    var vB = _findVillager(vBOrId);
    if (!vA || !vB) return null;
    if (vA.id === "vagrant" || vB.id === "vagrant") return null;

    var matches = [];
    for (var i = 0; i < PAIRED_DIALOGUES.length; i++) {
        var p = PAIRED_DIALOGUES[i];
        if ((p.a === vA.id && p.b === vB.id) || (p.a === vB.id && p.b === vA.id)) matches.push(p);
    }
    if (matches.length > 0 && Math.random() < 0.65) {
        var ch = _pick(matches);
        if (ch.a === vA.id) return { speakerA: vA.name, line1: ch.line1, speakerB: vB.name, line2: ch.line2, line3: ch.line3 || "" };
        return { speakerA: vB.name, line1: ch.line1, speakerB: vA.name, line2: ch.line2, line3: ch.line3 || "" };
    }

    var jA = (JOB_MAP[vA.id] && JOB_MAP[vA.id].label) ? JOB_MAP[vA.id].label.toLowerCase() : "working the hold";
    var jB = (JOB_MAP[vB.id] && JOB_MAP[vB.id].label) ? JOB_MAP[vB.id].label.toLowerCase() : "tending the mines";
    var nmA = vA.name;
    var nmB = vB.name;
    var pool = null;

    if (context === "rain") {
        pool = [
            [
                "Rain's drumming hard off the slate roofs, " + nmB + ". Makes the foundry warmth feel twice as good.",
                "No kidding, " + nmA + ". At least the mines stay dry underground.",
                "True that. Catch you in the Mead Hall once the shift bell rings."
            ],
            [
                "Slick stone on the terraces today, " + nmB + ". Watch your boots out there.",
                "Already nearly slid by the ore pier, " + nmA + ". Ready for a hot mug of mead."
            ]
        ];
    } else if (context === "snow") {
        pool = [
            [
                "Mountain snow's blowing sideways off the peaks today, " + nmB + ".",
                "Good thing Kragdûr's got the hottest blast furnaces in the realm, eh " + nmA + "?",
                "Ha. You could melt a glacier standing next to Hrothgar's hearth."
            ],
            [
                "Snow's piling up near the stables, " + nmB + ". Mules didn't even want to leave their stalls.",
                "Can't blame 'em, " + nmA + ". I'd rather be by the Mead Hall fire myself."
            ]
        ];
    } else if (context === "tavern" || context === "night" || (hour !== undefined && (hour >= 18 || hour < 6))) {
        pool = [
            [
                "Pull up a bench, " + nmB + ". Rough day " + jB + "?",
                "Long one, " + nmA + ", but nothing Hvedra's honey-mead can't fix.",
                "Cheers to that. First round's on me."
            ],
            [
                "Mead Hall's loud and warm tonight, " + nmB + ". Smell Rúna's mushroom pies?",
                "Smelled 'em all the way from the foundry, " + nmA + ". Saving room for two."
            ],
            [
                "Raise a tankard, " + nmB + ". Earned it after a day of " + jA + ".",
                "You and me both, " + nmA + ". To strong stone and good veins."
            ]
        ];
    } else if (context === "pier") {
        pool = [
            [
                "Calm water across the fjord today, " + nmB + ". Barge is loaded to the gunwales.",
                "Widgetwick's gonna be glad to see that steel shipment, " + nmA + ".",
                "And we'll be glad to see Astrid's sourdough coming back."
            ]
        ];
    } else if (context === "morning") {
        pool = [
            [
                "Morning, " + nmB + ". Early start " + jB + "?",
                "Always, " + nmA + ". Best time to get ahead before the foundry heats up.",
                "Grabbed a warm oatcake from Rúna first, I hope."
            ],
            [
                "Crisp mountain air this morning, " + nmB + ". Smells like pine and hearth smoke.",
                "Best part of living in Kragdûr, " + nmA + ". Ready for a good shift?"
            ]
        ];
    } else {
        pool = [
            [
                "Hey " + nmB + ", taking five from " + jB + "?",
                "Just catching my breath, " + nmA + ". How's " + jA + " treating you?",
                "Steady as stone. See you at the Mead Hall tonight."
            ],
            [
                "Good vein coming out of the north adit today, " + nmB + ". Foundry's gonna be busy all week.",
                "Fine by me, " + nmA + ". Keeps the carts rolling and the ale flowing."
            ],
            [
                "Ran into the goblin runners twice on the terrace, " + nmB + ". Those folks never slow down.",
                "Tell me about it, " + nmA + ". Half the hold would grind to a halt without 'em."
            ],
            [
                "Barûk Khazâd, " + nmB + ". Holding up alright on the afternoon shift?",
                "Can't complain, " + nmA + ". Just counting down till supper and a cold tankard."
            ]
        ];
    }

    var picked = _pick(pool);
    var res = { speakerA: nmA, line1: picked[0], speakerB: nmB, line2: picked[1] };
    if (picked.length >= 3) res.line3 = picked[2];
    return res;
}
