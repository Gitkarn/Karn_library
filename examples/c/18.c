#include <limits.h>
#include <stdbool.h>
#include <stdio.h>

static bool checked_add(int left, int right, int *result) {
    if ((right > 0 && left > INT_MAX - right) ||
        (right < 0 && left < INT_MIN - right)) {
        return false;
    }
    *result = left + right;
    return true;
}

static bool checked_read(const int *items, size_t count, size_t index, int *result) {
    if (index >= count) {
        return false;
    }
    *result = items[index];
    return true;
}

static void show_add_boundary(const char *label, int left, int right, int expected) {
    int result = 0;
    if (checked_add(left, right, &result) && result == expected) {
        printf("add: %s\n", label);
    } else {
        puts("add: unexpected result");
    }
}

static void show_add_rejection(int left, int right) {
    int result = 7;
    if (!checked_add(left, right, &result) && result == 7) {
        printf("add: rejected, result=%d\n", result);
    } else {
        puts("add: unexpected result");
    }
}

static void show_read(const int *items, size_t count, size_t index) {
    int result = 7;
    bool accepted = checked_read(items, count, index, &result);
    printf("read[%zu]: %s, result=%d\n", index,
           accepted ? "ok" : "rejected", result);
}

int main(void) {
    const int items[] = {4, 8};
    const size_t count = sizeof items / sizeof items[0];

    show_add_boundary("INT_MAX", INT_MAX - 1, 1, INT_MAX);
    show_add_rejection(INT_MAX, 1);
    show_add_boundary("INT_MIN", INT_MIN + 1, -1, INT_MIN);
    show_add_rejection(INT_MIN, -1);

    show_read(items, count, 0);
    show_read(items, count, count - 1);
    show_read(items, count, count);
    return 0;
}
