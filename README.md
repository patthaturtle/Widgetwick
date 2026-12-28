<p align="center">
  <img src="docs/media/widgetwick_icon.png" alt="Widgetwick icon" width="96" />
</p>

<h1 align="center">Widgetwick</h1>

<p align="center">
  <strong>A living pixel-art desktop village widget with 7 realms, real-time weather &amp; daylight, and interactive villagers.</strong>
</p>

<p align="center">
  <em>Solo hobby project · Built with human-assisted coding.</em>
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

### Download (Free)
- **Windows 10/11 (x64, Portable):** `Widgetwick-v*-Windows-x64.zip` from [Latest Release](https://github.com/patthaturtle/Widgetwick/releases/latest) → unzip → run `Widgetwick.exe`.
- **Linux (x64, requires system Qt 6):** `Widgetwick-v*-Linux-x64.tar.gz` from [Latest Release](https://github.com/patthaturtle/Widgetwick/releases/latest) → extract → run `./Widgetwick`.
- **itch.io:** Also available on [patthaturtle.itch.io/widgetwick](https://patthaturtle.itch.io/widgetwick).
- **macOS:** Source build only — no prebuilt macOS package yet *(native AppKit `NSWindow` desktop pinning is included in the source tree)*.

---

## Realms

Switch between **7 living biomes** from the World Map:

| Preview | Realm |
| :---: | :--- |
| <img src="docs/media/realm_widgetwick.png" alt="Widgetwick" width="320" /> | **1. Widgetwick**<br/>Riverside hamlet with a fountain square, market gardens, smithy, bakery, watermill, and weekend lantern festivals. |
| <img src="docs/media/realm_imladris.png" alt="Imladris Glade" width="320" /> | **2. Imladris Glade**<br/>Elven woodland sanctuary with waterfalls, a starlit council hall, archery range, silver-forges, and wandering ents. |
| <img src="docs/media/realm_undercanopy.png" alt="The Under-Canopy" width="320" /> | **3. The Under-Canopy**<br/>Mushroom and clockwork settlement whose boiler and forge react live to your PC's CPU &amp; RAM load. |
| <img src="docs/media/realm_duskhollow.png" alt="Duskhollow Village" width="320" /> | **4. Duskhollow Village**<br/>Misty alpine village whose residents turn into werewolves under the full moon. |
| <img src="docs/media/realm_kragdur.png" alt="Kragdûr Mining Village" width="320" /> | **5. Kragdûr Mining Village**<br/>Dwarven mountain hold with minecart rails, crystal caverns, cutaway mines, and a Mead Hall. |
| <img src="docs/media/realm_vilewick.png" alt="Vilewick — The Under-Lair" width="320" /> | **6. Vilewick — The Under-Lair**<br/>Subterranean villain lair with caped minions, cauldron, summoning circle, skeleton labs, and mad-science coils. |
| <img src="docs/media/realm_mrglmire.png" alt="Mrglmire Cove" width="320" /> | **7. Mrglmire Cove**<br/>Swamp archipelago and coast home to 29 finfolk across stilt huts, boardwalks, and a shipwreck, with swimming shortcuts and bioluminescent tides. |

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

- **Real-time daylight & lunar cycle:** Smooth day/night lighting, dusk lamplighting, sleeping-house dimming, fireflies, and sunrise/sunset + moon phase.
- **Live weather & +8h forecast:** Syncs rain, storms, clouds, and snow to your city via Open-Meteo.
- **Interactive villagers:** Hover/click to chat, drag around town, feed ducks at Widgetwick Lake, explore on foot in **Walk Mode (`🎮`)**, or strike lightning with **Smite (`⚡`)**.
- **Ambient effects:** Butterflies, birds, campfires, **night critters** (20:00–06:00), **sand footsteps** in Mrglmire Cove, and `pixelfx` overlays (wisps, fish, jellyfish, frogs, bats, ghosts, runes, sparks, crystal shards).
- **Live Feeds (6 optional integrations, off by default):** Zero timers and zero network requests until you opt in via **Live Feeds**: **NOAA Aurora Forecast**, **Wikipedia "On This Day"**, **Sky Traffic** (ISS & nearby airships), **Merchant Guild Market Ticker** (FX & crypto), **Twitch & YouTube Live Alerts** (local secret storage), and **Occasional Dad Jokes**.
- **Handcrafted Timber UI & Settings (`⚙`):** Warm timber-styled HUD and menus, UI & chat-bubble size/transparency, **News Talk (`0%–100%`)** blending BBC World headlines with village banter, minimizable corner bars, and a built-in **`? Guide`**.
- **Eco Mode (`Auto` / `On` / `Off`):** Battery-friendly throttling — set to `Auto` to automatically ease off simulation when running on battery power, or pause instantly into a static **Stopped Diorama** postcard frame with zero idle animation cost.
- **Desktop extras:** Live PC health (CPU / RAM / Temps), Free PC Games board (GamerPower), pin-to-desktop mode, autostart, and in-app self-updater.

---

## Setup & Controls

### Windows 10 / 11 (x64)
1. Download `Widgetwick-vX.Y.Z-Windows-x64.zip` from [Releases](../../releases), unzip, and run `Widgetwick.exe`.
2. **SmartScreen:** This release is unsigned, so Windows may show *"Windows protected your PC"*. Click **More info → Run anyway**.
3. Right-click the **system tray icon** to set your weather city, pin to desktop, lock position, enable **Start with Windows**, or reset window position.

### Linux (Wayland / X11)
1. Download `Widgetwick-vX.Y.Z-Linux-x64.tar.gz` from [Releases](../../releases), extract, and run `./Widgetwick` *(requires system Qt 6)*.
2. **Wallpaper-layer pinning (recommended on Hyprland / Sway / Niri / Wayfire):** Install `layer-shell-qt`:
   - **Arch:** `sudo pacman -S layer-shell-qt`
   - **Fedora:** `sudo dnf install layer-shell-qt`
   - **Ubuntu / Debian:** `sudo apt install qml6-module-org-kde-layershell`
   - Without it, Hyprland falls back to `hyprctl` IPC; other desktops run a standard frameless window.

### Controls
- **Zoom:** Mouse wheel, `PgUp` / `PgDn`, or Settings slider (`1.0×–3.0×`).
- **Pan:** Drag or Arrow keys when zoomed in; **double-click** resets to `1.0×`.
- **Walk Mode (`🎮`):** `WASD` / Arrows to move, `Shift` to sprint, `E` / `Space` to interact, `Esc` to exit.
- **Smite (`⚡`):** `L` to toggle, click to strike, right-click or `Esc` to exit.
- **Window:** `F11` toggles fullscreen; drag top handle / corner to move & resize.
- **Corner bars:** Click `‹` / `›` to collapse Camera (`🧭`) or Realms (`🗺`).

---

## Building from Source

Requires **CMake 3.21+**, C++17 compiler, **Qt 6.5+** (`Core`, `Gui`, `Qml`, `Quick`, `QuickControls2`, `Network`, `Widgets`), and **Python 3**.

**Linux:**
```bash
python3 standalone/scripts/sync_qml_from_desktop_widget.py
cmake -S standalone -B standalone/build -DCMAKE_BUILD_TYPE=Release
cmake --build standalone/build -j$(nproc)
./standalone/build/Widgetwick
```

**Windows:** Run [`standalone/build_windows.bat`](standalone/build_windows.bat) with `QT6_DIR` pointing to your Qt 6 MSVC kit.

> Place **`assets.rcc`** from the latest [GitHub Release](../../releases) next to the compiled `Widgetwick` binary (raw art packs are excluded from this repo).

---

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) and `python3 scripts/audit_villages.py --runtime`.

---

## Privacy & Network

No accounts, analytics, or telemetry. Settings stay local via `QSettings`. Outbound requests are limited to:
- **Open-Meteo** — weather & geocoding
- **BBC World News RSS** — optional villager headlines (set to `0%` to disable)
- **GamerPower API** — free PC game giveaways
- **GitHub Releases API** — update checks
- **Optional Live Feeds (off by default)** — only contacted when individually enabled: NOAA SWPC, Wikipedia, WhereTheISS.at / OpenSky Network, Frankfurter / CoinGecko, Twitch / YouTube, and `icanhazdadjoke.com`

---

## Uninstall

Portable app: disable *Start with Windows* (if enabled), quit, and delete the `Widgetwick` folder.

---

## Contributing

This repo is a **source-only, one-way export** from a private dev repo. Bug reports and ideas are welcome in Issues; PRs aren't merged directly here, though accepted changes may be ported manually.

---

## License & Credits

- **Code:** [MIT License](LICENSE).
- **Third-party notices:** See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and `licenses/`.
  - **Qt 6** (LGPLv3, dynamically linked)
  - **[Open-Meteo.com](https://open-meteo.com/)** (CC BY 4.0) & **[GamerPower](https://www.gamerpower.com/)**
  - Bundled art inside `assets.rcc` (not for standalone extraction or redistribution): **Super Retro World (Gif)**, **CraftPix.net**, **OpenGameArt**, and **pixelfx (MIT)**.

---

## Support

[![Support me on Ko-fi](https://img.shields.io/badge/Ko--fi-Buy%20me%20a%20coffee-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/chelonian) — **[ko-fi.com/chelonian](https://ko-fi.com/chelonian)**
