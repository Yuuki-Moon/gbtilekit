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
    p.tilesets.append(Tileset(name='sprites', png_dir='gfx/sprites/', kind='background'))
    path = p.save(tmp_path / 'project.gbdk-designer.json')
    loaded = Project.load(path)
    assert loaded.name == 'Round Trip'
    assert len(loaded.tilesets) == 1
    assert loaded.tilesets[0].name == 'sprites'
    assert loaded.tilesets[0].png_dir == 'gfx/sprites/'
    assert loaded.tilesets[0].kind == 'background'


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
