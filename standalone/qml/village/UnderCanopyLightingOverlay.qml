import QtQuick

// Village 3 (The Under-Canopy) — Declarative lighting profile powered by BaseLightingOverlay.
BaseLightingOverlay {
    biomeId: "undercanopy"
    watchX: 768
    watchY: 465

    mistConfig: ({ xMin: 180, xSpan: 1140, yBase: 515, yStep: 36, color: "182, 228, 228" })
    owlConfig: ({ stroke: "rgba(24, 30, 38, 0.72)", fill: "rgba(32, 38, 48, 0.80)", period: 48.0, baseY: 130 })
    enableLampMoths: true
    enableShootingStars: true
    pierReflection: ({ x: 1070, yStart: 622 })

    shadowCasters: [
        { x: 1152, y: 274, h: 74 },
        { x: 492,  y: 626, h: 68 },
        { x: 242,  y: 266, h: 62 },
        { x: 1266, y: 766, h: 62 },
        { x: 805,  y: 281, h: 72 },
        { x: 415,  y: 748, h: 66 },
        { x: 1225, y: 735, h: 64 }
    ]

    fireflySpots: [
        { x: 240,  y: 310 }, { x: 416, y: 344 }, { x: 520,  y: 488 },
        { x: 960,  y: 520 }, { x: 1120, y: 650 }, { x: 1320, y: 540 },
        { x: 350,  y: 710 }, { x: 840,  y: 680 }, { x: 1070, y: 622 },
        { x: 633,  y: 787 }, { x: 340,  y: 356 }, { x: 1225, y: 735 },
        { x: 900,  y: 260 }, { x: 572,  y: 432 }
    ]

    festivalStrings: [
        { x0: 660, y0: 402, x1: 768, y1: 382, sag: 7, count: 4 },
        { x0: 768, y0: 382, x1: 878, y1: 402, sag: 7, count: 4 },
        { x0: 686, y0: 556, x1: 850, y1: 556, sag: 8, count: 5 },
        { x0: 270, y0: 276, x1: 455, y1: 262, sag: 8, count: 4 },
        { x0: 878, y0: 402, x1: 1020, y1: 284, sag: 9, count: 5 }
    ]

    festivalStyles: [
        { halo: "rgba(128, 246, 246, ", outer: "#38a6aa", mid: "#8cf6f6", core: "#ffffff" },
        { halo: "rgba(255, 212, 98, ",  outer: "#c47e24", mid: "#f6c24a", core: "#fff9d4" }
    ]

    lightSources: [
        { id: "kettle_fire", x: 768,  y: 458, r: 30, type: "hearth", col: "255, 194, 88",  indoor: false, isFire: true,  flicker: 0.04 },
        { id: "gate_w",      x: 764,  y: 106, r: 19, type: "lamp",   col: "130, 242, 246", indoor: false, isFire: false, flicker: 0.01 },
        { id: "gate_e",      x: 846,  y: 106, r: 19, type: "lamp",   col: "255, 224, 128", indoor: false, isFire: false, flicker: 0.02 },
        { id: "nw_1",        x: 270,  y: 276, r: 19, type: "lamp",   col: "130, 242, 246", indoor: false, isFire: false, flicker: 0.01 },
        { id: "nw_2",        x: 455,  y: 262, r: 19, type: "lamp",   col: "130, 242, 246", indoor: false, isFire: false, flicker: 0.01 },
        { id: "nw_3",        x: 340,  y: 356, r: 22, type: "lamp",   col: "126, 244, 232", indoor: false, isFire: false, flicker: 0.01 },
        { id: "nw_4",        x: 300,  y: 432, r: 18, type: "lamp",   col: "130, 242, 246", indoor: false, isFire: false, flicker: 0.01 },
        { id: "nw_5",        x: 660,  y: 402, r: 19, type: "lamp",   col: "130, 242, 246", indoor: false, isFire: false, flicker: 0.01 },
        { id: "ne_1",        x: 878,  y: 402, r: 19, type: "lamp",   col: "255, 224, 128", indoor: false, isFire: false, flicker: 0.02 },
        { id: "ne_2",        x: 1020, y: 284, r: 19, type: "lamp",   col: "255, 224, 128", indoor: false, isFire: false, flicker: 0.02 },
        { id: "ne_3",        x: 1245, y: 272, r: 19, type: "lamp",   col: "255, 224, 128", indoor: false, isFire: false, flicker: 0.02 },
        { id: "ne_4",        x: 1252, y: 438, r: 19, type: "lamp",   col: "255, 224, 128", indoor: false, isFire: false, flicker: 0.02 },
        { id: "sw_1",        x: 338,  y: 626, r: 19, type: "lamp",   col: "255, 218, 118", indoor: false, isFire: false, flicker: 0.02 },
        { id: "sw_2",        x: 534,  y: 610, r: 19, type: "lamp",   col: "255, 218, 118", indoor: false, isFire: false, flicker: 0.02 },
        { id: "sw_3",        x: 288,  y: 772, r: 19, type: "lamp",   col: "255, 218, 118", indoor: false, isFire: false, flicker: 0.02 },
        { id: "se_1",        x: 1042, y: 652, r: 19, type: "lamp",   col: "130, 242, 246", indoor: false, isFire: false, flicker: 0.01 },
        { id: "se_2",        x: 1152, y: 756, r: 19, type: "lamp",   col: "130, 242, 246", indoor: false, isFire: false, flicker: 0.01 },
        { id: "plaza_s",     x: 768,  y: 556, r: 19, type: "lamp",   col: "255, 224, 128", indoor: false, isFire: false, flicker: 0.02 },
        { id: "fairy_ring",  x: 476,  y: 342, r: 24, type: "lantern",col: "118, 246, 248", indoor: false, isFire: false, flicker: 0.01 },
        { id: "forge_fire",  x: 445,  y: 582, r: 30, type: "fire",   col: "255, 168, 72",  indoor: false, isFire: true,  flicker: 0.05 },
        { id: "grill_fire",  x: 415,  y: 740, r: 24, type: "fire",   col: "255, 182, 84",  indoor: false, isFire: true,  flicker: 0.04 },
        { id: "pav_door",    x: 805,  y: 274, r: 22, type: "door",   col: "255, 218, 128", indoor: false, isFire: false, flicker: 0.02 },
        { id: "mine_lamp_w", x: 560,  y: 790, r: 20, type: "lantern",col: "130, 242, 246", indoor: false, isFire: false, flicker: 0.01 },
        { id: "mine_lamp_e", x: 633,  y: 787, r: 24, type: "lantern",col: "118, 246, 248", indoor: false, isFire: false, flicker: 0.02 },
        { id: "dock_lamp",   x: 1070, y: 622, r: 22, type: "lantern",col: "255, 224, 128", indoor: false, isFire: false, flicker: 0.02 },
        { id: "stall_jam",   x: 592,  y: 368, r: 16, type: "candle", col: "255, 214, 118", indoor: false, isFire: false, flicker: 0.02 },
        { id: "stall_skew",  x: 928,  y: 344, r: 16, type: "candle", col: "255, 214, 118", indoor: false, isFire: false, flicker: 0.02 },
        { id: "stall_btn",   x: 686,  y: 578, r: 16, type: "candle", col: "130, 242, 246", indoor: false, isFire: false, flicker: 0.02 },
        { id: "stall_jam",   x: 592,  y: 368, r: 17, type: "lantern",col: "136, 244, 246", indoor: false, isFire: false, flicker: 0.01 },
        { id: "stall_skw",   x: 928,  y: 344, r: 17, type: "lantern",col: "255, 214, 118", indoor: false, isFire: false, flicker: 0.02 },
        { id: "stall_gob",   x: 686,  y: 578, r: 17, type: "lantern",col: "255, 210, 110", indoor: false, isFire: false, flicker: 0.02 },
        { id: "mine_cave",   x: 633,  y: 787, r: 18, type: "lantern",col: "255, 212, 112", indoor: false, isFire: false, flicker: 0.02 },

        // Indoor Hearths
        { id: "in_elder",    x: 215,  y: 225, r: 22, type: "hearth", col: "255, 216, 134", indoor: true, isFire: true,  flicker: 0.02 },
        { id: "in_apoth",    x: 400,  y: 210, r: 22, type: "lantern",col: "132, 242, 244", indoor: true, isFire: false, flicker: 0.01 },
        { id: "in_chef",     x: 575,  y: 225, r: 22, type: "hearth", col: "255, 206, 118", indoor: true, isFire: true,  flicker: 0.03 },
        { id: "in_cloudcap", x: 175,  y: 365, r: 21, type: "lantern",col: "132, 242, 244", indoor: true, isFire: false, flicker: 0.01 },
        { id: "in_canteen1", x: 1054, y: 230, r: 22, type: "hearth", col: "255, 204, 112", indoor: true, isFire: true,  flicker: 0.03 },
        { id: "in_canteen2", x: 1116, y: 230, r: 22, type: "lantern",col: "255, 214, 128", indoor: true, isFire: false, flicker: 0.01 },
        { id: "in_bell",     x: 1310, y: 220, r: 22, type: "lantern",col: "255, 218, 134", indoor: true, isFire: false, flicker: 0.01 },
        { id: "in_scout",    x: 1360, y: 380, r: 21, type: "lantern",col: "255, 216, 130", indoor: true, isFire: false, flicker: 0.01 },
        { id: "in_lodge",    x: 1135, y: 395, r: 22, type: "hearth", col: "255, 204, 114", indoor: true, isFire: true,  flicker: 0.03 },
        { id: "in_forge",    x: 445,  y: 582, r: 24, type: "hearth", col: "255, 174, 82",  indoor: true, isFire: true,  flicker: 0.04 },
        { id: "in_fizz",     x: 195,  y: 580, r: 22, type: "lantern",col: "118, 240, 158", indoor: true, isFire: false, flicker: 0.01 },
        { id: "in_bazaar",   x: 195,  y: 740, r: 22, type: "lantern",col: "255, 214, 122", indoor: true, isFire: false, flicker: 0.01 },
        { id: "in_skillet",  x: 415,  y: 740, r: 22, type: "hearth", col: "255, 198, 98",  indoor: true, isFire: true,  flicker: 0.03 },
        { id: "in_pav",      x: 805,  y: 225, r: 23, type: "lantern",col: "255, 222, 140", indoor: true, isFire: false, flicker: 0.01 },
        { id: "in_greenh",   x: 1225, y: 735, r: 22, type: "lantern",col: "136, 242, 220", indoor: true, isFire: false, flicker: 0.01 }
    ]
}
