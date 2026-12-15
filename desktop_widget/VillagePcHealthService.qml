import QtQuick
import Quickshell.Io

// Unified PC Health telemetry service (CPU %, RAM GB/%, CPU/GPU/NVMe temps) shared across ALL 6 villages.
Item {
    id: root

    property bool simRunning: true
    property int cpu: 0
    property real ramUsedGb: 0
    property real ramTotalGb: 0
    property int ramPct: 0
    property int cpuTemp: -1
    property int gpuTemp: -1
    property int nvmeTemp: -1

    readonly property bool isHot: cpu >= 80 || cpuTemp >= 78 || gpuTemp >= 78 || ramPct >= 88
    readonly property bool isWarm: cpu >= 52 || cpuTemp >= 64 || gpuTemp >= 65 || ramPct >= 72
    readonly property string summaryLine: {
        var s = "CPU " + cpu + "% · RAM " + ramUsedGb.toFixed(1) + "/" + ramTotalGb.toFixed(0) + " GB (" + ramPct + "%)";
        if (cpuTemp >= 0) s += " · " + cpuTemp + "°C";
        if (gpuTemp >= 0) s += " · GPU " + gpuTemp + "°C";
        return s;
    }

    function refresh() {
        if (!pcHealthProc.running) pcHealthProc.running = true;
    }

    Process {
        id: pcHealthProc
        command: ["python3", Qt.resolvedUrl("pc_health.py").toString().replace("file://", "")]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var d = JSON.parse(text);
                    if (!d) return;
                    if (d.cpu !== undefined) root.cpu = d.cpu;
                    if (d.ramUsedGb !== undefined) root.ramUsedGb = d.ramUsedGb;
                    if (d.ramTotalGb !== undefined) root.ramTotalGb = d.ramTotalGb;
                    if (d.ramPct !== undefined) root.ramPct = d.ramPct;
                    root.cpuTemp = d.cpuTemp !== undefined ? d.cpuTemp : -1;
                    root.gpuTemp = d.gpuTemp !== undefined ? d.gpuTemp : -1;
                    root.nvmeTemp = d.nvmeTemp !== undefined ? d.nvmeTemp : -1;
                } catch (e) {}
            }
        }
    }

    Timer {
        interval: 5000
        running: root.simRunning
        repeat: true
        triggeredOnStart: true
        onTriggered: root.refresh()
    }
}
