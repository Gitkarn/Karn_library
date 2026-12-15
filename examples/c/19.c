#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int a[4][4]={{0}}; for(int i=0;i<4;i++) for(int j=0;j<4;j++) a[i][j]=i+j; printf("%d\n",a[3][3]);
    return 0;
}
