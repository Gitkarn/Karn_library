#include <stdio.h>

static void show_counts(void) {
    unsigned automatic = 0;
    static unsigned persistent;

    ++automatic;
    ++persistent;
    printf("automatic=%u static=%u\n", automatic, persistent);
}

int main(void) {
    for (unsigned call = 0; call < 3; ++call) {
        show_counts();
    }
    return 0;
}
