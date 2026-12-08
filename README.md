# Widgetwick

**A living pixel-art desktop village widget with 6 handcrafted realms, real-time weather & daylight, interactive villagers, and gentle ambient life.**

Widgetwick sits quietly pinned to your desktop (or expands into a full workspace window) as a cozy miniature world powered by **Qt 6 / QML**.

---

## Realms

Switch between **6 unique living biomes** from the World Map — complete with inter-realm travelers and distinct daily routines:

1. **Widgetwick** — Classic cozy riverside hamlet with market gardens, tavern, smithy, bakery, farm livestock, ducks, cats, and weekend lantern festivals.
2. **Rivenglen (Elven Realm)** — Luminous woodland sanctuary with starlit arches, swans, gentle ents, and silver-forges.
3. **Under-Canopy** — Subterranean mushroom & clockwork settlement (Felynes, Goblins, Mycelin) whose **Scrapwick Boiler & Forge react live to your PC's CPU & RAM load**.
4. **Duskhollow** — Misty alpine timber village whose villagers shift into werewolves under the full moon and gather around signal braziers.
5. **Kragdûr** — Dwarven mountain hold with subterranean mines, ore barges, minecarts, mountain goats, and lively Mead Hall feasts.
6. **Vilewick** — Cheeky subterranean villain under-lair packed with caped minions, bouncing dungeon slimes, snapping flytraps, flapping grimoires, and mad-science coils.

---

## Features

- **Real-Time Daylight, Twilight & Moon Phases:** Smooth astronomical day/night lighting, dusk lamplighting, sleeping-house dimming, mist, and fireflies.
- **Live Local Weather & +8h Forecast Scrubber:** Syncs rain, storms, clouds, snow, and ground snow trails to your city via Open-Meteo (set your city anytime from the tray menu!).
- **Interactive Villagers:** Hover/click villagers to inspect them, drag-and-drop them around town, or toggle **Possession Mode** to walk around any realm with **WASD / Arrow keys**.
- **Ambient Desktop Perks:**
  - PC CPU/RAM (and Linux sensor temps) visualized organically in Under-Canopy & Vilewick.
  - Live free PC game deals board (via GamerPower).
  - Subtle tavern gossip & world headlines (with built-in offline fantasy fallbacks).
  - Eco / battery-aware pause toggle.
- **Native Desktop Widget Integration:** Frameless draggable/resizable card, pin-to-desktop mode (stays behind normal windows), position lock, system tray controls, and **Start with Windows** option.

---

## Download & Quick Start (Free)

### Windows 10 / 11 (64-bit)
1. Download **`Widgetwick-vX.Y.Z-Windows-x64.zip`** from the [Releases](../../releases) page.
2. Extract the zip anywhere (e.g. `C:\Apps\Widgetwick\`).
3. Run **`Widgetwick.exe`**.
   > **SmartScreen Notice:** Widgetwick is a free, unsigned indie release, so Windows Defender SmartScreen may display *"Windows protected your PC"* on first launch. Click **More info → Run anyway** if you trust this build.
4. Right-click the **Widgetwick icon in the system tray** to:
   - Set your **Weather City** (e.g. `London`, `Tokyo`, `New York`),
   - Toggle **Pin to Desktop** / **Lock Position & Size**,
   - Enable **Start with Windows**, or
   - **Reset Window Position** if you disconnect a monitor.

### Controls
- **Drag top handle / bottom-right corner:** Move & resize widget (when unlocked).
- **Mouse wheel / drag inside scene:** Zoom & pan camera.
- **HUD bar:** Pause/Play · Reload scene & feeds · Expand/Collapse window · Villagers roster · Speech bubbles · Glade/Sunlit art palette · WASD Possession · Weather (+8h forecast & snow toggle) · Roofs toggle · World Map.

---

## Building from Source

### Prerequisites
- **CMake 3.21+**, C++17 compiler (MSVC 2022 on Windows, GCC/Clang on Linux)
- **Qt 6.5+** (`Core`, `Gui`, `Qml`, `Quick`, `QuickControls2`, `Network`, `Widgets`)
- **Python 3** (for QML sync & `.rcc` packing)

### Linux
```bash
python3 standalone/scripts/sync_qml_from_desktop_widget.py
cmake -S standalone -B standalone/build -DCMAKE_BUILD_TYPE=Release
cmake --build standalone/build -j$(nproc)
./standalone/build/Widgetwick
```

### Windows (PowerShell / Visual Studio 2022)
Run [`standalone/build_windows.bat`](standalone/build_windows.bat) with `QT6_DIR` set to your Qt 6 MSVC kit (e.g. `C:\Qt\6.8.2\msvc2022_64`).

> **Asset Pack (`assets.rcc`):** If you cloned the public source-only repository (which excludes raw third-party commercial art packs), download **`assets.rcc`** from the latest [GitHub Release](../../releases) and place it next to your compiled `Widgetwick` binary.

---

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for the **"Shared Chassis + Signature Biome Plugin"** architecture and realm validation tools (`python3 scripts/audit_villages.py --runtime`).

---

## License & Credits

- **Source Code:** Licensed under the **MIT License** — see [LICENSE](LICENSE).
- **Compiled Art Assets (`assets.rcc`), Qt 6 (LGPLv3), OpenGameArt & APIs:** See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and `licenses/`.
  - Uses **Qt 6** dynamically linked under **LGPLv3**.
  - Weather & geocoding data by **[Open-Meteo.com](https://open-meteo.com/)** (CC BY 4.0).
  - Free PC game giveaways via **[GamerPower](https://www.gamerpower.com/)**.
  - Incorporates licensed pixel art from **Super Retro World (Gif)**, **CraftPix.net**, and **OpenGameArt** inside the compiled `assets.rcc` release bundle (not for standalone extraction or redistribution).
