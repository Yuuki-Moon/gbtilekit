"""Main tab UI."""

from collections.abc import Callable

from nicegui import ui

from logic import do_something


def render(on_do_something: Callable[[], None] = do_something) -> None:
    ui.button('New Project', on_click=on_do_something)
