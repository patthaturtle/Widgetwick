import QtQuick

// Handcrafted in-world roadside Merchant Guild Exchange Noticeboard (pixel art, Y-sorted).
// Visible on the map ONLY when Market Ticker is enabled and "Map Board" is turned on.
Item {
    id: root

    property var marketService: null
    property real boardX: 212
    property real boardY: 178
    property bool useExistingProp: false
    property string boardStyle: "main"
    property int propW: 34
    property int propH: 38

    readonly property var _palettes: ({
        main:        { post: "#4e301a", postHi: "#78502e", frame: "#5a381e", frameHov: "#7e5430", border: "#2f1b0d", borderHov: "#e8c47a", paper: "#efe2c2", roof1: "#4a2c18", roof2: "#683e22", roof3: "#7f4e2b", ridge: "#c89d4e", crest: "#e6be62", crestHi: "#fff2c2" },
        elven:       { post: "#8c867a", postHi: "#bfb9ac", frame: "#7d766b", frameHov: "#a8a296", border: "#3d3a34", borderHov: "#bfe8ff", paper: "#f2efe4", roof1: "#2b425c", roof2: "#3b5878", roof3: "#4f7296", ridge: "#d6d2c8", crest: "#9be0ff", crestHi: "#eef9ff" },
        undercanopy: { post: "#4f442c", postHi: "#706242", frame: "#563b26", frameHov: "#7a5436", border: "#2a1f14", borderHov: "#d8c47a", paper: "#eee4c4", roof1: "#5e7a3c", roof2: "#8e4830", roof3: "#a85c3c", ridge: "#d4b464", crest: "#f0cc68", crestHi: "#fff4c6" },
        duskhollow:  { post: "#363a44", postHi: "#545a68", frame: "#3a363c", frameHov: "#524c56", border: "#1c1e24", borderHov: "#e8d498", paper: "#e6dcc4", roof1: "#222634", roof2: "#2c3242", roof3: "#3e465c", ridge: "#9e9888", crest: "#e8d498", crestHi: "#fff4d2" },
        kragdur:     { post: "#3a383a", postHi: "#625d5e", frame: "#4a3e38", frameHov: "#68564c", border: "#201c1a", borderHov: "#f0c458", paper: "#ebe0c4", roof1: "#3e3632", roof2: "#584c46", roof3: "#745d4c", ridge: "#c89648", crest: "#f0c458", crestHi: "#fff0b8" },
        vilewick:    { post: "#2c2a30", postHi: "#48444e", frame: "#342f3a", frameHov: "#4d4556", border: "#18141c", borderHov: "#68e088", paper: "#d8e2cc", roof1: "#28222c", roof2: "#38323e", roof3: "#484050", ridge: "#68786a", crest: "#68e088", crestHi: "#c8ffd4" },
        mrglmire:    { post: "#645644", postHi: "#8e7c62", frame: "#62503e", frameHov: "#846e54", border: "#2c221a", borderHov: "#a8e6dc", paper: "#f0e8d0", roof1: "#284c4a", roof2: "#3a6c68", roof3: "#4f8882", ridge: "#c8b898", crest: "#f2e8d4", crestHi: "#ffffff" }
    })
    readonly property var _pal: _palettes[root.boardStyle] || _palettes.main

    signal boardClicked()

    width: useExistingProp ? propW : 34
    height: useExistingProp ? propH : 38
    x: Math.round(boardX - width * 0.5)
    y: Math.round(boardY - height + (useExistingProp ? 1 : 4))
    z: useExistingProp ? 260 : Math.round(boardY)

    readonly property var _entries: (root.marketService && root.marketService.entries) ? root.marketService.entries : []
    readonly property string _tooltipText: {
        if (!root.marketService) return "Merchant Guild";
        var s = root.marketService.badgeSummary;
        return (s && s.length > 0 && s !== "Guild") ? ("Guild · " + s) : "Merchant Guild Ledger";
    }

    // Subtle highlight overlay when attached to an existing painted map prop
    Rectangle {
        visible: root.useExistingProp && boardHover.containsMouse
        anchors.fill: parent
        radius: 2
        color: "#22ffd984"
        border.width: 1
        border.color: "#d8b464"
    }

    // Procedural roadside board (only for realms without a painted noticeboard prop)
    Item {
        visible: !root.useExistingProp
        anchors.fill: parent

        // Grounded stepped-pixel shadow beneath posts
        Rectangle { x: 3;  y: 33; width: 28; height: 4; color: "#2e080604"; antialiasing: false }
        Rectangle { x: 6;  y: 32; width: 22; height: 2; color: "#24080604"; antialiasing: false }

        // Twin oak support posts
        Rectangle { x: 6;  y: 22; width: 4; height: 14; color: root._pal.post; antialiasing: false }
        Rectangle { x: 7;  y: 22; width: 1; height: 13; color: root._pal.postHi; antialiasing: false }
        Rectangle { x: 24; y: 22; width: 4; height: 14; color: root._pal.post; antialiasing: false }
        Rectangle { x: 25; y: 22; width: 1; height: 13; color: root._pal.postHi; antialiasing: false }

        // Carved noticeboard frame
        Rectangle {
            x: 2; y: 8; width: 30; height: 18
            color: boardHover.containsMouse ? root._pal.frameHov : root._pal.frame
            border.width: 1
            border.color: boardHover.containsMouse ? root._pal.borderHov : root._pal.border
            antialiasing: false

            // Warm parchment ledger sheet pinned inside
            Rectangle { x: 3; y: 3; width: 24; height: 12; color: root._pal.paper; antialiasing: false }
            // Corner brass pins
            Rectangle { x: 4;  y: 4; width: 1; height: 1; color: root._pal.ridge; antialiasing: false }
            Rectangle { x: 25; y: 4; width: 1; height: 1; color: root._pal.ridge; antialiasing: false }

            // Miniature ink rate lines + live green/red trend ticks
            Repeater {
                model: 3
                Item {
                    required property int index
                    readonly property var e: (index < root._entries.length) ? root._entries[index] : null
                    x: 5
                    y: 5 + index * 3
                    width: 20
                    height: 2

                    Rectangle { x: 0; y: 0; width: 6; height: 1; color: "#5e4a38"; antialiasing: false }
                    Rectangle { x: 8; y: 0; width: 7; height: 1; color: "#8c755e"; antialiasing: false }
                    Rectangle {
                        x: 17; y: 0; width: 3; height: 2
                        color: e ? (e.isUp ? "#367c3b" : "#b8352a") : "#b5a080"
                        antialiasing: false
                    }
                }
            }
        }

        // Pitched shingled awning roof + ridge trim
        Rectangle { x: 0;  y: 6; width: 34; height: 3; color: root._pal.roof1; antialiasing: false }
        Rectangle { x: 2;  y: 4; width: 30; height: 2; color: root._pal.roof2; antialiasing: false }
        Rectangle { x: 5;  y: 2; width: 24; height: 2; color: root._pal.roof3; antialiasing: false }
        Rectangle { x: 10; y: 1; width: 14; height: 1; color: root._pal.ridge; antialiasing: false }

        // Biome crest on top peak
        Rectangle { x: 15; y: 0; width: 4; height: 3; color: root._pal.crest; antialiasing: false }
        Rectangle { x: 16; y: 1; width: 2; height: 1; color: root._pal.crestHi; antialiasing: false }
    }

    // Hover tooltip above the board
    Rectangle {
        visible: boardHover.containsMouse
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 4
        width: tipCol.implicitWidth + 12
        height: tipCol.implicitHeight + 6
        radius: 4
        color: "#ee1a140e"
        border.width: 1
        border.color: "#d8b464"
        z: 9998

        Column {
            id: tipCol
            anchors.centerIn: parent
            spacing: 1
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: root._tooltipText
                color: "#fff2cf"
                font.family: CraftTheme.bodyFont
                font.pixelSize: 8
                font.bold: true
            }
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "Click to open ledger"
                color: "#c8b292"
                font.family: CraftTheme.bodyFont
                font.pixelSize: 7
            }
        }
    }

    MouseArea {
        id: boardHover
        anchors.fill: parent
        anchors.margins: -3
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: root.boardClicked()
    }
}
