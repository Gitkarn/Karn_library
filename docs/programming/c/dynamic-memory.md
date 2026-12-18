# 12. 동적 메모리

## 학습 목표

동적 메모리의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

malloc은 초기화되지 않은 저장 공간을 제공한다. 실패를 검사하고 free 이후 접근하지 않는다. 크기 곱셈 오버플로도 검사한다.

## 실행 예제

```c
--8<-- "examples/c/12.c"
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/12.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

할당기 메타데이터와 단편화는 비용을 발생시킨다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** free(NULL)은?

**해설:** 정의된 no-op이다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 표준과 입력이 결과를 하나로 결정하는 정의된 프로그램은 최적화 수준을 바꿔도 관찰 가능한 결과가 같아야 한다. 평가 순서처럼 표준이 여러 결과를 허용하는 지점이나 부동소수점 축약(`-ffp-contract`) 같은 옵션이 허용하는 차이는 달라질 수 있다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 동적 메모리와 할당기

malloc은 요청한 크기의 저장 공간을 제공하며 실패 시 NULL을 반환한다. calloc은 바이트를 0으로 초기화한다. 요청 크기가 양수인 realloc이 실패하면 기존 객체는 유지되므로 임시 포인터를 사용한다. 크기 0은 표준 버전과 구현에 따라 기존 객체가 해제될 수 있으므로 호출 전에 별도로 처리한다. 크기 계산 overflow와 소유권을 명시적으로 관리한다.

### 동작 모델

```mermaid
flowchart LR
    N0["크기 검사"]
    N1["malloc"]
    N2["사용"]
    N3["free"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```c
#include <stdlib.h>
#include <stdint.h>
int *allocate(size_t n){if(n==0 || n>SIZE_MAX/sizeof(int))return NULL;return malloc(n*sizeof(int));}
```

lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다. main 없이 -S를 사용한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
lsl x0,x0,#2
b malloc
```

### CPU 실행 및 성능 분석

4바이트 int 환경의 크기 계산과 tail call 조각이다. 실제 함수에는 overflow 및 0 검사도 필요하다. 할당기는 캐시, 단편화, 메타데이터 및 스레드 경합 비용을 가질 수 있다.

### 난이도별 실습 및 해설

**초급:** 요청 크기가 양수인 realloc이 실패해도 기존 포인터를 잃지 않으려면?

해설: 임시 포인터에 반환값을 저장하고 성공한 경우에만 원본을 갱신한다.

**중급:** 최적화 전후 어셈블리에서 메모리 접근, 분기, 호출을 분류하라.

해설: 4바이트 int 환경의 크기 계산과 tail call 조각이다. 실제 함수에는 overflow 및 0 검사도 필요하다. 할당기는 캐시, 단편화, 메타데이터 및 스레드 경합 비용을 가질 수 있다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** 동적 배열의 capacity를 두 배로 증가시키는 함수를 설계하라.

해설: capacity 곱셈과 바이트 크기 overflow를 먼저 검사하고 realloc 성공 후에만 포인터와 capacity를 갱신한다. 크기 0 요청은 호출 전에 따로 처리한다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
