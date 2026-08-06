from nicegui.elements.grid import Grid
from nicegui.testing import User


async def test_hello_world(user: User) -> None:
    await user.open('/')
    await user.should_see('Hello World')


async def test_tile_tab(user: User) -> None:
    await user.open('/')
    user.find('Tile').click()
    await user.should_see(kind=Grid)
