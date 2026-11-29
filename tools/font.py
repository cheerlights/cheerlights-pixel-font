"""Read the CheerLights Pixel sources and build every glyph.

The sources are text files in src/: glyphs drawn by hand (glyphs.txt, latin.txt) and accent marks
(marks.txt). Letters with a plain accent are built here from a base letter and a mark, so the same
mark looks the same on every letter. Everything that writes an output file starts from build().
"""
import os
import unicodedata
from dataclasses import dataclass, field

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRC = os.path.join(ROOT, "source")
ROWS = 8
MAX_WIDTH = 7
DRAWN = ("glyphs.txt", "latin.txt")

# Combining characters and the mark that draws each one.
COMBINING = {
    0x0300: "grave",
    0x0301: "acute",
    0x0302: "circumflex",
    0x0303: "tilde",
    0x0304: "macron",
    0x0306: "breve",
    0x0307: "dotaccent",
    0x0308: "dieresis",
    0x030A: "ring",
    0x030B: "hungarumlaut",
    0x030C: "caron",
    0x0327: "cedilla",
    0x0326: "cedilla",  # the comma below of Romanian, drawn like a cedilla at this size
    0x0328: "ogonek",
}

# What the font covers: printable ASCII, Latin-1, Latin Extended-A, and Romanian's four letters with a comma
# below from Latin Extended-B. Symbols and punctuation
# drawn in the sources are added on top. Every code point here must end up with a glyph.
REQUIRED = list(range(0x20, 0x7F)) + list(range(0xA0, 0x180)) + list(range(0x218, 0x21C))


class SourceError(Exception):
    pass


@dataclass
class Glyph:
    code: int | None  # None for a named part
    name: str
    rows: list[str]
    join: bool = False
    built_from: tuple[str, str] | None = None  # (base, mark) for a built letter
    alias_of: int | None = None  # for another character that draws as this glyph (aliases.txt)
    tags: list[str] = field(default_factory=list)

    @property
    def width(self):
        return len(self.rows[0])

    def columns(self):
        """One byte per column, bit 0 the top row."""
        return [sum(1 << y for y in range(ROWS) if self.rows[y][x] == "#") for x in range(self.width)]


def _blocks(path):
    """(header, rows, line number) for each block in a source file."""
    lines = open(path, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line or line.startswith("#"):
            continue
        start = i
        rows = []
        # A block's rows run to the next blank line; a row may start with #, a comment line cannot be inside a block.
        while i < len(lines) and lines[i].strip():
            rows.append(lines[i].strip())
            i += 1
        yield line, rows, start


def _check_rows(label, rows, count, max_width=MAX_WIDTH):
    width = len(rows[0]) if rows else 0
    if len(rows) != count or any(len(r) != width or set(r) - {"#", "."} for r in rows):
        raise SourceError(f"{label}: needs {count} rows of equal width made of # and .")
    if not 1 <= width <= max_width:
        raise SourceError(f"{label}: width {width} is outside 1 to {max_width}")


def load_drawn():
    """Hand-drawn glyphs: ({code point: Glyph}, {part name: Glyph})."""
    glyphs, parts = {}, {}
    for fname in DRAWN:
        path = os.path.join(SRC, fname)
        for header, rows, line in _blocks(path):
            label = f"{fname}:{line} {header}"
            _check_rows(label, rows, ROWS)
            words = header.split()
            if words[0].startswith("@"):
                name = words[0][1:]
                if name in parts:
                    raise SourceError(f"{label}: part drawn twice")
                parts[name] = Glyph(None, name, rows)
                continue
            if not words[0].startswith("U+") or len(words) < 2:
                raise SourceError(f"{label}: expected U+<hex> <name> or @<part>")
            code = int(words[0][2:], 16)
            flags = words[2:]
            if set(flags) - {"join"}:
                raise SourceError(f"{label}: unknown flags {flags}")
            if code in glyphs:
                raise SourceError(f"{label}: U+{code:04X} drawn twice")
            glyphs[code] = Glyph(code, words[1], rows, join="join" in flags)
    return glyphs, parts


def load_marks():
    marks = {}
    for header, rows, line in _blocks(os.path.join(SRC, "marks.txt")):
        place, name = header.split()
        if place not in ("above", "below"):
            raise SourceError(f"marks.txt:{line}: place must be above or below")
        _check_rows(f"marks.txt:{line} {name}", rows, 2 if place == "above" else 1)
        marks[name] = (place, rows)
    if set(COMBINING.values()) - set(marks):
        raise SourceError(f"marks.txt is missing {sorted(set(COMBINING.values()) - set(marks))}")
    return marks


def _base_for(char, place, glyphs, parts):
    """The glyph a mark goes on: a 5-row capital or a dotless letter when the mark is above."""
    if place == "above":
        if char.isupper():
            key = f"{char}.sc"
            if key not in parts:
                raise SourceError(f"no 5-row capital @{key} for a mark above {char}")
            return key, parts[key]
        if char == "i":
            return "dotlessi", glyphs[0x0131]
        if char == "j":
            return "j.dotless", parts["j.dotless"]
    return char, glyphs[ord(char)]


def compose(code, glyphs, parts, marks):
    """Build a letter from its Unicode decomposition: one base letter and one mark."""
    decomposition = unicodedata.decomposition(chr(code)).split()
    if len(decomposition) != 2 or decomposition[0].startswith("<"):
        raise SourceError(f"U+{code:04X} {unicodedata.name(chr(code), '?')} has no base and mark; draw it in latin.txt")
    base_char, combining = chr(int(decomposition[0], 16)), int(decomposition[1], 16)
    if combining not in COMBINING:
        raise SourceError(f"U+{code:04X}: no mark for U+{combining:04X}")
    mark_name = COMBINING[combining]
    place, mark = marks[mark_name]
    base_key, base = _base_for(base_char, place, glyphs, parts)
    rows = [list(r) for r in base.rows]
    width = len(rows[0])

    if place == "below" and any(c == "#" for c in rows[7]):
        # A letter with a descender (g) takes the mark above instead, as Latvian writes it.
        place, mark, mark_name = "above", marks["acute"][1], "acute"

    if place == "above" and len(mark[0]) > width:
        # A narrow letter (the dotless i) widens to the mark, with its stem under the mark's foot.
        extra = len(mark[0]) - width
        left = {"acute": 0, "grave": extra}.get(mark_name, extra // 2)
        rows = [["."] * left + r + ["."] * (extra - left) for r in rows]
        width = len(rows[0])
    if place == "above":
        spare = width - len(mark[0])
        x0 = spare // 2 + (spare % 2 if mark_name in ("acute", "hungarumlaut") else 0)
        targets = [(y, x0 + x) for y in range(2) for x in range(len(mark[0])) if mark[y][x] == "#"]
        if any(rows[y][x] == "#" for y in range(2) for x in range(width)):
            raise SourceError(f"U+{code:04X}: {base_key} reaches rows 0 and 1, so a mark cannot go above it; draw it")
    else:
        x0 = width // 2 if mark_name == "cedilla" else max(0, width - 2)
        targets = [(7, x0)]
    for y, x in targets:
        rows[y][x] = "#"
    # Named as fonts name them: the base letter and the mark, as in eacute, Aring, scaron.
    name = base_char + ("commaaccent" if combining == 0x0326 else COMBINING[combining])
    return Glyph(code, name, ["".join(r) for r in rows], built_from=(base_key, mark_name))


def build():
    """Every glyph, {code point: Glyph}, hand-drawn first, then the built letters."""
    glyphs, parts = load_drawn()
    marks = load_marks()
    out = dict(glyphs)
    for code in REQUIRED:
        if code not in out:
            out[code] = compose(code, glyphs, parts, marks)
    return dict(sorted(out.items()))


# Characters that draw as nothing and take no room: the variation selectors phones put after an emoji
# (U+2764 U+FE0F is the red heart emoji) and the zero-width joiner that glues emoji together.
IGNORED = (0x200D, 0xFE0E, 0xFE0F)


def load_aliases(font):
    """{character: glyph it draws as} from source/aliases.txt."""
    aliases = {}
    for n, line in enumerate(open(os.path.join(SRC, "aliases.txt"), encoding="utf-8"), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        words = line.split()
        if len(words) < 3 or words[1] != "=" or not words[0].startswith("U+") or not words[2].startswith("U+"):
            raise SourceError(f"aliases.txt:{n}: expected U+<character> = U+<glyph> <name>")
        code, target = int(words[0][2:], 16), int(words[2][2:], 16)
        if code in font:
            raise SourceError(f"aliases.txt:{n}: U+{code:04X} has a glyph of its own")
        if target not in font:
            raise SourceError(f"aliases.txt:{n}: U+{target:04X} is not in the font")
        if code in aliases or code in IGNORED:
            raise SourceError(f"aliases.txt:{n}: U+{code:04X} listed twice")
        aliases[code] = target
    return dict(sorted(aliases.items()))


def with_aliases(font):
    """The font plus an entry for each alias, drawn as its glyph and marked with alias_of, sorted by code point."""
    out = dict(font)
    for code, target in load_aliases(font).items():
        g = font[target]
        out[code] = Glyph(code, g.name, g.rows, join=g.join, alias_of=target)
    return dict(sorted(out.items()))


if __name__ == "__main__":
    font = build()
    built = sum(1 for g in font.values() if g.built_from)
    print(f"{len(font)} glyphs: {len(font) - built} drawn, {built} built from a base and a mark")
