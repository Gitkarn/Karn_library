# 18. 정의되지 않은 동작

## 학습 목표

정의되지 않은 동작의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

UB에는 표준이 요구하는 동작이 없다. 배열 범위 위반, signed overflow, 수명 종료 객체 접근 등이 대표적이다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int a[2]={1,2}; printf("%d\n",a[1]);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/18.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

컴파일러는 정의된 프로그램을 전제로 최적화한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** UB가 반드시 크래시를 일으키나?

**해설:** 아니다. 정상처럼 보이거나 최적화로 달라질 수 있다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 정의되지 않은 동작과 최적화

UB는 표준이 동작을 요구하지 않는 경우다. signed overflow, 범위 밖 접근, 수명 종료 객체 접근, 데이터 경쟁 등이 대표적이다. unspecified와 implementation-defined는 UB와 다르다. 컴파일러는 정의된 실행을 전제로 변환한다.

### 동작 모델

```mermaid
flowchart LR
    N0["언어 규칙"]
    N1["정의된 실행 가정"]
    N2["최적화"]
    N3["기계어"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```c
int greater(int x){return x+1>x;}
```

lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다. main 없이 -S를 사용한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
mov w0,#1
ret
```

### CPU 실행 및 성능 분석

signed overflow가 없는 정의된 실행에서는 항상 참이다. 컴파일러가 비교를 제거할 수 있다. 실제 UB를 실행해 결과를 예측하는 방식은 검증이 아니다.

### 난이도별 실습 및 해설

**초급:** Sanitizer가 통과하면 UB가 없다고 증명되는가?

해설: 아니다. 실행된 경로와 지원되는 검사에 한정된다.

**중급:** 최적화 전후 어셈블리에서 메모리 접근, 분기, 호출을 분류하라.

해설: signed overflow가 없는 정의된 실행에서는 항상 참이다. 컴파일러가 비교를 제거할 수 있다. 실제 UB를 실행해 결과를 예측하는 방식은 검증이 아니다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** unsigned greater 버전을 만들고 UINT_MAX 입력의 의미를 분석하라.

해설: unsigned는 wrap이 정의되어 최댓값에서 비교가 거짓이다. signed 최댓값 입력은 실행하지 않는다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
