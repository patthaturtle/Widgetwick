#!/usr/bin/env python3
"""Syncs QML/JS files from desktop_widget/ into standalone/qml/village/,
stripping Quickshell/Linux-only dependencies and converting hardcoded asset
paths into compiled Qt resource (qrc:/widgetwick/...) URLs."""

import os
import re
import shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "desktop_widget")
DST = os.path.join(ROOT, "standalone", "qml", "village")

# Custom standalone service files (maintained directly in standalone/qml/village/)
SKIP_FILES = {
    "VillageWeatherService.qml",
    "VillagePowerService.qml",
    "VillageNewsService.qml",
    "VillageFreeGamesService.qml",
    "VillagePcHealthService.qml",
    "VillageHttpClient.qml",
}


def rewrite_asset_urls(text: str, is_js: bool) -> str:
    # 1. Special case: concatenated URL like "file:///.../prop_latrine_" + root.style + ".png"
    text = text.replace(
        '"file:///home/turtyl/Village/app/assets/prop_latrine_" + root.style + ".png"',
        '"qrc:/widgetwick/assets/prop_latrine_" + root.style + ".png"',
    )
    # 2. Special case: var ASSET_DIR / ASSET_ROOT / ADDON_ROOT in JS libraries
    text = re.sub(
        r'var ASSET_DIR = "file:///home/turtyl/Village/app/assets/([^"]+)";',
        r'var ASSET_DIR = "qrc:/widgetwick/assets/\1";',
        text,
    )
    text = text.replace(
        'var ASSET_ROOT = "file:///home/turtyl/Village/app/assets/";',
        'var ASSET_ROOT = "qrc:/widgetwick/assets/";',
    )
    text = text.replace(
        'var ADDON_ROOT = "file:///home/turtyl/Village/app/addons/";',
        'var ADDON_ROOT = "qrc:/widgetwick/addons/";',
    )
    # 3. General case: "file:///home/turtyl/Village/app/assets/<path>" and app/addons/<path>
    text = re.sub(
        r'"file:///home/turtyl/Village/app/(assets|addons)/([^"]+)"',
        r'"qrc:/widgetwick/\1/\2"',
        text,
    )
    return text


def transform_undercanopy(text: str) -> str:
    text = text.replace("import Quickshell.Io\n", "")
    old_block = """    Process {
        id: pcHealthProc
        command: ["python3", "/home/turtyl/Village/desktop_widget/pc_health.py"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var d = JSON.parse(text);
                    if (!d) return;
                    root.pcCpu = d.cpu !== undefined ? d.cpu : root.pcCpu;
                    root.pcRamUsedGb = d.ramUsedGb !== undefined ? d.ramUsedGb : root.pcRamUsedGb;
                    root.pcRamTotalGb = d.ramTotalGb !== undefined ? d.ramTotalGb : root.pcRamTotalGb;
                    root.pcRamPct = d.ramPct !== undefined ? d.ramPct : root.pcRamPct;
                    root.pcCpuTemp = d.cpuTemp !== undefined ? d.cpuTemp : -1;
                    root.pcGpuTemp = d.gpuTemp !== undefined ? d.gpuTemp : -1;
                    root.pcNvmeTemp = d.nvmeTemp !== undefined ? d.nvmeTemp : -1;

                    // Visual forge reaction when CPU/GPU load or temperatures rise!
                    if (root.pcIsHot) {
                        ucEffects.burstForgeSparks(445, 582, 16);
                        ucEffects.burstSporePuff(445, 574, "#ff8c42");
                        var nowMs = Date.now();
                        if (!bubble.active && (nowMs - root.lastHotAlertMs) > 90000) {
                            root.lastHotAlertMs = nowMs;
                            var cog = root.getVillagerItem("cog");
                            var cx = cog ? cog.currentX : 445;
                            var cy = cog ? cog.currentY : 582;
                            bubble.show("Cog", "Scrapwick Boiler Alert", "Boiler's running hot: CPU " + root.pcCpu + "%" + (root.pcCpuTemp >= 0 ? (" / " + root.pcCpuTemp + "°C") : "") + ". Pump the bellows.", cx, cy);
                        }
                    } else if (root.pcIsWarm) {
                        ucEffects.burstForgeSparks(445, 582, 9);
                    }
                } catch (e) {}
            }
        }
    }

    Timer {
        interval: 5000 // Lightweight 5s sampler — ONLY runs while Under-Canopy is active!
        running: root.simRunning
        repeat: true
        onTriggered: {
            if (!pcHealthProc.running) pcHealthProc.running = true;
        }
    }"""

    new_block = """    Connections {
        target: Host
        function onPcHealthReady(d) {
            if (!d) return;
            root.pcCpu = d.cpu !== undefined ? d.cpu : root.pcCpu;
            root.pcRamUsedGb = d.ramUsedGb !== undefined ? d.ramUsedGb : root.pcRamUsedGb;
            root.pcRamTotalGb = d.ramTotalGb !== undefined ? d.ramTotalGb : root.pcRamTotalGb;
            root.pcRamPct = d.ramPct !== undefined ? d.ramPct : root.pcRamPct;
            root.pcCpuTemp = d.cpuTemp !== undefined ? d.cpuTemp : -1;
            root.pcGpuTemp = d.gpuTemp !== undefined ? d.gpuTemp : -1;
            root.pcNvmeTemp = d.nvmeTemp !== undefined ? d.nvmeTemp : -1;

            // Visual forge reaction when CPU/GPU load or temperatures rise!
            if (root.pcIsHot) {
                ucEffects.burstForgeSparks(445, 582, 16);
                ucEffects.burstSporePuff(445, 574, "#ff8c42");
                var nowMs = Date.now();
                if (!bubble.active && (nowMs - root.lastHotAlertMs) > 90000) {
                    root.lastHotAlertMs = nowMs;
                    var cog = root.getVillagerItem("cog");
                    var cx = cog ? cog.currentX : 445;
                    var cy = cog ? cog.currentY : 582;
                    bubble.show("Cog", "Scrapwick Boiler Alert", "Boiler's running hot: CPU " + root.pcCpu + "%" + (root.pcCpuTemp >= 0 ? (" / " + root.pcCpuTemp + "°C") : "") + ". Pump the bellows.", cx, cy);
                }
            } else if (root.pcIsWarm) {
                ucEffects.burstForgeSparks(445, 582, 9);
            }
        }
    }

    Timer {
        interval: 5000 // Lightweight 5s sampler — ONLY runs while Under-Canopy is active!
        running: root.simRunning
        repeat: true
        onTriggered: Host.samplePcHealth()
    }"""

    if old_block not in text:
        raise RuntimeError("Could not find pcHealthProc block in UnderCanopyScene.qml")
    text = text.replace(old_block, new_block)
    text = text.replace(
        "if (root.simRunning) pcHealthProc.running = true;",
        "if (root.simRunning) Host.samplePcHealth();",
    )
    text = text.replace(
        "if (!pcHealthProc.running) pcHealthProc.running = true;",
        "Host.samplePcHealth();",
    )
    return text


def transform_village_widget(text: str) -> str:
    # 1. Clean imports
    text = text.replace(
        "import QtQuick\nimport QtQuick.Controls\nimport QtQuick.Effects\nimport Quickshell\nimport Quickshell.Io\nimport stage as Stage\nimport \"..\"\nimport \"../Singletons\"\n",
        "import QtQuick\nimport QtQuick.Controls\nimport QtQuick.Effects\nimport QtQuick.Window\nimport \"../Singletons\"\n",
    )

    # 2. Replace QsWindow + Stage.GlobalStates keyboard claim hooks with standalone no-ops
    old_kb = """    readonly property string _kbOwnerId: ((QsWindow.window as QsWindow)?.screen?.name ?? "") + "|village-possess"

    function _claimDesktopKb() {
        if (!root.isWindowed && root._kbOwnerId.indexOf("|") > 0) {
            Stage.GlobalStates.widgetTypingOwner = root._kbOwnerId;
        }
    }

    function _releaseDesktopKb() {
        if (Stage.GlobalStates.widgetTypingOwner === root._kbOwnerId) {
            Stage.GlobalStates.widgetTypingOwner = "";
        }
    }"""
    new_kb = """    function _claimDesktopKb() {}
    function _releaseDesktopKb() {}"""
    if old_kb not in text:
        raise RuntimeError("Could not find _claimDesktopKb block in VillageWidget.qml")
    text = text.replace(old_kb, new_kb)

    old_conn = """    Connections {
        target: Stage.GlobalStates
        function onWidgetTypingOwnerChanged() {
            if (root.possessVagrant && !root.isWindowed && Stage.GlobalStates.widgetTypingOwner !== root._kbOwnerId) {
                root.possessVagrant = false;
            }
        }
    }"""
    if old_conn not in text:
        raise RuntimeError("Could not find Stage.GlobalStates Connections block in VillageWidget.qml")
    text = text.replace(old_conn, "")

    # 3. Replace FileView + Quickshell.execDetached persistence block with Host QSettings
    start_marker = "    // ── State Persistence & Reload (Quickshell) ──"
    end_marker = "    // ── End State Persistence & Reload ──"
    i0 = text.find(start_marker)
    i1 = text.find(end_marker)
    if i0 < 0 or i1 < 0:
        raise RuntimeError("Could not find State Persistence & Reload markers in VillageWidget.qml")
    new_persist = """    // ── State Persistence & Reload (Standalone Host QSettings) ──
    Component.onCompleted: {
        var raw = String(Host.loadSetting("village/stateJson", "")).trim();
        if (raw.length > 0) {
            try {
                root._applyStateObj(JSON.parse(raw));
            } catch (e) {}
        } else {
            var savedRealm = String(Host.loadSetting("village/realm", "main"));
            if (Config.isValidRealm(savedRealm)) root.currentVillage = savedRealm;
            var savedPalette = String(Host.loadSetting("village/palette", "glade"));
            if (savedPalette === "glade" || savedPalette === "sunlit") root.artPalette = savedPalette;
        }
        root._stateLoaded = true;
    }

    function saveStateNow() {
        if (!root._stateLoaded) return;
        Host.saveSetting("village/stateJson", root._serializeState());
        Host.saveSetting("village/realm", root.currentVillage);
        Host.saveSetting("village/palette", root.artPalette);
    }

    function hardReloadWidget() {
        Host.pinnedToDesktop = !Host.pinnedToDesktop;
    }
    // ── End State Persistence & Reload ──"""
    text = text[:i0] + new_persist + text[i1 + len(end_marker):]

    # 4. Replace WidgetGlass with cardBacking
    old_glass = """    // ── 1. Frosted Glass or Card Backing ────────────────────────────────────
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
    }"""
    new_glass = """    // ── 1. Card Backing ─────────────────────────────────────────────────────
    Rectangle {
        anchors.fill: parent
        radius: root.cardRadius
        color: "#181412"
        border.width: 1
        border.color: hover.hovered ? "#c2935e" : "#423024"
    }"""
    if old_glass not in text:
        raise RuntimeError("Could not find WidgetGlass block in VillageWidget.qml")
    text = text.replace(old_glass, new_glass)

    # 5. Replace FloatingWindow with screen-clamped standard Qt Quick Window & remove Scheme ref
    text = text.replace("property real underL: Scheme.wallLstar", "property real underL: 0.25")
    text = text.replace("FloatingWindow {", "Window {")
    text = text.replace(
        "implicitWidth: 1280\n        implicitHeight: 720",
        "width: 1280\n"
        "        height: 720\n"
        "        Component.onCompleted: {\n"
        "            var w = Math.max(640, Math.round(Math.min(Screen.desktopAvailableWidth - 40, Screen.desktopAvailableWidth * 0.78)));\n"
        "            var h = Math.max(360, Math.round(Math.min(Screen.desktopAvailableHeight - 60, w * 9.0 / 16.0)));\n"
        "            villageWindow.width = w;\n"
        "            villageWindow.height = h;\n"
        "            villageWindow.x = Screen.virtualX + Math.round((Screen.desktopAvailableWidth - w) * 0.5);\n"
        "            villageWindow.y = Screen.virtualY + Math.round((Screen.desktopAvailableHeight - h) * 0.5);\n"
        "        }\n"
        "        Shortcut { sequence: \"Escape\"; enabled: villageWindow.visible && !root.possessVagrant; onActivated: { if (winHost.activeScene && winHost.activeScene.smiteOverlay && winHost.smiteMode) { winHost.smiteMode = false; } else if (winHost.hasOpenModalOrPopup) { winHost.closeAllModals(); } else { root.isWindowed = false; } } }\n"
        "        Shortcut { sequence: \"F11\"; enabled: villageWindow.visible; onActivated: villageWindow.visibility = (villageWindow.visibility === Window.FullScreen) ? Window.Windowed : Window.FullScreen }\n"
        "        onActiveChanged: {\n"
        "            if (!active) {\n"
        "                if (winHost.activeScene && winHost.activeScene.possessionController) winHost.activeScene.possessionController.clearKeys();\n"
        "            } else if (root.possessVagrant && winHost.activeScene) {\n"
        "                winHost.activeScene.forceActiveFocus();\n"
        "            }\n"
        "        }",
    )

    return text


def transform_vilewick(text: str) -> str:
    text = text.replace("import Quickshell.Io\n", "")
    old_block = """    Component.onCompleted: {
        if (root.simRunning) pcHealthProc.running = true;
    }

    Process {
        id: pcHealthProc
        command: ["python3", Qt.resolvedUrl("pc_health.py").toString().replace("file://", "")]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var d = JSON.parse(text);
                    if (!d) return;
                    if (d.cpu !== undefined) root.pcCpu = d.cpu;
                    if (d.ramPct !== undefined) root.pcRamPct = d.ramPct;
                    root.pcCpuTemp = d.cpuTemp !== undefined ? d.cpuTemp : -1;
                } catch (e) {}
            }
        }
    }

    Timer {
        interval: 5000
        running: root.simRunning
        repeat: true
        onTriggered: {
            if (!pcHealthProc.running) pcHealthProc.running = true;
        }
    }"""
    new_block = """    Component.onCompleted: {
        if (root.simRunning && typeof Host !== "undefined") Host.samplePcHealth();
    }

    Connections {
        target: typeof Host !== "undefined" ? Host : null
        function onPcHealthReady(d) {
            if (!d) return;
            if (d.cpu !== undefined) root.pcCpu = d.cpu;
            if (d.ramPct !== undefined) root.pcRamPct = d.ramPct;
            root.pcCpuTemp = d.cpuTemp !== undefined ? d.cpuTemp : -1;
        }
    }

    Timer {
        interval: 5000
        running: root.simRunning
        repeat: true
        onTriggered: {
            if (typeof Host !== "undefined") Host.samplePcHealth();
        }
    }"""
    if old_block not in text:
        raise RuntimeError("Could not find pcHealthProc block in VilewickScene.qml")
    return text.replace(old_block, new_block)


def main():
    os.makedirs(DST, exist_ok=True)
    count = 0
    for name in sorted(os.listdir(SRC)):
        if name in SKIP_FILES:
            continue
        if not (name.endswith(".qml") or name.endswith(".js") or name == "qmldir"):
            continue
        src_path = os.path.join(SRC, name)
        dst_path = os.path.join(DST, name)
        if name == "qmldir":
            shutil.copy2(src_path, dst_path)
            count += 1
            continue

        with open(src_path, "r", encoding="utf-8") as fh:
            text = fh.read()

        is_js = name.endswith(".js")
        if not is_js:
            text = text.replace("import Ryoku.Ui.Singletons\n", "")

        text = rewrite_asset_urls(text, is_js=is_js)

        if name == "UnderCanopyScene.qml":
            text = transform_undercanopy(text)
        elif name == "VilewickScene.qml":
            text = transform_vilewick(text)
        elif name == "VillageWidget.qml":
            text = transform_village_widget(text)

        with open(dst_path, "w", encoding="utf-8") as fh:
            fh.write(text)
        count += 1

    print(f"Synced {count} QML/JS files into {DST}")


if __name__ == "__main__":
    main()
