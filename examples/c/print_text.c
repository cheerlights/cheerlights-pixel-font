// Print a line of UTF-8 text from standard input in CheerLights Pixel, one terminal row per pixel row.
//
//   cc -I ../../dist/c print_text.c -o print_text
//   echo "Hi ♥" | ./print_text
//
// The same loop drives an LED matrix: replace putchar() with your display's set-pixel call.
#include <stdio.h>
#include <string.h>

#include "cheerlights_pixel.h"

int main(void) {
  char text[256];
  if (!fgets(text, sizeof text, stdin)) return 1;
  text[strcspn(text, "\r\n")] = 0;

  // Lay the text out once as columns: one byte per column, bit 0 the top row.
  uint8_t columns[256 * (CL_PIXEL_MAX_WIDTH + 1)];
  size_t count = 0;
  int joins = 0;
  for (const char* p = text; *p;) {
    cl_pixel_glyph g;
    uint32_t code = cl_pixel_next(&p);
    if (cl_pixel_ignored(code)) continue;  // the variation selector after an emoji draws as nothing
    if (!cl_pixel_find(code, &g) && !cl_pixel_find('?', &g)) continue;
    int j = g.flags & CL_PIXEL_JOIN;
    if (count && !(joins && j)) columns[count++] = 0;  // one dark column between glyphs
    for (uint8_t x = 0; x < g.width; x++) columns[count++] = cl_pixel_column(&g, x);
    joins = j;
  }

  for (int y = 0; y < CL_PIXEL_ROWS; y++) {
    for (size_t x = 0; x < count; x++) putchar(columns[x] >> y & 1 ? '#' : ' ');
    putchar('\n');
  }
  return 0;
}
