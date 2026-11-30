// Scroll text in CheerLights Pixel across the 12 by 8 LED matrix on the Arduino UNO R4 WiFi.
//
// Copy dist/c/cheerlights_pixel.h next to this sketch. The matrix library comes with the board package
// (Arduino UNO R4 Boards), so there is nothing else to install.
#include "Arduino_LED_Matrix.h"

#include "cheerlights_pixel.h"

const int WIDTH = 12;
const int HEIGHT = 8;
const char* MESSAGE = "CheerLights \xe2\x99\xa5 Zo\xc3\xab's lights \xf0\x9f\x8e\x84";  // "CheerLights ♥ Zoë's lights 🎄"

ArduinoLEDMatrix matrix;
uint8_t frame[HEIGHT][WIDTH];
uint8_t columns[400];
int columnCount = 0;

void layOut(const char* text) {
  columnCount = 0;
  int joins = 0;
  for (const char* p = text; *p;) {
    cl_pixel_glyph g;
    uint32_t code = cl_pixel_next(&p);
    if (cl_pixel_ignored(code)) continue;  // the variation selector after an emoji draws as nothing
    if (!cl_pixel_find(code, &g) && !cl_pixel_find('?', &g)) continue;
    int j = g.flags & CL_PIXEL_JOIN;
    if (columnCount && !(joins && j) && columnCount < (int)sizeof columns) columns[columnCount++] = 0;
    for (uint8_t x = 0; x < g.width && columnCount < (int)sizeof columns; x++) columns[columnCount++] = cl_pixel_column(&g, x);
    joins = j;
  }
}

void setup() {
  matrix.begin();
  layOut(MESSAGE);
}

void loop() {
  // Start off the right edge, move one column at a time, and leave a screen's width of dark before repeating.
  for (int offset = -WIDTH; offset < columnCount; offset++) {
    for (int x = 0; x < WIDTH; x++) {
      int c = offset + x;
      uint8_t bits = (c >= 0 && c < columnCount) ? columns[c] : 0;
      for (int y = 0; y < HEIGHT; y++) frame[y][x] = bits >> y & 1;  // bit 0 is the top row
    }
    matrix.renderBitmap(frame, HEIGHT, WIDTH);
    delay(80);
  }
}
