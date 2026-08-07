# GBDK Designer

A desktop tool for designing Game Boy graphics that will be consumed by
[GBDK](https://github.com/gbdk-2020/gbdk-2020) C projects. The tool focuses on
**graphics only** — editing tiles, tilesets, and (future) tilemaps, sprites,
metasprites, and palettes — and exporting them into a GBDK source tree as PNGs
today and as `.c`/`.h` arrays later.

Built on [NiceGUI](https://nicegui.io) in native mode (pywebview desktop
window), targeting Python 3.10+.

## Status

Pre-alpha. The model is mid-refactor on the `master` branch:
`AGENTS.md` is the ground truth for current state and the in-flight plan.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
```

## Run

```bash
.venv/bin/python main.py
```

Opens a native desktop window (no browser needed).

## Test / lint / type check

```bash
.venv/bin/pytest          # ~65 unit + UI tests, ~1.4s wall
.venv/bin/ruff check .    # lint
.venv/bin/pyright         # type check
```

All three must pass at every commit.

## Repository layout

See `AGENTS.md` for the canonical vocabulary, current module map, and
refactor plan. Future-feature reservations live in `docs/ROADMAP.md`
(created in a later session).