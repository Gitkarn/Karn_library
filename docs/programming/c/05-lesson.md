# 05. 함수

## 학습 목표

함수의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

C는 값 전달이다. 포인터도 값으로 전달되지만 가리키는 객체를 수정할 수 있다. 선언과 정의의 타입을 일치시킨다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int x=3; int *p=&x; *p=4; printf("%d\n",x);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/05.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

ABI는 인자 전달 레지스터와 스택 규칙을 정의한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 함수에서 포인터 자체를 바꾸면 호출자의 포인터도 바뀌나?

**해설:** 아니다. 포인터의 주소를 전달해야 한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 함수와 ABI

C는 모든 인자를 값으로 전달한다. 포인터를 전달하면 대상 객체를 수정할 수 있다. AAPCS64의 일반 정수 인자 레지스터는 x0~x7이며 반환값은 일반적으로 x0 계열이다. 큰 구조체나 부동소수점에는 별도 규칙이 있다.

### 동작 모델

```mermaid
flowchart LR
    N0["호출자"]
    N1["인자 전달"]
    N2["피호출자"]
    N3["반환"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
int twice(int x){return x+x;}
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
add w0,w0,w0
ret
```

### CPU 실행 및 성능 분석

leaf 함수는 스택 프레임이 필요하지 않을 수 있다. 인라이닝은 호출 비용을 제거할 수 있으나 코드 크기를 늘릴 수 있다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** 포인터 매개변수에 NULL을 대입하면 호출자 포인터도 바뀌나?

해설: 아니다. 포인터 값의 복사본만 바뀐다.

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: leaf 함수는 스택 프레임이 필요하지 않을 수 있다. 인라이닝은 호출 비용을 제거할 수 있으나 코드 크기를 늘릴 수 있다. 실제 출력에 없는 명령을 가정하지 않는다. 최적화 전후 동일한 명령이 나올 수도 있다.

**고급 — 응용:** 별도 번역 단위로 함수를 분리하고 LTO 전후 호출을 비교하라.

해설: LTO가 없으면 호출이 남을 수 있고 LTO에서는 인라이닝 가능성이 생긴다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
