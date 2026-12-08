import QtQuick
import Quickshell
import Quickshell.Io

Item {
    id: root

    property var deals: []
    property int dealCount: deals.length
    property bool loading: false
    property string lastUpdated: ""

    signal dealsRefreshed()

    function refresh() {
        if (root.loading) return;
        root.loading = true;
        fetchProcess.running = true;
    }

    Process {
        id: fetchProcess
        command: ["curl", "-s", "--max-time", "6", "https://www.gamerpower.com/api/giveaways?type=game&platform=pc"]
        stdout: StdioCollector {
            onStreamFinished: {
                root.loading = false;
                try {
                    var parsed = JSON.parse(text);
                    if (Array.isArray(parsed) && parsed.length > 0) {
                        var cleaned = [];
                        for (var i = 0; i < Math.min(parsed.length, 15); i++) {
                            var item = parsed[i];
                            cleaned.push({
                                id: item.id || i,
                                title: item.title || "Free Game",
                                worth: item.worth || "Free",
                                thumbnail: item.thumbnail || "",
                                platforms: item.platforms || "PC",
                                open_giveaway_url: item.open_giveaway_url || item.gamerpower_url || "",
                                description: item.short_description || "",
                                end_date: item.end_date || ""
                            });
                        }
                        root.deals = cleaned;
                        root.lastUpdated = Qt.formatTime(new Date(), "hh:mm");
                        root.dealsRefreshed();
                        return;
                    }
                } catch (e) {
                    console.log("VillageFreeGames: parsing error, falling back to default deals");
                }
                
                // Fallback default high-profile deals if offline
                if (root.deals.length === 0) {
                    root.deals = [
                        { id: 1, title: "Flotsam", worth: "$24.99", platforms: "Epic Games Store", open_giveaway_url: "https://store.epicgames.com", description: "Floating garbage town survival builder" },
                        { id: 2, title: "Half-Life 2", worth: "$9.99", platforms: "Steam", open_giveaway_url: "https://store.steampowered.com", description: "Iconic sci-fi FPS classic" },
                        { id: 3, title: "Under The Waves", worth: "$29.99", platforms: "Epic Games Store", open_giveaway_url: "https://store.epicgames.com", description: "Atmospheric narrative ocean exploration" }
                    ];
                    root.lastUpdated = Qt.formatTime(new Date(), "hh:mm");
                    root.dealsRefreshed();
                }
            }
        }
    }

    // Refresh every 30 minutes
    Timer {
        interval: 30 * 60 * 1000
        running: true
        repeat: true
        onTriggered: root.refresh()
    }

    Component.onCompleted: root.refresh()

    function getRandomDeal() {
        if (!root.deals || root.deals.length === 0) return null;
        var idx = Math.floor(Math.random() * root.deals.length);
        return root.deals[idx];
    }
}
