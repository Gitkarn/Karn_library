#include <stdio.h>
int main(void) {
    int x = 10;
    int *p = &x;
    printf("value=%d, size=%zu\n", *p, sizeof x);
    printf("address=%p\n", (void *)p);
    return 0;
}
