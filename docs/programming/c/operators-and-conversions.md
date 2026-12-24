# 02. 연산자와 변환

## 학습 목표

- 정수 승격과 통상 산술 변환을 순서대로 적용해 식의 공통 타입을 찾는다.
- `-1 > 1u`가 참인 이유를 설명하고, 원래 수의 대소를 비교하는 코드를 작성한다.
- `uint16_t`의 승격 결과를 구현의 `int` 범위로 판단하고 곱셈 전에 계산 타입을 지정한다.

## 핵심 개념

**정수 승격.** `unsigned short`처럼 정수 변환 순위가 `int` 이하인 작은 정수 타입은, `int`가 그 타입의 모든 값을 표현할 수 있으면 `int`로 바뀐다. 표현할 수 없으면 `unsigned int`로 바뀐다. `sizeof`의 대소만으로 결정하지 않는다.

**통상 산술 변환.** 두 정수의 산술이나 대소 비교에서는 먼저 각각 승격한 뒤 공통 타입을 고른다.

1. 승격 후 타입이 같으면 그대로 계산한다. 둘 다 signed이거나 둘 다 unsigned이면 낮은 순위를 높은 쪽에 맞춘다.
2. 부호가 다르고 unsigned 쪽 순위가 signed 쪽 이상이면 signed 값을 unsigned 쪽 타입으로 바꾼다.
3. 그 외에는 signed 타입이 unsigned 타입의 모든 값을 담을 수 있는지 확인한다. 가능하면 signed 타입을 사용하고, 불가능하면 signed 타입에 대응하는 unsigned 타입을 사용한다.

`-1`은 `int`, `1u`는 `unsigned int`이며 두 타입의 순위는 같다. 따라서 `-1 > 1u`에서 `-1`은 `UINT_MAX`가 되어 비교 결과가 참이다. 순수하게 수의 대소를 비교하려면 왼쪽의 음수 여부부터 확인한다. 왼쪽이 음수가 아니면 `unsigned int`로 바꿔도 값이 유지되므로 그때 비교한다.

## 실행 예제

첫 두 줄의 비교 결과가 왜 다른지 예측한다. 마지막 줄에서 캐스트를 곱셈 **앞**에 놓는 이유도 생각해 보자.

```c
--8<-- "examples/c/02.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/02.c -o "$lab_dir/conversions"
"$lab_dir/conversions"
```

예상 출력

```text
--8<-- "examples/c/expected/02.txt"
```

- `(unsigned int)left > right`는 원래 혼합 비교의 변환을 명시해 `-Wsign-compare`와 함께 컴파일할 수 있다. `left >= 0 && …`는 왼쪽이 음수이면 `&&`의 오른쪽을 평가하지 않는다.
- `0u - 1u`의 결과는 `UINT_MAX`다. 예제는 `UINT_MAX`의 실제 숫자 대신 등식의 참·거짓을 출력한다.
- `(unsigned long)sample * sample`은 곱하기 전에 공통 타입을 `unsigned long`으로 정한다. C17이 요구하는 이 타입의 최소 최댓값 `4294967295`보다 결과 `4294836225`가 작다. 두 피연산자가 모두 `unsigned int`인 `65535u * 65535u`는 `UINT_MAX == 65535u`인 16비트 환경에서 `4294836225`를 `65536`으로 나눈 나머지인 `1`이 된다. 이 결과를 나중에 넓은 타입으로 변환해도 값은 `1`이다. 곱을 보존하려면 피연산자를 먼저 넓힌다.

## 시스템 및 CPU 관점

부호 해석은 같은 비트 패턴을 해석하는 방식과 비교 조건에 영향을 준다. 숫자의 크기나 바이트 배치만 보고 C 식의 비교 결과를 정할 수 없다. 먼저 C의 공통 타입 규칙을 적용한 뒤 컴파일러가 선택한 명령을 해석한다.

## 실습 및 해설

**경계값 비교.** `cp examples/c/02.c "$lab_dir/compare.c"`로 사본을 만든다. `left`를 `-1`, `0`, `1`, `2`로 각각 바꾸어 처음 두 줄의 값을 예측한다. 각 경우에 위 빌드 명령에서 소스를 `"$lab_dir/compare.c"`로 바꿔 실행한다.

| `left` | `unsigned comparison` | `numeric comparison` | 해설 |
|---:|---:|---:|---|
| `-1` | 1 | 0 | unsigned 변환에서는 `UINT_MAX`가 되고, 원래 수의 비교에서는 음수 검사에서 끝난다. |
| `0` | 0 | 0 | `1`보다 작다. |
| `1` | 0 | 0 | 두 값이 같다. |
| `2` | 1 | 1 | 변환이 값에 영향을 주지 않고 `1`보다 크다. |

## 참고 자료

- [C17 투표 초안 N2176 §5.2.4.2.1, §6.2.5, §6.3.1.1, §6.3.1.3, §6.3.1.8, §6.5.8](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 정수 변환과 산술

### 동작 모델

`uint16_t`는 구현이 제공하는 경우 정확히 16비트인 unsigned 정수 타입이다. 아래 표에서 `a`와 `b`는 모두 `uint16_t`이고 값은 `65535`다.

| 구현의 `int` 범위 | `+a`의 타입 | `a * b`의 계산 |
|---|---|---|
| `INT_MAX >= UINT16_MAX` | `int` | `int`로 계산한다. 32비트 `int`에서 `65535 * 65535`는 `INT_MAX`를 넘어 정의되지 않은 동작이다. |
| `INT_MAX < UINT16_MAX` | `unsigned int` | unsigned 산술을 사용한다. `UINT_MAX == 65535`인 구현에서는 `65536`으로 나눈 나머지 `1`이다. |

### 독립 컴파일러 실험

`uint16_t`를 제공하는 C17 환경에서 아래 코드를 `"$lab_dir/promotion.c"`로 저장한다. `_Generic`으로 단항 `+`가 적용한 승격의 결과를 검사한다. 실제 곱셈에는 앞서 확인한 넓은 타입을 사용한다.

```c
#include <limits.h>
#include <stdint.h>
#include <stdio.h>

enum { PROMOTED_INT, PROMOTED_UNSIGNED };
#define PROMOTION(x) _Generic(+(x), int: PROMOTED_INT, unsigned int: PROMOTED_UNSIGNED)

#if INT_MAX >= UINT16_MAX
_Static_assert(PROMOTION((uint16_t)0) == PROMOTED_INT, "expected int");
#else
_Static_assert(PROMOTION((uint16_t)0) == PROMOTED_UNSIGNED, "expected unsigned int");
#endif

int main(void) {
    const uint16_t value = UINT16_MAX;
    printf("promoted: %s\n", PROMOTION(value) == PROMOTED_INT ? "int" : "unsigned int");
    printf("wide product: %lu\n", (unsigned long)value * value);
    return 0;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic "$lab_dir/promotion.c" -o "$lab_dir/promotion"
"$lab_dir/promotion"
```

### CPU 실행 및 성능 분석

최적화된 컴파일러는 입력이 고정된 곱을 미리 계산할 수 있다. 승격 후 타입과 계산 범위는 최적화 수준이 달라도 그대로다.

### 난이도별 실습 및 해설

**승격과 계산 범위 대조.** 위 코드를 실행하기 전에 `INT_MAX`가 `65535`를 담는지에 따라 `promoted` 줄을 예측한다. 32비트 `int` 환경에서는 `promoted: int`, 16비트 `int` 환경에서는 `promoted: unsigned int`다. `wide product` 줄은 둘 다 `4294836225`다. `const uint16_t value = 1;`로 바꾸어 재실행하면 승격 타입은 그대로이며, 곱은 `1`이 된다. 승격 규칙은 현재의 값 `1`과 무관하게 **원래 타입의 값 범위 전체**를 비교한다.

### 참고 자료

- [C17 투표 초안 N2176 §6.3.1.1, §6.5.1.1, §6.5.3.3, §7.20.1.1](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
