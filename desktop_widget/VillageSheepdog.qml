import QtQuick
import "VillageConfig.js" as Config
import "../Singletons"
import Ryoku.Ui.Singletons
import "VillageData.js" as VillageData

Item {
    id: root

    property string dogName: "Bran"
    property string dogRole: "Border Collie · Herding Dog"
    property string spriteSource: Config.assetUrl("animal_sheepdog.png")
    property real minX: 256
    property real maxX: 526
    property real minY: 702
    property real maxY: 758
    property real hearthX: 192
    property real hearthY: 608
    property real currentX: 300
    property real currentY: 738
    property real targetX: 300
    property real targetY: 738
    property int facingDirection: 2 // 0: down, 1: left, 2: right, 3: up
    property int currentFrame: 0
    property real _animAccum: 0
    property bool isMoving: false
    property bool isPanicking: false
    property bool simRunning: true
    readonly property bool _parentEco: !!(root.parent && root.parent.ecoActive)
    readonly property bool inViewport: !(root.parent && root.parent.viewLeft !== undefined)
        || (root.currentX >= (root.parent.viewLeft - 72)
            && root.currentX <= (root.parent.viewRight + 72)
            && root.currentY >= (root.parent.viewTop - 72)
            && root.currentY <= (root.parent.viewBottom + 72))
    property int currentHour: 12
    property bool isRaining: false
    property int dogIndex: 0
    property real moveSpeed: isPanicking ? 58.0 : ((pathQueue.length > 0) ? 34.0 : 28.0)
    property var sheepTargets: []
    property var pathQueue: []

    readonly property bool isNightRest: (currentHour >= 19 || currentHour < 6) || isRaining
    readonly property bool isMeadowHours: (currentHour >= 9 && currentHour < 17)

    onIsNightRestChanged: {
        if (root.isNightRest) {
            var hd = Math.hypot(root.hearthX - root.currentX, root.hearthY - root.currentY);
            if (hd > 4) {
                var hPath = VillageData.getPath({ x: root.currentX, y: root.currentY }, { x: root.hearthX, y: root.hearthY });
                if (hPath && hPath.length > 0) {
                    root.pathQueue = hPath;
                    root.targetX = root.pathQueue[0].x;
                    root.targetY = root.pathQueue[0].y;
                } else {
                    root.targetX = root.hearthX;
                    root.targetY = root.hearthY;
                }
                root.isMoving = true;
            }
        } else {
            updateHerdingZone(true);
        }
    }

    onIsMeadowHoursChanged: {
        updateHerdingZone(true);
    }

    Component.onCompleted: {
        if (root.isNightRest) {
            root.currentX = root.hearthX;
            root.currentY = root.hearthY;
            root.targetX = root.hearthX;
            root.targetY = root.hearthY;
            root.facingDirection = 0;
        } else {
            updateHerdingZone(false);
        }
    }

    function updateHerdingZone(shouldEscort) {
        if (root.isNightRest) return;
        if (root.isMeadowHours) {
            root.minX = 48;
            root.maxX = 256;
            root.minY = 458;
            root.maxY = 552;
            var mX = (root.dogIndex === 0) ? 95 : 210;
            var mY = (root.dogIndex === 0) ? 505 : 535;
            if (shouldEscort) {
                root.pathQueue = [
                    { x: 248, y: 728 },
                    { x: 224, y: 660 },
                    { x: 272, y: 660 },
                    { x: 272, y: 530 },
                    { x: mX, y: mY }
                ];
                root.targetX = root.pathQueue[0].x;
                root.targetY = root.pathQueue[0].y;
                root.isMoving = true;
            } else {
                root.currentX = mX;
                root.currentY = mY;
                root.targetX = mX;
                root.targetY = mY;
            }
        } else {
            root.minX = 256;
            root.maxX = 526;
            root.minY = 702;
            root.maxY = 758;
            var pX = (root.dogIndex === 0) ? 294 : 476;
            var pY = (root.dogIndex === 0) ? 744 : 738;
            if (shouldEscort) {
                root.pathQueue = [
                    { x: 272, y: 530 },
                    { x: 272, y: 660 },
                    { x: 224, y: 660 },
                    { x: 248, y: 728 },
                    { x: pX, y: pY }
                ];
                root.targetX = root.pathQueue[0].x;
                root.targetY = root.pathQueue[0].y;
                root.isMoving = true;
            } else {
                root.currentX = pX;
                root.currentY = pY;
                root.targetX = pX;
                root.targetY = pY;
            }
        }
    }

    signal dogClicked(string name, string role, real sceneX, real sceneY)

    x: currentX - width / 2
    y: currentY - height + 3
    width: 16
    height: 20
    z: Math.round(currentY)

    // Soft grounded shadow under paws
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 1
        width: 12
        height: 4
        radius: 2
        color: "#26000000"
    }

    Item {
        id: spriteBox
        width: 16
        height: 20
        anchors.centerIn: parent
        clip: true
        scale: Config.VILLAGER_SCALE
        transformOrigin: Item.Bottom

        Image {
            id: spriteSheet
            source: root.spriteSource
            smooth: false
            fillMode: Image.Pad
            x: -root.currentFrame * 16
            y: -root.facingDirection * 20
        }
    }

    // Happy tail-wag micro-animation while watching the flock
    Timer {
        id: wagTimer
        interval: 2400 + Math.floor(Math.random() * 1800)
        running: root.simRunning && root.inViewport && !root._parentEco && !root.isMoving && !root.isNightRest
        repeat: true
        onTriggered: {
            if (root.currentFrame === 0) {
                root.currentFrame = 1;
                wagReset.restart();
            }
        }
    }

    Timer {
        id: wagReset
        interval: 280
        repeat: false
        onTriggered: {
            if (!root.isMoving) root.currentFrame = 0;
        }
    }

    // Movement & Gentle Sheep-Nudging Logic (shared world clock)
    Connections {
        target: (root.parent && root.parent.simTick !== undefined) ? root.parent : null
        function onSimTick(dt) {
            if (!root.simRunning) return;
            var vis = root.inViewport;
            if (root._parentEco && !vis && !root.isPanicking) return;
            if (!root.isMoving) {
                root._animAccum = 0;
                return;
            }
            if (vis) {
                root._animAccum += dt;
                if (root._animAccum >= 0.15) {
                    root._animAccum -= 0.15;
                    if (root._animAccum >= 0.15) root._animAccum = 0;
                    root.currentFrame = (root.currentFrame === 1) ? 2 : 1;
                }
            }
            var dx = root.targetX - root.currentX;
            var dy = root.targetY - root.currentY;
            var dist = Math.hypot(dx, dy);
            if (dist < 2.2) {
                root.currentX = root.targetX;
                root.currentY = root.targetY;
                if (root.pathQueue.length > 0) {
                    root.pathQueue.shift();
                    if (root.pathQueue.length > 0) {
                        root.targetX = root.pathQueue[0].x;
                        root.targetY = root.pathQueue[0].y;
                        return;
                    }
                }
                root.isMoving = false;
                root.currentFrame = 0;
                // When arriving near a grazing sheep, face it and gently herd it toward zone center
                var centerX = (root.minX + root.maxX) * 0.5;
                if (!root.isNightRest && root.sheepTargets && root.sheepTargets.length > 0) {
                    for (var i = 0; i < root.sheepTargets.length; i++) {
                        var sh = root.sheepTargets[i];
                        if (!sh) continue;
                        var sd = Math.hypot(sh.currentX - root.currentX, sh.currentY - root.currentY);
                        if (sd < 34) {
                            var sdx = sh.currentX - root.currentX;
                            var sdy = sh.currentY - root.currentY;
                            if (Math.abs(sdx) >= Math.abs(sdy)) {
                                root.facingDirection = (sdx > 0) ? 2 : 1;
                            } else {
                                root.facingDirection = (sdy > 0) ? 0 : 3;
                            }
                            if (!sh.isMoving) {
                                var pushX = Math.max(sh.minX, Math.min(sh.maxX, sh.currentX + (sh.currentX < centerX ? 18 : -18)));
                                var pushY = Math.max(sh.minY, Math.min(sh.maxY, sh.currentY + (Math.random() * 12 - 6)));
                                sh.targetX = pushX;
                                sh.targetY = pushY;
                                sh.isMoving = true;
                            }
                            break;
                        }
                    }
                }
                return;
            }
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

    function fleeFrom(fx, fy) {
        root.isPanicking = true;
        panicTimer.restart();
        root.pathQueue = [];
        // Stay inside cottage hearth area when resting indoors — never cut through walls!
        if (root.isNightRest) {
            var hdx = (root.currentX >= fx) ? 1 : -1;
            var hdy = (root.currentY >= fy) ? 1 : -1;
            root.targetX = Math.max(root.hearthX - 10, Math.min(root.hearthX + 10, root.currentX + hdx * 8));
            root.targetY = Math.max(root.hearthY - 6, Math.min(root.hearthY + 6, root.currentY + hdy * 5));
            root.isMoving = true;
        } else {
            var dx = root.currentX - fx;
            var dy = root.currentY - fy;
            var len = Math.max(1.0, Math.hypot(dx, dy));
            root.targetX = Math.max(root.minX, Math.min(root.maxX, root.currentX + (dx / len) * (64 + Math.random() * 34)));
            root.targetY = Math.max(root.minY, Math.min(root.maxY, root.currentY + (dy / len) * (44 + Math.random() * 24)));
            root.isMoving = true;
        }
        // Also alert & herd nearby sheep away from the fire!
        if (root.sheepTargets && root.sheepTargets.length > 0) {
            for (var i = 0; i < root.sheepTargets.length; i++) {
                var sh = root.sheepTargets[i];
                if (sh && typeof sh.fleeFrom === "function") {
                    sh.fleeFrom(fx, fy);
                }
            }
        }
    }

    Timer {
        id: panicTimer
        interval: 4200
        repeat: false
        onTriggered: root.isPanicking = false
    }

    Item {
        visible: root.isPanicking
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.top
        anchors.bottomMargin: 2
        width: 7
        height: 9
        z: 55
        Rectangle { x: 0; y: 0; width: 7; height: 9; color: "#e82b1e"; border.width: 1; border.color: "#fff4d8"; antialiasing: false }
        Rectangle { x: 3; y: 2; width: 1; height: 3; color: "#ffffff"; antialiasing: false }
        Rectangle { x: 3; y: 6; width: 1; height: 1; color: "#ffffff"; antialiasing: false }
    }

    // Active Herding & Nighttime Hearth Rest Schedule
    Timer {
        id: herdTimer
        interval: 5200 + Math.floor(Math.random() * 3400)
        running: root.simRunning && !root.isPanicking && (!root._parentEco || root.inViewport)
        repeat: true
        onTriggered: {
            if (root.isMoving) return;
            if (root.isNightRest) {
                var hd = Math.hypot(root.hearthX - root.currentX, root.hearthY - root.currentY);
                if (hd > 4) {
                    var hPath = VillageData.getPath({ x: root.currentX, y: root.currentY }, { x: root.hearthX, y: root.hearthY });
                    if (hPath && hPath.length > 0) {
                        root.pathQueue = hPath;
                        root.targetX = root.pathQueue[0].x;
                        root.targetY = root.pathQueue[0].y;
                    } else {
                        root.targetX = root.hearthX;
                        root.targetY = root.hearthY;
                    }
                    root.isMoving = true;
                } else {
                    root.facingDirection = 0;
                    root.currentFrame = 0;
                }
                return;
            }

            // Daytime herding: if still inside Alden's cottage after night rest, route cleanly out the doorway first
            var destX = root.minX + Math.random() * (root.maxX - root.minX);
            var destY = root.minY + Math.random() * (root.maxY - root.minY);
            if (!root.isMeadowHours && root.currentY < 660) {
                var outPath = VillageData.getPath({ x: root.currentX, y: root.currentY }, { x: destX, y: destY });
                if (outPath && outPath.length > 0) {
                    root.pathQueue = outPath;
                    root.targetX = root.pathQueue[0].x;
                    root.targetY = root.pathQueue[0].y;
                    root.isMoving = true;
                    return;
                }
            }
            // 65% chance to trot up behind one of the sheep to herd it, 35% patrol grazing perimeter
            var cX = (root.minX + root.maxX) * 0.5;
            if (root.sheepTargets && root.sheepTargets.length > 0 && Math.random() < 0.65) {
                var pick = root.sheepTargets[Math.floor(Math.random() * root.sheepTargets.length)];
                if (pick && !pick.isMigrating) {
                    var offsetSide = (pick.currentX > cX) ? 18 : -18;
                    root.targetX = Math.max(root.minX, Math.min(root.maxX, pick.currentX + offsetSide));
                    root.targetY = Math.max(root.minY, Math.min(root.maxY, pick.currentY + (Math.random() * 10 - 5)));
                    root.isMoving = true;
                    return;
                }
            }
            root.targetX = destX;
            root.targetY = destY;
            root.isMoving = true;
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
            text: root.dogName + " (" + root.dogRole + (root.isNightRest ? " · Resting" : "") + ")"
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
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.PointingHandCursor
        onClicked: function(mouse) {
            mouse.accepted = true;
            root.dogClicked(root.dogName, root.dogRole, root.currentX, root.currentY);
        }
    }
}
