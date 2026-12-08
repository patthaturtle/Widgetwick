pragma Singleton
import QtQuick

QtObject {
    readonly property string font: Qt.platform.os === "windows" ? "Segoe UI" : "Sans Serif"
    readonly property real radiusWidget: 14
    readonly property color ink: "#f2e7d5"
    readonly property color inkDim: "#b8a994"
    readonly property color accent: "#d4af7e"
}
