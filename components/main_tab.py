"""Main tab UI."""

from collections.abc import Callable
from pathlib import Path

from nicegui import app, ui

from logic import do_something
from logic.state import app_state


def render(on_do_something: Callable[[], None] = do_something) -> None:
    ui.button('New Project', on_click=on_do_something)

    with ui.column().classes('mt-6 gap-2 w-full'):
        ui.label('Tiles folder').classes('font-bold')
        with ui.row().classes('gap-2 w-full items-center'):
            path_input = ui.input(value=app_state.tiles_folder) \
                .classes('flex-1') \
                .bind_value(app_state, 'tiles_folder') \
                .mark('tiles-folder-input')
            picker = ui.element('input').props('type="file" webkitdirectory') \
                .style('display: none') \
                .mark('tiles-folder-picker')

            async def browse() -> None:
                if app.native.main_window is not None:
                    import webview
                    result = await app.native.main_window.create_file_dialog(
                        dialog_type=webview.FileDialog.FOLDER,
                        directory=app_state.tiles_folder,
                    )
                    if result:
                        path_input.value = result[0]
                else:
                    ui.run_javascript(f"document.getElementById('{picker.id}').click()")

            async def on_picker_change() -> None:
                name = await ui.run_javascript(
                    f"""
                    const el = document.getElementById('{picker.id}');
                    return el.files.length > 0 ? el.files[0].webkitRelativePath.split('/')[0] : '';
                    """
                )
                if name:
                    path_input.value = str((Path.cwd() / name).resolve())

            ui.button('Browse', on_click=browse).mark('tiles-folder-browse')
            picker.on('change', on_picker_change)
