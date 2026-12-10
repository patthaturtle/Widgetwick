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

    function generateNewsGossip(speakerName, listenerName, realmName) {
        if (!newsItems || newsItems.length === 0) return null;
        var item = newsItems[Math.floor(Math.random() * newsItems.length)];
        var title = item.title;
        var desc = (item.desc || "").trim();
        var place = (realmName && realmName.length > 0) ? realmName : "Widgetwick";

        var openers = [
            "Hey " + listenerName + ", did you catch what that road courier was saying earlier? Apparently, " + title + ".",
            "Wild news coming in from beyond the ridge, " + listenerName + "—word is: " + title + ".",
            "Did you hear what the traders brought in this morning, " + listenerName + "? " + title + ".",
            "I was just hearing from a traveler on the road, " + listenerName + ": " + title + ".",
            "Not sure if you've heard yet, " + listenerName + ", but folks are talking about this—\"" + title + ".\"",
            "You're not gonna believe the dispatch that just came through, " + listenerName + ": " + title + ".",
            "Everyone at the market was buzzing about outside news earlier, " + listenerName + "—apparently " + title + ".",
            "Catch any of the latest word from the outer lands, " + listenerName + "? They're saying " + title + "."
        ];

        var hasDesc = desc.length > 12;
        var replies = [
            hasDesc
                ? ("Wait, really? I heard a bit of that too—" + desc)
                : ("Wait, seriously? Sounds like things are pretty hectic out there."),
            hasDesc
                ? ("Huh, no kidding. The merchant mentioned that " + desc)
                : ("No kidding? Seems like there's always something stirring past the hills."),
            "Whoa, I hadn't heard that yet. Things never stay quiet in the outer world for long, do they?",
            "Makes you appreciate how peaceful things are here in " + place + ", honestly.",
            "Seriously? Half the folks I ran into today were whispering about the exact same thing.",
            "Well, that's a lot to take in. Hope folks out there manage alright.",
            hasDesc
                ? ("Yeah, someone mentioned that earlier—" + desc)
                : ("Yeah, " + speakerName + ", wild times out there. Glad we've got quiet roads in " + place + "."),
            "Huh... I wonder how that's going to play out over the next few weeks."
        ];

        var followups = [
            "Right? I'm just glad we've got a quiet corner here in " + place + ".",
            "Same here. Anyway, thought you'd want to know what everyone's talking about.",
            "Guess we'll hear more when the next caravan rolls through.",
            "Yeah, makes a regular day's work in " + place + " feel pretty good by comparison."
        ];

        var res = {
            speaker: speakerName,
            listener: listenerName,
            line1: openers[Math.floor(Math.random() * openers.length)],
            line2: replies[Math.floor(Math.random() * replies.length)],
            headline: title
        };
        if (Math.random() < 0.45) {
            res.line3 = followups[Math.floor(Math.random() * followups.length)];
        }
        return res;
    }
}
