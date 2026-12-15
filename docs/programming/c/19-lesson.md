# 19. 캐시와 지역성

## 학습 목표

캐시와 지역성의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

시간 지역성은 재사용, 공간 지역성은 인접 주소 접근이다. 행 우선 배열은 마지막 인덱스가 연속이다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int a[4][4]={{0}}; for(int i=0;i<4;i++) for(int j=0;j<4;j++) a[i][j]=i+j; printf("%d\n",a[3][3]);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/19.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

캐시 라인과 TLB의 효과를 분리해서 측정한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 열 우선 순회가 항상 느린가?

**해설:** 아니다. 크기, 캐시, 최적화에 따라 측정해야 한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
