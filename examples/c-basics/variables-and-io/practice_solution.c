#include <stdio.h>

int main(void) {
    int km = 0;
    double hours = 0.0;
    char mode = '?';

    if (scanf("%d %lf %c", &km, &hours, &mode) != 3) {
        printf("입력 형식 오류\n");
        return 1;
    }

    double speed = km / hours;
    printf("거리: %dkm, 시간: %.1fh, 수단: %c\n", km, hours, mode);
    printf("평균 속력: %.2fkm/h\n", speed);
    return 0;
}
