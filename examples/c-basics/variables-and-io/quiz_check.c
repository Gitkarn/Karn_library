#include <assert.h>
#include <stdio.h>

int main(void) {
    /* 정수 나눗셈과 실수 나눗셈 */
    assert(7 / 2 == 3);
    assert(7.0 / 2 == 3.5);

    /* C 표준이 보장하는 숫자 문자의 연속성 */
    assert('3' - '0' == 3);

    /* "%c"는 앞 공백을 건너뛰지 않고, " %c"는 공백·줄바꿈을 건너뛴다 */
    int n = 0;
    char c1 = '\0';
    char c2 = '\0';
    assert(sscanf("42\nA", "%d%c", &n, &c1) == 2);
    assert(n == 42 && c1 == '\n');
    assert(sscanf("42\nA", "%d %c", &n, &c2) == 2);
    assert(n == 42 && c2 == 'A');

    /* scanf 반환값은 성공적으로 변환·대입한 항목 수 */
    int x = 0;
    assert(sscanf("abc", "%d", &x) == 0);

    printf("ok\n");
    return 0;
}
