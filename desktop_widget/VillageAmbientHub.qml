import QtQuick

// Single facade owning the shared transport adapter and all 6 optional ambient/live integrations.
// All 6 default to disabled (zero timers, zero network traffic until opted in).
// Secrets (Twitch/YouTube keys) are NEVER included in serializeConfig().
Item {
    id: root

    property bool simRunning: true
    property bool ecoActive: false
    property var weatherService: null

    property alias httpClient: httpClient
    property alias aurora: auroraSvc
    property alias onThisDay: onThisDaySvc
    property alias skyTraffic: skyTrafficSvc
    property alias market: marketSvc
    property alias liveCheck: liveSvc
    property alias dadJokes: dadJokeSvc

    readonly property int activeCount:
        (auroraSvc.enabled ? 1 : 0) +
        (onThisDaySvc.enabled ? 1 : 0) +
        (skyTrafficSvc.enabled ? 1 : 0) +
        (marketSvc.enabled ? 1 : 0) +
        (liveSvc.enabled ? 1 : 0) +
        (dadJokeSvc.enabled ? 1 : 0)

    signal configChanged()

    VillageHttpClient { id: httpClient }

    VillageAuroraService {
        id: auroraSvc
        httpClient: httpClient
        simRunning: root.simRunning
        ecoActive: root.ecoActive
        onEnabledChanged: root.configChanged()
        onKpThresholdChanged: root.configChanged()
        onPreviewModeChanged: root.configChanged()
    }

    VillageOnThisDayService {
        id: onThisDaySvc
        httpClient: httpClient
        simRunning: root.simRunning
        ecoActive: root.ecoActive
        onEnabledChanged: root.configChanged()
        onGossipWeightChanged: root.configChanged()
    }

    VillageSkyTrafficService {
        id: skyTrafficSvc
        httpClient: httpClient
        simRunning: root.simRunning
        ecoActive: root.ecoActive
        weatherService: root.weatherService
        onEnabledChanged: root.configChanged()
        onIssEnabledChanged: root.configChanged()
        onAircraftEnabledChanged: root.configChanged()
        onIssRadiusKmChanged: root.configChanged()
    }

    VillageMarketService {
        id: marketSvc
        httpClient: httpClient
        simRunning: root.simRunning
        ecoActive: root.ecoActive
        onEnabledChanged: root.configChanged()
        onShowBadgeChanged: root.configChanged()
        onFxBaseChanged: root.configChanged()
        onFxPairsChanged: root.configChanged()
        onCryptoIdsChanged: root.configChanged()
        onAlertPctChanged: root.configChanged()
    }

    VillageLiveStreamService {
        id: liveSvc
        httpClient: httpClient
        simRunning: root.simRunning
        ecoActive: root.ecoActive
        onEnabledChanged: root.configChanged()
        onTwitchChannelsChanged: root.configChanged()
        onYoutubeChannelIdsChanged: root.configChanged()
    }

    VillageDadJokeService {
        id: dadJokeSvc
        httpClient: httpClient
        simRunning: root.simRunning
        ecoActive: root.ecoActive
        onEnabledChanged: root.configChanged()
        onCooldownMinChanged: root.configChanged()
        onSafeModeChanged: root.configChanged()
    }

    function serializeConfig() {
        return {
            aurora: {
                enabled: !!auroraSvc.enabled,
                kpThreshold: Number(auroraSvc.kpThreshold),
                preview: !!auroraSvc.previewMode
            },
            onThisDay: {
                enabled: !!onThisDaySvc.enabled,
                weight: Number(onThisDaySvc.gossipWeight)
            },
            skyTraffic: {
                enabled: !!skyTrafficSvc.enabled,
                issEnabled: !!skyTrafficSvc.issEnabled,
                aircraftEnabled: !!skyTrafficSvc.aircraftEnabled,
                issRadiusKm: Number(skyTrafficSvc.issRadiusKm)
            },
            market: {
                enabled: !!marketSvc.enabled,
                showBadge: !!marketSvc.showBadge,
                fxBase: String(marketSvc.fxBase || "USD"),
                fxPairs: marketSvc.fxPairs ? marketSvc.fxPairs.slice() : ["EUR", "GBP"],
                cryptoIds: marketSvc.cryptoIds ? marketSvc.cryptoIds.slice() : ["bitcoin", "ethereum"],
                alertPct: Number(marketSvc.alertPct)
            },
            liveCheck: {
                enabled: !!liveSvc.enabled,
                twitchChannels: String(liveSvc.twitchChannels || ""),
                youtubeChannelIds: String(liveSvc.youtubeChannelIds || "")
            },
            dadJokes: {
                enabled: !!dadJokeSvc.enabled,
                cooldownMin: Number(dadJokeSvc.cooldownMin),
                safeMode: !!dadJokeSvc.safeMode
            }
        };
    }

    function applyConfig(cfg) {
        if (!cfg || typeof cfg !== "object") return;
        if (cfg.aurora && typeof cfg.aurora === "object") {
            if (cfg.aurora.kpThreshold !== undefined && isFinite(Number(cfg.aurora.kpThreshold)))
                auroraSvc.kpThreshold = Math.max(3.0, Math.min(7.0, Number(cfg.aurora.kpThreshold)));
            if (cfg.aurora.preview !== undefined) auroraSvc.previewMode = !!cfg.aurora.preview;
            if (cfg.aurora.enabled !== undefined) auroraSvc.enabled = !!cfg.aurora.enabled;
        }
        if (cfg.onThisDay && typeof cfg.onThisDay === "object") {
            if (cfg.onThisDay.weight !== undefined && isFinite(Number(cfg.onThisDay.weight)))
                onThisDaySvc.gossipWeight = Math.max(0.0, Math.min(0.5, Number(cfg.onThisDay.weight)));
            if (cfg.onThisDay.enabled !== undefined) onThisDaySvc.enabled = !!cfg.onThisDay.enabled;
        }
        if (cfg.skyTraffic && typeof cfg.skyTraffic === "object") {
            if (cfg.skyTraffic.issEnabled !== undefined) skyTrafficSvc.issEnabled = !!cfg.skyTraffic.issEnabled;
            if (cfg.skyTraffic.aircraftEnabled !== undefined) skyTrafficSvc.aircraftEnabled = !!cfg.skyTraffic.aircraftEnabled;
            if (cfg.skyTraffic.issRadiusKm !== undefined && isFinite(Number(cfg.skyTraffic.issRadiusKm)))
                skyTrafficSvc.issRadiusKm = Math.max(400, Math.min(2500, Number(cfg.skyTraffic.issRadiusKm)));
            if (cfg.skyTraffic.enabled !== undefined) skyTrafficSvc.enabled = !!cfg.skyTraffic.enabled;
        }
        if (cfg.market && typeof cfg.market === "object") {
            if (cfg.market.showBadge !== undefined) marketSvc.showBadge = !!cfg.market.showBadge;
            if (marketSvc.supportedCurrencies.indexOf(String(cfg.market.fxBase || "")) >= 0)
                marketSvc.fxBase = cfg.market.fxBase;
            if (Array.isArray(cfg.market.fxPairs)) marketSvc.fxPairs = cfg.market.fxPairs.slice();
            if (Array.isArray(cfg.market.cryptoIds)) marketSvc.cryptoIds = cfg.market.cryptoIds.slice();
            if (cfg.market.alertPct !== undefined && isFinite(Number(cfg.market.alertPct)))
                marketSvc.alertPct = Math.max(1.0, Math.min(25.0, Number(cfg.market.alertPct)));
            if (cfg.market.enabled !== undefined) marketSvc.enabled = !!cfg.market.enabled;
        }
        if (cfg.liveCheck && typeof cfg.liveCheck === "object") {
            if (typeof cfg.liveCheck.twitchChannels === "string") liveSvc.twitchChannels = cfg.liveCheck.twitchChannels;
            if (typeof cfg.liveCheck.youtubeChannelIds === "string") liveSvc.youtubeChannelIds = cfg.liveCheck.youtubeChannelIds;
            if (cfg.liveCheck.enabled !== undefined) liveSvc.enabled = !!cfg.liveCheck.enabled;
        }
        if (cfg.dadJokes && typeof cfg.dadJokes === "object") {
            if (cfg.dadJokes.cooldownMin !== undefined && isFinite(Number(cfg.dadJokes.cooldownMin)))
                dadJokeSvc.cooldownMin = Math.max(5, Math.min(60, Number(cfg.dadJokes.cooldownMin)));
            if (cfg.dadJokes.safeMode !== undefined) dadJokeSvc.safeMode = !!cfg.dadJokes.safeMode;
            if (cfg.dadJokes.enabled !== undefined) dadJokeSvc.enabled = !!cfg.dadJokes.enabled;
        }
    }

    function refreshAllEnabled() {
        if (auroraSvc.enabled) auroraSvc.refreshNow();
        if (onThisDaySvc.enabled) onThisDaySvc.refreshNow();
        if (skyTrafficSvc.enabled) skyTrafficSvc.refreshNow();
        if (marketSvc.enabled) marketSvc.refreshNow();
        if (liveSvc.enabled) liveSvc.refreshNow();
    }
}
