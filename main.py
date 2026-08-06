"""NiceGUI application entry point."""

from nicegui import app, ui

from logic import Stopwatch, do_something

# Icon location: path is relative to the working directory (project root),
# e.g. 'assets/icon.ico' = <project>/assets/icon.ico.
# Format: a single .ico works for the web favicon, the native window icon on
# Linux (Qt backend), and is required for the native window icon on Windows.
TITLE = 'Hello World'
ICON = 'assets/icon.ico'


@ui.page('/')
def index() -> None:
    ui.label('Hello World')
    ui.button('Do Something', on_click=do_something)

    stopwatch = Stopwatch()
    ui.label().bind_text_from(stopwatch, 'seconds', backward=lambda s: f'Seconds on page: {s}')
    ui.timer(1.0, stopwatch.tick)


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
