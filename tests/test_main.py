import asyncio
import json

from nicegui import ui
from nicegui.elements.grid import Grid
from nicegui.testing import User

from logic.palette import COLORS, GREY_COLORS
from logic.settings import settings


async def test_project_tab_shows_new_project_button(user: User) -> None:
    await user.open('/')
    await user.should_see('New Project')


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
