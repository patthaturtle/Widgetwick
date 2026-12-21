import QtQuick
import "VillageConfig.js" as Config

Item {
    id: frameRoot
    property real uiScale: 1.0
    property bool showCloseButton: true
    property real contentPaddingH: Math.round(22 * uiScale)
    property real contentPaddingV: Math.round(20 * uiScale)
    default property alias content: innerContainer.data
    signal closeClicked()

    // Soft grounded ambient shadow beneath the carved oak frame
    Rectangle {
        anchors.fill: frameImg
        anchors.margins: 2
        anchors.topMargin: 5
        radius: Math.round(8 * frameRoot.uiScale)
        color: "#660a0604"
    }

    BorderImage {
        id: frameImg
        anchors.fill: parent
        source: Config.assetUrl("ui/frame_oak_brass_9s.png")
        border.left: 30
        border.right: 30
        border.top: 30
        border.bottom: 30
        horizontalTileMode: BorderImage.Stretch
        verticalTileMode: BorderImage.Stretch
    }

    // Inner parchment safe area
    Item {
        id: innerContainer
        anchors.fill: parent
        anchors.leftMargin: frameRoot.contentPaddingH
        anchors.rightMargin: frameRoot.contentPaddingH
        anchors.topMargin: frameRoot.contentPaddingV
        anchors.bottomMargin: frameRoot.contentPaddingV
    }

    // Stamped crimson wax-seal close button resting on top-right corner
    CraftWaxSealButton {
        visible: frameRoot.showCloseButton
        z: 10
        variant: "close"
        uiScale: frameRoot.uiScale
        width: Math.round(30 * frameRoot.uiScale)
        height: Math.round(30 * frameRoot.uiScale)
        anchors.top: parent.top
        anchors.right: parent.right
        anchors.topMargin: -Math.round(6 * frameRoot.uiScale)
        anchors.rightMargin: -Math.round(6 * frameRoot.uiScale)
        onClicked: frameRoot.closeClicked()
    }
}
