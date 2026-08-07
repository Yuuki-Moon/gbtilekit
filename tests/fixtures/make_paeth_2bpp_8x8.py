"""Generate tests/fixtures/paeth_2bpp_8x8.png.

Builds an 8x8 indexed-color (color type 3) 2bpp PNG whose scanlines use
PNG filter type 4 (Paeth) with the spec-correct bpp = 1 lookback, as a
compliant external encoder (e.g. Aseprite / Pillow / pngcrush) would
emit. The palette is the final grayscale ramp the app exports.

This is used as a regression fixture: before the scanline-filter lookback
fix, load_tile_png silently mis-decoded these bytes.
"""

import zlib
from pathlib import Path

SIGNATURE = b'\x89PNG\r\n\x1a\n'
WIDTH = 8
HEIGHT = 8
BIT_DEPTH = 2
PALETTE = bytes([0xFF, 0xFF, 0xFF, 0xC0, 0xC0, 0xC0, 0x60, 0x60, 0x60, 0x00, 0x00, 0x00])


def _chunk(kind: bytes, data: bytes) -> bytes:
    return (
        len(data).to_bytes(4, 'big')
        + kind
        + data
        + zlib.crc32(kind + data).to_bytes(4, 'big')
    )


def _pack_indices(indices: list[int]) -> bytes:
    per_byte = 8 // BIT_DEPTH
    mask = (1 << BIT_DEPTH) - 1
    packed = bytearray()
    for start in range(0, len(indices), per_byte):
        byte = 0
        for offset, index in enumerate(indices[start:start + per_byte]):
            byte |= (index & mask) << (8 - (offset + 1) * BIT_DEPTH)
        packed.append(byte)
    return bytes(packed)


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _filter_scanlines(rows: list[list[int]]) -> bytes:
    bpp = max(1, BIT_DEPTH // 8)
    stride = (WIDTH * BIT_DEPTH + 7) // 8
    out = bytearray()
    prev = bytearray(stride)
    for row in rows:
        packed = bytearray(_pack_indices(row))
        filtered = bytearray(stride)
        for i in range(stride):
            left = packed[i - bpp] if i >= bpp else 0
            above = prev[i]
            above_left = prev[i - bpp] if i >= bpp else 0
            filtered[i] = (packed[i] - _paeth(left, above, above_left)) & 0xFF
        out.append(4)  # filter type 4 = Paeth
        out.extend(filtered)
        prev = packed
    return bytes(out)


def build_png(rows: list[list[int]]) -> bytes:
    ihdr = (
        WIDTH.to_bytes(4, 'big')
        + HEIGHT.to_bytes(4, 'big')
        + bytes((BIT_DEPTH, 3, 0, 0, 0))
    )
    idat = zlib.compress(_filter_scanlines(rows))
    return (
        SIGNATURE
        + _chunk(b'IHDR', ihdr)
        + _chunk(b'PLTE', PALETTE)
        + _chunk(b'IDAT', idat)
        + _chunk(b'IEND', b'')
    )


def main() -> None:
    rows = [
        [0, 3, 1, 2, 0, 3, 1, 2],
        [3, 2, 0, 1, 3, 2, 0, 1],
        [1, 0, 2, 3, 1, 0, 2, 3],
        [2, 1, 3, 0, 2, 1, 3, 0],
        [0, 1, 2, 3, 0, 1, 2, 3],
        [3, 0, 1, 2, 3, 0, 1, 2],
        [2, 3, 0, 1, 2, 3, 0, 1],
        [1, 2, 3, 0, 1, 2, 3, 0],
    ]
    out = Path(__file__).with_name('paeth_2bpp_8x8.png')
    out.write_bytes(build_png(rows))
    print(f'wrote {out} ({out.stat().st_size} bytes)')


if __name__ == '__main__':
    main()
