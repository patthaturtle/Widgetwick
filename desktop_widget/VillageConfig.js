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
        midnightAlpha: 0.65
    },
    elven: {
        dawnRgb: [22, 30, 56],
        sunsetRgb: [228, 124, 42],
        eveningRgb: [14, 20, 48],
        midnightRgb: [10, 16, 40],
        eveningAlpha: 0.52,
        midnightAlpha: 0.62
    },
    undercanopy: {
        dawnRgb: [18, 28, 48],
        sunsetRgb: [216, 118, 38],
        eveningRgb: [12, 20, 42],
        midnightRgb: [8, 15, 34],
        eveningAlpha: 0.54,
        midnightAlpha: 0.64
    },
    kragdur: {
        dawnRgb: [18, 24, 48],
        sunsetRgb: [224, 118, 38],
        eveningRgb: [12, 18, 42],
        midnightRgb: [8, 14, 36],
        eveningAlpha: 0.54,
        midnightAlpha: 0.64
    },
    duskhollow: {
        dawnRgb: [20, 26, 52],
        sunsetRgb: [224, 118, 38],
        eveningRgb: [12, 18, 44],
        midnightRgb: [8, 14, 36],
        eveningAlpha: 0.54,
        midnightAlpha: 0.64
    },
    vilewick: {
        dawnRgb: [20, 22, 26],
        sunsetRgb: [46, 38, 30],
        eveningRgb: [16, 18, 22],
        midnightRgb: [10, 12, 16],
        eveningAlpha: 0.34,
        midnightAlpha: 0.44
    },
    mrglmire: {
        dawnRgb: [16, 34, 48],
        sunsetRgb: [232, 120, 46],
        eveningRgb: [10, 26, 44],
        midnightRgb: [6, 18, 34],
        eveningAlpha: 0.50,
        midnightAlpha: 0.62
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
        defaultCamera: { cx: 0, cy: 0 },
        hasMineCutaway: false,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 256, y: 200 },
        districts: BASIC_DISTRICTS
    },
    {
        id: "elven",
        label: "Imladris",
        windowTitle: "Imladris Glade",
        modalTitle: "Imladris Elves",
        assetPrefix: "elven",
        defaultCamera: { cx: 320, cy: 130 },
        hasMineCutaway: false,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 760, y: 492 },
        districts: BASIC_DISTRICTS
    },
    {
        id: "undercanopy",
        label: "Canopy",
        windowTitle: "The Under-Canopy",
        modalTitle: "Under-Canopy Folk",
        assetPrefix: "undercanopy",
        defaultCamera: { cx: 288, cy: 120 },
        hasMineCutaway: false,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 768, y: 465 },
        districts: BASIC_DISTRICTS
    },
    {
        id: "duskhollow",
        label: "Duskhollow",
        windowTitle: "Duskhollow Village",
        modalTitle: "Duskhollow Pack",
        assetPrefix: "duskhollow",
        defaultCamera: { cx: 168, cy: 132 },
        hasMineCutaway: false,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 274, y: 292 },
        districts: BASIC_DISTRICTS
    },
    {
        id: "kragdur",
        label: "Kragdûr",
        windowTitle: "Kragdûr Mining Village",
        modalTitle: "Kragdûr Hold",
        assetPrefix: "kragdur",
        defaultCamera: { cx: 280, cy: 80 },
        hasMineCutaway: true,
        possessTargetId: "vagrant",
        vagrantSpawn: { x: 482, y: 384 },
        districts: BASIC_DISTRICTS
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
        districts: BASIC_DISTRICTS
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
        districts: BASIC_DISTRICTS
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
