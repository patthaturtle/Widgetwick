import QtQuick
import QtQuick.Controls
import "VillageConfig.js" as Config

// Handcrafted Merchant Guild Ledger modal displaying optional FX & Crypto market rates.
Item {
    id: root

    property var marketService: null
    property real s: 1.0
    property bool open: false

    visible: opacity > 0
    opacity: open ? 1 : 0
    Behavior on opacity { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }

    anchors.fill: parent
    z: 10000

    Rectangle {
        anchors.fill: parent
        color: "#b00a0e14"
        MouseArea {
            anchors.fill: parent
            onClicked: root.open = false
        }
    }

    CraftTimberFrame {
        width: Math.min(parent.width - 24 * root.s, 420 * root.s)
        height: Math.min(parent.height - 16 * root.s, 290 * root.s)
        anchors.centerIn: parent
        uiScale: root.s
        contentPaddingH: Math.round(20 * root.s)
        contentPaddingV: Math.round(16 * root.s)
        onCloseClicked: root.open = false

        MouseArea { anchors.fill: parent }

        Column {
            anchors.fill: parent
            spacing: 7 * root.s

            Item {
                width: parent.width
                height: 28 * root.s

                Column {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 1 * root.s

                    Text {
                        text: "Merchant Guild Ledger"
                        color: CraftTheme.inkDark
                        font.family: CraftTheme.displayFont
                        font.pixelSize: Math.max(10, Math.round(13 * root.s))
                        font.bold: true
                    }

                    Text {
                        text: root.marketService
                            ? (root.marketService.statusText + (root.marketService.lastUpdated ? (" · " + root.marketService.lastUpdated) : ""))
                            : "Market ticker off"
                        color: (root.marketService && root.marketService.hasError) ? CraftTheme.waxRed : CraftTheme.inkMuted
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: Math.max(7, Math.round(9 * root.s))
                    }
                }

                CraftActionButton {
                    anchors.right: parent.right
                    anchors.rightMargin: 16 * root.s
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Refresh"
                    uiScale: root.s * 0.80
                    minWidth: Math.round(62 * root.s)
                    onClicked: if (root.marketService) root.marketService.refreshNow()
                }
            }

            Rectangle { width: parent.width; height: 1; color: CraftTheme.inkRule }

            Item {
                width: parent.width
                height: Math.max(40 * root.s, parent.height - 46 * root.s)

                Text {
                    anchors.centerIn: parent
                    visible: !root.marketService || !root.marketService.entries || root.marketService.entries.length === 0
                    text: (root.marketService && root.marketService.enabled)
                        ? "Consulting trade ledgers..."
                        : "Enable Merchant Guild in Live Feeds."
                    color: CraftTheme.inkMuted
                    font.family: CraftTheme.bodyFont
                    font.pixelSize: Math.max(8, Math.round(10 * root.s))
                }

                ListView {
                    anchors.fill: parent
                    clip: true
                    boundsBehavior: Flickable.StopAtBounds
                    model: (root.marketService && root.marketService.entries) ? root.marketService.entries : []
                    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded; width: 4 * root.s }

                    delegate: Item {
                        required property var modelData
                        required property int index
                        width: ListView.view.width - 4 * root.s
                        height: 36 * root.s

                        Rectangle {
                            anchors.fill: parent
                            color: index % 2 === 1 ? CraftTheme.parchmentRowBg : "transparent"
                        }
                        Rectangle {
                            anchors.left: parent.left; anchors.right: parent.right; anchors.bottom: parent.bottom
                            height: 1; color: CraftTheme.inkRule; opacity: 0.7
                        }

                        Row {
                            anchors.left: parent.left
                            anchors.leftMargin: 6 * root.s
                            anchors.verticalCenter: parent.verticalCenter
                            spacing: 6 * root.s

                            Text {
                                text: modelData.symbol || ""
                                color: CraftTheme.inkDark
                                font.family: CraftTheme.serifFont
                                font.pixelSize: Math.max(9, Math.round(11 * root.s))
                                font.bold: true
                            }
                            Text {
                                text: modelData.name || ""
                                color: CraftTheme.inkMuted
                                font.family: CraftTheme.bodyFont
                                font.pixelSize: Math.max(7, Math.round(9 * root.s))
                                anchors.verticalCenter: parent.verticalCenter
                            }
                        }

                        Row {
                            anchors.right: parent.right
                            anchors.rightMargin: 6 * root.s
                            anchors.verticalCenter: parent.verticalCenter
                            spacing: 10 * root.s

                            Text {
                                text: modelData.priceStr || ""
                                color: CraftTheme.inkDark
                                font.family: CraftTheme.serifFont
                                font.pixelSize: Math.max(9, Math.round(11 * root.s))
                                font.bold: true
                            }
                            Text {
                                text: modelData.changeStr || ""
                                color: modelData.isUp ? CraftTheme.forestGreen : CraftTheme.waxRed
                                font.family: CraftTheme.bodyFont
                                font.pixelSize: Math.max(8, Math.round(10 * root.s))
                                font.bold: true
                                width: 46 * root.s
                                horizontalAlignment: Text.AlignRight
                            }
                        }
                    }
                }
            }
        }
    }
}
