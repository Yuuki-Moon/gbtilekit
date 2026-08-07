"""Tile tab UI."""

from collections.abc import Callable
from pathlib import Path

from nicegui import ui

from logic.png_codec import load_tile_png
from logic.state import app_state
from logic.tile import Tile
from logic.tile_files import (
    delete_single_tile_png,
    ensure_tiles,
    export_blank_single_tile,
    write_single_tile_png,
)

DMG_GREEN = ('#9bbc0f', '#6e8a08', '#306230', '#0f380f')
SELECTED_CLASSES = 'ring-2 ring-[#4e2a3b]'
FIRST_COLOR = 0
GRID_SIZE = 8


def render() -> Callable[[], None]:
    board = Tile(GRID_SIZE)
    selected_color_index = 0
    selected_path: Path | None = None
    dragging = False
    tiles: list[list[ui.button]] = []
    buttons: list[ui.button] = []
    thumbnail_images: dict[Path, ui.image] = {}
    last_snapshot: tuple[Path | None, list[Path]] = (None, [])

    def color_hex(index: int) -> str:
        return DMG_GREEN[index]

    def paint(row: int, col: int) -> None:
        new = selected_color_index
        board.paint(row, col, new)
        tiles[row][col].set_background_color(color_hex(new))

    def save_current() -> None:
        if not app_state.tiles_dir or selected_path is None:
            return
        write_single_tile_png(board, selected_path)
        image = thumbnail_images.get(selected_path)
        if image is not None:
            image.force_reload()

    def finish_drag() -> None:
        nonlocal dragging
        if not dragging:
            return
        dragging = False
        save_current()

    def paint_if_pressed(e, row: int, col: int) -> None:
        nonlocal dragging
        if e.args['button'] == 0:
            dragging = True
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
        save_current()

    def new_tile() -> None:
        if not app_state.tiles_dir:
            ui.notify('Create or open a project from the header first', type='warning')
            return
        path = export_blank_single_tile(app_state.tiles_dir)
        ui.notify(f'Created blank single tile {path.name} to {path.parent}')
        load_into_editor(path)

    def delete_tile() -> None:
        nonlocal selected_path
        if selected_path is None:
            ui.notify('No tile selected', type='warning')
            return
        try:
            delete_single_tile_png(selected_path)
        except (OSError, ValueError) as error:
            ui.notify(str(error), type='warning')
            return
        selected_path = None
        refresh(force=True)

    def apply_to_board(grid: list[list[int]]) -> None:
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                index = grid[row][col]
                board.paint(row, col, index)
                tiles[row][col].set_background_color(color_hex(index))

    def load_into_editor(path: Path) -> None:
        nonlocal selected_path
        try:
            grid = load_tile_png(path)
        except ValueError as error:
            ui.notify(str(error), type='warning')
            return
        selected_path = path
        apply_to_board(grid)
        refresh(force=True)

    def refresh(force: bool = False) -> None:
        nonlocal last_snapshot, selected_path
        folder = Path(app_state.tiles_dir) if app_state.tiles_dir else None
        files = ensure_tiles(folder) if folder else []
        snapshot = (folder, files)
        if not force and snapshot == last_snapshot:
            return
        last_snapshot = snapshot
        defaulted = selected_path is None or selected_path not in files
        if defaulted:
            selected_path = files[0] if files else None
        thumbnail_images.clear()
        gallery.clear()
        if not files:
            with gallery:
                message = 'Create or open a project from the header' if folder is None else 'No tiles yet'
                ui.label(message).classes('text-base text-[#7b6b5a]')
            return
        with gallery:
            with ui.grid(columns=4).style('gap: 4px'):
                for image_path in files:
                    classes = 'items-center cursor-pointer'
                    marker = 'tile-thumbnail'
                    if image_path == selected_path:
                        classes = f'{classes} {SELECTED_CLASSES}'
                        marker = 'tile-thumbnail selected-tile'
                    with ui.column().classes(classes).mark(marker) \
                            .on('click', lambda p=image_path: load_into_editor(p)):
                        image = ui.image(str(image_path)) \
                            .classes('w-9 h-9 border border-[#4e2a3b] bg-white') \
                            .style('image-rendering: pixelated')
                        image.force_reload()
                        thumbnail_images[image_path] = image
        if defaulted and selected_path is not None:
            try:
                apply_to_board(load_tile_png(selected_path))
            except ValueError:
                pass

    with ui.row(wrap=False).classes('w-full items-stretch'):
        with ui.column().classes('flex-1 pr-4 border-r-2 border-[#4e2a3b]'):
            with ui.row(wrap=False).classes('w-full gap-2'):
                ui.button('New').classes('flex-1').on_click(new_tile)
                ui.button('Delete').classes('flex-1').on_click(delete_tile)
            with ui.column().classes('w-full mt-4 gap-2 overflow-y-auto').style('max-height: 55vh') \
                    .mark('tiles-gallery') as gallery:
                ui.label('Create or open a project from the header').classes('text-base text-[#7b6b5a]')
        with ui.column():
            with ui.grid(columns=GRID_SIZE).style('gap: 0'):
                for row in range(GRID_SIZE):
                    row_buttons = []
                    for col in range(GRID_SIZE):
                        button = ui.button().props('flat').classes(
                            'w-9 h-9 p-0 rounded-none border border-[#2e2e2c]'
                        ).mark(f'cell-{row}-{col}')
                        button.set_background_color(color_hex(board.pixels[row][col]))
                        button.on('mousedown', lambda e, r=row, c=col: paint_if_pressed(e, r, c))
                        button.on('mouseenter', lambda e, r=row, c=col: paint_if_dragging(e, r, c))
                        row_buttons.append(button)
                    tiles.append(row_buttons)

            with ui.row().classes('mt-4 w-[288px] justify-evenly'):
                for i in range(len(DMG_GREEN)):
                    button = ui.button().props('flat').classes(
                        'border border-[#4e2a3b] w-9 h-9 p-0 rounded-none'
                    ).mark(f'color-{i}')
                    button.set_background_color(DMG_GREEN[i])
                    if i == selected_color_index:
                        button.classes(add=SELECTED_CLASSES)
                    button.on_click(lambda i=i: select(i))
                    buttons.append(button)
            with ui.row().classes('mt-2 w-[288px]'):
                ui.button('Clear').classes('flex-1 h-9').on_click(clear)
    ui.on('mouseup', finish_drag)
    ui.timer(2.0, lambda: refresh())
    refresh(force=True)
    return refresh
