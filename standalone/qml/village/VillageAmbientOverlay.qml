import QtQuick
import "VillageConfig.js" as Config

Item {
    id: root

    property bool simRunning: true
    property bool isNight: false
    property bool isRaining: false
    property bool isSnowing: false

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

    Timer {
        interval: 80
        running: root.simRunning && (root.butterflies.length > 0 || root.songbirds.length > 0)
        repeat: true
        onTriggered: {
            root.animTime += 0.08;
            root.wingFrame = Math.floor(root.animTime * 7.5) % 3;
        }
    }

    Timer {
        interval: 165
        running: root.simRunning && root.campfires.length > 0
        repeat: true
        onTriggered: root.fireFrame = (root.fireFrame + 1) % 4
    }

    // 1. Animated 16x16 Campfires (CC0 OGA_Campfire)
    Repeater {
        model: root.campfires
        delegate: Item {
            required property var modelData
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
    Repeater {
        model: root.songbirds
        delegate: Item {
            required property var modelData
            visible: !root.isNight && !root.isRaining

            property real cycle: (root.animTime * 0.45 + (modelData.phase || 0)) % 6.4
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

            // Soft ground shadow
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter
                y: 13 - parent.arcY
                width: parent.isHopping ? 7 : 9
                height: 3
                radius: 2
                color: "#28000000"
            }

            Item {
                width: 16
                height: 16
                clip: true
                transform: [
                    Rotation {
                        origin.x: 8
                        origin.y: 13
                        angle: parent.peckAngle
                    },
                    Scale {
                        origin.x: 8
                        origin.y: 13
                        // winter_birds.png sprites face LEFT by default -> 1 = left, -1 = right
                        xScale: parent.facingLeft ? 1 : -1
                        yScale: parent.isHopping ? 1.08 : 1.0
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

    // 3. Fluttering Daytime Butterflies (CC-BY 3.0 / OGA-BY OGA_Butterfly)
    Repeater {
        model: root.butterflies
        delegate: Item {
            required property var modelData
            visible: !root.isNight && !root.isRaining && !root.isSnowing

            property real t: root.animTime * (modelData.speed || 0.75) + (modelData.phase || 0)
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

    // 4. Curated MIT-licensed pixelfx ambient overlays (app/assets/pixelfx/)
    Repeater {
        model: root.pixelFx
        delegate: PixelFxSprite {
            required property var modelData
            readonly property var meta: root.pixelFxMeta[modelData.name] || { frames: 1, w: 64, h: 64, fps: 8 }
            fxName: modelData.name || ""
            frameCount: meta.frames
            frameWidth: meta.w
            frameHeight: meta.h
            fps: modelData.fps !== undefined ? modelData.fps : meta.fps
            spriteScale: modelData.scale !== undefined ? modelData.scale : 0.42
            centerX: modelData.x
            centerY: modelData.y
            z: modelData.z !== undefined ? modelData.z : 0
            opacity: modelData.opacity !== undefined ? modelData.opacity : 0.92
            mirrorX: !!modelData.mirrorX
            frameOffset: modelData.offset || 0
            nightOnly: !!modelData.nightOnly
            dayOnly: !!modelData.dayOnly
            rainHidden: !!modelData.rainHidden
            isNight: root.isNight
            isRaining: root.isRaining
            simRunning: root.simRunning
        }
    }
}
