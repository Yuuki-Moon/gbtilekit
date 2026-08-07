"""App startup."""

from logic.settings import settings


def on_startup() -> None:
    """Load user settings from disk."""
    settings.load()
