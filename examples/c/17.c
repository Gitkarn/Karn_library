#include <stdio.h>
#include "linking/adjust.h"

#ifndef LESSON17_SPLIT
/* The example runner builds each numbered source as one translation unit. */
#include "linking/adjust.c"
#endif

int main(void) {
    unsigned input = 7u;
    printf("input=%u adjusted=%u\n", input, adjust(input));
    return 0;
}
