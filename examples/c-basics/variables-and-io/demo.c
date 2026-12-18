#include <stdio.h>

int main(void) {
    int count = 0;
    double unit_price = 0.0;
    char grade = '?';

    printf("수량, 단가, 등급을 입력하세요: ");
    if (scanf("%d %lf %c", &count, &unit_price, &grade) != 3) {
        printf("입력을 모두 읽지 못했습니다.\n");
        return 1;
    }

    double total = count * unit_price;
    printf("수량: %d개\n", count);
    printf("단가: %.2f원\n", unit_price);
    printf("합계: %.2f원\n", total);
    printf("등급: %c\n", grade);
    return 0;
}
