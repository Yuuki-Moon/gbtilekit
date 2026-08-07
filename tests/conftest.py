import pytest

from logic.prefs import prefs


@pytest.fixture(scope='session', autouse=True)
def use_temp_prefs(tmp_path_factory) -> None:
    """Redirect the shared prefs singleton to temp files for all tests.

    Runs before any test fixtures so the app's startup/shutdown hooks
    (which run inside the ``user`` fixture) never touch the real prefs
    file or the real system config directory.
    """
    tmp = tmp_path_factory.mktemp('prefs')
    original_path = prefs.path
    prefs.path = tmp / 'prefs.json'
    prefs._project_file = tmp / 'prefs-project.json'
    original_system_file = prefs._system_file
    prefs._system_file = lambda: tmp / 'prefs-system.json'
    yield
    prefs.path = original_path
    prefs._system_file = original_system_file
