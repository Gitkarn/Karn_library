# 08. 문자열

## 학습 목표

문자열의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

C 문자열은 널 문자로 끝나는 char 배열이다. strlen은 널을 제외하고 세며 버퍼 크기를 검사하지 않는다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    char s[]="CPU"; printf("%zu %zu\n",strlen(s),sizeof s);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/08.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

strlen은 종료 문자를 찾기 위해 메모리를 읽는다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 출력은?

**해설:** 3 4. 종료 널도 저장 공간을 차지한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 문자열과 메모리 탐색

문자열은 첫 널 문자까지의 char 시퀀스다. strlen은 버퍼 용량을 모른다. 길이와 용량을 별도로 관리하고 복사 전에 종료 문자 공간을 확보한다.

### 동작 모델

```mermaid
flowchart LR
    N0["바이트 load"]
    N1["널 검사"]
    N2["다음 바이트"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
unsigned bounded_len(const char*s,unsigned cap){unsigned n=0;while(n<cap && s[n])++n;return n;}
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
ldrb w2,[x0,x1]
cbnz w2,loop
```

### CPU 실행 및 성능 분석

대표적인 바이트 탐색 조각이며 실제 함수에는 범위 검사도 필요하다. 라이브러리는 넓은 단위 탐색을 사용할 수 있다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** char s[]="CPU"의 sizeof와 strlen은?

해설: 4와 3.

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: 대표적인 바이트 탐색 조각이며 실제 함수에는 범위 검사도 필요하다. 라이브러리는 넓은 단위 탐색을 사용할 수 있다. 실제 출력에 없는 명령을 가정하지 않는다. 최적화 전후 동일한 명령이 나올 수도 있다.

**고급 — 응용:** 널이 없는 4바이트 배열을 bounded_len으로 검사하라.

해설: 4를 반환하며 종료 문자가 없음을 호출자가 판별할 수 있다. cap 범위가 유효해야 한다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
