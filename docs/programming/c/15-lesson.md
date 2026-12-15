# 15. 비트 연산

## 학습 목표

비트 연산의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

unsigned 타입에서 마스크와 시프트를 사용한다. 시프트 횟수는 승격된 타입의 폭보다 작아야 한다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    unsigned x=5u; x|=1u<<3; printf("%u\n",x);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/15.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

비트 마스크는 레지스터 필드 표현에 적합하다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 결과는?

**해설:** 13. bit 3을 설정한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 비트 연산과 필드 추출

비트 마스크는 unsigned 타입을 사용한다. 시프트 횟수는 승격된 왼쪽 타입의 폭 미만이어야 한다. signed 음수의 오른쪽 시프트는 C17에서 구현 정의다. volatile은 원자성이나 스레드 동기화를 보장하지 않는다.

### 동작 모델

```mermaid
flowchart LR
    N0["입력"]
    N1["시프트"]
    N2["마스크"]
    N3["필드"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```c
unsigned field(unsigned x){return (x>>4)&15u;}
```

lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다. main 없이 -S를 사용한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
ubfx w0,w0,#4,#4
ret
```

### CPU 실행 및 성능 분석

AArch64 UBFX는 연속 비트 필드를 추출하는 명령 별칭이다. 마스크와 시프트가 하나의 명령으로 결합될 수 있다.

### 난이도별 실습 및 해설

**초급:** 0xAB에서 bit 4~7은?

해설: 0xA, 즉 10이다.

**중급:** 최적화 전후 어셈블리에서 메모리 접근, 분기, 호출을 분류하라.

해설: AArch64 UBFX는 연속 비트 필드를 추출하는 명령 별칭이다. 마스크와 시프트가 하나의 명령으로 결합될 수 있다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** bit 4~7을 v로 교체하면서 나머지 비트를 보존하라.

해설: (x & ~(15u << 4)) | ((v & 15u) << 4). 필드 폭과 시프트 범위를 검증한다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
