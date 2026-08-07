"""Tile state — one 8x8 Game Boy tile pattern."""


class Tile:
    def __init__(self, size: int = 8) -> None:
        self.size = size
        self.pixels = [[0] * size for _ in range(size)]

    def paint(self, row: int, col: int, color: int) -> None:
        self.pixels[row][col] = color

    def clear(self) -> None:
        for row in range(self.size):
            for col in range(self.size):
                self.pixels[row][col] = 0
