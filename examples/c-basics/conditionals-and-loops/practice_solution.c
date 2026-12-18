#include <stdio.h>

int main(void) {
    int sum = 0;
    int last = 0;

    for (int i = 1; i <= 10; i++) {
        if (i % 3 == 0) {
            continue;
        }
        sum += i;
        last = i;
        if (sum >= 20) {
            break;
        }
    }

    printf("합계: %d, 마지막 숫자: %d\n", sum, last);
    return 0;
}
