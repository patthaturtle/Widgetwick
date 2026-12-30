import QtQuick

// Twitch / YouTube Live Check service.
// - Twitch: Official Helix API (OAuth2 Client Credentials; requires Client ID + Secret in local secret store).
// - YouTube: Keyless Atom RSS ("New Upload / Stream Alert") out-of-the-box; automatically upgrades
//   to confirmed live check via videos.list (1 quota unit/batch) when a YouTube API key is saved.
AmbientPollBase {
    id: root

    baseIntervalMs: 3 * 60 * 1000 // Twitch 3 min; YouTube runs on its own 5-min timer
    maxBackoffMs: 30 * 60 * 1000

    property string twitchChannels: ""      // comma-separated logins
    property string youtubeChannelIds: ""   // comma-separated UC... channel IDs

    property var liveStreams: []
    readonly property int liveCount: liveStreams ? liveStreams.length : 0

    property string _twitchToken: ""
    property real _twitchTokenExpiresMs: 0
    property bool _twitchTokenPending: false
    property var _seenLiveIds: ({})
    property var _ytBaselineLoaded: ({})
    property var _ytPendingIds: []
    property var _ytFeedMetaById: ({})
    property int _ytFetchesInFlight: 0

    property string twitchStatus: "Idle"
    property string youtubeStatus: "Idle"

    signal streamWentLive(var streamInfo)

    function _parseList(csv, pattern) {
        if (!csv) return [];
        var raw = String(csv).split(/[\s,;]+/);
        var out = [];
        var seen = {};
        for (var i = 0; i < raw.length; i++) {
            var s = raw[i].trim();
            if (!s) continue;
            if (pattern && !pattern.test(s)) continue;
            var key = s.toLowerCase();
            if (!seen[key]) {
                seen[key] = true;
                out.push(s);
            }
        }
        return out;
    }

    function _updateSummary() {
        var parts = [];
        if (twitchChannels.trim().length > 0) parts.push("TW: " + twitchStatus);
        if (youtubeChannelIds.trim().length > 0) parts.push("YT: " + youtubeStatus);
        root.statusText = parts.length > 0 ? parts.join(" · ") : "Add a channel below";
    }

    function _mergePlatformStreams(platform, nextList) {
        var out = [];
        for (var i = 0; i < root.liveStreams.length; i++) {
            if (root.liveStreams[i].platform !== platform) out.push(root.liveStreams[i]);
        }
        for (var j = 0; j < nextList.length; j++) out.push(nextList[j]);
        root.liveStreams = out;
    }

    function _emitIfNew(streamObj) {
        if (!streamObj || !streamObj.id) return;
        if (root._seenLiveIds[streamObj.id]) return;
        if (Object.keys(root._seenLiveIds).length > 200) {
            root._seenLiveIds = ({});
        }
        root._seenLiveIds[streamObj.id] = true;
        root.streamWentLive(streamObj);
    }

    // ── Twitch Helix ──
    function _pollTwitch() {
        if (!root.enabled || !root.httpClient) return;
        var logins = _parseList(root.twitchChannels, /^[a-zA-Z0-9_]{3,25}$/);
        if (logins.length === 0) {
            root._mergePlatformStreams("Twitch", []);
            root.twitchStatus = "No channels";
            _updateSummary();
            return;
        }
        if (!root.httpClient.hasSecret("twitch_client_id") || !root.httpClient.hasSecret("twitch_client_secret")) {
            root.twitchStatus = "Needs Client ID/Secret";
            _updateSummary();
            return;
        }
        if (!root._twitchToken || Date.now() >= root._twitchTokenExpiresMs) {
            if (!root._twitchTokenPending) {
                root._twitchTokenPending = true;
                root.twitchStatus = "Authenticating...";
                _updateSummary();
                root.httpClient.twitchFetchAppToken("ambient_twitch_token");
            }
            return;
        }
        var cid = root.httpClient.loadSecret("twitch_client_id");
        if (!cid) return;
        var q = logins.slice(0, 100).map(function(n) { return "user_login=" + encodeURIComponent(n.toLowerCase()); }).join("&");
        root.httpClient.get("ambient_twitch_streams", "https://api.twitch.tv/helix/streams?" + q, {
            "Client-Id": cid,
            "Authorization": "Bearer " + root._twitchToken
        });
    }

    // ── YouTube Keyless Atom RSS + optional 1-unit videos.list Live Upgrade ──
    function _pollYoutube() {
        if (!root.enabled || !root.httpClient) return;
        var ids = _parseList(root.youtubeChannelIds, /^UC[a-zA-Z0-9_-]{20,26}$/);
        if (ids.length === 0) {
            root._mergePlatformStreams("YouTube", []);
            root.youtubeStatus = "No UC... IDs";
            _updateSummary();
            return;
        }
        root._ytPendingIds = [];
        root._ytFeedMetaById = ({});
        root._ytFetchesInFlight = Math.min(ids.length, 10);
        for (var i = 0; i < Math.min(ids.length, 10); i++) {
            var chId = ids[i];
            root.httpClient.get("ambient_yt_rss_" + chId, "https://www.youtube.com/feeds/videos.xml?channel_id=" + encodeURIComponent(chId), {});
        }
    }

    function _parseYoutubeAtom(chId, xmlText) {
        var entries = [];
        var reEntry = /<entry>([\s\S]*?)<\/entry>/g;
        var m;
        while ((m = reEntry.exec(xmlText)) !== null && entries.length < 5) {
            var blk = m[1];
            var vidM = blk.match(/<yt:videoId>([a-zA-Z0-9_-]{11})<\/yt:videoId>/);
            var titleM = blk.match(/<title>([\s\S]*?)<\/title>/);
            var authM = blk.match(/<author>[\s\S]*?<name>([\s\S]*?)<\/name>/);
            if (!vidM) continue;
            var vid = vidM[1];
            var title = titleM ? titleM[1].replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&#39;/g, "'").replace(/&quot;/g, "\"").trim() : "New video";
            var author = authM ? authM[1].replace(/&amp;/g, "&").trim() : chId;
            entries.push({ videoId: vid, title: title, channel: author, chId: chId });
        }
        return entries;
    }

    function _finalizeYoutubeBatch() {
        var pending = root._ytPendingIds.slice(0, 50);
        var hasApiKey = root.httpClient && root.httpClient.hasSecret("youtube_api_key");
        if (hasApiKey && pending.length > 0) {
            var key = root.httpClient.loadSecret("youtube_api_key");
            var url = "https://www.googleapis.com/youtube/v3/videos?part=snippet,liveStreamingDetails&id="
                    + encodeURIComponent(pending.join(",")) + "&key=" + encodeURIComponent(key);
            root.httpClient.get("ambient_yt_videos", url, { "Accept": "application/json" });
            return;
        }
        // Honest keyless RSS fallback: alerts on newly posted videos/streams (never claims unverified "LIVE")
        root.youtubeStatus = "RSS mode (" + pending.length + " checked)";
        root.lastUpdated = Qt.formatTime(new Date(), "hh:mm");
        _updateSummary();
    }

    onPollRequested: {
        _pollTwitch();
    }

    onEnabledChanged: {
        if (enabled && root.simRunning) {
            Qt.callLater(root._pollYoutube);
        }
    }

    Timer {
        interval: root.ecoActive ? 10 * 60 * 1000 : 5 * 60 * 1000
        running: root.enabled && root.simRunning && root.youtubeChannelIds.trim().length > 0
        repeat: true
        onTriggered: root._pollYoutube()
    }

    Connections {
        target: root.httpClient
        function onTwitchTokenReady(requestId, ok, accessToken, expiresInSec, errorMsg) {
            if (requestId !== "ambient_twitch_token") return;
            root._twitchTokenPending = false;
            if (!ok || !accessToken) {
                root.twitchStatus = "Auth failed";
                root.markFailure(401, 0, "Twitch auth failed");
                root._updateSummary();
                return;
            }
            root._twitchToken = accessToken;
            root._twitchTokenExpiresMs = Date.now() + Math.max(300, expiresInSec - 300) * 1000;
            root._pollTwitch();
        }

        function onFinished(requestId, ok, statusCode, body, retryAfterSec) {
            if (requestId === "ambient_twitch_streams") {
                if (statusCode === 401) {
                    root._twitchToken = "";
                    root.twitchStatus = "Token expired";
                    root.markFailure(401, retryAfterSec, "Twitch token expired");
                    root._updateSummary();
                    return;
                }
                if (!ok || !body) {
                    root.markFailure(statusCode, retryAfterSec, "");
                    root.twitchStatus = statusCode === 429 ? "Rate-limited" : "Offline";
                    root._updateSummary();
                    return;
                }
                try {
                    var obj = JSON.parse(body);
                    var data = (obj && Array.isArray(obj.data)) ? obj.data : [];
                    var live = [];
                    for (var i = 0; i < data.length; i++) {
                        var s = data[i];
                        var login = String(s.user_login || "");
                        if (!/^[a-zA-Z0-9_]{1,25}$/.test(login)) continue;
                        var item = {
                            id: "tw_" + String(s.id || login),
                            platform: "Twitch",
                            channel: String(s.user_name || login),
                            title: String(s.title || "Live stream").slice(0, 100),
                            game: String(s.game_name || ""),
                            url: "https://www.twitch.tv/" + login,
                            isConfirmedLive: true
                        };
                        live.push(item);
                        root._emitIfNew(item);
                    }
                    root._mergePlatformStreams("Twitch", live);
                    root.twitchStatus = live.length > 0 ? (live.length + " LIVE") : "Quiet";
                    root.markSuccess("", false);
                    root._updateSummary();
                } catch (e) {
                    root.twitchStatus = "Parse err";
                    root._updateSummary();
                }
            } else if (requestId.indexOf("ambient_yt_rss_") === 0) {
                var chId = requestId.slice("ambient_yt_rss_".length);
                if (ok && body) {
                    var entries = root._parseYoutubeAtom(chId, body);
                    var isFirst = !root._ytBaselineLoaded[chId];
                    root._ytBaselineLoaded[chId] = true;
                    for (var j = 0; j < entries.length; j++) {
                        var e = entries[j];
                        root._ytFeedMetaById[e.videoId] = e;
                        if (root._ytPendingIds.indexOf(e.videoId) < 0) root._ytPendingIds.push(e.videoId);
                        if (isFirst) {
                            // Baseline existing RSS items so keyless mode only alerts on genuinely new posts
                            root._seenLiveIds["yt_rss_" + e.videoId] = true;
                        } else if (!(root.httpClient && root.httpClient.hasSecret("youtube_api_key")) && j === 0) {
                            root._emitIfNew({
                                id: "yt_rss_" + e.videoId,
                                platform: "YouTube",
                                channel: e.channel,
                                title: e.title.slice(0, 100),
                                game: "New upload / stream",
                                url: "https://www.youtube.com/watch?v=" + e.videoId,
                                isConfirmedLive: false
                            });
                        }
                    }
                }
                root._ytFetchesInFlight = Math.max(0, root._ytFetchesInFlight - 1);
                if (root._ytFetchesInFlight === 0) {
                    root._finalizeYoutubeBatch();
                }
            } else if (requestId === "ambient_yt_videos") {
                if (!ok || !body) {
                    root.youtubeStatus = "API offline (RSS ok)";
                    root._updateSummary();
                    return;
                }
                try {
                    var vObj = JSON.parse(body);
                    var vItems = (vObj && Array.isArray(vObj.items)) ? vObj.items : [];
                    var ytLive = [];
                    for (var k = 0; k < vItems.length; k++) {
                        var vi = vItems[k];
                        if (!vi || !vi.snippet) continue;
                        if (vi.snippet.liveBroadcastContent !== "live") continue;
                        var vid = String(vi.id || "");
                        if (!/^[a-zA-Z0-9_-]{11}$/.test(vid)) continue;
                        var yItem = {
                            id: "yt_live_" + vid,
                            platform: "YouTube",
                            channel: String(vi.snippet.channelTitle || "YouTube"),
                            title: String(vi.snippet.title || "Live stream").slice(0, 100),
                            game: "LIVE",
                            url: "https://www.youtube.com/watch?v=" + vid,
                            isConfirmedLive: true
                        };
                        ytLive.push(yItem);
                        root._emitIfNew(yItem);
                    }
                    root._mergePlatformStreams("YouTube", ytLive);
                    root.youtubeStatus = ytLive.length > 0 ? (ytLive.length + " LIVE") : "Quiet";
                    root.lastUpdated = Qt.formatTime(new Date(), "hh:mm");
                    root._updateSummary();
                } catch (e) {
                    root.youtubeStatus = "API parse err";
                    root._updateSummary();
                }
            }
        }
    }

    function simulateLiveAlert() {
        root.streamWentLive({
            id: "sim_" + Date.now(),
            platform: "Twitch",
            channel: "WidgetwickDemo",
            title: "Building cozy pixel villages live!",
            game: "Just Chatting",
            url: "https://www.twitch.tv/",
            isConfirmedLive: true
        });
    }

    function refreshNow() {
        if (!root.enabled) return;
        _pollTwitch();
        _pollYoutube();
    }
}
