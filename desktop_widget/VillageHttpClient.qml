import QtQuick
import Quickshell
import Quickshell.Io

// Quickshell transport adapter for optional ambient/live integrations.
// Mirrors the exact API of standalone/qml/village/VillageHttpClient.qml using curl over HTTPS.
Item {
    id: root

    signal finished(string requestId, bool ok, int statusCode, string body, int retryAfterSec)
    signal twitchTokenReady(string requestId, bool ok, string accessToken, int expiresInSec, string errorMsg)

    property var _queue: []
    property bool _busy: false
    property string _activeReqId: ""
    property var _secretsCache: ({})
    property bool _secretsLoaded: false

    readonly property string _userAgent: "Widgetwick/1.2.1 (https://github.com/patthaturtle/Widgetwick)"

    function _parseHttpResponse(rawText) {
        if (!rawText || rawText.length === 0) {
            return { ok: false, statusCode: 0, body: "", retryAfterSec: 0 };
        }
        var blocks = rawText.split(/\r?\n\r?\n/);
        var headerIdx = -1;
        for (var i = 0; i < blocks.length; i++) {
            if (blocks[i].indexOf("HTTP/") === 0) {
                headerIdx = i;
            } else {
                break;
            }
        }
        if (headerIdx < 0) {
            return { ok: true, statusCode: 200, body: rawText, retryAfterSec: 0 };
        }
        var hdrBlock = blocks[headerIdx];
        var body = blocks.slice(headerIdx + 1).join("\n\n");
        var statusCode = 0;
        var retryAfterSec = 0;
        var lines = hdrBlock.split(/\r?\n/);
        if (lines.length > 0) {
            var m = lines[0].match(/HTTP\/\S+\s+(\d{3})/);
            if (m) statusCode = parseInt(m[1], 10);
        }
        for (var j = 1; j < lines.length; j++) {
            var ln = lines[j];
            var lm = ln.match(/^(?:x-rate-limit-retry-after-seconds|retry-after)\s*:\s*(\d+)/i);
            if (lm) {
                retryAfterSec = Math.min(3600, Math.max(0, parseInt(lm[1], 10) || 0));
            }
        }
        var ok = (statusCode >= 200 && statusCode < 300);
        return { ok: ok, statusCode: statusCode, body: body, retryAfterSec: retryAfterSec };
    }

    function _pumpQueue() {
        if (root._busy || root._queue.length === 0) return;
        var job = root._queue.shift();
        root._busy = true;
        root._activeReqId = job.requestId;

        var args = [
            "curl", "-sS", "-L", "--proto", "=https", "--proto-redir", "=https",
            "--max-filesize", "2097152", "--max-time", "8",
            "-A", root._userAgent, "-i"
        ];
        if (job.headers) {
            var allowed = { "accept": true, "client-id": true, "authorization": true };
            for (var k in job.headers) {
                if (allowed[String(k).toLowerCase()]) {
                    var v = String(job.headers[k] || "").replace(/[\r\n]/g, "").trim();
                    if (v.length > 0) {
                        args.push("-H", k + ": " + v);
                    }
                }
            }
        }
        args.push(job.url);
        httpProc.command = args;
        httpProc.running = true;
    }

    Process {
        id: httpProc
        stdout: StdioCollector {
            onStreamFinished: {
                var reqId = root._activeReqId;
                var parsed = root._parseHttpResponse(text);
                root._busy = false;
                root._activeReqId = "";
                root.finished(reqId, parsed.ok, parsed.statusCode, parsed.body, parsed.retryAfterSec);
                Qt.callLater(root._pumpQueue);
            }
        }
        onExited: function(exitCode) {
            if (exitCode !== 0 && root._busy) {
                var reqId = root._activeReqId;
                root._busy = false;
                root._activeReqId = "";
                root.finished(reqId, false, 0, "", 0);
                Qt.callLater(root._pumpQueue);
            }
        }
    }

    function get(requestId, url, headers) {
        if (!url || String(url).indexOf("https://") !== 0) {
            Qt.callLater(function() { root.finished(requestId, false, 0, "", 0); });
            return;
        }
        root._queue.push({ requestId: requestId, url: String(url), headers: headers || ({}) });
        root._pumpQueue();
    }

    // Secrets stored in $XDG_CONFIG_HOME/Widgetwick/secrets.json (chmod 600) — never in .village_state.json
    function _loadSecretsNow() {
        if (root._secretsLoaded) return;
        root._secretsLoaded = true;
        secretReadProc.running = true;
    }

    Process {
        id: secretReadProc
        command: ["sh", "-c", "f=\"${XDG_CONFIG_HOME:-$HOME/.config}/Widgetwick/secrets.json\"; [ -f \"$f\" ] && cat \"$f\" || printf '{}'"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var parsed = JSON.parse(text || "{}");
                    if (parsed && typeof parsed === "object") root._secretsCache = parsed;
                } catch (e) {}
            }
        }
    }

    function _persistSecrets() {
        var json = JSON.stringify(root._secretsCache || ({}));
        Quickshell.execDetached([
            "sh", "-c",
            "d=\"${XDG_CONFIG_HOME:-$HOME/.config}/Widgetwick\"; mkdir -p \"$d\"; f=\"$d/secrets.json\"; umask 077; printf '%s' \"$1\" > \"$f.tmp\" && chmod 600 \"$f.tmp\" && mv \"$f.tmp\" \"$f\"",
            "_", json
        ]);
    }

    function _allowedSecret(key) {
        return key === "twitch_client_id" || key === "twitch_client_secret" || key === "youtube_api_key";
    }

    function saveSecret(key, value) {
        if (!_allowedSecret(key)) return false;
        _loadSecretsNow();
        var next = ({});
        for (var k in root._secretsCache) next[k] = root._secretsCache[k];
        var v = String(value || "").trim();
        if (v.length === 0) delete next[key];
        else next[key] = v;
        root._secretsCache = next;
        _persistSecrets();
        return true;
    }

    function hasSecret(key) {
        if (!_allowedSecret(key)) return false;
        _loadSecretsNow();
        return !!(root._secretsCache && root._secretsCache[key] && String(root._secretsCache[key]).length > 0);
    }

    function loadSecret(key) {
        if (!_allowedSecret(key)) return "";
        _loadSecretsNow();
        return (root._secretsCache && root._secretsCache[key]) ? String(root._secretsCache[key]) : "";
    }

    function clearSecret(key) {
        if (!_allowedSecret(key)) return;
        saveSecret(key, "");
    }

    property string _activeTwitchReqId: ""
    Process {
        id: twitchTokenProc
        stdout: StdioCollector {
            onStreamFinished: {
                var reqId = root._activeTwitchReqId;
                root._activeTwitchReqId = "";
                try {
                    var obj = JSON.parse(text || "{}");
                    if (obj && obj.access_token) {
                        root.twitchTokenReady(reqId, true, String(obj.access_token), Number(obj.expires_in) || 3600, "");
                        return;
                    }
                } catch (e) {}
                root.twitchTokenReady(reqId, false, "", 0, "Twitch auth failed.");
            }
        }
        onExited: function(exitCode) {
            if (exitCode !== 0 && root._activeTwitchReqId.length > 0) {
                var reqId = root._activeTwitchReqId;
                root._activeTwitchReqId = "";
                root.twitchTokenReady(reqId, false, "", 0, "Twitch auth request failed.");
            }
        }
    }

    function twitchFetchAppToken(requestId) {
        var cid = root.loadSecret("twitch_client_id");
        var sec = root.loadSecret("twitch_client_secret");
        if (cid.length === 0 || sec.length === 0) {
            Qt.callLater(function() {
                root.twitchTokenReady(requestId, false, "", 0, "Twitch Client ID or Secret not configured.");
            });
            return;
        }
        root._activeTwitchReqId = requestId;
        twitchTokenProc.command = [
            "curl", "-sS", "--proto", "=https", "--max-time", "8",
            "-A", root._userAgent,
            "-X", "POST", "https://id.twitch.tv/oauth2/token",
            "--data-urlencode", "client_id=" + cid,
            "--data-urlencode", "client_secret=" + sec,
            "--data-urlencode", "grant_type=client_credentials"
        ];
        twitchTokenProc.running = true;
    }

    Component.onCompleted: _loadSecretsNow()
}
