#include <limits.h>
#include <stdbool.h>
#include <stdio.h>

static bool bit_mask32(int index, unsigned long *mask) {
    if (index < 0 || index >= 32) {
        return false;
    }
    *mask = 1UL << index;
    return true;
}

static void show_mask(int index) {
    unsigned long mask;
    if (bit_mask32(index, &mask)) {
        printf("bit %d: 0x%08lX\n", index, mask);
    } else {
        printf("bit %d: rejected\n", index);
    }
}

int main(void) {
    const unsigned int value = 0xA5u;
    const unsigned int bit3 = 1u << 3;

    printf("start: 0x%02X\n", value);
    printf("set bit 3: 0x%02X\n", value | bit3);
    printf("clear bit 2: 0x%02X\n", value & ~(1u << 2));
    printf("toggle bit 0: 0x%02X\n", value ^ 1u);
    printf("high nibble: 0x%X\n", (value >> 4) & 0xFu);

    show_mask(-1);
    show_mask(0);
    show_mask(31);
    show_mask(32);
    const unsigned int mask = 1u << 2;
#if ULONG_MAX > UINT_MAX
    const unsigned long upper_bit = (unsigned long)UINT_MAX + 1UL;
#else
    const unsigned long upper_bit = 1UL << 8;
#endif
    const unsigned long x = upper_bit | mask;
    const unsigned long cleared = x & ~(unsigned long)mask;
    printf("wide clear preserved upper bit: %s\n", cleared == upper_bit ? "yes" : "no");
    return 0;
}
