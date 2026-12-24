#include <stdbool.h>
#include <stdio.h>

enum MessageKind {
    MESSAGE_EMPTY,
    MESSAGE_COUNT,
    MESSAGE_MARKER
};

struct Message {
    enum MessageKind kind;
    union {
        int count;
        const char *marker;
    } data;
};

static struct Message make_count(int value) {
    return (struct Message){.kind = MESSAGE_COUNT, .data.count = value};
}

static struct Message make_marker(const char *value) {
    return (struct Message){.kind = MESSAGE_MARKER, .data.marker = value};
}

static bool read_count(const struct Message *message, int *result) {
    if (message->kind != MESSAGE_COUNT) {
        return false;
    }
    *result = message->data.count;
    return true;
}

static void show_message(const struct Message *message) {
    switch (message->kind) {
    case MESSAGE_COUNT:
        printf("count: %d\n", message->data.count);
        break;
    case MESSAGE_MARKER:
        printf("marker: %s\n", message->data.marker);
        break;
    case MESSAGE_EMPTY:
        puts("empty");
        break;
    }
}

int main(void) {
    struct Message message = make_count(12);
    int result = -1;
    show_message(&message);

    bool accepted = read_count(&message, &result);
    printf("read count: %s, result=%d\n", accepted ? "ok" : "rejected", result);

    message = make_marker("R");
    show_message(&message);
    accepted = read_count(&message, &result);
    printf("read count: %s, result=%d\n", accepted ? "ok" : "rejected", result);

    const struct Message empty = {.kind = MESSAGE_EMPTY};
    show_message(&empty);
    return 0;
}
