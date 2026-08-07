"""Settings tab UI."""

from nicegui import ui

from logic.prefs import prefs

FONT_SIZES = {'small': '14px', 'medium': '16px', 'large': '18px', 'xlarge': '20px'}
FONT_SIZE_OPTIONS = {
    'small': 'Small',
    'medium': 'Medium',
    'large': 'Large',
    'xlarge': 'Extra Large',
}


def _apply_font_size(preset: str) -> None:
    ui.query('body').style(f'font-size: {FONT_SIZES[preset]}')
    prefs.font_size_preset = preset
    prefs.save()


def render() -> None:
    ui.label('General').classes('text-2xl font-bold leading-tight')
    with ui.column().classes('mt-1 gap-2'):
        with ui.row().classes('gap-2 items-center'):
            ui.label('Local settings file')
            ui.switch(value=prefs.use_local_settings_file).props('dense').mark('local-location-switch') \
                .on_value_change(lambda e: prefs.set_local_location(e.value))
        with ui.row().classes('gap-2 items-center'):
            ui.label('Remember last project')
            switch = ui.switch(value=prefs.remember_last_project).props('dense').mark('remember-last-project-switch')
            switch.bind_value(prefs, 'remember_last_project')
    ui.label('Appearance').classes('mt-6 text-2xl font-bold leading-tight')
    with ui.column().classes('mt-1 gap-2'):
        with ui.row().classes('gap-2 items-center'):
            ui.label('Font size')
            ui.select(FONT_SIZE_OPTIONS, value=prefs.font_size_preset) \
                .props('dense outlined').classes('w-40') \
                .mark('font-size-select') \
                .on_value_change(lambda e: _apply_font_size(e.value))
