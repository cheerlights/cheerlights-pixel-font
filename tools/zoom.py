# /// script
# requires-python = ">=3.10"
# ///
"""Draw some text large, for checking glyphs by eye.

    uv run tools/zoom.py "text" --out zoom.png [--pitch 16]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font import ROWS, build  # noqa: E402
from render import Canvas, layout  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("text")
ap.add_argument("--out", required=True)
ap.add_argument("--pitch", type=int, default=16)
a = ap.parse_args()
cols = layout(a.text, build())
p = a.pitch
cv = Canvas(p * 2 + len(cols) * p, p * 2 + ROWS * p)
cv.leds(cols, p, p, p, (240, 240, 230))
cv.save(a.out)
