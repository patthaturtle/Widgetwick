import QtQuick
import Quickshell.Io
import "VillageConfig.js" as Config
import "VilewickData.js" as RealmData
import "VilewickDepthData.js" as DepthData

// Vilewick (The Under-Lair) — Shared GenericVillageScene chassis + lively VilewickVillager
// + live PC Load Reactivity (Tesla Coils & Doom Cauldron) + Overlord Salute + VilewickFeature!
GenericVillageScene {
    id: root
    biomeId: "vilewick"
    dataModule: RealmData
    depthData: DepthData
    property var featureRef: null

    ambientPixelFx: [
        { name: "rune_circle",  x: 648,  y: 98,  scale: 0.44, opacity: 0.68, offset: 0 },
        { name: "spark_arc",    x: 128,  y: 94,  scale: 0.34, opacity: 0.88, offset: 4 },
        { name: "spirit_flame", x: 760,  y: 304, scale: 0.28, opacity: 0.76, offset: 9 },
        { name: "bat",          x: 420,  y: 88,  scale: 0.30, opacity: 0.74, offset: 2 },
        { name: "ghost",        x: 1120, y: 210, scale: 0.32, opacity: 0.60, offset: 11 }
    ]

    // Live PC Health / CPU & RAM Load Reactivity (drives Lab Tesla Coils & Doom Cauldron!)
    property int pcCpu: 18
    property int pcRamPct: 35
    property int pcCpuTemp: -1
    readonly property real pcLoad: Math.max(0.0, Math.min(1.0, Math.max(pcCpu / 100.0, pcRamPct / 110.0)))
    readonly property bool pcIsWarm: (pcCpu >= 58 || pcCpuTemp >= 70)
    readonly property bool pcIsHot: (pcCpu >= 82 || pcCpuTemp >= 80)

    onCustomPossessInteract: function(vItem) {
        if (root.featureRef && typeof root.featureRef.triggerOverlordSalute === "function") {
            return root.featureRef.triggerOverlordSalute(vItem);
        }
        return false;
    }

    Component.onCompleted: {
        if (root.simRunning) pcHealthProc.running = true;
    }

    Process {
        id: pcHealthProc
        command: ["python3", Qt.resolvedUrl("pc_health.py").toString().replace("file://", "")]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var d = JSON.parse(text);
                    if (!d) return;
                    if (d.cpu !== undefined) root.pcCpu = d.cpu;
                    if (d.ramPct !== undefined) root.pcRamPct = d.ramPct;
                    root.pcCpuTemp = d.cpuTemp !== undefined ? d.cpuTemp : -1;
                } catch (e) {}
            }
        }
    }

    Timer {
        interval: 5000
        running: root.simRunning
        repeat: true
        onTriggered: {
            if (!pcHealthProc.running) pcHealthProc.running = true;
        }
    }

    biomePlugin: Component {
        VilewickFeature {
            scene: root
            Component.onCompleted: root.featureRef = this
        }
    }

    villagerDelegate: Component {
        VilewickVillager {
            required property var modelData
            required property int index
            dataModule: root.dataModule
            villagerData: modelData
            villagerIndex: index
            simRunning: root.simRunning
            currentHour: root.currentHour
            currentMinute: root.currentMinute
            isRaining: root.isRaining
            isSnowing: root.isSnowing
            spreadDestinationFn: root.spreadDestination
            isAway: !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway(root.biomeId, modelData.id))
            onClicked: function(data, sx, sy) {
                if (data.id === "pips") {
                    root.bubble.show(data.name, data.role + " · Surface Intel", "📜 Courier Dispatch: Snagged the latest free PC game drops from up top!", sx, sy);
                    root.scoutClicked(data);
                    return;
                }
                if (isSleeping) {
                    root.bubble.show(data.name, data.role + " · Resting", "z Z z... Fast asleep in the dorms.", sx, sy);
                } else if (isSleepwalking) {
                    root.bubble.show(data.name, data.role + " · Sleepwalking", "z Z z... *mumbles* ...must reach cinnamon scones...", sx, sy);
                } else if (neonDyeActive) {
                    root.bubble.show(data.name, data.role + " · Neon-Dyed!", "🎨 Okay okay, I tripped into the glowing neon dye vat! Stitch, stop chasing me!", sx, sy);
                } else if (isSkeleton && (root.currentHour >= 23 || root.currentHour < 5)) {
                    root.bubble.show(data.name, data.role + " · Midnight Cards", "♠️ Go fish! ...Wait, do you have any spare kneecaps?", sx, sy);
                } else {
                    var pool = data.thoughts || ["Welcome to Vilewick!"];
                    root.bubble.show(data.name, data.role, pool[Math.floor(Math.random() * pool.length)], sx, sy);
                }
            }
            onHoveredChanged: function(v, hov) {
                if (hov) root.hoveredVillager = v;
                else if (root.hoveredVillager === v) root.hoveredVillager = null;
            }
        }
    }
}
