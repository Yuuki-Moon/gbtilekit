"""Pure PNG encode/decode for Game Boy DMG tile images (indexed 2bpp)."""

import zlib
from pathlib import Path

PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'

GRAY_EXPORT_COLORS = ((0xFF, 0xFF, 0xFF), (0xC0, 0xC0, 0xC0), (0x60, 0x60, 0x60), (0x00, 0x00, 0x00))


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    return (
        len(data).to_bytes(4, 'big')
        + chunk_type
        + data
        + zlib.crc32(chunk_type + data).to_bytes(4, 'big')
    )


def _encode_ihdr(width: int, height: int, bit_depth: int, color_type: int) -> bytes:
    return _png_chunk(
        b'IHDR',
        width.to_bytes(4, 'big')
        + height.to_bytes(4, 'big')
        + bytes((bit_depth, color_type, 0, 0, 0)),
    )


def _encode_plte(colors: tuple[tuple[int, int, int], ...]) -> bytes:
    return _png_chunk(b'PLTE', b''.join(bytes(color) for color in colors))


def _pack_indices(indices: list[int], bit_depth: int) -> bytes:
    per_byte = 8 // bit_depth
    mask = (1 << bit_depth) - 1
    packed = bytearray()
    for start in range(0, len(indices), per_byte):
        byte = 0
        for offset, index in enumerate(indices[start:start + per_byte]):
            byte |= (index & mask) << (8 - (offset + 1) * bit_depth)
        packed.append(byte)
    return bytes(packed)


def _encode_idat(tiles: list[list[int]], bit_depth: int) -> bytes:
    scanlines = [b'\x00' + _pack_indices(row, bit_depth) for row in tiles]
    return _png_chunk(b'IDAT', zlib.compress(b''.join(scanlines)))


def build_tile_png(tiles: list[list[int]], colors: tuple[tuple[int, int, int], ...]) -> bytes:
    height = len(tiles)
    width = len(tiles[0]) if height else 0
    bit_depth = max(1, (len(colors) - 1).bit_length())
    chunks = [
        PNG_SIGNATURE,
        _encode_ihdr(width, height, bit_depth, color_type=3),
        _encode_plte(colors),
        _encode_idat(tiles, bit_depth),
        _png_chunk(b'IEND', b''),
    ]
    return b''.join(chunks)


def _nearest_shade_index(rgb: tuple[int, int, int]) -> int:
    return min(
        range(len(GRAY_EXPORT_COLORS)),
        key=lambda i: sum((rgb[c] - GRAY_EXPORT_COLORS[i][c]) ** 2 for c in range(3)),
    )


def _unpack_bits(line: bytes, width: int, bit_depth: int) -> list[int]:
    mask = (1 << bit_depth) - 1
    values = []
    for byte in line:
        for shift in range(8 - bit_depth, -1, -bit_depth):
            values.append((byte >> shift) & mask)
    return values[:width]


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


def _decode_scanlines(data: bytes, width: int, height: int, bit_depth: int) -> list[list[int]]:
    bpp = max(1, bit_depth // 8)
    stride = (width * bit_depth + 7) // 8
    raw = zlib.decompress(data)
    rows = []
    pos = 0
    prev = bytearray(stride)
    for _ in range(height):
        filter_type = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        for i in range(stride):
            left = line[i - bpp] if i >= bpp else 0
            above = prev[i]
            above_left = prev[i - bpp] if i >= bpp else 0
            if filter_type == 1:
                line[i] = (line[i] + left) & 0xFF
            elif filter_type == 2:
                line[i] = (line[i] + above) & 0xFF
            elif filter_type == 3:
                line[i] = (line[i] + (left + above) // 2) & 0xFF
            elif filter_type == 4:
                line[i] = (line[i] + _paeth(left, above, above_left)) & 0xFF
            elif filter_type != 0:
                raise ValueError(f'Unsupported PNG filter type {filter_type}')
        rows.append(_unpack_bits(line, width, bit_depth))
        prev = line
    return rows


def load_tile_png(path: Path | str) -> list[list[int]]:
    try:
        data = Path(path).read_bytes()
    except OSError as error:
        raise ValueError(f'Could not read PNG file: {path}') from error
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f'Not a PNG file: {path}')
    offset = len(PNG_SIGNATURE)
    ihdr = None
    plte = None
    idat = bytearray()
    while offset < len(data):
        length = int.from_bytes(data[offset:offset + 4], 'big')
        kind = data[offset + 4:offset + 8]
        chunk = data[offset + 8:offset + 8 + length]
        offset += 12 + length
        if kind == b'IHDR':
            ihdr = chunk
        elif kind == b'PLTE':
            plte = chunk
        elif kind == b'IDAT':
            idat += chunk
    if ihdr is None or not idat:
        raise ValueError(f'Malformed PNG file: {path}')
    width = int.from_bytes(ihdr[0:4], 'big')
    height = int.from_bytes(ihdr[4:8], 'big')
    bit_depth = ihdr[8]
    color_type = ihdr[9]
    if (width, height) != (8, 8):
        raise ValueError(f'Not an 8x8 tile image: {path}')
    if color_type not in (0, 3) or bit_depth > 8:
        raise ValueError(f'Unsupported PNG color type {color_type} (bit depth {bit_depth}): {path}')
    pixels = _decode_scanlines(bytes(idat), width, height, bit_depth)

    def shade(rgb: tuple[int, int, int]) -> int:
        return _nearest_shade_index(rgb)

    if color_type == 3:
        if plte is None:
            raise ValueError(f'Indexed PNG without a palette: {path}')
        entries = [tuple(plte[i:i + 3]) for i in range(0, len(plte), 3)]
        return [[shade(entries[p]) for p in row] for row in pixels]
    return [[shade((value, value, value)) for value in row] for row in pixels]
