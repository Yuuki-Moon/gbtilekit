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

## Reserved for future work

These features are intentionally not implemented yet. The identifiers are
reserved in the codebase and in `AGENTS.md`:

- **TileMap** — 2D grid of tile indices for background composition
- **Sprite** — OBJ tile patterns
- **Metasprite** — composed sprites made of multiple OBJ placements
- **Accessibility** — font size and UI scaling option that increases all text
  and widget sizes for readability

## Known issues

- **Project files store `png_dir` as an absolute path.** A `.gbdk-designer.json`
  created on one machine (or in one directory) will not find its tile PNGs if
  moved. The planned fix is to store `png_dir` relative to the project file's
  parent directory and resolve it to an absolute path at load time, with
  `Project` remembering the path it was loaded from.

## Out of scope

- **GBC / Game Boy Color**: no `GBPalette`, no GBC hardware mode, no color
  palettes. DMG four-shade graphics only.
- **Sound, music, input handling, game code generation**: GBdk Designer is a
  graphics companion tool only.
