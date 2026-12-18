#include <assert.h>
#include <stdio.h>

static void set_if_valid(int *target, int value) {
    if (target == NULL) {
        return;
    }
    *target = value;
}

int main(void) {
    int x = 10;
    int *p = &x;
    *p = 42;
    assert(x == 42);

    /* NULL 전달 시 역참조하지 않고 안전하게 반환 */
    set_if_valid(NULL, 99);
    set_if_valid(&x, 7);
    assert(x == 7);

    /* 배열과 포인터: 배열은 sizeof에서 붕괴하지 않는다 */
    int arr[4] = {1, 2, 3, 4};
    int *ptr = arr;
    assert(sizeof(arr) == 4 * sizeof(int));
    assert(sizeof(ptr) == sizeof(int *));
    assert(*ptr == 1 && *(ptr + 2) == 3);

    printf("ok\n");
    return 0;
}
