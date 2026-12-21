import QtQuick

// Village 1 (Widgetwick) — Declarative lighting profile powered by BaseLightingOverlay.
BaseLightingOverlay {
    biomeId: "main"
    watchX: 230
    watchY: 218

    pierReflection: ({ x: 661, yStart: 48 })
    mistConfig: ({ xMin: 390, xSpan: 430, yBase: 32, yStep: 22, color: "188, 212, 232" })
    owlConfig: ({ stroke: "rgba(20, 22, 34, 0.72)", fill: "rgba(28, 30, 44, 0.80)", period: 48.0, baseY: 110 })
    enableLampMoths: true
    enableShootingStars: true

    shadowCasters: [
        { x: 1166, y: 760, h: 96 },
        { x: 336,  y: 124, h: 80 },
        { x: 1058, y: 427, h: 78 },
        { x: 486,  y: 416, h: 68 },
        { x: 388,  y: 416, h: 72 },
        { x: 1200, y: 624, h: 68 },
        { x: 614,  y: 206, h: 58 }
    ]

    fireflySpots: [
        { x: 96,   y: 268 }, { x: 118, y: 326 }, { x: 84,   y: 356 },
        { x: 382,  y: 124 }, { x: 438, y: 118 }, { x: 522,  y: 122 },
        { x: 616,  y: 124 }, { x: 742, y: 120 }, { x: 882,  y: 508 },
        { x: 1094, y: 586 }, { x: 122, y: 696 }, { x: 792,  y: 668 }
    ]

    festivalStrings: [
        { x0: 200, y0: 150, x1: 292, y1: 150, sag: 8, count: 5 },
        { x0: 164, y0: 166, x1: 164, y1: 234, sag: 4, count: 3 },
        { x0: 200, y0: 238, x1: 314, y1: 238, sag: 8, count: 5 },
        { x0: 336, y0: 54,  x1: 358, y1: 110, sag: 5, count: 3 }
    ]

    festivalStyles: [
        { halo: "rgba(255, 178, 72, ",  outer: "#d86b2c", mid: "#f6a944", core: "#fff3c2", tassel: "#b83630" },
        { halo: "rgba(255, 112, 82, ",  outer: "#a8322c", mid: "#e45c44", core: "#ffe4b2", tassel: "#e6b84c" },
        { halo: "rgba(255, 214, 102, ", outer: "#c88a28", mid: "#f2c64e", core: "#fff9d8", tassel: "#c84238" }
    ]

    lightSources: [
        // Outdoor Street Lamps
        { id: "lamp_nw",         x: 163,  y: 134, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_plaza_e",    x: 351,  y: 198, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_lakeside_w", x: 509,  y: 184, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_lakeside_e", x: 723,  y: 198, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_midwest",    x: 255,  y: 288, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_south",      x: 287,  y: 418, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_wheat",      x: 745,  y: 418, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_east_w",     x: 1019, y: 198, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_east_e",     x: 1213, y: 198, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_townhall_w", x: 923,  y: 418, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_carver",     x: 1087, y: 418, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_s_west",     x: 289,  y: 638, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_s_mid",      x: 501,  y: 638, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_s_east",     x: 739,  y: 638, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_s_farm",     x: 951,  y: 638, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_orchard",    x: 1207, y: 610, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_potter",     x: 1295, y: 586, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_stables",    x: 1379, y: 350, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_shepherd",   x: 209,  y: 746, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_lamplight",  x: 687,  y: 760, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_chronicler", x: 785,  y: 760, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_windmill",   x: 1005, y: 760, r: 18, type: "lamp",    flicker: 0.02 },
        { id: "lamp_cobbler",    x: 1285, y: 726, r: 18, type: "lamp",    flicker: 0.02 },

        // Pier, Campfire & Tavern
        { id: "pier_lantern",    x: 661,  y: 31,  r: 18, type: "lantern", flicker: 0.03 },
        { id: "campfire",        x: 136,  y: 303, r: 22, type: "fire",    flicker: 0.06 },
        { id: "tavern_hearth",   x: 147,  y: 40,  r: 22, type: "hearth",  flicker: 0.05, indoor: true },
        { id: "tavern_bar",      x: 222,  y: 49,  r: 16, type: "lantern", flicker: 0.02, indoor: true },
        { id: "tavern_w_table",  x: 165,  y: 77,  r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "tavern_c_table",  x: 226,  y: 77,  r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "tavern_e_table",  x: 292,  y: 77,  r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "tavern_doorway",  x: 230,  y: 122, r: 20, type: "door",    flicker: 0.02 },

        // Houses, Workshops & Outdoor Forges/Kilns
        { id: "cabin_nw_hearth",   x: 63,   y: 42,  r: 20, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "bakery_oven",       x: 358,  y: 480, r: 22, type: "hearth",  flicker: 0.05, indoor: true },
        { id: "center_cabin_lan",  x: 453,  y: 183, r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "carpenter_lan",     x: 828,  y: 157, r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "townhall_hearth",   x: 955,  y: 356, r: 20, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "townhall_candle",   x: 996,  y: 386, r: 16, type: "candle",  flicker: 0.03, indoor: true },
        { id: "apiary_hearth",     x: 1059, y: 146, r: 20, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "apiary_candle",     x: 1074, y: 154, r: 15, type: "candle",  flicker: 0.03, indoor: true },
        { id: "cartographer_lan",  x: 1290, y: 157, r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "carver_lan",        x: 1166, y: 378, r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "merchant_candle",   x: 714,  y: 488, r: 15, type: "candle",  flicker: 0.03, indoor: true },
        { id: "craftsman_lan",     x: 437,  y: 589, r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "bard_candle",       x: 658,  y: 586, r: 15, type: "candle",  flicker: 0.03, indoor: true },
        { id: "stage_lantern_w",   x: 699,  y: 585, r: 20, type: "lantern", flicker: 0.03 },
        { id: "stage_lantern_e",   x: 741,  y: 585, r: 20, type: "lantern", flicker: 0.03 },
        { id: "farmhouse_hearth",  x: 899,  y: 578, r: 20, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "east_barn_lan",     x: 1160, y: 574, r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "potter_kiln",       x: 1336, y: 544, r: 20, type: "hearth",  flicker: 0.05, indoor: true },
        { id: "potter_dome_kiln",  x: 1418, y: 558, r: 22, type: "fire",    flicker: 0.06 },
        { id: "potter_lan",        x: 1366, y: 548, r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "shepherd_hearth",   x: 199,  y: 596, r: 20, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "livestock_barn_lan",x: 158,  y: 730, r: 30, type: "hearth",  flicker: 0.03, indoor: true },
        { id: "poultry_coop_lan",  x: 832,  y: 274, r: 20, type: "candle",  flicker: 0.03, indoor: true },
        { id: "windmill_hearth",   x: 1019, y: 726, r: 20, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "windmill_lan",      x: 1046, y: 718, r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "cobbler_lan",       x: 642,  y: 718, r: 18, type: "lantern", flicker: 0.02, indoor: true },
        { id: "mage_crystal_in",   x: 1368, y: 682, r: 22, type: "lantern", flicker: 0.04, indoor: true },
        { id: "mage_rune_glow",    x: 1340, y: 704, r: 20, type: "candle",  flicker: 0.04, indoor: true },
        { id: "mage_crystal_out",  x: 1410, y: 698, r: 22, type: "lantern", flicker: 0.04 },
        { id: "chronicler_cand",   x: 815,  y: 715, r: 15, type: "candle",  flicker: 0.03, indoor: true },
        { id: "shrine_lantern",    x: 800,  y: 672, r: 16, type: "lantern", flicker: 0.02 },
        { id: "outskirt_stable_l", x: 1424, y: 316, r: 20, type: "lantern", flicker: 0.02, indoor: true },
        { id: "lumberjack_hearth", x: 1417, y: 156, r: 20, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "forge_coals",       x: 316,  y: 365, r: 20, type: "fire",    flicker: 0.06, indoor: true },
        { id: "outdoor_forge",     x: 305,  y: 307, r: 22, type: "fire",    flicker: 0.06 },
        { id: "forge_table_lan",   x: 310,  y: 396, r: 16, type: "lantern", flicker: 0.02, indoor: true },
        { id: "scout_candle",      x: 1334, y: 307, r: 15, type: "candle",  flicker: 0.03, indoor: true },
        { id: "herbalist_table",   x: 96,   y: 212, r: 16, type: "lantern", flicker: 0.02, indoor: true },
        { id: "weaver_candle",     x: 874,  y: 381, r: 15, type: "candle",  flicker: 0.03, indoor: true },
        { id: "schoolhouse_stove", x: 168,  y: 360, r: 20, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "fox_hearth",        x: 903,  y: 576, r: 22, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "fox_bench_lan",     x: 918,  y: 583, r: 16, type: "lantern", flicker: 0.02, indoor: true },
        { id: "otter_hearth",      x: 581,  y: 148, r: 22, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "otter_bench_lan",   x: 596,  y: 155, r: 16, type: "lantern", flicker: 0.02, indoor: true },
        { id: "halvar_hearth",     x: 910,  y: 710, r: 22, type: "hearth",  flicker: 0.04, indoor: true },
        { id: "fenn_bench_lan",    x: 902,  y: 727, r: 16, type: "lantern", flicker: 0.02, indoor: true }
    ]
}
