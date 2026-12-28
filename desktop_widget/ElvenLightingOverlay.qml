import QtQuick

// Village 2 (Imladris / Elven Glade) — Declarative lighting profile powered by BaseLightingOverlay.
BaseLightingOverlay {
    biomeId: "elven"
    watchX: 725
    watchY: 492

    mistConfig: ({ xMin: 610, xSpan: 185, yBase: 676, yStep: 22, color: "202, 232, 246" })
    pierReflection: ({ x: 834, yStart: 694 })
    owlConfig: ({ stroke: "rgba(218, 234, 248, 0.62)", fill: "rgba(232, 244, 255, 0.75)", period: 46.0, baseY: 140 })
    enableHearthEmbers: true
    enableLampMoths: true
    enableShootingStars: true

    shadowCasters: [
        { x: 980,  y: 382, h: 86 },
        { x: 1292, y: 266, h: 72 },
        { x: 1418, y: 404, h: 76 },
        { x: 528,  y: 452, h: 66 },
        { x: 1018, y: 734, h: 64 }
    ]

    fireflySpots: [
        { x: 320,  y: 280 }, { x: 462, y: 318 }, { x: 640,  y: 632 },
        { x: 816,  y: 620 }, { x: 1084, y: 230 }, { x: 1188, y: 486 },
        { x: 1310, y: 638 }, { x: 268,  y: 654 }, { x: 186,  y: 228 },
        { x: 1126, y: 726 }, { x: 1060, y: 688 }, { x: 754,  y: 496 },
        { x: 960,  y: 196 }, { x: 320,  y: 720 }
    ]

    festivalStrings: [
        { x0: 794, y0: 482, x1: 896, y1: 482, sag: 8, count: 4 },
        { x0: 816, y0: 404, x1: 972, y1: 404, sag: 8, count: 5 },
        { x0: 614, y0: 390, x1: 692, y1: 390, sag: 6, count: 3 },
        { x0: 1028, y0: 528, x1: 1104, y1: 528, sag: 7, count: 4 }
    ]

    festivalStyles: [
        { halo: "rgba(176, 240, 255, ", outer: "#48a6c4", mid: "#96e8f8", core: "#ffffff" },
        { halo: "rgba(255, 220, 112, ", outer: "#c88a28", mid: "#f6cc56", core: "#fffbe0" }
    ]

    lightSources: [
        { id: "el_1",  x: 608,  y: 120, r: 19, type: "lamp", tint: "gold" },
        { id: "el_2",  x: 534,  y: 198, r: 19, type: "lamp", tint: "gold" },
        { id: "el_3",  x: 610,  y: 198, r: 19, type: "lamp", tint: "gold" },
        { id: "el_4",  x: 376,  y: 252, r: 18, type: "lamp", tint: "gold" },
        { id: "el_5",  x: 226,  y: 322, r: 18, type: "lamp", tint: "gold" },
        { id: "el_6",  x: 348,  y: 420, r: 18, type: "lamp", tint: "gold" },
        { id: "el_7",  x: 614,  y: 390, r: 19, type: "lamp", tint: "gold" },
        { id: "el_8",  x: 692,  y: 390, r: 19, type: "lamp", tint: "gold" },
        { id: "el_9",  x: 558,  y: 452, r: 18, type: "lamp", tint: "gold" },
        { id: "el_10", x: 586,  y: 554, r: 19, type: "lamp", tint: "gold" },
        { id: "el_11", x: 662,  y: 554, r: 19, type: "lamp", tint: "gold" },
        { id: "el_12", x: 344,  y: 608, r: 18, type: "lamp", tint: "gold" },
        { id: "el_13", x: 496,  y: 730, r: 18, type: "lamp", tint: "gold" },
        { id: "el_14", x: 748,  y: 240, r: 18, type: "lamp", tint: "gold" },
        { id: "el_15", x: 968,  y: 242, r: 18, type: "lamp", tint: "gold" },
        { id: "el_16", x: 1154, y: 254, r: 18, type: "lamp", tint: "gold" },
        { id: "el_17", x: 1052, y: 196, r: 18, type: "lamp", tint: "star" },
        { id: "el_18", x: 794,  y: 482, r: 18, type: "lamp", tint: "gold" },
        { id: "el_19", x: 896,  y: 482, r: 18, type: "lamp", tint: "gold" },
        { id: "el_20", x: 1036, y: 432, r: 18, type: "lamp", tint: "gold" },
        { id: "el_21", x: 1258, y: 422, r: 18, type: "lamp", tint: "gold" },
        { id: "el_22", x: 1120, y: 570, r: 18, type: "lamp", tint: "gold" },
        { id: "el_23", x: 1250, y: 602, r: 18, type: "lamp", tint: "gold" },
        { id: "el_24", x: 886,  y: 692, r: 18, type: "lamp", tint: "gold" },
        { id: "el_25", x: 1142, y: 756, r: 18, type: "lamp", tint: "gold" },

        // Sacred Landmarks
        { id: "mirror_pool",   x: 1095, y: 174, r: 28, type: "star", tint: "star" },
        { id: "council_star",  x: 845,  y: 505, r: 26, type: "star", tint: "gold" },
        { id: "song_shell",    x: 1066, y: 514, r: 22, type: "star", tint: "gold" },
        { id: "north_arch",    x: 626,  y: 64,  r: 22, type: "star", tint: "star" },
        { id: "forge_quench",  x: 395,  y: 442, r: 20, type: "star", tint: "star" },

        // Indoor Pavilions & Cottages
        { id: "hall_hearth",    x: 886,  y: 318, r: 30, type: "hearth", tint: "gold", indoor: true },
        { id: "hall_brazier_w", x: 814,  y: 344, r: 24, type: "hearth", tint: "gold", indoor: true },
        { id: "hall_brazier_e", x: 958,  y: 344, r: 24, type: "hearth", tint: "gold", indoor: true },
        { id: "healing_lamp",   x: 290,  y: 218, r: 23, type: "hearth", tint: "gold", indoor: true },
        { id: "nw_hearth",      x: 460,  y: 198, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "ne_hearth",      x: 845,  y: 208, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "lore_braz_w",    x: 1202, y: 224, r: 22, type: "star",   tint: "star", indoor: true },
        { id: "lore_braz_e",    x: 1268, y: 224, r: 22, type: "star",   tint: "star", indoor: true },
        { id: "obs_star",       x: 1385, y: 366, r: 23, type: "star",   tint: "star", indoor: true },
        { id: "steed_lantern",  x: 185,  y: 376, r: 21, type: "hearth", tint: "gold", indoor: true },
        { id: "forge_crucible", x: 464,  y: 412, r: 22, type: "star",   tint: "star", indoor: true },
        { id: "forge_bench",    x: 506,  y: 418, r: 19, type: "hearth", tint: "gold", indoor: true },
        { id: "ranger_hearth",  x: 235,  y: 566, r: 23, type: "hearth", tint: "gold", indoor: true },
        { id: "fern_hearth",    x: 205,  y: 718, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "bakery_hearth",  x: 434,  y: 700, r: 23, type: "hearth", tint: "gold", indoor: true },
        { id: "weaver_lamp",    x: 1155, y: 390, r: 23, type: "hearth", tint: "gold", indoor: true },
        { id: "song_brazier",   x: 1320, y: 566, r: 23, type: "hearth", tint: "gold", indoor: true },
        { id: "cons_lantern",   x: 975,  y: 696, r: 24, type: "hearth", tint: "gold", indoor: true },
        { id: "willow_hearth",  x: 1325, y: 716, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dewdrop_glow",   x: 976,  y: 208, r: 18, type: "star",   tint: "star", indoor: true },
        { id: "biscuit_glow",   x: 320,  y: 720, r: 18, type: "hearth", tint: "gold", indoor: true },
        { id: "clover_glow",    x: 1272, y: 392, r: 18, type: "star",    tint: "star", indoor: true },

        // Varied Candle, Lantern, Doorway & Fire Accent Lights
        { id: "hall_door",      x: 895,  y: 406, r: 22, type: "door",    tint: "gold", alwaysLit: true },
        { id: "bakery_door",    x: 440,  y: 742, r: 20, type: "door",    tint: "gold" },
        { id: "lore_candle_w",  x: 1190, y: 248, r: 14, type: "candle",  tint: "gold", indoor: true },
        { id: "lore_candle_e",  x: 1280, y: 248, r: 14, type: "candle",  tint: "gold", indoor: true },
        { id: "hall_candle_w",  x: 800,  y: 382, r: 16, type: "candle",  tint: "gold", indoor: true },
        { id: "hall_candle_e",  x: 974,  y: 382, r: 16, type: "candle",  tint: "gold", indoor: true },
        { id: "forge_fire",     x: 485,  y: 422, r: 26, type: "fire",    tint: "forge", indoor: true },
        { id: "swan_lan_w",     x: 786,  y: 676, r: 18, type: "lantern", tint: "star" },
        { id: "swan_lan_e",     x: 874,  y: 676, r: 18, type: "lantern", tint: "star" },
        { id: "orchard_lan",    x: 1126, y: 716, r: 20, type: "lantern", tint: "gold" },
        { id: "archery_lan",    x: 332,  y: 576, r: 18, type: "lantern", tint: "gold" },
        { id: "birch_lan",      x: 754,  y: 492, r: 18, type: "lantern", tint: "star" }
    ]
}
