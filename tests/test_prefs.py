import json

from logic.prefs import AppPrefs


def make_prefs(tmp_path) -> AppPrefs:
    prefs = AppPrefs()
    prefs.path = tmp_path / 'prefs.json'
    prefs._project_file = tmp_path / 'prefs-project.json'
    prefs._system_file = lambda: tmp_path / 'prefs-system.json'
    return prefs


def test_save_writes_expected_json(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.remember_last_project = True
    prefs.save()
    with open(prefs.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data == {
        'last_project_path': None,
        'remember_last_project': True,
        'use_local_settings_file': False,
        'font_size_preset': 'medium',
    }


def test_save_creates_parent_dir(tmp_path) -> None:
    prefs = AppPrefs()
    prefs.path = tmp_path / 'nested' / 'prefs.json'
    prefs.save()
    assert prefs.path.exists()


def test_load_round_trip(tmp_path) -> None:
    source = make_prefs(tmp_path)
    source.remember_last_project = True
    source.use_local_settings_file = True
    source.save()
    target = make_prefs(tmp_path)
    target.remember_last_project = False
    target.load()
    assert target.remember_last_project is True


def test_remember_last_project_round_trip(tmp_path) -> None:
    source = make_prefs(tmp_path)
    source.remember_last_project = True
    source.use_local_settings_file = True
    source.save()
    target = make_prefs(tmp_path)
    target.remember_last_project = False
    target.load()
    assert target.remember_last_project is True


def test_load_missing_file_creates_defaults(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.remember_last_project = True
    prefs.load()
    assert prefs.remember_last_project is False
    assert prefs.path.exists()
    with open(prefs.path, encoding='utf-8') as file:
        assert json.load(file) == {
            'last_project_path': None,
            'remember_last_project': False,
            'use_local_settings_file': False,
            'font_size_preset': 'medium',
        }


def test_load_corrupt_file_uses_defaults(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.path.parent.mkdir(parents=True, exist_ok=True)
    prefs.path.write_text('{not valid json', encoding='utf-8')
    prefs.remember_last_project = True
    prefs.load()
    assert prefs.remember_last_project is False


def test_load_ignores_wrong_type_and_unknown_keys(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.path.parent.mkdir(parents=True, exist_ok=True)
    prefs.path.write_text(
        json.dumps({'remember_last_project': 'yes', 'unknown_key': 42}),
        encoding='utf-8',
    )
    prefs.load()
    assert prefs.remember_last_project is False


def test_save_preserves_all_keys(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.remember_last_project = True
    prefs.save()
    with open(prefs.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data == {
        'last_project_path': None,
        'remember_last_project': True,
        'use_local_settings_file': False,
        'font_size_preset': 'medium',
    }


def test_save_over_corrupt_file_writes_all_keys(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.path.write_text('{not valid json', encoding='utf-8')
    prefs.remember_last_project = True
    prefs.save()
    with open(prefs.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data == {
        'last_project_path': None,
        'remember_last_project': True,
        'use_local_settings_file': False,
        'font_size_preset': 'medium',
    }


def test_location_toggle_defaults_to_system(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.use_local_settings_file = False
    prefs.path = prefs._system_file()
    prefs.path.parent.mkdir(parents=True, exist_ok=True)
    prefs.path.write_text(
        json.dumps({'use_local_settings_file': False}),
        encoding='utf-8',
    )
    prefs.load()
    assert prefs.use_local_settings_file is False


def test_set_local_location_switches_to_project_file(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.path = prefs._system_file()
    prefs.path.parent.mkdir(parents=True, exist_ok=True)
    prefs.path.write_text(
        json.dumps({'remember_last_project': True, 'use_local_settings_file': False}),
        encoding='utf-8',
    )
    prefs.load()
    prefs.remember_last_project = True
    prefs.set_local_location(True)
    assert prefs.path == prefs._project_file
    assert prefs._project_file.exists()
    assert not prefs._system_file().exists()
    with open(prefs._project_file, encoding='utf-8') as file:
        assert json.load(file)['use_local_settings_file'] is True


def test_set_local_location_disabled_switches_to_system(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs._project_file.parent.mkdir(parents=True, exist_ok=True)
    prefs._project_file.write_text(
        json.dumps({'remember_last_project': True, 'use_local_settings_file': True}),
        encoding='utf-8',
    )
    prefs.path = prefs._project_file
    prefs.remember_last_project = True
    prefs.use_local_settings_file = True
    prefs.set_local_location(False)
    assert prefs.path == prefs._system_file()
    assert prefs._system_file().exists()
    assert not prefs._project_file.exists()
    with open(prefs._system_file(), encoding='utf-8') as file:
        assert json.load(file)['use_local_settings_file'] is False


def test_load_noop_when_file_missing(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.remember_last_project = True
    prefs.load()
    assert prefs.remember_last_project is False
    assert prefs.path.exists()


def test_set_local_location_noop_when_same_value(tmp_path) -> None:
    prefs = make_prefs(tmp_path)
    prefs.path = prefs._system_file()
    prefs.path.parent.mkdir(parents=True, exist_ok=True)
    prefs.use_local_settings_file = False
    prefs.set_local_location(False)
    assert prefs.use_local_settings_file is False
