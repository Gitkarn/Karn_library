#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    enum State {IDLE,RUN}; enum State s=RUN; printf("%d\n",(int)s);
    return 0;
}
