"""App startup and shutdown lifecycle."""

from logic.prefs import prefs


def on_startup() -> None:
    """Load user prefs from disk."""
    prefs.load()


def on_shutdown() -> None:
    """Persist user prefs to disk."""
    prefs.save()
