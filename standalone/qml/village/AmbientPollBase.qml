import QtQuick

// Shared polling, caching, exponential backoff, and status helper for optional ambient services.
// Zero timers run and zero network requests fire while `enabled` is false.
Item {
    id: root

    property bool enabled: false
    property bool simRunning: true
    property bool ecoActive: false
    property var httpClient: null

    property int baseIntervalMs: 30 * 60 * 1000
    property int maxBackoffMs: 60 * 60 * 1000
    property bool pollOnEnable: true

    property string statusText: "Off"
    property string lastUpdated: ""
    property bool isRateLimited: false
    property bool hasError: false
    property bool usingFallback: false
    property int backoffLevel: 0
    property int currentIntervalMs: baseIntervalMs

    signal pollRequested()

    function _computeEffectiveBaseMs() {
        var base = Math.max(5000, root.baseIntervalMs);
        return root.ecoActive ? base * 2 : base;
    }

    function markSuccess(msg, fallbackUsed) {
        root.backoffLevel = 0;
        root.isRateLimited = false;
        root.hasError = false;
        root.usingFallback = !!fallbackUsed;
        root.currentIntervalMs = _computeEffectiveBaseMs();
        root.lastUpdated = Qt.formatTime(new Date(), "hh:mm");
        if (msg !== undefined && msg !== null && String(msg).length > 0) {
            root.statusText = String(msg);
        }
        if (root.enabled && root.simRunning) {
            pollTimer.interval = root.currentIntervalMs;
            pollTimer.restart();
        }
    }

    function markFailure(statusCode, retryAfterSec, msg) {
        root.hasError = true;
        root.isRateLimited = (statusCode === 429);
        root.backoffLevel = Math.min(5, root.backoffLevel + 1);
        var expMs = _computeEffectiveBaseMs() * Math.pow(2, root.backoffLevel - 1);
        var retryMs = (retryAfterSec && retryAfterSec > 0) ? (retryAfterSec * 1000) : 0;
        root.currentIntervalMs = Math.min(root.maxBackoffMs, Math.max(expMs, retryMs));

        var retryMin = Math.max(1, Math.round(root.currentIntervalMs / 60000));
        if (msg !== undefined && msg !== null && String(msg).length > 0) {
            root.statusText = String(msg);
        } else if (root.isRateLimited) {
            root.statusText = "Rate-limited · retrying in " + retryMin + "m";
        } else {
            root.statusText = "Offline · retrying in " + retryMin + "m";
        }

        if (root.enabled && root.simRunning) {
            pollTimer.interval = root.currentIntervalMs;
            pollTimer.restart();
        }
    }

    function resetBackoff() {
        root.backoffLevel = 0;
        root.isRateLimited = false;
        root.hasError = false;
        root.currentIntervalMs = _computeEffectiveBaseMs();
    }

    function triggerNow() {
        if (!root.enabled) return;
        root.pollRequested();
    }

    onEnabledChanged: {
        if (enabled) {
            root.resetBackoff();
            root.statusText = "Loading...";
            if (root.pollOnEnable && root.simRunning) {
                Qt.callLater(root.triggerNow);
            }
            pollTimer.interval = root.currentIntervalMs;
            if (root.simRunning) pollTimer.restart();
        } else {
            pollTimer.stop();
            root.resetBackoff();
            root.usingFallback = false;
            root.statusText = "Off";
        }
    }

    onEcoActiveChanged: {
        if (!root.hasError) {
            root.currentIntervalMs = _computeEffectiveBaseMs();
            if (pollTimer.running) {
                pollTimer.interval = root.currentIntervalMs;
            }
        }
    }

    onBaseIntervalMsChanged: {
        if (!root.hasError) {
            root.currentIntervalMs = _computeEffectiveBaseMs();
            if (pollTimer.running) {
                pollTimer.interval = root.currentIntervalMs;
            }
        }
    }

    Timer {
        id: pollTimer
        interval: root.currentIntervalMs
        running: root.enabled && root.simRunning
        repeat: true
        onTriggered: root.pollRequested()
    }
}
