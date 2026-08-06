"""NiceGUI application entry point."""

import logging
import os

from nicegui import ui

logger = logging.getLogger(__name__)


def config(name: str, default: str) -> str:
    return os.getenv(name, default)


@ui.page('/')
def index() -> None:
    title = config('NICEGUI_TITLE', 'My NiceGUI App')
    ui.page_title(title)
    with ui.header().classes('items-center justify-between'):
        ui.label(title).classes('text-xl font-bold')
    with ui.column().classes('p-4'):
        ui.label('Hello, NiceGUI!')
        count = 0
        label = ui.label(f'Count: {count}')

        def increment() -> None:
            nonlocal count
            count += 1
            label.set_text(f'Count: {count}')

        ui.button('Increment', on_click=increment).props('unelevated color=primary')


if __name__ in {'__main__', '__mp_main__'}:
    logging.basicConfig(level=logging.INFO)
    ui.run(
        host=config('NICEGUI_HOST', '0.0.0.0'),
        port=int(config('NICEGUI_PORT', '8080')),
        title=config('NICEGUI_TITLE', 'My NiceGUI App'),
        storage_secret=config('NICEGUI_STORAGE_SECRET', ''),
        reload=True,
        show=False,
    )
