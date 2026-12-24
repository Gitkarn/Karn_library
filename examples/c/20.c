#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(void) {
    const unsigned iterations = 10000u;
    volatile unsigned sum = 0;
    const clock_t start = clock();
    if (start == (clock_t)-1) {
        return EXIT_FAILURE;
    }
    for (unsigned i = 0; i < iterations; ++i) {
        sum += i;
    }

    const clock_t end = clock();
    if (end == (clock_t)-1 || end < start) {
        return EXIT_FAILURE;
    }
    const double seconds = ((double)end - (double)start) / CLOCKS_PER_SEC;
    printf("%f\n", seconds);
    return EXIT_SUCCESS;
}
