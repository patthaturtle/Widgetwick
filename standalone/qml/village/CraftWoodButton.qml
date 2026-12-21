import QtQuick
import "VillageConfig.js" as Config

Item {
    id: tileBtn
    property string iconName: ""
    property string fallbackLabel: ""
    property string label: ""
    property bool active: false
    property real uiScale: 1.0
    property real tileOpacity: 1.0
    property string badgeText: ""
    property bool showTooltip: false
    property real iconScale: 0.64
    signal clicked()

    implicitWidth: Math.round(30 * uiScale)
    implicitHeight: Math.round(30 * uiScale)
    width: implicitWidth
    height: implicitHeight

    readonly property bool hovered: ma.containsMouse
    readonly property bool pressed: ma.pressed

    Image {
        id: tileBg
        anchors.fill: parent
        opacity: tileBtn.tileOpacity
        mipmap: true
        source: {
            if (tileBtn.pressed) return Config.assetUrl("ui/btn_tile_pressed.png");
            if (tileBtn.active) return Config.assetUrl("ui/btn_tile_active.png");
            if (tileBtn.hovered) return Config.assetUrl("ui/btn_tile_hover.png");
            return Config.assetUrl("ui/btn_tile_idle.png");
        }
    }

    CraftIcon {
        visible: tileBtn.iconName !== ""
        iconName: tileBtn.iconName
        width: Math.round(parent.width * tileBtn.iconScale)
        height: Math.round(parent.height * tileBtn.iconScale)
        anchors.centerIn: parent
        anchors.verticalCenterOffset: tileBtn.pressed ? 1 : 0
        opacity: tileBtn.active ? 1.0 : (tileBtn.hovered ? 1.0 : 0.92)
    }

    Text {
        visible: tileBtn.iconName === "" && tileBtn.fallbackLabel !== ""
        anchors.centerIn: parent
        anchors.verticalCenterOffset: tileBtn.pressed ? 1 : 0
        text: tileBtn.fallbackLabel
        font.family: CraftTheme.displayFont
        font.pixelSize: Math.max(9, Math.round(12 * tileBtn.uiScale))
        font.bold: true
        color: tileBtn.active ? CraftTheme.woodGoldBright : CraftTheme.woodInk
    }

    // Stamped wax-seal notification badge (e.g. "+3h" or "!")
    Item {
        visible: tileBtn.badgeText !== ""
        width: Math.max(Math.round(15 * tileBtn.uiScale), badgeLbl.implicitWidth + Math.round(6 * tileBtn.uiScale))
        height: Math.round(15 * tileBtn.uiScale)
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.rightMargin: -Math.round(4 * tileBtn.uiScale)
        anchors.topMargin: -Math.round(4 * tileBtn.uiScale)
        z: 5

        Image {
            anchors.fill: parent
            source: Config.assetUrl("ui/wax_seal_plain.png")
            fillMode: Image.PreserveAspectFit
            mipmap: true
        }
        Text {
            id: badgeLbl
            anchors.centerIn: parent
            text: tileBtn.badgeText
            font.family: CraftTheme.bodyFont
            font.pixelSize: Math.max(7, Math.round(8 * tileBtn.uiScale))
            font.bold: true
            color: "#fff6e5"
        }
    }

    // Handcrafted parchment tooltip above button
    Rectangle {
        visible: tileBtn.showTooltip && tileBtn.hovered && tileBtn.label !== ""
        z: 30
        width: tipText.implicitWidth + Math.round(14 * tileBtn.uiScale)
        height: Math.round(21 * tileBtn.uiScale)
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: Math.round(6 * tileBtn.uiScale)
        radius: Math.round(4 * tileBtn.uiScale)
        color: "#f226180f"
        border.width: 1
        border.color: "#c89d60"

        Text {
            id: tipText
            anchors.centerIn: parent
            text: tileBtn.label
            font.family: CraftTheme.serifFont
            font.pixelSize: Math.max(8, Math.round(10 * tileBtn.uiScale))
            font.bold: true
            color: CraftTheme.woodInk
        }
    }

    MouseArea {
        id: ma
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: tileBtn.clicked()
    }
}
