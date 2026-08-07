# AGENTS.md

Ground truth for opencode (and any AI assistant) working in this repo. Read
this before touching code. Update it whenever you change the architecture,
vocabulary, or workflow.

## Mission

**GBDK Designer** is a desktop tool for designing Game Boy graphics that will
be consumed by [GBDK](https://github.com/gbdk-2020/gbdk-2020) C projects. The
tool focuses on **graphics only** — editing tiles, tilesets, and (future)
tilemaps, sprites, metasprites, and palettes, and exporting them into a GBDK
source tree as PNGs today and as `.c`/`.h` arrays later. It does not generate
or edit game code, sound, or any non-graphics asset.

The tool is built on [NiceGUI](https://nicegui.io) in native mode (pywebview
desktop window), targeting Python 3.10+.

## GBDK domain context

GBDK has no enforced project layout. Different teams place `gfx/`, `src/`,
`res/`, `banks/` differently. So GBdk Designer uses a **tool-project file**
model (mirroring [GBTD/GBMB](https://github.com/bwdvred/GBTD-GBMB-the-easy-way)):
each `.gbdk-designer.json` file IS one project, holds all editable data plus
per-asset export destinations, and lives wherever the user wants it.

Game Boy hardware worth knowing:
- A **Tile** is one 8×8 pattern, 2bpp (16 bytes once delivered to GBDK).
- **BG** vs **OBJ**: background tiles and sprite tiles live in separate VRAM
  regions; tomorrow both will be edited with the same 8×8 editor.
- **Tileset**: collection of tile patterns; persisted as loose PNGs in a
  per-tileset folder next to the project file (default `graphics/<name>/`).
- **Tilemap**: a 2D grid of tile indices (background composition). Future.
- **Metasprite**: a composed sprite out of multiple OBJ placements. Future.
- DMG has exactly **4 shades** (light→dark, indices 0–3) — explicitly NOT
  "colors".
- "DMG green" and "grayscale" are **Display themes** — cosmetic RGB skins of
  the same 4 underlying shades. They exist only in the editor; PNG export
  renders the grays theme.
- **GBPalette** is reserved for a *real* GBC palette (4 RGB entries used by
  `set_bkg_palette`). DMG has no GBPalette. GBC support is future.

## Canonical vocabulary table

| Term                | Meaning                                                        | Code identifier            |
| ------------------- | -------------------------------------------------------------- | -------------------------- |
| **Project**         | The GBDK graphics tool-project; a `.gbdk-designer.json` file.  | `Project`                  |
| **Tile**            | One 8×8 Game Boy tile pattern (2bpp).                          | `Tile`                     |
| **Tileset**         | A collection of `Tile`s, persisted as loose PNGs.              | `Tileset`                  |
| **TileMap**         | A 2D grid of tile indices (future).                            | `TileMap`                  |
| **Sprite**          | An OBJ tile pattern (future).                                  | `Sprite`                   |
| **Metasprite**      | A composed sprite (multiple OBJ placements) (future).          | `Metasprite`               |
| **Shade**           | DMG shade 0–3. `BLANK_SHADE = 0` is the lightest (eraser).      | `Literal[0, 1, 2, 3]`      |
| **DisplayTheme**    | Cosmetic RGB mapping for the 4 DMG shades (future, reserved).  | `DisplayTheme`             |
| **GBPalette**       | Real GBC 4-color palette (future).                             | `GBPalette`                |
| **Tileset kind**    | `"background"` vs `"object"` (future, reserved).                | `TilesetKind`              |
| **Display theme value** | `"dmg-green"` or `"grayscale"` literals (future).       | `str` literal              |
| **App prefs**       | Tool-level user preferences (last project, defaults).         | `AppPrefs`                 |
| **Tiles dir**       | Folder of PNG tiles for one tileset.                           | `Tileset.png_dir`          |

### Reserved identifiers (do not squat or rename)

These names are reserved for future features. Use them only when implementing
the matching feature, and never re-purpose them for something else.

`TileMap`, `Sprite`, `Metasprite`, `GBPalette`, `gbdk_io` (future `.c`/`.h`
emitter module), `TilesetKind.OBJECT`, `GBC` hardware mode literal.

### Spelling rules

- **Code identifiers**: American English — `gray`, `color`, `gray_theme`.
- **UI labels**: free-form ("Grayscale", "DMG green" — capitalization
  matches NiceGUI typography conventions for the chosen font).
- One spelling per concept across the codebase.

## Current repository state

(Updated as the refactor progresses. Today: Session 5 complete.)

```
gbtilekit/
├── components/                  # UI tabs
│   ├── __init__.py
│   ├── settings_tab.py          # settings UI
│   └── tile_tab.py              # tile editor
├── logic/                       # application logic, no NiceGUI imports
│   ├── __init__.py              # re-exports AppState/on_startup/on_shutdown
│   ├── lifecycle.py             # startup/shutdown hooks
│   ├── png_codec.py             # pure-Python PNG encode/decode
│   ├── prefs.py                 # tool-level user preferences
│   ├── project.py               # Project + Tileset models
│   ├── settings_folder.py       # open prefs folder in OS file manager
│   ├── state.py                 # AppState singleton
│   ├── tile.py                  # Tile (8x8 shade grid)
│   └── tile_files.py            # PNG filesystem operations
├── views/                       # top-level UI views
│   ├── __init__.py
│   └── new_project_dialog.py    # New Project wizard
├── tests/
│   ├── conftest.py
│   ├── test_*.py
│   └── tile_*.png (gitignored)
├── docs/
│   └── ROADMAP.md               # reserved features + out-of-scope notes
├── assets/
│   ├── fonts/
│   └── icon.ico
├── main.py
├── pyproject.toml
├── README.md
└── .gitignore
```

## Run commands

```bash
.venv/bin/ruff check .    # lint
.venv/bin/pyright         # type check (installed in Session 0.3)
.venv/bin/pytest          # ~98 unit + UI tests, ~1.2s wall
```

All three must pass at every commit. `native=True` UI tests run headless via
the NiceGUI `user` plugin (configured in pyproject `[tool.pytest.ini_options]`
via `addopts = '-p nicegui.testing.user_plugin'`).

The New Project wizard lives in `views/new_project_dialog.py` and is opened
from the header bar. The legacy "Project" tab and folder picker were removed
in Session 4. Session 5 added the Open Project button, restore-last-project on
startup, tile deletion, and the `--open-settings` CLI flag. The workspace uses
a tab bar with a disabled, blank **Default** tab (selected when no project is
active) and a **Tile** tab that enables with a project; settings live behind
the header gear icon.

The repository uses a **flat layout**: `components/`, `logic/`, `views/`,
`tests/`, `docs/`, `main.py`, `pyproject.toml`, etc. all live at the workspace
root. There is no `gbtilekit/` source package wrapper; the pip package name is
`gbtilekit` for metadata only.

## Workflow rules

- **One commit per logical step.** The plan documents ~21 commits across 5
  sessions; each commit is small enough to review independent of the next.
- **Green tree at every commit.** After each commit, all three gates
  (`ruff`/`pyright`/`pytest`) must pass. If a change intentionally leaves
  tests red (only acceptable in Session 3 step 3.5→4.4 transition), say so
  explicitly in the commit message.
- **Hard-cut migration**: there are no previous shipped users other than the
  author. When the architecture changes (Settings → Project+AppPrefs), do
  not write migration code — just delete the old module and document the
  break in README.
- **No placeholders committed.** If a future feature (Tilemaps, Sprites,
  …) is not implemented this session, do not add empty stubs. Add it to
  `docs/ROADMAP.md` instead so the reservation is documented without a
  dead-code file. (Past AI sessions committed `second_tab.py`,
  `logic/stopwatch.py`, `logic/files.py` as boilerplate exercises; those
  have all been deleted.)
- **Vendored docs forbidden.** The previous `llm.txt` (57KB NiceGUI
  reference) was deleted in Session 0.1 and gitignored. If you need the
  NiceGUI reference, fetch it live via `web_fetch`.
- **New prefs options must follow conventions.** Before adding any option to
  the settings panel, research how comparable open-source tools group that
  kind of option (search the web for e.g. "settings Appearance vs General
  font size"). Follow the dominant convention: visual/appearance options
  (font size, theme, density) live in their own **Appearance** section,
  behavioral options (remember-last-project, storage location) live in
  **General**; never dump appearance options into General. Note the research
  result and the chosen placement in the commit message.

## Decision log

Append a new dated entry each time you change a decision made in an earlier
session.

### 2026-08-07 — Portable project files (Session 5.6)

- **`png_dir` is now stored relative to the project file** and resolved to an
  absolute path at load time (`_to_relative`/`_to_absolute` in
  `logic/project.py`). In memory, `Tileset.png_dir` stays absolute; only the
  JSON on disk holds the relative form. Absolute paths in older project files
  load unchanged (no migration needed); paths on a different drive fall back
  to absolute. `Project` now records `project_file` (the path it was loaded
  from / saved to). The old absolute-path portability issue is gone from the
  ROADMAP Known issues list.
- **Accessibility plan**: the ROADMAP accessibility item now names an
  **OpenDyslexic font option** (plus a future full UI-scale control) as the
  next accessibility feature. The font-family is currently fixed to Pixelify
  Sans; adding OpenDyslexic will mean a new `AppPrefs` key, a bundled
  `assets/fonts/OpenDyslexic-*.woff2`, an extra `@font-face`, and a font
  selector in the **Appearance** settings section (per the conventions rule).

### 2026-08-07 — DMG shell theme (Session 5.4)

- **UI chrome uses physical DMG-01 shell colors**: body background is the
  console's warm beige `#c8c6b9`, the header and primary accent are the dark
  maroon of the D-pad/A-B buttons `#4e2a3b`, the screen-bezel dark gray
  `#2e2e2c` is the accent, and `#7b6b5a` is the warm secondary. Tab panels and
  the settings view use the lighter shell tone `#d5d3c2`.
- **Painting palette untouched**: `DMG_GREEN` (the four tile shades) and the
  grid cell colors are unchanged; only the surrounding UI chrome (borders,
  ring, placeholder text, theme colors, header) moved to the shell palette.
- **Open Project picks a folder**: the header **Open Project** button now
  opens a native folder picker (pywebview `FileDialog.FOLDER` with try/except
  fallback to the HTML `webkitdirectory` input) and auto-discovers the first
  `.gbdk-designer.json` inside the selected directory.
- **Font size picker**: the settings tab has a **Font size** dropdown
  (Small/Medium/Large/Extra Large) that scales the body `font-size` from
  14px to 20px. Preset stored in `AppPrefs.font_size_preset` and applied on
  every page load. The pixel-art grid cells and thumbnails remain fixed-size.
- **Accessibility item added to ROADMAP**: a future font-size / UI-scaling
  option.

### 2026-08-07 — Workspace views (Session 5.3)

- **Default tab restored**. The workspace again uses `ui.tabs`/`ui.tab_panels`
  with a disabled, blank **Default** tab selected by default and a **Tile** tab
  that is disabled until a project is active. Nothing work-related is open by
  default; settings live behind the header gear icon. The gear toggles `display`
  between the whole tab container and the pre-rendered settings column;
  `prefs.save()` runs on each toggle. On project activate/restore the Tile tab
  is enabled, selected, and shown.
- **Directory picker hardened**. The New Project **Browse** button wraps the
  pywebview `create_file_dialog(FOLDER)` call in a try/except and falls back to
  the hidden HTML `webkitdirectory` input on failure. The fallback extracts the
  parent directory from `files[0].path` (Chromium API) instead of the broken
  `webkitRelativePath.split('/')[0]` filename join.
- **Open Project uses no file filter**: pywebview's `parse_file_type` regex
  rejects `*.gbdk-designer.json` (hyphen is not a `\w` char), which crashed the
  native dialog. The `file_types` argument is dropped; invalid picks are
  rejected by `load_project_from_path`.
- **New auto-selects**: creating a tile via the tile editor's **New** button now
  loads it into the editor and selects it in the gallery.
- **Pixel-art thumbnails**: gallery `ui.image` previews get
  `image-rendering: pixelated` so tiles upscale by integer factor without
  smoothing.
- **Tests**: the tile panel stays in the DOM via `tab_panels` keep-alive, so
  `should_see` assertions pass regardless of the active tab.

### 2026-08-07 — Workspace views (Session 5.2)

- **No tab bar**. The `ui.tabs`/`ui.tab_panels` layout was removed from
  `main.py`. The workspace now defaults to the tile editor (with a placeholder
  until a project is active), and settings live behind the gear icon in the
  header (left of the app title). Toggling between the tile and settings views
  swaps `display` on two pre-rendered `ui.column` containers; `prefs.save()` is
  called on each toggle.
- **Open Project uses no file filter**: pywebview's `parse_file_type` regex
  rejects `*.gbdk-designer.json` (hyphen is not a `\w` char), which crashed the
  native dialog. The `file_types` argument is dropped; invalid picks are
  rejected by `load_project_from_path`.
- **New auto-selects**: creating a tile via the tile editor's **New** button now
  loads it into the editor and selects it in the gallery.
- **Pixel-art thumbnails**: gallery `ui.image` previews get
  `image-rendering: pixelated` so tiles upscale by integer factor without
  smoothing.
- **Tests**: `user.find('Tile').click()` lines removed (no tabs); the remember
  test now verifies prefs are saved by toggling the settings gear twice.

### 2026-08-07 — Housekeeping (Session 5.1)

- **Local prefs file location fixed**: `AppPrefs.set_project_file()` now stores
  the local prefs file as `prefs.json` next to the project file, not as the
  project file itself. Wired on New Project, Open Project, and restore-on-startup.
- **`ui.run(reload=False)`**: uvicorn file-watcher disabled for the native
  desktop build.
- **Stale "Project tab" string removed**: the missed occurrence at
  `tile_tab.py:165` is now fixed.
- **Dead `# noqa` directives removed**: `S607` (not enabled) and `B028`
  (misapplied) comments deleted.
- **Restore-failure notification**: a missing or corrupt last project now shows
  a warning toast instead of failing silently.
- **Vocabulary drift accepted**: the editor code uses `color`/`FIRST_COLOR`/
  `selected_color_index` for DMG shades while AGENTS.md reserves `Shade`/
  `BLANK_SHADE`. This is documented as a known, low-priority inconsistency to
  be aligned in a future vocabulary pass.

### 2026-08-07 — Session 5 completion

- **Project lifecycle closed**: Open Project, restore-last-project on startup,
  tile deletion, and the `--open-settings` CLI flag are implemented.
- **CLI flag behavior**: `python main.py --open-settings` opens the current
  prefs folder (system or local) in the OS file manager and exits without
  launching the UI.
- **`parse_known_args` for argparse**: allows pytest's NiceGUI user plugin to
  run `main.py` as `__main__` without consuming pytest's own CLI arguments.

### 2026-08-07 — Scope clarification (Session 4)

- **DMG only**: the tool covers original Game Boy (DMG) graphics for GBDK. GBC,
  Super Game Boy, and other variants are out of scope.
- **No DisplayTheme abstraction**: DMG green is the only editor skin and is
  hardcoded in `tile_tab.py`. There is no theme switch and no `DisplayTheme`
  class. The identifier `DisplayTheme` remains reserved for a future UI skin
  system if one is ever added.

### 2026-08-07 — Initial decisions (Session 0)

- **Scope locked**: GBDK graphics companion; graphics only.
- **Workflow 2 locked**: GBTD-style tool-project file (`.gbdk-designer.json`),
  per-tileset PNG storage auto-defaulted to `graphics/<name>/`, per-tileset
  export config (only the destination path field ships today; variable/bank
  fields arrive with the C-source emitter).
- **DMG-greens vs grayscale** are **display themes**, NOT palettes. Real
  palettes (`GBPalette`) reserved for future GBC work.
- **Reserved nouns**: `Tile`, `Tileset`, `TileMap`, `Sprite`, `Metasprite`,
  `GBPalette`, `DisplayTheme`, `TilesetKind`, `gbdk_io`, `GBC` hardware
  mode. Do not re-purpose.
- **Hard-cut migration** for current users — no auto-migration. README
  documents the break.
- **No tab placeholder commits**. Future tabs (Tilemaps, Sprites, Palettes)
  added only when they ship. Document reservations in `docs/ROADMAP.md`.
- **Wizard for New Project** (multi-field dialog) instead of OS file dialog.
- **Header bar** ships in this PR (replaces the "Project" tab; restructures
  the `ready_to_operate` gate into a disabled "Tile" tab until a project is
  active).
- **Type checker**: pyright added in Session 0.3; strict per touched module.
- **Spelling**: American English in code (`GRAY_THEME`); UI labels are
  free-form.
- **PNG codec bugs** (encoder mask, decoder PNG-filter BPP, external-Paeth
  import) **are fixed as part of this PR** in Session 1.
- **Tests for external-Paeth import use a hand-crafted byte fixture**, not a
  Pillow dependency.
- **Repo/package name `gbtilekit`** (renamed from the stale `pythongui` after
  Session 1, when the remote was created). Keep package metadata and the
  per-user config dir on `gbtilekit`.