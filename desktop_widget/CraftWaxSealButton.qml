import QtQuick
import "VillageConfig.js" as Config

Item {
    id: sealBtn
    property string variant: "close" // "close" | "plain"
    property string labelText: ""
    property real uiScale: 1.0
    property string tooltipText: ""
    signal clicked()

    implicitWidth: Math.round(28 * uiScale)
    implicitHeight: Math.round(28 * uiScale)
    width: implicitWidth
    height: implicitHeight

    Image {
        id: sealImg
        anchors.fill: parent
        source: Config.assetUrl(variant === "close" ? "ui/wax_seal_close.png" : "ui/wax_seal_plain.png")
        fillMode: Image.PreserveAspectFit
        mipmap: true
        scale: sealMa.pressed ? 0.92 : (sealMa.containsMouse ? 1.07 : 1.0)
        Behavior on scale { NumberAnimation { duration: 100; easing.type: Easing.OutCubic } }
    }

    Text {
        visible: sealBtn.labelText !== ""
        anchors.centerIn: parent
        text: sealBtn.labelText
        font.family: CraftTheme.bodyFont
        font.pixelSize: Math.max(7, Math.round(9 * sealBtn.uiScale))
        font.bold: true
        color: "#fff5e4"
    }

    MouseArea {
        id: sealMa
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: sealBtn.clicked()
    }
}
