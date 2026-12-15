# 06. 배열

## 학습 목표

배열의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

배열은 동일 타입 객체의 연속 집합이다. 대부분의 표현식에서 첫 요소 포인터로 변환되지만 sizeof에서는 변환되지 않는다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int a[]={1,2,3}; printf("%zu\n",sizeof a/sizeof a[0]);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/06.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

연속 배치는 공간 지역성을 제공한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 함수 매개변수 int a[]에서 sizeof a로 길이를 구할 수 있나?

**해설:** 아니다. 매개변수는 포인터로 조정된다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
