import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from logic.settings_folder import open_settings_folder


def test_open_settings_folder_opens_prefs_parent(tmp_path: Path) -> None:
    prefs_path = tmp_path / 'prefs.json'
    with patch('logic.settings_folder.prefs') as mock_prefs:
        mock_prefs.path = prefs_path
        mock_prefs.load = lambda: None
        with patch.object(subprocess, 'Popen') as mock_popen:
            open_settings_folder()
            if sys.platform == 'win32':
                expected = ['explorer', str(tmp_path)]
            elif sys.platform == 'darwin':
                expected = ['open', str(tmp_path)]
            else:
                expected = ['xdg-open', str(tmp_path)]
            mock_popen.assert_called_once_with(expected)


def test_open_settings_folder_creates_parent_directory(tmp_path: Path) -> None:
    prefs_path = tmp_path / 'nested' / 'prefs.json'
    with patch('logic.settings_folder.prefs') as mock_prefs:
        mock_prefs.path = prefs_path
        mock_prefs.load = lambda: None
        with patch.object(subprocess, 'Popen'):
            open_settings_folder()
            assert prefs_path.parent.exists()
