"""Every file in dist/ read back and compared, glyph by glyph, with the sources."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
DIST = os.path.join(ROOT, "dist")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "python"))
from font import IGNORED, ROWS, build, load_aliases  # noqa: E402

import cheerlights_pixel  # noqa: E402

FONT = build()
ALIASES = load_aliases(FONT)
EMOJI = "❤️ \U0001F49A ⭐ \U0001F30D ✅"  # as a phone types them, the heart with its variation selector
SAMPLES = [
    "Hello, world!",
    "Zoë Müller Łódź Ștefăn",
    "♥\U0001F383\U0001F384 25°",
    " joined",
    "unknown 中",
    EMOJI,
]


def test_emoji_draw_as_the_symbols_they_mean():
    heart, star = list(FONT[0x2665].columns()), list(FONT[0x2605].columns())
    assert cheerlights_pixel.columns("❤️") == heart
    assert cheerlights_pixel.columns("⭐️‍") == star
    assert cheerlights_pixel.columns("a️b") == cheerlights_pixel.columns("ab")
    assert cheerlights_pixel.covers(EMOJI)


def test_generated_files_match_the_sources():
    result = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py"), "--check"], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


def test_json_holds_every_glyph():
    data = json.load(open(os.path.join(DIST, "cheerlights-pixel.json"), encoding="utf-8"))
    by_code = {g["code"]: g for g in data["glyphs"]}
    assert set(by_code) == set(FONT)
    for code, g in FONT.items():
        assert by_code[code]["columns"] == g.columns()
        assert by_code[code].get("join", False) == g.join
    assert {int(k): v for k, v in data["aliases"].items()} == ALIASES
    assert data["ignored"] == list(IGNORED)


def parse_bdf(path):
    glyphs, code, rows, in_bitmap, width = {}, None, [], False, 0
    for line in open(path, encoding="utf-8"):
        word = line.split()
        if not word:
            continue
        if word[0] == "ENCODING":
            code = int(word[1])
        elif word[0] == "BBX":
            width = int(word[1])
        elif word[0] == "BITMAP":
            in_bitmap, rows = True, []
        elif word[0] == "ENDCHAR":
            glyphs[code] = ["".join("#" if int(r, 16) >> (7 - x) & 1 else "." for x in range(width)) for r in rows]
            in_bitmap = False
        elif in_bitmap:
            rows.append(word[0])
    return glyphs


def test_bdf_matches_the_sources():
    glyphs = parse_bdf(os.path.join(DIST, "cheerlights-pixel.bdf"))
    assert set(glyphs) == set(FONT) | set(ALIASES)
    for code, g in FONT.items():
        assert glyphs[code] == g.rows, f"U+{code:04X}"
    for code, target in ALIASES.items():
        assert glyphs[code] == FONT[target].rows, f"U+{code:04X}"


def raster(face, char, size, hinting):
    """The glyph drawn by FreeType at size pixels to the em, one bit per pixel, sampled back to the 8-row grid.

    FreeType itself, not a library on top: Pillow 13 renders with the light auto-hinter, which since FreeType 2.14
    moves accents away from their letters at small sizes, and that is the renderer's choice, not the outline.
    """
    import freetype

    face.set_pixel_sizes(0, size)
    flags = freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_MONO
    if not hinting:
        flags |= freetype.FT_LOAD_NO_HINTING
    face.load_char(char, flags)
    slot, k = face.glyph, size // ROWS
    bm = slot.bitmap
    grid = [["."] * 16 for _ in range(ROWS)]
    for y in range(bm.rows):
        for x in range(bm.width):
            if bm.buffer[y * bm.pitch + x // 8] >> (7 - x % 8) & 1:
                gx, gy = (slot.bitmap_left + x) // k, (7 * k - slot.bitmap_top + y) // k
                if 0 <= gx < 16 and 0 <= gy < ROWS:
                    grid[gy][gx] = "#"
    return ["".join(r) for r in grid]


@pytest.mark.parametrize("size,hinting", [(8, False), (16, False), (24, False), (8, True)])
@pytest.mark.parametrize("name", ["CheerLightsPixel-Regular", "CheerLightsPixelLED-Regular"])
def test_truetype_draws_exactly_the_source_pixels(name, size, hinting):
    import freetype

    face = freetype.Face(os.path.join(DIST, "fonts", name + ".ttf"))
    wrong = []
    for code, g in FONT.items():
        drawn = raster(face, chr(code), size, hinting)
        expected = [row + "." * (16 - g.width) for row in g.rows]
        if drawn != expected:
            wrong.append(f"U+{code:04X}")
    assert not wrong


def test_fonts_name_and_map_every_glyph():
    from fontTools.ttLib import TTFont

    for name in ("CheerLightsPixel-Regular", "CheerLightsPixelLED-Regular"):
        for ext in (".ttf", ".woff2"):
            tt = TTFont(os.path.join(DIST, "fonts", name + ext))
            cmap = tt.getBestCmap()
            assert set(cmap) == set(FONT) | set(ALIASES)
            assert all(cmap[code] == cmap[target] for code, target in ALIASES.items())
            assert tt["name"].getDebugName(13).startswith("This Font Software is licensed under the SIL Open Font License")
            assert tt["OS/2"].fsType == 0  # installable embedding, as the OFL allows


def load_micropython_module():
    spec = importlib.util.spec_from_file_location("mp_font", os.path.join(DIST, "micropython", "cheerlights_pixel.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_micropython_module_lays_out_like_the_package():
    mp = load_micropython_module()
    for text in SAMPLES + [""]:
        assert list(mp.columns(text)) == cheerlights_pixel.columns(text)


def compiler(*names):
    return next((shutil.which(n) for n in names if shutil.which(n)), None)


@pytest.mark.skipif(compiler("gcc", "cc", "clang") is None, reason="needs a C compiler")
def test_c_header_lays_out_like_the_package(tmp_path):
    exe = tmp_path / "layout.exe"
    flags = ["-std=c99", "-Wall", "-Wextra", "-Werror", "-I", os.path.join(DIST, "c")]
    subprocess.run([compiler("gcc", "cc", "clang"), *flags, os.path.join(HERE, "layout.c"), "-o", str(exe)], check=True)
    lines = tmp_path / "lines.txt"
    # The last line has a byte that is not UTF-8, which reads as U+FFFD and draws as the missing-glyph ?.
    lines.write_bytes(b"\n".join(t.encode("utf-8") for t in SAMPLES) + b"\nbad \xff byte\n")
    out = subprocess.run([str(exe), str(lines)], capture_output=True, check=True, text=True).stdout.splitlines()
    expected = SAMPLES + ["bad � byte"]
    assert len(out) == len(expected)
    for text, line in zip(expected, out):
        assert [int(v) for v in line.split()] == cheerlights_pixel.columns(text), text


@pytest.mark.skipif(compiler("g++", "c++", "clang++") is None, reason="needs a C++ compiler")
def test_c_header_compiles_as_cpp(tmp_path):
    source = tmp_path / "use.cpp"
    source.write_text('#include "cheerlights_pixel.h"\nint main() { cl_pixel_glyph g; return cl_pixel_find(0x2665, &g) && g.width == 7 ? 0 : 1; }\n')
    exe = tmp_path / "use.exe"
    subprocess.run([compiler("g++", "c++", "clang++"), "-Wall", "-Wextra", "-Werror", "-I", os.path.join(DIST, "c"), str(source), "-o", str(exe)], check=True)
    assert subprocess.run([str(exe)]).returncode == 0


@pytest.mark.skipif(compiler("gcc", "cc", "clang") is None, reason="needs a C compiler")
def test_c_example_prints_the_text(tmp_path):
    exe = tmp_path / "print_text.exe"
    flags = ["-std=c99", "-Wall", "-Wextra", "-Werror", "-I", os.path.join(DIST, "c")]
    subprocess.run([compiler("gcc", "cc", "clang"), *flags, os.path.join(ROOT, "examples", "c", "print_text.c"), "-o", str(exe)], check=True)
    out = subprocess.run([str(exe)], input="Hi ❤️\n".encode("utf-8"), capture_output=True, check=True).stdout.decode()
    expected = cheerlights_pixel.rows("Hi ♥", on="#", off=" ")
    assert out.splitlines() == expected
