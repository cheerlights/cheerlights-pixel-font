# Changing the font

Every glyph is drawn as text in `source/`, and every file in `dist/` is built from there.
Change a source file, build, and run the tests; never edit a file in `dist/` by hand.

## The sources

- `source/glyphs.txt`: printable ASCII and the symbols.
- `source/latin.txt`: Latin letters with shapes of their own (Æ, ß, Ø, Ł, ð, þ), Latin-1 signs, punctuation, the 5-row capitals that take accents, and the dotless i and j.
- `source/marks.txt`: the accent marks.
- `source/aliases.txt`: other characters that draw as a glyph the font has, such as the red heart emoji U+2764 as the heart U+2665.
  The variation selectors U+FE0E and U+FE0F and the zero-width joiner U+200D draw as nothing; in C, skip them with `cl_pixel_ignored()`.

A glyph is a header line and 8 rows of `#` (lit) and `.` (dark):

```text
U+0041 A
.###.
#...#
#...#
#####
#...#
#...#
#...#
.....
```

- Rows 0 to 6 hold capitals and digits, lowercase sits on rows 2 to 6 with ascenders up to row 0, and row 7 holds descenders.
- A glyph's width is the length of its rows, 1 to 7 columns; text puts one dark column between glyphs.
- `join` after the name (`U+E002 stringlights join`) makes a glyph sit flush against the next joining glyph.
- A header starting with `@` (`@A.sc`) names a part used to build other letters, with no code point of its own.

## Accented letters

A letter with one accent and no shape of its own is built, not drawn: `tools/font.py` reads its Unicode decomposition (é is e and U+0301) and puts the mark from `marks.txt` on the base letter.

- Marks above have 2 rows and sit on rows 0 and 1, over a lowercase letter or a 5-row capital (`@E.sc`).
- Marks below have 1 row and sit on row 7; on a letter that descends (ģ) the mark goes above instead.
- The i and j take their marks on the dotless forms.
- A letter whose base reaches rows 0 or 1 (ď, ľ, ĥ) cannot take a built mark and is drawn in `latin.txt`.

To redraw every acute accent at once, change `acute` in `marks.txt`.
To give one letter its own shape, draw it in `latin.txt`; a drawn glyph always wins over a built one.

## Build

```bash
uv run tools/build.py          # writes dist/, docs/glyphs.md, and python/cheerlights_pixel/_glyphs.py
uv run tools/build.py --check  # fails if any generated file differs from what the sources make
uv run tools/images.py         # redraws the README images in images/
uv run tools/zoom.py "Zoë ♥" --out zoom.png   # draws some text large, for checking glyphs by eye
```

The builds are reproducible: the same sources give the same bytes, fonts included.

## Tests

```bash
uv run --group dev pytest
```

- Every required character has a glyph, every glyph has 8 rows and is 1 to 7 columns wide, and letters stay off the descender row unless they descend.
- No two glyphs share a shape by accident; the shared ones are listed in `tests/test_font.py` with the reason.
- The BDF and JSON files are read back and compared with the sources glyph by glyph.
- Both TrueType fonts are drawn by FreeType at 8, 16, and 24 pixels to the em without hinting, and at 8 with its own hinting, and every glyph must light exactly the source's pixels.
  FreeType's light auto-hinter is left out on purpose: since 2.14 it moves accents away from their letters, which is the renderer's choice, not the outline's.
- The fonts carry a one-instruction `prep` program, so FreeType treats them as hinted and does not auto-hint them by default, and each glyph's left side bearing is its outline's left edge.
- The C header is compiled as C99 and C++ with warnings as errors, and lays text out exactly as the Python package does, including malformed UTF-8.
- The MicroPython module lays text out exactly as the Python package does.
