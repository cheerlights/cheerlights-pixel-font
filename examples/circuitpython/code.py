# Show text in CheerLights Pixel on a CircuitPython board's built-in display.
#
# Copy dist/cheerlights-pixel.bdf to the board's CIRCUITPY drive, and install the
# adafruit_bitmap_font and adafruit_display_text libraries (circup install adafruit_bitmap_font adafruit_display_text).
import board
from adafruit_bitmap_font import bitmap_font
from adafruit_display_text import label

font = bitmap_font.load_font("/cheerlights-pixel.bdf")
text = label.Label(font, text="CheerLights ♥ Zoë \U0001F384", color=0xFF2818, scale=3)
text.anchor_point = (0.5, 0.5)
text.anchored_position = (board.DISPLAY.width // 2, board.DISPLAY.height // 2)
board.DISPLAY.root_group = text

while True:
    pass
