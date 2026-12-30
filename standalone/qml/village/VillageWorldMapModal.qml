import QtQuick
import "VillageConfig.js" as Config
import "VillageSimEngine.js" as SimEngine

Item {
    id: root

    property bool open: false
    property string currentRealm: "main"
    property var travelService: null
    property bool simRunning: true
    property bool ecoActive: false
    property real s: 1.0
    property real arcPhase: 0.0

    signal travelRequested(string realmId)

    anchors.fill: parent
    visible: open
    z: 260

    readonly property real uiScale: Math.max(1.0, Math.min(2.0, Math.max(root.s, width / 640.0)))
    readonly property var activeTrips: (root.travelService && root.travelService.version >= 0 && root.travelService.activeTrips) ? root.travelService.activeTrips : []
    readonly property bool isLanternFestival: SimEngine.isWeekendLanternFestival((new Date()).getHours())

    function _pinCoords(realmId) {
        if (realmId === "main") return { nx: 0.485, ny: 0.615 };
        if (realmId === "elven") return { nx: 0.245, ny: 0.790 };
        if (realmId === "undercanopy") return { nx: 0.755, ny: 0.820 };
        if (realmId === "duskhollow") return { nx: 0.195, ny: 0.525 };
        if (realmId === "kragdur") return { nx: 0.555, ny: 0.315 };
        if (realmId === "vilewick") return { nx: 0.885, ny: 0.520 };
        if (realmId === "mrglmire") return { nx: 0.665, ny: 0.455 };
        return { nx: 0.485, ny: 0.615 };
    }

    function _tripSummaryFor(realmId) {
        var list = root.activeTrips;
        for (var i = 0; i < list.length; i++) {
            var tr = list[i];
            if (!tr) continue;
            if (tr.dest === realmId) return "Visiting: " + tr.name + " (" + tr.goods + ")";
            if (tr.origin === realmId) return "Away → " + (root.travelService ? root.travelService.realmLabel(tr.dest) : tr.dest);
        }
        return "";
    }

    Timer {
        interval: root.ecoActive ? 180 : 90
        running: root.open && root.simRunning && root.activeTrips.length > 0
        repeat: true
        onTriggered: {
            root.arcPhase = (root.arcPhase + (root.ecoActive ? 0.05 : 0.025)) % 1.0;
            tradeArcCanvas.requestPaint();
        }
    }

    // Dimmed backdrop (click outside map to close)
    Rectangle {
        anchors.fill: parent
        color: "#b80d0a08"
        MouseArea {
            anchors.fill: parent
            onClicked: root.open = false
        }
    }

    // Framed Parchment Map Container (carved walnut & brass border)
    Item {
        id: frame
        anchors.centerIn: parent
        readonly property real maxW: Math.max(260, root.width - Math.round(32 * root.uiScale))
        readonly property real maxH: Math.max(180, root.height - Math.round(32 * root.uiScale))
        readonly property real aspect: 1344.0 / 756.0
        width: Math.round(Math.min(maxW, maxH * aspect))
        height: Math.round(width / aspect)

        // Soft drop shadow behind carved frame
        Rectangle {
            anchors.fill: parent
            anchors.topMargin: Math.round(6 * root.uiScale)
            anchors.leftMargin: Math.round(2 * root.uiScale)
            anchors.rightMargin: Math.round(2 * root.uiScale)
            anchors.bottomMargin: -Math.round(4 * root.uiScale)
            radius: Math.round(10 * root.uiScale)
            color: "#7a070402"
        }

        // Carved oak & brass 9-slice frame
        BorderImage {
            anchors.fill: parent
            source: Config.assetUrl("ui/frame_walnut_iron_9s.png")
            border.left: 30
            border.right: 30
            border.top: 30
            border.bottom: 30
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
        }

        // Prevent backdrop close when clicking inside the map frame
        MouseArea {
            anchors.fill: parent
        }

        Image {
            id: mapImage
            anchors.fill: parent
            anchors.margins: Math.round(14 * root.uiScale)
            source: Config.assetUrl("klara_known_lands_map.png")
            fillMode: Image.PreserveAspectFit
            smooth: true

            // Animated golden trader arcs connecting origin & destination realms
            Canvas {
                id: tradeArcCanvas
                anchors.fill: parent
                z: 5
                visible: root.open && root.activeTrips.length > 0
                onVisibleChanged: if (visible) requestPaint()
                onPaint: {
                    var ctx = getContext("2d");
                    ctx.clearRect(0, 0, width, height);
                    var list = root.activeTrips;
                    if (!list || list.length === 0) return;
                    for (var i = 0; i < list.length; i++) {
                        var tr = list[i];
                        if (!tr) continue;
                        var p0 = root._pinCoords(tr.origin);
                        var p1 = root._pinCoords(tr.dest);
                        var x0 = width * p0.nx;
                        var y0 = height * p0.ny;
                        var x1 = width * p1.nx;
                        var y1 = height * p1.ny;
                        var cx = (x0 + x1) * 0.5;
                        var cy = (y0 + y1) * 0.5 - Math.max(24, Math.hypot(x1 - x0, y1 - y0) * 0.18);

                        ctx.save();
                        ctx.strokeStyle = "rgba(246, 206, 108, 0.85)";
                        ctx.lineWidth = Math.max(1.5, 2.0 * root.uiScale);
                        if (typeof ctx.setLineDash === "function") ctx.setLineDash([6, 5]);
                        ctx.beginPath();
                        ctx.moveTo(x0, y0);
                        ctx.quadraticCurveTo(cx, cy, x1, y1);
                        ctx.stroke();
                        ctx.restore();

                        var t = tr.departing ? (1.0 - root.arcPhase) : root.arcPhase;
                        var omt = 1.0 - t;
                        var mx = omt * omt * x0 + 2 * omt * t * cx + t * t * x1;
                        var my = omt * omt * y0 + 2 * omt * t * cy + t * t * y1;
                        var rGlow = 7 * root.uiScale;
                        var g = ctx.createRadialGradient(mx, my, 1, mx, my, rGlow);
                        g.addColorStop(0.0, "rgba(255, 244, 180, 0.95)");
                        g.addColorStop(1.0, "rgba(242, 178, 66, 0.0)");
                        ctx.fillStyle = g;
                        ctx.beginPath();
                        ctx.arc(mx, my, rGlow, 0, Math.PI * 2);
                        ctx.fill();

                        ctx.fillStyle = "#fff6cf";
                        ctx.beginPath();
                        ctx.arc(mx, my, Math.max(2.5, 3.0 * root.uiScale), 0, Math.PI * 2);
                        ctx.fill();
                    }
                }
            }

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
                    readonly property bool showBelow: modelData.ny < 0.35
                    readonly property string pinTripText: root._tripSummaryFor(modelData.id)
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
                            running: root.open && root.simRunning && pinItem.isHere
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

                    // Active trader badge dot on pins hosting or sending a traveler
                    Rectangle {
                        visible: pinItem.pinTripText.length > 0
                        anchors.top: parent.top
                        anchors.right: parent.right
                        anchors.topMargin: Math.round(2 * root.uiScale)
                        anchors.rightMargin: Math.round(2 * root.uiScale)
                        width: Math.max(6, Math.round(7 * root.uiScale))
                        height: width
                        radius: width * 0.5
                        color: "#f6cc56"
                        border.width: 1
                        border.color: "#4d2f14"
                    }

                    // Edge-clamped hover tooltip (flips below for northern pins like Kragdûr)
                    Item {
                        id: tipBox
                        visible: pinHover.containsMouse
                        readonly property real desiredW: tipCol.implicitWidth + Math.round(18 * root.uiScale)
                        width: Math.min(desiredW, mapImage.width - Math.round(16 * root.uiScale))
                        height: tipCol.implicitHeight + Math.round(10 * root.uiScale)
                        x: {
                            var ideal = (pinItem.width - width) * 0.5;
                            var minX = -pinItem.x + Math.round(8 * root.uiScale);
                            var maxX = mapImage.width - pinItem.x - width - Math.round(8 * root.uiScale);
                            return Math.max(minX, Math.min(maxX, ideal));
                        }
                        y: pinItem.showBelow
                            ? (pinItem.height + Math.round(4 * root.uiScale))
                            : (-height - Math.round(4 * root.uiScale))
                        z: 20

                        Rectangle {
                            anchors.fill: parent
                            anchors.topMargin: 2
                            radius: Math.round(5 * root.uiScale)
                            color: "#66080503"
                        }

                        Rectangle {
                            anchors.fill: parent
                            radius: Math.round(5 * root.uiScale)
                            color: "#f2261a11"
                            border.width: Math.max(1, Math.round(1.2 * root.uiScale))
                            border.color: CraftTheme.woodGold
                        }

                        Column {
                            id: tipCol
                            anchors.centerIn: parent
                            spacing: Math.round(2 * root.uiScale)

                            Row {
                                anchors.horizontalCenter: parent.horizontalCenter
                                spacing: Math.round(5 * root.uiScale)

                                Text {
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: modelData.label
                                    color: CraftTheme.woodInk
                                    font.family: CraftTheme.serifFont
                                    font.pixelSize: Math.round(9.5 * root.uiScale)
                                    font.bold: true
                                }

                                Text {
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: pinItem.isHere ? "· Here" : "· Travel"
                                    color: pinItem.isHere ? "#f29a8f" : CraftTheme.woodGoldBright
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.round(8.5 * root.uiScale)
                                    font.bold: true
                                }
                            }

                            Text {
                                visible: pinItem.pinTripText.length > 0
                                anchors.horizontalCenter: parent.horizontalCenter
                                text: pinItem.pinTripText
                                color: "#f8e096"
                                font.family: CraftTheme.bodyFont
                                font.pixelSize: Math.round(7.5 * root.uiScale)
                            }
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

        // Live Active Trader / Weekend Lantern Festival Status Pill
        Rectangle {
            visible: root.activeTrips.length > 0 || root.isLanternFestival
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: Math.round(18 * root.uiScale)
            width: Math.min(parent.width - Math.round(36 * root.uiScale), statusTxt.implicitWidth + Math.round(20 * root.uiScale))
            height: statusTxt.implicitHeight + Math.round(8 * root.uiScale)
            radius: Math.round(6 * root.uiScale)
            color: "#e6241911"
            border.width: 1
            border.color: CraftTheme.woodGold
            z: 25

            Text {
                id: statusTxt
                anchors.centerIn: parent
                width: Math.min(implicitWidth, parent.parent.width - Math.round(56 * root.uiScale))
                text: {
                    var parts = [];
                    if (root.isLanternFestival) {
                        parts.push("All-Realms Lantern Festival · Paper lanterns aglow across all 7 realms");
                    }
                    if (root.activeTrips.length > 0) {
                        var tr = root.activeTrips[0];
                        var oLbl = root.travelService ? root.travelService.realmLabel(tr.origin) : tr.origin;
                        var dLbl = root.travelService ? root.travelService.realmLabel(tr.dest) : tr.dest;
                        parts.push("Active Trader: " + tr.name + " · " + oLbl + (tr.departing ? " ← " : " → ") + dLbl);
                    }
                    return parts.join("   |   ");
                }
                color: "#f8e4ae"
                font.family: CraftTheme.bodyFont
                font.pixelSize: Math.round(8.5 * root.uiScale)
                font.bold: true
                elide: Text.ElideRight
            }
        }

        // Wax-seal close button (top-right corner of carved frame)
        CraftWaxSealButton {
            variant: "close"
            uiScale: root.uiScale
            anchors.top: parent.top
            anchors.right: parent.right
            anchors.topMargin: Math.round(2 * root.uiScale)
            anchors.rightMargin: Math.round(2 * root.uiScale)
            z: 30
            onClicked: root.open = false
        }
    }
}
