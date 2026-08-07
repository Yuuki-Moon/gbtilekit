from logic.tile import Tile


def test_board_default_all_white() -> None:
    board = Tile()
    assert all(color == 0 for row in board.pixels for color in row)


def test_board_size() -> None:
    board = Tile()
    assert len(board.pixels) == 8
    assert all(len(row) == 8 for row in board.pixels)


def test_board_paint() -> None:
    board = Tile()
    board.paint(2, 5, 3)
    assert board.pixels[2][5] == 3
    assert board.pixels[0][0] == 0


def test_board_clear() -> None:
    board = Tile()
    board.paint(1, 1, 2)
    board.paint(7, 7, 3)
    board.clear()
    assert all(color == 0 for row in board.pixels for color in row)
