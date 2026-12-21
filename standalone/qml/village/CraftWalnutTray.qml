import QtQuick
import "VillageConfig.js" as Config

Item {
    id: trayRoot
    property real uiScale: 1.0
    property bool usePlank: false
    property real borderSlice: usePlank ? 10 : 30
    property real trayOpacity: 1.0
    default property alias content: innerBox.data

    Rectangle {
        anchors.fill: trayImg
        anchors.topMargin: 3
        anchors.margins: 1
        radius: Math.round(6 * trayRoot.uiScale)
        color: "#52080503"
        opacity: trayRoot.trayOpacity
    }

    BorderImage {
        id: trayImg
        anchors.fill: parent
        opacity: trayRoot.trayOpacity
        source: Config.assetUrl(trayRoot.usePlank ? "ui/plank_walnut_9s.png" : "ui/frame_walnut_iron_9s.png")
        border.left: trayRoot.borderSlice
        border.right: trayRoot.borderSlice
        border.top: trayRoot.borderSlice
        border.bottom: trayRoot.borderSlice
        horizontalTileMode: BorderImage.Stretch
        verticalTileMode: BorderImage.Stretch
    }

    Item {
        id: innerBox
        anchors.fill: parent
    }
}
