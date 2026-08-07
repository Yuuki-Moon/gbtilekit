"""Color palette state and behavior."""

COLORS = ('#9bbc0f', '#6e8a08', '#306230', '#0f380f')
GREY_COLORS = ('#ffffff', '#c0c0c0', '#606060', '#000000')


class Palette:
    def __init__(self) -> None:
        self.selected = 0
        self.grayscale = False

    def select(self, index: int) -> None:
        self.selected = index
