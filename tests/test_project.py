import json

import pytest

from logic.project import Project, Tileset


def test_project_default_name() -> None:
    p = Project()
    assert p.name == 'Untitled'
    assert p.tilesets == []


def test_project_custom_name() -> None:
    p = Project(name='My Game')
    assert p.name == 'My Game'


def test_project_to_dict_empty() -> None:
    p = Project(name='Test')
    assert p.to_dict() == {'name': 'Test', 'tilesets': []}


def test_project_to_dict_with_tilesets() -> None:
    p = Project(name='Test')
    p.tilesets.append(Tileset(name='bg', png_dir='gfx/bg/', kind='background'))
    assert p.to_dict() == {
        'name': 'Test',
        'tilesets': [
            {'name': 'bg', 'kind': 'background', 'png_dir': 'gfx/bg/'},
        ],
    }


def test_project_round_trip(tmp_path) -> None:
    p = Project(name='Round Trip')
    png_dir = str(tmp_path / 'gfx' / 'sprites')
    p.tilesets.append(Tileset(name='sprites', png_dir=png_dir, kind='background'))
    path = p.save(tmp_path / 'project.gbdk-designer.json')
    loaded = Project.load(path)
    assert loaded.name == 'Round Trip'
    assert len(loaded.tilesets) == 1
    assert loaded.tilesets[0].name == 'sprites'
    assert loaded.tilesets[0].png_dir == png_dir
    assert loaded.tilesets[0].kind == 'background'


def test_project_save_stores_png_dir_relative(tmp_path) -> None:
    p = Project(name='Rel')
    p.tilesets.append(Tileset(name='bg', png_dir=str(tmp_path / 'graphics' / 'bg')))
    path = p.save(tmp_path / 'project.gbdk-designer.json')
    data = json.loads(path.read_text(encoding='utf-8'))
    assert data['tilesets'][0]['png_dir'] == 'graphics/bg'


def test_project_load_resolves_relative_png_dir(tmp_path) -> None:
    path = tmp_path / 'project.gbdk-designer.json'
    path.write_text(json.dumps({
        'name': 'Portable',
        'tilesets': [{'name': 'bg', 'kind': 'background', 'png_dir': 'graphics/bg'}],
    }), encoding='utf-8')
    loaded = Project.load(path)
    assert loaded.tilesets[0].png_dir == str((tmp_path / 'graphics' / 'bg').resolve())


def test_project_load_keeps_absolute_png_dir(tmp_path) -> None:
    png_dir = str(tmp_path / 'gfx' / 'bg')
    path = tmp_path / 'project.gbdk-designer.json'
    path.write_text(json.dumps({
        'name': 'Legacy',
        'tilesets': [{'name': 'bg', 'kind': 'background', 'png_dir': png_dir}],
    }), encoding='utf-8')
    loaded = Project.load(path)
    assert loaded.tilesets[0].png_dir == png_dir


def test_project_resave_stays_relative(tmp_path) -> None:
    png_dir = str(tmp_path / 'graphics' / 'bg')
    path = tmp_path / 'project.gbdk-designer.json'
    p = Project(name='Re')
    p.tilesets.append(Tileset(name='bg', png_dir=png_dir))
    p.save(path)
    loaded = Project.load(path)
    loaded.save(path)
    data = json.loads(path.read_text(encoding='utf-8'))
    assert data['tilesets'][0]['png_dir'] == 'graphics/bg'


def test_project_remember_loaded_path(tmp_path) -> None:
    path = tmp_path / 'project.gbdk-designer.json'
    Project(name='X').save(path)
    loaded = Project.load(path)
    assert loaded.project_file == path
    assert loaded.project_file == tmp_path / 'project.gbdk-designer.json'


def test_project_save_records_project_file(tmp_path) -> None:
    path = tmp_path / 'project.gbdk-designer.json'
    p = Project(name='X')
    p.save(path)
    assert p.project_file == path


def test_project_save_creates_parent_dir(tmp_path) -> None:
    p = Project()
    path = p.save(tmp_path / 'nested' / 'deep' / 'project.gbdk-designer.json')
    assert path.exists()


def test_project_save_overwrites_existing(tmp_path) -> None:
    p1 = Project(name='First')
    path = p1.save(tmp_path / 'project.gbdk-designer.json')
    p2 = Project(name='Second')
    p2.save(path)
    loaded = Project.load(path)
    assert loaded.name == 'Second'


def test_project_from_dict_defaults() -> None:
    p = Project.from_dict({})
    assert p.name == 'Untitled'
    assert p.tilesets == []


def test_project_from_dict_extra_keys_ignored() -> None:
    p = Project.from_dict({'name': 'X', 'tilesets': [], 'future_field': 42})
    assert p.name == 'X'


def test_project_load_invalid_json(tmp_path) -> None:
    path = tmp_path / 'project.gbdk-designer.json'
    path.write_text('not json', encoding='utf-8')
    try:
        Project.load(path)
        pytest.fail('should have raised')
    except (json.JSONDecodeError, ValueError):
        pass


def test_tileset_defaults() -> None:
    ts = Tileset(name='t')
    assert ts.kind == 'background'
    assert ts.png_dir == ''


def test_tileset_from_dict_defaults() -> None:
    ts = Tileset.from_dict({'name': 't'})
    assert ts.name == 't'
    assert ts.kind == 'background'
    assert ts.png_dir == ''


def test_project_multiple_tilesets_round_trip(tmp_path) -> None:
    p = Project(name='Multi')
    p.tilesets.append(Tileset(name='bg', png_dir='gfx/bg/'))
    p.tilesets.append(Tileset(name='sprites', png_dir='gfx/sprites/'))
    path = p.save(tmp_path / 'project.gbdk-designer.json')
    loaded = Project.load(path)
    assert len(loaded.tilesets) == 2
    assert loaded.tilesets[0].name == 'bg'
    assert loaded.tilesets[1].name == 'sprites'
