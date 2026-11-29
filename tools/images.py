# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "pillow==13.0.0",
# ]
# ///
"""Draw the README images from the font itself.

    uv run tools/images.py

Writes images/hero.png, images/blocks.png, images/scroll.gif, images/specimen.png, images/specimen-latin.png, images/symbols.png.
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font import ROOT, ROWS, build  # noqa: E402
from render import layout  # noqa: E402

FONT = build()
OUT = os.path.join(ROOT, "images")
GROUND = (20, 22, 28)
UNLIT = (38, 41, 50)
SCALE = 4  # drawn at 4x and scaled down, for round LEDs with smooth edges

# The CheerLights colors, as LEDs show them well.
CHEER = {
    "red": (255, 40, 30),
    "green": (40, 220, 70),
    "blue": (60, 120, 255),
    "cyan": (40, 230, 230),
    "white": (245, 245, 235),
    "oldlace": (255, 222, 170),  # warmer than #FDF5E6, so an old lace LED reads apart from white
    "purple": (170, 70, 255),
    "magenta": (255, 50, 220),
    "yellow": (255, 225, 40),
    "orange": (255, 150, 20),
    "pink": (255, 130, 190),
}


def panel(lines, pitch=12, pad=None, gap=None, unlit=UNLIT, width_cols=None, center=False):
    """lines: [(columns, color or a function of (column, row))]; returns an RGB image."""
    pad = pitch * 2 if pad is None else pad
    gap = pitch * 2 if gap is None else gap
    cols_max = width_cols or max(len(c) for c, _ in lines)
    w = pad * 2 + cols_max * pitch
    h = pad * 2 + len(lines) * ROWS * pitch + (len(lines) - 1) * gap
    img = Image.new("RGB", (w * SCALE, h * SCALE), GROUND)
    d = ImageDraw.Draw(img)
    r = pitch * 0.42 * SCALE
    for n, (cols, color) in enumerate(lines):
        y0 = pad + n * (ROWS * pitch + gap)
        shift = (cols_max - len(cols)) // 2 if center else 0
        for x in range(cols_max):
            i = x - shift
            col = cols[i] if 0 <= i < len(cols) else [False] * ROWS
            for y, lit in enumerate(col):
                cx = (pad + x * pitch + pitch / 2) * SCALE
                cy = (y0 + y * pitch + pitch / 2) * SCALE
                fill = (color(i, y) if callable(color) else color) if lit else unlit
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)
    return img.resize((w, h), Image.LANCZOS)


def per_glyph_colors(text, palette, wire=None):
    """A color function giving each glyph of text the next color of palette; with wire, a string of lights'
    wire (its top three rows) takes that color and only the bulbs take the palette."""
    owner = []
    for n, ch in enumerate(text):
        w = FONT[ord(ch)].width
        owner += [n] * w
        if n + 1 < len(text) and not (FONT[ord(ch)].join and FONT[ord(text[n + 1])].join):
            owner.append(n)
    return lambda x, y: wire if wire and y < 3 else palette[owner[x] % len(palette)]


WIRE = (50, 110, 60)
BULBS = [CHEER[c] for c in ("red", "green", "blue", "yellow", "magenta", "cyan", "orange", "purple", "pink")]


def hero():
    title = "CheerLights Pixel"
    sample = "Zoë été Łódź 25° ♥ \U0001F383 \U0001F384 \U0001F4A1 ❄"
    sample_cols = layout(sample, FONT)
    bulb = FONT[0xE002].width
    lights = "" * (len(sample_cols) // bulb)
    lines = [
        (layout(title, FONT), CHEER["orange"]),
        (sample_cols, CHEER["white"]),
        (layout(lights, FONT), per_glyph_colors(lights, BULBS, wire=WIRE)),
    ]
    return panel(lines, pitch=12, center=True)


# The CheerLights palette in its own order, for strings of lights.
PALETTE = ["red", "green", "blue", "cyan", "white", "oldlace", "purple", "magenta", "yellow", "orange", "pink"]


def board(width, height, pitch, lines, gap_rows):
    """A width by height LED board: lines [(columns, color)] centered, gap_rows dark rows between them."""
    cols = width // pitch
    rows_total = height // pitch
    used = len(lines) * ROWS + (len(lines) - 1) * gap_rows
    top = (rows_total - used) // 2
    grid = {}
    for n, (line_cols, color) in enumerate(lines):
        y0 = top + n * (ROWS + gap_rows)
        x0 = (cols - len(line_cols)) // 2
        for i, col in enumerate(line_cols):
            for y, lit in enumerate(col):
                if lit:
                    grid[(x0 + i, y0 + y)] = color(i, y) if callable(color) else color
    img = Image.new("RGB", (width * SCALE, height * SCALE), GROUND)
    d = ImageDraw.Draw(img)
    r = pitch * 0.42 * SCALE
    ox = (width - cols * pitch) / 2
    oy = (height - rows_total * pitch) / 2
    for gy in range(rows_total):
        for gx in range(cols):
            cx = (ox + gx * pitch + pitch / 2) * SCALE
            cy = (oy + gy * pitch + pitch / 2) * SCALE
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=grid.get((gx, gy), UNLIT))
    return img.resize((width, height), Image.LANCZOS)


def string_of_lights(count, offset=0):
    text = "" * count
    return layout(text, FONT), per_glyph_colors(text, [CHEER[PALETTE[(i + offset) % len(PALETTE)]] for i in range(len(PALETTE))], wire=WIRE)


def banner():
    """1280 by 640, GitHub's social preview size: lights, the name, what it is, lights."""
    pitch = 16
    span = (1280 // pitch) // FONT[0xE002].width
    return board(1280, 640, pitch, [
        string_of_lights(span),
        (layout("CheerLights", FONT), CHEER["orange"]),
        (layout("Pixel Font", FONT), CHEER["white"]),
        string_of_lights(span, offset=5),
    ], gap_rows=1)


def words_in_their_colors(words):
    """Columns of the words with one space between, and a color function giving each word its own CheerLights color."""
    text = " ".join(words)
    char_word, n = [], 0
    for ch in text:
        char_word.append(n)
        if ch == " ":
            n += 1
    owner = []  # column -> character index, the way layout() places them
    for i, ch in enumerate(text):
        owner += [i] * FONT[ord(ch)].width
        if i + 1 < len(text):
            owner.append(i)
    return layout(text, FONT), lambda x, y: CHEER[words[char_word[owner[x]]]]


def lights_strip():
    """Every CheerLights color as a bulb on one string, with the color names under it in their colors."""
    pitch = 8
    first, second = words_in_their_colors(PALETTE[:6]), words_in_their_colors(PALETTE[6:])
    width_cols = max(len(first[0]), len(second[0])) + 6
    bulbs_count = (width_cols - 4) // FONT[0xE002].width
    return board(width_cols * pitch, (3 * ROWS + 2 * 2 + 4) * pitch, pitch, [
        string_of_lights(bulbs_count),
        first,
        second,
    ], gap_rows=2)


def scroll_gif(path):
    message = "  CheerLights ♥ Zoë's tree is red \U0001F384 ¡Feliz año! \U0001F383 Set the color → "
    cols = layout(message, FONT)
    window = 40
    color_at = per_glyph_colors(message, BULBS)
    frames = []
    loop = cols + cols[:window]
    for start in range(0, len(cols), 1):
        view = loop[start : start + window]
        frame = panel([(view, lambda x, y, s=start: color_at((s + x) % len(cols), y))], pitch=8, pad=10)
        frames.append(frame.quantize(colors=32, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=60, loop=0, optimize=True, disposal=1)
    return len(frames)


def terminal_blocks(text, cell=10, ink=(235, 235, 225), ground=(24, 24, 28), pad=24):
    """What font.blocks(text) prints, drawn the way a terminal draws it.

    Each character is one cell, twice as tall as it is wide; the half-block characters fill its top half, its
    bottom half, or all of it. A Markdown code block spaces its lines apart, which a terminal does not, so the
    README shows this image instead of the text.
    """
    sys.path.insert(0, os.path.join(ROOT, "python"))
    import cheerlights_pixel  # noqa: PLC0415  the package in this repository, not an installed copy

    lines = cheerlights_pixel.blocks(text).split("\n")
    width = max(len(line) for line in lines)
    img = Image.new("RGB", (pad * 2 + width * cell, pad * 2 + len(lines) * cell * 2), ground)
    d = ImageDraw.Draw(img)
    halves = {"▀": (True, False), "▄": (False, True), "█": (True, True)}
    for row, line in enumerate(lines):
        for col, ch in enumerate(line):
            top, bottom = halves.get(ch, (False, False))
            x, y = pad + col * cell, pad + row * cell * 2
            if top:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=ink)
            if bottom:
                d.rectangle([x, y + cell, x + cell - 1, y + cell * 2 - 1], fill=ink)
    return img


def sheet(lines, pitch=10):
    return panel([(layout(t, FONT), c) for t, c in lines], pitch=pitch)


def main():
    os.makedirs(OUT, exist_ok=True)
    hero().save(os.path.join(OUT, "hero.png"), optimize=True)
    banner().save(os.path.join(OUT, "banner.png"), optimize=True)
    lights_strip().save(os.path.join(OUT, "lights.png"), optimize=True)
    terminal_blocks("CheerLights ♥").save(os.path.join(OUT, "blocks.png"), optimize=True)
    frames = scroll_gif(os.path.join(OUT, "scroll.gif"))

    sheet([
        ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", CHEER["white"]),
        ("abcdefghijklmnopqrstuvwxyz", CHEER["white"]),
        ("0123456789 !?.,:;'\"()[]{}<>+-=*/\\@#$%&^_`|~", CHEER["white"]),
        ("The quick brown fox jumps over the lazy dog.", CHEER["cyan"]),
    ]).save(os.path.join(OUT, "specimen.png"), optimize=True)

    latin = [chr(c) for c in FONT if 0xC0 <= c < 0x220 and c not in (0xD7, 0xF7)]
    signs = [chr(c) for c in FONT if 0xA1 <= c < 0xC0 and c != 0xAD] + ["×", "÷"] + [chr(c) for c in FONT if 0x2010 <= c < 0x2130]
    rows = [("".join(latin[i : i + 48]), CHEER["white"]) for i in range(0, len(latin), 48)]
    rows += [("".join(signs[i : i + 48]), CHEER["yellow"]) for i in range(0, len(signs), 48)]
    rows += [
        ("José, Zoë, Müller, Françoise, Ångström", CHEER["cyan"]),
        ("Łódź, České, Ștefănescu, ¡Feliz año!", CHEER["pink"]),
    ]
    sheet(rows).save(os.path.join(OUT, "specimen-latin.png"), optimize=True)

    symbols = [c for c, g in FONT.items() if c > 0x2130 and not g.join]
    named = [(chr(c), FONT[c].name) for c in symbols]
    sym_lines = [(" ".join(ch for ch, _ in named[i : i + 14]), CHEER["green"]) for i in range(0, len(named), 14)]
    sym_lines.append(("" * 12, per_glyph_colors("" * 12, BULBS, wire=WIRE)))
    sheet(sym_lines, pitch=12).save(os.path.join(OUT, "symbols.png"), optimize=True)
    print(f"wrote hero.png, blocks.png, scroll.gif ({frames} frames), specimen.png, specimen-latin.png, symbols.png in images/")


if __name__ == "__main__":
    main()
