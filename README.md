# pythongui

A minimal [NiceGUI](https://nicegui.io) application boilerplate.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
```

## Run

```bash
.venv/bin/python main.py
```

Open http://localhost:8080.

Configuration is read from environment variables (see `.env.example`):
`NICEGUI_HOST`, `NICEGUI_PORT`, `NICEGUI_TITLE`, `NICEGUI_STORAGE_SECRET`.

## Test

```bash
.venv/bin/pytest
```

## Lint

```bash
.venv/bin/ruff check .
```
