# Widgetwick — Agent Collaboration Guide (`AGENTS.md`)

This document defines the working contract, repository topology, architecture guardrails, and handoff rules for AI agents assisting on **Widgetwick**.

---

## 1. Repository Topology (Critical)

Widgetwick uses a **two-repository, one-way export model**:
- **Private development repository (source of truth):** holds full git history, local art assets (`app/assets/`), release automation (`.github/workflows/release.yml`), and local desktop integration.
- **Public repository (`github.com/patthaturtle/Widgetwick`):** a **source-only, one-way export** generated via `python3 scripts/package_public_source.py`.

**Rules:**
- Never merge or commit changes directly into the public repository as an independent source of truth — the next export from the private dev repo will overwrite them.
- Never leak third-party commercial asset packs, loose derived PNGs (`app/assets/`), reference screenshots (`reference/`), or private release workflows into the public repository.

---

## 2. Roles & Ownership

| Agent | Role | Repository Access | Primary Responsibilities |
|---|---|---|---|
| **Antigravity** | Primary Developer | Local dev repo (read/write + full assets & Qt 6 runtime) | Feature implementation (QML/JS/C++/Python), art pipeline, CI/CD, standalone sync, visual & runtime testing, releases, and public-source exports. |
| **Taco (Muse)** | Independent Reviewer & Strategist | Public repo (**read-only**) | Code review & architecture audits, documentation (`README.md`, release notes, FAQs), UX/onboarding review, roadmap & community/Reddit launch prep, and concrete change proposals. |

**Single-owner rule:** One task has one owner. All repository edits are applied locally by the primary developer (Antigravity) after owner approval.

**Decision priority:** The project owner (**Patryk**) is the final decision-maker. If an explicit owner instruction, `AGENTS.md`, and `ARCHITECTURE.md` ever conflict, the owner's explicit instruction takes precedence (and the docs should be updated afterward).

**Docs & promotion integrity:** Never invent metrics, performance numbers, privacy promises, or platform support claims. Any public post or community copy must accurately disclose that Patryk is the creator and follow each community's self-promotion and AI-assistance rules.

---

## 3. Source of Truth & Sync Rules

- **QML / JS source of truth:** Always edit village scenes, data, and UI in `desktop_widget/`, then run:
  ```bash
  python3 standalone/scripts/sync_qml_from_desktop_widget.py
  ```
  to update `standalone/qml/village/`.
- **Exceptions (`SKIP_FILES`):** The following 5 standalone service files are maintained directly in `standalone/qml/village/` and are intentionally skipped by the sync script:
  - `VillageWeatherService.qml`
  - `VillagePowerService.qml`
  - `VillageNewsService.qml`
  - `VillageFreeGamesService.qml`
  - `VillagePcHealthService.qml`
- **Fragile sync transforms:** `sync_qml_from_desktop_widget.py` performs exact block replacements in `UnderCanopyScene.qml`, `VilewickScene.qml`, and `VillageWidget.qml` (to strip Quickshell/Hyprland-only hooks and rewrite local asset URLs to `qrc:/widgetwick/...`). If those blocks are modified in `desktop_widget/`, update the sync script in the same change.
- **Hardcoded local paths:** `VillageConfig.js` and the Quickshell host files (`VillageWidget.qml`, `UnderCanopyScene.qml`, `VillageNewsService.qml`) are explicitly whitelisted in `scripts/audit_villages.py` for local Hyprland/Quickshell execution; standalone builds rewrite asset paths to `qrc:/widgetwick/...` during sync. Never add new hardcoded paths to other scenes or data files.

---

## 4. Architecture & Visual Rules

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full "Shared Chassis + Signature Biome Plugin" specification. Non-negotiables:
- Always use `Config.assetUrl(...)` / `Config.addonUrl(...)` in village scenes and data files.
- Always render pixel-art sprites at `Config.VILLAGER_SCALE` (`1.25`) or `1.0` with `smooth: false`.
- New villages must be scaffolded via `python3 scripts/new_village.py <realm_id> "<Display Name>"` and extend `BaseVillageScene` / `GenericVillageScene`, `BaseVillager`, and `BaseLightingOverlay`.

---

## 5. Validation Commands

- **In a public / source-only checkout (no `app/assets/`):**
  ```bash
  python3 scripts/audit_villages.py --source-only
  ```
  > **Read-only boundary:** Taco must **never** run `audit_villages.py --runtime` in the public checkout, because `--runtime` runs `sync_qml_from_desktop_widget.py` first and writes files. Always use `--source-only` in read-only reviews.
- **In the full local development environment (required before committing code changes):**
  ```bash
  python3 scripts/audit_villages.py --runtime
  cmake --build standalone/build -j$(nproc)
  ```
- **Before exporting to the public repository:**
  ```bash
  python3 scripts/package_public_source.py
  ```

---

## 5.1 Token-Efficiency Guardrails

- **Automatic handoff:** `.agents/hooks.json` saves `.agents/HANDOFF.md` at **0 LLM tokens** when each turn stops (including quota/error stops) and injects it once on new session start. Use it only when continuing prior work.
- **Large files & images:** For 50 KB+ files, read targeted line ranges and patch with `edit_file` (avoid full-file `write_file` rewrites). Avoid re-reading identical PNGs; prefer a single contact sheet for visual checks.
- **Fresh chats on model switch:** When switching models (e.g., Claude → Gemini), start a new chat instead of switching mid-thread on a large context.

---

## 6. Task Handoff Protocol (Human-in-the-Loop)

When Taco submits an audit, documentation draft, or change proposal through the project owner, use this concise format:

1. **Reviewed Commit:** Exact public commit hash (e.g., `a0632de`) so feedback stays synced to a known state.
2. **Goal:** What problem this solves or improves.
3. **Output Type:** `review` | `docs` | `patch-proposal` | `research`.
4. **Scope / Files:** Exact files referenced or proposed for change.
5. **Assumptions & Blind Spots:** Explicitly note anything that could not be verified without `app/assets/`, `release.yml`, or the local Qt 6 / Hyprland runtime.
6. **Verification for Antigravity:** Checks to run locally before merging (e.g., `audit_villages.py --runtime`, standalone build, visual check).

**Feedback loop:** After changes are applied and exported to the public repository, report the outcome and the **new public commit hash** back to Taco so future reviews start from the updated baseline.
