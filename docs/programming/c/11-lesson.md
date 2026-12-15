# 11. 저장 기간과 스코프

## 학습 목표

저장 기간과 스코프의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

스코프는 이름의 가시성이고 저장 기간은 객체의 생존 기간이다. static 지역 객체는 프로그램 실행 동안 존재한다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    static int x; printf("%d\n",++x);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/11.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

스택 프레임은 흔한 구현 방식이지 표준 요구가 아니다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 자동 지역 변수 주소를 반환해도 되는가?

**해설:** 객체 수명이 끝나므로 역참조하면 안 된다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 저장 기간과 스코프

스코프는 이름의 가시성, linkage는 번역 단위 사이의 이름 연결, 저장 기간은 객체가 존재하는 기간이다. 자동 객체는 블록 실행에 따라 생성되고 static 객체는 프로그램 전체에 존재한다. C11 이후 _Thread_local은 스레드별 객체를 제공한다. static 지역 변수의 갱신은 자동으로 동기화되지 않는다.

### 동작 모델

```mermaid
flowchart LR
    N0["함수 진입"]
    N1["자동 객체 생성"]
    N2["함수 종료"]
    N3["수명 종료"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```c
unsigned next(void){static unsigned n;return ++n;}
```

lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다. main 없이 -S를 사용한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
adrp x1,n
ldr w0,[x1, :lo12:n]
add w0,w0,#1
str w0,[x1, :lo12:n]
ret
```

### CPU 실행 및 성능 분석

정적 객체는 일반적으로 .bss 또는 .data에 배치된다. 자동 객체는 레지스터에 유지될 수도 있다. 위 명령은 위치 독립 코드의 가능한 형태이며 실제 심볼 배치는 다르다.

### 난이도별 실습 및 해설

**초급:** next를 세 번 호출하면?

해설: 1, 2, 3. static 객체가 유지된다.

**중급:** 최적화 전후 어셈블리에서 메모리 접근, 분기, 호출을 분류하라.

해설: 정적 객체는 일반적으로 .bss 또는 .data에 배치된다. 자동 객체는 레지스터에 유지될 수도 있다. 위 명령은 위치 독립 코드의 가능한 형태이며 실제 심볼 배치는 다르다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** 두 스레드에서 next를 호출하는 안전한 버전을 설계하라.

해설: _Atomic unsigned와 atomic_fetch_add_explicit을 사용하거나 mutex로 보호한다. 단순 static은 데이터 경쟁을 방지하지 않는다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
