#include <stdio.h>
#include <string.h>

int main(void) {
    int values[5] = {12, 7, 25, 4, 18};
    size_t count = sizeof(values) / sizeof(values[0]);
    (void)count;

    /* TODO 1: 반복문으로 values의 최댓값을 찾아 "최댓값: 25" 형태로 출력하세요. */

    /* TODO 2: char msg[20]; 에 snprintf로 "item=25"를 쓰고 "메시지: item=25"를 출력하세요. */

    return 0;
}
