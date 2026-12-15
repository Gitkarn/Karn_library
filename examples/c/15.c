#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    unsigned x=5u; x|=1u<<3; printf("%u\n",x);
    return 0;
}
