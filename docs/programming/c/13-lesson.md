# 13. 함수 포인터

## 학습 목표

함수 포인터의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

함수 포인터는 호환되는 함수 타입으로 호출한다. 콜백은 동작을 데이터처럼 전달한다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int (*f)(const char *)=puts; f("callback");
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/13.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

간접 호출은 인라이닝과 분기 예측에 영향을 줄 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 호환되지 않는 함수 타입으로 호출하면?

**해설:** 정의되지 않은 동작이다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 함수 포인터와 간접 호출

함수 포인터 타입은 반환값과 매개변수 타입을 포함한다. 호환되지 않는 타입을 통해 호출하면 UB다. 콜백의 context를 void*로 전달할 수 있지만 실제 객체 타입과 수명 계약을 지켜야 한다.

### 동작 모델

```mermaid
flowchart LR
    N0["콜백 주소"]
    N1["인자 전달"]
    N2["간접 분기"]
    N3["반환"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```c
int apply(int(*f)(int),int x){return f(x);}
```

lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다. main 없이 -S를 사용한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
mov x2,x0
mov w0,w1
br x2
```

### CPU 실행 및 성능 분석

AAPCS64의 가능한 tail call 예시다. 일반 호출은 blr를 사용할 수 있다. 간접 분기 예측과 인라이닝 가능성은 대상의 안정성과 컴파일러 분석에 의존한다.

### 난이도별 실습 및 해설

**초급:** NULL 함수 포인터를 호출하면?

해설: UB다. 호출 전 유효성을 보장해야 한다.

**중급:** 최적화 전후 어셈블리에서 메모리 접근, 분기, 호출을 분류하라.

해설: AAPCS64의 가능한 tail call 예시다. 일반 호출은 blr를 사용할 수 있다. 간접 분기 예측과 인라이닝 가능성은 대상의 안정성과 컴파일러 분석에 의존한다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** 직접 호출과 함수 포인터 호출의 비용을 비교하라.

해설: 동일 작업을 사용하고 인라이닝 및 devirtualization 여부를 어셈블리로 확인한 뒤 cycles와 branch-misses를 비교한다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
