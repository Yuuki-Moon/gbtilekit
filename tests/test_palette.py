from logic.palette import COLORS, Palette


def test_palette_default_selection() -> None:
    palette = Palette()
    assert palette.selected == 0


def test_palette_select() -> None:
    palette = Palette()
    palette.select(2)
    assert palette.selected == 2


def test_colors_count() -> None:
    assert len(COLORS) == 4
