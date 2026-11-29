// Scroll text in CheerLights Pixel across an 8 by 32 NeoPixel matrix.
//
// Copy dist/c/cheerlights_pixel.h next to this sketch. Needs the Adafruit NeoPixel library.
// The matrix is wired in columns, zigzag: column 0 runs top to bottom, column 1 bottom to top, and so on,
// the usual layout of flexible 8x32 panels. Change pixelIndex() for another layout.
#include <Adafruit_NeoPixel.h>

#include "cheerlights_pixel.h"

const int PIN = 6;
const int WIDTH = 32;
const int HEIGHT = 8;
const char* MESSAGE = "CheerLights \xe2\x99\xa5 Zo\xc3\xab's lights \xf0\x9f\x8e\x84";  // "CheerLights ♥ Zoë's lights 🎄"

Adafruit_NeoPixel strip(WIDTH * HEIGHT, PIN, NEO_GRB + NEO_KHZ800);
uint8_t columns[512];
int columnCount = 0;

int pixelIndex(int x, int y) { return x % 2 == 0 ? x * HEIGHT + y : x * HEIGHT + (HEIGHT - 1 - y); }

void layOut(const char* text) {
  columnCount = 0;
  int joins = 0;
  for (const char* p = text; *p;) {
    cl_pixel_glyph g;
    uint32_t code = cl_pixel_next(&p);
    if (cl_pixel_ignored(code)) continue;  // the variation selector after an emoji draws as nothing
    if (!cl_pixel_find(code, &g) && !cl_pixel_find('?', &g)) continue;
    int j = g.flags & CL_PIXEL_JOIN;
    if (columnCount && !(joins && j)) columns[columnCount++] = 0;
    for (uint8_t x = 0; x < g.width && columnCount < (int)sizeof columns; x++) columns[columnCount++] = cl_pixel_column(&g, x);
    joins = j;
  }
}

void setup() {
  strip.begin();
  strip.setBrightness(40);
  layOut(MESSAGE);
}

void loop() {
  // Start off the right edge, move one column at a time, and leave a screen's width of dark before repeating.
  for (int offset = -WIDTH; offset < columnCount; offset++) {
    strip.clear();
    for (int x = 0; x < WIDTH; x++) {
      int c = offset + x;
      if (c < 0 || c >= columnCount) continue;
      for (int y = 0; y < HEIGHT; y++)
        if (columns[c] >> y & 1) strip.setPixelColor(pixelIndex(x, y), strip.Color(255, 40, 30));
    }
    strip.show();
    delay(60);
  }
}
