#include <stdio.h>

static unsigned sum_one(const unsigned values[], size_t length) {
    unsigned sum = 0;
    for (size_t i = 0; i < length; ++i) {
        sum += values[i];
    }
    return sum;
}

static unsigned sum_two(const unsigned values[], size_t length) {
    unsigned first = 0;
    unsigned second = 0;
    size_t i = 0;

    while (length - i >= 2) {
        first += values[i];
        second += values[i + 1];
        i += 2;
    }
    if (i < length) {
        first += values[i];
    }
    return first + second;
}

static void compare(const unsigned values[], size_t length) {
    printf("length=%zu one=%u two=%u\n",
           length, sum_one(values, length), sum_two(values, length));
}

int main(void) {
    const unsigned values[] = {2u, 4u, 6u, 8u, 10u};
    const size_t length = sizeof values / sizeof values[0];
    compare(values, length - 1);
    compare(values, length);
    compare(NULL, 0);
    return 0;
}
