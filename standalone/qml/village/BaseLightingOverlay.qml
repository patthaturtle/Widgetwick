import QtQuick
import QtQuick.Effects
import "VillageConfig.js" as Config
import "VillageSimEngine.js" as SimEngine

// Unified Canvas day/night, atmospheric shadows, progressive dusk lamplighting,
// occupancy dimming, mist, fireflies, night owl, and weekend festival lantern rig
// shared across all 5 Widgetwick villages.
Item {
    id: root

    property string biomeId: "main"
    readonly property bool isUnderground: !!(Config.getRealm(biomeId).isUnderground)
    property bool simRunning: true
    property bool showRoofs: false
    property bool showMineInterior: false
    property bool isCloudy: false
    property bool isSnowing: false
    property bool watchActive: false
    property real watchX: 230
    property real watchY: 218
    property real moonFactor: 0.50
    property int currentHour: (new Date()).getHours()
    property int currentMinute: (new Date()).getMinutes()

    readonly property bool isWeekendFestival: SimEngine.isWeekendLanternFestival(root.currentHour)

    // Declarative biome lighting data (supplied by each village wrapper)
    property var lightSources: []
    property var shadowCasters: []
    property var fireflySpots: []
    property var mistConfig: null          // { xMin, xSpan, yBase, yStep, color }
    property var pierReflection: null      // { x, yStart }
    property var owlConfig: ({ stroke: "rgba(20, 22, 34, 0.72)", fill: "rgba(28, 30, 44, 0.80)", period: 48.0, baseY: 115 })
    property var festivalStrings: []
    property var festivalStyles: [
        { halo: "rgba(255, 178, 72, ",  outer: "#d86b2c", mid: "#f6a944", core: "#fff3c2", tassel: "#b83630" },
        { halo: "rgba(255, 214, 102, ", outer: "#c88a28", mid: "#f2c64e", core: "#fff9d8", tassel: "#c84238" }
    ]
    property bool enableMidnightFlickers: Config.getLightingProfile(biomeId).enableMidnightFlickers !== false
    property bool enableHearthEmbers: Config.getLightingProfile(biomeId).enableHearthEmbers !== false
    property bool enableLampMoths: false
    property bool enableShootingStars: false

    width: 1536
    height: 864
    readonly property bool hasActiveFires: !!(root.parent && root.parent.activeFireZones && root.parent.activeFireZones.length > 0)
    visible: root.ultraActive || root.isUnderground || root.isCloudy || root.lightIntensity > 0.005 || (root.lightingState && root.lightingState.ambientAlpha > 0.005) || root.hasActiveFires

    property real animTime: 0.0
    readonly property bool ecoActive: !!(root.parent && root.parent.ecoActive)
    readonly property string graphicsTier: (root.parent && root.parent.graphicsTier)
        ? root.parent.graphicsTier
        : (ecoActive ? "eco" : "normal")
    readonly property bool ultraActive: graphicsTier === "ultra"
    readonly property real renderScale: root.ultraActive ? 1.0 : 0.5
    onRenderScaleChanged: Qt.callLater(function() {
        canvas.requestPaint();
        if (bloomCanvas.visible) bloomCanvas.requestPaint();
    })
    property var litLampIds: ({})
    property bool progressiveDuskActive: false
    property var sleepingHouseIds: ({})
    property var midnightFlickerIds: ({})

    property var lightingState: SimEngine.computeLightingState(root.currentHour, root.currentMinute, root.biomeId)
    readonly property real lightIntensity: lightingState ? lightingState.lightIntensity : 0.0

    onShowRoofsChanged: { canvas.requestPaint(); if (bloomCanvas.visible) bloomCanvas.requestPaint(); }
    onShowMineInteriorChanged: { canvas.requestPaint(); if (bloomCanvas.visible) bloomCanvas.requestPaint(); }
    onSleepingHouseIdsChanged: { canvas.requestPaint(); if (bloomCanvas.visible) bloomCanvas.requestPaint(); }
    onIsCloudyChanged: canvas.requestPaint()
    onIsSnowingChanged: canvas.requestPaint()
    onBiomeIdChanged: {
        lightingState = SimEngine.computeLightingState(root.currentHour, root.currentMinute, root.biomeId);
        canvas.requestPaint();
        if (bloomCanvas.visible) bloomCanvas.requestPaint();
    }
    onCurrentHourChanged: {
        lightingState = SimEngine.computeLightingState(root.currentHour, root.currentMinute, root.biomeId);
        canvas.requestPaint();
        if (bloomCanvas.visible) bloomCanvas.requestPaint();
    }
    onCurrentMinuteChanged: {
        lightingState = SimEngine.computeLightingState(root.currentHour, root.currentMinute, root.biomeId);
        canvas.requestPaint();
        if (bloomCanvas.visible) bloomCanvas.requestPaint();
    }

    function getAllLightSources() {
        return root.lightSources || [];
    }

    function _sourceKey(src, idx) {
        return src.id ? src.id : ("src_" + idx);
    }

    function isSourceLit(src, idx) {
        if (!src) return false;
        if (root.showRoofs && src.indoor) return false;
        if (src.mineOnly && !root.showMineInterior) return false;
        if (src.surfaceOnly && root.showMineInterior) return false;
        if (src.type !== "lamp") return true;
        if (src.alwaysLit || src.mineOnly) return true;
        var key = _sourceKey(src, idx);
        if (root.litLampIds && root.litLampIds[key]) return true;
        if (!root.progressiveDuskActive) return true;
        return false;
    }

    function getOccupancyFactor(src, idx) {
        if (!src || !src.indoor) return 1.0;
        var key = _sourceKey(src, idx);
        if (root.sleepingHouseIds && root.sleepingHouseIds[key]) {
            if (root.enableMidnightFlickers && root.midnightFlickerIds && root.midnightFlickerIds[key]) {
                return 0.68;
            }
            return 0.24;
        }
        return 1.0;
    }

    function lightNearestLamp(lx, ly, maxDist) {
        var bestKey = "";
        var bestD = (maxDist !== undefined) ? maxDist : 90;
        var bestObj = null;
        var allSrc = root.getAllLightSources();
        for (var i = 0; i < allSrc.length; i++) {
            var s = allSrc[i];
            if (s.type !== "lamp" || s.mineOnly) continue;
            var d = Math.hypot(s.x - lx, s.y - ly);
            if (d < bestD) {
                bestD = d;
                bestKey = _sourceKey(s, i);
                bestObj = s;
            }
        }
        if (bestKey.length > 0) {
            var nextMap = {};
            for (var k in root.litLampIds) nextMap[k] = root.litLampIds[k];
            nextMap[bestKey] = true;
            root.litLampIds = nextMap;
            canvas.requestPaint();
        }
        return bestObj;
    }

    function lightAllLamps() {
        var nextMap = {};
        var allSrc = root.getAllLightSources();
        for (var i = 0; i < allSrc.length; i++) {
            var s = allSrc[i];
            if (s.type === "lamp") nextMap[_sourceKey(s, i)] = true;
        }
        root.litLampIds = nextMap;
        root.progressiveDuskActive = false;
        canvas.requestPaint();
    }

    function resetDuskLamps() {
        root.litLampIds = ({});
        root.progressiveDuskActive = true;
        canvas.requestPaint();
    }

    Timer {
        id: animTimer
        interval: root.ecoActive ? 520 : (root.ultraActive ? 90 : 260) // ~11 FPS ultra, ~3.8 FPS normal, ~1.9 FPS eco
        running: root.simRunning && (root.ultraActive || root.lightIntensity > 0.02 || root.isCloudy || (root.lightingState && root.lightingState.ambientAlpha > 0.005) || root.hasActiveFires)
        repeat: true
        onTriggered: {
            root.animTime += animTimer.interval / 1000.0;
            canvas.requestPaint();
            if (bloomCanvas.visible) bloomCanvas.requestPaint();
        }
    }

    // Midnight window flickers: occasionally a sleeping house lights a dim candle for ~20s
    Timer {
        id: midnightFlickerTimer
        interval: 22000
        running: root.simRunning && root.enableMidnightFlickers && root.lightIntensity > 0.55
        repeat: true
        onTriggered: {
            var keys = [];
            if (root.sleepingHouseIds) {
                for (var k in root.sleepingHouseIds) {
                    if (root.sleepingHouseIds[k]) keys.push(k);
                }
            }
            if (keys.length === 0 || Math.random() < 0.30) {
                root.midnightFlickerIds = ({});
            } else {
                var pick = keys[Math.floor(Math.random() * keys.length)];
                var next = {};
                next[pick] = true;
                root.midnightFlickerIds = next;
            }
            canvas.requestPaint();
        }
    }

    Canvas {
        id: canvas
        x: 0; y: 0
        width: Math.max(1, Math.round(root.width * root.renderScale))
        height: Math.max(1, Math.round(root.height * root.renderScale))
        scale: 1.0 / root.renderScale
        transformOrigin: Item.TopLeft
        renderTarget: Canvas.FramebufferObject
        renderStrategy: Canvas.Cooperative

        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()

        onPaint: {
            var ctx = getContext("2d");
            ctx.reset();
            ctx.clearRect(0, 0, width, height);
            if (root.renderScale !== 1.0) {
                ctx.scale(root.renderScale, root.renderScale);
            }

            var state = root.lightingState;
            var t = root.animTime;
            var totalM = root.currentHour * 60 + root.currentMinute;

            // 0. Unified Daytime Drifting Cloud Shadows (dark-only contrast — zero washout!)
            if (!root.isUnderground && (root.isCloudy || root.ultraActive) && root.currentHour >= 7 && root.currentHour < 18) {
                var cloudAlphaBase = root.isCloudy ? (root.ultraActive ? 0.13 : 0.11) : 0.085;
                var cloudCount = 5;
                ctx.globalCompositeOperation = "source-over";
                for (var ci = 0; ci < cloudCount; ci++) {
                    var cxC = ((ci * 340 + t * (10.5 + (ci % 2) * 4.0)) % 1920) - 210;
                    var cyC = 100 + (ci % 3) * 240 + Math.sin(t * 0.16 + ci) * 22;
                    var rC = root.ultraActive ? (165 + (ci % 3) * 28) : 155;
                    ctx.save();
                    ctx.translate(cxC, cyC);
                    ctx.scale(1.65, 0.56);
                    var cg1 = ctx.createRadialGradient(0, 0, 14, 0, 0, rC);
                    cg1.addColorStop(0.0, "rgba(18, 28, 44, " + cloudAlphaBase.toFixed(3) + ")");
                    cg1.addColorStop(0.5, "rgba(18, 28, 44, " + (cloudAlphaBase * 0.55).toFixed(3) + ")");
                    cg1.addColorStop(1.0, "rgba(18, 28, 44, 0.0)");
                    ctx.fillStyle = cg1;
                    ctx.fillRect(-rC - 5, -rC - 5, (rC + 5) * 2, (rC + 5) * 2);
                    ctx.restore();

                    ctx.save();
                    ctx.translate(cxC + 86, cyC - 22);
                    ctx.scale(1.5, 0.58);
                    var cg2 = ctx.createRadialGradient(0, 0, 10, 0, 0, 124);
                    cg2.addColorStop(0.0, "rgba(18, 28, 44, " + (cloudAlphaBase * 0.58).toFixed(3) + ")");
                    cg2.addColorStop(0.5, "rgba(18, 28, 44, " + (cloudAlphaBase * 0.28).toFixed(3) + ")");
                    cg2.addColorStop(1.0, "rgba(18, 28, 44, 0.0)");
                    ctx.fillStyle = cg2;
                    ctx.fillRect(-130, -130, 260, 260);
                    ctx.restore();
                }
            }

            // 0b. Ultra-only Narrow Accent Sunbeams (Morning 06:30–09:00, Golden Hour 16:30–18:15, Underground)
            // Disabled during bright midday (09:00–16:30) so daytime pixel art stays rich & crisp!
            if (root.ultraActive) {
                if (root.isUnderground) {
                    ctx.save();
                    for (var ui = 0; ui < 2; ui++) {
                        var ux = 340 + ui * 580 + Math.sin(t * 0.2 + ui * 1.7) * 12;
                        var uGrad = ctx.createLinearGradient(ux, 0, ux + 160, root.height * 0.72);
                        uGrad.addColorStop(0.0, "rgba(186, 218, 242, 0.06)");
                        uGrad.addColorStop(0.55, "rgba(154, 190, 224, 0.025)");
                        uGrad.addColorStop(1.0, "rgba(150, 185, 215, 0.0)");
                        ctx.fillStyle = uGrad;
                        ctx.beginPath();
                        ctx.moveTo(ux, 0);
                        ctx.lineTo(ux + 42, 0);
                        ctx.lineTo(ux + 160 + 96, root.height * 0.72);
                        ctx.lineTo(ux + 160, root.height * 0.72);
                        ctx.closePath();
                        ctx.fill();
                    }
                    ctx.restore();
                } else if (!root.isCloudy && ((totalM >= 390 && totalM < 540) || (totalM >= 990 && totalM < 1095))) {
                    var isGolden = totalM >= 990;
                    var beamPeak = isGolden
                        ? (Math.sin(((totalM - 990) / 105.0) * Math.PI) * 0.095)
                        : (Math.sin(((totalM - 390) / 150.0) * Math.PI) * 0.060);
                    if (beamPeak > 0.008) {
                        var slantX = isGolden ? 240 : -200;
                        var beamRgb = isGolden ? "255, 206, 118" : "255, 236, 184";
                        ctx.save();
                        for (var si = 0; si < 3; si++) {
                            var bx = 220 + si * 420 + Math.sin(t * 0.25 + si * 1.4) * 14;
                            var bwTop = 42;
                            var bwBot = 96;
                            var beamGrad = ctx.createLinearGradient(bx, 0, bx + slantX, root.height);
                            beamGrad.addColorStop(0.0, "rgba(" + beamRgb + ", " + beamPeak.toFixed(3) + ")");
                            beamGrad.addColorStop(0.55, "rgba(" + beamRgb + ", " + (beamPeak * 0.42).toFixed(3) + ")");
                            beamGrad.addColorStop(1.0, "rgba(" + beamRgb + ", 0.0)");
                            ctx.fillStyle = beamGrad;
                            ctx.beginPath();
                            ctx.moveTo(bx, 0);
                            ctx.lineTo(bx + bwTop, 0);
                            ctx.lineTo(bx + slantX + bwBot, root.height);
                            ctx.lineTo(bx + slantX, root.height);
                            ctx.closePath();
                            ctx.fill();
                        }
                        ctx.restore();
                    }
                }
            }

            // 0c. Ultra-only All-Day Real-Time Sun-Tracking Building Shadows (06:30 - 18:30, outdoor)
            if (root.ultraActive && !root.isUnderground && root.shadowCasters && root.shadowCasters.length > 0 && totalM >= 390 && totalM < 1110) {
                var dayProg = (totalM - 390) / 720.0;
                var sunBias = (dayProg - 0.5) * 2.0; // -1 morning (west), 0 noon, +1 evening (east)
                var isGoldSh = totalM >= 990;
                var sAlphaU = isGoldSh
                    ? (0.14 + Math.sin(Math.min(1.0, (totalM - 990) / 105.0) * Math.PI) * 0.10)
                    : (0.10 + Math.abs(sunBias) * 0.09);
                var shRgb = isGoldSh ? "44, 20, 46" : "24, 30, 54";
                var dxBase = sunBias * 58.0;
                var dyBase = 8.0 + Math.abs(sunBias) * 9.0;
                for (var sciU = 0; sciU < root.shadowCasters.length; sciU++) {
                    var scU = root.shadowCasters[sciU];
                    var bwU = scU.w || 28;
                    var bhU = scU.h || 72;
                    var hScaleU = Math.max(0.65, Math.min(1.4, bhU / 72.0));
                    var dxU = dxBase * hScaleU;
                    var dyU = dyBase * hScaleU;
                    var xLU = scU.x - bwU * 0.5;
                    var xRU = scU.x + bwU * 0.5;
                    var yBU = scU.y;
                    var shGradU = ctx.createLinearGradient(scU.x, yBU, scU.x + dxU, yBU + dyU);
                    shGradU.addColorStop(0.0, "rgba(" + shRgb + ", " + sAlphaU.toFixed(3) + ")");
                    shGradU.addColorStop(0.65, "rgba(" + shRgb + ", " + (sAlphaU * 0.42).toFixed(3) + ")");
                    shGradU.addColorStop(1.0, "rgba(" + shRgb + ", 0.0)");
                    ctx.fillStyle = shGradU;
                    ctx.beginPath();
                    ctx.moveTo(xLU, yBU);
                    ctx.lineTo(xRU, yBU);
                    ctx.lineTo(xRU + dxU, yBU + dyU);
                    ctx.lineTo(xLU + dxU, yBU + dyU);
                    ctx.closePath();
                    ctx.fill();
                }
            }

            // 0d. Ground-level contact AO is now rendered in BaseVillageScene.ultraGroundDetailsCanvas (z: 5, under villagers)

            // 0e. Ultra-only Crisp 1px Golden-Hour Building Rim Highlights
            if (root.ultraActive && !root.isUnderground && root.shadowCasters && root.shadowCasters.length > 0 && totalM >= 990 && totalM < 1095) {
                var rimProg = Math.sin(((totalM - 990) / 105.0) * Math.PI);
                var rimA = Math.min(0.46, 0.42 * rimProg);
                if (rimA > 0.04) {
                    ctx.fillStyle = "rgba(255, 224, 146, " + rimA.toFixed(3) + ")";
                    for (var rbi = 0; rbi < root.shadowCasters.length; rbi++) {
                        var rSc = root.shadowCasters[rbi];
                        var rW = Math.round(rSc.w || 28);
                        var rH = Math.round(rSc.h || 72);
                        var rL = Math.round(rSc.x - rW * 0.5);
                        var rTop = Math.round(rSc.y - rH * 0.65);
                        ctx.fillRect(rL, rTop, 1, Math.max(4, Math.round(rH * 0.55)));
                        ctx.fillRect(rL, rTop, Math.max(4, Math.round(rW * 0.45)), 1);
                    }
                }
            }

            if (!state || (state.ambientAlpha <= 0.005 && state.lightIntensity <= 0.005)) {
                // Ultra-only subtle daytime outdoor fire / forge / campfire glow even at noon
                if (root.ultraActive) {
                    var daySrcs = root.getAllLightSources();
                    for (var dfs = 0; dfs < daySrcs.length; dfs++) {
                        var ds = daySrcs[dfs];
                        if (!ds || ds.indoor || (ds.type !== "fire" && ds.type !== "hearth") || !root.isSourceLit(ds, dfs)) continue;
                        var dfl = 0.92 + Math.sin(t * 6.0 + dfs * 1.7) * 0.08;
                        var drad = ds.r * 0.95 * dfl;
                        var dg = ctx.createRadialGradient(ds.x, ds.y, 0, ds.x, ds.y, drad);
                        dg.addColorStop(0.0, "rgba(255, 192, 86, " + (0.20 * dfl).toFixed(3) + ")");
                        dg.addColorStop(0.5, "rgba(255, 132, 42, " + (0.09 * dfl).toFixed(3) + ")");
                        dg.addColorStop(1.0, "rgba(220, 72, 18, 0.0)");
                        ctx.fillStyle = dg;
                        ctx.beginPath();
                        ctx.arc(ds.x, ds.y, drad, 0, 2 * Math.PI);
                        ctx.fill();
                        for (var deb = 0; deb < 3; deb++) {
                            var dep = (t * 0.45 + dfs * 0.3 + deb * 0.33) % 1.0;
                            var dex = Math.round(ds.x + Math.sin(dep * 6.0 + deb * 2.1) * 4.5);
                            var dey = Math.round(ds.y - 4 - dep * 22);
                            ctx.fillStyle = "rgba(255, 206, 98, " + (Math.sin(dep * Math.PI) * 0.72).toFixed(2) + ")";
                            ctx.fillRect(dex, dey, 1, 1);
                        }
                    }
                }
                return;
            }

            // 1. Atmospheric twilight / evening / night wash
            ctx.globalCompositeOperation = "source-over";
            ctx.fillStyle = state.ambientRgba;
            ctx.fillRect(0, 0, root.width, root.height);

            // 1b. Golden Hour Long Directional 3/4 Building Shadows (Eco/Normal only; Ultra draws all-day above)
            if (!root.ultraActive && !root.isUnderground && root.shadowCasters && root.shadowCasters.length > 0 && totalM >= 990 && totalM < 1095) {
                var sunProg = (totalM - 990) / 105.0;
                var sAlpha = Math.sin(sunProg * Math.PI) * 0.19;
                if (sAlpha > 0.02) {
                    var stretchX = 28 + sunProg * 42;
                    var stretchY = 8 + sunProg * 10;
                    for (var sci = 0; sci < root.shadowCasters.length; sci++) {
                        var sc = root.shadowCasters[sci];
                        var bw = sc.w || 28;
                        var bh = sc.h || 72;
                        var hScale = Math.max(0.65, Math.min(1.4, bh / 72.0));
                        var dx = stretchX * hScale;
                        var dy = stretchY * hScale;
                        var xL = sc.x - bw * 0.5;
                        var xR = sc.x + bw * 0.5;
                        var yB = sc.y;
                        var shGrad = ctx.createLinearGradient(sc.x, yB, sc.x + dx, yB + dy);
                        shGrad.addColorStop(0.0, "rgba(42, 22, 46, " + sAlpha.toFixed(3) + ")");
                        shGrad.addColorStop(0.65, "rgba(42, 22, 46, " + (sAlpha * 0.42).toFixed(3) + ")");
                        shGrad.addColorStop(1.0, "rgba(42, 22, 46, 0.0)");
                        ctx.fillStyle = shGrad;
                        ctx.beginPath();
                        ctx.moveTo(xL, yB);
                        ctx.lineTo(xR, yB);
                        ctx.lineTo(xR + dx, yB + dy);
                        ctx.lineTo(xL + dx, yB + dy);
                        ctx.closePath();
                        ctx.fill();
                    }
                }
            }

            var inten = state.lightIntensity;
            if (inten <= 0.01) return;

            var sources = root.getAllLightSources();

            // 2. Soft darkness carve centered on lit fixtures (destination-out)
            ctx.globalCompositeOperation = "destination-out";
            for (var i = 0; i < sources.length; i++) {
                var s = sources[i];
                if (!root.isSourceLit(s, i)) continue;
                var occC = root.getOccupancyFactor(s, i);
                var flickAmp = (s.flicker !== undefined && typeof s.flicker === "number")
                    ? s.flicker
                    : ((s.type === "fire" || s.type === "hearth" || s.isFire) ? 0.045 : 0.02);
                var flick = 1.0 + Math.sin(t * 3.5 + i * 1.3) * flickAmp;
                var moonBoost = (s.id === "mirror_pool") ? (0.78 + root.moonFactor * 0.46) : 1.0;
                var r = s.r * (0.96 + flick * 0.04) * moonBoost * (0.72 + 0.28 * occC);
                var isFire = (s.type === "fire" || s.type === "hearth" || s.isFire);
                var cutAlpha = Math.min(0.86, (isFire ? 0.76 : (s.mineOnly ? 0.72 : 0.68)) * inten * flick * occC);

                var gCut = ctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, r);
                gCut.addColorStop(0.0, "rgba(0, 0, 0, " + cutAlpha.toFixed(2) + ")");
                gCut.addColorStop(0.50, "rgba(0, 0, 0, " + (cutAlpha * 0.42).toFixed(2) + ")");
                gCut.addColorStop(1.0, "rgba(0, 0, 0, 0.0)");
                ctx.fillStyle = gCut;
                ctx.beginPath();
                ctx.arc(s.x, s.y, r, 0, 2 * Math.PI);
                ctx.fill();
            }

            // 2b. Moving Watch / Patrol Lantern Cutout
            if (root.watchActive) {
                var wFlick = 1.0 + Math.sin(t * 4.2) * 0.04;
                var wr = 38 * wFlick;
                var wy = root.watchY - 8;
                var wCut = ctx.createRadialGradient(root.watchX, wy, 0, root.watchX, wy, wr);
                wCut.addColorStop(0.0, "rgba(0, 0, 0, " + Math.min(0.88, 0.80 * inten).toFixed(2) + ")");
                wCut.addColorStop(0.55, "rgba(0, 0, 0, " + (0.38 * inten).toFixed(2) + ")");
                wCut.addColorStop(1.0, "rgba(0, 0, 0, 0.0)");
                ctx.fillStyle = wCut;
                ctx.beginPath();
                ctx.arc(root.watchX, wy, wr, 0, 2 * Math.PI);
                ctx.fill();
            }

            // 2c. Ultra-only dynamic cutouts for active wildfires & night-walking villagers
            var activeFiresU = (root.ultraActive && root.parent && root.parent.activeFireZones) ? root.parent.activeFireZones : [];
            if (activeFiresU.length > 0 && inten > 0.05) {
                for (var dfi = 0; dfi < activeFiresU.length; dfi++) {
                    var dfz = activeFiresU[dfi];
                    if (!dfz) continue;
                    var fRad = 64 * (0.92 + Math.sin(t * 8.5 + dfi * 2.1) * 0.08);
                    var dfCut = ctx.createRadialGradient(dfz.x, dfz.y, 0, dfz.x, dfz.y, fRad);
                    dfCut.addColorStop(0.0, "rgba(0, 0, 0, " + Math.min(0.92, 0.88 * inten).toFixed(2) + ")");
                    dfCut.addColorStop(0.55, "rgba(0, 0, 0, " + (0.42 * inten).toFixed(2) + ")");
                    dfCut.addColorStop(1.0, "rgba(0, 0, 0, 0.0)");
                    ctx.fillStyle = dfCut;
                    ctx.beginPath();
                    ctx.arc(dfz.x, dfz.y, fRad, 0, 2 * Math.PI);
                    ctx.fill();
                }
            }
            var vRepU = (root.ultraActive && root.parent && root.parent.villagerRepeaterRef) ? root.parent.villagerRepeaterRef : null;
            var lanternWalkers = [];
            if (vRepU && vRepU.count > 0 && inten > 0.35) {
                for (var vwi = 0; vwi < vRepU.count && lanternWalkers.length < 10; vwi++) {
                    var wv = vRepU.itemAt(vwi);
                    if (!wv || !wv.visible || !wv.isMoving || wv.isSleeping || wv.isUnderMountain) continue;
                    lanternWalkers.push({ x: wv.currentX, y: wv.currentY - 8 });
                }
                for (var lwi = 0; lwi < lanternWalkers.length; lwi++) {
                    var lw = lanternWalkers[lwi];
                    var lwCut = ctx.createRadialGradient(lw.x, lw.y, 0, lw.x, lw.y, 22);
                    lwCut.addColorStop(0.0, "rgba(0, 0, 0, " + (0.52 * inten).toFixed(2) + ")");
                    lwCut.addColorStop(1.0, "rgba(0, 0, 0, 0.0)");
                    ctx.fillStyle = lwCut;
                    ctx.beginPath();
                    ctx.arc(lw.x, lw.y, 22, 0, 2 * Math.PI);
                    ctx.fill();
                }
            }

            // 2d. Ultra-only interactive night cursor lantern cutout
            var curLanternOn = root.ultraActive
                && !!(root.parent && root.parent.cursorActive)
                && (inten > 0.25 || root.isUnderground);
            var curLanternX = (root.parent && root.parent.cursorWorldX !== undefined) ? root.parent.cursorWorldX : -999;
            var curLanternY = (root.parent && root.parent.cursorWorldY !== undefined) ? root.parent.cursorWorldY : -999;
            if (curLanternOn && curLanternX >= 0 && curLanternX <= root.width && curLanternY >= 0 && curLanternY <= root.height) {
                var cFlick = 1.0 + Math.sin(t * 5.0) * 0.04;
                var cCutR = 46 * cFlick;
                var cCut = ctx.createRadialGradient(curLanternX, curLanternY, 0, curLanternX, curLanternY, cCutR);
                cCut.addColorStop(0.0, "rgba(0, 0, 0, " + Math.min(0.84, 0.78 * Math.max(0.55, inten)).toFixed(2) + ")");
                cCut.addColorStop(0.55, "rgba(0, 0, 0, " + (0.34 * Math.max(0.55, inten)).toFixed(2) + ")");
                cCut.addColorStop(1.0, "rgba(0, 0, 0, 0.0)");
                ctx.fillStyle = cCut;
                ctx.beginPath();
                ctx.arc(curLanternX, curLanternY, cCutR, 0, 2 * Math.PI);
                ctx.fill();
            } else {
                curLanternOn = false;
            }

            // 3. Warm/biome-tinted light halos + crisp 2x2 pixel lantern cores (source-over)
            ctx.globalCompositeOperation = "source-over";
            for (var j = 0; j < sources.length; j++) {
                var src = sources[j];
                if (!root.isSourceLit(src, j)) continue;
                var occ = root.getOccupancyFactor(src, j);
                var flAmp = (src.flicker !== undefined && typeof src.flicker === "number")
                    ? src.flicker
                    : ((src.type === "fire" || src.type === "hearth" || src.isFire) ? 0.045 : 0.02);
                var fl = 1.0 + Math.sin(t * 3.5 + j * 1.3) * flAmp;
                var mBoost2 = (src.id === "mirror_pool") ? (0.78 + root.moonFactor * 0.46) : 1.0;
                var rad = src.r * (0.96 + fl * 0.04) * mBoost2 * (0.72 + 0.28 * occ);
                var key = root._sourceKey(src, j);
                var srcInten = ((src.type === "lamp" && root.litLampIds && root.litLampIds[key])
                    ? Math.max(0.55, inten) * fl : (inten * fl)) * occ;

                var gLight = ctx.createRadialGradient(src.x, src.y, 0, src.x, src.y, rad);
                var coreRgb = "255, 250, 210";

                if (src.col) {
                    var cA = (src.isFire ? 0.34 : 0.29) * srcInten;
                    gLight.addColorStop(0.0, "rgba(" + src.col + ", " + cA.toFixed(2) + ")");
                    gLight.addColorStop(0.45, "rgba(" + src.col + ", " + (cA * 0.48).toFixed(2) + ")");
                    gLight.addColorStop(1.0, "rgba(" + src.col + ", 0.0)");
                    coreRgb = src.col;
                } else if (src.tint === "star") {
                    var sA = (src.id === "mirror_pool") ? (0.20 + root.moonFactor * 0.18) : 0.28;
                    gLight.addColorStop(0.0, "rgba(176, 238, 255, " + (sA * srcInten).toFixed(2) + ")");
                    gLight.addColorStop(0.46, "rgba(116, 204, 244, " + (sA * 0.46 * srcInten).toFixed(2) + ")");
                    gLight.addColorStop(1.0, "rgba(116, 204, 244, 0.0)");
                    coreRgb = "220, 252, 255";
                } else if (src.tint === "cyan") {
                    var cyA = (src.mineOnly ? 0.20 : 0.28) * srcInten;
                    gLight.addColorStop(0.0, "rgba(96, 232, 248, " + cyA.toFixed(2) + ")");
                    gLight.addColorStop(0.45, "rgba(54, 174, 218, " + (cyA * 0.42).toFixed(2) + ")");
                    gLight.addColorStop(1.0, "rgba(38, 132, 184, 0.0)");
                    coreRgb = "190, 248, 255";
                } else if (src.tint === "violet") {
                    var viA = (src.mineOnly ? 0.20 : 0.28) * srcInten;
                    gLight.addColorStop(0.0, "rgba(196, 124, 248, " + viA.toFixed(2) + ")");
                    gLight.addColorStop(0.45, "rgba(136, 72, 206, " + (viA * 0.42).toFixed(2) + ")");
                    gLight.addColorStop(1.0, "rgba(102, 52, 168, 0.0)");
                    coreRgb = "236, 200, 255";
                } else if (src.tint === "forge" || src.type === "fire" || src.type === "hearth") {
                    gLight.addColorStop(0.0, "rgba(255, 192, 92, " + (0.35 * srcInten).toFixed(2) + ")");
                    gLight.addColorStop(0.42, "rgba(255, 130, 40, " + (0.17 * srcInten).toFixed(2) + ")");
                    gLight.addColorStop(1.0, "rgba(220, 70, 15, 0.0)");
                    coreRgb = "255, 240, 180";
                } else if (src.type === "candle") {
                    gLight.addColorStop(0.0, "rgba(255, 220, 120, " + (0.26 * srcInten).toFixed(2) + ")");
                    gLight.addColorStop(0.45, "rgba(255, 160, 50, " + (0.12 * srcInten).toFixed(2) + ")");
                    gLight.addColorStop(1.0, "rgba(240, 120, 20, 0.0)");
                    coreRgb = "255, 245, 190";
                } else {
                    gLight.addColorStop(0.0, "rgba(255, 230, 140, " + (0.30 * srcInten).toFixed(2) + ")");
                    gLight.addColorStop(0.45, "rgba(255, 175, 65, " + (0.14 * srcInten).toFixed(2) + ")");
                    gLight.addColorStop(1.0, "rgba(240, 130, 30, 0.0)");
                }

                ctx.fillStyle = gLight;
                ctx.beginPath();
                ctx.arc(src.x, src.y, rad, 0, 2 * Math.PI);
                ctx.fill();

                // Ultra-only 3-tier multi-layer atmospheric scatter + incandescent inner core
                if (root.ultraActive) {
                    var outerR = rad * 1.55;
                    var gOuter = ctx.createRadialGradient(src.x, src.y, 0, src.x, src.y, outerR);
                    gOuter.addColorStop(0.0, "rgba(" + coreRgb + ", " + (0.12 * srcInten).toFixed(3) + ")");
                    gOuter.addColorStop(1.0, "rgba(" + coreRgb + ", 0.0)");
                    ctx.fillStyle = gOuter;
                    ctx.beginPath();
                    ctx.arc(src.x, src.y, outerR, 0, 2 * Math.PI);
                    ctx.fill();

                    var innerR = Math.max(4, rad * 0.34);
                    var gInner = ctx.createRadialGradient(src.x, src.y, 0, src.x, src.y, innerR);
                    gInner.addColorStop(0.0, "rgba(255, 250, 232, " + (0.36 * srcInten).toFixed(3) + ")");
                    gInner.addColorStop(1.0, "rgba(" + coreRgb + ", 0.0)");
                    ctx.fillStyle = gInner;
                    ctx.beginPath();
                    ctx.arc(src.x, src.y, innerR, 0, 2 * Math.PI);
                    ctx.fill();
                }

                // Crisp pixel-art core emitter
                if (src.type === "candle") {
                    ctx.fillStyle = "rgba(" + coreRgb + ", " + (0.80 * srcInten).toFixed(2) + ")";
                    ctx.fillRect(Math.round(src.x), Math.round(src.y), 1, 1);
                } else if (src.type !== "moon" && src.type !== "door" && src.type !== "crystal") {
                    ctx.fillStyle = "rgba(" + coreRgb + ", " + (0.76 * srcInten).toFixed(2) + ")";
                    ctx.fillRect(Math.round(src.x - 1), Math.round(src.y - 1), 2, 2);
                }
            }

            // 3b. Moving Night Watch Lantern Halo
            if (root.watchActive) {
                var wFl = 1.0 + Math.sin(t * 4.2) * 0.04;
                var wRad = 36 * wFl;
                var wY = root.watchY - 8;
                var wGlow = ctx.createRadialGradient(root.watchX, wY, 0, root.watchX, wY, wRad);
                wGlow.addColorStop(0.0, "rgba(255, 224, 128, " + (0.36 * inten * wFl).toFixed(2) + ")");
                wGlow.addColorStop(0.45, "rgba(255, 168, 56, " + (0.16 * inten * wFl).toFixed(2) + ")");
                wGlow.addColorStop(1.0, "rgba(240, 120, 20, 0.0)");
                ctx.fillStyle = wGlow;
                ctx.beginPath();
                ctx.arc(root.watchX, wY, wRad, 0, 2 * Math.PI);
                ctx.fill();
            }

            // 3c. Ultra-only dynamic warm halos for active wildfires & night-walking villagers
            if (activeFiresU.length > 0 && inten > 0.05) {
                for (var gfi = 0; gfi < activeFiresU.length; gfi++) {
                    var gfz = activeFiresU[gfi];
                    if (!gfz) continue;
                    var fFlk = 0.90 + Math.sin(t * 9.0 + gfi * 1.9) * 0.10;
                    var gfR = 68 * fFlk;
                    var gfGlow = ctx.createRadialGradient(gfz.x, gfz.y, 0, gfz.x, gfz.y, gfR);
                    gfGlow.addColorStop(0.0, "rgba(255, 198, 92, " + (0.44 * inten * fFlk).toFixed(2) + ")");
                    gfGlow.addColorStop(0.45, "rgba(255, 118, 36, " + (0.22 * inten * fFlk).toFixed(2) + ")");
                    gfGlow.addColorStop(1.0, "rgba(210, 56, 12, 0.0)");
                    ctx.fillStyle = gfGlow;
                    ctx.beginPath();
                    ctx.arc(gfz.x, gfz.y, gfR, 0, 2 * Math.PI);
                    ctx.fill();
                }
            }
            if (lanternWalkers.length > 0) {
                for (var glw = 0; glw < lanternWalkers.length; glw++) {
                    var ptw = lanternWalkers[glw];
                    var pGlow = ctx.createRadialGradient(ptw.x, ptw.y, 0, ptw.x, ptw.y, 20);
                    pGlow.addColorStop(0.0, "rgba(255, 224, 132, " + (0.24 * inten).toFixed(2) + ")");
                    pGlow.addColorStop(1.0, "rgba(255, 168, 60, 0.0)");
                    ctx.fillStyle = pGlow;
                    ctx.beginPath();
                    ctx.arc(ptw.x, ptw.y, 20, 0, 2 * Math.PI);
                    ctx.fill();
                }
            }

            // 3d. Ultra-only interactive night cursor lantern warm halo + core glint
            if (curLanternOn) {
                var cFl2 = 1.0 + Math.sin(t * 5.0) * 0.04;
                var cGlowR = 44 * cFl2;
                var cGlow = ctx.createRadialGradient(curLanternX, curLanternY, 0, curLanternX, curLanternY, cGlowR);
                cGlow.addColorStop(0.0, "rgba(255, 228, 152, " + (0.34 * Math.max(0.55, inten)).toFixed(2) + ")");
                cGlow.addColorStop(0.45, "rgba(255, 178, 72, " + (0.14 * Math.max(0.55, inten)).toFixed(2) + ")");
                cGlow.addColorStop(1.0, "rgba(240, 128, 30, 0.0)");
                ctx.fillStyle = cGlow;
                ctx.beginPath();
                ctx.arc(curLanternX, curLanternY, cGlowR, 0, 2 * Math.PI);
                ctx.fill();

                var cIn = ctx.createRadialGradient(curLanternX, curLanternY, 0, curLanternX, curLanternY, 12);
                cIn.addColorStop(0.0, "rgba(255, 252, 232, 0.42)");
                cIn.addColorStop(1.0, "rgba(255, 224, 140, 0.0)");
                ctx.fillStyle = cIn;
                ctx.beginPath();
                ctx.arc(curLanternX, curLanternY, 12, 0, 2 * Math.PI);
                ctx.fill();

                ctx.fillStyle = "rgba(255, 252, 226, 0.85)";
                ctx.fillRect(Math.round(curLanternX) - 1, Math.round(curLanternY) - 1, 2, 2);
            }

            // 3e. Ultra-only 1px fire-facing rim highlights on buildings near outdoor fires at night
            if (root.ultraActive && root.shadowCasters && root.shadowCasters.length > 0 && inten > 0.35) {
                var allRimSrc = root.getAllLightSources();
                var firePts = [];
                for (var fsi = 0; fsi < allRimSrc.length; fsi++) {
                    var fsr = allRimSrc[fsi];
                    if (fsr && !fsr.indoor && (fsr.type === "fire" || fsr.type === "hearth") && root.isSourceLit(fsr, fsi)) {
                        firePts.push({ x: fsr.x, y: fsr.y });
                    }
                }
                for (var afi = 0; afi < activeFiresU.length; afi++) {
                    if (activeFiresU[afi]) firePts.push({ x: activeFiresU[afi].x, y: activeFiresU[afi].y });
                }
                if (firePts.length > 0) {
                    var fRimFl = 0.34 + Math.sin(t * 7.2) * 0.09;
                    ctx.fillStyle = "rgba(255, 184, 92, " + (fRimFl * inten).toFixed(3) + ")";
                    for (var fri = 0; fri < root.shadowCasters.length; fri++) {
                        var fSc = root.shadowCasters[fri];
                        var bestFD = 135;
                        var bestFX = 0;
                        for (var fpi = 0; fpi < firePts.length; fpi++) {
                            var fd = Math.hypot(firePts[fpi].x - fSc.x, firePts[fpi].y - fSc.y);
                            if (fd < bestFD) { bestFD = fd; bestFX = firePts[fpi].x; }
                        }
                        if (bestFD < 135) {
                            var fW = Math.round(fSc.w || 28);
                            var fH = Math.round(fSc.h || 72);
                            var edgeX = Math.round(bestFX < fSc.x ? (fSc.x - fW * 0.5) : (fSc.x + fW * 0.5 - 1));
                            ctx.fillRect(edgeX, Math.round(fSc.y - fH * 0.52), 1, Math.max(4, Math.round(fH * 0.48)));
                        }
                    }
                }
            }

            // 4. Optional Pier Lantern Water Reflection
            if (root.pierReflection && inten > 0.1) {
                var pr = root.pierReflection;
                var rPulse = (Math.sin(t * 2.2) + 1.0) * 0.5;
                ctx.fillStyle = "rgba(255, 215, 120, " + (0.26 * inten * (0.6 + rPulse * 0.4)).toFixed(2) + ")";
                ctx.fillRect(pr.x - 2, pr.yStart,      5, 1);
                ctx.fillRect(pr.x - 1, pr.yStart + 5,  4, 1);
                ctx.fillRect(pr.x - 3, pr.yStart + 10, 6, 1);
                ctx.fillRect(pr.x - 1, pr.yStart + 15, 3, 1);
            }

            // 4b. Early-Morning Mist Wisps (01:00 - 06:00)
            if (root.mistConfig && totalM >= 60 && totalM < 360 && !root.isSnowing) {
                var mc = root.mistConfig;
                var mistCol = mc.color || "188, 212, 232";
                if (typeof mistCol === "string" && mistCol.indexOf("rgb") === 0) {
                    var mNums = mistCol.match(/[\d.]+/g);
                    if (mNums && mNums.length >= 3) mistCol = mNums[0] + ", " + mNums[1] + ", " + mNums[2];
                }
                for (var mi = 0; mi < 4; mi++) {
                    var mx = mc.xMin + ((mi * (mc.xSpan * 0.26) + t * (4.2 + mi * 0.7)) % mc.xSpan);
                    var my = mc.yBase + mi * (mc.yStep || 22) + Math.sin(t * 0.4 + mi * 1.7) * 4;
                    var mw = 52 + (mi % 2) * 20;
                    var mh = 10 + (mi % 2) * 4;
                    var mistGrad = ctx.createRadialGradient(mx, my, 2, mx, my, mw);
                    mistGrad.addColorStop(0.0, "rgba(" + mistCol + ", 0.16)");
                    mistGrad.addColorStop(1.0, "rgba(" + mistCol + ", 0.0)");
                    ctx.fillStyle = mistGrad;
                    ctx.beginPath();
                    ctx.ellipse(mx, my, mw, mh, 0, 0, 2 * Math.PI);
                    ctx.fill();
                }
            }

            // 4c. Night Fireflies (non-snow; denser in Ultra)
            if (root.fireflySpots && root.fireflySpots.length > 0 && inten > 0.45 && !root.isSnowing) {
                var ffCopies = root.ultraActive ? 2 : 1;
                for (var fi = 0; fi < root.fireflySpots.length; fi++) {
                    var ff = root.fireflySpots[fi];
                    for (var fc = 0; fc < ffCopies; fc++) {
                        var seedF = fi * 1.9 + fc * 3.1;
                        var pulse = Math.pow((Math.sin(t * 1.6 + seedF) + 1.0) * 0.5, 2.0);
                        if (pulse < 0.15) continue;
                        var orbX = fc === 0 ? 14 : 20;
                        var orbY = fc === 0 ? 8 : 11;
                        var fxR = Math.round(ff.x + Math.sin(t * (0.55 + fc * 0.12) + fi * 2.1 + fc * 2.4) * orbX);
                        var fyR = Math.round(ff.y + Math.cos(t * (0.72 - fc * 0.10) + fi * 1.3 + fc * 1.8) * orbY);
                        var coreSz = (pulse > 0.65 && ((fi + fc) % 2 === 0)) ? 2 : 1;
                        var gx = fxR + coreSz * 0.5;
                        var gy = fyR + coreSz * 0.5;
                        var ffR = 5.0 + ((fi + fc) % 3);
                        var ffBox = Math.ceil(ffR) + 1;
                        var ffGrad = ctx.createRadialGradient(gx, gy, 0.5, gx, gy, ffR);
                        ffGrad.addColorStop(0.0, "rgba(218, 252, 138, " + (0.48 * pulse * inten).toFixed(3) + ")");
                        ffGrad.addColorStop(0.45, "rgba(176, 234, 96, " + (0.20 * pulse * inten).toFixed(3) + ")");
                        ffGrad.addColorStop(1.0, "rgba(140, 210, 72, 0.0)");
                        ctx.fillStyle = ffGrad;
                        ctx.fillRect(fxR - ffBox, fyR - ffBox, ffBox * 2 + coreSz, ffBox * 2 + coreSz);
                        ctx.fillStyle = "rgba(248, 255, 206, " + (0.92 * pulse * inten).toFixed(3) + ")";
                        ctx.fillRect(fxR, fyR, coreSz, coreSz);
                    }
                }
            }

            // 4d. Silent Gliding Night Owl (outdoor sky only, pixel-stepped 3-pose flap cycle)
            if (!root.isUnderground && root.owlConfig && inten > 0.55) {
                var oc = root.owlConfig;
                var owlCycle = t % (oc.period || 48.0);
                if (owlCycle < 14.0) {
                    var op = owlCycle / 14.0;
                    var oxR = Math.round(1520 - op * 1560);
                    var oyR = Math.round((oc.baseY || 120) + Math.sin(op * 5.0) * 26 + op * 96);
                    var wing = Math.sin(t * 7.5);
                    var owlFade = Math.min(1.0, op * 8.0, (1.0 - op) * 8.0) * 0.92;
                    if (owlFade > 0.05) {
                        ctx.save();
                        ctx.globalAlpha = owlFade;

                        // Silhouette wings (3 distinct pixel-stepped poses)
                        ctx.fillStyle = oc.fill || "#1a2234";
                        if (wing > 0.33) {
                            // Upstroke: swept high above body
                            ctx.fillRect(oxR - 3, oyR - 3, 3, 2);
                            ctx.fillRect(oxR - 5, oyR - 5, 3, 2);
                            ctx.fillRect(oxR - 7, oyR - 6, 3, 2);
                            ctx.fillRect(oxR - 8, oyR - 7, 2, 1);

                            ctx.fillRect(oxR + 1, oyR - 3, 3, 2);
                            ctx.fillRect(oxR + 3, oyR - 5, 3, 2);
                            ctx.fillRect(oxR + 5, oyR - 6, 2, 2);
                        } else if (wing < -0.33) {
                            // Downstroke: swept deep below body
                            ctx.fillRect(oxR - 3, oyR + 1, 3, 2);
                            ctx.fillRect(oxR - 5, oyR + 3, 3, 2);
                            ctx.fillRect(oxR - 7, oyR + 5, 3, 2);
                            ctx.fillRect(oxR - 8, oyR + 6, 2, 1);

                            ctx.fillRect(oxR + 1, oyR + 1, 3, 2);
                            ctx.fillRect(oxR + 3, oyR + 3, 3, 2);
                            ctx.fillRect(oxR + 5, oyR + 4, 2, 2);
                        } else {
                            // Mid-glide: broad horizontal owl wings
                            ctx.fillRect(oxR - 6, oyR - 1, 4, 2);
                            ctx.fillRect(oxR - 9, oyR,     4, 2);
                            ctx.fillRect(oxR - 11, oyR + 1, 2, 1);

                            ctx.fillRect(oxR + 2, oyR - 2, 4, 2);
                            ctx.fillRect(oxR + 5, oyR - 1, 4, 2);
                            ctx.fillRect(oxR + 8, oyR,     2, 1);
                        }

                        // Owl body, head, ear tufts, and tail (facing left)
                        ctx.fillRect(oxR - 2, oyR - 1, 5, 3);
                        ctx.fillRect(oxR - 4, oyR - 2, 3, 3);
                        ctx.fillRect(oxR - 4, oyR - 3, 1, 1);
                        ctx.fillRect(oxR - 2, oyR - 3, 1, 1);
                        ctx.fillRect(oxR + 3, oyR,     2, 2);
                        ctx.fillRect(oxR + 5, oyR + 1, 1, 1);

                        // Subtle moonlit wing-edge & crown rim pixels
                        ctx.fillStyle = oc.stroke || "#526484";
                        ctx.fillRect(oxR - 4, oyR - 2, 2, 1);
                        ctx.fillRect(oxR - 1, oyR - 1, 3, 1);
                        if (wing > 0.33) {
                            ctx.fillRect(oxR - 8, oyR - 7, 2, 1);
                            ctx.fillRect(oxR - 6, oyR - 6, 2, 1);
                            ctx.fillRect(oxR - 4, oyR - 4, 2, 1);
                            ctx.fillRect(oxR + 5, oyR - 6, 2, 1);
                            ctx.fillRect(oxR + 3, oyR - 5, 2, 1);
                            ctx.fillRect(oxR + 1, oyR - 3, 2, 1);
                        } else if (wing < -0.33) {
                            ctx.fillRect(oxR - 5, oyR + 3, 2, 1);
                            ctx.fillRect(oxR - 7, oyR + 5, 2, 1);
                            ctx.fillRect(oxR + 1, oyR + 1, 2, 1);
                            ctx.fillRect(oxR + 3, oyR + 3, 2, 1);
                        } else {
                            ctx.fillRect(oxR - 6, oyR - 1, 4, 1);
                            ctx.fillRect(oxR - 9, oyR,     3, 1);
                            ctx.fillRect(oxR + 2, oyR - 2, 4, 1);
                            ctx.fillRect(oxR + 5, oyR - 1, 3, 1);
                        }

                        ctx.restore();
                    }
                }
            }

            // 4e. Shared Outdoor Lamp Moths (subtle orbiting moths around lit streetlamps)
            if (root.enableLampMoths && inten > 0.45 && !root.isSnowing) {
                var allMothSrc = root.getAllLightSources();
                ctx.fillStyle = "rgba(255, 244, 210, " + (0.68 * inten).toFixed(2) + ")";
                for (var ml = 0; ml < allMothSrc.length; ml++) {
                    var ms = allMothSrc[ml];
                    if (!ms || ms.indoor || ms.type !== "lamp" || !root.isSourceLit(ms, ml)) continue;
                    if (ml % 2 !== 0) continue; // Keep density tasteful & low-cost
                    for (var mb = 0; mb < 2; mb++) {
                        var ang = t * (3.1 + mb * 1.4) + ml * 1.7 + mb * 2.9;
                        var rad = 5.5 + mb * 3.2 + Math.sin(t * 2.1 + ml) * 1.6;
                        var mxp = Math.round(ms.x + Math.cos(ang) * rad);
                        var myp = Math.round(ms.y - 2 + Math.sin(ang) * rad * 0.6);
                        var mothSz = root.ultraActive ? ((mb === 0) ? 2 : 1) : 1.5;
                        ctx.fillRect(mxp, myp, mothSz, mothSz);
                    }
                }
            }

            // 4f. Banked Hearth & Bonfire Rising Embers (richer in Ultra)
            if (root.enableHearthEmbers && inten > 0.45) {
                var allEmbSrc = root.getAllLightSources();
                var emberCount = root.ultraActive ? 5 : 2;
                for (var el = 0; el < allEmbSrc.length; el++) {
                    var es = allEmbSrc[el];
                    if (!es || es.indoor || (es.type !== "fire" && es.type !== "hearth") || !root.isSourceLit(es, el)) continue;
                    for (var eb = 0; eb < emberCount; eb++) {
                        var ep = (t * 0.42 + el * 0.37 + eb * (1.0 / emberCount)) % 1.0;
                        var ex = es.x + Math.sin(ep * 6.2 + el + eb * 2.0) * (root.ultraActive ? (4.5 + (eb % 2) * 2.0) : 4.5);
                        var riseH = root.ultraActive ? (22.0 + (eb % 3) * 6.0) : 22.0;
                        var ey = es.y - 4 - ep * riseH;
                        var ea = Math.sin(ep * Math.PI) * 0.78 * inten;
                        if (ea > 0.08) {
                            var embCol = (root.ultraActive && (eb % 2 === 1)) ? "255, 212, 108" : "255, 168, 64";
                            var embSz = root.ultraActive ? ((ep < 0.45 && (eb % 2 === 0)) ? 2 : 1) : 1.5;
                            ctx.fillStyle = "rgba(" + embCol + ", " + ea.toFixed(2) + ")";
                            ctx.fillRect(Math.round(ex), Math.round(ey), embSz, embSz);
                        }
                    }
                }
            }

            // 4g. Occasional Night Shooting Star (outdoor sky opt-in, crisp stepped pixel trail)
            if (root.enableShootingStars && !root.isUnderground && inten > 0.60) {
                var starCycle = t % 34.0;
                if (starCycle < 1.6) {
                    var sp = starCycle / 1.6;
                    var sx0 = Math.round(1120 - sp * 280);
                    var sy0 = Math.round(36 + sp * 92);
                    var sAlpha = Math.sin(sp * Math.PI) * 0.90 * inten;
                    if (sAlpha > 0.03) {
                        var trailSegs = [
                            { dx: 2,  dy: -1, w: 6, h: 2, a: 0.68, col: "212, 246, 255" },
                            { dx: 8,  dy: -2, w: 6, h: 1, a: 0.46, col: "184, 230, 252" },
                            { dx: 14, dy: -4, w: 6, h: 1, a: 0.28, col: "152, 208, 244" },
                            { dx: 20, dy: -6, w: 6, h: 1, a: 0.14, col: "130, 186, 232" }
                        ];
                        for (var tsi = 0; tsi < trailSegs.length; tsi++) {
                            var sg = trailSegs[tsi];
                            var sa = sAlpha * sg.a;
                            if (sa > 0.01) {
                                ctx.fillStyle = "rgba(" + sg.col + ", " + sa.toFixed(3) + ")";
                                ctx.fillRect(sx0 + sg.dx, sy0 + sg.dy, sg.w, sg.h);
                            }
                        }
                        ctx.fillStyle = "rgba(240, 253, 255, " + sAlpha.toFixed(3) + ")";
                        ctx.fillRect(sx0, sy0, 2, 2);
                    }
                }
            }

            // 5. Weekend Festival Paper Lantern Strings (Fri/Sat evenings across ALL 5 villages!)
            if (root.isWeekendFestival && root.festivalStrings && root.festivalStrings.length > 0 && inten > 0.2) {
                var styles = root.festivalStyles;
                for (var fs = 0; fs < root.festivalStrings.length; fs++) {
                    var st = root.festivalStrings[fs];
                    ctx.fillStyle = "#2c1a12";
                    ctx.fillRect(st.x0 - 1, st.y0 - 1, 3, 3);
                    ctx.fillRect(st.x1 - 1, st.y1 - 1, 3, 3);
                    ctx.strokeStyle = "rgba(52, 34, 24, 0.80)";
                    ctx.lineWidth = 1;
                    ctx.beginPath();
                    ctx.moveTo(st.x0, st.y0);
                    ctx.quadraticCurveTo((st.x0 + st.x1) * 0.5, (st.y0 + st.y1) * 0.5 + st.sag * 2, st.x1, st.y1);
                    ctx.stroke();

                    for (var li = 1; li <= st.count; li++) {
                        var u = li / (st.count + 1);
                        var lx = st.x0 + (st.x1 - st.x0) * u;
                        var cordY = st.y0 + (st.y1 - st.y0) * u + 4 * u * (1 - u) * st.sag;
                        var sway = Math.sin(t * 1.9 + li * 1.3 + fs) * 0.7;
                        var px = Math.round(lx + sway);
                        var py = Math.round(cordY) + 2;
                        var sty = styles[(li + fs) % styles.length];

                        var glowR = 13 + Math.sin(t * 2.6 + li) * 1.2;
                        var gFest = ctx.createRadialGradient(px, py + 2, 0, px, py + 2, glowR);
                        gFest.addColorStop(0.0, sty.halo + (0.38 * inten).toFixed(2) + ")");
                        gFest.addColorStop(0.5, sty.halo + (0.14 * inten).toFixed(2) + ")");
                        gFest.addColorStop(1.0, sty.halo + "0.0)");
                        ctx.fillStyle = gFest;
                        ctx.beginPath();
                        ctx.arc(px, py + 2, glowR, 0, 2 * Math.PI);
                        ctx.fill();

                        ctx.fillStyle = "#3a2418";
                        ctx.fillRect(px, Math.round(cordY), 1, 2);
                        ctx.fillStyle = "#261610";
                        ctx.fillRect(px - 1, py, 3, 1);
                        ctx.fillRect(px - 1, py + 5, 3, 1);

                        ctx.fillStyle = sty.outer;
                        ctx.fillRect(px - 2, py + 1, 5, 4);
                        ctx.fillStyle = sty.mid;
                        ctx.fillRect(px - 1, py + 1, 3, 4);
                        ctx.fillStyle = sty.core;
                        ctx.fillRect(px, py + 2, 1, 2);
                        ctx.fillStyle = "rgba(68, 30, 18, 0.35)";
                        ctx.fillRect(px - 2, py + 3, 5, 1);
                        if (sty.tassel) {
                            ctx.fillStyle = sty.tassel;
                            ctx.fillRect(px, py + 6, 1, 2);
                        }
                    }
                }
            }
        }
    }

    // Selective GPU Bloom Layer (Ultra only — blurs ONLY emissive light pools, zero blur on pixel sprites!)
    Canvas {
        id: bloomCanvas
        x: 0; y: 0
        width: Math.max(1, Math.round(root.width * 0.5))
        height: Math.max(1, Math.round(root.height * 0.5))
        scale: 2.0
        transformOrigin: Item.TopLeft
        visible: root.ultraActive && (root.lightIntensity > 0.20 || root.isUnderground || root.hasActiveFires)
        opacity: 0.48
        renderTarget: Canvas.FramebufferObject
        renderStrategy: Canvas.Cooperative
        layer.enabled: visible
        layer.smooth: true
        layer.effect: MultiEffect {
            blurEnabled: true
            blur: 0.55
            blurMax: 24
            brightness: 0.08
            saturation: 0.25
        }

        onVisibleChanged: if (visible) requestPaint()
        onPaint: {
            var ctx = getContext("2d");
            ctx.reset();
            ctx.clearRect(0, 0, width, height);
            if (!visible) return;
            ctx.scale(0.5, 0.5);

            var t = root.animTime;
            var inten = Math.max(root.isUnderground ? 0.55 : 0.0, root.lightIntensity);
            var srcs = root.getAllLightSources();
            for (var i = 0; i < srcs.length; i++) {
                var s = srcs[i];
                if (!root.isSourceLit(s, i)) continue;
                var occ = root.getOccupancyFactor(s, i);
                var br = Math.max(7, s.r * 0.38) * (0.75 + 0.25 * occ);
                var col = s.col
                    ? s.col
                    : (s.tint === "cyan" ? "96, 232, 248"
                        : (s.tint === "violet" ? "196, 124, 248"
                            : (s.tint === "star" ? "176, 238, 255" : "255, 206, 112")));
                var g = ctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, br);
                g.addColorStop(0.0, "rgba(" + col + ", " + (0.68 * inten * occ).toFixed(2) + ")");
                g.addColorStop(1.0, "rgba(" + col + ", 0.0)");
                ctx.fillStyle = g;
                ctx.beginPath();
                ctx.arc(s.x, s.y, br, 0, 2 * Math.PI);
                ctx.fill();
            }

            if (root.watchActive) {
                var wg = ctx.createRadialGradient(root.watchX, root.watchY - 8, 0, root.watchX, root.watchY - 8, 16);
                wg.addColorStop(0.0, "rgba(255, 218, 120, " + (0.75 * inten).toFixed(2) + ")");
                wg.addColorStop(1.0, "rgba(255, 168, 56, 0.0)");
                ctx.fillStyle = wg;
                ctx.beginPath();
                ctx.arc(root.watchX, root.watchY - 8, 16, 0, 2 * Math.PI);
                ctx.fill();
            }

            if (root.ultraActive && root.parent && root.parent.cursorActive && (inten > 0.25 || root.isUnderground)) {
                var cbx = root.parent.cursorWorldX;
                var cby = root.parent.cursorWorldY;
                if (cbx >= 0 && cbx <= root.width && cby >= 0 && cby <= root.height) {
                    var cgB = ctx.createRadialGradient(cbx, cby, 0, cbx, cby, 18);
                    cgB.addColorStop(0.0, "rgba(255, 226, 148, 0.72)");
                    cgB.addColorStop(1.0, "rgba(255, 172, 68, 0.0)");
                    ctx.fillStyle = cgB;
                    ctx.beginPath();
                    ctx.arc(cbx, cby, 18, 0, 2 * Math.PI);
                    ctx.fill();
                }
            }

            var fires = (root.parent && root.parent.activeFireZones) ? root.parent.activeFireZones : [];
            for (var fi = 0; fi < fires.length; fi++) {
                var fz = fires[fi];
                if (!fz) continue;
                var fg = ctx.createRadialGradient(fz.x, fz.y, 0, fz.x, fz.y, 28);
                fg.addColorStop(0.0, "rgba(255, 186, 82, 0.85)");
                fg.addColorStop(1.0, "rgba(255, 96, 24, 0.0)");
                ctx.fillStyle = fg;
                ctx.beginPath();
                ctx.arc(fz.x, fz.y, 28, 0, 2 * Math.PI);
                ctx.fill();
            }

            if (root.fireflySpots && inten > 0.45 && !root.isSnowing) {
                for (var fli = 0; fli < root.fireflySpots.length; fli++) {
                    var ff = root.fireflySpots[fli];
                    var fp = Math.pow((Math.sin(t * 1.6 + fli * 1.9) + 1.0) * 0.5, 2.0);
                    if (fp < 0.35) continue;
                    var fx = ff.x + Math.sin(t * 0.55 + fli * 2.1) * 14;
                    var fy = ff.y + Math.cos(t * 0.72 + fli * 1.3) * 8;
                    ctx.fillStyle = "rgba(220, 255, 148, " + (0.65 * fp * inten).toFixed(2) + ")";
                    ctx.beginPath();
                    ctx.arc(fx, fy, 4, 0, 2 * Math.PI);
                    ctx.fill();
                }
            }
        }
    }
}
