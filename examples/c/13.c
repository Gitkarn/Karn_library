#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int (*f)(const char *)=puts; f("callback");
    return 0;
}
