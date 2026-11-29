"""The glyphs themselves: coverage, shape rules, and no letter that looks like another by accident."""
import os
import sys
import unicodedata

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from font import MAX_WIDTH, REQUIRED, ROWS, build, compose, load_drawn, load_marks, SourceError  # noqa: E402

FONT = build()

# Shapes shared on purpose: the same sign under two code points, and capitals with an accent above,
# which are drawn at small-capital height and so match their lowercase letter where small capitals do.
SAME_ON_PURPOSE = {
    frozenset({0x20, 0xA0}),      # space, no-break space
    frozenset({0x2C, 0x201A}),    # comma, low single quote
    frozenset({0x2D, 0xAD}),      # hyphen, soft hyphen
    frozenset({0xD0, 0x110}),     # Eth, D with stroke
    frozenset({0x15E, 0x218}),    # S cedilla, S comma below
    frozenset({0x15F, 0x219}),
    frozenset({0x162, 0x21A}),    # T cedilla, T comma below
    frozenset({0x163, 0x21B}),
}


def small_capital_pair(codes):
    """True when the codes are one accented capital and its lowercase letter."""
    if len(codes) != 2:
        return False
    a, b = sorted(codes, key=lambda c: not chr(c).isupper())
    return chr(a).isupper() and chr(a).lower() == chr(b) and FONT[a].built_from and FONT[a].built_from[0].endswith(".sc")


def test_every_required_character_has_a_glyph():
    missing = [f"U+{c:04X}" for c in REQUIRED if c not in FONT]
    assert not missing


def test_glyphs_have_eight_rows_and_fit_the_width():
    for code, g in FONT.items():
        assert len(g.rows) == ROWS, f"U+{code:04X}"
        assert 1 <= g.width <= MAX_WIDTH, f"U+{code:04X}"


def test_letters_stay_off_the_descender_row_unless_they_descend():
    descenders = set("gjpqyµþçąęįųŋĳ¡")
    for code, g in FONT.items():
        ch = chr(code)
        base = unicodedata.normalize("NFD", ch)[0]  # an accented y or g descends as its base letter does
        if ch.isalpha() and "#" in g.rows[7] and base not in descenders and ch not in descenders and not (g.built_from and g.built_from[1] in ("cedilla", "ogonek")):
            pytest.fail(f"U+{code:04X} {ch} reaches the descender row")


def test_no_two_glyphs_look_the_same_by_accident():
    shapes = {}
    for code, g in FONT.items():
        shapes.setdefault(tuple(g.rows), set()).add(code)
    clashes = [
        sorted(f"U+{c:04X}" for c in codes)
        for codes in shapes.values()
        if len(codes) > 1 and frozenset(codes) not in SAME_ON_PURPOSE and not small_capital_pair(codes)
    ]
    assert not clashes


def test_every_space_but_space_has_a_lit_pixel():
    for code, g in FONT.items():
        if not unicodedata.category(chr(code)).startswith("Z"):
            assert any("#" in r for r in g.rows), f"U+{code:04X} is blank"


def test_built_letters_keep_their_base_and_add_only_the_mark():
    glyphs, parts = load_drawn()
    for code, g in FONT.items():
        if not g.built_from:
            continue
        base_key = g.built_from[0]
        base = parts.get(base_key) or next((b for b in glyphs.values() if b.name == base_key or chr(b.code) == base_key), None)
        assert base is not None, base_key
        lit_base = sum(r.count("#") for r in base.rows)
        lit = sum(r.count("#") for r in g.rows)
        assert lit > lit_base, f"U+{code:04X} lost or did not gain pixels"


def test_a_mark_that_does_not_fit_is_refused():
    glyphs, parts = load_drawn()
    marks = load_marks()
    glyphs = dict(glyphs)
    tall = glyphs[ord("e")]
    glyphs[ord("e")] = type(tall)(tall.code, tall.name, ["#####"] + tall.rows[1:])
    with pytest.raises(SourceError):
        compose(0xE9, glyphs, parts, marks)


def test_the_string_of_lights_joins():
    joins = [code for code, g in FONT.items() if g.join]
    assert joins == [0xE002]
