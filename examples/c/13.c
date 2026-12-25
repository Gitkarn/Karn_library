#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef void *(*Resize)(void *, size_t);

static void *decline(void *buffer, size_t bytes) {
    (void)buffer;
    (void)bytes;
    return NULL;
}

static bool grow(int **buffer, size_t count, Resize resize) {
    if (resize == NULL || count == 0 || count > SIZE_MAX / sizeof **buffer) {
        return false;
    }

    int *next = resize(*buffer, count * sizeof *next);
    if (next == NULL) {
        return false;
    }
    *buffer = next;
    return true;
}

int main(void) {
    int *buffer = malloc(sizeof *buffer);
    if (buffer == NULL) {
        return EXIT_FAILURE;
    }
    buffer[0] = 7;

    void *(*resize)(void *, size_t) = decline;
    bool grown = grow(&buffer, 2, resize);
    printf("decline: %s first=%d\n", grown ? "ok" : "rejected", buffer[0]);

    resize = &realloc;
    if (!grow(&buffer, 2, resize)) {
        free(buffer);
        return EXIT_FAILURE;
    }
    buffer[1] = 9;
    printf("realloc: ok first=%d second=%d\n", buffer[0], buffer[1]);
    free(buffer);
    return EXIT_SUCCESS;
}
