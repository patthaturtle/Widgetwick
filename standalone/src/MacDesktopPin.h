#pragma once

class QWindow;

#ifdef Q_OS_MACOS
void applyMacDesktopPinning(QWindow *window, bool pinned);
#endif
