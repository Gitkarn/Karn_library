# 07. 포인터

## 학습 목표

포인터의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

포인터 산술은 같은 배열 내부 및 one-past 범위에서만 정의된다. one-past는 역참조할 수 없다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int a[]={4,5}; int *p=a; printf("%d\n",*(p+1));
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/07.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

주소 계산은 요소 크기에 따라 스케일된다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** p+2를 역참조하면?

**해설:** 정의되지 않은 동작이다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 포인터와 주소 의존성

포인터 산술은 동일 배열과 one-past 범위에서만 정의된다. one-past는 역참조할 수 없다. 유효성에는 수명, 정렬, 타입 접근 규칙도 포함된다.

### 동작 모델

```mermaid
flowchart LR
    N0["포인터"]
    N1["대상 주소"]
    N2["대상 값"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
int read_value(const int*p){return *p;}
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
ldr w0,[x0]
ret
```

### CPU 실행 및 성능 분석

연결 리스트에서는 다음 주소가 이전 load 결과에 의존하여 메모리 수준 병렬성이 제한될 수 있다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** NULL이 아니면 항상 유효한가?

해설: 아니다. dangling 또는 잘못된 주소일 수 있다.

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: 연결 리스트에서는 다음 주소가 이전 load 결과에 의존하여 메모리 수준 병렬성이 제한될 수 있다. 실제 출력에 없는 명령을 가정하지 않는다. 최적화 전후 동일한 명령이 나올 수도 있다.

**고급 — 응용:** 배열과 연결 리스트 순회 성능을 비교하라.

해설: 같은 요소 수와 작업량을 사용하고 할당 배치 및 캐시 상태를 기록한다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
