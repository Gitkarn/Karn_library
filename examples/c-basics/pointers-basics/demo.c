#include <stdio.h>

static void swap_ints(int *a, int *b) {
    if (a == NULL || b == NULL) {
        return;
    }
    int temp = *a;
    *a = *b;
    *b = temp;
}

int main(void) {
    /* 1. 주소 연산자(&)와 역참조(*) */
    int x = 10;
    int *p = &x;
    *p = 25;
    printf("x=%d, *p=%d\n", x, *p);

    /* 2. NULL 초기화와 역참조 전 검사 */
    int *maybe = NULL;
    if (maybe == NULL) {
        printf("maybe는 아직 유효한 대상을 가리키지 않습니다.\n");
    }

    /* 3. 함수에 주소를 넘겨 호출 쪽 변수 두 개를 맞바꾸기 */
    int left = 3;
    int right = 9;
    swap_ints(&left, &right);
    printf("swap 후: left=%d, right=%d\n", left, right);

    /* 4. 배열 이름의 포인터 붕괴와 sizeof 차이 */
    int nums[3] = {100, 200, 300};
    int *first = nums;
    printf("첫 원소=%d, 둘째 원소=%d\n", *first, *(first + 1));
    printf("배열 원소 수=%zu\n", sizeof(nums) / sizeof(nums[0]));

    return 0;
}
