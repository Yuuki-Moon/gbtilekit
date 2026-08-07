"""Main tab UI."""

from collections.abc import Callable
from pathlib import Path

from nicegui import app, ui

from logic.project import Project, Tileset


def render(on_do_something: Callable[[Project, Tileset], None]) -> None:
    tiles_folder = ''

    def create_project() -> None:
        nonlocal tiles_folder
        if not tiles_folder:
            ui.notify('Choose a tiles folder first', type='warning')
            return
        project = Project(name='Untitled')
        tileset = Tileset(name=Path(tiles_folder).name or 'tiles', png_dir=tiles_folder)
        project.tilesets.append(tileset)
        on_do_something(project, tileset)

    def set_folder(value: str | None) -> None:
        nonlocal tiles_folder
        tiles_folder = value or ''

    ui.button('New Project', on_click=create_project)

    with ui.column().classes('mt-6 gap-2 w-full'):
        ui.label('Tiles folder').classes('font-bold')
        with ui.row().classes('gap-2 w-full items-center'):
            path_input = ui.input(value=tiles_folder, on_change=set_folder) \
                .classes('flex-1') \
                .mark('tiles-folder-input')
            picker = ui.element('input').props('type="file" webkitdirectory') \
                .style('display: none') \
                .mark('tiles-folder-picker')

            async def browse() -> None:
                nonlocal tiles_folder
                if app.native.main_window is not None:
                    import webview
                    result = await app.native.main_window.create_file_dialog(
                        dialog_type=webview.FileDialog.FOLDER,
                        directory=tiles_folder,
                    )
                    if result:
                        path_input.value = result[0]
                        tiles_folder = result[0]
                else:
                    ui.run_javascript(f"document.getElementById('{picker.id}').click()")

            async def on_picker_change() -> None:
                nonlocal tiles_folder
                name = await ui.run_javascript(
                    f"""
                    const el = document.getElementById('{picker.id}');
                    return el.files.length > 0 ? el.files[0].webkitRelativePath.split('/')[0] : '';
                    """
                )
                if name:
                    tiles_folder = str((Path.cwd() / name).resolve())
                    path_input.value = tiles_folder

            ui.button('Browse', on_click=browse).mark('tiles-folder-browse')
            picker.on('change', on_picker_change)
