#include "byte_stats.h"

int measure_bytes(const uint8_t *bytes, size_t length, struct byte_stats *out)
{
    if (out == NULL || length > UINT32_MAX || (bytes == NULL && length != 0)) {
        return 1;
    }
    struct byte_stats stats = {0, 0};
    for (size_t i = 0; i < length; ++i) {
        stats.total += bytes[i];
        stats.nonzero += bytes[i] != 0;
    }
    *out = stats;
    return 0;
}
