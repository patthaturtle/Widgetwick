#include "WidgetwickHost.h"
#include "MacDesktopPin.h"

#include <QCoreApplication>
#include <QCryptographicHash>
#include <QDesktopServices>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QLocalSocket>
#include <QNetworkReply>
#include <QNetworkRequest>
#include <QProcess>
#include <QRegularExpression>
#include <QRegion>
#include <QStandardPaths>
#include <QTextStream>
#include <QTimer>
#include <QUrl>
#include <QUrlQuery>
#include <QVersionNumber>
#include <QXmlStreamReader>
#include <cmath>

#ifdef Q_OS_WIN
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <wincrypt.h>
#else
#include <cerrno>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#endif

#ifndef WIDGETWICK_VERSION
#define WIDGETWICK_VERSION "1.3.1"
#endif

static const char *kGitHubLatestReleaseApi =
    "https://api.github.com/repos/patthaturtle/Widgetwick/releases/latest";

WidgetwickHost::WidgetwickHost(bool packedAssets, bool layerShell, QObject *parent)
    : QObject(parent)
    , m_settings("Widgetwick", "Widgetwick")
    , m_usingPackedAssets(packedAssets)
    , m_isHyprland(!qEnvironmentVariable("HYPRLAND_INSTANCE_SIGNATURE").isEmpty())
    , m_isLayerShell(layerShell)
{
    m_pinnedToDesktop = m_settings.value("window/pinnedToDesktop", true).toBool();
    m_lockedPosition = m_settings.value("window/lockedPosition", false).toBool();
    m_weatherLocationName = m_settings.value("weather/name", QStringLiteral("Berlin")).toString();
    m_weatherLat = m_settings.value("weather/lat", 52.52).toDouble();
    m_weatherLon = m_settings.value("weather/lon", 13.41).toDouble();
    m_launchAtStartup = readStartupEnabled();
    m_updateStatusText = QStringLiteral("Current version: v%1").arg(appVersion());
    refreshPowerStatus();

    // Instant event-driven occlusion auto-sleep on Hyprland layer-shell (0% CPU when hidden behind windows!)
    if (m_isHyprland && m_isLayerShell) {
        initHyprlandEventWatcher();
        QTimer::singleShot(1500, this, &WidgetwickHost::updateHyprlandOcclusion);
    }

#ifdef Q_OS_WIN
    // Lightweight Win32 occlusion auto-sleep (0% CPU when covered by maximized apps or fullscreen games!)
    auto *winOccTimer = new QTimer(this);
    winOccTimer->setInterval(1500);
    connect(winOccTimer, &QTimer::timeout, this, &WidgetwickHost::updateWindowsOcclusion);
    winOccTimer->start();
#endif

    // Silent background update check shortly after launch
    QTimer::singleShot(8000, this, &WidgetwickHost::checkForUpdates);
}

QString WidgetwickHost::appVersion() const
{
    const QString v = QCoreApplication::applicationVersion().trimmed();
    return v.isEmpty() ? QStringLiteral(WIDGETWICK_VERSION) : v;
}

static double regionArea(const QRegion &reg)
{
    double area = 0.0;
    for (const QRect &r : reg) {
        area += double(r.width()) * double(r.height());
    }
    return area;
}

static constexpr double kFullOcclusionUncoveredTolerance = 0.02; // >= 98% covered = fully occluded

void WidgetwickHost::registerMainWindow(QWindow *window)
{
    m_mainWindow = window;
    applyWindowFlagsNow();
#ifdef Q_OS_MACOS
    installMacOcclusionObserver(m_mainWindow, [this](bool macOccluded) {
        setDesktopOccluded(m_pinnedToDesktop && !m_expandedOpen && macOccluded);
    });
    updateMacOcclusion();
#endif
}

void WidgetwickHost::setPinnedToDesktop(bool pinned)
{
    if (m_pinnedToDesktop == pinned) return;
    m_pinnedToDesktop = pinned;
    m_settings.setValue("window/pinnedToDesktop", pinned);
    emit pinnedToDesktopChanged();
    applyWindowFlagsNow();
    if (m_isHyprland && m_isLayerShell) {
        updateHyprlandOcclusion();
    } else {
        updateWindowsOcclusion();
        updateMacOcclusion();
    }
}

void WidgetwickHost::setLockedPosition(bool locked)
{
    if (m_lockedPosition == locked) return;
    m_lockedPosition = locked;
    m_settings.setValue("window/lockedPosition", locked);
    emit lockedPositionChanged();
}

bool WidgetwickHost::readStartupEnabled() const
{
#ifdef Q_OS_WIN
    QSettings runKey(QStringLiteral("HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run"),
                     QSettings::NativeFormat);
    return runKey.contains(QStringLiteral("Widgetwick"));
#else
    return false;
#endif
}

void WidgetwickHost::setLaunchAtStartup(bool enabled)
{
    if (m_launchAtStartup == enabled) return;
#ifdef Q_OS_WIN
    QSettings runKey(QStringLiteral("HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run"),
                     QSettings::NativeFormat);
    if (enabled) {
        const QString exePath = QDir::toNativeSeparators(QCoreApplication::applicationFilePath());
        runKey.setValue(QStringLiteral("Widgetwick"), QStringLiteral("\"%1\"").arg(exePath));
    } else {
        runKey.remove(QStringLiteral("Widgetwick"));
    }
    m_launchAtStartup = readStartupEnabled();
#else
    Q_UNUSED(enabled);
    m_launchAtStartup = false;
#endif
    emit launchAtStartupChanged();
}

QVariant WidgetwickHost::loadSetting(const QString &key, const QVariant &defaultValue) const
{
    return m_settings.value(key, defaultValue);
}

void WidgetwickHost::saveSetting(const QString &key, const QVariant &value)
{
    m_settings.setValue(key, value);
    if (key.startsWith(QLatin1String("window/"))) {
        m_settings.sync();
    }
    if (m_isHyprland && m_isLayerShell && key.startsWith(QLatin1String("window/"))) {
        QTimer::singleShot(120, this, &WidgetwickHost::updateHyprlandOcclusion);
    }
}

void WidgetwickHost::searchWeatherCity(const QString &cityQuery)
{
    const QString trimmed = cityQuery.trimmed();
    if (trimmed.isEmpty()) {
        emit weatherCitySearchFinished(false, QStringLiteral("Please enter a city name."));
        return;
    }

    QUrl url(QStringLiteral("https://geocoding-api.open-meteo.com/v1/search"));
    QUrlQuery query;
    query.addQueryItem(QStringLiteral("name"), trimmed);
    query.addQueryItem(QStringLiteral("count"), QStringLiteral("1"));
    query.addQueryItem(QStringLiteral("language"), QStringLiteral("en"));
    query.addQueryItem(QStringLiteral("format"), QStringLiteral("json"));
    url.setQuery(query);

    QNetworkRequest req{url};
    req.setHeader(QNetworkRequest::UserAgentHeader, QStringLiteral("Widgetwick/%1").arg(appVersion()));
    req.setTransferTimeout(8000);

    QNetworkReply *reply = m_net.get(req);
    connect(reply, &QNetworkReply::finished, this, [this, reply, trimmed]() {
        const bool ok = (reply->error() == QNetworkReply::NoError);
        const QByteArray raw = ok ? reply->readAll() : QByteArray();
        reply->deleteLater();

        if (!ok || raw.isEmpty()) {
            emit weatherCitySearchFinished(false, QStringLiteral("Could not reach weather geocoding service."));
            return;
        }

        const QJsonDocument doc = QJsonDocument::fromJson(raw);
        const QJsonArray results = doc.object().value(QStringLiteral("results")).toArray();
        if (results.isEmpty()) {
            emit weatherCitySearchFinished(false, QStringLiteral("No city found matching \"%1\".").arg(trimmed));
            return;
        }

        const QJsonObject first = results.first().toObject();
        const double lat = first.value(QStringLiteral("latitude")).toDouble(m_weatherLat);
        const double lon = first.value(QStringLiteral("longitude")).toDouble(m_weatherLon);
        const QString name = first.value(QStringLiteral("name")).toString(trimmed);
        const QString country = first.value(QStringLiteral("country_code")).toString();
        const QString display = country.isEmpty() ? name : QStringLiteral("%1, %2").arg(name, country);

        m_weatherLocationName = display;
        m_weatherLat = lat;
        m_weatherLon = lon;
        m_settings.setValue("weather/name", m_weatherLocationName);
        m_settings.setValue("weather/lat", m_weatherLat);
        m_settings.setValue("weather/lon", m_weatherLon);

        emit weatherLocationChanged();
        emit weatherCitySearchFinished(true, QStringLiteral("Weather updated to %1.").arg(display));
    });
}

void WidgetwickHost::checkForUpdates()
{
    if (m_updateChecking || m_updateInstalling) return;

    m_updateChecking = true;
    m_updateStatusText = QStringLiteral("Checking GitHub for updates...");
    emit updateStateChanged();

    QNetworkRequest req{QUrl(QString::fromLatin1(kGitHubLatestReleaseApi))};
    req.setHeader(QNetworkRequest::UserAgentHeader, QStringLiteral("Widgetwick/%1").arg(appVersion()));
    req.setRawHeader("Accept", "application/vnd.github+json");
    req.setAttribute(QNetworkRequest::RedirectPolicyAttribute, QNetworkRequest::NoLessSafeRedirectPolicy);
    req.setTransferTimeout(10000);

    QNetworkReply *reply = m_net.get(req);
    connect(reply, &QNetworkReply::finished, this, [this, reply]() {
        m_updateChecking = false;
        const bool ok = (reply->error() == QNetworkReply::NoError);
        const QByteArray raw = ok ? reply->readAll() : QByteArray();
        reply->deleteLater();

        if (!ok || raw.isEmpty()) {
            m_updateStatusText = QStringLiteral("Could not reach GitHub Releases.");
            emit updateStateChanged();
            return;
        }

        const QJsonObject obj = QJsonDocument::fromJson(raw).object();
        QString tag = obj.value(QStringLiteral("tag_name")).toString().trimmed();
        if (tag.startsWith(QLatin1Char('v'), Qt::CaseInsensitive)) {
            tag = tag.mid(1);
        }
        const QString htmlUrl = obj.value(QStringLiteral("html_url")).toString().trimmed();
        if (!htmlUrl.isEmpty()) {
            m_releasePageUrl = htmlUrl;
        }

        if (tag.isEmpty()) {
            m_updateStatusText = QStringLiteral("No published releases found.");
            emit updateStateChanged();
            return;
        }

        m_latestVersion = tag;
        const QVersionNumber currentVer = QVersionNumber::fromString(appVersion());
        const QVersionNumber latestVer = QVersionNumber::fromString(tag);

        if (latestVer > currentVer) {
#ifdef Q_OS_WIN
            const QString wantSuffix = QStringLiteral("-windows-x64.zip");
#else
            const QString wantSuffix = QStringLiteral("-linux-x64.tar.gz");
#endif
            QString downloadUrl;
            QString expectedSha256;
            const QJsonArray assets = obj.value(QStringLiteral("assets")).toArray();
            for (const QJsonValue &val : assets) {
                const QJsonObject asset = val.toObject();
                const QString name = asset.value(QStringLiteral("name")).toString().toLower();
                if (name.endsWith(wantSuffix)) {
                    const QString candidateUrl = asset.value(QStringLiteral("browser_download_url")).toString();
                    if (QUrl(candidateUrl).scheme().compare(QLatin1String("https"), Qt::CaseInsensitive) == 0) {
                        downloadUrl = candidateUrl;
                        QString digest = asset.value(QStringLiteral("digest")).toString().trimmed();
                        if (digest.startsWith(QLatin1String("sha256:"), Qt::CaseInsensitive)) {
                            digest = digest.mid(7).toLower();
                        }
                        static const QRegularExpression kSha256Re(QStringLiteral("^[0-9a-f]{64}$"));
                        if (kSha256Re.match(digest).hasMatch()) {
                            expectedSha256 = digest;
                        }
                    }
                    break;
                }
            }

            m_updateDownloadUrl = downloadUrl;
            m_updateExpectedSha256 = expectedSha256;
            m_updateAvailable = true;
            if (!downloadUrl.isEmpty()) {
                m_updateStatusText = QStringLiteral("New version v%1 is ready to install!").arg(tag);
            } else {
                m_updateStatusText = QStringLiteral("v%1 is out (download from GitHub Releases).").arg(tag);
            }
        } else {
            m_updateAvailable = false;
            m_updateDownloadUrl.clear();
            m_updateExpectedSha256.clear();
            m_updateStatusText = QStringLiteral("You are up to date (v%1).").arg(appVersion());
        }

        emit updateStateChanged();
    });
}

bool WidgetwickHost::isDirectoryWritable(const QString &dirPath) const
{
    const QString probePath = QDir(dirPath).filePath(
        QStringLiteral(".widgetwick_write_test_%1").arg(QCoreApplication::applicationPid()));
    QFile probe(probePath);
    if (!probe.open(QIODevice::WriteOnly)) {
        return false;
    }
    probe.close();
    probe.remove();
    return true;
}

void WidgetwickHost::installUpdate()
{
    if (m_updateInstalling || !m_updateAvailable) return;

    if (m_updateDownloadUrl.isEmpty()) {
        openReleasePage();
        return;
    }

    const QString appDir = QCoreApplication::applicationDirPath();
    if (!isDirectoryWritable(appDir)) {
        m_updateStatusText = QStringLiteral("Install folder is read-only — opening GitHub Releases.");
        emit updateStateChanged();
        openReleasePage();
        return;
    }

    const QString tempDir = QStandardPaths::writableLocation(QStandardPaths::TempLocation);
#ifdef Q_OS_WIN
    const QString archiveName = QStringLiteral("Widgetwick-update-%1.zip").arg(m_latestVersion);
#else
    const QString archiveName = QStringLiteral("Widgetwick-update-%1.tar.gz").arg(m_latestVersion);
#endif
    const QString archivePath = QDir(tempDir).filePath(archiveName);

    auto *outFile = new QFile(archivePath, this);
    if (!outFile->open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        outFile->deleteLater();
        m_updateStatusText = QStringLiteral("Could not create temporary download file.");
        emit updateStateChanged();
        return;
    }

    m_updateInstalling = true;
    m_updateProgress = 0;
    m_updateStatusText = QStringLiteral("Downloading v%1...").arg(m_latestVersion);
    emit updateStateChanged();

    QNetworkRequest req{QUrl(m_updateDownloadUrl)};
    req.setHeader(QNetworkRequest::UserAgentHeader, QStringLiteral("Widgetwick/%1").arg(appVersion()));
    req.setAttribute(QNetworkRequest::RedirectPolicyAttribute, QNetworkRequest::NoLessSafeRedirectPolicy);
    req.setTransferTimeout(60000);

    QNetworkReply *reply = m_net.get(req);
    m_updateReply = reply;

    connect(reply, &QNetworkReply::readyRead, this, [reply, outFile]() {
        if (outFile->isOpen()) {
            outFile->write(reply->readAll());
        }
    });

    connect(reply, &QNetworkReply::downloadProgress, this, [this](qint64 received, qint64 total) {
        if (total > 0) {
            const int pct = qBound(0, static_cast<int>((received * 100) / total), 100);
            if (pct != m_updateProgress) {
                m_updateProgress = pct;
                m_updateStatusText = QStringLiteral("Downloading v%1 (%2%)...").arg(m_latestVersion).arg(pct);
                emit updateStateChanged();
            }
        }
    });

    connect(reply, &QNetworkReply::finished, this, [this, reply, outFile, archivePath]() {
        if (outFile->isOpen()) {
            outFile->write(reply->readAll());
            outFile->flush();
            outFile->close();
        }
        const bool ok = (reply->error() == QNetworkReply::NoError);
        const QString errStr = reply->errorString();
        reply->deleteLater();
        outFile->deleteLater();

        if (!ok || QFileInfo(archivePath).size() < 100 * 1024) {
            QFile::remove(archivePath);
            m_updateInstalling = false;
            m_updateProgress = 0;
            m_updateStatusText = ok
                ? QStringLiteral("Downloaded update archive was incomplete.")
                : QStringLiteral("Download failed: %1").arg(errStr);
            emit updateStateChanged();
            return;
        }

        if (m_updateExpectedSha256.size() != 64) {
            QFile::remove(archivePath);
            m_updateInstalling = false;
            m_updateProgress = 0;
            m_updateStatusText = QStringLiteral("Release is missing a SHA-256 checksum — opening GitHub Releases.");
            emit updateStateChanged();
            openReleasePage();
            return;
        }

        QFile verifyFile(archivePath);
        if (!verifyFile.open(QIODevice::ReadOnly)) {
            QFile::remove(archivePath);
            m_updateInstalling = false;
            m_updateProgress = 0;
            m_updateStatusText = QStringLiteral("Could not verify downloaded update archive.");
            emit updateStateChanged();
            return;
        }
        QCryptographicHash hasher(QCryptographicHash::Sha256);
        hasher.addData(&verifyFile);
        verifyFile.close();
        const QString actualSha256 = QString::fromLatin1(hasher.result().toHex()).toLower();
        if (actualSha256 != m_updateExpectedSha256) {
            QFile::remove(archivePath);
            m_updateInstalling = false;
            m_updateProgress = 0;
            m_updateStatusText = QStringLiteral("Update checksum mismatch — download aborted.");
            emit updateStateChanged();
            return;
        }

        m_updateProgress = 100;
        m_updateStatusText = QStringLiteral("Extracting v%1 & restarting...").arg(m_latestVersion);
        emit updateStateChanged();

        if (!launchUpdateHelperAndQuit(archivePath)) {
            m_updateInstalling = false;
            m_updateStatusText = QStringLiteral("Could not launch updater — opening GitHub Releases.");
            emit updateStateChanged();
            openReleasePage();
        }
    });
}

bool WidgetwickHost::launchUpdateHelperAndQuit(const QString &archivePath)
{
    const qint64 pid = QCoreApplication::applicationPid();
    const QString appDir = QCoreApplication::applicationDirPath();
    const QString exePath = QCoreApplication::applicationFilePath();
    const QString tempDir = QStandardPaths::writableLocation(QStandardPaths::TempLocation);
    const QString stagingDir = QDir(tempDir).filePath(QStringLiteral("Widgetwick_update_stage_%1").arg(pid));

#ifdef Q_OS_WIN
    auto psQuote = [](const QString &s) {
        QString out = QDir::toNativeSeparators(s);
        out.replace(QLatin1Char('\''), QStringLiteral("''"));
        return QStringLiteral("'%1'").arg(out);
    };

    const QString scriptPath = QDir(tempDir).filePath(QStringLiteral("widgetwick_apply_update_%1.ps1").arg(pid));
    QFile sf(scriptPath);
    if (!sf.open(QIODevice::WriteOnly | QIODevice::Text | QIODevice::Truncate)) {
        return false;
    }

    QTextStream ts(&sf);
    ts << "$ErrorActionPreference = 'Stop'\n"
       << "try { Wait-Process -Id " << pid << " -Timeout 25 -ErrorAction SilentlyContinue } catch {}\n"
       << "Start-Sleep -Milliseconds 600\n"
       << "$archive = " << psQuote(archivePath) << "\n"
       << "$staging = " << psQuote(stagingDir) << "\n"
       << "$appDir  = " << psQuote(appDir) << "\n"
       << "$exePath = " << psQuote(exePath) << "\n"
       << "if (Test-Path $staging) { Remove-Item -Recurse -Force $staging }\n"
       << "Expand-Archive -Path $archive -DestinationPath $staging -Force\n"
       << "$src = Join-Path $staging 'Widgetwick'\n"
       << "if (-not (Test-Path $src)) { $src = $staging }\n"
       << "Copy-Item -Path (Join-Path $src '*') -Destination $appDir -Recurse -Force\n"
       << "Remove-Item -Force $archive -ErrorAction SilentlyContinue\n"
       << "Remove-Item -Recurse -Force $staging -ErrorAction SilentlyContinue\n"
       << "Start-Process -FilePath $exePath -WorkingDirectory $appDir\n"
       << "Remove-Item -Force $MyInvocation.MyCommand.Path -ErrorAction SilentlyContinue\n";
    sf.close();

    const bool started = QProcess::startDetached(
        QStringLiteral("powershell.exe"),
        QStringList{
            QStringLiteral("-NoProfile"),
            QStringLiteral("-ExecutionPolicy"), QStringLiteral("Bypass"),
            QStringLiteral("-WindowStyle"), QStringLiteral("Hidden"),
            QStringLiteral("-File"), QDir::toNativeSeparators(scriptPath)
        });
    if (!started) return false;
    QCoreApplication::quit();
    return true;
#else
    auto shQuote = [](QString s) {
        s.replace(QLatin1Char('\''), QStringLiteral("'\\''"));
        return QStringLiteral("'%1'").arg(s);
    };

    const QString scriptPath = QDir(tempDir).filePath(QStringLiteral("widgetwick_apply_update_%1.sh").arg(pid));
    QFile sf(scriptPath);
    if (!sf.open(QIODevice::WriteOnly | QIODevice::Text | QIODevice::Truncate)) {
        return false;
    }

    QTextStream ts(&sf);
    ts << "#!/bin/sh\n"
       << "set -e\n"
       << "PID=" << pid << "\n"
       << "i=0\n"
       << "while kill -0 \"$PID\" 2>/dev/null && [ \"$i\" -lt 60 ]; do\n"
       << "  sleep 0.25\n"
       << "  i=$((i + 1))\n"
       << "done\n"
       << "ARCHIVE=" << shQuote(archivePath) << "\n"
       << "STAGING=" << shQuote(stagingDir) << "\n"
       << "APPDIR=" << shQuote(appDir) << "\n"
       << "EXE=" << shQuote(exePath) << "\n"
       << "rm -rf \"$STAGING\"\n"
       << "mkdir -p \"$STAGING\"\n"
       << "tar -xzf \"$ARCHIVE\" -C \"$STAGING\"\n"
       << "SRC=\"$STAGING/Widgetwick\"\n"
       << "[ -d \"$SRC\" ] || SRC=\"$STAGING\"\n"
       << "cp -rf \"$SRC/.\" \"$APPDIR/\"\n"
       << "chmod +x \"$EXE\"\n"
       << "rm -rf \"$ARCHIVE\" \"$STAGING\"\n"
       << "nohup \"$EXE\" >/dev/null 2>&1 &\n"
       << "rm -f \"$0\"\n";
    sf.close();

    const bool started = QProcess::startDetached(QStringLiteral("/bin/sh"), QStringList{ scriptPath });
    if (!started) return false;
    QCoreApplication::quit();
    return true;
#endif
}

void WidgetwickHost::openReleasePage()
{
    QDesktopServices::openUrl(QUrl(m_releasePageUrl));
}

void WidgetwickHost::httpGet(const QString &requestId, const QString &url)
{
    const QUrl parsedUrl(url);
    if (!parsedUrl.isValid() || parsedUrl.scheme().compare(QLatin1String("https"), Qt::CaseInsensitive) != 0) {
        emit httpFinished(requestId, false, QString());
        return;
    }

    static constexpr qint64 kMaxResponseBytes = 2 * 1024 * 1024;
    QNetworkRequest req{parsedUrl};
    req.setHeader(QNetworkRequest::UserAgentHeader, QStringLiteral("Widgetwick/%1").arg(appVersion()));
    req.setAttribute(QNetworkRequest::RedirectPolicyAttribute, QNetworkRequest::NoLessSafeRedirectPolicy);
    req.setTransferTimeout(8000);

    QNetworkReply *reply = m_net.get(req);
    connect(reply, &QNetworkReply::finished, this, [this, reply, requestId]() {
        bool ok = (reply->error() == QNetworkReply::NoError);
        QString body;
        if (ok) {
            const QByteArray raw = reply->read(kMaxResponseBytes + 1);
            if (raw.size() > kMaxResponseBytes) {
                ok = false;
            } else {
                body = QString::fromUtf8(raw);
            }
        }
        reply->deleteLater();
        emit httpFinished(requestId, ok, body);
    });
}

void WidgetwickHost::httpGetEx(const QString &requestId, const QString &url, const QVariantMap &headers)
{
    const QUrl parsedUrl(url);
    if (!parsedUrl.isValid() || parsedUrl.scheme().compare(QLatin1String("https"), Qt::CaseInsensitive) != 0) {
        emit httpFinishedEx(requestId, false, 0, QString(), 0);
        return;
    }

    static constexpr qint64 kMaxResponseBytes = 2 * 1024 * 1024;
    QNetworkRequest req{parsedUrl};
    req.setHeader(QNetworkRequest::UserAgentHeader,
                  QStringLiteral("Widgetwick/%1 (https://github.com/patthaturtle/Widgetwick)").arg(appVersion()));
    req.setAttribute(QNetworkRequest::RedirectPolicyAttribute, QNetworkRequest::NoLessSafeRedirectPolicy);
    req.setTransferTimeout(8000);

    // Strict allow-list for custom headers to prevent smuggling Host/Cookie/etc.
    for (auto it = headers.constBegin(); it != headers.constEnd(); ++it) {
        const QString hName = it.key().trimmed();
        const QString hLower = hName.toLower();
        if (hLower == QLatin1String("accept") ||
            hLower == QLatin1String("client-id") ||
            hLower == QLatin1String("authorization")) {
            const QString hVal = it.value().toString().trimmed();
            if (!hVal.isEmpty() && !hVal.contains(QLatin1Char('\r')) && !hVal.contains(QLatin1Char('\n'))) {
                req.setRawHeader(hName.toUtf8(), hVal.toUtf8());
            }
        }
    }

    QNetworkReply *reply = m_net.get(req);
    connect(reply, &QNetworkReply::finished, this, [this, reply, requestId]() {
        const int statusCode = reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();
        bool ok = (reply->error() == QNetworkReply::NoError);

        int retryAfterSec = 0;
        const QByteArray retryHdr = reply->rawHeader("X-Rate-Limit-Retry-After-Seconds");
        const QByteArray stdRetryHdr = reply->rawHeader("Retry-After");
        const QByteArray chosenRetry = !retryHdr.isEmpty() ? retryHdr : stdRetryHdr;
        if (!chosenRetry.isEmpty()) {
            bool parsedOk = false;
            const int secs = chosenRetry.trimmed().toInt(&parsedOk);
            if (parsedOk && secs > 0) {
                retryAfterSec = qMin(secs, 3600);
            }
        }

        QString body;
        if (ok) {
            const QByteArray raw = reply->read(kMaxResponseBytes + 1);
            if (raw.size() > kMaxResponseBytes) {
                ok = false;
            } else {
                body = QString::fromUtf8(raw);
            }
        }
        reply->deleteLater();
        emit httpFinishedEx(requestId, ok, statusCode, body, retryAfterSec);
    });
}

QString WidgetwickHost::secretsFilePath() const
{
    const QString cfgDir = QStandardPaths::writableLocation(QStandardPaths::AppConfigLocation);
    return QDir(cfgDir).filePath(QStringLiteral("secrets.json"));
}

bool WidgetwickHost::isAllowedSecretKey(const QString &key) const
{
    return key == QLatin1String("twitch_client_id") ||
           key == QLatin1String("twitch_client_secret") ||
           key == QLatin1String("youtube_api_key");
}

QString WidgetwickHost::protectSecretValue(const QString &plain) const
{
#ifdef Q_OS_WIN
    const QByteArray inBytes = plain.toUtf8();
    DATA_BLOB inBlob{};
    inBlob.pbData = reinterpret_cast<BYTE *>(const_cast<char *>(inBytes.data()));
    inBlob.cbData = static_cast<DWORD>(inBytes.size());
    DATA_BLOB outBlob{};
    if (!CryptProtectData(&inBlob, L"Widgetwick", nullptr, nullptr, nullptr, 0, &outBlob)) {
        return QString();
    }
    const QByteArray enc(reinterpret_cast<const char *>(outBlob.pbData), static_cast<int>(outBlob.cbData));
    LocalFree(outBlob.pbData);
    return QStringLiteral("dpapi:") + QString::fromLatin1(enc.toBase64());
#else
    return plain;
#endif
}

QString WidgetwickHost::unprotectSecretValue(const QString &stored) const
{
#ifdef Q_OS_WIN
    if (!stored.startsWith(QLatin1String("dpapi:"))) {
        return stored;
    }
    const QByteArray enc = QByteArray::fromBase64(stored.mid(6).toLatin1());
    DATA_BLOB inBlob{};
    inBlob.pbData = reinterpret_cast<BYTE *>(const_cast<char *>(enc.data()));
    inBlob.cbData = static_cast<DWORD>(enc.size());
    DATA_BLOB outBlob{};
    if (!CryptUnprotectData(&inBlob, nullptr, nullptr, nullptr, nullptr, 0, &outBlob)) {
        return QString();
    }
    const QString plain = QString::fromUtf8(reinterpret_cast<const char *>(outBlob.pbData), static_cast<int>(outBlob.cbData));
    LocalFree(outBlob.pbData);
    return plain;
#else
    return stored;
#endif
}

QJsonObject WidgetwickHost::readSecretsObject() const
{
    QFile f(secretsFilePath());
    if (!f.open(QIODevice::ReadOnly)) {
        return QJsonObject();
    }
    const QJsonDocument doc = QJsonDocument::fromJson(f.readAll());
    return doc.isObject() ? doc.object() : QJsonObject();
}

bool WidgetwickHost::writeSecretsObject(const QJsonObject &obj) const
{
    const QString path = secretsFilePath();
    QDir().mkpath(QFileInfo(path).absolutePath());
    const QByteArray payload = QJsonDocument(obj).toJson(QJsonDocument::Compact);
#ifndef Q_OS_WIN
    const QString tmpPath = path + QStringLiteral(".tmp");
    const QByteArray tmpNative = QFile::encodeName(tmpPath);
    const QByteArray dstNative = QFile::encodeName(path);
    const int fd = ::open(tmpNative.constData(), O_WRONLY | O_CREAT | O_TRUNC, S_IRUSR | S_IWUSR);
    if (fd < 0) {
        return false;
    }
    if (::fchmod(fd, S_IRUSR | S_IWUSR) != 0) {
        ::close(fd);
        ::unlink(tmpNative.constData());
        return false;
    }
    const char *ptr = payload.constData();
    qint64 remaining = payload.size();
    while (remaining > 0) {
        const ssize_t n = ::write(fd, ptr, static_cast<size_t>(remaining));
        if (n < 0) {
            if (errno == EINTR) continue;
            ::close(fd);
            ::unlink(tmpNative.constData());
            return false;
        }
        ptr += n;
        remaining -= n;
    }
    if (::close(fd) != 0) {
        ::unlink(tmpNative.constData());
        return false;
    }
    if (::rename(tmpNative.constData(), dstNative.constData()) != 0) {
        ::unlink(tmpNative.constData());
        return false;
    }
    return true;
#else
    QFile f(path);
    if (!f.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        return false;
    }
    const qint64 written = f.write(payload);
    const bool flushed = f.flush();
    f.close();
    return written == payload.size() && flushed;
#endif
}

bool WidgetwickHost::saveSecret(const QString &key, const QString &value)
{
    if (!isAllowedSecretKey(key)) return false;
    const QString trimmed = value.trimmed();
    QJsonObject obj = readSecretsObject();
    if (trimmed.isEmpty()) {
        obj.remove(key);
        return writeSecretsObject(obj);
    }
    const QString encoded = protectSecretValue(trimmed);
    if (encoded.isEmpty()) return false;
    obj.insert(key, encoded);
    return writeSecretsObject(obj);
}

bool WidgetwickHost::hasSecret(const QString &key) const
{
    if (!isAllowedSecretKey(key)) return false;
    const QJsonObject obj = readSecretsObject();
    return obj.contains(key) && !obj.value(key).toString().isEmpty();
}

QString WidgetwickHost::loadSecret(const QString &key) const
{
    if (!isAllowedSecretKey(key)) return QString();
    const QJsonObject obj = readSecretsObject();
    const QString raw = obj.value(key).toString();
    if (raw.isEmpty()) return QString();
    return unprotectSecretValue(raw);
}

void WidgetwickHost::clearSecret(const QString &key)
{
    if (!isAllowedSecretKey(key)) return;
    QJsonObject obj = readSecretsObject();
    obj.remove(key);
    writeSecretsObject(obj);
}

void WidgetwickHost::twitchFetchAppToken(const QString &requestId)
{
    const QString clientId = loadSecret(QStringLiteral("twitch_client_id"));
    const QString clientSecret = loadSecret(QStringLiteral("twitch_client_secret"));
    if (clientId.isEmpty() || clientSecret.isEmpty()) {
        emit twitchTokenReady(requestId, false, QString(), 0,
                              QStringLiteral("Twitch Client ID or Secret not configured."));
        return;
    }

    QUrlQuery form;
    form.addQueryItem(QStringLiteral("client_id"), clientId);
    form.addQueryItem(QStringLiteral("client_secret"), clientSecret);
    form.addQueryItem(QStringLiteral("grant_type"), QStringLiteral("client_credentials"));

    QNetworkRequest req{QUrl(QStringLiteral("https://id.twitch.tv/oauth2/token"))};
    req.setHeader(QNetworkRequest::ContentTypeHeader, QStringLiteral("application/x-www-form-urlencoded"));
    req.setHeader(QNetworkRequest::UserAgentHeader,
                  QStringLiteral("Widgetwick/%1 (https://github.com/patthaturtle/Widgetwick)").arg(appVersion()));
    req.setAttribute(QNetworkRequest::RedirectPolicyAttribute, QNetworkRequest::NoLessSafeRedirectPolicy);
    req.setTransferTimeout(8000);

    QNetworkReply *reply = m_net.post(req, form.toString(QUrl::FullyEncoded).toUtf8());
    connect(reply, &QNetworkReply::finished, this, [this, reply, requestId]() {
        static constexpr qint64 kMaxTokenBytes = 64 * 1024;
        const bool netOk = (reply->error() == QNetworkReply::NoError);
        const QByteArray raw = reply->read(kMaxTokenBytes);
        const int statusCode = reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();
        reply->deleteLater();

        if (!netOk || raw.isEmpty()) {
            emit twitchTokenReady(requestId, false, QString(), 0,
                                  QStringLiteral("Twitch auth failed (HTTP %1).").arg(statusCode));
            return;
        }
        const QJsonObject obj = QJsonDocument::fromJson(raw).object();
        const QString token = obj.value(QStringLiteral("access_token")).toString();
        const int expiresIn = obj.value(QStringLiteral("expires_in")).toInt(3600);
        if (token.isEmpty()) {
            emit twitchTokenReady(requestId, false, QString(), 0,
                                  QStringLiteral("Twitch auth returned no token."));
            return;
        }
        emit twitchTokenReady(requestId, true, token, expiresIn, QString());
    });
}

QVariantList WidgetwickHost::fallbackNews() const
{
    QVariantList items;
    auto add = [&](const QString &title, const QString &desc) {
        QVariantMap m;
        m.insert("title", title);
        m.insert("desc", desc);
        items.append(m);
    };
    add("Global merchant ships report calm seas on international trade routes",
        "Trade caravans and merchant fleets continue regular voyages across the eastern sea.");
    add("Astronomers record bright meteor shower visible across northern hemisphere",
        "Stargazers and travelers witnessed streaks of emerald light across the night sky.");
    add("Harvest festivals reported with record yields across neighboring valleys",
        "Farmers celebrate bountiful grain and apple harvests as autumn draws to a close.");
    return items;
}

void WidgetwickHost::fetchNews()
{
    QNetworkRequest req{QUrl(QStringLiteral("https://feeds.bbci.co.uk/news/world/rss.xml"))};
    req.setHeader(QNetworkRequest::UserAgentHeader, QStringLiteral("Widgetwick/%1").arg(appVersion()));
    req.setTransferTimeout(8000);

    QNetworkReply *reply = m_net.get(req);
    connect(reply, &QNetworkReply::finished, this, [this, reply]() {
        QVariantList items;
        if (reply->error() == QNetworkReply::NoError) {
            const QByteArray raw = reply->readAll();
            QXmlStreamReader xml(raw);
            bool inItem = false;
            QString curTitle;
            QString curDesc;

            while (!xml.atEnd()) {
                xml.readNext();
                if (xml.isStartElement()) {
                    const QStringView name = xml.name();
                    if (name == u"item") {
                        inItem = true;
                        curTitle.clear();
                        curDesc.clear();
                    } else if (inItem && name == u"title") {
                        curTitle = xml.readElementText().trimmed();
                    } else if (inItem && name == u"description") {
                        curDesc = xml.readElementText().trimmed();
                    }
                } else if (xml.isEndElement() && xml.name() == u"item") {
                    inItem = false;
                    if (curTitle.size() > 6 && curTitle != QLatin1String("BBC News")) {
                        QVariantMap m;
                        m.insert("title", curTitle);
                        m.insert("desc", curDesc);
                        items.append(m);
                        if (items.size() >= 20) break;
                    }
                }
            }
        }
        reply->deleteLater();
        if (items.isEmpty()) {
            items = fallbackNews();
        }
        emit newsReady(items);
    });
}

void WidgetwickHost::refreshPowerStatus()
{
    bool plugged = true;
#ifdef Q_OS_WIN
    SYSTEM_POWER_STATUS sps{};
    if (GetSystemPowerStatus(&sps)) {
        // 0 = offline (battery), 1 = online (AC), 255 = unknown/desktop
        plugged = (sps.ACLineStatus != 0);
    }
#elif defined(Q_OS_LINUX)
    const QStringList candidates = {
        QStringLiteral("/sys/class/power_supply/AC/online"),
        QStringLiteral("/sys/class/power_supply/ACAD/online"),
        QStringLiteral("/sys/class/power_supply/AC0/online")
    };
    for (const QString &p : candidates) {
        QFile f(p);
        if (f.open(QIODevice::ReadOnly | QIODevice::Text)) {
            plugged = (QString::fromUtf8(f.readAll()).trimmed() == QLatin1String("1"));
            break;
        }
    }
#endif
    if (m_isPlugged != plugged) {
        m_isPlugged = plugged;
        emit isPluggedChanged();
    }
}

void WidgetwickHost::samplePcHealth()
{
    int cpuPct = 0;
    double ramUsedGb = 0.0;
    double ramTotalGb = 0.0;
    int ramPct = 0;
    int cpuTemp = -1;
    int gpuTemp = -1;
    int nvmeTemp = -1;

#ifdef Q_OS_WIN
    // Non-blocking CPU usage delta via GetSystemTimes
    FILETIME idleFt{}, kernelFt{}, userFt{};
    if (GetSystemTimes(&idleFt, &kernelFt, &userFt)) {
        auto toU64 = [](const FILETIME &ft) -> quint64 {
            return (static_cast<quint64>(ft.dwHighDateTime) << 32) | ft.dwLowDateTime;
        };
        const quint64 idle = toU64(idleFt);
        const quint64 total = toU64(kernelFt) + toU64(userFt);
        if (m_hasCpuBaseline && total > m_prevTotal) {
            const quint64 dt = total - m_prevTotal;
            const quint64 di = (idle >= m_prevIdle) ? (idle - m_prevIdle) : 0;
            cpuPct = qBound(0, static_cast<int>(std::llround(100.0 * double(dt - di) / double(dt))), 100);
        }
        m_prevIdle = idle;
        m_prevTotal = total;
        m_hasCpuBaseline = true;
    }

    // RAM via GlobalMemoryStatusEx
    MEMORYSTATUSEX mem{};
    mem.dwLength = sizeof(mem);
    if (GlobalMemoryStatusEx(&mem)) {
        const double totalBytes = double(mem.ullTotalPhys);
        const double usedBytes = double(mem.ullTotalPhys - mem.ullAvailPhys);
        ramTotalGb = std::round((totalBytes / 1073741824.0) * 10.0) / 10.0;
        ramUsedGb = std::round((usedBytes / 1073741824.0) * 10.0) / 10.0;
        ramPct = static_cast<int>(mem.dwMemoryLoad);
    }
#elif defined(Q_OS_LINUX)
    // Non-blocking CPU usage delta via /proc/stat
    {
        QFile f(QStringLiteral("/proc/stat"));
        if (f.open(QIODevice::ReadOnly | QIODevice::Text)) {
            const QString line = QString::fromUtf8(f.readLine()).trimmed();
            const QStringList parts = line.split(QRegularExpression("\\s+"), Qt::SkipEmptyParts);
            if (parts.size() >= 5) {
                quint64 total = 0;
                for (int i = 1; i < parts.size(); ++i) {
                    total += parts[i].toULongLong();
                }
                const quint64 idle = parts[4].toULongLong() + (parts.size() > 5 ? parts[5].toULongLong() : 0);
                if (m_hasCpuBaseline && total > m_prevTotal) {
                    const quint64 dt = total - m_prevTotal;
                    const quint64 di = (idle >= m_prevIdle) ? (idle - m_prevIdle) : 0;
                    cpuPct = qBound(0, static_cast<int>(std::llround(100.0 * double(dt - di) / double(dt))), 100);
                }
                m_prevIdle = idle;
                m_prevTotal = total;
                m_hasCpuBaseline = true;
            }
        }
    }

    // RAM via /proc/meminfo (readAll() required because procfs files report size() == 0 so atEnd() is true immediately!)
    {
        QFile f(QStringLiteral("/proc/meminfo"));
        if (f.open(QIODevice::ReadOnly | QIODevice::Text)) {
            quint64 memTotalKb = 0;
            quint64 memAvailKb = 0;
            bool hasAvail = false;
            quint64 memFreeKb = 0;
            const QStringList lines = QString::fromUtf8(f.readAll()).split('\n', Qt::SkipEmptyParts);
            for (const QString &line : lines) {
                const int colon = line.indexOf(':');
                if (colon <= 0) continue;
                const QString key = line.left(colon);
                const QString valStr = line.mid(colon + 1).trimmed().section(' ', 0, 0);
                if (key == QLatin1String("MemTotal")) memTotalKb = valStr.toULongLong();
                else if (key == QLatin1String("MemAvailable")) { memAvailKb = valStr.toULongLong(); hasAvail = true; }
                else if (key == QLatin1String("MemFree")) memFreeKb = valStr.toULongLong();
            }
            if (memTotalKb > 0) {
                const quint64 avail = hasAvail ? memAvailKb : memFreeKb;
                const quint64 usedKb = (memTotalKb > avail) ? (memTotalKb - avail) : 0;
                ramUsedGb = std::round((double(usedKb) / 1048576.0) * 10.0) / 10.0;
                ramTotalGb = std::round((double(memTotalKb) / 1048576.0) * 10.0) / 10.0;
                ramPct = qBound(0, static_cast<int>(std::llround(100.0 * double(usedKb) / double(memTotalKb))), 100);
            }
        }
    }

    // Temps via /sys/class/hwmon
    {
        int fallbackTemp = -1;
        QDir hwmonDir(QStringLiteral("/sys/class/hwmon"));
        const QStringList entries = hwmonDir.entryList(QStringList{QStringLiteral("hwmon*")}, QDir::Dirs, QDir::Name);
        for (const QString &entry : entries) {
            const QString base = hwmonDir.filePath(entry);
            QFile nf(base + "/name");
            if (!nf.open(QIODevice::ReadOnly | QIODevice::Text)) continue;
            const QString name = QString::fromUtf8(nf.readAll()).trimmed().toLower();
            QDir d(base);
            const QStringList tfiles = d.entryList(QStringList{QStringLiteral("temp*_input")}, QDir::Files, QDir::Name);
            for (const QString &tf : tfiles) {
                QFile f(d.filePath(tf));
                if (!f.open(QIODevice::ReadOnly | QIODevice::Text)) continue;
                bool ok = false;
                const double val = QString::fromUtf8(f.readAll()).trimmed().toLongLong(&ok) / 1000.0;
                if (!ok || val <= 5.0 || val > 130.0) continue;

                QString lbl;
                QString lblPath = d.filePath(tf);
                lblPath.replace("_input", "_label");
                QFile lf(lblPath);
                if (lf.open(QIODevice::ReadOnly | QIODevice::Text)) {
                    lbl = QString::fromUtf8(lf.readAll()).trimmed().toLower();
                }

                const int rounded = static_cast<int>(std::llround(val));
                if (name == "coretemp" || name == "k10temp" || name == "zenpower" || name == "cpu_thermal") {
                    if (lbl.contains("package") || lbl.contains("tctl") || lbl.contains("tdie") || cpuTemp < 0)
                        cpuTemp = rounded;
                } else if (name == "thinkpad" && (lbl.contains("cpu") || cpuTemp < 0)) {
                    if (cpuTemp < 0) cpuTemp = rounded;
                } else if (name == "amdgpu" || name == "nouveau" || name == "radeon") {
                    if (lbl.contains("edge") || lbl.contains("junction") || gpuTemp < 0)
                        gpuTemp = rounded;
                } else if (name == "nvme" && nvmeTemp < 0) {
                    nvmeTemp = rounded;
                } else if (name == "acpitz" && fallbackTemp < 0) {
                    fallbackTemp = rounded;
                }
            }
        }
        if (cpuTemp < 0) cpuTemp = fallbackTemp;
    }
#endif

    QVariantMap out;
    out.insert("cpu", cpuPct);
    out.insert("ramUsedGb", ramUsedGb);
    out.insert("ramTotalGb", ramTotalGb);
    out.insert("ramPct", ramPct);
    out.insert("cpuTemp", cpuTemp);
    out.insert("gpuTemp", gpuTemp);
    out.insert("nvmeTemp", nvmeTemp);
    emit pcHealthReady(out);
}

void WidgetwickHost::applyDesktopPinning()
{
    applyWindowFlagsNow();
}

void WidgetwickHost::setExpandedOpen(bool open)
{
    if (m_expandedOpen == open) return;
    m_expandedOpen = open;
    if (m_expandedOpen) {
        setDesktopOccluded(false);
    } else if (m_isHyprland && m_isLayerShell) {
        updateHyprlandOcclusion();
    } else {
        updateWindowsOcclusion();
        updateMacOcclusion();
    }
}

void WidgetwickHost::updateMacOcclusion()
{
#ifdef Q_OS_MACOS
    if (!m_pinnedToDesktop || m_expandedOpen || !m_mainWindow || !m_mainWindow->isVisible()) {
        setDesktopOccluded(false);
        return;
    }
    setDesktopOccluded(isMacWindowOccluded(m_mainWindow));
#endif
}

void WidgetwickHost::updateWindowsOcclusion()
{
#ifdef Q_OS_WIN
    if (!m_pinnedToDesktop || m_expandedOpen || !m_mainWindow || !m_mainWindow->isVisible()) {
        setDesktopOccluded(false);
        return;
    }

    HWND myHwnd = reinterpret_cast<HWND>(m_mainWindow->winId());
    if (!myHwnd) return;

    RECT myRect{};
    if (!GetWindowRect(myHwnd, &myRect)) {
        setDesktopOccluded(false);
        return;
    }

    const long myW = myRect.right - myRect.left;
    const long myH = myRect.bottom - myRect.top;
    if (myW <= 0 || myH <= 0) {
        setDesktopOccluded(false);
        return;
    }

    // Dynamically resolve DwmGetWindowAttribute to skip cloaked UWP / other-virtual-desktop windows
    using DwmGetAttrFn = HRESULT(WINAPI *)(HWND, DWORD, PVOID, DWORD);
    static DwmGetAttrFn s_dwmGetAttr = []() -> DwmGetAttrFn {
        HMODULE mod = LoadLibraryW(L"dwmapi.dll");
        return mod ? reinterpret_cast<DwmGetAttrFn>(GetProcAddress(mod, "DwmGetWindowAttribute")) : nullptr;
    }();

    struct EnumCtx {
        HWND myHwnd;
        QRegion visible;
        DwmGetAttrFn dwmGetAttr;
    };
    EnumCtx ctx{myHwnd, QRegion(myRect.left, myRect.top, myW, myH), s_dwmGetAttr};

    // EnumWindows walks top-to-bottom in exact Z-order; stop as soon as we reach our own HWND.
    EnumWindows([](HWND hwnd, LPARAM lParam) -> BOOL {
        auto *c = reinterpret_cast<EnumCtx *>(lParam);
        if (hwnd == c->myHwnd) return FALSE;
        if (!IsWindowVisible(hwnd) || IsIconic(hwnd)) return TRUE;

        const LONG_PTR exStyle = GetWindowLongPtrW(hwnd, GWL_EXSTYLE);
        if (exStyle & WS_EX_TRANSPARENT) return TRUE;
        if (exStyle & WS_EX_LAYERED) {
            BYTE alpha = 255;
            DWORD flags = 0;
            if (GetLayeredWindowAttributes(hwnd, nullptr, &alpha, &flags) && (flags & LWA_ALPHA) && alpha < 200) {
                return TRUE;
            }
        }

        if (c->dwmGetAttr) {
            DWORD cloaked = 0;
            constexpr DWORD kDwmwaCloaked = 14;
            if (SUCCEEDED(c->dwmGetAttr(hwnd, kDwmwaCloaked, &cloaked, sizeof(cloaked))) && cloaked != 0) {
                return TRUE;
            }
        }

        wchar_t cls[64] = {};
        if (GetClassNameW(hwnd, cls, 64) > 0) {
            if (wcscmp(cls, L"Progman") == 0 ||
                wcscmp(cls, L"WorkerW") == 0 ||
                wcscmp(cls, L"Shell_TrayWnd") == 0 ||
                wcscmp(cls, L"Shell_SecondaryTrayWnd") == 0) {
                return TRUE;
            }
        }

        RECT r{};
        if (!GetWindowRect(hwnd, &r)) return TRUE;
        const int rw = r.right - r.left;
        const int rh = r.bottom - r.top;
        if (rw <= 0 || rh <= 0) return TRUE;

        c->visible -= QRegion(r.left, r.top, rw, rh);
        return c->visible.isEmpty() ? FALSE : TRUE;
    }, reinterpret_cast<LPARAM>(&ctx));

    const double myArea = double(myW) * double(myH);
    const bool occluded = ctx.visible.isEmpty() || (regionArea(ctx.visible) <= myArea * kFullOcclusionUncoveredTolerance);
    setDesktopOccluded(occluded);
#endif
}

void WidgetwickHost::setDesktopOccluded(bool occluded)
{
    if (m_desktopOccluded == occluded) return;
    m_desktopOccluded = occluded;
    emit desktopOccludedChanged();
}

QByteArray WidgetwickHost::queryHyprlandSocket(const QByteArray &command) const
{
#ifdef Q_OS_LINUX
    const QString xdg = qEnvironmentVariable("XDG_RUNTIME_DIR");
    const QString sig = qEnvironmentVariable("HYPRLAND_INSTANCE_SIGNATURE");
    if (xdg.isEmpty() || sig.isEmpty()) return {};

    QLocalSocket sock;
    sock.connectToServer(QStringLiteral("%1/hypr/%2/.socket.sock").arg(xdg, sig));
    if (!sock.waitForConnected(200)) return {};
    sock.write(command);
    sock.flush();
    QByteArray out;
    while (sock.waitForReadyRead(250)) {
        out.append(sock.readAll());
    }
    return out;
#else
    Q_UNUSED(command);
    return {};
#endif
}

void WidgetwickHost::initHyprlandEventWatcher()
{
#ifdef Q_OS_LINUX
    const QString xdg = qEnvironmentVariable("XDG_RUNTIME_DIR");
    const QString sig = qEnvironmentVariable("HYPRLAND_INSTANCE_SIGNATURE");
    if (xdg.isEmpty() || sig.isEmpty()) return;

    auto *sock = new QLocalSocket(this);
    auto *debounce = new QTimer(this);
    debounce->setSingleShot(true);
    debounce->setInterval(80);
    connect(debounce, &QTimer::timeout, this, &WidgetwickHost::updateHyprlandOcclusion);

    connect(sock, &QLocalSocket::readyRead, this, [sock, debounce]() {
        const QByteArray chunk = sock->readAll();
        const QList<QByteArray> lines = chunk.split('\n');
        for (const QByteArray &ln : lines) {
            if (ln.startsWith("workspace>>") ||
                ln.startsWith("workspacev2>>") ||
                ln.startsWith("openwindow>>") ||
                ln.startsWith("closewindow>>") ||
                ln.startsWith("movewindow>>") ||
                ln.startsWith("movewindowv2>>") ||
                ln.startsWith("fullscreen>>") ||
                ln.startsWith("changefloatingmode>>") ||
                ln.startsWith("activewindow>>") ||
                ln.startsWith("focusedmon>>")) {
                debounce->start();
                break;
            }
        }
    });

    sock->connectToServer(QStringLiteral("%1/hypr/%2/.socket2.sock").arg(xdg, sig));
#endif
}

void WidgetwickHost::updateHyprlandOcclusion()
{
#ifdef Q_OS_LINUX
    if (!m_isHyprland || !m_isLayerShell || !m_pinnedToDesktop || m_expandedOpen) {
        setDesktopOccluded(false);
        return;
    }

    const QByteArray wsRaw = queryHyprlandSocket("j/activeworkspace");
    if (wsRaw.isEmpty()) return;
    const QJsonObject ws = QJsonDocument::fromJson(wsRaw).object();
    const int wsId = ws.value(QStringLiteral("id")).toInt(-1);
    const int winCount = ws.value(QStringLiteral("windows")).toInt(0);
    const bool hasFs = ws.value(QStringLiteral("hasfullscreen")).toBool(false);

    if (winCount <= 0) {
        setDesktopOccluded(false);
        return;
    }
    if (hasFs) {
        setDesktopOccluded(true);
        return;
    }

    // Subtract every visible window on the active workspace from the widget rect;
    // only pause when >= 98% covered (fully buried, even across multiple tiled windows).
    const QByteArray clRaw = queryHyprlandSocket("j/clients");
    if (clRaw.isEmpty()) return;

    const int wx = m_settings.value("window/x", 80).toInt();
    const int wy = m_settings.value("window/y", 80).toInt();
    const int ww = qMax(384, m_settings.value("window/width", 640).toInt());
    const int wh = qMax(216, m_settings.value("window/height", 360).toInt());
    const double widgetArea = double(ww) * double(wh);
    QRegion visible(wx, wy, ww, wh);

    const QJsonArray clients = QJsonDocument::fromJson(clRaw).array();
    for (const QJsonValue &val : clients) {
        const QJsonObject c = val.toObject();
        if (!c.value(QStringLiteral("mapped")).toBool() || c.value(QStringLiteral("hidden")).toBool()) continue;
        if (c.value(QStringLiteral("workspace")).toObject().value(QStringLiteral("id")).toInt(-999) != wsId) continue;

        const QJsonArray at = c.value(QStringLiteral("at")).toArray();
        const QJsonArray sz = c.value(QStringLiteral("size")).toArray();
        if (at.size() < 2 || sz.size() < 2) continue;

        const int cx = at[0].toInt();
        const int cy = at[1].toInt();
        const int cw = sz[0].toInt();
        const int ch = sz[1].toInt();
        if (cw <= 0 || ch <= 0) continue;

        visible -= QRegion(cx, cy, cw, ch);
        if (visible.isEmpty()) break;
    }

    const bool occluded = visible.isEmpty() || (regionArea(visible) <= widgetArea * kFullOcclusionUncoveredTolerance);
    setDesktopOccluded(occluded);
#endif
}

void WidgetwickHost::setInputMask(int x, int y, int width, int height)
{
    if (!m_mainWindow) return;
    const int w = qMax(1, width);
    const int h = qMax(1, height);
    m_mainWindow->setMask(QRegion(x, y, w, h));
}

void WidgetwickHost::clearInputMask()
{
    if (!m_mainWindow) return;
    m_mainWindow->setMask(QRegion());
}

void WidgetwickHost::resetWindowPosition()
{
    m_settings.setValue("window/x", 80);
    m_settings.setValue("window/y", 80);
    m_settings.setValue("window/width", 640);
    m_settings.setValue("window/height", 360);
    m_settings.sync();
    emit resetWindowPositionRequested();
}

void WidgetwickHost::resetWindowSize()
{
    emit resetWindowSizeRequested();
}

void WidgetwickHost::snapAspect16by9()
{
    emit snapAspect16by9Requested();
}

void WidgetwickHost::applyWindowFlagsNow()
{
    if (!m_mainWindow) return;

#ifdef Q_OS_WIN
    HWND hwnd = reinterpret_cast<HWND>(m_mainWindow->winId());
    if (!hwnd) return;
    // Tool window style: keeps the desktop widget out of Alt+Tab and the taskbar
    LONG_PTR exStyle = GetWindowLongPtrW(hwnd, GWL_EXSTYLE);
    exStyle = (exStyle | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW;
    SetWindowLongPtrW(hwnd, GWL_EXSTYLE, exStyle);

    if (m_pinnedToDesktop) {
        SetWindowPos(hwnd, HWND_BOTTOM, 0, 0, 0, 0,
                     SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED);
    } else {
        SetWindowPos(hwnd, HWND_NOTOPMOST, 0, 0, 0, 0,
                     SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED);
    }
#elif defined(Q_OS_MACOS)
    applyMacDesktopPinning(m_mainWindow, m_pinnedToDesktop);
#else
    if (m_isLayerShell) {
        // LayerShellQt owns layer stacking (LayerBottom / LayerTop) directly via MainLayerShell.qml
        return;
    }
    if (m_isHyprland) {
        // On Hyprland without layer-shell-qt, keep standard frameless window and manage
        // floating / exact placement / workspace pinning via Hyprland IPC (hyprctl)
        const bool applyGeom = !m_hyprlandInitialApplied;
        m_hyprlandInitialApplied = true;
        QTimer::singleShot(applyGeom ? 350 : 60, this, [this, applyGeom]() {
            applyHyprlandWindowState(applyGeom);
        });
        return;
    }
    Qt::WindowFlags flags = Qt::FramelessWindowHint | Qt::Window;
    if (m_pinnedToDesktop) {
        flags |= Qt::WindowStaysOnBottomHint;
    }
    if (m_mainWindow->flags() != flags) {
        const bool wasVisible = m_mainWindow->isVisible();
        m_mainWindow->setFlags(flags);
        if (wasVisible) m_mainWindow->show();
    }
#endif
}

void WidgetwickHost::applyHyprlandWindowState(bool applyGeometry)
{
#ifdef Q_OS_LINUX
    if (!m_isHyprland || m_isLayerShell) return;

    const qint64 myPid = QCoreApplication::applicationPid();
    auto *proc = new QProcess(this);
    connect(proc, QOverload<int, QProcess::ExitStatus>::of(&QProcess::finished),
            this, [this, proc, myPid, applyGeometry](int exitCode, QProcess::ExitStatus) {
        const QByteArray raw = proc->readAllStandardOutput();
        proc->deleteLater();
        if (exitCode != 0 || raw.isEmpty()) return;

        const QJsonArray clients = QJsonDocument::fromJson(raw).array();
        QString addr;
        bool isFloating = false;
        bool isPinned = false;
        for (const QJsonValue &val : clients) {
            const QJsonObject c = val.toObject();
            if (c.value(QStringLiteral("pid")).toVariant().toLongLong() == myPid &&
                c.value(QStringLiteral("title")).toString() == QLatin1String("Widgetwick")) {
                addr = c.value(QStringLiteral("address")).toString();
                isFloating = c.value(QStringLiteral("floating")).toBool();
                isPinned = c.value(QStringLiteral("pinned")).toBool();
                break;
            }
        }
        static const QRegularExpression kHexAddrRe(QStringLiteral("^0x[0-9a-fA-F]+$"));
        if (addr.isEmpty() || !kHexAddrRe.match(addr).hasMatch()) return;

        const QString sel = QStringLiteral("address:%1").arg(addr);
        QStringList cmds;
        if (!isFloating) {
            cmds << QStringLiteral("dispatch setfloating %1").arg(sel);
        }
        if (applyGeometry) {
            const int wx = m_settings.value("window/x", 80).toInt();
            const int wy = m_settings.value("window/y", 80).toInt();
            const int ww = qMax(384, m_settings.value("window/width", 640).toInt());
            const int wh = qMax(216, m_settings.value("window/height", 360).toInt());
            cmds << QStringLiteral("dispatch resizewindowpixel exact %1 %2,%3").arg(ww).arg(wh).arg(sel);
            cmds << QStringLiteral("dispatch movewindowpixel exact %1 %2,%3").arg(wx).arg(wy).arg(sel);
        }
        if (isPinned != m_pinnedToDesktop) {
            cmds << QStringLiteral("dispatch pin %1").arg(sel);
        }
        if (m_pinnedToDesktop) {
            cmds << QStringLiteral("dispatch alterzorder bottom,%1").arg(sel);
        }
        if (!cmds.isEmpty()) {
            QProcess::startDetached(QStringLiteral("hyprctl"), QStringList{ QStringLiteral("--batch"), cmds.join(QLatin1String("; ")) });
        }
    });
    proc->start(QStringLiteral("hyprctl"), QStringList{ QStringLiteral("clients"), QStringLiteral("-j") });
#else
    Q_UNUSED(applyGeometry);
#endif
}

bool WidgetwickHost::nativeEventFilter(const QByteArray &eventType, void *message, qintptr *result)
{
    Q_UNUSED(result);
#ifdef Q_OS_WIN
    if (m_pinnedToDesktop && m_mainWindow &&
        (eventType == "windows_generic_MSG" || eventType == "windows_dispatcher_MSG")) {
        MSG *msg = static_cast<MSG *>(message);
        HWND mainHwnd = reinterpret_cast<HWND>(m_mainWindow->winId());
        if (msg && msg->hwnd == mainHwnd && msg->message == WM_WINDOWPOSCHANGING) {
            auto *wp = reinterpret_cast<WINDOWPOS *>(msg->lParam);
            if (wp) {
                wp->hwndInsertAfter = HWND_BOTTOM;
            }
        }
    }
#else
    Q_UNUSED(eventType);
    Q_UNUSED(message);
#endif
    return false;
}

void WidgetwickHost::quitApp()
{
    QCoreApplication::quit();
}
