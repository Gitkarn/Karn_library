#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>

struct Item {
    unsigned char code;
    unsigned count;
};

static bool same_value(const struct Item *left, const struct Item *right) {
    return left->code == right->code && left->count == right->count;
}

int main(void) {
    const struct Item first = {.code = 7, .count = 12u};
    struct Item second = {.code = 7, .count = 12u};

    printf("first offset zero: %d\n", offsetof(struct Item, code) == 0);
    printf("array stride aligned: %d\n", sizeof(struct Item) % _Alignof(struct Item) == 0);
    printf("equal fields: %d\n", same_value(&first, &second));

    second.count = 13u;
    printf("after count change: %d\n", same_value(&first, &second));
    return 0;
}
