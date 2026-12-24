#include <stdio.h>

#define RAW_DOUBLE(x) x + x
#define DOUBLE(x) ((x) + (x))

static unsigned sample_calls;

static unsigned sample(void) {
    ++sample_calls;
    return 3u;
}

static inline unsigned doubled(unsigned value) {
    return value + value;
}

int main(void) {
    printf("raw: %u\n", 2u * RAW_DOUBLE(1u + 2u));
    printf("grouped: %u\n", 2u * DOUBLE(1u + 2u));

    sample_calls = 0;
    unsigned macro_result = DOUBLE(sample());
    printf("macro: result=%u calls=%u\n", macro_result, sample_calls);

    sample_calls = 0;
    unsigned function_result = doubled(sample());
    printf("inline: result=%u calls=%u\n", function_result, sample_calls);
    return 0;
}
