import pytest

from logic.settings import settings


@pytest.fixture(scope='session', autouse=True)
def use_temp_settings(tmp_path_factory) -> None:
    """Redirect the shared settings singleton to temp files for all tests.

    Runs before any test fixtures so the app's startup/shutdown hooks
    (which run inside the ``user`` fixture) never touch the real settings
    file or the real system config directory.
    """
    tmp = tmp_path_factory.mktemp('settings')
    original = settings.path
    settings.path = tmp / 'settings.json'
    settings.project_file = tmp / 'settings.json'
    settings.system_file = lambda: tmp / 'settings-system.json'
    yield
    settings.path = original
