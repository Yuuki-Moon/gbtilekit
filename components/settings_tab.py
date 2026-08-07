"""Settings tab UI."""

from nicegui import ui

from logic.prefs import prefs


def render() -> None:
    ui.label('General').classes('text-xl font-bold leading-tight')
    with ui.column().classes('mt-1 gap-2'):
        with ui.row().classes('gap-2 items-center'):
            ui.label('Local settings file')
            ui.switch(value=prefs.use_local_settings_file).props('dense').mark('local-location-switch') \
                .on_value_change(lambda e: prefs.set_local_location(e.value))
        with ui.row().classes('gap-2 items-center'):
            ui.label('Remember last project')
            switch = ui.switch(value=prefs.remember_last_project).props('dense').mark('remember-last-project-switch')
            switch.bind_value(prefs, 'remember_last_project')

