import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons

Item {
    id: root

    property string swanName: "Alqualondë"
    property real currentX: 660
    property real currentY: 706
    property real targetX: 745
    property real targetY: 714
    property real minX: 625
    property real maxX: 778
    property real minY: 670
    property real maxY: 738
    property real moveSpeed: 13.0
    property int facingDirection: 2
    property int currentFrame: 0
    property bool simRunning: true
    property int currentHour: 12
    property bool isRaining: false
    property real shelterX: 648
    property real shelterY: 676

    readonly property bool shouldShelter: isRaining || currentHour >= 19 || currentHour < 6
    property bool isSettledSheltered: false

    onShouldShelterChanged: {
        if (root.shouldShelter) {
            root.targetX = root.shelterX;
            root.targetY = root.shelterY;
            root.isSettledSheltered = false;
        } else {
            root.isSettledSheltered = false;
            root.targetX = root.minX + Math.random() * (root.maxX - root.minX);
            root.targetY = root.minY + Math.random() * (root.maxY - root.minY);
        }
    }

    Component.onCompleted: {
        if (root.shouldShelter) {
            root.currentX = root.shelterX;
            root.currentY = root.shelterY;
            root.targetX = root.shelterX;
            root.targetY = root.shelterY;
            root.isSettledSheltered = true;
        }
    }

    signal swanClicked(string name, real sx, real sy)

    function swimTo(tx, ty) {
        root.targetX = Math.max(root.minX, Math.min(root.maxX, tx));
        root.targetY = Math.max(root.minY, Math.min(root.maxY, ty));
    }

    x: currentX - width / 2
    y: currentY - height / 2
    width: 24
    height: 24
    z: Math.round(currentY)

    Item {
        width: 24
        height: 24
        anchors.centerIn: parent
        clip: true
        scale: 1.0

        Image {
            source: Config.assetUrl("elven_swan.png")
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * 24
            y: -root.facingDirection * 24
        }
    }

    Timer {
        interval: 340
        running: root.simRunning
        repeat: true
        onTriggered: root.currentFrame = (root.currentFrame + 1) % 3
    }

    Timer {
        interval: 55
        running: root.simRunning
        repeat: true
        onTriggered: {
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 3.0) {
                if (root.shouldShelter) {
                    root.currentX = root.shelterX;
                    root.currentY = root.shelterY;
                    root.isSettledSheltered = true;
                    return;
                }
                root.isSettledSheltered = false;
                root.targetX = root.minX + Math.random() * (root.maxX - root.minX);
                root.targetY = root.minY + Math.random() * (root.maxY - root.minY);
                return;
            }
            var step = Math.min(dist, root.moveSpeed * 0.055);
            root.currentX += (dx / dist) * step;
            root.currentY += (dy / dist) * step;
            if (Math.abs(dx) >= Math.abs(dy)) {
                root.facingDirection = (dx >= 0) ? 2 : 1;
            } else {
                root.facingDirection = (dy >= 0) ? 0 : 3;
            }
        }
    }

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: swanLbl.implicitWidth + 8
        height: swanLbl.implicitHeight + 4
        radius: 3
        color: "#ee1b140e"
        border.width: 1
        border.color: "#845e3c"
        opacity: hoverArea.containsMouse ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: swanLbl
            anchors.centerIn: parent
            text: root.swanName + " (White Swan)" + (root.isSettledSheltered ? " · Sheltered Under Willows" : "")
            color: "#f6e2b6"
            font.family: Theme.font
            font.pixelSize: 9
            font.bold: true
        }
    }

    MouseArea {
        id: hoverArea
        anchors.fill: parent
        anchors.margins: -4
        hoverEnabled: true
        acceptedButtons: Qt.NoButton
        cursorShape: Qt.ArrowCursor
    }
}
