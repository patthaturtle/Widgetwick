// DuskhollowData.js - Duskhollow Village (Nocturnal Alpine Human / Werewolf Realm)
// 32 villagers (14 men, 12 women, 6 youths), 14 bespoke workplaces + 16 cozy residential homes
// (32 dedicated beds), live Highland Cattle Pen & Warm Byre, and exact 16px A* collision pathfinding.
.pragma library
.import "VillageConfig.js" as Config

var BUILDINGS = [
    // ── BESPOKE WORKPLACES (ZERO beds inside workshops) ──
    { id: "watchtower",  label: "Moon-Bell Watchtower",   bounds: { x1: 74,   y1: 112, x2: 164,  y2: 216 } },
    { id: "plaza",       label: "Night-Market Plaza",     bounds: { x1: 184,  y1: 196, x2: 364,  y2: 326 } },
    { id: "smokehouse",  label: "Garrick's Smokehouse",   bounds: { x1: 548,  y1: 124, x2: 668,  y2: 208 } },
    { id: "bakery",      label: "Vesper's Night-Bakery",  bounds: { x1: 734,  y1: 124, x2: 858,  y2: 208 } },
    { id: "candlehouse", label: "Weaver & Chandler Hall", bounds: { x1: 882,  y1: 124, x2: 1006, y2: 208 } },
    { id: "tannery",     label: "Orrin's Tannery",        bounds: { x1: 1094, y1: 124, x2: 1224, y2: 208 } },
    { id: "smithy",      label: "Torin's Night-Smithy",   bounds: { x1: 288,  y1: 332, x2: 432,  y2: 424 } },
    { id: "sawmill",     label: "Waterwheel Gristmill",   bounds: { x1: 536,  y1: 292, x2: 644,  y2: 374 } },
    { id: "apothecary",  label: "Apothecary & Infirmary", bounds: { x1: 918,  y1: 274, x2: 1052, y2: 376 } },
    { id: "observatory", label: "Nyx's Observatory",      bounds: { x1: 1284, y1: 278, x2: 1414, y2: 378 } },
    { id: "tavern",      label: "The Silver Pail Tavern", bounds: { x1: 174,  y1: 536, x2: 394,  y2: 654 } },
    { id: "packhall",    label: "Grand Pack Hall",        bounds: { x1: 728,  y1: 464, x2: 914,  y2: 574 } },
    { id: "carpenter",   label: "Carpenter's Workshop",   bounds: { x1: 1096, y1: 462, x2: 1234, y2: 556 } },
    { id: "cattle_byre", label: "Highland Cattle Byre",   bounds: { x1: 1252, y1: 122, x2: 1344, y2: 178 } },
    { id: "poultry_coop",label: "Warm Poultry Coop",      bounds: { x1: 748,  y1: 584, x2: 802,  y2: 624 } },

    // ── 16 DEDICATED COZY RESIDENTIAL COTTAGES (2 beds each = 32 real beds) ──
    { id: "home_01",     label: "Forge-Side Cottage",     bounds: { x1: 174,  y1: 348, x2: 274,  y2: 424 } },
    { id: "home_02",     label: "West-Pine Cottage",      bounds: { x1: 46,   y1: 464, x2: 142,  y2: 544 } },
    { id: "home_03",     label: "Creek-Bank Cottage",     bounds: { x1: 546,  y1: 464, x2: 668,  y2: 548 } },
    { id: "home_04",     label: "Moss-Bridge Cottage",    bounds: { x1: 546,  y1: 574, x2: 668,  y2: 658 } },
    { id: "home_05",     label: "Hall-East Cottage",      bounds: { x1: 936,  y1: 464, x2: 1054, y2: 548 } },
    { id: "home_06",     label: "Lantern-Lane Cottage",   bounds: { x1: 936,  y1: 574, x2: 1054, y2: 658 } },
    { id: "home_07",     label: "Skald's Cottage",        bounds: { x1: 1100, y1: 290, x2: 1222, y2: 378 } },
    { id: "home_08",     label: "Timber-Row Cottage",     bounds: { x1: 1098, y1: 574, x2: 1220, y2: 658 } },
    { id: "home_09",     label: "South-Pine Cottage",     bounds: { x1: 174,  y1: 696, x2: 294,  y2: 780 } },
    { id: "home_10",     label: "Well-Side Cottage",      bounds: { x1: 318,  y1: 696, x2: 438,  y2: 780 } },
    { id: "home_11",     label: "Tarn-Edge Cottage",      bounds: { x1: 554,  y1: 696, x2: 672,  y2: 780 } },
    { id: "home_12",     label: "Moon-Lane Cottage",      bounds: { x1: 726,  y1: 696, x2: 844,  y2: 780 } },
    { id: "home_13",     label: "Silver-Path Cottage",    bounds: { x1: 864,  y1: 696, x2: 982,  y2: 780 } },
    { id: "home_14",     label: "Howling-Rim Cottage",    bounds: { x1: 1002, y1: 696, x2: 1120, y2: 780 } },
    { id: "home_15",     label: "East-Glade Cottage",     bounds: { x1: 1246, y1: 574, x2: 1368, y2: 654 } },
    { id: "home_16",     label: "Tavern-Side Cottage",    bounds: { x1: 46,   y1: 574, x2: 142,  y2: 654 } }
];

var CATTLE = [
    { name: "Brutus", species: "bull", x: 1362, y: 176, dir: 2 },
    { name: "Hazel",  species: "calf", x: 1394, y: 170, dir: 1 },
    { name: "Clover", species: "calf", x: 1378, y: 190, dir: 0 }
];

var JOB_MAP = {
    torin:    { type: "forge",   label: "Forging moon-silver" },
    doran:    { type: "forge",   label: "Stoking night-forge" },
    sylvi:    { type: "herbs",   label: "Brewing moon-tonics" },
    talia:    { type: "herbs",   label: "Tending wolfsbane" },
    lumi:     { type: "herbs",   label: "Harvesting silver-sage" },
    tamsin:   { type: "herbs",   label: "Tending alpine pumpkins" },
    wren:     { type: "herbs",   label: "Gathering moonmint" },
    ulric:    { type: "bake",    label: "Milling grain at waterwheel" },
    rurik:    { type: "wood",    label: "Chopping silver-pine" },
    kestrel:  { type: "wood",    label: "Framing timber beams" },
    vesper:   { type: "bake",    label: "Baking moon-bread" },
    mira:     { type: "bake",    label: "Kneading spiced dough" },
    garrick:  { type: "smoke",   label: "Curing venison racks" },
    sable:    { type: "tavern",  label: "Pouring spiced cider" },
    bastian:  { type: "tavern",  label: "Tapping oak ale casks" },
    linnea:   { type: "candle",  label: "Weaving wool & dipping tapers" },
    yrsa:     { type: "tan",     label: "Scraping & curing hides" },
    pip:      { type: "candle",  label: "Lighting moon-lanterns" },
    orrin:    { type: "tan",     label: "Tanning hides & crafting boots" },
    halvar:   { type: "tan",     label: "Tending highland cattle" },
    mirek:    { type: "fish",    label: "Fishing Moon-Lake" },
    cedric:   { type: "fish",    label: "Working lantern pier" },
    finn:     { type: "fish",    label: "Angling by the creek" },
    alder:    { type: "music",   label: "Playing bonfire fiddle" },
    astrid_d: { type: "music",   label: "Singing pack ballads" },
    nyx:      { type: "stars",   label: "Charting the moon" },
    selene:   { type: "stars",   label: "Mapping star-trails" },
    corvus:   { type: "watch",   label: "Standing watch on Moon-Bell Tower" },
    orin:     { type: "bell",    label: "Ringing Moon-Bell & tending beacon" },
    kael:     { type: "patrol",  label: "Guarding stone bridges" },
    fenris:   { type: "council", label: "Leading pack council" },
    freydis:  { type: "market",  label: "Running night-market" },
    bram:     { type: "fish",    label: "Running pier fishing nets" },
    freya_w:  { type: "herbs",   label: "Carrying herb baskets" },
    torvi:    { type: "wood",    label: "Gathering pine kindling" },
    bjorn_w:  { type: "bake",    label: "Fetching bakery flour sacks" }
};

function _v(id, name, role, gender, isChild, homeX, homeY, bedX, bedY, workSpots, hallX, hallY, humanThoughts, wolfThoughts) {
    var base = Config.assetUrl("dusk_") + id;
    var job = JOB_MAP[id] || { type: "market", label: "Working craft" };
    return {
        id: id, name: name, role: role, jobType: job.type, jobLabel: job.label,
        gender: gender, isChild: !!isChild,
        sprite: base + "_human.png", humanSprite: base + "_human.png", werewolfSprite: base + "_werewolf.png",
        wolfActionSprite: base + "_wolf_action.png",
        humanActionSprite: base + "_human_action.png",
        home: { x: homeX, y: homeY }, bed: { x: bedX, y: bedY },
        work: workSpots[0], workSpots: workSpots, hall: { x: hallX, y: hallY },
        thoughts: humanThoughts, wolfThoughts: wolfThoughts
    };
}

// 28 Villagers (each with a distinct craft/workplace — zero crowded duplicate piles!) across 16 cozy homes
var VILLAGERS = [
    // home_01 (174..274, 348..424, diag_lr) -> Beds (193,382) & (255,399)
    _v("torin", "Torin", "Master Night-Smith", "male", false, 212, 408, 193, 382,
        [{ x: 344, y: 388, dir: 1 }, { x: 364, y: 386, dir: 1 }, { x: 314, y: 374, dir: 3 }], 252, 274,
        ["Banking the smithy furnace so it roars after sunset.", "Slow afternoon... waiting for moonrise."],
        ["Hammering moon-silver blades till dawn.", "Forge sparks bright across the hollow."]),
    _v("doran", "Doran", "Bellows & Quench-Keeper", "male", false, 238, 408, 255, 399,
        [{ x: 392, y: 392, dir: 3 }, { x: 326, y: 376, dir: 3 }, { x: 366, y: 396, dir: 3 }], 308, 274,
        ["Checking the quench trough and coal bin before twilight.", "Torin's forge feels sharpest at night."],
        ["Pumping the bellows steady all shift.", "Tempering silver tools under the moon."]),

    // home_02 (46..142, 464..544, diag_lr) -> Beds (65,498) & (123,519)
    _v("kael", "Kael", "Gorge Bridge Warden", "male", false, 84, 526, 65, 498,
        [{ x: 496, y: 228, dir: 2 }, { x: 492, y: 436, dir: 2 }, { x: 492, y: 676, dir: 2 }], 492, 436,
        ["Walking all three slate stone bridges before dusk.", "Calm water running down from Moon-Lake."],
        ["Making the rounds over all three gorge bridges.", "Crossings are clear tonight."]),
    _v("corvus", "Corvus", "Moon-Bell Watchman", "male", false, 104, 526, 123, 519,
        [{ x: 112, y: 168, dir: 0 }, { x: 124, y: 168, dir: 0 }, { x: 134, y: 168, dir: 0 }, { x: 124, y: 228, dir: 3 }], 124, 168,
        ["Climbing the watchtower stairs to check the north pass before dusk.", "Sharp raven eyes catch lanterns down the whole gorge."],
        ["All clear across the gorge from the watchtower.", "Sweeping the pine ridge with the lantern."]),

    // home_03 (546..668, 464..548, family_3) -> Beds (565,498), (649,498) & Child Cot (649,524)
    _v("mirek", "Mirek", "Moon-Lake Angler", "male", false, 586, 528, 565, 498,
        [{ x: 672, y: 60, dir: 3 }, { x: 660, y: 74, dir: 1 }, { x: 492, y: 676, dir: 0 }], 672, 60,
        ["Mending nets out on the Moon-Lake lantern pier.", "Silver-trout rise once the moon hits the water."],
        ["Pulling in midnight trout off the lantern dock.", "Lake's flat and bright as glass tonight."]),
    _v("cedric", "Cedric", "Dock Ferryman & Net-Wright", "male", false, 624, 528, 649, 498,
        [{ x: 492, y: 676, dir: 0 }, { x: 496, y: 228, dir: 0 }, { x: 736, y: 60, dir: 3 }], 736, 60,
        ["Coiling mooring ropes along the creek banks and dock.", "Cool mountain mist drifting over the cove."],
        ["Checking the creek crossings and boat dock by moonlight.", "Clear view of the stars from the shore."]),
    _v("bram", "Bram", "Pier Net-Runner", "male", true, 636, 528, 649, 524,
        [{ x: 672, y: 60, dir: 3 }, { x: 660, y: 74, dir: 1 }, { x: 496, y: 228, dir: 0 }], 672, 60,
        ["Hauling damp fishing nets out onto the Moon-Lake pier.", "Counting trout baskets before the evening run."],
        ["Chasing silver ripples off the edge of the lantern dock.", "Bet I haul in a bigger catch than Mirek tonight."]),

    // home_04 (546..668, 574..658, Moss-Bridge Cottage) -> Beds (565,608) & (649,608)
    _v("orin", "Orin", "Watchtower Runner", "male", false, 580, 620, 565, 608,
        [{ x: 124, y: 186, dir: 0 }, { x: 124, y: 228, dir: 3 }, { x: 274, y: 292, dir: 0 }], 124, 186,
        ["Running watch messages between the Moon-Bell and plaza.", "Keeping an eye on the north pass clouds."],
        ["Relieving Corvus on the belfry stairs after dusk.", "Crisp howl carries all the way down the gorge."]),
    _v("finn", "Finn", "Creekside Angler", "male", true, 626, 620, 649, 608,
        [{ x: 492, y: 676, dir: 0 }, { x: 492, y: 436, dir: 0 }, { x: 436, y: 630, dir: 1 }], 492, 676,
        ["Skipping flat slate stones across Moon-Creek.", "Checking the willow bank for night-lines."],
        ["Splashing along the shallow creek under silver moonlight.", "Best frogs hide beneath the south bridge arches."]),

    // home_05 (936..1054, 464..548, family_3_sw) -> Beds (955,498), (1035,498) & Child Cot (955,524)
    _v("sylvi", "Sylvi", "Apothecary & Village Healer", "female", false, 974, 528, 955, 498,
        [{ x: 986, y: 336, dir: 3 }, { x: 992, y: 354, dir: 3 }, { x: 964, y: 354, dir: 2 }], 986, 336,
        ["Simmering silver-sage tea in the apothecary cauldron.", "The wolfsbane blossoms open right at dusk."],
        ["Brewing lunar tonics through the quiet hours.", "Good batch of salve ready by morning."]),
    _v("talia", "Talia", "Botanical Root-Grower", "female", false, 1012, 528, 1035, 498,
        [{ x: 816, y: 328, dir: 2 }, { x: 812, y: 356, dir: 1 }, { x: 812, y: 294, dir: 1 }], 816, 328,
        ["Weeding the furrowed wolfsbane rows in the quiet afternoon.", "Rich alpine loam keeps every root strong."],
        ["Tending night-blooming wolfsbane by starlight.", "Botanical beds are coming in strong this week."]),
    _v("lumi", "Lumi", "Elixir Apprentice", "female", true, 968, 528, 955, 524,
        [{ x: 964, y: 354, dir: 2 }, { x: 816, y: 328, dir: 0 }, { x: 986, y: 336, dir: 3 }], 964, 354,
        ["Sorting glowing herb phials by color for Sylvi.", "Making sure the mint bundles dry flat."],
        ["Glowing moss jars look like captured fireflies tonight.", "Helping count every jar before midnight."]),

    // home_06 (936..1054, 574..658, classic) -> Beds (955,608) & (1035,608)
    _v("pip", "Pip", "Street-Lantern Runner", "male", true, 974, 638, 955, 608,
        [{ x: 718, y: 436, dir: 3 }, { x: 376, y: 228, dir: 3 }, { x: 1058, y: 436, dir: 3 }], 236, 266,
        ["Making sure every iron street lantern has fresh tallow.", "Almost sundown. Time to wake up."],
        ["Making the lantern lap down every avenue.", "All twenty street lanterns are lit."]),
    _v("freya_w", "Freya", "Herb-Basket Runner", "female", true, 998, 638, 1035, 608,
        [{ x: 816, y: 328, dir: 2 }, { x: 986, y: 336, dir: 3 }, { x: 492, y: 436, dir: 1 }], 816, 328,
        ["Carrying woven sage baskets across the slate lanes.", "Trying not to sneeze near the dried moonroot."],
        ["Moonlight makes the herb rows shine blue.", "Delivered three baskets without dropping a sprig!"]),

    // home_07 (1100..1222, 290..378, diag_lr) -> Beds (1119,324) & (1203,352)
    _v("alder", "Alder", "Fiddler & Skald", "male", false, 1142, 358, 1119, 324,
        [{ x: 244, y: 266, dir: 2 }, { x: 346, y: 594, dir: 1 }, { x: 820, y: 554, dir: 0 }], 244, 266,
        ["Tuning my cedar fiddle before the bonfire ignites.", "Songs always ring truer after nightfall."],
        ["Playing a mountain reel by the bonfire.", "Good crowd at The Silver Pail tonight."]),
    _v("astrid_d", "Astrid", "Tavern Songstress", "female", false, 1174, 358, 1203, 352,
        [{ x: 346, y: 594, dir: 1 }, { x: 304, y: 266, dir: 1 }, { x: 820, y: 554, dir: 3 }], 346, 594,
        ["Warming up my voice with honey-tea at The Silver Pail.", "The tavern tables will fill up at dusk."],
        ["Singing pack ballads on the tavern rug.", "Every table's full tonight."]),

    // home_08 (1098..1220, 574..658, family_3) -> Beds (1117,608), (1201,608) & Child Cot (1117,634)
    _v("kestrel", "Kestrel", "Master Carpenter", "male", false, 1142, 638, 1117, 608,
        [{ x: 1164, y: 536, dir: 3 }, { x: 1276, y: 504, dir: 3 }, { x: 1134, y: 534, dir: 3 }], 1164, 536,
        ["Planed fresh silver-pine boards at the Carpenter's Workshop.", "Sturdy shutters keep out the morning sun."],
        ["Sawing and framing roof beams while the timber's dry.", "Quiet work in the moonlit yard."]),
    _v("rurik", "Rurik", "Gorge Woodcutter", "male", false, 1176, 638, 1201, 608,
        [{ x: 1324, y: 496, dir: 2 }, { x: 1348, y: 496, dir: 1 }, { x: 1280, y: 516, dir: 0 }], 298, 292,
        ["Splitting dry pine logs on the timber yard chopping block.", "Dry wood keeps the plaza bonfire warm all night."],
        ["Splitting silver-pine logs for the evening stack.", "Keeping the plaza bonfire fed till dawn."]),
    _v("torvi", "Torvi", "Wolf-Pup · Kindling Gatherer", "female", true, 1158, 644, 1117, 634,
        [{ x: 1296, y: 518, dir: 0 }, { x: 1188, y: 534, dir: 3 }, { x: 1286, y: 716, dir: 0 }], 1286, 716,
        ["Stacking pine kindling for Rurik and Kestrel.", "I can carry three logs at once when I shift."],
        ["Hauling pine kindling to the bonfire square.", "Racing the other pups down the lane."]),

    // home_09 (174..294, 696..780, classic) -> Beds (193,730) & (275,730)
    _v("sable", "Sable", "Tavernkeeper", "female", false, 218, 760, 193, 730,
        [{ x: 248, y: 578, dir: 0 }, { x: 282, y: 578, dir: 0 }, { x: 230, y: 612, dir: 0 }], 248, 578,
        ["Brewing dark pine-bark coffee behind The Silver Pail bar.", "Wiping down the oak counter for dusk."],
        ["Pouring hot spiced cider for the pack.", "The Silver Pail is busy tonight."]),
    _v("bastian", "Bastian", "Cooper & Cider Brewer", "male", false, 248, 760, 275, 730,
        [{ x: 206, y: 578, dir: 0 }, { x: 274, y: 614, dir: 0 }, { x: 150, y: 582, dir: 2 }], 274, 614,
        ["Checking the oak cider kegs outside The Silver Pail.", "Nothing rushes a good mountain brew."],
        ["Tapping the midnight cask at The Silver Pail.", "Spiced cider's on till dawn."]),

    // home_10 (318..438, 696..780, diag_rl) -> Beds (419,730) & (337,755)
    _v("freydis", "Freydis", "Night-Market Merchant", "female", false, 362, 760, 419, 730,
        [{ x: 224, y: 250, dir: 0 }, { x: 224, y: 298, dir: 3 }, { x: 326, y: 298, dir: 3 }], 224, 250,
        ["Stocking the striped market stalls before sunset.", "Fresh loaves, herbs, and pelts ready for dusk."],
        ["Night-Market's open till dawn.", "Bonfire plaza has a good crowd tonight."]),
    _v("tamsin", "Tamsin", "Garden Apprentice", "female", true, 392, 760, 337, 755,
        [{ x: 812, y: 356, dir: 1 }, { x: 812, y: 294, dir: 1 }, { x: 224, y: 250, dir: 0 }], 812, 356,
        ["Counting alpine pumpkins and pale turnips before market.", "Saving the roundest gourd for the bonfire bench."],
        ["Carrying sweet gourds to Freydis's stall under the moon.", "Frost makes the pumpkin leaves crunch."]),

    // home_11 (554..672, 696..780, classic) -> Beds (573,730) & (653,730)
    _v("garrick", "Garrick", "Smokehouse Butcher", "male", false, 596, 760, 573, 730,
        [{ x: 608, y: 186, dir: 3 }, { x: 626, y: 186, dir: 3 }, { x: 576, y: 186, dir: 3 }], 248, 276,
        ["Stoking the alder wood embers in the smokehouse.", "Curing venison takes a patient afternoon."],
        ["Fresh smoked venison coming off the racks.", "Bringing a tray over to the plaza fire."]),
    _v("ulric", "Ulric", "Gristmill Miller", "male", false, 632, 760, 653, 730,
        [{ x: 588, y: 354, dir: 1 }, { x: 606, y: 354, dir: 3 }, { x: 584, y: 344, dir: 1 }], 588, 354,
        ["Setting the granite millstone to grind rye for Vesper's bakery.", "The mountain stream turns the wheel smoothly."],
        ["Milling fresh flour sacks by the creek.", "Waterwheel sounds steady tonight."]),

    // home_12 (726..844, 696..780, family_3_se) -> Beds (745,730), (825,730) & Child Cot (825,756)
    _v("vesper", "Vesper", "Master Night-Baker", "female", false, 764, 760, 745, 730,
        [{ x: 762, y: 180, dir: 3 }, { x: 794, y: 184, dir: 3 }, { x: 786, y: 194, dir: 3 }], 308, 268,
        ["Firing up the brick bread oven for tonight's bake.", "Dark rye dough rises best in cool twilight."],
        ["Moon-bread's straight out of the oven.", "Warm loaves headed over to the bonfire."]),
    _v("mira", "Mira", "Honey-Loaf Confectioner", "female", false, 794, 760, 825, 730,
        [{ x: 326, y: 250, dir: 0 }, { x: 326, y: 294, dir: 3 }, { x: 812, y: 186, dir: 3 }], 246, 294,
        ["Arranging honey pastries at the Night-Market pastry stall.", "Easy afternoon until the ovens hit peak heat."],
        ["Selling warm honey-loaves by the plaza fire.", "Smells sweet all across the square."]),
    _v("bjorn_w", "Bjorn", "Bakery Flour-Runner", "male", true, 816, 760, 825, 756,
        [{ x: 812, y: 186, dir: 3 }, { x: 326, y: 294, dir: 3 }, { x: 590, y: 340, dir: 0 }], 812, 186,
        ["Hauling flour sacks down the gristmill lane.", "Sneaking one warm corner crust while Vesper blinks."],
        ["Moon-bread smells twice as good after midnight.", "Stacked ten loaves on the plaza bench without tripping."]),

    // home_13 (864..982, 696..780, diag_lr) -> Beds (883,730) & (963,755)
    _v("linnea", "Linnea", "Weaver & Chandler", "female", false, 904, 760, 883, 730,
        [{ x: 908, y: 188, dir: 3 }, { x: 966, y: 186, dir: 3 }, { x: 986, y: 184, dir: 3 }], 286, 302,
        ["Weaving warm highland-ram wool blankets and dipping beeswax tapers.", "Wool and wax keep the whole hollow cozy."],
        ["Working the loom and wax vat through the night.", "Warm cloaks and beeswax candles ready for winter."]),
    _v("yrsa", "Yrsa", "Alpine Cobbler & Bootmaker", "female", false, 940, 760, 963, 755,
        [{ x: 1156, y: 192, dir: 3 }, { x: 1192, y: 188, dir: 3 }, { x: 1062, y: 186, dir: 3 }], 270, 306,
        ["Stitching fur-lined mountain boots at the cobbler's bench.", "Sturdy leather boots keep out alpine frost."],
        ["Pegging soles and shaping winter boots.", "Orrin tans the hides and I stitch the pairs."]),

    // home_14 (1002..1120, 696..780, diag_rl) -> Beds (1101,730) & (1021,755)
    _v("fenris", "Fenris", "Pack Elder & Lorekeeper", "male", false, 1044, 760, 1101, 730,
        [{ x: 820, y: 554, dir: 3 }, { x: 820, y: 502, dir: 0 }, { x: 1304, y: 696, dir: 0 }], 1304, 696,
        ["Reading pack chronicles in the Grand Pack Hall.", "Let daylight belong to Widgetwick; moonlight belongs to us."],
        ["Presiding over the Pack Hall tonight.", "Good moon for the midnight gathering."]),
    _v("wren", "Wren", "Moonmint Gatherer", "female", true, 1072, 760, 1021, 755,
        [{ x: 816, y: 328, dir: 2 }, { x: 964, y: 354, dir: 2 }, { x: 1304, y: 696, dir: 0 }], 816, 328,
        ["Snipping fresh moonmint along the garden stone wall.", "Pressed two leaves inside Fenris's chronicle book."],
        ["Moonmint glows soft blue when the breeze hits.", "Trading dry sprigs for honey-loaf crumbs later."]),

    // home_15 (1246..1368, 574..654, diag_rl) -> Beds (1349,608) & (1265,629)
    _v("nyx", "Nyx", "Stargazer & Astronomer", "female", false, 1288, 636, 1349, 608,
        [{ x: 1366, y: 340, dir: 1 }, { x: 1348, y: 356, dir: 3 }, { x: 1304, y: 718, dir: 0 }], 1334, 718,
        ["Polishing the brass telescope inside the Observatory.", "Tracking tonight's lunar zenith."],
        ["Clear glass through the telescope tonight.", "Checking the runes out at the Howling Ring."]),
    _v("selene", "Selene", "Lunar Cartographer", "female", false, 1324, 636, 1265, 629,
        [{ x: 1316, y: 362, dir: 3 }, { x: 1378, y: 344, dir: 1 }, { x: 762, y: 554, dir: 3 }], 1322, 696,
        ["Inking star-charts and mountain pass trails.", "Klara's studio in Widgetwick would love our lunar maps."],
        ["Charting constellations over the gorge.", "Good visibility from the ridge tonight."]),

    // home_16 (46..142, 574..654, classic) -> Beds (65,608) & (123,608)
    _v("orrin", "Orrin", "Master Hide-Tanner", "male", false, 84, 636, 65, 608,
        [{ x: 1062, y: 184, dir: 1 }, { x: 1048, y: 194, dir: 3 }, { x: 1118, y: 188, dir: 3 }], 244, 302,
        ["Checking the stretched mountain hides on the outdoor tanning racks.", "Fine leatherwork takes steady hands."],
        ["Curing pelts in the oak-bark vats.", "Best furs on this side of the range."]),
    _v("halvar", "Halvar", "Highland Cattle Herder", "male", false, 112, 636, 123, 608,
        [{ x: 1298, y: 188, dir: 3 }, { x: 1368, y: 188, dir: 3 }, { x: 1392, y: 162, dir: 1 }], 1280, 718,
        ["Moss stays damp and cool out by the cattle byre. Brutus likes leaning on my shoulder.", "Gentle stone hands make lifting heavy hay bales easy."],
        ["Checking the cattle in the warm byre.", "Quiet night along the north fence. My chest rune glows soft for the calves."]),
    {
        id: "vagrant",
        name: "Vagrant",
        role: "Wandering Traveler",
        gender: "male",
        isChild: false,
        neverSleeps: true,
        neverWerewolf: true,
        jobType: "roam",
        jobLabel: "Wandering Duskhollow",
        humanSprite: Config.assetUrl("villager_vagrant.png"),
        werewolfSprite: Config.assetUrl("villager_vagrant.png"),
        wolfActionSprite: "",
        sprite: Config.assetUrl("villager_vagrant.png"),
        home: { x: 274, y: 292 },
        bed:  { x: 274, y: 292 },
        work: { x: 274, y: 292 },
        shelter: { x: 284, y: 595, dir: 0 }, // The Silver Pail Tavern interior (no one sleeps here)
        workSpots: [
            { x: 274, y: 292, dir: 0 }, // Night-Market Plaza Bonfire
            { x: 488, y: 446, dir: 0 }, // Moon-Creek Stone Bridge
            { x: 820, y: 590, dir: 0 }, // Grand Pack Hall Steps
            { x: 820, y: 672, dir: 0 }  // Central Cobblestone Avenue
        ],
        socialSpot: { x: 274, y: 292 },
        humanThoughts: [
            "Walking the lantern-lit cobbles of Duskhollow.",
            "The plaza bonfire keeps the mountain chill at bay.",
            "Always glad to wander between the villages and greet everyone."
        ],
        wolfThoughts: [
            "Walking the lantern-lit cobbles of Duskhollow.",
            "The plaza bonfire keeps the mountain chill at bay.",
            "Always glad to wander between the villages and greet everyone."
        ],
        thoughts: [
            "Walking the lantern-lit cobbles of Duskhollow.",
            "The plaza bonfire keeps the mountain chill at bay.",
            "Always glad to wander between the villages and greet everyone."
        ]
    }
];

// Wire species-accurate permanent forms & night archetype labels (fixes werewolf label/lore bugs!)
for (var _di = 0; _di < VILLAGERS.length; _di++) {
    var _dv = VILLAGERS[_di];
    if (_dv.id === "ulric") {
        _dv.nightSpeciesLabel = "Werebear";
    } else if (_dv.id === "halvar") {
        _dv.neverWerewolf = true;
        _dv.speciesLabel = "Stone Golem";
        _dv.frameW = 24;
        _dv.frameH = 24;
        _dv.sprite = Config.assetUrl("dusk_halvar_golem.png");
        _dv.humanSprite = Config.assetUrl("dusk_halvar_golem.png");
        _dv.werewolfSprite = Config.assetUrl("dusk_halvar_golem.png");
        _dv.humanActionSprite = Config.assetUrl("dusk_halvar_golem_action.png");
        _dv.wolfActionSprite = Config.assetUrl("dusk_halvar_golem_action.png");
    } else if (_dv.id === "corvus") {
        _dv.neverWerewolf = true;
        _dv.speciesLabel = "Corvid-Kin";
        _dv.frameW = 24;
        _dv.frameH = 24;
        _dv.sprite = Config.assetUrl("dusk_corvus_corvid.png");
        _dv.humanSprite = Config.assetUrl("dusk_corvus_corvid.png");
        _dv.werewolfSprite = Config.assetUrl("dusk_corvus_corvid.png");
        _dv.humanActionSprite = Config.assetUrl("dusk_corvus_corvid_action.png");
        _dv.wolfActionSprite = Config.assetUrl("dusk_corvus_corvid_action.png");
    } else if (_dv.id === "selene") {
        _dv.neverWerewolf = true;
        _dv.speciesLabel = "Moon-Dhampir";
        _dv.frameW = 16;
        _dv.frameH = 20;
        _dv.sprite = Config.assetUrl("dusk_selene_human.png");
        _dv.humanSprite = Config.assetUrl("dusk_selene_human.png");
        _dv.werewolfSprite = Config.assetUrl("dusk_selene_human.png");
        _dv.humanActionSprite = Config.assetUrl("dusk_selene_human_action.png");
        _dv.wolfActionSprite = Config.assetUrl("dusk_selene_human_action.png");
    }
}

// ── Exact 8px High-Resolution A* Pathfinder (ZERO wall, water, or fence clipping; strictly road-following!) ──
var GRID = 8;
var GW = 192; // 1536 / 8
var GH = 108; // 864 / 8
var _navGrid = null; // 0 = blocked, 1 = packed-slate road (cost 1.0), 3 = interior/plaza/yard (cost 1.5), 2 = off-road grass (cost 9.0)

function _creekCenterX(y) {
    var t = y / 864.0;
    return 496 + 34 * Math.sin(t * Math.PI * 2.1 + 0.2) - 16 * Math.cos(t * Math.PI * 1.2);
}

function _buildNavGrid() {
    if (_navGrid) return _navGrid;
    var g = new Array(GW * GH);

    for (var gy = 0; gy < GH; gy++) {
        var wy = gy * GRID + GRID * 0.5;
        var cx = _creekCenterX(wy);
        for (var gx = 0; gx < GW; gx++) {
            var wx = gx * GRID + GRID * 0.5;
            var v = 2;
            if (wx < 40 || wx > 1476 || wy < 96 || wy > 820) v = 0;
            if (wy < 116 && wx >= 356 && wx <= 844) v = 0;
            if (wy >= 106) {
                var hw = (wy >= 764) ? 54 : 26;
                if (Math.abs(wx - cx) <= hw) v = 0;
            }
            g[gy * GW + gx] = v;
        }
    }

    function fillRect(x1, y1, x2, y2, val) {
        var gx0 = Math.max(0, Math.floor(x1 / GRID));
        var gx1 = Math.min(GW - 1, Math.floor(x2 / GRID));
        var gy0 = Math.max(0, Math.floor(y1 / GRID));
        var gy1 = Math.min(GH - 1, Math.floor(y2 / GRID));
        for (var yy = gy0; yy <= gy1; yy++) {
            for (var xx = gx0; xx <= gx1; xx++) {
                g[yy * GW + xx] = val;
            }
        }
    }

    // Lantern Pier & Gangway over Moon-Lake
    fillRect(650, 44, 752, 96, 1);
    fillRect(686, 94, 714, 134, 1);

    // Preferred packed-slate roads & 3 Arched Slate Bridges + Bottom Residential Avenue (y=802) + East Road to Widgetwick (y=436)
    fillRect(124, 220, 1404, 236, 1);
    fillRect(136, 428, 1532, 444, 1);
    fillRect(90,  668, 1244, 684, 1);
    fillRect(144, 224, 160,  810, 1);
    fillRect(692, 124, 708,  810, 1);
    fillRect(1064,224, 1080, 684, 1);
    fillRect(1244,224, 1260, 442, 1);
    fillRect(1140,670, 1156, 810, 1);
    fillRect(144, 794, 390,  810, 1);
    fillRect(604, 794, 1156, 810, 1);
    // Mid-row alleys & doorway spurs
    fillRect(88,  552, 160,  566, 1);
    fillRect(584, 552, 708,  566, 1);
    fillRect(988, 552, 1346, 566, 1);
    fillRect(812, 570, 828,  680, 1);
    fillRect(582, 372, 598,  438, 1);
    fillRect(977, 374, 993,  438, 1);
    fillRect(1152,376, 1168, 438, 1);
    fillRect(1340,376, 1356, 438, 1);
    fillRect(806, 404, 822,  438, 1);

    // Night-Market Plaza, Outdoor Timber Yard, Botanical Garden, Tanning Yard, Ram Pen, Howling Ring (walkable craft zones)
    fillRect(186, 198, 362, 324, 3);
    fillRect(1244,468, 1380, 554, 3);
    fillRect(736, 264, 892,  400, 3);
    fillRect(1018,132, 1082, 196, 3);
    fillRect(1252,132, 1426, 198, 3);
    fillRect(1244,672, 1364, 764, 3);

    // Block exact 4 walls of every building (leaving clean centered bottom doorway!)
    for (var i = 0; i < BUILDINGS.length; i++) {
        var b = BUILDINGS[i];
        if (b.id === "plaza") continue;
        var x1 = b.bounds.x1, y1 = b.bounds.y1, x2 = b.bounds.x2, y2 = b.bounds.y2;
        if (b.id === "watchtower") {
            fillRect(x1, y1, x2 - 20, y2 - 2, 0);
            fillRect(148, 162, 162, 228, 1);  // East exterior watchtower staircase
            fillRect(98,  162, 158, 172, 1);  // 2nd-story cantilevered timber Lookout Balcony
            continue;
        }
        // Solid outer perimeter walls (ZERO leaks on 8px grid!)
        fillRect(x1, y1, x2, y1 + 16, 0);
        fillRect(x1, y1, x1 + 8, y2, 0);
        fillRect(x2 - 8, y1, x2, y2, 0);
        var doorX = (x1 + x2) * 0.5;
        fillRect(x1, y2 - 10, doorX - 14, y2, 0);
        fillRect(doorX + 14, y2 - 10, x2, y2, 0);
        // Walkable interior + clean doorway threshold connecting straight onto the road
        fillRect(x1 + 10, y1 + 18, x2 - 10, y2 - 12, 3);
        fillRect(doorX - 10, y2 - 14, doorX + 10, y2 + 24, 1);
    }

    // Re-open clean mid-row pedestrian lanes between upper-mid & lower-mid buildings
    fillRect(88,  552, 160,  566, 1);
    fillRect(584, 552, 708,  566, 1);
    fillRect(988, 552, 1346, 566, 1);

    // Bonfire pit inside Night-Market Plaza
    fillRect(256, 250, 292, 274, 0);

    // Fenced enclosures (Outdoor Tanning Yard + Botanical Herb Garden + Highland Ram Pen) — solid rails except bottom gate!
    var fences = [
        { x1: 1012, y1: 126, x2: 1088, y2: 202, gateX: 1050 }, // Outdoor Tanning Yard
        { x1: 730,  y1: 256, x2: 898,  y2: 406, gateX: 814 },  // Botanical Herb Garden
        { x1: 1246, y1: 124, x2: 1432, y2: 206, gateX: 1338 }  // Highland Ram Pen
    ];
    for (var f = 0; f < fences.length; f++) {
        var fc = fences[f];
        fillRect(fc.x1, fc.y1, fc.x2, fc.y1 + 6, 0);
        fillRect(fc.x1, fc.y1, fc.x1 + 6, fc.y2, 0);
        fillRect(fc.x2 - 6, fc.y1, fc.x2, fc.y2, 0);
        fillRect(fc.x1, fc.y2 - 6, fc.gateX - 14, fc.y2, 0);
        fillRect(fc.gateX + 14, fc.y2 - 6, fc.x2, fc.y2, 0);
        fillRect(fc.gateX - 10, fc.y2 - 8, fc.gateX + 10, fc.y2 + 24, 1);
    }

    _navGrid = g;
    return g;
}

function isWalkable(wx, wy) {
    var g = _buildNavGrid();
    var gx = Math.floor(wx / GRID), gy = Math.floor(wy / GRID);
    if (gx < 1 || gx >= GW - 1 || gy < 1 || gy >= GH - 1) return false;
    return g[gy * GW + gx] > 0;
}

function _snapWalkable(g, gx, gy) {
    gx = Math.max(1, Math.min(GW - 2, gx));
    gy = Math.max(1, Math.min(GH - 2, gy));
    if (g[gy * GW + gx] > 0) return { x: gx, y: gy };
    for (var r = 1; r <= 4; r++) {
        for (var dy = -r; dy <= r; dy++) {
            for (var dx = -r; dx <= r; dx++) {
                var nx = gx + dx, ny = gy + dy;
                if (nx >= 1 && nx < GW - 1 && ny >= 1 && ny < GH - 1 && g[ny * GW + nx] > 0) {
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
    var inOpen = new Uint8Array(GW * GH);
    for (var i = 0; i < GW * GH; i++) { gScore[i] = 1e9; fScore[i] = 1e9; cameFrom[i] = -1; }

    var open = [startIdx];
    gScore[startIdx] = 0;
    fScore[startIdx] = Math.abs(t.x - s.x) + Math.abs(t.y - s.y);
    inOpen[startIdx] = 1;

    var dirs = [
        [1, 0, 1.0], [-1, 0, 1.0], [0, 1, 1.0], [0, -1, 1.0],
        [1, 1, 1.414], [-1, 1, 1.414], [1, -1, 1.414], [-1, -1, 1.414]
    ];

    var found = false;
    var iters = 0;
    while (open.length > 0 && iters < 14000) {
        iters++;
        var bestPos = 0, bestF = fScore[open[0]];
        for (var k = 1; k < open.length; k++) {
            var fk = fScore[open[k]];
            if (fk < bestF) { bestF = fk; bestPos = k; }
        }
        var cur = open[bestPos];
        open[bestPos] = open[open.length - 1];
        open.pop();
        inOpen[cur] = 0;

        if (cur === goalIdx) { found = true; break; }
        closed[cur] = 1;

        var cx = cur % GW, cy = (cur - cx) / GW;
        for (var d = 0; d < 8; d++) {
            var dx = dirs[d][0], dy = dirs[d][1];
            var nx = cx + dx, ny = cy + dy;
            if (nx < 0 || nx >= GW || ny < 0 || ny >= GH) continue;
            var nIdx = ny * GW + nx;
            if (closed[nIdx] || g[nIdx] === 0) continue;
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
            var cellType = g[nIdx];
            var terrain = (cellType === 1) ? 1.0 : ((cellType === 3) ? 1.5 : 8.5);
            var ng = gScore[cur] + dirs[d][2] * terrain;
            if (ng < gScore[nIdx]) {
                cameFrom[nIdx] = cur;
                gScore[nIdx] = ng;
                fScore[nIdx] = ng + Math.hypot(t.x - nx, t.y - ny);
                if (!inOpen[nIdx]) { open.push(nIdx); inOpen[nIdx] = 1; }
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

// ── Rich Handcrafted Duskhollow Pairwise Conversations ────────────────────────
var PAIRED_DIALOGUES = [
    { a: "torin", b: "doran", context: "any",
      line1: "Stoke the coal trough high, Doran. Moon-silver only folds clean when it's white-hot.",
      line2: "Bellows are going, Master Torin. That new axehead will hold an edge till winter." },
    { a: "corvus", b: "orin", context: "any",
      line1: "Any lantern glints coming down the pass from Widgetwick, Orin?",
      line2: "Just a trader's mule and two owls, Corvus. Quiet night." },
    { a: "vesper", b: "mira", context: "any",
      line1: "Did Ulric drop off the rye sacks from the mill yet, Mira?",
      line2: "Three sacks by the hearth, Vesper. Ground extra juniper for the honey-loaves too." },
    { a: "vesper", b: "bjorn_w", context: "any",
      line1: "Easy on those flour sacks, Bjorn. You'll dust the whole floor white.",
      line2: "Sorry, Vesper. Mira promised me the first warm honey-bun though." },
    { a: "sylvi", b: "talia", context: "any",
      line1: "Wolfsbane petals opened right on schedule today, Talia.",
      line2: "Lake mist keeps the roots healthy, Sylvi. Baskets are by your cauldron." },
    { a: "sylvi", b: "lumi", context: "any",
      line1: "Finished cataloging the silver-sage tinctures on the top shelf, Lumi?",
      line2: "All corked and labeled by moon-phase, Sylvi." },
    { a: "alder", b: "astrid_d", context: "any",
      line1: "What should we open with at the bonfire, Astrid? 'The Silver Gorge' or 'Pine-Wind Howl'?",
      line2: "Start with 'The Silver Gorge', Alder. Gets the whole crowd moving." },
    { a: "sable", b: "bastian", context: "any",
      line1: "Tap the cinnamon-apple cask before moonrise, Bastian. The smiths arrive thirsty.",
      line2: "Already racked and spiced, Sable. Should go fast tonight." },
    { a: "mirek", b: "cedric", context: "any",
      line1: "Silver-trout are rising under the west pier lanterns, Cedric.",
      line2: "Saw a few ripples while coiling rope, Mirek. Garrick will trade venison for those." },
    { a: "mirek", b: "bram", context: "any",
      line1: "Good knot-work on those dip nets, Bram.",
      line2: "Thanks, Mirek. Soon as the moon's up I'm catching the biggest trout in the lake." },
    { a: "nyx", b: "selene", context: "any",
      line1: "Moved the brass telescope three notches east, Selene. Clear ridge tonight.",
      line2: "Inking the zenith onto the chart now, Nyx. Klara in Widgetwick would like this one." },
    { a: "fenris", b: "kael", context: "any",
      line1: "All three bridges holding up against the spring melt, Kael?",
      line2: "Solid as ever, Elder Fenris. No loose flagstones, lanterns are trimmed." },
    { a: "orrin", b: "yrsa", context: "any",
      line1: "Pulled two oak-tanned hides off the racks for your boot orders, Yrsa.",
      line2: "Good timing, Orrin. Kael and Rurik have been asking about fur-lined soles." },
    { a: "garrick", b: "ulric", context: "any",
      line1: "Alder-smoked venison jerky ready for your mill shift, Ulric. Trade for rye?",
      line2: "Fair deal, Garrick. Good to have on a long night shift." },
    { a: "kestrel", b: "rurik", context: "any",
      line1: "Those silver-pine trunks you felled planed clean on the trestle, Rurik.",
      line2: "Picked the driest ones off the east ridge. Split an extra cord for the bonfire too." },
    { a: "rurik", b: "torvi", context: "any",
      line1: "Easy, Torvi. That kindling bundle's bigger than you are.",
      line2: "Wait till moonrise, Rurik. Once I shift I can haul three of 'em." },
    { a: "halvar", b: "linnea", context: "any",
      line1: "Brought fresh tallow and brushed wool from the cattle byre, Linnea.",
      line2: "Appreciate it, Halvar. I'll dip tapers for the watchtower crew." },
    { a: "freydis", b: "pip", context: "any",
      line1: "Night-Market stalls are stocked. Just waiting on your lanterns, Pip.",
      line2: "On my last lap down Center Avenue, Freydis." },
    { a: "tamsin", b: "wren", context: "any",
      line1: "Race you from the pumpkin beds to the Howling Ring when the bell tolls, Wren?",
      line2: "You're on. Just let me tuck this moonmint in Sylvi's basket." },
    { a: "freya_w", b: "finn", context: "any",
      line1: "Catch any minnows by the south bridge yet, Finn?",
      line2: "Two silver ones, Freya. See you by the bonfire before midnight." },
    { a: "fenris", b: "nyx", context: "any",
      line1: "Clear moon for tonight's gathering at the Ring, Nyx?",
      line2: "Not a cloud above the ridge, Elder Fenris." },
    { a: "torin", b: "yrsa", context: "any",
      line1: "Forged a batch of iron boot-tacks and clasps for your bench, Yrsa.",
      line2: "Thanks, Torin. Half the pack wore through their heels on the slate roads." }
];

var VILLAGER_TOPICS = {
    torin:    { craft: "Moon-Silver Smithing", workplace: "the Night-Smithy", workTopic: "forging moon-silver blades and tools", workDetail: "Tempered a chisel and a rack of iron lantern hooks.", question: "How's the moon-silver forge running tonight?" },
    doran:    { craft: "Forge Bellows & Quenching", workplace: "the Night-Smithy", workTopic: "stoking coal embers and quenching steel", workDetail: "Kept the bellows steady and refilled the quench trough.", question: "Keeping the forge embers hot over at Torin's?" },
    kael:     { craft: "Bridge Wardenship", workplace: "the three gorge bridges", workTopic: "patrolling the slate crossings over the creek", workDetail: "Walked all three stone bridges. Quiet and clear.", question: "Any travelers crossing the gorge bridges lately?" },
    corvus:   { craft: "Moon-Bell Watch", workplace: "the Moon-Bell Watchtower", workTopic: "sweeping the alpine ridge with the signal lantern", workDetail: "Clear skies over the north pass. Trimmed the tower brazier.", question: "All quiet across the pine ridge from the watchtower?" },
    mirek:    { craft: "Moon-Lake Angling", workplace: "the Moon-Lake Lantern Pier", workTopic: "casting night-lines for silver-trout", workDetail: "Pulled in four silver-trout near the lantern pier.", question: "Are the silver-trout biting off Moon-Lake pier?" },
    cedric:   { craft: "Ferry & Net-Work", workplace: "the Northern Timber Dock", workTopic: "mending mooring lines and fishing nets", workDetail: "Tarred the pier pilings and coiled hemp ropes.", question: "How's the lake mist looking down at the boat dock?" },
    bram:     { craft: "Pier Net-Running", workplace: "Moon-Lake Pier", workTopic: "hauling trout baskets and coiling dock ropes", workDetail: "Helped Mirek and Cedric mend two dip nets.", question: "Hauling trout baskets up from the pier today, Bram?" },
    tamsin:   { craft: "Alpine Crop Harvesting", workplace: "the Botanical & Pumpkin Garden", workTopic: "tending alpine pumpkins and pale turnips", workDetail: "Picked three alpine pumpkins for Vesper.", question: "How are the alpine pumpkins growing in the garden?" },
    wren:     { craft: "Moonmint Gathering", workplace: "the Botanical Garden", workTopic: "snipping luminous moonmint leaves", workDetail: "Cut two bundles of fresh moonmint.", question: "Found any bright moonmint leaves in the rows?" },
    sylvi:    { craft: "Apothecary Brewing", workplace: "the Apothecary & Infirmary", workTopic: "simmering lunar tonics and silver-sage tea", workDetail: "Brewed a pot of silver-sage and wolfsbane tonic.", question: "What's simmering in the apothecary cauldron?" },
    talia:    { craft: "Root Cultivation", workplace: "the Botanical Beds", workTopic: "weeding wolfsbane and medicinal alpine roots", workDetail: "Mulched the wolfsbane rows with pine needles.", question: "How are the wolfsbane beds faring this evening?" },
    freya_w:  { craft: "Herb-Basket Running", workplace: "the Herb Garden & Apothecary", workTopic: "carrying woven sage baskets for Sylvi", workDetail: "Carried three baskets of silver-sage over to Sylvi.", question: "Keeping Sylvi's herb baskets full today, Freya?" },
    pip:      { craft: "Street-Lantern Lighting", workplace: "Duskhollow's slate avenues", workTopic: "trimming tallow wicks in every moon-lantern", workDetail: "Cleaned the lantern glass from the Watchtower to the Ring.", question: "Are all the street moon-lanterns trimmed and ready?" },
    lumi:     { craft: "Elixir Archiving", workplace: "the Apothecary shelves", workTopic: "labeling glowing glass phials and herb jars", workDetail: "Sorted twenty moonmint and sage vials on the oak shelf.", question: "Cataloging new phials over at the Apothecary?" },
    alder:    { craft: "Skaldic Fiddling", workplace: "the Bonfire Plaza & Tavern", workTopic: "tuning my cedar fiddle for pack reels", workDetail: "Rosined the bow and worked out a new jig for tonight.", question: "Got a new fiddle reel ready for the bonfire crowd?" },
    astrid_d: { craft: "Pack Ballads & Song", workplace: "The Silver Pail Tavern", workTopic: "rehearsing northern ballads by the hearth", workDetail: "Ran through a new chorus about the gorge before dusk.", question: "What ballad are you singing at The Silver Pail tonight?" },
    kestrel:  { craft: "Timber Carpentry", workplace: "the Carpenter's Workshop", workTopic: "planing silver-pine beams and shutters", workDetail: "Fitted oak storm-shutters and mortised roof rafters.", question: "What woodwork is on your bench at the Carpenter's?" },
    rurik:    { craft: "Silver-Pine Woodcutting", workplace: "the Eastern Timber Yard", workTopic: "splitting seasoned pine logs for hearths", workDetail: "Split two stacks of dry pine for the plaza fire.", question: "Splitting plenty of dry pine over at the timber yard?" },
    torvi:    { craft: "Kindling Gathering", workplace: "the Timber Yard", workTopic: "stacking fragrant pine kindling bundles", workDetail: "Stacked four heaps of kindling beside Rurik's block.", question: "Piling up lots of pine kindling for the bonfire, Torvi?" },
    sable:    { craft: "Tavernkeeping", workplace: "The Silver Pail Tavern", workTopic: "brewing dark pine-coffee and spiced cider", workDetail: "Wiped the bar and set a pot of spiced cider on the hearth.", question: "How's the crowd shaping up at The Silver Pail?" },
    bastian:  { craft: "Coopering & Cider Brewing", workplace: "The Silver Pail Cellar", workTopic: "hooping oak kegs and spicing mountain cider", workDetail: "Tapped a cask of cinnamon-apple cider from autumn.", question: "Tapped a fresh cider cask at the tavern yet?" },
    freydis:  { craft: "Night-Market Trading", workplace: "the Night-Market Plaza", workTopic: "arranging loaves, furs, and lantern trinkets", workDetail: "Laid out wool cloaks, smoked meat, and honey jars under the awnings.", question: "What's selling fastest at the Night-Market stalls?" },
    finn:     { craft: "Creekside Line-Setting", workplace: "the Southern Creek & Stone Well", workTopic: "setting night-lines and skipping slate stones", workDetail: "Baited three creek lines under the south bridge.", question: "Any luck setting lines along the creek bank, Finn?" },
    garrick:  { craft: "Smokehouse Curing", workplace: "the Smokehouse", workTopic: "alder-smoking venison and highland sausage", workDetail: "Hung a fresh rack of venison over slow alder embers.", question: "What's smoking over the alder coals in your smokehouse?" },
    ulric:    { craft: "Waterwheel Milling", workplace: "the Waterwheel Gristmill", workTopic: "grinding dark rye on the granite millstone", workDetail: "Milled five sacks of dark rye flour on the stone.", question: "Is the creek turning the gristmill wheel steady today?" },
    vesper:   { craft: "Night-Baking", workplace: "Vesper's Night-Bakery", workTopic: "baking crusty moon-bread in the brick oven", workDetail: "Pulled a dozen rye loaves out of the brick oven.", question: "What's baking in the Night-Bakery?" },
    mira:     { craft: "Spiced Confectionery", workplace: "Vesper's Night-Bakery", workTopic: "glazing juniper-and-honey pastries", workDetail: "Dusted two trays of warm honey-buns with clover sugar.", question: "Whipped up a fresh batch of spiced honey pastries?" },
    bjorn_w:  { craft: "Bakery Flour-Running", workplace: "the Bakery & Gristmill trail", workTopic: "hauling fresh flour sacks for Vesper and Mira", workDetail: "Hauled two rye sacks up from Ulric's mill.", question: "Hauling flour sacks between the mill and bakery, Bjorn?" },
    linnea:   { craft: "Weaving & Candlemaking", workplace: "Weaver & Chandler Hall", workTopic: "weaving ram-wool blankets and dipping tapers", workDetail: "Dipped three dozen beeswax candles and started a wool cloak.", question: "How are the wool looms and candle vats coming along?" },
    yrsa:     { craft: "Alpine Bootmaking", workplace: "the Tannery & Cobbler Bench", workTopic: "stitching fur-lined storm boots", workDetail: "Pegged heavy soles onto two pairs of gorge boots.", question: "Stitching sturdy new alpine boots at your bench?" },
    fenris:   { craft: "Pack Lore & Council", workplace: "the Grand Pack Hall", workTopic: "tending pack chronicles and village counsel", workDetail: "Logged this week's Widgetwick trade in the Pack Ledger.", question: "What wisdom are you reading in the Pack Hall today, Elder?" },
    orin:     { craft: "Watchtower Lookout", workplace: "the Moon-Bell Balcony", workTopic: "keeping lookout and tending the Moon-Bell rope", workDetail: "Checked the bell clapper and spotted deer on the high ridge.", question: "Good view across the hollow from the Moon-Bell Tower?" },
    nyx:      { craft: "Lunar Astronomy", workplace: "Nyx's Observatory", workTopic: "charting moon-phases through the brass lens", workDetail: "Polished the brass lens ahead of tonight's lunar zenith.", question: "What do the stars and moon show in the Observatory?" },
    selene:   { craft: "Lunar Cartography", workplace: "Nyx's Observatory", workTopic: "inking star-maps and alpine pass charts", workDetail: "Inked two overlooks above Moon-Lake onto parchment.", question: "Charted any new constellations or mountain trails?" },
    orrin:    { craft: "Hide Tanning", workplace: "the Outdoor Tannery Yard", workTopic: "curing alpine hides in oak-bark vats", workDetail: "Scraped and oiled three pelts on the stretching frames.", question: "How are the hides curing in the tannery vats?" },
    halvar:   { craft: "Highland Cattle Herding", workplace: "the Northern Cattle Pen", workTopic: "feeding hay bales and tending the highland cattle", workDetail: "Tossed clover hay into the byre. Brutus and the calves are calm.", question: "How are the highland cattle faring in the northern pen?" }
};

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

function generateDynamicConversation(vA, vB, context, hour, isWerewolf) {
    var tA = VILLAGER_TOPICS[vA.id];
    var tB = VILLAGER_TOPICS[vB.id];
    var nmA = vA.name;
    var nmB = vB.name;

    if (!tA || !tB) {
        var quiet = _pick([
            [ "Crisp breeze through the gorge tonight, " + nmB + ".", "Yeah, feels good, " + nmA + ". Good weather for the hollow." ],
            [ "Catch you by the bonfire later, " + nmB + "?", "Count on it, " + nmA + "." ]
        ]);
        return { speakerA: nmA, roleA: vA.role, line1: quiet[0], speakerB: nmB, roleB: vB.role, line2: quiet[1] };
    }

    var pool = null;

    if (context === "rain") {
        pool = [
            [
                "Ugh, wet fur is the worst, right " + nmB + "? This mountain rain doesn't mess around.",
                "Tell me about it, " + nmA + ". " + tB.workDetail + " Shaking out my cloak took five minutes.",
                "At least Sable's got the hearth roaring over at The Silver Pail."
            ],
            [
                "Storm's rolling straight down the gorge, " + nmB + ". Everything dry over at " + tB.workplace + "?",
                "Dry enough, " + nmA + ". " + tB.workDetail
            ]
        ];
    } else if (context === "snow") {
        pool = [
            [
                "Fresh snow on the pines tonight, " + nmB + ". Good thing we've got thick winter coats, eh?",
                "Seriously, " + nmA + ". " + tB.workDetail + " Tracks show up clear in the powder too.",
                "Makes the midnight patrol easier."
            ],
            [
                "Cold snap hit the hollow fast, " + nmB + ". Grabbing spiced cider after " + tB.workplace + "?",
                "First thing I'm doing, " + nmA + ". " + tB.workDetail
            ]
        ];
    } else if (context === "tavern") {
        pool = [
            [
                "Pull up a stool at The Silver Pail, " + nmB + ". How'd things go at " + tB.workplace + "?",
                "Busy shift, " + nmA + ". " + tB.workDetail + " Sable's spiced cider really hits the spot.",
                "First mug's on me tonight."
            ],
            [
                "Good to catch you by the tavern hearth, " + nmB + ". " + tB.question,
                "Yeah, finally off my feet, " + nmA + ". " + tB.workDetail
            ]
        ];
    } else if (context === "bonfire") {
        pool = [
            [
                "Bonfire sparks are climbing to the pines tonight, " + nmB + ". " + tB.question,
                "Best square in the mountains once dusk hits, " + nmA + ". " + tB.workDetail,
                "Grab a venison skewer before they're gone."
            ],
            [
                "Alder's fiddle and crackling pine logs. Hard to beat, right " + nmB + "?",
                "Whole pack ends up here sooner or later, " + nmA + ". " + tB.workDetail
            ]
        ];
    } else if (context === "howling") {
        pool = [
            [
                "Silver glow off the standing stones is wild tonight, " + nmB + ". Ready for the midnight chorus?",
                "All wrapped up at " + tB.workplace + ", " + nmA + ". " + tB.workDetail,
                "They'll hear us all the way over in Widgetwick tonight."
            ]
        ];
    } else if (isWerewolf || context === "night" || (hour !== undefined && (hour >= 20 || hour < 5))) {
        pool = [
            [
                "Moon's bright over the ridge, " + nmB + ". " + tB.question,
                "Moving fast tonight, " + nmA + ". " + tB.workDetail,
                "Catch you by the bonfire once we wrap up."
            ],
            [
                "Nothing beats werewolf pace at " + tA.workplace + ", huh " + nmB + "?",
                "Ha, you said it, " + nmA + ". " + tB.workDetail + " We'll finish hours ahead of dawn."
            ],
            [
                "Hey " + nmB + ", crisp night air out. How's " + tB.workTopic + " holding up?",
                "Smooth as silk, " + nmA + ". " + tB.workDetail
            ]
        ];
    } else {
        // Slow, cozy Human Afternoon prep (12:00 - 20:00)
        pool = [
            [
                "Easy afternoon, " + nmB + "... still shaking off the morning sleep?",
                "Almost awake, " + nmA + ". " + tB.workDetail + " Daylight's for prep; moonlight's for the real shift.",
                "Amen to that. Let Widgetwick have the noon sun."
            ],
            [
                "Hey " + nmB + ", just getting " + tA.workplace + " set up before sundown. " + tB.question,
                "Slow and steady, " + nmA + ". " + tB.workDetail
            ],
            [
                "Cool alpine breeze before twilight, " + nmB + ". How's " + tB.workTopic + " looking for tonight?",
                "All lined up, " + nmA + ". " + tB.workDetail + " See you at The Silver Pail after dusk."
            ]
        ];
    }

    var chosen = _pick(pool);
    var res = { speakerA: nmA, roleA: vA.role, line1: chosen[0], speakerB: nmB, roleB: vB.role, line2: chosen[1] };
    if (chosen.length >= 3) res.line3 = chosen[2];
    return res;
}

var MINDFULNESS_PROMPTS = [
    "Take a slow breath like crisp pine air drifting down Moon-Creek.",
    "Unclench your shoulders and let the plaza bonfire warm your thoughts.",
    "One steady task at a time — even the Moon-Bell only rings when it's time.",
    "Listen to the quiet gorge water. Rest is part of every good watch.",
    "Pause for a sip of water before the next stretch of work.",
    "Let your eyes wander to the silver horizon for twenty seconds.",
    "You don't have to sprint every night — pacing keeps the whole pack strong.",
    "Warm hearth, clear sky, steady breath. You're doing fine."
];

var GOSSIP_DIALOGUES = [
    { a: "corvus", b: "sable", line1: "Heard from Widgetwick traders that someone's still chasing sheep across their square.", line2: "Least our rams stay in the pen — mostly." },
    { a: "nyx", b: "fenris", line1: "The Imladris elves sent a star-chart asking why we're awake till dawn.", line2: "Tell them the best constellations don't even show up till two." },
    { a: "torin", b: "doran", line1: "Rumor says Kragdûr's forge hit a new coal vein three shafts deep.", line2: "Good for them — tell them to send a crate north before frost!" }
];

function getDialogue(vAOrId, vBOrId, context, hour, isWerewolf) {
    var vA = _findVillager(vAOrId);
    var vB = _findVillager(vBOrId);
    if (!vA || !vB) return null;
    if (vA.id === "vagrant" || vB.id === "vagrant") return null;
    var ctx = context || "work";
    var matches = [];
    for (var i = 0; i < PAIRED_DIALOGUES.length; i++) {
        var d = PAIRED_DIALOGUES[i];
        if ((d.a === vA.id && d.b === vB.id) || (d.a === vB.id && d.b === vA.id)) {
            if (d.context === "any" || d.context === ctx) matches.push(d);
        }
    }
    if (matches.length > 0 && Math.random() < 0.65) {
        var ch = matches[Math.floor(Math.random() * matches.length)];
        if (ch.a === vA.id) return { speakerA: vA.name, roleA: vA.role, line1: ch.line1, speakerB: vB.name, roleB: vB.role, line2: ch.line2, line3: ch.line3 || "" };
        return { speakerA: vB.name, roleA: vB.role, line1: ch.line1, speakerB: vA.name, roleB: vA.role, line2: ch.line2, line3: ch.line3 || "" };
    }
    return generateDynamicConversation(vA, vB, ctx, hour, isWerewolf);
}
