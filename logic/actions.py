"""User actions."""

from logic.state import app_state


def do_something() -> None:
    """Mark the program as ready to operate."""
    app_state.ready_to_operate = True
