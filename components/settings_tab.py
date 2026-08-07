"""Settings tab UI."""

from nicegui import ui

from logic.settings import settings


def render() -> None:
    ui.label('General').classes('text-xl font-bold leading-tight')
    with ui.column().classes('mt-1 gap-2'):
        with ui.row().classes('gap-2 items-center'):
            ui.label('Local settings file')
            ui.switch(value=settings.use_local_settings_file).props('dense').mark('local-location-switch') \
                .on_value_change(lambda e: settings.set_local_location(e.value))
        with ui.row().classes('gap-2 items-center'):
            ui.label('Remember last project')
            switch = ui.switch(value=settings.remember_last_project).props('dense').mark('remember-last-project-switch')
            switch.bind_value(settings, 'remember_last_project')
    ui.label('Visual').classes('mt-6 text-xl font-bold leading-tight')
    with ui.column().classes('mt-1 gap-2'):
        with ui.row().classes('gap-2 items-center'):
            ui.label('Grayscale pixel grid')
            switch = ui.switch(value=settings.use_grayscale_palette).props('dense').mark('grayscale-switch')
            switch.bind_value(settings, 'use_grayscale_palette')
