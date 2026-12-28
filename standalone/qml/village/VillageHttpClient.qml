import QtQuick

// Standalone transport adapter for optional ambient/live integrations.
// Routes all HTTP requests through WidgetwickHost::httpGetEx (HTTPS-only, 2 MB cap, NoLessSafeRedirectPolicy).
// Maintained directly in standalone/qml/village/ (listed in SKIP_FILES).
Item {
    id: root

    signal finished(string requestId, bool ok, int statusCode, string body, int retryAfterSec)
    signal twitchTokenReady(string requestId, bool ok, string accessToken, int expiresInSec, string errorMsg)

    Connections {
        target: typeof Host !== "undefined" ? Host : null
        function onHttpFinishedEx(requestId, ok, statusCode, body, retryAfterSec) {
            root.finished(requestId, ok, statusCode, body, retryAfterSec);
        }
        function onTwitchTokenReady(requestId, ok, accessToken, expiresInSec, errorMsg) {
            root.twitchTokenReady(requestId, ok, accessToken, expiresInSec, errorMsg);
        }
    }

    function get(requestId, url, headers) {
        if (typeof Host === "undefined" || !Host || typeof Host.httpGetEx !== "function") {
            Qt.callLater(function() { root.finished(requestId, false, 0, "", 0); });
            return;
        }
        Host.httpGetEx(requestId, url, headers || ({}));
    }

    function saveSecret(key, value) {
        if (typeof Host === "undefined" || !Host || typeof Host.saveSecret !== "function") return false;
        return Host.saveSecret(key, value);
    }

    function hasSecret(key) {
        if (typeof Host === "undefined" || !Host || typeof Host.hasSecret !== "function") return false;
        return Host.hasSecret(key);
    }

    function loadSecret(key) {
        if (typeof Host === "undefined" || !Host || typeof Host.loadSecret !== "function") return "";
        return Host.loadSecret(key);
    }

    function clearSecret(key) {
        if (typeof Host === "undefined" || !Host || typeof Host.clearSecret !== "function") return;
        Host.clearSecret(key);
    }

    function twitchFetchAppToken(requestId) {
        if (typeof Host === "undefined" || !Host || typeof Host.twitchFetchAppToken !== "function") {
            Qt.callLater(function() { root.twitchTokenReady(requestId, false, "", 0, "Host unavailable"); });
            return;
        }
        Host.twitchFetchAppToken(requestId);
    }
}
