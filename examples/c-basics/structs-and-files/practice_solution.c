#include <stdio.h>

typedef struct {
    char title[32];
    int pages;
} Book;

static int save_book(const char *path, const Book *b) {
    if (path == NULL || b == NULL || b->pages <= 0) {
        return -1;
    }
    FILE *fp = fopen(path, "w");
    if (fp == NULL) {
        return -1;
    }
    int written = fprintf(fp, "%s (%dp)\n", b->title, b->pages);
    if (fclose(fp) != 0 || written < 0) {
        return -1;
    }
    return 0;
}

int main(void) {
    const char *path = "/tmp/c_basics_06_practice.txt";
    Book book = {.title = "C Basics", .pages = 180};

    if (save_book(path, &book) != 0) {
        perror("save_book failed");
        remove(path);
        return 1;
    }

    FILE *fp = fopen(path, "r");
    if (fp == NULL) {
        perror("fopen(r) failed");
        remove(path);
        return 1;
    }
    char line[64];
    if (fgets(line, (int)sizeof(line), fp) != NULL) {
        printf("%s", line);
    }
    fclose(fp);
    remove(path);
    return 0;
}
