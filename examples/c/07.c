#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int a[]={4,5}; int *p=a; printf("%d\n",*(p+1));
    return 0;
}
