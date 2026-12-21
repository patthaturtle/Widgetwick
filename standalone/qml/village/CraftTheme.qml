pragma Singleton
import QtQuick
import "VillageConfig.js" as Config

QtObject {
    id: craftTheme

    // ── Bundled Open-Source Handcrafted Fonts (OFL) ──
    readonly property FontLoader _serifBold: FontLoader {
        source: Config.assetUrl("ui/fonts/NotoSerif-Bold.ttf")
    }
    readonly property FontLoader _sansReg: FontLoader {
        source: Config.assetUrl("ui/fonts/NotoSans-Regular.ttf")
    }
    readonly property FontLoader _sansBold: FontLoader {
        source: Config.assetUrl("ui/fonts/NotoSans-Bold.ttf")
    }

    // Reserve Serif Bold strictly for larger modal titles; use crisp Noto Sans for all compact UI & controls
    readonly property string displayFont: _serifBold.status === FontLoader.Ready ? _serifBold.name : "Serif"
    readonly property string serifFont: _sansReg.status === FontLoader.Ready ? _sansReg.name : "Sans Serif"
    readonly property string bodyFont: _sansReg.status === FontLoader.Ready ? _sansReg.name : "Sans Serif"

    // ── Crisp Charcoal-Sepia Ink on Aged Parchment (Light Paper Surfaces) ──
    readonly property color inkDark: "#1c1714"
    readonly property color inkBody: "#2d241e"
    readonly property color inkMuted: "#594b40"
    readonly property color inkFaint: "#78695d"
    readonly property color inkRule: "#bfb09a"
    readonly property color parchmentRowBg: "#1a6e5b44"
    readonly property color parchmentRowHover: "#2e6e5b44"

    // ── Crisp Ivory & Pewter Ink on Smoked Walnut / Hammered Slate Surfaces (Zero Muddy Yellow) ──
    readonly property color woodInk: "#f7f5f0"
    readonly property color woodInkSoft: "#dcd7cf"
    readonly property color woodInkDim: "#aba49a"
    readonly property color woodGold: "#ece7df"
    readonly property color woodGoldBright: "#ffffff"
    readonly property color woodRule: "#423a34"

    // ── Semantic Accents (Restrained Medieval Palette) ──
    readonly property color waxRed: "#a62b22"
    readonly property color waxRedBright: "#d45344"
    readonly property color forestGreen: "#36592c"
    readonly property color forestInk: "#23401b"
    readonly property color skySlate: "#2d516e"
    readonly property color skyInk: "#1d3d57"
    readonly property color amberGlow: "#d99b38"
}
