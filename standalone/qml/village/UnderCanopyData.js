// UnderCanopyData.js - The Under-Canopy (Shared 3-Race Sunlit Forest-Floor Sanctuary)
// 21 child-sized villagers (7 Mycelin · 7 Felynes · 7 Goblins), 14 open-roof dollhouse
// buildings, 3 fallen hollow-log bridges, organic stepping-stone trail graph & cross-race dialogues.
.pragma library
.import "VillageConfig.js" as Config

var VILLAGERS = [
    // ── 7 MYCELIN (NW Quarter · Bramblecap Glade) ────────────────────────────
    {
        id: "bramble",
        name: "Bramble",
        role: "Mycelin Elder",
        race: "mycelin",
        sprite: Config.assetUrl("mycelin_bramble.png"),
        home: { x: 204, y: 234 },
        bed:  { x: 180, y: 212 },
        work: { x: 768, y: 410 },
        hall: { x: 734, y: 432 },
        workSpots: [
            { x: 768, y: 410, dir: 0 },  // Greeting all three races at the Great Kettle Plaza
            { x: 805, y: 232, dir: 0 },  // Checking Owlet mail at the Crossroads Pavilion
            { x: 215, y: 232, dir: 0 },  // Reading spore-scrolls in Elder's Hollow-Stump
            { x: 805, y: 122, dir: 3 },  // Watching the Northern Old-Root Archway
            { x: 340, y: 392, dir: 3 }   // Inspecting the glowing NW Spore-Garden
        ],
        thoughts: [
            "May your cap stay damp and your kettle stay warm.",
            "Mycelin, Felynes, and Goblins sharing one soup pot warms these old roots.",
            "The northern valleys feel wide and open compared to our sheltered root-trails.",
            "Elder Grumble traded me three brass buttons for dried chanterelle spice."
        ]
    },
    {
        id: "pipmew",
        name: "Pip-Mew",
        role: "Mycelin Kettle-Chef",
        race: "mycelin",
        sprite: Config.assetUrl("mycelin_pipmew.png"),
        actionSprite: Config.assetUrl("mycelin_pipmew_ladle.png"),
        home: { x: 564, y: 234 },
        bed:  { x: 544, y: 214 },
        work: { x: 744, y: 462 },
        hall: { x: 744, y: 462 },
        workSpots: [
            { x: 744, y: 462, dir: 2 },  // Stirring the Great Kettle Plaza copper cauldron!
            { x: 794, y: 462, dir: 1 },  // Tasting stew from the east side of the cauldron
            { x: 575, y: 232, dir: 3 },  // Preparing chanterelle broth in Chef's Toadstool
            { x: 1085, y: 242, dir: 3 }  // Swapping soup recipes with Bento in the Canteen
        ],
        thoughts: [
            "One more pinch of wild thyme and the kettle stew is right where it needs to be.",
            "Bento's grilled river fish with my chanterelle broth is hard to beat.",
            "Skillet tossed hot peppers in the cauldron again. Actually turned out great.",
            "Stirring a cauldron twice your height is a real arm workout."
        ]
    },
    {
        id: "glimmer",
        name: "Glimmer",
        role: "Spore-Alchemist",
        race: "mycelin",
        sprite: Config.assetUrl("mycelin_glimmer.png"),
        actionSprite: Config.assetUrl("mycelin_glimmer_alchemy.png"),
        home: { x: 400, y: 220 },
        bed:  { x: 368, y: 198 },
        work: { x: 422, y: 226 },
        hall: { x: 716, y: 492 },
        workSpots: [
            { x: 422, y: 226, dir: 3 },  // Brewing glowing cyan spore-vials in Glowcap Apothecary
            { x: 392, y: 355, dir: 1 },  // Harvesting twilight glow-spores beside the Spore-Garden
            { x: 195, y: 590, dir: 3 },  // Visiting Fizz's Bubbling Burrow for alchemy notes
            { x: 1310, y: 232, dir: 3 }  // Sampling mint-spore tea with Chai at Bell Parlour
        ],
        thoughts: [
            "My cap glows brightest right before twilight settles in.",
            "Fizz and I brewed a batch of lantern oil that lasts all night.",
            "A single drop of dew-nectar keeps the trail lanterns lit until dawn.",
            "Oops. Sneezed a cloud of blue spores right across the counter."
        ]
    },
    {
        id: "sprocket",
        name: "Sprocket",
        role: "Mycelin Root-Tinker",
        race: "mycelin",
        sprite: Config.assetUrl("mycelin_sprocket.png"),
        actionSprite: Config.assetUrl("mycelin_sprocket_tinker.png"),
        home: { x: 226, y: 234 },
        bed:  { x: 248, y: 212 },
        work: { x: 454, y: 588 },
        hall: { x: 816, y: 496 },
        workSpots: [
            { x: 454, y: 588, dir: 3 },  // Tinkering alongside Cog & Flint at Waterwheel Forge
            { x: 486, y: 598, dir: 2 },  // Tuning the creek waterwheel spokes
            { x: 300, y: 486, dir: 0 },  // Checking moss-pegs on West Moss-Log Bridge
            { x: 605, y: 606, dir: 2 }   // Inspecting Kettle Hollow-Log Bridge
        ],
        thoughts: [
            "Cog builds it fast, Flint builds it strong, and I bolt on the acorn pulleys.",
            "Good brass goggles keep sawdust and stray spores out of your whiskers.",
            "That hollow-log bridge holds two Moss-Snails and a Pack-Boar at once.",
            "Found a forged iron spike along the north road. Makes a fine door-latch."
        ]
    },
    {
        id: "nibble",
        name: "Nibble",
        role: "Lantern-Scout",
        race: "mycelin",
        sprite: Config.assetUrl("mycelin_nibble.png"),
        actionSprite: Config.assetUrl("mycelin_nibble_lantern.png"),
        isLanternKeeper: true,
        home: { x: 586, y: 234 },
        bed:  { x: 604, y: 214 },
        work: { x: 300, y: 440 },
        hall: { x: 768, y: 518 },
        workSpots: [
            { x: 300, y: 440, dir: 0 },  // Guarding West Moss-Log Bridge with brass lantern
            { x: 805, y: 126, dir: 3 },  // Scouting the Northern Old-Root Archway
            { x: 660, y: 416, dir: 2 },  // Trimming trail spore-lanterns near Great Kettle Plaza
            { x: 1042, y: 662, dir: 2 }  // Checking the SE Lily-Pad Creek trail
        ],
        thoughts: [
            "Sniffed out three truffles under the north oak roots before breakfast.",
            "When dusk falls, I walk the stepping stones lighting every spore-lantern.",
            "Miso, Pippin, and I make the fastest scout patrol in the woods.",
            "Moths always follow my brass lamp across the hollow-log bridges."
        ]
    },
    {
        id: "puffkin",
        name: "Puffkin",
        role: "Spore-Gardener",
        race: "mycelin",
        sprite: Config.assetUrl("mycelin_puffkin.png"),
        actionSprite: Config.assetUrl("mycelin_puffkin_water.png"),
        home: { x: 164, y: 374 },
        bed:  { x: 146, y: 356 },
        work: { x: 392, y: 364 },
        hall: { x: 718, y: 440 },
        workSpots: [
            { x: 392, y: 364, dir: 1 },  // Watering glowing mushrooms in the NW Spore-Garden!
            { x: 1358, y: 714, dir: 3 }, // Tending sweet woodland berries in the SE Berry Patch
            { x: 1225, y: 745, dir: 3 }, // Checking seedlings inside the SE Berry Greenhouse
            { x: 175, y: 374, dir: 0 }   // Sorting spore-seed baskets in Cloudcap Den
        ],
        thoughts: [
            "Fresh creek dew keeps the glowcaps happy.",
            "My cap puffs a bit of dust whenever a new sprout opens.",
            "The berry greenhouse smells like strawberries, clover, and wet dirt.",
            "Careful, little snail. Leave the golden chanterelles alone."
        ]
    },
    {
        id: "inky",
        name: "Inky",
        role: "Under-Canopy Scribe",
        race: "mycelin",
        sprite: Config.assetUrl("mycelin_inky.png"),
        home: { x: 186, y: 374 },
        bed:  { x: 204, y: 356 },
        work: { x: 784, y: 232 },
        hall: { x: 822, y: 438 },
        workSpots: [
            { x: 784, y: 232, dir: 3 },  // Logging Delivery Owlet letters at Crossroads Pavilion
            { x: 215, y: 234, dir: 3 },  // Archiving star-maps in Elder's Hollow-Stump
            { x: 195, y: 748, dir: 3 },  // Counting shiny buttons with Grumble at Shiny Bazaar
            { x: 768, y: 416, dir: 0 }   // Sketching villagers at Great Kettle Plaza
        ],
        thoughts: [
            "Inkcap folk never run out of ink for charting root trails.",
            "Another parcel came in from Widgetwick. They sent cinnamon rolls.",
            "Whenever the elves play music up north, the creek carries it right down here.",
            "Trying to collect recipes from all three quarters in one book."
        ]
    },

    // ── 7 FELYNES (NE Quarter · Meowstead Terrace) ───────────────────────────
    {
        id: "bento",
        name: "Bento",
        role: "Felyne Canteen Chef",
        race: "felyne",
        sprite: Config.assetUrl("felyne_bento.png"),
        actionSprite: Config.assetUrl("felyne_bento_ladle.png"),
        home: { x: 1085, y: 242 },
        bed:  { x: 1034, y: 212 },
        work: { x: 794, y: 462 },
        hall: { x: 794, y: 462 },
        workSpots: [
            { x: 794, y: 462, dir: 1 },  // Stirring the Great Kettle Plaza soup cauldron!
            { x: 1085, y: 232, dir: 3 }, // Baking fish pies at the Palico Canteen brick oven
            { x: 1225, y: 282, dir: 3 }, // Checking the salted fish on the drying rack
            { x: 415, y: 750, dir: 3 }   // Tasting spicy stir-fry with Skillet in Scrapwick
        ],
        thoughts: [
            "Order up. Fresh fish skewers and mushroom stew.",
            "Nothing beats cooking beside Pip-Mew and Skillet.",
            "A well-fed village is a happy village. Seconds for everyone.",
            "Keep your snout off the fish rack, little piglet. Dinner's in ten minutes."
        ]
    },
    {
        id: "miso",
        name: "Miso",
        role: "Felyne Guild Scout",
        race: "felyne",
        sprite: Config.assetUrl("felyne_miso.png"),
        actionSprite: Config.assetUrl("felyne_miso_lantern.png"),
        home: { x: 1348, y: 390 },
        bed:  { x: 1328, y: 368 },
        work: { x: 1248, y: 444 },
        hall: { x: 822, y: 492 },
        workSpots: [
            { x: 1248, y: 444, dir: 0 }, // Watching the Meowstead stepping-stone alley
            { x: 965, y: 628, dir: 1 },  // Patrolling across Lily Hollow-Log Bridge
            { x: 805, y: 124, dir: 3 },  // Checking trails past the Northern Old-Root Archway
            { x: 1360, y: 390, dir: 3 }  // Updating woodland trail maps in Scout's Roost
        ],
        thoughts: [
            "I can hear an acorn drop from half a meadow away.",
            "Basket's already full of blackberries and sweet clover.",
            "Pippin showed me a goblin shortcut right under the west roots.",
            "Good lantern keeps every stepping stone clear after dark."
        ]
    },
    {
        id: "nyx",
        name: "Nyx",
        role: "Melynx Bell-Merchant",
        race: "felyne",
        sprite: Config.assetUrl("felyne_nyx.png"),
        home: { x: 1298, y: 234 },
        bed:  { x: 1276, y: 206 },
        work: { x: 826, y: 234 },
        hall: { x: 768, y: 408 },
        workSpots: [
            { x: 826, y: 234, dir: 0 },  // Running the Crossroads Market & Mail Pavilion
            { x: 1310, y: 232, dir: 0 }, // Polishing brass bells in Bell Parlour
            { x: 195, y: 748, dir: 0 },  // Haggling shiny buttons at Goblin Shiny Bazaar!
            { x: 768, y: 408, dir: 0 }   // Trading ribbons & bells at Great Kettle Plaza
        ],
        thoughts: [
            "Brass bells and silk neckerchiefs, fair prices all day.",
            "A goblin just traded me my own coin back for two pickles.",
            "No pilfering today. Strictly honest button-for-bell bartering.",
            "Chai's honey-mint tea brings customers from all three quarters."
        ]
    },
    {
        id: "chai",
        name: "Chai",
        role: "Siamese Tea-Herbalist",
        race: "felyne",
        sprite: Config.assetUrl("felyne_chai.png"),
        home: { x: 1322, y: 234 },
        bed:  { x: 1340, y: 206 },
        work: { x: 1225, y: 745 },
        hall: { x: 718, y: 492 },
        workSpots: [
            { x: 1310, y: 234, dir: 3 }, // Steeping fragrant woodland tea in Bell Parlour
            { x: 1225, y: 745, dir: 3 }, // Harvesting chamomile in SE Berry Greenhouse
            { x: 400, y: 222, dir: 3 },  // Comparing dried herbs with Glimmer in NW Glade
            { x: 718, y: 492, dir: 2 }   // Serving warm tea mugs at the button tables
        ],
        thoughts: [
            "A cup of chamomile and honey calms even the busiest goblin.",
            "Glimmer's glowcap petals give evening tea a nice teal tint.",
            "Hard to beat a sunlit nap on the cedar terrace after steeping a pot.",
            "Puffkin keeps the greenhouse blooming all year."
        ]
    },
    {
        id: "flint",
        name: "Flint",
        role: "Lynx Hearth-Smith",
        race: "felyne",
        sprite: Config.assetUrl("felyne_flint.png"),
        actionSprite: Config.assetUrl("felyne_flint_hammer.png"),
        home: { x: 1122, y: 406 },
        bed:  { x: 1100, y: 382 },
        work: { x: 412, y: 592 },
        hall: { x: 822, y: 440 },
        workSpots: [
            { x: 412, y: 592, dir: 3 },  // Hammering copper ladles & bells at Waterwheel Forge!
            { x: 468, y: 592, dir: 1 },  // Forging kettle brackets alongside Cog & Clank
            { x: 1135, y: 406, dir: 3 }, // Sketching bell-molds in Hearth-Smith Lodge
            { x: 768, y: 518, dir: 3 }   // Admiring the burnished Great Kettle copper pot
        ],
        thoughts: [
            "Hammering copper kettles with Cog and Clank. Those goblins know their gears.",
            "Goggles down, ears back. Forge sparks don't wait for anyone.",
            "Patched the Great Kettle's rim this morning. Not a single leak left.",
            "My whiskers can tell the heat of a forge from three paces."
        ]
    },
    {
        id: "barley",
        name: "Barley",
        role: "Tabby Creek Angler",
        race: "felyne",
        sprite: Config.assetUrl("felyne_barley.png"),
        actionSprite: Config.assetUrl("felyne_barley_fish.png"),
        home: { x: 1372, y: 390 },
        bed:  { x: 1388, y: 368 },
        work: { x: 1062, y: 616 },
        hall: { x: 718, y: 440 },
        workSpots: [
            { x: 1062, y: 616, dir: 3 }, // Casting bamboo rod off the Lily-Pad Fishing Pier!
            { x: 1225, y: 282, dir: 3 }, // Hanging fresh trout on the Canteen fish rack
            { x: 965, y: 628, dir: 0 },  // Spotting silver minnows from Lily Hollow-Log Bridge
            { x: 1085, y: 244, dir: 3 }  // Delivering the morning catch to Bento's Canteen
        ],
        thoughts: [
            "Quiet now. The minnows are biting under that big lily pad.",
            "Twig swears mud-bait works better, so we've got a wager going.",
            "Sun on my hat, breeze on my whiskers. Best fishing dock around.",
            "Pulled up a trout nearly half as big as me yesterday."
        ]
    },
    {
        id: "clover_f",
        name: "Clover",
        role: "Snow-Cat Bard",
        race: "felyne",
        sprite: Config.assetUrl("felyne_clover.png"),
        actionSprite: Config.assetUrl("felyne_clover_lute.png"),
        home: { x: 1148, y: 406 },
        bed:  { x: 1166, y: 382 },
        work: { x: 768, y: 516 },
        hall: { x: 768, y: 516 },
        workSpots: [
            { x: 768, y: 516, dir: 3 },  // Strumming carved cedar lute at Great Kettle Plaza!
            { x: 1135, y: 408, dir: 0 }, // Tuning strings inside Hearth-Smith & Bard Lodge
            { x: 805, y: 284, dir: 0 },  // Welcoming visitors at Crossroads Pavilion
            { x: 300, y: 486, dir: 2 }   // Playing a creekside ballad on West Moss-Log Bridge
        ],
        thoughts: [
            "Working on 'The Ballad of Three Little Quarters' by the soup pot.",
            "Even the piglets wiggle their tails when I play a jig.",
            "My bell keeps steady time while I play the lute.",
            "Firelight concert at the plaza tonight. Everyone's welcome."
        ]
    },

    // ── 7 GOBLINS (SW Quarter · Scrapwick Burrow) ────────────────────────────
    {
        id: "cog",
        name: "Cog",
        role: "Goblin Scrap-Tinkerer",
        race: "goblin",
        sprite: Config.assetUrl("goblin_cog.png"),
        actionSprite: Config.assetUrl("goblin_cog_wrench.png"),
        home: { x: 432, y: 590 },
        bed:  { x: 410, y: 568 },
        work: { x: 476, y: 596 },
        hall: { x: 818, y: 496 },
        workSpots: [
            { x: 476, y: 596, dir: 2 },  // Wrenching gears at the Waterwheel Scrap-Forge!
            { x: 445, y: 639, dir: 3 },  // Checking scrap bolts outside the Forge
            { x: 605, y: 606, dir: 2 },  // Tightening rope clamps on Kettle Hollow-Log Bridge
            { x: 195, y: 748, dir: 3 }   // Picking shiny springs at Grumble's Shiny Bazaar
        ],
        thoughts: [
            "One twist of the wrench and that waterwheel hums right along.",
            "Nothing's really junk. Just an invention missing two brass bolts.",
            "Flint and Sprocket are the best workshop crew you could ask for.",
            "My ear-ring jingles whenever a gear is about to slip. Handy."
        ]
    },
    {
        id: "pippin",
        name: "Pippin",
        role: "Goblin Button-Scout",
        race: "goblin",
        sprite: Config.assetUrl("goblin_pippin.png"),
        actionSprite: Config.assetUrl("goblin_pippin_lantern.png"),
        home: { x: 208, y: 748 },
        bed:  { x: 226, y: 726 },
        work: { x: 300, y: 635 },
        hall: { x: 718, y: 496 },
        workSpots: [
            { x: 300, y: 635, dir: 0 },  // Patrolling Scrapwick crossroads with warm lantern
            { x: 195, y: 790, dir: 0 },  // Showing off shiny button finds at Shiny Bazaar
            { x: 805, y: 124, dir: 3 },  // Scouting north roots for scouting shiny brass buttons!
            { x: 1365, y: 718, dir: 1 }  // Trading trinkets near the SE Berry Patch
        ],
        thoughts: [
            "Found a mother-of-pearl button under a fern this morning.",
            "My hood keeps the dew off and my ears still catch every sound.",
            "Nibble and Miso showed me where the best raspberries grow.",
            "Wait till Grumble sees the brass thimble I hauled back."
        ]
    },
    {
        id: "fizz",
        name: "Fizz",
        role: "Goblin Brewmaster",
        race: "goblin",
        sprite: Config.assetUrl("goblin_fizz.png"),
        actionSprite: Config.assetUrl("goblin_fizz_flask.png"),
        home: { x: 195, y: 588 },
        bed:  { x: 162, y: 566 },
        work: { x: 214, y: 590 },
        hall: { x: 822, y: 440 },
        workSpots: [
            { x: 214, y: 590, dir: 3 },  // Swirling bubbling emerald flasks in Fizz's Burrow!
            { x: 400, y: 222, dir: 3 },  // Co-brewing glow-tonics with Glimmer in NW Glade
            { x: 1225, y: 745, dir: 3 }, // Picking tangy fizz-berries in SE Greenhouse
            { x: 768, y: 416, dir: 0 }   // Handing out fizzy apple cider at Great Kettle Plaza
        ],
        thoughts: [
            "Don't worry, the green smoke just smells like mint and apples.",
            "Mixed Glimmer's blue spores with fizz-root. Makes bright lantern oil.",
            "My hair always stands up after a good brewing session.",
            "One sip of Sparkle-Fizz Cider and you'll jump clean over a log."
        ]
    },
    {
        id: "skillet",
        name: "Skillet",
        role: "Goblin Camp-Cook",
        race: "goblin",
        sprite: Config.assetUrl("goblin_skillet.png"),
        actionSprite: Config.assetUrl("goblin_skillet_pan.png"),
        home: { x: 402, y: 748 },
        bed:  { x: 382, y: 726 },
        work: { x: 768, y: 492 },
        hall: { x: 768, y: 492 },
        workSpots: [
            { x: 768, y: 492, dir: 3 },  // Sizzling crispy root-fritters at Great Kettle Plaza!
            { x: 415, y: 748, dir: 3 },  // Frying wild-garlic mushrooms in Skillet's Mound
            { x: 1085, y: 242, dir: 3 }, // Comparing spice jars with Bento at the Canteen
            { x: 575, y: 234, dir: 3 }   // Dropping off toasted acorns at Pip-Mew's Toadstool
        ],
        thoughts: [
            "Garlic-toadstool fritters hot off the iron skillet.",
            "Bento has the knife skills, Pip-Mew has the broth, and I bring the crunch.",
            "Nothing beats bare feet on warm stone while flipping pancakes.",
            "Hey, boar. Stay off the spice rack, you already had three turnips."
        ]
    },
    {
        id: "grumble",
        name: "Grumble",
        role: "Hoard-Elder",
        race: "goblin",
        sprite: Config.assetUrl("goblin_grumble.png"),
        home: { x: 182, y: 748 },
        bed:  { x: 162, y: 726 },
        work: { x: 195, y: 748 },
        hall: { x: 718, y: 438 },
        workSpots: [
            { x: 195, y: 748, dir: 0 },  // Appraising shiny buttons at the Shiny Bazaar
            { x: 805, y: 232, dir: 0 },  // Trading stories with Elder Bramble at Crossroads Pavilion
            { x: 718, y: 438, dir: 2 },  // Holding court at the Great Kettle button tables
            { x: 1310, y: 232, dir: 0 }  // Checking brass bell prices with Nyx
        ],
        thoughts: [
            "Hmph. Four holes, good shine. Worth two bowls of stew.",
            "Bramble and I remember when this whole clearing was just one stump.",
            "A hoard isn't for hiding. It's for trading with good neighbors.",
            "Keep your spectacles tight. Every shiny pebble tells a story."
        ]
    },
    {
        id: "clank",
        name: "Clank",
        role: "Goblin Salvage Forger",
        race: "goblin",
        sprite: Config.assetUrl("goblin_clank.png"),
        actionSprite: Config.assetUrl("goblin_clank_hammer.png"),
        home: { x: 458, y: 590 },
        bed:  { x: 478, y: 568 },
        work: { x: 434, y: 606 },
        hall: { x: 818, y: 442 },
        workSpots: [
            { x: 434, y: 606, dir: 3 },  // Pounding salvaged copper at Waterwheel Scrap-Forge!
            { x: 486, y: 639, dir: 2 },  // Hauling iron scraps off the bridge trail
            { x: 768, y: 492, dir: 3 },  // Checking the Great Kettle iron tripod legs
            { x: 1135, y: 406, dir: 3 }  // Borrowing extra rivets from Flint's Lodge
        ],
        thoughts: [
            "Best helmet in the forest? A cast-iron soup pot.",
            "Flint taught me how to temper brass bells so they ring clear across the creek.",
            "If a bolt won't fit, tap it twice with a bigger hammer. Works every time.",
            "My boar can haul a whole barrow of copper hinges."
        ]
    },
    {
        id: "twig",
        name: "Twig",
        role: "Goblin Bog-Angler",
        race: "goblin",
        sprite: Config.assetUrl("goblin_twig.png"),
        actionSprite: Config.assetUrl("goblin_twig_fish.png"),
        home: { x: 428, y: 748 },
        bed:  { x: 448, y: 726 },
        work: { x: 1080, y: 616 },
        hall: { x: 768, y: 518 },
        workSpots: [
            { x: 1080, y: 616, dir: 3 }, // Casting crooked salvage fishing rod at Angler's Dock!
            { x: 605, y: 606, dir: 0 },  // Watching creek crayfish from Kettle Hollow-Log Bridge
            { x: 300, y: 486, dir: 1 },  // Checking minnow traps beside West Moss-Log Bridge
            { x: 415, y: 748, dir: 3 }   // Dropping fresh creek fish into Skillet's pan
        ],
        thoughts: [
            "Caught a river boot and two creek perch today.",
            "Barley uses silk line, I use spider-twine and a bent pin. Tied three to three.",
            "The lily pads bounce whenever a big frog hops under the dock.",
            "Nothing calmer than dangling your feet over cool water."
        ]
    },
    {
        id: "peapod",
        name: "Peapod",
        role: "Spore-Sprout",
        race: "mycelin",
        isChild: true,
        sprite: Config.assetUrl("mycelin_peapod.png"),
        home: { x: 215, y: 234 },
        bed:  { x: 196, y: 222 },
        work: { x: 476, y: 342 },
        hall: { x: 734, y: 422 },
        shelter: { x: 215, y: 234, dir: 0 },
        workSpots: [
            { x: 476, y: 342, dir: 0 }, // Bramblecap Fairy Ring
            { x: 768, y: 496, dir: 3 }, // Great Kettle Plaza
            { x: 340, y: 356, dir: 2 }  // Spore-Garden
        ],
        thoughts: [
            "Playing tag around the Great Kettle with Pip and Sprout!",
            "Elder Bramble says my mushroom cap will double by next autumn.",
            "Bet I can count twenty glowing spores before bedtime."
        ]
    },
    {
        id: "pip_kit",
        name: "Pip",
        role: "Bell-Kit",
        race: "felyne",
        isChild: true,
        sprite: Config.assetUrl("felyne_pip.png"),
        home: { x: 1020, y: 236 },
        bed:  { x: 1004, y: 224 },
        work: { x: 768, y: 496 },
        hall: { x: 802, y: 422 },
        shelter: { x: 1020, y: 236, dir: 0 },
        workSpots: [
            { x: 768, y: 496, dir: 3 }, // Great Kettle Plaza
            { x: 592, y: 368, dir: 0 }, // Jam Stall
            { x: 1070, y: 622, dir: 2 } // Angler's Dock
        ],
        thoughts: [
            "Chasing firefly sparks under the hollow-log bridge!",
            "Nyx lets me ring the brass shop bell whenever customers smile.",
            "Mew! Snuck a sweet root-fritter crumb from Bento's tray."
        ]
    },
    {
        id: "sprout",
        name: "Sprout",
        role: "Button-Runner",
        race: "goblin",
        isChild: true,
        sprite: Config.assetUrl("goblin_sprout.png"),
        home: { x: 300, y: 635 },
        bed:  { x: 282, y: 624 },
        work: { x: 686, y: 578 },
        hall: { x: 718, y: 496 },
        shelter: { x: 300, y: 635, dir: 0 },
        workSpots: [
            { x: 686, y: 578, dir: 0 }, // Shiny Button Stall
            { x: 476, y: 342, dir: 0 }, // Fairy Ring
            { x: 768, y: 496, dir: 3 }  // Great Kettle Plaza
        ],
        thoughts: [
            "Found three shiny brass buttons by the mine track!",
            "Racing Peapod and Pip across the mossy log bridge!",
            "Grumble says I can polish the big hearth ladle next week."
        ]
    },
    {
        id: "vagrant",
        name: "Vagrant",
        role: "Wandering Traveler",
        neverSleeps: true,
        race: "human",
        sprite: Config.assetUrl("villager_vagrant.png"),
        home: { x: 768, y: 496 },
        bed:  { x: 768, y: 496 },
        work: { x: 768, y: 496 },
        hall: { x: 768, y: 518 },
        shelter: { x: 805, y: 232, dir: 0 }, // Crossroads Pavilion interior (no one sleeps here)
        workSpots: [
            { x: 768, y: 496, dir: 3 }, // Grand Stump Plaza
            { x: 768, y: 518, dir: 0 }, // South Stump Lanterns
            { x: 605, y: 606, dir: 0 }, // Kettle Hollow-Log Bridge
            { x: 1080, y: 616, dir: 3 } // Angler's Dock
        ],
        thoughts: [
            "Strolling beneath the ancient mossy roots of The Under-Canopy.",
            "Warm lanterns and glowing mushrooms make every trail feel like home.",
            "Always glad to wander between the villages and lend a hand.",
            "The creek hums softly under the hollow-log bridges."
        ]
    }
];

// ── 14 Open-Roof Dollhouse Buildings (Exact Alignment with build_undercanopy_world.py) ──
var BUILDINGS = [
    // NW Quarter — Bramblecap Glade (Mycelin)
    { id: "elder_stump",        bounds: { x1: 156, y1: 184, x2: 274, y2: 266 }, door: { x: 215, y: 264 }, doorstep: { x: 215, y: 282 }, node: "elder_door",      aisle: { x: 215, y: 234 } },
    { id: "spore_apothecary",   bounds: { x1: 344, y1: 170, x2: 456, y2: 250 }, door: { x: 400, y: 248 }, doorstep: { x: 400, y: 266 }, node: "apoth_door",      aisle: { x: 400, y: 222 } },
    { id: "chef_toadstool",     bounds: { x1: 520, y1: 186, x2: 630, y2: 264 }, door: { x: 575, y: 262 }, doorstep: { x: 575, y: 280 }, node: "chef_door",       aisle: { x: 575, y: 234 } },
    { id: "cloudcap_den",       bounds: { x1: 123, y1: 328, x2: 227, y2: 402 }, door: { x: 175, y: 400 }, doorstep: { x: 175, y: 418 }, node: "cloudcap_door",   aisle: { x: 175, y: 374 } },
    // NE Quarter — Meowstead Terrace (Felynes)
    { id: "canteen_hall",       bounds: { x1: 1010, y1: 186, x2: 1160, y2: 274 }, door: { x: 1085, y: 272 }, doorstep: { x: 1085, y: 290 }, node: "canteen_door",  aisle: { x: 1085, y: 242 } },
    { id: "bell_parlour",       bounds: { x1: 1252, y1: 180, x2: 1368, y2: 260 }, door: { x: 1310, y: 258 }, doorstep: { x: 1310, y: 276 }, node: "bell_door",     aisle: { x: 1310, y: 232 } },
    { id: "scout_roost",        bounds: { x1: 1304, y1: 341, x2: 1416, y2: 419 }, door: { x: 1360, y: 417 }, doorstep: { x: 1360, y: 435 }, node: "scout_door",    aisle: { x: 1360, y: 390 } },
    { id: "hearth_lodge",       bounds: { x1: 1076, y1: 355, x2: 1194, y2: 435 }, door: { x: 1135, y: 433 }, doorstep: { x: 1135, y: 451 }, node: "lodge_door",    aisle: { x: 1135, y: 406 } },
    // SW Quarter — Scrapwick Burrow (Goblins)
    { id: "waterwheel_forge",   bounds: { x1: 386, y1: 541, x2: 504, y2: 623 }, door: { x: 445, y: 621 }, doorstep: { x: 445, y: 639 }, node: "forge_door",      aisle: { x: 445, y: 592 } },
    { id: "fizz_burrow",        bounds: { x1: 138, y1: 541, x2: 252, y2: 619 }, door: { x: 195, y: 617 }, doorstep: { x: 195, y: 635 }, node: "fizz_door",       aisle: { x: 195, y: 590 } },
    { id: "shiny_bazaar",       bounds: { x1: 136, y1: 701, x2: 254, y2: 779 }, door: { x: 195, y: 777 }, doorstep: { x: 195, y: 790 }, node: "bazaar_door",     aisle: { x: 195, y: 748 } },
    { id: "skillet_mound",      bounds: { x1: 357, y1: 701, x2: 473, y2: 779 }, door: { x: 415, y: 777 }, doorstep: { x: 415, y: 785 }, node: "skillet_door",    aisle: { x: 415, y: 748 } },
    // Center & SE — Shared Hubs
    { id: "crossroads_pavilion", bounds: { x1: 737, y1: 185, x2: 873, y2: 265 }, door: { x: 805, y: 263 }, doorstep: { x: 805, y: 281 }, node: "pavilion_door",  aisle: { x: 805, y: 232 } },
    { id: "se_berry_greenhouse", bounds: { x1: 1168, y1: 697, x2: 1282, y2: 773 }, door: { x: 1225, y: 771 }, doorstep: { x: 1225, y: 789 }, node: "greenhouse_door", aisle: { x: 1225, y: 745 } }
];

// ── Building-Clear Mossy Stepping-Stone Trail & 3-Hollow-Log Bridge Graph ────
var NODES = {
    "north_gate":      { x: 805, y: 122 },
    "latrine":         { x: 868, y: 136 },
    "north_pav_nw":    { x: 704, y: 170 },
    "north_pav_w":     { x: 702, y: 264 },
    "north_junc_s":    { x: 768, y: 310 },
    "pavilion_door":   { x: 805, y: 281 },

    // NW Bramblecap Glade
    "elder_door":      { x: 215, y: 282 },
    "nw_alley_n":      { x: 264, y: 282 },
    "apoth_door":      { x: 400, y: 266 },
    "chef_door":       { x: 575, y: 280 },
    "spore_garden_e":  { x: 396, y: 366 },
    "nw_alley_s":      { x: 264, y: 418 },
    "cloudcap_door":   { x: 175, y: 418 },
    "bridge1_n":       { x: 300, y: 432 },
    "bridge1_s":       { x: 300, y: 526 },

    // Center Great Kettle Plaza
    "plaza_n":         { x: 768, y: 392 },
    "plaza_w":         { x: 718, y: 465 },
    "plaza_e":         { x: 822, y: 465 },
    "plaza_s":         { x: 768, y: 520 },

    // NE Meowstead Terrace
    "canteen_door":    { x: 1085, y: 290 },
    "ne_alley_n":      { x: 1248, y: 284 },
    "bell_door":       { x: 1310, y: 276 },
    "lodge_door":      { x: 1135, y: 451 },
    "ne_alley_s":      { x: 1248, y: 444 },
    "scout_door":      { x: 1360, y: 435 },

    // SW Scrapwick Burrow & Bridge 2
    "sw_mid_junc":     { x: 300, y: 635 },
    "fizz_door":       { x: 195, y: 635 },
    "sw_south_junc":   { x: 300, y: 790 },
    "bazaar_door":     { x: 195, y: 790 },
    "skillet_door":    { x: 415, y: 785 },
    "sw_east_se":      { x: 492, y: 785 },
    "mine_portal":     { x: 633, y: 787 },
    "sw_east_ne":      { x: 492, y: 639 },
    "forge_door":      { x: 445, y: 639 },
    "bridge2_sw":      { x: 576, y: 620 },
    "bridge2_ne":      { x: 640, y: 586 },

    // SE Lily-Pad Creek, Bridge 3, Angler's Dock & Berry Greenhouse
    "bridge3_nw":      { x: 936, y: 608 },
    "bridge3_se":      { x: 994, y: 648 },
    "se_dock_junc":    { x: 1070, y: 690 },
    "angler_dock":     { x: 1070, y: 622 },
    "se_sw_corner":    { x: 1070, y: 789 },
    "greenhouse_door": { x: 1225, y: 789 },
    "se_east_corner":  { x: 1314, y: 789 },
    "berry_patch":     { x: 1365, y: 718 }
};

var EDGES = [
    ["north_gate", "north_pav_nw"],
    ["north_gate", "latrine"],
    ["north_pav_nw", "north_pav_w"],
    ["north_pav_w", "north_junc_s"],
    ["north_junc_s", "pavilion_door"],
    ["north_junc_s", "plaza_n"],
    ["pavilion_door", "plaza_n"],
    // NW Quarter
    ["elder_door", "nw_alley_n"],
    ["nw_alley_n", "apoth_door"],
    ["apoth_door", "chef_door"],
    ["chef_door", "plaza_n"],
    ["nw_alley_n", "nw_alley_s"],
    ["nw_alley_s", "cloudcap_door"],
    ["nw_alley_s", "bridge1_n"],
    ["apoth_door", "spore_garden_e"],
    ["spore_garden_e", "bridge1_n"],
    ["bridge1_n", "bridge1_s"],
    // Center Great Kettle Plaza ring
    ["plaza_n", "plaza_w"],
    ["plaza_n", "plaza_e"],
    ["plaza_w", "plaza_s"],
    ["plaza_e", "plaza_s"],
    // NE Quarter
    ["pavilion_door", "canteen_door"],
    ["canteen_door", "ne_alley_n"],
    ["ne_alley_n", "bell_door"],
    ["ne_alley_n", "ne_alley_s"],
    ["plaza_e", "lodge_door"],
    ["lodge_door", "ne_alley_s"],
    ["ne_alley_s", "scout_door"],
    // SW Quarter & Bridge 2
    ["bridge1_s", "sw_mid_junc"],
    ["sw_mid_junc", "fizz_door"],
    ["sw_mid_junc", "sw_south_junc"],
    ["sw_south_junc", "bazaar_door"],
    ["sw_south_junc", "skillet_door"],
    ["skillet_door", "sw_east_se"],
    ["sw_east_se", "mine_portal"],
    ["sw_east_se", "sw_east_ne"],
    ["sw_east_ne", "forge_door"],
    ["forge_door", "sw_mid_junc"],
    ["sw_east_ne", "bridge2_sw"],
    ["bridge2_sw", "bridge2_ne"],
    ["bridge2_ne", "plaza_w"],
    ["bridge2_ne", "plaza_s"],
    // SE Quarter & Bridge 3
    ["plaza_e", "bridge3_nw"],
    ["plaza_s", "bridge3_nw"],
    ["bridge3_nw", "bridge3_se"],
    ["bridge3_se", "se_dock_junc"],
    ["se_dock_junc", "angler_dock"],
    ["se_dock_junc", "se_sw_corner"],
    ["se_sw_corner", "greenhouse_door"],
    ["greenhouse_door", "se_east_corner"],
    ["se_east_corner", "berry_patch"]
];

var ADJ = {};
(function initAdjacency() {
    for (var k in NODES) ADJ[k] = [];
    for (var i = 0; i < EDGES.length; i++) {
        var u = EDGES[i][0], v = EDGES[i][1];
        var pU = NODES[u], pV = NODES[v];
        if (!pU || !pV) continue;
        var dist = Math.hypot(pU.x - pV.x, pU.y - pV.y);
        ADJ[u].push({ node: v, weight: dist });
        ADJ[v].push({ node: u, weight: dist });
    }
})();

var SOLID_PROPS = [
    { x1: 746, y1: 434, x2: 790, y2: 476 }, // Great Kettle central copper cauldron & hearth!
    { x1: 304, y1: 326, x2: 376, y2: 386 }  // Fenced NW Spore-Garden beds
];

function getBuilding(x, y) {
    for (var i = 0; i < BUILDINGS.length; i++) {
        var b = BUILDINGS[i];
        if (x >= b.bounds.x1 && x <= b.bounds.x2 && y >= b.bounds.y1 && y <= b.bounds.y2) return b;
    }
    return null;
}

function findBuildingAt(x, y) { return getBuilding(x, y); }

function isInsideSolidProp(x, y) {
    for (var i = 0; i < SOLID_PROPS.length; i++) {
        var r = SOLID_PROPS[i];
        if (x >= r.x1 && x <= r.x2 && y >= r.y1 && y <= r.y2) return true;
    }
    return false;
}

function pushOutsideSolidProps(x, y) {
    var px = x, py = y;
    for (var i = 0; i < SOLID_PROPS.length; i++) {
        var r = SOLID_PROPS[i];
        if (px >= r.x1 && px <= r.x2 && py >= r.y1 && py <= r.y2) {
            var dLeft = Math.abs(px - (r.x1 - 5));
            var dRight = Math.abs((r.x2 + 5) - px);
            var dTop = Math.abs(py - (r.y1 - 5));
            var dBot = Math.abs((r.y2 + 5) - py);
            var m = Math.min(dLeft, dRight, dTop, dBot);
            if (m === dBot) py = r.y2 + 5;
            else if (m === dTop) py = r.y1 - 5;
            else if (m === dLeft) px = r.x1 - 5;
            else px = r.x2 + 5;
        }
    }
    return { x: px, y: py };
}

function closestNode(x, y) {
    var bestKey = null, bestDist = 1e9;
    for (var k in NODES) {
        var p = NODES[k];
        var d = Math.hypot(p.x - x, p.y - y);
        if (d < bestDist) { bestDist = d; bestKey = k; }
    }
    return bestKey;
}

function dijkstra(startKey, endKey) {
    if (!startKey || !endKey) return [];
    if (startKey === endKey) return [NODES[startKey]];
    var dist = {}, prev = {}, unvisited = {};
    for (var k in NODES) { dist[k] = 1e9; unvisited[k] = true; }
    dist[startKey] = 0;
    while (true) {
        var u = null, minD = 1e9;
        for (var cand in unvisited) {
            if (dist[cand] < minD) { minD = dist[cand]; u = cand; }
        }
        if (!u || u === endKey) break;
        delete unvisited[u];
        var nbrs = ADJ[u] || [];
        for (var i = 0; i < nbrs.length; i++) {
            var v = nbrs[i].node;
            if (!unvisited[v]) continue;
            var alt = dist[u] + nbrs[i].weight;
            if (alt < dist[v]) { dist[v] = alt; prev[v] = u; }
        }
    }
    var chain = [], cur = endKey;
    while (cur) {
        chain.unshift(NODES[cur]);
        if (cur === startKey) break;
        cur = prev[cur];
    }
    return chain;
}

function getPath(start, end) {
    if (!start || !end) return [];
    var sBld = getBuilding(start.x, start.y);
    var eBld = getBuilding(end.x, end.y);
    var safeEnd = pushOutsideSolidProps(end.x, end.y);

    if (sBld && eBld && sBld.id === eBld.id) {
        return [{ x: safeEnd.x, y: safeEnd.y }];
    }

    var pts = [];
    var startNodeKey;
    if (sBld) {
        pts.push({ x: sBld.aisle.x, y: sBld.aisle.y });
        pts.push({ x: sBld.door.x, y: sBld.door.y });
        pts.push({ x: sBld.doorstep.x, y: sBld.doorstep.y });
        startNodeKey = sBld.node;
    } else {
        startNodeKey = closestNode(start.x, start.y);
    }

    var endNodeKey = eBld ? eBld.node : closestNode(safeEnd.x, safeEnd.y);
    var graphPts = dijkstra(startNodeKey, endNodeKey);
    for (var i = 0; i < graphPts.length; i++) {
        pts.push({ x: graphPts[i].x, y: graphPts[i].y });
    }

    if (eBld) {
        pts.push({ x: eBld.doorstep.x, y: eBld.doorstep.y });
        pts.push({ x: eBld.door.x, y: eBld.door.y });
        pts.push({ x: eBld.aisle.x, y: eBld.aisle.y });
    }
    pts.push({ x: safeEnd.x, y: safeEnd.y });

    var clean = [];
    for (var j = 0; j < pts.length; j++) {
        if (clean.length === 0 || Math.hypot(pts[j].x - clean[clean.length - 1].x, pts[j].y - clean[clean.length - 1].y) > 3) {
            clean.push(pts[j]);
        }
    }
    return clean;
}

// ── Evening Feast Seats Around the Great Kettle Plaza & Lantern Patrol Route ─
var PLAZA_SEATS = [
    { x: 734, y: 422, dir: 2 },
    { x: 802, y: 422, dir: 1 },
    { x: 716, y: 458, dir: 2 },
    { x: 822, y: 458, dir: 1 },
    { x: 718, y: 496, dir: 2 },
    { x: 818, y: 496, dir: 1 },
    { x: 744, y: 518, dir: 3 },
    { x: 794, y: 518, dir: 3 },
    { x: 768, y: 406, dir: 0 },
    { x: 702, y: 444, dir: 2 },
    { x: 834, y: 444, dir: 1 },
    { x: 702, y: 486, dir: 2 },
    { x: 834, y: 486, dir: 1 }
];

var COMMUNITY_SPOTS = [
    { x: 734, y: 422, dir: 2 }, // Great Kettle NW
    { x: 802, y: 422, dir: 1 }, // Great Kettle NE
    { x: 768, y: 496, dir: 3 }, // Great Kettle South
    { x: 476, y: 342, dir: 0 }, // Bramblecap Fairy Ring
    { x: 1070, y: 622, dir: 2 }, // Angler's Dock
    { x: 592, y: 368, dir: 0 }, // Jam Stall
    { x: 928, y: 344, dir: 0 }, // Skewer Stall
    { x: 686, y: 578, dir: 0 }  // Shiny Button Stall
];

var LANTERN_ROUTE = [
    { x: 264, y: 282, dir: 0 },   // NW Bramblecap Glade
    { x: 300, y: 432, dir: 0 },   // West Moss-Log Bridge
    { x: 300, y: 635, dir: 0 },   // SW Scrapwick Crossroads
    { x: 576, y: 620, dir: 2 },   // Kettle Hollow-Log Bridge
    { x: 768, y: 520, dir: 3 },   // Great Kettle Plaza South
    { x: 1042, y: 662, dir: 2 },  // SE Lily-Pad Creek Trail
    { x: 1248, y: 444, dir: 3 },  // NE Meowstead Alley
    { x: 805, y: 281, dir: 3 }    // Crossroads Guild Pavilion
];

var DELIVERY_ERRANDS = [
    { carrierId: "pipmew",   recipientId: "bramble",  itemIcon: 1, lineCarrier: "Warm chanterelle broth for the Elder's stump, Bramble." },
    { carrierId: "glimmer",  recipientId: "chai",     itemIcon: 4, lineCarrier: "Fresh glow-mint leaves for your evening tea kettle, Chai." },
    { carrierId: "cog",      recipientId: "grumble",  itemIcon: 2, lineCarrier: "Forged a shiny batch of copper coat buttons for the bazaar." },
    { carrierId: "pippin",   recipientId: "bento",    itemIcon: 1, lineCarrier: "Two creek trout straight off the lily-pad line!" },
    { carrierId: "sprout",   recipientId: "nyx",      itemIcon: 2, lineCarrier: "Button delivery for the Bell Parlour counter, Nyx!" },
    { carrierId: "peapod",   recipientId: "skillet",  itemIcon: 4, lineCarrier: "Picked three sweet berry clusters from the greenhouse!" },
    { carrierId: "pip_kit",  recipientId: "fizz",     itemIcon: 2, lineCarrier: "One extra brass bell for your bubbling burrow, Fizz." },
    { carrierId: "barley",   recipientId: "pipmew",   itemIcon: 1, lineCarrier: "Smoked perch from the east dock, chef!" }
];

var MINDFULNESS_PROMPTS = [
    "Pause beneath the broad canopy boughs and take one slow, cool breath.",
    "Unclench your paws — the Great Kettle always simmers at its own pace.",
    "Rest your eyes on the glowing teal spores drifting over the creek.",
    "Take a sip of water (or honeyed root-tea) before the next stretch.",
    "Listen to the quiet click of the waterwheel and croaking frogs.",
    "Even Scrapwick Forge cools down when the workday ends.",
    "Small steps cross the longest hollow-log bridge.",
    "Warm broth, mossy peace, steady breath. You're doing great."
];

var GOSSIP_DIALOGUES = [
    { a: "nyx", b: "grumble", line1: "Heard a Kragdûr goblin wanted to trade ten coal lumps for one brass button.", line2: "Tell him fifteen lumps and a mushroom pie — final offer!" },
    { a: "chai", b: "glimmer", line1: "Imladris's Dewdrop sent a sachet of moonmint by post-owl today.", line2: "Lovely! Brew it half-and-half with glowcap nectar tonight." }
];

// ── Cross-Race Paired Dialogues (Mycelin · Felynes · Goblins!) ───────────────
var PAIRED_DIALOGUES = [
    {
        a: "peapod", b: "pip_kit",
        line1: "Race you from the Fairy Ring to the Great Kettle!",
        line2: "Mew! Last one there fetches Sprout's dropped buttons!"
    },
    {
        a: "pip_kit", b: "sprout",
        line1: "Sprout, is that a frog in your pouch or a shiny pebble?",
        line2: "It's a shiny frog! Traded two bottlecaps for him!"
    },
    {
        a: "peapod", b: "sprout",
        line1: "Elder Bramble said don't bounce on the glowing spore-beds.",
        line2: "Good thing I only *skipped* past the edges!"
    },
    {
        a: "nyx", b: "grumble",
        line1: "Grumble, you raised the price of brass buttons again!",
        line2: "Supply and demand, Nyx! Wait till you see how shiny these are."
    },
    {
        a: "fizz", b: "chai",
        line1: "Sorry about the purple smoke puff drifting past the greenhouse, Chai.",
        line2: "Actually the berries turned delightfully lavender — carry on!"
    },
    {
        a: "barley", b: "twig",
        line1: "Still tied three-to-three on the creek perch wager, Twig?",
        line2: "Not for long — I brought extra spicy worms today!"
    },
    {
        a: "pipmew", b: "bento",
        line1: "Bento, your grilled creek trout smells good. Drop two in the Great Kettle.",
        line2: "Already on it, Pip-Mew. Chanterelle broth and spices make a fine dinner."
    },
    {
        a: "bento", b: "skillet",
        line1: "Skillet, are you frying root-fritters on the kettle hearth again?",
        line2: "Taste one first, Bento. Bet you ask for seconds."
    },
    {
        a: "cog", b: "flint",
        line1: "Bolted a new brass gear onto the waterwheel, Flint. Spins twice as fast.",
        line2: "Good work, Cog. I'll hammer out stronger copper rivets so it holds."
    },
    {
        a: "sprocket", b: "cog",
        line1: "Cog, if we lash an acorn-pulley over the anvil, we can lift twice as much scrap.",
        line2: "Smart. Goggles on, Sprocket. Let's build it before Clank swings his hammer."
    },
    {
        a: "glimmer", b: "fizz",
        line1: "Fizz, your emerald tonic turns bright teal when I add two glowcap drops.",
        line2: "Bottling that right now, Glimmer. Best lantern oil in the woods."
    },
    {
        a: "glimmer", b: "chai",
        line1: "Brought fresh mint-dew and spore petals for your afternoon tea, Chai.",
        line2: "Good timing, Glimmer. Let's steep a pot on the cedar terrace."
    },
    {
        a: "barley", b: "twig",
        line1: "Any bites on that crooked hook yet, Twig? I'm two minnows ahead.",
        line2: "Wait till you see what's tugging my line, Barley."
    },
    {
        a: "bramble", b: "grumble",
        line1: "Quiet evening by the Kettle, Elder Grumble. All three quarters are doing well.",
        line2: "Aye, Bramble. Good stew, shiny brass trade, and quiet roots over our bridges."
    },
    {
        a: "nyx", b: "grumble",
        line1: "Three brass bells for your finest pearl button, Grumble. Fair trade.",
        line2: "Make it three bells and a slice of Bento's fish pie, and we have a deal."
    },
    {
        a: "nibble", b: "miso",
        line1: "Checked the north archway, Miso. Saw an Owlet coming in from Widgetwick.",
        line2: "Good eye. Let's bring the parcel straight to Inky at the pavilion."
    },
    {
        a: "miso", b: "pippin",
        line1: "Pippin, did you really find a silver thimble under the east ferns?",
        line2: "Sure did, Miso. Going to polish it into a mug."
    },
    {
        a: "clover_f", b: "puffkin",
        line1: "Did my lute tune make the glowcaps bob today, Puffkin?",
        line2: "They swayed on every chord, Clover. Even the snails came over to listen."
    },
    {
        a: "bento", b: "puffkin",
        line1: "Your spore-jam stall is right across from my skewer cart, Puffkin. Trade samples?",
        line2: "Deal, Bento. One jar of berry jam for two trout skewers."
    },
    {
        a: "cog", b: "clank",
        line1: "Give the minecart a shove, Clank. Fresh copper rivets just rolled in.",
        line2: "Already oiled the rails, Cog. Bellows are up and running."
    },
    {
        a: "skillet", b: "pipmew",
        line1: "Hear the Kettle bell, Pip-Mew? Truffle-Pop is already waiting for crumbs.",
        line2: "Save the crispy edges for the piglets, Skillet. They earned them."
    },
    {
        a: "barley", b: "miso",
        line1: "Taking the leaf-skiff out past the lotuses this afternoon, Miso?",
        line2: "Count me in, Barley. Saw three frogs out on the lily pads."
    },
    {
        a: "bramble", b: "nibble",
        line1: "Your spore-lanterns look good beside the fairy ring at dusk, Nibble.",
        line2: "Thank you, Bramble. Keeps the trails bright after dark."
    },
    {
        a: "flint", b: "sprocket",
        line1: "Nice pulley mount on the waterwheel shaft, Sprocket. Runs smooth.",
        line2: "And your copper rivets never budge, Flint. Good crew down here."
    },
    {
        a: "chai", b: "clover_f",
        line1: "Steeped a pot of chamomile and honey before tonight's lute set, Clover.",
        line2: "Just what I needed, Chai. My paws are warmed up and ready to play."
    },
    {
        a: "inky", b: "pippin",
        line1: "Any dropped notes or buttons on the north root trail today, Pippin?",
        line2: "Found a brass coat-button and a parcel from Widgetwick, Inky."
    }
];

var VILLAGER_TOPICS = {
    bramble:  { craft: "Elder Counsel & Lore", workplace: "Elder's Hollow-Stump & Kettle Plaza", workTopic: "keeping peace across all three quarters", workDetail: "Dried chanterelle spice and greeted travelers arriving under the Old-Root Archway.", question: "How are the three quarters doing today, Elder?" },
    pipmew:   { craft: "Kettle Broth-Cooking", workplace: "the Great Kettle Plaza", workTopic: "simmering chanterelle stew", workDetail: "Added wild thyme and root tubers to the Great Kettle. Smells right.", question: "What's simmering in the Great Kettle today?" },
    glimmer:  { craft: "Spore Alchemy", workplace: "Glowcap Apothecary", workTopic: "distilling lantern oil", workDetail: "Bottled three vials of dew-nectar for Nibble's lanterns.", question: "Brewing any lantern vials today?" },
    sprocket: { craft: "Root-Tinkering", workplace: "the Waterwheel Scrap-Forge", workTopic: "bolting acorn pulleys and bridge pegs", workDetail: "Reinforced the pegs on West Moss-Log Bridge and tuned the forge pulleys.", question: "What pulley contraption are you bolting together?" },
    nibble:   { craft: "Truffle-Scouting & Lantern Watch", workplace: "the stepping-stone trails", workTopic: "trimming spore-lanterns and scouting roots", workDetail: "Found two truffles under the north oak roots and polished every trail lamp.", question: "Spot any fresh truffles along the root trails?" },
    puffkin:  { craft: "Spore & Berry Gardening", workplace: "the NW Spore-Garden & SE Greenhouse", workTopic: "watering glowcaps and woodland berries", workDetail: "Watered the chanterelles with cool creek dew.", question: "How are the glowcaps and berries doing?" },
    inky:     { craft: "Under-Canopy Scribing", workplace: "Crossroads Mail Pavilion", workTopic: "logging Owlet parcels and charting trails", workDetail: "Logged a cinnamon-roll parcel from Widgetwick into our cookbook.", question: "Any new parcels or maps at the pavilion?" },
    bento:    { craft: "Canteen Grilling", workplace: "the Great Kettle & Palico Canteen", workTopic: "grilling trout skewers and fish pies", workDetail: "Seared trout skewers over applewood coals. The piglets nearly stole two.", question: "What's on the grill today?" },
    miso:     { craft: "Guild Scouting", workplace: "Meowstead & Lily-Pad Creek", workTopic: "foraging berries and scouting trails", workDetail: "Filled my basket with blackberries and spotted frogs on the bridge.", question: "Find any good foraging spots along the creek?" },
    nyx:      { craft: "Bell Merchandising", workplace: "Crossroads Market & Bell Parlour", workTopic: "polishing brass bells and bartering ribbons", workDetail: "Traded silk neckerchiefs and tuned three small brass bells.", question: "What wares are on your counter today?" },
    chai:     { craft: "Woodland Tea-Herbalism", workplace: "Bell Parlour & SE Berry Greenhouse", workTopic: "steeping chamomile and glowcap-petal tea", workDetail: "Picked fresh mint leaves and steeped a pot of honey-chamomile tea.", question: "What tea are you steeping?" },
    flint:    { craft: "Hearth-Smithing", workplace: "the Waterwheel Scrap-Forge", workTopic: "hammering copper kettles and brass bells", workDetail: "Patched the Great Kettle's rim and hammered six brass bell molds.", question: "How hot is the hearth burning at the forge?" },
    barley:   { craft: "Creek Angling", workplace: "the Lily-Pad Fishing Pier", workTopic: "casting for speckled creek trout", workDetail: "Landed a trout right beside the pink lotuses.", question: "Are the trout biting off the pier?" },
    clover_f: { craft: "Lute Ballads", workplace: "Great Kettle Plaza", workTopic: "strumming jigs on my lute", workDetail: "Worked out a new jig that had Bacon-Puff and Truffle-Pop dancing.", question: "Got a new tune ready for tonight's feast?" },
    cog:      { craft: "Scrap-Tinkering", workplace: "the Waterwheel Scrap-Forge", workTopic: "wrenching brass gears and creek waterwheels", workDetail: "Greased the waterwheel bearings. The boiler's humming smoothly.", question: "How's the waterwheel boiler holding up, Cog?" },
    pippin:   { craft: "Button-Scouting", workplace: "Scrapwick Crossroads & north roots", workTopic: "scouting shiny brass buttons & trail trinkets", workDetail: "Found a four-hole pearl button tucked under a fern.", question: "Find any buttons on your patrol?" },
    fizz:     { craft: "Goblin Brewmastery", workplace: "Fizz's Bubbling Burrow", workTopic: "brewing fizz-root cider", workDetail: "Made a batch of Sparkle-Fizz Cider. Only one purple smoke puff this time.", question: "Everything still intact inside Fizz's Burrow?" },
    skillet:  { craft: "Campfire Fritter-Frying", workplace: "Great Kettle Plaza & Skillet's Mound", workTopic: "frying garlic-toadstool fritters", workDetail: "Fried a batch of mushroom fritters. Everyone showed up fast.", question: "Frying fritters for the feast?" },
    grumble:  { craft: "Hoard-Keeping & Barter", workplace: "Grumble's Shiny Bazaar", workTopic: "appraising brass buttons and pebbles", workDetail: "Polished two copper medallions and swapped spices with Elder Bramble.", question: "Anything interesting come through the Bazaar?" },
    clank:    { craft: "Salvage Forging", workplace: "the Waterwheel Scrap-Forge", workTopic: "riveting salvaged copper hinges", workDetail: "Hammered twelve copper rivets into the minecart rails without bending one.", question: "Hammering salvage iron at the forge?" },
    twig:     { craft: "Bog Angling", workplace: "Angler's Dock & hollow-log bridges", workTopic: "fishing for creek perch", workDetail: "Pulled up two creek perch and a lost thimble.", question: "Out-fishing Barley at the dock today?" }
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

function generateDynamicConversation(vA, vB, context, hour) {
    var tA = VILLAGER_TOPICS[vA.id];
    var tB = VILLAGER_TOPICS[vB.id];
    var nmA = vA.name;
    var nmB = vB.name;

    if (!tA || !tB) {
        var cozy = _pick([
            [ "Nice shade under the big roots today, huh " + nmB + "?", "The best, " + nmA + ". Always feels cozy down here." ],
            [ "Hey " + nmB + ", smells like somebody's frying mushrooms by the Kettle.", "Probably Skillet again, " + nmA + ". Never misses a snack hour." ]
        ]);
        return { speakerA: nmA, roleA: vA.role, line1: cozy[0], speakerB: nmB, roleB: vB.role, line2: cozy[1] };
    }

    var pool = null;

    if (context === "rain") {
        pool = [
            [
                "Big drops dripping off the canopy today, " + nmB + ". Almost got splashed crossing the log bridge.",
                "Tell me about it, " + nmA + ". " + tB.workDetail + " At least the mushrooms love a good drizzle.",
                "True. The glowcaps should be bright tonight."
            ],
            [
                "Good thing the oak roots keep most of the downpour off us, eh " + nmB + "?",
                "Mostly. Though my paws are still damp from " + tB.workTopic + "."
            ],
            [
                "Rainy day means hot broth at the Great Kettle, right " + nmB + "?",
                "Already smelling Pip-Mew's stew from here, " + nmA + ". " + tB.workDetail
            ]
        ];
    } else if (context === "snow") {
        pool = [
            [
                "Frost on the ferns today, " + nmB + ". Staying warm over at " + tB.workplace + "?",
                "Barely, " + nmA + ". " + tB.workDetail + " Grabbing a mug of Chai's tea next.",
                "Smart move. Save me a cup if there's any left."
            ],
            [
                "Snow drifting through the canopy roots looks calm, doesn't it, " + nmB + "?",
                "Sure does, " + nmA + ", long as the stepping stones don't ice over."
            ]
        ];
    } else if (context === "feast" || context === "night" || (hour !== undefined && (hour >= 19 || hour < 6))) {
        pool = [
            [
                "Grab a stool by the Kettle fire, " + nmB + ". How'd " + tB.workTopic + " go?",
                "Busy as ever, " + nmA + ". " + tB.workDetail + " Ready for seconds.",
                "Clover's tuning up the lute too. Should be a good night."
            ],
            [
                "Nothing beats warm stew after a shift at " + tA.workplace + ", right " + nmB + "?",
                "You said it, " + nmA + ". " + tB.workDetail
            ],
            [
                "Save me a spot at the table, " + nmB + ". " + tB.question,
                "Already saved you one, " + nmA + ". " + tB.workDetail + " Grab a fritter before the piglets get them."
            ]
        ];
    } else if (context === "forge") {
        pool = [
            [
                "Waterwheel's humming smooth today, " + nmB + ". " + tB.question,
                "Steady as clockwork, " + nmA + ". " + tB.workDetail,
                "Good teamwork down here."
            ],
            [
                "Sparks flying at Scrapwick Forge today, " + nmB + ". How's " + tB.workTopic + " holding up?",
                "Going well, " + nmA + ". " + tB.workDetail
            ]
        ];
    } else if (context === "market" || context === "morning") {
        pool = [
            [
                "Morning, " + nmB + ". Any Owlet mail come into the pavilion?",
                "Couple parcels from Widgetwick, " + nmA + ". " + tB.workDetail,
                "Hope one of them is cinnamon rolls."
            ],
            [
                "Hey " + nmB + ", early start at " + tB.workplace + "?",
                "Always, " + nmA + ". " + tB.workDetail + " Morning's the best time to get things done."
            ]
        ];
    } else {
        pool = [
            [
                "Hey " + nmB + ", got a minute? " + tB.question,
                "Sure thing, " + nmA + ". " + tB.workDetail,
                "Good to hear it's going smooth."
            ],
            [
                "Just came over from " + tA.workplace + ", " + nmB + ". Keeping busy?",
                "You know it, " + nmA + ". " + tB.workDetail + " See you at the Great Kettle tonight?"
            ],
            [
                "Saw the frogs out by the bridge. How's " + tB.workTopic + ", " + nmB + "?",
                "Coming along well, " + nmA + ". " + tB.workDetail,
                "Good. Don't work right through supper."
            ],
            [
                "Afternoon, " + nmB + ". Dappled sun under the roots feels nice today.",
                "Yeah. Makes walking between " + tA.workplace + " and " + tB.workplace + " pretty easy."
            ]
        ];
    }

    var chosen = _pick(pool);
    var res = { speakerA: nmA, roleA: vA.role, line1: chosen[0], speakerB: nmB, roleB: vB.role, line2: chosen[1] };
    if (chosen.length >= 3) res.line3 = chosen[2];
    return res;
}

function getDialogue(vAOrId, vBOrId, context, hour) {
    var vA = _findVillager(vAOrId);
    var vB = _findVillager(vBOrId);
    if (!vA || !vB) return null;
    if (vA.id === "vagrant" || vB.id === "vagrant") return null;
    var matches = [];
    for (var i = 0; i < PAIRED_DIALOGUES.length; i++) {
        var d = PAIRED_DIALOGUES[i];
        if ((d.a === vA.id && d.b === vB.id) || (d.a === vB.id && d.b === vA.id)) matches.push(d);
    }
    if (matches.length > 0 && Math.random() < 0.65) {
        var ch = matches[Math.floor(Math.random() * matches.length)];
        if (ch.a === vA.id) return { speakerA: vA.name, roleA: vA.role, line1: ch.line1, speakerB: vB.name, roleB: vB.role, line2: ch.line2, line3: ch.line3 || "" };
        return { speakerA: vB.name, roleA: vB.role, line1: ch.line1, speakerB: vA.name, roleB: vA.role, line2: ch.line2, line3: ch.line3 || "" };
    }
    return generateDynamicConversation(vA, vB, context || "work", hour);
}
