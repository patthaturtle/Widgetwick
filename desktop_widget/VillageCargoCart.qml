import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons
import "VillageData.js" as VillageData

Item {
    id: root

    property real currentX: 1136
    property real currentY: 784
    property int facingDirection: 1 // 0: down, 1: left, 2: right, 3: up
    property int currentFrame: 0
    property bool isHauling: false
    property bool isMoving: false
    property bool simRunning: true
    property int currentHour: 12
    property real moveSpeed: 36.0
    property var pathQueue: []
    property int routeIdx: 0
    property int lastRouteType: -1
    property string currentRouteName: "Grain & Flour Mill Run"
    property string currentCargoLabel: "Stone-Ground Flour & Grain Sacks"

    readonly property var tradeRoutes: [
        {
            name: "Grain & Flour Mill Run",
            stops: [
                { x: 1136, y: 784, dir: 3, label: "Loading fresh stone-ground flour at the Monumental Windmill" },
                { x: 900,  y: 660, dir: 3, label: "Collecting golden wheat sheaves from Thorfinn's Farmhouse" },
                { x: 390,  y: 552, dir: 3, label: "Delivering milled flour sacks to Astrid's Bakery" },
                { x: 256,  y: 222, dir: 1, label: "Unloading warm bread & grain at Market Square" },
                { x: 1360, y: 372, dir: 2, label: "Returning to the Outskirts Stables for oats & water" }
            ]
        },
        {
            name: "Lumber & Boatwright Timber Haul",
            stops: [
                { x: 1360, y: 222, dir: 2, label: "Loading seasoned pine & oak timber from Thorold's Lumberyard" },
                { x: 800,  y: 222, dir: 3, label: "Delivering long hull planks to Sigurd's Boatyard" },
                { x: 420,  y: 660, dir: 3, label: "Dropping fine joinery beams at Malik's Craftsman Workshop" },
                { x: 342,  y: 442, dir: 3, label: "Unloading oak charcoal & timber at Hakon's Forge" },
                { x: 1360, y: 372, dir: 2, label: "Returning to the Outskirts Stables for oats & water" }
            ]
        },
        {
            name: "Orchard, Honey & Tavern Feast Delivery",
            stops: [
                { x: 1160, y: 632, dir: 3, label: "Loading pressed apple cider & berry crates at Maren's Orchard Barn" },
                { x: 1060, y: 222, dir: 3, label: "Collecting golden wildflower honey jars from Tove's Apiary" },
                { x: 230,  y: 140, dir: 3, label: "Delivering cider kegs & honey mead to Leif's Lakeside Tavern" },
                { x: 256,  y: 222, dir: 1, label: "Stocking the produce & honey stalls at Market Square" },
                { x: 1360, y: 372, dir: 2, label: "Returning to the Outskirts Stables for oats & water" }
            ]
        },
        {
            name: "Wool, Textiles & Leathercraft Run",
            stops: [
                { x: 224,  y: 750, dir: 1, label: "Loading freshly sheared wool bales from Alden's Shepherd Pasture" },
                { x: 842,  y: 442, dir: 3, label: "Delivering fleece bundles to Freya's Weaver Loom" },
                { x: 634,  y: 784, dir: 3, label: "Picking up stitched leather boots from Henrik's Cobbler Shop" },
                { x: 200,  y: 660, dir: 3, label: "Delivering woven cloth & boots to Ingrid's Merchant Depot" },
                { x: 1360, y: 372, dir: 2, label: "Returning to the Outskirts Stables for oats & water" }
            ]
        },
        {
            name: "Pottery, Herbs & Town Hall Supply Run",
            stops: [
                { x: 1260, y: 608, dir: 2, label: "Loading glazed stoneware crocks from Rowan's Pottery Kiln" },
                { x: 170,  y: 222, dir: 1, label: "Delivering apothecary jars & gathering dried herbs from Arnheid" },
                { x: 996,  y: 442, dir: 3, label: "Delivering inkwells, parchment & supplies to Town Hall" },
                { x: 256,  y: 222, dir: 1, label: "Unloading artisan stoneware at the Emerald Market Stall" },
                { x: 1360, y: 372, dir: 2, label: "Returning to the Outskirts Stables for oats & water" }
            ]
        }
    ]

    property var tradeStops: tradeRoutes[0].stops

    signal cartClicked(real sceneX, real sceneY, string cargoLabel)
    signal haulingChanged(bool active)

    visible: root.isHauling
    x: currentX - width / 2
    y: currentY - height + 4
    width: 48
    height: 28
    z: Math.round(currentY)

    function startTradeCircuit(preferredRouteIdx) {
        if (root.isHauling) return;
        var chosenIdx;
        if (preferredRouteIdx !== undefined && preferredRouteIdx >= 0 && preferredRouteIdx < root.tradeRoutes.length) {
            chosenIdx = preferredRouteIdx;
        } else {
            chosenIdx = Math.floor(Math.random() * root.tradeRoutes.length);
            if (root.tradeRoutes.length > 1 && chosenIdx === root.lastRouteType) {
                chosenIdx = (chosenIdx + 1 + Math.floor(Math.random() * (root.tradeRoutes.length - 1))) % root.tradeRoutes.length;
            }
        }
        root.lastRouteType = chosenIdx;
        var routeObj = root.tradeRoutes[chosenIdx];
        root.currentRouteName = routeObj.name;
        root.tradeStops = routeObj.stops;

        root.isHauling = true;
        root.haulingChanged(true);
        root.routeIdx = 0;
        var first = root.tradeStops[0];
        root.currentX = first.x;
        root.currentY = first.y;
        root.facingDirection = first.dir;
        root.currentCargoLabel = first.label;
        stopPauseTimer.interval = 2500;
        stopPauseTimer.restart();
    }

    function stopTradeCircuit() {
        stopPauseTimer.stop();
        root.pathQueue = [];
        root.isMoving = false;
        root.isHauling = false;
        root.haulingChanged(false);
    }

    // Soft grounded shadow under horse & cart wheels
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: 38
        height: 6
        radius: 3
        color: "#2c000000"
    }

    Item {
        id: spriteBox
        width: 48
        height: 28
        anchors.centerIn: parent
        clip: true
        scale: Config.VILLAGER_SCALE
        transformOrigin: Item.Bottom

        Image {
            id: spriteSheet
            source: Config.assetUrl("prop_pack_horse_cart.png")
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * 48
            y: -root.facingDirection * 28
        }
    }

    // Wheel rotation & horse trotting stride timer
    Timer {
        id: strideTimer
        interval: 175
        running: root.simRunning && root.isHauling && root.isMoving
        repeat: true
        onTriggered: root.currentFrame = (root.currentFrame === 1) ? 2 : 1
    }

    // Pause at each trade stop to load/unload crates
    Timer {
        id: stopPauseTimer
        interval: 4500
        repeat: false
        onTriggered: {
            if (!root.isHauling) return;
            root.routeIdx += 1;
            if (root.routeIdx >= root.tradeStops.length) {
                root.stopTradeCircuit();
                return;
            }
            var nextStop = root.tradeStops[root.routeIdx];
            root.currentCargoLabel = nextStop.label;
            var path = VillageData.getPath({ x: root.currentX, y: root.currentY }, nextStop);
            if (!path || path.length === 0) {
                root.stopTradeCircuit();
                return;
            }
            root.pathQueue = path.slice();
            root.isMoving = true;
        }
    }

    // Road waypoint movement
    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!(root.simRunning && root.isHauling && root.pathQueue.length > 0)) return;
            if (root.pathQueue.length === 0) {
                root.isMoving = false;
                root.currentFrame = 0;
                return;
            }
            var wp = root.pathQueue[0];
            var dx = wp.x - root.currentX;
            var dy = wp.y - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 2.5) {
                root.currentX = wp.x;
                root.currentY = wp.y;
                root.pathQueue.shift();
                if (root.pathQueue.length === 0) {
                    root.isMoving = false;
                    root.currentFrame = 0;
                    var st = root.tradeStops[root.routeIdx];
                    if (st && st.dir !== undefined) root.facingDirection = st.dir;
                    stopPauseTimer.interval = 4200;
                    stopPauseTimer.restart();
                }
                return;
            }
            root.isMoving = true;
            var step = root.moveSpeed * dt;
            if (step > dist) step = dist;
            root.currentX += (dx / dist) * step;
            root.currentY += (dy / dist) * step;
            if (Math.abs(dx) >= Math.abs(dy)) {
                root.facingDirection = (dx > 0) ? 2 : 1;
            } else {
                root.facingDirection = (dy > 0) ? 0 : 3;
            }
        }
    }

    Rectangle {
        id: nameTag
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: tagText.implicitWidth + 8
        height: tagText.implicitHeight + 4
        radius: 3
        color: "#dd1b140e"
        border.width: 1
        border.color: "#845e3c"
        opacity: clickArea.containsMouse ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: tagText
            anchors.centerIn: parent
            text: "Frostmane · Cargo Cart"
            color: "#f6e2b6"
            font.family: Theme.font
            font.pixelSize: 9
            font.bold: true
        }
    }

    MouseArea {
        id: clickArea
        anchors.fill: parent
        anchors.margins: -4
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: (mouse) => {
            mouse.accepted = true;
            root.cartClicked(root.currentX, root.currentY - 14, root.currentCargoLabel);
        }
    }
}
