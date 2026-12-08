#include "WidgetwickHost.h"

#include <QCoreApplication>
#include <QDir>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QNetworkReply>
#include <QNetworkRequest>
#include <QRegularExpression>
#include <QTextStream>
#include <QUrl>
#include <QUrlQuery>
#include <QXmlStreamReader>
#include <cmath>

#ifdef Q_OS_WIN
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#endif

WidgetwickHost::WidgetwickHost(bool packedAssets, QObject *parent)
    : QObject(parent)
    , m_settings("Widgetwick", "Widgetwick")
    , m_usingPackedAssets(packedAssets)
{
    m_pinnedToDesktop = m_settings.value("window/pinnedToDesktop", true).toBool();
    m_lockedPosition = m_settings.value("window/lockedPosition", false).toBool();
    m_weatherLocationName = m_settings.value("weather/name", QStringLiteral("Berlin")).toString();
    m_weatherLat = m_settings.value("weather/lat", 52.52).toDouble();
    m_weatherLon = m_settings.value("weather/lon", 13.41).toDouble();
    m_launchAtStartup = readStartupEnabled();
    refreshPowerStatus();
}

void WidgetwickHost::registerMainWindow(QWindow *window)
{
    m_mainWindow = window;
    applyWindowFlagsNow();
}

void WidgetwickHost::setPinnedToDesktop(bool pinned)
{
    if (m_pinnedToDesktop == pinned) return;
    m_pinnedToDesktop = pinned;
    m_settings.setValue("window/pinnedToDesktop", pinned);
    emit pinnedToDesktopChanged();
    applyWindowFlagsNow();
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
    req.setHeader(QNetworkRequest::UserAgentHeader, QStringLiteral("Mozilla/5.0 Widgetwick/1.0"));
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

void WidgetwickHost::httpGet(const QString &requestId, const QString &url)
{
    QNetworkRequest req{QUrl(url)};
    req.setHeader(QNetworkRequest::UserAgentHeader, QStringLiteral("Mozilla/5.0 Widgetwick/1.0"));
    req.setTransferTimeout(8000);

    QNetworkReply *reply = m_net.get(req);
    connect(reply, &QNetworkReply::finished, this, [this, reply, requestId]() {
        const bool ok = (reply->error() == QNetworkReply::NoError);
        const QString body = ok ? QString::fromUtf8(reply->readAll()) : QString();
        reply->deleteLater();
        emit httpFinished(requestId, ok, body);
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
    req.setHeader(QNetworkRequest::UserAgentHeader, QStringLiteral("Mozilla/5.0 Widgetwick/1.0"));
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

    // RAM via /proc/meminfo
    {
        QFile f(QStringLiteral("/proc/meminfo"));
        if (f.open(QIODevice::ReadOnly | QIODevice::Text)) {
            quint64 memTotalKb = 1;
            quint64 memAvailKb = 0;
            bool hasAvail = false;
            quint64 memFreeKb = 0;
            while (!f.atEnd()) {
                const QString line = QString::fromUtf8(f.readLine());
                const int colon = line.indexOf(':');
                if (colon <= 0) continue;
                const QString key = line.left(colon);
                const QString valStr = line.mid(colon + 1).trimmed().section(' ', 0, 0);
                if (key == QLatin1String("MemTotal")) memTotalKb = qMax<quint64>(1, valStr.toULongLong());
                else if (key == QLatin1String("MemAvailable")) { memAvailKb = valStr.toULongLong(); hasAvail = true; }
                else if (key == QLatin1String("MemFree")) memFreeKb = valStr.toULongLong();
            }
            const quint64 avail = hasAvail ? memAvailKb : memFreeKb;
            const quint64 usedKb = (memTotalKb > avail) ? (memTotalKb - avail) : 0;
            ramUsedGb = std::round((double(usedKb) / 1048576.0) * 10.0) / 10.0;
            ramTotalGb = std::round((double(memTotalKb) / 1048576.0) * 10.0) / 10.0;
            ramPct = qBound(0, static_cast<int>(std::llround(100.0 * double(usedKb) / double(memTotalKb))), 100);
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

void WidgetwickHost::resetWindowPosition()
{
    m_settings.setValue("window/x", 80);
    m_settings.setValue("window/y", 80);
    m_settings.setValue("window/width", 640);
    m_settings.setValue("window/height", 360);
    emit resetWindowPositionRequested();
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
#else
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
