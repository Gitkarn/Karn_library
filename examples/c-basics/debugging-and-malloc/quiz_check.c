#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    size_t n = 3;
    int *buf = malloc(n * sizeof(*buf));
    assert(buf != NULL);

    buf[0] = 2;
    buf[1] = 4;
    buf[2] = 6;
    assert(buf[0] + buf[1] + buf[2] == 12);

    free(buf);
    buf = NULL;
    /* free(NULL)은 C 표준에서 안전한 no-op */
    free(buf);

    printf("ok\n");
    return 0;
}
