#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    struct S {char c; int x;}; struct S s={'a',3}; printf("%zu %d\n",sizeof s,s.x);
    return 0;
}
