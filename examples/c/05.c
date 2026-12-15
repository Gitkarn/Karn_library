#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int x=3; int *p=&x; *p=4; printf("%d\n",x);
    return 0;
}
