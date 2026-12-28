import QtQuick

// Village 4 (Kragdûr Hold) — Declarative lighting profile powered by BaseLightingOverlay.
// Now inherits full feature parity: progressive dusk lamplighting, sleeping dimming, cloud shadows,
// golden-hour building shadows, morning fjord mist, fireflies, night owl, and weekend festival lanterns.
BaseLightingOverlay {
    biomeId: "kragdur"
    watchX: 724
    watchY: 224
    enableLampMoths: true
    enableShootingStars: true

    pierReflection: ({ x: 704, yStart: 766 })
    mistConfig: ({ xMin: 560, xSpan: 440, yBase: 748, yStep: 18, color: "178, 210, 232" })
    owlConfig: ({ stroke: "rgba(202, 220, 242, 0.56)", fill: "rgba(218, 232, 248, 0.70)", period: 46.0, baseY: 112 })

    shadowCasters: [
        { x: 336,  y: 426, h: 78 },
        { x: 534,  y: 612, h: 86 },
        { x: 1212, y: 426, h: 74 },
        { x: 1412, y: 426, h: 70 }
    ]

    fireflySpots: [
        { x: 642, y: 314 }, { x: 866, y: 316 }, { x: 722, y: 540 },
        { x: 806, y: 540 }, { x: 452, y: 728 }, { x: 1026, y: 728 },
        { x: 960, y: 378 }, { x: 688, y: 762 }, { x: 882, y: 762 },
        { x: 1340, y: 560 }, { x: 210, y: 690 }, { x: 520, y: 790 }
    ]

    festivalStrings: [
        { x0: 376, y0: 424, x1: 562, y1: 424, sag: 8, count: 5 },
        { x0: 426, y0: 606, x1: 562, y1: 606, sag: 7, count: 4 },
        { x0: 724, y0: 424, x1: 806, y1: 424, sag: 6, count: 3 },
        { x0: 704, y0: 750, x1: 888, y1: 750, sag: 8, count: 5 },
        { x0: 1038, y0: 424, x1: 1236, y1: 424, sag: 8, count: 5 }
    ]

    festivalStyles: [
        { halo: "rgba(255, 168, 62, ",  outer: "#c45c1e", mid: "#f29b38", core: "#fff2c2", tassel: "#a83428" },
        { halo: "rgba(96, 232, 248, ",  outer: "#2e8ea8", mid: "#70def2", core: "#f2ffff", tassel: "#d4af54" }
    ]

    lightSources: [
        // Underground Mountain Interior Emitters
        { id: "m_nw_1",   x: 28,   y: 36,  r: 36, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_nw_2",   x: 104,  y: 36,  r: 38, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_nw_3",   x: 172,  y: 36,  r: 36, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_nw_4",   x: 56,   y: 176, r: 30, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_nw_brz", x: 58,   y: 214, r: 44, type: "hearth",  tint: "forge",  mineOnly: true },
        { id: "m_nw_5",   x: 52,   y: 244, r: 34, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_nw_6",   x: 48,   y: 266, r: 30, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_w_1",    x: 235,  y: 35,  r: 42, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_w_2",    x: 307,  y: 35,  r: 42, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_w_3",    x: 391,  y: 35,  r: 42, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_w_4",    x: 469,  y: 35,  r: 42, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_w_5",    x: 541,  y: 35,  r: 42, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_w_brz",  x: 446,  y: 154, r: 46, type: "hearth",  tint: "forge",  mineOnly: true },
        { id: "m_h_1",    x: 642,  y: 33,  r: 38, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_h_2",    x: 694,  y: 33,  r: 38, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_h_3",    x: 754,  y: 33,  r: 38, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_h_4",    x: 792,  y: 33,  r: 38, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_h_bl",   x: 702,  y: 114, r: 48, type: "hearth",  tint: "forge",  mineOnly: true },
        { id: "m_h_br",   x: 746,  y: 114, r: 48, type: "hearth",  tint: "forge",  mineOnly: true },
        { id: "m_br_l",   x: 812,  y: 84,  r: 30, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_br_r",   x: 900,  y: 84,  r: 30, type: "lamp",    tint: "gold",   mineOnly: true },
        { id: "m_e_brz",  x: 1272, y: 152, r: 44, type: "hearth",  tint: "forge",  mineOnly: true },
        { id: "m_c_1",    x: 970,  y: 54,  r: 56, type: "crystal", tint: "cyan",   mineOnly: true },
        { id: "m_c_2",    x: 1044, y: 52,  r: 54, type: "crystal", tint: "cyan",   mineOnly: true },
        { id: "m_c_3",    x: 1134, y: 54,  r: 56, type: "crystal", tint: "violet", mineOnly: true },
        { id: "m_c_4",    x: 1214, y: 56,  r: 52, type: "crystal", tint: "cyan",   mineOnly: true },
        { id: "m_c_5",    x: 1308, y: 54,  r: 58, type: "crystal", tint: "violet", mineOnly: true },
        { id: "m_c_6",    x: 1396, y: 54,  r: 54, type: "crystal", tint: "cyan",   mineOnly: true },
        { id: "m_c_7",    x: 1468, y: 60,  r: 54, type: "crystal", tint: "violet", mineOnly: true },
        { id: "m_c_8",    x: 992,  y: 134, r: 52, type: "crystal", tint: "cyan",   mineOnly: true },
        { id: "m_c_9",    x: 1108, y: 142, r: 52, type: "crystal", tint: "violet", mineOnly: true },
        { id: "m_c_10",   x: 1178, y: 118, r: 48, type: "crystal", tint: "cyan",   mineOnly: true },
        { id: "m_c_11",   x: 1352, y: 124, r: 50, type: "crystal", tint: "violet", mineOnly: true },
        { id: "m_c_12",   x: 1476, y: 134, r: 52, type: "crystal", tint: "cyan",   mineOnly: true },
        { id: "m_c_13",   x: 1426, y: 186, r: 54, type: "crystal", tint: "violet", mineOnly: true },
        { id: "m_c_14",   x: 1478, y: 232, r: 52, type: "crystal", tint: "violet", mineOnly: true },
        { id: "m_c_15",   x: 1494, y: 294, r: 50, type: "crystal", tint: "cyan",   mineOnly: true },

        // Mine Portals, Brazier & Pier
        { id: "kr_nw_braz",  x: 142,  y: 218, r: 36, type: "hearth",  tint: "forge" },
        { id: "kr_adit_1",   x: 254,  y: 176, r: 26, type: "lamp",    tint: "gold",   surfaceOnly: true, alwaysLit: true },
        { id: "kr_adit_2",   x: 336,  y: 176, r: 26, type: "lamp",    tint: "gold",   surfaceOnly: true, alwaysLit: true },
        { id: "kr_vault_l",  x: 684,  y: 188, r: 24, type: "lamp",    tint: "gold",   alwaysLit: true },
        { id: "kr_vault_r",  x: 764,  y: 188, r: 24, type: "lamp",    tint: "gold",   alwaysLit: true },
        { id: "kr_crys_1",   x: 1184, y: 180, r: 38, type: "crystal", tint: "cyan",   surfaceOnly: true },
        { id: "kr_crys_2",   x: 1318, y: 190, r: 40, type: "crystal", tint: "violet", surfaceOnly: true },
        { id: "kr_plaza_br", x: 478,  y: 362, r: 46, type: "hearth",  tint: "forge" },
        { id: "kr_plz_nw",   x: 396,  y: 308, r: 26, type: "hearth",  tint: "forge" },
        { id: "kr_plz_ne",   x: 540,  y: 308, r: 26, type: "hearth",  tint: "forge" },
        { id: "kr_plz_sw",   x: 396,  y: 404, r: 26, type: "hearth",  tint: "forge" },
        { id: "kr_plz_se",   x: 540,  y: 404, r: 26, type: "hearth",  tint: "forge" },
        { id: "kr_pier_1",   x: 704,  y: 750, r: 30, type: "lamp",    tint: "gold",   alwaysLit: true },
        { id: "kr_pier_2",   x: 836,  y: 706, r: 26, type: "lamp",    tint: "gold",   alwaysLit: true },
        { id: "kr_pier_sw",  x: 704,  y: 798, r: 28, type: "lamp",    tint: "gold",   alwaysLit: true },
        { id: "kr_pier_se",  x: 888,  y: 798, r: 28, type: "lamp",    tint: "gold",   alwaysLit: true },
        { id: "kr_fnd_door", x: 336,  y: 390, r: 28, type: "hearth",  tint: "forge",  alwaysLit: true },

        // Street Brass Lanterns (eligible for progressive dusk lamplighting!)
        { id: "kl_1",  x: 140,  y: 246, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_2",  x: 376,  y: 246, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_3",  x: 562,  y: 246, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_4",  x: 724,  y: 246, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_5",  x: 960,  y: 246, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_6",  x: 1120, y: 246, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_7",  x: 1236, y: 246, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_8",  x: 140,  y: 424, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_9",  x: 376,  y: 424, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_10", x: 562,  y: 424, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_11", x: 724,  y: 424, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_12", x: 806,  y: 424, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_13", x: 1038, y: 424, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_14", x: 1236, y: 424, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_15", x: 140,  y: 606, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_16", x: 426,  y: 606, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_17", x: 562,  y: 606, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_18", x: 724,  y: 606, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_19", x: 806,  y: 606, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_20", x: 1038, y: 606, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_21", x: 1236, y: 606, r: 26, type: "lamp", tint: "gold" },
        { id: "kl_22", x: 170,  y: 732, r: 24, type: "lamp", tint: "gold" },
        { id: "kl_23", x: 426,  y: 732, r: 20, type: "lamp", tint: "gold" },
        { id: "kl_24", x: 1038, y: 732, r: 20, type: "lamp", tint: "gold" },

        // Indoor Forge, Bakery, Guild, Assay & Tavern Hearths
        { id: "foundry_hearth", x: 252,  y: 352, r: 42, type: "hearth",  tint: "forge", indoor: true },
        { id: "bakery_hearth",  x: 865,  y: 360, r: 28, type: "hearth",  tint: "forge", indoor: true },
        { id: "council_hearth", x: 1137, y: 340, r: 30, type: "hearth",  tint: "gold",  indoor: true },
        { id: "assay_crystal",  x: 1340, y: 340, r: 28, type: "crystal", tint: "cyan",  indoor: true },
        { id: "mead_hearth_w",  x: 352,  y: 502, r: 44, type: "hearth",  tint: "forge", indoor: true },
        { id: "mead_hearth_e",  x: 479,  y: 502, r: 38, type: "hearth",  tint: "forge", indoor: true },
        { id: "masonry_hearth", x: 1370, y: 682, r: 22, type: "hearth",  tint: "gold",  indoor: true },

        // 12 Stone Cottage Hearths (auto-dimmed when residents sleep)
        { id: "cot_1",  x: 245,  y: 678, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_2",  x: 92,   y: 554, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_3",  x: 977,  y: 548, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_4",  x: 641,  y: 548, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_5",  x: 859,  y: 548, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_6",  x: 1119, y: 548, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_7",  x: 1114, y: 778, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_8",  x: 362,  y: 678, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_9",  x: 365,  y: 778, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_10", x: 1115, y: 678, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_11", x: 1245, y: 678, r: 20, type: "hearth", tint: "gold", indoor: true },
        { id: "cot_12", x: 1245, y: 778, r: 20, type: "hearth", tint: "gold", indoor: true }
    ]
}
