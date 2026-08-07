"""App-level logic — state and orchestration shared across tabs."""

from logic.project import Project, Tileset


class AppState:
    def __init__(self) -> None:
        self.ready_to_operate = False
        self.project: Project | None = None
        self.current_tileset: Tileset | None = None

    @property
    def tiles_dir(self) -> str:
        if self.current_tileset is None:
            return ''
        return self.current_tileset.png_dir

    def make_ready(self, project: Project, tileset: Tileset) -> None:
        self.project = project
        self.current_tileset = tileset
        self.ready_to_operate = True


app_state = AppState()
