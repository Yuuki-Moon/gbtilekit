"""Color palette state and behavior."""

COLORS = ('white', 'gray-400', 'gray-600', 'black')


class Palette:
    def __init__(self) -> None:
        self.selected = 0

    def select(self, index: int) -> None:
        self.selected = index
