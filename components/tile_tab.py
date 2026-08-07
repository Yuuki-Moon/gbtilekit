"""Tile tab UI."""

from nicegui import ui

from logic.board import TileBoard
from logic.palette import COLORS, GREY_COLORS
from logic.settings import settings

SELECTED_CLASSES = 'ring-2 ring-[#0f380f]'
FIRST_COLOR = 0
GRID_SIZE = 8


def render() -> None:
    board = TileBoard(GRID_SIZE)
    selected_color_index = 0
    tiles: list[list[ui.button]] = []
    buttons: list[ui.button] = []

    def active_colors() -> tuple[str, ...]:
        return GREY_COLORS if settings.use_grayscale_palette else COLORS

    def color_hex(index: int) -> str:
        return active_colors()[index]

    def paint(row: int, col: int) -> None:
        new = selected_color_index
        board.paint(row, col, new)
        tiles[row][col].set_background_color(color_hex(new))
        tiles[row][col].color_index = new

    def paint_if_pressed(e, row: int, col: int) -> None:
        if e.args['button'] == 0:
            paint(row, col)

    def paint_if_dragging(e, row: int, col: int) -> None:
        if e.args['buttons'] & 1:
            paint(row, col)

    def select(index: int) -> None:
        nonlocal selected_color_index
        selected_color_index = index
        for button in buttons:
            button.classes(remove=SELECTED_CLASSES)
        buttons[index].classes(add=SELECTED_CLASSES)

    def clear() -> None:
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                board.paint(row, col, FIRST_COLOR)
                tiles[row][col].set_background_color(color_hex(FIRST_COLOR))
                tiles[row][col].color_index = FIRST_COLOR

    def export_tile() -> None:
        pass

    def toggle_palette() -> None:
        settings.use_grayscale_palette = not settings.use_grayscale_palette

    with ui.row(wrap=False).classes('w-full items-stretch'):
        with ui.column().classes('flex-1 pr-4 border-r-2 border-[#306230]'):
            with ui.row(wrap=False).classes('w-full gap-2'):
                ui.button('New').classes('flex-1')
                ui.button('Delete').classes('flex-1')
        with ui.column():
            with ui.grid(columns=GRID_SIZE).style('gap: 0'):
                for row in range(GRID_SIZE):
                    row_buttons = []
                    for col in range(GRID_SIZE):
                        button = ui.button().props('flat').classes(
                            'w-9 h-9 p-0 rounded-none border border-[#0f380f]'
                        ).bind_background_color_from(
                            settings,
                            'use_grayscale_palette',
                            backward=lambda g, r=row, c=col:
                            GREY_COLORS[board.tiles[r][c]] if g else COLORS[board.tiles[r][c]],
                        )
                        button.color_index = board.tiles[row][col]
                        button.on('mousedown', lambda e, r=row, c=col: paint_if_pressed(e, r, c))
                        button.on('mouseenter', lambda e, r=row, c=col: paint_if_dragging(e, r, c))
                        row_buttons.append(button)
                    tiles.append(row_buttons)

            with ui.row().classes('mt-4 w-[288px] justify-evenly'):
                for i in range(len(COLORS)):
                    button = ui.button().props('flat').classes(
                        'border border-[#306230] w-9 h-9 p-0 rounded-none'
                    ).mark(f'color-{i}').bind_background_color_from(
                        settings,
                        'use_grayscale_palette',
                        backward=lambda g, i=i: GREY_COLORS[i] if g else COLORS[i],
                    )
                    if i == selected_color_index:
                        button.classes(add=SELECTED_CLASSES)
                    button.on_click(lambda i=i: select(i))
                    buttons.append(button)
                ui.button(icon='autorenew').props('flat').classes(
                    'w-9 h-9 p-0 rounded-none border border-[#306230]'
                ).mark('grayscale-toggle').on_click(toggle_palette)
            with ui.row().classes('mt-2 w-[288px]'):
                ui.button('Export').classes('flex-1 h-9').on_click(export_tile)
                ui.button('Clear').classes('flex-1 h-9').on_click(clear)
