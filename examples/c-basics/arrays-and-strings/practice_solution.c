#include <stdio.h>
#include <string.h>

int main(void) {
    int values[5] = {12, 7, 25, 4, 18};
    size_t count = sizeof(values) / sizeof(values[0]);

    int max_val = values[0];
    for (size_t i = 1; i < count; i++) {
        if (values[i] > max_val) {
            max_val = values[i];
        }
    }
    printf("최댓값: %d\n", max_val);

    char msg[20];
    int written = snprintf(msg, sizeof(msg), "item=%d", max_val);
    if (written >= 0 && (size_t)written < sizeof(msg)) {
        printf("메시지: %s\n", msg);
    }

    return 0;
}
