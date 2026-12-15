# 17. 컴파일과 링킹

## 학습 목표

컴파일과 링킹의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

전처리, 번역, 어셈블, 링크는 개념적으로 구분된다. 외부 정의는 링크 단계에서 해석된다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    puts("translation unit");
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/17.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

LTO는 번역 단위 간 최적화를 가능하게 한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 선언만 있고 호출 대상 정의가 없다면?

**해설:** 일반적으로 링크 단계에서 미해결 심볼 오류가 난다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 컴파일과 링킹

전처리, 컴파일, 어셈블, 링크는 개념적으로 분리된다. 외부 심볼 참조는 객체 파일의 재배치 정보로 표현될 수 있다. 정적 라이브러리와 공유 라이브러리는 링크 및 로딩 방식이 다르다. LTO는 번역 단위 경계를 넘어 최적화할 수 있다.

### 동작 모델

```mermaid
flowchart LR
    N0["소스"]
    N1["객체 파일"]
    N2["심볼 및 재배치"]
    N3["링크"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```c
extern int ext(int);int f(int x){return ext(x);}
```

lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다. main 없이 -S를 사용한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
b ext
```

### CPU 실행 및 성능 분석

외부 함수에 대한 tail call의 가능한 형태다. 링커는 재배치와 심볼 해석을 수행하며 PLT 등은 링크 방식에 따라 사용된다.

### 난이도별 실습 및 해설

**초급:** 선언만 있고 정의가 없는 ext를 링크하면?

해설: 일반적으로 unresolved symbol 링크 오류가 발생한다.

**중급:** 최적화 전후 어셈블리에서 메모리 접근, 분기, 호출을 분류하라.

해설: 외부 함수에 대한 tail call의 가능한 형태다. 링커는 재배치와 심볼 해석을 수행하며 PLT 등은 링크 방식에 따라 사용된다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** ext를 별도 파일에 정의하고 nm, readelf -r, objdump -dr로 분석하라.

해설: 객체 파일에서 미해결 심볼과 재배치를 찾고 링크 후 해석 여부를 확인한다. LTO 전후도 비교한다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
