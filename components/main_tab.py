"""Main tab UI."""

from nicegui import ui

from logic import Stopwatch, do_something


def render() -> None:
    ui.label('Hello World')
    ui.button('Do Something', on_click=do_something)

    stopwatch = Stopwatch()
    ui.label().bind_text_from(stopwatch, 'seconds', backward=lambda s: f'Seconds on page: {s}')
    ui.timer(1.0, stopwatch.tick)
