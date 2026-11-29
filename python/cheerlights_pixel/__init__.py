"""CheerLights Pixel: a 5 by 7 pixel font for LED matrices, small screens, and terminals.

    import cheerlights_pixel as font

    font.columns("Hi ♥")          # columns of pixels, bit 0 the top row
    print(font.dots("Hi ♥"))      # LED dots, one text line per pixel row
    print(font.blocks("Hi ♥"))    # half blocks, two pixel rows per text line

The font covers printable ASCII, Latin-1, Latin Extended-A, and symbols such as the heart, the
snowflake, the pumpkin, and a string of lights. Licensed under the SIL Open Font License 1.1.
"""
from ._glyphs import GLYPHS, IGNORED, VERSION

__all__ = ["ROWS", "VERSION", "Glyph", "glyph", "columns", "rows", "dots", "blocks", "colored", "covers"]
__version__ = VERSION

ROWS = 8


class Glyph:
    """One character: its name, its columns (bit 0 the top row), and whether it joins its own kind without a gap."""

    __slots__ = ("char", "name", "columns", "joins")

    def __init__(self, char, name, columns, joins):
        self.char, self.name, self.columns, self.joins = char, name, columns, joins

    @property
    def width(self):
        return len(self.columns)

    def rows(self, on="#", off="."):
        """The glyph as ROWS strings, top row first."""
        return ["".join(on if c >> y & 1 else off for c in self.columns) for y in range(ROWS)]

    def __repr__(self):
        return f"Glyph({self.char!r}, {self.name!r}, width={self.width})"


def glyph(char):
    """The Glyph for one character, or None when the font has none."""
    entry = GLYPHS.get(ord(char))
    return Glyph(char, *entry) if entry else None


def covers(text):
    """Whether the font has a glyph for every character of text (variation selectors and joiners need none)."""
    return all(ord(c) in GLYPHS or ord(c) in IGNORED for c in text)


def columns(text, missing="?"):
    """Text laid out as a list of columns (bit 0 the top row), one dark column between characters.

    A character the font does not have draws as `missing`; pass missing=None to leave it out.
    Emoji such as the red heart draw as the font's symbol, and the variation selectors after them draw as nothing.
    Two joining characters (the string of lights) sit flush, so a row of them is one unbroken string.
    """
    out = []
    previous = None
    for char in text:
        if ord(char) in IGNORED:
            continue
        g = glyph(char) or (glyph(missing) if missing else None)
        if g is None:
            continue
        if previous is not None and not (previous.joins and g.joins):
            out.append(0)
        out.extend(g.columns)
        previous = g
    return out


def rows(text, on="#", off=".", missing="?"):
    """Text as ROWS strings, top row first."""
    cols = columns(text, missing)
    return ["".join(on if c >> y & 1 else off for c in cols) for y in range(ROWS)]


def dots(text, on="●", off=" ", missing="?", trim=True):
    """Text drawn with one character per pixel, like a sign of LEDs; trim drops empty rows at the top and bottom."""
    lines = rows(text, on, off, missing)
    if trim:
        while lines and not lines[-1].strip(off):
            lines.pop()
        while lines and not lines[0].strip(off):
            lines.pop(0)
    return "\n".join(lines)


def blocks(text, missing="?"):
    """Text drawn with half-block characters, two pixel rows to a text line, so it is 4 lines tall."""
    cols = columns(text, missing)
    shapes = {(0, 0): " ", (1, 0): "▀", (0, 1): "▄", (1, 1): "█"}
    return "\n".join(
        "".join(shapes[(c >> y & 1, c >> (y + 1) & 1)] for c in cols) for y in range(0, ROWS, 2)
    ).rstrip("\n")


def colored(art, rgb):
    """Wrap text drawn by dots() or blocks() in a 24-bit terminal color, such as the CheerLights color."""
    r, g, b = rgb
    return "\n".join(f"\x1b[38;2;{r};{g};{b}m{line}\x1b[0m" for line in art.split("\n"))
