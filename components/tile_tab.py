"""Tile tab UI."""

from nicegui import ui

from logic.board import TileBoard
from logic.palette import COLORS, Palette

GRID_SIZE = 8

SELECTED_CLASSES = 'ring-2 ring-blue-500'
FIRST_COLOR = 0


def bg_class(color: int) -> str:
    return f'bg-{COLORS[color]}'


def render() -> None:
    board = TileBoard(GRID_SIZE)
    palette = Palette()
    tiles: list[list[ui.button]] = []

    def paint(row: int, col: int) -> None:
        old = board.tiles[row][col]
        new = palette.selected
        board.paint(row, col, new)
        tiles[row][col].classes(add=bg_class(new), remove=bg_class(old))

    def paint_if_pressed(e, row: int, col: int) -> None:
        if e.args[0]['button'] == 0:
            paint(row, col)

    def paint_if_dragging(e, row: int, col: int) -> None:
        if e.args[0]['buttons'] & 1:
            paint(row, col)

    with ui.grid(columns=GRID_SIZE).style('gap: 0'):
        for row in range(GRID_SIZE):
            row_buttons = []
            for col in range(GRID_SIZE):
                button = ui.button().props('flat').classes(
                    f'{bg_class(board.tiles[row][col])} w-8 h-8 p-0 rounded-none border border-gray-300'
                )
                button.on('mousedown', lambda e, r=row, c=col: paint_if_pressed(e, r, c))
                button.on('mouseenter', lambda e, r=row, c=col: paint_if_dragging(e, r, c))
                row_buttons.append(button)
            tiles.append(row_buttons)

    buttons: list[ui.button] = []

    def select(index: int) -> None:
        palette.select(index)
        for button in buttons:
            button.classes(remove=SELECTED_CLASSES)
        buttons[index].classes(add=SELECTED_CLASSES)

    def clear() -> None:
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                old = board.tiles[row][col]
                board.paint(row, col, FIRST_COLOR)
                tiles[row][col].classes(add=bg_class(FIRST_COLOR), remove=bg_class(old))

    with ui.row().classes('mt-4 w-full'):
        for i, color in enumerate(COLORS):
            base = 'bg-white border border-gray-400' if color == 'white' else f'bg-{color}'
            button = ui.button().props('flat').classes(f'{base} w-8 h-8 p-0 rounded-none')
            if i == palette.selected:
                button.classes(add=SELECTED_CLASSES)
            button.on_click(lambda i=i: select(i))
            buttons.append(button)
        ui.button('Clear').classes('flex-1 h-8').on_click(clear)
