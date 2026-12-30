import QtQuick

// Merchant Guild Market Ticker service: Frankfurter (ECB FX) + CoinGecko (crypto) — both keyless.
AmbientPollBase {
    id: root

    baseIntervalMs: 10 * 60 * 1000 // crypto cadence; FX runs on its own 60-minute timer
    maxBackoffMs: 60 * 60 * 1000

    property bool showBadge: true
    property string fxBase: "USD"
    property var fxPairs: ["EUR", "GBP"]
    property var cryptoIds: ["bitcoin", "ethereum"]
    property real alertPct: 5.0

    property var _fxEntries: []
    property var _cryptoEntries: []
    property var entries: []
    property var _lastAlertMsBySym: ({})

    readonly property var supportedCurrencies: ["USD", "EUR", "GBP", "PLN", "CHF", "JPY", "CAD", "AUD", "SEK", "NOK", "CZK"]
    readonly property var supportedCryptos: [
        { id: "bitcoin",  sym: "BTC" },
        { id: "ethereum", sym: "ETH" },
        { id: "solana",   sym: "SOL" },
        { id: "cardano",  sym: "ADA" },
        { id: "dogecoin", sym: "DOGE" }
    ]

    readonly property var _currencySymbols: ({
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "PLN": "zł",
        "CHF": "CHF ",
        "JPY": "¥",
        "CAD": "C$",
        "AUD": "A$",
        "SEK": "kr",
        "NOK": "kr",
        "CZK": "Kč"
    })

    readonly property var _cryptoMeta: ({
        "bitcoin":  { sym: "BTC", name: "Bitcoin" },
        "ethereum": { sym: "ETH", name: "Ethereum" },
        "solana":   { sym: "SOL", name: "Solana" },
        "cardano":  { sym: "ADA", name: "Cardano" },
        "dogecoin": { sym: "DOGE", name: "Dogecoin" }
    })

    function _isSupportedCurrency(code) {
        return root.supportedCurrencies.indexOf(String(code || "")) >= 0;
    }

    function setFxBase(code) {
        var c = String(code || "").toUpperCase();
        if (!root._isSupportedCurrency(c) || c === root.fxBase) return;
        root.fxBase = c;
        // Drop the new base from target pairs if it was selected there
        var nextPairs = [];
        for (var i = 0; i < (root.fxPairs || []).length; i++) {
            var p = String(root.fxPairs[i]);
            if (p !== c && root._isSupportedCurrency(p)) nextPairs.push(p);
        }
        root.fxPairs = nextPairs;
        if (root.enabled) root.refreshNow();
    }

    function toggleFxTarget(code) {
        var c = String(code || "").toUpperCase();
        if (!root._isSupportedCurrency(c) || c === root.fxBase) return;
        var nextPairs = [];
        var found = false;
        for (var i = 0; i < (root.fxPairs || []).length; i++) {
            var p = String(root.fxPairs[i]);
            if (p === c) {
                found = true;
            } else if (root._isSupportedCurrency(p) && p !== root.fxBase) {
                nextPairs.push(p);
            }
        }
        if (!found) nextPairs.push(c);
        root.fxPairs = nextPairs;
        if (root.enabled) root._pollFx();
    }

    function toggleCrypto(id) {
        var cid = String(id || "").toLowerCase();
        if (!root._cryptoMeta[cid]) return;
        var nextIds = [];
        var found = false;
        for (var i = 0; i < (root.cryptoIds || []).length; i++) {
            var cur = String(root.cryptoIds[i]);
            if (cur === cid) {
                found = true;
            } else if (root._cryptoMeta[cur]) {
                nextIds.push(cur);
            }
        }
        if (!found) nextIds.push(cid);
        root.cryptoIds = nextIds;
        if (root.enabled) root._pollCrypto();
    }

    readonly property string badgeSummary: {
        if (!root.entries || root.entries.length === 0) return "Guild";
        var parts = [];
        for (var i = 0; i < Math.min(2, root.entries.length); i++) {
            var e = root.entries[i];
            parts.push(e.symbol + " " + e.priceStr);
        }
        return parts.join(" · ");
    }

    signal notableMove(var entry)

    function _rebuildEntries() {
        var out = [];
        for (var i = 0; i < root._fxEntries.length; i++) out.push(root._fxEntries[i]);
        for (var j = 0; j < root._cryptoEntries.length; j++) out.push(root._cryptoEntries[j]);
        root.entries = out;
    }

    function _checkAlert(entry) {
        if (!entry || !isFinite(entry.changePct)) return;
        if (Math.abs(entry.changePct) < root.alertPct) return;
        var nowMs = Date.now();
        var prev = root._lastAlertMsBySym[entry.symbol] || 0;
        if ((nowMs - prev) < 2 * 60 * 60 * 1000) return;
        root._lastAlertMsBySym[entry.symbol] = nowMs;
        root.notableMove(entry);
    }

    function _fmtPrice(kind, val) {
        if (!isFinite(val)) return "—";
        if (kind === "fx") {
            if (val >= 10) return val.toFixed(2);
            if (val >= 1) return val.toFixed(3);
            return val.toFixed(4);
        }
        var sym = root._currencySymbols[root.fxBase] || (root.fxBase + " ");
        var suffix = (root.fxBase === "PLN" || root.fxBase === "CZK" || root.fxBase === "SEK" || root.fxBase === "NOK");
        var numStr;
        if (val >= 10000) numStr = (val / 1000.0).toFixed(1) + "k";
        else if (val >= 100) numStr = val.toFixed(0);
        else if (val >= 1) numStr = val.toFixed(2);
        else numStr = val.toFixed(4);
        return suffix ? (numStr + " " + sym) : (sym + numStr);
    }

    function _fmtChange(pct) {
        if (!isFinite(pct)) return "0.0%";
        return (pct >= 0 ? "▲" : "▼") + Math.abs(pct).toFixed(1) + "%";
    }

    function _pollFx() {
        if (!root.enabled || !root.httpClient) return;
        var base = root._isSupportedCurrency(root.fxBase) ? root.fxBase : "USD";
        var targets = [];
        for (var i = 0; i < (root.fxPairs || []).length; i++) {
            var p = String(root.fxPairs[i]);
            if (root._isSupportedCurrency(p) && p !== base) targets.push(p);
        }
        if (targets.length === 0) {
            root._fxEntries = [];
            root._rebuildEntries();
            return;
        }
        var d = new Date(Date.now() - 5 * 86400 * 1000);
        var mm = d.getMonth() + 1;
        var dd = d.getDate();
        var startDate = d.getFullYear() + "-" + (mm < 10 ? "0" : "") + mm + "-" + (dd < 10 ? "0" : "") + dd;
        var url = "https://api.frankfurter.app/" + startDate + "..?from=" + base + "&to=" + targets.join(",");
        root.httpClient.get("ambient_market_fx", url, {});
    }

    function _pollCrypto() {
        if (!root.enabled || !root.httpClient) return;
        var ids = [];
        for (var i = 0; i < (root.cryptoIds || []).length; i++) {
            var id = String(root.cryptoIds[i]);
            if (root._cryptoMeta[id]) ids.push(id);
        }
        if (ids.length === 0) {
            root._cryptoEntries = [];
            root._rebuildEntries();
            return;
        }
        var vs = String(root.fxBase || "USD").toLowerCase();
        var url = "https://api.coingecko.com/api/v3/simple/price?ids=" + ids.join(",")
                + "&vs_currencies=" + vs + "&include_24hr_change=true";
        root.httpClient.get("ambient_market_crypto", url, {});
    }

    onPollRequested: {
        _pollCrypto();
    }

    onEnabledChanged: {
        if (enabled) {
            if (root.simRunning) {
                fxTimer.restart();
                Qt.callLater(root._pollFx);
            }
        } else {
            fxTimer.stop();
        }
    }

    Timer {
        id: fxTimer
        interval: 60 * 60 * 1000
        running: root.enabled && root.simRunning
        repeat: true
        onTriggered: root._pollFx()
    }

    Connections {
        target: root.httpClient
        function onFinished(requestId, ok, statusCode, body, retryAfterSec) {
            if (requestId === "ambient_market_fx") {
                if (!ok || !body) {
                    if (!root.cryptoIds || root.cryptoIds.length === 0) {
                        root.markFailure(statusCode, retryAfterSec, "FX offline · cached");
                    }
                    return;
                }
                try {
                    var obj = JSON.parse(body);
                    var rates = obj && obj.rates ? obj.rates : null;
                    if (!rates) return;
                    var dates = Object.keys(rates).sort();
                    if (dates.length === 0) return;
                    var latest = rates[dates[dates.length - 1]] || {};
                    var prev = dates.length >= 2 ? (rates[dates[dates.length - 2]] || {}) : {};
                    var list = [];
                    var base = root.fxBase || "USD";
                    for (var sym in latest) {
                        var cur = Number(latest[sym]);
                        var pVal = Number(prev[sym]);
                        var chg = (isFinite(pVal) && pVal > 0) ? (((cur - pVal) / pVal) * 100.0) : 0.0;
                        var entry = {
                            symbol: base + "/" + sym,
                            name: sym + " Exchange",
                            kind: "fx",
                            price: cur,
                            priceStr: root._fmtPrice("fx", cur),
                            changePct: chg,
                            changeStr: root._fmtChange(chg),
                            isUp: chg >= 0
                        };
                        list.push(entry);
                        root._checkAlert(entry);
                    }
                    root._fxEntries = list;
                    root._rebuildEntries();
                    root.lastUpdated = Qt.formatTime(new Date(), "hh:mm");
                    if (!root.cryptoIds || root.cryptoIds.length === 0) {
                        root.markSuccess(root.entries.length + " guild FX rates live", false);
                    }
                } catch (e) {
                    console.warn("VillageMarketService: failed to parse FX response:", e);
                }
            } else if (requestId === "ambient_market_crypto") {
                if (!ok || !body) {
                    root.markFailure(statusCode, retryAfterSec, statusCode === 429 ? "CoinGecko throttled · cached" : "Market offline · cached");
                    return;
                }
                try {
                    var cObj = JSON.parse(body);
                    var vs = String(root.fxBase || "USD").toLowerCase();
                    var cList = [];
                    for (var i = 0; i < (root.cryptoIds || []).length; i++) {
                        var cid = String(root.cryptoIds[i]);
                        var meta = root._cryptoMeta[cid];
                        var row = cObj && cObj[cid];
                        if (!meta || !row || row[vs] === undefined) continue;
                        var p = Number(row[vs]);
                        var cPct = Number(row[vs + "_24h_change"]);
                        if (!isFinite(cPct)) cPct = 0.0;
                        var cEntry = {
                            symbol: meta.sym,
                            name: meta.name,
                            kind: "crypto",
                            price: p,
                            priceStr: root._fmtPrice("crypto", p),
                            changePct: cPct,
                            changeStr: root._fmtChange(cPct),
                            isUp: cPct >= 0
                        };
                        cList.push(cEntry);
                        root._checkAlert(cEntry);
                    }
                    root._cryptoEntries = cList;
                    root._rebuildEntries();
                    root.markSuccess(root.entries.length + " guild rates live", false);
                } catch (e) {
                    root.markFailure(statusCode, retryAfterSec, "Market parse error");
                }
            }
        }
    }

    function simulateSwing() {
        var sample = {
            symbol: "BTC",
            name: "Bitcoin",
            kind: "crypto",
            price: 94250,
            priceStr: root._fmtPrice("crypto", 94250),
            changePct: 6.4,
            changeStr: "▲6.4%",
            isUp: true
        };
        if (root.entries.length === 0) {
            root._cryptoEntries = [sample];
            root._rebuildEntries();
        }
        root.notableMove(sample);
    }

    function refreshNow() {
        if (!root.enabled) return;
        _pollFx();
        _pollCrypto();
    }
}
