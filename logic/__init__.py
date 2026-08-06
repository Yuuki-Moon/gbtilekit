"""Application logic — no NiceGUI imports here."""

from logic.actions import do_something
from logic.app import AppState
from logic.files import handle_uploaded_file
from logic.shutdown import on_shutdown
from logic.startup import on_startup
from logic.stopwatch import Stopwatch

__all__ = ['AppState', 'Stopwatch', 'do_something', 'handle_uploaded_file', 'on_shutdown', 'on_startup']
