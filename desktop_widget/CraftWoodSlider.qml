import QtQuick
import "VillageConfig.js" as Config

Item {
    id: sliderRoot
    property real value: 0.5
    property real from: 0.0
    property real to: 1.0
    property real stepSize: 0.0
    property real uiScale: 1.0
    signal moved(real newValue)

    implicitWidth: Math.round(160 * uiScale)
    implicitHeight: Math.round(22 * uiScale)
    height: implicitHeight

    readonly property real norm: {
        var span = to - from;
        if (span <= 0) return 0;
        return Math.max(0, Math.min(1, (value - from) / span));
    }

    readonly property real knobSize: Math.round(18 * uiScale)
    readonly property real groovePad: Math.round(6 * uiScale)

    // Carved wood groove
    BorderImage {
        id: grooveImg
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        height: Math.round(12 * sliderRoot.uiScale)
        source: Config.assetUrl("ui/slider_groove_9s.png")
        border.left: 16
        border.right: 16
        border.top: 4
        border.bottom: 4
        horizontalTileMode: BorderImage.Stretch
        verticalTileMode: BorderImage.Stretch
    }

    // Clean brushed-pewter fill inside the carved dark-walnut channel
    Rectangle {
        anchors.left: grooveImg.left
        anchors.leftMargin: sliderRoot.groovePad
        anchors.verticalCenter: grooveImg.verticalCenter
        height: Math.max(3, Math.round(4 * sliderRoot.uiScale))
        width: Math.max(0, (grooveImg.width - sliderRoot.groovePad * 2) * sliderRoot.norm)
        radius: height * 0.5
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0.0; color: "#7c8594" }
            GradientStop { position: 1.0; color: "#d6dde6" }
        }
    }

    // Turned hammered-brass dial knob
    Image {
        id: knobImg
        source: Config.assetUrl("ui/slider_knob_brass.png")
        width: sliderRoot.knobSize
        height: sliderRoot.knobSize
        mipmap: true
        anchors.verticalCenter: parent.verticalCenter
        x: Math.round(sliderRoot.norm * Math.max(0, sliderRoot.width - width))
        scale: dragMa.pressed ? 1.08 : (dragMa.containsMouse ? 1.04 : 1.0)
        Behavior on scale { NumberAnimation { duration: 80; easing.type: Easing.OutCubic } }
    }

    function updateFromX(mx) {
        var usable = Math.max(1, sliderRoot.width - sliderRoot.knobSize);
        var frac = Math.max(0, Math.min(1, (mx - sliderRoot.knobSize * 0.5) / usable));
        var raw = sliderRoot.from + frac * (sliderRoot.to - sliderRoot.from);
        if (sliderRoot.stepSize > 0) {
            raw = Math.round((raw - sliderRoot.from) / sliderRoot.stepSize) * sliderRoot.stepSize + sliderRoot.from;
            raw = Math.max(sliderRoot.from, Math.min(sliderRoot.to, raw));
        }
        sliderRoot.moved(raw);
    }

    MouseArea {
        id: dragMa
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onPressed: function(mouse) { sliderRoot.updateFromX(mouse.x); }
        onPositionChanged: function(mouse) { if (pressed) sliderRoot.updateFromX(mouse.x); }
    }
}
