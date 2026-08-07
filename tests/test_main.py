import json
from pathlib import Path

import pytest
from nicegui import events, ui
from nicegui.elements.grid import Grid
from nicegui.testing import User

from logic.png_codec import load_tile_png
from logic.prefs import prefs
from logic.project import Project, Tileset
from logic.state import app_state
from logic.tile_files import export_blank_single_tile


@pytest.fixture(autouse=True)
def reset_app_state() -> None:
    app_state.ready_to_operate = False
    app_state.project = None
    app_state.current_tileset = None


def _set_test_project(tmp_path: Path) -> None:
    project = Project(name='Test')
    tileset = Tileset(name='tiles', png_dir=str(tmp_path))
    project.tilesets.append(tileset)
    app_state.make_ready(project, tileset)


def release_mouse(user: User) -> None:
    layout = user.current_layout
    args = events.GenericEventArguments(sender=layout, client=user.client, args={})
    with user.client:
        for listener in layout._event_listeners.values():
            if listener.type == 'mouseup':
                events.handle_event(listener.handler, args)


async def test_header_shows_app_title(user: User) -> None:
    await user.open('/')
    await user.should_see('GBdk Designer')


async def test_header_shows_new_project_button(user: User) -> None:
    await user.open('/')
    await user.should_see(marker='new-project-button')


async def test_header_shows_open_project_button(user: User) -> None:
    await user.open('/')
    await user.should_see(marker='open-project-button')


async def test_header_shows_no_project_initially(user: User) -> None:
    await user.open('/')
    await user.should_see(marker='project-name-label')
    await user.should_see('No project')


async def test_header_shows_project_name_when_ready(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    await user.open('/')
    await user.should_see('Test')
    await user.should_see('tiles')


async def test_remember_last_project_restores_on_startup(user: User, tmp_path: Path) -> None:
    project = Project(name='Restored')
    tileset = Tileset(name='bg', png_dir=str(tmp_path / 'graphics' / 'bg'))
    project.tilesets.append(tileset)
    project_file = project.save(tmp_path / 'project.gbdk-designer.json')
    prefs.remember_last_project = True
    prefs.last_project_path = str(project_file)
    prefs.save()
    await user.open('/')
    await user.should_see('Restored')
    await user.should_see('bg')


async def test_restore_project_wires_local_prefs_location(user: User, tmp_path: Path) -> None:
    project = Project(name='Local Prefs Test')
    tileset = Tileset(name='bg', png_dir=str(tmp_path / 'graphics' / 'bg'))
    project.tilesets.append(tileset)
    project_file = project.save(tmp_path / 'project.gbdk-designer.json')
    prefs.remember_last_project = True
    prefs.last_project_path = str(project_file)
    prefs.save()
    await user.open('/')
    await user.should_see('Local Prefs Test')
    user.find(marker='settings-tab').click()
    user.find(marker='local-location-switch').click()
    expected_prefs = project_file.parent / 'prefs.json'
    assert prefs.path == expected_prefs
    assert expected_prefs.exists()
    loaded = Project.load(project_file)
    assert loaded.name == 'Local Prefs Test'


async def test_restore_failure_notifies_user(user: User, tmp_path: Path) -> None:
    prefs.remember_last_project = True
    prefs.last_project_path = str(tmp_path / 'missing.gbdk-designer.json')
    prefs.save()
    await user.open('/')
    await user.should_see('Last project could not be opened and has been forgotten')
    assert prefs.last_project_path is None


async def test_new_project_wizard_updates_header(user: User, tmp_path: Path) -> None:
    project_location = tmp_path / 'projects'
    project_location.mkdir(parents=True, exist_ok=True)
    await user.open('/')
    user.find(marker='new-project-button').click()
    await user.should_see('New Project')
    user.find(marker='project-name-input').type('My Game')
    user.find(marker='tileset-name-input').type('bg')
    user.find(marker='project-location-input').type(str(project_location))
    user.find(marker='create-project-button').click()
    await user.should_see('My Game')
    await user.should_see('bg')


async def test_tile_tab(user: User) -> None:
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(kind=Grid)


async def test_tile_paint_events(user: User) -> None:
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(kind=Grid)
    user.find(kind=ui.button).trigger('mousedown', {'button': 0})
    user.find(kind=ui.button).trigger('mouseenter', {'buttons': 1})


async def test_tile_gallery_shows_folder_images(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')


async def test_tile_gallery_auto_creates_blank_tile(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')
    assert (tmp_path / 'tile_1.png').exists()


async def test_clicking_thumbnail_highlights_selected_tile(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    export_blank_single_tile(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')
    user.find(marker='tile-thumbnail').click()
    await user.should_see(marker='selected-tile')


async def test_first_tile_selected_by_default(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    export_blank_single_tile(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')
    await user.should_see(marker='selected-tile')


async def test_thumbnails_have_cache_busting_prop(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    export_blank_single_tile(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')
    images = user.find(kind=ui.image).elements
    assert len(images) == 2
    assert all(element._props.get('t') is not None for element in images)


async def test_delete_button_removes_selected_tile(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    export_blank_single_tile(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='selected-tile')
    user.find('Delete').click()
    assert not (tmp_path / 'tile_1.png').exists()
    assert (tmp_path / 'tile_2.png').exists()
    images = user.find(kind=ui.image).elements
    assert len(images) == 1


async def test_paint_saves_to_selected_file(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='selected-tile')
    user.find(marker='color-1').click()
    user.find(marker='cell-0-0').trigger('mousedown', {'button': 0})
    assert load_tile_png(tmp_path / 'tile_1.png')[0][0] == 0
    release_mouse(user)
    assert load_tile_png(tmp_path / 'tile_1.png')[0][0] == 1
    assert not (tmp_path / 'tile_2.png').exists()


async def test_drag_saves_once_on_release(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='selected-tile')
    user.find(marker='color-2').click()
    user.find(marker='cell-0-0').trigger('mousedown', {'button': 0})
    user.find(marker='cell-0-1').trigger('mouseenter', {'buttons': 1})
    assert load_tile_png(tmp_path / 'tile_1.png') == [[0] * 8 for _ in range(8)]
    release_mouse(user)
    grid = load_tile_png(tmp_path / 'tile_1.png')
    assert grid[0][0] == 2
    assert grid[0][1] == 2


async def test_clear_saves_cleared_board(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='selected-tile')
    user.find(marker='color-1').click()
    user.find(marker='cell-0-0').trigger('mousedown', {'button': 0})
    release_mouse(user)
    assert load_tile_png(tmp_path / 'tile_1.png')[0][0] == 1
    user.find('Clear').click()
    assert load_tile_png(tmp_path / 'tile_1.png') == [[0] * 8 for _ in range(8)]


async def test_remember_last_project_saved_on_tab_change(user: User, tmp_path: Path) -> None:
    _set_test_project(tmp_path)
    prefs.remember_last_project = False
    await user.open('/')
    user.find(marker='settings-tab').click()
    user.find(marker='remember-last-project-switch').click()
    user.find('Tile').click()
    with open(prefs.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data['remember_last_project'] is True


async def test_settings_general_toggle_switches_location(user: User, tmp_path: Path) -> None:
    prefs._project_file = tmp_path / 'prefs.json'
    prefs._system_file = lambda: tmp_path / 'prefs-system.json'
    prefs._system_file().parent.mkdir(parents=True, exist_ok=True)
    prefs.path = prefs._system_file()
    prefs.use_local_settings_file = False
    prefs._system_file().write_text(
        json.dumps({'use_local_settings_file': False}),
        encoding='utf-8',
    )
    await user.open('/')
    user.find(marker='settings-tab').click()
    user.find(marker='local-location-switch').click()
    assert prefs.use_local_settings_file is True
    assert prefs.path == prefs._project_file
    assert prefs._project_file.exists()
    assert not prefs._system_file().exists()
