# gbtilekit

A desktop editor for original Game Boy tiles, written in Python. It is meant
for games built with [GBDK](https://github.com/gbdk-2020/gbdk-2020), a C
development kit for the Game Boy.

Game Boy graphics are built from *tiles*: 8×8 pixel patterns that use only four
shades. A *tileset* is a collection of them. I built gbtilekit because I needed
a tool for drawing and organizing tiles, but I never had the time to finish it.

**Status: unfinished prototype, no longer in active development.** The tile
editor works, but the planned export to GBDK's C source format was never built,
and the tool hasn't been used in a finished game.

## What works

- Create a project, or reopen one from its folder
- Paint 8×8 tiles in four shades by clicking and dragging, with automatic saving
- Create, select and delete tiles in a thumbnail gallery
- Store each tile as an ordinary PNG file
- Reopen the last project at startup, and change the interface font size

The app's window title is "GBdk Designer", the project's earlier name.

## Engineering highlights

- **PNG codec without an image library.** [`logic/png_codec.py`](logic/png_codec.py)
  reads and writes tile images using only Python's standard library. An early
  version silently corrupted some PNGs made by other programs: it looked back
  by pixels when undoing PNG's row filters, but the format requires bytes. The
  app's own files never used those filters, so saving and reloading a tile
  didn't reveal the bug. Regression tests now cover all five filter types.
- **Portable projects.** A project is a JSON file that stores its image folder
  as a relative path, so the whole folder can be moved. Project files are
  written to a temporary file and then swapped in, so an interrupted save
  doesn't leave a half-written one.
- **Interface separate from logic.** Nothing in `logic/` imports the UI
  framework, so file formats and project handling can be tested on their own.
- **Headless UI tests.** The 104 tests include simulated user interactions,
  such as creating a project, and need no visible window.

| Path | Contents |
| --- | --- |
| `main.py` | Entry point, header and page layout |
| `components/` | Tile editor and settings |
| `views/` | New Project dialog |
| `logic/` | Project model, PNG codec, file operations and preferences |
| `tests/` | Unit and UI tests |

The interface uses [NiceGUI](https://nicegui.io) in a native desktop window.

## Getting started

You need Python 3.10 or newer. On macOS or Linux:

```bash
git clone https://github.com/Yuuki-Moon/gbtilekit.git
cd gbtilekit
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/python main.py
```

Choose **New Project**, pick a location, and start painting in the **Tile** tab.

To run the tests, linter and type checker:

```bash
.venv/bin/pytest
.venv/bin/ruff check .
.venv/bin/pyright --pythonversion 3.10
```

## Limitations

- Tiles are saved only as PNGs. Using them in a GBDK game requires a separate
  conversion step.
- A project file can hold several tilesets, but the interface opens only the first.
- There is no undo.
- There is no packaged installer, and the checks run only locally, not in CI.

## What I would do next

1. Export tilesets as `.c` and `.h` files that a GBDK project can compile.
2. Support multiple tilesets in the interface.
3. Add a tilemap editor for arranging tiles into backgrounds.

## How it was built

I set the scope, architecture and conventions, and directed and reviewed the
work. AI coding agents wrote much of the implementation. The instructions and
decision log they worked from are in [`AGENTS.md`](AGENTS.md).

## License

[MIT](LICENSE). The bundled Pixelify Sans font has its own license, the
[SIL Open Font License](assets/fonts/OFL.txt).

## Screenshot

![The tile editor, with a gallery of four tiles on the left and a heart tile open in the 8×8 painting grid](docs/screenshot.png)

*The tile editor with sample tiles made for this screenshot.*
