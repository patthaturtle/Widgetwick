import QtQuick

// NOAA SWPC Planetary Kp Index service for optional pixel aurora ribbons (keyless).
AmbientPollBase {
    id: root

    baseIntervalMs: 30 * 60 * 1000
    maxBackoffMs: 60 * 60 * 1000

    property real kpThreshold: 5.0
    property bool previewMode: false
    property real currentKp: 0.0
    property string kpTimeTag: ""
    property real _lastValidMs: 0

    readonly property bool auroraActive: root.previewMode || (root.enabled && root.currentKp >= root.kpThreshold)
    readonly property real auroraStrength: {
        if (root.previewMode) return 0.85;
        if (!root.enabled || root.currentKp < root.kpThreshold) return 0.0;
        var span = Math.max(0.5, 9.0 - root.kpThreshold);
        return Math.max(0.28, Math.min(1.0, 0.28 + ((root.currentKp - root.kpThreshold) / span) * 0.72));
    }

    onPollRequested: {
        if (!root.httpClient) return;
        root.httpClient.get("ambient_aurora", "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json", {});
    }

    Connections {
        target: root.httpClient
        function onFinished(requestId, ok, statusCode, body, retryAfterSec) {
            if (requestId !== "ambient_aurora") return;
            if (!ok || !body) {
                // Retain last valid Kp for up to 3 hours, otherwise reset quietly
                if (root._lastValidMs > 0 && (Date.now() - root._lastValidMs) > 3 * 3600 * 1000) {
                    root.currentKp = 0.0;
                }
                root.markFailure(statusCode, retryAfterSec, "");
                return;
            }
            try {
                var rows = JSON.parse(body);
                if (!Array.isArray(rows) || rows.length === 0) {
                    root.markFailure(statusCode, retryAfterSec, "Invalid Kp payload");
                    return;
                }
                for (var i = rows.length - 1; i >= 0; i--) {
                    var row = rows[i];
                    var val = NaN;
                    var tag = "";
                    if (Array.isArray(row) && row.length >= 2) {
                        val = parseFloat(row[1]);
                        tag = String(row[0] || "");
                    } else if (row && typeof row === "object") {
                        if (row.Kp !== undefined) val = Number(row.Kp);
                        else if (row.kp_index !== undefined) val = Number(row.kp_index);
                        else if (row.estimated_kp !== undefined) val = Number(row.estimated_kp);
                        tag = String(row.time_tag || "");
                    }
                    if (isFinite(val) && val >= 0.0 && val <= 9.0) {
                        root.currentKp = val;
                        root.kpTimeTag = tag;
                        root._lastValidMs = Date.now();
                        var mood = val >= root.kpThreshold ? "Aurora active!" : (val >= 4.0 ? "Unsettled" : "Quiet");
                        root.markSuccess("Kp " + val.toFixed(1) + " · " + mood, false);
                        return;
                    }
                }
                root.markFailure(statusCode, retryAfterSec, "No numeric Kp found");
            } catch (e) {
                root.markFailure(statusCode, retryAfterSec, "Kp parse error");
            }
        }
    }

    function simulate(kpVal) {
        var v = (kpVal !== undefined && isFinite(Number(kpVal))) ? Number(kpVal) : 6.7;
        root.currentKp = Math.max(0.0, Math.min(9.0, v));
        root.kpTimeTag = "Simulated";
        root._lastValidMs = Date.now();
        root.previewMode = true;
        root.statusText = "Preview Kp " + root.currentKp.toFixed(1);
    }

    function refreshNow() {
        if (root.enabled) root.triggerNow();
    }
}
