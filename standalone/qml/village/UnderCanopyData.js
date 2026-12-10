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
            { x: 805, y: 122, dir: 3 },  // Watching the Northern Giant-Root Archway
            { x: 340, y: 392, dir: 3 }   // Inspecting the glowing NW Spore-Garden
        ],
        thoughts: [
            "May your cap stay damp and your kettle stay warm, traveler!",
            "Seeing Mycelin, Felynes, and Goblins share one soup pot warms these old roots.",
            "The tall-folk valleys of Widgetwick and Imladris feel like giants' lands from down here.",
            "Elder Grumble traded me three shiny brass buttons for dried chanterelle spice!"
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
            "*Mrrp!* One more pinch of wild thyme and the Great Kettle stew is purr-fection!",
            "Bento's grilled river fish plus my golden chanterelle broth? Unbeatable combo!",
            "Skillet tried to toss hot peppers in the cauldron again—actually, it tasted amazing!",
            "Stirring a cauldron twice your height is great exercise for the paws!"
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
            "My Mycena cap glows twice as bright right before twilight settles in!",
            "Fizz's emerald flasks bubble so loudly—together we brewed luminous lantern oil!",
            "A single drop of dew-nectar makes our trail spore-lanterns shine all night.",
            "*Poof!* Oops, sneezed a cloud of sparkly blue spores across the counter!"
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
            "Cog builds it fast, Flint builds it strong, and I bolt on the acorn pulleys!",
            "Good brass goggles keep sawdust AND stray spores out of your whiskers.",
            "That hollow-log bridge can carry two Moss-Snails and a Pack-Boar at once!",
            "Found a bent tall-folk nail by the roots—now it's a fine door-latch!"
        ]
    },
    {
        id: "nibble",
        name: "Nibble",
        role: "Truffle-Scout & Lantern Watch",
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
            { x: 805, y: 126, dir: 3 },  // Scouting the Northern Giant-Root Archway
            { x: 660, y: 416, dir: 2 },  // Trimming trail spore-lanterns near Great Kettle Plaza
            { x: 1042, y: 662, dir: 2 }  // Checking the SE Lily-Pad Creek trail
        ],
        thoughts: [
            "Sniffed out three giant truffles under the north oak roots before breakfast!",
            "When dusk falls, I walk the stepping stones lighting every cyan spore-lantern!",
            "Miso, Pippin, and I make the fastest three-race scout patrol in the woods.",
            "Lantern-Moths love following my warm brass lamp across the hollow-log bridges!"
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
            "Fresh creek dew from my acorn watering can makes the glowcaps sing!",
            "My Puffball cap lets out happy sparkle-puffs whenever a new sprout opens!",
            "The SE Berry Greenhouse smells like strawberries, clover, and warm rain.",
            "Careful, little Moss-Snail—don't nibble the prized golden chanterelles!"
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
            "Inkcap folk never run out of fine violet ink for charting hidden root-trails!",
            "Another Owlet parcel arrived from Widgetwick—they sent cinnamon rolls!",
            "Every time the Elves play music up in Imladris, the creek carries the melody here.",
            "Recording all three races' recipes in one grand Under-Canopy Cookbook!"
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
            "Order up, meowster! Fresh sizzling fish skewers and golden mushroom stew!",
            "Nothing beats cooking shoulder-to-shoulder with Pip-Mew and Skillet!",
            "A well-fed village is a purr-fectly happy village—seconds for everyone!",
            "Keep those paws off the fish rack, little Poogie—dinner's in ten minutes!"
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
            { x: 805, y: 124, dir: 3 },  // Checking trails past the Northern Giant-Root Archway
            { x: 1360, y: 390, dir: 3 }  // Updating woodland trail maps in Scout's Roost
        ],
        thoughts: [
            "Calico ears hear a falling acorn from half a meadow away, nya!",
            "My foraging basket is already brimming with wild blackberries and sweet clover!",
            "Pippin showed me a secret goblin shortcut right beneath the west roots!",
            "My brass scout lantern keeps every stepping stone bright at twilight."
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
            "*Jingle-jingle!* Finest brass bells and silk neckerchiefs in the Under-Canopy!",
            "Wait—did a goblin just trade me my OWN shiny coin back for two pickles?!",
            "No Melynx pilfering today—strictly honest button-for-bell bartering, meow!",
            "Chai's honey-mint tea brings customers in from all three quarters!"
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
            "A quiet cup of chamomile and forest honey soothes even the busiest goblin!",
            "Glimmer's glowcap petals give evening tea the loveliest teal shimmer.",
            "Nothing beats a sunlit nap on the cedar terrace after steeping a fresh pot.",
            "Puffkin keeps the SE Berry Greenhouse blooming like perpetual spring!"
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
            "Hammering copper kettles with Cog and Clank—those goblins know their gears!",
            "Goggles down, ears back—watch those bright forge sparks fly, meow!",
            "I patched the Great Kettle's rim this morning; not a single drop of stew leaks!",
            "Silver-lynx whiskers can tell the exact heat of a forge from three paces!"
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
            "Shhh—the speckled creek minnows are nibbling right under that big lily pad!",
            "Twig says goblin mud-bait works better, so we've got a friendly fishing wager!",
            "Sun on my straw hat, breeze on my whiskers—best fishing dock in the valley.",
            "Caught a plump silver trout nearly half as big as me, nya-ha!"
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
            { x: 768, y: 516, dir: 3 },  // Strumming miniature wooden lute at Great Kettle Plaza!
            { x: 1135, y: 408, dir: 0 }, // Tuning strings inside Hearth-Smith & Bard Lodge
            { x: 805, y: 284, dir: 0 },  // Welcoming visitors at Crossroads Pavilion
            { x: 300, y: 486, dir: 2 }   // Playing a creekside ballad on West Moss-Log Bridge
        ],
        thoughts: [
            "♪ Strumming 'The Ballad of Three Little Quarters' by the bubbling soup pot! ♪",
            "Even the Striped Poogies wiggle their curly tails when I play a jig!",
            "My brass bell keeps purr-fect rhythm while my paws dance over the lute strings!",
            "Tonight's firelight concert at the Great Kettle Plaza is open to all folk!"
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
            "Heheh! One twist of the wrench and that creek waterwheel hums like magic!",
            "Nothing's ever junk—just an invention waiting for two brass bolts!",
            "Flint and Sprocket are the finest workshop crew a goblin could ask for!",
            "My brass ear-ring jingles whenever a gear is about to slip—handy!"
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
            { x: 805, y: 124, dir: 3 },  // Scouting north roots for dropped tall-folk buttons!
            { x: 1365, y: 718, dir: 1 }  // Trading trinkets near the SE Berry Patch
        ],
        thoughts: [
            "Score!! Found a genuine mother-of-pearl tall-folk button under a giant fern!",
            "My hood keeps the dew off, and my ears poke right out to hear shiny things!",
            "Nibble and Miso showed me where the sweetest wild raspberries grow!",
            "Wait till Elder Grumble sees the brass thimble I hauled back today!"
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
            "*Blub-blub-POP!* Don't worry, the green smoke smells like mint and apples!",
            "Mixed Glimmer's blue glow-spores with goblin fizz-root—best lantern juice ever!",
            "My hair always stands straight up after a really successful brewing session!",
            "One sip of Sparkle-Fizz Cider and you'll hop clear over a hollow log!"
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
            "*Sizzle!* Crispy garlic-toadstool fritters hot off the iron skillet, heheh!",
            "Bento's got the fancy knife skills, Pip-Mew's got the broth, and I bring the CRUNCH!",
            "Nothing beats bare green toes on warm hearthstone while flipping pancakes!",
            "Hey, Pack-Boar—stop sniffing the spice rack, you already had three turnips!"
        ]
    },
    {
        id: "grumble",
        name: "Grumble",
        role: "Goblin Elder & Hoard-Keeper",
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
            "Hmph! Fine brass button—four holes, good shine—worth TWO bowls of stew!",
            "Elder Bramble and I remember when this whole clearing was just one mossy stump!",
            "A goblin's hoard isn't for hiding—it's for trading with good neighbors!",
            "Keep those spectacles perched tight; every shiny pebble tells a story."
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
            "*CLANG-CLANG!* Best helmet in the forest? A genuine cast-iron soup pot!",
            "Flint taught me how to temper brass bells so they ring clear across the creek!",
            "If a bolt won't fit, tap it twice with a bigger hammer—works every time!",
            "My Pack-Boar can haul a whole wheelbarrow of salvaged copper hinges!"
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
            "Caught a shiny river boot AND two plump creek perch—double jackpot!",
            "Barley uses fancy silk line, I use spider-twine and a bent pin—tied 3 to 3!",
            "The lily pads bounce whenever a big creek frog hops underneath the dock!",
            "Nothing calmer than dangling bare green feet over cool turquoise water."
        ]
    },
    {
        id: "vagrant",
        name: "Vagrant",
        role: "",
        neverSleeps: true,
        race: "human",
        sprite: Config.assetUrl("villager_vagrant.png"),
        home: { x: 768, y: 465 },
        bed:  { x: 768, y: 465 },
        work: { x: 768, y: 465 },
        hall: { x: 768, y: 518 },
        shelter: { x: 805, y: 232, dir: 0 }, // Crossroads Pavilion interior (no one sleeps here)
        workSpots: [
            { x: 768, y: 465, dir: 0 }, // Grand Stump Plaza
            { x: 768, y: 518, dir: 0 }, // South Stump Lanterns
            { x: 605, y: 606, dir: 0 }, // Kettle Hollow-Log Bridge
            { x: 1080, y: 616, dir: 3 } // Angler's Dock
        ],
        thoughts: [
            "Strolling beneath the giant mossy roots of The Under-Canopy.",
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

// ── Cross-Race Paired Dialogues (Mycelin · Felynes · Goblins!) ───────────────
var PAIRED_DIALOGUES = [
    {
        a: "pipmew", b: "bento",
        line1: "*Mrrp!* Bento, your grilled creek trout smells amazing—drop two in the Great Kettle!",
        line2: "Already on it, Pip-Mew! Golden chanterelle broth plus Palico spices—dinner of champions!"
    },
    {
        a: "bento", b: "skillet",
        line1: "Skillet! Are you frying crispy root-fritters on the kettle hearth again, meow?",
        line2: "Heheh! Taste one first, Chef Bento—bet you a shiny button you ask for seconds!"
    },
    {
        a: "cog", b: "flint",
        line1: "Flint! Bolted a brand-new brass gear onto the creek waterwheel—spins twice as fast!",
        line2: "Splendid tinkering, Cog! I'll hammer out stronger copper rivets so it holds steady!"
    },
    {
        a: "sprocket", b: "cog",
        line1: "Cog, if we lash an acorn-pulley over the forge anvil, we can lift twice as much scrap!",
        line2: "Genius! Goggles on, Sprocket—let's build it before Clank swings his hammer!"
    },
    {
        a: "glimmer", b: "fizz",
        line1: "Fizz! Your bubbly emerald tonic turns bright turquoise when I add two glowcap drops!",
        line2: "Oho!! Bottling that right now, Glimmer—best lantern oil in the whole forest!"
    },
    {
        a: "glimmer", b: "chai",
        line1: "Brought fresh mint-dew and glowing spore petals for your afternoon tea, Chai!",
        line2: "Purr-fect timing, Glimmer! Let's steep a shimmering pot on the cedar terrace."
    },
    {
        a: "barley", b: "twig",
        line1: "Any bites on that crooked goblin hook yet, Twig? I'm already two minnows ahead!",
        line2: "Heheh, wait till you see this plump creek perch tugging my line, Barley!"
    },
    {
        a: "bramble", b: "grumble",
        line1: "Fine evening by the Great Kettle, Elder Grumble—all three quarters are thriving!",
        line2: "Aye, Bramble! Good stew, shiny buttons, and zero tall-folk boots stomping our bridges!"
    },
    {
        a: "nyx", b: "grumble",
        line1: "Three brass bells for your finest pearl button, Grumble—fair Melynx trade!",
        line2: "Hmph! Make it three bells AND a slice of Bento's fish pie, and we've got a deal!"
    },
    {
        a: "nibble", b: "miso",
        line1: "Checked the north root archway, Miso—saw a friendly Owlet swooping in from Widgetwick!",
        line2: "Meow-velous! Let's escort the mail parcel straight to Inky at Crossroads Pavilion!"
    },
    {
        a: "miso", b: "pippin",
        line1: "Pippin! Did you really find a silver tall-folk thimble under the east ferns?!",
        line2: "Sure did, Miso! Gonna polish it up into the grandest soup mug in Scrapwick!"
    },
    {
        a: "clover_f", b: "puffkin",
        line1: "Did my lute tune make the glowcaps bob in the Spore-Garden today, Puffkin?",
        line2: "They sparkled on every single chord, Clover—even the Moss-Snails came to listen!"
    },
    {
        a: "bento", b: "puffkin",
        line1: "Puffkin! Your glowing spore-jam stall is right across from my grilled skewer cart—let's trade samples!",
        line2: "Deal, Chef Bento! One jar of starlight-berry jam for two crispy creek-trout skewers!"
    },
    {
        a: "cog", b: "clank",
        line1: "Give the Scrapwick ore minecart a shove, Clank—fresh copper rivets just rolled in!",
        line2: "Already oiled the rails, Boss Cog! The waterwheel bellows are roaring!"
    },
    {
        a: "skillet", b: "pipmew",
        line1: "Heard the Great Kettle bell ring, Pip-Mew? Truffle-Pop is already waiting for fritter crumbs!",
        line2: "Heheh, save the crispy edges for the Poogies, Skillet—they earned them!"
    },
    {
        a: "barley", b: "miso",
        line1: "Taking the carved leaf-skiff out past the blooming lotuses this afternoon, Miso?",
        line2: "Count me in, Barley! I saw three emerald frogs hopping across the lily pads!"
    },
    {
        a: "bramble", b: "nibble",
        line1: "Your cyan spore-lanterns look magical glowing beside the Fairy-Ring at dusk, Nibble!",
        line2: "Thank you, Elder Bramble! Keeps every trail between all three quarters bright and cozy."
    },
    {
        a: "glimmer", b: "fizz",
        line1: "Did your emerald flask just whistle and turn purple again, Fizz?",
        line2: "Heheh—totally planned, Glimmer! Mix one drop of your glowcap dew and it lights up a whole hollow log!"
    },
    {
        a: "flint", b: "sprocket",
        line1: "Nice acorn-pulley mount on the waterwheel shaft, Sprocket—runs smooth as creek silk!",
        line2: "And your copper ladle rivets never budge, Flint! Best three-race workshop under the canopy!"
    },
    {
        a: "nyx", b: "grumble",
        line1: "Brought three polished brass bells from Meowstead, Elder Grumble—how many shiny buttons?",
        line2: "Hmph! Fine ring on those bells, Nyx—four mother-of-pearl buttons AND a pickled radish!"
    },
    {
        a: "chai", b: "clover_f",
        line1: "Steeped a fresh pot of chamomile and forest-honey tea for your throat before tonight's lute set, Clover!",
        line2: "Purr-fect timing, Chai! My paws are warmed up and ready to play by the Great Kettle!"
    },
    {
        a: "barley", b: "twig",
        line1: "Three creek perch on my bamboo line already, Twig—still swearing by goblin spider-twine?",
        line2: "Ha! Just wait till I reel in that giant mud-carp hiding under the lily pad, Barley!"
    },
    {
        a: "bramble", b: "grumble",
        line1: "Look at the plaza, old friend—Mycelin, Felynes, and Goblins sharing one warm soup pot!",
        line2: "Hmph... wouldn't trade this mossy clearing for a mountain of tall-folk gold, Bramble."
    },
    {
        a: "inky", b: "pippin",
        line1: "Any dropped tall-folk notes or shiny buttons on the north root trail today, Pippin?",
        line2: "Scored a brass coat-button AND an Owlet parcel from Widgetwick, Inky!"
    }
];

var VILLAGER_TOPICS = {
    bramble:  { craft: "Elder Counsel & Lore", workplace: "Elder's Hollow-Stump & Kettle Plaza", workTopic: "keeping peace across all three quarters", workDetail: "Brewed dried chanterelle spice and greeted travelers arriving beneath the Giant-Root Archway.", question: "How are all three quarters faring today, Elder?" },
    pipmew:   { craft: "Kettle Broth-Cooking", workplace: "the Great Kettle Plaza", workTopic: "simmering golden chanterelle stew", workDetail: "Tossed wild thyme and sweet root-tubers into the Great Kettle—smells purr-fect!", question: "What's simmering in the Great Kettle today?" },
    glimmer:  { craft: "Spore Alchemy", workplace: "Glowcap Apothecary", workTopic: "distilling cyan luminous lantern oil", workDetail: "Bottled three vials of shimmering dew-nectar for Nibble's twilight spore-lanterns.", question: "Brewing any luminous cyan spore-vials today?" },
    sprocket: { craft: "Root-Tinkering", workplace: "the Waterwheel Scrap-Forge", workTopic: "bolting acorn pulleys and bridge pegs", workDetail: "Reinforced the moss-pegs on West Moss-Log Bridge and tuned the forge pulleys.", question: "What clever pulley contraption are you bolting together?" },
    nibble:   { craft: "Truffle-Scouting & Lantern Watch", workplace: "the stepping-stone trails", workTopic: "trimming cyan spore-lanterns and scouting roots", workDetail: "Sniffed out two giant truffles under the north oak roots and polished every trail lamp!", question: "Spot any fresh truffles along the root trails?" },
    puffkin:  { craft: "Spore & Berry Gardening", workplace: "the NW Spore-Garden & SE Greenhouse", workTopic: "watering glowcaps and woodland berries", workDetail: "Sprinkled cool creek dew over the golden chanterelles—they practically sang!", question: "How are the glowcaps and woodland berries blooming?" },
    inky:     { craft: "Under-Canopy Scribing", workplace: "Crossroads Mail Pavilion", workTopic: "logging Owlet parcels and charting root-trails", workDetail: "Logged a fresh cinnamon-roll parcel from Widgetwick into our three-race cookbook!", question: "Any new Owlet parcels or root-maps at the Pavilion?" },
    bento:    { craft: "Canteen Grilling", workplace: "the Great Kettle & Palico Canteen", workTopic: "grilling creek-trout skewers and fish pies", workDetail: "Seared crispy river-trout skewers over applewood coals—the Poogies nearly stole two!", question: "What's sizzling on the Canteen grill today, Chef?" },
    miso:     { craft: "Guild Scouting", workplace: "Meowstead & Lily-Pad Creek", workTopic: "foraging wild berries and scouting trails", workDetail: "Filled my woven basket with sweet blackberries and spotted frogs on Lily Hollow-Log Bridge!", question: "Find any good foraging spots along the creek, Miso?" },
    nyx:      { craft: "Bell Merchandising", workplace: "Crossroads Market & Bell Parlour", workTopic: "polishing brass bells and bartering ribbons", workDetail: "Traded silk neckerchiefs and tuned three tiny brass bells that chime like rain.", question: "What shiny wares are on your market counter today?" },
    chai:     { craft: "Woodland Tea-Herbalism", workplace: "Bell Parlour & SE Berry Greenhouse", workTopic: "steeping chamomile and glowcap-petal tea", workDetail: "Harvested fragrant mint leaves and steeped a golden pot of honey-chamomile tea.", question: "What soothing woodland tea are you steeping?" },
    flint:    { craft: "Hearth-Smithing", workplace: "the Waterwheel Scrap-Forge", workTopic: "hammering copper kettles and brass bells", workDetail: "Patched the Great Kettle's rim and hammered six gleaming brass bell-molds!", question: "How hot is the copper hearth burning down at the forge?" },
    barley:   { craft: "Creek Angling", workplace: "the Lily-Pad Fishing Pier", workTopic: "casting bamboo lines for speckled creek-trout", workDetail: "Landed a plump silver trout right beside the blooming pink lotuses!", question: "Are the speckled creek-trout biting off the pier?" },
    clover_f: { craft: "Lute Ballads", workplace: "Great Kettle Plaza", workTopic: "strumming three-quarter jigs on my miniature lute", workDetail: "Composed a bouncy new campfire jig that made Bacon-Puff and Truffle-Pop dance!", question: "Got a new lute tune ready for tonight's Kettle feast?" },
    cog:      { craft: "Scrap-Tinkering", workplace: "the Waterwheel Scrap-Forge", workTopic: "wrenching brass gears and creek waterwheels", workDetail: "Greased the Scrapwick waterwheel bearings—the whole boiler's humming like a beetle!", question: "How's the waterwheel boiler holding up today, Cog?" },
    pippin:   { craft: "Button-Scouting", workplace: "Scrapwick Crossroads & north roots", workTopic: "hunting shiny dropped tall-folk buttons", workDetail: "Found a genuine pearl four-hole button tucked right beneath a giant fern frond!", question: "Score any shiny tall-folk buttons on your patrol?" },
    fizz:     { craft: "Goblin Brewmastery", workplace: "Fizz's Bubbling Burrow", workTopic: "concocting sparkling fizz-root cider", workDetail: "Whipped up a batch of Sparkle-Fizz Cider—only ONE tiny purple smoke puff this time!", question: "Everything still intact inside Fizz's Burrow today?" },
    skillet:  { craft: "Campfire Fritter-Frying", workplace: "Great Kettle Plaza & Skillet's Mound", workTopic: "flipping crispy garlic-toadstool fritters", workDetail: "Fried a mountain of crunchy mushroom fritters—everybody came running at the sizzle!", question: "Flipping crispy garlic-toadstool fritters for the feast?" },
    grumble:  { craft: "Hoard-Keeping & Barter", workplace: "Grumble's Shiny Bazaar", workTopic: "appraising brass buttons and shiny pebbles", workDetail: "Polished two rare copper thimbles and swapped fair spices with Elder Bramble.", question: "Any rare shiny treasures come through the Bazaar?" },
    clank:    { craft: "Salvage Forging", workplace: "the Waterwheel Scrap-Forge", workTopic: "riveting salvaged copper hinges and brackets", workDetail: "Hammered twelve copper rivets into the minecart rails without bending a single one!", question: "Hammering sturdy salvage iron down at the forge?" },
    twig:     { craft: "Bog Angling", workplace: "Angler's Dock & hollow-log bridges", workTopic: "dangling spider-twine lines for creek perch", workDetail: "Pulled up two fat creek perch AND a shiny lost tall-folk thimble!", question: "Out-fishing Barley down at Angler's Dock today?" }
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
            [ "Hey " + nmB + ", smells like somebody's frying mushrooms by the Kettle.", "Probably Skillet again, " + nmA + "—never misses a snack hour." ]
        ]);
        return { speakerA: nmA, roleA: vA.role, line1: cozy[0], speakerB: nmB, roleB: vB.role, line2: cozy[1] };
    }

    var pool = null;

    if (context === "rain") {
        pool = [
            [
                "Big raindrops dripping off the canopy leaves today, " + nmB + "—almost got splashed crossing the log bridge!",
                "Ha, tell me about it, " + nmA + ". " + tB.workDetail + " At least the mushrooms love a good drizzle.",
                "True! Glowcaps are gonna be twice as bright tonight."
            ],
            [
                "Good thing the giant oak roots keep most of the downpour off us, eh " + nmB + "?",
                "Seriously! Though my paws are still damp from " + tB.workTopic + "."
            ],
            [
                "Rainy day means hot broth at the Great Kettle, right " + nmB + "?",
                "Already smelling Pip-Mew's stew from here, " + nmA + ". " + tB.workDetail
            ]
        ];
    } else if (context === "snow") {
        pool = [
            [
                "Frost on the fern fronds today, " + nmB + "! You staying warm over at " + tB.workplace + "?",
                "Barely, " + nmA + "! " + tB.workDetail + " Definitely hugging a mug of Chai's tea next.",
                "Smart move—save me a cup if there's any left."
            ],
            [
                "Snow filtering down through the canopy roots looks kinda magical, doesn't it, " + nmB + "?",
                "Sure does, " + nmA + ", long as the creek stepping-stones don't ice over!"
            ]
        ];
    } else if (context === "feast" || context === "night" || (hour !== undefined && (hour >= 19 || hour < 6))) {
        pool = [
            [
                "Grab a mushroom stool by the Kettle fire, " + nmB + "! How'd " + tB.workTopic + " go?",
                "Busy as ever, " + nmA + ". " + tB.workDetail + " Now I'm starving for seconds.",
                "Clover's tuning up the lute too—gonna be a good night."
            ],
            [
                "Nothing beats warm stew and lantern-glow after a shift at " + tA.workplace + ", right " + nmB + "?",
                "You said it, " + nmA + ". " + tB.workDetail
            ],
            [
                "Save me a spot at the button table, " + nmB + "! " + tB.question,
                "Already saved you one, " + nmA + ". " + tB.workDetail + " Grab a fritter before the Poogies snatch 'em!"
            ]
        ];
    } else if (context === "forge") {
        pool = [
            [
                "Creek waterwheel's humming real smooth today, " + nmB + ". " + tB.question,
                "Steady as clockwork, " + nmA + ". " + tB.workDetail,
                "Three-race engineering at its finest, huh?"
            ],
            [
                "Sparks are flying down at Scrapwick Forge, " + nmB + "—how's " + tB.workTopic + " holding up?",
                "Going great, " + nmA + "! " + tB.workDetail
            ]
        ];
    } else if (context === "market" || context === "morning") {
        pool = [
            [
                "Morning, " + nmB + "! Busy around Crossroads Pavilion already—any Owlet mail come in?",
                "Couple parcels from Widgetwick, " + nmA + "! " + tB.workDetail,
                "Ooh, hope one of 'em's cinnamon rolls."
            ],
            [
                "Hey " + nmB + ", early start at " + tB.workplace + "?",
                "Always, " + nmA + ". " + tB.workDetail + " Morning dew's the best time to get things done."
            ]
        ];
    } else {
        pool = [
            [
                "Hey " + nmB + ", got a minute? " + tB.question,
                "Sure thing, " + nmA + "! " + tB.workDetail,
                "Nice—glad to hear it's going smooth."
            ],
            [
                "Just hopped over from " + tA.workplace + ", " + nmB + ". You keeping busy?",
                "You know it, " + nmA + ". " + tB.workDetail + " Catch you at the Great Kettle tonight?"
            ],
            [
                "Crossed the hollow-log bridge and saw the frogs sunning themselves—how's " + tB.workTopic + ", " + nmB + "?",
                "Coming along great, " + nmA + ". " + tB.workDetail,
                "Awesome. Don't work right through supper!"
            ],
            [
                "Afternoon, " + nmB + ". Dappled sun under the roots feels real nice today.",
                "Right? Makes walking between " + tA.workplace + " and " + tB.workplace + " feel like a picnic."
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
