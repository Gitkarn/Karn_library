# 01. 자료형과 변수

## 학습 목표

자료형과 변수의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

타입은 표현 가능한 값과 연산을 규정한다. sizeof는 바이트 수이며 CHAR_BIT는 바이트의 비트 수다. 초기화하지 않은 자동 객체의 값을 읽지 않는다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int x=10; printf("%zu %d\n",sizeof x,x);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/01.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

컴파일러는 주소가 관찰되지 않는 객체를 레지스터에 유지할 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** int 크기가 항상 4인가?

**해설:** 아니다. 구현에 따라 다르며 sizeof로 확인한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
