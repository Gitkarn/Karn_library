#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    struct S {char a; int b;}; printf("%zu %zu\n",_Alignof(struct S),offsetof(struct S,b));
    return 0;
}
