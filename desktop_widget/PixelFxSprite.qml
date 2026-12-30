import QtQuick
import "VillageConfig.js" as Config

// Reusable, lightweight horizontal pixel-art sprite-strip player for curated
// MIT-licensed pixelfx ambient overlays stored under app/assets/pixelfx/.
// Renders with smooth: false and respects simRunning so paused scenes idle at 0% CPU.
Item {
    id: root

    property string fxName: ""
    property int frameCount: 1
    property int frameWidth: 64
    property int frameHeight: 64
    property int fps: 8
    property real spriteScale: 0.45
    property bool simRunning: true
    property bool mirrorX: false
    property int frameOffset: 0
    property real centerX: 0
    property real centerY: 0
    property bool nightOnly: false
    property bool isNight: false
    property bool dayOnly: false
    property bool rainHidden: false
    property bool isRaining: false
    property Item simClock: null
    property bool ecoActive: false

    // Internal animation state (coalesced onto shared world simClock when attached)
    property int _timerFrame: 0
    readonly property int currentFrame: (root.simClock && root.simClock.simTime !== undefined)
        ? ((root.shouldShow && root.frameCount > 1)
            ? ((Math.floor(root.simClock.simTime * (root.ecoActive ? Math.max(3, Math.round(root.fps * 0.5)) : Math.max(1, root.fps))) + root.frameOffset) % root.frameCount + root.frameCount) % root.frameCount
            : ((root.frameOffset % Math.max(1, root.frameCount)) + Math.max(1, root.frameCount)) % Math.max(1, root.frameCount))
        : root._timerFrame

    readonly property bool inViewport: !(root.simClock && root.simClock.viewLeft !== undefined)
        || (root.centerX >= (root.simClock.viewLeft - 96)
            && root.centerX <= (root.simClock.viewRight + 96)
            && root.centerY >= (root.simClock.viewTop - 96)
            && root.centerY <= (root.simClock.viewBottom + 96))

    readonly property bool shouldShow: root.fxName !== ""
        && root.inViewport
        && (!root.nightOnly || root.isNight)
        && (!root.dayOnly || !root.isNight)
        && (!root.rainHidden || !root.isRaining)

    visible: shouldShow
    width: Math.max(1, Math.round(frameWidth * spriteScale))
    height: Math.max(1, Math.round(frameHeight * spriteScale))
    x: Math.round(centerX - width / 2)
    y: Math.round(centerY - height / 2)

    Component.onCompleted: {
        if (frameCount > 0) {
            _timerFrame = ((frameOffset % frameCount) + frameCount) % frameCount;
        }
    }

    Timer {
        interval: Math.max(40, Math.round(1000 / Math.max(1, root.fps)))
        running: !root.simClock && root.simRunning && root.visible && root.shouldShow && root.frameCount > 1
        repeat: true
        onTriggered: {
            root._timerFrame = (root._timerFrame + 1) % root.frameCount;
        }
    }

    Item {
        width: root.width
        height: root.height
        transform: Scale {
            origin.x: root.width / 2
            xScale: root.mirrorX ? -1 : 1
        }

        Item {
            id: clipper
            width: root.frameWidth
            height: root.frameHeight
            scale: root.spriteScale
            transformOrigin: Item.TopLeft
            clip: true

            Image {
                source: root.fxName !== "" ? Config.assetUrl("pixelfx/" + root.fxName + ".png") : ""
                smooth: false
                fillMode: Image.Pad
                x: -root.currentFrame * root.frameWidth
                y: 0
            }
        }
    }
}
