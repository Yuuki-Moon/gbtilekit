"""NiceGUI application entry point."""

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

from nicegui import app, ui

from components import settings_tab, tile_tab
from logic import on_shutdown, on_startup
from logic.prefs import prefs
from logic.project import Project, Tileset
from logic.settings_folder import open_settings_folder
from logic.state import app_state
from views.new_project_dialog import open_new_project_dialog

# Icon location: path is relative to the working directory (project root),
# e.g. 'assets/icon.ico' = <project>/assets/icon.ico.
# Format: a single .ico works for the web favicon, the native window icon on
# Linux (Qt backend), and is required for the native window icon on Windows.
TITLE = 'GBdk Designer'
ICON = 'assets/icon.ico'

FONT_FAMILY = 'Pixelify Sans'
FONT_SIZES = {'small': '14px', 'medium': '16px', 'large': '18px', 'xlarge': '20px'}
FONT_CSS = """
@font-face {
    font-family: 'Pixelify Sans';
    font-style: normal;
    font-weight: 400 700;
    font-display: swap;
    src: url('/fonts/PixelifySans-latin.woff2') format('woff2');
    unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA,
        U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191,
        U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
    font-family: 'Pixelify Sans';
    font-style: normal;
    font-weight: 400 700;
    font-display: swap;
    src: url('/fonts/PixelifySans-latin-ext.woff2') format('woff2');
    unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF,
        U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020,
        U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF;
}
"""

app.add_static_files('/fonts', 'assets/fonts')

app.on_startup(on_startup)
app.on_shutdown(on_shutdown)


def _restore_last_project() -> list[str]:
    if app_state.ready_to_operate:
        return []
    if not prefs.remember_last_project or not prefs.last_project_path:
        return []
    try:
        project = Project.load(prefs.last_project_path)
    except (OSError, ValueError):
        prefs.last_project_path = None
        prefs.save()
        return ['Last project could not be opened and has been forgotten']
    if not project.tilesets:
        return ['Last project has no tilesets']
    app_state.make_ready(project, project.tilesets[0])
    prefs.set_project_file(Path(prefs.last_project_path))
    return []


@ui.page('/')
def index() -> None:
    notifications = _restore_last_project()
    ui.colors(primary='#4e2a3b', secondary='#7b6b5a', accent='#2e2e2c')
    ui.query('body').style('background-color: #c8c6b9')
    ui.query('body').style(f'font-family: {FONT_FAMILY}, monospace')
    ui.query('body').style(f'font-size: {FONT_SIZES.get(prefs.font_size_preset, "16px")}')
    ui.query('body').style('letter-spacing: 0.03em')
    ui.add_head_html(f'<style>{FONT_CSS}</style>')
    ui.add_head_html(
        '<style>.q-tab.disabled .q-tab__label, .q-tab.disabled .q-tab__icon { visibility: hidden; }'
        ' .q-btn { font-weight: bold; }</style>'
    )
    tile_tab_refresh: Callable[[], None] | None = None
    show_settings = False

    def show_workspace() -> None:
        nonlocal show_settings
        show_settings = False
        settings_view.style('display: none')
        tabs_container.style('display: block')

    def show_settings_view() -> None:
        nonlocal show_settings
        show_settings = True
        tabs_container.style('display: none')
        settings_view.style('display: block')

    def toggle_settings() -> None:
        if show_settings:
            show_workspace()
        else:
            show_settings_view()
        prefs.save()

    def activate_project(project: Project, tileset: Tileset, project_path: Path) -> None:
        app_state.make_ready(project, tileset)
        prefs.set_project_file(project_path)
        if prefs.remember_last_project:
            prefs.last_project_path = str(project_path)
        project_label.set_text(project.name)
        tileset_label.set_text(tileset.name)
        show_workspace()
        tab_tile.enable()
        tabs.set_value(tab_tile)
        if tile_tab_refresh is not None:
            tile_tab_refresh()

    def on_project_created(project: Project, tileset: Tileset, project_path: Path) -> None:
        activate_project(project, tileset, project_path)

    def load_project_from_path(path: str) -> None:
        try:
            project = Project.load(path)
        except (OSError, ValueError) as error:
            ui.notify(f'Could not open project: {error}', type='warning')
            return
        if not project.tilesets:
            ui.notify('Project has no tilesets', type='warning')
            return
        activate_project(project, project.tilesets[0], Path(path))

    def open_project_folder(folder: str) -> None:
        candidates = sorted(Path(folder).glob('*.gbdk-designer.json'))
        if not candidates:
            ui.notify('No .gbdk-designer.json found in the selected folder', type='warning')
            return
        load_project_from_path(str(candidates[0]))

    async def open_project() -> None:
        if app.native.main_window is not None:
            import webview
            try:
                result = await app.native.main_window.create_file_dialog(
                    dialog_type=webview.FileDialog.FOLDER,
                    directory=str(Path.home()),
                )
                if result:
                    open_project_folder(result[0])
                    return
            except Exception as error:
                ui.notify(f'Native folder picker failed: {error}', type='warning')
        ui.run_javascript(f"document.getElementById('{folder_picker.id}').click()")

    async def on_folder_picked() -> None:
        path = await ui.run_javascript(
            f"""
            const el = document.getElementById('{folder_picker.id}');
            if (el.files.length > 0 && el.files[0].path) {{
                const fullPath = el.files[0].path;
                const lastSep = fullPath.lastIndexOf('/');
                return lastSep >= 0 ? fullPath.substring(0, lastSep) : fullPath;
            }}
            return '';
            """
        )
        if path:
            open_project_folder(path)

    with ui.header().classes('items-center justify-between bg-[#4e2a3b] text-white'):
        with ui.row().classes('items-center gap-4'):
            ui.button(icon='settings').props('flat round color=white') \
                .classes('text-white') \
                .mark('settings-tab') \
                .on('click', lambda: toggle_settings())
            ui.label(TITLE).classes('text-xl font-bold')
        with ui.row().classes('items-center gap-4'):
            project_label = ui.label(
                app_state.project.name if app_state.project else 'No project'
            ).classes('text-base').mark('project-name-label')
            tileset_label = ui.label(
                app_state.current_tileset.name if app_state.current_tileset else ''
            ).classes('text-base').mark('tileset-name-label')
            ui.button('New Project', on_click=lambda: open_new_project_dialog(on_project_created)) \
                .mark('new-project-button')
            folder_picker = ui.element('input').props('type="file" webkitdirectory') \
                .style('display: none') \
                .on('change', on_folder_picked)
            ui.button('Open Project', on_click=open_project).mark('open-project-button')

    with ui.column().classes('bg-[#d5d3c2]').style('display: none') as settings_view:
        settings_tab.render()

    with ui.column() as tabs_container:
        with ui.tabs() as tabs:
            default_tab = ui.tab('Default').disable()
            tab_tile = ui.tab('Tile')
            if not app_state.ready_to_operate:
                tab_tile.disable()

        def on_tab_change() -> None:
            prefs.save()
            if tabs.value == tab_tile.props['name'] and tile_tab_refresh is not None:
                tile_tab_refresh()

        tabs.on_value_change(lambda _: on_tab_change())
        with ui.tab_panels(tabs, value=default_tab):
            with ui.tab_panel(default_tab).classes('bg-[#d5d3c2]'):
                pass
            with ui.tab_panel(tab_tile).classes('bg-[#d5d3c2]'):
                tile_tab_refresh = tile_tab.render()

    if app_state.ready_to_operate:
        tab_tile.enable()
        tabs.set_value(tab_tile)
        if tile_tab_refresh is not None:
            tile_tab_refresh()

    for message in notifications:
        ui.notify(message, type='warning')


def _run_app() -> None:
    app.native.start_args['icon'] = ICON    # native window icon (title bar/taskbar)
    ui.run(
        host='127.0.0.1',   # local only — not reachable from the LAN
        port=8080,
        title=TITLE,  # used as the browser tab title and window title
        favicon=ICON,                        # browser-tab favicon
        native=True,          # open a standalone desktop window (pywebview)
        reload=False,         # disable uvicorn file-watcher for the desktop build
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='GBdk Designer')
    parser.add_argument(
        '--open-settings',
        action='store_true',
        help='Open the settings folder in the file manager and exit',
    )
    args, _unknown = parser.parse_known_args()
    if args.open_settings:
        open_settings_folder()
        sys.exit(0)
    _run_app()


if __name__ == '__mp_main__':
    _run_app()
