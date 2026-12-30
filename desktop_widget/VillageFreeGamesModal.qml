import QtQuick
import "VillageConfig.js" as Config
import QtQuick.Controls

Item {
    id: root

    property var deals: []
    property var gamesService: null
    property real s: 1.0
    property bool open: false
    readonly property bool isNight: {
        var h = (new Date()).getHours();
        var m = (new Date()).getMinutes();
        return (h >= 23 || h < 6 || (h === 6 && m < 30));
    }

    visible: opacity > 0
    opacity: open ? 1 : 0
    Behavior on opacity { NumberAnimation { duration: 250; easing.type: Easing.OutCubic } }

    anchors.fill: parent
    z: 10000

    // Backdrop shadow/dimmer (clicking outside closes the window)
    Rectangle {
        anchors.fill: parent
        color: "#b00a0e14"
        MouseArea {
            anchors.fill: parent
            onClicked: root.open = false
        }
    }

    // Scout & Free Games Notice Board Card (Carved Oak & Aged Parchment)
    CraftTimberFrame {
        id: card
        width: Math.min(parent.width - 24 * root.s, 480 * root.s)
        height: Math.min(parent.height - 16 * root.s, 312 * root.s)
        anchors.centerIn: parent
        uiScale: root.s
        contentPaddingH: Math.round(22 * root.s)
        contentPaddingV: Math.round(18 * root.s)
        onCloseClicked: root.open = false

        // Absorb clicks on the parchment area so they don't close the modal
        MouseArea {
            anchors.fill: parent
        }

        Column {
            id: mainCol
            anchors.fill: parent
            spacing: 7 * root.s

            // 1. Scout Profile Header
            Item {
                id: headerRow
                width: parent.width
                height: 38 * root.s

                Row {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.rightMargin: 18 * root.s
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 9 * root.s

                    // Ragnar Avatar Sprite Frame (Warm Vellum Medallion)
                    Rectangle {
                        width: 36 * root.s
                        height: 36 * root.s
                        radius: 18 * root.s
                        color: "#efe2c6"
                        border.width: 1
                        border.color: CraftTheme.inkRule
                        anchors.verticalCenter: parent.verticalCenter
                        clip: true

                        Item {
                            anchors.centerIn: parent
                            width: 16
                            height: 20
                            clip: true
                            scale: 1.6 * root.s
                            transformOrigin: Item.Center

                            Image {
                                source: Config.assetUrl("villager_ragnar.png")
                                smooth: false
                                fillMode: Image.Pad
                                x: 0
                                y: 0
                            }
                        }
                    }

                    // Scout Name & Deal Count / Intel Summary
                    Column {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 1 * root.s

                        Row {
                            spacing: 6 * root.s
                            Text {
                                text: "Ragnar's Notice Board"
                                color: CraftTheme.inkDark
                                font.family: CraftTheme.displayFont
                                font.pixelSize: Math.max(10, Math.round(13 * root.s))
                                font.bold: true
                                anchors.verticalCenter: parent.verticalCenter
                            }
                            Rectangle {
                                anchors.verticalCenter: parent.verticalCenter
                                width: dealCountText.implicitWidth + 10 * root.s
                                height: 16 * root.s
                                radius: 8 * root.s
                                color: "#20a62b22"
                                border.width: 1
                                border.color: "#77a62b22"
                                Text {
                                    id: dealCountText
                                    anchors.centerIn: parent
                                    text: (root.deals ? root.deals.length : 0) + (root.deals && root.deals.length === 1 ? " deal" : " deals")
                                    color: CraftTheme.waxRed
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(7, Math.round(9 * root.s))
                                    font.bold: true
                                }
                            }
                        }

                        Text {
                            text: root.isNight ? "Night scout dispatch · Uncovering free PC games & loot drops" : "Frontier scout dispatch · Uncovering free PC games & loot drops"
                            color: CraftTheme.inkMuted
                            font.family: CraftTheme.bodyFont
                            font.pixelSize: Math.max(7, Math.round(9 * root.s))
                        }
                    }
                }
            }

            // Hand-inked divider
            Rectangle {
                id: headerDivider
                width: parent.width
                height: 1
                color: CraftTheme.inkRule
            }

            // 2. Prominent Free Games CTA Button (Carved Oak & Brass)
            CraftActionButton {
                id: topGamesButton
                width: parent.width
                height: Math.round(30 * root.s)
                uiScale: root.s
                iconName: "gift"
                text: "Free Games Available (" + (root.deals ? root.deals.length : 12) + ((root.deals && root.deals.length === 1) ? " Deal" : " Deals") + " · Steam / Epic / GOG)"
                onClicked: {
                    if (root.deals && root.deals.length > 0 && root.deals[0].open_giveaway_url) {
                        Qt.openUrlExternally(root.deals[0].open_giveaway_url);
                    } else {
                        Qt.openUrlExternally("https://store.epicgames.com/free-games");
                    }
                }
            }

            // 3. Deals List
            Item {
                width: parent.width
                height: Math.max(40 * root.s, mainCol.height - (headerRow.height + headerDivider.height + topGamesButton.height + mainCol.spacing * 3))

                // Empty / Loading Placeholder
                Text {
                    anchors.centerIn: parent
                    visible: !root.deals || root.deals.length === 0
                    text: "Ragnar is scouting for free game drops..."
                    color: CraftTheme.inkMuted
                    font.family: CraftTheme.bodyFont
                    font.pixelSize: Math.max(8, Math.round(10 * root.s))
                }

                ListView {
                    id: listView
                    anchors.fill: parent
                    clip: true
                    spacing: 0
                    boundsBehavior: Flickable.StopAtBounds
                    model: root.deals
                    ScrollBar.vertical: ScrollBar {
                        policy: ScrollBar.AsNeeded
                        width: 4 * root.s
                    }

                    delegate: Item {
                        required property var modelData
                        required property int index
                        width: listView.width - 6 * root.s
                        height: 44 * root.s

                        readonly property string platRaw: modelData.platforms || "PC"
                        readonly property color platInk: platRaw.indexOf("Steam") >= 0
                            ? CraftTheme.skyInk
                            : (platRaw.indexOf("Epic") >= 0 ? CraftTheme.inkBody : CraftTheme.waxRed)
                        readonly property color platWash: platRaw.indexOf("Steam") >= 0
                            ? "#1a214461"
                            : (platRaw.indexOf("Epic") >= 0 ? "#1a3d2717" : "#1aa62b22")

                        // Translucent sepia row tint + bottom hand-inked divider
                        Rectangle {
                            anchors.fill: parent
                            color: itemHover.containsMouse
                                ? CraftTheme.parchmentRowHover
                                : (index % 2 === 1 ? CraftTheme.parchmentRowBg : "transparent")
                            Behavior on color { ColorAnimation { duration: 120 } }
                        }

                        Rectangle {
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.bottom: parent.bottom
                            height: 1
                            color: CraftTheme.inkRule
                            opacity: 0.75
                        }

                        MouseArea {
                            id: itemHover
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                if (modelData.open_giveaway_url) {
                                    Qt.openUrlExternally(modelData.open_giveaway_url);
                                }
                            }
                        }

                        Item {
                            anchors.fill: parent
                            anchors.leftMargin: 4 * root.s
                            anchors.rightMargin: 4 * root.s
                            anchors.topMargin: 6 * root.s
                            anchors.bottomMargin: 6 * root.s

                            // Stamped Ink Platform Tag (Left)
                            Rectangle {
                                id: platPill
                                anchors.left: parent.left
                                anchors.verticalCenter: parent.verticalCenter
                                width: Math.min(82 * root.s, platText.implicitWidth + 10 * root.s)
                                height: 20 * root.s
                                radius: 3 * root.s
                                color: platWash
                                border.width: 1
                                border.color: platInk

                                Text {
                                    id: platText
                                    anchors.centerIn: parent
                                    width: parent.width - 6 * root.s
                                    horizontalAlignment: Text.AlignHCenter
                                    elide: Text.ElideRight
                                    text: platRaw
                                    color: platInk
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(7, Math.round(8 * root.s))
                                    font.bold: true
                                }
                            }

                            // Claim Button (Right)
                            CraftActionButton {
                                id: claimBtn
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                text: "Claim"
                                uiScale: root.s * 0.85
                                minWidth: Math.round(58 * root.s)
                                onClicked: {
                                    if (modelData.open_giveaway_url) {
                                        Qt.openUrlExternally(modelData.open_giveaway_url);
                                    }
                                }
                            }

                            // Title & Original Worth (Middle, fills remaining space)
                            Column {
                                anchors.left: platPill.right
                                anchors.leftMargin: 8 * root.s
                                anchors.right: claimBtn.left
                                anchors.rightMargin: 8 * root.s
                                anchors.verticalCenter: parent.verticalCenter
                                spacing: 1 * root.s

                                Text {
                                    width: parent.width
                                    text: modelData.title || ""
                                    color: CraftTheme.inkDark
                                    font.family: CraftTheme.serifFont
                                    font.pixelSize: Math.max(9, Math.round(11 * root.s))
                                    font.bold: true
                                    elide: Text.ElideRight
                                }

                                Text {
                                    width: parent.width
                                    text: (modelData.worth && modelData.worth !== "N/A" ? "Worth " + modelData.worth + " · " : "") + "Free to keep"
                                    color: CraftTheme.inkMuted
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(7, Math.round(9 * root.s))
                                    elide: Text.ElideRight
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
