#include "MacDesktopPin.h"

#ifdef Q_OS_MACOS
#include <QWindow>

#import <AppKit/AppKit.h>
#import <CoreGraphics/CGWindowLevel.h>

void applyMacDesktopPinning(QWindow *window, bool pinned)
{
    if (!window) return;

    NSView *view = reinterpret_cast<NSView *>(window->winId());
    if (!view) return;

    NSWindow *nsWin = [view window];
    if (!nsWin) return;

    if (pinned) {
        // Sit just above desktop icons and strictly below all normal app windows
        // (matching native macOS desktop widgets such as Calendar / Weather).
        const NSInteger desktopWidgetLevel =
            static_cast<NSInteger>(CGWindowLevelForKey(kCGDesktopIconWindowLevelKey)) + 1;
        [nsWin setLevel:desktopWidgetLevel];
        [nsWin setCollectionBehavior:(
            NSWindowCollectionBehaviorCanJoinAllSpaces |
            NSWindowCollectionBehaviorStationary |
            NSWindowCollectionBehaviorIgnoresCycle
        )];
        [nsWin setHidesOnDeactivate:NO];
        [nsWin setCanHide:NO];
        [nsWin orderBack:nil];
    } else {
        [nsWin setLevel:NSNormalWindowLevel];
        [nsWin setCollectionBehavior:NSWindowCollectionBehaviorManaged];
        [nsWin setCanHide:YES];
    }
}
#endif
