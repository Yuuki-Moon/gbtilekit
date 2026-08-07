"""App-level logic — state and orchestration shared across tabs."""


class AppState:
    def __init__(self) -> None:
        self.ready_to_operate = False
        self.tiles_folder = ''


app_state = AppState()
