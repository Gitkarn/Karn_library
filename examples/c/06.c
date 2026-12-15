#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int a[]={1,2,3}; printf("%zu\n",sizeof a/sizeof a[0]);
    return 0;
}
