import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    property bool open: false
    property string currentRealm: "main"
    property real s: 1.0

    signal travelRequested(string realmId)

    anchors.fill: parent
    visible: open
    z: 260

    readonly property real uiScale: Math.max(1.0, Math.min(2.0, Math.max(root.s, width / 640.0)))

    // Dimmed backdrop (click outside map to close)
    Rectangle {
        anchors.fill: parent
        color: "#b80d0a08"
        MouseArea {
            anchors.fill: parent
            onClicked: root.open = false
        }
    }

    // Framed Parchment Map Container
    Rectangle {
        id: frame
        anchors.centerIn: parent
        readonly property real maxW: Math.max(260, root.width - Math.round(32 * root.uiScale))
        readonly property real maxH: Math.max(180, root.height - Math.round(32 * root.uiScale))
        readonly property real aspect: 1344.0 / 756.0
        width: Math.round(Math.min(maxW, maxH * aspect))
        height: Math.round(width / aspect)
        radius: Math.round(8 * root.uiScale)
        color: "#221811"
        border.width: Math.max(2, Math.round(2 * root.uiScale))
        border.color: "#9a7449"

        // Prevent backdrop close when clicking inside the map frame
        MouseArea {
            anchors.fill: parent
        }

        Image {
            id: mapImage
            anchors.fill: parent
            anchors.margins: Math.round(5 * root.uiScale)
            source: Config.assetUrl("klara_known_lands_map.png")
            fillMode: Image.PreserveAspectFit
            smooth: true

            // Interactive Realm Pins (aligned to 1344x756 painterly Cartographer's Map)
            Repeater {
                model: [
                    {
                        id: "main",
                        label: "Widgetwick",
                        nx: 0.485,
                        ny: 0.615
                    },
                    {
                        id: "elven",
                        label: "Imladris",
                        nx: 0.245,
                        ny: 0.790
                    },
                    {
                        id: "undercanopy",
                        label: "The Under-Canopy",
                        nx: 0.755,
                        ny: 0.820
                    },
                    {
                        id: "duskhollow",
                        label: "Duskhollow",
                        nx: 0.195,
                        ny: 0.525
                    },
                    {
                        id: "kragdur",
                        label: "Kragdûr",
                        nx: 0.555,
                        ny: 0.315
                    },
                    {
                        id: "vilewick",
                        label: "Vilewick",
                        nx: 0.885,
                        ny: 0.520
                    },
                    {
                        id: "mrglmire",
                        label: "Mrglmire Cove",
                        nx: 0.665,
                        ny: 0.455
                    }
                ]

                delegate: Item {
                    id: pinItem
                    required property var modelData
                    readonly property bool isHere: root.currentRealm === modelData.id
                    readonly property bool showBelow: modelData.ny < 0.25
                    x: Math.round(mapImage.width * modelData.nx - width / 2)
                    y: Math.round(mapImage.height * modelData.ny - height / 2)
                    width: Math.round(28 * root.uiScale)
                    height: Math.round(28 * root.uiScale)
                    z: pinHover.containsMouse ? 40 : (isHere ? 15 : 10)

                    // Soft pulsing wax-seal ring on current realm
                    Rectangle {
                        visible: pinItem.isHere
                        anchors.centerIn: parent
                        width: Math.round(22 * root.uiScale)
                        height: width
                        radius: width / 2
                        color: "transparent"
                        border.width: Math.max(1, Math.round(1.5 * root.uiScale))
                        border.color: "#ccbf3b2b"
                        SequentialAnimation on opacity {
                            running: root.open && pinItem.isHere
                            loops: Animation.Infinite
                            NumberAnimation { from: 0.9; to: 0.2; duration: 1100; easing.type: Easing.InOutQuad }
                            NumberAnimation { from: 0.2; to: 0.9; duration: 1100; easing.type: Easing.InOutQuad }
                        }
                    }

                    Rectangle {
                        anchors.centerIn: parent
                        width: Math.round((pinHover.containsMouse ? 17 : 13) * root.uiScale)
                        height: width
                        radius: width / 2
                        color: pinItem.isHere ? "#a6382b" : (pinHover.containsMouse ? "#c88438" : "#784826")
                        border.width: Math.max(1, Math.round(1.6 * root.uiScale))
                        border.color: "#f6e6c4"
                        Behavior on width { NumberAnimation { duration: 120 } }
                    }

                    // Edge-clamped hover tooltip (flips below for northern pins like Kragdûr)
                    Rectangle {
                        id: tipBox
                        visible: pinHover.containsMouse
                        readonly property real desiredW: tipCol.implicitWidth + Math.round(14 * root.uiScale)
                        width: Math.min(desiredW, mapImage.width - Math.round(16 * root.uiScale))
                        height: tipCol.implicitHeight + Math.round(8 * root.uiScale)
                        x: {
                            var ideal = (pinItem.width - width) * 0.5;
                            var minX = -pinItem.x + Math.round(8 * root.uiScale);
                            var maxX = mapImage.width - pinItem.x - width - Math.round(8 * root.uiScale);
                            return Math.max(minX, Math.min(maxX, ideal));
                        }
                        y: pinItem.showBelow
                            ? (pinItem.height + Math.round(4 * root.uiScale))
                            : (-height - Math.round(4 * root.uiScale))
                        radius: Math.round(4 * root.uiScale)
                        color: "#f21d1510"
                        border.width: 1
                        border.color: "#b48a58"
                        z: 20

                        Text {
                            id: tipCol
                            anchors.centerIn: parent
                            text: modelData.label + (pinItem.isHere ? " · Here" : " · Travel")
                            color: "#f6e6c8"
                            font.family: Theme.font
                            font.pixelSize: Math.round(9.5 * root.uiScale)
                            font.bold: true
                        }
                    }

                    MouseArea {
                        id: pinHover
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            root.open = false;
                            root.travelRequested(modelData.id);
                        }
                    }
                }
            }
        }

        // Close button (top-right of frame)
        Rectangle {
            anchors.top: parent.top
            anchors.right: parent.right
            anchors.topMargin: Math.round(8 * root.uiScale)
            anchors.rightMargin: Math.round(8 * root.uiScale)
            width: Math.round(22 * root.uiScale)
            height: Math.round(22 * root.uiScale)
            radius: Math.round(11 * root.uiScale)
            color: closeArea.containsMouse ? "#d03a281c" : "#b81d140e"
            border.width: 1
            border.color: "#9a7449"
            z: 30

            Text {
                anchors.centerIn: parent
                text: "x"
                color: "#f4e4c8"
                font.family: Theme.font
                font.pixelSize: Math.round(10.5 * root.uiScale)
                font.bold: true
            }

            MouseArea {
                id: closeArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.open = false
            }
        }
    }
}
