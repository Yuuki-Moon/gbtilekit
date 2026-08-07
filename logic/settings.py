"""App settings — user preferences shared across all modules.

Keys persisted to the settings file (project root, `settings.json`):
- use_grayscale_palette: render the tile palette in grayscale
"""

import json
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


class Settings:
    DEFAULT_FILE = Path(__file__).resolve().parent.parent / 'settings.json'
    DEFAULTS = {'use_grayscale_palette': False}

    def __init__(self, path: Path | None = None) -> None:
        self.path = path if path is not None else self.DEFAULT_FILE
        self._set_defaults()

    def _set_defaults(self) -> None:
        for name, value in self.DEFAULTS.items():
            setattr(self, name, value)

    def load(self) -> None:
        """Load settings from file into attributes.

        Missing or corrupt file: fall back to defaults and write a new file.
        """
        if not self.path.exists():
            self._load_defaults()
            return
        try:
            with open(self.path, encoding='utf-8') as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            logger.warning('Could not read settings file %s: %s', self.path, error)
            backup = self.path.with_name(self.path.name + '.bak')
            os.replace(self.path, backup)
            logger.warning('Backed up corrupt settings file to %s', backup)
            self._load_defaults()
            return
        for name, default in self.DEFAULTS.items():
            if isinstance(data.get(name), type(default)):
                setattr(self, name, data[name])

    def save(self) -> None:
        """Save current settings to file, creating the parent dir if needed."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {name: getattr(self, name) for name in self.DEFAULTS}
        if self.path.exists():
            try:
                with open(self.path, encoding='utf-8') as file:
                    existing = json.load(file)
                if isinstance(existing, dict):
                    data = {**existing, **data}
            except (OSError, json.JSONDecodeError):
                pass
        temp = self.path.with_name(self.path.name + '.tmp')
        with open(temp, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=4)
        os.replace(temp, self.path)

    def _load_defaults(self) -> None:
        """Reset attributes to defaults and write a fresh settings file."""
        self._set_defaults()
        self.save()


settings = Settings()
