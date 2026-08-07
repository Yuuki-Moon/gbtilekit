import zlib
from pathlib import Path

import pytest

from logic.png_codec import (
    GRAY_EXPORT_COLORS,
    _decode_scanlines,
    _pack_indices,
    _paeth,
    build_tile_png,
    load_tile_png,
)
from logic.tile import Tile

FIXTURES_DIR = Path(__file__).parent / 'fixtures'


def _filter_scanlines(
    pixel_rows: list[list[int]], bit_depth: int, filter_type: int, width: int
) -> bytes:
    bpp = max(1, bit_depth // 8)
    stride = (width * bit_depth + 7) // 8
    out = bytearray()
    prev = bytearray(stride)
    for row in pixel_rows:
        packed = bytearray(_pack_indices(row, bit_depth))
        filtered = bytearray(stride)
        for i in range(stride):
            left = packed[i - bpp] if i >= bpp else 0
            above = prev[i]
            above_left = prev[i - bpp] if i >= bpp else 0
            if filter_type == 0:
                filtered[i] = packed[i]
            elif filter_type == 1:
                filtered[i] = (packed[i] - left) & 0xFF
            elif filter_type == 2:
                filtered[i] = (packed[i] - above) & 0xFF
            elif filter_type == 3:
                filtered[i] = (packed[i] - (left + above) // 2) & 0xFF
            elif filter_type == 4:
                filtered[i] = (packed[i] - _paeth(left, above, above_left)) & 0xFF
            else:
                raise AssertionError(f'unexpected filter type {filter_type}')
        out.append(filter_type)
        out.extend(filtered)
        prev = packed
    return bytes(out)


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


@pytest.mark.parametrize('filter_type', range(5))
def test_decode_scanlines_round_trips_all_filters(filter_type: int) -> None:
    rows = [[(r * 8 + c) % 4 for c in range(8)] for r in range(8)]
    filtered = _filter_scanlines(rows, bit_depth=2, filter_type=filter_type, width=8)
    assert _decode_scanlines(zlib.compress(filtered), 8, 8, 2) == rows


def test_decode_scanlines_sub_filter_uses_byte_not_pixel_lookback() -> None:
    row = [3, 3, 0, 0, 1, 1, 2, 2]
    filtered = _filter_scanlines([row], bit_depth=2, filter_type=1, width=8)
    assert _decode_scanlines(zlib.compress(filtered), 8, 1, 2) == [row]


def test_decode_scanlines_paeth_filter_uses_byte_not_pixel_lookback() -> None:
    row = [3, 3, 0, 0, 1, 1, 2, 2]
    filtered = _filter_scanlines([row], bit_depth=2, filter_type=4, width=8)
    assert _decode_scanlines(zlib.compress(filtered), 8, 1, 2) == [row]


def test_load_external_paeth_filtered_2bpp_png() -> None:
    path = FIXTURES_DIR / 'paeth_2bpp_8x8.png'
    assert load_tile_png(path) == [
        [0, 3, 1, 2, 0, 3, 1, 2],
        [3, 2, 0, 1, 3, 2, 0, 1],
        [1, 0, 2, 3, 1, 0, 2, 3],
        [2, 1, 3, 0, 2, 1, 3, 0],
        [0, 1, 2, 3, 0, 1, 2, 3],
        [3, 0, 1, 2, 3, 0, 1, 2],
        [2, 3, 0, 1, 2, 3, 0, 1],
        [1, 2, 3, 0, 1, 2, 3, 0],
    ]


def test_export_palette_matches_display_gray_theme() -> None:
    grayscale_hex = ('#ffffff', '#c0c0c0', '#606060', '#000000')
    display = [tuple(int(grayscale_hex[i][j:j + 2], 16) for j in (1, 3, 5)) for i in range(4)]
    assert list(GRAY_EXPORT_COLORS) == display


def test_load_tile_round_trip_pattern(tmp_path) -> None:
    board = Tile()
    board.paint(0, 0, 3)
    board.paint(1, 1, 2)
    board.paint(7, 7, 1)
    path = tmp_path / 'tile_1.png'
    path.write_bytes(build_tile_png(board.pixels, GRAY_EXPORT_COLORS))
    assert load_tile_png(path) == board.pixels


def test_load_blank_tile(tmp_path) -> None:
    path = tmp_path / 'tile_1.png'
    path.write_bytes(build_tile_png([[0] * 8 for _ in range(8)], GRAY_EXPORT_COLORS))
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
