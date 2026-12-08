import QtQuick
import Quickshell
import Quickshell.Io

Item {
    id: root

    property var newsItems: []
    property int newsCount: newsItems ? newsItems.length : 0

    Process {
        id: newsFetchProcess
        command: [
            "python3",
            "/home/turtyl/.config/quickshell/shell/modules/desktop/village/fetch_news.py"
        ]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var parsed = JSON.parse(text);
                    if (Array.isArray(parsed) && parsed.length > 0) {
                        root.newsItems = parsed;
                    }
                } catch (e) {
                    console.log("VillageNewsService: Error parsing news JSON:", e);
                }
            }
        }
    }

    function refresh() {
        newsFetchProcess.running = true;
    }

    Timer {
        interval: 20 * 60 * 1000 // Refresh news every 20 minutes
        running: true
        repeat: true
        onTriggered: root.refresh()
    }

    Component.onCompleted: root.refresh()

    function getRandomNews() {
        if (!newsItems || newsItems.length === 0) return null;
        return newsItems[Math.floor(Math.random() * newsItems.length)];
    }

    function generateNewsGossip(speakerName, listenerName) {
        if (!newsItems || newsItems.length === 0) return null;
        var item = newsItems[Math.floor(Math.random() * newsItems.length)];
        var title = item.title;
        var desc = item.desc || "";

        var openers = [
            "Psst, " + listenerName + "! Did you hear the news from the outside world? " + title + "!",
            "Word just reached our tavern, " + listenerName + ": " + title + "!",
            "A traveler from the high roads brought news, " + listenerName + ": " + title + "!",
            "By the hearth! Everyone in town is whispering that " + title + "!",
            "Have you heard what's happening beyond our woods, " + listenerName + "? " + title + "!"
        ];
        var replies = [
            "No way! The traders were saying that " + (desc.length > 0 ? desc : "things are stirring beyond our borders!"),
            "By the old oak! That's incredible... " + (desc.length > 0 ? desc : "Wild times in the world!"),
            "Truly remarkable! That is all anyone by the fountain could talk about.",
            "Strange times indeed, " + speakerName + "! Let's raise an ale to peaceful days in Widgetwick."
        ];

        return {
            speaker: speakerName,
            listener: listenerName,
            line1: openers[Math.floor(Math.random() * openers.length)],
            line2: replies[Math.floor(Math.random() * replies.length)],
            headline: title
        };
    }
}
