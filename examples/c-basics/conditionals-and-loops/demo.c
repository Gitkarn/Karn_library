#include <stdio.h>

int main(void) {
    /* 1. if / else if / else */
    int score = 84;
    char grade = 'F';
    if (score >= 90) {
        grade = 'A';
    } else if (score >= 80) {
        grade = 'B';
    } else if (score >= 70) {
        grade = 'C';
    } else {
        grade = 'F';
    }
    printf("점수: %d -> 등급: %c\n", score, grade);

    /* 2. switch와 break */
    switch (grade) {
        case 'A':
            printf("평가: 우수\n");
            break;
        case 'B':
            printf("평가: 양호\n");
            break;
        case 'C':
            printf("평가: 보통\n");
            break;
        default:
            printf("평가: 재도전\n");
            break;
    }

    /* 3. for, continue, break: 1~10 중 짝수만 더하되 합이 12를 넘으면 중단 */
    int sum = 0;
    for (int i = 1; i <= 10; i++) {
        if (i % 2 != 0) {
            continue;
        }
        sum += i;
        if (sum > 12) {
            break;
        }
    }
    printf("짝수 누적합: %d\n", sum);

    /* 4. do-while: 0도 최소 1회 실행되어 자릿수 1을 얻는다 */
    int n = 0;
    int digits = 0;
    do {
        digits++;
        n /= 10;
    } while (n > 0);
    printf("0의 자릿수: %d\n", digits);

    return 0;
}
