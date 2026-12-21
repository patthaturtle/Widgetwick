import QtQuick
import "VillageConfig.js" as Config

Image {
    id: iconRoot
    property string iconName: ""
    source: iconName !== "" ? Config.assetUrl("ui/icons/" + iconName + ".png") : ""
    fillMode: Image.PreserveAspectFit
    mipmap: true
    asynchronous: false
}
