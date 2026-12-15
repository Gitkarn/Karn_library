# 02. 연산자와 변환

## 학습 목표

연산자와 변환의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

정수 승격 후 usual arithmetic conversions가 적용된다. signed overflow는 정의되지 않은 동작이고 unsigned 연산은 모듈러 연산이다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    unsigned x=0; printf("%u\n",x-1u);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/02.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

정수 나눗셈은 부동소수점 나눗셈과 다른 명령 및 비용을 가질 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** -1과 1u를 비교하면?

**해설:** 일반적인 동일 rank int/unsigned에서는 -1이 unsigned로 변환되어 더 크다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
