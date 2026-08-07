# Roadmap

GBdk Designer targets **original Game Boy (DMG) graphics for GBDK projects only**.
No Game Boy Color, Super Game Boy, or other variants are in scope.

## Implemented

- `.gbdk-designer.json` project file with `Project` and `Tileset` models
- Tool-level preferences (`AppPrefs`) with system/local location toggle
- DMG 8x8 tile editor (4 shades, click-drag painting)
- Per-tileset PNG storage (default `graphics/<tileset>/`)
- Pure-Python PNG encode/decode for 2bpp indexed tiles
- New Project wizard and header bar
- Open Project (load existing `.gbdk-designer.json`)
- Restore last project on startup (when "Remember last project" is enabled)
- Tile deletion from the gallery
- `--open-settings` CLI flag to open the prefs folder
- Font size picker (Settings → Appearance)
- Portable project files: `png_dir` stored relative to the project file and
  resolved on load

## Reserved for future work

These features are intentionally not implemented yet. The identifiers are
reserved in the codebase and in `AGENTS.md`:

- **TileMap** — 2D grid of tile indices for background composition
- **Sprite** — OBJ tile patterns
- **Metasprite** — composed sprites made of multiple OBJ placements
- **Accessibility** — a dyslexia-friendly **OpenDyslexic** font option and a
  full UI-scale control that increases all text and widget sizes for
  readability. (A font-size picker already ships under Settings →
  Appearance; the font-family is currently fixed to Pixelify Sans.)

## Known issues

- None currently tracked.

## Out of scope

- **GBC / Game Boy Color**: no `GBPalette`, no GBC hardware mode, no color
  palettes. DMG four-shade graphics only.
- **Sound, music, input handling, game code generation**: GBdk Designer is a
  graphics companion tool only.
