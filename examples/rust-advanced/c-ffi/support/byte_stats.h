#ifndef BYTE_STATS_H
#define BYTE_STATS_H

#include <stddef.h>
#include <stdint.h>

struct byte_stats {
    uint64_t total;
    uint32_t nonzero;
};

/* Reject NULL out, length > UINT32_MAX, or NULL bytes with positive length
 * before access. Otherwise borrow length readable bytes and write to a
 * separate writable out, retaining neither pointer after the call.
 * Return 0 on success or 1 on rejection, leaving out unchanged on rejection.
 */
int measure_bytes(const uint8_t *bytes, size_t length, struct byte_stats *out);

#endif
