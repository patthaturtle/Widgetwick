import QtQuick

// Overhead Sky Traffic service: ISS (WhereTheISS.at) & Nearby Aircraft (OpenSky Network).
// Privacy guardrail: User coordinates are NEVER read or transmitted unless `enabled && aircraftEnabled`.
// WhereTheISS.at receives zero location data — distance is computed locally via Haversine.
AmbientPollBase {
    id: root

    baseIntervalMs: 60 * 1000 // ISS poll interval; OpenSky runs on its own 5-minute timer
    maxBackoffMs: 60 * 60 * 1000

    property var weatherService: null
    property bool issEnabled: true
    property bool aircraftEnabled: false
    property real issRadiusKm: 1200

    property string issStatus: "Off"
    property string aircraftStatus: "Off"
    property real lastIssDistKm: -1
    property real _lastIssPassMs: 0
    property real _lastAircraftMs: 0
    property int _aircraftBackoffLevel: 0
    property int _aircraftRetryMs: 0
    property string _routeLookupCallsign: ""
    property var _routeCache: ({})
    readonly property int _aircraftIntervalMs: Math.min(60 * 60 * 1000, Math.max(root._aircraftRetryMs, (root.ecoActive ? 10 * 60 * 1000 : 5 * 60 * 1000) * Math.pow(2, Math.max(0, _aircraftBackoffLevel - 1))))

    signal issPassDetected(var info)
    signal aircraftDetected(var info)
    signal routeResolved(string callsign, var routeInfo)

    function _toRad(deg) { return deg * Math.PI / 180.0; }

    function _haversineKm(lat1, lon1, lat2, lon2) {
        var R = 6371.0;
        var dLat = _toRad(lat2 - lat1);
        var dLon = _toRad(lon2 - lon1);
        var a = Math.sin(dLat * 0.5) * Math.sin(dLat * 0.5)
              + Math.cos(_toRad(lat1)) * Math.cos(_toRad(lat2))
              * Math.sin(dLon * 0.5) * Math.sin(dLon * 0.5);
        return R * 2.0 * Math.atan2(Math.sqrt(a), Math.sqrt(Math.max(0.0, 1.0 - a)));
    }

    function _updateSummary() {
        var parts = [];
        if (root.issEnabled) parts.push("ISS: " + root.issStatus);
        if (root.aircraftEnabled) parts.push("Air: " + root.aircraftStatus);
        root.statusText = parts.length > 0 ? parts.join(" · ") : "Enable ISS or Airship";
    }

    function _pollIss() {
        if (!root.enabled || !root.issEnabled || !root.httpClient) return;
        root.httpClient.get("ambient_sky_iss", "https://api.wheretheiss.at/v1/satellites/25544", {});
    }

    function _pollAircraft() {
        if (!root.enabled || !root.aircraftEnabled || !root.httpClient || !root.weatherService) return;
        // Round to 1 decimal place (~11 km privacy quantization)
        var lat = Math.round(Number(root.weatherService.latitude) * 10.0) / 10.0;
        var lon = Math.round(Number(root.weatherService.longitude) * 10.0) / 10.0;
        if (!isFinite(lat) || !isFinite(lon)) return;
        var lamin = Math.max(-90, lat - 0.25).toFixed(2);
        var lamax = Math.min(90, lat + 0.25).toFixed(2);
        var lomin = Math.max(-180, lon - 0.25).toFixed(2);
        var lomax = Math.min(180, lon + 0.25).toFixed(2);
        var url = "https://opensky-network.org/api/states/all?lamin=" + lamin + "&lomin=" + lomin
                + "&lamax=" + lamax + "&lomax=" + lomax;
        root.httpClient.get("ambient_sky_air", url, {});
    }

    onPollRequested: {
        _pollIss();
    }

    onEnabledChanged: {
        if (!enabled) {
            aircraftTimer.stop();
            root.issStatus = "Off";
            root.aircraftStatus = "Off";
            root._aircraftBackoffLevel = 0;
            root._aircraftRetryMs = 0;
        } else {
            if (root.issEnabled) root.issStatus = "Tracking...";
            if (root.aircraftEnabled) {
                root.aircraftStatus = "Scanning...";
                if (root.simRunning) Qt.callLater(root._pollAircraft);
            }
            root._updateSummary();
        }
    }

    onAircraftEnabledChanged: {
        if (root.enabled && root.aircraftEnabled) {
            root._aircraftBackoffLevel = 0;
            root._aircraftRetryMs = 0;
            root.aircraftStatus = "Scanning...";
            if (root.simRunning) Qt.callLater(root._pollAircraft);
        } else if (!root.aircraftEnabled) {
            aircraftTimer.stop();
            root.aircraftStatus = "Off";
        }
        root._updateSummary();
    }

    onIssEnabledChanged: {
        if (root.enabled && root.issEnabled) {
            root.issStatus = "Tracking...";
            if (root.simRunning) Qt.callLater(root._pollIss);
        } else if (!root.issEnabled) {
            root.issStatus = "Off";
        }
        root._updateSummary();
    }

    Timer {
        id: aircraftTimer
        interval: root._aircraftIntervalMs
        running: root.enabled && root.aircraftEnabled && root.simRunning
        repeat: true
        onTriggered: root._pollAircraft()
    }

    Connections {
        target: root.httpClient
        function onFinished(requestId, ok, statusCode, body, retryAfterSec) {
            if (requestId === "ambient_sky_iss") {
                if (!ok || !body) {
                    root.issStatus = "Offline";
                    root.markFailure(statusCode, retryAfterSec, "ISS: Offline");
                    root._updateSummary();
                    return;
                }
                try {
                    var d = JSON.parse(body);
                    var slat = Number(d.latitude);
                    var slon = Number(d.longitude);
                    if (!isFinite(slat) || !isFinite(slon)) return;
                    var ulat = (root.weatherService && isFinite(Number(root.weatherService.latitude))) ? Number(root.weatherService.latitude) : 52.52;
                    var ulon = (root.weatherService && isFinite(Number(root.weatherService.longitude))) ? Number(root.weatherService.longitude) : 13.41;
                    var distKm = root._haversineKm(ulat, ulon, slat, slon);
                    root.lastIssDistKm = Math.round(distKm);
                    var altKm = Math.round(Number(d.altitude) || 420);
                    var velKmh = Math.round(Number(d.velocity) || 27600);
                    root.issStatus = Math.round(distKm) + " km away";
                    root.lastUpdated = Qt.formatTime(new Date(), "hh:mm");
                    root.markSuccess("", false);
                    root._updateSummary();

                    var nowMs = Date.now();
                    if (distKm <= root.issRadiusKm && (nowMs - root._lastIssPassMs) > 15 * 60 * 1000) {
                        root._lastIssPassMs = nowMs;
                        root.issPassDetected({
                            altKm: altKm,
                            velKmh: velKmh,
                            distKm: Math.round(distKm),
                            direction: slon >= ulon ? 1 : -1,
                            label: "ISS · " + altKm + " km · " + Math.round(velKmh).toLocaleString() + " km/h"
                        });
                    }
                } catch (e) {
                    root.issStatus = "Parse err";
                    root._updateSummary();
                }
            } else if (requestId === "ambient_sky_air") {
                if (!ok || !body) {
                    root._aircraftBackoffLevel = Math.min(4, root._aircraftBackoffLevel + 1);
                    var hdrMs = (retryAfterSec && retryAfterSec > 0) ? (retryAfterSec * 1000) : 0;
                    root._aircraftRetryMs = Math.min(60 * 60 * 1000, hdrMs);
                    var retryMin = Math.max(1, Math.round(root._aircraftIntervalMs / 60000));
                    root.aircraftStatus = (statusCode === 429) ? ("429 · " + retryMin + "m") : ("Offline · " + retryMin + "m");
                    root._updateSummary();
                    return;
                }
                root._aircraftBackoffLevel = 0;
                root._aircraftRetryMs = 0;
                try {
                    var obj = JSON.parse(body);
                    var states = (obj && Array.isArray(obj.states)) ? obj.states : [];
                    var best = null;
                    for (var i = 0; i < states.length; i++) {
                        var st = states[i];
                        if (!Array.isArray(st) || st.length < 11) continue;
                        if (st[8] === true) continue; // on_ground
                        var altM = Number(st[7]);
                        if (!isFinite(altM) || altM < 500) continue;
                        best = st;
                        break;
                    }
                    if (best) {
                        var cs = String(best[1] || "Skyship").trim();
                        if (cs.length === 0) cs = "Airship";
                        var originCountry = String(best[2] || "").trim();
                        var track = Number(best[10]) || 90;
                        var dir = (track >= 0 && track <= 180) ? 1 : -1;
                        var altRounded = Math.round(Number(best[7]) || 9000);
                        root.aircraftStatus = cs + " (" + altRounded + "m)";
                        var nowA = Date.now();
                        if ((nowA - root._lastAircraftMs) > 60 * 1000) {
                            root._lastAircraftMs = nowA;
                            root.aircraftDetected({
                                callsign: cs,
                                originCountry: originCountry,
                                altM: altRounded,
                                trackDeg: track,
                                direction: dir,
                                label: cs + " · " + altRounded + " m"
                            });
                        }
                    } else {
                        root.aircraftStatus = "Clear skies";
                    }
                    root.lastUpdated = Qt.formatTime(new Date(), "hh:mm");
                    root._updateSummary();
                } catch (e) {
                    root.aircraftStatus = "Parse err";
                    root._updateSummary();
                }
            } else if (requestId === "ambient_sky_route") {
                var key = root._routeLookupCallsign;
                root._routeLookupCallsign = "";
                if (!key) return;
                if (!ok || !body) {
                    var failInfo = { found: false, error: statusCode === 404 ? "Route unavailable" : "Route lookup offline" };
                    root._storeRouteCache(key, failInfo);
                    root.routeResolved(key, failInfo);
                    return;
                }
                try {
                    var rObj = JSON.parse(body);
                    var fr = rObj && rObj.response ? rObj.response.flightroute : null;
                    var orig = fr && fr.origin ? fr.origin : null;
                    var dest = fr && fr.destination ? fr.destination : null;
                    if (orig && dest) {
                        var routeInfo = {
                            found: true,
                            callsignIata: String(fr.callsign_iata || "").trim(),
                            airline: (fr.airline && fr.airline.name) ? String(fr.airline.name).trim() : "",
                            originCode: String(orig.iata_code || orig.icao_code || "?").trim(),
                            originCity: String(orig.municipality || orig.name || "").trim(),
                            originCountry: String(orig.country_iso_name || orig.country_name || "").trim(),
                            destCode: String(dest.iata_code || dest.icao_code || "?").trim(),
                            destCity: String(dest.municipality || dest.name || "").trim(),
                            destCountry: String(dest.country_iso_name || dest.country_name || "").trim()
                        };
                        root._storeRouteCache(key, routeInfo);
                        root.routeResolved(key, routeInfo);
                    } else {
                        var emptyInfo = { found: false, error: "Route unavailable" };
                        root._storeRouteCache(key, emptyInfo);
                        root.routeResolved(key, emptyInfo);
                    }
                } catch (e) {
                    var parseErr = { found: false, error: "Route unavailable" };
                    root.routeResolved(key, parseErr);
                }
            }
        }
    }

    function _storeRouteCache(key, info) {
        var next = Object.assign({}, root._routeCache);
        var keys = Object.keys(next);
        if (keys.length >= 24) {
            delete next[keys[0]];
        }
        next[key] = info;
        root._routeCache = next;
    }

    function lookupRoute(callsign) {
        var cs = String(callsign || "").trim().toUpperCase().replace(/[^A-Z0-9]/g, "");
        if (!cs || cs === "AIRSHIP" || cs === "SKYSHIP") {
            root.routeResolved(cs, { found: false, error: "No callsign broadcast" });
            return;
        }
        if (root._routeCache && root._routeCache[cs]) {
            root.routeResolved(cs, root._routeCache[cs]);
            return;
        }
        if (!root.httpClient) {
            root.routeResolved(cs, { found: false, error: "Route lookup offline" });
            return;
        }
        root._routeLookupCallsign = cs;
        root.httpClient.get("ambient_sky_route", "https://api.adsbdb.com/v0/callsign/" + encodeURIComponent(cs), {});
    }

    function simulateIss() {
        root.issPassDetected({
            altKm: 420,
            velKmh: 27600,
            distKm: 310,
            direction: 1,
            label: "ISS · 420 km · 27,600 km/h"
        });
    }

    function simulateAirship() {
        root.aircraftDetected({
            callsign: "WCK-42",
            originCountry: "The Realm",
            altM: 9400,
            trackDeg: 85,
            direction: Math.random() < 0.5 ? 1 : -1,
            label: "Merchant Airship · WCK-42",
            isSimulated: true,
            route: {
                found: true,
                callsignIata: "WCK-42",
                airline: "Merchant Guild (Sample)",
                originCode: "HGM",
                originCity: "Highmere",
                originCountry: "",
                destCode: "DSK",
                destCity: "Duskhollow",
                destCountry: ""
            }
        });
    }

    function refreshNow() {
        if (!root.enabled) return;
        _pollIss();
        _pollAircraft();
    }
}
