#include <stdbool.h>
#include <stdio.h>

static int capped_value(int value, int maximum);
static bool cap_at(int *target, int maximum);

int main(void) {
    int score = 9;
    const int maximum = 6;

    printf("initial: score=%d max=%d\n", score, maximum);

    int result = capped_value(score, maximum);
    printf("by value: return=%d score=%d\n", result, score);

    bool accepted = cap_at(&score, maximum);
    printf("by pointer: status=%s score=%d\n", accepted ? "ok" : "rejected", score);

    accepted = cap_at(NULL, maximum);
    printf("null pointer: status=%s score=%d\n", accepted ? "ok" : "rejected", score);
    return 0;
}

static int capped_value(int value, int maximum) {
    if (value > maximum) {
        value = maximum;
    }
    return value;
}

static bool cap_at(int *target, int maximum) {
    if (target == NULL) {
        return false;
    }
    *target = capped_value(*target, maximum);
    return true;
}
