import QtQuick

Item {
    id: root

    property bool isPlugged: Host.isPlugged
    property bool userRunning: true
    readonly property bool running: userRunning && !Host.desktopOccluded
    property string statusLabel: !userRunning ? "Stopped (Eco)" : (Host.desktopOccluded ? "Idle (Hidden)" : (isPlugged ? "AC Mode" : "Running"))

    function toggleRunning() {
        root.userRunning = !root.userRunning;
    }

    Timer {
        interval: 10000
        running: true
        repeat: true
        onTriggered: Host.refreshPowerStatus()
    }

    Component.onCompleted: Host.refreshPowerStatus()
}
