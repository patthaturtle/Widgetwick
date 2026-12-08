import QtQuick
import "VillageConfig.js" as Config
import QtQuick.Controls
import "../Singletons"
import Ryoku.Ui.Singletons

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

    // Scout & Free Games Modal Card
    Rectangle {
        id: card
        width: Math.min(parent.width - 24 * root.s, 470 * root.s)
        height: Math.min(parent.height - 16 * root.s, 290 * root.s)
        anchors.centerIn: parent
        radius: Theme.radiusWidget * root.s
        color: "#181412"
        border.width: Math.max(1, Math.round(1 * root.s))
        border.color: "#845e3c"

        Column {
            anchors.fill: parent
            anchors.margins: 10 * root.s
            spacing: 8 * root.s

            // 1. Scout Profile Header
            Item {
                width: parent.width
                height: 38 * root.s

                Row {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 10 * root.s

                    // Ragnar Avatar Sprite Frame
                    Rectangle {
                        width: 36 * root.s
                        height: 36 * root.s
                        radius: 18 * root.s
                        color: "#281d16"
                        border.width: 1
                        border.color: "#a4764c"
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

                    // Scout Name & Role / Intel Summary
                    Column {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 2 * root.s

                        Row {
                            spacing: 6 * root.s
                            Text {
                                text: "Ragnar"
                                color: "#fffaee"
                                font.family: Theme.font
                                font.pixelSize: 13 * root.s
                                font.bold: true
                            }
                            Rectangle {
                                anchors.verticalCenter: parent.verticalCenter
                                width: scoutBadgeText.implicitWidth + 8 * root.s
                                height: 16 * root.s
                                radius: 8 * root.s
                                color: "#38281a"
                                border.width: 1
                                border.color: "#6e4e32"
                                Text {
                                    id: scoutBadgeText
                                    anchors.centerIn: parent
                                    text: root.isNight ? "Frontier Scout · Night Dispatch" : "Frontier Scout & Ranger"
                                    color: "#f6d89e"
                                    font.family: Theme.font
                                    font.pixelSize: 9 * root.s
                                    font.bold: true
                                }
                            }
                        }

                        Text {
                            text: root.isNight ? "Night scout dispatch · Uncovering free PC games & loot drops" : "Patrolling borderlands · Uncovering free PC games & loot drops"
                            color: "#a89078"
                            font.family: Theme.font
                            font.pixelSize: 9 * root.s
                        }
                    }
                }

                // Close Button
                Rectangle {
                    width: 24 * root.s
                    height: 24 * root.s
                    radius: 12 * root.s
                    color: closeHover.containsMouse ? "#42281a" : "#241812"
                    border.width: 1
                    border.color: closeHover.containsMouse ? "#c2935e" : "#845e3c"
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter

                    Text {
                        anchors.centerIn: parent
                        text: "✕"
                        color: "#f6e2b6"
                        font.pixelSize: 11 * root.s
                        font.bold: true
                    }

                    MouseArea {
                        id: closeHover
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.open = false
                    }
                }
            }

            // Divider
            Rectangle {
                width: parent.width
                height: 1
                color: "#3a281c"
            }

            // 2. Prominent Free Games Button (Top of Window)
            Rectangle {
                id: topGamesButton
                width: parent.width
                height: 30 * root.s
                radius: 6 * root.s
                color: topBtnHover.containsMouse ? "#487434" : "#325224"
                border.width: 1
                border.color: topBtnHover.containsMouse ? "#82cc56" : "#568a38"

                Behavior on color { ColorAnimation { duration: 150 } }

                Row {
                    anchors.centerIn: parent
                    spacing: 6 * root.s

                    Text {
                        text: "🎁"
                        font.pixelSize: 12 * root.s
                        anchors.verticalCenter: parent.verticalCenter
                    }

                    Text {
                        text: "Free Games Available (" + (root.deals ? root.deals.length : 12) + " Deals · Steam / Epic / GOG)"
                        color: "#ffffff"
                        font.family: Theme.font
                        font.pixelSize: 11 * root.s
                        font.bold: true
                        anchors.verticalCenter: parent.verticalCenter
                    }

                    Text {
                        text: "↗"
                        color: "#b6ea8e"
                        font.family: Theme.font
                        font.pixelSize: 11 * root.s
                        font.bold: true
                        anchors.verticalCenter: parent.verticalCenter
                    }
                }

                MouseArea {
                    id: topBtnHover
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        if (root.deals && root.deals.length > 0 && root.deals[0].open_giveaway_url) {
                            Qt.openUrlExternally(root.deals[0].open_giveaway_url);
                        } else {
                            Qt.openUrlExternally("https://store.epicgames.com/free-games");
                        }
                    }
                }
            }

            // 3. Deals List
            Item {
                width: parent.width
                height: card.height - (38 + 1 + 30 + 16 + 20) * root.s

                // Empty / Loading Placeholder
                Text {
                    anchors.centerIn: parent
                    visible: !root.deals || root.deals.length === 0
                    text: "🏹 Ragnar is scouting for free game drops..."
                    color: "#a89078"
                    font.family: Theme.font
                    font.pixelSize: 11 * root.s
                }

                ListView {
                    id: listView
                    anchors.fill: parent
                    clip: true
                    spacing: 6 * root.s
                    model: root.deals

                    delegate: Rectangle {
                        required property var modelData
                        width: listView.width
                        height: 44 * root.s
                        radius: 6 * root.s
                        color: itemHover.containsMouse ? "#2a1c14" : "#1f1814"
                        border.width: 1
                        border.color: itemHover.containsMouse ? "#c2935e" : "#3a281c"

                        Behavior on border.color { ColorAnimation { duration: 150 } }

                        Item {
                            anchors.fill: parent
                            anchors.margins: 6 * root.s

                            // Platform Pill (Left)
                            Rectangle {
                                id: platPill
                                anchors.left: parent.left
                                anchors.verticalCenter: parent.verticalCenter
                                width: platText.implicitWidth + 10 * root.s
                                height: 22 * root.s
                                radius: 4 * root.s
                                color: (modelData.platforms || "").indexOf("Steam") >= 0 ? "#1b2838" : ((modelData.platforms || "").indexOf("Epic") >= 0 ? "#2a2a2a" : "#2e1a38")
                                border.width: 1
                                border.color: "#544436"

                                Text {
                                    id: platText
                                    anchors.centerIn: parent
                                    text: modelData.platforms || "PC"
                                    color: "#e0d6c8"
                                    font.family: Theme.font
                                    font.pixelSize: 9 * root.s
                                    font.bold: true
                                }
                            }

                            // Claim Button (Right)
                            Rectangle {
                                id: claimBtn
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                width: 72 * root.s
                                height: 24 * root.s
                                radius: 4 * root.s
                                color: claimHover.containsMouse ? "#54823a" : "#3e6328"
                                border.width: 1
                                border.color: "#72a84c"

                                Text {
                                    anchors.centerIn: parent
                                    text: "Claim ↗"
                                    color: "#ffffff"
                                    font.family: Theme.font
                                    font.pixelSize: 10 * root.s
                                    font.bold: true
                                }

                                MouseArea {
                                    id: claimHover
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        if (modelData.open_giveaway_url) {
                                            Qt.openUrlExternally(modelData.open_giveaway_url);
                                        }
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
                                spacing: 2 * root.s

                                Text {
                                    width: parent.width
                                    text: modelData.title || ""
                                    color: "#fffaee"
                                    font.family: Theme.font
                                    font.pixelSize: 11 * root.s
                                    font.bold: true
                                    elide: Text.ElideRight
                                }

                                Text {
                                    width: parent.width
                                    text: (modelData.worth && modelData.worth !== "N/A" ? "Worth " + modelData.worth + " · " : "") + "Free to keep!"
                                    color: "#a89078"
                                    font.family: Theme.font
                                    font.pixelSize: 9 * root.s
                                    elide: Text.ElideRight
                                }
                            }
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
                    }
                }
            }
        }
    }
}
