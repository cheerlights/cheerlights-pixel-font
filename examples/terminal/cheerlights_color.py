# /// script
# requires-python = ">=3.9"
# ///
"""Print the current CheerLights color's name in CheerLights Pixel, in that color.

    uv run examples/terminal/cheerlights_color.py

Reads the color from the public CheerLights feed on ThingSpeak (channel 1417).
"""
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "python"))
import cheerlights_pixel as font  # noqa: E402

FEED = "https://api.thingspeak.com/channels/1417/feeds/last.json"

with urllib.request.urlopen(FEED, timeout=10) as response:
    last = json.load(response)
name, hex_color = last["field1"], last["field2"].lstrip("#")
rgb = tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
print(font.colored(font.blocks(f"\U0001F4A1 {name}"), rgb))
print(f"CheerLights is {name} (#{hex_color})")
