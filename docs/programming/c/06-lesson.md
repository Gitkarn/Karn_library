# 06. 배열

## 학습 목표

배열의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

배열은 동일 타입 객체의 연속 집합이다. 대부분의 표현식에서 첫 요소 포인터로 변환되지만 sizeof에서는 변환되지 않는다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int a[]={1,2,3}; printf("%zu\n",sizeof a/sizeof a[0]);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/06.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

연속 배치는 공간 지역성을 제공한다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 함수 매개변수 int a[]에서 sizeof a로 길이를 구할 수 있나?

**해설:** 아니다. 매개변수는 포인터로 조정된다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 배열과 주소 계산

배열 요소는 연속 배치된다. a[i]는 *(a+i)와 동일하다. 배열이 포인터로 변환되는 경우에도 배열 객체 자체가 포인터인 것은 아니다. 다차원 배열은 마지막 인덱스가 연속이다.

### 동작 모델

```mermaid
flowchart LR
    N0["기준 주소"]
    N1["인덱스 × 요소 크기"]
    N2["load"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
int get(const int*a,unsigned i){return a[i];}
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
ldr w0,[x0,w1,uxtw #2]
ret
```

### CPU 실행 및 성능 분석

4바이트 int 환경에서 인덱스를 4배하여 주소를 계산한다. 범위 검사는 자동으로 수행되지 않는다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** int a[10]의 sizeof는?

해설: 10*sizeof(int).

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: 4바이트 int 환경에서 인덱스를 4배하여 주소를 계산한다. 범위 검사는 자동으로 수행되지 않는다. 실제 출력에 없는 명령을 가정하지 않는다. 최적화 전후 동일한 명령이 나올 수도 있다.

**고급 — 응용:** 1024×1024 배열의 행/열 우선 순회를 비교하라.

해설: 동일 요소 수와 합산 결과를 유지하고 캐시/TLB 효과를 측정한다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
