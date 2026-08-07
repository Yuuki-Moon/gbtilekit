import asyncio
import json

from nicegui import events, ui
from nicegui.elements.grid import Grid
from nicegui.testing import User

from logic.app import app_state
from logic.export import export_blank_single_tile, load_tile_png
from logic.palette import COLORS, GREY_COLORS
from logic.settings import settings


def release_mouse(user: User) -> None:
    layout = user.current_layout
    args = events.GenericEventArguments(sender=layout, client=user.client, args={})
    with user.client:
        for listener in layout._event_listeners.values():
            if listener.type == 'mouseup':
                events.handle_event(listener.handler, args)


async def test_project_tab_shows_new_project_button(user: User) -> None:
    await user.open('/')
    await user.should_see('New Project')


async def test_project_tab_shows_tiles_folder_picker(user: User) -> None:
    await user.open('/')
    await user.should_see(marker='tiles-folder-input')
    await user.should_see(marker='tiles-folder-browse')


async def test_tiles_folder_input_updates_state(user: User) -> None:
    app_state.tiles_folder = ''
    await user.open('/')
    user.find(marker='tiles-folder-input').type('/tmp/tiles')
    assert app_state.tiles_folder == '/tmp/tiles'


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


async def test_grayscale_toggle_changes_global_setting(user: User) -> None:
    settings.use_grayscale_palette = False
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(kind=Grid)
    user.find(marker='grayscale-toggle').click()
    assert settings.use_grayscale_palette is True


async def test_grayscale_toggle_updates_swatch_colors(user: User) -> None:
    settings.use_grayscale_palette = False
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(kind=Grid)
    swatch = user.find(marker='color-0')
    (swatch_element,) = swatch.elements
    assert swatch_element.background_color == COLORS[0]
    user.find(marker='grayscale-toggle').click()
    await asyncio.sleep(0.2)
    assert swatch_element.background_color == GREY_COLORS[0]


async def test_tile_gallery_shows_folder_images(user: User, tmp_path) -> None:
    app_state.tiles_folder = str(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')


async def test_tile_gallery_auto_creates_blank_tile(user: User, tmp_path) -> None:
    app_state.tiles_folder = str(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')
    assert (tmp_path / 'tile_1.png').exists()


async def test_clicking_thumbnail_highlights_selected_tile(user: User, tmp_path) -> None:
    app_state.tiles_folder = str(tmp_path)
    export_blank_single_tile(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')
    user.find(marker='tile-thumbnail').click()
    await user.should_see(marker='selected-tile')


async def test_first_tile_selected_by_default(user: User, tmp_path) -> None:
    app_state.tiles_folder = str(tmp_path)
    export_blank_single_tile(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')
    await user.should_see(marker='selected-tile')


async def test_thumbnails_have_cache_busting_prop(user: User, tmp_path) -> None:
    app_state.tiles_folder = str(tmp_path)
    export_blank_single_tile(tmp_path)
    export_blank_single_tile(tmp_path)
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(marker='tile-thumbnail')
    images = user.find(kind=ui.image).elements
    assert len(images) == 2
    assert all(element._props.get('t') is not None for element in images)


async def test_paint_saves_to_selected_file(user: User, tmp_path) -> None:
    app_state.tiles_folder = str(tmp_path)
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


async def test_drag_saves_once_on_release(user: User, tmp_path) -> None:
    app_state.tiles_folder = str(tmp_path)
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


async def test_clear_saves_cleared_board(user: User, tmp_path) -> None:
    app_state.tiles_folder = str(tmp_path)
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


async def test_settings_saved_on_tab_change(user: User) -> None:
    settings.use_grayscale_palette = False
    await user.open('/')
    user.find(marker='settings-tab').click()
    user.find(marker='grayscale-switch').click()
    user.find('Project').click()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data['use_grayscale_palette'] is True


async def test_remember_last_project_saved_on_tab_change(user: User) -> None:
    settings.remember_last_project = False
    await user.open('/')
    user.find(marker='settings-tab').click()
    user.find(marker='remember-last-project-switch').click()
    user.find('Project').click()
    with open(settings.path, encoding='utf-8') as file:
        data = json.load(file)
    assert data['remember_last_project'] is True


async def test_settings_general_toggle_switches_location(user: User, tmp_path) -> None:
    settings.project_file = tmp_path / 'settings.json'
    settings.system_file = lambda: tmp_path / 'settings-system.json'
    settings.system_file().parent.mkdir(parents=True, exist_ok=True)
    settings.path = settings.system_file()
    settings.use_local_settings_file = False
    settings.system_file().write_text(
        json.dumps({'use_grayscale_palette': False, 'use_local_settings_file': False}),
        encoding='utf-8',
    )
    await user.open('/')
    user.find(marker='settings-tab').click()
    user.find(marker='local-location-switch').click()
    assert settings.use_local_settings_file is True
    assert settings.path == settings.project_file
    assert settings.project_file.exists()
    assert not settings.system_file().exists()
