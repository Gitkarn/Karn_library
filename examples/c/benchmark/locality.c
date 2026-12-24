#define _POSIX_C_SOURCE 200809L

#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

enum { SIDE = 1024, SAMPLES = 7 };
static volatile unsigned char matrix[SIDE][SIDE];
static const unsigned long expected_sum = (unsigned long)SIDE * SIDE / 2;

static unsigned long sum_rows(void) {
    unsigned long sum = 0;
    for (size_t row = 0; row < SIDE; ++row) {
        for (size_t col = 0; col < SIDE; ++col) {
            sum += matrix[row][col];
        }
    }
    return sum;
}

static unsigned long sum_columns(void) {
    unsigned long sum = 0;
    for (size_t col = 0; col < SIDE; ++col) {
        for (size_t row = 0; row < SIDE; ++row) {
            sum += matrix[row][col];
        }
    }
    return sum;
}

static struct timespec now(void) {
    struct timespec time;
    if (clock_gettime(CLOCK_MONOTONIC, &time) == -1) {
        perror("clock_gettime");
        exit(EXIT_FAILURE);
    }
    return time;
}

static void check_sum(unsigned long sum) {
    if (sum != expected_sum) {
        fprintf(stderr, "sum: expected %lu, got %lu\n", expected_sum, sum);
        exit(EXIT_FAILURE);
    }
}

static double measure(unsigned long (*sum_matrix)(void)) {
    struct timespec start = now();
    unsigned long sum = sum_matrix();
    struct timespec end = now();
    check_sum(sum);
    return 1000.0 * (double)(end.tv_sec - start.tv_sec) +
           (double)(end.tv_nsec - start.tv_nsec) / 1000000.0;
}

static int compare_ms(const void *left, const void *right) {
    double a = *(const double *)left;
    double b = *(const double *)right;
    return (a > b) - (a < b);
}

static void print_summary(const char *label, double samples[SAMPLES]) {
    qsort(samples, SAMPLES, sizeof samples[0], compare_ms);
    printf("%s (ms): min=%.3f median=%.3f max=%.3f\n",
           label, samples[0], samples[SAMPLES / 2], samples[SAMPLES - 1]);
}

int main(void) {
    for (size_t row = 0; row < SIDE; ++row) {
        for (size_t col = 0; col < SIDE; ++col) {
            matrix[row][col] = (unsigned char)((row + col) % 2);
        }
    }

    check_sum(sum_rows());
    check_sum(sum_columns());

    double rows[SAMPLES];
    double columns[SAMPLES];
    for (size_t i = 0; i < SAMPLES; ++i) {
        if (i % 2 == 0) {
            rows[i] = measure(sum_rows);
            columns[i] = measure(sum_columns);
        } else {
            columns[i] = measure(sum_columns);
            rows[i] = measure(sum_rows);
        }
    }

    printf("sum=%lu samples=%d\n", expected_sum, SAMPLES);
    print_summary("rows", rows);
    print_summary("columns", columns);
    return EXIT_SUCCESS;
}
