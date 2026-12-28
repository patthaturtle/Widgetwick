.pragma library

// Single source of truth for asset resolution, canonical scaling, and the 7 Widgetwick realms.
var ASSET_ROOT = "file:///home/turtyl/Village/app/assets/";
var ADDON_ROOT = "file:///home/turtyl/Village/app/addons/";

function assetUrl(relPath) {
    if (!relPath) return "";
    if (relPath.indexOf("file://") === 0 || relPath.indexOf("qrc:") === 0) return relPath;
    return ASSET_ROOT + relPath;
}

function addonUrl(relPath) {
    if (!relPath) return "";
    if (relPath.indexOf("file://") === 0 || relPath.indexOf("qrc:") === 0) return relPath;
    return ADDON_ROOT + relPath;
}

// Canonical world & pixel-art rendering constants shared across all 7 villages
var WORLD_W = 1536.0;
var WORLD_H = 864.0;
var SOUTH_EXT_H = 256.0;
var VIEW_W = 960.0;
var VIEW_H = 540.0;

// Unified texel scale: 16x20 character sprites render at 1.25x (20x25 px) across EVERY village!
var VILLAGER_SCALE = 1.25;
var WEREWOLF_SCALE = 1.25;

// Cohesive per-biome day/night lighting profiles (shared curve in VillageSimEngine.js)
var LIGHTING_PROFILES = {
    main: {
        dawnRgb: [22, 26, 52],
        sunsetRgb: [225, 115, 35],
        eveningRgb: [14, 18, 44],
        midnightRgb: [9, 14, 36],
        eveningAlpha: 0.54,
        midnightAlpha: 0.65,
        enableMidnightFlickers: true,
        enableHearthEmbers: true
    },
    elven: {
        dawnRgb: [22, 30, 56],
        sunsetRgb: [228, 124, 42],
        eveningRgb: [14, 20, 48],
        midnightRgb: [10, 16, 40],
        eveningAlpha: 0.52,
        midnightAlpha: 0.62,
        enableMidnightFlickers: true,
        enableHearthEmbers: true
    },
    undercanopy: {
        dawnRgb: [18, 28, 48],
        sunsetRgb: [216, 118, 38],
        eveningRgb: [12, 20, 42],
        midnightRgb: [8, 15, 34],
        eveningAlpha: 0.54,
        midnightAlpha: 0.64,
        enableMidnightFlickers: true,
        enableHearthEmbers: true
    },
    kragdur: {
        dawnRgb: [18, 24, 48],
        sunsetRgb: [224, 118, 38],
        eveningRgb: [12, 18, 42],
        midnightRgb: [8, 14, 36],
        eveningAlpha: 0.54,
        midnightAlpha: 0.64,
        enableMidnightFlickers: true,
        enableHearthEmbers: true
    },
    duskhollow: {
        dawnRgb: [20, 26, 52],
        sunsetRgb: [224, 118, 38],
        eveningRgb: [12, 18, 44],
        midnightRgb: [10, 20, 48],
        eveningAlpha: 0.54,
        midnightAlpha: 0.64,
        enableMidnightFlickers: true,
        enableHearthEmbers: true
    },
    vilewick: {
        dawnRgb: [20, 22, 26],
        sunsetRgb: [46, 38, 30],
        eveningRgb: [16, 18, 22],
        midnightRgb: [10, 12, 16],
        eveningAlpha: 0.46,
        midnightAlpha: 0.56,
        enableMidnightFlickers: true,
        enableHearthEmbers: true
    },
    mrglmire: {
        dawnRgb: [16, 34, 48],
        sunsetRgb: [232, 120, 46],
        eveningRgb: [10, 26, 44],
        midnightRgb: [6, 18, 34],
        eveningAlpha: 0.50,
        midnightAlpha: 0.62,
        enableMidnightFlickers: true,
        enableHearthEmbers: true
    }
};

// Unified 5-option basic camera presets shared across all villages
var BASIC_DISTRICTS = [
    { label: "TL",  icon: "↖", cx: 0,   cy: 0,   all: false },
    { label: "TR",  icon: "↗", cx: 576, cy: 0,   all: false },
    { label: "BL",  icon: "↙", cx: 0,   cy: 324, all: false },
    { label: "BR",  icon: "↘", cx: 576, cy: 324, all: false },
    { label: "All", icon: "⊞", cx: 0,   cy: 0,   all: true  }
];

// Declarative village registry consumed by VillageWidget, BaseVillageScene, and modals
var REALMS = [
    {
        id: "main",
        label: "Widgetwick",
        windowTitle: "Widgetwick",
        modalTitle: "Villagers",
        assetPrefix: "village",
        southExtOverlap: 64,
        defaultCamera: { cx: 0, cy: 0 },
        hasMineCutaway: false,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 256, y: 200 },
        courierEntry: { x: 616, y: 868 },
        courierPost: { x: 246, y: 204 },
        courierTitle: "Herald",
        skyPrefix: "",
        marketLead: "Heard from the guild ledger — ",
        courierSprite: "villager_ragnar.png",
        courierFrameW: 16,
        courierFrameH: 20,
        marketBoardSpot: { x: 326, y: 256, w: 24, h: 27, useExistingProp: true, style: "main" },
        districts: [
            { label: "Tavern", icon: "↖", cx: 0,   cy: 0,   all: false },
            { label: "Woods",  icon: "↗", cx: 576, cy: 0,   all: false },
            { label: "Farms",  icon: "↙", cx: 0,   cy: 324, all: false },
            { label: "Tower",  icon: "↘", cx: 576, cy: 324, all: false },
            { label: "All",    icon: "⊞", cx: 0,   cy: 0,   all: true  }
        ],
        districtZones: [
            { name: "Lakeside Tavern & Pier",     x1: 0,    y1: 0,   x2: 400,  y2: 200 },
            { name: "Market Plaza & Forge",       x1: 160,  y1: 180, x2: 540,  y2: 440 },
            { name: "Herbalist & Schoolhouse",    x1: 0,    y1: 180, x2: 260,  y2: 460 },
            { name: "Carpenter's Mill & River",   x1: 520,  y1: 0,   x2: 940,  y2: 360 },
            { name: "Outskirt Stables & Woods",   x1: 940,  y1: 0,   x2: 1536, y2: 440 },
            { name: "Shepherd's Meadow & Bakery", x1: 0,    y1: 440, x2: 560,  y2: 864 },
            { name: "Orchard & Windmill Farms",   x1: 560,  y1: 440, x2: 1240, y2: 864 },
            { name: "Wizard's Tower & Kiln",      x1: 1240, y1: 440, x2: 1536, y2: 864 }
        ]
    },
    {
        id: "elven",
        label: "Imladris",
        windowTitle: "Imladris Glade",
        modalTitle: "Imladris Elves",
        assetPrefix: "elven",
        southExtOverlap: 64,
        defaultCamera: { cx: 320, cy: 130 },
        hasMineCutaway: false,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 760, y: 492 },
        courierEntry: { x: 626, y: -8 },
        courierPost: { x: 845, y: 505 },
        courierTitle: "Silver Runner",
        skyPrefix: "Elen síla — ",
        marketLead: "Word from the silver-trade scrolls — ",
        courierSprite: "elven_caelumir.png",
        courierFrameW: 16,
        courierFrameH: 20,
        marketBoardSpot: { x: 886, y: 472, style: "elven" },
        districts: [
            { label: "Falls",   icon: "↖", cx: 0,   cy: 0,   all: false },
            { label: "Mirror",  icon: "↗", cx: 576, cy: 0,   all: false },
            { label: "Lagoon",  icon: "↙", cx: 0,   cy: 324, all: false },
            { label: "Orchard", icon: "↘", cx: 576, cy: 324, all: false },
            { label: "All",     icon: "⊞", cx: 0,   cy: 0,   all: true  }
        ],
        districtZones: [
            { name: "House of Healing & West Falls",  x1: 0,    y1: 0,   x2: 580,  y2: 310 },
            { name: "Silver-Forge & Paddock",         x1: 0,    y1: 310, x2: 600,  y2: 510 },
            { name: "Lembas Bakery & Ranger Glade",   x1: 0,    y1: 510, x2: 580,  y2: 864 },
            { name: "Swan Lagoon",                    x1: 580,  y1: 580, x2: 870,  y2: 864 },
            { name: "Sacred Mirror Pool & Lore Hall", x1: 760,  y1: 0,   x2: 1536, y2: 290 },
            { name: "Grand Hall & Council Ring",      x1: 600,  y1: 280, x2: 1010, y2: 580 },
            { name: "Song-Shell & Star-Silk Yard",    x1: 1010, y1: 290, x2: 1536, y2: 630 },
            { name: "Golden Orchard & Conservatory",  x1: 870,  y1: 630, x2: 1536, y2: 864 }
        ]
    },
    {
        id: "undercanopy",
        label: "Canopy",
        windowTitle: "The Under-Canopy",
        modalTitle: "Under-Canopy Folk",
        assetPrefix: "undercanopy",
        southExtOverlap: 64,
        defaultCamera: { cx: 288, cy: 120 },
        hasMineCutaway: false,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 768, y: 465 },
        courierEntry: { x: 805, y: -8 },
        courierPost: { x: 768, y: 392 },
        courierTitle: "Spore-Post Courier",
        skyPrefix: "By the root-beams! ",
        marketLead: "Button-exchange runners report ",
        courierSprite: "mycelin_glimmer.png",
        courierFrameW: 16,
        courierFrameH: 20,
        marketBoardSpot: { x: 724, y: 374, style: "undercanopy" },
        districts: [
            { label: "Spores", icon: "↖", cx: 0,   cy: 0,   all: false },
            { label: "Kettle", icon: "↗", cx: 576, cy: 0,   all: false },
            { label: "Forge",  icon: "↙", cx: 0,   cy: 324, all: false },
            { label: "Dock",   icon: "↘", cx: 576, cy: 324, all: false },
            { label: "All",    icon: "⊞", cx: 0,   cy: 0,   all: true  }
        ],
        districtZones: [
            { name: "Mycelin Spore Grove",              x1: 0,    y1: 0,   x2: 660,  y2: 460 },
            { name: "Great Kettle Crossroads",          x1: 660,  y1: 160, x2: 960,  y2: 560 },
            { name: "Meowstead Canteen & Bell Parlour", x1: 960,  y1: 0,   x2: 1536, y2: 480 },
            { name: "Scrapwick Waterwheel Forge",       x1: 0,    y1: 460, x2: 640,  y2: 670 },
            { name: "Shiny Button Bazaar",              x1: 0,    y1: 670, x2: 660,  y2: 864 },
            { name: "Angler's Lily-Pad Creek",          x1: 660,  y1: 560, x2: 1150, y2: 864 },
            { name: "Berry Greenhouse",                 x1: 1150, y1: 480, x2: 1536, y2: 864 }
        ]
    },
    {
        id: "duskhollow",
        label: "Duskhollow",
        windowTitle: "Duskhollow Village",
        modalTitle: "Duskhollow Pack",
        assetPrefix: "duskhollow",
        southExtOverlap: 64,
        defaultCamera: { cx: 168, cy: 132 },
        hasMineCutaway: false,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 274, y: 292 },
        courierEntry: { x: 1544, y: 436 },
        courierPost: { x: 274, y: 298 },
        courierTitle: "Moon-Bell Runner",
        skyPrefix: "Look past the gorge — ",
        marketLead: "Night-market tallies show ",
        courierSprite: "dusk_alder_human.png",
        courierFrameW: 16,
        courierFrameH: 20,
        marketBoardSpot: { x: 344, y: 266, style: "duskhollow" },
        districts: [
            { label: "Plaza",  icon: "↖", cx: 0,   cy: 0,   all: false },
            { label: "Pier",   icon: "↗", cx: 576, cy: 0,   all: false },
            { label: "Tavern", icon: "↙", cx: 0,   cy: 324, all: false },
            { label: "Ring",   icon: "↘", cx: 576, cy: 324, all: false },
            { label: "All",    icon: "⊞", cx: 0,   cy: 0,   all: true  }
        ]
    },
    {
        id: "kragdur",
        label: "Kragdûr",
        windowTitle: "Kragdûr Mining Village",
        modalTitle: "Kragdûr Hold",
        assetPrefix: "kragdur",
        southExtOverlap: 64,
        defaultCamera: { cx: 280, cy: 80 },
        hasMineCutaway: true,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 482, y: 384 },
        courierEntry: { x: 760, y: 740 },
        courierPost: { x: 478, y: 382 },
        courierTitle: "Hold Messenger",
        skyPrefix: "Aye, ",
        marketLead: "Aye, the Hold ledger shows ",
        courierSprite: "krag_borik.png",
        courierFrameW: 16,
        courierFrameH: 20,
        marketBoardSpot: { x: 544, y: 366, style: "kragdur" },
        districts: [
            { label: "Foundry",  icon: "↖", cx: 0,   cy: 0,   all: false },
            { label: "Crystals", icon: "↗", cx: 576, cy: 0,   all: false },
            { label: "MeadHall", icon: "↙", cx: 0,   cy: 324, all: false },
            { label: "OrePier",  icon: "↘", cx: 576, cy: 324, all: false },
            { label: "All",      icon: "⊞", cx: 0,   cy: 0,   all: true  }
        ]
    },
    {
        id: "vilewick",
        label: "Vilewick",
        windowTitle: "Vilewick — The Under-Lair",
        modalTitle: "Vilewick Minions",
        assetPrefix: "vilewick",
        isUnderground: true,
        defaultCamera: { cx: 288, cy: 96 },
        hasMineCutaway: false,
        possessTargetId: "malkor",
        vagrantSpawn: { x: 700, y: 336 },
        courierEntry: { x: 752, y: 840 },
        courierPost: { x: 760, y: 404 },
        courierTitle: "Lair Dispatch Imp",
        skyPrefix: "By Malkor's horns — ",
        marketLead: "Evil HR's vault ticker says ",
        courierSprite: "vile_pips.png",
        courierFrameW: 16,
        courierFrameH: 20,
        marketBoardSpot: { x: 804, y: 392, style: "vilewick" },
        districts: [
            { label: "Labs",    icon: "↖", cx: 0,   cy: 0,   all: false },
            { label: "Vault",   icon: "↗", cx: 576, cy: 0,   all: false },
            { label: "Canteen", icon: "↙", cx: 0,   cy: 324, all: false },
            { label: "Slimes",  icon: "↘", cx: 576, cy: 324, all: false },
            { label: "All",     icon: "⊞", cx: 0,   cy: 0,   all: true  }
        ]
    },
    {
        id: "mrglmire",
        label: "Mrglmire",
        windowTitle: "Mrglmire Cove",
        modalTitle: "Mrglmire Tribes",
        assetPrefix: "mrglmire",
        defaultCamera: { cx: 496, cy: 204 },
        hasMineCutaway: false,
        possessTargetId: "rrlglug",
        vagrantSpawn: { x: 752, y: 444 },
        courierEntry: { x: 1504, y: 516 },
        courierPost: { x: 808, y: 438 },
        courierTitle: "Tide-Fin Runner",
        skyPrefix: "Mrrgl! ",
        marketLead: "Mrrgl! Clam-market runners say ",
        courierSprite: "mrgl_tidefin.png",
        courierFrameW: 24,
        courierFrameH: 24,
        marketBoardSpot: { x: 742, y: 440, style: "mrglmire" },
        districts: [
            { label: "Nursery",   icon: "↖", cx: 0,   cy: 0,   all: false },
            { label: "Bazaar",    icon: "↗", cx: 576, cy: 0,   all: false },
            { label: "Longhouse", icon: "↙", cx: 0,   cy: 324, all: false },
            { label: "Wreck",     icon: "↘", cx: 576, cy: 324, all: false },
            { label: "All",       icon: "⊞", cx: 0,   cy: 0,   all: true  }
        ]
    }
];

function getRealm(id) {
    for (var i = 0; i < REALMS.length; i++) {
        if (REALMS[i].id === id) return REALMS[i];
    }
    return REALMS[0];
}

function isValidRealm(id) {
    for (var i = 0; i < REALMS.length; i++) {
        if (REALMS[i].id === id) return true;
    }
    return false;
}

function getLightingProfile(id) {
    return LIGHTING_PROFILES[id] || LIGHTING_PROFILES.main;
}
