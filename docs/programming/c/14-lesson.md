# 14. 전처리기

## 학습 목표

전처리기의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

매크로는 토큰 치환이다. 인자와 전체 식에 괄호를 붙여도 중복 평가 문제는 남는다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    printf("%d\n",(3+1)*(3+1));
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/14.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

전처리 결과는 컴파일 전에 결정된다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** SQUARE(i++)가 위험한 이유는?

**해설:** 인자가 두 번 평가되고 수정이 순서 없이 발생할 수 있다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 전처리기와 번역 단계

매크로는 타입을 이해하지 않는 전처리 토큰 치환이다. 괄호는 우선순위 문제를 줄이지만 중복 평가를 막지 못한다. 조건부 컴파일은 번역 대상 자체를 변경한다. 헤더 가드는 중복 포함을 막는다.

### 동작 모델

```mermaid
flowchart LR
    N0["전처리 토큰"]
    N1["매크로 확장"]
    N2["파싱"]
    N3["코드 생성"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```c
#define SQUARE(x) ((x)*(x))
unsigned square(unsigned x){return SQUARE(x);}
```

lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다. main 없이 -S를 사용한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
mul w0,w0,w0
ret
```

### CPU 실행 및 성능 분석

매크로는 런타임 비용을 직접 갖지 않는다. static inline 함수도 동일한 기계어로 최적화될 수 있으며 타입 검사와 단일 인자 평가를 제공한다.

### 난이도별 실습 및 해설

**초급:** SQUARE(i++)의 문제는?

해설: 동일 객체의 순서 없는 수정으로 UB가 발생할 수 있다.

**중급:** 최적화 전후 어셈블리에서 메모리 접근, 분기, 호출을 분류하라.

해설: 매크로는 런타임 비용을 직접 갖지 않는다. static inline 함수도 동일한 기계어로 최적화될 수 있으며 타입 검사와 단일 인자 평가를 제공한다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** 매크로와 static inline 함수를 -E와 -S로 비교하라.

해설: -E에서 토큰 확장을 확인하고 -S에서 실제 코드 생성 차이를 확인한다. 최적화 결과가 같을 수 있다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
