# 15. 비트 연산

## 학습 목표

- 16진수 한 자리를 이진수 네 자리로 읽고 최하위 비트부터 번호를 매긴다.
- 마스크로 비트를 검사·설정·해제·반전하고 연속된 필드를 추출한다.
- 왼쪽 피연산자의 승격 결과와 시프트 횟수를 확인해 안전한 마스크를 만든다.

## 핵심 개념

`0xA5u`의 `A`는 `1010`이고 `5`는 `0101`이므로 하위 8비트는 `1010 0101`이다. 가장 오른쪽이 비트 0이다. C17 소스에는 `0x`로 시작하는 16진 정수 상수를 쓸 수 있다. 여기서 이진수 자릿수는 설명용 표기다.

`1u << 3`은 비트 3만 켠 `0000 1000`, 즉 `0x08`이다. 원하는 비트만 1인 값을 **마스크**라고 한다.

| 하고 싶은 일 | 식 | 동작 |
|---|---|---|
| 검사 | `(x & mask) != 0u` | 선택한 비트 중 하나라도 켜졌는지 확인한다. |
| 켜기 | <code>x &#124; mask</code> | 마스크가 1인 자리를 켠다. |
| 끄기 | `x & ~mask` | 마스크를 반전한 뒤 선택한 자리만 지운다. |
| 뒤집기 | `x ^ mask` | 선택한 자리만 뒤집는다. |

비트를 끌 때 `~`를 적용할 마스크를 `x`와 같은 폭의 unsigned 타입으로 맞춘다. `unsigned long x`와 `unsigned int mask`가 있다면 `x & ~(unsigned long)mask`처럼 변환을 먼저 한다. `unsigned long`이 더 넓은 구현에서 `x & ~mask`는 좁은 폭으로 반전한 뒤 0으로 상위 자리를 채우므로 `x`의 상위 비트까지 지울 수 있다. [N2176 §6.3.1.8, §6.5.3.3, §6.5.10](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 실행 예제

`0xA5`에서 비트 3을 켤 때 하위 8비트는 어떻게 변하는가? 비트 2를 끄기와 비트 0을 반전하기는 각각 원래 값 `0xA5`에서 출발한다. 실행 전에 세 결과와 상위 네 자리 값을 각각 적어 보자.

```c
--8<-- "examples/c/15.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/15.c -o "$lab_dir/bits"
"$lab_dir/bits"
```

예상 출력

```text
--8<-- "examples/c/expected/15.txt"
```

비트 3을 켜면 `1010 1101`(`AD`), 비트 2를 끄면 `1010 0001`(`A1`), 비트 0을 뒤집으면 `1010 0100`(`A4`)이다. 오른쪽으로 4칸 옮긴 뒤 `0xFu`와 AND하면 원래 비트 4~7에 해당하는 `A`가 남는다.

마지막 줄은 넓은 마스크로 비트 2를 끄고 상위 비트가 그대로인지 확인한다. `unsigned long`의 값 범위가 더 큰 환경에서는 `UINT_MAX + 1`을 넓은 타입에서 계산해 `unsigned int`가 표현할 수 없는 상위 비트를 켠다. 두 타입의 범위가 같으면 비트 8을 사용한다.

## 시스템 및 CPU 관점

시프트와 마스크는 정수 **값**의 비트 위치를 다룬다. `x >> 4`의 비트 위치는 메모리에 정수를 저장하는 바이트 순서와 무관하다. 장치 레지스터에 같은 형태의 마스크를 쓰는 경우에는 해당 장치가 허용하는 읽기·쓰기 방식도 확인한다.

## 실습 및 해설

1. **다른 값에 같은 마스크 적용하기.** `cp examples/c/15.c "$lab_dir/bits-lab.c"`로 복사하고 `value`를 `0x3Cu`로 바꾼다. 위 빌드 명령의 소스 경로를 `"$lab_dir/bits-lab.c"`로 바꿔 실행한다. 비트 3은 이미 켜져 있어 켜기 결과는 `3C`다. 비트 2를 끄면 `38`, 비트 0을 뒤집으면 `3D`, 상위 네 비트는 `3`이다.
2. **31과 32의 차이 예측하기.** 같은 사본에서 `show_mask(0);`을 `show_mask(30);`으로 바꾸고 재실행한다. `30`은 `0x40000000`, `31`은 `0x80000000`이다. `-1`과 `32`는 시프트를 수행하기 전에 거절된다. 함수는 하위 32비트라는 정해진 형식을 검사한다.

## 참고 자료

- [C17 투표 초안 N2176 §6.4.4.1, §6.5.3.3, §6.5.7, §6.5.10–§6.5.12](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 비트 연산과 필드 추출

### 동작 모델

시프트 연산은 양쪽에 정수 승격을 각각 적용하며 **승격된 왼쪽 타입**이 결과 타입이 된다. 두 피연산자의 공통 타입을 정하는 [통상 산술 변환](operators-and-conversions.md)은 시프트에 적용되지 않는다. 횟수는 `0` 이상이고 승격된 왼쪽 타입의 폭보다 작아야 한다.

- 왼쪽 값이 signed이면 `<<`를 적용할 때 값이 음수가 아니고, 수학적으로 이동한 값도 결과 타입에 들어가야 한다. 일반적인 32비트 `int`에서는 `1 << 31`의 수학적 결과가 `INT_MAX`를 넘어 정의되지 않은 동작이다. `1 << 31u`로 횟수에만 `u`를 붙여도 왼쪽은 `int`다. 이 두 식은 실행하지 않는다.
- 왼쪽 값이 unsigned이면 유효한 횟수의 왼쪽 시프트는 그 타입의 범위 안에서 모듈러 연산으로 정의된다. 예제의 `1UL`은 승격되지 않는 `unsigned long` 상수이고 C17에서 최소 32개 값 비트를 가진다. 따라서 하위 32비트 형식의 마지막 비트까지 만들 수 있다.
- 음수 signed 값을 오른쪽으로 미는 결과는 C17에서 구현 정의다. 마스크와 필드 추출 예제는 unsigned 값으로 계산한다. `uint8_t`가 제공되는 환경에서 그 값은 `int`로 승격되므로, 좁은 unsigned 타입을 선언하는 것만으로 연산 타입이 unsigned가 되는 것은 아니다.

### 독립 컴파일러 실험

Linux GCC에서 원본을 ASan·UBSan과 함께 실행한다. `-1`과 `32`를 포함한 모든 경계값이 예상 출력과 일치하는지 확인한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -g \
  -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie \
  examples/c/15.c -o "$lab_dir/bits-sanitized"
"$lab_dir/bits-sanitized" > "$lab_dir/bits.txt"
diff -u examples/c/expected/15.txt "$lab_dir/bits.txt"
```

### CPU 실행 및 성능 분석

컴파일러는 오른쪽 시프트와 연속 마스크를 하나의 필드 추출 명령으로 바꿀 수 있다. 예를 들어 AArch64의 `UBFX`는 이런 조합을 표현할 수 있다. C에서 정하는 것은 결과값이며, 실제 명령 선택은 대상 CPU와 컴파일러에 달려 있다.

### 난이도별 실습 및 해설

**필드에 쓰고 다시 읽기.** 아래 코드를 `"$lab_dir/field.c"`로 저장한다. 입력 `0x13`을 비트 4~7에 넣으면 무엇이 저장되고 비트 0~3이 어떤 값으로 남는지 예측한다.

```c
#include <stdio.h>

int main(void) {
    const unsigned int original = 0xA5u;
    const unsigned int field = 0x13u;
    const unsigned int low_mask = 0xFu;
    const unsigned int field_mask = low_mask << 4;
    const unsigned int updated = (original & ~field_mask) | ((field & low_mask) << 4);
    printf("updated=0x%02X field=0x%X low=0x%X\n",
           updated, (updated >> 4) & low_mask, updated & low_mask);
    return 0;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic "$lab_dir/field.c" -o "$lab_dir/field"
"$lab_dir/field"
```

예상 출력은 `updated=0x35 field=0x3 low=0x5`다. 기존 값의 비트 4~7을 먼저 지운다. `field & low_mask`로 입력의 하위 네 자리만 골라 위로 옮기므로 `0x13` 가운데 `3`만 기록되고 하위 `5`는 보존된다.

### 참고 자료

- [C17 투표 초안 N2176 §5.2.4.2.1, §6.3.1.1, §6.5.7](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
