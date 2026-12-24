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
    return 0;
}
