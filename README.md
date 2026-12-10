# CheerLights Pixel Font

![A string of lights in the CheerLights colors above and below "CheerLights Pixel Font" in LED dots](https://github.com/cheerlights/cheerlights-pixel-font/raw/main/images/banner.png)

A 5 by 7 pixel font for LED matrices, small screens, and terminals, with accented letters and symbols such as a heart, a pumpkin, and a string of lights.
It comes as a C header for Arduino and ESP32, a MicroPython module, a BDF font for CircuitPython, a Python package, and TrueType and web fonts, all built from one set of hand-drawn glyphs.
Try it live, see it on LED panels, and browse every glyph at [cheerlights.github.io/pixel-font](https://cheerlights.github.io/pixel-font/).

![Text scrolling across a strip of LEDs: CheerLights, a heart, Zoë's tree is red, a tree, ¡Feliz año!, a pumpkin](https://github.com/cheerlights/cheerlights-pixel-font/raw/main/images/scroll.gif)

## Quick start

In Python, draw text in a terminal:

```bash
pip install cheerlights-pixel-font
```

```python
import cheerlights_pixel as font

print(font.blocks("CheerLights ♥"))
```

![What it prints: CheerLights and a heart in solid pixel letters, four terminal lines tall](https://github.com/cheerlights/cheerlights-pixel-font/raw/main/images/blocks.png)

`font.columns(text)` gives the pixels themselves, one number per column with bit 0 the top row, for drawing on any display.
`font.dots(text)` draws one character per pixel, and `font.colored(art, (255, 40, 30))` adds a 24-bit terminal color.

## Examples

On an Arduino or ESP32, copy [`dist/c/cheerlights_pixel.h`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/dist/c/cheerlights_pixel.h) next to your sketch and light the pixels of each column:

```cpp
// An excerpt: setPixel() and left come from your sketch.
#include "cheerlights_pixel.h"

for (const char* p = "Zo\xc3\xab \xe2\x99\xa5"; *p;) {  // "Zoë ♥" as UTF-8
  cl_pixel_glyph g;
  if (!cl_pixel_find(cl_pixel_next(&p), &g)) continue;
  for (uint8_t x = 0; x < g.width; x++) {
    uint8_t column = cl_pixel_column(&g, x);
    for (int y = 0; y < CL_PIXEL_ROWS; y++)
      if (column >> y & 1) setPixel(left + x, y);  // your display's call
  }
  left += g.width + 1;
}
```

With PlatformIO, add `lib_deps = https://github.com/cheerlights/cheerlights-pixel-font.git#v1.2.0` instead of copying the header.
On AVR boards such as the Uno the glyph data stays in flash, so the whole font costs no RAM.
[`examples/arduino/ScrollText`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/examples/arduino/ScrollText/ScrollText.ino) scrolls a message across an 8 by 32 NeoPixel panel, and [`examples/arduino/UnoR4Matrix`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/examples/arduino/UnoR4Matrix/UnoR4Matrix.ino) across the 12 by 8 LED matrix built into the Arduino UNO R4 WiFi.

In MicroPython, copy [`dist/micropython/cheerlights_pixel.py`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/dist/micropython/cheerlights_pixel.py) to the board:

```python
# An excerpt: grid is your neopixel.NeoPixel object.
import cheerlights_pixel as font

for x, column in enumerate(font.columns("CheerLights ♥")):
    for y in range(8):
        grid[y * 8 + x] = (40, 4, 3) if column >> y & 1 else (0, 0, 0)
```

[`examples/micropython/scroll_matrix.py`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/examples/micropython/scroll_matrix.py) is the full scroller for an 8 by 8 grid.

In CircuitPython, copy [`dist/cheerlights-pixel.bdf`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/dist/cheerlights-pixel.bdf) to the board and load it with `adafruit_bitmap_font`, as in [`examples/circuitpython/code.py`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/examples/circuitpython/code.py).

On a web page, use the WOFF2 font at a multiple of 8 pixels so each font pixel fills whole screen pixels:

```css
@font-face { font-family: "CheerLights Pixel"; src: url("CheerLightsPixel-Regular.woff2") format("woff2"); }
.sign { font: 32px "CheerLights Pixel", monospace; -webkit-font-smoothing: none; }
```

`CheerLightsPixelLED-Regular` draws each pixel as a round LED instead ([`examples/web`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/examples/web/index.html)).

The [Pixel Marquee widget](https://widgets.cheerlights.com/marquee.html) scrolls the live CheerLights color across an LED sign in a browser.
It loads `dist/cheerlights-pixel.json` from jsDelivr and lights one dot for each set bit of each column, as the C and MicroPython excerpts do ([source](https://github.com/cheerlights/cheerlights-javascript-widgets/blob/main/marquee.html)).

In a terminal, show the live CheerLights color's name in that color:

```bash
uv run examples/terminal/cheerlights_color.py
```

## What is in it

![Every symbol in the font, and a string of lights in four colors](https://github.com/cheerlights/cheerlights-pixel-font/raw/main/images/symbols.png)

- 386 glyphs: printable ASCII, Latin-1, Latin Extended-A, and Romanian's ș and ț, so names like Zoë, Müller, Łódź, and Ștefan scroll as they are written.
- Symbols for lights and seasons: the CheerLights bulb, lightbulb, Christmas light, LED, string of lights, globe, heart, star, snowflake, tree, bell, ornament, gift, snowman, pumpkin, ghost, bat, skull, rain, a fallen leaf, sparkles, a rainbow, fireworks, and a candle, with the rest listed in [the glyph list](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/docs/glyphs.md).
- Emoji typed on a phone draw as the symbol they mean: ❤️, 💚, and 💜 as the heart, ⭐ as the star, 🌍 as the globe.
- A string of lights that joins: several in a row make one unbroken string.
- Letters take only the columns they need, from 1 for `i` to 5 for `m`, with one dark column between them, so scrolling text reads quickly.
- Rounded corners, a dotted zero, and descenders on g, j, p, q, and y.
- Two TrueType styles: square pixels and round LEDs.

![The CheerLights colors as bulbs on a string, with their names below in each color](https://github.com/cheerlights/cheerlights-pixel-font/raw/main/images/lights.png)

## Files

- [`dist/c/cheerlights_pixel.h`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/dist/c/cheerlights_pixel.h): C and C++, one header, with lookup and a UTF-8 reader.
- [`dist/micropython/cheerlights_pixel.py`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/dist/micropython/cheerlights_pixel.py): one file for MicroPython and CircuitPython.
- [`dist/cheerlights-pixel.bdf`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/dist/cheerlights-pixel.bdf): BDF bitmap font, for CircuitPython's `bitmap_font` and font tools.
- [`dist/cheerlights-pixel.json`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/dist/cheerlights-pixel.json): every glyph as columns, for any language.
- [`dist/fonts/`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/dist/fonts/): TrueType and WOFF2, in the pixel and LED styles.
- [`python/cheerlights_pixel`](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/python/cheerlights_pixel/__init__.py): the Python package.

## Limits

- Latin scripts only: no Greek, Cyrillic, or CJK characters.
- Capitals with a mark above, such as É and Å, are drawn 5 rows tall so the mark fits in the 8-row cell.
- The Christmas light, LED, string of lights, ornament, pixels, and the CheerLights bulb have no Unicode characters, so they sit in the private use area (U+E000 to U+E005) and show only in this font.
- The TrueType and web fonts draw exactly at multiples of 8 pixels, but a renderer that auto-hints, such as FreeType 2.14's light hinting on many Linux desktops, can lift an accent a pixel at 8 and 16 pixels; the C, MicroPython, BDF, and JSON files always draw exactly.
- `ScrollText` compiles for the Uno and the ESP32-S3, and `UnoR4Matrix` for the UNO R4 WiFi, whose drawing code ran on a board on 2026-11-29; the MicroPython and CircuitPython examples have not been run on a board yet, though the BDF loads in CircuitPython's `bitmap_font` on a computer.

## Documentation

- [Glyphs](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/docs/glyphs.md): what the font covers and every symbol with its code point.
- [Changing the font](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/docs/changing-the-font.md): the glyph sources, the accent marks, the build, and the tests.

## License

[SIL Open Font License 1.1](https://github.com/cheerlights/cheerlights-pixel-font/blob/main/LICENSE): use the font in firmware, apps, documents, and pages, change it, and share it; it cannot be sold by itself.
CheerLights Pixel Font is part of [CheerLights](https://cheerlights.com), the lights around the world that share one color, set by anyone.
