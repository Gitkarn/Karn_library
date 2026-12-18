#include <stdio.h>
#include "calc.h"

void try_double(int x);

int main(void) {
    /* 1. 헤더(calc.h)에 선언된 함수 호출 */
    printf("clamp(120, 0, 100) = %d\n", clamp(120, 0, 100));
    printf("clamp(-5, 0, 100) = %d\n", clamp(-5, 0, 100));
    printf("25.0C = %.1fF\n", celsius_to_fahrenheit(25.0));

    /* 2. 값 전달(pass-by-value): 호출 쪽 변수는 바뀌지 않는다 */
    int n = 10;
    try_double(n);
    printf("호출 후 n = %d\n", n);
    return 0;
}

int clamp(int value, int min_val, int max_val) {
    if (value < min_val) {
        return min_val;
    }
    if (value > max_val) {
        return max_val;
    }
    return value;
}

double celsius_to_fahrenheit(double c) {
    return c * 9.0 / 5.0 + 32.0;
}

void try_double(int x) {
    x = x * 2;
    printf("함수 안 x = %d\n", x);
}
