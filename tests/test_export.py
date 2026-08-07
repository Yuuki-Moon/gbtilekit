import zlib

import pytest

from logic.board import TileBoard
from logic.export import (
    GRAY_EXPORT_COLORS,
    _pack_indices,
    build_tile_png,
    ensure_tiles,
    export_blank_single_tile,
    export_single_tile_png,
    list_tiles,
    load_tile_png,
    write_single_tile_png,
)

PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'


def _chunks(data: bytes) -> dict[bytes, bytes]:
    assert data.startswith(PNG_SIGNATURE)
    offset = len(PNG_SIGNATURE)
    chunks = {}
    while offset < len(data):
        length = int.from_bytes(data[offset:offset + 4], 'big')
        kind = data[offset + 4:offset + 8]
        chunks[kind] = data[offset + 8:offset + 8 + length]
        offset += 12 + length
    return chunks


def _decode_pixels(chunk: bytes, width: int, bit_depth: int) -> list[list[int]]:
    raw = zlib.decompress(chunk)
    per_byte = 8 // bit_depth
    mask = per_byte - 1
    rows = []
    pos = 0
    while pos < len(raw):
        assert raw[pos] == 0
        pos += 1
        row = []
        while len(row) < width:
            byte = raw[pos]
            for shift in range(bit_depth, 9, bit_depth):
                row.append((byte >> (8 - shift)) & mask)
            pos += 1
        rows.append(row)
    return rows


def test_export_saves_png_in_location(tmp_path) -> None:
    board = TileBoard()
    path = export_single_tile_png(board, tmp_path)
    assert path == tmp_path / 'tile_1.png'
    assert path.exists()
    assert path.read_bytes().startswith(PNG_SIGNATURE)


def test_export_creates_missing_directory(tmp_path) -> None:
    board = TileBoard()
    target = tmp_path / 'nested' / 'folder'
    path = export_single_tile_png(board, target)
    assert path.exists()


def test_pack_indices_bit_depth_2_masks_to_two_bits() -> None:
    assert _pack_indices([0, 1, 2, 3], 2) == b'\x1b'


def test_pack_indices_bit_depth_4_masks_to_four_bits() -> None:
    assert _pack_indices([0xF, 0x0], 4) == b'\xf0'
    assert _pack_indices([0x1, 0xE], 4) == b'\x1e'
    assert _pack_indices([0xF, 0xF, 0x0, 0x0], 4) == b'\xff\x00'


def test_pack_indices_bit_depth_8_masks_to_eight_bits() -> None:
    assert _pack_indices([0xFF], 8) == b'\xff'
    assert _pack_indices([0x00, 0x80], 8) == b'\x00\x80'
    assert _pack_indices([0xAA, 0x55], 8) == b'\xaa\x55'


def test_export_is_indexed_2_bit_png(tmp_path) -> None:
    board = TileBoard()
    chunks = _chunks(export_single_tile_png(board, tmp_path).read_bytes())
    ihdr = chunks[b'IHDR']
    assert int.from_bytes(ihdr[0:4], 'big') == 8
    assert int.from_bytes(ihdr[4:8], 'big') == 8
    assert ihdr[8] == 2
    assert ihdr[9] == 3
    assert ihdr[10] == 0
    assert ihdr[11] == 0
    assert ihdr[12] == 0


def test_export_increments_filename(tmp_path) -> None:
    board = TileBoard()
    first = export_single_tile_png(board, tmp_path)
    second = export_single_tile_png(board, tmp_path)
    assert first == tmp_path / 'tile_1.png'
    assert second == tmp_path / 'tile_2.png'


def test_export_continues_after_existing_highest(tmp_path) -> None:
    (tmp_path / 'tile_5.png').write_bytes(b'x')
    board = TileBoard()
    path = export_single_tile_png(board, tmp_path)
    assert path == tmp_path / 'tile_6.png'


def test_export_ignores_unrelated_files(tmp_path) -> None:
    (tmp_path / 'tile_2.png').write_bytes(b'x')
    (tmp_path / 'notes.txt').write_text('not a tile', encoding='utf-8')
    board = TileBoard()
    path = export_single_tile_png(board, tmp_path)
    assert path == tmp_path / 'tile_3.png'


def test_export_uses_grayscale_palette(tmp_path) -> None:
    board = TileBoard()
    chunks = _chunks(export_single_tile_png(board, tmp_path).read_bytes())
    palette = [tuple(chunks[b'PLTE'][i:i + 3]) for i in range(0, 12, 3)]
    assert palette == list(GRAY_EXPORT_COLORS)


def test_export_maps_board_indices_to_palette(tmp_path) -> None:
    board = TileBoard()
    board.paint(0, 0, 1)
    board.paint(0, 1, 2)
    board.paint(0, 2, 3)
    board.paint(7, 7, 0)
    chunks = _chunks(export_single_tile_png(board, tmp_path).read_bytes())
    pixels = _decode_pixels(chunks[b'IDAT'], 8, 2)
    assert pixels[0][0] == 1
    assert pixels[0][1] == 2
    assert pixels[0][2] == 3
    assert pixels[0][3] == 0
    assert pixels[7][7] == 0


def test_export_every_index_used(tmp_path) -> None:
    board = TileBoard()
    for i in range(4):
        board.paint(i, i, i)
    chunks = _chunks(export_single_tile_png(board, tmp_path).read_bytes())
    pixels = _decode_pixels(chunks[b'IDAT'], 8, 2)
    for i in range(4):
        assert pixels[i][i] == i


def test_blank_tile_is_all_white(tmp_path) -> None:
    chunks = _chunks(export_blank_single_tile(tmp_path).read_bytes())
    pixels = _decode_pixels(chunks[b'IDAT'], 8, 2)
    assert all(index == 0 for row in pixels for index in row)


def test_blank_tile_increments_filename(tmp_path) -> None:
    first = export_blank_single_tile(tmp_path)
    second = export_blank_single_tile(tmp_path)
    assert first == tmp_path / 'tile_1.png'
    assert second == tmp_path / 'tile_2.png'


def test_list_tiles_sorted_by_number(tmp_path) -> None:
    (tmp_path / 'tile_2.png').write_bytes(b'x')
    (tmp_path / 'tile_10.png').write_bytes(b'x')
    (tmp_path / 'tile_1.png').write_bytes(b'x')
    (tmp_path / 'notes.txt').write_text('not an image', encoding='utf-8')
    assert [p.name for p in list_tiles(tmp_path)] == ['tile_1.png', 'tile_2.png', 'tile_10.png']


def test_list_tiles_missing_folder(tmp_path) -> None:
    assert list_tiles(tmp_path / 'missing') == []


def test_ensure_tiles_creates_blank_when_empty(tmp_path) -> None:
    files = ensure_tiles(tmp_path)
    assert files == [tmp_path / 'tile_1.png']
    assert files[0].exists()
    assert load_tile_png(files[0]) == [[0] * 8 for _ in range(8)]


def test_ensure_tiles_keeps_existing(tmp_path) -> None:
    (tmp_path / 'tile_1.png').write_bytes(b'x')
    files = ensure_tiles(tmp_path)
    assert files == [tmp_path / 'tile_1.png']
    assert not (tmp_path / 'tile_2.png').exists()


def test_ensure_tiles_creates_folder_when_missing(tmp_path) -> None:
    target = tmp_path / 'nested' / 'folder'
    files = ensure_tiles(target)
    assert files == [target / 'tile_1.png']
    assert files[0].exists()


def test_load_tile_round_trip_pattern(tmp_path) -> None:
    board = TileBoard()
    board.paint(0, 0, 3)
    board.paint(1, 1, 2)
    board.paint(7, 7, 1)
    path = export_single_tile_png(board, tmp_path)
    assert load_tile_png(path) == board.tiles


def test_load_blank_tile(tmp_path) -> None:
    path = export_blank_single_tile(tmp_path)
    assert load_tile_png(path) == [[0] * 8 for _ in range(8)]


def test_load_tile_raises_on_missing_file(tmp_path) -> None:
    with pytest.raises(ValueError):
        load_tile_png(tmp_path / 'nope.png')


def test_load_tile_raises_on_non_png(tmp_path) -> None:
    path = tmp_path / 'x.png'
    path.write_bytes(b'not a png')
    with pytest.raises(ValueError):
        load_tile_png(path)


def test_load_tile_raises_on_wrong_size(tmp_path) -> None:
    data = build_tile_png([[0] * 8 for _ in range(4)], GRAY_EXPORT_COLORS)
    path = tmp_path / 'wide.png'
    path.write_bytes(data)
    with pytest.raises(ValueError):
        load_tile_png(path)


def test_write_single_tile_writes_to_exact_path(tmp_path) -> None:
    board = TileBoard()
    path = tmp_path / 'custom.png'
    written = write_single_tile_png(board, path)
    assert written == path
    assert path.exists()
    assert path.read_bytes().startswith(PNG_SIGNATURE)


def test_write_single_tile_creates_parent_folder(tmp_path) -> None:
    board = TileBoard()
    path = tmp_path / 'nested' / 'deep' / 'custom.png'
    assert write_single_tile_png(board, path) == path
    assert path.exists()


def test_write_single_tile_overwrites_existing(tmp_path) -> None:
    board = TileBoard()
    board.paint(0, 0, 3)
    board.paint(7, 7, 1)
    path = write_single_tile_png(board, tmp_path / 'tile_1.png')
    write_single_tile_png(TileBoard(), path)
    assert load_tile_png(path) == [[0] * 8 for _ in range(8)]


def test_write_single_tile_round_trip(tmp_path) -> None:
    board = TileBoard()
    board.paint(0, 0, 3)
    board.paint(1, 1, 2)
    board.paint(7, 7, 1)
    path = write_single_tile_png(board, tmp_path / 'tile_1.png')
    assert load_tile_png(path) == board.tiles
