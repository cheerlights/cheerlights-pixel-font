// Reads UTF-8 lines from the file named on the command line and prints each line's columns,
// laid out with cheerlights_pixel.h the way the Python package lays them out.
#include <stdio.h>
#include <string.h>

#include "cheerlights_pixel.h"

int main(int argc, char** argv) {
  if (argc != 2) return 2;
  FILE* f = fopen(argv[1], "rb");
  if (!f) return 2;
  char line[512];
  while (fgets(line, sizeof line, f)) {
    line[strcspn(line, "\n")] = 0;
    const char* p = line;
    int first = 1, joins = 0;
    while (*p) {
      cl_pixel_glyph g;
      uint32_t code = cl_pixel_next(&p);
      if (cl_pixel_ignored(code)) continue;
      if (!cl_pixel_find(code, &g) && !cl_pixel_find('?', &g)) continue;
      int j = g.flags & CL_PIXEL_JOIN;
      if (!first && !(joins && j)) printf("0 ");
      for (uint8_t x = 0; x < g.width; x++) printf("%u ", cl_pixel_column(&g, x));
      first = 0;
      joins = j;
    }
    printf("\n");
  }
  fclose(f);
  return 0;
}
