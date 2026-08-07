"""Open the program settings folder in the OS file manager."""

import subprocess
import sys

from logic.prefs import prefs


def open_settings_folder() -> None:
    """Load prefs and open their containing folder in the default file manager."""
    prefs.load()
    folder = prefs.path.parent
    folder.mkdir(parents=True, exist_ok=True)
    if sys.platform == 'win32':
        subprocess.Popen(['explorer', str(folder)])  # noqa: S607
    elif sys.platform == 'darwin':
        subprocess.Popen(['open', str(folder)])  # noqa: S607
    else:
        subprocess.Popen(['xdg-open', str(folder)])  # noqa: S607
