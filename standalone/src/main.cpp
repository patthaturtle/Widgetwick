#include "WidgetwickHost.h"

#include <QAction>
#include <QApplication>
#include <QDir>
#include <QFileInfo>
#include <QIcon>
#include <QInputDialog>
#include <QMenu>
#include <QMessageBox>
#include <QPixmap>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QQuickStyle>
#include <QResource>
#include <QSystemTrayIcon>
#include <QUrl>
#include <QWindow>

static QIcon loadAppIcon()
{
    QIcon icon(QStringLiteral(":/app/icon.png"));
    if (!icon.isNull()) {
        return icon;
    }
    const QString fallback = QStringLiteral(":/widgetwick/assets/villager_vagrant.png");
    if (QFileInfo::exists(fallback)) {
        QPixmap sheet(fallback);
        if (!sheet.isNull() && sheet.width() >= 16 && sheet.height() >= 20) {
            return QIcon(sheet.copy(16, 0, 16, 20).scaled(64, 64, Qt::KeepAspectRatio, Qt::FastTransformation));
        }
    }
    return QIcon();
}

#ifndef WIDGETWICK_VERSION
#define WIDGETWICK_VERSION "1.0.0"
#endif

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    app.setOrganizationName("Widgetwick");
    app.setApplicationName("Widgetwick");
    app.setApplicationVersion(QStringLiteral(WIDGETWICK_VERSION));
    app.setQuitOnLastWindowClosed(false);
    QQuickStyle::setStyle("Basic");

    const QString appDir = QCoreApplication::applicationDirPath();

    // Register compiled binary asset pack (assets.rcc) so distributed builds ship zero loose PNGs
    bool packedAssets = false;
    const QString rccPath = appDir + QStringLiteral("/assets.rcc");
    if (QFileInfo::exists(rccPath)) {
        packedAssets = QResource::registerResource(rccPath);
    }

    if (!packedAssets && !QDir(appDir + QStringLiteral("/assets")).exists()) {
        QMessageBox::critical(
            nullptr,
            QStringLiteral("Widgetwick — Missing Asset Pack"),
            QStringLiteral("Could not find 'assets.rcc' next to Widgetwick.\n\n"
                           "If you built Widgetwick from source, download 'assets.rcc' from the "
                           "latest GitHub Release and place it in:\n%1")
                .arg(QDir::toNativeSeparators(appDir)));
        return -1;
    }

    const QIcon icon = loadAppIcon();
    if (!icon.isNull()) {
        app.setWindowIcon(icon);
    }

    WidgetwickHost host(packedAssets);
    app.installNativeEventFilter(&host);

    QQmlApplicationEngine engine;
    engine.addImportPath(appDir + "/qml");
    engine.rootContext()->setContextProperty("Host", &host);

    QObject::connect(
        &engine,
        &QQmlApplicationEngine::objectCreationFailed,
        &app,
        []() { QCoreApplication::exit(-1); },
        Qt::QueuedConnection);

    engine.load(QUrl::fromLocalFile(appDir + "/qml/Main.qml"));
    if (engine.rootObjects().isEmpty()) {
        return -1;
    }

    if (auto *win = qobject_cast<QWindow *>(engine.rootObjects().constFirst())) {
        host.registerMainWindow(win);
    }

    // System tray icon for desktop widget control (especially useful on Windows)
    QSystemTrayIcon *tray = nullptr;
    if (QSystemTrayIcon::isSystemTrayAvailable()) {
        tray = new QSystemTrayIcon(icon, &app);
        tray->setToolTip("Widgetwick — Living Desktop Village");

        auto *menu = new QMenu();

        QAction *toggleVis = menu->addAction("Show / Hide Widget");
        QObject::connect(toggleVis, &QAction::triggered, &host, &WidgetwickHost::toggleVisibleRequested);

        QAction *expandAct = menu->addAction("Toggle Expanded Window");
        QObject::connect(expandAct, &QAction::triggered, &host, &WidgetwickHost::toggleExpandedRequested);

        menu->addSeparator();

        auto formatWeatherLabel = [&host]() {
            return QStringLiteral("Weather City: %1...").arg(host.weatherLocationName());
        };
        QAction *weatherAct = menu->addAction(formatWeatherLabel());
        QObject::connect(&host, &WidgetwickHost::weatherLocationChanged, weatherAct, [weatherAct, formatWeatherLabel]() {
            weatherAct->setText(formatWeatherLabel());
        });
        QObject::connect(weatherAct, &QAction::triggered, &host, [&host]() {
            bool ok = false;
            const QString city = QInputDialog::getText(
                nullptr,
                QStringLiteral("Widgetwick — Weather Location"),
                QStringLiteral("Enter city name (e.g. London, Tokyo, New York):"),
                QLineEdit::Normal,
                host.weatherLocationName(),
                &ok);
            if (ok && !city.trimmed().isEmpty()) {
                host.searchWeatherCity(city);
            }
        });
        QObject::connect(&host, &WidgetwickHost::weatherCitySearchFinished, tray, [tray](bool ok, const QString &msg) {
            if (tray) {
                tray->showMessage(
                    QStringLiteral("Widgetwick Weather"),
                    msg,
                    ok ? QSystemTrayIcon::Information : QSystemTrayIcon::Warning,
                    3500);
            }
        });

        menu->addSeparator();

        QAction *pinAct = menu->addAction("Pin to Desktop (Stay Behind Windows)");
        pinAct->setCheckable(true);
        pinAct->setChecked(host.pinnedToDesktop());
        QObject::connect(pinAct, &QAction::toggled, &host, &WidgetwickHost::setPinnedToDesktop);
        QObject::connect(&host, &WidgetwickHost::pinnedToDesktopChanged, pinAct, [pinAct, &host]() {
            pinAct->setChecked(host.pinnedToDesktop());
        });

        QAction *lockAct = menu->addAction("Lock Position & Size");
        lockAct->setCheckable(true);
        lockAct->setChecked(host.lockedPosition());
        QObject::connect(lockAct, &QAction::toggled, &host, &WidgetwickHost::setLockedPosition);
        QObject::connect(&host, &WidgetwickHost::lockedPositionChanged, lockAct, [lockAct, &host]() {
            lockAct->setChecked(host.lockedPosition());
        });

#ifdef Q_OS_WIN
        QAction *startupAct = menu->addAction("Start with Windows");
        startupAct->setCheckable(true);
        startupAct->setChecked(host.launchAtStartup());
        QObject::connect(startupAct, &QAction::toggled, &host, &WidgetwickHost::setLaunchAtStartup);
        QObject::connect(&host, &WidgetwickHost::launchAtStartupChanged, startupAct, [startupAct, &host]() {
            startupAct->setChecked(host.launchAtStartup());
        });
#endif

        QAction *resetPosAct = menu->addAction("Reset Window Position");
        QObject::connect(resetPosAct, &QAction::triggered, &host, &WidgetwickHost::resetWindowPosition);

        menu->addSeparator();

        QAction *quitAct = menu->addAction("Quit Widgetwick");
        QObject::connect(quitAct, &QAction::triggered, &app, &QCoreApplication::quit);

        tray->setContextMenu(menu);
        QObject::connect(tray, &QSystemTrayIcon::activated, &host, [&host](QSystemTrayIcon::ActivationReason reason) {
            if (reason == QSystemTrayIcon::DoubleClick || reason == QSystemTrayIcon::Trigger) {
                emit host.toggleVisibleRequested();
            }
        });
        tray->show();
    }

    return app.exec();
}
