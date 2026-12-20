# Third-Party Notices & Attributions

Widgetwick is released free of charge and incorporates the following third-party
libraries, art assets, and public data feeds. We are deeply grateful to all
creators and maintainers listed below.

---

## 1. Qt 6 Framework (LGPL v3)

Widgetwick dynamically links against the **Qt 6 Open Source** framework
(`Qt6Core`, `Qt6Gui`, `Qt6Qml`, `Qt6Quick`, `Qt6QuickControls2`, `Qt6Network`,
and `Qt6Widgets`), licensed under the **GNU Lesser General Public License
version 3 (LGPL-3.0-only)** and **GNU General Public License version 3
(GPL-3.0-only)**.

- **Full license texts:** Included in `licenses/LGPL-3.0.txt` and `licenses/GPL-3.0.txt`.
- **Qt 6.8.2 source code:** Official Qt source archives matching the bundled
  Windows DLLs are available at:
  https://download.qt.io/official_releases/qt/6.8/6.8.2/single/
- **Relinking:** Qt libraries are dynamically linked so users may replace or
  relink them with compatible Qt 6 shared libraries in accordance with LGPLv3.
- **Qt Project website:** https://www.qt.io/

---

## 2. Visual Art Assets (Packed in `assets.rcc`)

The compiled binary asset archive (`assets.rcc`) included with official
Widgetwick releases incorporates modified and combined artwork from the
following sources. Raw third-party commercial packs are **not** redistributed
in the source repository and may not be extracted or redistributed as
standalone assets.

### Commercial / Custom-Licensed Asset Packs (Used in Finished Releases Only)
- **Super Retro World** — Created by **Gif**
  - Used under the Super Retro World Commercial Game Assets License Agreement
    (permits distribution inside finished projects; prohibits standalone
    redistribution or extraction).
- **CraftPix Pixel Art Packs** (Farm Animals, Dungeon, Plants, Guild Hall) —
  **CraftPix.net**
  - Used under the CraftPix File License (https://craftpix.net/file-licenses/)
    (permits distribution inside finished projects; prohibits standalone
    redistribution or extraction).

### OpenGameArt Assets
- **Animated Butterfly (v1.0)** — Created by **Jordan Irwin (AntumDeluge)**
  - Source: https://opengameart.org/content/butterfly
  - License: **CC-BY 3.0 / OGA-BY 3.0**
- **RPG Indoor Tileset (Baseline & Expansion 1)** — Created by
  **Stephen "Redshrike" Challener** & **Lanea Zimmerman**
  - Source: https://opengameart.org/content/rpg-indoor-tileset-expansion-1
  - License: **CC-BY 3.0 / OGA-BY / GPL 2.0 / GPL 3.0**
- **16x16 Animated Campfire**
  - Source: https://opengameart.org/content/16x16-animated-campfire
  - License: **CC0 1.0 Public Domain**
- **Animated Emote Bubbles (ImanorBalloon)**
  - Source: https://opengameart.org/content/animated-emote-bubbles
  - License: **CC0 1.0 Public Domain**
- **Winter Birds (16x16)**
  - Source: https://opengameart.org/content/winter-birds
  - License: **CC0 1.0 Public Domain**

### pixelfx Animated Ambient Overlays (MIT License)
- **pixelfx** — Created by **Patch** and **Hugo Duprez**
  - License: **MIT License** (Copyright (c) 2026 Patch, Copyright (c) 2026 Hugo Duprez; full text packaged at `app/assets/pixelfx/LICENSE.txt` inside `assets.rcc`).
  - Curated subset of 10 ambient sprite strips (`bat`, `crystal_shard`, `fish_school`, `frog`, `ghost`, `jellyfish`, `rune_circle`, `spark_arc`, `spirit_flame`, `wisp`) used across the 7 realms.

---

## 3. Live Weather, News & Deals Data Feeds

Widgetwick optionally fetches live public data for ambient village life:

- **Weather & Geocoding:** Weather data by **[Open-Meteo.com](https://open-meteo.com/)**
  (licensed under **CC BY 4.0**, non-commercial free tier).
- **Free PC Game Deals:** Giveaway feed provided by
  **[GamerPower](https://www.gamerpower.com/)**.
- **World Headlines Gossip:** World RSS feed from
  **[BBC News](https://feeds.bbci.co.uk/news/world/rss.xml)** (for personal,
  non-commercial ambient use; offline fantasy fallbacks are built in).
