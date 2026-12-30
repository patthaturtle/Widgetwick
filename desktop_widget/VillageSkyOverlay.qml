import QtQuick
import "VillageConfig.js" as Config

// Optional ambient sky effects rendered above lighting wash (z: 1235) and below precipitation (z: 1240).
// - NOAA SWPC Aurora ribbons (stepped 2px pixel curtains across upper sky at night / preview)
// - ISS overhead pass (crisp 2x2 cyan-silver dot + sparkle halo + stepped trail)
// - OpenSky aircraft rendered as a cozy medieval-fantasy pixel airship (timber gondola, brass-ribbed
//   cream gasbag, fluttering crimson pennant, soft pixel puff trail)
// Automatically suppressed in underground realms (`isUnderground`, i.e., Vilewick) and masked out
// over Kragdûr's mine cutaway area when `hasMineCutaway && showMineInterior`.
Item {
    id: root

    property bool simRunning: true
    property bool ecoActive: false
    property string graphicsTier: "normal"
    readonly property bool ultraActive: !ecoActive && graphicsTier === "ultra"
    property bool isUnderground: false
    property bool hasMineCutaway: false
    property bool showMineInterior: false
    property var mountainMaskFn: null
    property bool isRaining: false
    property real nightIntensity: 0.0
    property var auroraService: null
    property var skyTrafficService: null

    width: Config.WORLD_W
    height: Config.WORLD_H
    visible: !root.isUnderground && (auroraVisible || issActive || airshipActive)

    signal flyoverStarted(string kind, var info)

    readonly property bool maskMines: root.hasMineCutaway && root.showMineInterior && typeof root.mountainMaskFn === "function"
    readonly property bool auroraPreview: !!(root.auroraService && root.auroraService.previewMode)
    readonly property bool auroraVisible: !root.isUnderground && !!(root.auroraService && root.auroraService.auroraActive)
        && (auroraPreview || (root.nightIntensity > 0.35 && !root.isRaining))
    readonly property real auroraAlpha: {
        if (!root.auroraVisible || !root.auroraService) return 0.0;
        var base = root.auroraService.auroraStrength;
        return root.auroraPreview ? base : (base * Math.min(1.0, (root.nightIntensity - 0.30) / 0.55));
    }

    property real animTime: 0.0

    // ISS flyover state
    property bool issActive: false
    property real issProgress: 0.0
    property int issDir: 1
    property string issLabel: ""
    property real issStartY: 54
    property real issEndY: 112

    // Airship flyover state
    property bool airshipActive: false
    property real airshipProgress: 0.0
    property int airshipDir: 1
    property string airshipLabel: ""
    property string airshipCallsign: ""
    property string airshipOriginCountry: ""
    property int airshipAltM: 0
    property bool airshipIsSimulated: false
    property var airshipRoute: null
    property bool airshipRouteLoading: false
    property string airshipRouteError: ""
    property bool airshipCardOpen: false
    property real airshipCardX: 0
    property real airshipCardY: 0
    property real airshipBaseY: 108

    function _pointInMineMask(px, py) {
        if (!root.maskMines) return false;
        return !!root.mountainMaskFn(px, py);
    }

    function _startIss(info) {
        if (root.isUnderground) return;
        root.issDir = (info && info.direction === -1) ? -1 : 1;
        root.issLabel = (info && info.label) ? String(info.label) : "ISS overhead";
        root.issStartY = 44 + Math.random() * 48;
        root.issEndY = 76 + Math.random() * 72;
        root.issProgress = 0.0;
        root.issActive = true;
        root.flyoverStarted("iss", info);
    }

    function _startAirship(info) {
        if (root.isUnderground) return;
        root.airshipDir = (info && info.direction === -1) ? -1 : 1;
        root.airshipLabel = (info && info.label) ? String(info.label) : "Airship";
        root.airshipCallsign = (info && info.callsign) ? String(info.callsign).trim() : "";
        root.airshipOriginCountry = (info && info.originCountry) ? String(info.originCountry).trim() : "";
        root.airshipAltM = (info && info.altM) ? Math.round(Number(info.altM)) : 0;
        root.airshipIsSimulated = !!(info && info.isSimulated);
        root.airshipRoute = (info && info.route) ? info.route : null;
        root.airshipRouteLoading = false;
        root.airshipRouteError = "";
        root.airshipCardOpen = false;
        root.airshipBaseY = 76 + Math.random() * 76;
        root.airshipProgress = 0.0;
        root.airshipActive = true;
        root.flyoverStarted("airship", info);
    }

    function _toggleAirshipCard() {
        if (root.airshipCardOpen) {
            root.airshipCardOpen = false;
            return;
        }
        // Snapshot the click-time position so the card stays stationary and readable at low FPS
        root.airshipCardX = Math.round(Math.max(8, Math.min(Config.WORLD_W - 180, root.airX + 38 - 86)));
        root.airshipCardY = Math.round((root.airY > Config.WORLD_H - 130)
            ? Math.max(8, root.airY - 62)
            : Math.min(Config.WORLD_H - 72, root.airY + 46));
        root.airshipCardOpen = true;
        if (root.airshipRoute || root.airshipRouteLoading || root.airshipIsSimulated) return;
        if (root.skyTrafficService && root.airshipCallsign) {
            root.airshipRouteLoading = true;
            root.airshipRouteError = "";
            root.skyTrafficService.lookupRoute(root.airshipCallsign);
        } else {
            root.airshipRouteError = "Route unavailable";
        }
    }

    Connections {
        target: root.skyTrafficService
        function onIssPassDetected(info) { root._startIss(info); }
        function onAircraftDetected(info) { root._startAirship(info); }
        function onRouteResolved(callsign, routeInfo) {
            var currentKey = String(root.airshipCallsign || "").trim().toUpperCase().replace(/[^A-Z0-9]/g, "");
            if (callsign && currentKey && callsign !== currentKey) return;
            root.airshipRouteLoading = false;
            if (routeInfo && routeInfo.found) {
                root.airshipRoute = routeInfo;
                root.airshipRouteError = "";
            } else {
                root.airshipRoute = null;
                root.airshipRouteError = (routeInfo && routeInfo.error) ? String(routeInfo.error) : "Route unavailable";
            }
        }
    }

    // Zero timer cost when no aurora and no flyover are active
    Timer {
        id: skyTimer
        interval: root.ecoActive ? 120 : (root.ultraActive ? 33 : 60)
        running: root.simRunning && !root.isUnderground && (root.auroraVisible || root.issActive || root.airshipActive)
        repeat: true
        onTriggered: {
            var dt = skyTimer.interval / 1000.0;
            root.animTime += dt;
            if (root.issActive) {
                root.issProgress += dt / 14.0;
                if (root.issProgress >= 1.0) root.issActive = false;
            }
            if (root.airshipActive) {
                root.airshipProgress += dt / 20.0;
                if (root.airshipProgress >= 1.0) {
                    root.airshipActive = false;
                    root.airshipCardOpen = false;
                }
            }
            if (root.auroraVisible) {
                auroraCanvas.requestPaint();
            }
        }
    }

    // 1. Seamless Smooth Aurora Curtains (zero vertical/horizontal grid lines)
    Canvas {
        id: auroraCanvas
        anchors.fill: parent
        visible: root.auroraVisible
        renderTarget: Canvas.FramebufferObject
        renderStrategy: Canvas.Cooperative

        onPaint: {
            var ctx = getContext("2d");
            ctx.reset();
            ctx.clearRect(0, 0, width, height);
            if (!root.auroraVisible || root.auroraAlpha <= 0.02) return;

            var t = root.animTime;
            var strength = root.auroraAlpha;
            var bandStep = 4; // contiguous columns — NO gaps, NO vertical lines

            for (var band = 0; band < 2; band++) {
                var baseLine = band === 0 ? 124 : 172;
                var phase = band * 2.15;
                var amp = band === 0 ? 34 : 26;
                var curtainH = band === 0 ? 112 : 84;

                for (var x = 0; x < width; x += bandStep) {
                    var nx = x / width;
                    var wave = Math.sin(nx * 7.2 + t * 0.45 + phase) * amp
                             + Math.cos(nx * 13.5 - t * 0.30 + phase) * 14;
                    var bottomY = Math.min(height, baseLine + wave);
                    var topY = Math.max(0, bottomY - curtainH);
                    if (bottomY <= topY + 2) continue;

                    // Soft horizontal edge & ribbon modulation
                    var edgeFade = Math.min(1.0, Math.min(nx / 0.08, (1.0 - nx) / 0.08));
                    var shimmer = 0.55 + 0.45 * Math.sin(nx * 11.0 + t * 0.55 + phase);
                    var peakAlpha = Math.max(0.0, Math.min(0.42, strength * (band === 0 ? 0.32 : 0.22) * shimmer * edgeFade));
                    if (peakAlpha < 0.015) continue;

                    var drawTop = topY;
                    var drawBot = bottomY;
                    if (root.maskMines) {
                        var midX = x + bandStep * 0.5;
                        while (drawTop < drawBot && root._pointInMineMask(midX, drawTop)) drawTop += 4;
                        while (drawBot > drawTop && root._pointInMineMask(midX, drawBot)) drawBot -= 4;
                        if (drawBot <= drawTop + 2) continue;
                    }

                    var grad = ctx.createLinearGradient(0, topY, 0, bottomY);
                    grad.addColorStop(0.00, "rgba(148, 88, 224, 0.0)");
                    grad.addColorStop(0.22, "rgba(148, 88, 224, " + (peakAlpha * 0.42).toFixed(3) + ")");
                    grad.addColorStop(0.50, "rgba(52, 198, 214, " + (peakAlpha * 0.78).toFixed(3) + ")");
                    grad.addColorStop(0.80, "rgba(62, 232, 162, " + peakAlpha.toFixed(3) + ")");
                    grad.addColorStop(1.00, "rgba(62, 232, 162, 0.0)");
                    ctx.fillStyle = grad;
                    // +0.5px overlap eliminates sub-pixel seam lines between columns on HiDPI displays
                    ctx.fillRect(x, drawTop, bandStep + 0.5, drawBot - drawTop);
                }
            }
        }
    }

    // 2. ISS Overhead Pass (crisp glowing pixel star + stepped trail)
    readonly property real issX: root.issDir > 0 ? (-32 + root.issProgress * (Config.WORLD_W + 64)) : (Config.WORLD_W + 32 - root.issProgress * (Config.WORLD_W + 64))
    readonly property real issY: root.issStartY + (root.issEndY - root.issStartY) * root.issProgress

    Item {
        id: issSprite
        visible: root.issActive && !root._pointInMineMask(root.issX, root.issY)
        x: Math.round(root.issX)
        y: Math.round(root.issY)
        width: 2
        height: 2
        z: 5

        // Stepped fading trail
        Repeater {
            model: 5
            Rectangle {
                required property int index
                x: -root.issDir * (index + 1) * 7
                y: 0
                width: Math.max(2, 6 - index)
                height: 1
                color: "#c8f4ff"
                opacity: Math.max(0.08, 0.58 - index * 0.11)
            }
        }

        // Soft diamond sparkle cross
        Rectangle { x: -1; y: -3; width: 4; height: 8; color: "#55a8f0ff"; radius: 1 }
        Rectangle { x: -3; y: -1; width: 8; height: 4; color: "#55a8f0ff"; radius: 1 }
        // Core bright pixel star
        Rectangle { x: 0; y: 0; width: 2; height: 2; color: "#f6feff" }

        // Subtle hover/tooltip label
        Rectangle {
            visible: issHover.containsMouse
            x: -width * 0.5
            y: 10
            width: issLbl.implicitWidth + 10
            height: issLbl.implicitHeight + 4
            radius: 3
            color: "#e618120d"
            border.width: 1
            border.color: "#88a8e6ff"
            Text {
                id: issLbl
                anchors.centerIn: parent
                text: root.issLabel
                color: "#eaf9ff"
                font.family: CraftTheme.bodyFont
                font.pixelSize: 8
                font.bold: true
            }
        }
        MouseArea {
            id: issHover
            x: -8; y: -8; width: 18; height: 18
            hoverEnabled: true
        }
    }

    // 3. Handcrafted Cozy Medieval-Fantasy Pixel Airship (OpenSky traffic) + Ground Shadow
    readonly property real airX: root.airshipDir > 0 ? (-120 + root.airshipProgress * (Config.WORLD_W + 240)) : (Config.WORLD_W + 120 - root.airshipProgress * (Config.WORLD_W + 240))
    readonly property real airY: root.airshipBaseY + Math.sin(root.animTime * 1.4) * 4.0
    readonly property real airShadowX: root.airX + 5
    readonly property real airShadowY: Math.min(Config.WORLD_H - 22, root.airY + 136)
    readonly property int airPropPhase: Math.floor(root.animTime * 8.0) % 3
    readonly property bool airPennantFlip: Math.floor(root.animTime * 5.0) % 2 === 0

    // Stepped-pixel ground shadow gliding beneath the airship
    Item {
        id: airshipShadow
        visible: root.airshipActive && !root._pointInMineMask(root.airShadowX + 33, root.airShadowY + 9)
        x: Math.round(root.airShadowX)
        y: Math.round(root.airShadowY)
        width: 66
        height: 18
        z: 4

        Rectangle { x: 12; y: 0;  width: 42; height: 2; color: "#18060504"; antialiasing: false }
        Rectangle { x: 6;  y: 2;  width: 54; height: 2; color: "#22060504"; antialiasing: false }
        Rectangle { x: 0;  y: 4;  width: 66; height: 6; color: "#2c060504"; antialiasing: false }
        Rectangle { x: 8;  y: 5;  width: 50; height: 4; color: "#20060504"; antialiasing: false }
        Rectangle { x: 6;  y: 10; width: 54; height: 2; color: "#22060504"; antialiasing: false }
        Rectangle { x: 12; y: 12; width: 42; height: 2; color: "#18060504"; antialiasing: false }
        Rectangle { x: 22; y: 14; width: 22; height: 2; color: "#14060504"; antialiasing: false }
    }

    Item {
        id: airshipSprite
        visible: root.airshipActive && !root._pointInMineMask(root.airX + 38, root.airY + 22)
        x: Math.round(root.airX)
        y: Math.round(root.airY)
        width: 76
        height: 44
        z: 6

        // Layered cloud-puff exhaust trail behind propeller
        Repeater {
            model: 7
            Rectangle {
                required property int index
                readonly property real drift: (index + 1) * 14
                x: (root.airshipDir > 0 ? (10 - drift) : (66 + drift)) - width * 0.5
                y: 34 + ((index % 2) === 0 ? -2 : 2)
                width: index < 2 ? 7 : (index < 4 ? 5 : 3)
                height: index < 2 ? 5 : (index < 4 ? 3 : 2)
                color: index % 2 === 0 ? "#f4ede0" : "#e3dac8"
                opacity: Math.max(0.08, 0.56 - index * 0.08)
                antialiasing: false
            }
        }

        Item {
            id: shipBody
            width: 76
            height: 44
            transform: Scale {
                origin.x: 38
                origin.y: 22
                xScale: root.airshipDir >= 0 ? 1 : -1
            }

            // Upper dorsal crest fin
            Rectangle { x: 22; y: 0;  width: 24; height: 2; color: "#8c653a"; antialiasing: false }
            Rectangle { x: 26; y: 0;  width: 16; height: 2; color: "#c89b4c"; antialiasing: false }

            // Cream/parchment stitched gasbag silhouette (2px pixel-art blocks)
            Rectangle { x: 18; y: 2;  width: 38; height: 2;  color: "#6b5034"; antialiasing: false } // top outline
            Rectangle { x: 12; y: 4;  width: 50; height: 2;  color: "#e8d5b2"; antialiasing: false }
            Rectangle { x: 18; y: 4;  width: 34; height: 2;  color: "#fff8e8"; antialiasing: false }
            Rectangle { x: 8;  y: 6;  width: 58; height: 10; color: "#f3e5c8"; antialiasing: false }
            Rectangle { x: 14; y: 6;  width: 44; height: 4;  color: "#fff9ec"; antialiasing: false } // sunlit ridge
            Rectangle { x: 10; y: 16; width: 56; height: 4;  color: "#dec7a0"; antialiasing: false } // mid belly
            Rectangle { x: 14; y: 20; width: 48; height: 2;  color: "#c6a87b"; antialiasing: false } // lower belly shade
            Rectangle { x: 20; y: 22; width: 36; height: 2;  color: "#6a4f34"; antialiasing: false } // bottom outline

            // Subtle diamond-panel stitched shading
            Rectangle { x: 22; y: 8;  width: 4;  height: 2;  color: "#e6d2ae"; antialiasing: false }
            Rectangle { x: 32; y: 8;  width: 4;  height: 2;  color: "#e6d2ae"; antialiasing: false }
            Rectangle { x: 42; y: 8;  width: 4;  height: 2;  color: "#e6d2ae"; antialiasing: false }
            Rectangle { x: 52; y: 8;  width: 4;  height: 2;  color: "#e6d2ae"; antialiasing: false }

            // Golden equatorial brass band
            Rectangle { x: 8;  y: 12; width: 58; height: 2;  color: "#c89b4c"; antialiasing: false }
            Rectangle { x: 10; y: 12; width: 54; height: 1;  color: "#f0d48a"; antialiasing: false }

            // 5 Dark walnut & brass structural ribs across gasbag with rivets
            Rectangle { x: 18; y: 4;  width: 2;  height: 18; color: "#8c653a"; antialiasing: false }
            Rectangle { x: 28; y: 4;  width: 2;  height: 18; color: "#8c653a"; antialiasing: false }
            Rectangle { x: 38; y: 4;  width: 2;  height: 18; color: "#8c653a"; antialiasing: false }
            Rectangle { x: 48; y: 4;  width: 2;  height: 18; color: "#8c653a"; antialiasing: false }
            Rectangle { x: 58; y: 6;  width: 2;  height: 14; color: "#8c653a"; antialiasing: false }
            Rectangle { x: 18; y: 12; width: 2;  height: 2;  color: "#f5dc96"; antialiasing: false }
            Rectangle { x: 28; y: 12; width: 2;  height: 2;  color: "#f5dc96"; antialiasing: false }
            Rectangle { x: 38; y: 12; width: 2;  height: 2;  color: "#f5dc96"; antialiasing: false }
            Rectangle { x: 48; y: 12; width: 2;  height: 2;  color: "#f5dc96"; antialiasing: false }
            Rectangle { x: 58; y: 12; width: 2;  height: 2;  color: "#f5dc96"; antialiasing: false }

            // Crisscross net-harness cords hugging lower belly
            Rectangle { x: 20; y: 18; width: 2;  height: 2;  color: "#705334"; antialiasing: false }
            Rectangle { x: 24; y: 20; width: 2;  height: 2;  color: "#705334"; antialiasing: false }
            Rectangle { x: 30; y: 18; width: 2;  height: 2;  color: "#705334"; antialiasing: false }
            Rectangle { x: 34; y: 20; width: 2;  height: 2;  color: "#705334"; antialiasing: false }
            Rectangle { x: 40; y: 18; width: 2;  height: 2;  color: "#705334"; antialiasing: false }
            Rectangle { x: 44; y: 20; width: 2;  height: 2;  color: "#705334"; antialiasing: false }
            Rectangle { x: 50; y: 18; width: 2;  height: 2;  color: "#705334"; antialiasing: false }

            // Side stabilizer fin
            Rectangle { x: 14; y: 12; width: 10; height: 2;  color: "#6e462b"; antialiasing: false }

            // Ornate brass prow ring & tiny glowing bow lantern
            Rectangle { x: 66; y: 8;  width: 4;  height: 8;  color: "#c89b4c"; antialiasing: false }
            Rectangle { x: 70; y: 10; width: 4;  height: 4;  color: "#f2d68a"; antialiasing: false }
            Rectangle { x: 72; y: 14; width: 4;  height: 4;  radius: 2; color: "#55ffe28a" }
            Rectangle { x: 73; y: 15; width: 2;  height: 2;  color: "#fff4c6"; antialiasing: false }

            // Tail fins & walnut rudder
            Rectangle { x: 0;  y: 4;  width: 10; height: 4;  color: "#6e462b"; antialiasing: false }
            Rectangle { x: 4;  y: 2;  width: 6;  height: 2;  color: "#9a7042"; antialiasing: false }
            Rectangle { x: 0;  y: 16; width: 10; height: 4;  color: "#6e462b"; antialiasing: false }
            Rectangle { x: 4;  y: 20; width: 6;  height: 2;  color: "#9a7042"; antialiasing: false }
            Rectangle { x: 4;  y: 8;  width: 4;  height: 8;  color: "#4e301d"; antialiasing: false }

            // Animated two-tone crimson & gold guild pennant
            Rectangle { x: -4; y: root.airPennantFlip ? 2 : 4; width: 6; height: 2; color: "#b8352a"; antialiasing: false }
            Rectangle { x: -2; y: root.airPennantFlip ? 4 : 2; width: 4; height: 2; color: "#e6b85c"; antialiasing: false }
            Rectangle { x: -6; y: root.airPennantFlip ? 4 : 2; width: 2; height: 2; color: "#d64e3e"; antialiasing: false }

            // Rigging ropes connecting gasbag to timber gondola
            Rectangle { x: 24; y: 24; width: 2;  height: 5;  color: "#4e3a28"; antialiasing: false }
            Rectangle { x: 38; y: 24; width: 2;  height: 5;  color: "#4e3a28"; antialiasing: false }
            Rectangle { x: 50; y: 24; width: 2;  height: 5;  color: "#4e3a28"; antialiasing: false }

            // Detailed carved oak gondola cabin with pitched trim
            Rectangle { x: 22; y: 29; width: 32; height: 9;  color: "#5e3820"; antialiasing: false }
            Rectangle { x: 20; y: 28; width: 36; height: 2;  color: "#8e5e36"; antialiasing: false } // cabin eave trim
            Rectangle { x: 24; y: 38; width: 28; height: 2;  color: "#3a2010"; antialiasing: false } // keel
            Rectangle { x: 28; y: 40; width: 20; height: 2;  color: "#2a160a"; antialiasing: false } // bottom hull
            // Miniature brass guild shield emblem on flank
            Rectangle { x: 36; y: 34; width: 4;  height: 4;  color: "#d4aa5a"; antialiasing: false }
            Rectangle { x: 37; y: 35; width: 2;  height: 2;  color: "#fff0b8"; antialiasing: false }
            // Bow sprit / brass figurehead
            Rectangle { x: 54; y: 29; width: 6;  height: 3;  color: "#c89b4c"; antialiasing: false }
            Rectangle { x: 58; y: 28; width: 2;  height: 2;  color: "#f2d68a"; antialiasing: false }
            // Three multi-pane warm glowing lantern portholes
            Rectangle { x: 25; y: 31; width: 5;  height: 4;  color: "#ffe69e"; antialiasing: false }
            Rectangle { x: 27; y: 31; width: 1;  height: 4;  color: "#8a5c28"; antialiasing: false }
            Rectangle { x: 35; y: 31; width: 5;  height: 3;  color: "#ffd678"; antialiasing: false }
            Rectangle { x: 45; y: 31; width: 5;  height: 4;  color: "#ffe69e"; antialiasing: false }
            Rectangle { x: 47; y: 31; width: 1;  height: 4;  color: "#8a5c28"; antialiasing: false }
            // Animated 3-blade spinning brass rear propeller
            Rectangle { x: 18; y: 32; width: 4;  height: 2;  color: "#8c653a"; antialiasing: false }
            Rectangle { x: 18; y: root.airPropPhase === 0 ? 27 : (root.airPropPhase === 1 ? 29 : 31); width: 2; height: 4; color: "#e6c274"; antialiasing: false }
            Rectangle { x: 18; y: root.airPropPhase === 0 ? 35 : (root.airPropPhase === 1 ? 34 : 33); width: 2; height: 4; color: "#d8b268"; antialiasing: false }
        }

        // Hover label for callsign & altitude (when route card is closed)
        Rectangle {
            visible: airHover.containsMouse && !root.airshipCardOpen
            x: Math.max(-root.airX + 8, Math.min(Config.WORLD_W - root.airX - width - 8, -width * 0.5 + 38))
            y: 44
            width: airLbl.implicitWidth + 10
            height: airLbl.implicitHeight + 4
            radius: 3
            color: "#e618120d"
            border.width: 1
            border.color: "#b0c89d60"
            Text {
                id: airLbl
                anchors.centerIn: parent
                text: root.airshipLabel + " · click for route"
                color: "#fff2dc"
                font.family: CraftTheme.bodyFont
                font.pixelSize: 8
                font.bold: true
            }
        }

        MouseArea {
            id: airHover
            anchors.fill: parent
            anchors.margins: -6
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root._toggleAirshipCard()
        }
    }

    // Stationary click-to-reveal Flight Route card (pinned where clicked so it stays readable at any FPS)
    Rectangle {
        id: airRouteCard
        visible: root.airshipActive && root.airshipCardOpen
        x: Math.max(8, Math.min(Config.WORLD_W - width - 8, root.airshipCardX))
        y: Math.max(8, Math.min(Config.WORLD_H - height - 8, root.airshipCardY))
        width: Math.max(132, routeCol.implicitWidth + 18)
        height: routeCol.implicitHeight + 12
        radius: 4
        color: "#f01b140e"
        border.width: 1
        border.color: "#d4a85c"
        z: 10

        Column {
            id: routeCol
            anchors.centerIn: parent
            spacing: 2

            // Primary route header (e.g. LHR → JFK) or loading/fallback state
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: root.airshipRouteLoading
                    ? "Checking flight route…"
                    : (root.airshipRoute
                        ? (root.airshipRoute.originCode + "  →  " + root.airshipRoute.destCode)
                        : (root.airshipCallsign || "Airship"))
                color: "#ffe9b8"
                font.family: CraftTheme.bodyFont
                font.pixelSize: 10
                font.bold: true
            }

            // Origin city → Destination city
            Text {
                visible: !root.airshipRouteLoading && !!root.airshipRoute
                    && (root.airshipRoute.originCity.length > 0 || root.airshipRoute.destCity.length > 0)
                anchors.horizontalCenter: parent.horizontalCenter
                text: root.airshipRoute
                    ? ((root.airshipRoute.originCity || root.airshipRoute.originCode)
                        + " → "
                        + (root.airshipRoute.destCity || root.airshipRoute.destCode))
                    : ""
                color: "#f2e4cc"
                font.family: CraftTheme.bodyFont
                font.pixelSize: 8
            }

            // Fallback message when no route is found
            Text {
                visible: !root.airshipRouteLoading && !root.airshipRoute
                anchors.horizontalCenter: parent.horizontalCenter
                text: root.airshipRouteError || "Route unavailable"
                color: "#d8c4a4"
                font.family: CraftTheme.bodyFont
                font.italic: true
                font.pixelSize: 8
            }

            // Airline / origin country / callsign / altitude footer
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: {
                    var parts = [];
                    if (root.airshipRoute && root.airshipRoute.airline) parts.push(root.airshipRoute.airline);
                    else if (root.airshipOriginCountry) parts.push(root.airshipOriginCountry);
                    if (root.airshipCallsign && (!root.airshipRoute || root.airshipRoute.callsignIata !== root.airshipCallsign)) {
                        parts.push(root.airshipCallsign);
                    }
                    if (root.airshipAltM > 0) parts.push(root.airshipAltM.toLocaleString() + " m");
                    return parts.join(" · ");
                }
                color: "#b99e76"
                font.family: CraftTheme.bodyFont
                font.pixelSize: 7.5
            }
        }

        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: root.airshipCardOpen = false
        }
    }
}
