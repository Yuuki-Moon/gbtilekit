import json

from logic.settings import Settings


def test_save_writes_expected_json(tmp_path) -> None:
    settings = Settings(path=tmp_path / 'settings.json')
    settings.use_grayscale_palette = True
    settings.save()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data == {'use_grayscale_palette': True}


def test_save_creates_parent_dir(tmp_path) -> None:
    settings = Settings(path=tmp_path / 'nested' / 'settings.json')
    settings.save()
    assert settings.path.exists()


def test_load_round_trip(tmp_path) -> None:
    source = Settings(path=tmp_path / 'settings.json')
    source.use_grayscale_palette = True
    source.save()
    target = Settings(path=source.path)
    target.use_grayscale_palette = False
    target.load()
    assert target.use_grayscale_palette is True


def test_load_missing_file_creates_defaults(tmp_path) -> None:
    settings = Settings(path=tmp_path / 'settings.json')
    settings.use_grayscale_palette = True
    settings.load()
    assert settings.use_grayscale_palette is False
    assert settings.path.exists()
    with open(settings.path, encoding='utf-8') as file:
        assert json.load(file) == {'use_grayscale_palette': False}


def test_load_corrupt_file_backs_up_and_uses_defaults(tmp_path) -> None:
    settings = Settings(path=tmp_path / 'settings.json')
    settings.path.write_text('{not valid json', encoding='utf-8')
    settings.use_grayscale_palette = True
    settings.load()
    assert settings.use_grayscale_palette is False
    assert settings.path.exists()
    backup = tmp_path / 'settings.json.bak'
    assert backup.exists()


def test_load_ignores_wrong_type_and_unknown_keys(tmp_path) -> None:
    settings = Settings(path=tmp_path / 'settings.json')
    settings.path.write_text(
        json.dumps({'use_grayscale_palette': 'yes', 'unknown_key': 42}),
        encoding='utf-8',
    )
    settings.load()
    assert settings.use_grayscale_palette is False


def test_save_adds_missing_default_keys(tmp_path) -> None:
    settings = Settings(path=tmp_path / 'settings.json')
    settings.path.write_text(json.dumps({}), encoding='utf-8')
    settings.save()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data['use_grayscale_palette'] is False


def test_save_preserves_unknown_keys(tmp_path) -> None:
    settings = Settings(path=tmp_path / 'settings.json')
    settings.path.write_text(
        json.dumps({'use_grayscale_palette': True, 'legacy_key': 'keep-me'}),
        encoding='utf-8',
    )
    settings.use_grayscale_palette = True
    settings.save()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data == {'use_grayscale_palette': True, 'legacy_key': 'keep-me'}


def test_save_over_corrupt_file_writes_all_keys(tmp_path) -> None:
    settings = Settings(path=tmp_path / 'settings.json')
    settings.path.write_text('{not valid json', encoding='utf-8')
    settings.use_grayscale_palette = True
    settings.save()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data == {'use_grayscale_palette': True}
