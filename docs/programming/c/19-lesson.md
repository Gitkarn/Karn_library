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

## 심화 교재: 캐시와 메모리 지역성

시간 지역성은 재사용, 공간 지역성은 인접 주소 접근이다. working set, associativity, TLB, prefetcher를 구분한다. 캐시 라인 크기는 대상 시스템에서 확인한다.

```mermaid
flowchart LR
    A["Virtual address"] --> B["TLB / translation"]
    B --> C["Cache hierarchy"]
    C --> D["Memory"]
```

위 그림은 개념 모델이며 실제 TLB와 캐시 조회는 병렬로 진행될 수도 있다.

### 독립 컴파일러 실험

```c
#include <stddef.h>
unsigned stride_sum(const unsigned *p, unsigned n, unsigned stride) {
    unsigned s = 0;
    for (unsigned i = 0; i < n; ++i)
        s += p[(size_t)i * stride];
    return s;
}
```

호출자는 인덱스 곱셈이 넘치지 않고 모든 접근이 배열 범위 안에 있음을 보장한다.

대표적인 AArch64 스칼라 루프 조각 (실제 컴파일 출력 아님):

```asm
ldr w2,[x0]
add w3,w3,w2
add x0,x0,x4
```

x4는 바이트 stride를 가정한다. 실제 루프는 벡터화되거나 prefetch의 영향을 받을 수 있다.

### 난이도별 실습 및 해설

**초급:** stride가 크면 항상 느린가? 아니다. working set, 접근 수, prefetch 및 캐시 상태에 따라 달라진다.

**중급:** stride 1과 16에서 생성된 주소 계산을 비교한다. 컴파일러가 상수 stride를 알고 있는지 확인하고 load 및 주소 갱신 명령을 분석한다.

**고급:** stride 1, 4, 16, 64의 접근 비용을 비교한다. 동일 접근 횟수 실험과 동일 working set 실험을 별도로 설계한다. 충분한 버퍼를 확보하고 cycles/access 및 cache miss를 기록한다.

### 어셈블리 재현 방법

함수를 lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
- [Linux perf stat](https://man7.org/linux/man-pages/man1/perf-stat.1.html)
