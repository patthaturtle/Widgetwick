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
    property bool chasingBread: false
    property int nibbleTicks: 0

    onShouldShelterChanged: {
        root.chasingBread = false;
        root.nibbleTicks = 0;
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
        root.chasingBread = true;
        root.isSettledSheltered = false;
        root.nibbleTicks = 0;
    }

    x: currentX - width / 2
    y: currentY - height / 2
    width: 24
    height: 24
    z: Math.round(currentY)

    // Subtle water shadow beneath the floating swan
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 2
        width: 16
        height: 5
        radius: 3
        color: "#2808242e"
    }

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
            if (root.nibbleTicks > 0) {
                root.nibbleTicks -= 1;
                if (root.nibbleTicks === 0) {
                    if (root.shouldShelter) {
                        root.targetX = root.shelterX;
                        root.targetY = root.shelterY;
                    } else {
                        root.targetX = root.minX + Math.random() * (root.maxX - root.minX);
                        root.targetY = root.minY + Math.random() * (root.maxY - root.minY);
                    }
                }
                return;
            }
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 3.0) {
                if (root.chasingBread) {
                    root.chasingBread = false;
                    root.nibbleTicks = 32;
                    return;
                }
                if (root.shouldShelter) {
                    if (Math.hypot(root.currentX - root.shelterX, root.currentY - root.shelterY) < 6.0) {
                        root.currentX = root.shelterX;
                        root.currentY = root.shelterY;
                        root.targetX = root.shelterX;
                        root.targetY = root.shelterY;
                        root.isSettledSheltered = true;
                        return;
                    }
                    root.targetX = root.shelterX;
                    root.targetY = root.shelterY;
                    return;
                }
                root.isSettledSheltered = false;
                root.nibbleTicks = 20 + Math.floor(Math.random() * 24);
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
        color: "#e213201b"
        border.width: 1
        border.color: "#8eb88a"
        opacity: hoverArea.containsMouse ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 150 } }

        Text {
            id: swanLbl
            anchors.centerIn: parent
            text: root.swanName + " (White Swan)" + (root.isSettledSheltered ? " · Sheltered Under Willows" : "")
            color: "#edf6df"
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
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.PointingHandCursor
        onClicked: root.swanClicked(root.swanName, root.currentX, root.currentY)
    }
}
