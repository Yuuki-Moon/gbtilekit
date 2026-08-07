"""Wizard dialog for creating a new .gbdk-designer.json project."""

from collections.abc import Callable
from pathlib import Path

from nicegui import app, ui

from logic.project import Project, Tileset

DEFAULT_PROJECT_NAME = 'Untitled'
DEFAULT_TILESET_NAME = 'background'


def create_project(
    project_name: str,
    tileset_name: str,
    project_location: str,
) -> tuple[Project, Tileset, Path]:
    """Create and save a new project with its first tileset.

    The project file is saved as ``<location>/<project-name>.gbdk-designer.json``.
    The first tileset's PNG directory defaults to
    ``<location>/graphics/<tileset-name>/``.

    Returns:
        The new project, its first tileset, and the path the project was saved to.
    """
    location = Path(project_location).resolve()
    project_path = location / f'{project_name}.gbdk-designer.json'
    png_dir = str(location / 'graphics' / tileset_name)
    project = Project(name=project_name)
    tileset = Tileset(name=tileset_name, png_dir=png_dir)
    project.tilesets.append(tileset)
    project.save(project_path)
    return project, tileset, project_path


def open_new_project_dialog(on_created: Callable[[Project, Tileset, Path], None]) -> None:
    """Open a dialog to create a new project and its first tileset.

    The project file is saved as ``<location>/<project-name>.gbdk-designer.json``.
    The first tileset's PNG directory defaults to
    ``<location>/graphics/<tileset-name>/``.

    Args:
        on_created: Callback invoked with the new project, tileset, and the path
            the project file was saved to.
    """
    with ui.dialog() as dialog, ui.card().classes('w-96'):
        ui.label('New Project').classes('text-xl font-bold')
        name_input = ui.input(label='Project name', value=DEFAULT_PROJECT_NAME) \
            .classes('w-full') \
            .mark('project-name-input')
        tileset_input = ui.input(label='Tileset name', value=DEFAULT_TILESET_NAME) \
            .classes('w-full') \
            .mark('tileset-name-input')
        with ui.row().classes('w-full items-center gap-2'):
            location_input = ui.input(label='Project location', value='') \
                .classes('flex-1') \
                .mark('project-location-input')
            picker = ui.element('input').props('type="file" webkitdirectory') \
                .style('display: none')

            async def browse() -> None:
                if app.native.main_window is not None:
                    import webview
                    try:
                        result = await app.native.main_window.create_file_dialog(
                            dialog_type=webview.FileDialog.FOLDER,
                            directory=location_input.value or str(Path.home()),
                        )
                        if result:
                            location_input.value = result[0]
                            return
                    except Exception as error:
                        ui.notify(f'Native folder picker failed: {error}', type='warning')
                ui.run_javascript(f"document.getElementById('{picker.id}').click()")

            async def on_picker_change() -> None:
                path = await ui.run_javascript(
                    f"""
                    const el = document.getElementById('{picker.id}');
                    if (el.files.length > 0 && el.files[0].path) {{
                        const fullPath = el.files[0].path;
                        const lastSep = fullPath.lastIndexOf('/');
                        return lastSep >= 0 ? fullPath.substring(0, lastSep) : fullPath;
                    }}
                    return '';
                    """
                )
                if path:
                    location_input.value = path

            ui.button('Browse', on_click=browse)
            picker.on('change', on_picker_change)

        def create() -> None:
            project_name = (name_input.value or '').strip()
            tileset_name = (tileset_input.value or '').strip()
            project_location = (location_input.value or '').strip()
            if not project_name:
                ui.notify('Project name is required', type='warning')
                return
            if not project_location:
                ui.notify('Project location is required', type='warning')
                return
            if not tileset_name:
                ui.notify('Tileset name is required', type='warning')
                return
            project, tileset, project_path = create_project(
                project_name, tileset_name, project_location
            )
            on_created(project, tileset, project_path)
            dialog.close()

        with ui.row().classes('w-full justify-end gap-2 mt-2'):
            ui.button('Cancel', on_click=dialog.close)
            ui.button('Create', on_click=create).props('color=primary').mark('create-project-button')

    dialog.open()
