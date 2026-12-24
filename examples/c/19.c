#include <stdbool.h>
#include <stdio.h>

enum { ROWS = 3, COLS = 4, MODEL_LINE_BYTES = 4 };

static void trace(const unsigned char matrix[ROWS][COLS], bool column_first) {
    unsigned sum = 0;
    size_t changes = 0;
    size_t previous_line = 0;

    printf("%s:", column_first ? "column" : "row");
    for (size_t step = 0; step < ROWS * COLS; ++step) {
        size_t row = column_first ? step % ROWS : step / COLS;
        size_t col = column_first ? step / ROWS : step % COLS;
        size_t offset = (row * COLS + col) * sizeof matrix[0][0];
        size_t line = offset / MODEL_LINE_BYTES;

        printf(" %zu[L%zu]", offset, line);
        if (step != 0 && line != previous_line) {
            ++changes;
        }
        previous_line = line;
        sum += matrix[row][col];
    }
    printf("\nsum=%u line changes=%zu\n", sum, changes);
}

int main(void) {
    const unsigned char matrix[ROWS][COLS] = {
        {1, 2, 3, 4},
        {5, 6, 7, 8},
        {9, 10, 11, 12}
    };
    trace(matrix, false);
    trace(matrix, true);
    return 0;
}
