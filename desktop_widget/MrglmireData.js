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
        actionSprite: Config.assetUrl("mrgl_action_chieftain_spear.png"),
        home: { x: 768, y: 432 }, bed: { x: 712, y: 346 },
        hall: { x: 768, y: 434, dir: 0 },
        workSpots: [
            { x: 768, y: 434, dir: 0 }, { x: 512, y: 442, dir: 1 },
            { x: 1048, y: 442, dir: 2 }, { x: 1318, y: 516, dir: 3 }
        ],
        thoughts: [
            "Who left a fish on the boardwalk? Oh, that was me. Carry on.",
            "Cove rule number one: biggest shiny shell runs the meeting.",
            "Bog on the west, surf on the east. Everything we need."
        ]
    },
    {
        id: "brrglfin", name: "Brrgl-Fin", role: "Shell-Gong Herald",
        tribe: "tidefin", jobLabel: "Guarding the Shell-Gong & North Pier", workEmote: "music",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_tidefin_work.png"),
        home: { x: 768, y: 432 }, bed: { x: 808, y: 346 },
        hall: { x: 726, y: 436, dir: 2 },
        workSpots: [
            { x: 690, y: 432, dir: 3 }, { x: 754, y: 98, dir: 3 },
            { x: 642, y: 178, dir: 2 }, { x: 838, y: 436, dir: 1 }
        ],
        thoughts: [
            "Only supposed to strike the Shell-Gong for emergencies, or chowder.",
            "Checked the north platform. Good school of groupers by the shoals."
        ]
    },

    // === WEST SWAMP ARCHIPELAGO: MIREFIN TRIBE (Nursery, Cauldron Deck, Plankwright, Eel-Weir, Fungus Farm) ===
    {
        id: "grrlgl", name: "Auntie Croak", role: "Bog-Toad Nursery Matriarch",
        species: "bog_toad", tribe: "mirefin", jobLabel: "Leading the Tadpole Parade", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_grrlgl.png"),
        actionSprite: Config.assetUrl("mrgl_action_grrlgl.png"),
        home: { x: 396, y: 226 }, bed: { x: 370, y: 174 },
        hall: { x: 710, y: 446, dir: 2 },
        workSpots: [
            { x: 152, y: 252, dir: 3 }, { x: 272, y: 252, dir: 3 },
            { x: 204, y: 342, dir: 2 }, { x: 396, y: 248, dir: 3 }
        ],
        thoughts: [
            "Counted seventeen tadpoles. Wait, one of them is a frog again.",
            "Keep in line behind me, hatchlings. Leave the cauldron herbs alone.",
            "The reed fence keeps the bog-turtles out of the warm basins."
        ]
    },
    {
        id: "pipscale", name: "Pipscale", role: "Nursery Egg-Warmth Keeper",
        tribe: "mirefin", jobLabel: "Checking mud-basin temperature", workEmote: "drop",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_mirefin_work.png"),
        home: { x: 396, y: 226 }, bed: { x: 418, y: 174 },
        hall: { x: 684, y: 446, dir: 2 },
        workSpots: [
            { x: 214, y: 252, dir: 3 }, { x: 108, y: 252, dir: 3 },
            { x: 396, y: 192, dir: 0 }, { x: 332, y: 252, dir: 3 }
        ],
        thoughts: [
            "Packing warm peat moss around the basin rims before dusk.",
            "Three hatchlings grew their back-quills overnight."
        ]
    },
    {
        id: "slurrp", name: "Slurrp", role: "Bog Reed & Lotus Forager",
        tribe: "mirefin", jobLabel: "Harvesting marsh reeds & duckweed", workEmote: "wave",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_mirefin_work.png"),
        home: { x: 120, y: 556 }, bed: { x: 90, y: 506 },
        hall: { x: 678, y: 426, dir: 2 },
        workSpots: [
            { x: 68, y: 512, dir: 1 }, { x: 118, y: 636, dir: 1 },
            { x: 136, y: 372, dir: 3 }, { x: 472, y: 252, dir: 0 }
        ],
        thoughts: [
            "Tidefin cousins can keep the dry sand. Give me cool bog-moss.",
            "Taking fresh marsh-lotus roots over to Wartgl's cauldron."
        ]
    },
    {
        id: "wartgl", name: "Wartgl", role: "Swamp Cauldron Alchemist",
        tribe: "mirefin", jobLabel: "Brewing bog-tonics at Alchemy Deck", workEmote: "toast",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin_shaman.png"),
        actionSprite: Config.assetUrl("mrgl_action_mirefin_shaman_chant.png"),
        home: { x: 120, y: 556 }, bed: { x: 140, y: 506 },
        hall: { x: 742, y: 454, dir: 3 },
        workSpots: [
            { x: 146, y: 362, dir: 3 }, { x: 126, y: 336, dir: 3 },
            { x: 188, y: 368, dir: 1 }, { x: 152, y: 726, dir: 3 }
        ],
        thoughts: [
            "Two pinches of glow-spore, one frog-lily, stir clockwise. Scale-balm.",
            "No idea why amphibians need waterproof balm. Tastes like mint, though."
        ]
    },
    {
        id: "krrkl", name: "Krrkl", role: "Master Plankwright",
        tribe: "mirefin", jobLabel: "Sawing replacement boardwalk planks", workEmote: "hammer",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_krrkl.png"),
        actionSprite: Config.assetUrl("mrgl_action_krrkl_work.png"),
        home: { x: 256, y: 556 }, bed: { x: 226, y: 506 },
        hall: { x: 792, y: 452, dir: 1 },
        workSpots: [
            { x: 276, y: 366, dir: 3 }, { x: 326, y: 344, dir: 1 },
            { x: 190, y: 504, dir: 1 }, { x: 358, y: 442, dir: 0 }
        ],
        thoughts: [
            "Cut twenty cypress planks today. Left a slight curve for character.",
            "If a plank squeaks, lash it with kelp. If it sinks, call it a step."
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
            "Pulled a mossy iron kettle out of the peat. Mmrrsh calls it vintage.",
            "Faster to swim the channel than take three boardwalk corners."
        ]
    },
    {
        id: "glubba", name: "Glubba", role: "Swamp-Broth Cook",
        tribe: "mirefin", jobLabel: "Simmering mushroom & eel chowder", workEmote: "toast",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin_shaman.png"),
        actionSprite: Config.assetUrl("mrgl_action_mirefin_shaman_work.png"),
        home: { x: 430, y: 392 }, bed: { x: 400, y: 338 },
        hall: { x: 752, y: 386, dir: 0 },
        workSpots: [
            { x: 430, y: 356, dir: 3 }, { x: 744, y: 378, dir: 3 },
            { x: 312, y: 726, dir: 3 }, { x: 174, y: 368, dir: 3 }
        ],
        thoughts: [
            "Glow-shroom and eel chowder today. Harmless glowing hiccups included.",
            "Bringing a hot tureen over to the longhouse table."
        ]
    },
    {
        id: "snagfin", name: "Snagfin", role: "Eel-Weir Trapper",
        tribe: "mirefin", jobLabel: "Checking V-stake marsh eel traps", workEmote: "toast",
        earlyRiserHour: 4,
        nightThoughts: [
            "Best eels bite before sunrise.",
            "Torchlight fishing beats daytime heat."
        ],
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_mirefin_spear.png"),
        home: { x: 430, y: 392 }, bed: { x: 450, y: 338 },
        hall: { x: 856, y: 446, dir: 1 },
        workSpots: [
            { x: 540, y: 342, dir: 3 }, { x: 584, y: 346, dir: 0 },
            { x: 552, y: 252, dir: 3 }, { x: 552, y: 412, dir: 3 }
        ],
        thoughts: [
            "The V-stakes funnel every marsh-eel right up to the net.",
            "Hung five bog-trout on the rack before the gulls woke up."
        ]
    },
    {
        id: "croakgl", name: "Croakgl", role: "Estuary Fish-Pen Warden",
        tribe: "mirefin", jobLabel: "Feeding prize groupers in the Fish-Pen", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_mirefin_work.png"),
        home: { x: 526, y: 556 }, bed: { x: 496, y: 506 },
        hall: { x: 702, y: 424, dir: 2 },
        workSpots: [
            { x: 666, y: 524, dir: 2 }, { x: 666, y: 492, dir: 2 },
            { x: 590, y: 516, dir: 2 }, { x: 766, y: 526, dir: 1 }
        ],
        thoughts: [
            "The picket corral keeps the catch fresh right in the channel.",
            "Should stop naming the groupers. Nobody wants to eat Sir Bubbles."
        ]
    },
    {
        id: "boghop", name: "Boghop", role: "Kelp-Rope Bridge Lasher",
        tribe: "mirefin", jobLabel: "Tightening boardwalk kelp bindings", workEmote: "hammer",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_mirefin_work.png"),
        home: { x: 526, y: 556 }, bed: { x: 546, y: 506 },
        hall: { x: 832, y: 424, dir: 1 },
        workSpots: [
            { x: 642, y: 312, dir: 2 }, { x: 880, y: 304, dir: 1 },
            { x: 458, y: 492, dir: 2 }, { x: 294, y: 368, dir: 3 }
        ],
        thoughts: [
            "Braided mangrove vines hold wet planks better than iron nails.",
            "Checked the pilings under the plaza. Solid and well-barnacled."
        ]
    },
    {
        id: "sporegl", name: "Pipcap", role: "Mycelin Lantern-Fungus Envoy",
        species: "mycelin", tribe: "envoy", noSwimShortcut: true, jobLabel: "Cultivating giant glow-mushrooms", workEmote: "heart",
        sleepStartHour: 2, sleepEndHour: 8, keepWorkingEvening: true,
        nightThoughts: [
            "Lantern-fungi bloom brightest after midnight.",
            "Harvesting glow-spores before the dawn mist rolls in."
        ],
        frameW: 16, frameH: 20,
        sprite: Config.assetUrl("mrgl_sporegl.png"),
        actionSprite: Config.assetUrl("mrgl_action_sporegl.png"),
        home: { x: 400, y: 816 }, bed: { x: 370, y: 768 },
        hall: { x: 672, y: 454, dir: 2 },
        workSpots: [
            { x: 172, y: 726, dir: 3 }, { x: 304, y: 726, dir: 3 },
            { x: 416, y: 726, dir: 3 }, { x: 288, y: 816, dir: 1 }
        ],
        thoughts: [
            "Tap a cap twice and it glows bright enough to read by.",
            "The south-west terraces are holding a steady cyan bloom tonight."
        ]
    },
    {
        id: "glowgill", name: "Glowgill", role: "Spore-Oil Lantern Distiller",
        tribe: "mirefin", jobLabel: "Bottling bioluminescent spore-oil", workEmote: "drop",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mirefin_shaman.png"),
        actionSprite: Config.assetUrl("mrgl_action_mirefin_shaman_work.png"),
        home: { x: 400, y: 816 }, bed: { x: 420, y: 768 },
        hall: { x: 768, y: 458, dir: 3 },
        workSpots: [
            { x: 400, y: 786, dir: 3 }, { x: 454, y: 816, dir: 2 },
            { x: 158, y: 368, dir: 3 }, { x: 616, y: 692, dir: 3 }
        ],
        thoughts: [
            "Pressing mushroom dew into shell-vials for Luma-Mrgl's dusk round.",
            "Spill a drop on your flippers and you leave glowing tracks till Tuesday."
        ]
    },

    // === SOUTH-CENTER SANCTUARY: DEEPFIN ORACLES (Oracle Conch & Tide-Scroll Archive) ===
    {
        id: "gulgurgl", name: "Elder Mossback", role: "Tortle Tide-Oracle",
        species: "tortle", tribe: "deepfin", jobLabel: "Communing with the Spiral Conch", workEmote: "music",
        isInsomniac: true,
        stargazeSpot: { x: 766, y: 616, dir: 0 },
        nightThoughts: [
            "The conch whispers clearest in the dead of night...",
            "Listening to the deep tide under the stars."
        ],
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_gulgurgl.png"),
        actionSprite: Config.assetUrl("mrgl_action_gulgurgl.png"),
        home: { x: 616, y: 692 }, bed: { x: 586, y: 640 },
        hall: { x: 1384, y: 384, dir: 2 },
        workSpots: [
            { x: 732, y: 656, dir: 2 }, { x: 768, y: 686, dir: 3 },
            { x: 616, y: 658, dir: 3 }, { x: 768, y: 552, dir: 0 }
        ],
        thoughts: [
            "The conch says the tide comes in tonight. It says that every night.",
            "Put your ear to the spiral. Definitely smells like salt.",
            "Steady bubbles rising off the conch tonight. Calm waters ahead."
        ]
    },
    {
        id: "lumamrgl", name: "Luma-Mrgl", role: "Tide-Reader & Lamplighter",
        tribe: "deepfin", jobLabel: "Reading coastal tides & shell-lamps", workEmote: "drop",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_lumamrgl.png"),
        actionSprite: Config.assetUrl("mrgl_action_lumamrgl_chant.png"),
        home: { x: 616, y: 692 }, bed: { x: 636, y: 640 },
        hall: { x: 1418, y: 416, dir: 3 },
        workSpots: [
            { x: 804, y: 656, dir: 1 }, { x: 764, y: 178, dir: 0 },
            { x: 1126, y: 628, dir: 2 }, { x: 922, y: 534, dir: 2 }
        ],
        thoughts: [
            "Anointing all ten boardwalk shell-posts with pearl-oil at dusk.",
            "Tracking how far the north surf climbs up the sand each cycle."
        ]
    },
    {
        id: "abyssla", name: "Abyssla", role: "Star-Shell Storyteller",
        tribe: "deepfin", jobLabel: "Reciting deep-trench legends", workEmote: "note",
        nightOwlBuddy: true,
        nightSpot: { x: 1380, y: 374 },
        nightThoughts: [
            "The tide glows brightest when the rest of the world sleeps.",
            "Sit by the driftwood fire. I've got a short star-shell tale.",
            "Still awake by the cove? The moon keeps good company."
        ],
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_deepfin.png"),
        actionSprite: Config.assetUrl("mrgl_action_deepfin_chant.png"),
        home: { x: 616, y: 806 }, bed: { x: 586, y: 758 },
        hall: { x: 1452, y: 384, dir: 1 },
        workSpots: [
            { x: 768, y: 620, dir: 0 }, { x: 616, y: 774, dir: 3 },
            { x: 888, y: 656, dir: 0 }, { x: 1418, y: 352, dir: 0 }
        ],
        thoughts: [
            "Tonight at the bonfire: the tale of the seven-clawed crab.",
            "Swim the estuary after dark and the water lights up around your fins."
        ]
    },
    {
        id: "murkscroll", name: "Murkscroll", role: "Tide-Scroll Archivist",
        tribe: "deepfin", jobLabel: "Inscribing kelp-vellum tide charts", workEmote: "note",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_deepfin.png"),
        actionSprite: Config.assetUrl("mrgl_action_deepfin_work.png"),
        home: { x: 616, y: 806 }, bed: { x: 636, y: 758 },
        hall: { x: 1396, y: 414, dir: 3 },
        workSpots: [
            { x: 642, y: 774, dir: 3 }, { x: 686, y: 806, dir: 3 },
            { x: 744, y: 684, dir: 3 }, { x: 1284, y: 516, dir: 3 }
        ],
        thoughts: [
            "Filing the latest drift-bottle charts in the Tide-Scroll Archive.",
            "Kelp-parchment never gets soggy. Beats dry-lander paper."
        ]
    },

    // === EASTERN MAINLAND BEACH COASTLINE: TIDEFIN TRIBE (Net-Loft, Smokehouse, 4-Stall Bazaar) ===
    {
        id: "blurrk", name: "Blurrk", role: "Master Net Weaver",
        tribe: "tidefin", jobLabel: "Weaving nets at the Coastal Net-Loft", workEmote: "wave",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_tidefin_work.png"),
        home: { x: 988, y: 416 }, bed: { x: 966, y: 350 },
        hall: { x: 1396, y: 352, dir: 0 },
        workSpots: [
            { x: 1222, y: 382, dir: 3 }, { x: 1204, y: 382, dir: 3 },
            { x: 988, y: 368, dir: 0 }, { x: 1036, y: 572, dir: 0 }
        ],
        thoughts: [
            "This net has more holes than cord. Keeps it lightweight.",
            "The palm-thatch shade under the pavilion keeps the noon sun off."
        ]
    },
    {
        id: "skrrk", name: "Skrrk", role: "Smokehouse & Curing Master",
        tribe: "tidefin", jobLabel: "Smoking reef-fish at the Beach Kiln", workEmote: "toast",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin.png"),
        actionSprite: Config.assetUrl("mrgl_action_tidefin_work.png"),
        home: { x: 988, y: 416 }, bed: { x: 1008, y: 350 },
        hall: { x: 1438, y: 352, dir: 0 },
        workSpots: [
            { x: 1448, y: 296, dir: 3 }, { x: 1318, y: 290, dir: 3 },
            { x: 1384, y: 290, dir: 3 }, { x: 1318, y: 342, dir: 3 }
        ],
        thoughts: [
            "Driftwood smoke smells good all the way up the beach.",
            "Shoo, gulls. Every smoked mackerel gets counted twice."
        ]
    },
    {
        id: "mmrrsh", name: "Mmrrsh", role: "Grand Bazaar Clam-Merchant",
        tribe: "tidefin", jobLabel: "Bartering pearls on Bazaar Promenade", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_mmrrsh.png"),
        actionSprite: Config.assetUrl("mrgl_action_mmrrsh_work.png"),
        home: { x: 1110, y: 416 }, bed: { x: 1080, y: 350 },
        hall: { x: 808, y: 438, dir: 1 },
        workSpots: [
            { x: 1284, y: 516, dir: 3 }, { x: 1348, y: 516, dir: 3 },
            { x: 1244, y: 442, dir: 2 }, { x: 1176, y: 442, dir: 1 }
        ],
        thoughts: [
            "Three clams for one shiny. No refunds.",
            "Stalls along the timber promenade are busy before high tide.",
            "Brass monocle from the caravel wreck. Blurry, but regal."
        ]
    },
    {
        id: "prrla", name: "Prrla", role: "Pearl Grader & Shell Jeweler",
        tribe: "tidefin", jobLabel: "Polishing lagoon pearls & sea-glass", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_tidefin_trader.png"),
        actionSprite: Config.assetUrl("mrgl_action_tidefin_trader_work.png"),
        home: { x: 1110, y: 416 }, bed: { x: 1130, y: 350 },
        hall: { x: 1438, y: 414, dir: 3 },
        workSpots: [
            { x: 1412, y: 516, dir: 3 }, { x: 1476, y: 516, dir: 3 },
            { x: 1208, y: 632, dir: 1 }, { x: 1242, y: 386, dir: 3 }
        ],
        thoughts: [
            "Rinsing pink scallop shells in the lower tidepool.",
            "Strung a fresh pearl garland for the sea-glass stall."
        ]
    },

    // === ESTUARY DOCKS, CANOE SLIPWAY, SEA-STACK & SHIPWRECK: REEFCLAW TRIBE ===
    {
        id: "kraggmrgl", name: "Kraggmrgl", role: "Chief Harpoon Hunter",
        tribe: "reefclaw", jobLabel: "Harpoon-fishing off the Twin Piers", workEmote: "toast",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_kraggmrgl.png"),
        actionSprite: Config.assetUrl("mrgl_action_kraggmrgl_spear.png"),
        home: { x: 988, y: 572 }, bed: { x: 966, y: 520 },
        hall: { x: 1380, y: 368, dir: 2 },
        workSpots: [
            { x: 966, y: 796, dir: 0 }, { x: 1098, y: 796, dir: 0 },
            { x: 774, y: 94, dir: 3 }, { x: 956, y: 656, dir: 0 }
        ],
        thoughts: [
            "Wait for the reef-snapper to dart between the piers, then strike.",
            "From the north outpost you can see clear down to the coral floor."
        ]
    },
    {
        id: "riptide", name: "Riptide", role: "Master Outrigger Canoewright",
        tribe: "reefclaw", jobLabel: "Carving dugout hulls on the Slipway", workEmote: "hammer",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_reefclaw.png"),
        actionSprite: Config.assetUrl("mrgl_action_reefclaw_work.png"),
        home: { x: 988, y: 572 }, bed: { x: 1008, y: 520 },
        hall: { x: 1456, y: 368, dir: 1 },
        workSpots: [
            { x: 1122, y: 716, dir: 3 }, { x: 1068, y: 796, dir: 0 },
            { x: 1024, y: 796, dir: 0 }, { x: 1152, y: 572, dir: 0 }
        ],
        thoughts: [
            "Hollowing a seasoned driftwood log on the slipway.",
            "Two outrigger piers mean no traffic jam when the fleet comes back."
        ]
    },
    {
        id: "clackjaw", name: "Clackjaw", role: "Coral-Spear Armorer",
        tribe: "reefclaw", jobLabel: "Binding barbed coral harpoons", workEmote: "hammer",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_reefclaw.png"),
        actionSprite: Config.assetUrl("mrgl_action_reefclaw_work.png"),
        home: { x: 1116, y: 572 }, bed: { x: 1094, y: 520 },
        hall: { x: 786, y: 424, dir: 1 },
        workSpots: [
            { x: 1116, y: 540, dir: 0 }, { x: 922, y: 572, dir: 2 },
            { x: 1032, y: 656, dir: 3 }, { x: 846, y: 656, dir: 0 }
        ],
        thoughts: [
            "Sharpening staghorn coral tips. Light, balanced, waterproof.",
            "Clear turquoise water right outside the Reefclaw lodges."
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
            "Pulled three corked bottles from the north surf. Free game dispatches inside.",
            "Walking the beach from the rope bridge to the east dunes."
        ]
    },
    {
        id: "saltyfin", name: "Salty-Fin", role: "Sea-Stack Horizon Lookout",
        tribe: "reefclaw", jobLabel: "Watching the open sea from the stack", workEmote: "wave",
        isNightWatch: true,
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_saltyfin.png"),
        actionSprite: Config.assetUrl("mrgl_action_saltyfin_spear.png"),
        home: { x: 1392, y: 744 }, bed: { x: 1328, y: 658 },
        hall: { x: 1094, y: 116, dir: 3 },
        workSpots: [
            { x: 1094, y: 116, dir: 3 }, { x: 1094, y: 184, dir: 2 },
            { x: 1048, y: 268, dir: 3 }, { x: 1464, y: 218, dir: 3 }
        ],
        thoughts: [
            "Clear view from the stack. Rope bridge drops right between the Tidefin huts.",
            "Horizon report: rolling swells, four reef-rocks, zero tax collectors."
        ]
    },
    {
        id: "barnacla", name: "Brine-Clank", role: "Salvaged Diving Automaton",
        species: "automaton", tribe: "salvage", noSwimShortcut: true, jobLabel: "Cataloguing Caravel Shipwreck loot", workEmote: "heart",
        frameW: 24, frameH: 24,
        sprite: Config.assetUrl("mrgl_barnacla.png"),
        actionSprite: Config.assetUrl("mrgl_action_barnacla.png"),
        home: { x: 1392, y: 744 }, bed: { x: 1382, y: 658 },
        hall: { x: 1382, y: 400, dir: 2 },
        workSpots: [
            { x: 1352, y: 702, dir: 1 }, { x: 1444, y: 702, dir: 2 },
            { x: 1296, y: 700, dir: 1 }, { x: 1392, y: 744, dir: 3 }
        ],
        thoughts: [
            "CLANK. Salvage log updated: iron anchor still resists rust. Mostly.",
            "Porthole cleared of barnacles. Still prefer boardwalks to open water."
        ]
    },
    {
        id: "wreckmrgl", name: "Cap'n Brine", role: "Castaway Galley Barkeep",
        species: "human", tribe: "castaway", noSwimShortcut: true, jobLabel: "Serving kelp-cider at the Galley Bar", workEmote: "toast",
        keepWorkingEvening: true,
        lateStragglerHour: 2,
        nightThoughts: [
            "Galley stays lit until the tide turns.",
            "Warm kelp-grog for the late crowd."
        ],
        frameW: 16, frameH: 20,
        sprite: Config.assetUrl("mrgl_wreckmrgl.png"),
        actionSprite: Config.assetUrl("mrgl_action_wreckmrgl.png"),
        home: { x: 1392, y: 744 }, bed: { x: 1438, y: 658 },
        hall: { x: 1456, y: 400, dir: 1 },
        workSpots: [
            { x: 1246, y: 740, dir: 3 }, { x: 1380, y: 384, dir: 2 },
            { x: 1454, y: 384, dir: 1 }, { x: 1218, y: 740, dir: 3 }
        ],
        thoughts: [
            "Cold kelp-cider and hot clam chowder at the bar. Dry boots recommended.",
            "Mounted my old caravel's brass wheel on the counter. Spin it for luck."
        ]
    }
];

var LIGHT_SOURCES = [
    // Major Hearths, Kilns, Cauldrons & Bioluminescent Anchors
    { id: "mrgl_bonfire",   x: 1418, y: 384, r: 64, type: "fire",    tint: "forge" },
    { id: "mrgl_kiln",      x: 1451, y: 278, r: 34, type: "fire",    tint: "forge" },
    { id: "mrgl_seastack",  x: 1094, y: 52,  r: 44, type: "fire",    tint: "forge" },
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
    { id: "win_shipwreck", x: 1392, y: 650, r: 40, type: "window", tint: "gold" },

    // Coastal Bridges, Twin Canoe Piers, Shipwreck Prow/Bar, Kiln, Net-Loft & Spawning Spore-Lamps
    { id: "ss_br_n",       x: 1094, y: 142, r: 22, type: "fire",    tint: "forge", alwaysLit: true },
    { id: "ss_br_s",       x: 1094, y: 220, r: 22, type: "fire",    tint: "forge", alwaysLit: true },
    { id: "pier_post_w",   x: 942,  y: 792, r: 24, type: "lamp",    tint: "gold",  alwaysLit: true },
    { id: "pier_post_e",   x: 1122, y: 792, r: 24, type: "lamp",    tint: "gold",  alwaysLit: true },
    { id: "wreck_prow",    x: 1296, y: 706, r: 26, type: "lamp",    tint: "forge" },
    { id: "wreck_bar",     x: 1246, y: 740, r: 28, type: "hearth",  tint: "gold" },
    { id: "rack_lan_w",    x: 1190, y: 228, r: 20, type: "lamp",    tint: "gold" },
    { id: "rack_lan_e",    x: 1312, y: 228, r: 20, type: "lamp",    tint: "gold" },
    { id: "netloft_lan",   x: 1200, y: 344, r: 24, type: "lamp",    tint: "gold" },
    { id: "pool_spore_w",  x: 136,  y: 186, r: 24, type: "crystal", tint: "cyan" },
    { id: "pool_spore_c",  x: 214,  y: 186, r: 24, type: "crystal", tint: "cyan" },
    { id: "pool_spore_e",  x: 294,  y: 186, r: 24, type: "crystal", tint: "cyan" },
    { id: "bazaar_w",      x: 1262, y: 492, r: 20, type: "lamp",    tint: "gold" },
    { id: "bazaar_e",      x: 1480, y: 492, r: 20, type: "lamp",    tint: "gold" },
    { id: "conch_east",    x: 804,  y: 632, r: 22, type: "crystal", tint: "cyan" },
    { id: "bonfire_bench", x: 1364, y: 392, r: 22, type: "fire",    tint: "forge" }
];

var SHADOW_CASTERS = [
    { x: 840,  y: 408, h: 76 },  // Great Mrgl Hut
    { x: 1120, y: 128, h: 92 },  // Sea-Stack Watchtower
    { x: 1484, y: 732, h: 78 },  // Caravel Shipwreck
    { x: 1236, y: 368, h: 58 },  // Net-Loft Pavilion
    { x: 192,  y: 358, h: 48 },  // Swamp Cauldron
    { x: 806,  y: 672, h: 54 },  // Oracle Conch Sanctuary
    { x: 1472, y: 296, h: 60 }   // Smokehouse Kiln
];

var FIREFLY_SPOTS = [
    { x: 168, y: 690 }, { x: 304, y: 686 }, { x: 414, y: 690 },
    { x: 184, y: 796 }, { x: 172, y: 338 }, { x: 768, y: 652 },
    { x: 140, y: 188 }, { x: 290, y: 188 }, { x: 520, y: 616 },
    { x: 834, y: 556 }, { x: 1094, y: 244 }, { x: 1384, y: 384 }
];

var NIGHT_WATCH_ROUTE = [
    { x: 1094, y: 112, dir: 0 }, // Sea-Stack Watchtower
    { x: 1094, y: 248, dir: 0 }, // North Headland
    { x: 1264, y: 444, dir: 2 }, // Clam Bazaar Boardwalk
    { x: 1086, y: 764, dir: 1 }, // Twin Canoe Piers
    { x: 880,  y: 438, dir: 1 }  // Great Mrgl Plaza East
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
    { x: 1436, y: 302, dir: 3 },  // Beach Smokehouse Kiln
    { x: 1284, y: 516, dir: 3 },  // Clam Bazaar West Stalls
    { x: 1416, y: 516, dir: 3 },  // Clam Bazaar East Stalls
    { x: 1112, y: 716, dir: 3 },  // Outrigger Canoe Slipway
    { x: 1242, y: 738, dir: 3 },  // Shipwreck Driftwood Galley Bar
    { x: 158,  y: 364, dir: 3 },  // Swamp Cauldron Alchemy Deck
    { x: 288,  y: 366, dir: 3 }   // Plankwright Timber Workbench
];

var DELIVERY_ERRANDS = [
    {
        carrierId: "kraggmrgl", recipientId: "skrrk", itemIcon: 2,
        lineCarrier: "Grouper haul off the twin piers for the kiln.",
        lineRecipient: "Good size on these. Hang them by the chimney."
    },
    {
        carrierId: "sporegl", recipientId: "wartgl", itemIcon: 3,
        lineCarrier: "Fresh crate of cyan caps from the west terraces.",
        lineRecipient: "Nice batch. Set it beside the ladle."
    },
    {
        carrierId: "barnacla", recipientId: "mmrrsh", itemIcon: 4,
        lineCarrier: "Three compasses and a silver pot from the wreck.",
        lineRecipient: "Good salvage. I'll put them at the front stall."
    },
    {
        carrierId: "snagfin", recipientId: "wreckmrgl", itemIcon: 1,
        lineCarrier: "Smoked marsh-eels out of the weir trap.",
        lineRecipient: "Just in time for the evening crowd."
    },
    {
        carrierId: "krrkl", recipientId: "riptide", itemIcon: 3,
        lineCarrier: "Cypress planks planed to size for the slipway.",
        lineRecipient: "Solid timber. Should hold the outrigger strut."
    },
    {
        carrierId: "prrla", recipientId: "rrlglug", itemIcon: 4,
        lineCarrier: "Sorted pearls from the tidepool bench.",
        lineRecipient: "Clean luster. Put them in the council chest."
    },
    {
        carrierId: "blurrk", recipientId: "clackjaw", itemIcon: 0,
        lineCarrier: "Braided a new gill-net over at the pavilion.",
        lineRecipient: "Tight mesh. Ready for the reef pier."
    },
    {
        carrierId: "skrrk", recipientId: "brrglfin", itemIcon: 1,
        lineCarrier: "Hot smoked snapper straight off the rack.",
        lineRecipient: "Set it by the chowder pot. I'll ring the gong."
    },
    {
        carrierId: "murkscroll", recipientId: "gulgurgl", itemIcon: 5,
        lineCarrier: "Waterproof tide charts from the archive shelf.",
        lineRecipient: "Matches the currents. High tide right on schedule."
    },
    {
        carrierId: "wartgl", recipientId: "saltyfin", itemIcon: 3,
        lineCarrier: "Bog-moss pitch to seal the caravel hull.",
        lineRecipient: "Should keep the sea-spray out of the bunks."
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
        text: "Giant scalloped gong for signaling across the cove."
    },
    {
        x: 696, y: 318, w: 144, h: 88,
        title: "Great Mrgl Hut", role: "Chieftain's Stilt Longhouse",
        text: "Chieftain Rrlglug's council hall over the plaza."
    },
    {
        x: 96, y: 304, w: 106, h: 82,
        title: "Swamp Cauldron Alchemy Deck", role: "Mirefin Bog-Brewery",
        text: "Cauldron and tonic jars on the west deck."
    },
    {
        x: 244, y: 324, w: 98, h: 64,
        title: "Plankwright Timber Yard", role: "Boardwalk Carpentry Deck",
        text: "Sawhorses, kelp rope, and spare cypress planks."
    },
    {
        x: 504, y: 286, w: 98, h: 98,
        title: "Marsh Eel-Weir & Fishing Deck", role: "V-Stake Channel Trap",
        text: "V-stake trap funneling marsh eels to the rack."
    },
    {
        x: 680, y: 490, w: 66, h: 74,
        title: "Estuary Live Fish-Pen", role: "Tidal Picket Corral",
        text: "Submerged picket pen holding live reef catch."
    },
    {
        x: 734, y: 620, w: 68, h: 58,
        title: "Oracle Conch Sanctuary", role: "Deepfin Sacred Rock",
        text: "Large spiral shell humming with deep tides."
    },
    {
        x: 102, y: 156, w: 230, h: 68,
        title: "Fenced Mud Spawning Pools", role: "Mirefin Hatchling Nursery",
        text: "Warm mud basins fenced off for tadpole hatchlings."
    },
    {
        x: 132, y: 664, w: 320, h: 56,
        title: "Lantern-Fungus Terraces", role: "Bioluminescent Swamp Farm",
        text: "Peat terraces planted with glowing swamp mushrooms."
    },
    {
        x: 1182, y: 324, w: 82, h: 56,
        title: "Coastal Net-Loft Pavilion", role: "Open-Air Weaving Shelter",
        text: "Thatched sun deck for stretching kelp fishing nets."
    },
    {
        x: 1288, y: 248, w: 196, h: 82,
        title: "Fish-Curing Yard & Smokehouse Kiln", role: "Upper Beach Smokery",
        text: "Drying racks and coral-clay kiln for reef-snapper."
    },
    {
        x: 1252, y: 464, w: 252, h: 56,
        title: "Clam & Salvage Bazaar Promenade", role: "4-Stall Coastal Market",
        text: "Four beachside stalls trading pearls and salvage."
    },
    {
        x: 1380, y: 354, w: 76, h: 60,
        title: "Beach Bonfire Amphitheater", role: "Coastal Gathering Hearth",
        text: "Driftwood benches ringed around a sunken sand fire."
    },
    {
        x: 1090, y: 672, w: 62, h: 36,
        title: "Outrigger Canoe Slipway", role: "Beach Dugout Shipyard",
        text: "Half-carved dugout hull resting on timber trestles."
    },
    {
        x: 1212, y: 690, w: 68, h: 46,
        title: "Shipwreck Driftwood Galley Bar", role: "Beachside Chowder Counter",
        text: "Driftwood bar serving kelp-cider and clam chowder."
    },
    {
        x: 1308, y: 626, w: 176, h: 106,
        title: "Stranded Caravel Shipwreck", role: "Reefclaw Salvage Bunkhouse",
        text: "Tilted caravel converted into dune bunkrooms."
    },
    {
        x: 1054, y: 20, w: 86, h: 98,
        title: "Offshore Sea-Stack Watchtower", role: "Northern Surf Pillar",
        text: "Timber lookout reached by the swaying rope bridge."
    }
];

var BELL_CONFIG = {
    x: 678, y: 420,
    title: "Giant Pearl Shell-Gong",
    role: "Cove Tribal Signal",
    lines: [
        "Brrgl-ong. A low pearlescent chime carries across the water.",
        "Gong. Tadpoles pop up in the pools as the cove echoes back.",
        "Brrgl-ong. Rrlglug looks out from the longhouse steps."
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
    [448, 452, 470, 816],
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
    [544, 682, 566, 816],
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
        [1066, 78, 1122, 106],  // Sea-Stack Watchtower plinth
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
    { ax: 706, ay: 186, bx: 650, by: 300 }, // Mangrove North Walk <-> West Boardwalk (clear of Great Mrgl Hut!)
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
    },
    {
        a: "rrlglug", b: "brrglfin",
        lines: [
            { speakerId: "rrlglug",  text: "Brrgl-Fin, give the Shell-Gong an extra chime at dawn — the Reefclaws slept past low tide." },
            { speakerId: "brrglfin", text: "Aye, Chieftain! One loud ring and even the beach crabs salute!" }
        ]
    },
    {
        a: "pipscale", b: "slurrp",
        lines: [
            { speakerId: "pipscale", text: "Brought warm lotus leaves to wrap the spawning-pool clutch before the mist rolls in." },
            { speakerId: "slurrp",   text: "Picked the widest ones from the west bog! Keeps every egg cozy as a clam." }
        ]
    },
    {
        a: "glubba", b: "wartgl",
        lines: [
            { speakerId: "glubba", text: "Wartgl, your glowing kelp oil makes the chowder shine bright teal!" },
            { speakerId: "wartgl", text: "Secret family recipe — just don't serve it near the Shell-Gong or it hums." }
        ]
    },
    {
        a: "muckfin", b: "boghop",
        lines: [
            { speakerId: "muckfin", text: "Cut three dry peat blocks before the estuary swell crept up." },
            { speakerId: "boghop",  text: "Nice! I lashed the boardwalk planks tight so the tide won't nick 'em." }
        ]
    },
    {
        a: "croakgl", b: "sporegl",
        lines: [
            { speakerId: "croakgl", text: "Caught Sir Bubbles trying to swallow one of your glow-caps again." },
            { speakerId: "sporegl", text: "He's got fine taste! Makes the whole fish-pen look like a festival." }
        ]
    },
    {
        a: "glowgill", b: "lumamrgl",
        lines: [
            { speakerId: "glowgill", text: "Freshly bottled ten jars of spore-oil for tonight's pier rounds." },
            { speakerId: "lumamrgl", text: "Bless your fins, Glowgill — keeps the boardwalks glowing till dawn." }
        ]
    },
    {
        a: "murkscroll", b: "abyssla",
        lines: [
            { speakerId: "murkscroll", text: "Checked the Tide-Scroll Archive — the seven-clawed crab was spotted in 142 too." },
            { speakerId: "abyssla",    text: "Perfect! My bonfire story just gained three more verses." }
        ]
    },
    {
        a: "mmrrsh", b: "prrla",
        lines: [
            { speakerId: "mmrrsh", text: "Two Tidefin pearl-buyers coming on the afternoon tide — polish the best ones!" },
            { speakerId: "prrla",  text: "Already buffed 'em brighter than the Sea-Stack beacon, Mmrrsh." }
        ]
    },
    {
        a: "kraggmrgl", b: "clackjaw",
        lines: [
            { speakerId: "kraggmrgl", text: "Bent my harpoon tip on an anchor chain near the shipwreck reef." },
            { speakerId: "clackjaw",  text: "Bring it over — I'll lash a sharp coral barb onto it before dusk." }
        ]
    },
    {
        a: "fizzfin", b: "saltyfin",
        lines: [
            { speakerId: "fizzfin",  text: "Found a sealed drift-bottle off the Sea-Stack! Smells like dwarf ale!" },
            { speakerId: "saltyfin", text: "Kragdûr traders probably tossed it overboard during a squall. Read the note!" }
        ]
    },
    {
        a: "barnacla", b: "wreckmrgl",
        lines: [
            { speakerId: "barnacla",  text: "CLANK. Counted every brass cleat left on the caravel hull — still missing the wheel." },
            { speakerId: "wreckmrgl", text: "Check behind the galley bar, Brine-Clank. Makes a great coaster." }
        ]
    },
    {
        a: "rrlglug", b: "gulgurgl",
        lines: [
            { speakerId: "rrlglug",  text: "Elder, the Tidefins want a bigger clam stall and the Mirefins want more lilypads." },
            { speakerId: "gulgurgl", text: "Give them both a ladle of Glubba's chowder. Biggest shiny shell still rules." }
        ]
    }
];

var VILLAGER_TOPICS = {
    rrlglug:    { craft: "Cove Chieftaincy", workplace: "the Great Mrgl Hut" },
    brrglfin:   { craft: "Shell-Gong Heralding", workplace: "the Great Mrgl Plaza" },
    grrlgl:     { craft: "Tadpole Caretaking", workplace: "the Spawning Pools" },
    pipscale:   { craft: "Egg-Warmth Keeping", workplace: "the Nursery" },
    slurrp:     { craft: "Lotus & Reed Foraging", workplace: "the Bog" },
    wartgl:     { craft: "Cauldron Alchemy", workplace: "the Shaman Hut" },
    krrkl:      { craft: "Boardwalk Carpentry", workplace: "the West Boardwalk" },
    muckfin:    { craft: "Peat Cutting", workplace: "the Marsh Bank" },
    glubba:     { craft: "Chowder Cooking", workplace: "the Plaza Kettle" },
    snagfin:    { craft: "Eel Trapping", workplace: "the Eel-Weir" },
    croakgl:    { craft: "Fish-Pen Tending", workplace: "the Estuary Pen" },
    boghop:     { craft: "Bridge Lashing", workplace: "the Estuary Bridges" },
    sporegl:    { craft: "Glow-Fungus Farming", workplace: "the Spore Grove" },
    glowgill:   { craft: "Spore-Oil Distilling", workplace: "the Lantern Bench" },
    gulgurgl:   { craft: "Tide Divination", workplace: "the Oracle Conch" },
    lumamrgl:   { craft: "Dusk Lamplighting", workplace: "the Cove Lanterns" },
    abyssla:    { craft: "Bonfire Storytelling", workplace: "the Beach Amphitheater" },
    murkscroll: { craft: "Tide-Scroll Archiving", workplace: "the Archive Hut" },
    blurrk:     { craft: "Net Weaving", workplace: "the Net-Loft Pavilion" },
    skrrk:      { craft: "Mackerel Smoking", workplace: "the Smokehouse Kiln" },
    mmrrsh:     { craft: "Clam Bazaar Trading", workplace: "the Clam Bazaar" },
    prrla:      { craft: "Pearl Grading", workplace: "the Clam Bazaar" },
    kraggmrgl:  { craft: "Reef Harpooning", workplace: "the Twin Canoe Dock" },
    riptide:    { craft: "Outrigger Carving", workplace: "the Beach Slipway" },
    clackjaw:   { craft: "Spear Armoring", workplace: "the Reefclaw Lodge" },
    fizzfin:    { craft: "Drift-Bottle Scouting", workplace: "the North Beach" },
    saltyfin:   { craft: "Sea-Stack Watching", workplace: "the Sea-Stack Tower" },
    barnacla:   { craft: "Wreck Salvage", workplace: "the Caravel Shipwreck" },
    wreckmrgl:  { craft: "Kelp-Cider Brewing", workplace: "the Shipwreck Galley" }
};

var MINDFULNESS_PROMPTS = [
    "Breathe in with the rising swell, breathe out with the retreating foam.",
    "Unclench your fins — no tax collectors live in Mrglmire Cove.",
    "Take a quick sip of cool water before the next tide turns.",
    "Listen to the quiet click of shells against the cedar pilings.",
    "Let your eyes rest on the distant teal horizon for twenty seconds.",
    "Slow down like a basking bog-turtle on a sunlit cypress root.",
    "Warm bonfire, calm estuary, steady breath. You're doing great.",
    "Even the Shell-Gong waits for the right moment to ring."
];

var GOSSIP_DIALOGUES = [
    { a: "mmrrsh", b: "fizzfin", line1: "Heard Widgetwick merchants call this place 'charmingly damp.'", line2: "Dry-landers don't know luxury until they've walked barefoot in low tide!" },
    { a: "sporegl", b: "gulgurgl", line1: "My cousins back in Under-Canopy sent glowing moss caps for three lagoon pearls.", line2: "Fair trade, Pipcap — your moss never smells like bog-eels." }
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
            { speakerId: idA, text: "Auntie Croak's tadpole parade marched right past the Fish-Pen in an almost-straight line!" },
            { speakerId: idB, text: "Fastest growing hatchlings on this side of the mangrove channel!" }
        ],
        [
            { speakerId: idA, text: "Save me a bench at the Shipwreck Galley Bar before tonight's Bonfire stories start!" },
            { speakerId: idB, text: "Deal — Cap'n Brine just tapped a fresh barrel of fizzy kelp-cider!" }
        ]
    ];
    return pool[Math.floor(Math.random() * pool.length)];
}

function buildConversation(vAOrId, vBOrId, ctx) {
    return getDialogue(vAOrId, vBOrId, ctx);
}
