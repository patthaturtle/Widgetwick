import QtQuick
import "VillageConfig.js" as Config

Item {
    id: root

    property bool simRunning: true
    property bool ecoActive: false
    property string graphicsTier: "normal"
    readonly property bool ultraActive: !ecoActive && graphicsTier === "ultra"
    property bool isNight: false
    property bool isRaining: false
    property bool isSnowing: false
    // Optional world container for true Y-sorting of campfires, songbirds, and pixelFx
    // as direct siblings alongside villagers and depth slices.
    property Item worldTarget: null

    function attachWorldItem(obj) {
        if (obj) obj.parent = root.worldTarget ? root.worldTarget : root;
    }

    function detachWorldItem(obj) {
        if (obj) obj.parent = null;
    }

    onWorldTargetChanged: {
        var insts = [campfireInst, songbirdInst, pixelFxInst];
        for (var k = 0; k < insts.length; k++) {
            var inst = insts[k];
            for (var i = 0; i < inst.count; i++) {
                root.attachWorldItem(inst.objectAt(i));
            }
        }
    }

    // Array of { x, y, rx, ry, speed, phase } — clear daytime butterflies (16x32 OGA_Butterfly)
    property var butterflies: []
    // Array of { x, y, col, row, hopRange, phase } — perched/hopping 16x16 songbirds (OGA_Winter_Birds)
    property var songbirds: []
    // Array of { x, y, scale } — 4-frame animated 16x16 campfire flames (OGA_Campfire)
    property var campfires: []
    // Array of { name, x, y, scale, opacity, mirrorX, nightOnly, dayOnly, rainHidden, z, offset }
    // — curated MIT-licensed pixelfx ambient accents (loaded from app/assets/pixelfx/)
    property var pixelFx: []

    readonly property var pixelFxMeta: ({
        "spirit_flame":  { frames: 24, w: 70,  h: 92,  fps: 8  },
        "wisp":          { frames: 26, w: 117, h: 87,  fps: 8  },
        "bat":           { frames: 24, w: 97,  h: 59,  fps: 10 },
        "ghost":         { frames: 19, w: 72,  h: 73,  fps: 8  },
        "fish_school":   { frames: 29, w: 120, h: 72,  fps: 6  },
        "jellyfish":     { frames: 26, w: 69,  h: 97,  fps: 8  },
        "frog":          { frames: 21, w: 60,  h: 48,  fps: 8  },
        "rune_circle":   { frames: 32, w: 112, h: 82,  fps: 8  },
        "spark_arc":     { frames: 20, w: 92,  h: 103, fps: 10 },
        "crystal_shard": { frames: 26, w: 42,  h: 60,  fps: 8  }
    })

    property real animTime: 0.0
    property int fireFrame: 0
    property int wingFrame: 0
    property real _ambAccum: 0.0
    property real _fireAccum: 0.0

    Connections {
        target: (root.worldTarget && root.worldTarget.simTick !== undefined) ? root.worldTarget : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            if (!root.ecoActive && (root.butterflies.length > 0 || root.songbirds.length > 0)) {
                root._ambAccum += dt;
                var ambStep = root.ultraActive ? 0.05 : 0.08;
                if (root._ambAccum >= ambStep) {
                    root.animTime += root._ambAccum;
                    root._ambAccum = 0.0;
                    root.wingFrame = Math.floor(root.animTime * 7.5) % 3;
                }
            }
            if (root.campfires.length > 0) {
                root._fireAccum += dt;
                var fireStep = root.ecoActive ? 0.25 : (root.ultraActive ? 0.11 : 0.165);
                if (root._fireAccum >= fireStep) {
                    root._fireAccum = 0.0;
                    root.fireFrame = (root.fireFrame + 1) % 4;
                }
            }
        }
    }

    // 1. Animated 16x16 Campfires (CC0 OGA_Campfire) — direct children of worldTarget for Y-sorting
    Instantiator {
        id: campfireInst
        model: root.campfires
        onObjectAdded: function(index, object) { root.attachWorldItem(object); }
        onObjectRemoved: function(index, object) { root.detachWorldItem(object); }
        delegate: Item {
            required property var modelData
            readonly property bool inViewport: !(root.worldTarget && root.worldTarget.viewLeft !== undefined)
                || (modelData.x >= (root.worldTarget.viewLeft - 64)
                    && modelData.x <= (root.worldTarget.viewRight + 64)
                    && modelData.y >= (root.worldTarget.viewTop - 64)
                    && modelData.y <= (root.worldTarget.viewBottom + 64))
            visible: inViewport
            property real sc: modelData.scale !== undefined ? modelData.scale : 1.0
            width: 16
            height: 16
            x: Math.round(modelData.x - 8)
            y: Math.round(modelData.y - 12)
            z: Math.round(modelData.y)
            scale: sc
            transformOrigin: Item.Bottom
            clip: true

            Image {
                source: Config.addonUrl("OGA_Campfire/campfire_16x16.png")
                smooth: false
                fillMode: Image.Pad
                x: -root.fireFrame * 16
                y: 0
            }
        }
    }

    // 2. Perched & Hopping 16x16 Songbirds (CC0 OGA_Winter_Birds — sprites face LEFT by default)
    // Mounted directly into worldTarget for true Y-sorting with villagers and props.
    Instantiator {
        id: songbirdInst
        model: root.songbirds
        onObjectAdded: function(index, object) { root.attachWorldItem(object); }
        onObjectRemoved: function(index, object) { root.detachWorldItem(object); }
        delegate: Item {
            id: songbirdItem
            required property var modelData
            readonly property bool inViewport: !(root.worldTarget && root.worldTarget.viewLeft !== undefined)
                || (modelData.x >= (root.worldTarget.viewLeft - 64)
                    && modelData.x <= (root.worldTarget.viewRight + 64)
                    && modelData.y >= (root.worldTarget.viewTop - 64)
                    && modelData.y <= (root.worldTarget.viewBottom + 64))
            visible: !root.ecoActive && !root.isNight && !root.isRaining && inViewport

            property real cycle: visible ? ((root.animTime * 0.45 + (modelData.phase || 0)) % 6.4) : 0.0
            // Pause/peck 0..2.2, two quick hops right 2.2..3.2, pause/peck 3.2..5.4, two quick hops left 5.4..6.4
            property bool movingRight: cycle >= 2.2 && cycle < 3.2
            property bool movingLeft: cycle >= 5.4
            property bool isHopping: movingRight || movingLeft
            property real hopT: {
                if (cycle < 2.2) return 0.0;
                if (cycle < 3.2) return (cycle - 2.2) / 1.0;
                if (cycle < 5.4) return 1.0;
                return 1.0 - (cycle - 5.4) / 1.0;
            }
            property real arcY: {
                if (movingRight) {
                    var u = ((cycle - 2.2) * 2.0) % 1.0;
                    return -Math.sin(u * Math.PI) * 3.8;
                }
                if (movingLeft) {
                    var v = ((cycle - 5.4) * 2.0) % 1.0;
                    return -Math.sin(v * Math.PI) * 3.8;
                }
                return 0.0;
            }
            // Subtle pecking head-dip while perched
            property real peckAngle: {
                if (isHopping) return -8.0;
                var p = (cycle < 2.2) ? cycle : (cycle - 3.2);
                if ((p >= 0.7 && p < 0.95) || (p >= 1.15 && p < 1.4)) return -14.0;
                return 0.0;
            }
            // Face the direction of travel: right during 2.2..5.4, left during 5.4..6.4 and 0..2.2
            property bool facingLeft: cycle < 2.2 || cycle >= 5.4
            property real range: modelData.hopRange !== undefined ? modelData.hopRange : 14.0

            width: 16
            height: 16
            x: Math.round(modelData.x + (hopT - 0.5) * range - 8)
            y: Math.round(modelData.y - 14 + arcY)
            z: Math.round(modelData.y)

            // Crisp stepped pixel ground shadow (locked to ground plane)
            Item {
                x: 0
                y: Math.round(songbirdItem.modelData.y) - 1 - songbirdItem.y
                width: 16
                height: 3

                Rectangle {
                    x: songbirdItem.isHopping ? 6 : 5
                    y: 0
                    width: songbirdItem.isHopping ? 4 : 6
                    height: 1
                    antialiasing: false
                    color: "#24000000"
                }
                Rectangle {
                    x: songbirdItem.isHopping ? 5 : 4
                    y: 1
                    width: songbirdItem.isHopping ? 6 : 8
                    height: 1
                    antialiasing: false
                    color: "#30000000"
                }
                Rectangle {
                    x: songbirdItem.isHopping ? 6 : 5
                    y: 2
                    width: songbirdItem.isHopping ? 4 : 6
                    height: 1
                    antialiasing: false
                    color: "#24000000"
                }
            }

            Item {
                width: 16
                height: 16
                clip: true
                transform: [
                    Rotation {
                        origin.x: 8
                        origin.y: 13
                        angle: songbirdItem.peckAngle
                    },
                    Scale {
                        origin.x: 8
                        origin.y: 13
                        // winter_birds.png sprites face LEFT by default -> 1 = left, -1 = right
                        xScale: songbirdItem.facingLeft ? 1 : -1
                        yScale: songbirdItem.isHopping ? 1.08 : 1.0
                    }
                ]

                Image {
                    source: Config.addonUrl("OGA_Winter_Birds/winter_birds.png")
                    smooth: false
                    fillMode: Image.Pad
                    x: -(modelData.col || 0) * 16
                    y: -(modelData.row || 0) * 16
                }
            }
        }
    }

    // 3. Fluttering Daytime Butterflies (CC-BY 3.0 / OGA-BY OGA_Butterfly; hidden in Eco Mode & culled off-screen)
    Repeater {
        model: root.butterflies
        delegate: Item {
            required property var modelData
            readonly property bool inViewport: !(root.worldTarget && root.worldTarget.viewLeft !== undefined)
                || (modelData.x >= (root.worldTarget.viewLeft - 72)
                    && modelData.x <= (root.worldTarget.viewRight + 72)
                    && modelData.y >= (root.worldTarget.viewTop - 72)
                    && modelData.y <= (root.worldTarget.viewBottom + 72))
            visible: !root.ecoActive && !root.isNight && !root.isRaining && !root.isSnowing && inViewport

            property real t: visible ? (root.animTime * (modelData.speed || 0.75) + (modelData.phase || 0)) : 0.0
            property real rx: modelData.rx || 26
            property real ry: modelData.ry || 14
            property real px: modelData.x + Math.sin(t) * rx
            property real py: modelData.y + Math.sin(t * 2.0) * ry * 0.55
            property real vx: Math.cos(t) * rx
            property real vy: Math.cos(t * 2.0) * ry * 1.1
            // butterfly.png rows: 0=up, 1=right, 2=down, 3=left (or standard 4-dir)
            property int dirRow: {
                if (Math.abs(vx) >= Math.abs(vy)) {
                    return (vx >= 0) ? 1 : 3;
                }
                return (vy >= 0) ? 2 : 0;
            }

            width: 16
            height: 24
            x: Math.round(px - 8)
            y: Math.round(py - 16)
            z: Math.round(py) + 12
            clip: true

            Image {
                source: Config.addonUrl("OGA_Butterfly/PNG/16x32/butterfly.png")
                smooth: false
                fillMode: Image.Pad
                x: -root.wingFrame * 16
                y: -parent.dirRow * 32 - 4
            }
        }
    }

    // 3b. Extra Ultra-only companion butterflies (doubles daytime meadow life!)
    Repeater {
        model: root.ultraActive ? root.butterflies : []
        delegate: Item {
            required property var modelData
            visible: root.ultraActive && !root.isNight && !root.isRaining && !root.isSnowing

            property real t: root.animTime * ((modelData.speed || 0.75) * 1.15) + ((modelData.phase || 0) + 2.6)
            property real rx: (modelData.rx || 26) * 0.92
            property real ry: (modelData.ry || 14) * 1.08
            property real px: (modelData.x + 28) + Math.sin(t) * rx
            property real py: (modelData.y - 14) + Math.sin(t * 2.0) * ry * 0.55
            property real vx: Math.cos(t) * rx
            property real vy: Math.cos(t * 2.0) * ry * 1.1
            property int dirRow: {
                if (Math.abs(vx) >= Math.abs(vy)) {
                    return (vx >= 0) ? 1 : 3;
                }
                return (vy >= 0) ? 2 : 0;
            }

            width: 16
            height: 24
            x: Math.round(px - 8)
            y: Math.round(py - 16)
            z: Math.round(py) + 12
            clip: true

            Image {
                source: Config.addonUrl("OGA_Butterfly/PNG/16x32/butterfly.png")
                smooth: false
                fillMode: Image.Pad
                x: -root.wingFrame * 16
                y: -parent.dirRow * 32 - 4
            }
        }
    }

    // 4. Curated MIT-licensed pixelfx ambient overlays (app/assets/pixelfx/)
    // Mounted directly into worldTarget for true Y-sorting with villagers and depth slices.
    Instantiator {
        id: pixelFxInst
        model: root.pixelFx
        onObjectAdded: function(index, object) { root.attachWorldItem(object); }
        onObjectRemoved: function(index, object) { root.detachWorldItem(object); }
        delegate: Item {
            id: fxWrap
            required property var modelData
            property real driftX: 0
            property real driftY: 0
            property bool flared: false
            readonly property bool isInteractiveWisp: (modelData.name === "wisp" || modelData.name === "spirit_flame")
            z: modelData.z !== undefined ? modelData.z : Math.round(modelData.y + fxWrap.driftY)

            Behavior on driftX { NumberAnimation { duration: 900; easing.type: Easing.OutCubic } }
            Behavior on driftY { NumberAnimation { duration: 900; easing.type: Easing.OutCubic } }

            PixelFxSprite {
                id: fxSprite
                readonly property var meta: root.pixelFxMeta[fxWrap.modelData.name] || { frames: 1, w: 64, h: 64, fps: 8 }
                fxName: fxWrap.modelData.name || ""
                frameCount: meta.frames
                frameWidth: meta.w
                frameHeight: meta.h
                fps: fxWrap.modelData.fps !== undefined ? fxWrap.modelData.fps : meta.fps
                spriteScale: (fxWrap.modelData.scale !== undefined ? fxWrap.modelData.scale : 0.42) * (fxWrap.flared ? 1.28 : 1.0)
                centerX: fxWrap.modelData.x + fxWrap.driftX
                centerY: fxWrap.modelData.y + fxWrap.driftY
                opacity: fxWrap.flared ? 1.0 : (fxWrap.modelData.opacity !== undefined ? fxWrap.modelData.opacity : 0.92)
                mirrorX: !!fxWrap.modelData.mirrorX
                frameOffset: fxWrap.modelData.offset || 0
                nightOnly: !!fxWrap.modelData.nightOnly
                dayOnly: !!fxWrap.modelData.dayOnly
                rainHidden: !!fxWrap.modelData.rainHidden
                isNight: root.isNight
                isRaining: root.isRaining
                simRunning: root.simRunning
                simClock: root.worldTarget
                ecoActive: root.ecoActive

                Behavior on spriteScale { NumberAnimation { duration: 260; easing.type: Easing.OutBack } }

                MouseArea {
                    anchors.fill: parent
                    enabled: fxWrap.isInteractiveWisp && fxSprite.visible
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        fxWrap.flared = true;
                        var ang = Math.random() * Math.PI * 2;
                        var dist = 16 + Math.random() * 22;
                        fxWrap.driftX = Math.max(-36, Math.min(36, fxWrap.driftX + Math.cos(ang) * dist));
                        fxWrap.driftY = Math.max(-28, Math.min(28, fxWrap.driftY + Math.sin(ang) * dist));
                        flareResetTimer.restart();
                    }
                }
            }

            Timer {
                id: flareResetTimer
                interval: 420
                repeat: false
                onTriggered: fxWrap.flared = false
            }
        }
    }
}
