"""Tool-level user preferences (AppPrefs).

Prefs are stored in a single JSON file. The location toggles between a
per-project local file and the platform's config directory.
"""

import json
import logging
import os
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


class AppPrefs:
    DEFAULTS = {
        'last_project_path': None,
        'remember_last_project': False,
        'use_local_settings_file': False,
        'font_size_preset': 'medium',
    }

    def __init__(self) -> None:
        self.last_project_path: str | None = None
        self.remember_last_project = False
        self.use_local_settings_file = False
        self.font_size_preset = 'medium'
        self.path: Path = self._system_file()
        self._project_file: Path = self._system_file()

    def set_project_file(self, project_file: Path) -> None:
        """Set the local prefs file to live next to the given project file."""
        self._project_file = project_file.parent / 'prefs.json'

    def _system_file(self) -> Path:
        if sys.platform == 'win32':
            base = os.environ.get('APPDATA')
            base = Path(base) if base else Path.home() / 'AppData' / 'Roaming'
        elif sys.platform == 'darwin':
            base = Path.home() / 'Library' / 'Application Support'
        else:
            base = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config')
        return base / 'gbtilekit' / 'prefs.json'

    def load(self) -> None:
        if not self.path.exists():
            self._save_defaults()
            return
        try:
            with open(self.path, encoding='utf-8') as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            logger.warning('Could not read prefs file %s: %s', self.path, error)
            self._save_defaults()
            return
        if not isinstance(data, dict):
            self._save_defaults()
            return
        for name, _default in self.DEFAULTS.items():
            value = data.get(name)
            if name == 'last_project_path':
                if isinstance(value, str) or value is None:
                    self.last_project_path = value
            elif isinstance(value, bool):
                if name == 'remember_last_project':
                    self.remember_last_project = value
                elif name == 'use_local_settings_file':
                    self.use_local_settings_file = value
            elif name == 'font_size_preset' and isinstance(value, str):
                if value in ('small', 'medium', 'large', 'xlarge'):
                    self.font_size_preset = value

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {name: getattr(self, name) for name in self.DEFAULTS}
        temp = self.path.with_name(self.path.name + '.tmp')
        with open(temp, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=4)
        os.replace(temp, self.path)

    def set_local_location(self, enabled: bool) -> None:
        if self.use_local_settings_file == enabled:
            return
        self.use_local_settings_file = enabled
        old = self.path
        target = self._project_file if enabled else self._system_file()
        self.path = target
        if not target.exists():
            self.save()
        if old.exists() and old != target:
            old.unlink()

    def _save_defaults(self) -> None:
        for name, default in self.DEFAULTS.items():
            setattr(self, name, default)
        self.save()


prefs = AppPrefs()
