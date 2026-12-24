#include <limits.h>
#include <stdio.h>

int main(void) {
    const int left = -1;
    const unsigned int right = 1u;
    const unsigned int sample = 65535u;

    const int as_unsigned = (unsigned int)left > right;
    const int as_numbers = left >= 0 && (unsigned int)left > right;
    printf("unsigned comparison: %d\n", as_unsigned);
    printf("numeric comparison: %d\n", as_numbers);
    printf("0u - 1u == UINT_MAX: %d\n", 0u - 1u == UINT_MAX);
    printf("wide product: %lu\n", (unsigned long)sample * sample);
    return 0;
}
