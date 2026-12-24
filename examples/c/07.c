#include <stddef.h>
#include <stdio.h>

static void select_score(int **out, int *score) {
    if (out != NULL) {
        *out = score;
    }
}

/* context must be NULL or point to a live int object. */
static void print_score(const void *context) {
    if (context != NULL) {
        const int *score = context;
        printf("context: %d\n", *score);
    }
}

int main(void) {
    int scores[] = {4, 5};
    const int *view = scores;
    int *const fixed = scores;

    *fixed = 6;
    printf("first: %d\n", *view);
    view += 1;
    printf("second: %d\n", *view);

    int *selected = NULL;
    select_score(&selected, &scores[1]);
    printf("selected: %d\n", *selected);

    void *context = selected;
    print_score(context);
    print_score(NULL);

    select_score(NULL, selected);
    select_score(&selected, NULL);
    printf("cleared: %s\n", selected == NULL ? "yes" : "no");
    return 0;
}
