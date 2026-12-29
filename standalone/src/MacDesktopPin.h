#pragma once

#include <QtGlobal>
#include <functional>

class QWindow;

#ifdef Q_OS_MACOS
void applyMacDesktopPinning(QWindow *window, bool pinned);
void installMacOcclusionObserver(QWindow *window, std::function<void(bool)> onOccludedChanged);
bool isMacWindowOccluded(QWindow *window);
#endif
