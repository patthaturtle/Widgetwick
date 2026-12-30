import QtQuick
import "VillageConfig.js" as Config

// Zero-Boilerplate Data-Driven Village Chassis + Biome Plugin Slot.
// New villages get 100% of Widgetwick's shared systems (camera, snow, depth Y-sorting,
// WASD possession, drag-and-drop, dialogues, deliveries, dusk lamplighting, sleeping dimming,
// visitors, latrines, festival lanterns) for free—while injecting their unique mechanics,
// custom animated landmarks, creatures, or desktop integrations via `biomePlugin`!
BaseVillageScene {
    id: root

    // Optional QML Component for this village's signature bespoke mechanics/effects/overlays
    property Component biomePlugin: null
    // Optional Y-sorted world entities (creatures, boats, minecarts, props) auto-reparented
    // directly into `worldLayer` so their `z: Math.round(y)` interleaves cleanly with trees & villagers!
    property list<Item> biomeWorldEntities
    // Optional custom Villager delegate (defaults to GenericVillager; override for bespoke mechanics like werewolves!)
    property Component villagerDelegate: defaultVillagerDelegate

    Component.onCompleted: {
        for (var i = 0; i < biomeWorldEntities.length; i++) {
            biomeWorldEntities[i].parent = root.worldLayer;
        }
    }

    villagerRepeater: genericRepeater
    property alias visitorRepeater: visitorRepeater
    dialogueDirector: genericDialogue

    ambientButterflies: (dataModule && dataModule.AMBIENT_BUTTERFLIES) ? dataModule.AMBIENT_BUTTERFLIES : []
    ambientSongbirds: (dataModule && dataModule.AMBIENT_SONGBIRDS) ? dataModule.AMBIENT_SONGBIRDS : []
    ambientCampfires: (dataModule && dataModule.AMBIENT_CAMPFIRES) ? dataModule.AMBIENT_CAMPFIRES : []

    VillageDialogueDirector {
        id: genericDialogue
        simRunning: root.simRunning
        villagerRepeater: genericRepeater
        dataModule: root.dataModule
        weatherService: root.weatherService
        newsService: root.newsService
        ambientHub: root.ambientHub
        newsProbability: root.newsChance
        realmName: Config.getRealm(root.biomeId).label
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
        fireEmergency: root.hasActiveFire
        smiteOverlay: root.smiteOverlay
    }

    VillageActivityDirector {
        id: genericActivities
        simRunning: root.simRunning
        sceneRoot: root
        villagerRepeater: genericRepeater
        lightingOverlay: genericLighting
        bubbleItem: root.bubble
        currentHour: root.currentHour
        showBubbles: root.showBubbles
        lamplighterId: (root.dataModule && root.dataModule.LAMPLIGHTER_ID) ? root.dataModule.LAMPLIGHTER_ID : ""
        lamplightRoute: (root.dataModule && root.dataModule.LAMPLIGHT_ROUTE) ? root.dataModule.LAMPLIGHT_ROUTE : []
        deliveryErrands: (root.dataModule && root.dataModule.DELIVERY_ERRANDS) ? root.dataModule.DELIVERY_ERRANDS : []
        homeLightMap: (root.dataModule && root.dataModule.HOME_LIGHT_MAP) ? root.dataModule.HOME_LIGHT_MAP : ({})
        bellConfig: (root.dataModule && root.dataModule.BELL_CONFIG) ? root.dataModule.BELL_CONFIG : null
    }

    Component {
        id: defaultVillagerDelegate
        GenericVillager {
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
                var fc = root.fireClickLineFor(this);
                if (fc) {
                    root.bubble.showEmergency(data.name, fc.role, fc.line, sx, sy, 3600);
                    return;
                }
                if (isSleeping) {
                    root.bubble.show(data.name, data.role + " · Resting", "z Z z... Fast asleep indoors.", sx, sy);
                } else if ((root.currentHour >= 23 || root.currentHour < 5) && (data.nightOwlBuddy || isStargazing || data.nightThoughts)) {
                    var nPool = data.nightThoughts || [
                        "Burning the midnight oil too?",
                        "Quiet night... best time to think.",
                        "Still up? The village is peaceful at this hour.",
                        "Couldn't sleep. The night air clears the head."
                    ];
                    var subtitle = isStargazing ? (data.role + " · Stargazing") : (data.role + " · Night Owl");
                    root.bubble.show(data.name, subtitle, nPool[Math.floor(Math.random() * nPool.length)], sx, sy);
                } else {
                    var pool = data.thoughts || ["Welcome to " + Config.getRealm(root.biomeId).label + "."];
                    root.bubble.show(data.name, data.role, pool[Math.floor(Math.random() * pool.length)], sx, sy);
                }
            }
            onHoveredChanged: function(v, hov) {
                if (hov) root.hoveredVillager = v;
                else if (root.hoveredVillager === v) root.hoveredVillager = null;
            }
        }
    }

    worldContent: [
        // 1. Declarative Interactive Landmarks
        Repeater {
            model: (root.dataModule && root.dataModule.LANDMARKS) ? root.dataModule.LANDMARKS : []
            delegate: MouseArea {
                required property var modelData
                x: modelData.x; y: modelData.y; width: modelData.w; height: modelData.h
                z: modelData.z !== undefined ? modelData.z : 90
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (modelData.isBell) genericActivities.ringLandmarkBell();
                    else root.bubble.show(modelData.title, modelData.role || "Landmark", modelData.text, modelData.x + modelData.w * 0.5, modelData.y + modelData.h * 0.5);
                }
            }
        },

        // 2. Declarative Latrines
        Repeater {
            model: (root.dataModule && root.dataModule.LATRINES) ? root.dataModule.LATRINES : []
            delegate: VillageLatrine {
                required property var modelData
                style: modelData.style || "widgetwick"
                doorX: modelData.x; doorY: modelData.y
                villagerRepeater: genericRepeater
                simRunning: root.simRunning
                sendFn: function(v, dx, dy) { v.navigateTo(dx, dy, 3); }
            }
        },

        // 3. Villagers Roster
        Repeater {
            id: genericRepeater
            model: (root.dataModule && root.dataModule.VILLAGERS) ? root.dataModule.VILLAGERS : []
            delegate: root.villagerDelegate
        },

        // 4. Inter-Realm Visitors
        Repeater {
            id: visitorRepeater
            model: (root.travelService && root.travelService.version >= 0) ? root.travelService.visitorsFor(root.biomeId) : []
            delegate: VillageVisitor {
                required property var modelData
                tripData: modelData; travelService: root.travelService; simRunning: root.simRunning
                originLabel: root.travelService ? root.travelService.realmLabel(modelData.origin) : "Neighboring Valley"
                entryPoint: (root.dataModule && root.dataModule.VISITOR_ENTRY) ? root.dataModule.VISITOR_ENTRY : ({ x: 768, y: 840 })
                pathFn: function(a, b) {
                    if (root.dataModule && typeof root.dataModule.getPath === "function") return root.dataModule.getPath(a, b);
                    if (root.dataModule && typeof root.dataModule.findPath === "function") return root.dataModule.findPath(a.x, a.y, b.x, b.y);
                    return [b];
                }
                tradeSpots: (root.dataModule && root.dataModule.VISITOR_SPOTS) ? root.dataModule.VISITOR_SPOTS : [{ x: 768, y: 432, dir: 0 }]
                onVisitorDeparted: function(trip) { if (root.travelService) root.travelService.completeTrip(trip.origin, trip.id); }
                onVisitorClicked: function(trip, sx, sy) {
                    var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                    var gossip = root.travelService ? root.travelService.getRealmGossip(trip.origin, root.weatherService) : "";
                    root.bubble.show(trip.name, trip.role + " · Visiting from " + org, trip.tradeLine + (gossip.length > 0 ? ("\n" + gossip) : ""), sx, sy);
                }
                onVisitorTradeChatter: function(trip, sx, sy) {
                    if (!root.bubble.active) {
                        var org = root.travelService ? root.travelService.realmLabel(trip.origin) : "neighboring valley";
                        var line = (Math.random() < 0.5 && root.travelService)
                            ? root.travelService.getRealmGossip(trip.origin, root.weatherService) : trip.tradeLine;
                        root.bubble.show(trip.name, trip.role + " · Visiting from " + org, line, sx, sy);
                    }
                }
            }
        },

        // 5. Biome-Unique Signature Plugin Slot (custom creatures, animated mechanics, shaders, desktop hooks!)
        Loader {
            active: root.biomePlugin !== null
            sourceComponent: root.biomePlugin
            anchors.fill: parent
        },

        // 6. Unified Data-Driven Lighting Rig
        BaseLightingOverlay {
            id: genericLighting
            biomeId: root.biomeId
            z: 1230
            simRunning: root.simRunning
            showRoofs: root.showRoofs
            isCloudy: root.isCloudy
            isSnowing: root.isSnowing
            currentHour: root.currentHour
            currentMinute: root.currentMinute
            lightSources: (root.dataModule && root.dataModule.LIGHT_SOURCES) ? root.dataModule.LIGHT_SOURCES : []
            shadowCasters: (root.dataModule && root.dataModule.SHADOW_CASTERS) ? root.dataModule.SHADOW_CASTERS : []
            fireflySpots: (root.dataModule && root.dataModule.FIREFLY_SPOTS) ? root.dataModule.FIREFLY_SPOTS : []
            festivalStrings: (root.dataModule && root.dataModule.FESTIVAL_STRINGS) ? root.dataModule.FESTIVAL_STRINGS : []
            mistConfig: (root.dataModule && root.dataModule.MIST_CONFIG) ? root.dataModule.MIST_CONFIG : null
            readonly property var watchItem: {
                var rep = root.villagerRepeater;
                if (!rep) return null;
                for (var i = 0; i < rep.count; i++) {
                    var it = rep.itemAt(i);
                    if (it && it.isNightWatch && !it.isSleeping && !it.isAway) return it;
                }
                return null;
            }
            watchActive: !!(watchItem && watchItem.isNightWatch && !watchItem.isSleeping)
            watchX: watchItem ? watchItem.currentX : 768
            watchY: watchItem ? watchItem.currentY : 432
        }
    ]
}
