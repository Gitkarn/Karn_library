# 10. 공용체와 열거형

## 학습 목표

공용체와 열거형의 언어 규칙과 구현상의 특성을 구분하고 예제로 검증한다.

## 핵심 개념

union 멤버는 저장 공간을 공유한다. 다른 멤버 읽기는 표현과 trap representation에 주의한다. enum은 이름 있는 정수 상수를 제공한다.

## 실행 예제

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>

int main(void) {
    enum State {IDLE,RUN}; enum State s=RUN; printf("%d\n",(int)s);
    return 0;
}
```

저장소 루트에서 실행:

```bash
cc -std=c17 -Wall -Wextra examples/c/10.c -o /tmp/karn-example
/tmp/karn-example
```

## 시스템 및 CPU 관점

태그와 union을 결합하면 변형 데이터를 표현할 수 있다. 언어 표준의 보장과 특정 컴파일러의 구현을 구분한다.

## 실습 및 해설

**문제 1.** union 크기는 멤버 크기 합인가?

**해설:** 아니다. 가장 큰 멤버를 수용하고 정렬을 만족한다.

**문제 2.** 예제의 입력 또는 초기값을 변경하고 결과를 먼저 예측한 뒤 실행한다. -O0과 -O2에서 생성된 어셈블리를 비교한다.

**해설:** 정의된 동작의 관찰 가능한 결과는 최적화 수준과 무관하게 유지되어야 한다. 명령 수나 저장 위치는 달라질 수 있다. 시간 측정값과 주소처럼 환경에 의존하는 결과는 예외적으로 달라질 수 있다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 공용체와 태그 기반 표현

union은 멤버 저장 공간을 공유한다. C에서 다른 멤버를 읽는 경우 객체 표현의 재해석과 trap representation 가능성을 고려해야 한다. C++의 활성 멤버 규칙과 동일하지 않다. enum의 크기 역시 구현에 의존한다. 안전한 설계에서는 태그와 대응 멤버를 함께 설정한다.

```mermaid
flowchart LR
    A["Tag"] --> B{"Kind"}
    B -->|K_INT| C["int payload"]
    B -->|K_FLOAT| D["float payload"]
```

### 독립 컴파일러 실험

```c
enum Kind { K_INT, K_FLOAT };
struct Value {
    enum Kind kind;
    union { int i; float f; } data;
};
int get_int(const struct Value *p, int *out) {
    if (p->kind != K_INT) return 0;
    *out = p->data.i;
    return 1;
}
```

lab.c로 저장하고 AArch64 크로스 컴파일러로 확인한다.

```bash
aarch64-linux-gnu-gcc -std=c17 -O0 -S lab.c -o O0.s
aarch64-linux-gnu-gcc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

대표적인 AArch64 명령 조각 (설명용, 실제 출력 아님):

```asm
ldr w2,[x0]
cbnz w2,not_int
ldr w2,[x0,#4]
str w2,[x1]
```

일반적인 ABI에서 태그와 payload를 별도 load한다. 오프셋은 ABI에 의존하며 분기 예측 효과는 입력 분포와 코어에 따라 달라진다.

### 난이도별 실습 및 해설

**초급:** union 크기는 멤버 크기의 합인가?

해설: 아니다. 가장 큰 멤버를 수용하고 정렬 요구를 만족해야 한다.

**중급:** -O0과 -O2에서 태그 검사와 payload 접근을 찾아라.

해설: 비교 또는 조건 분기와 load/store를 확인한다. 실제 명령과 오프셋은 컴파일 결과에 근거한다.

**고급:** 태그 기반 생성 및 읽기 함수를 설계하라.

해설: 생성 시 태그와 대응 멤버를 함께 설정하고 읽기 전에 태그를 검사한다. 실패 시 출력 객체를 변경하지 않는 계약을 문서화한다. 포인터의 유효성은 호출자가 보장한다.

- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
