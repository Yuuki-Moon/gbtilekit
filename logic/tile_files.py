"""Tile PNG filesystem operations."""

from pathlib import Path

from logic.png_codec import GRAY_EXPORT_COLORS, build_tile_png
from logic.tile import Tile

FILENAME_BASE = 'tile'
FILENAME_EXTENSION = '.png'


def _next_path(output_dir: Path) -> Path:
    highest = 0
    for file in output_dir.glob(f'{FILENAME_BASE}_*{FILENAME_EXTENSION}'):
        try:
            number = int(file.stem.rsplit('_', 1)[1])
        except (ValueError, IndexError):
            continue
        highest = max(highest, number)
    return output_dir / f'{FILENAME_BASE}_{highest + 1}{FILENAME_EXTENSION}'


def write_single_tile_png(board: Tile, path: Path | str) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(build_tile_png(board.pixels, GRAY_EXPORT_COLORS))
    return path


def export_single_tile_png(board: Tile, output_location: Path | str) -> Path:
    output_dir = Path(output_location)
    output_dir.mkdir(parents=True, exist_ok=True)
    return write_single_tile_png(board, _next_path(output_dir))


def export_blank_single_tile(output_location: Path | str) -> Path:
    return export_single_tile_png(Tile(), output_location)


def ensure_tiles(output_location: Path | str) -> list[Path]:
    folder = Path(output_location)
    files = list_tiles(folder)
    if not files:
        export_blank_single_tile(folder)
        files = list_tiles(folder)
    return files


def delete_single_tile_png(path: Path | str) -> None:
    path = Path(path)
    if not path.exists():
        raise ValueError(f'File does not exist: {path}')
    if not path.is_file():
        raise ValueError(f'Not a file: {path}')
    path.unlink()


def list_tiles(output_location: Path | str) -> list[Path]:
    folder = Path(output_location)
    if not folder.is_dir():
        return []

    def key(path: Path) -> tuple[int, str]:
        try:
            return int(path.stem.rsplit('_', 1)[1]), path.name
        except (ValueError, IndexError):
            return 10**9, path.name

    return sorted(folder.glob('*.png'), key=key)
