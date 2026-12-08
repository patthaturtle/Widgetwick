import QtQuick

Item {
    id: root

    property bool isPlugged: Host.isPlugged
    property bool running: true
    property string statusLabel: running ? (isPlugged ? "AC Mode" : "Running") : "Stopped (Eco)"

    function toggleRunning() {
        root.running = !root.running;
    }

    Timer {
        interval: 10000
        running: true
        repeat: true
        onTriggered: Host.refreshPowerStatus()
    }

    Component.onCompleted: Host.refreshPowerStatus()
}
