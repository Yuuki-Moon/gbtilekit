from nicegui.testing import User


async def test_hello_world(user: User) -> None:
    await user.open('/')
    await user.should_see('Hello World')


async def test_second_tab(user: User) -> None:
    await user.open('/')
    user.find('Second').click()
    await user.should_see('Second tab content')
