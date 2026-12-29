#pragma once

#include <QAbstractNativeEventFilter>
#include <QFile>
#include <QNetworkAccessManager>
#include <QNetworkReply>
#include <QObject>
#include <QPointer>
#include <QSettings>
#include <QString>
#include <QVariant>
#include <QVariantList>
#include <QVariantMap>
#include <QWindow>

class WidgetwickHost : public QObject, public QAbstractNativeEventFilter
{
    Q_OBJECT
    Q_PROPERTY(QString appVersion READ appVersion CONSTANT)
    Q_PROPERTY(bool isPlugged READ isPlugged NOTIFY isPluggedChanged)
    Q_PROPERTY(bool isWindows READ isWindows CONSTANT)
    Q_PROPERTY(bool isHyprland READ isHyprland CONSTANT)
    Q_PROPERTY(bool isLayerShell READ isLayerShell CONSTANT)
    Q_PROPERTY(bool desktopOccluded READ desktopOccluded NOTIFY desktopOccludedChanged)
    Q_PROPERTY(bool pinnedToDesktop READ pinnedToDesktop WRITE setPinnedToDesktop NOTIFY pinnedToDesktopChanged)
    Q_PROPERTY(bool lockedPosition READ lockedPosition WRITE setLockedPosition NOTIFY lockedPositionChanged)
    Q_PROPERTY(bool launchAtStartup READ launchAtStartup WRITE setLaunchAtStartup NOTIFY launchAtStartupChanged)
    Q_PROPERTY(QString weatherLocationName READ weatherLocationName NOTIFY weatherLocationChanged)
    Q_PROPERTY(double weatherLatitude READ weatherLatitude NOTIFY weatherLocationChanged)
    Q_PROPERTY(double weatherLongitude READ weatherLongitude NOTIFY weatherLocationChanged)
    Q_PROPERTY(bool usingPackedAssets READ usingPackedAssets CONSTANT)

    // Self-updater state (GitHub Releases)
    Q_PROPERTY(bool updateAvailable READ updateAvailable NOTIFY updateStateChanged)
    Q_PROPERTY(bool updateChecking READ updateChecking NOTIFY updateStateChanged)
    Q_PROPERTY(bool updateInstalling READ updateInstalling NOTIFY updateStateChanged)
    Q_PROPERTY(QString latestVersion READ latestVersion NOTIFY updateStateChanged)
    Q_PROPERTY(QString updateStatusText READ updateStatusText NOTIFY updateStateChanged)
    Q_PROPERTY(int updateProgress READ updateProgress NOTIFY updateStateChanged)

public:
    explicit WidgetwickHost(bool packedAssets = false, bool layerShell = false, QObject *parent = nullptr);

    QString appVersion() const;

    bool isPlugged() const { return m_isPlugged; }
    bool isWindows() const {
#ifdef Q_OS_WIN
        return true;
#else
        return false;
#endif
    }
    bool isHyprland() const { return m_isHyprland; }
    bool isLayerShell() const { return m_isLayerShell; }
    bool desktopOccluded() const { return m_desktopOccluded; }
    bool pinnedToDesktop() const { return m_pinnedToDesktop; }
    void setPinnedToDesktop(bool pinned);

    bool lockedPosition() const { return m_lockedPosition; }
    void setLockedPosition(bool locked);

    bool launchAtStartup() const { return m_launchAtStartup; }
    void setLaunchAtStartup(bool enabled);

    QString weatherLocationName() const { return m_weatherLocationName; }
    double weatherLatitude() const { return m_weatherLat; }
    double weatherLongitude() const { return m_weatherLon; }
    bool usingPackedAssets() const { return m_usingPackedAssets; }

    bool updateAvailable() const { return m_updateAvailable; }
    bool updateChecking() const { return m_updateChecking; }
    bool updateInstalling() const { return m_updateInstalling; }
    QString latestVersion() const { return m_latestVersion; }
    QString updateStatusText() const { return m_updateStatusText; }
    int updateProgress() const { return m_updateProgress; }

    void registerMainWindow(QWindow *window);

    // Settings persistence
    Q_INVOKABLE QVariant loadSetting(const QString &key, const QVariant &defaultValue = QVariant()) const;
    Q_INVOKABLE void saveSetting(const QString &key, const QVariant &value);

    // Weather city lookup via Open-Meteo Geocoding API
    Q_INVOKABLE void searchWeatherCity(const QString &cityQuery);

    // GitHub Releases self-updater (Windows & Linux)
    Q_INVOKABLE void checkForUpdates();
    Q_INVOKABLE void installUpdate();
    Q_INVOKABLE void openReleasePage();

    // Async HTTP GET (replaces curl subprocesses)
    Q_INVOKABLE void httpGet(const QString &requestId, const QString &url);
    Q_INVOKABLE void httpGetEx(const QString &requestId, const QString &url, const QVariantMap &headers = QVariantMap());

    // Local secret storage (0600 JSON on POSIX, DPAPI-encrypted on Windows; never in stateJson/QSettings)
    Q_INVOKABLE bool saveSecret(const QString &key, const QString &value);
    Q_INVOKABLE bool hasSecret(const QString &key) const;
    Q_INVOKABLE QString loadSecret(const QString &key) const;
    Q_INVOKABLE void clearSecret(const QString &key);

    // Twitch OAuth2 Client Credentials token fetch (hardcoded strictly to id.twitch.tv/oauth2/token)
    Q_INVOKABLE void twitchFetchAppToken(const QString &requestId);

    // BBC World RSS news fetch (replaces fetch_news.py)
    Q_INVOKABLE void fetchNews();

    // Native AC power status (replaces /sys/class/power_supply shell call)
    Q_INVOKABLE void refreshPowerStatus();

    // Native PC health probe (replaces pc_health.py)
    Q_INVOKABLE void samplePcHealth();

    // Window helpers
    Q_INVOKABLE void applyDesktopPinning();
    Q_INVOKABLE void setExpandedOpen(bool open);
    Q_INVOKABLE void setInputMask(int x, int y, int width, int height);
    Q_INVOKABLE void clearInputMask();
    Q_INVOKABLE void resetWindowPosition();
    Q_INVOKABLE void resetWindowSize();
    Q_INVOKABLE void snapAspect16by9();
    Q_INVOKABLE void quitApp();

    // QAbstractNativeEventFilter (Windows HWND_BOTTOM enforcement)
    bool nativeEventFilter(const QByteArray &eventType, void *message, qintptr *result) override;

signals:
    void isPluggedChanged();
    void desktopOccludedChanged();
    void pinnedToDesktopChanged();
    void lockedPositionChanged();
    void launchAtStartupChanged();
    void weatherLocationChanged();
    void weatherCitySearchFinished(bool ok, const QString &message);
    void updateStateChanged();
    void httpFinished(const QString &requestId, bool ok, const QString &body);
    void httpFinishedEx(const QString &requestId, bool ok, int statusCode, const QString &body, int retryAfterSec);
    void twitchTokenReady(const QString &requestId, bool ok, const QString &accessToken, int expiresInSec, const QString &errorMsg);
    void newsReady(const QVariantList &items);
    void pcHealthReady(const QVariantMap &data);
    void toggleExpandedRequested();
    void toggleVisibleRequested();
    void resetWindowPositionRequested();
    void resetWindowSizeRequested();
    void snapAspect16by9Requested();
    void openWeatherSettingsRequested();

private:
    QString secretsFilePath() const;
    bool isAllowedSecretKey(const QString &key) const;
    QJsonObject readSecretsObject() const;
    bool writeSecretsObject(const QJsonObject &obj) const;
    QString protectSecretValue(const QString &plain) const;
    QString unprotectSecretValue(const QString &stored) const;

    QVariantList fallbackNews() const;
    void applyWindowFlagsNow();
    void applyHyprlandWindowState(bool applyGeometry);
    void initHyprlandEventWatcher();
    void updateHyprlandOcclusion();
    void updateWindowsOcclusion();
    void updateMacOcclusion();
    void setDesktopOccluded(bool occluded);
    QByteArray queryHyprlandSocket(const QByteArray &command) const;
    bool readStartupEnabled() const;
    bool isDirectoryWritable(const QString &dirPath) const;
    bool launchUpdateHelperAndQuit(const QString &archivePath);

    QNetworkAccessManager m_net;
    mutable QSettings m_settings;
    QWindow *m_mainWindow = nullptr;
    bool m_usingPackedAssets = false;
    bool m_isHyprland = false;
    bool m_isLayerShell = false;
    bool m_desktopOccluded = false;
    bool m_expandedOpen = false;
    bool m_hyprlandInitialApplied = false;
    bool m_isPlugged = true;
    bool m_pinnedToDesktop = true;
    bool m_lockedPosition = false;
    bool m_launchAtStartup = false;

    QString m_weatherLocationName = QStringLiteral("Berlin");
    double m_weatherLat = 52.52;
    double m_weatherLon = 13.41;

    // Self-updater state
    bool m_updateAvailable = false;
    bool m_updateChecking = false;
    bool m_updateInstalling = false;
    QString m_latestVersion;
    QString m_updateDownloadUrl;
    QString m_updateExpectedSha256;
    QString m_releasePageUrl = QStringLiteral("https://github.com/patthaturtle/Widgetwick/releases");
    QString m_updateStatusText = QStringLiteral("Click Check to look for updates.");
    int m_updateProgress = 0;
    QPointer<QNetworkReply> m_updateReply;

    // CPU sampling state (non-blocking delta between polls)
    quint64 m_prevIdle = 0;
    quint64 m_prevTotal = 0;
    bool m_hasCpuBaseline = false;
};
