"""App-level logic — state and orchestration shared across tabs."""


class AppState:
    def __init__(self) -> None:
        self.name = 'pythongui'
        self.version = '0.1.0'
        self.ready_to_operate = False


app_state = AppState()
