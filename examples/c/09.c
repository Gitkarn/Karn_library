#include <stdbool.h>
#include <stdio.h>

struct Stock {
    const char *name;
    unsigned count;
    unsigned limit;
};

static bool add_one(struct Stock *stock) {
    if (stock->count >= stock->limit) {
        return false;
    }
    ++stock->count;
    return true;
}

static void show(const char *label, const struct Stock *stock) {
    printf("%s: %s count=%u limit=%u\n", label, stock->name, stock->count, stock->limit);
}

int main(void) {
    struct Stock original = {.name = "bolts", .count = 2u, .limit = 3u};
    struct Stock copy = original;

    copy.name = "spare";
    bool added = add_one(&copy);
    printf("first add: %s\n", added ? "ok" : "full");
    added = add_one(&copy);
    printf("second add: %s\n", added ? "ok" : "full");

    show("original", &original);
    show("copy", &copy);
    return 0;
}
