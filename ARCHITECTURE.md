# Widgetwick Architecture Guide (Qt 6 / QML)

Widgetwick uses the **"Shared Chassis + Signature Biome Plugin"** pattern:
- **Zero duplicated plumbing** (camera, zoom, snow, depth Y-sorting, WASD possession, drag-and-drop, dialogues, deliveries, dusk lamplighting, sleeping dimming, lighting rig).
- **100% creative freedom per village** so every realm has its own unforgettable visual identity, creatures, schedule, and interactive mechanics.

---

## 1. Core Chassis (Never Duplicate)
| Module | Responsibility |
|---|---|
| `desktop_widget/VillageConfig.js` | Single source of truth for `ASSET_ROOT`/`assetUrl()`, canonical scales (`VILLAGER_SCALE = 1.25`), `REALMS` metadata, and per-biome `LIGHTING_PROFILES`. |
| `desktop_widget/VillageSimEngine.js` | Shared astronomical day/night curve, graph+grid pathfinding adapter, crowd-spreading, villager status, and proximity lookup. |
| `desktop_widget/BaseVillageScene.qml` | Unified `1536×864` (+ `256` south ext) viewport, camera zoom/pan, single-stacking-context `DepthData.WORLD`/`ROOFS` Y-sorting, snow overlays & trails, precipitation, speech bubble, hover tag, and WASD possession. |
| `desktop_widget/GenericVillageScene.qml` | Data-driven wrapper over `BaseVillageScene` with **`biomeWorldEntities`** (Y-sorted bespoke creatures/props), **`biomePlugin`** (full-scene features/effects/desktop hooks), and optional **`villagerDelegate`** overrides. |
| `desktop_widget/BaseVillager.qml` | Unified `1.25×` pixel-art rendering, walk/action/speech timers, emote canvas, cargo icons, drag-and-drop, and possession ring. |
| `desktop_widget/BaseLightingOverlay.qml` | Unified twilight/night wash, drifting cloud shadows, golden-hour shadows, progressive dusk lamplighting, sleeping-house dimming, mist, fireflies, night owl, and weekend festival garlands. |
| `desktop_widget/VillageViewportHost.qml` | Single reusable HUD + lazy scene loader + modals shared by the desktop widget card and expanded window. |

---

## 2. How to Add a Unique New Village Without Bloat
1. **Scaffold it** (never copy-paste an old `*Scene.qml`):
   ```bash
   python3 scripts/new_village.py <realm_id> "<Display Name>"
   ```
2. **Design its unique soul** inside:
   - `desktop_widget/<Name>Feature.qml` — bespoke animated landmarks, custom creatures, weather/shader effects, or desktop integrations (e.g. PC health, music visualizer, Pomodoro hearth).
   - Optional `<Name>Villager.qml` extending `BaseVillager` — only if villagers have a bespoke state machine (e.g. Duskhollow's werewolf shift or Kragdûr's underground mining & Mead Hall feast tankards).
   - `art/build_<realm_id>_world.py` — unique biome palette, architecture, and flora, using `art/pixel_style.py` + `art/village_art_kit.py` so snow overlays, depth slices, and sprite sheets match the exact world craft rules.
3. **Register** the realm in `VillageConfig.js`, `qmldir`, and `VillageViewportHost.qml`.
4. **Validate before committing:**
   ```bash
   python3 scripts/audit_villages.py --runtime
   cmake --build standalone/build -j$(nproc)
   ```

---

## 3. Non-Negotiable Visual & Code Rules
- **Pixel Scale:** Always render standard `16×20` humanoids, `32×32` actions, and `24×24` SpriteCook animals at `Config.VILLAGER_SCALE` (`1.25`) with `smooth: false`. Never introduce ad-hoc scales (`1.05`, `1.15`, `1.18`, `1.22`).
- **Asset URLs:** Always use `Config.assetUrl(...)` / `Config.addonUrl(...)`. Never hardcode `/home/turtyl/...` paths in village scenes, data files, or props.
- **Required Art Set per Realm:** `composite_base[_sunlit]`, `south_ext[_sunlit|_snow]`, `roofs`, `canopy[_sunlit]`, `snow_ground`, `snow_roofs`, `snow_canopy`, `snow_trail_mask`, and 1-to-1 matched `depth_<prefix>/{glade,sunlit,roofs,snow}/`.
- **Single Source of Truth:** Edit in `desktop_widget/`, then run `python3 standalone/scripts/sync_qml_from_desktop_widget.py` to keep `standalone/` in sync.
