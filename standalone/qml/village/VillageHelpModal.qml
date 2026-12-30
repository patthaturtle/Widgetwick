import QtQuick
import "VillageConfig.js" as Config

// Keeper's Field Guide — Visual Controls, UI Legend & Keybinds Modal (Handcrafted Oak, Brass & Parchment)
Item {
    id: root

    property bool open: false
    property real s: 1.0

    signal closed()

    anchors.fill: parent
    visible: open
    z: 270

    readonly property real uiScale: Math.max(0.85, Math.min(1.75, root.s))

    function closeModal() {
        root.open = false;
        root.closed();
    }

    // Reusable tactile carved wood keycap pill (e.g. "PgUp", "W A S D", "F11")
    component KeyCap: Rectangle {
        property string label: ""
        width: Math.max(Math.round(26 * root.uiScale), kcText.implicitWidth + Math.round(12 * root.uiScale))
        height: Math.round(19 * root.uiScale)
        radius: Math.round(4 * root.uiScale)
        color: "#3c2617"
        border.width: 1
        border.color: "#9e7542"
        Text {
            id: kcText
            anchors.centerIn: parent
            text: parent.label
            color: CraftTheme.woodInk
            font.family: CraftTheme.bodyFont
            font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
            font.bold: true
        }
    }

    // Reusable mini carved wooden tile badge with handcrafted CraftIcon matching the toolbar
    component MiniIconBadge: Item {
        property string iconName: ""
        width: Math.round(24 * root.uiScale)
        height: Math.round(24 * root.uiScale)

        Image {
            anchors.fill: parent
            source: Config.assetUrl("ui/btn_tile_idle.png")
            fillMode: Image.Stretch
            mipmap: true
            asynchronous: false
        }

        CraftIcon {
            anchors.centerIn: parent
            width: Math.round(14 * root.uiScale)
            height: width
            iconName: parent.iconName
        }
    }

    // Dimmed click-outside backdrop
    Rectangle {
        anchors.fill: parent
        color: "#b40c0806"
        MouseArea {
            anchors.fill: parent
            onClicked: root.closeModal()
        }
    }

    // Carved Oak & Hammered Brass Modal Frame with Aged Cream Parchment Interior
    CraftTimberFrame {
        id: frame
        anchors.centerIn: parent
        width: Math.min(Math.round(560 * root.uiScale), Math.max(280, root.width - 24))
        height: Math.min(Math.round(485 * root.uiScale), Math.max(200, root.height - 24))
        uiScale: root.uiScale
        showCloseButton: true
        contentPaddingH: Math.round(24 * root.uiScale)
        contentPaddingV: Math.round(20 * root.uiScale)
        onCloseClicked: root.closeModal()

        // Swallow clicks inside the modal card so they don't hit the backdrop
        MouseArea {
            anchors.fill: parent
        }

        // Header Bar
        Item {
            id: headerBar
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.rightMargin: Math.round(24 * root.uiScale)
            height: Math.max(headerTextCol.implicitHeight, Math.round(30 * root.uiScale))

            Row {
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                spacing: Math.round(9 * root.uiScale)

                CraftIcon {
                    anchors.verticalCenter: parent.verticalCenter
                    width: Math.round(22 * root.uiScale)
                    height: width
                    iconName: "scroll"
                }

                Column {
                    id: headerTextCol
                    anchors.verticalCenter: parent.verticalCenter
                    width: parent.width - Math.round(32 * root.uiScale)
                    spacing: 1

                    Text {
                        width: parent.width
                        elide: Text.ElideRight
                        text: "Keeper's Field Guide"
                        color: CraftTheme.inkDark
                        font.family: CraftTheme.displayFont
                        font.pixelSize: Math.max(12, Math.round(15 * root.uiScale))
                        font.bold: true
                    }

                    Text {
                        width: parent.width
                        elide: Text.ElideRight
                        text: "Widgetwick Controls, UI Legend & Keybinds"
                        color: CraftTheme.inkMuted
                        font.family: CraftTheme.serifFont
                        font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
                        font.italic: true
                    }
                }
            }
        }

        // Hand-inked sepia divider
        Rectangle {
            id: topDiv
            anchors.top: headerBar.bottom
            anchors.topMargin: Math.round(8 * root.uiScale)
            anchors.left: parent.left
            anchors.right: parent.right
            height: 1
            color: CraftTheme.inkRule
        }

        // Scrollable Visual Guide Content (fits any screen from small 384px card to 4K)
        Flickable {
            id: guideFlick
            anchors.top: topDiv.bottom
            anchors.topMargin: Math.round(10 * root.uiScale)
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            anchors.rightMargin: guideFlick.contentHeight > guideFlick.height + 2 ? Math.round(12 * root.uiScale) : 0
            contentWidth: width
            contentHeight: guideCol.implicitHeight + Math.round(8 * root.uiScale)
            clip: true
            boundsBehavior: Flickable.StopAtBounds

            Column {
                id: guideCol
                width: parent.width
                spacing: Math.round(11 * root.uiScale)

                // ── SECTION 1: Minimizable Bars & Weather Setup (Visual Callouts) ──
                Text {
                    text: "UI BARS & WEATHER SETUP"
                    color: CraftTheme.inkMuted
                    font.family: CraftTheme.serifFont
                    font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
                    font.bold: true
                    font.letterSpacing: 0.9
                }

                // 2 Visual Feature Cards
                Column {
                    width: parent.width
                    spacing: Math.round(6 * root.uiScale)

                    // Card 1: Minimizable Camera & Village Bars
                    Rectangle {
                        width: parent.width
                        height: barTipRow.implicitHeight + Math.round(14 * root.uiScale)
                        radius: Math.round(6 * root.uiScale)
                        color: CraftTheme.parchmentRowBg
                        border.width: 1
                        border.color: CraftTheme.inkRule

                        Row {
                            id: barTipRow
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.verticalCenter: parent.verticalCenter
                            anchors.margins: Math.round(8 * root.uiScale)
                            spacing: Math.round(8 * root.uiScale)

                            Row {
                                anchors.verticalCenter: parent.verticalCenter
                                spacing: Math.round(4 * root.uiScale)
                                MiniIconBadge { iconName: "compass" }
                                MiniIconBadge { iconName: "map" }
                            }

                            Column {
                                width: parent.width - Math.round(60 * root.uiScale)
                                spacing: 2
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: "Minimizable Camera (Bottom-Left) & Realms (Bottom-Right)"
                                    color: CraftTheme.inkDark
                                    font.family: CraftTheme.serifFont
                                    font.pixelSize: Math.max(8, Math.round(9.5 * root.uiScale))
                                    font.bold: true
                                }
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: "Click ‹ or › on the outer corner of either bar to collapse it into a single Compass or Map button. Click the icon anytime to expand it back."
                                    color: CraftTheme.inkBody
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(7, Math.round(8.5 * root.uiScale))
                                }
                            }
                        }
                    }

                    // Card 2: Weather Forecast, City & Moon
                    Rectangle {
                        width: parent.width
                        height: weatherTipRow.implicitHeight + Math.round(14 * root.uiScale)
                        radius: Math.round(6 * root.uiScale)
                        color: "#182d516e"
                        border.width: 1
                        border.color: "#552d516e"

                        Row {
                            id: weatherTipRow
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.verticalCenter: parent.verticalCenter
                            anchors.margins: Math.round(8 * root.uiScale)
                            spacing: Math.round(8 * root.uiScale)

                            MiniIconBadge {
                                anchors.verticalCenter: parent.verticalCenter
                                iconName: "weather"
                            }

                            Column {
                                width: parent.width - Math.round(34 * root.uiScale)
                                spacing: 2
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: "Live Local Weather, +8h Forecast & Lunar Cycle"
                                    color: CraftTheme.skyInk
                                    font.family: CraftTheme.serifFont
                                    font.pixelSize: Math.max(8, Math.round(9.5 * root.uiScale))
                                    font.bold: true
                                }
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: "Click the Weather badge to type your City (press Set City), scrub the Now..+8h forecast slider to preview rain/snow, toggle Force Snow, or check the live Moon phase & sunrise/sunset."
                                    color: CraftTheme.inkBody
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(7, Math.round(8.5 * root.uiScale))
                                }
                            }
                        }
                    }
                }

                // Hand-inked rule
                Rectangle {
                    width: parent.width
                    height: 1
                    color: CraftTheme.inkRule
                    opacity: 0.7
                }

                // ── SECTION 2: Visual Icon Legend (What Every Carved Button Does) ──
                Text {
                    text: "TOOLBAR BUTTONS"
                    color: CraftTheme.inkMuted
                    font.family: CraftTheme.serifFont
                    font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
                    font.bold: true
                    font.letterSpacing: 0.9
                }

                Grid {
                    width: parent.width
                    columns: width >= Math.round(360 * root.uiScale) ? 2 : 1
                    columnSpacing: Math.round(10 * root.uiScale)
                    rowSpacing: Math.round(6 * root.uiScale)

                    Repeater {
                        model: [
                            { icon: "pause", t: "Pause / Play", d: "Freeze or resume the village simulation" },
                            { icon: "reload", t: "Reload", d: "Refresh scene & feeds (Right-click: pin toggle)" },
                            { icon: "expand", t: "Expand / Widget", d: "Toggle fullscreen window & desktop card" },
                            { icon: "villagers", t: "Folk Roster", d: "See all villagers & click any to focus camera" },
                            { icon: "scroll", t: "Speech Bubbles", d: "Show or hide villager dialogue bubbles" },
                            { icon: "boots", t: "Walk Mode", d: "Possess the village guide & explore on foot" },
                            { icon: "cottage", t: "Roofs Cutaway", d: "Toggle roofs to peek inside cozy interiors" },
                            { icon: "lightning", t: "Smite", d: "Strike lightning, start fires & trigger bucket brigades" },
                            { icon: "pickaxe", t: "Mines (Kragdûr)", d: "Cut away the mountain to see deep miners" },
                            { icon: "gear", t: "Settings", d: "UI/Bubble size & opacity, Zoom, News %, PC stats" },
                            { icon: "gift", t: "Free PC Games", d: "Open via Settings or click each realm's Scout!" }
                        ]
                        delegate: Row {
                            required property var modelData
                            width: (parent.width - parent.columnSpacing * (parent.columns - 1)) / parent.columns
                            spacing: Math.round(7 * root.uiScale)

                            MiniIconBadge {
                                anchors.verticalCenter: parent.verticalCenter
                                iconName: modelData.icon
                            }

                            Column {
                                anchors.verticalCenter: parent.verticalCenter
                                width: parent.width - Math.round(31 * root.uiScale)
                                spacing: 1
                                Text {
                                    width: parent.width
                                    elide: Text.ElideRight
                                    text: modelData.t
                                    color: CraftTheme.inkDark
                                    font.family: CraftTheme.serifFont
                                    font.pixelSize: Math.max(8, Math.round(9.2 * root.uiScale))
                                    font.bold: true
                                }
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: modelData.d
                                    color: CraftTheme.inkMuted
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(7, Math.round(8 * root.uiScale))
                                }
                            }
                        }
                    }
                }

                // Hand-inked rule
                Rectangle {
                    width: parent.width
                    height: 1
                    color: CraftTheme.inkRule
                    opacity: 0.7
                }

                // ── SECTION 3: Keyboard & Mouse Shortcuts (Visual Keycaps) ──
                Text {
                    text: "KEYBINDS & CONTROLS"
                    color: CraftTheme.inkMuted
                    font.family: CraftTheme.serifFont
                    font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
                    font.bold: true
                    font.letterSpacing: 0.9
                }

                Rectangle {
                    width: parent.width
                    height: kbCol.implicitHeight + Math.round(14 * root.uiScale)
                    radius: Math.round(6 * root.uiScale)
                    color: CraftTheme.parchmentRowBg
                    border.width: 1
                    border.color: CraftTheme.inkRule

                    Column {
                        id: kbCol
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.margins: Math.round(8 * root.uiScale)
                        spacing: Math.round(6 * root.uiScale)

                        Repeater {
                            model: [
                                { keys: ["Scroll", "PgUp", "PgDn"], desc: "Zoom in / out smoothly" },
                                { keys: ["Drag", "↑ ↓ ← →"], desc: "Pan around the village when zoomed in" },
                                { keys: ["Double-Click"], desc: "Toggle All (1.0×) overview & close-up" },
                                { keys: ["W A S D", "Shift"], desc: "Walk & sprint in Walk mode" },
                                { keys: ["E", "Space"], desc: "Talk to nearby villager / interact in Walk mode" },
                                { keys: ["L"], desc: "Toggle Smite mode (right-click or Esc to exit)" },
                                { keys: ["F11", "Esc"], desc: "Fullscreen toggle · Exit Walk / Smite / close" }
                            ]
                            delegate: Item {
                                required property var modelData
                                width: parent.width
                                height: Math.max(kRow.implicitHeight, dTxt.implicitHeight)

                                Row {
                                    id: kRow
                                    anchors.left: parent.left
                                    anchors.verticalCenter: parent.verticalCenter
                                    spacing: Math.round(4 * root.uiScale)
                                    Repeater {
                                        model: modelData.keys
                                        delegate: KeyCap {
                                            required property string modelData
                                            label: modelData
                                        }
                                    }
                                }

                                Text {
                                    id: dTxt
                                    anchors.left: kRow.right
                                    anchors.leftMargin: Math.round(8 * root.uiScale)
                                    anchors.right: parent.right
                                    anchors.verticalCenter: parent.verticalCenter
                                    wrapMode: Text.WordWrap
                                    text: modelData.desc
                                    color: CraftTheme.inkBody
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(7, Math.round(8.5 * root.uiScale))
                                }
                            }
                        }
                    }
                }

                // ── SECTION 4: Scouts & Interactive Landmarks Tip ──
                Text {
                    width: parent.width
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    text: "Tip: Click villagers to chat · Drag & drop them onto neighbors · Click Scouts (Ragnar, Caelumir, Miso, Corvus, Vermund, Pips, Chief Grrgl) for Free Games · Click Klara's Map Table in Widgetwick for the World Map!"
                    color: CraftTheme.inkMuted
                    font.family: CraftTheme.serifFont
                    font.italic: true
                    font.pixelSize: Math.max(7, Math.round(8 * root.uiScale))
                }
            }
        }

        // Warm Sepia & Brass Vertical ScrollBar (appears whenever content overflows)
        Item {
            id: scrollTrack
            visible: guideFlick.contentHeight > guideFlick.height + 2
            anchors.top: guideFlick.top
            anchors.bottom: guideFlick.bottom
            anchors.right: parent.right
            width: Math.max(6, Math.round(7 * root.uiScale))

            readonly property real maxScroll: Math.max(1, guideFlick.contentHeight - guideFlick.height)
            readonly property real thumbH: Math.max(Math.round(24 * root.uiScale), Math.round(height * (guideFlick.height / Math.max(1, guideFlick.contentHeight))))
            readonly property real travelH: Math.max(1, height - thumbH)

            // Subtle parchment groove
            Rectangle {
                anchors.fill: parent
                radius: width * 0.5
                color: "#26a8824c"
                border.width: 1
                border.color: CraftTheme.inkRule
            }

            // Draggable sepia-brass thumb
            Rectangle {
                x: 1
                y: Math.round((guideFlick.contentY / scrollTrack.maxScroll) * scrollTrack.travelH)
                width: parent.width - 2
                height: scrollTrack.thumbH
                radius: width * 0.5
                gradient: Gradient {
                    GradientStop { position: 0.0; color: sbMouse.containsMouse || sbMouse.pressed ? "#b5854b" : "#966d3e" }
                    GradientStop { position: 1.0; color: sbMouse.containsMouse || sbMouse.pressed ? "#7e562b" : "#644323" }
                }
            }

            MouseArea {
                id: sbMouse
                anchors.fill: parent
                anchors.margins: -3
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                function scrollToY(my) {
                    var frac = Math.max(0.0, Math.min(1.0, (my - scrollTrack.thumbH * 0.5) / scrollTrack.travelH));
                    guideFlick.contentY = Math.round(frac * scrollTrack.maxScroll);
                }
                onPressed: function(mouse) { scrollToY(mouse.y); }
                onPositionChanged: function(mouse) { if (pressed) scrollToY(mouse.y); }
            }
        }
    }
}
