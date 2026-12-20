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

    function generateNewsGossip(speakerName, listenerName, realmName, currentHour) {
        if (!newsItems || newsItems.length === 0) return null;
        var item = newsItems[Math.floor(Math.random() * newsItems.length)];
        var title = item.title;
        var desc = (item.desc || "").trim();
        var place = (realmName && realmName.length > 0) ? realmName : "Widgetwick";
        var h = (currentHour !== undefined && currentHour !== null) ? Number(currentHour) : (new Date()).getHours();
        var isNight = (h >= 20 || h < 6);
        var key = place.toLowerCase();

        var openers;
        var followups;

        if (key.indexOf("dusk") >= 0) {
            openers = [
                "Hey " + listenerName + ", did you catch what the night courier dropped at the Moon-Bell gate? Apparently, " + title + ".",
                "Wild word drifting over the moonlit gorge, " + listenerName + "—the lantern-post dispatch says: " + title + ".",
                "Did you hear what the late-shift riders brought through the pass, " + listenerName + "? " + title + ".",
                "Folks around the bonfire were just whispering about this, " + listenerName + ": " + title + ".",
                "Not sure if you caught the midnight dispatch yet, " + listenerName + "—\"" + title + ".\"",
                "A traveler crossing the slate bridge brought outside news, " + listenerName + ": " + title + "."
            ];
            followups = [
                "Right? Makes a quiet night shift in Duskhollow feel pretty good by comparison.",
                "Same here. Thought you'd want the latest word before the next watch bell.",
                "Guess we'll hear more when the next night caravan crosses the gorge.",
                "Glad we've got steady lantern light and quiet lanes here in Duskhollow."
            ];
        } else if (key.indexOf("imladris") >= 0 || key.indexOf("elven") >= 0) {
            openers = [
                "Did you hear what the silver-winged courier carried into the valley, " + listenerName + "? " + title + ".",
                "Word drifted past the misty hills" + (isNight ? " under starlight" : "") + ", " + listenerName + "—apparently " + title + ".",
                "A wandering ranger at the river gate shared news from the outer lands, " + listenerName + ": " + title + ".",
                "Not sure if the dispatch reached your glade yet, " + listenerName + ", but they're saying: \"" + title + ".\"",
                "Strange tidings from beyond the ridge, " + listenerName + ": " + title + "."
            ];
            followups = [
                "Makes the peaceful glades of Imladris all the dearer, doesn't it?",
                "The outer world rarely rests for long—glad our valley stays serene.",
                "We shall hear more when the next courier passes the birch bridge.",
                "Thought you'd want to know what stirs beyond the eastern hills."
            ];
        } else if (key.indexOf("canopy") >= 0) {
            openers = [
                "Hey " + listenerName + ", the post-owl just dropped wild news from the tall-folk world above: " + title + ".",
                "Did you hear what the root-road caravan brought in, " + listenerName + "? " + title + ".",
                "Everyone around the Great Kettle was buzzing about outside news, " + listenerName + "—apparently " + title + ".",
                "Just caught a postcard from beyond the moss border, " + listenerName + ": \"" + title + ".\"",
                "You won't believe the tall-folk chatter drifting down through the leaves, " + listenerName + ": " + title + "."
            ];
            followups = [
                "Sure makes our cozy moss roofs in The Under-Canopy feel extra comfy!",
                "Tall-folk up above never stay quiet for long, do they?",
                "Guess the next post-owl will bring the rest of the story.",
                "Anyway, thought I'd share the buzz before the kettle stew cools."
            ];
        } else if (key.indexOf("kragd") >= 0) {
            openers = [
                "Oi " + listenerName + ", did you hear what the mountain-pass trader brought to the Iron Gate? " + title + ".",
                "Word came up from the lowland roads, " + listenerName + "—apparently " + title + ".",
                "Everyone in the Mead Hall was muttering about this dispatch, " + listenerName + ": " + title + ".",
                "A courier just hammered on the outer gate with news from beyond the peaks, " + listenerName + ": \"" + title + ".\"",
                "Catch the latest word from the surface valleys, " + listenerName + "? They're saying " + title + "."
            ];
            followups = [
                "Solid stone walls and a warm forge in Kragdûr beat all that commotion.",
                "Aye, we'll hear the rest when the next ore caravan rolls through the pass.",
                "Surface politics never slow down—good thing our halls stand steady.",
                "Figured you'd want to hear the gatehouse gossip while taking a breather."
            ];
        } else if (key.indexOf("vilewick") >= 0) {
            openers = [
                "Psst " + listenerName + ", a tunnel-runner just scrambled in from the surface with wild news: " + title + ".",
                "Heard this rumor drifting down the cavern grate, " + listenerName + "—apparently " + title + ".",
                "You're not gonna believe what the surface-folk are up to now, " + listenerName + ": " + title + ".",
                "Fresh subterranean gossip from up top, " + listenerName + "—\"" + title + ".\"",
                "Even the scout bats brought chatter from above the ridge, " + listenerName + ": " + title + "."
            ];
            followups = [
                "Heh, makes our cozy cavern down here in Vilewick look downright sensible.",
                "Surface-folk never sit still for five minutes, do they?",
                "Wait 'til the next tunnel-runner brings back the follow-up.",
                "Anyway, figured you'd appreciate the latest drama from up top."
            ];
        } else if (key.indexOf("mrglmire") >= 0) {
            openers = [
                "Mrrgl, " + listenerName + "! A bottle washed up by the Clam Market with landwalker news: " + title + ".",
                "Did you hear what the drift-bottle scroll said on the boardwalk, " + listenerName + "? Apparently " + title + ".",
                "Everyone around the Beach Bonfire was gargling about dry-land news, " + listenerName + ": \"" + title + ".\"",
                "Lookout caught a gull-courier scroll off the sea-stack, " + listenerName + "—word is: " + title + "."
            ];
            followups = [
                "Mrrgl! Dry-landers make everything so complicated compared to life on the planks.",
                "Glad we've got warm sand, good clams, and plenty of water here in Mrglmire Cove.",
                "Bet the next high tide brings another bottle with the rest of the story!"
            ];
        } else {
            openers = [
                "Hey " + listenerName + ", did you catch what that " + (isNight ? "evening" : "road") + " courier was saying earlier? Apparently, " + title + ".",
                "Wild news coming in from beyond the ridge, " + listenerName + "—word is: " + title + ".",
                "Did you hear what the traders brought in " + (isNight ? "tonight" : "this morning") + ", " + listenerName + "? " + title + ".",
                "I was just hearing from a traveler on the road, " + listenerName + ": " + title + ".",
                "Not sure if you've heard yet, " + listenerName + ", but folks are talking about this—\"" + title + ".\"",
                "You're not gonna believe the dispatch that just came through, " + listenerName + ": " + title + ".",
                (isNight
                    ? ("Folks at the tavern were buzzing about outside news earlier, " + listenerName + "—apparently " + title + ".")
                    : ("Everyone at the market was buzzing about outside news earlier, " + listenerName + "—apparently " + title + ".")),
                "Catch any of the latest word from the outer lands, " + listenerName + "? They're saying " + title + "."
            ];
            followups = [
                "Right? I'm just glad we've got a quiet corner here in " + place + ".",
                "Same here. Anyway, thought you'd want to know what everyone's talking about.",
                "Guess we'll hear more when the next caravan rolls through.",
                "Yeah, makes a " + (isNight ? "quiet night" : "regular day's work") + " in " + place + " feel pretty good by comparison."
            ];
        }

        var hasDesc = desc.length > 12;
        var replies = [
            hasDesc
                ? ("Wait, really? I heard a bit of that too—" + desc)
                : ("Wait, seriously? Sounds like things are pretty hectic out there."),
            hasDesc
                ? ("Huh, no kidding. Word was that " + desc)
                : ("No kidding? Seems like there's always something stirring past the hills."),
            "Whoa, I hadn't heard that yet. Things never stay quiet in the outer world for long, do they?",
            "Makes you appreciate how peaceful things are here in " + place + ", honestly.",
            "Seriously? Half the folks I ran into " + (isNight ? "tonight" : "today") + " were whispering about the exact same thing.",
            "Well, that's a lot to take in. Hope folks out there manage alright.",
            hasDesc
                ? ("Yeah, someone mentioned that earlier—" + desc)
                : ("Yeah, " + speakerName + ", wild times out there. Glad we've got quiet lanes in " + place + "."),
            "Huh... I wonder how that's going to play out over the next few weeks."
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
