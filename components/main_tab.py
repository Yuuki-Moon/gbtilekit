"""Main tab UI."""

from collections.abc import Callable

from nicegui import ui

from logic import Stopwatch, do_something


def render(on_do_something: Callable[[], None] = do_something) -> None:
    ui.label('Hello World')
    ui.button('Do Something', on_click=on_do_something)

    stopwatch = Stopwatch()
    ui.label().bind_text_from(stopwatch, 'seconds', backward=lambda s: f'Seconds on page: {s}')
    ui.timer(1.0, stopwatch.tick)
