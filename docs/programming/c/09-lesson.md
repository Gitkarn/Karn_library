# 09. 구조체

## 학습 목표

구조체의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

구조체는 여러 멤버를 하나의 객체로 묶는다. 멤버 사이 및 끝에 패딩이 존재할 수 있다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    struct S {char c; int x;}; struct S s={'a',3}; printf("%zu %d\n",sizeof s,s.x);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/09.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

정렬 요구 사항은 메모리 배치에 영향을 준다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** 멤버 크기의 합이 sizeof와 같은가?

**해설:** 보장되지 않는다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 구조체와 ABI 배치

구조체 멤버는 선언 순서로 배치되지만 사이와 끝에 패딩이 가능하다. offsetof로 오프셋을 확인한다. 구조체의 전체 바이트를 그대로 파일 형식으로 사용하면 endian과 패딩 문제가 생긴다.

### 동작 모델

```mermaid
flowchart LR
    N0["멤버"]
    N1["정렬 패딩"]
    N2["다음 멤버"]
    N3["끝 패딩"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

### 독립 컴파일러 실험

아래 함수는 기존 실행 예제와 별개의 어셈블리 관찰용 코드다. main 없이 컴파일한다.

```c
struct S{char c;int x;};int get_x(const struct S*p){return p->x;}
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
ldr w0,[x0,#4]
ret
```

### CPU 실행 및 성능 분석

일반적인 AArch64 ABI에서 int 정렬이 4라면 x 오프셋은 4다. 구조체 배열의 stride는 sizeof(S)다.

명령 수와 실행 시간은 동일하지 않다. 실제 성능은 코어의 실행 자원, 의존성, 메모리 계층 및 컴파일러 옵션에 따라 달라진다.

### 난이도별 실습 및 해설

**초급 — 개념 확인:** sizeof(struct S)가 항상 8인가?

해설: 아니다. 구현과 ABI에 의존한다.

**중급 — 컴파일러 분석:** 위 함수를 -O0과 -O2로 컴파일하고 load/store, 분기, 호출을 분류한다.

해설: 일반적인 AArch64 ABI에서 int 정렬이 4라면 x 오프셋은 4다. 구조체 배열의 stride는 sizeof(S)다. 실제 출력에 없는 명령을 가정하지 않는다. 최적화 전후 동일한 명령이 나올 수도 있다.

**고급 — 응용:** char,int,char 순서와 int,char,char 순서를 비교하라.

해설: 일반적인 4바이트 int 정렬에서는 각각 12와 8일 수 있다. 실제 sizeof로 검증한다.

### 참고 자료

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
