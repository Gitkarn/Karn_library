#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    clock_t a=clock(); volatile unsigned s=0; for(unsigned i=0;i<10000;i++) s+=i; clock_t b=clock(); if(a!=(clock_t)-1 && b!=(clock_t)-1) printf("%f\n",(double)(b-a)/CLOCKS_PER_SEC);
    return 0;
}
