// MrglmireData.js — V2 Dense Coastline & Swamp Archipelago data for Mrglmire Cove:
// 29 tribal finfolk villagers across 14 dwellings & 8 open-air workshops/yards,
// boardwalk + mainland beach A* navigation, open-water dive shortcuts, lighting & dialogues.
.pragma library
.import "VillageConfig.js" as Config

var BUILDINGS = [
    { id: "hut_nursery",   name: "Spawning-Pool Watch Shack", doorX: 396,  bounds: { x1: 356,  y1: 148, x2: 436,  y2: 212 } },
    { id: "hut_mire_1",    name: "Bog-Moss Stilt Hut",        doorX: 120,  bounds: { x1: 76,   y1: 480, x2: 164,  y2: 546 } },
    { id: "hut_mire_2",    name: "Crooked-Post Stilt Hut",    doorX: 256,  bounds: { x1: 212,  y1: 480, x2: 300,  y2: 546 } },
    { id: "hut_mire_3",    name: "Eel-Channel Stilt Hut",     doorX: 430,  bounds: { x1: 386,  y1: 312, x2: 474,  y2: 378 } },
    { id: "hut_mire_4",    name: "Estuary-Edge Stilt Hut",    doorX: 526,  bounds: { x1: 482,  y1: 480, x2: 570,  y2: 546 } },
    { id: "hut_shaman",    name: "Shaman's Spore-Hut",        doorX: 400,  bounds: { x1: 356,  y1: 742, x2: 444,  y2: 808 } },
    { id: "hut_chieftain", name: "Great Mrgl Hut",            doorX: 768,  bounds: { x1: 696,  y1: 318, x2: 840,  y2: 408 } },
    { id: "hut_deepfin",   name: "Deepfin Mystic Hut",        doorX: 616,  bounds: { x1: 572,  y1: 614, x2: 660,  y2: 682 } },
    { id: "hut_archive",   name: "Tide-Scroll Archive",       doorX: 616,  bounds: { x1: 572,  y1: 732, x2: 660,  y2: 798 } },
    { id: "hut_tide_1",    name: "Scallop-Dome Hut West",     doorX: 988,  bounds: { x1: 944,  y1: 324, x2: 1032, y2: 392 } },
    { id: "hut_tide_2",    name: "Scallop-Dome Hut East",     doorX: 1110, bounds: { x1: 1066, y1: 324, x2: 1154, y2: 392 } },
    { id: "hut_reef_1",    name: "Reefclaw Hunters' Lodge",   doorX: 988,  bounds: { x1: 944,  y1: 494, x2: 1032, y2: 562 } },
    { id: "hut_reef_2",    name: "Coral-Divers' Bunk Hut",    doorX: 1116, bounds: { x1: 1072, y1: 494, x2: 1160, y2: 562 } },
    { id: "hut_shipwreck", name: "Caravel Shipwreck Bunks",   doorX: 1392, bounds: { x1: 1308, y1: 626, x2: 1484, y2: 732 } }
];

var VILLAGERS = [
    // === CENTER ESTUARY: GREAT MRGL LONGHOUSE COMPOUND ===
    {
        id: "rrlglug", name: "Chieftain Rrlglug", role: "High Chieftain of Mrglmire",
        tribe: "chieftain", jobLabel: "Inspecting the cove & boardwalks", workEmote: "wave",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_chieftain.png"),
        actionSprite: Config.assetUrl("mrgl_action_spear.png"),
        home: { x: 768, y: 432 }, bed: { x: 712, y: 346 },
        hall: { x: 768, y: 434, dir: 0 },
        workSpots: [
            { x: 768, y: 434, dir: 0 }, { x: 512, y: 442, dir: 1 },
            { x: 1048, y: 442, dir: 2 }, { x: 1318, y: 516, dir: 3 }
        ],
        thoughts: [
            "WHO left a fish on the main boardwalk? ...Oh. It was me. Carry on.",
            "Mrglmire law #1: Whoever holds the biggest shiny shell is in charge!",
            "Real sandy coastline on the east, lush murky bog on the west—finest cove in the Known Lands!"
        ]
    },
    {
        id: "brrglfin", name: "Brrgl-Fin", role: "Shell-Gong Herald",
        tribe: "tidefin", jobLabel: "Guarding the Shell-Gong & North Pier", workEmote: "music",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 768, y: 432 }, bed: { x: 808, y: 346 },
        hall: { x: 726, y: 436, dir: 2 },
        workSpots: [
            { x: 690, y: 432, dir: 3 }, { x: 754, y: 98, dir: 3 },
            { x: 642, y: 178, dir: 2 }, { x: 838, y: 436, dir: 1 }
        ],
        thoughts: [
            "Only supposed to strike the Giant Shell-Gong for emergencies... or chowder time!",
            "Checked the offshore Reef-Harpoon Platform—twelve big groupers circling the shoals!"
        ]
    },

    // === WEST SWAMP ARCHIPELAGO: MIREFIN TRIBE (Nursery, Cauldron Deck, Plankwright, Eel-Weir, Fungus Farm) ===
    {
        id: "grrlgl", name: "Grrlgl", role: "Mud-Pool Keeper & Tadpole Nanny",
        tribe: "mirefin", jobLabel: "Leading the Tadpole Parade", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        home: { x: 396, y: 226 }, bed: { x: 370, y: 174 },
        hall: { x: 710, y: 446, dir: 2 },
        workSpots: [
            { x: 152, y: 252, dir: 3 }, { x: 272, y: 252, dir: 3 },
            { x: 204, y: 342, dir: 2 }, { x: 396, y: 248, dir: 3 }
        ],
        thoughts: [
            "Seventeen tadpoles counted. Eighteen? ...Mrrgl, one is a frog again.",
            "Stay in a neat wobbly line behind me, hatchlings—no nibbling the cauldron herbs!",
            "Our woven reed nursery fence keeps even the nosiest bog-turtles out of the mud basins."
        ]
    },
    {
        id: "pipscale", name: "Pipscale", role: "Nursery Egg-Warmth Keeper",
        tribe: "mirefin", jobLabel: "Checking mud-basin temperature", workEmote: "drop",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 396, y: 226 }, bed: { x: 418, y: 174 },
        hall: { x: 684, y: 446, dir: 2 },
        workSpots: [
            { x: 214, y: 252, dir: 3 }, { x: 108, y: 252, dir: 3 },
            { x: 396, y: 192, dir: 0 }, { x: 332, y: 252, dir: 3 }
        ],
        thoughts: [
            "Tucking warm peat moss around the nursery rims so every bubble pops just right!",
            "Three hatchlings grew their back-quills overnight—Grrlgl is going to be so proud!"
        ]
    },
    {
        id: "slurrp", name: "Slurrp", role: "Bog Reed & Lotus Forager",
        tribe: "mirefin", jobLabel: "Harvesting marsh reeds & duckweed", workEmote: "wave",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 120, y: 556 }, bed: { x: 90, y: 506 },
        hall: { x: 678, y: 426, dir: 2 },
        workSpots: [
            { x: 68, y: 512, dir: 1 }, { x: 118, y: 636, dir: 1 },
            { x: 136, y: 372, dir: 3 }, { x: 472, y: 252, dir: 0 }
        ],
        thoughts: [
            "Tidefin cousins love dry sand—give me squishy emerald bog-moss between my toes!",
            "Delivering fresh marsh-lotus roots straight to Wartgl's bubbling alchemy cauldron!"
        ]
    },
    {
        id: "wartgl", name: "Wartgl", role: "Swamp Cauldron Alchemist",
        tribe: "mirefin", jobLabel: "Brewing bog-tonics at Alchemy Deck", workEmote: "toast",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin_shaman.png"),
        actionSprite: Config.assetUrl("mrgl_action_chant.png"),
        home: { x: 120, y: 556 }, bed: { x: 140, y: 506 },
        hall: { x: 742, y: 454, dir: 3 },
        workSpots: [
            { x: 146, y: 362, dir: 3 }, { x: 126, y: 336, dir: 3 },
            { x: 188, y: 356, dir: 1 }, { x: 152, y: 726, dir: 3 }
        ],
        thoughts: [
            "Two pinches of glow-spore, one frog-lily, stir clockwise—voila, waterproof scale-balm!",
            "Wait... why do amphibians even NEED waterproof scale-balm? Never mind, tastes minty!"
        ]
    },
    {
        id: "krrkl", name: "Krrkl", role: "Master Plankwright",
        tribe: "mirefin", jobLabel: "Sawing replacement boardwalk planks", workEmote: "hammer",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 256, y: 556 }, bed: { x: 226, y: 506 },
        hall: { x: 792, y: 452, dir: 1 },
        workSpots: [
            { x: 276, y: 366, dir: 3 }, { x: 326, y: 344, dir: 1 },
            { x: 190, y: 504, dir: 1 }, { x: 358, y: 442, dir: 0 }
        ],
        thoughts: [
            "Cut twenty fresh cypress planks on the sawhorse today—intentionally crooked for style!",
            "If a plank squeaks, lash kelp rope around it. If it sinks, declare it a swim-step!"
        ]
    },
    {
        id: "muckfin", name: "Muckfin", role: "Peat-Moss Harvester",
        tribe: "mirefin", jobLabel: "Digging rich swamp peat", workEmote: "drop",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        home: { x: 256, y: 556 }, bed: { x: 276, y: 506 },
        hall: { x: 816, y: 452, dir: 1 },
        workSpots: [
            { x: 322, y: 512, dir: 2 }, { x: 258, y: 636, dir: 2 },
            { x: 458, y: 598, dir: 1 }, { x: 82, y: 442, dir: 3 }
        ],
        thoughts: [
            "Fished a mossy iron kettle out of the peat channel! Mmrrsh says it's 'vintage'!",
            "Why walk three boardwalk corners when a ten-second bog swim gets you there half as dry?"
        ]
    },
    {
        id: "glubba", name: "Glubba", role: "Swamp-Broth Cook",
        tribe: "mirefin", jobLabel: "Simmering mushroom & eel chowder", workEmote: "toast",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin_shaman.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 430, y: 392 }, bed: { x: 400, y: 338 },
        hall: { x: 752, y: 386, dir: 0 },
        workSpots: [
            { x: 430, y: 356, dir: 3 }, { x: 744, y: 378, dir: 3 },
            { x: 312, y: 726, dir: 3 }, { x: 174, y: 368, dir: 3 }
        ],
        thoughts: [
            "Today's feast pot: Glow-Shroom & Eel Chowder! Harmless side effect: glowing hiccups.",
            "Carrying a steaming tureen over to Chieftain Rrlglug's longhouse table!"
        ]
    },
    {
        id: "snagfin", name: "Snagfin", role: "Eel-Weir Trapper",
        tribe: "mirefin", jobLabel: "Checking V-stake marsh eel traps", workEmote: "toast",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_spear.png"),
        home: { x: 430, y: 392 }, bed: { x: 450, y: 338 },
        hall: { x: 856, y: 446, dir: 1 },
        workSpots: [
            { x: 540, y: 342, dir: 3 }, { x: 584, y: 346, dir: 0 },
            { x: 552, y: 252, dir: 3 }, { x: 552, y: 412, dir: 3 }
        ],
        thoughts: [
            "Our V-shaped wooden weir stakes funnel every fat marsh-eel right up to my net!",
            "Hung five silver bog-trout on the weir rack before the gulls even woke up!"
        ]
    },
    {
        id: "croakgl", name: "Croakgl", role: "Estuary Fish-Pen Warden",
        tribe: "mirefin", jobLabel: "Feeding prize groupers in the Fish-Pen", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 526, y: 556 }, bed: { x: 496, y: 506 },
        hall: { x: 702, y: 424, dir: 2 },
        workSpots: [
            { x: 666, y: 524, dir: 2 }, { x: 666, y: 492, dir: 2 },
            { x: 590, y: 516, dir: 2 }, { x: 766, y: 526, dir: 1 }
        ],
        thoughts: [
            "Built a bamboo picket corral right in the brackish channel—freshest fish pantry ever!",
            "Stop naming the prize groupers, Croakgl... nobody wants to eat 'Sir Bubbles'!"
        ]
    },
    {
        id: "boghop", name: "Boghop", role: "Kelp-Rope Bridge Lasher",
        tribe: "mirefin", jobLabel: "Tightening boardwalk kelp bindings", workEmote: "hammer",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 526, y: 556 }, bed: { x: 546, y: 506 },
        hall: { x: 832, y: 424, dir: 1 },
        workSpots: [
            { x: 642, y: 312, dir: 2 }, { x: 880, y: 304, dir: 1 },
            { x: 458, y: 492, dir: 2 }, { x: 294, y: 368, dir: 3 }
        ],
        thoughts: [
            "Braided mangrove vines hold wet planks tighter than rusty landwalker iron nails!",
            "Checked every piling under the Great Mrgl Plaza—barnacles happy, posts sturdy!"
        ]
    },
    {
        id: "sporegl", name: "Sporegl", role: "Head Lantern-Fungus Farmer",
        tribe: "mirefin", jobLabel: "Cultivating giant glow-mushrooms", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin_shaman.png"),
        actionSprite: Config.assetUrl("mrgl_action_chant.png"),
        home: { x: 400, y: 816 }, bed: { x: 370, y: 768 },
        hall: { x: 672, y: 454, dir: 2 },
        workSpots: [
            { x: 172, y: 726, dir: 3 }, { x: 304, y: 726, dir: 3 },
            { x: 416, y: 726, dir: 3 }, { x: 288, y: 816, dir: 1 }
        ],
        thoughts: [
            "Tap a lantern-shroom cap twice and it pulses bright enough to read tide-scrolls at midnight!",
            "Three whole terraced mushroom islands glowing cyan and lime—pride of the south-west marsh!"
        ]
    },
    {
        id: "glowgill", name: "Glowgill", role: "Spore-Oil Lantern Distiller",
        tribe: "mirefin", jobLabel: "Bottling bioluminescent spore-oil", workEmote: "drop",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin_shaman.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 400, y: 816 }, bed: { x: 420, y: 768 },
        hall: { x: 768, y: 458, dir: 3 },
        workSpots: [
            { x: 400, y: 786, dir: 3 }, { x: 454, y: 816, dir: 2 },
            { x: 158, y: 368, dir: 3 }, { x: 616, y: 692, dir: 3 }
        ],
        thoughts: [
            "Pressing luminous cyan mushroom dew into shell-vials for Luma-Mrgl's dusk lantern round!",
            "Careful—spill one drop on your flippers and you leave glowing footprints till Tuesday!"
        ]
    },

    // === SOUTH-CENTER SANCTUARY: DEEPFIN ORACLES (Oracle Conch & Tide-Scroll Archive) ===
    {
        id: "gulgurgl", name: "Old Gulgurgl", role: "Elder Deepfin Oracle",
        tribe: "deepfin", jobLabel: "Communing with the Spiral Conch", workEmote: "music",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_deepfin.png"),
        actionSprite: Config.assetUrl("mrgl_action_chant.png"),
        home: { x: 616, y: 692 }, bed: { x: 586, y: 640 },
        hall: { x: 1384, y: 384, dir: 2 },
        workSpots: [
            { x: 732, y: 656, dir: 2 }, { x: 768, y: 686, dir: 3 },
            { x: 616, y: 658, dir: 3 }, { x: 768, y: 552, dir: 0 }
        ],
        thoughts: [
            "The conch says the tide comes in tonight. The conch says that every night.",
            "Listen closely to the spiral shell... *whoosh*... yes, unmistakably ocean-flavored.",
            "Azure glyph-bubbles rising straight tonight—auspicious skies over Mrglmire Cove!"
        ]
    },
    {
        id: "lumamrgl", name: "Luma-Mrgl", role: "Tide-Reader & Lamplighter",
        tribe: "deepfin", jobLabel: "Reading coastal tides & shell-lamps", workEmote: "drop",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_deepfin.png"),
        actionSprite: Config.assetUrl("mrgl_action_chant.png"),
        home: { x: 616, y: 692 }, bed: { x: 636, y: 640 },
        hall: { x: 1418, y: 416, dir: 3 },
        workSpots: [
            { x: 804, y: 656, dir: 1 }, { x: 764, y: 178, dir: 0 },
            { x: 1126, y: 628, dir: 2 }, { x: 922, y: 534, dir: 2 }
        ],
        thoughts: [
            "At dusk I anoint all ten boardwalk shell-posts with Glowgill's cyan pearl-oil!",
            "Measuring how high the northern surf creeps up our golden coastline each six-hour cycle."
        ]
    },
    {
        id: "abyssla", name: "Abyssla", role: "Star-Shell Storyteller",
        tribe: "deepfin", jobLabel: "Reciting deep-trench legends", workEmote: "note",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_deepfin.png"),
        actionSprite: Config.assetUrl("mrgl_action_chant.png"),
        home: { x: 616, y: 806 }, bed: { x: 586, y: 758 },
        hall: { x: 1452, y: 384, dir: 1 },
        workSpots: [
            { x: 768, y: 620, dir: 0 }, { x: 616, y: 774, dir: 3 },
            { x: 888, y: 656, dir: 0 }, { x: 1418, y: 352, dir: 0 }
        ],
        thoughts: [
            "Tonight at the Beach Bonfire Amphitheater: 'The Ballad of the Seven-Clawed Crab!'",
            "When we dive across the estuary after dark, the water blazes cyan around our quills!"
        ]
    },
    {
        id: "murkscroll", name: "Murkscroll", role: "Tide-Scroll Archivist",
        tribe: "deepfin", jobLabel: "Inscribing kelp-vellum tide charts", workEmote: "note",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_deepfin.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 616, y: 806 }, bed: { x: 636, y: 758 },
        hall: { x: 1396, y: 414, dir: 3 },
        workSpots: [
            { x: 642, y: 774, dir: 3 }, { x: 686, y: 806, dir: 3 },
            { x: 744, y: 684, dir: 3 }, { x: 1284, y: 516, dir: 3 }
        ],
        thoughts: [
            "Cataloguing every shiny drift-bottle chart stored in our new Tide-Scroll Archive!",
            "Kelp-parchment never gets soggy—huge advantage over dry-lander paper!"
        ]
    },

    // === EASTERN MAINLAND BEACH COASTLINE: TIDEFIN TRIBE (Net-Loft, Smokehouse, 4-Stall Bazaar) ===
    {
        id: "blurrk", name: "Blurrk", role: "Master Net Weaver",
        tribe: "tidefin", jobLabel: "Weaving nets at the Coastal Net-Loft", workEmote: "wave",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 988, y: 416 }, bed: { x: 958, y: 350 },
        hall: { x: 1396, y: 352, dir: 0 },
        workSpots: [
            { x: 1222, y: 382, dir: 3 }, { x: 1204, y: 366, dir: 3 },
            { x: 988, y: 368, dir: 0 }, { x: 1036, y: 572, dir: 0 }
        ],
        thoughts: [
            "This net has more holes than net. That means it's aerodynamic!",
            "Shaded palm-thatch roof on our new Net-Loft Pavilion keeps the noon sun off my scales!"
        ]
    },
    {
        id: "skrrk", name: "Skrrk", role: "Smokehouse & Curing Master",
        tribe: "tidefin", jobLabel: "Smoking reef-fish at the Beach Kiln", workEmote: "toast",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 988, y: 416 }, bed: { x: 1008, y: 350 },
        hall: { x: 1438, y: 352, dir: 0 },
        workSpots: [
            { x: 1448, y: 296, dir: 3 }, { x: 1318, y: 290, dir: 3 },
            { x: 1384, y: 290, dir: 3 }, { x: 1318, y: 334, dir: 3 }
        ],
        thoughts: [
            "Three full drying racks plus the driftwood Smokehouse Kiln—smells delicious up coast!",
            "Shoo, cheeky beach-gulls! Every smoked mackerel is counted twice!"
        ]
    },
    {
        id: "mmrrsh", name: "Mmrrsh", role: "Grand Bazaar Clam-Merchant",
        tribe: "tidefin", jobLabel: "Bartering pearls on Bazaar Promenade", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin_trader.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 1110, y: 416 }, bed: { x: 1080, y: 350 },
        hall: { x: 808, y: 438, dir: 1 },
        workSpots: [
            { x: 1284, y: 516, dir: 3 }, { x: 1348, y: 516, dir: 3 },
            { x: 1244, y: 442, dir: 2 }, { x: 1176, y: 442, dir: 1 }
        ],
        thoughts: [
            "Three clams for one shiny. No refunds, no landwalkers.",
            "Four whole sailcloth stalls on our timber Bazaar Promenade—trade capital of the coast!",
            "Behold: genuine brass monocle from the caravel wreck! Makes everything blurry and regal!"
        ]
    },
    {
        id: "prrla", name: "Prrla", role: "Pearl Grader & Shell Jeweler",
        tribe: "tidefin", jobLabel: "Polishing lagoon pearls & sea-glass", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin_trader.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 1110, y: 416 }, bed: { x: 1130, y: 350 },
        hall: { x: 1438, y: 414, dir: 3 },
        workSpots: [
            { x: 1412, y: 516, dir: 3 }, { x: 1476, y: 516, dir: 3 },
            { x: 1198, y: 632, dir: 1 }, { x: 1242, y: 374, dir: 3 }
        ],
        thoughts: [
            "Rinsing pink scallop shells in the lower beach tidepool until they shine like starlight!",
            "Strung a brand-new pearl garland for the purple sea-glass stall at the Bazaar."
        ]
    },

    // === ESTUARY DOCKS, CANOE SLIPWAY, SEA-STACK & SHIPWRECK: REEFCLAW TRIBE ===
    {
        id: "kraggmrgl", name: "Kraggmrgl", role: "Chief Harpoon Hunter",
        tribe: "reefclaw", jobLabel: "Harpoon-fishing off the Twin Piers", workEmote: "toast",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_reefclaw.png"),
        actionSprite: Config.assetUrl("mrgl_action_spear.png"),
        home: { x: 988, y: 572 }, bed: { x: 958, y: 520 },
        hall: { x: 1380, y: 368, dir: 2 },
        workSpots: [
            { x: 966, y: 796, dir: 0 }, { x: 1098, y: 796, dir: 0 },
            { x: 774, y: 94, dir: 3 }, { x: 956, y: 656, dir: 0 }
        ],
        thoughts: [
            "Wait for the silver reef-snapper to dart between our twin piers... MRRGL-STRIKE!",
            "Out on the North Reef-Harpoon Outpost you can see clear down to the coral floor!"
        ]
    },
    {
        id: "riptide", name: "Riptide", role: "Master Outrigger Canoewright",
        tribe: "reefclaw", jobLabel: "Carving dugout hulls on the Slipway", workEmote: "hammer",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_reefclaw.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 988, y: 572 }, bed: { x: 1008, y: 520 },
        hall: { x: 1456, y: 368, dir: 1 },
        workSpots: [
            { x: 1122, y: 710, dir: 3 }, { x: 1068, y: 796, dir: 0 },
            { x: 1024, y: 796, dir: 0 }, { x: 1152, y: 572, dir: 0 }
        ],
        thoughts: [
            "Hollowing a seasoned driftwood trunk right on our beach Canoe Slipway!",
            "Twin outrigger piers mean zero traffic jams when the evening fishing fleet returns!"
        ]
    },
    {
        id: "clackjaw", name: "Clackjaw", role: "Coral-Spear Armorer",
        tribe: "reefclaw", jobLabel: "Binding barbed coral harpoons", workEmote: "hammer",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_reefclaw.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 1116, y: 572 }, bed: { x: 1086, y: 520 },
        hall: { x: 786, y: 424, dir: 1 },
        workSpots: [
            { x: 1116, y: 540, dir: 0 }, { x: 922, y: 572, dir: 2 },
            { x: 1032, y: 656, dir: 3 }, { x: 846, y: 656, dir: 0 }
        ],
        thoughts: [
            "Sharpening staghorn coral tips for the Reefclaw divers—light, balanced, waterproof!",
            "Our two Reefclaw lodges overlook the clearest turquoise water in the estuary."
        ]
    },
    {
        id: "fizzfin", name: "Fizzfin", role: "Drift-Bottle Scout",
        tribe: "tidefin", jobLabel: "Scouting surf-washed message bottles", workEmote: "wave",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin_trader.png"),
        home: { x: 1116, y: 572 }, bed: { x: 1136, y: 520 },
        hall: { x: 1418, y: 350, dir: 0 },
        workSpots: [
            { x: 1364, y: 218, dir: 3 }, { x: 1184, y: 248, dir: 3 },
            { x: 1126, y: 268, dir: 3 }, { x: 1476, y: 516, dir: 3 }
        ],
        thoughts: [
            "Snagged three corked bottles out of the north surf—packed with free PC game dispatches!",
            "Walking the entire sandy coastline from the Sea-Stack bridge to the eastern dunes!"
        ]
    },
    {
        id: "saltyfin", name: "Salty-Fin", role: "Sea-Stack Horizon Lookout",
        tribe: "reefclaw", jobLabel: "Watching the open sea from the stack", workEmote: "wave",
        isNightWatch: true,
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_reefclaw_scout.png"),
        actionSprite: Config.assetUrl("mrgl_action_spear.png"),
        home: { x: 1392, y: 744 }, bed: { x: 1328, y: 658 },
        hall: { x: 1094, y: 116, dir: 3 },
        workSpots: [
            { x: 1094, y: 116, dir: 3 }, { x: 1094, y: 184, dir: 2 },
            { x: 1048, y: 268, dir: 3 }, { x: 1464, y: 218, dir: 3 }
        ],
        thoughts: [
            "Best post on the coast! Rope bridge leads straight down between the Tidefin huts!",
            "Horizon report: rolling turquoise swells, four offshore reef-rocks, zero tax collectors!"
        ]
    },
    {
        id: "barnacla", name: "Barnacla", role: "Shipwreck Salvage Quartermaster",
        tribe: "reefclaw", jobLabel: "Cataloguing Caravel Shipwreck loot", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_reefclaw_scout.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 1392, y: 744 }, bed: { x: 1382, y: 658 },
        hall: { x: 1382, y: 400, dir: 2 },
        workSpots: [
            { x: 1352, y: 702, dir: 1 }, { x: 1444, y: 702, dir: 2 },
            { x: 1296, y: 700, dir: 1 }, { x: 1392, y: 744, dir: 3 }
        ],
        thoughts: [
            "Even hauled the caravel's iron anchor out onto the sand—instant front-yard sculpture!",
            "Humans build surprisingly roomy wooden bunkhouses once you tip them sideways in a dune!"
        ]
    },
    {
        id: "wreckmrgl", name: "Wreckmrgl", role: "Shipwreck Galley Barkeep & Fire-Stoker",
        tribe: "reefclaw", jobLabel: "Serving kelp-cider at the Galley Bar", workEmote: "toast",
        keepWorkingEvening: true,
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_reefclaw.png"),
        actionSprite: Config.assetUrl("mrgl_action_work.png"),
        home: { x: 1392, y: 744 }, bed: { x: 1438, y: 658 },
        hall: { x: 1456, y: 400, dir: 1 },
        workSpots: [
            { x: 1246, y: 740, dir: 3 }, { x: 1380, y: 384, dir: 2 },
            { x: 1454, y: 384, dir: 1 }, { x: 1218, y: 740, dir: 3 }
        ],
        thoughts: [
            "Step right up to the Shipwreck Galley Bar—cold kelp-cider & hot clam-chowder on tap!",
            "Mounted the caravel's brass helm-wheel right on the bar—spin it for good luck!"
        ]
    }
];

var LIGHT_SOURCES = [
    // Major Hearths, Kilns, Cauldrons & Bioluminescent Anchors
    { id: "mrgl_bonfire",   x: 1418, y: 384, r: 64, type: "fire",    tint: "forge" },
    { id: "mrgl_kiln",      x: 1451, y: 278, r: 34, type: "fire",    tint: "forge" },
    { id: "mrgl_seastack",  x: 1094, y: 98,  r: 38, type: "fire",    tint: "forge" },
    { id: "mrgl_greathut",  x: 768,  y: 364, r: 50, type: "hearth",  tint: "gold"  },
    { id: "mrgl_cauldron",  x: 172,  y: 338, r: 38, type: "crystal", tint: "cyan"  },
    { id: "mrgl_conch",     x: 768,  y: 652, r: 56, type: "crystal", tint: "cyan"  },
    { id: "mrgl_grove_w",   x: 164,  y: 690, r: 42, type: "crystal", tint: "cyan"  },
    { id: "mrgl_grove_c",   x: 304,  y: 686, r: 46, type: "crystal", tint: "cyan"  },
    { id: "mrgl_grove_e",   x: 414,  y: 690, r: 40, type: "crystal", tint: "cyan"  },
    { id: "mrgl_grove_sw",  x: 184,  y: 798, r: 38, type: "crystal", tint: "cyan"  },

    // 10 Boardwalk Shell-Lantern Posts (progressively lit at dusk by Luma-Mrgl!)
    { id: "mrgl_l1",  x: 216,  y: 414, r: 28, type: "lamp", tint: "cyan" },
    { id: "mrgl_l2",  x: 472,  y: 414, r: 28, type: "lamp", tint: "cyan" },
    { id: "mrgl_l3",  x: 204,  y: 230, r: 26, type: "lamp", tint: "cyan" },
    { id: "mrgl_l4",  x: 656,  y: 410, r: 30, type: "lamp", tint: "gold" },
    { id: "mrgl_l5",  x: 880,  y: 410, r: 30, type: "lamp", tint: "gold" },
    { id: "mrgl_l6",  x: 752,  y: 584, r: 30, type: "lamp", tint: "cyan" },
    { id: "mrgl_l7",  x: 1052, y: 414, r: 28, type: "lamp", tint: "gold" },
    { id: "mrgl_l8",  x: 1234, y: 414, r: 28, type: "lamp", tint: "gold" },
    { id: "mrgl_l9",  x: 1086, y: 764, r: 28, type: "lamp", tint: "gold" },
    { id: "mrgl_l10", x: 1381, y: 492, r: 30, type: "lamp", tint: "gold" },

    // 14 Hut Window Glows (auto-dimmed when occupants sleep via HOME_LIGHT_MAP!)
    { id: "win_nursery",   x: 396,  y: 164, r: 26, type: "window", tint: "gold" },
    { id: "win_mire_1",    x: 120,  y: 496, r: 28, type: "window", tint: "gold" },
    { id: "win_mire_2",    x: 256,  y: 496, r: 28, type: "window", tint: "gold" },
    { id: "win_mire_3",    x: 430,  y: 328, r: 28, type: "window", tint: "gold" },
    { id: "win_mire_4",    x: 526,  y: 496, r: 28, type: "window", tint: "gold" },
    { id: "win_shaman",    x: 400,  y: 758, r: 28, type: "window", tint: "cyan" },
    { id: "win_chieftain", x: 768,  y: 334, r: 38, type: "window", tint: "gold" },
    { id: "win_deepfin",   x: 616,  y: 630, r: 30, type: "window", tint: "cyan" },
    { id: "win_archive",   x: 616,  y: 748, r: 30, type: "window", tint: "cyan" },
    { id: "win_tide_1",    x: 988,  y: 340, r: 28, type: "window", tint: "gold" },
    { id: "win_tide_2",    x: 1110, y: 340, r: 28, type: "window", tint: "gold" },
    { id: "win_reef_1",    x: 988,  y: 510, r: 28, type: "window", tint: "forge" },
    { id: "win_reef_2",    x: 1116, y: 510, r: 28, type: "window", tint: "forge" },
    { id: "win_shipwreck", x: 1392, y: 650, r: 40, type: "window", tint: "gold" }
];

var SHADOW_CASTERS = [];

var FIREFLY_SPOTS = [
    { x: 168, y: 690 }, { x: 304, y: 686 }, { x: 414, y: 690 },
    { x: 184, y: 796 }, { x: 172, y: 338 }, { x: 768, y: 652 }
];

var FESTIVAL_STRINGS = [
    { x0: 656,  y0: 410, x1: 880,  y1: 410, sag: 12, count: 6 },
    { x0: 1052, y0: 414, x1: 1234, y1: 414, sag: 10, count: 6 },
    { x0: 1258, y0: 472, x1: 1496, y1: 472, sag: 11, count: 7 }
];

var MIST_CONFIG = { xMin: 16, xSpan: 610, yBase: 540, yStep: 68, color: "rgba(154, 224, 192, 0.09)" };

var LAMPLIGHTER_ID = "lumamrgl";
var LAMPLIGHT_ROUTE = [
    { x: 752,  y: 598, dir: 3 },
    { x: 656,  y: 438, dir: 3 },
    { x: 472,  y: 438, dir: 3 },
    { x: 216,  y: 438, dir: 3 },
    { x: 204,  y: 252, dir: 3 },
    { x: 880,  y: 438, dir: 3 },
    { x: 1052, y: 438, dir: 3 },
    { x: 1234, y: 438, dir: 3 },
    { x: 1381, y: 514, dir: 3 },
    { x: 1074, y: 786, dir: 2 }
];

// Shared outdoor community hubs right across the default camera view & cove districts
// so every finfolk villager visits markets, plazas, kilns, docks, weirs & shrines beyond their own hut!
var COMMUNITY_SPOTS = [
    { x: 804,  y: 436, dir: 3 },  // Great Mrgl Plaza Chowder Kettle
    { x: 724,  y: 434, dir: 3 },  // Great Mrgl Shell-Gong & Bench
    { x: 554,  y: 344, dir: 3 },  // Eel-Weir Fishing Deck
    { x: 768,  y: 612, dir: 0 },  // Oracle Conch Sanctuary Terrace
    { x: 1044, y: 376, dir: 3 },  // Tidefin Pearl-Sorting Table
    { x: 1218, y: 386, dir: 3 },  // Coastal Net-Loft Pavilion
    { x: 1326, y: 292, dir: 3 },  // Upper Beach Fish-Curing Racks
    { x: 1436, y: 294, dir: 3 },  // Beach Smokehouse Kiln
    { x: 1284, y: 516, dir: 3 },  // Clam Bazaar West Stalls
    { x: 1416, y: 516, dir: 3 },  // Clam Bazaar East Stalls
    { x: 1112, y: 710, dir: 3 },  // Outrigger Canoe Slipway
    { x: 1242, y: 738, dir: 3 },  // Shipwreck Driftwood Galley Bar
    { x: 158,  y: 364, dir: 3 },  // Swamp Cauldron Alchemy Deck
    { x: 288,  y: 366, dir: 3 }   // Plankwright Timber Workbench
];

var DELIVERY_ERRANDS = [
    {
        carrierId: "kraggmrgl", recipientId: "skrrk", itemIcon: 2,
        lineCarrier: "🐟 Fresh grouper haul off the Twin Canoe Piers—fire up the Beach Smokehouse Kiln!",
        lineRecipient: "Mrrgl! Prime silver scales—into the driftwood smoke they go!"
    },
    {
        carrierId: "sporegl", recipientId: "wartgl", itemIcon: 3,
        lineCarrier: "🍄 Crate of glowing cyan caps from the SW Fungus Terraces for your alchemy cauldron!",
        lineRecipient: "Bubbling perfection! Best batch of scale-tonic all season!"
    },
    {
        carrierId: "barnacla", recipientId: "mmrrsh", itemIcon: 4,
        lineCarrier: "✨ Three brass compasses and a silver teapot salvaged from the Caravel Shipwreck!",
        lineRecipient: "Prime dry-lander shinies! Putting them front-and-center on the Bazaar Promenade!"
    },
    {
        carrierId: "snagfin", recipientId: "wreckmrgl", itemIcon: 1,
        lineCarrier: "🍲 Basket of smoked marsh-eels from the V-stake weir for the Shipwreck Galley Bar!",
        lineRecipient: "Order up! Hot chowder and cold kelp-cider for the whole evening crew!"
    },
    {
        carrierId: "krrkl", recipientId: "riptide", itemIcon: 3,
        lineCarrier: "🪵 Freshly planed swamp-cypress planks from the Plankwright Yard for the Canoe Slipway!",
        lineRecipient: "Solid timber! These outrigger struts will ride the heaviest surf!"
    },
    {
        carrierId: "prrla", recipientId: "rrlglug", itemIcon: 4,
        lineCarrier: "🦪 Sorted iridescent giant pearls from the Tidefin Bench for the Great Mrgl Treasury!",
        lineRecipient: "MRRGL! Look at that luster—into the Chieftain's chest they go!"
    },
    {
        carrierId: "blurrk", recipientId: "clackjaw", itemIcon: 0,
        lineCarrier: "🕸️ Freshly braided kelp-cord gill-nets from the Net-Loft Pavilion for the Reef Pier!",
        lineRecipient: "Tight knots! Not even a reef-barracuda can slip this mesh!"
    },
    {
        carrierId: "skrrk", recipientId: "brrglfin", itemIcon: 1,
        lineCarrier: "🔥 Tray of hot driftwood-smoked snapper from the Kiln for the Great Mrgl Plaza chowder pot!",
        lineRecipient: "Smells glorious! Sounding the Shell-Gong for lunch!"
    },
    {
        carrierId: "murkscroll", recipientId: "gulgurgl", itemIcon: 5,
        lineCarrier: "📜 Waterproof kelp-parchment tide charts from the Archive for the Oracle Conch Sanctuary!",
        lineRecipient: "The spiral currents align—high tide rises on schedule!"
    },
    {
        carrierId: "wartgl", recipientId: "saltyfin", itemIcon: 3,
        lineCarrier: "🧪 Jar of bog-moss hull pitch from the Swamp Cauldron to caulk the Caravel Shipwreck!",
        lineRecipient: "Aye, that'll keep the evening sea-spray out of our bunks!"
    }
];

var HOME_LIGHT_MAP = {
    grrlgl: "win_nursery", pipscale: "win_nursery",
    slurrp: "win_mire_1", wartgl: "win_mire_1",
    krrkl: "win_mire_2", muckfin: "win_mire_2",
    glubba: "win_mire_3", snagfin: "win_mire_3",
    croakgl: "win_mire_4", boghop: "win_mire_4",
    sporegl: "win_shaman", glowgill: "win_shaman",
    rrlglug: "win_chieftain", brrglfin: "win_chieftain",
    gulgurgl: "win_deepfin", lumamrgl: "win_deepfin",
    abyssla: "win_archive", murkscroll: "win_archive",
    blurrk: "win_tide_1", skrrk: "win_tide_1",
    mmrrsh: "win_tide_2", prrla: "win_tide_2",
    kraggmrgl: "win_reef_1", riptide: "win_reef_1",
    clackjaw: "win_reef_2", fizzfin: "win_reef_2",
    saltyfin: "win_shipwreck", barnacla: "win_shipwreck", wreckmrgl: "win_shipwreck"
};

var LANDMARKS = [
    {
        x: 658, y: 392, w: 36, h: 38, isBell: true,
        title: "Giant Pearl Shell-Gong", role: "Cove Tribal Signal",
        text: "🔔 Brrgl-ONG! The giant scalloped gong reverberates from bog hummocks to beach dunes!"
    },
    {
        x: 696, y: 318, w: 144, h: 88,
        title: "Great Mrgl Hut", role: "Chieftain's Stilt Longhouse",
        text: "👑 Flanking frog-totems and a bleached sea-leviathan skull crown Chieftain Rrlglug's council hall!"
    },
    {
        x: 96, y: 304, w: 106, h: 82,
        title: "Swamp Cauldron Alchemy Deck", role: "Mirefin Bog-Brewery",
        text: "🧪 Emerald glow-spore tonics simmering in a hammered cauldron beside shelves of luminous bog jars."
    },
    {
        x: 244, y: 324, w: 98, h: 64,
        title: "Plankwright Timber Yard", role: "Boardwalk Carpentry Deck",
        text: "🪚 Sawhorses, kelp-rope coils, and bog-cypress planks where Krrkl patches the cove's boardwalks."
    },
    {
        x: 504, y: 286, w: 98, h: 98,
        title: "Marsh Eel-Weir & Fishing Deck", role: "V-Stake Channel Trap",
        text: "🐟 Wooden weir stakes funnel marsh eels straight from the murky channel up to Snagfin's drying rack."
    },
    {
        x: 680, y: 490, w: 66, h: 74,
        title: "Estuary Live Fish-Pen", role: "Tidal Picket Corral",
        text: "🦀 Submerged driftwood stakes & floating red crab-pot buoys keeping prize groupers fresh."
    },
    {
        x: 734, y: 620, w: 68, h: 58,
        title: "Oracle Conch Sanctuary", role: "Deepfin Sacred Rock",
        text: "🐚 A colossal iridescent spiral shell humming with deep ocean currents and rising cyan rune-bubbles."
    },
    {
        x: 102, y: 156, w: 230, h: 68,
        title: "Fenced Mud Spawning Pools", role: "Mirefin Hatchling Nursery",
        text: "🫧 Wattle-fenced warm mud basins where tadpole hatchlings wiggle under Grrlgl's watchful eye."
    },
    {
        x: 132, y: 664, w: 320, h: 56,
        title: "Lantern-Fungus Terraces", role: "Bioluminescent Swamp Farm",
        text: "🍄 Terraced peat islets bursting with giant cyan and chartreuse mushrooms that pulse all night."
    },
    {
        x: 1182, y: 324, w: 82, h: 56,
        title: "Coastal Net-Loft Pavilion", role: "Open-Air Weaving Shelter",
        text: "🧶 Palm-thatched sun deck where Blurrk stretches turquoise kelp fishing nets."
    },
    {
        x: 1288, y: 248, w: 196, h: 82,
        title: "Fish-Curing Yard & Smokehouse Kiln", role: "Upper Beach Smokery",
        text: "🔥 Three driftwood drying racks and a coral-clay smokehouse kiln curing fresh reef-snapper."
    },
    {
        x: 1252, y: 464, w: 252, h: 56,
        title: "Clam & Salvage Bazaar Promenade", role: "4-Stall Coastal Market",
        text: "💎 Four striped sailcloth stalls along a beach boardwalk bartering giant pearls & shipwreck shinies!"
    },
    {
        x: 1380, y: 354, w: 76, h: 60,
        title: "Beach Bonfire Amphitheater", role: "Coastal Gathering Hearth",
        text: "🔥 Sunken sand fire-ring encircled by driftwood benches and a carved coastal totem."
    },
    {
        x: 1090, y: 672, w: 62, h: 36,
        title: "Outrigger Canoe Slipway", role: "Beach Dugout Shipyard",
        text: "🛶 A half-carved driftwood canoe hull resting on timber trestles beside the Twin Lagoon Piers."
    },
    {
        x: 1212, y: 690, w: 68, h: 46,
        title: "Shipwreck Driftwood Galley Bar", role: "Beachside Chowder Counter",
        text: "🍺 Crowned with the caravel's brass helm-wheel—serving kelp-cider right beside the buried anchor!"
    },
    {
        x: 1308, y: 626, w: 176, h: 106,
        title: "Stranded Caravel Shipwreck", role: "Reefclaw Salvage Bunkhouse",
        text: "⚓ A tilted human caravel embedded in the coastal dunes with glowing brass portholes and sail roof."
    },
    {
        x: 1044, y: 68, w: 98, h: 72,
        title: "Offshore Sea-Stack Watchtower", role: "Northern Surf Pillar",
        text: "🌊 Fortified with driftwood stakes out in the crashing surf, reached via the swaying rope bridge."
    }
];

var BELL_CONFIG = {
    x: 678, y: 420,
    title: "Giant Pearl Shell-Gong",
    role: "Cove Tribal Signal",
    lines: [
        "🔔 BRRGL-ONG! A warm pearlescent chime rolls from the swamp hummocks to the eastern sand dunes!",
        "🔔 GOOOONG! Tadpoles pop out of the fenced spawning pools as all four tribes cheer 'MRRGLGLGL!'",
        "🔔 BRRGL-ONG! Chieftain Rrlglug salutes from the Great Mrgl Longhouse plaza!"
    ]
};

var LATRINES = [];
var AMBIENT_BUTTERFLIES = [
    { x: 290, y: 682, rx: 38, ry: 22, speed: 0.85, phase: 0.0 },
    { x: 740, y: 178, rx: 44, ry: 24, speed: 0.75, phase: 2.1 },
    { x: 1330, y: 438, rx: 56, ry: 28, speed: 0.90, phase: 4.2 }
];
var AMBIENT_SONGBIRDS = [
    { x: 760, y: 174, col: 0, row: 0, hopRange: 16, phase: 0.4 },
    { x: 1316, y: 510, col: 0, row: 1, hopRange: 18, phase: 2.6 }
];
var AMBIENT_CAMPFIRES = [
    { x: 1418, y: 387, scale: 1.25 }
];

var VISITOR_ENTRY = { x: 1504, y: 516 };
var VISITOR_SPOTS = [
    { x: 1348, y: 516, dir: 3 },
    { x: 808,  y: 438, dir: 1 },
    { x: 1246, y: 740, dir: 3 }
];

// ---------------------------------------------------------------------------
// 8px High-Resolution Boardwalk + Continuous Mainland Beach + Hut A* Grid
// ---------------------------------------------------------------------------
var GRID = 8;
var GW = 192;
var GH = 108;
var _navGrid = null;
var _waterMask = null;

function _northCoastSurfY(x) {
    return 206.0 + 18.0 * Math.sin((x - 960.0) / 95.0) - 0.055 * Math.max(0.0, x - 960.0);
}

function _estuaryEastBankX(y) {
    return 1018.0 - 36.0 * Math.sin((y - 210.0) / 145.0) + Math.max(0.0, y - 520.0) * 0.22;
}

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

var BOARDWALK_RECTS = [
    [44, 430, 1246, 456],
    [194, 242, 216, 434],
    [84, 242, 646, 262],
    [384, 212, 408, 246],
    [96, 314, 202, 386],
    [138, 260, 160, 318],
    [138, 382, 160, 434],
    [244, 324, 342, 388],
    [282, 260, 304, 328],
    [282, 384, 304, 434],
    [416, 376, 444, 434],
    [504, 302, 600, 362],
    [542, 260, 564, 306],
    [542, 358, 564, 434],
    [58, 452, 80, 568],
    [180, 452, 202, 568],
    [312, 452, 334, 568],
    [58, 546, 602, 566],
    [448, 452, 470, 736],
    [580, 452, 602, 568],
    [248, 564, 270, 736],
    [108, 716, 470, 736],
    [108, 564, 130, 736],
    [388, 734, 414, 824],
    [256, 808, 470, 826],
    [632, 168, 654, 434],
    [632, 168, 892, 188],
    [754, 102, 776, 318],
    [734, 72, 796, 106],
    [870, 168, 892, 434],
    [656, 408, 882, 468],
    [656, 466, 676, 568],
    [756, 464, 780, 616],
    [560, 682, 728, 702],
    [604, 700, 626, 814],
    [560, 798, 734, 816],
    [810, 646, 1084, 666],
    [912, 452, 934, 666],
    [974, 392, 1002, 434],
    [1096, 392, 1124, 434],
    [1212, 380, 1236, 434],
    [912, 562, 1196, 582],
    [1056, 580, 1082, 812],
    [956, 664, 980, 796],
    [942, 784, 1124, 810],
    [1080, 734, 1396, 754],
    [1210, 726, 1284, 754],
    [1220, 506, 1502, 526],
    [1234, 452, 1256, 526],
    [1082, 232, 1106, 278],
    [1038, 258, 1288, 278],
    [1038, 258, 1060, 434],
    [1084, 130, 1104, 236]  // Swaying Sea-Stack Rope Bridge!
];

var SWAMP_ISLETS_BLOCK = [
    [92, 142, 352, 240],
    [140, 668, 452, 718],
    [120, 774, 248, 830],
    [484, 760, 584, 814],
    [680, 490, 746, 564] // Estuary Live Fish-Pen stakes
];

function _buildNavGrid() {
    if (_navGrid) return _navGrid;
    var g = new Uint8Array(GW * GH);
    var wm = new Uint8Array(GW * GH);

    for (var gy = 0; gy < GH; gy++) {
        for (var gx = 0; gx < GW; gx++) {
            var wx = gx * GRID + 4;
            var wy = gy * GRID + 4;
            // Continuous Mainland Eastern Beach Coastline (stretches unbroken to East & South borders!)
            var hdx = Math.max(0.0, 1060.0 - wx);
            var hdy = Math.max(0.0, 260.0 - wy);
            var headOk = (wx >= 1060 || wy >= 260 || (hdx * hdx + hdy * hdy <= 48.0 * 48.0));
            var onBeach = headOk && (wx >= _estuaryEastBankX(wy) + 8) && (wy >= _northCoastSurfY(wx) + 8) && (wx <= 1512) && (wy <= 848);
            var onShrine = (Math.pow((wx - 766.0) / 62.0, 2) + Math.pow((wy - 658.0) / 42.0, 2)) < 1.0;
            var onStack = (Math.pow((wx - 1094.0) / 38.0, 2) + Math.pow((wy - 108.0) / 26.0, 2)) < 1.0;
            if (onBeach || onShrine || onStack) {
                g[gy * GW + gx] = 2;
            } else {
                var inNwForest = (wx < 520 && wy < 142) || (wx < 64);
                if (!inNwForest && wx >= 44 && wx <= 1508 && wy >= 36 && wy <= 846) {
                    wm[gy * GW + gx] = 1;
                }
            }
        }
    }

    for (var si = 0; si < SWAMP_ISLETS_BLOCK.length; si++) {
        var sb = SWAMP_ISLETS_BLOCK[si];
        _markRect(wm, sb[0], sb[1], sb[2], sb[3], 0);
    }

    // Stamp all elevated wooden boardwalks & stilted work-decks (fast cost 1.0)
    for (var i = 0; i < BOARDWALK_RECTS.length; i++) {
        var br = BOARDWALK_RECTS[i];
        _markRect(g, br[0], br[1], br[2], br[3], 1);
        _markRect(wm, br[0] - 2, br[1] - 2, br[2] + 2, br[3] + 2, 0);
    }

    // Seal all 14 hut perimeters cleanly & carve interior floor + exact south doorway
    for (var b = 0; b < BUILDINGS.length; b++) {
        var r = BUILDINGS[b].bounds;
        var dx = BUILDINGS[b].doorX;
        _markRect(wm, r.x1 - 6, r.y1 - 6, r.x2 + 6, r.y2 + 8, 0);
        _markRect(g, r.x1 + 10, r.y1 + 18, r.x2 - 10, r.y2 - 10, 3);
        _markRect(g, r.x1,     r.y1,      r.x2,     r.y1 + 17, 0);
        _markRect(g, r.x1,     r.y1,      r.x1 + 9, r.y2,      0);
        _markRect(g, r.x2 - 9, r.y1,      r.x2,     r.y2,      0);
        _markRect(g, r.x1,     r.y2 - 9,  r.x2,     r.y2,      0);
        _markRect(g, dx - 10,  r.y2 - 12, dx + 10,  r.y2 + 8,  1);
    }

    // Block solid outdoor workshop tables, kilns, stalls, bonfire, conch & tidepools
    var obstacles = [
        [152, 326, 190, 356],   // Swamp Alchemy Cauldron
        [102, 308, 146, 328],   // Potion Shelf
        [250, 330, 300, 356],   // Plankwright Bench
        [510, 290, 566, 318],   // Eel-Weir Rack
        [746, 636, 788, 670],   // Colossal Oracle Conch
        [1084, 90, 1104, 106],  // Sea-Stack Brazier
        [1186, 332, 1258, 374], // Net-Loft Pavilion table frame
        [1290, 258, 1414, 286], // Upper Fish Drying Racks
        [1290, 300, 1348, 328], // Lower Fish Drying Rack
        [1430, 254, 1472, 290], // Smokehouse Kiln
        [1400, 370, 1436, 398], // Beach Bonfire flames
        [1256, 470, 1502, 504], // 4 Clam & Salvage Bazaar Stalls
        [1092, 678, 1148, 704], // Canoe Carving Slipway Hull
        [1214, 696, 1276, 730], // Shipwreck Galley Bar counter
        [1132, 614, 1196, 644], // Lower Beach Tidepool
        [1220, 230, 1268, 252]  // Upper Beach Tidepool
    ];
    for (var k = 0; k < obstacles.length; k++) {
        var ob = obstacles[k];
        _markRect(g, ob[0], ob[1], ob[2], ob[3], 0);
    }
    _markRect(wm, 1136, 616, 1192, 640, 1);

    _navGrid = g;
    _waterMask = wm;
    return g;
}

function isWalkable(x, y) {
    var g = _buildNavGrid();
    var gx = Math.floor(x / GRID), gy = Math.floor(y / GRID);
    if (gx < 0 || gx >= GW || gy < 0 || gy >= GH) return false;
    return g[gy * GW + gx] > 0;
}

function isWaterPoint(x, y) {
    _buildNavGrid();
    var gx = Math.floor(x / GRID), gy = Math.floor(y / GRID);
    if (gx < 0 || gx >= GW || gy < 0 || gy >= GH) return false;
    return _waterMask[gy * GW + gx] === 1 && _navGrid[gy * GW + gx] === 0;
}

function isWalkableManual(x, y) {
    var g = _buildNavGrid();
    var gx = Math.floor(x / GRID), gy = Math.floor(y / GRID);
    if (gx < 0 || gx >= GW || gy < 0 || gy >= GH) return false;
    return g[gy * GW + gx] > 0 || _waterMask[gy * GW + gx] === 1;
}

function _snapWalkable(g, gx, gy) {
    gx = Math.max(0, Math.min(GW - 1, gx));
    gy = Math.max(0, Math.min(GH - 1, gy));
    if (g[gy * GW + gx] > 0) return { x: gx, y: gy };
    for (var r = 1; r <= 9; r++) {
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

function pushOutsideSolidProps(x, y) {
    if (isWalkable(x, y) || isWaterPoint(x, y)) return { x: x, y: y };
    var g = _buildNavGrid();
    var s = _snapWalkable(g, Math.floor(x / GRID), Math.floor(y / GRID));
    return { x: s.x * GRID + 4, y: s.y * GRID + 4 };
}

function findPath(x0, y0, x1, y1) {
    var g = _buildNavGrid();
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
    while (heap.length > 0 && iters < 32000) {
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
            if (dx !== 0 && dy !== 0 && (g[cy * GW + nx] === 0 || g[ny * GW + cx] === 0)) continue;
            var ct = g[nIdx];
            var terrain = (ct === 1) ? 1.0 : ((ct === 2) ? 1.25 : 1.5);
            var ng = gScore[cur] + dirs[d][2] * terrain;
            if (ng < gScore[nIdx]) {
                cameFrom[nIdx] = cur;
                gScore[nIdx] = ng;
                fScore[nIdx] = ng + Math.hypot(t.x - nx, t.y - ny);
                heapPush(nIdx);
            }
        }
    }
    if (!found) return [{ x: x1, y: y1 }];

    var raw = [];
    var p = goalIdx;
    while (p !== -1 && p !== startIdx) {
        var px = (p % GW) * GRID + GRID * 0.5;
        var py = ((p - (p % GW)) / GW) * GRID + GRID * 0.5;
        raw.push({ x: px, y: py });
        p = cameFrom[p];
    }
    raw.reverse();
    if (raw.length === 0) return [{ x: x1, y: y1 }];
    var pts = [raw[0]];
    for (var j = 1; j < raw.length - 1; j++) {
        var pa = pts[pts.length - 1], pb = raw[j], pc = raw[j + 1];
        if ((pb.x - pa.x) * (pc.y - pb.y) !== (pb.y - pa.y) * (pc.x - pb.x)) pts.push(pb);
    }
    if (isWalkable(x1, y1)) pts.push({ x: x1, y: y1 });
    return pts;
}

// Clean Open-Water Swim Channels across Estuary & Marsh Basins (zero hut/hummock clipping!)
var SWIM_CHANNELS = [
    { ax: 356, ay: 260, bx: 356, by: 432 }, // Spawning Walk <-> Main Spine (clear of Plankwright & hut_mire_3!)
    { ax: 204, ay: 564, bx: 204, by: 718 }, // Mirefin South Porch <-> Fungus Grove Walk
    { ax: 518, ay: 564, bx: 564, by: 684 }, // Mirefin East Porch <-> Deepfin Mystic Deck
    { ax: 706, ay: 186, bx: 706, by: 320 }, // Mangrove North Walk <-> Great Mrgl Plaza
    { ax: 834, ay: 466, bx: 834, by: 648 }, // Great Mrgl Plaza <-> East Estuary Bridge
    { ax: 916, ay: 454, bx: 916, by: 564 }, // Estuary Spine <-> Reefclaw Deck
    { ax: 952, ay: 580, bx: 952, by: 648 }, // Reefclaw Deck <-> East Estuary Bridge
    { ax: 868, ay: 664, bx: 944, by: 788 }  // East Estuary Bridge <-> Twin Canoe Dock Head!
];

function _pathLength(sx, sy, pts) {
    if (!pts || pts.length === 0) return 1e9;
    var sum = 0, cx = sx, cy = sy;
    for (var i = 0; i < pts.length; i++) {
        sum += Math.hypot(pts[i].x - cx, pts[i].y - cy);
        cx = pts[i].x; cy = pts[i].y;
    }
    return sum;
}

function findPathWithSwimShortcut(sx, sy, ex, ey) {
    var dryPts = findPath(sx, sy, ex, ey);
    var dryLen = _pathLength(sx, sy, dryPts);
    if (dryLen < 185) return dryPts;

    var bestTotal = dryLen * 0.76;
    var bestCombo = null;

    for (var i = 0; i < SWIM_CHANNELS.length; i++) {
        var ch = SWIM_CHANNELS[i];
        var swimDist = Math.hypot(ch.bx - ch.ax, ch.by - ch.ay);
        for (var dir = 0; dir < 2; dir++) {
            var jx0 = (dir === 0) ? ch.ax : ch.bx;
            var jy0 = (dir === 0) ? ch.ay : ch.by;
            var jx1 = (dir === 0) ? ch.bx : ch.ax;
            var jy1 = (dir === 0) ? ch.by : ch.ay;
            if (Math.hypot(jx0 - sx, jy0 - sy) + swimDist + Math.hypot(ex - jx1, ey - jy1) >= bestTotal) continue;
            var leg1 = findPath(sx, sy, jx0, jy0);
            var leg2 = findPath(jx1, jy1, ex, ey);
            var tot = _pathLength(sx, sy, leg1) + swimDist + _pathLength(jx1, jy1, leg2);
            if (tot < bestTotal) {
                bestTotal = tot;
                bestCombo = { leg1: leg1, j1: { x: jx1, y: jy1, swim: true }, leg2: leg2 };
            }
        }
    }

    if (!bestCombo) return dryPts;
    var out = [];
    for (var a = 0; a < bestCombo.leg1.length; a++) out.push(bestCombo.leg1[a]);
    out.push(bestCombo.j1);
    for (var b = 0; b < bestCombo.leg2.length; b++) out.push(bestCombo.leg2[b]);
    return out;
}

var PAIRED_DIALOGUES = [
    {
        a: "rrlglug", b: "mmrrsh",
        lines: [
            { speakerId: "rrlglug", text: "Mmrrsh! How goes our four-stall Bazaar Promenade on the coast?" },
            { speakerId: "mmrrsh",  text: "Magnificent, Chieftain! Traded two ordinary scallop shells for a real landwalker fork!" },
            { speakerId: "rrlglug", text: "Mrrgl! A four-pronged quill-comb! Truly our civilization has peaked!" }
        ]
    },
    {
        a: "grrlgl", b: "wartgl",
        lines: [
            { speakerId: "grrlgl", text: "Wartgl, the tadpole parade marched past your Alchemy Cauldron and inhaled green steam!" },
            { speakerId: "wartgl", text: "Harmless mint-kelp vapor! Though don't be alarmed if their burps glow in the dark tonight." }
        ]
    },
    {
        a: "gulgurgl", b: "abyssla",
        lines: [
            { speakerId: "gulgurgl", text: "I consulted the Great Spiral Conch for three hours. It whispered... 'shhhhhhh'." },
            { speakerId: "abyssla",  text: "Profound wisdom, Elder! Clearly the ocean wants silence for my Bonfire Amphitheater tale!" }
        ]
    },
    {
        a: "blurrk", b: "skrrk",
        lines: [
            { speakerId: "skrrk",  text: "Blurrk! Smoke from my beach kiln drifted over your Net-Loft Pavilion—sorry about that!" },
            { speakerId: "blurrk", text: "Are you kidding? Smoked-mackerel-scented nets lure twice as many fish into the holes!" }
        ]
    },
    {
        a: "riptide", b: "wreckmrgl",
        lines: [
            { speakerId: "riptide",   text: "Finished hollowing the new outrigger hull on the beach slipway—thirsty work!" },
            { speakerId: "wreckmrgl", text: "Slide over to the Shipwreck Galley Bar! Chilled kelp-cider on the house!" }
        ]
    },
    {
        a: "krrkl", b: "snagfin",
        lines: [
            { speakerId: "snagfin", text: "Krrkl, the Eel-Weir deck held solid against a whole school of thrashing bog-eels!" },
            { speakerId: "krrkl",   text: "Hand-sawn bog-cypress planks! Crooked to look at, tough as turtle shells!" }
        ]
    }
];

function _findVillager(vOrId) {
    if (!vOrId) return null;
    if (typeof vOrId === "object" && vOrId.id) return vOrId;
    for (var i = 0; i < VILLAGERS.length; i++) {
        if (VILLAGERS[i].id === vOrId) return VILLAGERS[i];
    }
    return null;
}

function getDialogue(vAOrId, vBOrId, ctx) {
    var va = _findVillager(vAOrId);
    var vb = _findVillager(vBOrId);
    var idA = va ? va.id : String(vAOrId);
    var idB = vb ? vb.id : String(vBOrId);

    for (var i = 0; i < PAIRED_DIALOGUES.length; i++) {
        var pd = PAIRED_DIALOGUES[i];
        if ((pd.a === idA && pd.b === idB) || (pd.a === idB && pd.b === idA)) {
            if (Math.random() < 0.65) return pd.lines;
        }
    }

    if (ctx === "rain") {
        return [
            { speakerId: idA, text: "Mrrgl! Fresh sky-water! Best weather all week—scales stay shiny without even diving!" },
            { speakerId: idB, text: "Agreed! Never understood why dry-landers hide indoors when the sky turns cosy and wet!" }
        ];
    }
    if (ctx === "night") {
        return [
            { speakerId: idA, text: "Look at the estuary under the planks—every ripple glows cyan tonight!" },
            { speakerId: idB, text: "Between the Lantern-Fungus Terraces and the Shipwreck Galley lights, the whole coast sparkles." }
        ];
    }

    var pool = [
        [
            { speakerId: idA, text: "Taking the boardwalk all the way around, or diving straight across the estuary?" },
            { speakerId: idB, text: "Splashing across! Planks are only for keeping smoked fish-baskets dry." }
        ],
        [
            { speakerId: idA, text: "Smell that driftwood smoke rolling down from Skrrk's beach Smokehouse Kiln?" },
            { speakerId: idB, text: "Made my stomach rumble all the way over on the Plankwright Deck!" }
        ],
        [
            { speakerId: idA, text: "Grrlgl's tadpole parade marched right past the Fish-Pen in an almost-straight line!" },
            { speakerId: idB, text: "Mrrgl! Fastest growing hatchlings on this side of the mangrove channel!" }
        ],
        [
            { speakerId: idA, text: "Save me a bench at the Shipwreck Galley Bar before tonight's Bonfire stories start!" },
            { speakerId: idB, text: "Deal—Wreckmrgl just tapped a fresh barrel of fizzy kelp-cider!" }
        ]
    ];
    return pool[Math.floor(Math.random() * pool.length)];
}

function buildConversation(vAOrId, vBOrId, ctx) {
    return getDialogue(vAOrId, vBOrId, ctx);
}
