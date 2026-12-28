import QtQuick

// Village 5 (Duskhollow) — Declarative lighting profile powered by BaseLightingOverlay.
// Now inherits full feature parity: progressive dusk lamplighting, sleeping dimming, cloud shadows,
// golden-hour building shadows, morning creek mist, fireflies, night owl, and weekend festival lanterns.
BaseLightingOverlay {
    biomeId: "duskhollow"
    watchX: 128
    watchY: 218
    enableMidnightFlickers: true
    enableHearthEmbers: true
    enableLampMoths: true
    enableShootingStars: true

    pierReflection: ({ x: 664, yStart: 56 })
    mistConfig: ({ xMin: 440, xSpan: 140, yBase: 260, yStep: 120, color: "184, 212, 236" })
    owlConfig: ({ stroke: "rgba(216, 232, 248, 0.58)", fill: "rgba(226, 238, 252, 0.72)", period: 44.0, baseY: 120 })

    shadowCasters: [
        { x: 162,  y: 220, h: 98 },
        { x: 394,  y: 654, h: 80 },
        { x: 914,  y: 574, h: 82 },
        { x: 1414, y: 378, h: 74 }
    ]

    fireflySpots: [
        { x: 452, y: 310 }, { x: 448, y: 514 }, { x: 532, y: 516 },
        { x: 448, y: 742 }, { x: 1236, y: 650 }, { x: 1368, y: 672 },
        { x: 775, y: 292 }, { x: 855, y: 336 }, { x: 436, y: 630 }, { x: 640, y: 76 }
    ]

    festivalStrings: [
        { x0: 174, y0: 204, x1: 382, y1: 204, sag: 8, count: 5 },
        { x0: 204, y0: 320, x1: 356, y1: 320, sag: 7, count: 4 },
        { x0: 724, y0: 412, x1: 914, y1: 412, sag: 8, count: 5 },
        { x0: 184, y0: 652, x1: 388, y1: 652, sag: 8, count: 5 }
    ]

    festivalStyles: [
        { halo: "rgba(255, 192, 86, ",  outer: "#b86424", mid: "#f0ad44", core: "#fff4cc", tassel: "#8e2e30" },
        { halo: "rgba(164, 232, 255, ", outer: "#468eb4", mid: "#92dcf8", core: "#f4ffff", tassel: "#c8b4e4" }
    ]

    lightSources: [
        // Pier, Watchtower & 24 Street Iron Moon-Lanterns
        { id: "dl_pier",   x: 664,  y: 40,  r: 22, type: "lamp",   tint: "gold", alwaysLit: true },
        { id: "dl_belfry", x: 124,  y: 134, r: 30, type: "lamp",   tint: "gold", alwaysLit: true },
        { id: "dl_twrwin", x: 124,  y: 158, r: 18, type: "lamp",   tint: "gold", alwaysLit: true },
        { id: "dl_twrbrz", x: 84,   y: 192, r: 28, type: "hearth", tint: "forge" },
        { id: "dl_1",      x: 174,  y: 204, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_2",      x: 382,  y: 204, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_3",      x: 548,  y: 204, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_4",      x: 724,  y: 204, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_5",      x: 880,  y: 204, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_6",      x: 1092, y: 204, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_7",      x: 1242, y: 204, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_8",      x: 174,  y: 412, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_9",      x: 450,  y: 412, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_10",     x: 550,  y: 412, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_11",     x: 724,  y: 412, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_12",     x: 914,  y: 412, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_13",     x: 1064, y: 412, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_14",     x: 1242, y: 412, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_15",     x: 174,  y: 652, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_16",     x: 450,  y: 652, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_17",     x: 550,  y: 652, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_18",     x: 724,  y: 652, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_19",     x: 914,  y: 652, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_20",     x: 1064, y: 652, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_21",     x: 174,  y: 782, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_22",     x: 722,  y: 782, r: 20, type: "lamp",   tint: "gold" },
        { id: "dl_23",     x: 1140, y: 782, r: 20, type: "lamp",   tint: "gold" },

        // Outdoor Landmarks, Market Stalls, Gorge Bridges & Timber Yard
        { id: "bonfire_plaza", x: 274,  y: 260, r: 44, type: "hearth", tint: "forge" },
        { id: "howling_ring",  x: 1304, y: 718, r: 54, type: "moon",   tint: "star"  },
        { id: "hr_rune_w",     x: 1246, y: 718, r: 18, type: "moon",   tint: "star", alwaysLit: true },
        { id: "hr_rune_e",     x: 1362, y: 718, r: 18, type: "moon",   tint: "star", alwaysLit: true },
        { id: "stall_nw",      x: 204,  y: 224, r: 18, type: "lantern",tint: "gold" },
        { id: "stall_ne",      x: 344,  y: 224, r: 18, type: "lantern",tint: "gold" },
        { id: "stall_sw",      x: 204,  y: 300, r: 18, type: "lantern",tint: "gold" },
        { id: "stall_se",      x: 344,  y: 300, r: 18, type: "lantern",tint: "gold" },
        { id: "br_n_w",        x: 462,  y: 228, r: 18, type: "lantern",tint: "gold" },
        { id: "br_n_e",        x: 526,  y: 228, r: 18, type: "lantern",tint: "gold" },
        { id: "br_m_w",        x: 460,  y: 436, r: 18, type: "lantern",tint: "gold" },
        { id: "br_m_e",        x: 524,  y: 436, r: 18, type: "lantern",tint: "gold" },
        { id: "br_s_w",        x: 460,  y: 676, r: 18, type: "lantern",tint: "gold" },
        { id: "br_s_e",        x: 524,  y: 676, r: 18, type: "lantern",tint: "gold" },
        { id: "timber_w",      x: 1252, y: 480, r: 20, type: "lantern",tint: "gold" },
        { id: "timber_e",      x: 1356, y: 520, r: 20, type: "lantern",tint: "gold" },
        { id: "shore_l",       x: 540,  y: 64,  r: 22, type: "moon",   tint: "star", alwaysLit: true },
        { id: "shore_r",       x: 786,  y: 64,  r: 22, type: "moon",   tint: "star", alwaysLit: true },

        // Indoor Workplaces & Shelters
        { id: "byre_hearth",   x: 1298, y: 150, r: 30, type: "hearth", tint: "gold",  indoor: true },
        { id: "coop_hearth",   x: 775,  y: 604, r: 20, type: "hearth", tint: "gold",  indoor: true },
        { id: "smokehouse_h",  x: 572,  y: 148, r: 24, type: "hearth", tint: "gold",  indoor: true },
        { id: "bakery_oven",   x: 756,  y: 156, r: 28, type: "hearth", tint: "forge", indoor: true },
        { id: "weaver_vat",    x: 984,  y: 152, r: 24, type: "hearth", tint: "gold",  indoor: true },
        { id: "tannery_lan",   x: 1158, y: 162, r: 22, type: "lantern",tint: "gold",  indoor: true },
        { id: "smithy_forge",  x: 314,  y: 360, r: 34, type: "hearth", tint: "forge", indoor: true },
        { id: "apoth_cauld",   x: 982,  y: 304, r: 26, type: "moon",   tint: "star",  indoor: true },
        { id: "obs_moon",      x: 1349, y: 328, r: 26, type: "moon",   tint: "star",  indoor: true },
        { id: "tavern_hearth", x: 364,  y: 560, r: 32, type: "hearth", tint: "forge", indoor: true },
        { id: "tavern_t1",     x: 224,  y: 622, r: 18, type: "lantern",tint: "gold",  indoor: true },
        { id: "tavern_t2",     x: 286,  y: 622, r: 18, type: "lantern",tint: "gold",  indoor: true },
        { id: "tavern_t3",     x: 348,  y: 622, r: 18, type: "lantern",tint: "gold",  indoor: true },
        { id: "packhall_h",    x: 821,  y: 488, r: 32, type: "hearth", tint: "forge", indoor: true },

        // 16 Residential Cottage Hearths (auto-dimmed when residents sleep)
        { id: "dh_cot_1",  x: 224,  y: 372, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_2",  x: 94,   y: 488, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_3",  x: 607,  y: 488, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_4",  x: 607,  y: 598, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_5",  x: 995,  y: 488, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_6",  x: 995,  y: 598, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_7",  x: 1161, y: 314, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_8",  x: 1159, y: 598, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_9",  x: 234,  y: 720, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_10", x: 378,  y: 720, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_11", x: 613,  y: 720, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_12", x: 785,  y: 720, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_13", x: 923,  y: 720, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_14", x: 1061, y: 720, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_15", x: 1307, y: 598, r: 22, type: "hearth", tint: "gold", indoor: true },
        { id: "dh_cot_16", x: 94,   y: 598, r: 22, type: "hearth", tint: "gold", indoor: true }
    ]
}
