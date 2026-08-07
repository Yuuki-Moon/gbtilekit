import pytest

from logic.settings import settings


@pytest.fixture(scope='session', autouse=True)
def use_temp_settings(tmp_path_factory) -> None:
    """Redirect the shared settings singleton to a temp file for all tests.

    Runs before any test fixtures so the app's startup/shutdown hooks
    (which run inside the ``user`` fixture) never touch the real settings file.
    """
    original = settings.path
    settings.path = tmp_path_factory.mktemp('settings') / 'settings.json'
    yield
    settings.path = original
