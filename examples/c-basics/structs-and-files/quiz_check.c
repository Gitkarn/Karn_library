#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef struct {
    int x;
    int y;
} Point;

int main(void) {
    Point p = {.x = 3, .y = 4};
    Point *ptr = &p;
    assert(p.x == 3 && ptr->y == 4);
    ptr->x = 10;
    assert(p.x == 10);

    const char *path = "/tmp/c_basics_06_quiz.txt";
    FILE *out = fopen(path, "w");
    assert(out != NULL);
    fprintf(out, "hello\n");
    assert(fclose(out) == 0);

    FILE *in = fopen(path, "r");
    assert(in != NULL);
    char buf[16];
    assert(fgets(buf, (int)sizeof(buf), in) != NULL);
    assert(strcmp(buf, "hello\n") == 0);
    assert(fclose(in) == 0);
    remove(path);

    printf("ok\n");
    return 0;
}
