"""App startup and shutdown lifecycle."""

from logic.settings import settings


def on_startup() -> None:
    """Load user settings from disk."""
    settings.load()


def on_shutdown() -> None:
    """Persist user settings to disk."""
    settings.save()
