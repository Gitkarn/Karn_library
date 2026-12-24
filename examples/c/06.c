#include <stdbool.h>
#include <stdio.h>

static bool read_at(const int values[], size_t length, size_t index, int *result) {
    if (index >= length) {
        return false;
    }
    *result = values[index];
    return true;
}

static void show_read(const int values[], size_t length, size_t index) {
    int result = -1;
    bool found = read_at(values, length, index, &result);
    printf("index=%zu: %s value=%d\n", index, found ? "ok" : "rejected", result);
}

int main(void) {
    const int values[] = {10, 20, 30};
    const size_t length = sizeof values / sizeof values[0];

    printf("length=%zu\n", length);
    show_read(values, length, 0);
    show_read(values, length, length - 1);
    show_read(values, length, length);
    return 0;
}
