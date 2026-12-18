#include <assert.h>
#include <stdio.h>
#include "calc.h"

static void add_ten(int x) {
    x += 10;
    (void)x;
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

int main(void) {
    /* 값 전달: 인자의 복사본만 바뀌고 호출 쪽 변수는 그대로 */
    int v = 5;
    add_ten(v);
    assert(v == 5);

    /* 헤더에 선언된 함수 동작 확인 */
    assert(clamp(-3, 0, 10) == 0);
    assert(clamp(7, 0, 10) == 7);
    assert(clamp(42, 0, 10) == 10);
    assert(celsius_to_fahrenheit(0.0) == 32.0);
    assert(celsius_to_fahrenheit(100.0) == 212.0);

    printf("ok\n");
    return 0;
}
