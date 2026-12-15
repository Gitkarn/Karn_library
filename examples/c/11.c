#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    static int x; printf("%d\n",++x);
    return 0;
}
