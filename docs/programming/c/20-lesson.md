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

## 심화 교재: 성능 측정과 재현성

벽시계와 CPU 시간은 다르다. clock()은 CPU 시간이며 Linux의 clock_gettime(CLOCK_MONOTONIC)은 경과 시간 측정에 사용할 수 있다. 워밍업, 반복, 중앙값, 분산, CPU affinity 및 주파수 상태를 기록한다. 관찰되지 않는 계산은 최적화로 제거될 수 있다.

```mermaid
flowchart LR
    A["Experiment design"] --> B["Warmup"]
    B --> C["Repeated measurement"]
    C --> D["Statistics"]
    D --> E["Hypothesis check"]
```

### 독립 컴파일러 실험

```c
unsigned work(unsigned x) {
    return x * 3u + 1u;
}
```

대표적인 AArch64 명령 조각 (실제 컴파일 출력 아님):

```asm
add w0,w0,w0,lsl #1
add w0,w0,#1
ret
```

짧은 함수의 실행 시간은 타이머 오버헤드에 묻힐 수 있다. IPC = instructions/cycles. 일정한 주파수에서 실행 시간은 명령 수 × CPI / 주파수로 표현할 수 있다. 주파수가 변하면 구간별로 해석한다.

### 난이도별 실습 및 해설

**초급:** IPC가 높으면 항상 실행 시간이 짧은가? 아니다. 명령 수와 주파수가 다를 수 있다.

**중급:** 최적화 전후 work의 명령을 비교한다. 상수 곱셈이 shift/add로 변환될 수 있으나 실제 출력을 확인한다.

**고급:** 동일 입력과 결과를 갖는 두 실행 프로그램을 비교한다.

```bash
perf stat -r 10 -e cycles,instructions,task-clock ./benchmark
```

실행 가능한 benchmark를 먼저 작성하고 결과를 외부에서 관찰 가능하게 한다. PMU 접근 권한, 지원 이벤트, multiplexing, WSL 가상화 제한을 확인한다. 측정값은 실제 실행 전에는 단정하지 않는다.

### 어셈블리 재현 방법

함수를 lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
- [Linux perf stat](https://man7.org/linux/man-pages/man1/perf-stat.1.html)
