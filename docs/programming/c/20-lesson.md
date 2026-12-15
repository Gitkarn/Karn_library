# 20. 성능 측정

## 학습 목표

성능 측정의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

측정 대상과 단위를 정의하고 워밍업, 반복, 분산을 기록한다. clock은 CPU 시간이며 벽시계와 다르다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    clock_t a=clock(); volatile unsigned s=0; for(unsigned i=0;i<10000;i++) s+=i; clock_t b=clock(); if(a!=(clock_t)-1 && b!=(clock_t)-1) printf("%f\n",(double)(b-a)/CLOCKS_PER_SEC);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/20.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

주파수, 스케줄링, 캐시 상태가 측정에 영향을 준다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 한 번의 측정으로 결론을 내려도 되나?

**해설:** 아니다. 반복 및 환경 통제가 필요하다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
