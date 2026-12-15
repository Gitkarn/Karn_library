# 04. 반복문

## 학습 목표

반복문의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

for, while은 조건을 먼저 검사하고 do while은 최소 한 번 실행한다. 루프 불변식으로 정확성을 검증한다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int sum=0; for(int i=0;i<10;i++) sum+=i; printf("%d\n",sum);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/04.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

연속 접근과 독립 연산은 벡터화에 유리할 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 합의 결과는?

**해설:** 45. i번째 반복 전 합은 0부터 i-1까지다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 루프와 의존성

루프 불변식은 반복 전후 유지되는 성질이다. unsigned 합산은 모듈러 연산이므로 재결합 가능하다. 배열 범위와 종료 조건을 먼저 검증한다.

### 동작 모델

```mermaid
flowchart LR
    N0["초기화"]
    N1["조건"]
    N2["본체"]
    N3["갱신"]
    N4["조건"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
unsigned sum(const unsigned*p,unsigned n){unsigned s=0;for(unsigned i=0;i<n;i++)s+=p[i];return s;}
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
ldr w2,[x0],#4
add w3,w3,w2
```

### CPU 실행 및 성능 분석

스칼라 누산의 loop-carried dependency는 ILP를 제한한다. 독립 누산기 또는 SIMD로 완화할 수 있다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** n=0이면?

해설: 0. 배열을 읽지 않는다.

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: 스칼라 누산의 loop-carried dependency는 ILP를 제한한다. 독립 누산기 또는 SIMD로 완화할 수 있다. 실제 출력에 없는 명령을 가정하지 않는다. 최적화 전후 동일한 명령이 나올 수도 있다.

**고급 — 응용:** 두 누산기를 사용해 홀수 길이까지 처리하라.

해설: 짝수 쌍을 각각 더하고 남은 요소를 처리한 뒤 두 합을 더한다. unsigned 결과는 동일하다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
