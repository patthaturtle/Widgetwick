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
    property var sandFoxItem: saltpawFox

    snowExtraEntitiesFn: function() {
        var out = [];
        if (saltpawFox && saltpawFox.visible) {
            out.push({ key: "fox_saltpaw", x: saltpawFox.currentX, y: saltpawFox.currentY, r: 3.4, step: 3.4 });
        }
        if (root.featureRef && typeof root.featureRef.getExtraSnowEntities === "function") {
            var extra = root.featureRef.getExtraSnowEntities();
            if (extra) {
                for (var i = 0; i < extra.length; i++) out.push(extra[i]);
            }
        }
        return out;
    }

    Component.onCompleted: {
        if (!root.worldLayer) return;
        var kids = root.worldLayer.children;
        for (var i = 0; i < kids.length; i++) {
            if (kids[i] && kids[i].enableLampMoths !== undefined) {
                kids[i].enableLampMoths = true;
                kids[i].enableShootingStars = true;
                break;
            }
        }
    }

    biomeWorldEntities: [
        VillageNightCritter {
            critterName: "Kelpwing"
            critterRole: "Tide-Glow Moth"
            spriteAsset: "mycelin_moth.png"
            frameW: 16
            frameH: 16
            glowColor: "#5556f6ee"
            moveSpeed: 24
            startHour: 20
            endHour: 6
            simRunning: root.simRunning
            currentHour: root.currentHour
            isRaining: root.isRaining
            waypoints: [
                { x: 132, y: 664 }, { x: 416, y: 540 },
                { x: 734, y: 620 }, { x: 1212, y: 660 }
            ]
            clickLines: [
                "Circles near the glowing fungi.",
                "Drifts low over the tide."
            ]
            onCritterClicked: function(name, role, line, sx, sy) {
                root.bubble.show(name, role, line, sx, sy);
            }
        },
        VillageNightCritter {
            id: saltpawFox
            critterName: "Saltpaw"
            critterRole: "Coastal Fox"
            spriteAsset: "animal_fox.png"
            frameW: 16
            frameH: 20
            moveSpeed: 26
            startHour: 21
            endHour: 6
            simRunning: root.simRunning
            currentHour: root.currentHour
            isRaining: root.isRaining
            waypoints: [
                { x: 1182, y: 340 }, { x: 1252, y: 464 },
                { x: 1380, y: 374 }, { x: 1288, y: 268 }
            ]
            clickLines: [
                "Sniffs the driftwood smoke by the cove.",
                "Trots past the drying racks."
            ]
            onCritterClicked: function(name, role, line, sx, sy) {
                root.bubble.show(name, role, line, sx, sy);
            }
        }
    ]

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
            ecoActive: root.ecoActive
            currentHour: root.currentHour
            currentMinute: root.currentMinute
            isRaining: root.isRaining
            isSnowing: root.isSnowing
            spreadDestinationFn: root.spreadDestination
            isUserHidden: root.isVillagerHidden(modelData.id)
            isAway: isUserHidden || !!(root.travelService && root.travelService.version >= 0 && root.travelService.isVillagerAway(root.biomeId, modelData.id))

            onSplashEntered: function(wx, wy) {
                if (root.featureRef && typeof root.featureRef.spawnSplash === "function") {
                    root.featureRef.spawnSplash(wx, wy, true);
                }
            }

            onClicked: function(data, sx, sy) {
                var fc = root.fireClickLineFor(this);
                if (fc) {
                    root.bubble.showEmergency(data.name, fc.role, fc.line, sx, sy, 3600);
                    return;
                }
                if (data.id === "fizzfin") {
                    root.bubble.show(data.name, data.role + " · Drift-Bottle Dispatch",
                        "Pulled a corked bottle from the surf. Fresh free PC game drops inside.", sx, sy);
                    root.scoutClicked(data);
                    return;
                }
                if (isSleeping) {
                    root.bubble.show(data.name, data.role + " · Resting",
                        "z Z z... Curled up in a warm woven kelp nest.", sx, sy);
                } else if (isSwimming) {
                    root.bubble.show(data.name, data.role + " · Swimming Shortcut",
                        "Mrrgl. Shorter than taking the boardwalk corner.", sx, sy);
                } else if ((root.currentHour >= 23 || root.currentHour < 5) && !isSleeping && (data.nightThoughts || data.nightOwlBuddy || isStargazing)) {
                    var nPool = data.nightThoughts || [
                        "The tide glows brightest when the rest of the world sleeps.",
                        "Quiet night along the cove. Good time to think."
                    ];
                    var subtitle = isStargazing ? (data.role + " · Stargazing") : (data.role + " · Night Owl");
                    root.bubble.show(data.name, subtitle, nPool[Math.floor(Math.random() * nPool.length)], sx, sy);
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
