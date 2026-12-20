import QtQuick
import QtQuick.Controls
import "../Singletons"
import Ryoku.Ui.Singletons
import "VillageData.js" as VillageData

Item {
    id: root

    property var scene: null
    property var villagersList: VillageData.VILLAGERS
    property string modalTitle: "Villagers"
    property real s: 1.0
    property bool open: false
    property string searchQuery: ""
    property var filteredVillagers: []
    property int statusTick: 0

    signal villagerSelected(string villagerId)

    onVillagersListChanged: {
        if (open) computeFiltered();
    }

    function computeFiltered() {
        var q = (root.searchQuery || "").trim().toLowerCase();
        var list = root.villagersList || [];
        var out = [];
        for (var i = 0; i < list.length; i++) {
            var v = list[i];
            if (q.length > 0) {
                var nameMatch = (v.name || "").toLowerCase().indexOf(q) >= 0;
                var roleMatch = (v.role || "").toLowerCase().indexOf(q) >= 0;
                if (!nameMatch && !roleMatch) continue;
            }
            out.push({
                id: v.id,
                name: v.name,
                role: v.role,
                sprite: v.sprite,
                frameW: v.frameW || 16,
                frameH: v.frameH || 20,
                idleCol: v.idleCol !== undefined ? v.idleCol : ((v.frameW || 16) === 24 ? 1 : 0)
            });
        }
        root.filteredVillagers = out;
    }

    function liveStatusLine(vid, tick) {
        if (tick < 0) return "";
        var info = (root.scene && typeof root.scene.getVillagerStatus === "function")
            ? root.scene.getVillagerStatus(vid)
            : { status: "In the village", district: "Village" };
        return (info.status || "In the village") + " · " + (info.district || "Village");
    }

    onOpenChanged: {
        if (open) {
            statusTick += 1;
            computeFiltered();
        } else {
            searchQuery = "";
        }
    }

    onSearchQueryChanged: {
        if (open) computeFiltered();
    }

    // Refresh live villager statuses periodically without resetting ListView scroll position
    Timer {
        interval: 2000
        repeat: true
        running: root.open
        onTriggered: root.statusTick += 1
    }

    visible: opacity > 0
    opacity: open ? 1 : 0
    Behavior on opacity { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }

    anchors.fill: parent
    z: 10000

    // Backdrop shadow/dimmer (clicking outside closes the modal)
    Rectangle {
        anchors.fill: parent
        color: "#b00a0e14"
        MouseArea {
            anchors.fill: parent
            onClicked: root.open = false
        }
    }

    // Villagers Roster Modal Card
    Rectangle {
        id: card
        width: Math.min(parent.width - 24 * root.s, 470 * root.s)
        height: Math.min(parent.height - 16 * root.s, 300 * root.s)
        anchors.centerIn: parent
        radius: Theme.radiusWidget * root.s
        color: "#181412"
        border.width: Math.max(1, Math.round(1 * root.s))
        border.color: "#845e3c"

        // Absorb clicks on the card background so they don't close the modal
        MouseArea {
            anchors.fill: parent
        }

        Column {
            anchors.fill: parent
            anchors.margins: 10 * root.s
            spacing: 7 * root.s

            // 1. Header
            Item {
                id: headerRow
                width: parent.width
                height: 30 * root.s

                Column {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 2 * root.s

                    Row {
                        spacing: 6 * root.s
                        Text {
                            text: root.modalTitle
                            color: "#fffaee"
                            font.family: Theme.font
                            font.pixelSize: 13 * root.s
                            font.bold: true
                        }
                        Rectangle {
                            anchors.verticalCenter: parent.verticalCenter
                            width: countText.implicitWidth + 10 * root.s
                            height: 16 * root.s
                            radius: 8 * root.s
                            color: "#38281a"
                            border.width: 1
                            border.color: "#6e4e32"
                            Text {
                                id: countText
                                anchors.centerIn: parent
                                text: root.filteredVillagers.length + " / " + (root.villagersList ? root.villagersList.length : 0)
                                color: "#f6d89e"
                                font.family: Theme.font
                                font.pixelSize: 9 * root.s
                                font.bold: true
                            }
                        }
                    }

                    Text {
                        text: "Click any villager to pan the camera to them"
                        color: "#a89078"
                        font.family: Theme.font
                        font.pixelSize: 9 * root.s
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

            // 2. Search Filter Bar
            Rectangle {
                id: searchBox
                width: parent.width
                height: 24 * root.s
                radius: 6 * root.s
                color: "#120e0c"
                border.width: 1
                border.color: searchInput.activeFocus ? "#c2935e" : "#3a281c"

                Text {
                    id: searchIcon
                    anchors.left: parent.left
                    anchors.leftMargin: 8 * root.s
                    anchors.verticalCenter: parent.verticalCenter
                    text: "⌕"
                    color: "#a89078"
                    font.pixelSize: 11 * root.s
                }

                TextInput {
                    id: searchInput
                    anchors.left: searchIcon.right
                    anchors.leftMargin: 6 * root.s
                    anchors.right: clearBtn.visible ? clearBtn.left : parent.right
                    anchors.rightMargin: 6 * root.s
                    anchors.verticalCenter: parent.verticalCenter
                    color: "#fffaee"
                    selectionColor: "#6e4e32"
                    font.family: Theme.font
                    font.pixelSize: 10 * root.s
                    clip: true
                    text: root.searchQuery
                    onTextChanged: root.searchQuery = text
                    Keys.onEscapePressed: root.open = false

                    Text {
                        anchors.fill: parent
                        verticalAlignment: Text.AlignVCenter
                        text: "Filter by name or role..."
                        color: "#6b5a4b"
                        font.family: Theme.font
                        font.pixelSize: 10 * root.s
                        visible: searchInput.text.length === 0
                    }
                }

                Rectangle {
                    id: clearBtn
                    visible: root.searchQuery.length > 0
                    anchors.right: parent.right
                    anchors.rightMargin: 4 * root.s
                    anchors.verticalCenter: parent.verticalCenter
                    width: 16 * root.s
                    height: 16 * root.s
                    radius: 8 * root.s
                    color: clearHover.containsMouse ? "#3a281c" : "transparent"

                    Text {
                        anchors.centerIn: parent
                        text: "✕"
                        color: "#cbb49c"
                        font.pixelSize: 8 * root.s
                    }

                    MouseArea {
                        id: clearHover
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            root.searchQuery = "";
                            searchInput.text = "";
                        }
                    }
                }
            }

            // 3. Villagers List
            Item {
                width: parent.width
                height: Math.max(40 * root.s, card.height - (20 + 30 + 1 + 24 + 21) * root.s)

                Text {
                    anchors.centerIn: parent
                    visible: root.filteredVillagers.length === 0
                    text: "No villagers match \"" + root.searchQuery + "\""
                    color: "#a89078"
                    font.family: Theme.font
                    font.pixelSize: 10 * root.s
                }

                ListView {
                    id: listView
                    anchors.fill: parent
                    clip: true
                    spacing: 5 * root.s
                    boundsBehavior: Flickable.StopAtBounds
                    model: root.filteredVillagers
                    ScrollBar.vertical: ScrollBar {
                        policy: ScrollBar.AsNeeded
                        width: 4 * root.s
                    }

                    delegate: Rectangle {
                        required property var modelData
                        width: listView.width - 6 * root.s
                        height: 40 * root.s
                        radius: 6 * root.s
                        color: rowHover.containsMouse ? "#2a1c14" : "#1f1814"
                        border.width: 1
                        border.color: rowHover.containsMouse ? "#c2935e" : "#3a281c"

                        Behavior on border.color { ColorAnimation { duration: 140 } }

                        Item {
                            anchors.fill: parent
                            anchors.margins: 5 * root.s

                            // Villager Sprite Avatar
                            Rectangle {
                                id: avatarFrame
                                anchors.left: parent.left
                                anchors.verticalCenter: parent.verticalCenter
                                width: 30 * root.s
                                height: 30 * root.s
                                radius: 15 * root.s
                                color: "#281d16"
                                border.width: 1
                                border.color: "#7e5a3a"
                                clip: true

                                Item {
                                    anchors.centerIn: parent
                                    readonly property int fw: modelData.frameW || 16
                                    readonly property int fh: modelData.frameH || 20
                                    readonly property int ic: modelData.idleCol || 0
                                    width: fw
                                    height: fh
                                    clip: true
                                    scale: (fw >= 24 ? 1.15 : 1.35) * root.s
                                    transformOrigin: Item.Center

                                    Image {
                                        source: modelData.sprite || ""
                                        smooth: false
                                        fillMode: Image.Pad
                                        x: -parent.ic * parent.fw
                                        y: 0
                                    }
                                }
                            }

                            // Locate Badge (Right)
                            Rectangle {
                                id: locatePill
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                width: locateText.implicitWidth + 12 * root.s
                                height: 22 * root.s
                                radius: 4 * root.s
                                color: rowHover.containsMouse ? "#523822" : "#2e2016"
                                border.width: 1
                                border.color: rowHover.containsMouse ? "#c2935e" : "#5a402a"

                                Text {
                                    id: locateText
                                    anchors.centerIn: parent
                                    text: "Find ⌖"
                                    color: rowHover.containsMouse ? "#fff2df" : "#d8be9e"
                                    font.family: Theme.font
                                    font.pixelSize: 9 * root.s
                                    font.bold: true
                                }
                            }

                            // Name, Role Pill, and Live Status (Middle)
                            Column {
                                anchors.left: avatarFrame.right
                                anchors.leftMargin: 8 * root.s
                                anchors.right: locatePill.left
                                anchors.rightMargin: 8 * root.s
                                anchors.verticalCenter: parent.verticalCenter
                                spacing: 2 * root.s

                                Row {
                                    spacing: 6 * root.s
                                    width: parent.width

                                    Text {
                                        text: modelData.name || ""
                                        color: "#fffaee"
                                        font.family: Theme.font
                                        font.pixelSize: 11 * root.s
                                        font.bold: true
                                        anchors.verticalCenter: parent.verticalCenter
                                    }

                                    Rectangle {
                                        visible: (modelData.role || "").length > 0
                                        anchors.verticalCenter: parent.verticalCenter
                                        width: roleLbl.implicitWidth + 8 * root.s
                                        height: 14 * root.s
                                        radius: 7 * root.s
                                        color: "#38281a"
                                        border.width: 1
                                        border.color: "#6e4e32"

                                        Text {
                                            id: roleLbl
                                            anchors.centerIn: parent
                                            text: modelData.role || ""
                                            color: "#f6d89e"
                                            font.family: Theme.font
                                            font.pixelSize: 8 * root.s
                                            font.bold: true
                                        }
                                    }
                                }

                                Text {
                                    width: parent.width
                                    text: root.liveStatusLine(modelData.id, root.statusTick)
                                    color: "#a89078"
                                    font.family: Theme.font
                                    font.pixelSize: 9 * root.s
                                    elide: Text.ElideRight
                                }
                            }
                        }

                        MouseArea {
                            id: rowHover
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                root.open = false;
                                root.villagerSelected(modelData.id);
                            }
                        }
                    }
                }
            }
        }
    }
}
