from pathlib import Path

import pytest

from logic.project import Project, Tileset
from views.new_project_dialog import create_project


@pytest.fixture
def project_location(tmp_path: Path) -> Path:
    return tmp_path / 'projects'


def test_create_project_saves_file(project_location: Path) -> None:
    project_location.mkdir(parents=True, exist_ok=True)
    project, tileset, project_path = create_project('My Game', 'bg', str(project_location))
    assert project_path.exists()
    assert project_path == project_location / 'My Game.gbdk-designer.json'
    loaded = Project.load(project_path)
    assert loaded.name == 'My Game'
    assert len(loaded.tilesets) == 1
    assert loaded.tilesets[0].name == 'bg'
    assert loaded.tilesets[0].png_dir == str(project_location / 'graphics' / 'bg')


def test_create_project_returns_models(project_location: Path) -> None:
    project_location.mkdir(parents=True, exist_ok=True)
    project, tileset, _path = create_project('My Game', 'bg', str(project_location))
    assert isinstance(project, Project)
    assert isinstance(tileset, Tileset)
    assert project.name == 'My Game'
    assert tileset.name == 'bg'
    assert tileset in project.tilesets


def test_create_project_creates_parent_directory(project_location: Path) -> None:
    nested = project_location / 'nested'
    project, _tileset, project_path = create_project('My Game', 'bg', str(nested))
    assert project_path.exists()
    assert nested.exists()
