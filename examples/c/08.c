#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    char s[]="CPU"; printf("%zu %zu\n",strlen(s),sizeof s);
    return 0;
}
