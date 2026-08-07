import json

from logic.settings import Settings


def make_settings(tmp_path) -> Settings:
    settings = Settings(path=tmp_path / 'settings.json')
    settings.project_file = tmp_path / 'settings.json'
    settings.system_file = lambda: tmp_path / 'settings-system.json'
    return settings


def test_save_writes_expected_json(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.use_grayscale_palette = True
    settings.save()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data == {'use_grayscale_palette': True, 'use_local_settings_file': False, 'remember_last_project': False}


def test_save_creates_parent_dir(tmp_path) -> None:
    settings = Settings(path=tmp_path / 'nested' / 'settings.json')
    settings.save()
    assert settings.path.exists()


def test_load_round_trip(tmp_path) -> None:
    source = make_settings(tmp_path)
    source.use_grayscale_palette = True
    source.use_local_settings_file = True
    source.save()
    target = make_settings(tmp_path)
    target.use_grayscale_palette = False
    target.load()
    assert target.use_grayscale_palette is True


def test_remember_last_project_round_trip(tmp_path) -> None:
    source = make_settings(tmp_path)
    source.remember_last_project = True
    source.use_local_settings_file = True
    source.save()
    target = make_settings(tmp_path)
    target.remember_last_project = False
    target.load()
    assert target.remember_last_project is True


def test_load_missing_file_creates_defaults(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.use_grayscale_palette = True
    settings.load()
    assert settings.use_grayscale_palette is False
    assert settings.path.exists()
    with open(settings.path, encoding='utf-8') as file:
        assert json.load(file) == {
            'use_grayscale_palette': False,
            'use_local_settings_file': False,
            'remember_last_project': False,
        }


def test_load_corrupt_file_backs_up_and_uses_defaults(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.system_file().parent.mkdir(parents=True, exist_ok=True)
    settings.system_file().write_text('{not valid json', encoding='utf-8')
    settings.use_grayscale_palette = True
    settings.load()
    assert settings.use_grayscale_palette is False
    assert settings.system_file().exists()
    backup = tmp_path / 'settings-system.json.bak'
    assert backup.exists()


def test_load_ignores_wrong_type_and_unknown_keys(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.system_file().parent.mkdir(parents=True, exist_ok=True)
    settings.system_file().write_text(
        json.dumps({'use_grayscale_palette': 'yes', 'unknown_key': 42}),
        encoding='utf-8',
    )
    settings.load()
    assert settings.use_grayscale_palette is False


def test_save_adds_missing_default_keys(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.path.write_text(json.dumps({}), encoding='utf-8')
    settings.save()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data['use_grayscale_palette'] is False
    assert data['use_local_settings_file'] is False


def test_save_preserves_unknown_keys(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.path.write_text(
        json.dumps({'use_grayscale_palette': True, 'legacy_key': 'keep-me'}),
        encoding='utf-8',
    )
    settings.use_grayscale_palette = True
    settings.save()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data == {
        'use_grayscale_palette': True,
        'legacy_key': 'keep-me',
        'use_local_settings_file': False,
        'remember_last_project': False,
    }


def test_save_over_corrupt_file_writes_all_keys(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.path.write_text('{not valid json', encoding='utf-8')
    settings.use_grayscale_palette = True
    settings.save()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data == {'use_grayscale_palette': True, 'use_local_settings_file': False, 'remember_last_project': False}


def test_location_toggle_defaults_to_system(tmp_path) -> None:
    settings = make_settings(tmp_path)
    assert settings.use_local_settings_file is False


def test_set_local_location_creates_file_with_current_settings(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.system_file().parent.mkdir(parents=True, exist_ok=True)
    settings.system_file().write_text(
        json.dumps({'use_grayscale_palette': True, 'use_local_settings_file': False}),
        encoding='utf-8',
    )
    settings.path = settings.system_file()
    settings.use_grayscale_palette = True
    settings.set_local_location(True)
    assert settings.path == settings.project_file
    assert settings.project_file.exists()
    assert not settings.system_file().exists()
    with open(settings.project_file, encoding='utf-8') as file:
        assert json.load(file) == {
            'use_grayscale_palette': True,
            'use_local_settings_file': True,
            'remember_last_project': False,
        }


def test_set_local_location_ignores_existing_target(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.system_file().parent.mkdir(parents=True, exist_ok=True)
    settings.system_file().write_text(
        json.dumps({'use_grayscale_palette': True, 'use_local_settings_file': False}),
        encoding='utf-8',
    )
    settings.project_file.write_text(
        json.dumps({'use_grayscale_palette': False, 'use_local_settings_file': True}),
        encoding='utf-8',
    )
    settings.path = settings.system_file()
    settings.use_grayscale_palette = True
    settings.set_local_location(True)
    assert settings.path == settings.project_file
    assert not settings.system_file().exists()
    with open(settings.project_file, encoding='utf-8') as file:
        assert json.load(file) == {
            'use_grayscale_palette': False,
            'use_local_settings_file': True,
        }


def test_set_local_location_disabled_switches_to_system(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.project_file.write_text(
        json.dumps({'use_grayscale_palette': True, 'use_local_settings_file': True}),
        encoding='utf-8',
    )
    settings.path = settings.project_file
    settings.use_grayscale_palette = True
    settings.set_local_location(False)
    assert settings.path == settings.system_file()
    assert settings.system_file().exists()
    assert not settings.project_file.exists()
    with open(settings.system_file(), encoding='utf-8') as file:
        assert json.load(file) == {
            'use_grayscale_palette': True,
            'use_local_settings_file': False,
            'remember_last_project': False,
        }


def test_load_prefers_system_when_local_flag_is_false(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.system_file().parent.mkdir(parents=True, exist_ok=True)
    settings.system_file().write_text(
        json.dumps({'use_grayscale_palette': True, 'use_local_settings_file': False}),
        encoding='utf-8',
    )
    settings.project_file.write_text(
        json.dumps({'use_grayscale_palette': False, 'use_local_settings_file': False}),
        encoding='utf-8',
    )
    settings.load()
    assert settings.path == settings.system_file()
    assert settings.use_grayscale_palette is True
    assert not settings.project_file.exists()


def test_load_uses_local_file_when_flag_is_true(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.project_file.write_text(
        json.dumps({'use_grayscale_palette': True, 'use_local_settings_file': True}),
        encoding='utf-8',
    )
    settings.load()
    assert settings.path == settings.project_file
    assert settings.use_grayscale_palette is True
    assert not settings.system_file().exists()


def test_load_defaults_to_system_when_no_file_exists(tmp_path) -> None:
    settings = make_settings(tmp_path)
    settings.load()
    assert settings.path == settings.system_file()
    assert settings.system_file().exists()
    assert not settings.project_file.exists()
