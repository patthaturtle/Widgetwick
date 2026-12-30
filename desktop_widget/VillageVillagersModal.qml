import QtQuick
import QtQuick.Controls
import "VillageData.js" as VillageData

Item {
    id: root

    property var scene: null
    property var villagersList: VillageData.VILLAGERS
    property var hiddenVillagers: ({})
    property string modalTitle: "Villagers"
    property real s: 1.0
    property bool open: false
    property string searchQuery: ""
    property var filteredVillagers: []
    property int statusTick: 0

    readonly property int totalCount: root.villagersList ? root.villagersList.length : 0
    readonly property int hiddenCount: {
        var list = root.villagersList || [];
        var h = root.hiddenVillagers || {};
        var n = 0;
        for (var i = 0; i < list.length; i++) {
            var v = list[i];
            if (v && v.id && h[v.id]) n++;
        }
        return n;
    }
    readonly property int visibleCount: Math.max(0, root.totalCount - root.hiddenCount)

    signal villagerSelected(string villagerId)
    signal toggleVillagerVisibility(string villagerId)
    signal setAllVillagersVisible(bool showAll)

    function isVillagerHidden(vid) {
        return !!(root.hiddenVillagers && vid && root.hiddenVillagers[vid]);
    }

    component TogglePill: Item {
        id: tp
        property bool checked: false
        property string onText: "Shown"
        property string offText: "Hidden"
        signal toggled(bool nextVal)

        width: Math.round(50 * root.s)
        height: Math.round(20 * root.s)

        Rectangle {
            anchors.fill: parent
            radius: height * 0.5
            color: tp.checked ? CraftTheme.forestGreen : "#d8ccb2"
            border.width: 1
            border.color: tp.checked ? CraftTheme.forestInk : CraftTheme.inkRule
            Behavior on color { ColorAnimation { duration: 120 } }
        }
        Text {
            anchors.centerIn: parent
            text: tp.checked ? tp.onText : tp.offText
            color: tp.checked ? "#fff6e5" : CraftTheme.inkMuted
            font.family: CraftTheme.bodyFont
            font.pixelSize: Math.max(7, Math.round(8.5 * root.s))
            font.bold: true
        }
        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: tp.toggled(!tp.checked)
        }
    }

    onHiddenVillagersChanged: {
        if (open) statusTick += 1;
    }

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
        if (root.isVillagerHidden(vid)) return "Hidden from village";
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

    // Villagers Ledger Modal Card (Carved Oak & Aged Parchment)
    CraftTimberFrame {
        id: card
        width: Math.min(parent.width - 24 * root.s, 480 * root.s)
        height: Math.min(parent.height - 16 * root.s, 316 * root.s)
        anchors.centerIn: parent
        uiScale: root.s
        contentPaddingH: Math.round(22 * root.s)
        contentPaddingV: Math.round(18 * root.s)
        onCloseClicked: root.open = false

        // Absorb clicks on the ledger background so they don't close the modal
        MouseArea {
            anchors.fill: parent
        }

        Column {
            id: mainCol
            anchors.fill: parent
            spacing: 7 * root.s

            // 1. Header
            Item {
                id: headerRow
                width: parent.width
                height: 32 * root.s

                Row {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.rightMargin: 18 * root.s
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 8 * root.s

                    CraftIcon {
                        iconName: "villagers"
                        width: Math.round(22 * root.s)
                        height: Math.round(22 * root.s)
                        anchors.verticalCenter: parent.verticalCenter
                    }

                    Column {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 1 * root.s

                        Row {
                            spacing: 6 * root.s
                            Text {
                                text: root.modalTitle
                                color: CraftTheme.inkDark
                                font.family: CraftTheme.displayFont
                                font.pixelSize: Math.max(10, Math.round(14 * root.s))
                                font.bold: true
                                anchors.verticalCenter: parent.verticalCenter
                            }
                            Rectangle {
                                anchors.verticalCenter: parent.verticalCenter
                                width: countText.implicitWidth + 10 * root.s
                                height: 16 * root.s
                                radius: 8 * root.s
                                color: "#20a62b22"
                                border.width: 1
                                border.color: "#77a62b22"
                                Text {
                                    id: countText
                                    anchors.centerIn: parent
                                    text: (root.searchQuery || "").trim().length > 0
                                        ? (root.filteredVillagers.length + " match · " + root.visibleCount + "/" + root.totalCount + " shown")
                                        : (root.visibleCount + " / " + root.totalCount + " shown")
                                    color: CraftTheme.waxRed
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(7, Math.round(9 * root.s))
                                    font.bold: true
                                }
                            }
                        }

                        Text {
                            text: "Click any villager to pan the camera to them"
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

            // 2. Search Filter Bar & Overall Show/Hide Toggle
            Item {
                id: filterRow
                width: parent.width
                height: Math.round(26 * root.s)

                CraftParchmentCard {
                    id: searchBox
                    anchors.left: parent.left
                    anchors.right: allToggleBox.left
                    anchors.rightMargin: 8 * root.s
                    height: parent.height

                    Rectangle {
                        anchors.fill: parent
                        radius: Math.round(4 * root.s)
                        color: "transparent"
                        border.width: searchInput.activeFocus ? Math.max(1, Math.round(1.5 * root.s)) : 1
                        border.color: searchInput.activeFocus ? CraftTheme.inkMuted : CraftTheme.inkRule
                    }

                    CraftIcon {
                        id: searchIcon
                        iconName: "spyglass"
                        anchors.left: parent.left
                        anchors.leftMargin: 8 * root.s
                        anchors.verticalCenter: parent.verticalCenter
                        width: Math.round(13 * root.s)
                        height: Math.round(13 * root.s)
                        opacity: 0.85
                    }

                    TextInput {
                        id: searchInput
                        anchors.left: searchIcon.right
                        anchors.leftMargin: 6 * root.s
                        anchors.right: clearBtn.visible ? clearBtn.left : parent.right
                        anchors.rightMargin: 6 * root.s
                        anchors.verticalCenter: parent.verticalCenter
                        color: CraftTheme.inkDark
                        selectionColor: "#55a8824c"
                        selectedTextColor: CraftTheme.inkDark
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: Math.max(8, Math.round(10 * root.s))
                        clip: true
                        text: root.searchQuery
                        onTextChanged: root.searchQuery = text
                        Keys.onEscapePressed: root.open = false

                        Text {
                            anchors.fill: parent
                            verticalAlignment: Text.AlignVCenter
                            text: "Filter by name or role..."
                            color: CraftTheme.inkFaint
                            font.family: CraftTheme.bodyFont
                            font.pixelSize: Math.max(8, Math.round(10 * root.s))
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
                        color: clearHover.containsMouse ? CraftTheme.parchmentRowHover : "transparent"

                        Text {
                            anchors.centerIn: parent
                            text: "×"
                            color: CraftTheme.inkMuted
                            font.family: CraftTheme.bodyFont
                            font.pixelSize: Math.max(9, Math.round(12 * root.s))
                            font.bold: true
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

                Row {
                    id: allToggleBox
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 5 * root.s

                    Text {
                        text: "All"
                        color: CraftTheme.inkMuted
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: Math.max(8, Math.round(9.5 * root.s))
                        font.bold: true
                        anchors.verticalCenter: parent.verticalCenter
                    }

                    TogglePill {
                        width: Math.round(54 * root.s)
                        height: Math.round(22 * root.s)
                        checked: root.visibleCount > 0
                        onText: "Shown"
                        offText: "Hidden"
                        anchors.verticalCenter: parent.verticalCenter
                        onToggled: function(nextVal) {
                            root.setAllVillagersVisible(nextVal);
                        }
                    }
                }
            }

            // 3. Villagers List
            Item {
                width: parent.width
                height: Math.max(40 * root.s, mainCol.height - (headerRow.height + headerDivider.height + filterRow.height + mainCol.spacing * 3))

                Text {
                    anchors.centerIn: parent
                    visible: root.filteredVillagers.length === 0
                    text: "No villagers match \"" + root.searchQuery + "\""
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
                    model: root.filteredVillagers
                    ScrollBar.vertical: ScrollBar {
                        policy: ScrollBar.AsNeeded
                        width: 4 * root.s
                    }

                    delegate: Item {
                        id: rowDelegate
                        required property var modelData
                        required property int index
                        readonly property bool isHidden: root.isVillagerHidden(modelData.id)
                        width: listView.width - 6 * root.s
                        height: 42 * root.s

                        // Translucent sepia row tint + bottom hand-inked divider
                        Rectangle {
                            anchors.fill: parent
                            color: rowHover.containsMouse && !parent.isHidden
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
                            id: rowHover
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: parent.isHidden ? Qt.ArrowCursor : Qt.PointingHandCursor
                            onClicked: {
                                if (!parent.isHidden) {
                                    root.open = false;
                                    root.villagerSelected(modelData.id);
                                }
                            }
                        }

                        Item {
                            anchors.fill: parent
                            anchors.leftMargin: 4 * root.s
                            anchors.rightMargin: 4 * root.s
                            anchors.topMargin: 5 * root.s
                            anchors.bottomMargin: 5 * root.s

                            // Villager Sprite Avatar (Warm Vellum Portrait Frame)
                            Rectangle {
                                id: avatarFrame
                                anchors.left: parent.left
                                anchors.verticalCenter: parent.verticalCenter
                                width: 30 * root.s
                                height: 30 * root.s
                                radius: 15 * root.s
                                color: "#efe2c6"
                                border.width: 1
                                border.color: CraftTheme.inkRule
                                opacity: rowDelegate.isHidden ? 0.42 : 1.0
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

                            // Show/Hide Toggle & Locate Button (Right)
                            Row {
                                id: actionRow
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                spacing: 6 * root.s

                                TogglePill {
                                    width: Math.round(50 * root.s)
                                    height: Math.round(20 * root.s)
                                    checked: !rowDelegate.isHidden
                                    onText: "Shown"
                                    offText: "Hidden"
                                    anchors.verticalCenter: parent.verticalCenter
                                    onToggled: function() {
                                        root.toggleVillagerVisibility(modelData.id);
                                    }
                                }

                                CraftActionButton {
                                    id: findBtn
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: "Find"
                                    uiScale: root.s * 0.85
                                    minWidth: Math.round(48 * root.s)
                                    enabled: !rowDelegate.isHidden
                                    opacity: rowDelegate.isHidden ? 0.45 : 1.0
                                    onClicked: {
                                        if (!rowDelegate.isHidden) {
                                            root.open = false;
                                            root.villagerSelected(modelData.id);
                                        }
                                    }
                                }
                            }

                            // Name, Role Stamp, and Live Status (Middle)
                            Column {
                                anchors.left: avatarFrame.right
                                anchors.leftMargin: 8 * root.s
                                anchors.right: actionRow.left
                                anchors.rightMargin: 8 * root.s
                                anchors.verticalCenter: parent.verticalCenter
                                spacing: 1 * root.s

                                Row {
                                    spacing: 6 * root.s
                                    width: parent.width

                                    Text {
                                        text: modelData.name || ""
                                        color: rowDelegate.isHidden ? CraftTheme.inkMuted : CraftTheme.inkDark
                                        font.family: CraftTheme.serifFont
                                        font.pixelSize: Math.max(9, Math.round(11 * root.s))
                                        font.bold: true
                                        anchors.verticalCenter: parent.verticalCenter
                                    }

                                    Rectangle {
                                        visible: (modelData.role || "").length > 0
                                        anchors.verticalCenter: parent.verticalCenter
                                        width: roleLbl.implicitWidth + 8 * root.s
                                        height: 14 * root.s
                                        radius: 3 * root.s
                                        color: "#1ea8824c"
                                        border.width: 1
                                        border.color: CraftTheme.inkRule

                                        Text {
                                            id: roleLbl
                                            anchors.centerIn: parent
                                            text: modelData.role || ""
                                            color: CraftTheme.inkBody
                                            font.family: CraftTheme.bodyFont
                                            font.pixelSize: Math.max(7, Math.round(8 * root.s))
                                            font.bold: true
                                        }
                                    }
                                }

                                Text {
                                    width: parent.width
                                    text: root.liveStatusLine(modelData.id, root.statusTick)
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
