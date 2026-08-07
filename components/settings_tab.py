"""Settings tab UI."""

from nicegui import ui

from logic.settings import settings


def render() -> None:
    ui.label('Visual').classes('text-xl font-bold')
    with ui.column().classes('mt-4 gap-2'):
        ui.label('Tile').classes('text-lg font-bold')
        with ui.column().classes('gap-2'):
            with ui.row().classes('gap-2 items-center'):
                ui.label('Grayscale pixel grid')
                switch = ui.switch(value=settings.use_grayscale_palette).mark('grayscale-switch')
                switch.bind_value(settings, 'use_grayscale_palette')
