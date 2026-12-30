import QtQuick
import QtQuick.Controls
import "VillageConfig.js" as Config

// Unified "Live Feeds" Settings Modal for all 6 optional ambient/live integrations.
// Keeps the main Display & View popover compact while offering full opt-in controls & previews.
Item {
    id: root

    property var ambientHub: null
    property real s: 1.0
    property bool open: false
    property string expandedKey: "aurora"

    visible: opacity > 0
    opacity: open ? 1 : 0
    Behavior on opacity { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }

    anchors.fill: parent
    z: 10000

    readonly property var auroraSvc: ambientHub ? ambientHub.aurora : null
    readonly property var otdSvc: ambientHub ? ambientHub.onThisDay : null
    readonly property var skySvc: ambientHub ? ambientHub.skyTraffic : null
    readonly property var marketSvc: ambientHub ? ambientHub.market : null
    readonly property var liveSvc: ambientHub ? ambientHub.liveCheck : null
    readonly property var jokeSvc: ambientHub ? ambientHub.dadJokes : null
    readonly property var httpCli: ambientHub ? ambientHub.httpClient : null

    property bool _hasTwId: false
    property bool _hasTwSec: false
    property bool _hasYtKey: false

    function _refreshSecretFlags() {
        if (!root.httpCli) return;
        root._hasTwId = root.httpCli.hasSecret("twitch_client_id");
        root._hasTwSec = root.httpCli.hasSecret("twitch_client_secret");
        root._hasYtKey = root.httpCli.hasSecret("youtube_api_key");
    }

    onOpenChanged: if (open) root._refreshSecretFlags()

    component TogglePill: Item {
        id: tp
        property bool checked: false
        property string onText: "ON"
        property string offText: "OFF"
        signal toggled(bool nextVal)

        width: Math.round(44 * root.s)
        height: Math.round(20 * root.s)

        Rectangle {
            anchors.fill: parent
            radius: height * 0.5
            color: tp.checked ? CraftTheme.forestGreen : "#d8ccb2"
            border.width: 1
            border.color: tp.checked ? CraftTheme.forestInk : CraftTheme.inkRule
            Behavior on color { ColorAnimation { duration: 120 } }
        }
        Text {
            anchors.centerIn: parent
            text: tp.checked ? tp.onText : tp.offText
            color: tp.checked ? "#fff6e5" : CraftTheme.inkMuted
            font.family: CraftTheme.bodyFont
            font.pixelSize: Math.max(7, Math.round(8.5 * root.s))
            font.bold: true
        }
        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: tp.toggled(!tp.checked)
        }
    }

    component SmallChip: Item {
        id: sc
        property string label: ""
        property bool active: false
        signal clicked()

        width: scTxt.implicitWidth + Math.round(12 * root.s)
        height: Math.round(20 * root.s)

        Rectangle {
            anchors.fill: parent
            radius: Math.round(4 * root.s)
            color: sc.active ? "#3d2d1e" : (scHov.containsMouse ? "#dfd1b5" : "#efe5cf")
            border.width: 1
            border.color: sc.active ? "#8f6a3c" : CraftTheme.inkRule
        }
        Text {
            id: scTxt
            anchors.centerIn: parent
            text: sc.label
            color: sc.active ? "#fff3dc" : CraftTheme.inkBody
            font.family: CraftTheme.bodyFont
            font.pixelSize: Math.max(7, Math.round(8.5 * root.s))
            font.bold: sc.active
        }
        MouseArea {
            id: scHov
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: sc.clicked()
        }
    }

    component SectionCard: Rectangle {
        id: card
        property string sectionKey: ""
        property string titleText: ""
        property string subtitleText: ""
        property bool featureEnabled: false
        property alias body: bodyCol.data
        signal enableToggled(bool val)

        readonly property bool isExpanded: root.expandedKey === card.sectionKey

        height: headerRow.height + (isExpanded ? (bodyCol.implicitHeight + 16 * root.s) : 0)
        radius: Math.round(5 * root.s)
        color: card.isExpanded ? "#346e5b44" : "#1c6e5b44"
        border.width: 1
        border.color: card.featureEnabled ? "#8836592c" : CraftTheme.inkRule
        clip: true

        Item {
            id: headerRow
            width: parent.width
            height: Math.round(38 * root.s)

            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: root.expandedKey = card.isExpanded ? "" : card.sectionKey
            }

            Column {
                anchors.left: parent.left
                anchors.leftMargin: Math.round(9 * root.s)
                anchors.right: toggleBtn.left
                anchors.rightMargin: Math.round(8 * root.s)
                anchors.verticalCenter: parent.verticalCenter
                spacing: 1

                Text {
                    text: (card.isExpanded ? "▾ " : "▸ ") + card.titleText
                    color: CraftTheme.inkDark
                    font.family: CraftTheme.serifFont
                    font.pixelSize: Math.max(9, Math.round(11 * root.s))
                    font.bold: true
                    elide: Text.ElideRight
                    width: parent.width
                }
                Text {
                    text: card.subtitleText
                    color: CraftTheme.inkMuted
                    font.family: CraftTheme.bodyFont
                    font.pixelSize: Math.max(7, Math.round(8.5 * root.s))
                    elide: Text.ElideRight
                    width: parent.width
                }
            }

            TogglePill {
                id: toggleBtn
                anchors.right: parent.right
                anchors.rightMargin: Math.round(8 * root.s)
                anchors.verticalCenter: parent.verticalCenter
                checked: card.featureEnabled
                onToggled: function(v) { card.enableToggled(v); }
            }
        }

        Column {
            id: bodyCol
            visible: card.isExpanded
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: headerRow.bottom
            anchors.leftMargin: Math.round(10 * root.s)
            anchors.rightMargin: Math.round(10 * root.s)
            anchors.topMargin: Math.round(4 * root.s)
            spacing: Math.round(6 * root.s)
        }
    }

    Rectangle {
        anchors.fill: parent
        color: "#b00a0e14"
        MouseArea { anchors.fill: parent; onClicked: root.open = false }
    }

    CraftTimberFrame {
        width: Math.min(parent.width - 20 * root.s, 490 * root.s)
        height: Math.min(parent.height - 16 * root.s, 390 * root.s)
        anchors.centerIn: parent
        uiScale: root.s
        contentPaddingH: Math.round(20 * root.s)
        contentPaddingV: Math.round(16 * root.s)
        onCloseClicked: root.open = false

        MouseArea { anchors.fill: parent }

        Column {
            anchors.fill: parent
            spacing: 7 * root.s

            Item {
                width: parent.width
                height: Math.round(30 * root.s)

                Column {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    Text {
                        text: "Live Feeds & Ambient Events"
                        color: CraftTheme.inkDark
                        font.family: CraftTheme.displayFont
                        font.pixelSize: Math.max(10, Math.round(13 * root.s))
                        font.bold: true
                    }
                    Text {
                        text: "All optional & off by default · " + (root.ambientHub ? root.ambientHub.activeCount : 0) + " of 6 active"
                        color: CraftTheme.inkMuted
                        font.family: CraftTheme.bodyFont
                        font.pixelSize: Math.max(7, Math.round(9 * root.s))
                    }
                }
            }

            Rectangle { width: parent.width; height: 1; color: CraftTheme.inkRule }

            Flickable {
                id: feedFlick
                width: parent.width
                height: Math.max(60 * root.s, parent.height - 46 * root.s)
                clip: true
                contentWidth: width
                contentHeight: flickContent.implicitHeight + 8 * root.s
                boundsBehavior: Flickable.StopAtBounds
                ScrollBar.vertical: ScrollBar {
                    policy: ScrollBar.AsNeeded
                    width: 4 * root.s
                }

                Column {
                    id: flickContent
                    width: feedFlick.width - 8 * root.s
                    spacing: Math.round(6 * root.s)

                    // 1. Aurora Forecast
                    SectionCard {
                        width: flickContent.width
                        sectionKey: "aurora"
                        titleText: "NOAA Aurora Forecast"
                        subtitleText: root.auroraSvc ? root.auroraSvc.statusText : "Off"
                        featureEnabled: !!(root.auroraSvc && root.auroraSvc.enabled)
                        onEnableToggled: function(v) { if (root.auroraSvc) root.auroraSvc.enabled = v; }

                        body: [
                            Row {
                                spacing: 6 * root.s
                                Text {
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: "Kp threshold: " + (root.auroraSvc ? root.auroraSvc.kpThreshold.toFixed(1) : "5.0")
                                    color: CraftTheme.inkBody
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(8, Math.round(9 * root.s))
                                }
                                SmallChip { label: "3.0"; active: !!(root.auroraSvc && Math.abs(root.auroraSvc.kpThreshold - 3.0) < 0.1); onClicked: if (root.auroraSvc) root.auroraSvc.kpThreshold = 3.0 }
                                SmallChip { label: "5.0"; active: !!(root.auroraSvc && Math.abs(root.auroraSvc.kpThreshold - 5.0) < 0.1); onClicked: if (root.auroraSvc) root.auroraSvc.kpThreshold = 5.0 }
                                SmallChip { label: "6.5"; active: !!(root.auroraSvc && Math.abs(root.auroraSvc.kpThreshold - 6.5) < 0.1); onClicked: if (root.auroraSvc) root.auroraSvc.kpThreshold = 6.5 }
                            },
                            Row {
                                spacing: 6 * root.s
                                SmallChip {
                                    label: (root.auroraSvc && root.auroraSvc.previewMode) ? "Stop Preview" : "Preview Aurora"
                                    active: !!(root.auroraSvc && root.auroraSvc.previewMode)
                                    onClicked: {
                                        if (!root.auroraSvc) return;
                                        if (root.auroraSvc.previewMode) {
                                            root.auroraSvc.previewMode = false;
                                            root.auroraSvc.statusText = root.auroraSvc.enabled ? "Monitoring..." : "Off";
                                        } else {
                                            root.auroraSvc.simulate(6.7);
                                        }
                                    }
                                }
                                SmallChip { label: "Refresh"; onClicked: if (root.auroraSvc) root.auroraSvc.refreshNow() }
                            }
                        ]
                    }

                    // 2. Wikipedia On This Day
                    SectionCard {
                        width: flickContent.width
                        sectionKey: "onThisDay"
                        titleText: "Wikipedia \"On This Day\""
                        subtitleText: root.otdSvc ? root.otdSvc.statusText : "Off"
                        featureEnabled: !!(root.otdSvc && root.otdSvc.enabled)
                        onEnableToggled: function(v) { if (root.otdSvc) root.otdSvc.enabled = v; }

                        body: [
                            Text {
                                width: parent.width
                                wrapMode: Text.WordWrap
                                visible: !!(root.otdSvc && root.otdSvc.currentEvent)
                                text: (root.otdSvc && root.otdSvc.currentEvent)
                                    ? ("[" + root.otdSvc.currentEvent.year + "] " + root.otdSvc.currentEvent.text)
                                    : ""
                                color: CraftTheme.inkBody
                                font.family: CraftTheme.bodyFont
                                font.pixelSize: Math.max(8, Math.round(9 * root.s))
                            },
                            Row {
                                spacing: 6 * root.s
                                SmallChip { label: "10%"; active: !!(root.otdSvc && Math.abs(root.otdSvc.gossipWeight - 0.1) < 0.02); onClicked: if (root.otdSvc) root.otdSvc.gossipWeight = 0.1 }
                                SmallChip { label: "25%"; active: !!(root.otdSvc && Math.abs(root.otdSvc.gossipWeight - 0.25) < 0.02); onClicked: if (root.otdSvc) root.otdSvc.gossipWeight = 0.25 }
                                SmallChip { label: "50%"; active: !!(root.otdSvc && Math.abs(root.otdSvc.gossipWeight - 0.5) < 0.02); onClicked: if (root.otdSvc) root.otdSvc.gossipWeight = 0.5 }
                                SmallChip { label: "Next"; onClicked: if (root.otdSvc) root.otdSvc.nextPreview() }
                                SmallChip { label: "Preview"; onClicked: if (root.otdSvc) root.otdSvc.simulate() }
                            }
                        ]
                    }

                    // 3. Overhead Sky Traffic (ISS + OpenSky Airship)
                    SectionCard {
                        width: flickContent.width
                        sectionKey: "skyTraffic"
                        titleText: "Sky Traffic (ISS & Airships)"
                        subtitleText: root.skySvc ? root.skySvc.statusText : "Off"
                        featureEnabled: !!(root.skySvc && root.skySvc.enabled)
                        onEnableToggled: function(v) { if (root.skySvc) root.skySvc.enabled = v; }

                        body: [
                            Row {
                                spacing: 6 * root.s
                                SmallChip { label: "ISS: " + ((root.skySvc && root.skySvc.issEnabled) ? "On" : "Off"); active: !!(root.skySvc && root.skySvc.issEnabled); onClicked: if (root.skySvc) root.skySvc.issEnabled = !root.skySvc.issEnabled }
                                SmallChip { label: "Airships: " + ((root.skySvc && root.skySvc.aircraftEnabled) ? "On" : "Off"); active: !!(root.skySvc && root.skySvc.aircraftEnabled); onClicked: if (root.skySvc) root.skySvc.aircraftEnabled = !root.skySvc.aircraftEnabled }
                            },
                            Text {
                                width: parent.width
                                wrapMode: Text.WordWrap
                                text: "Privacy: Airships send your weather city's approx coords (±11 km) to OpenSky. Clicking an airship looks up its callsign on adsbdb.com (no location sent). ISS sends no location."
                                color: CraftTheme.inkMuted
                                font.family: CraftTheme.bodyFont
                                font.italic: true
                                font.pixelSize: Math.max(7, Math.round(8.2 * root.s))
                            },
                            Row {
                                spacing: 6 * root.s
                                SmallChip { label: "Test ISS"; onClicked: if (root.skySvc) root.skySvc.simulateIss() }
                                SmallChip { label: "Test Airship"; onClicked: if (root.skySvc) root.skySvc.simulateAirship() }
                            }
                        ]
                    }

                    // 4. Merchant Guild Market Ticker
                    SectionCard {
                        width: flickContent.width
                        sectionKey: "market"
                        titleText: "Merchant Guild Market Ticker"
                        subtitleText: root.marketSvc ? root.marketSvc.statusText : "Off"
                        featureEnabled: !!(root.marketSvc && root.marketSvc.enabled)
                        onEnableToggled: function(v) { if (root.marketSvc) root.marketSvc.enabled = v; }

                        body: [
                            Row {
                                spacing: 6 * root.s
                                SmallChip { label: "Map Board: " + ((root.marketSvc && root.marketSvc.showBadge) ? "Shown" : "Hidden"); active: !!(root.marketSvc && root.marketSvc.showBadge); onClicked: if (root.marketSvc) root.marketSvc.showBadge = !root.marketSvc.showBadge }
                                Text {
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: "Alert:"
                                    color: CraftTheme.inkBody
                                    font.family: CraftTheme.bodyFont
                                    font.pixelSize: Math.max(8, Math.round(9 * root.s))
                                }
                                SmallChip { label: "3%"; active: !!(root.marketSvc && Math.abs(root.marketSvc.alertPct - 3.0) < 0.1); onClicked: if (root.marketSvc) root.marketSvc.alertPct = 3.0 }
                                SmallChip { label: "5%"; active: !!(root.marketSvc && Math.abs(root.marketSvc.alertPct - 5.0) < 0.1); onClicked: if (root.marketSvc) root.marketSvc.alertPct = 5.0 }
                                SmallChip { label: "10%"; active: !!(root.marketSvc && Math.abs(root.marketSvc.alertPct - 10.0) < 0.1); onClicked: if (root.marketSvc) root.marketSvc.alertPct = 10.0 }
                            },
                            Text {
                                text: "Base currency:"
                                color: CraftTheme.inkMuted
                                font.family: CraftTheme.bodyFont
                                font.pixelSize: Math.max(7, Math.round(8.2 * root.s))
                            },
                            Flow {
                                width: parent.width
                                spacing: 4 * root.s
                                Repeater {
                                    model: ["USD", "EUR", "GBP", "PLN", "CHF", "JPY", "CAD", "AUD", "SEK", "NOK", "CZK"]
                                    SmallChip {
                                        required property string modelData
                                        label: modelData
                                        active: !!(root.marketSvc && root.marketSvc.fxBase === modelData)
                                        onClicked: if (root.marketSvc) root.marketSvc.setFxBase(modelData)
                                    }
                                }
                            },
                            Text {
                                text: "Compare against (select any, e.g. EUR → PLN):"
                                color: CraftTheme.inkMuted
                                font.family: CraftTheme.bodyFont
                                font.pixelSize: Math.max(7, Math.round(8.2 * root.s))
                            },
                            Flow {
                                width: parent.width
                                spacing: 4 * root.s
                                Repeater {
                                    model: root.marketSvc ? root.marketSvc.supportedCurrencies : []
                                    SmallChip {
                                        required property string modelData
                                        visible: !root.marketSvc || root.marketSvc.fxBase !== modelData
                                        label: modelData
                                        active: !!(root.marketSvc && root.marketSvc.fxPairs && root.marketSvc.fxPairs.indexOf(modelData) >= 0)
                                        onClicked: if (root.marketSvc) root.marketSvc.toggleFxTarget(modelData)
                                    }
                                }
                            },
                            Text {
                                text: "Crypto watchlist:"
                                color: CraftTheme.inkMuted
                                font.family: CraftTheme.bodyFont
                                font.pixelSize: Math.max(7, Math.round(8.2 * root.s))
                            },
                            Flow {
                                width: parent.width
                                spacing: 4 * root.s
                                Repeater {
                                    model: root.marketSvc ? root.marketSvc.supportedCryptos : []
                                    SmallChip {
                                        required property var modelData
                                        label: modelData.sym
                                        active: !!(root.marketSvc && root.marketSvc.cryptoIds && root.marketSvc.cryptoIds.indexOf(modelData.id) >= 0)
                                        onClicked: if (root.marketSvc) root.marketSvc.toggleCrypto(modelData.id)
                                    }
                                }
                            },
                            Row {
                                spacing: 6 * root.s
                                SmallChip { label: "Test Alert"; onClicked: if (root.marketSvc) root.marketSvc.simulateSwing() }
                                SmallChip { label: "Refresh"; onClicked: if (root.marketSvc) root.marketSvc.refreshNow() }
                            }
                        ]
                    }

                    // 5. Twitch / YouTube Live Check
                    SectionCard {
                        width: flickContent.width
                        sectionKey: "liveCheck"
                        titleText: "Twitch & YouTube Live Alerts"
                        subtitleText: root.liveSvc ? root.liveSvc.statusText : "Off"
                        featureEnabled: !!(root.liveSvc && root.liveSvc.enabled)
                        onEnableToggled: function(v) { if (root.liveSvc) root.liveSvc.enabled = v; }

                        body: [
                            Text {
                                text: "Twitch logins (comma-separated, needs Client ID + Secret):"
                                color: CraftTheme.inkMuted
                                font.family: CraftTheme.bodyFont
                                font.pixelSize: Math.max(7, Math.round(8.2 * root.s))
                            },
                            Rectangle {
                                width: parent.width; height: Math.round(22 * root.s); radius: 3
                                color: "#f4ead4"; border.width: 1; border.color: CraftTheme.inkRule
                                TextInput {
                                    id: twChannelsIn
                                    anchors.fill: parent; anchors.leftMargin: 6; anchors.rightMargin: 6
                                    verticalAlignment: TextInput.AlignVCenter
                                    text: root.liveSvc ? root.liveSvc.twitchChannels : ""
                                    color: CraftTheme.inkDark; font.pixelSize: Math.max(8, Math.round(9 * root.s))
                                    clip: true
                                    onTextEdited: if (root.liveSvc) root.liveSvc.twitchChannels = text
                                    onEditingFinished: if (root.liveSvc) root.liveSvc.twitchChannels = text.trim()
                                }
                            },
                            Text {
                                text: "YouTube UC... Channel IDs (RSS keyless, optional API key for live status):"
                                color: CraftTheme.inkMuted
                                font.family: CraftTheme.bodyFont
                                font.pixelSize: Math.max(7, Math.round(8.2 * root.s))
                            },
                            Rectangle {
                                width: parent.width; height: Math.round(22 * root.s); radius: 3
                                color: "#f4ead4"; border.width: 1; border.color: CraftTheme.inkRule
                                TextInput {
                                    id: ytChannelsIn
                                    anchors.fill: parent; anchors.leftMargin: 6; anchors.rightMargin: 6
                                    verticalAlignment: TextInput.AlignVCenter
                                    text: root.liveSvc ? root.liveSvc.youtubeChannelIds : ""
                                    color: CraftTheme.inkDark; font.pixelSize: Math.max(8, Math.round(9 * root.s))
                                    clip: true
                                    onTextEdited: if (root.liveSvc) root.liveSvc.youtubeChannelIds = text
                                    onEditingFinished: if (root.liveSvc) root.liveSvc.youtubeChannelIds = text.trim()
                                }
                            },
                            Row {
                                width: parent.width; spacing: 5 * root.s
                                Rectangle {
                                    width: parent.width - 78 * root.s; height: Math.round(21 * root.s); radius: 3
                                    color: "#f4ead4"; border.width: 1; border.color: CraftTheme.inkRule
                                    TextInput {
                                        id: twIdIn; anchors.fill: parent; anchors.leftMargin: 6; anchors.rightMargin: 6
                                        verticalAlignment: TextInput.AlignVCenter; echoMode: TextInput.Password
                                        color: CraftTheme.inkDark; font.pixelSize: Math.max(8, Math.round(9 * root.s)); clip: true
                                        Text { anchors.fill: parent; verticalAlignment: Text.AlignVCenter; visible: twIdIn.text.length === 0; color: CraftTheme.inkFaint; font.pixelSize: Math.max(7, Math.round(8 * root.s)); text: root._hasTwId ? "Twitch Client ID saved ✓" : "Twitch Client ID" }
                                    }
                                }
                                SmallChip { label: "Save"; onClicked: { if (root.httpCli && twIdIn.text.trim()) { root.httpCli.saveSecret("twitch_client_id", twIdIn.text.trim()); twIdIn.text = ""; root._refreshSecretFlags(); } } }
                                SmallChip { label: "Clr"; onClicked: { if (root.httpCli) { root.httpCli.clearSecret("twitch_client_id"); root._refreshSecretFlags(); } } }
                            },
                            Row {
                                width: parent.width; spacing: 5 * root.s
                                Rectangle {
                                    width: parent.width - 78 * root.s; height: Math.round(21 * root.s); radius: 3
                                    color: "#f4ead4"; border.width: 1; border.color: CraftTheme.inkRule
                                    TextInput {
                                        id: twSecIn; anchors.fill: parent; anchors.leftMargin: 6; anchors.rightMargin: 6
                                        verticalAlignment: TextInput.AlignVCenter; echoMode: TextInput.Password
                                        color: CraftTheme.inkDark; font.pixelSize: Math.max(8, Math.round(9 * root.s)); clip: true
                                        Text { anchors.fill: parent; verticalAlignment: Text.AlignVCenter; visible: twSecIn.text.length === 0; color: CraftTheme.inkFaint; font.pixelSize: Math.max(7, Math.round(8 * root.s)); text: root._hasTwSec ? "Twitch Secret saved ✓" : "Twitch Client Secret" }
                                    }
                                }
                                SmallChip { label: "Save"; onClicked: { if (root.httpCli && twSecIn.text.trim()) { root.httpCli.saveSecret("twitch_client_secret", twSecIn.text.trim()); twSecIn.text = ""; root._refreshSecretFlags(); } } }
                                SmallChip { label: "Clr"; onClicked: { if (root.httpCli) { root.httpCli.clearSecret("twitch_client_secret"); root._refreshSecretFlags(); } } }
                            },
                            Row {
                                width: parent.width; spacing: 5 * root.s
                                Rectangle {
                                    width: parent.width - 78 * root.s; height: Math.round(21 * root.s); radius: 3
                                    color: "#f4ead4"; border.width: 1; border.color: CraftTheme.inkRule
                                    TextInput {
                                        id: ytKeyIn; anchors.fill: parent; anchors.leftMargin: 6; anchors.rightMargin: 6
                                        verticalAlignment: TextInput.AlignVCenter; echoMode: TextInput.Password
                                        color: CraftTheme.inkDark; font.pixelSize: Math.max(8, Math.round(9 * root.s)); clip: true
                                        Text { anchors.fill: parent; verticalAlignment: Text.AlignVCenter; visible: ytKeyIn.text.length === 0; color: CraftTheme.inkFaint; font.pixelSize: Math.max(7, Math.round(8 * root.s)); text: root._hasYtKey ? "YouTube API key saved ✓" : "YouTube Data API v3 key (optional)" }
                                    }
                                }
                                SmallChip { label: "Save"; onClicked: { if (root.httpCli && ytKeyIn.text.trim()) { root.httpCli.saveSecret("youtube_api_key", ytKeyIn.text.trim()); ytKeyIn.text = ""; root._refreshSecretFlags(); } } }
                                SmallChip { label: "Clr"; onClicked: { if (root.httpCli) { root.httpCli.clearSecret("youtube_api_key"); root._refreshSecretFlags(); } } }
                            },
                            Row {
                                spacing: 6 * root.s
                                SmallChip { label: "Test Lantern Messenger"; onClicked: if (root.liveSvc) root.liveSvc.simulateLiveAlert() }
                                SmallChip {
                                    label: "Check Now"
                                    onClicked: {
                                        if (!root.liveSvc) return;
                                        root.liveSvc.twitchChannels = twChannelsIn.text.trim();
                                        root.liveSvc.youtubeChannelIds = ytChannelsIn.text.trim();
                                        root.liveSvc.refreshNow();
                                    }
                                }
                            }
                        ]
                    }

                    // 6. Occasional Dad Jokes
                    SectionCard {
                        width: flickContent.width
                        sectionKey: "dadJokes"
                        titleText: "Occasional Dad Jokes"
                        subtitleText: root.jokeSvc ? root.jokeSvc.statusText : "Off"
                        featureEnabled: !!(root.jokeSvc && root.jokeSvc.enabled)
                        onEnableToggled: function(v) { if (root.jokeSvc) root.jokeSvc.enabled = v; }

                        body: [
                            Row {
                                spacing: 6 * root.s
                                SmallChip { label: "7m"; active: !!(root.jokeSvc && root.jokeSvc.cooldownMin === 7); onClicked: if (root.jokeSvc) root.jokeSvc.cooldownMin = 7 }
                                SmallChip { label: "15m"; active: !!(root.jokeSvc && root.jokeSvc.cooldownMin === 15); onClicked: if (root.jokeSvc) root.jokeSvc.cooldownMin = 15 }
                                SmallChip { label: "30m"; active: !!(root.jokeSvc && root.jokeSvc.cooldownMin === 30); onClicked: if (root.jokeSvc) root.jokeSvc.cooldownMin = 30 }
                                SmallChip {
                                    label: "Safe Mode: " + ((root.jokeSvc && root.jokeSvc.safeMode) ? "On" : "Off")
                                    active: !!(root.jokeSvc && root.jokeSvc.safeMode)
                                    onClicked: if (root.jokeSvc) root.jokeSvc.safeMode = !root.jokeSvc.safeMode
                                }
                                SmallChip { label: "Tell Joke Now"; onClicked: if (root.jokeSvc) root.jokeSvc.triggerJokeNow() }
                            }
                        ]
                    }
                }
            }
        }
    }
}
