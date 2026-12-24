#include <limits.h>
#include <stdio.h>

int main(void) {
    int change = -3;
    unsigned int count = 12u;
    unsigned long total = 3000000000UL;
    unsigned char marker = 255;

    printf("change=%d count=%u\n", change, count);
    printf("total=%lu marker=%u\n", total, (unsigned int)marker);
    printf("marker bytes=%zu CHAR_BIT>=8: %d\n", sizeof marker, CHAR_BIT >= 8);
    return 0;
}
