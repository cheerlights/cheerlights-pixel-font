"""Lay out text in CheerLights Pixel and draw it as lit LEDs into a PNG. Standard library only."""
import struct
import zlib

from font import ROWS

GROUND = (18, 20, 26)
UNLIT = (36, 39, 48)


def layout(text, font):
    """Columns of text, each a list of ROWS booleans; one dark column between glyphs, none between joining ones."""
    picked = []
    for ch in text:
        g = font.get(ord(ch))
        if g is None:
            raise KeyError(f"no glyph for {ch!r} U+{ord(ch):04X}")
        picked.append(g)
    cols = []
    for n, g in enumerate(picked):
        for x in range(g.width):
            cols.append([g.rows[y][x] == "#" for y in range(ROWS)])
        last = n + 1 == len(picked)
        if not last and not (g.join and picked[n + 1].join):
            cols.append([False] * ROWS)
    return cols


class Canvas:
    def __init__(self, width, height, ground=GROUND):
        self.w, self.h = width, height
        self.px = bytearray(bytes(ground) * (width * height))

    def dot(self, cx, cy, r, color):
        for y in range(max(0, int(cy - r)), min(self.h, int(cy + r) + 2)):
            for x in range(max(0, int(cx - r)), min(self.w, int(cx + r) + 2)):
                d = ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2) ** 0.5
                a = max(0.0, min(1.0, r + 0.5 - d))  # a soft edge, one pixel wide
                if a:
                    o = (y * self.w + x) * 3
                    for i in range(3):
                        self.px[o + i] = round(self.px[o + i] * (1 - a) + color[i] * a)

    def leds(self, cols, x0, y0, pitch, color, unlit=UNLIT, size=0.42):
        for x, col in enumerate(cols):
            for y, lit in enumerate(col):
                self.dot(x0 + x * pitch + pitch / 2, y0 + y * pitch + pitch / 2, pitch * size, color if lit else unlit)

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * self.w * 3 : (y + 1) * self.w * 3]) for y in range(self.h))

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n")
            f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)))
            f.write(chunk(b"IDAT", zlib.compress(raw, 9)))
            f.write(chunk(b"IEND", b""))
