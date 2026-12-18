#include <stdio.h>

static void add_bonus(int *score, int bonus) {
    if (score == NULL) {
        return;
    }
    *score += bonus;
}

static void min_max(int a, int b, int *out_min, int *out_max) {
    if (out_min == NULL || out_max == NULL) {
        return;
    }
    if (a <= b) {
        *out_min = a;
        *out_max = b;
    } else {
        *out_min = b;
        *out_max = a;
    }
}

int main(void) {
    int score = 70;
    int lo = 0;
    int hi = 0;

    add_bonus(&score, 15);
    min_max(18, 9, &lo, &hi);

    printf("점수: %d\n", score);
    printf("최소: %d, 최대: %d\n", lo, hi);
    return 0;
}
