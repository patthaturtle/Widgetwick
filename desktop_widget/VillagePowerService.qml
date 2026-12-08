import QtQuick
import Quickshell
import Quickshell.Io

Item {
    id: root

    property bool isPlugged: true
    property bool running: true
    property string statusLabel: running ? (isPlugged ? "AC Mode" : "Running") : "Stopped (Eco)"

    function toggleRunning() {
        root.running = !root.running;
    }

    Process {
        id: checkPowerProc
        command: ["bash", "-c", "cat /sys/class/power_supply/AC/online 2>/dev/null || cat /sys/class/power_supply/ACAD/online 2>/dev/null || echo 1"]
        stdout: StdioCollector {
            onStreamFinished: {
                var val = text.trim();
                root.isPlugged = (val === "1");
            }
        }
    }

    Timer {
        interval: 10000 // Poll AC status every 10s
        running: true
        repeat: true
        onTriggered: checkPowerProc.running = true
    }

    Component.onCompleted: checkPowerProc.running = true
}
