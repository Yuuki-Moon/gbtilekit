from nicegui import ui
from nicegui.testing import User


async def test_counter(user: User) -> None:
    await user.open('/')
    await user.should_see('Hello, NiceGUI!')
    await user.should_see('Count: 0')
    user.find(ui.button).click()
    await user.should_see('Count: 1')
