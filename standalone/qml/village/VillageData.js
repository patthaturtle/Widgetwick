// VillageData.js - 12 Villager metadata, building door transitions, street waypoint graph, and dialogue pool.
.pragma library
.import "VillageConfig.js" as Config

var VILLAGERS = [
    {
        id: "ragnar",
        name: "Ragnar",
        role: "Scout",
        sprite: Config.assetUrl("villager_ragnar.png"),
        actionSprite: Config.assetUrl("villager_ragnar_bow.png"),
        home: { x: 1316, y: 326 },
        bed: { x: 1294, y: 328 },     // Scout Cabin west bed (joined to Outskirt Stables)
        work: { x: 1336, y: 442 },    // Outskirts Archery & Scout Training Range (South of East Highway)
        tavern: { x: 142, y: 66 },
        fountain: { x: 200, y: 204 },
        workSpots: [
            { x: 1336, y: 442, dir: 2 },  // Loosing feathered arrows at the straw archery targets south of the stables
            { x: 1404, y: 266, dir: 2 },  // Checking Stormhoof & Frostmane in Horse Paddock
            { x: 1424, y: 326, dir: 1 },  // Grooming horses inside Grand Outskirt Stables
            { x: 1495, y: 372, dir: 2 },  // Patrolling East Highway out of village
            { x: 498,  y: 222, dir: 0 }   // Pausing on the Lakeside Arched Stone Bridge
        ],
        thoughts: [
            "Drawing my recurve ash bow at the training range—three bullseyes in a row!",
            "Stormhoof and Frostmane are loving the fresh clover in the north paddock.",
            "I checked the mountain passes. The realm is peaceful today.",
            "Scouted the digital frontiers—Steam and Epic Games have bounty for us!"
        ]
    },
    {
        id: "leif",
        name: "Leif",
        role: "Innkeeper",
        sprite: Config.assetUrl("villager_leif.png"),
        home: { x: 84, y: 74 },
        bed: { x: 103, y: 64 },       // NW Quarters cozy bed
        work: { x: 212, y: 50 },      // Tavern counter & barrels
        tavern: { x: 212, y: 50 },
        fountain: { x: 220, y: 204 },
        workSpots: [
            { x: 212, y: 50, dir: 0 },  // Bar counter serving
            { x: 244, y: 50, dir: 1 },  // Tapping ale casks
            { x: 184, y: 66, dir: 2 },  // Wiping west feast table
            { x: 256, y: 66, dir: 1 },  // Wiping east feast table
            { x: 230, y: 92, dir: 0 }   // Welcoming guests at hearth
        ],
        thoughts: [
            "Fresh honey mead is tapped and the hearth is roaring warm!",
            "Eighteen stools ready for tonight's tavern feast!",
            "Good ale brings out the best stories in travelers.",
            "The evening feast is the heartbeat of Widgetwick."
        ]
    },
    {
        id: "malik",
        name: "Malik",
        role: "Craftsman",
        sprite: Config.assetUrl("villager_malik.png"),
        actionSprite: Config.assetUrl("villager_malik_chisel.png"),
        home: { x: 420, y: 600 },
        bed: { x: 394, y: 606 },      // Malik's Craftsman Cottage bed
        work: { x: 484, y: 608 },     // Outdoor Joinery Vise Bench
        tavern: { x: 142, y: 92 },
        fountain: { x: 240, y: 204 },
        workSpots: [
            { x: 484, y: 608, dir: 3 }, // Carving & fitting joints at outdoor joinery vise bench
            { x: 470, y: 604, dir: 2 }, // Planing oak chest lid on sawhorses
            { x: 438, y: 602, dir: 3 }, // Inside cottage tool & rune bench
            { x: 996, y: 388, dir: 0 }  // Town Hall joinery check
        ],
        thoughts: [
            "Carving rune-carved oak chest joints at my outdoor vise bench today.",
            "Precision in every peg and dovetail.",
            "Hakon forged sturdy iron rivets for the wagon.",
            "A well-built house outlasts three generations."
        ]
    },
    {
        id: "einar",
        name: "Einar",
        role: "Farmhand",
        sprite: Config.assetUrl("villager_einar.png"),
        actionSprite: Config.assetUrl("villager_einar_hoe.png"),
        home: { x: 438, y: 386 },
        bed: { x: 425, y: 380 },      // Red barn left hayloft bed
        work: { x: 542, y: 374 },     // West Vegetable / Sprout Field
        tavern: { x: 230, y: 92 },
        fountain: { x: 210, y: 222 },
        workSpots: [
            { x: 535, y: 356, dir: 2 }, // Pumpkin & melon furrows
            { x: 552, y: 374, dir: 1 }, // Cabbage & tomato furrow
            { x: 538, y: 396, dir: 2 }, // Carrot & root furrow
            { x: 554, y: 410, dir: 0 }, // South sprout bed
            { x: 438, y: 386, dir: 3 }  // Inside barn checking tools
        ],
        thoughts: [
            "Tending the winter rye and squash shoots in the west field.",
            "The soil is rich; the incoming weather will feed the roots.",
            "Thorfinn and I will have a bountiful harvest this cycle.",
            "Nothing beats the smell of fresh earth in the morning."
        ]
    },
    {
        id: "thorfinn",
        name: "Thorfinn",
        role: "Farmhand",
        sprite: Config.assetUrl("villager_thorfinn.png"),
        actionSprite: Config.assetUrl("villager_thorfinn_hoe.png"),
        home: { x: 454, y: 386 },
        bed: { x: 468, y: 380 },      // Central Red Barn right hayloft bed (alongside Einar!)
        work: { x: 628, y: 374 },     // East Golden Wheat Field
        tavern: { x: 248, y: 92 },
        fountain: { x: 250, y: 222 },
        workSpots: [
            { x: 618, y: 284, dir: 1 }, // North-west wheat furrow
            { x: 656, y: 316, dir: 2 }, // Scarecrow wheat furrow
            { x: 696, y: 362, dir: 1 }, // East golden wheat furrow
            { x: 716, y: 404, dir: 2 }, // Far-east wheat furrow
            { x: 454, y: 386, dir: 3 }, // Central Red Barn grain loft
            { x: 900, y: 604, dir: 3 }  // South Granary Farmhouse sifting grain
        ],
        thoughts: [
            "Turning the golden wheat beds in my blue farmhand vest before nightfall.",
            "Einar and I share the Central Red Barn right beside the fields!",
            "Oskar's giant three-story windmill can grind our entire wheat harvest!",
            "Astrid is waiting on this milled grain for her sourdough loaves."
        ]
    },
    {
        id: "thorold",
        name: "Thorold",
        role: "Lumberjack",
        sprite: Config.assetUrl("villager_thorold.png"),
        actionSprite: Config.assetUrl("villager_thorold_axe.png"),
        home: { x: 1420, y: 168 },
        bed: { x: 1388, y: 171 },     // Upper-right Lumberjack cabin bed
        work: { x: 1350, y: 176 },    // Upper-right Pine Woods Chopping Block
        tavern: { x: 280, y: 66 },
        fountain: { x: 230, y: 226 },
        workSpots: [
            { x: 1350, y: 176, dir: 1 }, // Splitting log billet on chopping block stump
            { x: 1344, y: 158, dir: 1 }, // Felled pine logs & woodpile
            { x: 1342, y: 194, dir: 1 }, // Lower felled pine timber log
            { x: 1354, y: 168, dir: 3 }, // Stacking split firewood near pine edge
            { x: 1420, y: 172, dir: 3 }  // Inside cabin sharpening axe blades
        ],
        thoughts: [
            "Splitting dry pine billets at the chopping block.",
            "My woodcutter's axe is honed sharp as winter frost.",
            "The scent of cedar and pine resin never gets old.",
            "Sigurd requested long pine beams for his shipyard."
        ]
    },
    {
        id: "gunnar",
        name: "Gunnar",
        role: "Fisherman",
        sprite: Config.assetUrl("villager_gunnar.png"),
        actionSprite: Config.assetUrl("villager_gunnar_fish.png"),
        home: { x: 430, y: 176 },
        bed: { x: 404, y: 174 },      // Center Lakeside cabin bed
        work: { x: 701, y: 66 },      // Lake Fishing Pier Tip
        tavern: { x: 160, y: 66 },
        fountain: { x: 230, y: 226 },
        workSpots: [
            { x: 701, y: 66, dir: 3 },  // Pier tip casting line north into the lake
            { x: 701, y: 128, dir: 1 }, // Pier mid walkway & net basket
            { x: 701, y: 222, dir: 3 }, // Pier shore entrance on Lakeside Avenue
            { x: 430, y: 222, dir: 0 }  // Center cabin doorstep
        ],
        thoughts: [
            "The trout are leaping near the pier lilypads today!",
            "Netting silver lake perch for Leif's tavern stew.",
            "Patience by the water brings peaceful thoughts.",
            "The pier lantern casts a beautiful reflection at dusk."
        ]
    },
    {
        id: "arnheid",
        name: "Arnheid",
        role: "Herbalist",
        sprite: Config.assetUrl("villager_arnheid.png"),
        actionSprite: Config.assetUrl("villager_arnheid_herbs.png"),
        home: { x: 88, y: 236 },
        bed: { x: 64, y: 232 },       // Herbalist cottage cozy bed
        work: { x: 96, y: 178 },      // Outdoor Herb Drying Racks & Simmering Cauldron
        tavern: { x: 178, y: 66 },
        fountain: { x: 215, y: 204 },
        workSpots: [
            { x: 96, y: 178, dir: 2 },  // Stirring outdoor herbal cauldron & mortar
            { x: 74, y: 180, dir: 3 },  // Hanging lavender & chamomile on outdoor drying rack
            { x: 88, y: 236, dir: 2 },  // Inside cottage herb drying table
            { x: 104, y: 236, dir: 0 }  // Inside cottage tonic shelf
        ],
        thoughts: [
            "Brewing elderberry and chamomile tonic in the outdoor cauldron.",
            "Fresh lavender sprigs drying on the timber racks outside.",
            "Herbs gathered just before rainfall hold double the potency.",
            "Astrid asked for wild rosemary to bake into her loaves."
        ]
    },
    {
        id: "astrid",
        name: "Astrid",
        role: "Baker",
        sprite: Config.assetUrl("villager_astrid.png"),
        actionSprite: Config.assetUrl("villager_astrid_peel.png"),
        home: { x: 390, y: 512 },
        bed: { x: 418, y: 502 },      // Creekside Bakery bedroom bed
        work: { x: 444, y: 530 },     // Outdoor Bread Cooling Rack & Brick Oven
        tavern: { x: 230, y: 66 },
        fountain: { x: 230, y: 226 },
        workSpots: [
            { x: 444, y: 530, dir: 3 }, // Loading steaming sourdough onto outdoor cooling rack
            { x: 380, y: 506, dir: 3 }, // Inside brick bread oven with wooden peel
            { x: 396, y: 506, dir: 1 }, // Dough kneading bench
            { x: 390, y: 552, dir: 0 }  // Bakery storefront on Creekside Lane
        ],
        thoughts: [
            "Sourdough loaves are crusty and steaming on the outdoor cooling rack!",
            "The sweet aroma of cinnamon rolls drifts across the plaza.",
            "Oskar and Thorfinn brought top-grade stone-ground flour this morning.",
            "A warm loaf brings a smile to every villager's face."
        ]
    },
    {
        id: "sigurd",
        name: "Sigurd",
        role: "Carpenter",
        sprite: Config.assetUrl("villager_sigurd.png"),
        actionSprite: Config.assetUrl("villager_sigurd_saw.png"),
        home: { x: 800, y: 176 },
        bed: { x: 772, y: 174 },      // Carpenter workshop bed
        work: { x: 880, y: 184 },     // Outdoor Boatwright Shipyard & Skiff Hull
        tavern: { x: 298, y: 66 },
        fountain: { x: 245, y: 204 },
        workSpots: [
            { x: 880, y: 184, dir: 3 }, // Shaping clinker skiff ribs on outdoor shipyard stocks
            { x: 880, y: 198, dir: 3 }, // Planing oak planks at outdoor sawbuck bench
            { x: 818, y: 174, dir: 2 }, // Inside workshop joinery bench
            { x: 800, y: 222, dir: 0 }  // Workshop front porch on Lakeside Avenue
        ],
        thoughts: [
            "Fitting curved oak ribs onto the new lake skiff in the shipyard!",
            "Clean shavings and strong timber—that's honest craftsmanship.",
            "Thorold felled some magnificent straight spruce trunks for us.",
            "Checking the tavern roof shingles before the rain hits."
        ]
    },
    {
        id: "hakon",
        name: "Hakon",
        role: "Blacksmith",
        sprite: Config.assetUrl("villager_hakon.png"),
        actionSprite: Config.assetUrl("villager_hakon_hammer.png"),
        home: { x: 342, y: 380 },
        bed: { x: 368, y: 378 },      // Blacksmith forge rear bed
        work: { x: 336, y: 318 },     // Outdoor Forge Yard Anvil & Blast Furnace
        tavern: { x: 280, y: 92 },
        fountain: { x: 220, y: 222 },
        workSpots: [
            { x: 336, y: 318, dir: 3 }, // Hammering red-hot steel at outdoor horned anvil
            { x: 318, y: 316, dir: 1 }, // Pumping double bellows at outdoor blast furnace
            { x: 354, y: 318, dir: 3 }, // Quenching hot blades in outdoor water barrel
            { x: 332, y: 378, dir: 1 }  // Inside forge shop anvil
        ],
        thoughts: [
            "Hammering high-carbon steel scythes on the outdoor courtyard anvil!",
            "The blast furnace burns white-hot when the double bellows pump.",
            "Thorold's axe heads are quenched and tempered to never chip.",
            "Shoeing Ragnar's horse Stormhoof with sturdy iron plates."
        ]
    },
    {
        id: "freya",
        name: "Freya",
        role: "Weaver",
        sprite: Config.assetUrl("villager_freya.png"),
        actionSprite: Config.assetUrl("villager_freya_loom.png"),
        home: { x: 842, y: 384 },
        bed: { x: 810, y: 389 },      // Weaver cabin blanket bed
        work: { x: 910, y: 408 },     // Outdoor Dye Vats & Tapestry Frame
        tavern: { x: 316, y: 66 },
        fountain: { x: 235, y: 222 },
        workSpots: [
            { x: 910, y: 408, dir: 3 }, // Stirring outdoor indigo & crimson dye vats
            { x: 910, y: 394, dir: 3 }, // Stretching wool blanket on outdoor tapestry frame
            { x: 836, y: 384, dir: 3 }, // Weaving on indoor timber loom
            { x: 842, y: 442, dir: 0 }  // Finished wool blanket display on South Avenue
        ],
        thoughts: [
            "Weaving warm wool tartan blankets and stretching them on the yard frame!",
            "The outdoor indigo and madder crimson dye vats are bubbling nicely.",
            "Arnheid provided golden saffron roots for our yellow dye.",
            "Widgetwick wool coats will keep everyone snug through winter."
        ]
    },
    {
        id: "ingrid",
        name: "Ingrid",
        role: "Merchant",
        sprite: Config.assetUrl("villager_ingrid.png"),
        home: { x: 686, y: 502 },
        bed: { x: 660, y: 508 },      // Ingrid's Merchant Cottage bed (above Soren's Amphitheater Stage)
        work: { x: 190, y: 174 },     // 3-Stall Market Square
        tavern: { x: 160, y: 92 },
        fountain: { x: 216, y: 194 },
        workSpots: [
            { x: 190, y: 174, dir: 3 }, // Tending NW Crimson Produce & Honey Stall
            { x: 270, y: 174, dir: 3 }, // Tending NE Cobalt Bakery & Fishmonger Stall
            { x: 214, y: 240, dir: 1 }, // Tending SW Emerald Artisan Crafts & Textiles Stall
            { x: 254, y: 244, dir: 2 }, // Unloading crates at the Wooden Merchant Handcart
            { x: 686, y: 506, dir: 3 }  // Checking ledger in Merchant Cottage
        ],
        thoughts: [
            "Three full market stalls around the fountain—produce, baked goods, and fine crafts!",
            "Morning market brings the whole village together in the plaza.",
            "Tove's wildflower honey and Gunnar's trout sell out before noon!",
            "Just wheeled a fresh handcart of grain sacks into the market square."
        ]
    },
    {
        id: "soren",
        name: "Soren",
        role: "Bard",
        sprite: Config.assetUrl("villager_soren.png"),
        actionSprite: Config.assetUrl("villager_soren_lute.png"),
        home: { x: 640, y: 600 },
        bed: { x: 616, y: 606 },      // Soren's Bard Cottage bed
        work: { x: 718, y: 602 },     // Amphitheater Bard Stage
        tavern: { x: 248, y: 66 },
        fountain: { x: 230, y: 226 },
        workSpots: [
            { x: 718, y: 602, dir: 0 }, // Performing lute ballads on the Amphitheater Stage
            { x: 230, y: 226, dir: 0 }, // Playing lute by the fountain
            { x: 200, y: 182, dir: 3 }, // Entertaining the Morning Market
            { x: 136, y: 290, dir: 0 }  // Rehearsing stories at Campfire Clearing
        ],
        thoughts: [
            "Strumming my lute under the crimson-and-gold stage bunting!",
            "Every villager in Widgetwick has a story worth singing.",
            "The fountain's gentle splash makes a fine rhythm for ballads.",
            "Come evening, gather by the embers for a tale of the northern peaks!"
        ]
    },
    {
        id: "tove",
        name: "Tove",
        role: "Beekeeper",
        sprite: Config.assetUrl("villager_tove.png"),
        actionSprite: Config.assetUrl("villager_tove_smoker.png"),
        home: { x: 1060, y: 168 },
        bed: { x: 1036, y: 174 },     // Tove's Apiary Cottage bed
        work: { x: 1138, y: 172 },    // Apiary Beehives Yard
        tavern: { x: 298, y: 92 },
        fountain: { x: 244, y: 214 },
        workSpots: [
            { x: 1138, y: 172, dir: 1 }, // Smoking & tending the straw skeps and honey supers
            { x: 1164, y: 176, dir: 2 }, // Bottling golden honey jars at the extractor table
            { x: 1138, y: 186, dir: 1 }, // Inspecting lower skep beehive frames
            { x: 1060, y: 176, dir: 3 }  // Pouring beeswax candles in Apiary Cottage
        ],
        thoughts: [
            "A gentle puff from my brass smoker keeps the clover bees calm!",
            "Golden wildflower honey—Leif uses it for his finest tavern mead.",
            "Filled three fresh jars at the outdoor honey table this morning.",
            "Calm bees make for a peaceful village."
        ]
    },
    {
        id: "bram",
        name: "Bram",
        role: "Woodcarver",
        sprite: Config.assetUrl("villager_bram.png"),
        actionSprite: Config.assetUrl("villager_bram_carve.png"),
        home: { x: 1150, y: 389 },
        bed: { x: 1124, y: 395 },     // Bram's Woodcarving Workshop bed
        work: { x: 1214, y: 404 },    // Outdoor Woodcarving Bench & Block
        tavern: { x: 178, y: 92 },
        fountain: { x: 220, y: 204 },
        workSpots: [
            { x: 1214, y: 404, dir: 3 }, // Whittling wooden duck decoys & bowls in carving yard
            { x: 1168, y: 389, dir: 2 }, // Inside workshop carving bench
            { x: 1350, y: 180, dir: 1 }, // Selecting seasoned knots with Thorold
            { x: 214, y: 176, dir: 3 }  // Delivering carvings to Market Square
        ],
        thoughts: [
            "Whittling little wooden ducks at my outdoor carving bench!",
            "Sigurd taught me how to read the grain before the first chisel cut.",
            "Carved oak spoons sell fast at Ingrid's morning market stall.",
            "My workshop on South Avenue smells of fresh cedar shavings."
        ]
    },
    {
        id: "klara",
        name: "Klara",
        role: "Cartographer",
        sprite: Config.assetUrl("villager_klara.png"),
        home: { x: 1260, y: 168 },
        bed: { x: 1232, y: 174 },     // Klara's Cartography Studio bed
        work: { x: 1280, y: 168 },    // Cartography Drafting Desk
        tavern: { x: 316, y: 92 },
        fountain: { x: 242, y: 204 },
        workSpots: [
            { x: 1280, y: 168, dir: 3 }, // Drafting parchment maps at desk
            { x: 498,  y: 442, dir: 0 }, // Watching the creek from the South Ave Arched Stone Bridge
            { x: 996,  y: 388, dir: 0 }, // Updating the Town Hall valley map
            { x: 701,  y: 128, dir: 0 }  // Charting the northern shoreline
        ],
        thoughts: [
            "Charting the hidden coves beyond the northern pines.",
            "Ragnar's mountain trail notes are a treasure for my valley map.",
            "Nothing beats stargazing from the east ridge after sunset.",
            "Ink, compass, and a warm lantern—everything a cartographer needs."
        ]
    },
    {
        id: "maren",
        name: "Maren",
        role: "Orchardist",
        sprite: Config.assetUrl("villager_maren.png"),
        actionSprite: Config.assetUrl("villager_maren_water.png"),
        home: { x: 1160, y: 584 },
        bed: { x: 1139, y: 588 },     // East Red Barn left hayloft bed
        work: { x: 1056, y: 562 },    // Outdoor Cider Press & East Berry Field
        tavern: { x: 192, y: 66 },
        fountain: { x: 520, y: 660 },
        workSpots: [
            { x: 1056, y: 562, dir: 0 }, // Pressing fresh apples & berries at outdoor cider press
            { x: 1054, y: 472, dir: 3 }, // Picking red & golden apples from the orchard harvest ladders
            { x: 1015, y: 500, dir: 2 }, // Tending raspberry & blueberry rows
            { x: 1160, y: 588, dir: 3 }  // Sorting fruit crates in Orchard Barn
        ],
        thoughts: [
            "The screw cider press is squeezing golden apple-berry nectar today!",
            "Climbing the orchard ladders to pick crisp red and russet apples!",
            "Astrid's berry tarts taste twice as sweet with fresh orchard harvest.",
            "The East Apple Grove and Berry Field are thriving beside Garden Lane."
        ]
    },
    {
        id: "rowan",
        name: "Rowan",
        role: "Potter",
        sprite: Config.assetUrl("villager_rowan.png"),
        actionSprite: Config.assetUrl("villager_rowan_wheel.png"),
        home: { x: 1340, y: 560 },
        bed: { x: 1314, y: 566 },     // Potter's Kiln & Studio bed
        work: { x: 1402, y: 580 },    // Outdoor Kick-Wheel & Beehive Dome Brick Kiln
        tavern: { x: 212, y: 66 },
        fountain: { x: 520, y: 660 },
        workSpots: [
            { x: 1402, y: 580, dir: 3 }, // Throwing clay amphorae on outdoor spinning kick-wheel
            { x: 1418, y: 566, dir: 3 }, // Firing glazed stoneware in the Beehive Dome Brick Kiln
            { x: 1356, y: 560, dir: 2 }, // Inside studio glazing table
            { x: 874, y: 510, dir: 0 }   // Gathering wild lavender ash for glaze
        ],
        thoughts: [
            "Throwing river-clay honey jars on my outdoor kick-wheel!",
            "The beehive dome brick kiln is roaring hot—not a single cracked mug today.",
            "Leif ordered a dozen new stoneware ale tankards for the tavern.",
            "River clay from the lakeshore throws smooth as silk."
        ]
    },
    {
        id: "alden",
        name: "Alden",
        role: "Shepherd",
        sprite: Config.assetUrl("villager_alden.png"),
        actionSprite: Config.assetUrl("villager_alden_fork.png"),
        home: { x: 200, y: 600 },
        bed: { x: 176, y: 606 },      // Shepherd's Cottage bed (relocated to South Meadow Lane)
        work: { x: 390, y: 726 },     // South Shepherd's Pasture Shelter & Hay Feeder
        tavern: { x: 212, y: 92 },
        fountain: { x: 520, y: 660 },
        workSpots: [
            { x: 390, y: 726, dir: 3 }, // Pitching sweet hay into the pasture feeder
            { x: 204, y: 730, dir: 1 }, // Laying fresh golden straw inside the Warm Sheep & Pig Barn
            { x: 148, y: 504, dir: 2 }, // Checking the 8-sheep flock grazing on the center-left grassland expanse with Bran & Pippa
            { x: 282, y: 728, dir: 3 }, // Filling the iron-banded oak water trough
            { x: 482, y: 726, dir: 2 }, // Washing fleece & stacking hay bales
            { x: 200, y: 604, dir: 3 }  // Resting in Shepherd's Cottage
        ],
        thoughts: [
            "Bran and Pippa drive all eight sheep up Shepherd's Lane to the big western meadow every morning!",
            "Pitching fresh golden hay into the pasture shelter for Woolly, Clover, Bramble, and the flock!",
            "Washed a tub of soft white fleece ready for Freya's weaving loom.",
            "With eight sheep to herd across the open grassland, Bran and Pippa earn their supper by the hearth."
        ]
    },
    {
        id: "oskar",
        name: "Oskar",
        role: "Miller",
        sprite: Config.assetUrl("villager_oskar.png"),
        actionSprite: Config.assetUrl("villager_oskar_shovel.png"),
        home: { x: 1020, y: 730 },
        bed: { x: 994, y: 736 },      // Windmill Cottage bed
        work: { x: 1100, y: 754 },    // Monumental 3-Story Windmill Grinding Deck & Hopper
        tavern: { x: 152, y: 46 },
        fountain: { x: 520, y: 660 },
        workSpots: [
            { x: 1100, y: 754, dir: 3 }, // Scooping golden grain into the giant revolving millstone hopper
            { x: 1136, y: 760, dir: 3 }, // Hauling flour sacks at the 3-story Windmill's arched cargo doors
            { x: 1020, y: 734, dir: 3 }, // Inspecting spare gears inside cottage
            { x: 900, y: 660, dir: 1 }   // Picking up wheat from Thorfinn
        ],
        thoughts: [
            "Our three-story stone windmill towers over the entire southern meadow!",
            "Stone-ground wheat flour—Astrid's loaves rise twice as tall with it.",
            "The giant lattice sails catch every breeze blowing off the lake.",
            "You can hear the heavy millstones humming from across the village."
        ]
    },
    {
        id: "lina",
        name: "Linus",
        role: "Golem Watchman",
        neverSleeps: true,
        sprite: Config.assetUrl("villager_lina.png"),
        actionSprite: Config.assetUrl("villager_lina_lamp.png"),
        home: { x: 1340, y: 706 },
        bed: { x: 1340, y: 706 },      // Stone golems never sleep—stands guard at the Mage's Tower
        work: { x: 1406, y: 718 },     // Mage's Tower Arcane Crystal Pedestal & helper rounds
        tavern: { x: 1340, y: 706 },
        fountain: { x: 230, y: 226 },
        workSpots: [
            { x: 1406, y: 718, dir: 3 }, // Tending the glowing Arcane Crystal Pedestal outside the Mage's Tower
            { x: 1340, y: 706, dir: 3 }, // Assisting Mage Aldric by the glowing rune circle
            { x: 1364, y: 718, dir: 3 }, // Sorting potion barrels & crystal flasks inside the Mage's Tower
            { x: 1340, y: 748, dir: 0 }  // Standing quiet stone sentry at the Mage's Tower doorway
        ],
        thoughts: [
            "Stone does not tire. I guard the village avenues all night and help Aldric by day.",
            "Aldric grumbles loudly, yet he always waters the little sprout on my head when he thinks I don't notice.",
            "Every street lamp wick is trimmed and ready for my dusk rounds.",
            "The arcane crystal hums softly—just like the river stones I was carved from."
        ]
    },
    {
        id: "henrik",
        name: "Henrik",
        role: "Cobbler",
        sprite: Config.assetUrl("villager_henrik.png"),
        actionSprite: Config.assetUrl("villager_henrik_cobble.png"),
        home: { x: 634, y: 730 },
        bed: { x: 608, y: 736 },       // Relocated Cobbler's Workshop bed
        work: { x: 694, y: 736 },      // Outdoor Tanning Frame & Cobbler's Last Bench
        tavern: { x: 232, y: 46 },
        fountain: { x: 520, y: 660 },
        workSpots: [
            { x: 694, y: 736, dir: 3 },  // Hammering oak-tanned soles on the outdoor cobbler's bench
            { x: 654, y: 726, dir: 2 },  // Inside workshop stitching bench
            { x: 200, y: 174, dir: 3 },  // Delivering boots to Ingrid's stall
            { x: 1424, y: 372, dir: 3 }  // Fitting Stormhoof's saddle for Ragnar
        ],
        thoughts: [
            "Stretched a fresh oak-tanned leather hide on the outdoor frame by the creek!",
            "Ragnar's riding boots needed fresh heel plates after last week's patrol.",
            "The smell of beeswax and oiled leather fills my new creekside workshop.",
            "Every villager walks lighter in a well-fitted pair of boots."
        ]
    },
    {
        id: "aldric",
        name: "Aldric",
        role: "Arcane Mage",
        worksLate: true,
        sleepStartHour: 2,
        sleepEndHour: 6,
        sprite: Config.assetUrl("villager_aldric.png"),
        home: { x: 1340, y: 706 },
        bed: { x: 1312, y: 692 },      // Mage's Tower indigo bed (reluctant 02:00-06:00 nap)
        work: { x: 1368, y: 702 },     // Arcane Crystal & Alchemy Workbench
        tavern: { x: 1340, y: 706 },   // Refuses tavern gatherings—works late in his tower!
        fountain: { x: 1340, y: 706 },
        workSpots: [
            { x: 1368, y: 702, dir: 3 }, // Scowling over the glowing crystal orb & grimoire
            { x: 1340, y: 706, dir: 0 }, // Pacing the inlaid Arcane Rune Circle muttering incantations
            { x: 1346, y: 682, dir: 3 }, // Rummaging through dusty arcane bookshelves
            { x: 1406, y: 718, dir: 3 }  // Inspecting the outdoor Arcane Crystal Pedestal
        ],
        thoughts: [
            "Hmph! Do NOT interrupt me—one stray syllable and this cauldron turns into a toad!",
            "Why do villagers insist on clomping past my tower at all hours?!",
            "At least Linus doesn't chatter while he carries my crystal flasks.",
            "Sleep is a terrible waste of perfectly good midnight research hours!"
        ]
    },
    {
        id: "vera",
        name: "Vera",
        role: "Chronicler",
        sprite: Config.assetUrl("villager_vera.png"),
        home: { x: 800, y: 730 },
        bed: { x: 776, y: 736 },      // Chronicler's Cottage bed
        work: { x: 800, y: 678 },     // Village Stone Shrine & Belfry
        tavern: { x: 292, y: 46 },
        fountain: { x: 256, y: 162 },
        workSpots: [
            { x: 800, y: 678, dir: 3 }, // Tending the Carved Stone Shrine & Bronze Bell
            { x: 996, y: 388, dir: 0 }, // Archiving records in Town Hall Library
            { x: 256, y: 162, dir: 3 }, // Posting wax-sealed scrolls on the Plaza Notice Board
            { x: 800, y: 734, dir: 3 }  // Writing village chronicles in her cottage
        ],
        thoughts: [
            "Recording today's harvest and campfire stories in the village ledger.",
            "Pinned fresh wax-sealed scrolls under the Plaza Notice Board roof!",
            "The bronze bell in our carved stone belfry rings clear across the meadow.",
            "Klara's maps and Soren's ballads belong together in our archives."
        ]
    },
    {
        id: "bryn",
        name: "Bryn",
        role: "Herb Gardener",
        sprite: Config.assetUrl("villager_bryn.png"),
        actionSprite: Config.assetUrl("villager_bryn_water.png"),
        home: { x: 1160, y: 584 },
        bed: { x: 1182, y: 588 },     // East Red Barn right hayloft bed
        work: { x: 868, y: 510 },     // East Lavender & Herb Meadow
        tavern: { x: 266, y: 46 },
        fountain: { x: 520, y: 660 },
        workSpots: [
            { x: 868, y: 510, dir: 0 },  // Watering purple lavender spikes
            { x: 822, y: 498, dir: 2 },  // Watering golden chamomile rows
            { x: 916, y: 526, dir: 1 },  // Tending eastern herb rows
            { x: 1160, y: 590, dir: 3 }  // Sorting dried herbs in East Red Barn
        ],
        thoughts: [
            "Watering the purple lavender rows—they smell heavenly in the sun!",
            "Arnheid and I trade chamomile and elderberry bundles every week.",
            "Bees from Tove's apiary love visiting our golden herb blossoms.",
            "The new Garden Lane makes carrying water from the south well so easy."
        ]
    },
    {
        id: "toby",
        name: "Toby",
        role: "Aspiring Scout",
        isChild: true,
        guardian: "astrid",
        sprite: Config.assetUrl("villager_toby.png"),
        home: { x: 390, y: 512 },
        bed: { x: 362, y: 516 },       // Shared bedroom at Astrid's Bakery
        work: { x: 214, y: 204 },      // Playing tag around Fountain Plaza
        tavern: { x: 390, y: 512 },    // Home with Astrid in the evening
        fountain: { x: 214, y: 204 },
        workSpots: [
            { x: 178, y: 394, dir: 3 },  // Sitting at front-left desk in the Village Schoolhouse
            { x: 214, y: 204, dir: 2 },  // Playing tag around Fountain Plaza
            { x: 498, y: 222, dir: 0 },  // Racing across the Lakeside Stone Bridge
            { x: 1320, y: 442, dir: 2 }, // Watching Ragnar shoot at the Archery Range
            { x: 342, y: 442, dir: 3 },  // Asking Hakon for a wooden practice sword
            { x: 444, y: 530, dir: 3 }   // Sneaking warm bread rolls from Astrid's bakery
        ],
        thoughts: [
            "Bet I can race you to the stone bridge and back!",
            "Ragnar said if I practice hard, I can be a Frontier Scout one day!",
            "Mom's cinnamon rolls smell SO good from across the plaza!",
            "Hakon promised to whittle me a wooden practice shield!"
        ]
    },
    {
        id: "pippa",
        name: "Pippa",
        role: "Berry Runner",
        isChild: true,
        guardian: "leif",
        sprite: Config.assetUrl("villager_pippa.png"),
        home: { x: 76, y: 78 },
        bed: { x: 105, y: 98 },         // Shared NW Tavern Quarters with Leif
        work: { x: 280, y: 204 },      // Playing by the Plaza Fountain
        tavern: { x: 168, y: 92 },     // Cozy by Leif's Tavern hearth before bedtime
        fountain: { x: 280, y: 204 },
        workSpots: [
            { x: 220, y: 394, dir: 3 },  // Sitting at front-right desk in the Village Schoolhouse
            { x: 280, y: 204, dir: 1 },  // Splashing fingers at Fountain Plaza
            { x: 701, y: 128, dir: 1 },  // Feeding bread crumbs to Pip & Dilly on the pier
            { x: 1120, y: 632, dir: 3 }, // Picking berries near Maren's Orchard
            { x: 720, y: 618, dir: 3 },  // Listening to Soren's lute at the Bard Stage
            { x: 190, y: 174, dir: 3 }   // Browsing honey jars at the Crimson Market Stall
        ],
        thoughts: [
            "Pip and Dilly swam right up to the pier for my bread crumbs!",
            "Dad lets me taste-test the spiced apple cider at the tavern!",
            "Maren gave me a whole pocketful of sweet blackberries!",
            "Soren taught me how to clap along to the harvest jig!"
        ]
    },
    {
        id: "milo",
        name: "Milo",
        role: "Meadow Explorer",
        isChild: true,
        guardian: "arnheid",
        sprite: Config.assetUrl("villager_milo.png"),
        home: { x: 96, y: 236 },
        bed: { x: 114, y: 245 },        // Shared West Herbalist Cottage with Arnheid
        work: { x: 520, y: 660 },      // Exploring the South Creek & Well
        tavern: { x: 128, y: 290 },    // Sitting by the Plaza Campfire before bedtime
        fountain: { x: 230, y: 222 },
        workSpots: [
            { x: 178, y: 409, dir: 3 },  // Sitting at back-left desk in the Village Schoolhouse
            { x: 520, y: 660, dir: 0 },  // Looking for frogs near the South Creek & Pond
            { x: 272, y: 730, dir: 2 },  // Counting sheep at Alden's Pasture fence
            { x: 868, y: 520, dir: 3 },  // Smelling Bryn's purple lavender rows
            { x: 128, y: 290, dir: 2 },  // Collecting pinecones by the Campfire
            { x: 96,  y: 196, dir: 0 }   // Helping Aunt Arnheid sort clover leaves
        ],
        thoughts: [
            "I found a shiny blue pebble by the south creek!",
            "Aunt Arnheid showed me which mint leaves smell like peppermint.",
            "Alden's fluffy sheep let me pat their noses over the fence!",
            "I think I saw a baby frog hop right under the stone bridge!"
        ]
    },
    {
        id: "nora",
        name: "Nora",
        role: "Ribbon Maker",
        isChild: true,
        guardian: "freya",
        sprite: Config.assetUrl("villager_nora.png"),
        home: { x: 852, y: 386 },
        bed: { x: 876, y: 409 },       // Shared Weaver's Cottage with Freya
        work: { x: 248, y: 226 },      // Playing with Toby & Pippa in Fountain Plaza
        tavern: { x: 852, y: 386 },    // Home with Freya in the evening
        fountain: { x: 230, y: 226 },
        workSpots: [
            { x: 220, y: 409, dir: 3 },  // Sitting at back-right desk in the Village Schoolhouse
            { x: 230, y: 226, dir: 3 },  // Weaving daisy chains by Fountain Plaza
            { x: 190, y: 256, dir: 3 },  // Admiring ribbons at the Emerald Craft Stall
            { x: 800, y: 690, dir: 3 },  // Leaving wildflower crowns at the Stone Shrine
            { x: 1296, y: 608, dir: 2 }, // Watching Rowan spin clay at the Pottery Kiln
            { x: 896, y: 410, dir: 1 }   // Sorting colored yarn scraps by Freya's loom
        ],
        thoughts: [
            "Mom taught me how to braid three colors of ribbon at once!",
            "I'm making daisy crowns for Pippa, Milo, and Toby!",
            "Rowan let me paint a little flower on a tiny clay cup!",
            "Toby tried to outrun me around the fountain, but I tagged him first!"
        ]
    },
    {
        id: "halvar",
        name: "Halvar",
        role: "Elder Forester",
        sprite: Config.assetUrl("villager_halvar.png"),
        home: { x: 910, y: 736 },
        bed: { x: 878, y: 728 },       // Forester & Clockmaker Lodge west green bed
        work: { x: 878, y: 748 },      // Forester trail desk & supply crate
        tavern: { x: 244, y: 52 },
        fountain: { x: 230, y: 222 },
        workSpots: [
            { x: 878, y: 748, dir: 3 },  // Sorting trail maps & timber logs in his lodge
            { x: 128, y: 290, dir: 2 },  // Sharing old trail lore by the Plaza Campfire
            { x: 996, y: 388, dir: 0 },  // Reviewing wildlife logs in Meadow Lodge
            { x: 1360, y: 222, dir: 2 }  // Checking the eastern pines near Thorold's Lumberyard
        ],
        thoughts: [
            "The valley pines are older than any roof in Widgetwick—listen and they'll tell you the weather.",
            "Saved a warm seat by the campfire for anyone wanting an old mountain tale.",
            "Vera's owl eyes catch every detail in the lodge ledgers!",
            "Good sturdy boots and a patient pace will carry you over any ridge."
        ]
    },
    {
        id: "fenn",
        name: "Fenn",
        role: "Clockmaker",
        sprite: Config.assetUrl("villager_fenn.png"),
        home: { x: 910, y: 736 },
        bed: { x: 942, y: 728 },       // Forester & Clockmaker Lodge east blue bed
        work: { x: 910, y: 742 },      // Indoor Clockmaker Workbench
        tavern: { x: 266, y: 52 },
        fountain: { x: 256, y: 174 },
        workSpots: [
            { x: 910, y: 742, dir: 3 },  // Calibrating pocket watches at his Clockmaker Workbench
            { x: 1020, y: 784, dir: 3 }, // Tuning brass gears by the Grand Windmill
            { x: 342, y: 442, dir: 3 },  // Picking up fine brass springs from Hakon's Forge
            { x: 256, y: 174, dir: 3 }   // Trading spyglass lenses at Market Square
        ],
        thoughts: [
            "Goggles down—one tiny brass escapement spring left to set!",
            "Reynard and I spent all morning comparing gear ratios for the windmill.",
            "If you hear a soft ticking in our lodge, that's my new chime clock!",
            "Hakon's tempered steel springs keep time to the very second."
        ]
    },
    {
        id: "otto",
        name: "Otto",
        role: "River Ferryman",
        sprite: Config.assetUrl("villager_otto.png"),
        home: { x: 570, y: 176 },
        bed: { x: 536, y: 166 },       // Otter Lakeside Boathouse double bed (west side)
        work: { x: 552, y: 188 },      // Oar & Tackle Workbench inside Lakeside Boathouse (SW)
        tavern: { x: 218, y: 52 },
        fountain: { x: 498, y: 222 },
        workSpots: [
            { x: 552, y: 188, dir: 1 },  // Repairing oars & fishing tackle in the Lakeside Boathouse
            { x: 701, y: 128, dir: 1 },  // Checking ropes & skiff on the Lakeside Pier
            { x: 498, y: 222, dir: 0 },  // Watching the creek current from the North Stone Bridge
            { x: 800, y: 222, dir: 3 }   // Chatting hull planks with Sigurd at the Boatyard
        ],
        thoughts: [
            "Best knit beanie in the valley—keeps the lake spray right out of my ears!",
            "Kip already beat my record for skipping flat stones across the cove.",
            "Mina's braided nets haul twice as cleanly as any rope in the harbor.",
            "The creek is crystal clear today—perfect weather for a paddle!"
        ]
    },
    {
        id: "mina",
        name: "Mina",
        role: "Net Weaver",
        sprite: Config.assetUrl("villager_mina.png"),
        home: { x: 570, y: 176 },
        bed: { x: 548, y: 166 },       // Otter Lakeside Boathouse double bed (east side, beside Otto!)
        work: { x: 602, y: 168 },      // Net-Weaving Table inside Lakeside Boathouse
        tavern: { x: 204, y: 52 },
        fountain: { x: 258, y: 174 },
        workSpots: [
            { x: 602, y: 168, dir: 3 },  // Braiding linen river nets at her Boathouse worktable
            { x: 498, y: 222, dir: 0 },  // Checking fish traps by the Lakeside Stone Bridge
            { x: 258, y: 174, dir: 3 },  // Visiting the Cobalt Bakery & Fishmonger Stall
            { x: 842, y: 442, dir: 3 }   // Trading linen twine with Freya at the Weaver's Loom
        ],
        thoughts: [
            "Double-knotted every mesh—not a single trout will slip through today!",
            "Otto and Kip came home soaked from head to tail again, grinning ear to ear.",
            "Freya spun the softest linen cord for my new river nets.",
            "Picked up warm honey rolls from Astrid for the family supper!"
        ]
    },
    {
        id: "kip",
        name: "Kip",
        role: "Pebble Diver",
        isChild: true,
        guardian: "otto",
        sprite: Config.assetUrl("villager_kip.png"),
        home: { x: 570, y: 176 },
        bed: { x: 604, y: 183 },       // Otter Lakeside Boathouse kid cot (SE corner)
        work: { x: 498, y: 222 },      // Splashing near the Lakeside Stone Bridge
        tavern: { x: 570, y: 176 },    // Home with Otto & Mina in the evening
        fountain: { x: 230, y: 214 },
        workSpots: [
            { x: 178, y: 394, dir: 3 },  // Sitting at a desk in the Village Schoolhouse
            { x: 498, y: 222, dir: 0 },  // Counting shiny river pebbles by the Stone Bridge
            { x: 701, y: 128, dir: 1 },  // Waving at Pip & Dilly from the Lakeside Pier
            { x: 230, y: 214, dir: 2 },  // Playing tag around Fountain Plaza with Kit & Toby
            { x: 520, y: 660, dir: 0 }   // Exploring the South Creek & Well
        ],
        thoughts: [
            "Look! I found a smooth green river pebble shaped just like a fish!",
            "Dad says I can help steer the skiff once I learn all the knots!",
            "Kit and I are racing from the fountain to the bridge—winner gets a berry tart!",
            "Mom tied my yellow neckerchief extra tight so it won't fly off!"
        ]
    },
    {
        id: "reynard",
        name: "Reynard",
        role: "Woodland Tinker",
        sprite: Config.assetUrl("villager_reynard.png"),
        home: { x: 892, y: 604 },
        bed: { x: 854, y: 594 },       // Fox Family Farmhouse double bed (west side)
        work: { x: 924, y: 596 },      // Brass Tinker Workbench inside Farmhouse
        tavern: { x: 280, y: 52 },
        fountain: { x: 190, y: 220 },
        workSpots: [
            { x: 924, y: 596, dir: 3 },  // Tinkering with brass gears at his Farmhouse Workbench
            { x: 420, y: 660, dir: 3 },  // Sharing joinery sketches with Malik's Workshop
            { x: 190, y: 220, dir: 0 },  // Showing brass trinkets at the Emerald Craft Stall
            { x: 910, y: 742, dir: 3 }   // Comparing clockwork diagrams with Fenn at his Lodge
        ],
        thoughts: [
            "A sharp nose for cedar wood and a steady paw for brass gears—that's the tinker's way!",
            "Faye's berry-dyed silk ribbons sold out before noon at Market Square.",
            "Kit hid three shiny acorns inside my tool satchel again!",
            "Fenn and I are designing a self-ringing bell for the south well."
        ]
    },
    {
        id: "faye",
        name: "Faye",
        role: "Silk Dyer",
        sprite: Config.assetUrl("villager_faye.png"),
        home: { x: 892, y: 604 },
        bed: { x: 866, y: 594 },       // Fox Family Farmhouse double bed (east side, beside Reynard!)
        work: { x: 874, y: 620 },      // Silk Dye Table inside Farmhouse (SW)
        tavern: { x: 292, y: 52 },
        fountain: { x: 190, y: 256 },
        workSpots: [
            { x: 874, y: 620, dir: 1 },  // Mixing plum & marigold dyes at her Farmhouse Dye Table
            { x: 868, y: 510, dir: 0 },  // Gathering lavender & marigolds for natural dye baths
            { x: 190, y: 256, dir: 3 },  // Displaying dyed silk scarves at the Emerald Craft Stall
            { x: 842, y: 442, dir: 3 }   // Matching dye colors with Freya's woven cloth
        ],
        thoughts: [
            "Elderberry and lavender make the richest plum dye in the whole valley!",
            "Tucked a fresh meadow blossom behind my ear before heading to the square.",
            "Reynard fixed my dye-kettle stand with shiny new brass rivets.",
            "Kit loves helping me hang colorful ribbons in the morning breeze!"
        ]
    },
    {
        id: "kit",
        name: "Kit",
        role: "Acorn Seeker",
        isChild: true,
        guardian: "reynard",
        sprite: Config.assetUrl("villager_kit.png"),
        home: { x: 892, y: 604 },
        bed: { x: 930, y: 615 },       // Fox Family Farmhouse kid cot (SE corner)
        work: { x: 214, y: 226 },      // Playing tag around Fountain Plaza
        tavern: { x: 892, y: 604 },    // Home with Reynard & Faye in the evening
        fountain: { x: 230, y: 222 },
        workSpots: [
            { x: 220, y: 409, dir: 3 },  // Sitting at a desk in the Village Schoolhouse
            { x: 230, y: 222, dir: 1 },  // Playing tag around Fountain Plaza with Kip & Nora
            { x: 1120, y: 632, dir: 3 }, // Hunting for golden acorns by Maren's Orchard
            { x: 868, y: 520, dir: 3 },  // Chasing butterflies in the Lavender Meadow
            { x: 720, y: 618, dir: 3 }   // Listening to Soren's lute at the Bard Stage
        ],
        thoughts: [
            "My ears can hear Soren's lute all the way from the farmhouse!",
            "I found FIVE giant acorns and hid one in Dad's coat pocket!",
            "Kip showed me his coolest river stones—let's trade treasures!",
            "Mom dyed my favorite tunic bright mossy green!"
        ]
    },
    // ── 3 Resident Felyne Assistants (Small Cedar Paw-Cottages in Widgetwick) ──
    {
        id: "felyne_ginger",
        name: "Ginger",
        role: "Felyne Bakery Assistant",
        sprite: Config.assetUrl("felyne_ginger.png"),
        home: { x: 326, y: 614 },
        bed:  { x: 314, y: 604 },
        work: { x: 390, y: 516 },
        tavern: { x: 230, y: 92 },
        fountain: { x: 246, y: 222 },
        workSpots: [
            { x: 390, y: 516, dir: 3 },  // Helping knead bread & dust flour in the Bakery
            { x: 444, y: 552, dir: 3 },  // Stacking warm loaves on the Bakery cooling rack
            { x: 230, y: 92,  dir: 3 },  // Delivering fresh rolls to the Tavern kitchen
            { x: 180, y: 174, dir: 3 }   // Helping arrange pastry baskets in Market Square
        ],
        thoughts: [
            "*Purr!* Dusting flour off my paws—the cinnamon loaves smell meow-velous today!",
            "My cozy little paw-cottage right between the Merchant and Craftsman is purr-fect!",
            "Nothing beats trading stories with traders arriving from Imladris and the Canopy!",
            "Saved an extra warm honey-bun for Maren and the Tavern hearth!"
        ]
    },
    {
        id: "felyne_cobalt",
        name: "Cobalt",
        role: "Felyne Carpenter Assistant",
        sprite: Config.assetUrl("felyne_cobalt.png"),
        home: { x: 960, y: 184 },
        bed:  { x: 948, y: 174 },
        work: { x: 800, y: 176 },
        tavern: { x: 248, y: 96 },
        fountain: { x: 280, y: 204 },
        workSpots: [
            { x: 800, y: 176, dir: 3 },  // Helping measure timber beams at the Carpenter's shop
            { x: 880, y: 184, dir: 3 },  // Sanding fresh planks beside the boatyard stocks
            { x: 342, y: 388, dir: 3 },  // Fetching iron rivets & nails at the Village Forge
            { x: 1150, y: 396, dir: 3 }  // Lending nimble paws at the Woodcarver's bench
        ],
        thoughts: [
            "Measure twice, saw once—silver-lynx eyes spot a crooked plank from ten paces!",
            "My tiny cottage between the Carpenter and the Apiary always smells like cedar and honey!",
            "Just delivered three crates of sturdy oak pegs to the Forge, meow!",
            "Whenever Flint visits from The Under-Canopy, we compare our favorite brass hammers!"
        ]
    },
    {
        id: "felyne_peaches",
        name: "Peaches",
        role: "Felyne Farm & Orchard Assistant",
        sprite: Config.assetUrl("felyne_peaches.png"),
        actionSprite: Config.assetUrl("felyne_peaches_water.png"),
        home: { x: 1210, y: 736 },
        bed:  { x: 1198, y: 726 },
        work: { x: 1045, y: 510 },
        tavern: { x: 214, y: 96 },
        fountain: { x: 212, y: 204 },
        workSpots: [
            { x: 1045, y: 510, dir: 3 }, // Watering sweet berry & pumpkin rows beside the Farmhouse!
            { x: 1056, y: 562, dir: 3 }, // Helping press crisp apples at the Orchard cider press
            { x: 1160, y: 596, dir: 3 }, // Sorting ripe orchard baskets
            { x: 868,  y: 510, dir: 3 }  // Tending blossoms in the Lavender Meadow
        ],
        thoughts: [
            "Straw hat on, copper watering can full—time to make Widgetwick's berries shine!",
            "Living right between the Farmhouse and Orchard means fresh apples every morning!",
            "Little Kit loves chasing my calico tail through the lavender rows, nya!",
            "Puffkin from The Under-Canopy gave me great tips for keeping soil mossy-fresh!"
        ]
    },
    {
        id: "vagrant",
        name: "Vagrant",
        role: "",
        neverSleeps: true,
        sprite: Config.assetUrl("villager_vagrant.png"),
        home: { x: 230, y: 214 },
        bed:  { x: 230, y: 214 },
        work: { x: 230, y: 214 },
        tavern: { x: 230, y: 92 },
        shelter: { x: 230, y: 92, dir: 0 }, // Tavern interior (no one sleeps here)
        fountain: { x: 230, y: 214 },
        workSpots: [
            { x: 230, y: 214, dir: 0 }, // Market Fountain Plaza
            { x: 498, y: 222, dir: 0 }, // Lakeside Stone Bridge
            { x: 660, y: 120, dir: 3 }, // Lake Pier Approach
            { x: 142, y: 294, dir: 0 }, // Campfire Clearing
            { x: 960, y: 424, dir: 0 }  // Town Hall Steps
        ],
        thoughts: [
            "Keeping an eye on the village roads and lanterns.",
            "Always glad to walk the trails and lend a hand around the village.",
            "Checking the bridge and the lakeside pier.",
            "Quiet watch over Widgetwick."
        ]
    }
];

// Morning Market spots across all 3 Market Square stalls & expanded plaza (08:00 - 11:00)
var MORNING_MARKET_SPOTS = [
    { x: 166, y: 174, dir: 3 }, // NW Crimson Produce & Honey Stall left
    { x: 196, y: 174, dir: 3 }, // NW Crimson Produce & Honey Stall right
    { x: 230, y: 174, dir: 0 }, // North Plaza center walkway
    { x: 266, y: 174, dir: 0 }, // North-East Plaza walkway
    { x: 296, y: 174, dir: 3 }, // NE Cobalt Bakery & Fishmonger Stall left
    { x: 326, y: 174, dir: 3 }, // NE Cobalt Bakery & Fishmonger Stall right
    { x: 174, y: 204, dir: 2 }, // West Plaza promenade
    { x: 210, y: 204, dir: 2 }, // West side of Fountain Plaza
    { x: 282, y: 204, dir: 1 }, // East side of Fountain Plaza
    { x: 318, y: 204, dir: 1 }, // East Plaza promenade
    { x: 180, y: 224, dir: 0 }, // SW Emerald Artisan Crafts & Textiles Stall north side
    { x: 226, y: 236, dir: 3 }, // South-West Fountain benches
    { x: 268, y: 236, dir: 3 }, // South-East Fountain benches
    { x: 292, y: 248, dir: 2 }  // Wooden Merchant Cargo Handcart
];

// Campfire Storytelling seats near the western woods (20:00 - 23:00)
var CAMPFIRE_SEATS = [
    { x: 123, y: 314, dir: 2 }, // South-west log seat
    { x: 151, y: 314, dir: 1 }, // South-east log seat
    { x: 119, y: 296, dir: 2 }, // North-west log seat
    { x: 155, y: 296, dir: 1 }, // North-east log seat
    { x: 136, y: 288, dir: 0 }, // North storyteller log seat
    { x: 136, y: 322, dir: 3 }  // South center log seat
];

// Amphitheater Audience Benches facing Bard Soren's Stage (720, 602)
var CONCERT_BENCHES = [
    { x: 699, y: 632, dir: 3 }, // West wooden bench left seat
    { x: 709, y: 632, dir: 3 }, // West wooden bench right seat
    { x: 731, y: 632, dir: 3 }, // East wooden bench left seat
    { x: 741, y: 632, dir: 3 }  // East wooden bench right seat
];

// Town Hall & Library Candlelight Study Salon Seats (20:00 - 23:00)
var LIBRARY_STUDY_SEATS = [
    { x: 984,  y: 382, dir: 0 }, // North-west study table chair
    { x: 1008, y: 382, dir: 0 }, // North-east study table chair
    { x: 984,  y: 400, dir: 3 }, // South-west study table chair
    { x: 1008, y: 400, dir: 3 }, // South-east study table chair
    { x: 960,  y: 374, dir: 3 }  // Warm stone hearth & bookshelf reading spot
];

// Night Watchman & Lantern Patrol Route (20:00 - 23:00: Ragnar & Lina patrol lit village streets)
var NIGHT_WATCH_ROUTE = [
    { x: 230,  y: 218, dir: 0 }, // Fountain Plaza & Market Square Watch
    { x: 566,  y: 222, dir: 2 }, // Lakeside Avenue & Creek Bridge Watch
    { x: 700,  y: 222, dir: 3 }, // Fishing Pier Gate Watch
    { x: 1060, y: 222, dir: 2 }, // North-East Avenue Watch
    { x: 1260, y: 372, dir: 0 }, // East Highway & Outskirts Stables Watch
    { x: 996,  y: 442, dir: 3 }, // Town Hall & Library Plaza Watch
    { x: 734,  y: 660, dir: 3 }, // Amphitheater & Shrine Belfry Watch
    { x: 520,  y: 660, dir: 1 }, // South Stone Well & Creek Bridge Watch
    { x: 272,  y: 442, dir: 3 }  // West Crossroads & Forge Watch
];

// Lina's Dusk Lamplighting Rounds across Widgetwick (17:00 - 19:00)
var LAMPLIGHT_ROUTE = [
    { id: "lamp_lamplight",  x: 640,  y: 784, dir: 1 },
    { id: "lamp_chronicler", x: 800,  y: 784, dir: 1 },
    { id: "lamp_windmill",   x: 1020, y: 784, dir: 1 },
    { id: "lamp_cobbler",    x: 1260, y: 744, dir: 2 },
    { id: "lamp_potter",     x: 1260, y: 608, dir: 2 },
    { id: "lamp_orchard",    x: 1160, y: 632, dir: 1 },
    { id: "lamp_s_farm",     x: 966,  y: 660, dir: 3 },
    { id: "lamp_s_east",     x: 734,  y: 660, dir: 3 },
    { id: "lamp_s_mid",      x: 520,  y: 660, dir: 3 },
    { id: "lamp_s_west",     x: 272,  y: 660, dir: 2 },
    { id: "lamp_shepherd",   x: 224,  y: 750, dir: 1 },
    { id: "lamp_south",      x: 272,  y: 442, dir: 3 },
    { id: "lamp_midwest",    x: 272,  y: 282, dir: 1 },
    { id: "lamp_nw",         x: 170,  y: 140, dir: 3 },
    { id: "lamp_plaza_e",    x: 272,  y: 222, dir: 2 },
    { id: "lamp_lakeside_w", x: 520,  y: 222, dir: 3 },
    { id: "lamp_lakeside_e", x: 700,  y: 222, dir: 3 },
    { id: "lamp_east_w",     x: 1060, y: 222, dir: 3 },
    { id: "lamp_east_e",     x: 1260, y: 222, dir: 1 },
    { id: "lamp_stables",    x: 1360, y: 372, dir: 2 },
    { id: "lamp_carver",     x: 1150, y: 442, dir: 3 },
    { id: "lamp_townhall_w", x: 966,  y: 442, dir: 3 },
    { id: "lamp_wheat",      x: 745,  y: 442, dir: 3 }
];

// Ragnar's Mounted Cavalry Patrol Route on Stormhoof
var MOUNTED_PATROL_ROUTE = [
    { x: 1424, y: 372, dir: 1 }, // Outskirts Stables
    { x: 1260, y: 372, dir: 1 }, // East Highway Junction
    { x: 1260, y: 222, dir: 1 }, // North-East Avenue
    { x: 700,  y: 222, dir: 1 }, // Lakeside Promenade
    { x: 230,  y: 218, dir: 0 }, // Fountain Plaza Inspection
    { x: 272,  y: 442, dir: 2 }, // West Crossroads
    { x: 996,  y: 442, dir: 2 }, // Town Hall & Library Plaza
    { x: 1260, y: 442, dir: 3 }, // Far-East Avenue
    { x: 1424, y: 372, dir: 3 }  // Return to Stables
];

// Exact Building bounds, physical doors, and street doorsteps
var BUILDINGS = [
    {
        id: "tavern",
        bounds: { x1: 124, y1: 24, x2: 336, y2: 124 },
        door: { x: 230, y: 122 },
        doorstep: { x: 230, y: 140 },
        node: "tavern_doorstep",
        aisle: { x: 230, y: 92 }
    },
    {
        id: "quarters",
        bounds: { x1: 44, y1: 24, x2: 124, y2: 124 },
        door: { x: 84, y: 122 },
        doorstep: { x: 84, y: 140 },
        node: "nw_quarters",
        aisle: { x: 84, y: 80 }
    },
    {
        id: "herbalist",
        bounds: { x1: 44, y1: 188, x2: 132, y2: 264 },
        door: { x: 88, y: 262 },
        doorstep: { x: 88, y: 282 },
        node: "herbalist_doorstep",
        aisle: { x: 88, y: 236 }
    },
    {
        id: "center_cabin",
        bounds: { x1: 384, y1: 130, x2: 476, y2: 206 },
        door: { x: 430, y: 204 },
        doorstep: { x: 430, y: 222 },
        node: "center_cabin_doorstep",
        aisle: { x: 430, y: 176 }
    },
    {
        id: "bakery",
        bounds: { x1: 342, y1: 464, x2: 438, y2: 540 },
        door: { x: 390, y: 540 },
        doorstep: { x: 390, y: 552 },
        node: "bakery_doorstep",
        aisle: { x: 390, y: 512 }
    },
    {
        id: "carpenter",
        bounds: { x1: 752, y1: 130, x2: 848, y2: 206 },
        door: { x: 800, y: 204 },
        doorstep: { x: 800, y: 222 },
        node: "carpenter_doorstep",
        aisle: { x: 800, y: 176 }
    },
    {
        id: "lumberjack",
        bounds: { x1: 1368, y1: 127, x2: 1472, y2: 209 },
        door: { x: 1420, y: 207 },
        doorstep: { x: 1420, y: 222 },
        node: "lumberjack_doorstep",
        aisle: { x: 1420, y: 168 }
    },
    {
        id: "weaver",
        bounds: { x1: 790, y1: 345, x2: 894, y2: 427 },
        door: { x: 842, y: 425 },
        doorstep: { x: 842, y: 442 },
        node: "weaver_doorstep",
        aisle: { x: 842, y: 384 }
    },
    {
        id: "meadow_lodge",
        bounds: { x1: 934, y1: 339, x2: 1058, y2: 427 },
        door: { x: 996, y: 425 },
        doorstep: { x: 996, y: 442 },
        node: "lodge_doorstep",
        aisle: { x: 996, y: 388 }
    },
    {
        id: "carver",
        bounds: { x1: 1104, y1: 351, x2: 1196, y2: 427 },
        door: { x: 1150, y: 425 },
        doorstep: { x: 1150, y: 442 },
        node: "carver_doorstep",
        aisle: { x: 1150, y: 389 }
    },
    {
        id: "master_cabin",
        bounds: { x1: 1272, y1: 286, x2: 1360, y2: 366 },
        door: { x: 1316, y: 364 },
        doorstep: { x: 1316, y: 372 },
        node: "master_cabin_doorstep",
        aisle: { x: 1316, y: 326 }
    },
    {
        id: "forge",
        bounds: { x1: 296, y1: 336, x2: 388, y2: 416 },
        door: { x: 342, y: 414 },
        doorstep: { x: 342, y: 442 },
        node: "forge_doorstep",
        aisle: { x: 342, y: 380 }
    },
    {
        id: "barn",
        bounds: { x1: 406, y1: 336, x2: 486, y2: 416 },
        door: { x: 446, y: 414 },
        doorstep: { x: 446, y: 442 },
        node: "barn_doorstep",
        aisle: { x: 446, y: 386 }
    },
    {
        id: "apiary",
        bounds: { x1: 1016, y1: 130, x2: 1104, y2: 206 },
        door: { x: 1060, y: 204 },
        doorstep: { x: 1060, y: 222 },
        node: "apiary_doorstep",
        aisle: { x: 1060, y: 176 }
    },
    {
        id: "cartographer",
        bounds: { x1: 1212, y1: 130, x2: 1308, y2: 206 },
        door: { x: 1260, y: 204 },
        doorstep: { x: 1260, y: 222 },
        node: "cartographer_doorstep",
        aisle: { x: 1260, y: 176 }
    },
    {
        id: "merchant",
        bounds: { x1: 640, y1: 464, x2: 732, y2: 540 },
        door: { x: 686, y: 538 },
        doorstep: { x: 686, y: 550 },
        node: "merchant_doorstep",
        aisle: { x: 686, y: 506 }
    },
    {
        id: "craftsman",
        bounds: { x1: 374, y1: 562, x2: 466, y2: 638 },
        door: { x: 420, y: 636 },
        doorstep: { x: 420, y: 660 },
        node: "craftsman_doorstep",
        aisle: { x: 420, y: 604 }
    },
    {
        id: "bard",
        bounds: { x1: 596, y1: 562, x2: 684, y2: 638 },
        door: { x: 640, y: 636 },
        doorstep: { x: 640, y: 660 },
        node: "bard_doorstep",
        aisle: { x: 640, y: 604 }
    },
    {
        id: "farmhouse",
        bounds: { x1: 836, y1: 558, x2: 948, y2: 638 },
        door: { x: 892, y: 636 },
        doorstep: { x: 892, y: 660 },
        node: "farmhouse_doorstep",
        aisle: { x: 892, y: 604 }
    },
    {
        id: "otter_home",
        bounds: { x1: 518, y1: 130, x2: 622, y2: 206 },
        door: { x: 570, y: 204 },
        doorstep: { x: 570, y: 222 },
        node: "otter_doorstep",
        aisle: { x: 570, y: 176 }
    },
    {
        id: "halvar_fenn_lodge",
        bounds: { x1: 858, y1: 692, x2: 962, y2: 768 },
        door: { x: 910, y: 766 },
        doorstep: { x: 910, y: 784 },
        node: "halvar_fenn_doorstep",
        aisle: { x: 910, y: 736 }
    },
    {
        id: "orchard",
        bounds: { x1: 1120, y1: 544, x2: 1200, y2: 624 },
        door: { x: 1160, y: 622 },
        doorstep: { x: 1160, y: 632 },
        node: "orchard_doorstep",
        aisle: { x: 1160, y: 590 }
    },
    {
        id: "potter",
        bounds: { x1: 1294, y1: 522, x2: 1386, y2: 598 },
        door: { x: 1340, y: 596 },
        doorstep: { x: 1340, y: 608 },
        node: "potter_doorstep",
        aisle: { x: 1340, y: 560 }
    },
    {
        id: "shepherd",
        bounds: { x1: 156, y1: 562, x2: 244, y2: 638 },
        door: { x: 200, y: 636 },
        doorstep: { x: 200, y: 660 },
        node: "shepherd_doorstep",
        aisle: { x: 200, y: 604 }
    },
    {
        id: "windmill",
        bounds: { x1: 974, y1: 692, x2: 1066, y2: 768 },
        door: { x: 1020, y: 766 },
        doorstep: { x: 1020, y: 784 },
        node: "windmill_doorstep",
        aisle: { x: 1020, y: 734 }
    },
    {
        id: "cobbler",
        bounds: { x1: 588, y1: 692, x2: 680, y2: 768 },
        door: { x: 634, y: 766 },
        doorstep: { x: 634, y: 784 },
        node: "lamplighter_doorstep",
        aisle: { x: 634, y: 734 }
    },
    {
        id: "mage_tower",
        bounds: { x1: 1292, y1: 654, x2: 1388, y2: 738 },
        door: { x: 1340, y: 736 },
        doorstep: { x: 1340, y: 748 },
        node: "cobbler_doorstep",
        aisle: { x: 1340, y: 706 }
    },
    {
        id: "chronicler",
        bounds: { x1: 756, y1: 692, x2: 844, y2: 768 },
        door: { x: 800, y: 766 },
        doorstep: { x: 800, y: 784 },
        node: "chronicler_doorstep",
        aisle: { x: 800, y: 734 }
    },
    {
        id: "outskirt_stables",
        bounds: { x1: 1360, y1: 286, x2: 1488, y2: 366 },
        door: { x: 1424, y: 364 },
        doorstep: { x: 1424, y: 372 },
        node: "outskirt_stables_doorstep",
        aisle: { x: 1424, y: 326 }
    },
    {
        id: "schoolhouse",
        bounds: { x1: 150, y1: 346, x2: 250, y2: 426 },
        door: { x: 200, y: 424 },
        doorstep: { x: 200, y: 442 },
        node: "schoolhouse_doorstep",
        aisle: { x: 200, y: 396 }
    },
    {
        id: "felyne_ginger_home",
        bounds: { x1: 298, y1: 581, x2: 354, y2: 635 },
        door: { x: 326, y: 634 },
        doorstep: { x: 326, y: 660 },
        node: "felyne_ginger_doorstep",
        aisle: { x: 326, y: 614 }
    },
    {
        id: "felyne_cobalt_home",
        bounds: { x1: 932, y1: 151, x2: 988, y2: 205 },
        door: { x: 960, y: 204 },
        doorstep: { x: 960, y: 222 },
        node: "felyne_cobalt_doorstep",
        aisle: { x: 960, y: 184 }
    },
    {
        id: "felyne_peaches_home",
        bounds: { x1: 1182, y1: 703, x2: 1238, y2: 757 },
        door: { x: 1210, y: 756 },
        doorstep: { x: 1210, y: 784 },
        node: "felyne_peaches_doorstep",
        aisle: { x: 1210, y: 736 }
    }
];

// Open Street Network Waypoint Graph Nodes (Aligned strictly with walkable paths & gates)
var NODES = {
    "nw_quarters": { x: 84, y: 140 },
    "nw_turn": { x: 154, y: 140 },
    "w_avenue_mid": { x: 154, y: 204 },
    "tavern_doorstep": { x: 230, y: 140 },
    "market_square": { x: 168, y: 174 },
    "market_stall_ne": { x: 264, y: 174 },
    "market_stall_sw": { x: 202, y: 240 },
    "notice_board": { x: 326, y: 248 },
    "plaza_n": { x: 246, y: 176 },
    "plaza_nw": { x: 212, y: 176 },
    "plaza_ne": { x: 280, y: 176 },
    "plaza_w": { x: 212, y: 204 },
    "plaza_e": { x: 280, y: 204 },
    "plaza_sw": { x: 212, y: 232 },
    "plaza_se": { x: 280, y: 232 },
    "plaza_crossing": { x: 246, y: 232 },
    "plaza_south": { x: 230, y: 282 },
    "campfire_turn": { x: 136, y: 282 },
    "campfire_clearing": { x: 136, y: 290 },
    "herbalist_doorstep": { x: 88, y: 282 },
    "midwest_crossing": { x: 272, y: 222 },
    "midwest_mid": { x: 272, y: 282 },
    "forge_yard_turn": { x: 272, y: 316 },
    "forge_yard": { x: 336, y: 318 },
    "midwest_south": { x: 272, y: 442 },
    "schoolhouse_doorstep": { x: 200, y: 442 },
    "center_cabin_doorstep": { x: 430, y: 222 },
    "bakery_doorstep": { x: 390, y: 552 },
    "bakery_rack": { x: 444, y: 552 },
    "pier_entrance": { x: 701, y: 222 },
    "pier_walkway": { x: 701, y: 128 },
    "pier_tip": { x: 701, y: 66 },
    "east_crossing": { x: 762, y: 222 },
    "carpenter_doorstep": { x: 800, y: 222 },
    "shipyard_turn": { x: 880, y: 222 },
    "shipyard_stocks": { x: 880, y: 184 },
    "apiary_doorstep": { x: 1060, y: 222 },
    "apiary_gate": { x: 1146, y: 222 },
    "apiary_yard": { x: 1146, y: 174 },
    "cartographer_doorstep": { x: 1260, y: 222 },
    "lumber_turn": { x: 1350, y: 222 },
    "lumber_clearing": { x: 1350, y: 176 },
    "lumberjack_doorstep": { x: 1420, y: 222 },
    "forge_doorstep": { x: 342, y: 442 },
    "barn_doorstep": { x: 446, y: 442 },
    "farm_west": { x: 542, y: 442 },
    "farm_east": { x: 628, y: 442 },
    "east_south": { x: 762, y: 442 },
    "weaver_doorstep": { x: 842, y: 442 },
    "weaver_yard": { x: 910, y: 442 },
    "garden_lane_north": { x: 966, y: 442 },
    "lodge_doorstep": { x: 996, y: 442 },
    "carver_doorstep": { x: 1150, y: 442 },
    "carver_yard": { x: 1214, y: 442 },
    "far_east_mid": { x: 1260, y: 442 },
    "latrine": { x: 1148, y: 126 },
    "latrine_w": { x: 76, y: 368 },
    "paddock_turn": { x: 1260, y: 256 },
    "paddock_gate": { x: 1364, y: 256 },
    "horse_paddock": { x: 1404, y: 266 },
    "east_highway_turn": { x: 1260, y: 372 },
    "master_cabin_doorstep": { x: 1316, y: 372 },
    "outskirt_stables_doorstep": { x: 1424, y: 372 },
    "east_gate_exit": { x: 1495, y: 372 },
    "garden_lane_mid": { x: 966, y: 510 },
    "lavender_meadow": { x: 868, y: 510 },
    "berry_field": { x: 1045, y: 510 },
    "cider_press": { x: 1056, y: 562 },
    "garden_lane_south": { x: 966, y: 660 },
    "merchant_turn":     { x: 762, y: 550 },
    "merchant_doorstep": { x: 686, y: 550 },
    "duskhollow_road":   { x: -8,  y: 660 },
    "shepherd_doorstep": { x: 200, y: 660 },
    "shepherd_turn": { x: 224, y: 660 },
    "south_midwest": { x: 272, y: 660 },
    "craftsman_doorstep": { x: 420, y: 660 },
    "craftsman_yard": { x: 484, y: 660 },
    "south_well": { x: 520, y: 660 },
    "bard_doorstep": { x: 640, y: 660 },
    "mid_south_turn": { x: 720, y: 660 },
    "bard_stage": { x: 720, y: 602 },
    "south_east": { x: 762, y: 660 },
    "chronicler_turn": { x: 800, y: 660 },
    "shrine_bell": { x: 800, y: 678 },
    "farmhouse_doorstep": { x: 892, y: 660 },
    "otter_lane_w": { x: 272, y: 552 },
    "otter_doorstep": { x: 570, y: 222 },
    "halvar_fenn_doorstep": { x: 910, y: 784 },
    "orchard_doorstep": { x: 1160, y: 632 },
    "far_east_south": { x: 1260, y: 632 },
    "potter_junction": { x: 1260, y: 608 },
    "potter_doorstep": { x: 1340, y: 608 },
    "potter_corner": { x: 1402, y: 608 },
    "potter_kiln_yard": { x: 1402, y: 580 },
    "pasture_gate_turn": { x: 224, y: 730 },
    "livestock_barn_door": { x: 204, y: 730 },
    "shepherd_pasture": { x: 390, y: 726 },
    "west_bottom": { x: 224, y: 778 },
    "mid_bottom": { x: 720, y: 784 },
    "lamplighter_doorstep": { x: 640, y: 784 },
    "south_trail_edge": { x: 616, y: 868 },
    "chronicler_doorstep": { x: 800, y: 784 },
    "windmill_doorstep": { x: 1020, y: 784 },
    "windmill_tower_step": { x: 1136, y: 784 },
    "windmill_tower": { x: 1136, y: 760 },
    "far_east_bottom": { x: 1260, y: 784 },
    "cobbler_turn": { x: 1260, y: 748 },
    "cobbler_doorstep": { x: 1340, y: 748 },
    "cobbler_corner": { x: 1406, y: 748 },
    "cobbler_yard": { x: 1406, y: 724 },
    "felyne_ginger_doorstep": { x: 326, y: 660 },
    "felyne_cobalt_doorstep": { x: 960, y: 222 },
    "felyne_peaches_doorstep": { x: 1210, y: 784 }
};

// Street Network Edges (Guaranteed zero wall/fence/river clipping)
var EDGES = [
    ["nw_quarters", "nw_turn"],
    ["nw_turn", "w_avenue_mid"],
    ["nw_turn", "market_square"],
    ["w_avenue_mid", "plaza_w"],
    ["w_avenue_mid", "campfire_turn"],
    ["tavern_doorstep", "plaza_n"],
    ["tavern_doorstep", "market_stall_ne"],
    ["market_square", "plaza_w"],
    ["market_square", "plaza_n"],
    ["market_stall_ne", "plaza_n"],
    ["market_stall_ne", "plaza_e"],
    ["plaza_n", "plaza_nw"],
    ["plaza_nw", "plaza_w"],
    ["plaza_n", "plaza_ne"],
    ["plaza_ne", "plaza_e"],
    ["plaza_w", "plaza_sw"],
    ["plaza_sw", "plaza_crossing"],
    ["plaza_e", "plaza_se"],
    ["plaza_se", "plaza_crossing"],
    ["plaza_w", "market_stall_sw"],
    ["market_stall_sw", "plaza_crossing"],
    ["plaza_e", "notice_board"],
    ["notice_board", "plaza_crossing"],
    ["plaza_crossing", "plaza_south"],
    ["plaza_south", "campfire_turn"],
    ["campfire_turn", "campfire_clearing"],
    ["campfire_turn", "herbalist_doorstep"],
    ["plaza_south", "midwest_mid"],
    ["plaza_e", "midwest_crossing"],
    ["plaza_se", "midwest_crossing"],
    ["midwest_crossing", "midwest_mid"],
    ["midwest_mid", "forge_yard_turn"],
    ["forge_yard_turn", "forge_yard"],
    ["forge_yard_turn", "midwest_south"],
    ["midwest_crossing", "center_cabin_doorstep"],
    ["center_cabin_doorstep", "otter_doorstep"],
    ["otter_doorstep", "pier_entrance"],
    ["pier_entrance", "pier_walkway"],
    ["pier_walkway", "pier_tip"],
    ["pier_entrance", "east_crossing"],
    ["east_crossing", "carpenter_doorstep"],
    ["carpenter_doorstep", "shipyard_turn"],
    ["shipyard_turn", "shipyard_stocks"],
    ["shipyard_turn", "apiary_doorstep"],
    ["apiary_doorstep", "apiary_gate"],
    ["apiary_gate", "apiary_yard"],
    ["apiary_gate", "cartographer_doorstep"],
    ["cartographer_doorstep", "lumber_turn"],
    ["lumber_turn", "lumber_clearing"],
    ["lumber_turn", "lumberjack_doorstep"],
    ["east_crossing", "east_south"],
    ["midwest_south", "forge_doorstep"],
    ["forge_doorstep", "barn_doorstep"],
    ["barn_doorstep", "farm_west"],
    ["farm_west", "farm_east"],
    ["farm_east", "east_south"],
    ["east_south", "weaver_doorstep"],
    ["weaver_doorstep", "weaver_yard"],
    ["weaver_yard", "garden_lane_north"],
    ["garden_lane_north", "lodge_doorstep"],
    ["lodge_doorstep", "carver_doorstep"],
    ["carver_doorstep", "carver_yard"],
    ["carver_yard", "far_east_mid"],
    ["cartographer_doorstep", "paddock_turn"],
    ["paddock_turn", "paddock_gate"],
    ["paddock_gate", "horse_paddock"],
    ["paddock_turn", "east_highway_turn"],
    ["east_highway_turn", "far_east_mid"],
    ["east_highway_turn", "master_cabin_doorstep"],
    ["master_cabin_doorstep", "outskirt_stables_doorstep"],
    ["outskirt_stables_doorstep", "east_gate_exit"],
    ["garden_lane_north", "garden_lane_mid"],
    ["garden_lane_mid", "lavender_meadow"],
    ["garden_lane_mid", "berry_field"],
    ["berry_field", "cider_press"],
    ["garden_lane_mid", "garden_lane_south"],
    ["midwest_south", "otter_lane_w"],
    ["otter_lane_w", "south_midwest"],
    ["otter_lane_w", "bakery_doorstep"],
    ["bakery_doorstep", "bakery_rack"],
    ["midwest_south", "schoolhouse_doorstep"],
    ["east_south", "merchant_turn"],
    ["merchant_turn", "south_east"],
    ["merchant_turn", "merchant_doorstep"],
    ["far_east_mid", "potter_junction"],
    ["apiary_doorstep", "latrine"],
    ["herbalist_doorstep", "latrine_w"],
    ["potter_junction", "potter_doorstep"],
    ["potter_doorstep", "potter_corner"],
    ["potter_corner", "potter_kiln_yard"],
    ["potter_junction", "far_east_south"],
    ["lamplighter_doorstep", "south_trail_edge"],
    ["duskhollow_road", "shepherd_doorstep"],
    ["shepherd_doorstep", "shepherd_turn"],
    ["shepherd_turn", "south_midwest"],
    ["south_midwest", "craftsman_doorstep"],
    ["craftsman_doorstep", "craftsman_yard"],
    ["craftsman_yard", "south_well"],
    ["south_well", "bard_doorstep"],
    ["bard_doorstep", "mid_south_turn"],
    ["mid_south_turn", "bard_stage"],
    ["mid_south_turn", "south_east"],
    ["south_east", "chronicler_turn"],
    ["chronicler_turn", "shrine_bell"],
    ["chronicler_turn", "farmhouse_doorstep"],
    ["farmhouse_doorstep", "garden_lane_south"],
    ["garden_lane_south", "orchard_doorstep"],
    ["orchard_doorstep", "far_east_south"],
    ["shepherd_turn", "pasture_gate_turn"],
    ["pasture_gate_turn", "shepherd_pasture"],
    ["pasture_gate_turn", "livestock_barn_door"],
    ["pasture_gate_turn", "west_bottom"],
    ["mid_south_turn", "mid_bottom"],
    ["mid_bottom", "lamplighter_doorstep"],
    ["mid_bottom", "chronicler_doorstep"],
    ["chronicler_doorstep", "halvar_fenn_doorstep"],
    ["halvar_fenn_doorstep", "windmill_doorstep"],
    ["windmill_doorstep", "windmill_tower_step"],
    ["windmill_tower_step", "windmill_tower"],
    ["windmill_tower_step", "far_east_bottom"],
    ["far_east_south", "cobbler_turn"],
    ["cobbler_turn", "far_east_bottom"],
    ["cobbler_turn", "cobbler_doorstep"],
    ["cobbler_doorstep", "cobbler_corner"],
    ["cobbler_corner", "cobbler_yard"],
    ["south_midwest", "felyne_ginger_doorstep"],
    ["felyne_ginger_doorstep", "craftsman_doorstep"],
    ["shipyard_turn", "felyne_cobalt_doorstep"],
    ["felyne_cobalt_doorstep", "apiary_doorstep"],
    ["garden_lane_south", "orchard_doorstep"],
    ["windmill_tower_step", "felyne_peaches_doorstep"],
    ["felyne_peaches_doorstep", "far_east_bottom"]
];

// Precompute adjacency list for Dijkstra
var ADJ = {};
(function initAdjacency() {
    for (var k in NODES) {
        ADJ[k] = [];
    }
    for (var i = 0; i < EDGES.length; i++) {
        var u = EDGES[i][0];
        var v = EDGES[i][1];
        var pU = NODES[u];
        var pV = NODES[v];
        var dist = Math.hypot(pU.x - pV.x, pU.y - pV.y);
        ADJ[u].push({ node: v, weight: dist });
        ADJ[v].push({ node: u, weight: dist });
    }
})();

function getBuilding(x, y) {
    for (var i = 0; i < BUILDINGS.length; i++) {
        var b = BUILDINGS[i];
        if (x >= b.bounds.x1 && x <= b.bounds.x2 && y >= b.bounds.y1 && y <= b.bounds.y2) {
            return b;
        }
    }
    return null;
}

var SOLID_PROPS = [
    { x1: 222, y1: 180, x2: 270, y2: 228 }, // Central Market Fountain (centered at 246, 204)
    { x1: 156, y1: 134, x2: 204, y2: 170 }, // NW Crimson Market Stall (180, 152)
    { x1: 288, y1: 134, x2: 336, y2: 170 }, // NE Cobalt Market Stall (312, 152)
    { x1: 156, y1: 230, x2: 204, y2: 266 }, // SW Emerald Market Stall (180, 248)
    { x1: 314, y1: 230, x2: 338, y2: 258 }, // SE Plaza Notice Board (326, 248)
    { x1: 1072, y1: 678, x2: 1124, y2: 754 } // Windmill Tower
];

function isInsideSolidProp(x, y) {
    for (var i = 0; i < SOLID_PROPS.length; i++) {
        var r = SOLID_PROPS[i];
        if (x >= r.x1 && x <= r.x2 && y >= r.y1 && y <= r.y2) return true;
    }
    return false;
}

function isWater(x, y) {
    // Northern Lake (x: 368..786, y: 0..112), excluding Wooden Pier (x: 684..726, y: 48..122)
    if (x >= 368 && x <= 786 && y <= 112) {
        if (x >= 684 && x <= 726 && y >= 48 && y <= 122) return false;
        return true;
    }
    // Winding Village Creek (x: 476..506, y: 106..864), excluding 3 arched stone bridges
    if (x >= 476 && x <= 506 && y >= 106) {
        if ((y >= 202 && y <= 242) || (y >= 412 && y <= 452) || (y >= 612 && y <= 652)) return false;
        return true;
    }
    return false;
}

function isOutdoorSnowSpot(x, y) {
    if (x < 24 || x > 1512 || y < 16 || y > 844) return false;
    if (isWater(x, y)) return false;
    if (getBuilding(x, y) !== null) return false;
    return true;
}

function isWalkableManual(x, y) {
    // Keep within walkable forest perimeter
    if (x < 34 || x > 1492 || y < 24 || y > 814) return false;
    if (isWater(x, y)) return false;
    if (isInsideSolidProp(x, y)) return false;

    // Allow walking cleanly inside buildings and through their south doorways,
    // while blocking walking directly through exterior log walls
    for (var i = 0; i < BUILDINGS.length; i++) {
        var b = BUILDINGS[i];
        var r = b.bounds;
        if (x >= r.x1 - 3 && x <= r.x2 + 3 && y >= r.y1 - 2 && y <= r.y2 + 2) {
            // Inside walkable interior floor
            if (x > r.x1 + 7 && x < r.x2 - 7 && y > r.y1 + 15 && y < r.y2 - 9) {
                return true;
            }
            // Open south doorway passage
            if (b.door && Math.abs(x - b.door.x) <= 13 && y >= r.y2 - 14 && y <= r.y2 + 6) {
                return true;
            }
            return false;
        }
    }
    return true;
}

function pushOutsideSolidProps(x, y) {
    var px = x, py = y;
    for (var i = 0; i < SOLID_PROPS.length; i++) {
        var r = SOLID_PROPS[i];
        if (px >= r.x1 && px <= r.x2 && py >= r.y1 && py <= r.y2) {
            var dLeft = Math.abs(px - (r.x1 - 4));
            var dRight = Math.abs((r.x2 + 4) - px);
            var dTop = Math.abs(py - (r.y1 - 4));
            var dBot = Math.abs((r.y2 + 4) - py);
            var m = Math.min(dLeft, dRight, dTop, dBot);
            if (m === dBot) py = r.y2 + 4;
            else if (m === dTop) py = r.y1 - 4;
            else if (m === dLeft) px = r.x1 - 4;
            else px = r.x2 + 4;
        }
    }
    return { x: px, y: py };
}

function segmentHitsRect(x1, y1, x2, y2, r) {
    for (var i = 1; i < 16; i++) {
        var t = i / 16.0;
        var x = x1 + (x2 - x1) * t;
        var y = y1 + (y2 - y1) * t;
        if (x > r.x1 + 2 && x < r.x2 - 2 && y > r.y1 + 2 && y < r.y2 - 2) {
            return true;
        }
    }
    return false;
}

function hasLineOfSight(x1, y1, x2, y2) {
    for (var i = 0; i < BUILDINGS.length; i++) {
        if (segmentHitsRect(x1, y1, x2, y2, BUILDINGS[i].bounds)) return false;
    }
    for (var j = 0; j < SOLID_PROPS.length; j++) {
        if (segmentHitsRect(x1, y1, x2, y2, SOLID_PROPS[j])) return false;
    }
    return true;
}

function closestNode(x, y) {
    var bestClearKey = null;
    var bestClearDist = 1e9;
    var bestAnyKey = null;
    var bestAnyDist = 1e9;
    for (var k in NODES) {
        var p = NODES[k];
        var d = Math.hypot(x - p.x, y - p.y);
        if (d < bestAnyDist) {
            bestAnyDist = d;
            bestAnyKey = k;
        }
        if (d < bestClearDist && hasLineOfSight(x, y, p.x, p.y)) {
            bestClearDist = d;
            bestClearKey = k;
        }
    }
    return bestClearKey || bestAnyKey;
}

function dijkstraStreet(startKey, endKey) {
    if (startKey === endKey) return [NODES[startKey]];

    var dist = {};
    var prev = {};
    var visited = {};
    var keys = Object.keys(NODES);

    for (var i = 0; i < keys.length; i++) {
        dist[keys[i]] = 1e9;
    }
    dist[startKey] = 0;

    while (true) {
        var u = null;
        var minDist = 1e9;
        for (var j = 0; j < keys.length; j++) {
            var k = keys[j];
            if (!visited[k] && dist[k] < minDist) {
                minDist = dist[k];
                u = k;
            }
        }
        if (u === null || u === endKey) break;
        visited[u] = true;

        var neighbors = ADJ[u];
        for (var n = 0; n < neighbors.length; n++) {
            var edge = neighbors[n];
            var alt = dist[u] + edge.weight;
            if (alt < dist[edge.node]) {
                dist[edge.node] = alt;
                prev[edge.node] = u;
            }
        }
    }

    if (dist[endKey] >= 1e9) return [NODES[endKey]];

    var path = [];
    var curr = endKey;
    while (curr) {
        path.unshift(NODES[curr]);
        curr = prev[curr];
    }
    return path;
}

// Return a path of waypoints between start and end that ONLY enters/exits through doors
function getPath(start, end) {
    var sx = start.x;
    var sy = start.y;
    var safeEnd = pushOutsideSolidProps(end.x, end.y);
    var ex = safeEnd.x;
    var ey = safeEnd.y;

    var bStart = getBuilding(sx, sy);
    var bEnd = getBuilding(ex, ey);

    // Case 1: Same building (e.g. moving between tables in tavern or inside workshop)
    if (bStart && bEnd && bStart.id === bEnd.id) {
        if (bStart.id === "tavern") {
            // Use aisle if crossing across sides of tavern
            if (Math.abs(sx - ex) > 30) {
                return [{ x: bStart.aisle.x, y: bStart.aisle.y }, { x: ex, y: ey }];
            }
        }
        return [{ x: ex, y: ey }];
    }

    var raw = [];
    var startNode = null;
    var endNode = null;

    // Step 1: Exit building if starting inside
    if (bStart) {
        // Walk to door threshold (via aisle if far)
        if (Math.hypot(sx - bStart.door.x, sy - bStart.door.y) > 10) {
            if (bStart.aisle && Math.hypot(bStart.aisle.x - sx, bStart.aisle.y - sy) > 20) {
                raw.push({ x: bStart.aisle.x, y: bStart.aisle.y });
            }
            raw.push({ x: bStart.door.x, y: bStart.door.y });
        }
        // Step through doorway onto outside doorstep
        raw.push({ x: bStart.doorstep.x, y: bStart.doorstep.y });
        startNode = bStart.node;
    } else {
        startNode = closestNode(sx, sy);
        raw.push({ x: NODES[startNode].x, y: NODES[startNode].y });
    }

    // Step 2: Determine arrival street node
    if (bEnd) {
        endNode = bEnd.node;
    } else {
        endNode = closestNode(ex, ey);
    }

    // Step 3: Route along open street network
    if (startNode !== endNode) {
        var streetPts = dijkstraStreet(startNode, endNode);
        for (var s = 0; s < streetPts.length; s++) {
            raw.push(streetPts[s]);
        }
    }

    // Step 4: Enter building if destination is inside
    if (bEnd) {
        raw.push({ x: bEnd.doorstep.x, y: bEnd.doorstep.y });
        // Step through physical door threshold
        raw.push({ x: bEnd.door.x, y: bEnd.door.y });
        if (bEnd.aisle && Math.hypot(bEnd.door.x - ex, bEnd.door.y - ey) > 30) {
            raw.push({ x: bEnd.aisle.x, y: bEnd.aisle.y });
        }
        raw.push({ x: ex, y: ey });
    } else {
        raw.push({ x: ex, y: ey });
    }

    // Deduplicate consecutive points
    var filtered = [];
    for (var p = 0; p < raw.length; p++) {
        var pt = raw[p];
        if (filtered.length === 0 || Math.hypot(filtered[filtered.length - 1].x - pt.x, filtered[filtered.length - 1].y - pt.y) > 2.5) {
            filtered.push(pt);
        }
    }
    return filtered;
}

// ── Structured Villager Interactions & Coherent Multi-turn Dialogues ──────────
var PAIRED_DIALOGUES = [
    // ── Table 1 Tavern & Daytime Interactions ──────────────────────────────
    {
        a: "astrid", b: "freya", context: "any",
        line1: "Freya, how are those indigo dyes holding up on the winter cloaks?",
        line2: "Thanks to Arnheid's elderberry tip, the deep blue hasn't faded at all! I'm weaving a matching winter hood for you next."
    },
    {
        a: "freya", b: "astrid", context: "any",
        line1: "Astrid, your sweet rolls kept our weaving circle fueled through four heavy wool bolts today.",
        line2: "Haha, glad they kept the loom moving! Save me a scrap of that fine checkered wool for a bakery apron?"
    },
    {
        a: "malik", b: "ragnar", context: "any",
        line1: "Ragnar, how are Stormhoof's new saddle stirrups holding up on the rocky trails?",
        line2: "Solid as bedrock, Malik! No wobble even galloping down the frost ridge. You're a master craftsman."
    },
    {
        a: "ragnar", b: "malik", context: "any",
        line1: "Malik, any sign of mountain timber shipments coming down the north road?",
        line2: "Thorold brought down three straight red pines at dawn. I'll be carving rune chests from them all week."
    },
    {
        a: "leif", b: "arnheid", context: "any",
        line1: "Arnheid, the dried mint and chamomile you brought over made tonight's spiced cider a village favorite!",
        line2: "A pinch of crushed orange peel and dried clove makes all the difference, Leif. Glad everyone's enjoying it!"
    },
    {
        a: "arnheid", b: "leif", context: "any",
        line1: "Leif, have you rested your feet today? Running the tavern keeps you on the move from sunrise to midnight.",
        line2: "Ah, seeing the village happy around the hearth gives me all the energy I need, Arnheid. But I'll gladly take a cup of herbal tea!"
    },
    {
        a: "ragnar", b: "astrid", context: "any",
        line1: "Astrid, those oat and honey biscuits were a lifesaver on the northern mountain pass today.",
        line2: "I baked them extra dense with dried cranberries so they'd keep well in your saddlebags, Ragnar."
    },
    {
        a: "astrid", b: "ragnar", context: "any",
        line1: "Ragnar, did you scout the eastern road? Is the grain cart from the valley still on schedule?",
        line2: "Saw them crossing the stone bridge two hours ago. Safe passage, they'll arrive before dusk!"
    },
    {
        a: "malik", b: "freya", context: "any",
        line1: "Freya, I finished smoothing the new pear-wood loom shuttles. No burrs to snag your threads.",
        line2: "Oh Malik, the polished grain is like silk! My hands won't get blistered during long blanket weaves now."
    },
    {
        a: "freya", b: "malik", context: "any",
        line1: "Malik, do you need more woven wool strips to line the inside of the tool chests?",
        line2: "Yes please, Freya! That wool lining keeps the chisels from rattling and dulling against the oak."
    },
    {
        a: "astrid", b: "arnheid", context: "any",
        line1: "Arnheid, your fresh rosemary gave this morning's loaves the most wonderful pine aroma!",
        line2: "I'm so glad! I just hung three bundles of wild mountain thyme if you want to experiment with tomorrow's batch."
    },
    {
        a: "astrid", b: "arnheid", context: "tavern",
        line1: "Arnheid, did you get a chance to try the warm honey scone? I used your crushed lavender.",
        line2: "It was sublime, Astrid! The gentle floral note cuts the rich sweetness perfectly. I saved one for evening tea."
    },
    {
        a: "leif", b: "astrid", context: "any",
        line1: "Astrid, tonight's stew pot is almost empty—everyone is asking for thick slices of your sourdough.",
        line2: "I've got six crusty loaves cooling on the tavern rack, Leif. Warm from the stone oven!"
    },
    {
        a: "astrid", b: "leif", context: "any",
        line1: "Leif, how much butter do you have left in the cool cellar? I need a slab for tomorrow's brioche.",
        line2: "Two full crocks from yesterday's churning, Astrid. Take whatever you need for the morning bake."
    },
    {
        a: "ragnar", b: "freya", context: "any",
        line1: "Freya, that wool riding cloak you made deflected the freezing ridge mist like duck feathers.",
        line2: "Tightly woven boiled sheep wool, Ragnar! The natural lanolin keeps out the harshest alpine rain."
    },
    {
        a: "freya", b: "ragnar", context: "any",
        line1: "Ragnar, Stormhoof's wool saddle blanket is wearing thin around the girth. Could you bring it over?",
        line2: "I will right after stable grooming, Freya! That blanket has kept him warm through two rough winters."
    },
    {
        a: "malik", b: "arnheid", context: "any",
        line1: "Arnheid, the cedar storage boxes for your dried thyme and sage are ready.",
        line2: "The aromatic cedar will keep the pests away all winter. Thank you so much, Malik!"
    },
    {
        a: "arnheid", b: "malik", context: "any",
        line1: "Malik, you've been carving non-stop since dawn. Have you taken a break to stretch your wrists?",
        line2: "Good reminder, Arnheid! Time slips away when the grain of the wood calls. Let me roll my shoulders."
    },
    {
        a: "leif", b: "malik", context: "any",
        line1: "Malik, thanks for reinforcing the hearth bench. Thorold and Sigurd almost cracked it earlier!",
        line2: "Oak pins and hide glue, Leif. Even those two giants can't snap it now."
    },
    {
        a: "ragnar", b: "leif", context: "any",
        line1: "Leif, scouted the digital frontiers—Steam and Epic Games dropped fresh free bounties this week!",
        line2: "Good scout work, Ragnar! I'll put a chalk notice by the tavern door so the travelers can claim them."
    },
    {
        a: "leif", b: "ragnar", context: "tavern",
        line1: "Ragnar, cold wind blowing off the peaks tonight. A stool by the hearth is waiting for you with warm cider.",
        line2: "Just what a weary ranger needs, Leif! Stormhoof is groomed and bedded down in the stable."
    },
    {
        a: "freya", b: "arnheid", context: "any",
        line1: "Arnheid, that batch of elderberry you gave me made the deepest royal purple dye for our winter cloaks.",
        line2: "It's the mineral content from the mountain stream soil. It holds color without fading in the rain."
    },

    // ── Table 2 Tavern & Daytime Interactions ──────────────────────────────
    {
        a: "gunnar", b: "sigurd", context: "any",
        line1: "Sigurd, that replacement ash-wood oar feels balanced like an extension of my arm.",
        line2: "Tapered it specifically for your rowing stroke, Gunnar. Let me know if the grip needs beeswax."
    },
    {
        a: "sigurd", b: "gunnar", context: "any",
        line1: "Gunnar, can you look at the skiff's bow stem? I scraped a hidden boulder near the reeds.",
        line2: "I'll bring my cedar planks and waterproof pine pitch down to the pier this afternoon, Gunnar."
    },
    {
        a: "thorold", b: "sigurd", context: "tavern",
        line1: "Sigurd, arm wrestling rematch by the hearth! Five silver pennies say I pin your wrist tonight.",
        line2: "Five silver? Deal, Thorold! But remember who planed the oak bench your elbow is bracing against!"
    },
    {
        a: "sigurd", b: "thorold", context: "any",
        line1: "Thorold, those straight red pines you felled this morning have the clearest grain I've seen all year.",
        line2: "Told you, Sigurd! Selected them from the dry ridge where the trees grow slow and dense."
    },
    {
        a: "hakon", b: "thorold", context: "any",
        line1: "Thorold! Did you test that carbon-steel splitting wedge on the frozen oak logs?",
        line2: "Broke straight through the grain in one swing, Hakon! Saved me hours of splitting work."
    },
    {
        a: "thorold", b: "hakon", context: "any",
        line1: "Hakon, bring your whetstone over—I nicked the secondary bevel on a quartz knot yesterday.",
        line2: "Bring the head to the forge, Thorold. I'll regrind the curve and hone it shaving-sharp before lunch."
    },
    {
        a: "einar", b: "thorfinn", context: "any",
        line1: "Thorfinn, the granary floor is swept and dry. We can start storing the winter barley.",
        line2: "Aye, Einar! The sacks are stacked on pallets so the ground moisture won't reach them."
    },
    {
        a: "thorfinn", b: "einar", context: "any",
        line1: "Einar, look at the eastern clouds. The rain will hit before dusk—we should get the dry hay stacked first.",
        line2: "Agreed, Thorfinn. I'll hitch the cart and load the northern furrow bales right away."
    },
    {
        a: "hakon", b: "einar", context: "any",
        line1: "Einar, how did the newly tempered plowshare bite into that rocky west hillside?",
        line2: "Sliced right through without a chip, Hakon! You saved my draft horse from straining."
    },
    {
        a: "einar", b: "hakon", context: "any",
        line1: "Hakon, the teeth on the grain sickle are getting worn down after two weeks of harvesting.",
        line2: "Leave it by the anvil, Einar. I'll peen the edge and quench it in brine before dinner."
    },
    {
        a: "gunnar", b: "leif", context: "any",
        line1: "Leif, landed a twelve-pound lake trout off the deep pier this morning!",
        line2: "Splendid catch, Gunnar! I'll smoke it over sweet applewood shavings for tonight's tavern feast."
    },
    {
        a: "sigurd", b: "einar", context: "any",
        line1: "Einar, the barn door hinges were sagging, but I rehung them with locust wood dowels.",
        line2: "Much obliged, Sigurd! The wind was rattling them all night last Tuesday."
    },
    {
        a: "hakon", b: "gunnar", context: "any",
        line1: "Gunnar, I finished forging those heavy brass sinkers and barbed steel hooks.",
        line2: "Just in time, Hakon! The deep lake pike have been snapping lighter wire all week."
    },
    {
        a: "thorold", b: "thorfinn", context: "any",
        line1: "Thorfinn, need a hand stacking the heavy timber beams near the barn lean-to tomorrow?",
        line2: "I'd appreciate that, Thorold. Those eight-foot pine logs are a bit much for one pair of arms."
    },
    {
        a: "gunnar", b: "thorfinn", context: "any",
        line1: "Thorfinn, the weather over the lake is turning crisp. The autumn breeze carries the smell of wheat.",
        line2: "Autumn is harvest season, Gunnar! Best time of year in Widgetwick."
    },
    {
        a: "sigurd", b: "hakon", context: "any",
        line1: "Hakon, I need three heavy strap hinges for the church chest lid. Can you forge them with leaf tips?",
        line2: "Leaf tips are my specialty, Sigurd. I'll heat up the forge right after lunch."
    },
    {
        a: "einar", b: "thorold", context: "any",
        line1: "Thorold, could you split a cord of dry ash logs for the farmhouse hearth?",
        line2: "Already seasoned behind the shed, Einar! I'll haul them over in the wheelbarrow before sunset."
    },
    {
        a: "astrid", b: "thorfinn", context: "any",
        line1: "Thorfinn! Freshly stone-ground flour from the barn mill? The bakery bins were running low.",
        line2: "Five full sacks of finest milled rye, Astrid! Sifted twice and ground fine for your sourdough."
    },
    {
        a: "freya", b: "einar", context: "any",
        line1: "Einar, is the flax crop ready for retting by the pond?",
        line2: "Aye, Freya! Stalks have turned golden and the seed pods are rattling. I'll bundle them today."
    },
    {
        a: "malik", b: "hakon", context: "any",
        line1: "Hakon, do you have four corner brackets with counter-sunk rivet holes?",
        line2: "Forging a fresh set right now, Malik. Give me ten minutes at the anvil and they're yours."
    },
    {
        a: "ragnar", b: "gunnar", context: "any",
        line1: "Gunnar, saw wild geese resting near the north reeds. The lake looks calm for rowing today.",
        line2: "Aye, gentle ripple water! Time to set the drift nets by the lily pads."
    },
    {
        a: "arnheid", b: "malik", context: "any",
        line1: "Malik, could you carve a few small cedar herb boxes for my dried lavender?",
        line2: "Consider it done, Arnheid. Cedar keeps the moths away naturally. I'll carve rune accents on the lids."
    },
    {
        a: "freya", b: "thorold", context: "any",
        line1: "Thorold, I finished those heavy wool fingerless gloves you asked for.",
        line2: "Bless you, Freya! The morning mountain frost was making my axe handle freezing to hold."
    }
];

// Villager topic metadata for dynamic coherent fallback generation
var VILLAGER_TOPICS = {
    ragnar: {
        craft: "Scouting",
        workplace: "the mountain trails and stable",
        workTopic: "scouting the perimeter ridges",
        workDetail: "The high mountain passes are calm today, and Stormhoof had a good gallop down the meadow.",
        question: "How are the trails holding up after the morning frost?"
    },
    leif: {
        craft: "Hospitality & Brewing",
        workplace: "the tavern and cellars",
        workTopic: "tapping spiced cider and roasting autumn stew",
        workDetail: "The hearth fire is roaring and I just tapped a fresh cask of amber honey mead.",
        question: "Is the tavern ready for the evening feast tonight?"
    },
    malik: {
        craft: "Fine Woodcraft & Furniture",
        workplace: "the master crafting bench",
        workTopic: "carving dovetail joints and rune chests",
        workDetail: "Smoothing out the oak storage chest lids with beeswax and tung oil.",
        question: "What fine piece are you carving on the bench today?"
    },
    einar: {
        craft: "Farming & Crops",
        workplace: "the open farm fields",
        workTopic: "tending the winter barley and garden rows",
        workDetail: "The soil is rich and moist. The pumpkin patch has produced some prize squash this season.",
        question: "How are the autumn crops coming along?"
    },
    thorfinn: {
        craft: "Milling & Grain Storage",
        workplace: "the red barn and mill",
        workTopic: "sifting flour and stacking hay bales",
        workDetail: "The stone mill wheel is turning smooth. Sifted five sacks of fine rye flour this morning.",
        question: "Have you finished threshing the northern field grain?"
    },
    thorold: {
        craft: "Lumberjack & Forestry",
        workplace: "the pine forest and woodyard",
        workTopic: "felling tall red pines and splitting firewood",
        workDetail: "Cleared three dry pines off the ridge. Straight grain and fragrant resin, perfect for beams.",
        question: "Any good timber felled on the north ridge today?"
    },
    gunnar: {
        craft: "Fishing & Net Mending",
        workplace: "the lake pier and skiff",
        workTopic: "trolling the deep waters for trout",
        workDetail: "The water is crystal clear by the lily pads. Landed two fat silver perch before noon.",
        question: "Are the fish biting out by the deep water?"
    },
    arnheid: {
        craft: "Herbal Medicine & Salves",
        workplace: "the herbalist cottage and drying racks",
        workTopic: "brewing restorative tonics and drying lavender",
        workDetail: "The chamomile and elderberry harvest dried with wonderful color. Preparing winter salves.",
        question: "What soothing herbal remedies are you preparing today?"
    },
    astrid: {
        craft: "Baking & Hearth Cooking",
        workplace: "the stone oven bakery",
        workTopic: "proving sourdough dough and baking sweet rolls",
        workDetail: "The stone hearth oven is at peak heat. Baked fresh caraway loaves and cinnamon buns.",
        question: "What delicious bread is coming out of your oven today?"
    },
    sigurd: {
        craft: "Carpentry & Joinery",
        workplace: "the carpenter workshop",
        workTopic: "planing skiff keels and fitting timber beams",
        workDetail: "Planing an ash-wood bench with fine shavings. The wood has a gorgeous wavy grain.",
        question: "How are the timber joints coming together in your shop?"
    },
    hakon: {
        craft: "Blacksmithing & Tool Forging",
        workplace: "the blacksmith forge",
        workTopic: "tempering plowshares and hammering tool steel",
        workDetail: "The forge coals are glowing white hot. Just finished quenching a batch of heavy iron hinges.",
        question: "What are you hammering out on the anvil today?"
    },
    freya: {
        craft: "Weaving & Textile Dyeing",
        workplace: "the weaving cabin and loom",
        workTopic: "weaving warm woolen blankets and dyeing thread",
        workDetail: "The loom is strung with indigo-dyed wool. Weaving a double-thick tartan blanket for the frost.",
        question: "How is the weaving pattern progressing on your grand loom?"
    },
    ingrid: {
        craft: "Market Trading & Goods",
        workplace: "the morning market stall",
        workTopic: "arranging fresh apples, honey jars, and dried goods",
        workDetail: "Folks are trading briskly at the market square today—hardly a jar of honey left on the shelf!",
        question: "What fresh wares have you set out on the market stall today?"
    },
    soren: {
        craft: "Music & Storytelling",
        workplace: "Fountain Plaza and the campfire clearing",
        workTopic: "composing ballads and gathering village tales",
        workDetail: "Strung fresh gut strings on my lute and sketched a new verse about Gunnar's giant lake trout.",
        question: "Any new ballads or tales ready for the campfire tonight?"
    },
    tove: {
        craft: "Beekeeping & Honey",
        workplace: "the oak grove apiary",
        workTopic: "tending the hives and pouring beeswax candles",
        workDetail: "The clover hives are humming strong; harvested two golden frames of wildflower comb.",
        question: "How are the bees faring in the oak grove meadow?"
    },
    bram: {
        craft: "Woodcarving & Whittling",
        workplace: "the Carpenter Hall carving bench",
        workTopic: "carving oak spoons, bowls, and rune charms",
        workDetail: "Just finished sanding a set of birchwood mugs and carved duck figurines for the market.",
        question: "What fine wooden pieces are you carving today?"
    },
    klara: {
        craft: "Cartography & Stargazing",
        workplace: "the pier and drafting table",
        workTopic: "surveying the valley trails and charting stars",
        workDetail: "Inked the northern pine ridge onto my parchment map and noted last night's constellations.",
        question: "Mapped any new trails or coves around the lake lately?"
    },
    maren: {
        craft: "Orchard & Berry Farming",
        workplace: "the East Berry & Orchard Field",
        workTopic: "picking sweet berries and pruning apple boughs",
        workDetail: "Picked two baskets of ripe crimson berries and crisp russet apples this morning.",
        question: "How is the fruit harvest looking in the eastern orchard?"
    },
    rowan: {
        craft: "Pottery & Kiln Glazing",
        workplace: "the Potter's Kiln & Studio",
        workTopic: "throwing clay mugs and glazing honey jars",
        workDetail: "Unloaded a batch of ash-glazed stoneware jars from the kiln—warm and ring-true.",
        question: "What are you firing in the pottery kiln today?"
    },
    alden: {
        craft: "Shepherding & Wool",
        workplace: "the South Shepherd's Pasture",
        workTopic: "tending the sheep and hauling sweet hay",
        workDetail: "The flock grazed happily by the clover fence; sheared a bundle of soft fleece for Freya.",
        question: "How are the sheep faring down in the southern pasture?"
    },
    oskar: {
        craft: "Windmill Milling",
        workplace: "the South-East Windmill",
        workTopic: "grinding winter wheat into fine flour",
        workDetail: "The south breeze turned the sails briskly all morning—ground four sacks of fine flour.",
        question: "Is the windmill catching a good breeze today?"
    },
    lina: {
        craft: "Street Lighting & Lanterns",
        workplace: "the village streets and plazas",
        workTopic: "trimming lamp wicks and refilling oil flasks",
        workDetail: "Cleaned every brass lantern glass along South Meadow Lane so dusk glows bright.",
        question: "Are all the street lamps ready for tonight's dusk?"
    },
    henrik: {
        craft: "Cobbling & Leatherwork",
        workplace: "the Cobbler's Workshop",
        workTopic: "stitching boots and oiling saddle leather",
        workDetail: "Resoled two pairs of logger's boots for Thorold and stitched a new bridle for Stormhoof.",
        question: "How is the leatherwork coming along on your bench?"
    },
    vera: {
        craft: "Chronicles & Village Archives",
        workplace: "the Stone Shrine and Town Hall Library",
        workTopic: "recording village history and posting notices",
        workDetail: "Copied down Soren's newest ballad and pinned the market schedule to the Plaza Notice Board.",
        question: "What new entries have you written in the village chronicle?"
    },
    bryn: {
        craft: "Herb Gardening & Lavender",
        workplace: "the East Lavender & Herb Meadow",
        workTopic: "tending lavender spikes and golden chamomile",
        workDetail: "The eastern herb rows are in full purple bloom—cut fresh bundles for Arnheid and Tove's bees.",
        question: "How are the lavender and chamomile rows blooming?"
    },
    halvar: {
        craft: "Forestry & Storytelling",
        workplace: "Meadow Lodge and the forest trails",
        workTopic: "checking old pine ridges and sharing valley lore",
        workDetail: "Walked the eastern timberline at sunrise—the pines smell crisp and the trails are clear.",
        question: "What stories did the forest trails bring today?"
    },
    fenn: {
        craft: "Clockmaking & Tinkering",
        workplace: "the Meadow Lodge workbench",
        workTopic: "calibrating brass gears and pocket watches",
        workDetail: "Oiled the escapement wheels on my new chime clock so it strikes right on the hour.",
        question: "How are the brass gears and clockworks running today?"
    },
    otto: {
        craft: "River Ferrying & Boating",
        workplace: "the Lakeside Pier and creek bridges",
        workTopic: "mending skiff oars and watching the currents",
        workDetail: "Paddled across the northern cove at dawn—the water was smooth as glass.",
        question: "How's the current running under the stone bridges today?"
    },
    mina: {
        craft: "Net Weaving & Rivercraft",
        workplace: "the Lakeside Cabin and creek bank",
        workTopic: "braiding linen river nets and fishing twine",
        workDetail: "Finished knotting a fresh willow-frame dip net for Otto and Kip.",
        question: "How are the new linen river nets coming along?"
    },
    kip: {
        craft: "Pebble Diving & River Games",
        workplace: "the Lakeside Bridge and Schoolhouse",
        workTopic: "collecting smooth river pebbles and skipping stones",
        workDetail: "Skipped a flat slate stone six times right past the pier!",
        question: "Did you find any shiny river pebbles today?"
    },
    reynard: {
        craft: "Woodland Tinkering",
        workplace: "the South-East Farmhouse and Market Square",
        workTopic: "fitting brass rivets and clever wooden latches",
        workDetail: "Built a brass weathervane spinner with Fenn for the farmhouse gable.",
        question: "What clever contraption are you tinkering with today?"
    },
    faye: {
        craft: "Natural Silk Dyeing",
        workplace: "the Lavender Meadow and Emerald Craft Stall",
        workTopic: "steeping elderberry and marigold dye vats",
        workDetail: "Steeped a fresh kettle of plum-and-gold silk ribbons for Market Square.",
        question: "What colors came out of the dye kettles today?"
    },
    kit: {
        craft: "Acorn Seeking & Exploring",
        workplace: "the Orchard edge and Fountain Plaza",
        workTopic: "hunting golden acorns and playing tag",
        workDetail: "Found a whole pocketful of shiny acorns under the old oak tree!",
        question: "How many shiny acorns did you find today?"
    },
    aldric: {
        craft: "Arcane Research & Alchemy",
        workplace: "the Mage's Tower",
        workTopic: "distilling moonstone elixirs and scribing runes",
        workDetail: "Hmph! Would have finished my astral charts already if folks stopped interrupting me!",
        question: "What are you muttering about up in that stone tower?"
    }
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
        var casual = _pick([
            [ "Hey " + nmB + ", slow afternoon or keeping busy?", "Bit of both, " + nmA + ". Just glad the breeze is nice today." ],
            [ "Good to run into you, " + nmB + ". Everything alright on your end?", "Yeah, can't complain. Quiet stretch in Widgetwick lately." ],
            [ "You look like you've been on your feet all morning, " + nmB + ".", "Feels like it, " + nmA + ". Definitely ready for a hot mug later." ]
        ]);
        return { speakerA: nmA, roleA: vA.role, line1: casual[0], speakerB: nmB, roleB: vB.role, line2: casual[1] };
    }

    var pool = null;

    if (context === "rain") {
        pool = [
            [
                "Oof, this rain came down fast, didn't it, " + nmB + "? Did you get caught out in it?",
                "Just barely made it under cover, " + nmA + ". " + tB.workDetail,
                "Smart move. Hopefully it clears up before dusk."
            ],
            [
                "Nothing makes you want a warm stew faster than a downpour like this, right " + nmB + "?",
                "Tell me about it. I was right in the middle of " + tB.workTopic + " when the sky opened up.",
                "At least the gardens and fields are loving it."
            ],
            [
                "Hey " + nmB + ", staying dry? The roads are already turning to puddles out there.",
                "Trying my best, " + nmA + "! " + tB.workDetail + " Guess I'll wait the worst of it out."
            ],
            [
                "Always kind of cozy listening to rain on the shingles, isn't it, " + nmB + "?",
                "Long as my boots aren't soaked, yeah. How's " + tA.workplace + " holding up in the wet?",
                "Roof's dry, hearth's warm—can't ask for much more."
            ]
        ];
    } else if (context === "snow") {
        pool = [
            [
                "Brr—frost's got a real bite today, " + nmB + ". You keeping warm over at " + tB.workplace + "?",
                "Layered up in thick wool, " + nmA + ". " + tB.workDetail,
                "Good call. My fingers went numb ten minutes ago."
            ],
            [
                "Look at the snow piling up on the eaves, " + nmB + ". Whole valley looks like a postcard.",
                "Sure is pretty, " + nmA + ", though it makes " + tB.workTopic + " a bit slower.",
                "True enough. First round of spiced cider at Leif's is on me tonight."
            ],
            [
                "Careful on the bridge stones, " + nmB + "—they're slick with fresh snow.",
                "Thanks for the heads-up, " + nmA + ". " + tB.workDetail + " Ready for a fire already."
            ]
        ];
    } else if (context === "campfire") {
        pool = [
            [
                "Pass a roasted chestnut, " + nmB + "—this fire feels amazing after a long day.",
                "Here you go, " + nmA + ". " + tB.workDetail + " Feels good to finally sit down.",
                "You earned it. Nothing beats pine smoke and good company."
            ],
            [
                "Embers are burning real nice tonight, " + nmB + ". How'd things go over at " + tB.workplace + "?",
                "Pretty steady, " + nmA + ". " + tB.workDetail
            ],
            [
                "Quiet out here by the trees, isn't it, " + nmB + "? Nice change of pace from " + tA.workplace + ".",
                "Yeah, I needed this. Just listening to the logs pop and letting the day wind down."
            ]
        ];
    } else if (context === "library") {
        pool = [
            [
                "Didn't expect to see you in the library tonight, " + nmB + ". Reading anything good?",
                "Flipping through the old valley maps, " + nmA + ". " + tB.workDetail,
                "Vera's got half a century of notes tucked in those shelves."
            ],
            [
                "Nice and quiet in here by the candles, huh " + nmB + "?",
                "Best spot in town to clear your head after " + tB.workTopic + "."
            ]
        ];
    } else if (context === "concert") {
        pool = [
            [
                "Soren's really in the zone on that lute tonight, isn't he, " + nmB + "?",
                "Right? Best way to shake off a busy day. " + tB.workDetail,
                "I could sit on these benches and listen till midnight."
            ],
            [
                "Hey " + nmB + ", glad you made it to the show. Rough day at " + tB.workplace + "?",
                "Not bad at all, " + nmA + ". " + tB.workDetail + " Music makes everything better."
            ]
        ];
    } else if (context === "market" || context === "morning") {
        pool = [
            [
                "Morning, " + nmB + "! You're up early—already heading to " + tB.workplace + "?",
                "Always, " + nmA + ". " + tB.workDetail + " You grab any of Astrid's warm rolls yet?",
                "Smelled 'em from across the square. Definitely stopping by."
            ],
            [
                "Hey " + nmB + ", crisp morning out, isn't it? " + tB.question,
                "Morning, " + nmA + ". " + tB.workDetail
            ],
            [
                "Still waking up over here, " + nmB + ". Tell me your morning's going smoother than mine.",
                "Ha, barely, " + nmA + ". Just getting started on " + tB.workTopic + ".",
                "Well, one cup of tea at a time, right?"
            ],
            [
                "Good morning, " + nmB + ". Square's already lively today.",
                "Sure is, " + nmA + ". Picking up a few things before I get buried in " + tB.workTopic + "."
            ]
        ];
    } else if (context === "tavern" || context === "night" || (hour !== undefined && (hour >= 19 || hour < 6))) {
        pool = [
            [
                "Evening, " + nmB + ". Pull up a chair—how'd your day treat you?",
                "Long one, " + nmA + ", not gonna lie. " + tB.workDetail,
                "Sounds like you've earned a warm drink and a quiet evening."
            ],
            [
                "Hey " + nmB + ", glad I caught you before you turned in. " + tB.question,
                "Evening, " + nmA + ". " + tB.workDetail + " Ready to put my feet up now."
            ],
            [
                "Lanterns look great along the road tonight, don't they, " + nmB + "?",
                "Lina keeps 'em trimmed spotless. How'd things wrap up at " + tA.workplace + "?",
                "All tidied up. Tomorrow's problem now."
            ],
            [
                "Nothing beats the hearth after a full day of " + tA.craft.toLowerCase() + ", right " + nmB + "?",
                "You won't hear me arguing, " + nmA + ". " + tB.workDetail
            ]
        ];
    } else {
        pool = [
            [
                "Hey " + nmB + ", got a second? " + tB.question,
                "Always, " + nmA + ". " + tB.workDetail,
                "Nice—sounds like you've got it well in hand."
            ],
            [
                "Running errands from " + tA.workplace + ", " + nmB + ". How's your afternoon looking?",
                "Pretty good so far, " + nmA + ". " + tB.workDetail
            ],
            [
                "There you are, " + nmB + ". Still busy with " + tB.workTopic + "?",
                "You know it, " + nmA + ". " + tB.workDetail + " How's " + tA.workplace + "?",
                "Busy enough to keep me out of trouble."
            ],
            [
                "Afternoon, " + nmB + ". Swear the breeze off the lake feels nicer every day.",
                "Right? Makes it hard to stay indoors at " + tB.workplace + " when the sun's out.",
                "Take five minutes and enjoy it—the work'll still be there."
            ],
            [
                "Hey " + nmB + ", haven't seen you since yesterday. Everything good?",
                "All good, " + nmA + "! " + tB.workDetail + " Catch you at the tavern later?"
            ],
            [
                "Whew, needed to stretch my legs after " + tA.workplace + ". How's your end going, " + nmB + "?",
                "Steady as ever, " + nmA + ". " + tB.workDetail
            ]
        ];
    }

    var chosen = _pick(pool);
    var res = {
        speakerA: nmA, roleA: vA.role, line1: chosen[0],
        speakerB: nmB, roleB: vB.role, line2: chosen[1]
    };
    if (chosen.length >= 3) res.line3 = chosen[2];
    return res;
}

// Master dialogue retrieval: returns { speakerA, roleA, line1, speakerB, roleB, line2, [line3] }
function getDialogue(vAOrId, vBOrId, context, hour) {
    var vA = _findVillager(vAOrId);
    var vB = _findVillager(vBOrId);
    if (!vA || !vB) return null;
    var idA = vA.id;
    var idB = vB.id;
    if (idA === "vagrant" || idB === "vagrant") return null;
    var ctx = context || "any";

    // 1. Check for authored pairwise dialogues (~65% chance when available so dynamic weather/time lines also shine)
    var matches = [];
    for (var i = 0; i < PAIRED_DIALOGUES.length; i++) {
        var d = PAIRED_DIALOGUES[i];
        var isPair = (d.a === idA && d.b === idB) || (d.a === idB && d.b === idA);
        if (isPair) {
            if (d.context === "any" || d.context === ctx || (ctx === "tavern" && d.context === "tavern")) {
                matches.push(d);
            }
        }
    }

    if (matches.length > 0 && Math.random() < 0.65) {
        var chosen = matches[Math.floor(Math.random() * matches.length)];
        if (chosen.a === idA) {
            return {
                speakerA: vA.name, roleA: vA.role, line1: chosen.line1,
                speakerB: vB.name, roleB: vB.role, line2: chosen.line2,
                line3: chosen.line3 || ""
            };
        } else {
            return {
                speakerA: vB.name, roleA: vB.role, line1: chosen.line1,
                speakerB: vA.name, roleB: vA.role, line2: chosen.line2,
                line3: chosen.line3 || ""
            };
        }
    }

    // 2. Natural, weather- and time-aware dynamic conversation
    return generateDynamicConversation(vA, vB, ctx, hour);
}

// Legacy gossip dialogues list for backward-compatibility
var GOSSIP_DIALOGUES = PAIRED_DIALOGUES.map(function(d) {
    return {
        speaker: d.a,
        listener: d.b,
        text: d.line1
    };
});


// Soothing, restorative mindfulness prompts from Herbalist Arnheid
var MINDFULNESS_PROMPTS = [
    "Take a gentle breath with the mountain wind... How is your body feeling right now in this moment?",
    "Notice the steady rhythm of your breathing. Are your shoulders soft, or holding tension?",
    "A moment of pause: Have you rested your eyes and had a sip of clean water recently?",
    "Watch the ripples drift across the lake... What is one small, quiet thing you are grateful for today?",
    "Release any tightness in your jaw and hands. You are doing well, and there is no rush.",
    "Breathe in the scent of pine and chamomile... Give yourself permission to pause for just one slow breath.",
    "Look up from your screen into the distance for a moment... Let your eyes soften and rest.",
    "Notice the calm space between each breath. Even a busy day has room for quiet peace."
];

// Visible daytime delivery routes (villagers haul items between workshops and the tavern)
var DELIVERY_ERRANDS = [
    {
        villagerId: "thorfinn",
        itemIndex: 0, // Wheat
        itemName: "Milled Wheat",
        sourceNode: "barn_doorstep",
        destNode: "bakery_doorstep",
        destX: 566, destY: 222,
        startMsg: "Hauling freshly threshed wheat flour to Astrid's bakery!",
        completeMsg: "Flour delivered! The bakery oven smells wonderful."
    },
    {
        villagerId: "astrid",
        itemIndex: 1, // Bread
        itemName: "Warm Sourdough",
        sourceNode: "bakery_doorstep",
        destNode: "tavern_doorstep",
        destX: 230, destY: 142,
        startMsg: "Taking a basket of warm crusty loaves over to Leif at the tavern!",
        completeMsg: "Delivered fresh bread for tonight's tavern stew!"
    },
    {
        villagerId: "thorold",
        itemIndex: 2, // Timber
        itemName: "Pine Planks",
        sourceNode: "lumber_clearing",
        destNode: "carpenter_doorstep",
        destX: 800, destY: 222,
        startMsg: "Carrying straight pine timber over to Sigurd's workshop!",
        completeMsg: "Delivered pine logs to the carpenter."
    },
    {
        villagerId: "gunnar",
        itemIndex: 4, // Fish
        itemName: "Lake Trout",
        sourceNode: "pier_entrance",
        destNode: "tavern_doorstep",
        destX: 230, destY: 142,
        startMsg: "Carrying fresh silver trout from the pier to the tavern kitchen!",
        completeMsg: "Fresh catch delivered to the tavern kitchen!"
    },
    {
        villagerId: "arnheid",
        itemIndex: 3, // Herbal tea
        itemName: "Chamomile Tonic",
        sourceNode: "herbalist_doorstep",
        destNode: "tavern_doorstep",
        destX: 230, destY: 142,
        startMsg: "Bringing a jug of calming chamomile tea to Leif's tavern!",
        completeMsg: "Herbal tea delivered to warm the villagers."
    },
    {
        villagerId: "einar",
        itemIndex: 0, // Grain / Straw
        itemName: "Sweet Hay",
        sourceNode: "barn_doorstep",
        destNode: "outskirt_stables_doorstep",
        destX: 1424, destY: 372,
        startMsg: "Carrying fresh sweet hay to Ragnar's stable for Stormhoof!",
        completeMsg: "Hay delivered to the stable! Stormhoof gave a happy nicker."
    },
    {
        villagerId: "tove",
        itemIndex: 3, // Honey / Jar
        itemName: "Wildflower Honey",
        sourceNode: "apiary_doorstep",
        destNode: "market_square",
        destX: 200, destY: 174,
        startMsg: "Bringing fresh golden honey jars to Ingrid's market stall!",
        completeMsg: "Honey jars delivered to the morning market!"
    },
    {
        villagerId: "maren",
        itemIndex: 1, // Fruit / Bakery goods
        itemName: "Orchard Berries",
        sourceNode: "berry_field",
        destNode: "bakery_doorstep",
        destX: 566, destY: 222,
        startMsg: "Hauling fresh crimson berries to Astrid's bakery for tarts!",
        completeMsg: "Orchard berries delivered to the bakery!"
    },
    {
        villagerId: "alden",
        itemIndex: 5, // Cloth / Wool
        itemName: "Soft Fleece",
        sourceNode: "shepherd_pasture",
        destNode: "weaver_doorstep",
        destX: 842, destY: 442,
        startMsg: "Bringing freshly sheared fleece to Freya's weaving loom!",
        completeMsg: "Soft fleece delivered to the weaver!"
    },
    {
        villagerId: "oskar",
        itemIndex: 0, // Grain / Flour
        itemName: "Stone-Ground Flour",
        sourceNode: "windmill_doorstep",
        destNode: "bakery_doorstep",
        destX: 566, destY: 222,
        startMsg: "Hauling freshly milled flour from the Windmill to Astrid's bakery!",
        completeMsg: "Stone-ground flour delivered to the bakery!"
    }
];

