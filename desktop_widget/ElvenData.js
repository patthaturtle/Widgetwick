// ElvenData.js - Imladris Glade (Forested Rivendell Sanctuary)
// 20 Elven villagers (8 male, 8 female, 4 children), 15 woodland pavilions,
// 3 perpendicular arched bridges, organic mossy-trail waypoint graph & Rivendell dialogues.
.pragma library
.import "VillageConfig.js" as Config

var VILLAGERS = [
    // ── 8 ELVEN MEN ──────────────────────────────────────────────────────────
    {
        id: "aelindor",
        name: "Aelindor",
        role: "Lord of the Glade",
        gender: "male",
        sprite: Config.assetUrl("elven_aelindor.png"),
        home: { x: 836, y: 356 },
        bed: { x: 804, y: 326 },
        work: { x: 845, y: 476 },
        hall: { x: 886, y: 344 },
        workSpots: [
            { x: 845, y: 476, dir: 0 },  // Presiding at the Council Ring beneath golden beeches
            { x: 895, y: 344, dir: 0 },  // Welcoming guests inside the Grand Hall
            { x: 1235, y: 234, dir: 3 }, // Consulting chronicles in the Hall of Lore
            { x: 626, y: 120, dir: 3 },  // Greeting travelers at the Northern Forest Archway
            { x: 625, y: 582, dir: 0 }   // Overlooking Swan Lagoon from South Willow Bridge
        ],
        thoughts: [
            "The valley is quiet along the mossy trail today.",
            "The Bruinen runs loud down the north cliffs this morning.",
            "Good folk up in Widgetwick. The river ties both valleys together.",
            "Lirien has been laughing by the Council Ring all afternoon."
        ]
    },
    {
        id: "thalorien",
        name: "Thalorien",
        role: "Master Jewelsmith",
        gender: "male",
        sprite: Config.assetUrl("elven_thalorien.png"),
        actionSprite: Config.assetUrl("elven_thalorien_forge.png"),
        home: { x: 454, y: 210 },
        bed: { x: 436, y: 196 },
        work: { x: 478, y: 422 },
        hall: { x: 862, y: 368 },
        workSpots: [
            { x: 478, y: 422, dir: 3 },  // Tempering star-silver inside the Silver-Forge!
            { x: 434, y: 450, dir: 1 },  // Hammering star-silver beside the mossy quenching spring
            { x: 396, y: 462, dir: 3 },  // Quenching hot blades in the forest star-spring
            { x: 506, y: 414, dir: 3 }   // Setting moonstones at indoor jewel bench
        ],
        thoughts: [
            "Shaping a mallorn-leaf clasp on the anvil. Clean grain this batch.",
            "Miriel's cloaks need decent clasps, not soft tin.",
            "Faelar always stops by to watch the forge sparks.",
            "Good smithing takes steady hands and patience."
        ]
    },
    {
        id: "caelumir",
        name: "Caelumir",
        role: "Chief Sylvan Ranger",
        gender: "male",
        sprite: Config.assetUrl("elven_caelumir.png"),
        actionSprite: Config.assetUrl("elven_caelumir_bow.png"),
        home: { x: 224, y: 574 },
        bed: { x: 202, y: 560 },
        work: { x: 332, y: 562 },
        hall: { x: 928, y: 368 },
        workSpots: [
            { x: 332, y: 562, dir: 2 },  // Loosing silver-fletched arrows at Forest Archery Glade
            { x: 626, y: 102, dir: 3 },  // Watching the Northern Forest Archway trail
            { x: 572, y: 224, dir: 0 },  // Pausing on the North Mossy Arch Bridge
            { x: 235, y: 574, dir: 3 },  // Crafting yew bows inside the Ranger Lodge
            { x: 654, y: 418, dir: 0 }   // Overlooking the river from Heartwood Bridge
        ],
        thoughts: [
            "Nothing moves under the canopy without the wardens hearing it.",
            "Been working on my draw at the archery glade. Steady breath, clean release.",
            "Taurielis and I walked the north path at dawn. Quiet all the way to Widgetwick.",
            "A good ranger leaves little more trace than a fallen leaf."
        ]
    },
    {
        id: "orophin",
        name: "Orophin",
        role: "Master Astromancer",
        gender: "male",
        worksLate: true,
        sleepStartHour: 3,
        sleepEndHour: 9,
        sprite: Config.assetUrl("elven_orophin.png"),
        home: { x: 1385, y: 374 },
        bed: { x: 1362, y: 360 },
        work: { x: 1396, y: 372 },
        hall: { x: 878, y: 344 },
        workSpots: [
            { x: 1396, y: 372, dir: 2 }, // Peering through the brass telescope in the Observatory
            { x: 1385, y: 382, dir: 0 }, // Plotting star-paths on the astrolabe mosaic
            { x: 1095, y: 214, dir: 3 }, // Reading starlight reflections in the Mirror Pool Grotto
            { x: 1252, y: 232, dir: 3 }  // Comparing star-charts in the Hall of Lore
        ],
        thoughts: [
            "The Sickle rises clear above the east ridge tonight.",
            "After midnight the Mirror Pool goes flat as glass.",
            "Polished the telescope lenses with quartz dust this morning.",
            "I track the weeks by the sky more than the calendar."
        ]
    },
    {
        id: "lindirion",
        name: "Lindirion",
        role: "Master Harpist",
        gender: "male",
        sprite: Config.assetUrl("elven_lindirion.png"),
        actionSprite: Config.assetUrl("elven_lindirion_harp.png"),
        home: { x: 1320, y: 574 },
        bed: { x: 1290, y: 560 },
        work: { x: 1066, y: 514 },
        hall: { x: 942, y: 344 },
        workSpots: [
            { x: 1066, y: 514, dir: 0 }, // Performing golden harp ballads in the Song-Shell Arbor!
            { x: 1324, y: 574, dir: 3 }, // Tuning swan-neck harps inside the House of Song
            { x: 938, y: 348, dir: 1 },  // Playing evening melodies in the Grand Hall
            { x: 845, y: 528, dir: 3 }   // Strumming beneath the golden beeches at Council Ring
        ],
        thoughts: [
            "The birch arbor carries a harp note clear across the creek.",
            "Working on a new autumn tune around the rhythm of the falls.",
            "Lirien has a sharp ear. She picked up the chorus in one afternoon.",
            "Half our oldest songs are really just ways to keep track of history."
        ]
    },
    {
        id: "fingolwen",
        name: "Fingolwen",
        role: "Keeper of the Lore",
        gender: "male",
        sprite: Config.assetUrl("elven_fingolwen.png"),
        home: { x: 845, y: 218 },
        bed: { x: 820, y: 204 },
        work: { x: 1212, y: 234 },
        hall: { x: 846, y: 344 },
        workSpots: [
            { x: 1212, y: 234, dir: 3 }, // Studying illuminated scrolls in the Hall of Lore
            { x: 1258, y: 234, dir: 3 }, // Indexing star-age manuscripts along timber shelves
            { x: 822, y: 502, dir: 2 },  // Sharing history at the Council Ring
            { x: 845, y: 218, dir: 3 }   // Reading at Autumn-Bough Villa
        ],
        thoughts: [
            "Nimloth's leaf borders make even the driest chronicle worth opening.",
            "Teaching the children old songs and star names keeps the hall lively.",
            "Tinnu asked how deep the cliff plunge pool runs. Always full of questions.",
            "The whole Hall of Lore smells like cedar and old ink."
        ]
    },
    {
        id: "belegorn",
        name: "Belegorn",
        role: "Steed-Master",
        gender: "male",
        sprite: Config.assetUrl("elven_belegorn.png"),
        home: { x: 185, y: 384 },
        bed: { x: 162, y: 374 },
        work: { x: 330, y: 396 },
        hall: { x: 912, y: 368 },
        workSpots: [
            { x: 330, y: 396, dir: 3 },  // Grooming Asfaloth & Rochallor in the sunlit paddock
            { x: 292, y: 382, dir: 3 },  // Checking the timber watering trough
            { x: 196, y: 384, dir: 2 },  // Oiling silver-bridle tack inside Steed Shelter
            { x: 572, y: 224, dir: 2 }   // Checking the North Mossy Arch Bridge
        ],
        thoughts: [
            "Asfaloth could outrun the wind, yet he comes right over for a sliced apple.",
            "Brushing the horses under the trees is the easiest work in the valley.",
            "No iron shoes on these steeds. The mossy paths keep their hooves in good shape.",
            "Tinnu and Faelar keep sneaking clover to Rochallor at the gate."
        ]
    },
    {
        id: "calenon",
        name: "Calenon",
        role: "Master Botanist",
        gender: "male",
        sprite: Config.assetUrl("elven_calenon.png"),
        actionSprite: Config.assetUrl("elven_calenon_water.png"),
        home: { x: 1325, y: 728 },
        bed: { x: 1300, y: 716 },
        work: { x: 1126, y: 708 },
        hall: { x: 878, y: 368 },
        workSpots: [
            { x: 1126, y: 708, dir: 0 }, // Tending the Golden Orchard & Niphredil Glade
            { x: 1178, y: 726, dir: 1 }, // Watering golden-pear saplings
            { x: 975, y: 704, dir: 3 },  // Inspecting blooms inside the Botanical Conservatory
            { x: 1094, y: 692, dir: 2 }  // Harvesting elanor petals for sweet nectar
        ],
        thoughts: [
            "The niphredil opened early under the beeches this year.",
            "Aredhel and I grafted another pear sapling behind the glasshouse.",
            "Elowen insists on humming to every bed before dusk.",
            "Idril is waiting on orchard pears for tonight's table."
        ]
    },

    // ── 8 ELVEN WOMEN ────────────────────────────────────────────────────────
    {
        id: "silmariel",
        name: "Silmariel",
        role: "Lady of Starlight",
        gender: "female",
        sprite: Config.assetUrl("elven_silmariel.png"),
        home: { x: 816, y: 356 },
        bed: { x: 792, y: 326 },
        work: { x: 1095, y: 214 },
        hall: { x: 912, y: 344 },
        workSpots: [
            { x: 1095, y: 214, dir: 3 }, // Gazing into the Mirror Pool beneath the East Cliff Waterfall
            { x: 895, y: 354, dir: 0 },  // Hosting in the Grand Hall of Imladris
            { x: 866, y: 502, dir: 1 },  // Speaking softly at the Council Ring
            { x: 625, y: 582, dir: 0 },  // Watching white swans glide on Swan Lagoon
            { x: 626, y: 140, dir: 3 }   // Blessing the Northern Forest Archway
        ],
        thoughts: [
            "Sit by the falls for a bit. Even a loud mind quiets down near moving water.",
            "The beech canopy keeps the breeze mild on this side of the river.",
            "The swans are back under the willows again.",
            "I like the evenings here best, once the lanterns are lit."
        ]
    },
    {
        id: "elanor",
        name: "Elanor",
        role: "Chief Healer",
        gender: "female",
        sprite: Config.assetUrl("elven_elanor.png"),
        actionSprite: Config.assetUrl("elven_elanor_herbs.png"),
        home: { x: 290, y: 228 },
        bed: { x: 262, y: 214 },
        work: { x: 186, y: 228 },
        hall: { x: 862, y: 344 },
        workSpots: [
            { x: 186, y: 228, dir: 1 },  // Harvesting fragrant athelas & moonflowers in woodland herb beds
            { x: 174, y: 206, dir: 2 },  // Tending north moonflower herb rows
            { x: 306, y: 226, dir: 3 },  // Distilling clear healing drafts inside House of Healing
            { x: 280, y: 234, dir: 0 }   // Preparing silver-leaf poultices
        ],
        thoughts: [
            "Athelas steeped in spring water takes the edge off a long day.",
            "The moonflowers hold up best right after morning dew.",
            "Cedar air and a quiet room do half the work for me.",
            "I keep fresh salves ready for when the rangers come back from patrol."
        ]
    },
    {
        id: "miriel",
        name: "Miriel",
        role: "Silvan Weaver",
        gender: "female",
        sprite: Config.assetUrl("elven_miriel.png"),
        actionSprite: Config.assetUrl("elven_miriel_loom.png"),
        home: { x: 472, y: 208 },
        bed: { x: 446, y: 196 },
        work: { x: 1132, y: 392 },
        hall: { x: 928, y: 344 },
        workSpots: [
            { x: 1132, y: 392, dir: 3 }, // Weaving leaf-cloaks on the west timber loom
            { x: 1178, y: 392, dir: 3 }, // Spinning starlight thread on the east tapestry loom
            { x: 1068, y: 416, dir: 3 }, // Dipping silk into wooden botanical dye kettles
            { x: 1054, y: 394, dir: 3 }  // Hanging freshly dyed cloaks on the woodland trellis
        ],
        thoughts: [
            "Working up leaf-green cloaks that fade right into the beech woods.",
            "Thalorien finished the clasps for the new mantle batch.",
            "Saffron, elderberry, and mint give our cloth its best colors.",
            "Faelar wound a few spools of thread for me before running off to the ring."
        ]
    },
    {
        id: "idril",
        name: "Idril",
        role: "Lembas Baker",
        gender: "female",
        sprite: Config.assetUrl("elven_idril.png"),
        actionSprite: Config.assetUrl("elven_idril_bake.png"),
        home: { x: 440, y: 716 },
        bed: { x: 468, y: 698 },
        work: { x: 422, y: 718 },
        hall: { x: 846, y: 368 },
        workSpots: [
            { x: 422, y: 718, dir: 3 },  // Sliding crisp golden lembas wafers from the stone hearth
            { x: 442, y: 712, dir: 3 },  // Wrapping warm waybread in fresh mallorn leaves
            { x: 496, y: 742, dir: 0 },  // Cooling honey-cakes by the riverside forest trail
            { x: 874, y: 356, dir: 2 }   // Delivering fresh lembas trays to the Grand Hall
        ],
        thoughts: [
            "One thin wafer of lembas keeps a traveler going all day.",
            "The mallorn leaf keeps the crust from going stale on the road.",
            "Every time the oven opens, the children turn up within a minute.",
            "Calenon brought fresh pears. Going to bake tarts for tonight."
        ]
    },
    {
        id: "taurielis",
        name: "Taurielis",
        role: "Border Warden",
        gender: "female",
        sprite: Config.assetUrl("elven_taurielis.png"),
        actionSprite: Config.assetUrl("elven_taurielis_bow.png"),
        home: { x: 248, y: 574 },
        bed: { x: 268, y: 560 },
        work: { x: 332, y: 586 },
        hall: { x: 942, y: 368 },
        workSpots: [
            { x: 332, y: 586, dir: 2 },  // Practicing swift archery shots in the Forest Archery Glade
            { x: 236, y: 568, dir: 3 },  // Fletching swan-feather arrows inside Ranger Lodge
            { x: 626, y: 120, dir: 3 },  // Scouting the Northern Forest Archway
            { x: 654, y: 418, dir: 0 }   // Overlooking the river from Heartwood Bridge
        ],
        thoughts: [
            "Split the willow-leaf mark twice in a row. Caelumir owes me cider.",
            "Shed swan feathers from the lagoon make the straightest fletching.",
            "The trails are quiet this week.",
            "Tinnu already has a sharp eye. He'll make a fine scout."
        ]
    },
    {
        id: "nimloth",
        name: "Nimloth",
        role: "Starlight Scribe",
        gender: "female",
        sprite: Config.assetUrl("elven_nimloth.png"),
        home: { x: 858, y: 218 },
        bed: { x: 832, y: 204 },
        work: { x: 1258, y: 234 },
        hall: { x: 895, y: 368 },
        workSpots: [
            { x: 1258, y: 234, dir: 3 }, // Illuminating manuscripts in gold-leaf at Hall of Lore
            { x: 1216, y: 234, dir: 3 }, // Copying star-poems beside Fingolwen
            { x: 1095, y: 214, dir: 3 }, // Gathering inspiration at the Mirror Pool Grotto
            { x: 845, y: 220, dir: 0 }   // Resting at Autumn-Bough Villa
        ],
        thoughts: [
            "Grinding lapis and gold leaf for the margins of our new chronicle.",
            "Fingolwen writes the histories. I just paint the borders around them.",
            "The hall stays quiet as snow when the sun drops behind the ridge.",
            "We logged the opening of the north trail to Widgetwick in the latest volume."
        ]
    },
    {
        id: "aredhel",
        name: "Aredhel",
        role: "Glasshouse Florist",
        gender: "female",
        sprite: Config.assetUrl("elven_aredhel.png"),
        actionSprite: Config.assetUrl("elven_aredhel_water.png"),
        home: { x: 1338, y: 728 },
        bed: { x: 1312, y: 716 },
        work: { x: 975, y: 696 },
        hall: { x: 862, y: 368 },
        workSpots: [
            { x: 975, y: 696, dir: 3 },  // Watering luminous niphredil planters inside the Conservatory
            { x: 944, y: 706, dir: 3 },  // Pruning silver-fern beds in west glasshouse bay
            { x: 1006, y: 706, dir: 3 }, // Tending rare dew-orchids in east glasshouse bay
            { x: 1096, y: 712, dir: 2 }  // Weaving blossom garlands in the Golden Orchard
        ],
        thoughts: [
            "The glasshouse keeps the late blooms going all year.",
            "Calenon's orchard and my beds do well side by side.",
            "Elowen braided a flower crown for Lirien first thing this morning.",
            "Even in January the conservatory smells like spring."
        ]
    },
    {
        id: "vanya",
        name: "Vanya",
        role: "Star-Lantern Keeper",
        gender: "female",
        isLanternKeeper: true,
        sprite: Config.assetUrl("elven_vanya.png"),
        actionSprite: Config.assetUrl("elven_vanya_lamp.png"),
        home: { x: 205, y: 728 },
        bed: { x: 182, y: 716 },
        work: { x: 222, y: 722 },
        hall: { x: 928, y: 368 },
        workSpots: [
            { x: 222, y: 722, dir: 3 },  // Trimming crystal star-wicks in Fern Hollow
            { x: 572, y: 224, dir: 0 },  // Checking North Mossy Arch Bridge lanterns
            { x: 654, y: 418, dir: 0 },  // Polishing Heartwood Bridge star-globes
            { x: 625, y: 582, dir: 0 },  // Tending South Willow Bridge lanterns
            { x: 845, y: 528, dir: 3 }   // Checking Council Ring lanterns at dusk
        ],
        thoughts: [
            "I trim every lantern wick along the three bridges before sundown.",
            "Once dusk settles by the falls, I make the rounds with my staff.",
            "The fireflies usually follow me over South Willow Bridge.",
            "Good light on the stones keeps travelers out of the creek."
        ]
    },

    // ── 4 ELVEN CHILDREN (2 Boys, 2 Girls) ───────────────────────────────────
    {
        id: "faelar",
        name: "Faelar",
        role: "Young Apprentice",
        gender: "child_boy",
        isChild: true,
        sprite: Config.assetUrl("elven_faelar.png"),
        home: { x: 484, y: 206 },
        bed: { x: 486, y: 194 },
        work: { x: 754, y: 496 },
        hall: { x: 870, y: 360 },
        workSpots: [
            { x: 754, y: 496, dir: 0 },  // Swinging on the silver-birch swing near Council Ring!
            { x: 422, y: 462, dir: 3 },  // Watching dad Thalorien forge blue starfire sparks!
            { x: 1235, y: 252, dir: 3 }, // Morning lore lessons with Fingolwen in Hall of Lore
            { x: 625, y: 582, dir: 0 },  // Dropping folded leaf-boats off South Willow Bridge
            { x: 330, y: 424, dir: 3 }   // Visiting the white steeds at the paddock gate
        ],
        thoughts: [
            "Dad let me quench a leaf-brooch in the spring today.",
            "Bet my folded leaf-boat beats Tinnu's to the lagoon.",
            "Fingolwen taught us seven star names this morning.",
            "Tag. Catch me around the Council Ring."
        ]
    },
    {
        id: "lirien",
        name: "Lirien",
        role: "Starlight Songbird",
        gender: "child_girl",
        isChild: true,
        sprite: Config.assetUrl("elven_lirien.png"),
        home: { x: 966, y: 354 },
        bed: { x: 980, y: 326 },
        work: { x: 845, y: 520 },
        hall: { x: 912, y: 360 },
        workSpots: [
            { x: 845, y: 520, dir: 0 },  // Singing & weaving flower crowns at the Council Ring
            { x: 1066, y: 546, dir: 3 }, // Listening to Master Lindirion play harp at Song-Shell Arbor
            { x: 754, y: 496, dir: 2 },  // Playing on the silver-birch swing
            { x: 625, y: 582, dir: 0 },  // Counting white swans from South Willow Bridge
            { x: 1222, y: 252, dir: 3 }  // Lore lessons in the Hall of Lore
        ],
        thoughts: [
            "Lindirion let me pluck the high strings on his harp today.",
            "The swans swim closer when Elowen and I sing by the bank.",
            "I made a daisy crown for Mama Silmariel.",
            "Come play tag along the trails. You won't catch me."
        ]
    },
    {
        id: "tinnu",
        name: "Tinnu",
        role: "Woodland Explorer",
        gender: "child_boy",
        isChild: true,
        sprite: Config.assetUrl("elven_tinnu.png"),
        home: { x: 874, y: 218 },
        bed: { x: 870, y: 204 },
        work: { x: 330, y: 436 },
        hall: { x: 886, y: 360 },
        workSpots: [
            { x: 330, y: 436, dir: 3 },  // Feeding clover to Asfaloth & Rochallor at paddock gate
            { x: 330, y: 616, dir: 3 },  // Watching Caelumir & Taurielis shoot arrows in Archery Glade
            { x: 754, y: 496, dir: 0 },  // Playing on the silver-birch swing
            { x: 1248, y: 252, dir: 3 }, // Learning star-maps with dad Fingolwen
            { x: 440, y: 754, dir: 3 }   // Hoping for warm lembas crumbs at Idril's Bakery!
        ],
        thoughts: [
            "Asfaloth nudged my hand for an apple. Fastest horse in the woods.",
            "When I'm older I want to be a border warden like Caelumir.",
            "Idril gave us warm lembas crusts straight from the oven.",
            "I saw a white hart under the beeches earlier."
        ]
    },
    {
        id: "elowen",
        name: "Elowen",
        role: "Blossom Keeper",
        gender: "child_girl",
        isChild: true,
        sprite: Config.assetUrl("elven_elowen.png"),
        home: { x: 1350, y: 726 },
        bed: { x: 1352, y: 714 },
        work: { x: 1094, y: 718 },
        hall: { x: 928, y: 360 },
        workSpots: [
            { x: 1094, y: 718, dir: 2 }, // Gathering white niphredil petals in Golden Orchard Glade
            { x: 975, y: 716, dir: 3 },  // Helping Mama Aredhel water flowers in the Conservatory
            { x: 754, y: 496, dir: 2 },  // Swinging with Lirien & Faelar
            { x: 1095, y: 214, dir: 3 }, // Watching sparkles dance on the Mirror Pool waterfall
            { x: 1066, y: 546, dir: 3 }  // Clapping along to Lindirion's melodies at Song-Shell Arbor
        ],
        thoughts: [
            "I found an elanor flower shaped like a little star.",
            "The fireflies come out over the pool right before bedtime.",
            "Lirien and I are building a moss garden by the bridge.",
            "Mama says the glasshouse flowers grow better when we hum to them."
        ]
    },
    // ── 3 Resident Mycelin Assistants (Small Mossy-Stump Cottages in Imladris Glade) ──
    {
        id: "mycelin_dewdrop",
        name: "Dewdrop",
        role: "Mycelin Herb Assistant",
        gender: "mycelin",
        sprite: Config.assetUrl("mycelin_dewdrop.png"),
        home: { x: 976, y: 216 },
        bed:  { x: 964, y: 204 },
        work: { x: 290, y: 228 },
        hall: { x: 874, y: 360 },
        workSpots: [
            { x: 290, y: 228, dir: 3 },  // Sorting glowing dew-herbs with Elanor in House of Healing
            { x: 186, y: 228, dir: 3 },  // Gathering morning-dew athelas in the West Herb Garden
            { x: 1095, y: 214, dir: 3 }, // Collecting pure spring water by the Mirror Pool
            { x: 976, y: 216, dir: 0 }   // Bottling cool mint-spore tonics at home
        ],
        thoughts: [
            "My mint cap does well in the mist off the Mirror Pool.",
            "Elanor showed me how to blend athelas with spring dew.",
            "The open stone halls here feel airy compared to our cozy timber roofs back home.",
            "When Glimmer visits from the south road, we trade spore vials."
        ]
    },
    {
        id: "mycelin_biscuit",
        name: "Biscuit",
        role: "Bakery Assistant",
        gender: "mycelin",
        sprite: Config.assetUrl("mycelin_biscuit.png"),
        home: { x: 320, y: 728 },
        bed:  { x: 308, y: 716 },
        work: { x: 440, y: 710 },
        hall: { x: 912, y: 360 },
        workSpots: [
            { x: 440, y: 710, dir: 3 },  // Helping Idril wrap warm honey-lembas in the Bakery!
            { x: 440, y: 754, dir: 0 },  // Cooling golden mushroom-nut tarts by the bakery porch
            { x: 895, y: 356, dir: 3 },  // Delivering warm pastry baskets to the Grand Hall
            { x: 845, y: 528, dir: 3 }   // Sharing sweet crumbs near the Council Ring
        ],
        thoughts: [
            "Helping Idril wrap warm lembas wafers is my favorite shift.",
            "My cap smells faintly of toasted hazelnuts after a morning by the oven.",
            "I leave an extra plate of acorn-biscuits out for the kids every afternoon.",
            "My stump cottage stays warm all winter with the bakery next door."
        ]
    },
    {
        id: "mycelin_clover",
        name: "Clover",
        role: "Weaver Assistant",
        gender: "mycelin",
        sprite: Config.assetUrl("mycelin_clover.png"),
        home: { x: 1272, y: 400 },
        bed:  { x: 1260, y: 388 },
        work: { x: 1155, y: 396 },
        hall: { x: 895, y: 364 },
        workSpots: [
            { x: 1155, y: 396, dir: 3 }, // Winding silver-thread bobbins for Miriel at Weaver's Atelier
            { x: 1068, y: 422, dir: 3 }, // Checking dyed star-silk banners on the Silk Trellis
            { x: 975,  y: 704, dir: 3 }, // Gathering soft moss-dyes in the Glass Conservatory
            { x: 1066, y: 546, dir: 3 }  // Listening to Master Lindirion's harp by Song-Shell Arbor
        ],
        thoughts: [
            "Mycelin silk mixed with elven thread makes the softest cloaks around.",
            "My cap puffs a bit of lavender dust whenever a cloak comes off the loom.",
            "Good view of the night sky from this side of the clearing.",
            "When traders come up from The Under-Canopy, I send dye-spores back home."
        ]
    },
    {
        id: "vagrant",
        name: "Vagrant",
        role: "Wandering Traveler",
        neverSleeps: true,
        gender: "male",
        sprite: Config.assetUrl("villager_vagrant.png"),
        home: { x: 760, y: 492 },
        bed:  { x: 760, y: 492 },
        work: { x: 760, y: 492 },
        hall: { x: 895, y: 364 },
        shelter: { x: 1235, y: 234, dir: 0 }, // Hall of Lore interior (no one sleeps here)
        workSpots: [
            { x: 760, y: 492, dir: 0 }, // Star-Pond Central Island
            { x: 895, y: 364, dir: 0 }, // Council Ring & Grand Hall
            { x: 1066, y: 546, dir: 3 }, // Song-Shell Arbor
            { x: 520, y: 520, dir: 0 }  // West Glade Footpath
        ],
        thoughts: [
            "Walking the starlit paths of Imladris Glade.",
            "The autumn canopy glows softly above the waterfalls.",
            "Always glad to wander between the villages and greet old friends.",
            "Quiet peace across the elven bridges."
        ]
    }
];

// ── 15 Woodland Elven Pavilions (Exact Alignment with Redesigned build_elven_world.py) ──
var BUILDINGS = [
    { id: "grand_hall",     bounds: { x1: 768, y1: 286, x2: 1004, y2: 402 }, door: { x: 886, y: 400 }, doorstep: { x: 886, y: 414 }, node: "hall_door",     aisle: { x: 886, y: 356 } },
    { id: "healing",        bounds: { x1: 239, y1: 180, x2: 341, y2: 256 }, door: { x: 290, y: 254 }, doorstep: { x: 290, y: 274 }, node: "healing_door",  aisle: { x: 290, y: 228 } },
    { id: "nw_villa",       bounds: { x1: 415, y1: 163, x2: 505, y2: 233 }, door: { x: 460, y: 231 }, doorstep: { x: 460, y: 250 }, node: "nw_villa_door", aisle: { x: 460, y: 208 } },
    { id: "ne_villa",       bounds: { x1: 800, y1: 173, x2: 890, y2: 243 }, door: { x: 845, y: 241 }, doorstep: { x: 845, y: 260 }, node: "ne_villa_door", aisle: { x: 845, y: 218 } },
    { id: "hall_of_lore",   bounds: { x1: 1168, y1: 183, x2: 1302, y2: 265 }, door: { x: 1235, y: 263 }, doorstep: { x: 1235, y: 282 }, node: "lore_door",   aisle: { x: 1235, y: 234 } },
    { id: "observatory",    bounds: { x1: 1341, y1: 324, x2: 1429, y2: 406 }, door: { x: 1385, y: 404 }, doorstep: { x: 1385, y: 422 }, node: "obs_door",    aisle: { x: 1385, y: 374 } },
    { id: "steed_pavilion", bounds: { x1: 142, y1: 342, x2: 228, y2: 408 }, door: { x: 185, y: 406 }, doorstep: { x: 185, y: 424 }, node: "steed_door",    aisle: { x: 185, y: 384 } },
    { id: "silver_forge",   bounds: { x1: 433, y1: 377, x2: 537, y2: 453 }, door: { x: 485, y: 451 }, doorstep: { x: 485, y: 470 }, node: "forge_door",    aisle: { x: 485, y: 422 } },
    { id: "ranger_lodge",   bounds: { x1: 182, y1: 527, x2: 288, y2: 603 }, door: { x: 235, y: 601 }, doorstep: { x: 235, y: 618 }, node: "ranger_door",   aisle: { x: 235, y: 574 } },
    { id: "fern_cottage",   bounds: { x1: 161, y1: 684, x2: 249, y2: 752 }, door: { x: 205, y: 750 }, doorstep: { x: 205, y: 770 }, node: "fern_door",     aisle: { x: 205, y: 728 } },
    { id: "lembas_bakery",  bounds: { x1: 391, y1: 663, x2: 489, y2: 737 }, door: { x: 440, y: 735 }, doorstep: { x: 440, y: 754 }, node: "bakery_door",   aisle: { x: 440, y: 710 } },
    { id: "weaver_atelier", bounds: { x1: 1103, y1: 352, x2: 1207, y2: 428 }, door: { x: 1155, y: 426 }, doorstep: { x: 1155, y: 444 }, node: "weaver_door", aisle: { x: 1155, y: 396 } },
    { id: "house_of_song",  bounds: { x1: 1269, y1: 527, x2: 1371, y2: 603 }, door: { x: 1320, y: 601 }, doorstep: { x: 1320, y: 620 }, node: "song_door",   aisle: { x: 1320, y: 574 } },
    { id: "conservatory",   bounds: { x1: 918, y1: 657, x2: 1032, y2: 733 }, door: { x: 975, y: 731 }, doorstep: { x: 975, y: 750 }, node: "cons_door",     aisle: { x: 975, y: 704 } },
    { id: "willow_villa",   bounds: { x1: 1280, y1: 683, x2: 1370, y2: 753 }, door: { x: 1325, y: 751 }, doorstep: { x: 1325, y: 770 }, node: "willow_door", aisle: { x: 1325, y: 728 } },
    // 3 Resident Mycelin Mini-Cottages
    { id: "mycelin_dewdrop_home", bounds: { x1: 947, y1: 181, x2: 1005, y2: 235 }, door: { x: 976, y: 234 }, doorstep: { x: 976, y: 258 }, node: "dewdrop_door", aisle: { x: 976, y: 216 } },
    { id: "mycelin_biscuit_home", bounds: { x1: 291, y1: 693, x2: 349, y2: 747 }, door: { x: 320, y: 746 }, doorstep: { x: 320, y: 768 }, node: "biscuit_door", aisle: { x: 320, y: 728 } },
    { id: "mycelin_clover_home",  bounds: { x1: 1243, y1: 365, x2: 1301, y2: 419 }, door: { x: 1272, y: 418 }, doorstep: { x: 1272, y: 438 }, node: "clover_door", aisle: { x: 1272, y: 400 } }
];

// ── Organic Mossy Woodland Trail & 3-Bridge Waypoint Graph ───────────────────
var NODES = {
    // North Arrival & Bridge 1 (North Mossy Arch Bridge at y=224)
    "north_gate":      { x: 626, y: 108 },
    "north_junc":      { x: 626, y: 224 },
    "bridge1_w":       { x: 540, y: 224 },
    "nw_villa_door":   { x: 460, y: 250 },
    "healing_door":    { x: 290, y: 274 },
    "herb_garden":     { x: 186, y: 228 },

    // West Forest Glades & Bridge 2 (Heartwood Sanctuary Bridge at y=418)
    "west_mid_junc":   { x: 235, y: 424 },
    "steed_door":      { x: 185, y: 424 },
    "paddock_gate":    { x: 330, y: 424 },
    "paddock_in":      { x: 330, y: 396 },
    "healing_sw_bend": { x: 222, y: 274 },
    "forge_spring_s":  { x: 374, y: 468 },
    "forge_spring":    { x: 416, y: 462 },
    "forge_door":      { x: 485, y: 470 },
    "bridge2_w":       { x: 622, y: 418 },
    "bridge2_e":       { x: 684, y: 418 },

    // South-West Woods & Bridge 3 (South Willow Arch Bridge at y=582)
    "sw_clearing":     { x: 455, y: 616 },
    "archery_line":    { x: 332, y: 580 },
    "archery_s":       { x: 332, y: 620 },
    "ranger_door":     { x: 235, y: 618 },
    "fern_nw_bend":    { x: 132, y: 668 },
    "fern_corner":     { x: 132, y: 768 },
    "fern_door":       { x: 205, y: 770 },
    "bakery_door":     { x: 440, y: 754 },
    "bakery_se_bend":  { x: 522, y: 742 },
    "sw_river_bend":   { x: 545, y: 618 },
    "bridge3_w":       { x: 594, y: 582 },
    "bridge3_e":       { x: 656, y: 582 },

    // Central Sanctuary Glade (Grand Hall, Council Ring & Birch Swing)
    "hall_door":       { x: 895, y: 412 },
    "birch_swing":     { x: 754, y: 496 },
    "council_n":       { x: 845, y: 480 },
    "council_w":       { x: 818, y: 505 },
    "council_e":       { x: 872, y: 505 },
    "council_s":       { x: 845, y: 530 },

    // North-East & East Forest Terraces
    "ne_villa_door":   { x: 845, y: 260 },
    "mirror_overlook": { x: 1095, y: 242 },
    "mirror_pool":     { x: 1095, y: 214 },
    "lore_door":       { x: 1235, y: 282 },
    "east_loop_bend":  { x: 1324, y: 344 },
    "east_loop_mid":   { x: 1308, y: 434 },
    "latrine":         { x: 1426, y: 524 },
    "obs_door":        { x: 1385, y: 422 },
    "silk_trellis":    { x: 1068, y: 422 },
    "weaver_door":     { x: 1155, y: 444 },
    "east_crossroad":  { x: 1160, y: 582 },
    "song_trail_junc": { x: 1066, y: 568 },
    "song_shell":      { x: 1066, y: 546 },
    "song_door":       { x: 1320, y: 620 },
    "se_lagoon_shore": { x: 868, y: 666 },
    "cons_sw_bend":    { x: 882, y: 746 },
    "cons_door":       { x: 975, y: 750 },
    "golden_orchard":  { x: 1126, y: 726 },
    "willow_door":     { x: 1325, y: 770 },
    "willow_east_bend": { x: 1396, y: 702 },
    "se_corner":       { x: 1380, y: 772 },
    "dewdrop_door":    { x: 976,  y: 258 },
    "biscuit_door":    { x: 320,  y: 768 },
    "clover_door":     { x: 1272, y: 438 },
    "canopy_gate":     { x: 1142, y: 822 }
};

var EDGES = [
    // North Arrival & Bridge 1
    ["north_gate", "north_junc"],
    ["north_junc", "bridge1_w"],
    ["bridge1_w", "nw_villa_door"],
    ["nw_villa_door", "healing_door"],
    ["healing_door", "healing_sw_bend"],
    ["healing_sw_bend", "herb_garden"],
    // West Bank & Bridge 2
    ["healing_door", "west_mid_junc"],
    ["steed_door", "west_mid_junc"],
    ["west_mid_junc", "paddock_gate"],
    ["paddock_gate", "paddock_in"],
    ["paddock_gate", "forge_spring_s"],
    ["forge_spring_s", "forge_spring"],
    ["forge_spring", "forge_door"],
    ["forge_door", "bridge2_w"],
    ["bridge2_w", "bridge2_e"],
    // South-West Woods & Bridge 3
    ["forge_door", "sw_clearing"],
    ["sw_clearing", "archery_line"],
    ["archery_line", "archery_s"],
    ["archery_s", "ranger_door"],
    ["sw_clearing", "ranger_door"],
    ["ranger_door", "fern_nw_bend"],
    ["fern_nw_bend", "fern_corner"],
    ["fern_corner", "fern_door"],
    ["fern_door", "bakery_door"],
    ["bakery_door", "bakery_se_bend"],
    ["bakery_se_bend", "sw_river_bend"],
    ["sw_clearing", "sw_river_bend"],
    ["sw_river_bend", "bridge3_w"],
    ["bridge3_w", "bridge3_e"],
    // Central Sanctuary Glade
    ["bridge2_e", "hall_door"],
    ["bridge2_e", "birch_swing"],
    ["birch_swing", "council_w"],
    ["hall_door", "council_n"],
    ["council_n", "council_w"],
    ["council_n", "council_e"],
    ["council_w", "council_s"],
    ["council_e", "council_s"],
    ["council_s", "bridge3_e"],
    // North-East & East Forest Glades
    ["north_junc", "ne_villa_door"],
    ["ne_villa_door", "mirror_overlook"],
    ["mirror_overlook", "mirror_pool"],
    ["mirror_overlook", "lore_door"],
    ["lore_door", "east_loop_bend"],
    ["east_loop_bend", "east_loop_mid"],
    ["east_loop_mid", "obs_door"],
    ["east_loop_mid", "latrine"],
    ["east_loop_mid", "weaver_door"],
    ["hall_door", "silk_trellis"],
    ["silk_trellis", "weaver_door"],
    ["weaver_door", "east_crossroad"],
    ["council_e", "song_trail_junc"],
    ["song_trail_junc", "east_crossroad"],
    ["song_trail_junc", "song_shell"],
    ["east_crossroad", "song_door"],
    ["song_door", "willow_east_bend"],
    ["willow_east_bend", "se_corner"],
    ["se_corner", "willow_door"],
    // South-East Lagoon Shore & Conservatory
    ["bridge3_e", "se_lagoon_shore"],
    ["se_lagoon_shore", "cons_sw_bend"],
    ["cons_sw_bend", "cons_door"],
    ["cons_door", "golden_orchard"],
    ["golden_orchard", "willow_door"],
    ["cons_door", "willow_door"],
    ["ne_villa_door", "dewdrop_door"],
    ["dewdrop_door", "mirror_overlook"],
    ["fern_door", "biscuit_door"],
    ["biscuit_door", "bakery_door"],
    ["weaver_door", "clover_door"],
    ["clover_door", "east_loop_mid"],
    ["golden_orchard", "canopy_gate"],
    ["cons_door", "canopy_gate"]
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
    { x1: 836, y1: 497, x2: 854, y2: 513 }, // Council Ring central pedestal
    { x1: 1060, y1: 146, x2: 1130, y2: 202 }, // Mirror Pool Grotto water
    { x1: 378, y1: 428, x2: 412, y2: 456 },  // Silver-Forge quenching spring
    { x1: 1034, y1: 480, x2: 1098, y2: 506 }  // Song-Shell Arbor timber back arch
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

function isWalkableManual(x, y) {
    if (x < 24 || x > 1512 || y < 24 || y > 844) return false;
    if (isInsideSolidProp(x, y)) return false;
    return true;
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

// ── Evening Gatherings & Lantern Patrol Routes ───────────────────────────────
var COUNCIL_SEATS = [
    { x: 822, y: 492, dir: 2 },
    { x: 845, y: 482, dir: 0 },
    { x: 868, y: 492, dir: 1 },
    { x: 872, y: 512, dir: 1 },
    { x: 845, y: 528, dir: 3 },
    { x: 818, y: 512, dir: 2 }
];

var SONG_BENCHES = [
    { x: 1044, y: 534, dir: 3 },
    { x: 1058, y: 540, dir: 3 },
    { x: 1074, y: 540, dir: 3 },
    { x: 1090, y: 534, dir: 3 }
];

var LORE_SEATS = [
    { x: 1204, y: 234, dir: 3 },
    { x: 1222, y: 234, dir: 3 },
    { x: 1252, y: 234, dir: 3 },
    { x: 1270, y: 234, dir: 3 }
];

var LANTERN_ROUTE = [
    { x: 572, y: 224, dir: 0 },  // Bridge 1 (North Mossy Arch)
    { x: 654, y: 418, dir: 0 },  // Bridge 2 (Heartwood Sanctuary)
    { x: 845, y: 528, dir: 3 },  // Council Ring Glade
    { x: 1095, y: 214, dir: 3 }, // Mirror Pool Grotto
    { x: 1066, y: 546, dir: 3 }, // Song-Shell Arbor
    { x: 625, y: 582, dir: 0 },  // Bridge 3 (South Willow Arch)
    { x: 440, y: 754, dir: 3 }   // Lembas Bakery Trail
];

var SILMARIEL_REFLECTIONS = [
    "Listen to the falls for a moment. Let hurried thoughts pass.",
    "Drop your shoulders and take one slow breath.",
    "No need to rush through every hour of the day.",
    "Rest your eyes on the far trees for a minute.",
    "Notice the steady pace of your breath.",
    "Take a quiet pause before starting the next task."
];

var COMMUNITY_SPOTS = [
    { x: 845, y: 528, dir: 3 },  // Council Ring Rim
    { x: 754, y: 496, dir: 0 },  // Birch Swing
    { x: 1095, y: 242, dir: 3 }, // Mirror Pool Overlook
    { x: 1066, y: 546, dir: 3 }, // Song-Shell Arbor
    { x: 440, y: 754, dir: 0 },  // Lembas Bakery Steps
    { x: 186, y: 228, dir: 2 }   // Herb Garden
];

var DELIVERY_ERRANDS = [
    { carrierId: "idril",           recipientId: "aelindor",  itemIcon: 1, lineCarrier: "Fresh warm lembas loaves wrapped for the Grand Hall." },
    { carrierId: "elanor",          recipientId: "caelumir",  itemIcon: 4, lineCarrier: "Athelas salve for the border patrol, Caelumir." },
    { carrierId: "thalorien",       recipientId: "belegorn",  itemIcon: 2, lineCarrier: "Forged new silver shoes for Asfaloth and Rochallor." },
    { carrierId: "miriel",          recipientId: "lindirion", itemIcon: 3, lineCarrier: "Teal star-silk ribbon for the harp frame tonight." },
    { carrierId: "mycelin_biscuit", recipientId: "faelar",    itemIcon: 1, lineCarrier: "Acorn-biscuits straight off Idril's cooling rack!" },
    { carrierId: "mycelin_dewdrop", recipientId: "elanor",    itemIcon: 4, lineCarrier: "Fresh moonmint sprigs from the glade bank." },
    { carrierId: "calenon",         recipientId: "idril",     itemIcon: 1, lineCarrier: "Ripe orchard pears for tomorrow's morning tarts." },
    { carrierId: "vanya",           recipientId: "orophin",   itemIcon: 2, lineCarrier: "Trimmed lantern oil for the observatory balcony." }
];

var MINDFULNESS_PROMPTS = [
    "Listen to the Bruinen falls for a moment. Let hurried thoughts drift past.",
    "Drop your shoulders and take one slow, silver-forest breath.",
    "No need to rush every hour — even the Ents take their time.",
    "Rest your eyes on the distant autumn canopy for twenty seconds.",
    "Pause for a warm cup of athelas tea or cool water.",
    "Notice the calm cadence of your breathing beside the Mirror Pool.",
    "Quiet craft and unhurried rest belong side by side.",
    "You are welcome to sit beneath the beeches and simply pause."
];

var GOSSIP_DIALOGUES = [
    { a: "orophin", b: "aelindor", line1: "Duskhollow's astronomers asked why we turn in before midnight.", line2: "Tell them the sun has its songs too, Orophin." },
    { a: "thalorien", b: "belegorn", line1: "Kragdûr's smiths sent a tiny sample of star-iron on the last caravan.", line2: "Ha — and asked for our orchard pear cider in return, no doubt." }
];

var PAIRED_DIALOGUES = [
    {
        a: "idril", b: "mycelin_biscuit", context: "any",
        line1: "Biscuit, those acorn-biscuits turned out golden today.",
        line2: "Only because you saved me the warm corner rack, Idril!"
    },
    {
        a: "elanor", b: "mycelin_dewdrop", context: "any",
        line1: "Your moonmint sprigs dried crisp and fragrant, Dewdrop.",
        line2: "Left an extra bundle by the kettle for evening tea, Elanor."
    },
    {
        a: "orophin", b: "aelindor", context: "any",
        line1: "Mirror Pool is clear enough to chart the winter star-crown tonight.",
        line2: "Wake me before the frost settles — I'd love a look, Orophin."
    },
    {
        a: "vanya", b: "lindirion", context: "any",
        line1: "Lit the Song-Shell lanterns early so your harp chords shimmer on the water.",
        line2: "You always stage the finest twilight, Vanya."
    },
    {
        a: "belegorn", b: "tinnu", context: "any",
        line1: "Brought an orchard pear if you want to help feed Asfaloth, Tinnu.",
        line2: "He always nudges my sleeve for the sweetest slice!"
    },
    {
        a: "mycelin_clover", b: "mycelin_dewdrop", context: "any",
        line1: "Miriel taught me to twist silver-thread without tangling my cap!",
        line2: "Show me later — I'll trade you fresh honey-dew for a scarf."
    },
    {
        a: "aelindor", b: "silmariel", context: "any",
        line1: "Leaves are dropping early around the Council Ring.",
        line2: "The falls sound louder for it, Aelindor. Quiet week overall."
    },
    {
        a: "thalorien", b: "miriel", context: "any",
        line1: "Finished the mallorn-leaf clasp for your newest cloak, Miriel.",
        line2: "Clean work, Thalorien. Faelar will be proud to wear it."
    },
    {
        a: "caelumir", b: "taurielis", context: "any",
        line1: "Walked the north trail past the archway. All quiet toward Widgetwick.",
        line2: "Good. Leaves time for twenty arrows before dusk."
    },
    {
        a: "fingolwen", b: "nimloth", context: "any",
        line1: "I still can't get over the border you painted on the new chronicle, Nimloth.",
        line2: "Only because your hand left me decent margins, Fingolwen."
    },
    {
        a: "calenon", b: "aredhel", context: "any",
        line1: "The pear boughs are heavy outside the glasshouse, Aredhel.",
        line2: "The niphredil are opening early too. Elowen noticed first."
    },
    {
        a: "lindirion", b: "lirien", context: "any",
        line1: "Ready to run through the Bruinen tune at the arbor, Lirien?",
        line2: "Yes, Lindirion. The swans usually swim over when we start."
    },
    {
        a: "faelar", b: "tinnu", context: "any",
        line1: "Race you from the birch swing to South Willow Bridge.",
        line2: "You're on. Loser asks Idril for extra crusts."
    },
    {
        a: "lirien", b: "elowen", context: "any",
        line1: "Look at this flower wreath. Let's float petals off Heartwood Bridge.",
        line2: "Yes. Then let's watch the fireflies by the pool."
    },
    {
        a: "idril", b: "elanor", context: "any",
        line1: "Fresh athelas tea and warm lembas for the House of Healing, Elanor.",
        line2: "Thank you, Idril. That will keep the morning patients warm."
    },
    {
        a: "orophin", b: "vanya", context: "any",
        line1: "Your bridge lanterns line up nicely with the constellations tonight, Vanya.",
        line2: "Thanks, Orophin. Trimmed every wick before dusk."
    },
    {
        a: "caelumir", b: "taurielis", context: "any",
        line1: "Fresh straw targets out at the glade. Three-arrow match?",
        line2: "Gladly, Caelumir. Winner hangs their arrows in the hall."
    },
    {
        a: "thalorien", b: "miriel", context: "any",
        line1: "Forged a set of leaf-clasps for your new dye batch, Miriel.",
        line2: "They'll sit well against the teal cloth, Thalorien. Thank you."
    },
    {
        a: "aelindor", b: "orophin", context: "any",
        line1: "Clear skies over Widgetwick and The Under-Canopy tonight?",
        line2: "Aye, Aelindor. Calm winds and open trails."
    },
    {
        a: "belegorn", b: "idril", context: "any",
        line1: "Asfaloth and Rochallor like the new hay shelter, Idril.",
        line2: "Good. I saved a few orchard pear slices for them."
    },
    {
        a: "mycelin_dewdrop", b: "mycelin_biscuit", context: "any",
        line1: "Biscuit, did you see the swan-skiff pass the lotuses today?",
        line2: "I did, Dewdrop. Almost dropped my herb basket watching the trout jump."
    },
    {
        a: "aelindor", b: "silmariel", context: "any",
        line1: "Good light through the beeches today, Silmariel.",
        line2: "And quiet company by the ring, Aelindor."
    },
    {
        a: "fingolwen", b: "nimloth", context: "any",
        line1: "Your borders on the Widgetwick chronicle turned out well, Nimloth.",
        line2: "With your lettering framing the pages, Fingolwen, it's our best volume yet."
    },
    {
        a: "calenon", b: "aredhel", context: "any",
        line1: "Left a basket of orchard pears on the glasshouse bench, Aredhel.",
        line2: "And I trimmed the niphredil by the sundial. Thank you, Calenon."
    },
    {
        a: "faelar", b: "tinnu", context: "any",
        line1: "Bet my folded leaf-boat beats yours down to Swan Lagoon.",
        line2: "You're on, Faelar. Loser feeds Asfaloth his evening apple."
    },
    {
        a: "lirien", b: "elowen", context: "any",
        line1: "Look at the crown I wove for Mama Silmariel.",
        line2: "It turned out nice, Lirien. Let's sing down by the lagoon."
    },
    {
        a: "lindirion", b: "silmariel", context: "any",
        line1: "Finished a new evening tune around the rhythm of the falls, Silmariel.",
        line2: "Play it at the arbor tonight, Lindirion."
    },
    {
        a: "miriel", b: "mycelin_clover", context: "any",
        line1: "Thanks for sorting the elderberry and saffron spools, Clover.",
        line2: "Happy to help, Miriel. The teal thread turned out really soft."
    }
];

var VILLAGER_TOPICS = {
    aelindor:        { craft: "Glade Stewardship", workplace: "the Council Ring & Grand Hall", workTopic: "guiding the valley and welcoming travelers", workDetail: "Walked the north trail and spoke with neighbors arriving from Widgetwick.", question: "How fares the valley today, Aelindor?" },
    thalorien:       { craft: "Jewelsmithing", workplace: "the Silver-Forge", workTopic: "forging clasps and moonstone brooches", workDetail: "Shaped a mallorn-leaf clasp on the anvil with a clean grain.", question: "What are you working on at the anvil today?" },
    caelumir:        { craft: "Sylvan Rangering", workplace: "the Forest Archery Glade", workTopic: "patrolling the trails and fletching bows", workDetail: "Checked the north archway at dawn and loosed a clean quiver of arrows.", question: "Are the trails calm along the north border?" },
    orophin:         { craft: "Astromancy & Stargazing", workplace: "the Starlight Observatory", workTopic: "charting constellations through the brass telescope", workDetail: "Polished the telescope lenses and tracked the Sickle above the east ridge.", question: "What do the stars show tonight?" },
    lindirion:       { craft: "Harp Music", workplace: "the Song-Shell Arbor", workTopic: "composing autumn lays and tuning harps", workDetail: "Strung fresh harp wires and ran through a tune built around the falls.", question: "What will you play at the arbor tonight?" },
    fingolwen:       { craft: "Lore & Chronicles", workplace: "the Hall of Lore", workTopic: "indexing scrolls and teaching the children", workDetail: "Copied down seven old star names for Faelar and Tinnu's morning lesson.", question: "What are you copying in the Hall of Lore?" },
    belegorn:        { craft: "Steed-Keeping", workplace: "the Paddock & Steed Shelter", workTopic: "grooming Asfaloth and Rochallor", workDetail: "Brushed the horses and oiled the leather bridles by the paddock gate.", question: "How are Asfaloth and Rochallor doing today?" },
    calenon:         { craft: "Orchard Botany", workplace: "the Golden Orchard Glade", workTopic: "tending orchard pears and grafts", workDetail: "Picked ripe pears and checked the new grafts beside the pond.", question: "How is the pear harvest looking?" },
    silmariel:       { craft: "Counsel", workplace: "the Mirror Pool & Grand Hall", workTopic: "tending the Mirror Pool and evening gatherings", workDetail: "Sat by the Mirror Pool under the falls for a quiet hour.", question: "Was the pool clear beneath the falls today?" },
    elanor:          { craft: "Woodland Healing", workplace: "the House of Healing", workTopic: "steeping athelas and making balms", workDetail: "Gathered fresh athelas from the west beds for evening tea.", question: "What remedies are steeping at the House of Healing?" },
    miriel:          { craft: "Silvan Weaving", workplace: "the Loom Pavilion & Dye Yard", workTopic: "weaving leaf-green cloaks and mixing dyes", workDetail: "Dipped mint and saffron silk bolts in the dye kettles.", question: "What new colors are coming off the loom?" },
    idril:           { craft: "Lembas Baking", workplace: "the Lembas Hearth Bakery", workTopic: "baking waybread wrapped in mallorn leaves", workDetail: "Pulled fresh lembas trays from the hearth. The kids caught the scent immediately.", question: "Warm lembas and pear tarts coming out of the oven?" },
    taurielis:       { craft: "Border Wardenship", workplace: "the Forest Archery Glade & Bridges", workTopic: "honing bowcraft and guarding the river bridges", workDetail: "Split the willow-leaf mark twice in a row. Caelumir still owes me cider.", question: "Keeping an eye on the river bridges today?" },
    nimloth:         { craft: "Gold-Leaf Illumination", workplace: "the Hall of Lore", workTopic: "illuminating chronicles in lapis and gold leaf", workDetail: "Painted mallorn-vine margins around our latest chronicle of Widgetwick.", question: "What pages are drying on your scribe desk?" },
    aredhel:         { craft: "Conservatory Floristry", workplace: "the Crystal Glasshouse", workTopic: "nurturing niphredil and dew-orchids", workDetail: "Watered the glasshouse planters. The ferns and orchids are doing well.", question: "How are the niphredil and orchids holding up?" },
    vanya:           { craft: "Lantern Keeping", workplace: "the three arched river bridges", workTopic: "trimming lanterns along the trails", workDetail: "Cleaned every lantern globe from North Mossy Bridge down to the Council Ring.", question: "All the bridge lanterns ready for dusk?" },
    faelar:          { craft: "Apprentice Exploration", workplace: "the Birch Swing & Silver-Forge", workTopic: "watching forge sparks and racing leaf-boats", workDetail: "Helped Dad quench a leaf-brooch and folded three leaf-boats.", question: "Up to anything interesting today, Faelar?" },
    lirien:          { craft: "Flower-Crown Singing", workplace: "the Council Ring & Swan Lagoon", workTopic: "weaving daisy crowns and singing to the swans", workDetail: "Sang by Swan Lagoon and Alqualondë swam right up to the jetty.", question: "Learning any new harp songs from Lindirion, Lirien?" },
    tinnu:           { craft: "Woodland Scouting", workplace: "the Steed Paddock & Archery Glade", workTopic: "feeding clover to the steeds and tracking deer", workDetail: "Spotted a white hart under the beeches and fed Asfaloth an apple.", question: "Spot any deer along the trails today, Tinnu?" },
    elowen:          { craft: "Blossom Gathering", workplace: "the Golden Orchard & Conservatory", workTopic: "gathering elanor petals and helping Mama Aredhel", workDetail: "Found an elanor flower shaped like a star and built a small moss garden.", question: "Find any fresh blossoms in the orchard today, Elowen?" },
    mycelin_dewdrop: { craft: "Herbal Assistantship", workplace: "the House of Healing", workTopic: "sorting moonflower petals and dew-vials for Elanor", workDetail: "Sorted every herb jar by color and had a cup of clover tea.", question: "Helping Elanor sort herbs at the House of Healing?" },
    mycelin_biscuit: { craft: "Bakery Assistantship", workplace: "Idril's Lembas Bakery", workTopic: "wrapping warm lembas in mallorn leaves", workDetail: "Folded twenty mallorn-leaf packets and sampled one small honey-tart crust.", question: "Keeping Idril's oven busy today, Biscuit?" },
    mycelin_clover:  { craft: "Weaving Assistantship", workplace: "Miriel's Loom Pavilion", workTopic: "winding silk spools", workDetail: "Wound six spools of thread without a single tangle.", question: "Winding silk spools for Miriel's looms today?" }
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
        var quiet = _pick([
            [ "Quiet breeze off the falls today, " + nmB + ".", "It really is, " + nmA + ". Hard to rush when the canopy glows like this." ],
            [ "Good to see you out on the bridges, " + nmB + ".", "Same to you, " + nmA + ". Needed a little river air." ]
        ]);
        return { speakerA: nmA, roleA: vA.role, line1: quiet[0], speakerB: nmB, roleB: vB.role, line2: quiet[1] };
    }

    var pool = null;

    if (context === "rain") {
        pool = [
            [
                "Listen to the rain drumming on the mallorn leaves, " + nmB + ". Makes the whole valley sound like harp strings.",
                "Almost makes me forget my cloak's soaked through, " + nmA + ". " + tB.workDetail,
                "Come on, let's dry off under the eaves for a bit."
            ],
            [
                "Good day for warm athelas tea indoors, wouldn't you say, " + nmB + "?",
                "Definitely, " + nmA + ". I was just finishing up with " + tB.workTopic + " before the clouds broke."
            ],
            [
                "The falls always roar twice as loud in a storm, don't they, " + nmB + "?",
                "They really do. " + tB.workDetail + " At least the conservatory glass is singing with rain."
            ]
        ];
    } else if (context === "snow") {
        pool = [
            [
                "Snow against the autumn leaves never gets old, does it, " + nmB + "?",
                "Never, " + nmA + ". Though my fingers are definitely feeling the chill over at " + tB.workplace + ".",
                "Idril's hearth is lit. Let's warm up with lembas later."
            ],
            [
                "Soft hush over the glade when it snows like this, " + nmB + ".",
                "True, " + nmA + ". " + tB.workDetail + " Even the swans tucked in under the willows."
            ]
        ];
    } else if (context === "concert") {
        pool = [
            [
                "Lindirion's playing that old silver-river ballad again, " + nmB + ". Always slows the whole evening down.",
                "Best part of the day, honestly. " + tB.workDetail,
                "Let's grab a spot near the arbor before the last verse."
            ],
            [
                "Good to catch you by the Song-Shell, " + nmB + ". How'd things go at " + tB.workplace + "?",
                "Smoothly, " + nmA + ". " + tB.workDetail + " Ready to just listen for a while."
            ]
        ];
    } else if (context === "council") {
        pool = [
            [
                "Always feels calmer around the Star of Eärendil, doesn't it, " + nmB + "? " + tB.question,
                "It does, " + nmA + ". " + tB.workDetail
            ],
            [
                "Pausing under the golden beeches for a minute, " + nmB + "? How's " + tB.workTopic + " going?",
                "Coming along nicely, " + nmA + ". " + tB.workDetail + " Nice to take a breath between hours."
            ]
        ];
    } else if (context === "morning") {
        pool = [
            [
                "Morning mist is still curling off the lagoon, " + nmB + ". Up early for " + tB.workplace + "?",
                "You know me, " + nmA + ". Best light of the day. " + tB.workDetail,
                "Can't argue with that. Smells like fresh lembas on the breeze too."
            ],
            [
                "Morning, " + nmB + ". " + tB.question,
                "Morning, " + nmA + ". " + tB.workDetail + " Hope your morning at " + tA.workplace + " is just as peaceful."
            ]
        ];
    } else if (context === "hall" || context === "night" || (hour !== undefined && (hour >= 19 || hour < 6))) {
        pool = [
            [
                "Starlight's already showing in the Mirror Pool, " + nmB + ". How'd your day wrap up?",
                "Pretty well, " + nmA + ". " + tB.workDetail + " Ready for a cup of orchard nectar.",
                "Same here. Vanya's bridge lanterns look lovely tonight."
            ],
            [
                "Pull up a cushion by the Grand Hall hearth, " + nmB + ". " + tB.question,
                "Gladly, " + nmA + ". " + tB.workDetail
            ],
            [
                "Long stretch at " + tA.workplace + " today, " + nmB + ". Warm firelight feels welcome.",
                "I hear you, " + nmA + ". " + tB.workDetail + " Let's unwind for the night."
            ]
        ];
    } else {
        pool = [
            [
                "Mae govannen, " + nmB + ". " + tB.question,
                "Good to see you, " + nmA + ". " + tB.workDetail,
                "Sounds like a good day's work. Don't forget to take a breather by the falls."
            ],
            [
                "Stepped away from " + tA.workplace + " for a stroll, " + nmB + ". How's " + tB.workTopic + " coming along?",
                "Right on pace, " + nmA + ". " + tB.workDetail
            ],
            [
                "Look at the sunlight hitting the cliff waterfall today, " + nmB + ".",
                "Caught myself staring at it twice already, " + nmA + ". " + tB.workDetail,
                "Hard to focus on anything else when the valley shines like that."
            ],
            [
                "Hey " + nmB + ", crossing paths on the bridge again. Everything well at " + tB.workplace + "?",
                "Couldn't ask for better, " + nmA + ". " + tB.workDetail + " See you at the Grand Hall tonight?"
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
