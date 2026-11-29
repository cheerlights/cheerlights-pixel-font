"""The Python package's layout and drawing."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
import cheerlights_pixel as font  # noqa: E402

LIGHTS = ""


def test_one_dark_column_between_characters():
    a, b = font.glyph("A"), font.glyph("B")
    assert font.columns("AB") == list(a.columns) + [0] + list(b.columns)


def test_the_string_of_lights_has_no_gap_but_meets_letters_with_one():
    s = list(font.glyph(LIGHTS).columns)
    assert font.columns(LIGHTS * 2) == s + s
    assert font.columns(LIGHTS + "A") == s + [0] + list(font.glyph("A").columns)


def test_unknown_characters_draw_as_missing_or_drop():
    q = list(font.glyph("?").columns)
    assert font.columns("中") == q
    assert font.columns("中", missing=None) == []
    assert font.columns("A中B", missing=None) == font.columns("AB")


def test_rows_are_the_columns_turned():
    rows = font.rows("Hi")
    assert len(rows) == font.ROWS
    cols = font.columns("Hi")
    assert all(len(r) == len(cols) for r in rows)
    assert all((rows[y][x] == "#") == bool(cols[x] >> y & 1) for y in range(font.ROWS) for x in range(len(cols)))


def test_blocks_are_four_lines_and_dots_trim_empty_rows():
    assert len(font.blocks("Hello").split("\n")) == 4
    assert len(font.dots("HELLO").split("\n")) == 7  # capitals leave the descender row dark
    assert len(font.dots("Hey").split("\n")) == 8


def test_colored_wraps_each_line():
    art = font.colored("a\nb", (255, 0, 0))
    assert art.split("\n") == ["\x1b[38;2;255;0;0ma\x1b[0m", "\x1b[38;2;255;0;0mb\x1b[0m"]


def test_covers():
    assert font.covers("Zoë ♥")
    assert not font.covers("中")
