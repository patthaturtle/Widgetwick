import QtQuick
import "VillageConfig.js" as Config
import "MrglmireData.js" as RealmData
import "MrglmireDepthData.js" as DepthData

// Mrglmire Cove — Shared GenericVillageScene chassis + slim 24x24 MrglmireVillager
// (open-water dive shortcuts & waist-deep swimming) + bespoke MrglmireFeature plugin!
GenericVillageScene {
    id: root
    biomeId: "mrglmire"
    dataModule: RealmData
    depthData: DepthData
    property var featureRef: null

    ambientPixelFx: [
        { name: "jellyfish",   x: 560, y: 660, scale: 0.32, opacity: 0.72, nightOnly: true, offset: 0 },
        { name: "jellyfish",   x: 980, y: 690, scale: 0.28, opacity: 0.65, nightOnly: true, mirrorX: true, offset: 12 },
        { name: "fish_school", x: 650, y: 580, scale: 0.36, opacity: 0.52, dayOnly: true, offset: 0 },
        { name: "wisp",        x: 768, y: 622, scale: 0.30, opacity: 0.74, nightOnly: true, offset: 5 },
        { name: "frog",        x: 416, y: 472, scale: 0.34, opacity: 0.90, offset: 3 }
    ]

    onCustomPossessInteract: function(vItem) {
        if (root.featureRef && typeof root.featureRef.triggerTribalRally === "function") {
            return root.featureRef.triggerTribalRally(vItem);
        }
        return false;
    }

    biomePlugin: Component {
        MrglmireFeature {
            scene: root
            Component.onCompleted: root.featureRef = this
        }
    }

    villagerDelegate: Component {
        MrglmireVillager {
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

            onSplashEntered: function(wx, wy) {
                if (root.featureRef && typeof root.featureRef.spawnSplash === "function") {
                    root.featureRef.spawnSplash(wx, wy, true);
                }
            }

            onClicked: function(data, sx, sy) {
                if (data.id === "fizzfin") {
                    root.bubble.show(data.name, data.role + " · Drift-Bottle Dispatch",
                        "🍾 Fished a corked bottle out of the surf—fresh free PC game drops from beyond the reef!", sx, sy);
                    root.scoutClicked(data);
                    return;
                }
                if (isSleeping) {
                    root.bubble.show(data.name, data.role + " · Resting",
                        "z Z z... Curled up in a warm woven kelp nest.", sx, sy);
                } else if (isSwimming) {
                    root.bubble.show(data.name, data.role + " · Swimming Shortcut",
                        "💦 Mrrglglgl! Why take the long boardwalk corner when the water's right here?", sx, sy);
                } else {
                    var pool = data.thoughts || ["Mrrgl! Welcome to " + Config.getRealm(root.biomeId).label + "!"];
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
