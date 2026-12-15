# 16. 정렬과 패딩

## 학습 목표

정렬과 패딩의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

_Alignof와 offsetof로 구현의 정렬 및 멤버 오프셋을 확인한다. 구조체의 바이트 표현을 그대로 직렬화하지 않는다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    struct S {char a; int b;}; printf("%zu %zu\n",_Alignof(struct S),offsetof(struct S,b));
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/16.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

비정렬 접근 비용과 지원 여부는 ISA 및 구현에 따라 다르다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 패딩 바이트를 memcmp로 비교해도 값 비교인가?

**해설:** 아니다. 패딩 값이 다를 수 있다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 정렬과 패딩

_Alignof는 타입 정렬 요구를 제공하며 offsetof는 구조체 멤버 오프셋을 반환한다. 패딩 바이트는 값 비교에 적합하지 않다. 잘못 정렬된 포인터를 통한 접근은 언어 규칙을 위반할 수 있다. 하드웨어가 비정렬 접근을 지원해도 C에서 항상 유효한 것은 아니다.

### 동작 모델

```mermaid
flowchart LR
    N0["객체 주소"]
    N1["정렬 검사"]
    N2["멤버 오프셋"]
    N3["접근"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

```c
struct S{char a;int b;char c;};int get_b(const struct S*p){return p->b;}
```

lab.c로 저장하고 AArch64 크로스 컴파일러로 번역한다. main 없이 -S를 사용한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표 AArch64 명령 조각 (설명용, 실제 컴파일 출력 아님):

```asm
ldr w0,[x0,#4]
ret
```

### CPU 실행 및 성능 분석

일반적인 AArch64 ABI에서 b는 오프셋 4다. 캐시 라인이나 페이지 경계를 넘는 접근 비용은 마이크로아키텍처에 의존한다.

### 난이도별 실습 및 해설

**초급:** memcmp로 구조체 값의 동등성을 판정해도 되는가?

해설: 패딩 때문에 일반적으로 안전하지 않다. 멤버별 비교를 사용한다.

**중급:** 최적화 전후 어셈블리에서 메모리 접근, 분기, 호출을 분류하라.

해설: 일반적인 AArch64 ABI에서 b는 오프셋 4다. 캐시 라인이나 페이지 경계를 넘는 접근 비용은 마이크로아키텍처에 의존한다. 실제 출력에 근거하여 차이를 기록한다.

**고급:** 구조체 배열의 AoS와 SoA 배치를 비교하라.

해설: 특정 필드만 순회할 때 SoA가 유효 데이터 밀도를 높일 수 있다. 전체 필드를 함께 사용하는 경우에는 결과가 달라질 수 있다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
