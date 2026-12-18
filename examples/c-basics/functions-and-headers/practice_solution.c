#include <stdio.h>

int max_of_two(int a, int b);
int is_even(int n);

int main(void) {
    printf("최댓값: %d\n", max_of_two(7, 12));
    printf("12 짝수 여부: %d\n", is_even(12));
    printf("7 짝수 여부: %d\n", is_even(7));
    return 0;
}

int max_of_two(int a, int b) {
    return (a > b) ? a : b;
}

int is_even(int n) {
    return (n % 2 == 0) ? 1 : 0;
}
