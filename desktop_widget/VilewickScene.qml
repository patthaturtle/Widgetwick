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
        // Yield Space/E to normal face-to-face minion conversations when standing near someone
        if (vItem && root.villagerRepeater) {
            for (var i = 0; i < root.villagerRepeater.count; i++) {
                var n = root.villagerRepeater.itemAt(i);
                if (!n || n === vItem || n.isSleeping || n.isAway) continue;
                if (Math.hypot(n.currentX - vItem.currentX, n.currentY - vItem.currentY) <= 68) {
                    return false;
                }
            }
        }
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
            Component.onCompleted: {
                root.featureRef = this;
                if (root.worldLayer) {
                    for (var i = 0; i < root.worldLayer.children.length; i++) {
                        var c = root.worldLayer.children[i];
                        if (c && c.enableLampMoths !== undefined) {
                            c.enableLampMoths = true;
                            break;
                        }
                    }
                }
            }
        }
    }

    biomeWorldEntities: [
        VillageNightCritter {
            critterName: "Glimmercurse"
            critterRole: "Stray Lair Wisp"
            spriteAsset: "vile_wisp.png"
            frameW: 16
            frameH: 20
            glowColor: "#55b884ff"
            renderOpacity: 0.86
            moveSpeed: 22
            startHour: 20
            endHour: 6
            simRunning: root.simRunning
            currentHour: root.currentHour
            isRaining: root.isRaining
            waypoints: [
                { x: 760, y: 304 },
                { x: 930, y: 250 },
                { x: 942, y: 462 },
                { x: 656, y: 680 }
            ]
            clickLines: [
                "Circles around the iron braziers.",
                "Crackles with faint violet sparks.",
                "Hums a low, steady note."
            ]
            onCritterClicked: function(name, role, line, sx, sy) {
                root.bubble.show(name, role, line, sx, sy);
            }
        },
        VillageNightCritter {
            critterName: "Fanglet"
            critterRole: "Under-Lair Bat"
            spriteAsset: "goblin_bat.png"
            frameW: 16
            frameH: 20
            moveSpeed: 32
            startHour: 20
            endHour: 6
            simRunning: root.simRunning
            currentHour: root.currentHour
            isRaining: root.isRaining
            waypoints: [
                { x: 420, y: 120 },
                { x: 674, y: 278 },
                { x: 954, y: 150 },
                { x: 1194, y: 320 }
            ]
            clickLines: [
                "Hangs crooked from the rafters near the gong.",
                "Blinks once in the torchlight.",
                "Tucks its wings tight around its nose."
            ]
            onCritterClicked: function(name, role, line, sx, sy) {
                root.bubble.show(name, role, line, sx, sy);
            }
        }
    ]

    villagerDelegate: Component {
        VilewickVillager {
            required property var modelData
            required property int index
            dataModule: root.dataModule
            villagerData: modelData
            villagerIndex: index
            simRunning: root.simRunning
            ecoActive: root.ecoActive
            currentHour: root.currentHour
            currentMinute: root.currentMinute
            isRaining: root.isRaining
            isSnowing: root.isSnowing
            spreadDestinationFn: root.spreadDestination
            isUserHidden: root.isVillagerHidden(modelData.id)
            isAway: isUserHidden || !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway(root.biomeId, modelData.id))
            onClicked: function(data, sx, sy) {
                if (data.id === "pips") {
                    root.bubble.show(data.name, data.role + " · Surface Intel", "Courier dispatch: picked up the latest free PC game drops from up top.", sx, sy);
                    root.scoutClicked(data);
                    return;
                }
                if (isSleeping) {
                    root.bubble.show(data.name, data.role + " · Resting", "z Z z... Fast asleep in the dorms.", sx, sy);
                } else if (isSleepwalking) {
                    root.bubble.show(data.name, data.role + " · Sleepwalking", "z Z z... mumbles something about cinnamon scones.", sx, sy);
                } else if (neonDyeActive) {
                    root.bubble.show(data.name, data.role + " · Neon-Dyed", "Okay, I slipped into the dye vat. Stitch, put down the scrub brush.", sx, sy);
                } else if (isSkeleton && (root.currentHour >= 23 || root.currentHour < 5)) {
                    root.bubble.show(data.name, data.role + " · Midnight Cards", "Go fish. Pass a two if you've got one.", sx, sy);
                } else if ((root.currentHour >= 23 || root.currentHour < 5) && (data.nightThoughts || data.nightOwlBuddy || isStargazing)) {
                    var nPool = data.nightThoughts || [
                        "Burning the midnight oil in the Under-Lair?",
                        "Quiet night across all twenty-five chambers.",
                        "Still up? The shadows are cozy at this hour."
                    ];
                    var subtitle = isStargazing ? (data.role + " · Night Wanderer") : (data.role + " · Night Owl");
                    root.bubble.show(data.name, subtitle, nPool[Math.floor(Math.random() * nPool.length)], sx, sy);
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
