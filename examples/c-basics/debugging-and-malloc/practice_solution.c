#include <stdio.h>
#include <stdlib.h>

static int *make_range(size_t n) {
    if (n == 0) {
        return NULL;
    }
    int *arr = malloc(n * sizeof(*arr));
    if (arr == NULL) {
        return NULL;
    }
    for (size_t i = 0; i < n; i++) {
        arr[i] = (int)(i + 1);
    }
    return arr;
}

int main(void) {
    size_t n = 4;
    int *vals = make_range(n);
    if (vals == NULL) {
        fprintf(stderr, "메모리 할당 실패\n");
        return 1;
    }

    int total = 0;
    for (size_t i = 0; i < n; i++) {
        total += vals[i];
    }
    printf("1..%zu 합계: %d\n", n, total);

    free(vals);
    vals = NULL;
    return 0;
}
