import QtQuick
import "../Singletons"
import Ryoku.Ui.Singletons

// Visual Controls, UI Legend & Keybinds Guide Modal (Carved Timber & Hammered Brass)
Item {
    id: root

    property bool open: false
    property real s: 1.0

    anchors.fill: parent
    visible: open
    z: 270

    readonly property real uiScale: Math.max(0.85, Math.min(1.75, root.s))

    // Reusable tactile carved keycap pill (e.g. "PgUp", "W A S D", "F11")
    component KeyCap: Rectangle {
        property string label: ""
        width: Math.max(Math.round(26 * root.uiScale), kcText.implicitWidth + Math.round(12 * root.uiScale))
        height: Math.round(19 * root.uiScale)
        radius: Math.round(5 * root.uiScale)
        border.width: 1
        border.color: "#c8a064"
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#4e3624" }
            GradientStop { position: 1.0; color: "#2a1b11" }
        }
        Text {
            id: kcText
            anchors.centerIn: parent
            text: parent.label
            color: "#fff5e2"
            font.family: Theme.font
            font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
            font.bold: true
        }
    }

    // Reusable mini carved UI icon badge matching the real HUD keys
    component MiniIconBadge: Rectangle {
        property string glyph: ""
        property color tintTop: "#4a3322"
        property color tintBot: "#24160e"
        property color rim: "#9a7449"
        width: Math.round(22 * root.uiScale)
        height: Math.round(22 * root.uiScale)
        radius: Math.round(6 * root.uiScale)
        border.width: 1
        border.color: rim
        gradient: Gradient {
            GradientStop { position: 0.0; color: tintTop }
            GradientStop { position: 1.0; color: tintBot }
        }
        Text {
            anchors.centerIn: parent
            text: parent.glyph
            color: "#fff6e8"
            font.pixelSize: Math.max(9, Math.round(11 * root.uiScale))
        }
    }

    // Dimmed click-outside backdrop
    Rectangle {
        anchors.fill: parent
        color: "#b40c0806"
        MouseArea {
            anchors.fill: parent
            onClicked: root.open = false
        }
    }

    // Carved Walnut & Brass Modal Frame
    Rectangle {
        id: frame
        anchors.centerIn: parent
        width: Math.min(Math.round(540 * root.uiScale), Math.max(260, root.width - 24))
        height: Math.min(Math.round(470 * root.uiScale), Math.max(190, root.height - 24))
        radius: Math.round(12 * root.uiScale)
        border.width: 1
        border.color: "#c49658"
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#f8342317" }
            GradientStop { position: 0.45; color: "#f823160f" }
            GradientStop { position: 1.0; color: "#fa160d08" }
        }

        // Inner gold bevel trim
        Rectangle {
            anchors.fill: parent
            anchors.margins: 2
            radius: Math.max(8, frame.radius - 2)
            color: "transparent"
            border.width: 1
            border.color: "#38ffdfb4"
        }

        MouseArea { anchors.fill: parent }

        // Header Bar
        Item {
            id: headerBar
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.margins: Math.round(12 * root.uiScale)
            height: Math.round(26 * root.uiScale)

            Row {
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                spacing: Math.round(7 * root.uiScale)

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: "📖"
                    font.pixelSize: Math.round(14 * root.uiScale)
                }
                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Widgetwick Controls & UI Guide"
                    color: "#fff3de"
                    font.family: Theme.font
                    font.pixelSize: Math.max(10, Math.round(12.5 * root.uiScale))
                    font.bold: true
                }
            }

            Rectangle {
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                width: Math.round(22 * root.uiScale)
                height: width
                radius: width * 0.5
                color: closeHov.containsMouse ? "#96642420" : "#552c1d14"
                border.width: 1
                border.color: closeHov.containsMouse ? "#e89888" : "#866038"
                Text {
                    anchors.centerIn: parent
                    text: "✕"
                    color: "#f6e4cc"
                    font.pixelSize: Math.max(8, Math.round(10 * root.uiScale))
                    font.bold: true
                }
                MouseArea {
                    id: closeHov
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.open = false
                }
            }
        }

        // Brass divider
        Rectangle {
            id: topDiv
            anchors.top: headerBar.bottom
            anchors.topMargin: Math.round(6 * root.uiScale)
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: Math.round(12 * root.uiScale)
            anchors.rightMargin: Math.round(12 * root.uiScale)
            height: 1
            color: "#55b48850"
        }

        // Scrollable Visual Guide Content (fits any screen from small 384px card to 4K!)
        Flickable {
            id: guideFlick
            anchors.top: topDiv.bottom
            anchors.topMargin: Math.round(8 * root.uiScale)
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            anchors.leftMargin: Math.round(12 * root.uiScale)
            anchors.rightMargin: Math.round((guideFlick.contentHeight > guideFlick.height ? 22 : 12) * root.uiScale)
            anchors.bottomMargin: Math.round(10 * root.uiScale)
            contentWidth: width
            contentHeight: guideCol.implicitHeight + Math.round(8 * root.uiScale)
            clip: true
            boundsBehavior: Flickable.StopAtBounds

            Column {
                id: guideCol
                width: parent.width
                spacing: Math.round(10 * root.uiScale)

                // ── SECTION 1: Minimizable Bars & Weather Setup (Visual Callouts) ──
                Text {
                    text: "UI BARS & WEATHER SETUP"
                    color: "#d8b478"
                    font.family: Theme.font
                    font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
                    font.bold: true
                    font.letterSpacing: 0.8
                }

                // 3 Visual Feature Cards
                Column {
                    width: parent.width
                    spacing: Math.round(6 * root.uiScale)

                    // Card 1: Minimizable Camera & Village Bars
                    Rectangle {
                        width: parent.width
                        height: barTipRow.implicitHeight + Math.round(14 * root.uiScale)
                        radius: Math.round(8 * root.uiScale)
                        color: "#44140b06"
                        border.width: 1
                        border.color: "#55866038"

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
                                MiniIconBadge { glyph: "🧭"; rim: "#d4af7e" }
                                MiniIconBadge { glyph: "🗺"; rim: "#d4af7e" }
                            }

                            Column {
                                width: parent.width - Math.round(58 * root.uiScale)
                                spacing: 2
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: "Minimizable Camera (Bottom-Left) & Realms (Bottom-Right)"
                                    color: "#fff0d8"
                                    font.family: Theme.font
                                    font.pixelSize: Math.max(8, Math.round(9.5 * root.uiScale))
                                    font.bold: true
                                }
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: "Click ‹ or › on the outer corner of either bar to collapse it into a single 🧭 or 🗺 button. Click the icon anytime to expand it back."
                                    color: "#cbb8a2"
                                    font.family: Theme.font
                                    font.pixelSize: Math.max(7, Math.round(8.5 * root.uiScale))
                                }
                            }
                        }
                    }

                    // Card 2: Weather Forecast, City & Moon
                    Rectangle {
                        width: parent.width
                        height: weatherTipRow.implicitHeight + Math.round(14 * root.uiScale)
                        radius: Math.round(8 * root.uiScale)
                        color: "#44140b06"
                        border.width: 1
                        border.color: "#554a78a8"

                        Row {
                            id: weatherTipRow
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.verticalCenter: parent.verticalCenter
                            anchors.margins: Math.round(8 * root.uiScale)
                            spacing: Math.round(8 * root.uiScale)

                            MiniIconBadge {
                                anchors.verticalCenter: parent.verticalCenter
                                glyph: "⛅"
                                tintTop: "#365b80"
                                tintBot: "#1c334a"
                                rim: "#98cef8"
                            }

                            Column {
                                width: parent.width - Math.round(32 * root.uiScale)
                                spacing: 2
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: "Live Local Weather, +8h Forecast & Lunar Cycle"
                                    color: "#e6f4ff"
                                    font.family: Theme.font
                                    font.pixelSize: Math.max(8, Math.round(9.5 * root.uiScale))
                                    font.bold: true
                                }
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: "Click the Weather badge to type your City (press Set City), scrub the Now..+8h forecast slider to preview rain/snow, toggle ❄ Force Snow, or check the live 🌕 Moon phase & sunrise/sunset."
                                    color: "#c0d0e0"
                                    font.family: Theme.font
                                    font.pixelSize: Math.max(7, Math.round(8.5 * root.uiScale))
                                }
                            }
                        }
                    }
                }

                // ── SECTION 2: Visual Icon Legend (What Every Carved Button Does) ──
                Text {
                    text: "TOOLBAR BUTTONS"
                    color: "#d8b478"
                    font.family: Theme.font
                    font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
                    font.bold: true
                    font.letterSpacing: 0.8
                }

                Grid {
                    width: parent.width
                    columns: width >= Math.round(360 * root.uiScale) ? 2 : 1
                    columnSpacing: Math.round(8 * root.uiScale)
                    rowSpacing: Math.round(5 * root.uiScale)

                    Repeater {
                        model: [
                            { g: "⏸", t: "Pause / Play", d: "Freeze or resume the village simulation" },
                            { g: "↻", t: "Reload", d: "Refresh scene & feeds (Right-click: pin toggle)" },
                            { g: "⛶", t: "Expand / Widget", d: "Toggle fullscreen window & desktop card" },
                            { g: "👥", t: "Folk Roster", d: "See all villagers & click any to focus camera" },
                            { g: "💬", t: "Speech Bubbles", d: "Show or hide villager dialogue bubbles" },
                            { g: "🎮", t: "Walk Mode", d: "Possess the village guide & explore on foot" },
                            { g: "🏠", t: "Roofs Cutaway", d: "Toggle roofs to peek inside cozy interiors" },
                            { g: "⛰", t: "Mines (Kragdûr)", d: "Cut away the mountain to see deep miners" },
                            { g: "⚙", t: "Settings", d: "UI/Bubble size & opacity, Zoom, News %, PC stats" },
                            { g: "🎁", t: "Free PC Games", d: "Open via Settings or click each realm's Scout!" }
                        ]
                        delegate: Row {
                            required property var modelData
                            width: (parent.width - parent.columnSpacing * (parent.columns - 1)) / parent.columns
                            spacing: Math.round(6 * root.uiScale)

                            MiniIconBadge {
                                anchors.verticalCenter: parent.verticalCenter
                                glyph: modelData.g
                            }

                            Column {
                                anchors.verticalCenter: parent.verticalCenter
                                width: parent.width - Math.round(28 * root.uiScale)
                                spacing: 1
                                Text {
                                    text: modelData.t
                                    color: "#fff2df"
                                    font.family: Theme.font
                                    font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
                                    font.bold: true
                                }
                                Text {
                                    width: parent.width
                                    wrapMode: Text.WordWrap
                                    text: modelData.d
                                    color: "#b8a48e"
                                    font.family: Theme.font
                                    font.pixelSize: Math.max(7, Math.round(8 * root.uiScale))
                                }
                            }
                        }
                    }
                }

                // ── SECTION 3: Keyboard & Mouse Shortcuts (Visual Keycaps) ──
                Text {
                    text: "KEYBINDS & CONTROLS"
                    color: "#d8b478"
                    font.family: Theme.font
                    font.pixelSize: Math.max(8, Math.round(9 * root.uiScale))
                    font.bold: true
                    font.letterSpacing: 0.8
                }

                Rectangle {
                    width: parent.width
                    height: kbCol.implicitHeight + Math.round(14 * root.uiScale)
                    radius: Math.round(8 * root.uiScale)
                    color: "#44140b06"
                    border.width: 1
                    border.color: "#55866038"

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
                                { keys: ["W A S D", "Shift"], desc: "Walk & sprint in 🎮 Walk mode" },
                                { keys: ["E", "Space"], desc: "Talk to nearby villager / interact in Walk mode" },
                                { keys: ["F11", "Esc"], desc: "Fullscreen toggle · Exit Walk / close window" }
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
                                    color: "#dfd0bc"
                                    font.family: Theme.font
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
                    text: "Tip: Click villagers to chat · Drag & drop them onto neighbors · Click Scouts (Ragnar, Caelumir, Miso, Corvus, Vermund, Pips) for Free Games · Click Klara's Map Table in Widgetwick for the World Map!"
                    color: "#a89278"
                    font.family: Theme.font
                    font.pixelSize: Math.max(7, Math.round(8 * root.uiScale))
                }
            }
        }

        // Sleek Carved-Brass Vertical ScrollBar (appears whenever content overflows)
        Item {
            id: scrollTrack
            visible: guideFlick.contentHeight > guideFlick.height + 2
            anchors.top: guideFlick.top
            anchors.bottom: guideFlick.bottom
            anchors.right: parent.right
            anchors.rightMargin: Math.round(7 * root.uiScale)
            width: Math.max(6, Math.round(7 * root.uiScale))

            readonly property real maxScroll: Math.max(1, guideFlick.contentHeight - guideFlick.height)
            readonly property real thumbH: Math.max(Math.round(24 * root.uiScale), Math.round(height * (guideFlick.height / Math.max(1, guideFlick.contentHeight))))
            readonly property real travelH: Math.max(1, height - thumbH)

            // Recessed carved groove
            Rectangle {
                anchors.fill: parent
                radius: width * 0.5
                color: "#66100805"
                border.width: 1
                border.color: "#447c5a38"
            }

            // Draggable antique-brass thumb
            Rectangle {
                x: 1
                y: Math.round((guideFlick.contentY / scrollTrack.maxScroll) * scrollTrack.travelH)
                width: parent.width - 2
                height: scrollTrack.thumbH
                radius: width * 0.5
                gradient: Gradient {
                    GradientStop { position: 0.0; color: sbMouse.containsMouse || sbMouse.pressed ? "#f0cc8c" : "#c8a064" }
                    GradientStop { position: 1.0; color: sbMouse.containsMouse || sbMouse.pressed ? "#b48444" : "#865e32" }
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
