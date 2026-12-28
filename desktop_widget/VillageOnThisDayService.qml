import QtQuick

// Wikipedia "On This Day" daily historical chronicle service (keyless).
// Polls at most once per calendar day and feeds sanitized short blurbs into tavern gossip.
AmbientPollBase {
    id: root

    baseIntervalMs: 60 * 60 * 1000 // hourly rollover check; fetches once per YYYY-MM-DD
    maxBackoffMs: 2 * 60 * 60 * 1000

    property real gossipWeight: 0.25
    property var events: []
    property int currentIndex: 0
    property string _loadedDateKey: ""
    property string _lastHeadline: ""

    readonly property var currentEvent: (root.events && root.events.length > 0)
        ? root.events[Math.max(0, Math.min(root.events.length - 1, root.currentIndex))]
        : null

    function _todayKey() {
        var d = new Date();
        var mm = d.getMonth() + 1;
        var dd = d.getDate();
        return d.getFullYear() + "-" + (mm < 10 ? "0" : "") + mm + "-" + (dd < 10 ? "0" : "") + dd;
    }

    function _sanitizeText(raw) {
        if (!raw) return "";
        var s = String(raw).replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
        if (s.length <= 140) return s;
        var cut = s.slice(0, 137);
        var sp = cut.lastIndexOf(" ");
        if (sp > 80) cut = cut.slice(0, sp);
        return cut + "...";
    }

    function _safeWikiUrl(u) {
        var s = String(u || "");
        return (s.indexOf("https://en.wikipedia.org/") === 0) ? s : "";
    }

    onPollRequested: {
        if (!root.httpClient) return;
        var today = root._todayKey();
        if (today === root._loadedDateKey && root.events.length > 0) {
            return;
        }
        var d = new Date();
        var mm = d.getMonth() + 1;
        var dd = d.getDate();
        var mmStr = (mm < 10 ? "0" : "") + mm;
        var ddStr = (dd < 10 ? "0" : "") + dd;
        root.httpClient.get(
            "ambient_onthisday",
            "https://en.wikipedia.org/api/rest_v1/feed/onthisday/selected/" + mmStr + "/" + ddStr,
            { "Accept": "application/json" }
        );
    }

    Connections {
        target: root.httpClient
        function onFinished(requestId, ok, statusCode, body, retryAfterSec) {
            if (requestId !== "ambient_onthisday") return;
            if (!ok || !body) {
                root.markFailure(statusCode, retryAfterSec, "");
                return;
            }
            try {
                var obj = JSON.parse(body);
                var list = (obj && Array.isArray(obj.selected)) ? obj.selected : [];
                var out = [];
                for (var i = 0; i < list.length && out.length < 25; i++) {
                    var item = list[i];
                    if (!item || !item.text) continue;
                    var clean = root._sanitizeText(item.text);
                    if (clean.length < 12) continue;
                    var url = "";
                    if (item.pages && item.pages.length > 0 && item.pages[0].content_urls && item.pages[0].content_urls.desktop) {
                        url = root._safeWikiUrl(item.pages[0].content_urls.desktop.page);
                    }
                    out.push({
                        year: item.year !== undefined ? String(item.year) : "",
                        text: clean,
                        url: url
                    });
                }
                if (out.length === 0) {
                    root.markFailure(statusCode, retryAfterSec, "No entries for today");
                    return;
                }
                root.events = out;
                root.currentIndex = Math.floor(Math.random() * out.length);
                root._loadedDateKey = root._todayKey();
                root.markSuccess(out.length + " chronicle entries", false);
            } catch (e) {
                root.markFailure(statusCode, retryAfterSec, "Chronicle parse error");
            }
        }
    }

    function nextPreview() {
        if (!root.events || root.events.length === 0) return;
        root.currentIndex = (root.currentIndex + 1) % root.events.length;
    }

    function simulate() {
        root.events = [
            { year: "1969", text: "Apollo 11 astronauts walked on the Moon for the first time in human history.", url: "https://en.wikipedia.org/wiki/Apollo_11" },
            { year: "1843", text: "Charles Dickens published A Christmas Carol in London.", url: "https://en.wikipedia.org/wiki/A_Christmas_Carol" },
            { year: "1903", text: "The Wright brothers completed the first powered, controlled airplane flight.", url: "https://en.wikipedia.org/wiki/Wright_brothers" }
        ];
        root.currentIndex = 0;
        root.statusText = "Preview chronicle loaded";
    }

    function generateChronicleGossip(speakerName, listenerName, realmName, currentHour) {
        if (!root.events || root.events.length === 0) return null;
        var ev = root.events[Math.floor(Math.random() * root.events.length)];
        if (root.events.length > 1 && ev.text === root._lastHeadline) {
            ev = root.events[Math.floor(Math.random() * root.events.length)];
        }
        root._lastHeadline = ev.text;
        var yearTag = ev.year ? ("in " + ev.year) : "long ago";
        var place = (realmName && realmName.length > 0) ? realmName : "Widgetwick";
        var openers = [
            "Hey " + listenerName + ", the almanac says on this very day " + yearTag + ": " + ev.text,
            "Funny thing I read in the old chronicle, " + listenerName + " — " + yearTag + ", " + ev.text,
            "Did you know that on this date " + yearTag + ", " + listenerName + "? " + ev.text
        ];
        var replies = [
            "No kidding? Hard to picture how much the world has changed since " + yearTag + ".",
            "Huh, I love old almanac trivia like that. Makes you wonder what folks in " + place + " were doing then.",
            "Always neat hearing what happened on this very day in history!"
        ];
        return {
            speaker: speakerName,
            listener: listenerName,
            line1: openers[Math.floor(Math.random() * openers.length)],
            line2: replies[Math.floor(Math.random() * replies.length)],
            headline: ev.text
        };
    }

    function refreshNow() {
        root._loadedDateKey = "";
        if (root.enabled) root.triggerNow();
    }
}
