#include <assert.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    int nums[4] = {10, 20, 30, 40};
    assert(sizeof(nums) / sizeof(nums[0]) == 4);
    assert(nums[0] == 10 && nums[3] == 40);

    char word[] = "C17";
    assert(strlen(word) == 3);
    assert(sizeof(word) == 4);
    assert(word[3] == '\0');

    assert(strcmp(word, "C17") == 0);
    assert(strcmp("abc", "abd") < 0);

    /* snprintf는 버퍼 크기를 넘지 않게 쓰고 널 문자로 종료한다 */
    char out[12];
    int written = snprintf(out, sizeof(out), "%s-ok", word);
    assert(written == 6);
    assert(strcmp(out, "C17-ok") == 0);
    assert(out[6] == '\0');

    printf("ok\n");
    return 0;
}
