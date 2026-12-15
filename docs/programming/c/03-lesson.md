# 03. 조건문

## 학습 목표

조건문의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

if는 0을 거짓으로 판단한다. &&와 ||는 단락 평가하며 switch는 정수 계열 값으로 분기한다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    int x=3; if(x>0 && x<5) puts("yes");
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/03.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

분기 예측 실패는 파이프라인 재시작 비용을 유발할 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** x가 0일 때 x && 10/x는 안전한가?

**해설:** 오른쪽이 평가되지 않으므로 안전하다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 분기와 조건 선택

&&와 ||는 왼쪽부터 평가하며 필요한 경우에만 오른쪽을 평가한다. 조건 연산자도 선택된 피연산자만 평가한다. 컴파일러는 부작용과 관찰 가능 동작을 보존해야 한다.

### 동작 모델

```mermaid
flowchart LR
    N0["조건 평가"]
    N1["분기 또는 조건 선택"]
    N2["결과"]
    N0 --> N1
    N1 --> N2
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
int max2(int a,int b){return a>b?a:b;}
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
cmp w0,w1
csel w0,w0,w1,gt
ret
```

### CPU 실행 및 성능 분석

AArch64 csel은 조건에 따라 레지스터 값을 선택한다. 실제 분기 예측 실패 비용은 코어 및 상황에 따라 다르다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** p && *p에서 p가 NULL이면?

해설: 역참조하지 않는다.

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: AArch64 csel은 조건에 따라 레지스터 값을 선택한다. 실제 분기 예측 실패 비용은 코어 및 상황에 따라 다르다. 실제 출력에 없는 명령을 가정하지 않는다. 최적화 전후 동일한 명령이 나올 수도 있다.

**고급 — 응용:** 정렬 입력과 무작위 입력의 조건부 합산을 비교하라.

해설: 먼저 실제 분기 생성 여부를 확인하고 동일 작업량으로 branch-misses와 cycles를 비교한다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
