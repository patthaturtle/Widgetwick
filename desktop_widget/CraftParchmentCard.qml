import QtQuick
import "VillageConfig.js" as Config

Item {
    id: cardRoot
    default property alias content: inner.data

    BorderImage {
        anchors.fill: parent
        source: Config.assetUrl("ui/parchment_card_9s.png")
        border.left: 20
        border.right: 20
        border.top: 20
        border.bottom: 20
        horizontalTileMode: BorderImage.Stretch
        verticalTileMode: BorderImage.Stretch
    }

    Item {
        id: inner
        anchors.fill: parent
    }
}
