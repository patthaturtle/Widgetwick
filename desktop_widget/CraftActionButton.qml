import QtQuick
import "VillageConfig.js" as Config

Item {
    id: actBtn
    property string text: ""
    property string iconName: ""
    property string badgeText: ""
    property real uiScale: 1.0
    property real minWidth: Math.round(64 * uiScale)
    signal clicked()

    implicitWidth: Math.max(minWidth, contentRow.implicitWidth + Math.round(54 * uiScale))
    implicitHeight: Math.round(28 * uiScale)
    width: implicitWidth
    height: implicitHeight
    opacity: enabled ? 1.0 : 0.74

    BorderImage {
        id: bg
        anchors.fill: parent
        source: Config.assetUrl("ui/btn_action_oak_9s.png")
        border.left: 26
        border.right: 26
        border.top: 8
        border.bottom: 8
        horizontalTileMode: BorderImage.Stretch
        verticalTileMode: BorderImage.Stretch
        scale: ma.pressed ? 0.97 : (ma.containsMouse ? 1.02 : 1.0)
        Behavior on scale { NumberAnimation { duration: 90; easing.type: Easing.OutCubic } }
    }

    // Subtle candlelit hover glaze
    Rectangle {
        anchors.fill: bg
        anchors.margins: 2
        radius: Math.round(4 * actBtn.uiScale)
        color: ma.pressed ? "#28000000" : (ma.containsMouse ? "#20ffdf9e" : "transparent")
        Behavior on color { ColorAnimation { duration: 90 } }
    }

    Row {
        id: contentRow
        anchors.centerIn: parent
        anchors.verticalCenterOffset: ma.pressed ? 1 : 0
        spacing: Math.round(5 * actBtn.uiScale)

        CraftIcon {
            visible: actBtn.iconName !== ""
            iconName: actBtn.iconName
            width: Math.round(14 * actBtn.uiScale)
            height: Math.round(14 * actBtn.uiScale)
            anchors.verticalCenter: parent.verticalCenter
        }

        Text {
            text: actBtn.text
            font.family: CraftTheme.bodyFont
            font.pixelSize: Math.max(10, Math.round(10.5 * actBtn.uiScale))
            font.bold: true
            color: ma.containsMouse ? "#ffffff" : "#f5f2eb"
            style: Text.Outline
            styleColor: "#cc0a0c0f"
            anchors.verticalCenter: parent.verticalCenter
        }
    }

    // Optional wax-seal count badge on top-right
    Item {
        visible: actBtn.badgeText !== ""
        width: Math.round(18 * actBtn.uiScale)
        height: Math.round(18 * actBtn.uiScale)
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.rightMargin: -Math.round(4 * actBtn.uiScale)
        anchors.topMargin: -Math.round(5 * actBtn.uiScale)
        z: 5

        Image {
            anchors.fill: parent
            source: Config.assetUrl("ui/wax_seal_plain.png")
            fillMode: Image.PreserveAspectFit
            mipmap: true
        }
        Text {
            anchors.centerIn: parent
            text: actBtn.badgeText
            font.family: CraftTheme.bodyFont
            font.pixelSize: Math.max(7, Math.round(8 * actBtn.uiScale))
            font.bold: true
            color: "#fff6e5"
        }
    }

    MouseArea {
        id: ma
        anchors.fill: parent
        enabled: actBtn.enabled
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: actBtn.clicked()
    }
}
