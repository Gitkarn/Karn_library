#include <assert.h>
#include <stdio.h>

int main(void) {
    /* C에서 0은 거짓, 0이 아닌 정수는 참; 비교·논리 연산 결과는 0 또는 1 */
    assert((5 > 3) == 1);
    assert((5 < 3) == 0);
    assert((!0) == 1);
    assert((!(-2)) == 0);

    /* switch에서 break가 없으면 다음 case로 fall-through한다 */
    int x = 1;
    int hits = 0;
    switch (x) {
        case 1:
            hits += 1;
            /* intentional fall-through */
        case 2:
            hits += 10;
            break;
        default:
            hits += 100;
            break;
    }
    assert(hits == 11);

    /* do-while은 조건이 처음부터 거짓이어도 본문을 1회 실행한다 */
    int runs = 0;
    do {
        runs++;
    } while (0);
    assert(runs == 1);

    /* for + continue + break */
    int sum = 0;
    for (int i = 1; i <= 10; i++) {
        if (i % 3 == 0) {
            continue;
        }
        sum += i;
        if (sum >= 20) {
            break;
        }
    }
    /* 1 + 2 + 4 + 5 + 7 + 8 = 27 */
    assert(sum == 27);

    printf("ok\n");
    return 0;
}
