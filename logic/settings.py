"""App settings — user preferences shared across all modules.

Keys persisted to the settings file:
- use_grayscale_palette: render the tile palette in grayscale
- use_local_settings_file: store settings in the program folder when True,
  or in the system default location when False
- remember_last_project: restore the last project on startup

Settings live in exactly one file at a time. On startup the location is read
from whichever settings file exists, defaulting to the system default
location.
"""
import json
import logging
import os
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


class Settings:
    DEFAULT_FILE = Path(__file__).resolve().parent.parent / 'settings.json'
    DEFAULTS = {
        'use_grayscale_palette': False,
        'use_local_settings_file': False,
        'remember_last_project': False,
    }

    def __init__(self, path: Path | None = None) -> None:
        self.project_file = self.DEFAULT_FILE
        self.path = path if path is not None else self.project_file
        self._set_defaults()

    def _set_defaults(self) -> None:
        for name, value in self.DEFAULTS.items():
            setattr(self, name, value)

    def system_file(self) -> Path:
        """Path of the settings file in the platform's default config location."""
        if sys.platform == 'win32':
            base = os.environ.get('APPDATA')
            base = Path(base) if base else Path.home() / 'AppData' / 'Roaming'
        elif sys.platform == 'darwin':
            base = Path.home() / 'Library' / 'Application Support'
        else:
            base = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config')
        return base / 'pythongui' / 'settings.json'

    def load(self) -> None:
        """Load settings from file into attributes.

        The active location is read from whichever settings file exists, using
        the stored ``use_local_settings_file`` flag. Missing or corrupt file:
        fall back to defaults and write a new file. Only one settings file is
        kept at a time.
        """
        local = self._read_local_flag()
        self.use_local_settings_file = local
        self.path = self.project_file if local else self.system_file()
        other = self.system_file() if local else self.project_file
        if other.exists():
            logger.info('Removing unused settings file %s', other)
            other.unlink()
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

    def _read_local_flag(self) -> bool:
        """Return the stored ``use_local_settings_file`` flag from an existing file."""
        for path in (self.project_file, self.system_file()):
            if not path.exists():
                continue
            try:
                with open(path, encoding='utf-8') as file:
                    data = json.load(file)
            except (OSError, json.JSONDecodeError):
                continue
            if isinstance(data, dict) and isinstance(data.get('use_local_settings_file'), bool):
                return data['use_local_settings_file']
            break
        return self.DEFAULTS['use_local_settings_file']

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

    def set_local_location(self, enabled: bool) -> None:
        """Switch the active settings location; only called on toggle change."""
        self.use_local_settings_file = enabled
        old = self.path
        target = self.project_file if enabled else self.system_file()
        if target == old:
            return
        self.path = target
        if not target.exists():
            self.save()
        else:
            self._set_toggle_in_file(target)
        if old.exists():
            old.unlink()

    def _set_toggle_in_file(self, path: Path) -> None:
        """Persist the location toggle into an existing file, keeping other keys."""
        data: dict = {}
        try:
            with open(path, encoding='utf-8') as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError):
            pass
        if not isinstance(data, dict):
            data = {}
        data['use_local_settings_file'] = self.use_local_settings_file
        temp = path.with_name(path.name + '.tmp')
        with open(temp, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=4)
        os.replace(temp, path)

    def _load_defaults(self) -> None:
        """Reset attributes to defaults and write a fresh settings file."""
        self._set_defaults()
        self.save()


settings = Settings()
