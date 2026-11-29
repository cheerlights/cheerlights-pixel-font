# Scroll text in CheerLights Pixel across an 8 by 8 NeoPixel grid with MicroPython.
#
# Copy dist/micropython/cheerlights_pixel.py and this file to the board. Set PIN and the grid's wiring
# for your board; the defaults suit the Waveshare ESP32-S3-Matrix (GPIO 14, rows left to right).
import time

import machine
import neopixel

import cheerlights_pixel as font

PIN = 14
WIDTH = 8
HEIGHT = 8
COLOR = (40, 4, 3)  # red, kept dim: 64 LEDs at full power is a lot of light and current
MESSAGE = "CheerLights ♥ Zoë \U0001F384"

grid = neopixel.NeoPixel(machine.Pin(PIN), WIDTH * HEIGHT)
columns = font.columns(MESSAGE)


def pixel(x, y):
    return y * WIDTH + x


while True:
    for offset in range(-WIDTH, len(columns)):
        for x in range(WIDTH):
            c = offset + x
            column = columns[c] if 0 <= c < len(columns) else 0
            for y in range(HEIGHT):
                grid[pixel(x, y)] = COLOR if column >> y & 1 else (0, 0, 0)
        grid.write()
        time.sleep_ms(70)
