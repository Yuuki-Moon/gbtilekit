from nicegui.testing import User


async def test_hello_world(user: User) -> None:
    await user.open('/')
    await user.should_see('Hello World')
