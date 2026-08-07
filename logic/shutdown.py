"""App shutdown."""

from logic.settings import settings


def on_shutdown() -> None:
    """Persist user settings to disk."""
    settings.save()
