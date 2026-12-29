import QtQuick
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
    visible: root.isUnderground || root.isCloudy || root.lightIntensity > 0.005 || (root.lightingState && root.lightingState.ambientAlpha > 0.005)

    property real animTime: 0.0
    readonly property bool ecoActive: !!(root.parent && root.parent.ecoActive)
    property var litLampIds: ({})
    property bool progressiveDuskActive: false
    property var sleepingHouseIds: ({})
    property var midnightFlickerIds: ({})

    property var lightingState: SimEngine.computeLightingState(root.currentHour, root.currentMinute, root.biomeId)
    readonly property real lightIntensity: lightingState ? lightingState.lightIntensity : 0.0

    onShowRoofsChanged: canvas.requestPaint()
    onShowMineInteriorChanged: canvas.requestPaint()
    onSleepingHouseIdsChanged: canvas.requestPaint()
    onIsCloudyChanged: canvas.requestPaint()
    onIsSnowingChanged: canvas.requestPaint()
    onBiomeIdChanged: {
        lightingState = SimEngine.computeLightingState(root.currentHour, root.currentMinute, root.biomeId);
        canvas.requestPaint();
    }
    onCurrentHourChanged: {
        lightingState = SimEngine.computeLightingState(root.currentHour, root.currentMinute, root.biomeId);
        canvas.requestPaint();
    }
    onCurrentMinuteChanged: {
        lightingState = SimEngine.computeLightingState(root.currentHour, root.currentMinute, root.biomeId);
        canvas.requestPaint();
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
        interval: root.ecoActive ? 520 : 260 // ~3.8 FPS normal, ~1.9 FPS eco (low battery drain)
        running: root.simRunning && (root.lightIntensity > 0.02 || root.isCloudy || (root.lightingState && root.lightingState.ambientAlpha > 0.005))
        repeat: true
        onTriggered: {
            root.animTime += animTimer.interval / 1000.0;
            canvas.requestPaint();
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
        width: Math.max(1, Math.round(root.width * 0.5))
        height: Math.max(1, Math.round(root.height * 0.5))
        scale: 2.0
        transformOrigin: Item.TopLeft
        renderTarget: Canvas.FramebufferObject
        renderStrategy: Canvas.Cooperative

        onPaint: {
            var ctx = getContext("2d");
            ctx.reset();
            ctx.clearRect(0, 0, width, height);
            ctx.scale(0.5, 0.5);

            var state = root.lightingState;
            var t = root.animTime;

            // 0. Unified Daytime Drifting Cloud Shadows on overcast / partly cloudy days (outdoor only)
            if (!root.isUnderground && root.isCloudy && root.currentHour >= 7 && root.currentHour < 18) {
                ctx.globalCompositeOperation = "source-over";
                for (var ci = 0; ci < 5; ci++) {
                    var cxC = ((ci * 340 + t * (9.0 + (ci % 2) * 3.5)) % 1840) - 180;
                    var cyC = 110 + (ci % 3) * 240 + Math.sin(t * 0.15 + ci) * 18;
                    ctx.save();
                    ctx.translate(cxC, cyC);
                    ctx.scale(1.6, 0.56);
                    var cg1 = ctx.createRadialGradient(0, 0, 12, 0, 0, 155);
                    cg1.addColorStop(0.0, "rgba(18, 28, 44, 0.11)");
                    cg1.addColorStop(0.5, "rgba(18, 28, 44, 0.06)");
                    cg1.addColorStop(1.0, "rgba(18, 28, 44, 0.0)");
                    ctx.fillStyle = cg1;
                    ctx.fillRect(-160, -160, 320, 320);
                    ctx.restore();

                    ctx.save();
                    ctx.translate(cxC + 82, cyC - 20);
                    ctx.scale(1.5, 0.58);
                    var cg2 = ctx.createRadialGradient(0, 0, 8, 0, 0, 112);
                    cg2.addColorStop(0.0, "rgba(18, 28, 44, 0.06)");
                    cg2.addColorStop(0.5, "rgba(18, 28, 44, 0.03)");
                    cg2.addColorStop(1.0, "rgba(18, 28, 44, 0.0)");
                    ctx.fillStyle = cg2;
                    ctx.fillRect(-118, -118, 236, 236);
                    ctx.restore();
                }
            }

            if (!state || (state.ambientAlpha <= 0.005 && state.lightIntensity <= 0.005)) {
                return;
            }

            // 1. Atmospheric twilight / evening / night wash
            ctx.globalCompositeOperation = "source-over";
            ctx.fillStyle = state.ambientRgba;
            ctx.fillRect(0, 0, root.width, root.height);

            // 1b. Golden Hour Long Directional 3/4 Building Shadows (16:30 - 18:15, outdoor only)
            var totalM = root.currentHour * 60 + root.currentMinute;
            if (!root.isUnderground && root.shadowCasters && root.shadowCasters.length > 0 && totalM >= 990 && totalM < 1095) {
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

            // 4c. Night Fireflies (non-snow)
            if (root.fireflySpots && root.fireflySpots.length > 0 && inten > 0.45 && !root.isSnowing) {
                for (var fi = 0; fi < root.fireflySpots.length; fi++) {
                    var ff = root.fireflySpots[fi];
                    var pulse = Math.pow((Math.sin(t * 1.6 + fi * 1.9) + 1.0) * 0.5, 2.0);
                    if (pulse < 0.15) continue;
                    var fxR = Math.round(ff.x + Math.sin(t * 0.55 + fi * 2.1) * 14);
                    var fyR = Math.round(ff.y + Math.cos(t * 0.72 + fi * 1.3) * 8);
                    var coreSz = (pulse > 0.65 && (fi % 2 === 0)) ? 2 : 1;
                    var gx = fxR + coreSz * 0.5;
                    var gy = fyR + coreSz * 0.5;
                    var ffR = 5.0 + (fi % 3);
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
                        ctx.fillStyle = "#1a2234";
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
                        ctx.fillStyle = "#526484";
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
                        ctx.fillRect(mxp, myp, 1.5, 1.5);
                    }
                }
            }

            // 4f. Banked Hearth & Bonfire Rising Embers
            if (root.enableHearthEmbers && inten > 0.45) {
                var allEmbSrc = root.getAllLightSources();
                for (var el = 0; el < allEmbSrc.length; el++) {
                    var es = allEmbSrc[el];
                    if (!es || es.indoor || (es.type !== "fire" && es.type !== "hearth") || !root.isSourceLit(es, el)) continue;
                    for (var eb = 0; eb < 2; eb++) {
                        var ep = (t * 0.42 + el * 0.37 + eb * 0.51) % 1.0;
                        var ex = es.x + Math.sin(ep * 6.2 + el + eb * 2.0) * 4.5;
                        var ey = es.y - 4 - ep * 22.0;
                        var ea = Math.sin(ep * Math.PI) * 0.78 * inten;
                        if (ea > 0.08) {
                            ctx.fillStyle = "rgba(255, 168, 64, " + ea.toFixed(2) + ")";
                            ctx.fillRect(Math.round(ex), Math.round(ey), 1.5, 1.5);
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
}
