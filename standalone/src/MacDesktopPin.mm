#include "MacDesktopPin.h"

#ifdef Q_OS_MACOS
#include <QWindow>
#include <memory>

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

bool isMacWindowOccluded(QWindow *window)
{
    if (!window) return false;
    NSView *view = reinterpret_cast<NSView *>(window->winId());
    if (!view) return false;
    NSWindow *nsWin = [view window];
    if (!nsWin) return false;
    return ([nsWin occlusionState] & NSWindowOcclusionStateVisible) == 0;
}

void installMacOcclusionObserver(QWindow *window, std::function<void(bool)> onOccludedChanged)
{
    if (!window || !onOccludedChanged) return;
    NSView *view = reinterpret_cast<NSView *>(window->winId());
    if (!view) return;
    NSWindow *nsWin = [view window];
    if (!nsWin) return;

    static id s_observer = nil;
    if (s_observer) {
        [[NSNotificationCenter defaultCenter] removeObserver:s_observer];
        s_observer = nil;
    }

    auto cb = std::make_shared<std::function<void(bool)>>(std::move(onOccludedChanged));
    s_observer = [[NSNotificationCenter defaultCenter]
        addObserverForName:NSWindowDidChangeOcclusionStateNotification
                    object:nsWin
                     queue:[NSOperationQueue mainQueue]
                usingBlock:^(NSNotification *note) {
                    NSWindow *w = static_cast<NSWindow *>([note object]);
                    if (!w) return;
                    const bool occluded = ([w occlusionState] & NSWindowOcclusionStateVisible) == 0;
                    (*cb)(occluded);
                }];
}
#endif
