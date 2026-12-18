#include <stdio.h>
#include <string.h>

int main(void) {
    /* 1. 고정 크기 배열과 원소 개수 계산 */
    int scores[4] = {80, 90, 75, 95};
    size_t count = sizeof(scores) / sizeof(scores[0]);
    int sum = 0;

    for (size_t i = 0; i < count; i++) {
        sum += scores[i];
    }
    printf("점수 개수: %zu, 합계: %d\n", count, sum);

    /* 2. 널 종료 문자열: strlen vs sizeof */
    char greeting[] = "Hello";
    printf("문자열: %s (strlen=%zu, sizeof=%zu)\n",
           greeting, strlen(greeting), sizeof(greeting));

    /* 3. 문자열 내용 비교는 strcmp 사용 */
    if (strcmp(greeting, "Hello") == 0) {
        printf("greeting은 \"Hello\"와 같습니다.\n");
    }

    /* 4. snprintf로 버퍼 크기를 지켜 안전하게 문자열 만들기 */
    char buf[16];
    int written = snprintf(buf, sizeof(buf), "%s, C17!", greeting);
    if (written >= 0 && (size_t)written < sizeof(buf)) {
        printf("버퍼 결과: %s\n", buf);
    }

    return 0;
}
