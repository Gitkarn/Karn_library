#include <stdio.h>
#include <stdlib.h>

static int sum_array(const int *arr, size_t n) {
    if (arr == NULL) {
        return 0;
    }
    int total = 0;
    for (size_t i = 0; i < n; i++) {
        total += arr[i];
    }
    return total;
}

int main(void) {
    size_t count = 5;
    if (count == 0) {
        printf("할당할 원소가 없습니다.\n");
        return 0;
    }

    /* 1. 동적 메모리 할당과 NULL 검사 */
    int *nums = malloc(count * sizeof(*nums));
    if (nums == NULL) {
        fprintf(stderr, "메모리 할당 실패\n");
        return 1;
    }

    /* 2. 할당된 배열에 값 채우기 (인덱스 범위 0..count-1 준수) */
    for (size_t i = 0; i < count; i++) {
        nums[i] = (int)(i + 1) * 10;
    }
    printf("합계: %d\n", sum_array(nums, count));

    /* 3. 해제 후 NULL 대입: 실수 이중 해제 예방 */
    free(nums);
    nums = NULL;

    /* 4. C 표준에서 free(NULL)은 아무 일도 하지 않는 안전한 호출 */
    free(nums);
    printf("해제 완료\n");
    return 0;
}
