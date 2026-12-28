import QtQuick

// Occasional Dad Jokes service (keyless icanhazdadjoke.com + curated cozy offline fallback list).
AmbientPollBase {
    id: root

    property int cooldownMin: 15 // 7 | 15 | 30
    property bool safeMode: true
    baseIntervalMs: Math.max(5, cooldownMin) * 60 * 1000
    maxBackoffMs: 60 * 60 * 1000
    pollOnEnable: false

    property var _recentIds: []
    property string lastJoke: ""

    readonly property var _offlineJokes: [
        "Why don't medieval bakers ever get lost? They always follow the breadcrumbs.",
        "I told the blacksmith a joke about his anvil. It struck a chord.",
        "Why did the scarecrow win an award? Because he was outstanding in his field.",
        "What do you call a knight who refuses to fight? Sir Render.",
        "I used to play piano by ear, but now I use my hands.",
        "Why don't skeletons fight each other? They don't have the guts.",
        "What do you call a fake noodle? An impasta.",
        "Why did the tavern bard bring a ladder? He wanted to reach the high notes.",
        "I'm reading a book on anti-gravity. I just can't put it down.",
        "What do you call cheese that isn't yours? Nacho cheese.",
        "Why did the villager bring string to the market? To tie up loose ends.",
        "How does a penguin build its house? Igloos it together.",
        "Why do cows have hooves instead of feet? Because they lactose.",
        "What do you call a bear with no teeth? A gummy bear.",
        "Why couldn't the bicycle stand up by itself? It was two-tired.",
        "What do you call a sleeping bull? A bulldozer.",
        "Why did the tomato turn red? Because it saw the salad dressing.",
        "I asked the librarian if the library had books on paranoia. She whispered, 'They're right behind you.'"
    ]

    signal jokeReady(string jokeText)

    onCooldownMinChanged: {
        root.baseIntervalMs = Math.max(5, root.cooldownMin) * 60 * 1000;
    }

    function _rememberId(id) {
        if (!id) return;
        var next = root._recentIds.slice();
        next.push(id);
        if (next.length > 20) next.shift();
        root._recentIds = next;
    }

    function _pickFallback() {
        var pool = root._offlineJokes;
        var txt = pool[Math.floor(Math.random() * pool.length)];
        if (txt === root.lastJoke && pool.length > 1) {
            txt = pool[Math.floor(Math.random() * pool.length)];
        }
        return txt;
    }

    function _deliverJoke(txt, usedFallback) {
        var clean = String(txt || "").replace(/\s+/g, " ").trim();
        if (clean.length === 0) return;
        root.lastJoke = clean;
        root.markSuccess(usedFallback ? "Offline joke ready" : "Joke ready", usedFallback);
        root.jokeReady(clean);
    }

    function _fetchJoke() {
        if (!root.httpClient) {
            _deliverJoke(_pickFallback(), true);
            return;
        }
        var url = root.safeMode
            ? "https://icanhazdadjoke.com/"
            : "https://v2.jokeapi.dev/joke/Any?type=single";
        root.httpClient.get("ambient_dadjoke", url, { "Accept": "application/json" });
    }

    onPollRequested: {
        root._fetchJoke();
    }

    Connections {
        target: root.httpClient
        function onFinished(requestId, ok, statusCode, body, retryAfterSec) {
            if (requestId !== "ambient_dadjoke") return;
            if (!ok || !body) {
                root._deliverJoke(root._pickFallback(), true);
                return;
            }
            try {
                var obj = JSON.parse(body);
                var id = String(obj && obj.id || "");
                var joke = String(obj && obj.joke || "").replace(/\s+/g, " ").trim();
                if (joke.length > 0 && joke.length <= 180 && root._recentIds.indexOf(id) < 0) {
                    root._rememberId(id);
                    root._deliverJoke(joke, false);
                } else {
                    root._deliverJoke(root._pickFallback(), true);
                }
            } catch (e) {
                root._deliverJoke(root._pickFallback(), true);
            }
        }
    }

    function triggerJokeNow() {
        root._fetchJoke();
    }
}
