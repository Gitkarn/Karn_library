# 01. 자료형과 변수

## 학습 목표

자료형과 변수의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

타입은 표현 가능한 값과 연산을 규정한다. sizeof는 바이트 수이며 CHAR_BIT는 바이트의 비트 수다. 초기화하지 않은 자동 객체의 값을 읽지 않는다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int x=10; printf("%zu %d\n",sizeof x,x);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/01.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

컴파일러는 주소가 관찰되지 않는 객체를 레지스터에 유지할 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** int 크기가 항상 4인가?

**해설:** 아니다. 구현에 따라 다르며 sizeof로 확인한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 객체 표현과 정수 타입

int의 폭은 구현 정의이며 uint32_t는 제공되는 경우 정확히 32비트다. 객체 표현은 unsigned char로 관찰할 수 있다. 값 표현과 패딩 비트는 구분한다.

### 동작 모델

```mermaid
flowchart LR
    N0["타입 검사"]
    N1["값 표현"]
    N2["레지스터/메모리"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
unsigned add(unsigned a,unsigned b){return a+b;}
```

위 코드를 lab.c로 저장하고 Ubuntu/WSL에서 실행한다. AArch64 크로스 컴파일러가 필요하다.

```bash
sudo apt install gcc-aarch64-linux-gnu
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표적인 AArch64 명령 조각 (설명용이며 실제 컴파일 출력은 아님; 레이블과 레지스터 배치는 예시):

```asm
add w0,w0,w1
ret
```

### CPU 실행 및 성능 분석

32비트 unsigned ABI에서 덧셈 결과는 2^32로 나눈 나머지다. signed 덧셈은 같은 명령을 사용해도 overflow 의미가 다르다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** UINT_MAX+1u의 결과는?

해설: 0. unsigned 모듈러 연산이다.

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: 32비트 unsigned ABI에서 덧셈 결과는 2^32로 나눈 나머지다. signed 덧셈은 같은 명령을 사용해도 overflow 의미가 다르다. 실제 출력에 없는 명령을 가정하지 않는다. 최적화 전후 동일한 명령이 나올 수도 있다.

**고급 — 응용:** uint32_t와 unsigned의 크기를 비교하고 signed/unsigned 덧셈의 어셈블리를 비교하라.

해설: sizeof와 CHAR_BIT로 폭을 확인한다. 동일 명령이 동일 언어 의미를 보장하지 않는다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
