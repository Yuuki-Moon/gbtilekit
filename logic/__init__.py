"""Application logic — no NiceGUI imports here."""

from logic.shutdown import on_shutdown
from logic.startup import on_startup
from logic.state import AppState

__all__ = ['AppState', 'on_shutdown', 'on_startup']
