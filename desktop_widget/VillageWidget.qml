pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import QtQuick.Effects
import Quickshell
import Quickshell.Io
import stage as Stage
import ".."
import "../Singletons"
import Ryoku.Ui.Singletons
import "VillageConfig.js" as Config

Item {
    id: root

    property string style: "glass" // glass | card
    property real s: 1.0
    property bool active: true
    property real underL: Scheme.wallLstar
    property string inkColorA: ""
    property Item wallpaperSource: null
    property rect wallpaperRect: Qt.rect(0, 0, 0, 0)
    property bool isWindowed: false
    property bool showRoofs: false
    property bool showMineInterior: false
    property bool showBubbles: true
    property var hiddenVillagersByRealm: ({})
    property real hudScale: 1.0
    property real hudTransparency: 0.0
    property real bubbleScale: 1.0
    property real bubbleTransparency: 0.10
    property real newsChance: 0.35
    property string graphicsMode: "auto" // "auto" | "eco" | "normal" | "ultra"
    readonly property bool isPluggedIn: !powerSvc || powerSvc.isPlugged
    readonly property string graphicsTier: {
        if (root.graphicsMode === "eco") return "eco";
        if (root.graphicsMode === "normal") return "normal";
        if (root.graphicsMode === "ultra") return root.isPluggedIn ? "ultra" : "normal";
        // "auto": plugged in -> normal, on battery -> eco (never auto-enable ultra on battery)
        return root.isPluggedIn ? "normal" : "eco";
    }
    readonly property bool ecoActive: root.graphicsTier === "eco"
    readonly property bool ultraActive: root.graphicsTier === "ultra"
    readonly property bool ultraBatteryFallback: root.graphicsMode === "ultra" && !root.isPluggedIn
    property bool cameraBarCollapsed: false
    property bool realmBarCollapsed: false
    property bool possessVagrant: false
    property string artPalette: "glade" // "glade" | "sunlit"
    property string currentVillage: "main" // "main" | "elven" | "undercanopy" | "duskhollow" | "kragdur" | "vilewick" | "mrglmire"
    property bool openRealmInAllView: false
    property bool _stateLoaded: false
    property bool externalWindowHost: false
    property var externalWinHost: null
    property alias cardViewportHost: cardHost
    property alias gamesService: gamesSvc
    property alias weatherService: weatherSvc
    property alias powerService: powerSvc
    property alias newsService: newsSvc
    property alias travelService: travelSvc
    property alias pcHealthService: pcHealthSvc
    property alias ambientHub: ambientHub

    readonly property var _activeWinHost: (root.externalWindowHost && root.externalWinHost) ? root.externalWinHost : winHost

    readonly property var realmMeta: Config.getRealm(root.currentVillage)
    readonly property string _kbOwnerId: ((QsWindow.window as QsWindow)?.screen?.name ?? "") + "|village-possess"

    function _claimDesktopKb() {
        if (!root.isWindowed && root._kbOwnerId.indexOf("|") > 0) {
            Stage.GlobalStates.widgetTypingOwner = root._kbOwnerId;
        }
    }

    function _releaseDesktopKb() {
        if (Stage.GlobalStates.widgetTypingOwner === root._kbOwnerId) {
            Stage.GlobalStates.widgetTypingOwner = "";
        }
    }

    onIsWindowedChanged: {
        if (root._stateLoaded) {
            root.openRealmInAllView = root.isWindowed;
            root.scheduleSaveState();
        }
        if (root.possessVagrant) {
            if (root.isWindowed) {
                root._releaseDesktopKb();
                Qt.callLater(function() { if (root._activeWinHost && root._activeWinHost.activeScene) root._activeWinHost.activeScene.forceActiveFocus(); });
            } else {
                root._claimDesktopKb();
                Qt.callLater(function() { if (cardHost.activeScene) cardHost.activeScene.forceActiveFocus(); });
            }
        }
    }

    onShowRoofsChanged: root.scheduleSaveState()
    onShowMineInteriorChanged: root.scheduleSaveState()
    onShowBubblesChanged: root.scheduleSaveState()
    onHudScaleChanged: root.scheduleSaveState()
    onHudTransparencyChanged: root.scheduleSaveState()
    onBubbleScaleChanged: root.scheduleSaveState()
    onBubbleTransparencyChanged: root.scheduleSaveState()
    onNewsChanceChanged: root.scheduleSaveState()
    onGraphicsModeChanged: root.scheduleSaveState()
    onCameraBarCollapsedChanged: root.scheduleSaveState()
    onRealmBarCollapsedChanged: root.scheduleSaveState()
    onArtPaletteChanged: root.scheduleSaveState()
    onCurrentVillageChanged: root.scheduleSaveState()
    onOpenRealmInAllViewChanged: root.scheduleSaveState()

    function toggleVillagerHidden(realmId, villagerId) {
        if (!realmId || !villagerId) return;
        var next = {};
        var cur = root.hiddenVillagersByRealm || {};
        var rKeys = Object.keys(cur);
        for (var i = 0; i < rKeys.length; i++) {
            var rk = rKeys[i];
            next[rk] = Object.assign({}, cur[rk]);
        }
        var realmMap = next[realmId] ? Object.assign({}, next[realmId]) : {};
        if (realmMap[villagerId]) {
            delete realmMap[villagerId];
        } else {
            realmMap[villagerId] = true;
        }
        if (Object.keys(realmMap).length === 0) {
            delete next[realmId];
        } else {
            next[realmId] = realmMap;
        }
        root.hiddenVillagersByRealm = next;
        root.scheduleSaveState();
    }

    function setAllVillagersHidden(realmId, hideAll, villagersList) {
        if (!realmId) return;
        var next = {};
        var cur = root.hiddenVillagersByRealm || {};
        var rKeys = Object.keys(cur);
        for (var i = 0; i < rKeys.length; i++) {
            var rk = rKeys[i];
            next[rk] = Object.assign({}, cur[rk]);
        }
        if (!hideAll) {
            delete next[realmId];
        } else {
            var realmMap = {};
            var list = villagersList || [];
            for (var j = 0; j < list.length; j++) {
                if (list[j] && list[j].id) {
                    realmMap[list[j].id] = true;
                }
            }
            if (Object.keys(realmMap).length > 0) {
                next[realmId] = realmMap;
            } else {
                delete next[realmId];
            }
        }
        root.hiddenVillagersByRealm = next;
        root.scheduleSaveState();
    }

    function resetDisplaySettings() {
        root.hudScale = 1.0;
        root.hudTransparency = 0.0;
        root.bubbleScale = 1.0;
        root.bubbleTransparency = 0.10;
        root.newsChance = 0.35;
        root.graphicsMode = "auto";
        if (typeof Host !== "undefined" && Host && typeof Host.resetWindowSize === "function") {
            Host.resetWindowSize();
        }
    }

    function snapAspect16by9() {
        if (typeof Host !== "undefined" && Host && typeof Host.snapAspect16by9 === "function") {
            Host.snapAspect16by9();
        }
    }

    function quitStandaloneApp() {
        root.saveStateNow();
        if (typeof Host !== "undefined" && Host && typeof Host.quitApp === "function") {
            Host.quitApp();
        }
    }

    // Possession works seamlessly across ALL villages
    function setPossessVagrant(enable) {
        if (enable) {
            root.possessVagrant = true;
            if (!root.isWindowed) root._claimDesktopKb();
            Qt.callLater(function() {
                var sc = root.isWindowed ? (root._activeWinHost ? root._activeWinHost.activeScene : null) : cardHost.activeScene;
                if (sc) {
                    if (sc.overviewMode) sc.overviewMode = false;
                    sc.forceActiveFocus();
                }
            });
        } else {
            root.possessVagrant = false;
            root._releaseDesktopKb();
        }
    }

    Component.onDestruction: root._releaseDesktopKb()

    Connections {
        target: Stage.GlobalStates
        function onWidgetTypingOwnerChanged() {
            if (root.possessVagrant && !root.isWindowed && Stage.GlobalStates.widgetTypingOwner !== root._kbOwnerId) {
                root.possessVagrant = false;
            }
        }
    }

    // Shared Services (declared before state persistence so weatherSvc is ready on load)
    VillageFreeGamesService { id: gamesSvc }
    VillageWeatherService   { id: weatherSvc }
    VillagePowerService     { id: powerSvc }
    VillageNewsService      { id: newsSvc }
    VillageTravelService    { id: travelSvc; simRunning: powerSvc.running }
    VillagePcHealthService  { id: pcHealthSvc; simRunning: powerSvc.running }
    VillageAmbientHub       { id: ambientHub; simRunning: powerSvc.running; ecoActive: root.ecoActive; weatherService: weatherSvc; onConfigChanged: root.scheduleSaveState() }

    Connections {
        target: weatherSvc
        function onForecastOffsetHoursChanged() { root.scheduleSaveState(); }
        function onForceSnowChanged() { root.scheduleSaveState(); }
    }

    function _serializeState() {
        return JSON.stringify({
            realm: root.currentVillage,
            palette: root.artPalette,
            isWindowed: root.isWindowed,
            showRoofs: root.showRoofs,
            showMineInterior: root.showMineInterior,
            showBubbles: root.showBubbles,
            hiddenVillagers: root.hiddenVillagersByRealm,
            hudScale: root.hudScale,
            hudTransparency: root.hudTransparency,
            bubbleScale: root.bubbleScale,
            bubbleTransparency: root.bubbleTransparency,
            newsChance: root.newsChance,
            graphicsMode: root.graphicsMode,
            ecoMode: root.graphicsMode === "eco" ? "on" : (root.graphicsMode === "auto" ? "auto" : "off"),
            cameraBarCollapsed: root.cameraBarCollapsed,
            realmBarCollapsed: root.realmBarCollapsed,
            weatherOffsetHours: weatherSvc ? weatherSvc.forecastOffsetHours : 0,
            forceSnow: weatherSvc ? weatherSvc.forceSnow : false,
            openRealmInAllView: root.openRealmInAllView,
            integrations: ambientHub ? ambientHub.serializeConfig() : ({})
        });
    }

    function _applyStateObj(st) {
        if (!st || typeof st !== "object") return;
        if (typeof st.realm === "string" && Config.isValidRealm(st.realm)) {
            root.currentVillage = st.realm;
        }
        if (st.palette === "glade" || st.palette === "sunlit") {
            root.artPalette = st.palette;
        }
        if (st.showRoofs !== undefined) root.showRoofs = !!st.showRoofs;
        if (st.showMineInterior !== undefined) root.showMineInterior = !!st.showMineInterior;
        if (st.showBubbles !== undefined) root.showBubbles = !!st.showBubbles;
        if (st.hiddenVillagers && typeof st.hiddenVillagers === "object" && !Array.isArray(st.hiddenVillagers)) {
            var cleanHidden = {};
            var realmKeys = Object.keys(st.hiddenVillagers);
            for (var rki = 0; rki < realmKeys.length; rki++) {
                var rk = realmKeys[rki];
                if (!Config.isValidRealm(rk)) continue;
                var rmObj = st.hiddenVillagers[rk];
                if (!rmObj || typeof rmObj !== "object" || Array.isArray(rmObj)) continue;
                var cleanRealm = {};
                var vids = Object.keys(rmObj);
                var count = 0;
                for (var vi = 0; vi < vids.length; vi++) {
                    var vid = vids[vi];
                    if (vid && rmObj[vid]) {
                        cleanRealm[vid] = true;
                        count++;
                    }
                }
                if (count > 0) cleanHidden[rk] = cleanRealm;
            }
            root.hiddenVillagersByRealm = cleanHidden;
        }
        if (st.hudScale !== undefined && isFinite(Number(st.hudScale))) {
            root.hudScale = Math.max(0.75, Math.min(2.0, Number(st.hudScale)));
        }
        if (st.hudTransparency !== undefined && isFinite(Number(st.hudTransparency))) {
            root.hudTransparency = Math.max(0.0, Math.min(0.80, Number(st.hudTransparency)));
        }
        if (st.bubbleScale !== undefined && isFinite(Number(st.bubbleScale))) {
            root.bubbleScale = Math.max(0.65, Math.min(2.0, Number(st.bubbleScale)));
        }
        if (st.bubbleTransparency !== undefined && isFinite(Number(st.bubbleTransparency))) {
            root.bubbleTransparency = Math.max(0.0, Math.min(0.80, Number(st.bubbleTransparency)));
        }
        if (st.newsChance !== undefined && isFinite(Number(st.newsChance))) {
            root.newsChance = Math.max(0.0, Math.min(1.0, Number(st.newsChance)));
        }
        if (st.graphicsMode === "auto" || st.graphicsMode === "eco" || st.graphicsMode === "normal" || st.graphicsMode === "ultra") {
            root.graphicsMode = st.graphicsMode;
        } else if (st.ecoMode === "auto" || st.ecoMode === "on" || st.ecoMode === "off") {
            root.graphicsMode = (st.ecoMode === "on") ? "eco" : ((st.ecoMode === "off") ? "normal" : "auto");
        }
        if (st.cameraBarCollapsed !== undefined) root.cameraBarCollapsed = !!st.cameraBarCollapsed;
        if (st.realmBarCollapsed !== undefined) root.realmBarCollapsed = !!st.realmBarCollapsed;
        if (st.isWindowed !== undefined) root.isWindowed = !!st.isWindowed;
        if (st.openRealmInAllView !== undefined) root.openRealmInAllView = !!st.openRealmInAllView;
        else root.openRealmInAllView = root.isWindowed;
        if (weatherSvc) {
            if (st.forceSnow !== undefined) weatherSvc.forceSnow = !!st.forceSnow;
            if (st.weatherOffsetHours !== undefined) weatherSvc.setForecastOffset(Number(st.weatherOffsetHours));
        }
        if (st.integrations && ambientHub) {
            ambientHub.applyConfig(st.integrations);
        }
    }

    Timer {
        id: saveStateTimer
        interval: 120
        repeat: false
        onTriggered: root.saveStateNow()
    }

    function scheduleSaveState() {
        if (root._stateLoaded) saveStateTimer.restart();
    }

    // ── State Persistence & Reload (Quickshell) ──
    readonly property string stateFilePath: "/home/turtyl/Village/desktop_widget/.village_state.json"
    readonly property string realmStatePath: "/home/turtyl/Village/desktop_widget/.last_realm"
    readonly property string paletteStatePath: "/home/turtyl/Village/desktop_widget/.last_palette"
    property bool _hasJsonState: false

    FileView {
        id: stateFile
        path: root.stateFilePath
        blockLoading: true
        printErrors: false
        onLoaded: {
            var raw = (stateFile.text() || "").trim();
            if (raw.length > 0) {
                try {
                    var parsed = JSON.parse(raw);
                    root._hasJsonState = true;
                    root._applyStateObj(parsed);
                } catch (e) {}
            }
        }
    }

    FileView {
        id: realmStateFile
        path: root.realmStatePath
        blockLoading: true
        printErrors: false
        onLoaded: {
            if (root._hasJsonState) return;
            var saved = (realmStateFile.text() || "").trim();
            if (Config.isValidRealm(saved)) root.currentVillage = saved;
        }
    }

    FileView {
        id: paletteStateFile
        path: root.paletteStatePath
        blockLoading: true
        printErrors: false
        onLoaded: {
            if (root._hasJsonState) return;
            var saved = (paletteStateFile.text() || "").trim();
            if (saved === "glade" || saved === "sunlit") root.artPalette = saved;
        }
    }

    Component.onCompleted: {
        root._stateLoaded = true;
    }

    function saveStateNow() {
        if (!root._stateLoaded) return;
        Quickshell.execDetached([
            "sh", "-c",
            "printf '%s' \"$1\" > \"$2.tmp\" && mv \"$2.tmp\" \"$2\"",
            "_", root._serializeState(), root.stateFilePath
        ]);
    }

    function hardReloadWidget() {
        Quickshell.execDetached([
            "sh", "-c",
            "printf '%s' \"$1\" > \"$2.tmp\" && mv \"$2.tmp\" \"$2\" && exec /home/turtyl/.local/bin/restore-village-widget",
            "_", root._serializeState(), root.stateFilePath
        ]);
    }
    // ── End State Persistence & Reload ──

    // Instant in-process village reload (NO shell restart!):
    // Remounts the active village scene & refreshes weather/news/games while preserving
    // fullscreen vs widget mode, camera, weather forecast time, and all toggles.
    function reloadVillage() {
        root.saveStateNow();
        var activeHost = root.isWindowed ? root._activeWinHost : cardHost;
        if (activeHost) activeHost.reloadScene();
        if (weatherSvc && typeof weatherSvc.refreshWeather === "function") weatherSvc.refreshWeather();
        if (newsSvc && typeof newsSvc.refresh === "function") newsSvc.refresh();
        if (gamesSvc && typeof gamesSvc.refresh === "function") gamesSvc.refresh();
        if (ambientHub && typeof ambientHub.refreshAllEnabled === "function") ambientHub.refreshAllEnabled();
    }

    function toggleArtPalette() {
        root.artPalette = (root.artPalette === "glade") ? "sunlit" : "glade";
    }

    function switchVillage(target, openAll) {
        var wantAll = (openAll === undefined) ? root.isWindowed : (openAll === true);
        root.openRealmInAllView = wantAll;
        if (root.currentVillage === target) {
            var activeSc = root.isWindowed ? (root._activeWinHost ? root._activeWinHost.activeScene : null) : cardHost.activeScene;
            if (activeSc) {
                if (wantAll) activeSc.overviewMode = true;
                else {
                    var kc = Config.getRealm(target).defaultCamera;
                    activeSc.panTo(kc.cx, kc.cy);
                }
            }
            return;
        }
        cardHost.closeAllModals();
        if (root._activeWinHost) root._activeWinHost.closeAllModals();
        root.currentVillage = target;
    }

    // 16:9 pixel map (960x540) full edge-to-edge viewport
    implicitWidth: 600 * root.s
    implicitHeight: Math.round(338 * root.s)
    readonly property int cardRadius: Math.max(8, Math.min(18, Math.round(Theme.radiusWidget * Math.min(1.3, root.s))))
    readonly property int viewportRadius: Math.max(5, root.cardRadius - 3)

    HoverHandler { id: hover }

    // ── 1. Frosted Glass or Card Backing ────────────────────────────────────
    Loader {
        anchors.fill: parent
        sourceComponent: root.style === "glass" ? glassBacking : cardBacking
    }

    Component {
        id: glassBacking
        WidgetGlass {
            hovered: hover.hovered
            s: root.s
            sourceItem: root.wallpaperSource
            sourceRect: root.wallpaperRect
        }
    }

    Component {
        id: cardBacking
        Rectangle {
            anchors.fill: parent
            radius: root.cardRadius
            color: "#181412"
            border.width: 1
            border.color: hover.hovered ? "#c2935e" : "#423024"
        }
    }

    // ── 2. Inline Desktop Widget Viewport (True GPU Rounded-Corner Mask, Resize-Aware) ──
    Item {
        id: viewportMaskSource
        anchors.fill: viewportBox
        layer.enabled: true
        visible: false

        Rectangle {
            anchors.fill: parent
            radius: root.viewportRadius
            color: "#ffffff"
            antialiasing: true
        }
    }

    Rectangle {
        id: viewportBox
        anchors.fill: parent
        anchors.margins: 3
        radius: root.viewportRadius
        clip: true
        color: "#080c10"
        layer.enabled: !root.isWindowed
        layer.smooth: true
        layer.effect: MultiEffect {
            maskEnabled: true
            maskSource: viewportMaskSource
            maskThresholdMin: 0.5
            maskSpreadAtMin: 1.0
        }

        VillageViewportHost {
            id: cardHost
            anchors.fill: parent
            activeHost: !root.isWindowed
            isWindowHost: false
            uiScale: root.s
            hudScale: root.hudScale
            hudTransparency: root.hudTransparency
            bubbleScale: root.bubbleScale
            bubbleTransparency: root.bubbleTransparency
            newsChance: root.newsChance
            graphicsMode: root.graphicsMode
            graphicsTier: root.graphicsTier
            ecoActive: root.ecoActive
            ultraActive: root.ultraActive
            ultraBatteryFallback: root.ultraBatteryFallback
            cameraBarCollapsed: root.cameraBarCollapsed
            realmBarCollapsed: root.realmBarCollapsed
            currentVillage: root.currentVillage
            showRoofs: root.showRoofs
            showMineInterior: root.showMineInterior
            showBubbles: root.showBubbles
            hiddenVillagersByRealm: root.hiddenVillagersByRealm
            possessVagrant: root.possessVagrant
            artPalette: root.artPalette
            openRealmInAllView: root.openRealmInAllView
            gamesService: gamesSvc
            weatherService: weatherSvc
            powerService: powerSvc
            newsService: newsSvc
            travelService: travelSvc
            pcHealthService: pcHealthSvc
            ambientHub: ambientHub
            onToggleWindowedRequested: root.isWindowed = !root.isWindowed
            onToggleRoofsRequested: root.showRoofs = !root.showRoofs
            onToggleMineInteriorRequested: root.showMineInterior = !root.showMineInterior
            onToggleBubblesRequested: root.showBubbles = !root.showBubbles
            onToggleVillagerHiddenRequested: function(realmId, vid) { root.toggleVillagerHidden(realmId, vid); }
            onSetAllVillagersHiddenRequested: function(realmId, hideAll, list) { root.setAllVillagersHidden(realmId, hideAll, list); }
            onToggleArtPaletteRequested: root.toggleArtPalette()
            onTogglePossessRequested: root.setPossessVagrant(!root.possessVagrant)
            onReloadWidgetRequested: root.reloadVillage()
            onHardReloadWidgetRequested: root.hardReloadWidget()
            onSwitchVillageRequested: function(target, openAll) { root.switchVillage(target, openAll); }
            onSetHudScaleRequested: function(v) { root.hudScale = v; }
            onSetHudTransparencyRequested: function(v) { root.hudTransparency = v; }
            onSetBubbleScaleRequested: function(v) { root.bubbleScale = v; }
            onSetBubbleTransparencyRequested: function(v) { root.bubbleTransparency = v; }
            onSetNewsChanceRequested: function(v) { root.newsChance = v; }
            onSetGraphicsModeRequested: function(m) { root.graphicsMode = m; }
            onResetDisplaySettingsRequested: root.resetDisplaySettings()
            onSnapAspect16by9Requested: root.snapAspect16by9()
            onToggleCameraBarCollapsedRequested: root.cameraBarCollapsed = !root.cameraBarCollapsed
            onToggleRealmBarCollapsedRequested: root.realmBarCollapsed = !root.realmBarCollapsed
            onQuitAppRequested: root.quitStandaloneApp()
        }
    }

    // Crisp rounded inner brass rim drawn over the masked viewport corners
    Rectangle {
        anchors.fill: viewportBox
        radius: root.viewportRadius
        color: "transparent"
        border.width: 1
        border.color: hover.hovered ? "#68c2935e" : "#38845e3c"
        z: 10
    }

    // ── 3. Togglable Expanded Workspace Window ──────────────────────────────
    FloatingWindow {
        id: villageWindow
        visible: root.isWindowed && !root.externalWindowHost
        title: root.realmMeta.windowTitle
        color: "#080c10"
        implicitWidth: 1280
        implicitHeight: 720
        onVisibleChanged: {
            if (root._stateLoaded && !root.externalWindowHost && !visible && root.isWindowed) root.isWindowed = false;
        }

        VillageViewportHost {
            id: winHost
            anchors.fill: parent
            activeHost: root.isWindowed && !root.externalWindowHost
            isWindowHost: true
            uiScale: 1.5
            hudScale: root.hudScale
            hudTransparency: root.hudTransparency
            bubbleScale: root.bubbleScale
            bubbleTransparency: root.bubbleTransparency
            newsChance: root.newsChance
            graphicsMode: root.graphicsMode
            graphicsTier: root.graphicsTier
            ecoActive: root.ecoActive
            ultraActive: root.ultraActive
            ultraBatteryFallback: root.ultraBatteryFallback
            cameraBarCollapsed: root.cameraBarCollapsed
            realmBarCollapsed: root.realmBarCollapsed
            currentVillage: root.currentVillage
            showRoofs: root.showRoofs
            showMineInterior: root.showMineInterior
            showBubbles: root.showBubbles
            hiddenVillagersByRealm: root.hiddenVillagersByRealm
            possessVagrant: root.possessVagrant
            artPalette: root.artPalette
            openRealmInAllView: root.openRealmInAllView
            gamesService: gamesSvc
            weatherService: weatherSvc
            powerService: powerSvc
            newsService: newsSvc
            travelService: travelSvc
            pcHealthService: pcHealthSvc
            ambientHub: ambientHub
            onToggleWindowedRequested: root.isWindowed = false
            onToggleRoofsRequested: root.showRoofs = !root.showRoofs
            onToggleMineInteriorRequested: root.showMineInterior = !root.showMineInterior
            onToggleBubblesRequested: root.showBubbles = !root.showBubbles
            onToggleVillagerHiddenRequested: function(realmId, vid) { root.toggleVillagerHidden(realmId, vid); }
            onSetAllVillagersHiddenRequested: function(realmId, hideAll, list) { root.setAllVillagersHidden(realmId, hideAll, list); }
            onToggleArtPaletteRequested: root.toggleArtPalette()
            onTogglePossessRequested: root.setPossessVagrant(!root.possessVagrant)
            onReloadWidgetRequested: root.reloadVillage()
            onHardReloadWidgetRequested: root.hardReloadWidget()
            onSwitchVillageRequested: function(target, openAll) { root.switchVillage(target, openAll); }
            onSetHudScaleRequested: function(v) { root.hudScale = v; }
            onSetHudTransparencyRequested: function(v) { root.hudTransparency = v; }
            onSetBubbleScaleRequested: function(v) { root.bubbleScale = v; }
            onSetBubbleTransparencyRequested: function(v) { root.bubbleTransparency = v; }
            onSetNewsChanceRequested: function(v) { root.newsChance = v; }
            onSetGraphicsModeRequested: function(m) { root.graphicsMode = m; }
            onResetDisplaySettingsRequested: root.resetDisplaySettings()
            onSnapAspect16by9Requested: root.snapAspect16by9()
            onToggleCameraBarCollapsedRequested: root.cameraBarCollapsed = !root.cameraBarCollapsed
            onToggleRealmBarCollapsedRequested: root.realmBarCollapsed = !root.realmBarCollapsed
            onQuitAppRequested: root.quitStandaloneApp()
        }
    }
}
