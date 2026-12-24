#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int x;
    int y;
} Point;

typedef struct {
    Point *items;
    size_t capacity;
} PointArray;

static bool start_array(PointArray *array, size_t count) {
    if (count == 0 || count > SIZE_MAX / sizeof *array->items) {
        return false;
    }

    Point *items = calloc(count, sizeof *items);
    if (items == NULL) {
        return false;
    }

    *array = (PointArray){items, count};
    return true;
}

static bool reserve(PointArray *array, size_t count,
                    void *(*resize)(void *, size_t)) {
    if (count == 0 || count > SIZE_MAX / sizeof *array->items) {
        return false;
    }
    if (count <= array->capacity) {
        return true;
    }

    Point *items = resize(array->items, count * sizeof *items);
    if (items == NULL) {
        return false;
    }

    array->items = items;
    array->capacity = count;
    return true;
}

static void *reject_resize(void *items, size_t bytes) {
    (void)items;
    (void)bytes;
    return NULL;
}

static bool demonstrate_growth(PointArray *array) {
    printf("calloc: (%d,%d) (%d,%d)\n",
           array->items[0].x, array->items[0].y,
           array->items[1].x, array->items[1].y);
    array->items[0] = (Point){7, 9};

    if (reserve(array, SIZE_MAX, realloc)) {
        return false;
    }
    puts("oversized realloc request rejected");

    Point *original = array->items;
    if (reserve(array, 4, reject_resize) ||
        array->items != original || array->capacity != 2) {
        return false;
    }
    printf("resize failure: capacity=%zu first=(%d,%d)\n",
           array->capacity, array->items[0].x, array->items[0].y);

    if (!reserve(array, 4, realloc)) {
        return false;
    }
    array->items[2] = (Point){11, 13};
    printf("grown: capacity=%zu first=(%d,%d) new=(%d,%d)\n",
           array->capacity, array->items[0].x, array->items[0].y,
           array->items[2].x, array->items[2].y);
    return true;
}

int main(void) {
    PointArray array = {0};
    if (start_array(&array, SIZE_MAX)) {
        free(array.items);
        return EXIT_FAILURE;
    }
    puts("oversized calloc request rejected");

    if (!start_array(&array, 2)) {
        fputs("initial allocation failed\n", stderr);
        return EXIT_FAILURE;
    }

    bool ok = demonstrate_growth(&array);
    free(array.items);
    if (!ok) {
        fputs("growth check failed\n", stderr);
        return EXIT_FAILURE;
    }
    return EXIT_SUCCESS;
}
