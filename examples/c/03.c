#include <stdbool.h>
#include <stdio.h>

enum Action {
    CHECK,
    FORCE,
    CANCEL
};

enum { SLOT_COUNT = 3 };

static bool is_open(const bool slots[SLOT_COUNT], int index) {
    printf(" inspect=%d", index);
    return slots[index];
}

static void show_request(enum Action action, int index) {
    const bool slots[SLOT_COUNT] = {false, true, true};
    switch (action) {
    case CANCEL:
        puts("cancelled");
        return;
    case CHECK:
    case FORCE:
        printf("%s slot=%d", action == FORCE ? "force" : "check", index);
        break;
    default:
        puts("unknown action");
        return;
    }

    if (action == FORCE || (index >= 0 && index < SLOT_COUNT && is_open(slots, index))) {
        puts(" -> allow");
    } else {
        puts(" -> deny");
    }
}

int main(void) {
    show_request(CHECK, -1);
    show_request(CHECK, 0);
    show_request(CHECK, 1);
    show_request(CHECK, SLOT_COUNT);
    show_request(FORCE, SLOT_COUNT);
    show_request(CANCEL, 1);
    return 0;
}
