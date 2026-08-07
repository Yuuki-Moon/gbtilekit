"""Application logic — no NiceGUI imports here."""

from logic.lifecycle import on_shutdown, on_startup
from logic.state import AppState

__all__ = ['AppState', 'on_shutdown', 'on_startup']
