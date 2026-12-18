#include <assert.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    char buf[32];
    int n = snprintf(buf, sizeof(buf), "%d + %d = %d", 2, 3, 2 + 3);

    assert(n == 9);
    assert(strcmp(buf, "2 + 3 = 5") == 0);
    printf("ok\n");
    return 0;
}
