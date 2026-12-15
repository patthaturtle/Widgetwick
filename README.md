<p align="center">
  <img src="docs/media/widgetwick_icon.png" alt="Widgetwick icon" width="96" />
</p>

<h1 align="center">Widgetwick</h1>

<p align="center">
  <strong>A living pixel-art desktop village widget with 6 handcrafted realms, real-time weather &amp; daylight, interactive villagers, and gentle ambient life.</strong>
</p>

<p align="center">
  <em>A solo hobby project · Proudly built with human-assisted coding.</em>
</p>

<p align="center">
  <a href="https://github.com/patthaturtle/Widgetwick/releases/latest"><img src="https://img.shields.io/github/v/release/patthaturtle/Widgetwick?color=d4af7e&label=Download&style=for-the-badge" alt="Latest Release" /></a>
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20(Hyprland)-4c7a52?style=for-the-badge" alt="Platforms" />
  <img src="https://img.shields.io/badge/Qt%206-QML%20%2F%20C%2B%2B-41cd52?style=for-the-badge" alt="Qt 6" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/Code-MIT-845e3c?style=for-the-badge" alt="MIT License" /></a>
</p>

<p align="center">
  <img src="docs/media/widgetwick_hero.gif" alt="Widgetwick living desktop village animation" width="720" />
</p>

Widgetwick sits quietly pinned to your desktop (or expands into a full workspace window) as a cozy miniature world powered by **Qt 6 / QML**.

---

## Realms

Switch between **6 unique living biomes** from the World Map — complete with inter-realm travelers and distinct daily routines:

| Preview | Realm |
| :---: | :--- |
| <img src="docs/media/realm_widgetwick.png" alt="Widgetwick" width="320" /> | **1. Widgetwick**<br/>Classic cozy riverside hamlet with a cobblestone fountain square, market gardens, golden wheat field, smithy, bakery, watermill, farm livestock, ducks, cats, and weekend lantern festivals. |
| <img src="docs/media/realm_imladris.png" alt="Imladris Glade" width="320" /> | **2. Imladris Glade (Elven Realm)**<br/>Luminous woodland sanctuary with cascading waterfalls, starlit council hall, archery range, silver-forges, white steeds, swans, and gentle wandering ents. |
| <img src="docs/media/realm_undercanopy.png" alt="The Under-Canopy" width="320" /> | **3. The Under-Canopy**<br/>Woodland mushroom & clockwork settlement (Felynes, Goblins, and Mycelin) gathered around the **Scrapwick Boiler & Forge, which react live to your PC's CPU & RAM load**. |
| <img src="docs/media/realm_duskhollow.png" alt="Duskhollow Village" width="320" /> | **4. Duskhollow Village**<br/>Misty alpine timber village with cobbled lanes, glowing signal braziers, and night-smithy — whose villagers shift into werewolves under the full moon. |
| <img src="docs/media/realm_kragdur.png" alt="Kragdûr Mining Village" width="320" /> | **5. Kragdûr Mining Village**<br/>Dwarven mountain hold carved beneath a towering waterfall gate, featuring minecart rails, crystal caverns, cutaway subterranean mines, mountain goats, and lively Mead Hall feasts. |
| <img src="docs/media/realm_vilewick.png" alt="Vilewick — The Under-Lair" width="320" /> | **6. Vilewick — The Under-Lair**<br/>Cheeky subterranean villain headquarters packed with caped minions, bubbling cauldron, summoning circle, skeleton labs, bouncing dungeon slimes, snapping flytraps, and mad-science coils. |

---

## Day–Night Cycle & World Map

<p align="center">
  <img src="docs/media/day_night_cycle.gif" alt="Widgetwick real-time day-night cycle with dusk lamplighting and fireflies" width="720" />
</p>

<p align="center">
  <img src="docs/media/klara_world_map.png" alt="Klara's handcrafted painterly map of The Known Lands" width="720" />
</p>

---

## Features

- **Carved Timber & Hammered-Brass UI:** Cozy, tactile 3D-beveled controls with a dedicated non-overlapping fullscreen timber dock, minimizable **Camera (`🧭`)** and **Realms (`🗺`)** corner bars, and full **1080p / 2K / 4K DPI-aware scaling** on Windows & Linux.
- **Concise Settings (`⚙`) & Visual Controls Guide (`? Guide`):**
  - **UI Size (`75%–200%`)** & **UI Transparency (`0%–80%`)** with automatic hover-reveal.
  - **Screen-Space Chat Bubbles:** Always razor-sharp at every zoom level, with **Bubble Size (`65%–200%`)** & **Bubble Transparency (`0%–80%`)**.
  - **News Talk Slider (`0%–100%`):** Blend live BBC World headlines (tailored to each realm's voice & time of day, including Duskhollow's night shift!) with everyday village banter.
  - Built-in **Visual `? Guide`** showing every button icon, minimizable bar, weather setup, and keybind.
- **Real-Time Daylight, Twilight & Lunar Cycle:** Smooth astronomical day/night lighting, progressive dusk lamplighting, sleeping-house dimming, mist, fireflies, and a live **Moon Phase & Sunrise/Sunset** strip inside the Weather popup in every realm.
- **Live Local Weather & +8h Forecast Scrubber:** Syncs rain, storms, clouds, snow, and ground snow trails to your city via Open-Meteo (set your city directly inside the Weather popup or system tray!).
- **Interactive Villagers & Wildlife:** Hover/click villagers to chat, drag-and-drop them around town, toss breadcrumbs into Widgetwick Lake for Pip & Dilly to swim over and eat, or toggle **Walk / Possession Mode (`🎮`)** to explore on foot.
- **Unified Desktop Perks Across All 6 Realms:**
  - **Live PC Health (CPU / RAM / Temps)** inside Settings in every realm — plus reactive forge & boiler visuals in Under-Canopy and Vilewick.
  - **Free PC Games Board** (via GamerPower): click any realm's designated Scout/Courier (*Ragnar, Caelumir, Miso, Corvus, Vermund, Pips*) or open **`🎁 Games`** in Settings.
  - **Eco / Battery-Aware Pause** toggle.
- **Native Desktop Widget Integration:** Frameless draggable/resizable card, pin-to-desktop mode (stays behind normal windows), position lock, system tray controls, **Start with Windows** option, and a **one-click self-updater** (Windows & Linux) inside Settings.

---

## Download & Quick Start (Free)

### Windows 10 / 11 (64-bit)
1. Download **`Widgetwick-vX.Y.Z-Windows-x64.zip`** from the [Releases](../../releases) page.
2. Extract the zip anywhere (e.g. `C:\Apps\Widgetwick\`).
3. Run **`Widgetwick.exe`**.
   > **SmartScreen Notice:** Widgetwick is a free, unsigned indie release, so Windows Defender SmartScreen may display *"Windows protected your PC"* on first launch. Click **More info → Run anyway** if you trust this build.
4. Right-click the **Widgetwick icon in the system tray** to:
   - Set your **Weather City** (e.g. `London`, `Tokyo`, `New York`) — or type it directly inside the HUD Weather popup,
   - Toggle **Pin to Desktop** / **Lock Position & Size**,
   - Enable **Start with Windows**, or
   - **Reset Window Position** if you disconnect a monitor.

### Linux (Hyprland, Sway, Wayland & X11)
1. Download **`Widgetwick-vX.Y.Z-Linux-x64.tar.gz`** from [Releases](../../releases), extract it (e.g. `~/.local/share/Widgetwick/`), and run `./Widgetwick`.
2. **True Wallpaper-Layer Pinning on Hyprland / Sway / Niri / Wayfire (Recommended):**
   Install your distro's tiny `layer-shell-qt` package — Widgetwick automatically detects it on startup and pins directly onto the `wlr-layer-shell` **Bottom** layer behind all tiled and floating windows (with a full-monitor **Overlay** when expanded):
   - **Arch Linux:** `sudo pacman -S layer-shell-qt`
   - **Fedora:** `sudo dnf install layer-shell-qt`
   - **Ubuntu / Debian:** `sudo apt install qml6-module-org-kde-layershell`
   - *(Optional Hyprland autostart in `hyprland.conf`: `exec-once = ~/.local/share/Widgetwick/Widgetwick`)*
   - *(Without `layer-shell-qt`, Widgetwick automatically uses Hyprland IPC (`hyprctl`) to float, position, and pin cleanly across workspaces.)*

### Controls
- **Zoom:** Mouse wheel, **`PgUp` / `PgDn`**, or the Settings zoom slider (`1.0×` All – `3.0×`).
- **Pan:** Drag inside the village or use the **Arrow keys (`↑ ↓ ← →`)** when zoomed in; **Double-click** toggles `All (1.0×)` overview.
- **Walk Mode (`🎮`):** **`W A S D`** / Arrow keys to walk, **`Shift`** to sprint, **`E` / `Space`** to talk/interact, **`Esc`** to exit Walk mode.
- **Window:** **`F11`** toggles fullscreen; drag the top handle / bottom-right corner on the desktop card to move & resize (when unlocked).
- **Minimizable Bars:** Click **`‹`** / **`›`** on the bottom-left Camera Presets (`🧭`) or bottom-right Realms (`🗺`) bars to collapse them into a single corner button.
- **Settings (`⚙`) & Guide (`? Guide`):** UI/Bubble size & transparency, News Talk %, Shade (`Glade`/`Sunlit`), Free Games, Updates, Quit, and the full visual icon & keybind guide.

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

---

## Support

I can't possibly guess why, but if you want you can give me for a coffee ☕

[![Support me on Ko-fi](https://img.shields.io/badge/Ko--fi-Buy%20me%20a%20coffee-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/chelonian) — **[ko-fi.com/chelonian](https://ko-fi.com/chelonian)**
