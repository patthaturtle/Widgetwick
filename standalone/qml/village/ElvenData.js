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
            "May the starlight of Imladris bring peace to all who walk our mossy forest trail.",
            "The Bruinen waterfalls sing clearly down the north cliffs today.",
            "Our neighbors north in Widgetwick are good folk; the river binds our two valleys.",
            "Lirien's laughter by the Council Ring is brighter than any golden lantern."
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
            "Shaping a silver mallorn-leaf clasp in the blue starfire—not a flaw in the grain.",
            "Miriel's woven cloaks deserve clasps forged from the purest river-silver.",
            "Faelar watches the starfire sparks with such bright curiosity!",
            "True elven smithing is half metallurgy, half quiet woodland song."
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
            "Not a leaf stirs along the forest canopy without the Wardens knowing.",
            "Drawing a curved mallorn bow in the mossy archery glade—steady breath, clean release.",
            "Taurielis and I walked the northern river path this dawn; all is calm toward Widgetwick.",
            "A good ranger leaves no footprint deeper than a falling autumn leaf."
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
            "The Silver Sickle rises crystal-clear above the eastern mallorn canopy tonight.",
            "When the forest sleeps, the Mirror Pool holds every constellation like liquid glass.",
            "The brass telescope lenses are freshly polished with river-quartz dust.",
            "Time flows gently in Imladris, measured by the slow turning of the stars."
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
        work: { x: 1160, y: 556 },
        hall: { x: 942, y: 344 },
        workSpots: [
            { x: 1160, y: 556, dir: 0 }, // Performing golden harp ballads in the Song-Shell Arbor!
            { x: 1324, y: 574, dir: 3 }, // Tuning swan-neck harps inside the House of Song
            { x: 938, y: 348, dir: 1 },  // Playing evening melodies in the Grand Hall
            { x: 845, y: 505, dir: 0 }   // Strumming beneath the golden beeches at Council Ring
        ],
        thoughts: [
            "The carved birch arbor carries a single harp note clear across the forest valley.",
            "Composing a new autumn lay inspired by the twin cliff waterfalls of Bruinen.",
            "Lirien has an ear like a nightingale—she learned the starlight chorus in one afternoon!",
            "Music is how our forest remembers every dawn since the First Age."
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
            "Nimloth's gold-leaf illuminations make even the oldest chronicle glow like sunrise.",
            "Teaching the valley's children woodland songs and star-names keeps wisdom alive.",
            "Tinnu asked how deep the north cliff plunge pool runs—what a curious young mind!",
            "Every scroll in the Hall of Lore smells faintly of cedar and mallorn blossom."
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
            "Asfaloth can outrun the autumn wind, yet he comes softly for a single sweet apple.",
            "Brushing silver-white manes under the forest canopy is the finest work in the valley.",
            "No iron shoes for our steeds—the mossy woodland paths keep their hooves light as mist.",
            "Tinnu and Faelar love feeding clover to Rochallor at the birch gate."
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
            "The niphredil blossoms opened early beneath the golden beeches—pure silver starlight!",
            "Aredhel and I grafted a new golden pear sapling beside the Conservatory glass.",
            "Little Elowen insists every flower needs its own lullaby before dusk.",
            "Idril is waiting on fresh orchard nectar for tonight's Grand Hall banquet."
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
            "Pause by the Mirror Pool waterfall, dear friend—even hurried thoughts grow calm as clear water.",
            "May the golden leaves of our forest sanctuary shelter your spirit today.",
            "The white swans have returned to Swan Lagoon beneath the weeping willows.",
            "Aelindor and I cherish every quiet evening beneath our valley's star-lanterns."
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
            "Fresh athelas steeped in cliff-waterfall spring water restores weary minds in an instant.",
            "The moonflower petals shimmer brightest right after forest dawn dew.",
            "Breathe deeply—cedar, silver-sage, and quiet stillness heal more than any tonic.",
            "I keep fresh salves ready whenever the Rangers return from long woodland patrols."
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
            "Weaving leaf-green silvan cloaks that blend seamlessly with autumn beech and fern.",
            "Thalorien hammered silver leaf-pins to fasten this new tapestry mantle!",
            "Saffron, elderberry, and forest-mint give our silk dyes their luminous sheen.",
            "Faelar helped wind spools of silver thread before running off to the Council Ring."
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
            "One thin wafer of warm lembas sustains a traveler for an entire day's woodland march!",
            "The mallorn leaf keeps the golden honey-crust fragrant and crisp for weeks.",
            "Every time I open the hearth oven, the children appear down the mossy trail like magic!",
            "Calenon brought sweet golden pears—pear-and-honey tarts for tonight's concert!"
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
            "Split the willow-leaf mark on the south target twice in a row—Caelumir owes me cider!",
            "White swan feathers shed naturally by the lagoon make the truest fletching.",
            "The woodland trails are quiet and radiant with golden autumn light.",
            "Young Tinnu already has sharp eyes; he'll make a splendid woodland scout one day."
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
            "Mixing lapis lazuli and crushed gold-leaf for the margin vines of our forest chronicle.",
            "Fingolwen writes the histories, and I paint the starlight that frames them.",
            "The Hall of Lore is quiet as falling snow when sunlight filters through the mallorn canopy.",
            "We recorded the opening of the river forest path to Widgetwick in our latest volume!"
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
            "Warm sunlight through the crystal glasshouse keeps our star-blossoms blooming year-round!",
            "Calenon's orchard trees and my glasshouse herbs thrive side by side in the forest.",
            "Elowen braided a fresh elanor crown for Lirien this morning—so sweet!",
            "Even on snowy winter days, the Conservatory smells like eternal spring."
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
            { x: 845, y: 505, dir: 0 }   // Checking Council Ring lanterns at dusk
        ],
        thoughts: [
            "Every wooden crook lantern along the three bridges holds a drop of captured twilight.",
            "When dusk settles over the waterfalls, I walk the mossy trails so every bridge shines gold.",
            "The fireflies always dance beside my lantern staff as I cross South Willow Bridge.",
            "May the starlight of Imladris guide every traveler safely through the woods."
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
            "Look! Dad let me quench a silver leaf-brooch in the mossy star-spring today!",
            "Bet my folded mallorn-leaf boat reaches Swan Lagoon faster than Tinnu's!",
            "Master Fingolwen taught us the Elven names of seven constellations this morning!",
            "Tag! Come catch me around the Council Ring!"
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
            { x: 1160, y: 582, dir: 3 }, // Listening to Master Lindirion play harp at Song-Shell Arbor
            { x: 754, y: 496, dir: 2 },  // Playing on the silver-birch swing
            { x: 625, y: 582, dir: 0 },  // Counting white swans from South Willow Bridge
            { x: 1222, y: 252, dir: 3 }  // Lore lessons in the Hall of Lore
        ],
        thoughts: [
            "Master Lindirion let me pluck the high silver strings on his golden harp!",
            "The swans on the lagoon always swim closer when Elowen and I sing!",
            "I made a daisy-and-niphredil crown for Mama Silmariel!",
            "Come play tag along the mossy trails—nobody can catch me!"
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
            "Asfaloth nudged my hand for a sweet apple—he's the fastest horse in the woods!",
            "When I grow up I'm going to be a Border Warden just like Caelumir and Taurielis!",
            "Idril gave us honey-lembas crusts still warm from the oven!",
            "I spotted a white woodland hart beneath the golden beeches!"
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
            { x: 1160, y: 582, dir: 3 }  // Clapping along to Lindirion's melodies at Song-Shell Arbor
        ],
        thoughts: [
            "I found a golden elanor flower shaped just like a tiny star!",
            "The fireflies come out over the Mirror Pool right before bedtime!",
            "Lirien and I are building a tiny moss garden beside South Willow Bridge!",
            "Mama says the glasshouse flowers grow taller when we hum to them!"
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
            "My mint glowcap loves the cool mist drifting off Imladris's Mirror Pool!",
            "Mistress Elanor taught me how to blend athelas leaves with pure woodland dew.",
            "Living right between the elven pavilions feels like waking up inside a tall song!",
            "Whenever Glimmer visits up the southern root road, we trade our brightest spore vials!"
        ]
    },
    {
        id: "mycelin_biscuit",
        name: "Biscuit",
        role: "Mycelin Bakery Assistant",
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
            { x: 845, y: 505, dir: 0 }   // Sharing sweet crumbs near the Council Ring
        ],
        thoughts: [
            "*Mrrp!* Helping Mistress Idril bake crisp golden lembas wafers is the sweetest job!",
            "My chanterelle cap smells faintly of toasted hazelnuts and wildflower honey!",
            "I set out an extra plate of tiny acorn-biscuits for the elven children every afternoon.",
            "My mossy stump cottage right beside the bakery stays cozy and warm all winter!"
        ]
    },
    {
        id: "mycelin_clover",
        name: "Clover",
        role: "Mycelin Weaver Assistant",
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
            { x: 1160, y: 582, dir: 3 }  // Listening to Master Lindirion's harp by Song-Shell Arbor
        ],
        thoughts: [
            "Mycelin spider-silk plus elven star-thread weaves the softest cloaks in all three valleys!",
            "My puffball cap lets out a tiny lavender sparkle whenever Mistress Miriel finishes a cloak!",
            "Living between the Weaver's Atelier and the Observatory gives the grandest starry view!",
            "When traders visit from The Under-Canopy, I always send fresh dye-spores back home!"
        ]
    },
    {
        id: "vagrant",
        name: "Vagrant",
        role: "",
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
            { x: 1160, y: 582, dir: 3 }, // Song-Shell Arbor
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
    "song_shell":      { x: 1160, y: 582 },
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
    ["healing_door", "herb_garden"],
    // West Bank & Bridge 2
    ["healing_door", "west_mid_junc"],
    ["steed_door", "west_mid_junc"],
    ["west_mid_junc", "paddock_gate"],
    ["paddock_gate", "paddock_in"],
    ["paddock_gate", "forge_spring"],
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
    ["weaver_door", "song_shell"],
    ["council_e", "song_shell"],
    ["song_shell", "song_door"],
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
    { x1: 378, y1: 428, x2: 412, y2: 456 }  // Silver-Forge quenching spring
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
    { x: 1138, y: 576, dir: 3 },
    { x: 1152, y: 582, dir: 3 },
    { x: 1168, y: 582, dir: 3 },
    { x: 1184, y: 576, dir: 3 }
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
    { x: 845, y: 505, dir: 0 },  // Council Ring Glade
    { x: 1095, y: 214, dir: 3 }, // Mirror Pool Grotto
    { x: 1160, y: 582, dir: 3 }, // Song-Shell Arbor
    { x: 625, y: 582, dir: 0 },  // Bridge 3 (South Willow Arch)
    { x: 440, y: 754, dir: 3 }   // Lembas Bakery Trail
];

var SILMARIEL_REFLECTIONS = [
    "Listen to the north cliff waterfalls... let every hurried thought drift downstream.",
    "Pause beneath the golden beeches and soften your shoulders with one slow breath.",
    "Look into the stillness of the Mirror Pool grotto: there is no haste in starlight.",
    "Rest your gaze on the far autumn canopy for a moment; quietness restores clarity.",
    "Notice the gentle rhythm of your breath—steady as a swan gliding on clear water.",
    "May the peace of Imladris walk beside you through every busy hour."
];

var PAIRED_DIALOGUES = [
    {
        a: "aelindor", b: "silmariel", context: "any",
        line1: "The golden leaves drift early over the Council Ring today, my lady.",
        line2: "And the cliff waterfalls answer with a sweeter song, Aelindor. Our woods are at peace."
    },
    {
        a: "thalorien", b: "miriel", context: "any",
        line1: "I finished forging the silver mallorn-leaf clasp for your newest cloak, Miriel!",
        line2: "It catches the light like morning dew, Thalorien—Faelar will be so proud of it!"
    },
    {
        a: "caelumir", b: "taurielis", context: "any",
        line1: "Checked the northern forest trail past the archway—all quiet toward Widgetwick.",
        line2: "Good! Then we have time for twenty arrows in the Archery Glade before dusk."
    },
    {
        a: "fingolwen", b: "nimloth", context: "any",
        line1: "Have you seen the gold-leaf border Nimloth painted on the Star-Age chronicle?",
        line2: "Only because your calligraphy gave it such a graceful page to frame, Fingolwen!"
    },
    {
        a: "calenon", b: "aredhel", context: "any",
        line1: "The golden pear boughs are heavy with fruit outside the Conservatory, Aredhel!",
        line2: "And the glasshouse niphredil are blooming brighter than starlight—Elowen is thrilled!"
    },
    {
        a: "lindirion", b: "lirien", context: "any",
        line1: "Ready to practice the Twilight Song of Bruinen at the Song-Shell Arbor, little Lirien?",
        line2: "Yes, Master Lindirion! Even the white swans swim over when we play the chorus!"
    },
    {
        a: "faelar", b: "tinnu", context: "any",
        line1: "Race you from the silver-birch swing to South Willow Bridge, Tinnu!",
        line2: "You're on, Faelar—and loser has to ask Idril for extra honey-lembas!"
    },
    {
        a: "lirien", b: "elowen", context: "any",
        line1: "Look at this white niphredil wreath, Elowen—let's float petals off Heartwood Bridge!",
        line2: "Ooh, yes! And then let's watch the fireflies wake up by the Mirror Pool waterfall!"
    },
    {
        a: "idril", b: "elanor", context: "any",
        line1: "Fresh lemon-athelas tea and warm lembas wafers ready for the House of Healing, Elanor!",
        line2: "Bless your gentle hands, Idril—the aroma alone heals half the forest!"
    },
    {
        a: "orophin", b: "vanya", context: "any",
        line1: "Your bridge lanterns mirror the constellations tonight, Vanya—a splendid sky!",
        line2: "Thank you, Master Orophin! I trimmed every crystal wick before the blue hour."
    },
    {
        a: "caelumir", b: "taurielis", context: "any",
        line1: "Fresh tripod straw bosses at the Archery Glade, Taurielis—care for a friendly three-arrow match?",
        line2: "Gladly, Caelumir! Winner chooses whose fletching hangs in the Grand Hall."
    },
    {
        a: "thalorien", b: "miriel", context: "any",
        line1: "I forged silver cloak-clasps shaped like mallorn leaves for your new Silvan dye batch, Míriel!",
        line2: "They will gleam like starlight on the teal cloth, Thalorien—thank you!"
    },
    {
        a: "aelindor", b: "orophin", context: "any",
        line1: "Did the Mirror Pool show clear skies over Widgetwick and The Under-Canopy tonight?",
        line2: "Aye, Aelindor—the valley winds are calm and travelers pass safely beneath our waygates."
    },
    {
        a: "belegorn", b: "idril", context: "any",
        line1: "Asfaloth and Rochallor love the new hay shelter in the sunlit paddock, Idril!",
        line2: "Wonderful! I saved a pocketful of sweet orchard pear slices for them after baking."
    },
    {
        a: "mycelin_dewdrop", b: "mycelin_biscuit", context: "any",
        line1: "Dewdrop! Did you see the ivory swan-skiff gliding right past the pink lotuses today?",
        line2: "I did, Biscuit! Almost dropped my basket of moonflower petals watching the trout leap!"
    },
    {
        a: "aelindor", b: "silmariel", context: "any",
        line1: "The autumn light through the golden beeches shines gentler than ever today, Silmariel.",
        line2: "And listen to Lirien laughing by the Council Ring, Aelindor—truly our glade is blessed."
    },
    {
        a: "fingolwen", b: "nimloth", context: "any",
        line1: "Your gold-leaf illuminations on the Widgetwick valley chronicle gleam like dawn, Nimloth!",
        line2: "With your fine calligraphy framing the verses, Fingolwen, it may be our loveliest volume yet."
    },
    {
        a: "calenon", b: "aredhel", context: "any",
        line1: "Brought a basket of golden orchard pears for the Conservatory bench, Aredhel!",
        line2: "And I trimmed fresh niphredil blossoms for the orchard sundial, Calenon—thank you!"
    },
    {
        a: "faelar", b: "tinnu", context: "any",
        line1: "Bet my folded mallorn-leaf boat reaches Swan Lagoon faster than yours from South Willow Bridge, Tinnu!",
        line2: "You're on, Faelar! And whoever loses feeds Asfaloth his evening apple!"
    },
    {
        a: "lirien", b: "elowen", context: "any",
        line1: "Look at the daisy-and-niphredil crown I wove for Mama Silmariel, Elowen!",
        line2: "It's radiant, Lirien! Let's sing by the lagoon shore until the white swans swim over!"
    },
    {
        a: "lindirion", b: "silmariel", context: "any",
        line1: "Composed a new evening lay inspired by the twin Bruinen cliff waterfalls, Lady Silmariel.",
        line2: "Play it at the Song-Shell Arbor tonight, Master Lindirion—the whole forest will listen!"
    },
    {
        a: "miriel", b: "mycelin_clover", context: "any",
        line1: "Thank you for sorting the elderberry and saffron silk spools so neatly, Clover!",
        line2: "My pleasure, Míriel! These starlight-teal threads feel softer than forest moss!"
    }
];

var VILLAGER_TOPICS = {
    aelindor:        { craft: "Glade Stewardship", workplace: "the Council Ring & Grand Hall", workTopic: "guiding the valley and welcoming travelers", workDetail: "Walked the northern river trail and spoke with our neighbors arriving from Widgetwick.", question: "How fares the valley under the autumn canopy today, Lord Aelindor?" },
    thalorien:       { craft: "Star-Silver Jewelsmithing", workplace: "the Silver-Forge", workTopic: "forging filigree clasps and moonstone brooches", workDetail: "Shaped a delicate silver mallorn-leaf clasp in the blue starfire without a flaw in the grain.", question: "What fine silverwork is glowing on your anvil today?" },
    caelumir:        { craft: "Sylvan Rangering", workplace: "the Forest Archery Glade", workTopic: "patrolling the woodland trails and fletching bows", workDetail: "Checked the northern archway at dawn and loosed a clean quiver of silver-fletched arrows.", question: "Are all the forest trails calm along the northern border?" },
    orophin:         { craft: "Astromancy & Stargazing", workplace: "the Starlight Observatory", workTopic: "charting constellations through the brass telescope", workDetail: "Polished the quartz telescope lenses and traced the Silver Sickle above the mallorn boughs.", question: "What do the stars and Mirror Pool reveal tonight?" },
    lindirion:       { craft: "Golden Harp Music", workplace: "the Song-Shell Arbor", workTopic: "composing autumn lays and tuning swan-neck harps", workDetail: "Strung fresh silver harp-wires and rehearsed a ballad inspired by the Bruinen waterfalls.", question: "What melody will echo from the Song-Shell Arbor tonight?" },
    fingolwen:       { craft: "Lore & Chronicles", workplace: "the Hall of Lore", workTopic: "indexing star-age scrolls and teaching children", workDetail: "Copied down seven old star-names for Faelar and Tinnu's morning lore lesson.", question: "What ancient verse are you transcribing in the Hall of Lore?" },
    belegorn:        { craft: "Steed-Keeping", workplace: "the Sunlit Paddock & Steed Shelter", workTopic: "grooming Asfaloth and Rochallor", workDetail: "Brushed silver-white manes and oiled braided leather bridles by the birch paddock gate.", question: "How are Asfaloth and Rochallor enjoying the autumn meadow?" },
    calenon:         { craft: "Orchard Botany", workplace: "the Golden Orchard Glade", workTopic: "tending golden pears and orchard sundials", workDetail: "Harvested crisp golden pears and checked the autumn grafts beside the orchard pond.", question: "How is the golden pear harvest looking in the orchard?" },
    silmariel:       { craft: "Starlight Grace & Counsel", workplace: "the Mirror Pool & Grand Hall", workTopic: "tending the Mirror Pool and evening gatherings", workDetail: "Watched starlight shimmer across the Mirror Pool waters beneath the cliff waterfall.", question: "Did the Mirror Pool shine bright beneath the falls today?" },
    elanor:          { craft: "Woodland Healing", workplace: "the House of Healing", workTopic: "steeping athelas infusions and soothing balms", workDetail: "Gathered fresh athelas leaves from the west herb rows for calming evening tea.", question: "What fragrant herbal remedies are steeping at the House of Healing?" },
    miriel:          { craft: "Silvan Weaving", workplace: "the Loom Pavilion & Dye Yard", workTopic: "weaving leaf-green cloaks and steeping silk dyes", workDetail: "Dipped fresh forest-mint and saffron silk bolts in the botanical dye kettles.", question: "What luminous new hues are coming off your weaving loom?" },
    idril:           { craft: "Lembas Baking", workplace: "the Lembas Hearth Bakery", workTopic: "baking golden waybread wrapped in mallorn leaves", workDetail: "Pulled crisp honey-lembas trays from the stone hearth—every child in the glade caught the scent!", question: "Are warm lembas wafers and pear tarts coming out of the hearth?" },
    taurielis:       { craft: "Border Wardenship", workplace: "the Forest Archery Glade & Bridges", workTopic: "honing bowcraft and guarding the river bridges", workDetail: "Split the willow-leaf mark twice in a row—Caelumir still owes me orchard cider!", question: "Keeping a keen eye along the river bridges today?" },
    nimloth:         { craft: "Gold-Leaf Illumination", workplace: "the Hall of Lore", workTopic: "illuminating chronicles in lapis and gold leaf", workDetail: "Painted delicate mallorn-vine margins around our newest chronicle of Widgetwick.", question: "What illuminated pages are drying on your scribe desk?" },
    aredhel:         { craft: "Conservatory Floristry", workplace: "the Crystal Glasshouse", workTopic: "nurturing luminous niphredil and dew-orchids", workDetail: "Watered the crystal glasshouse planters—the silver-ferns and star-blossoms are radiant!", question: "How are the niphredil and dew-orchids blooming in the Glasshouse?" },
    vanya:           { craft: "Star-Lantern Keeping", workplace: "the three arched river bridges", workTopic: "trimming golden twilight lanterns along the trails", workDetail: "Cleaned every crystal star-globe from North Mossy Bridge down to the Council Ring.", question: "Are all the golden bridge lanterns ready for twilight?" },
    faelar:          { craft: "Apprentice Exploration", workplace: "the Birch Swing & Silver-Forge", workTopic: "watching starfire sparks and racing leaf-boats", workDetail: "Helped Dad quench a silver leaf-brooch and folded three swift mallorn-leaf boats!", question: "Up to any grand woodland adventures today, Faelar?" },
    lirien:          { craft: "Flower-Crown Singing", workplace: "the Council Ring & Swan Lagoon", workTopic: "weaving daisy crowns and singing to the swans", workDetail: "Sang the starlight chorus by Swan Lagoon and Alqualondë glided right up to the jetty!", question: "Learning any new harp songs from Master Lindirion, Lirien?" },
    tinnu:           { craft: "Woodland Scouting", workplace: "the Steed Paddock & Archery Glade", workTopic: "feeding clover to the white steeds and tracking deer", workDetail: "Spotted a white woodland hart beneath the golden beeches and fed Asfaloth a sweet apple!", question: "Spot any woodland deer along the mossy trails today, Tinnu?" },
    elowen:          { craft: "Blossom Gathering", workplace: "the Golden Orchard & Conservatory", workTopic: "gathering elanor petals and helping Mama Aredhel", workDetail: "Found a golden elanor flower shaped just like a star and built a tiny moss garden!", question: "Found any bright elanor blossoms in the orchard today, Elowen?" },
    mycelin_dewdrop: { craft: "Herbal Assistantship", workplace: "the House of Healing", workTopic: "sorting moonflower petals and dew-vials for Elanor", workDetail: "Organized every fragrant herb jar by color and shared a cup of sweet clover tea!", question: "Helping Elanor sort luminous herbs at the House of Healing?" },
    mycelin_biscuit: { craft: "Bakery Assistantship", workplace: "Idril's Lembas Bakery", workTopic: "wrapping warm lembas in crisp mallorn leaves", workDetail: "Folded twenty neat mallorn-leaf packets and sampled one teeny honey-tart crust!", question: "Keeping Idril's lembas oven busy today, Biscuit?" },
    mycelin_clover:  { craft: "Weaving Assistantship", workplace: "Míriel's Loom Pavilion", workTopic: "winding silver and forest-green silk spools", workDetail: "Wound six gleaming spools of starlight thread without a single tangle!", question: "Winding shimmering silk spools for Míriel's looms today?" }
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
                "Snow against the golden autumn leaves—never gets old, does it, " + nmB + "?",
                "Never, " + nmA + ". Though my fingers are definitely feeling the chill over at " + tB.workplace + ".",
                "Idril's hearth is blazing—let's warm up with honey-lembas later."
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
                "You know me, " + nmA + "—best light of the day. " + tB.workDetail,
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
                "Long stretch at " + tA.workplace + " today, " + nmB + "—warm firelight feels awfully welcome.",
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
