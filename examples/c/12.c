#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int *p=malloc(4*sizeof *p); if(!p) return 1; p[0]=7; printf("%d\n",p[0]); free(p);
    return 0;
}
