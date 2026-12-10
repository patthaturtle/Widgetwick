.pragma library
.import "VillageConfig.js" as Config

// Vilewick (The Under-Lair) — 32 Lively Hooded Minions across a Dense 25-Chamber Stronghold!
// Every bedroom sits in the South Living Wing (Dormitories A, B, C), Holding Cells are a dead-end
// cellblock off the Guardhouse & War Room, the Treasury Vault is guarded behind the Trap Workshop,
// and the Kitchen & Brewery sit directly above the Minion Canteen.

var VILLAGERS = [
    // === DORMITORY A (West Living Wing: 48..224, 720..832 — 11 bunks) ===
    {
        id: "malkor", name: "Overlord Malkor", role: "Grand Master of Mild Evil", workEmote: "wave",
        sprite: Config.assetUrl("vile_malkor.png"),
        home: { x: 112, y: 748 }, bed: { x: 62, y: 734 },
        hall: { x: 496, y: 736, dir: 0 },
        workSpots: [
            { x: 700, y: 336, dir: 2 }, { x: 978, y: 144, dir: 3 },
            { x: 736, y: 168, dir: 3 }, { x: 1174, y: 774, dir: 2 }
        ],
        thoughts: [
            "Mwahahaha! Today we shall steal... the neighbor's Wi-Fi password!",
            "Practicing my dramatic cape swirl in front of the Evil Laugh Mirror!",
            "All twenty-five chambers operating at peak mischievous efficiency!"
        ]
    },
    {
        id: "gribble", name: "Gribble", role: "Safety & HR Officer", workEmote: "wave",
        sprite: Config.assetUrl("vile_gribble.png"),
        home: { x: 112, y: 748 }, bed: { x: 82, y: 734 },
        hall: { x: 518, y: 736, dir: 0 },
        workSpots: [
            { x: 494, y: 294, dir: 2 }, { x: 820, y: 300, dir: 3 },
            { x: 554, y: 294, dir: 1 }, { x: 760, y: 404, dir: 3 }
        ],
        thoughts: [
            "Zero days without a lair incident... again! We've literally never reached 001!",
            "Filing Form 666-B: 'Dental Coverage for Carnivorous Plant Bites'."
        ]
    },
    {
        id: "quill", name: "Quill", role: "Evil Scribe", workEmote: "note",
        sprite: Config.assetUrl("vile_quill.png"),
        home: { x: 112, y: 748 }, bed: { x: 146, y: 734 },
        hall: { x: 540, y: 736, dir: 0 },
        workSpots: [
            { x: 526, y: 322, dir: 3 }, { x: 484, y: 92, dir: 0 },
            { x: 1030, y: 110, dir: 1 }, { x: 968, y: 504, dir: 3 }
        ],
        thoughts: [
            "Updating the Lair Handbook: 'Please stop feeding slimes espresso beans.'",
            "Drafting strongly worded villainous manifestos on parchment."
        ]
    },
    {
        id: "pips", name: "Pips", role: "Lair Courier & Tea Runner", workEmote: "wave",
        sprite: Config.assetUrl("vile_pips.png"),
        actionSprite: Config.assetUrl("vile_action_pips.png"), keepWorkingEvening: true,
        home: { x: 112, y: 748 }, bed: { x: 210, y: 734 },
        hall: { x: 588, y: 786, dir: 0 },
        workSpots: [
            { x: 524, y: 540, dir: 3 }, { x: 760, y: 274, dir: 0 },
            { x: 1304, y: 146, dir: 3 }, { x: 128, y: 118, dir: 3 }
        ],
        thoughts: [
            "Special delivery! Urgent ominous memos racing through all 25 rooms!",
            "Delivering Sir Cedric's fresh Earl Grey tea tray to Holding Cell #1!"
        ]
    },
    {
        id: "bramble", name: "Bramble", role: "Head Plant Botanist", workEmote: "heart",
        sprite: Config.assetUrl("vile_bramble.png"),
        actionSprite: Config.assetUrl("vile_action_bramble.png"),
        home: { x: 112, y: 748 }, bed: { x: 60, y: 812 },
        hall: { x: 496, y: 772, dir: 3 },
        workSpots: [
            { x: 274, y: 332, dir: 1 }, { x: 274, y: 368, dir: 1 },
            { x: 168, y: 254, dir: 0 }, { x: 376, y: 304, dir: 3 }
        ],
        thoughts: [
            "Look at those sculpted soil mounds and stepping stones in the plantation!",
            "Note to self: stop wearing salad-green cloaks near Chompers."
        ]
    },
    {
        id: "thistle", name: "Thistle", role: "Plant Feeder", workEmote: "heart",
        sprite: Config.assetUrl("vile_thistle.png"),
        actionSprite: Config.assetUrl("vile_action_thistle.png"),
        home: { x: 112, y: 748 }, bed: { x: 84, y: 812 },
        hall: { x: 518, y: 772, dir: 3 },
        workSpots: [
            { x: 60, y: 326, dir: 2 }, { x: 60, y: 384, dir: 2 },
            { x: 128, y: 424, dir: 3 }, { x: 352, y: 276, dir: 0 }
        ],
        thoughts: [
            "Tossing cave-beetles into the plantation—watch your fingers!",
            "Fetching fresh seed sacks from the Botany Tool Shed next door!"
        ]
    },
    {
        id: "nettle", name: "Nettle", role: "Compost Chemist", workEmote: "drop",
        sprite: Config.assetUrl("vile_nettle.png"),
        actionSprite: Config.assetUrl("vile_action_nettle.png"),
        home: { x: 112, y: 748 }, bed: { x: 108, y: 812 },
        hall: { x: 540, y: 772, dir: 3 },
        workSpots: [
            { x: 144, y: 536, dir: 0 }, { x: 128, y: 254, dir: 0 },
            { x: 184, y: 536, dir: 1 }, { x: 304, y: 134, dir: 3 }
        ],
        thoughts: [
            "Hauling rich mushroom cellar compost straight up into the plantation!",
            "If the mulch glows faintly green, that means it's organic."
        ]
    },
    {
        id: "oozbert", name: "Oozbert", role: "Head Slime Herder", workEmote: "heart",
        sprite: Config.assetUrl("vile_oozbert.png"),
        actionSprite: Config.assetUrl("vile_action_oozbert.png"),
        home: { x: 112, y: 748 }, bed: { x: 132, y: 812 },
        hall: { x: 612, y: 736, dir: 0 },
        workSpots: [
            { x: 1192, y: 504, dir: 2 }, { x: 1342, y: 508, dir: 1 },
            { x: 1268, y: 548, dir: 3 }, { x: 1168, y: 486, dir: 2 }
        ],
        thoughts: [
            "Easy there, Big Jiggle! Keep all fourteen slimes near the feeding troughs!",
            "Herding slimes is easy once you accept getting a little sticky."
        ]
    },
    {
        id: "gloop", name: "Gloop", role: "Slime Wrangler", workEmote: "heart",
        sprite: Config.assetUrl("vile_gloop.png"),
        actionSprite: Config.assetUrl("vile_action_gloop.png"),
        home: { x: 112, y: 748 }, bed: { x: 156, y: 812 },
        hall: { x: 634, y: 736, dir: 0 },
        workSpots: [
            { x: 1386, y: 492, dir: 1 }, { x: 1236, y: 478, dir: 0 },
            { x: 1316, y: 548, dir: 3 }, { x: 1172, y: 544, dir: 2 }
        ],
        thoughts: [
            "Bloop! Refilling the wooden slime troughs with glowing moss pellets!",
            "Cyan slimes bounce twice as high after snacks!"
        ]
    },
    {
        id: "crump", name: "Crump", role: "Dungeon Baker", workEmote: "toast",
        sprite: Config.assetUrl("vile_crump.png"),
        actionSprite: Config.assetUrl("vile_action_crump.png"),
        home: { x: 112, y: 748 }, bed: { x: 180, y: 812 },
        hall: { x: 562, y: 772, dir: 3 },
        workSpots: [
            { x: 524, y: 444, dir: 3 }, { x: 484, y: 496, dir: 2 },
            { x: 556, y: 496, dir: 1 }, { x: 570, y: 756, dir: 0 }
        ],
        thoughts: [
            "Baking warm garlic scones and mushroom pies right above the Canteen!",
            "Nobody steals Widgetwick's cinnamon pie recipe faster than us!"
        ]
    },
    {
        id: "wisp", name: "Wisp", role: "Apothecary Herbalist", workEmote: "drop",
        sprite: Config.assetUrl("vile_wisp.png"),
        home: { x: 112, y: 748 }, bed: { x: 204, y: 812 },
        hall: { x: 678, y: 736, dir: 0 },
        workSpots: [
            { x: 304, y: 134, dir: 3 }, { x: 274, y: 108, dir: 2 },
            { x: 332, y: 108, dir: 1 }, { x: 398, y: 276, dir: 3 }
        ],
        thoughts: [
            "Bottling glow-cap tinctures in the Apothecary between Lab & Archives!",
            "One drop of frog-mint, two drops of ominous sparkle!"
        ]
    },

    // === DORMITORY B (Mid-West Living Wing, opens into Canteen: 256..432, 720..832 — 11 bunks) ===
    {
        id: "squelch", name: "Squelch", role: "Slime Feeder", workEmote: "heart",
        sprite: Config.assetUrl("vile_squelch.png"),
        home: { x: 320, y: 748 }, bed: { x: 270, y: 734 },
        hall: { x: 656, y: 736, dir: 0 },
        workSpots: [
            { x: 1124, y: 514, dir: 2 }, { x: 1394, y: 540, dir: 1 },
            { x: 1216, y: 478, dir: 0 }, { x: 1284, y: 526, dir: 2 }
        ],
        thoughts: [
            "Counting fourteen bouncy slimes... wait, stop hopping so I can count!",
            "Grape slimes love napping in the mossy corner nests."
        ]
    },
    {
        id: "zapp", name: "Zapp", role: "Mad Mutagenist", workEmote: "drop",
        sprite: Config.assetUrl("vile_zapp.png"),
        home: { x: 320, y: 748 }, bed: { x: 290, y: 734 },
        hall: { x: 612, y: 772, dir: 3 },
        workSpots: [
            { x: 128, y: 118, dir: 3 }, { x: 160, y: 118, dir: 3 },
            { x: 96, y: 116, dir: 1 }, { x: 304, y: 134, dir: 3 }
        ],
        thoughts: [
            "IT'S ALIVE!! ...Well, technically it's mildly fizzy, which is a start!",
            "Cranking the arcane Tesla coil up to 1.21 gigasparks!"
        ]
    },
    {
        id: "fizz", name: "Fizz", role: "Flask Assistant", workEmote: "drop",
        sprite: Config.assetUrl("vile_fizz.png"),
        home: { x: 320, y: 748 }, bed: { x: 354, y: 734 },
        hall: { x: 634, y: 772, dir: 3 },
        workSpots: [
            { x: 96, y: 144, dir: 1 }, { x: 158, y: 140, dir: 3 },
            { x: 274, y: 108, dir: 2 }, { x: 128, y: 112, dir: 3 }
        ],
        thoughts: [
            "Checking the glass specimen vats—the cyan eyeball just winked at me!",
            "Never mix slime jelly with lightning unless you want disco foam."
        ]
    },
    {
        id: "malakor", name: "Malakor", role: "High Summoner", workEmote: "note",
        sprite: Config.assetUrl("vile_malakor.png"),
        home: { x: 320, y: 748 }, bed: { x: 418, y: 734 },
        hall: { x: 496, y: 800, dir: 0 },
        workSpots: [
            { x: 736, y: 72, dir: 0 }, { x: 682, y: 120, dir: 2 },
            { x: 736, y: 168, dir: 3 }, { x: 484, y: 92, dir: 3 }
        ],
        thoughts: [
            "Look how bright our inlaid summoning pentagram glows now!",
            "Preparing the Grand Summoning Ritual—please no rubber chickens!"
        ]
    },
    {
        id: "vesperis", name: "Vesperis", role: "Ritual Chanter", workEmote: "note",
        sprite: Config.assetUrl("vile_vesperis.png"),
        home: { x: 320, y: 748 }, bed: { x: 268, y: 812 },
        hall: { x: 518, y: 800, dir: 0 },
        workSpots: [
            { x: 790, y: 120, dir: 1 }, { x: 792, y: 98, dir: 3 },
            { x: 736, y: 168, dir: 3 }, { x: 690, y: 156, dir: 2 }
        ],
        thoughts: [
            "Ooga-Booga-Latte! ...Wait, did I just summon another Fire-Imp barista?",
            "Lighting all six wax ritual candles around the Sanctum circle!"
        ]
    },
    {
        id: "cinder", name: "Cinder", role: "Head Lair Chef", workEmote: "toast",
        sprite: Config.assetUrl("vile_cinder.png"),
        actionSprite: Config.assetUrl("vile_action_cinder.png"),
        home: { x: 320, y: 748 }, bed: { x: 292, y: 812 },
        hall: { x: 540, y: 800, dir: 0 },
        workSpots: [
            { x: 524, y: 444, dir: 3 }, { x: 556, y: 496, dir: 1 },
            { x: 682, y: 120, dir: 2 }, { x: 524, y: 540, dir: 3 }
        ],
        thoughts: [
            "Simmering spicy cave-mushroom stew right above the Minion Canteen!",
            "Freshly roasted brimstone biscuits coming right down!"
        ]
    },
    {
        id: "tome", name: "Tome", role: "Forbidden Archivist", workEmote: "note",
        sprite: Config.assetUrl("vile_tome.png"),
        home: { x: 320, y: 748 }, bed: { x: 316, y: 812 },
        hall: { x: 562, y: 800, dir: 0 },
        workSpots: [
            { x: 484, y: 92, dir: 3 }, { x: 432, y: 92, dir: 3 },
            { x: 532, y: 92, dir: 3 }, { x: 484, y: 140, dir: 3 }
        ],
        thoughts: [
            "SHHH!! Even evil laughter must stay below 40 decibels in the Archives!",
            "Shelf B is biting people again—I'll go fetch the oven mitts."
        ]
    },
    {
        id: "inkwell", name: "Inkwell", role: "Book Wrangler", workEmote: "wave",
        sprite: Config.assetUrl("vile_inkwell.png"),
        actionSprite: Config.assetUrl("vile_action_inkwell.png"),
        home: { x: 320, y: 748 }, bed: { x: 340, y: 812 },
        hall: { x: 496, y: 836, dir: 3 },
        workSpots: [
            { x: 484, y: 140, dir: 3 }, { x: 514, y: 92, dir: 0 },
            { x: 452, y: 92, dir: 0 }, { x: 532, y: 140, dir: 1 }
        ],
        thoughts: [
            "Get back here, you overdue grimoire! Stop flapping above the shelves!",
            "Cataloging 400 volumes of 'Mildly Inconvenient Hexes'."
        ]
    },
    {
        id: "vorn", name: "Commander Vorn", role: "Evil Tactician", workEmote: "wave",
        sprite: Config.assetUrl("vile_vorn.png"),
        home: { x: 320, y: 748 }, bed: { x: 364, y: 812 },
        hall: { x: 562, y: 736, dir: 0 },
        workSpots: [
            { x: 936, y: 110, dir: 2 }, { x: 978, y: 76, dir: 0 },
            { x: 1030, y: 110, dir: 1 }, { x: 1156, y: 118, dir: 3 }
        ],
        thoughts: [
            "Phase 1: Tunnel under Widgetwick's bakery. Phase 2: Acquire ALL cinnamon pies!",
            "Inspecting the Guardhouse checkpoint right outside the Holding Cells!"
        ]
    },
    {
        id: "grit", name: "Grit", role: "Brimstone Brewer", workEmote: "toast",
        sprite: Config.assetUrl("vile_grit.png"),
        home: { x: 320, y: 748 }, bed: { x: 388, y: 812 },
        hall: { x: 518, y: 836, dir: 3 },
        workSpots: [
            { x: 344, y: 466, dir: 3 }, { x: 304, y: 502, dir: 2 },
            { x: 382, y: 502, dir: 1 }, { x: 570, y: 742, dir: 3 }
        ],
        thoughts: [
            "Tapping a fresh oak keg of non-explosive Brimstone Root Beer!",
            "Rolling barrels straight from the Brewery Cellar to the Canteen!"
        ]
    },
    {
        id: "skitter", name: "Skitter", role: "Relic Curator", workEmote: "note",
        sprite: Config.assetUrl("vile_skitter.png"),
        home: { x: 320, y: 748 }, bed: { x: 412, y: 812 },
        hall: { x: 540, y: 836, dir: 3 },
        workSpots: [
            { x: 968, y: 504, dir: 3 }, { x: 918, y: 504, dir: 2 },
            { x: 1004, y: 506, dir: 2 }, { x: 1296, y: 274, dir: 2 }
        ],
        thoughts: [
            "Dusting the cursed trophies and golden goblets in the Relic Gallery!",
            "This haunted goblet only makes water taste slightly like pickles!"
        ]
    },

    // === DORMITORY C (East Living Wing, opens into Training Dojo: 1264..1472, 720..832 — 10 bunks) ===
    {
        id: "clank", name: "Clank", role: "Trap Engineer", workEmote: "hammer",
        sprite: Config.assetUrl("vile_clank.png"),
        actionSprite: Config.assetUrl("vile_action_clank.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1278, y: 734 },
        hall: { x: 612, y: 800, dir: 0 },
        workSpots: [
            { x: 1130, y: 336, dir: 3 }, { x: 1184, y: 332, dir: 3 },
            { x: 1134, y: 260, dir: 0 }, { x: 1004, y: 286, dir: 1 }
        ],
        thoughts: [
            "Nothing gets past our Trap Workshop into the Treasury Vault!",
            "Polishing the floor spikes until they gleam... wait, don't step there!"
        ]
    },
    {
        id: "sprocket", name: "Sprocket", role: "Spring Calibrator", workEmote: "hammer",
        sprite: Config.assetUrl("vile_sprocket.png"),
        actionSprite: Config.assetUrl("vile_action_sprocket.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1298, y: 734 },
        hall: { x: 634, y: 800, dir: 0 },
        workSpots: [
            { x: 1184, y: 332, dir: 3 }, { x: 1216, y: 304, dir: 1 },
            { x: 1130, y: 336, dir: 3 }, { x: 992, y: 316, dir: 3 }
        ],
        thoughts: [
            "Greasing the suspicious trapdoor hinges with fresh lime-slime jelly!",
            "BOING! That spring coil just launched my wrench into the ceiling!"
        ]
    },
    {
        id: "bellow", name: "Bellow", role: "Dungeon Blacksmith", workEmote: "hammer",
        sprite: Config.assetUrl("vile_bellow.png"),
        actionSprite: Config.assetUrl("vile_action_bellow.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1364, y: 734 },
        hall: { x: 656, y: 800, dir: 0 },
        workSpots: [
            { x: 962, y: 286, dir: 3 }, { x: 1004, y: 286, dir: 2 },
            { x: 992, y: 316, dir: 3 }, { x: 1134, y: 260, dir: 0 }
        ],
        thoughts: [
            "CLANG! Forging spiky pauldrons and extra-dramatic cape clasps!",
            "Supplying steel springs straight to the Trap Workshop next door!"
        ]
    },
    {
        id: "grimwald", name: "Grimwald", role: "Vault Treasurer", workEmote: "toast",
        sprite: Config.assetUrl("vile_grimwald.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1386, y: 734 },
        hall: { x: 678, y: 800, dir: 0 },
        workSpots: [
            { x: 1296, y: 274, dir: 2 }, { x: 1368, y: 262, dir: 0 },
            { x: 1432, y: 274, dir: 1 }, { x: 968, y: 504, dir: 3 }
        ],
        thoughts: [
            "Safe behind the Trap Workshop! 4,912 shiny gold coins and one suspicious button.",
            "Polishing every single gold piece until my eyes glow brighter!"
        ]
    },
    {
        id: "latch", name: "Latch", role: "Polite Dungeon Warden", workEmote: "heart",
        sprite: Config.assetUrl("vile_latch.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1454, y: 734 },
        hall: { x: 612, y: 836, dir: 3 },
        workSpots: [
            { x: 1304, y: 146, dir: 3 }, { x: 1368, y: 146, dir: 3 },
            { x: 1432, y: 146, dir: 3 }, { x: 1156, y: 118, dir: 3 }
        ],
        thoughts: [
            "Cell #1 check: Sir Cedric says the Earl Grey is top-notch today!",
            "Cell #2 check: Timeout Slime is behaving nicely on its woven mat."
        ]
    },
    {
        id: "vexia", name: "Vexia", role: "Grand Cauldron Brewer", workEmote: "drop",
        sprite: Config.assetUrl("vile_vexia.png"),
        actionSprite: Config.assetUrl("vile_action_vexia.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1280, y: 812 },
        hall: { x: 656, y: 772, dir: 3 },
        workSpots: [
            { x: 760, y: 404, dir: 3 }, { x: 700, y: 336, dir: 2 },
            { x: 820, y: 336, dir: 1 }, { x: 524, y: 540, dir: 3 }
        ],
        thoughts: [
            "Stirring the hammered cast-iron Grand Doom Cauldron over hot coals!",
            "If the bubbles turn neon chartreuse, step back three paces!"
        ]
    },
    {
        id: "stitch", name: "Stitch", role: "Master Cape Tailor", workEmote: "note",
        sprite: Config.assetUrl("vile_stitch.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1314, y: 812 },
        hall: { x: 562, y: 836, dir: 3 },
        workSpots: [
            { x: 920, y: 768, dir: 0 }, { x: 888, y: 770, dir: 1 },
            { x: 952, y: 770, dir: 2 }, { x: 920, y: 748, dir: 3 }
        ],
        thoughts: [
            "Dipping fresh midnight-crimson capes in oak Dye Vat #1—maximum billow!",
            "Already patched three plant-bite holes in Bramble's cloak this week!"
        ]
    },
    {
        id: "nyx", name: "Nyx", role: "Torch & Brazier Keeper", workEmote: "wave",
        sprite: Config.assetUrl("vile_nyx.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1348, y: 812 },
        hall: { x: 678, y: 772, dir: 3 },
        workSpots: [
            { x: 716, y: 274, dir: 3 }, { x: 804, y: 274, dir: 3 },
            { x: 706, y: 412, dir: 0 }, { x: 816, y: 412, dir: 0 }
        ],
        thoughts: [
            "Keeping every iron brazier, wall torch and ritual candle blazing bright!",
            "A well-lit underground fortress is a safe underground fortress!"
        ]
    },
    {
        id: "sable", name: "Sable", role: "Training Drill Instructor", workEmote: "hammer",
        sprite: Config.assetUrl("vile_sable.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1382, y: 812 },
        hall: { x: 634, y: 836, dir: 3 },
        isNightWatch: true,
        workSpots: [
            { x: 1096, y: 774, dir: 2 }, { x: 1174, y: 774, dir: 2 },
            { x: 1132, y: 804, dir: 3 }, { x: 1156, y: 142, dir: 3 }
        ],
        thoughts: [
            "Practice your menacing eyebrow raise in the baroque Evil Laugh Mirror!",
            "Take that, Sir Straw-Man! Watch the straw fly!"
        ]
    },
    {
        id: "umbra", name: "Umbra", role: "Lair Night Watch", workEmote: "wave",
        sprite: Config.assetUrl("vile_umbra.png"),
        home: { x: 1328, y: 748 }, bed: { x: 1416, y: 812 },
        hall: { x: 656, y: 836, dir: 3 },
        isNightWatch: true,
        workSpots: [
            { x: 752, y: 484, dir: 0 }, { x: 752, y: 656, dir: 0 },
            { x: 1304, y: 146, dir: 3 }, { x: 968, y: 504, dir: 0 },
            { x: 760, y: 274, dir: 3 }
        ],
        thoughts: [
            "All quiet across all twenty-five chambers... dramatically quiet.",
            "Patrolling the crimson-carpeted Grand Avenue from Gatehouse to Sanctum!"
        ]
    },

    // === SKELETON CREW (Ossuary & Bone Assembly Crypt + Dungeon Kitchen Dishwashing!) ===
    {
        id: "rattles", name: "Rattles", role: "Skeleton Intern", workEmote: "note",
        sprite: Config.assetUrl("vile_skel_rattles.png"),
        actionSprite: Config.assetUrl("vile_action_rattles.png"),
        home: { x: 968, y: 512 }, bed: { x: 936, y: 526 },
        hall: { x: 932, y: 504, dir: 2 },
        midnightCardSpot: { x: 496, y: 736, dir: 0 },
        isNightWatch: true,
        workSpots: [
            { x: 932, y: 504, dir: 2 }, { x: 996, y: 504, dir: 1 },
            { x: 968, y: 444, dir: 0 }, { x: 484, y: 140, dir: 3 }
        ],
        thoughts: [
            "Clack-clack! Sorting left femurs from right femurs in the Ossuary!",
            "Best part of being a skeleton intern? Zero dental bills!"
        ]
    },
    {
        id: "clatter", name: "Clatter", role: "Ossuary Bone-Guard", workEmote: "hammer",
        sprite: Config.assetUrl("vile_skel_clatter.png"),
        home: { x: 968, y: 512 }, bed: { x: 1004, y: 526 },
        hall: { x: 1002, y: 472, dir: 1 },
        midnightCardSpot: { x: 518, y: 736, dir: 0 },
        isNightWatch: true,
        workSpots: [
            { x: 924, y: 444, dir: 0 }, { x: 1002, y: 472, dir: 1 },
            { x: 1156, y: 118, dir: 3 }, { x: 752, y: 512, dir: 0 }
        ],
        thoughts: [
            "Halt! Who goes there? ...Oh, hi Malkor! Sorry, my helmet slipped over my eye sockets.",
            "Guarding the Ossuary and keeping an eye on the stolen pie in Cell #3!"
        ]
    },
    {
        id: "marrow", name: "Marrow", role: "Skeleton Dishwasher", workEmote: "drop",
        sprite: Config.assetUrl("vile_skel_marrow.png"),
        actionSprite: Config.assetUrl("vile_action_marrow.png"),
        home: { x: 968, y: 512 }, bed: { x: 968, y: 540 },
        hall: { x: 470, y: 558, dir: 3 },
        midnightCardSpot: { x: 518, y: 772, dir: 3 },
        isNightWatch: true,
        workSpots: [
            { x: 470, y: 558, dir: 3 }, { x: 524, y: 514, dir: 3 },
            { x: 570, y: 742, dir: 0 }, { x: 968, y: 504, dir: 3 }
        ],
        thoughts: [
            "Scrubbing soapy soup bowls in the Kitchen scullery sink—my knuckles are sparkling!",
            "Wait, did a finger bone fall into the dishwater again? Found it!"
        ]
    }
];

var LIGHT_SOURCES = [
    // Major Warm Focal Hearths & Chambers
    { id: "vile_cauldron",  x: 760,  y: 336, r: 54, type: "hearth", tint: "lantern" },
    { id: "vile_summoning", x: 736,  y: 120, r: 56, type: "hearth", tint: "gold" },
    { id: "vile_lab",       x: 128,  y: 112, r: 42, type: "hearth", tint: "lantern" },
    { id: "vile_warroom",   x: 978,  y: 112, r: 40, type: "hearth", tint: "forge" },
    { id: "vile_smithy",    x: 962,  y: 264, r: 42, type: "hearth", tint: "forge" },
    { id: "vile_kitchen",   x: 508,  y: 420, r: 44, type: "hearth", tint: "gold" },
    { id: "vile_canteen",   x: 656,  y: 720, r: 46, type: "hearth", tint: "gold" },
    { id: "vile_trap",      x: 1208, y: 244, r: 36, type: "hearth", tint: "forge" },

    // 8 Animated CraftPix Iron Braziers (lit by Nyx across Hub & Grand Avenue!)
    { id: "vile_b1",  x: 716, y: 262, r: 28, type: "lamp", tint: "forge" },
    { id: "vile_b2",  x: 804, y: 262, r: 28, type: "lamp", tint: "forge" },
    { id: "vile_b3",  x: 696, y: 416, r: 28, type: "lamp", tint: "forge" },
    { id: "vile_b4",  x: 824, y: 416, r: 28, type: "lamp", tint: "forge" },
    { id: "vile_b5",  x: 728, y: 492, r: 26, type: "lamp", tint: "forge" },
    { id: "vile_b6",  x: 776, y: 492, r: 26, type: "lamp", tint: "forge" },
    { id: "vile_b7",  x: 728, y: 624, r: 26, type: "lamp", tint: "forge" },
    { id: "vile_b8",  x: 776, y: 624, r: 26, type: "lamp", tint: "forge" },

    // Chamber Sconces & Dormitory Hearths
    { id: "ch_apoth",  x: 304,  y: 112, r: 28, type: "window", tint: "gold" },
    { id: "ch_lib",    x: 484,  y: 112, r: 30, type: "window", tint: "gold" },
    { id: "ch_guard",  x: 1156, y: 112, r: 28, type: "window", tint: "forge" },
    { id: "ch_jail",   x: 1368, y: 128, r: 36, type: "window", tint: "forge" },
    { id: "ch_hr",     x: 526,  y: 288, r: 28, type: "window", tint: "gold" },
    { id: "ch_vault",  x: 1368, y: 296, r: 36, type: "window", tint: "gold" },
    { id: "ch_brew",   x: 344,  y: 496, r: 30, type: "window", tint: "gold" },
    { id: "ch_relic",  x: 968,  y: 496, r: 30, type: "window", tint: "gold" },
    { id: "ch_tailor", x: 920,  y: 774, r: 30, type: "window", tint: "lantern" },
    { id: "ch_dojo",   x: 1136, y: 774, r: 30, type: "window", tint: "forge" },
    { id: "ch_dormA",  x: 182,  y: 720, r: 34, type: "window", tint: "gold" },
    { id: "ch_dormB",  x: 390,  y: 720, r: 34, type: "window", tint: "gold" },
    { id: "ch_dormC",  x: 1424, y: 720, r: 34, type: "window", tint: "gold" }
];

var SHADOW_CASTERS = [];

var FIREFLY_SPOTS = [
    { x: 168, y: 340 }, { x: 760, y: 336 }, { x: 1284, y: 512 },
    { x: 736, y: 120 }, { x: 128, y: 112 }, { x: 144, y: 536 }
];

var FESTIVAL_STRINGS = [
    { x0: 696, y0: 262, x1: 824, y1: 262, sag: 10, count: 5 },
    { x0: 696, y0: 416, x1: 824, y1: 416, sag: 10, count: 5 }
];

var MIST_CONFIG = null;

var LAMPLIGHTER_ID = "nyx";
var LAMPLIGHT_ROUTE = [
    { x: 752, y: 624, dir: 3 },
    { x: 752, y: 492, dir: 3 },
    { x: 696, y: 416, dir: 3 },
    { x: 716, y: 274, dir: 3 },
    { x: 804, y: 274, dir: 3 },
    { x: 824, y: 416, dir: 3 }
];

var DELIVERY_ERRANDS = [
    {
        fromId: "pips", toId: "latch", cargo: 1,
        giveText: "☕ Fresh Earl Grey & scones for Sir Cedric in Cell #1, Latch!",
        recvText: "Lovely! He'll be delighted—very polite prisoner, that one."
    },
    {
        fromId: "nettle", toId: "zapp", cargo: 2,
        giveText: "🌿 Fresh mushroom compost & nectar for the Tesla mutagens, Zapp!",
        recvText: "EXCELLENT! This will make the specimen vat glow twice as bright!"
    },
    {
        fromId: "wisp", toId: "vexia", cargo: 2,
        giveText: "🧪 Glow-cap essence straight from the Apothecary for the Grand Cauldron!",
        recvText: "Splendid! Just the spark our Damp Socks elixir needed!"
    },
    {
        fromId: "squelch", toId: "sprocket", cargo: 4,
        giveText: "🟢 Prime bouncy slime jelly to grease the Trap Workshop springs!",
        recvText: "BOING! Now the spike pad resets 30% faster!"
    },
    {
        fromId: "crump", toId: "gribble", cargo: 1,
        giveText: "🥧 Warm mushroom scones straight from the Kitchen Bakery to HR!",
        recvText: "Bless you, Crump! Paperwork is much easier with warm scones!"
    },
    {
        fromId: "grit", toId: "cinder", cargo: 4,
        giveText: "🍺 Fresh Brimstone Root Beer from the Brewery Cellar for the Canteen!",
        recvText: "Roll it right in! The minions are going to cheer!"
    },
    {
        fromId: "bellow", toId: "clank", cargo: 3,
        giveText: "⚒️ Freshly forged steel springs from the Smithy for the Trap Bay!",
        recvText: "Top-notch tempering, Bellow! Ready for testing!"
    },
    {
        fromId: "stitch", toId: "malkor", cargo: 5,
        giveText: "🧵 Freshly dyed midnight-crimson cloak straight from the Tailor Studio!",
        recvText: "Magnificent billow! Now I look 40% more menacing!"
    },
    {
        fromId: "inkwell", toId: "malakor", cargo: 5,
        giveText: "📖 Caught the runaway Ritual Grimoire for the next summoning!",
        recvText: "Splendid! Maybe this time we won't summon a rubber chicken."
    },
    {
        fromId: "quill", toId: "vorn", cargo: 5,
        giveText: "📋 Updated Widgetwick bakery reconnaissance pins for the War Room!",
        recvText: "Aha! Step 1 of our cinnamon-pie strategy begins at dusk!"
    }
];

var HOME_LIGHT_MAP = {
    malkor: "ch_dormA", gribble: "ch_dormA", quill: "ch_dormA", pips: "ch_dormA",
    bramble: "ch_dormA", thistle: "ch_dormA", nettle: "ch_dormA", oozbert: "ch_dormA",
    gloop: "ch_dormA", crump: "ch_dormA", wisp: "ch_dormA",
    squelch: "ch_dormB", zapp: "ch_dormB", fizz: "ch_dormB", malakor: "ch_dormB",
    vesperis: "ch_dormB", cinder: "ch_dormB", tome: "ch_dormB", inkwell: "ch_dormB",
    vorn: "ch_dormB", grit: "ch_dormB", skitter: "ch_dormB",
    clank: "ch_dormC", sprocket: "ch_dormC", bellow: "ch_dormC", grimwald: "ch_dormC",
    latch: "ch_dormC", vexia: "ch_dormC", stitch: "ch_dormC", nyx: "ch_dormC",
    sable: "ch_dormC", umbra: "ch_dormC",
    rattles: "ch_relic", clatter: "ch_relic", marrow: "ch_relic"
};

var LANDMARKS = [
    {
        x: 648, y: 254, w: 52, h: 50, isBell: true,
        title: "Doomsday Gong", role: "Stronghold Signal",
        text: "🔔 BONG! All 32 minions echo 'MWAHAHAHA!' down every stone corridor!"
    },
    {
        x: 954, y: 92, w: 48, h: 32,
        title: "Evil Strategy Map", role: "War Room Table",
        text: "🗺️ Red pins mark every bakery in Widgetwick. Top objective: 'Acquire Cinnamon Pies.'"
    },
    {
        x: 1320, y: 274, w: 88, h: 52,
        title: "Lair Treasury Hoard", role: "Dead-End Vault",
        text: "💰 Guarded behind the Trap Workshop: 4,912 gold coins and a 'World's Okayest Overlord' mug."
    },
    {
        x: 1194, y: 740, w: 28, h: 58,
        title: "Evil Laugh Practice Mirror", role: "Training Dojo",
        text: "🪞 Ornate baroque mirror! Sign reads: 'Chin up, hood low, eyes glowing—now MWAHAHA!'"
    },
    {
        x: 930, y: 232, w: 48, h: 36,
        title: "Dungeon Smithy Forge", role: "Smithy & Anvil",
        text: "⚒️ Glowing coals & wrought-iron anvil—forging trap springs and dramatic cape clasps!"
    },
    {
        x: 280, y: 424, w: 128, h: 32,
        title: "Brimstone Oak Kegs", role: "Brewery Cellar",
        text: "🍺 Three heavy oak barrels aging extra-fizzy Brimstone Root Beer for the Canteen!"
    },
    {
        x: 842, y: 734, w: 156, h: 86,
        title: "Coopered Cape Dye Vats", role: "Tailor Studio",
        text: "🎨 Four iron-hooped oak vats of Midnight Crimson, Abyssal Violet, Slime Emerald & Arcane Cyan!"
    },
    {
        x: 452, y: 392, w: 88, h: 46,
        title: "Brick Bakery Oven & Stew Stove", role: "Dungeon Kitchen",
        text: "🍞 Wood-fired baking oven & simmering copper stew-pot—smells like cinnamon pies and garlic bread!"
    },
    {
        x: 942, y: 462, w: 52, h: 34,
        title: "Necromancy Bone-Assembly Table", role: "Ossuary & Bone Crypt",
        text: "💀 Instruction scroll reads: 'Step 1: Attach hip bone to thigh bone. Step 2: Add glowing eyes!'"
    },
    {
        x: 472, y: 460, w: 76, h: 32,
        title: "Kitchen Butcher Block & Counter", role: "Dungeon Kitchen",
        text: "🍲 Chopped cave-mushrooms, cheese wedges & fresh loaves prepped right above the Canteen!"
    }
];

var BELL_CONFIG = {
    x: 674, y: 278,
    title: "Doomsday Gong",
    role: "Stronghold Signal",
    lines: [
        "🔔 BONG! All 32 minions echo 'MWAHAHAHA!' down every stone corridor of the stronghold!",
        "🔔 GOOOONG! The bronze rumble rattles every skull in the Ossuary and wakes the slimes!",
        "🔔 BONG! Overlord Malkor clears his throat dramatically across all twenty-five chambers!"
    ]
};

var LATRINES = [];
var AMBIENT_BUTTERFLIES = [];
var AMBIENT_SONGBIRDS = [];
var AMBIENT_CAMPFIRES = [];

var VISITOR_ENTRY = { x: 752, y: 840 };
var VISITOR_SPOTS = [
    { x: 760, y: 404, dir: 3 },
    { x: 588, y: 774, dir: 0 },
    { x: 968, y: 504, dir: 3 }
];

// Walkable floor rects (exact match to build_labyrinth_grid in build_vilewick_world.py, in px)
var WALKABLE_RECTS = [
    [48, 64, 208, 160], [240, 64, 368, 160], [400, 64, 576, 160], [624, 64, 848, 176],
    [896, 64, 1072, 160], [1104, 64, 1216, 160], [1248, 126, 1488, 176],
    [48, 240, 288, 432], [320, 240, 432, 336], [464, 240, 592, 336], [640, 240, 880, 432],
    [928, 240, 1056, 336], [1088, 240, 1232, 352], [1264, 240, 1472, 352],
    [48, 496, 240, 592], [272, 416, 416, 576], [448, 416, 608, 576], [880, 416, 1056, 576], [1104, 432, 1472, 592],
    [48, 720, 224, 832], [256, 720, 432, 832], [464, 720, 704, 848], [832, 720, 1008, 832], [1040, 720, 1232, 832], [1264, 720, 1472, 832],
    // Corridors
    [208, 96, 240, 128], [368, 96, 400, 128], [576, 96, 624, 128], [848, 96, 896, 128], [1072, 96, 1104, 128], [1216, 128, 1248, 160],
    [112, 160, 144, 240], [512, 160, 544, 240], [720, 176, 784, 240], [976, 160, 1008, 240], [1152, 160, 1184, 240],
    [288, 272, 320, 304], [432, 272, 464, 304], [592, 288, 640, 320], [880, 288, 928, 320], [1056, 288, 1088, 320], [1232, 288, 1264, 320],
    [144, 432, 176, 496], [240, 512, 272, 544], [352, 336, 384, 416], [416, 496, 448, 528], [608, 496, 720, 528],
    [784, 496, 880, 528], [976, 336, 1008, 416], [1056, 496, 1104, 528], [1152, 352, 1184, 432],
    [720, 432, 784, 864], [96, 640, 1424, 672], [528, 576, 560, 640], [944, 576, 976, 640], [1248, 592, 1280, 640],
    [96, 672, 128, 720], [304, 672, 336, 720], [576, 672, 608, 720], [896, 672, 928, 720], [1104, 672, 1136, 720], [1312, 672, 1344, 720],
    [224, 768, 256, 800], [432, 768, 464, 800], [1232, 768, 1264, 800]
];

// Solid table, desk, cauldron, pedestal & wash-sink footprints — NOBODY walks through tables!
var TABLE_OBSTACLES = [
    [106,  66, 154,  92],   // Mad Alchemy Lab Desk
    [290,  96, 320, 122],   // Apothecary Round Table
    [432, 102, 474, 130],   // Forbidden Archives West Table
    [498, 102, 542, 130],   // Forbidden Archives East Table
    [632,  66, 660,  90],   // Sanctum West Lectern
    [800,  66, 828,  90],   // Sanctum East Lectern
    [938,  80,1022, 134],   // Evil Strategy War Room Table & Chairs
    [1136, 70,1184, 104],   // Guardhouse Desk
    [1266,138,1294, 166],   // Holding Cells Guard Post Table
    [362, 272, 390, 298],   // Botany Tool Shed Table
    [504, 262, 552, 306],   // Evil HR Desk & Chairs
    [724, 304, 796, 366],   // Grand Doom Cauldron
    [646, 254, 702, 304],   // Grand Hub Doomsday Gong
    [1308,266,1428, 344],   // Treasury Vault Relic Pedestals & Central Hoard
    [316, 482, 368, 512],   // Brewery Table & Chairs
    [470, 460, 554, 490],   // Kitchen Butcher Block & Prep Counter
    [454, 524, 486, 550],   // Kitchen Scullery Wash Sink
    [942, 462, 994, 496],   // Ossuary Bone Assembly Table
    [1016,492,1044, 518],   // Ossuary Side Table
    [122, 762, 150, 790],   // Dormitory A Center Table
    [330, 762, 358, 790],   // Dormitory B Center Table
    [1354,762,1382, 790],   // Dormitory C Center Table
    [484, 740, 576, 764],   // Canteen NW Banquet Table
    [600, 740, 692, 764],   // Canteen NE Banquet Table
    [484, 804, 576, 828],   // Canteen SW Banquet Table
    [600, 804, 692, 828],   // Canteen SE Banquet Table
    [896, 790, 944, 818]    // Tailor Studio Workbench
];

function _isInTableObstacle(x, y, pad) {
    var p = pad || 0;
    for (var i = 0; i < TABLE_OBSTACLES.length; i++) {
        var r = TABLE_OBSTACLES[i];
        if (x >= r[0] - p && x <= r[2] + p && y >= r[1] - p && y <= r[3] + p) return true;
    }
    return false;
}

function isWalkable(x, y) {
    if (_isInTableObstacle(x, y, 2)) return false;
    for (var i = 0; i < WALKABLE_RECTS.length; i++) {
        var r = WALKABLE_RECTS[i];
        if (x >= r[0] + 4 && x <= r[2] - 4 && y >= r[1] + 4 && y <= r[3] - 4) return true;
    }
    return false;
}

// =========================================================================
// COMPLETE CORRIDOR-STRICT & TABLE-STRICT 25-CHAMBER BFS ROUTER
// (ZERO WALL-CLIPPING, ZERO FENCE-CLIPPING, ZERO TABLE-WALKING!)
// =========================================================================
var NAV_NODES = {
    // Row 1: Lab <-> Apothecary <-> Archives <-> Summoning <-> War Room <-> Guardhouse <-> Holding Cells
    lab_c:       { x: 128,  y: 118, n: ["apoth_w", "lab_s"] },
    apoth_w:     { x: 268,  y: 112, n: ["lab_c", "apoth_sw"] },
    apoth_sw:    { x: 268,  y: 138, n: ["apoth_w", "apoth_se"] },
    apoth_se:    { x: 344,  y: 138, n: ["apoth_sw", "apoth_e"] },
    apoth_e:     { x: 344,  y: 112, n: ["apoth_se", "lib_w"] },
    lib_w:       { x: 422,  y: 112, n: ["apoth_e", "lib_nw", "lib_sw"] },
    lib_nw:      { x: 422,  y: 88,  n: ["lib_w", "lib_n"] },
    lib_n:       { x: 486,  y: 88,  n: ["lib_nw", "lib_ne"] },
    lib_ne:      { x: 556,  y: 88,  n: ["lib_n", "lib_e"] },
    lib_sw:      { x: 422,  y: 142, n: ["lib_w", "lib_s_in"] },
    lib_s_in:    { x: 486,  y: 142, n: ["lib_sw", "lib_se", "lib_s"] },
    lib_se:      { x: 556,  y: 142, n: ["lib_s_in", "lib_e"] },
    lib_e:       { x: 556,  y: 112, n: ["lib_ne", "lib_se", "sum_w"] },
    sum_w:       { x: 682,  y: 120, n: ["lib_e", "sum_n", "sum_s"] },
    sum_n:       { x: 736,  y: 72,  n: ["sum_w", "sum_e"] },
    sum_e:       { x: 790,  y: 120, n: ["sum_n", "sum_s", "war_w"] },
    sum_s:       { x: 752,  y: 168, n: ["sum_w", "sum_e", "sum_hub"] },
    war_w:       { x: 922,  y: 112, n: ["sum_e", "war_sw"] },
    war_sw:      { x: 922,  y: 146, n: ["war_w", "war_s_in"] },
    war_s_in:    { x: 984,  y: 146, n: ["war_sw", "war_se", "war_s"] },
    war_se:      { x: 1034, y: 146, n: ["war_s_in", "war_e"] },
    war_e:       { x: 1034, y: 112, n: ["war_se", "guard_c"] },
    guard_c:     { x: 1162, y: 126, n: ["war_e", "guard_s", "jail_door"] },
    jail_door:   { x: 1256, y: 132, n: ["guard_c", "jail_n"] },
    jail_n:      { x: 1306, y: 132, n: ["jail_door", "jail_w"] },
    jail_w:      { x: 1306, y: 146, n: ["jail_n", "jail_e"] },
    jail_e:      { x: 1416, y: 146, n: ["jail_w"] },

    // Vertical Row 1 <-> Row 2 Connectors
    lab_s:       { x: 128,  y: 200, n: ["lab_c", "plant_nw"] },
    lib_s:       { x: 528,  y: 200, n: ["lib_s_in", "hr_n"] },
    sum_hub:     { x: 752,  y: 212, n: ["sum_s", "hub_n"] },
    war_s:       { x: 992,  y: 200, n: ["war_s_in", "smith_c"] },
    guard_s:     { x: 1168, y: 200, n: ["guard_c", "trap_n"] },

    // Row 2: Plantation Perimeter <-> Botany Shed <-> HR <-> Hub <-> Smithy <-> Trap Workshop <-> Vault
    plant_nw:    { x: 128,  y: 254, n: ["lab_s", "plant_ne", "plant_w"] },
    plant_ne:    { x: 274,  y: 254, n: ["plant_nw", "bot_w", "plant_e"] },
    plant_w:     { x: 60,   y: 344, n: ["plant_nw", "plant_sw"] },
    plant_e:     { x: 274,  y: 344, n: ["plant_ne", "plant_se"] },
    plant_sw:    { x: 160,  y: 424, n: ["plant_w", "plant_se", "comp_n"] },
    plant_se:    { x: 274,  y: 424, n: ["plant_e", "plant_sw"] },
    bot_w:       { x: 342,  y: 288, n: ["plant_ne", "bot_sw"] },
    bot_sw:      { x: 342,  y: 318, n: ["bot_w", "bot_s_in"] },
    bot_s_in:    { x: 370,  y: 318, n: ["bot_sw", "bot_se", "bot_s"] },
    bot_se:      { x: 410,  y: 318, n: ["bot_s_in", "bot_e"] },
    bot_e:       { x: 410,  y: 288, n: ["bot_se", "hr_w"] },
    hr_n:        { x: 528,  y: 250, n: ["lib_s", "hr_nw", "hr_ne"] },
    hr_nw:       { x: 490,  y: 250, n: ["hr_n", "hr_w"] },
    hr_ne:       { x: 568,  y: 250, n: ["hr_n", "hr_e"] },
    hr_w:        { x: 490,  y: 292, n: ["bot_e", "hr_nw", "hr_sw"] },
    hr_sw:       { x: 490,  y: 320, n: ["hr_w", "hr_s"] },
    hr_s:        { x: 528,  y: 320, n: ["hr_sw", "hr_se"] },
    hr_se:       { x: 568,  y: 320, n: ["hr_s", "hr_e"] },
    hr_e:        { x: 568,  y: 298, n: ["hr_ne", "hr_se", "hub_nw"] },

    hub_n:       { x: 752,  y: 274, n: ["sum_hub", "hub_nw", "hub_ne"] },
    hub_nw:      { x: 708,  y: 312, n: ["hr_e", "hub_n", "hub_sw"] },
    hub_ne:      { x: 820,  y: 304, n: ["hub_n", "smith_c", "hub_se"] },
    hub_sw:      { x: 706,  y: 410, n: ["hub_nw", "hub_s"] },
    hub_se:      { x: 816,  y: 410, n: ["hub_ne", "hub_s"] },
    hub_s:       { x: 752,  y: 412, n: ["hub_sw", "hub_se", "spine_mid"] },

    smith_c:     { x: 992,  y: 296, n: ["war_s", "hub_ne", "trap_w", "smith_s"] },
    trap_n:      { x: 1168, y: 256, n: ["guard_s", "trap_w", "trap_e"] },
    trap_w:      { x: 1130, y: 334, n: ["smith_c", "trap_n", "trap_e"] },
    trap_e:      { x: 1184, y: 332, n: ["trap_n", "trap_w", "vault_w", "trap_slime"] },
    vault_w:     { x: 1296, y: 280, n: ["trap_e", "vault_nw"] },
    vault_nw:    { x: 1296, y: 262, n: ["vault_w", "vault_n"] },
    vault_n:     { x: 1368, y: 262, n: ["vault_nw", "vault_ne"] },
    vault_ne:    { x: 1432, y: 262, n: ["vault_n", "vault_e"] },
    vault_e:     { x: 1432, y: 274, n: ["vault_ne"] },

    // Row 3: Compost <-> Brewery <-> Kitchen <-> Grand Avenue <-> Ossuary <-> Slime Farm
    comp_n:      { x: 160,  y: 468, n: ["plant_sw", "comp_c"] },
    comp_c:      { x: 144,  y: 534, n: ["comp_n", "brew_s"] },
    bot_s:       { x: 368,  y: 376, n: ["bot_s_in", "brew_n"] },
    brew_n:      { x: 368,  y: 466, n: ["bot_s", "brew_ne"] },
    brew_ne:     { x: 392,  y: 466, n: ["brew_n", "brew_e"] },
    brew_s:      { x: 342,  y: 528, n: ["comp_c", "brew_se"] },
    brew_se:     { x: 392,  y: 528, n: ["brew_s", "brew_e"] },
    brew_e:      { x: 392,  y: 512, n: ["brew_ne", "brew_se", "kit_w"] },
    kit_n:       { x: 524,  y: 444, n: ["kit_ne"] },
    kit_ne:      { x: 574,  y: 444, n: ["kit_n", "kit_e"] },
    kit_w:       { x: 460,  y: 512, n: ["brew_e", "kit_c"] },
    kit_c:       { x: 524,  y: 512, n: ["kit_w", "kit_e", "kit_gal"] },
    kit_e:       { x: 574,  y: 512, n: ["kit_ne", "kit_c", "spine_mid"] },
    kit_gal:     { x: 544,  y: 604, n: ["kit_c", "gal_kit"] },

    spine_mid:   { x: 752,  y: 512, n: ["hub_s", "kit_e", "relic_w", "spine_gal"] },
    smith_s:     { x: 992,  y: 376, n: ["smith_c", "relic_n"] },
    relic_n:     { x: 996,  y: 444, n: ["smith_s", "relic_nw", "relic_e"] },
    relic_nw:    { x: 924,  y: 444, n: ["relic_n", "relic_w"] },
    relic_w:     { x: 924,  y: 512, n: ["spine_mid", "relic_nw", "relic_c"] },
    relic_c:     { x: 968,  y: 518, n: ["relic_w", "relic_e", "relic_se", "relic_gal"] },
    relic_e:     { x: 1004, y: 506, n: ["relic_n", "relic_c", "relic_se"] },
    relic_se:    { x: 1004, y: 526, n: ["relic_c", "relic_e", "relic_out"] },
    relic_out:   { x: 1054, y: 524, n: ["relic_se", "slime_w"] },
    relic_gal:   { x: 960,  y: 604, n: ["relic_c", "gal_tailor"] },

    // Fence-strict Slime Farm routing (fence box x=1144..1424, y=452..574; North Gate x=1176, South Gate x=1266!)
    trap_slime:   { x: 1168, y: 400, n: ["trap_e", "slime_gate_n"] },
    slime_nw_out: { x: 1124, y: 442, n: ["slime_w", "slime_gate_n"] },
    slime_w:      { x: 1124, y: 512, n: ["relic_out", "slime_nw_out", "slime_sw_out"] },
    slime_sw_out: { x: 1124, y: 584, n: ["slime_w", "slime_gate_s"] },
    slime_gate_n: { x: 1176, y: 444, n: ["trap_slime", "slime_nw_out", "slime_in_n"] },
    slime_in_n:   { x: 1176, y: 476, insideSlime: true, n: ["slime_gate_n", "slime_c"] },
    slime_c:      { x: 1268, y: 512, insideSlime: true, n: ["slime_in_n", "slime_e", "slime_in_s"] },
    slime_e:      { x: 1386, y: 512, insideSlime: true, n: ["slime_c"] },
    slime_in_s:   { x: 1266, y: 554, insideSlime: true, n: ["slime_c", "slime_gate_s"] },
    slime_gate_s: { x: 1266, y: 584, n: ["slime_in_s", "slime_sw_out", "slime_s"] },
    slime_s:      { x: 1264, y: 608, n: ["slime_gate_s", "gal_dormC"] },

    // Row 4: South Living Gallery (y=656) & Table-Free Perimeter Aisles in Dorms, Canteen & Tailor!
    gal_dormA:   { x: 112,  y: 656, n: ["gal_dormB", "dormA_n"] },
    gal_dormB:   { x: 320,  y: 656, n: ["gal_dormA", "gal_kit", "dormB_n"] },
    gal_kit:     { x: 544,  y: 656, n: ["gal_dormB", "kit_gal", "gal_cant"] },
    gal_cant:    { x: 592,  y: 656, n: ["gal_kit", "spine_gal", "cant_n_mid"] },
    spine_gal:   { x: 752,  y: 656, n: ["spine_mid", "gal_cant", "gal_tailor", "south_exit"] },
    south_exit:  { x: 752,  y: 840, n: ["spine_gal"] },
    gal_tailor:  { x: 912,  y: 656, n: ["spine_gal", "relic_gal", "gal_dojo", "tailor_c"] },
    gal_dojo:    { x: 1120, y: 656, n: ["gal_tailor", "gal_dormC", "dojo_c"] },
    gal_dormC:   { x: 1328, y: 656, n: ["gal_dojo", "slime_s", "dormC_n"] },

    // Dormitory A perimeter (avoids center table 122..150, 762..790)
    dormA_n:     { x: 112,  y: 748, n: ["gal_dormA", "dormA_w", "dormA_ne"] },
    dormA_ne:    { x: 184,  y: 748, n: ["dormA_n", "dormA_e"] },
    dormA_w:     { x: 102,  y: 786, n: ["dormA_n", "dormA_s"] },
    dormA_s:     { x: 140,  y: 798, n: ["dormA_w", "dormA_se"] },
    dormA_se:    { x: 184,  y: 798, n: ["dormA_s", "dormA_e"] },
    dormA_e:     { x: 184,  y: 782, n: ["dormA_ne", "dormA_se", "dormB_w"] },

    // Dormitory B perimeter (avoids center table 330..358, 762..790)
    dormB_n:     { x: 320,  y: 748, n: ["gal_dormB", "dormB_nw", "dormB_ne"] },
    dormB_nw:    { x: 304,  y: 748, n: ["dormB_n", "dormB_w"] },
    dormB_ne:    { x: 404,  y: 748, n: ["dormB_n", "dormB_e"] },
    dormB_w:     { x: 304,  y: 782, n: ["dormA_e", "dormB_nw", "dormB_sw"] },
    dormB_sw:    { x: 304,  y: 798, n: ["dormB_w", "dormB_s"] },
    dormB_s:     { x: 344,  y: 798, n: ["dormB_sw", "dormB_se"] },
    dormB_se:    { x: 404,  y: 798, n: ["dormB_s", "dormB_e"] },
    dormB_e:     { x: 404,  y: 782, n: ["dormB_ne", "dormB_se", "cant_w"] },

    // Expanded Grand Minion Canteen orthogonal aisles (ZERO clipping of NW/NE/SW/SE Banquet Tables!)
    cant_w:      { x: 474,  y: 784, n: ["dormB_e", "cant_w_n", "cant_w_s", "cant_m_w"] },
    cant_w_n:    { x: 474,  y: 734, n: ["cant_w", "cant_nw"] },
    cant_w_s:    { x: 474,  y: 836, n: ["cant_w", "cant_sw"] },
    cant_nw:     { x: 530,  y: 734, n: ["cant_w_n", "cant_n_mid"] },
    cant_n_mid:  { x: 588,  y: 734, n: ["gal_cant", "cant_nw", "cant_ne", "cant_mid"] },
    cant_ne:     { x: 644,  y: 734, n: ["cant_n_mid", "cant_e_n"] },
    cant_e_n:    { x: 696,  y: 734, n: ["cant_ne", "cant_e"] },
    cant_m_w:    { x: 530,  y: 784, n: ["cant_w", "cant_mid"] },
    cant_mid:    { x: 588,  y: 784, n: ["cant_n_mid", "cant_m_w", "cant_m_e", "cant_s_mid"] },
    cant_m_e:    { x: 644,  y: 784, n: ["cant_mid", "cant_e"] },
    cant_sw:     { x: 530,  y: 836, n: ["cant_w_s", "cant_s_mid"] },
    cant_s_mid:  { x: 588,  y: 836, n: ["cant_mid", "cant_sw", "cant_se"] },
    cant_se:     { x: 644,  y: 836, n: ["cant_s_mid", "cant_e_s"] },
    cant_e_s:    { x: 696,  y: 836, n: ["cant_se", "cant_e"] },
    cant_e:      { x: 696,  y: 784, n: ["cant_e_n", "cant_m_e", "cant_e_s"] },

    // Tailor, Dojo & Dormitory C perimeter (avoids Tailor desk 896..944, 790..818 & Dorm C table 1354..1382, 762..790)
    tailor_c:    { x: 918,  y: 766, n: ["gal_tailor"] },
    dojo_c:      { x: 1136, y: 774, n: ["gal_dojo", "dormC_w"] },
    dormC_n:     { x: 1328, y: 748, n: ["gal_dormC", "dormC_nw", "dormC_ne"] },
    dormC_nw:    { x: 1316, y: 748, n: ["dormC_n", "dormC_w"] },
    dormC_ne:    { x: 1412, y: 748, n: ["dormC_n", "dormC_e"] },
    dormC_w:     { x: 1316, y: 782, n: ["dojo_c", "dormC_nw", "dormC_sw"] },
    dormC_sw:    { x: 1316, y: 798, n: ["dormC_w", "dormC_s"] },
    dormC_s:     { x: 1368, y: 798, n: ["dormC_sw", "dormC_se"] },
    dormC_se:    { x: 1412, y: 798, n: ["dormC_s", "dormC_e"] },
    dormC_e:     { x: 1412, y: 782, n: ["dormC_ne", "dormC_se"] }
};

var NAV_KEYS = Object.keys(NAV_NODES);

function _isInsideSlimePen(px, py) {
    return px > 1144 && px < 1424 && py > 452 && py < 574;
}

function _isInsidePlantBed(px, py) {
    return px > 70 && px < 262 && py > 266 && py < 414;
}

function _segHitsRect(x1, y1, x2, y2, r) {
    // Liang-Barsky segment vs AABB intersection test
    var dx = x2 - x1, dy = y2 - y1;
    var t0 = 0.0, t1 = 1.0;
    var p = [-dx, dx, -dy, dy];
    var q = [x1 - r[0], r[2] - x1, y1 - r[1], r[3] - y1];
    for (var i = 0; i < 4; i++) {
        if (Math.abs(p[i]) < 1e-6) {
            if (q[i] < 0) return false;
        } else {
            var t = q[i] / p[i];
            if (p[i] < 0) {
                if (t > t1) return false;
                if (t > t0) t0 = t;
            } else {
                if (t < t0) return false;
                if (t < t1) t1 = t;
            }
        }
    }
    return t0 <= t1;
}

function _firstHitTable(x1, y1, x2, y2) {
    for (var i = 0; i < TABLE_OBSTACLES.length; i++) {
        if (_segHitsRect(x1, y1, x2, y2, TABLE_OBSTACLES[i])) return TABLE_OBSTACLES[i];
    }
    return null;
}

function _detourSegment(x1, y1, x2, y2, depth) {
    var hit = _firstHitTable(x1, y1, x2, y2);
    if (!hit || (depth || 0) >= 3) return [{ x: x2, y: y2 }];
    var pad = 6;
    var corners = [
        { x: hit[0] - pad, y: hit[1] - pad },
        { x: hit[2] + pad, y: hit[1] - pad },
        { x: hit[0] - pad, y: hit[3] + pad },
        { x: hit[2] + pad, y: hit[3] + pad }
    ];
    var best = null, bestScore = 1e9;
    for (var i = 0; i < corners.length; i++) {
        var c = corners[i];
        var sc = Math.hypot(c.x - x1, c.y - y1) + Math.hypot(x2 - c.x, y2 - c.y);
        if (!isWalkable(c.x, c.y)) sc += 500;
        if (_firstHitTable(x1, y1, c.x, c.y)) sc += 250;
        if (_firstHitTable(c.x, c.y, x2, y2)) sc += 250;
        if (sc < bestScore) { bestScore = sc; best = c; }
    }
    if (!best) return [{ x: x2, y: y2 }];
    var a = _detourSegment(x1, y1, best.x, best.y, (depth || 0) + 1);
    var b = _detourSegment(best.x, best.y, x2, y2, (depth || 0) + 1);
    return a.concat(b);
}

function _nearestNode(px, py) {
    var inSlime = _isInsideSlimePen(px, py);
    var best = NAV_KEYS[0];
    var bestD = 1e9;
    for (var i = 0; i < NAV_KEYS.length; i++) {
        var k = NAV_KEYS[i];
        var nd = NAV_NODES[k];
        // Never snap across the wooden slime corral fence!
        if (!!nd.insideSlime !== inSlime) continue;
        var d = Math.hypot(nd.x - px, nd.y - py);
        // Strongly prefer a node with direct table-free line of sight!
        if (_firstHitTable(px, py, nd.x, nd.y)) d += 120;
        if (d < bestD) { bestD = d; best = k; }
    }
    return best;
}

// Supports BOTH getPath(sx, sy, ex, ey) AND getPath(ptA, ptB) — NEVER cuts through fences, plant beds, or tables!
function getPath(a, b, ex, ey) {
    var sx, sy, gx, gy;
    if (typeof a === "object" && a !== null && typeof b === "object" && b !== null) {
        sx = a.x; sy = a.y; gx = b.x; gy = b.y;
    } else {
        sx = a; sy = b; gx = ex; gy = ey;
    }
    if (isNaN(sx) || isNaN(sy) || isNaN(gx) || isNaN(gy)) {
        return [];
    }
    var sameSlimeSide = (_isInsideSlimePen(sx, sy) === _isInsideSlimePen(gx, gy));
    var midX = (sx + gx) * 0.5, midY = (sy + gy) * 0.5;
    if (Math.hypot(sx - gx, sy - gy) < 46 && sameSlimeSide && !_isInsidePlantBed(midX, midY) && !_firstHitTable(sx, sy, gx, gy)) {
        return [{ x: gx, y: gy }];
    }
    var start = _nearestNode(sx, sy);
    var goal = _nearestNode(gx, gy);
    var raw = [];
    if (start === goal && sameSlimeSide) {
        raw = [{ x: gx, y: gy }];
    } else {
        var queue = [start];
        var prev = {};
        prev[start] = null;
        while (queue.length > 0) {
            var cur = queue.shift();
            if (cur === goal) break;
            var nbrs = NAV_NODES[cur].n;
            for (var i = 0; i < nbrs.length; i++) {
                var nx = nbrs[i];
                if (prev[nx] === undefined) {
                    prev[nx] = cur;
                    queue.push(nx);
                }
            }
        }
        var step = goal;
        while (step !== null && step !== undefined) {
            raw.unshift({ x: NAV_NODES[step].x, y: NAV_NODES[step].y });
            step = prev[step];
        }
        raw.push({ x: gx, y: gy });
    }
    // Enforce table-free detouring across every leg of the resulting polyline!
    var out = [];
    var cx = sx, cy = sy;
    for (var j = 0; j < raw.length; j++) {
        var seg = _detourSegment(cx, cy, raw[j].x, raw[j].y, 0);
        for (var s = 0; s < seg.length; s++) out.push(seg[s]);
        cx = raw[j].x; cy = raw[j].y;
    }
    return out;
}

var DIALOGUE_POOL = [
    ["What did the Grand Summoning conjure today?", "A tiny duck wearing a gold crown. He's now head of snacks.", "Honestly? Morale's never been higher."],
    ["Did Chompers try to eat your boots again?", "Just a friendly nibble! Stitch already patched my cloak."],
    ["How's the slime farm holding up?", "Fourteen slimes loving the new moss nests and pellet troughs.", "Wait—wasn't there thirteen yesterday?"],
    ["Did you see Zapp's Tesla coil spark earlier?", "Yeah, turned my hood static-fluffy for twenty minutes.", "At least it keeps the corridors well-lit."],
    ["How's Sir Cedric doing in Holding Cell #1?", "Super polite! Asked for chamomile tea and a bookmark.", "Best prisoner we've ever had, honestly."],
    ["Did Inkwell catch that runaway Grimoire yet?", "Not yet—it's still flapping laps around the Archives."],
    ["What's Crump baking in the Kitchen?", "Warm garlic scones and mushroom stew—smells incredible down the hall.", "Alright, wrapping up my shift early."],
    ["Tried Grit's new Brimstone Root Beer?", "Extra fizzy! Almost blew my hood off in the Canteen."],
    ["Did Evil HR approve our dental plan yet?", "Still under 'sinister review'—which means yes, next Tuesday.", "Nice. My molars appreciate the dark bureaucracy."],
    ["Wait, did someone put neon-pink dye in the cloak vat again?", "Don't look at me! Though honestly, it really pops in torchlight."],
    ["Are the skeletons playing cards in the Canteen again tonight?", "Yeah, Rattles is up forty buttons and a slightly chipped femur.", "Never bet against someone with a permanent poker face."],
    ["How's the Overlord's mood today?", "Surprisingly chill! Gave two thumbs-up during the morning inspection.", "Must've had his dark-roast espresso on time."],
    ["Did you check the trapdoor hinges by the Vault?", "Oiled 'em twice—smooth as butter, zero ominous squeaking.", "Wait, isn't an ominous squeak part of the brand?"],
    ["Who left a bucket of glowing moss in the War Room?", "Botany says it's 'tactical ambiance.' Overlord seemed into it."],
    ["Long shift down in the corridors?", "Not bad, honestly. Half the work is just looking menacing while sweeping."],
    ["Smell that? Think Crump burned the doom-croissants?", "Nah, that's just Zapp soldering a backup coffee-warmer.", "Thank goodness—I was counting on those croissants."],
    ["Anyone seen the Doom-Kitten?", "Last I saw, she was napping right on top of the Evil Blueprints.", "Guess the conquest of the surface world can wait ten minutes."],
    ["Think the surface villages know we're down here?", "Probably, yeah—we keep ordering apples and sourdough from Widgetwick.", "Fair point. Hard to stay mysterious when you tip well."],
    ["You heading to the Canteen after this?", "Definitely. Heard there's spiced root beer and garlic knots.", "Save me a seat by the cauldron!"],
    ["Did Marrow really misplace his left kneecap again?", "Found it in the compost cellar—he was very relieved."]
];

function getDialogue(vAOrId, vBOrId, ctx) {
    var idA = (typeof vAOrId === "string") ? vAOrId : (vAOrId && vAOrId.id ? vAOrId.id : "");
    var idB = (typeof vBOrId === "string") ? vBOrId : (vBOrId && vBOrId.id ? vBOrId.id : "");
    if (!idA || !idB || idA === "vagrant" || idB === "vagrant") return null;
    var pair = DIALOGUE_POOL[Math.floor(Math.random() * DIALOGUE_POOL.length)];
    var out = [
        { speakerId: idA, text: pair[0] },
        { speakerId: idB, text: pair[1] }
    ];
    if (pair.length >= 3) {
        out.push({ speakerId: idA, text: pair[2] });
    }
    return out;
}
