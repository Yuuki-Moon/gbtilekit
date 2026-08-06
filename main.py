"""NiceGUI application entry point."""

from nicegui import app, ui

from components import main_tab, second_tab

# Icon location: path is relative to the working directory (project root),
# e.g. 'assets/icon.ico' = <project>/assets/icon.ico.
# Format: a single .ico works for the web favicon, the native window icon on
# Linux (Qt backend), and is required for the native window icon on Windows.
TITLE = 'Hello World'
ICON = 'assets/icon.ico'


@ui.page('/')
def index() -> None:
    with ui.tabs() as tabs:
        tab_main = ui.tab('Main')
        tab_second = ui.tab('Second')
    with ui.tab_panels(tabs, value=tab_main):
        with ui.tab_panel(tab_main):
            main_tab.render()
        with ui.tab_panel(tab_second):
            second_tab.render()


if __name__ in {'__main__', '__mp_main__'}:
    app.native.start_args['icon'] = ICON    # native window icon (title bar/taskbar)
    ui.run(
        host='127.0.0.1',   # local only — not reachable from the LAN
        port=8080,
        title=TITLE,  # used as the browser tab title and window title
        favicon=ICON,                        # browser-tab favicon
        native=True,          # open a standalone desktop window (pywebview)
        reload=True,          # auto-restart the server on file changes (dev only)
    )
