# 18. 정의되지 않은 동작

## 학습 목표

- 정수 연산과 배열 접근의 정의역을 계산 전에 확인한다.
- 표현 가능한 정수 경계와 배열의 마지막 유효 인덱스를 시험하고, 거절된 입력에서 출력 인자가 유지되는지 확인한다.
- 새니타이저 검사 결과를 실행한 입력과 경로에 연결해 해석한다.

## 핵심 개념

C17의 정의되지 않은 동작(UB)은 표준이 실행 결과에 요구사항을 두지 않는 경우다. signed 정수 식의 계산 결과가 표현 범위를 벗어나거나 배열 밖의 원소를 읽으면 여기에 해당한다. 구현 정의 동작은 구현이 선택을 문서화하고, 미지정 동작은 표준이 허용한 가능성 가운데 하나를 사용한다.

객체의 수명이 끝난 뒤 그 객체에 접근하는 경우도 UB다. 서로 다른 스레드가 같은 메모리 위치에 충돌하는 접근을 하고, 둘 중 하나 이상이 비원자적이며 두 접근 사이에 happens-before 관계가 없으면 데이터 경쟁이 일어나 UB가 된다. 충돌하는 접근에는 한쪽이 쓰고 다른 쪽이 읽는 경우도 포함된다. [C17 투표 초안 N2176 §6.2.4 문단 2, §5.1.2.4 문단 25](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

| 연산 | 먼저 확인할 조건 | 검사 시 주의점 |
|---|---|---|
| `left + right` | `right > 0`이면 `left <= INT_MAX - right`, `right < 0`이면 `left >= INT_MIN - right` | `&&`로 부호를 먼저 확인한다. 그 부호에서 안전한 뺄셈만 평가한 뒤 합을 계산한다. |
| `items[index]` | `index < count` | `size_t` 인덱스와 원소 수를 비교한다. `count`는 배열 끝 바로 다음 위치라 읽을 수 없다. |

`checked_add`와 `checked_read`의 반환값은 연산이 수행됐는지를 나타낸다. 거절되면 `*result`에 쓰지 않는다. 호출자는 유효한 출력 객체 주소와 실제로 읽을 수 있는 배열 원소 수를 제공한다. signed 입력을 인덱스로 받는 코드라면 음수 검사를 `size_t` 변환 전에 한다.

## 실행 예제

`INT_MAX`와 `INT_MIN`을 정확히 만드는 입력과 그 경계를 한 칸 넘는 입력을 구분해 보자. 원소가 두 개인 배열에서 `0`, `1`, `2` 중 어디까지 읽을 수 있는지도 예측한다.

```c
--8<-- "examples/c/18.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/18.c -o "$lab_dir/checked"
"$lab_dir/checked"
```

예상 출력

```text
--8<-- "examples/c/expected/18.txt"
```

예제는 현재 환경의 정수 경계값을 숫자로 출력하는 대신, 계산 결과를 실제 `INT_MAX`·`INT_MIN`과 비교해 이름을 출력한다. 덧셈이 경계를 넘거나 인덱스가 `count`와 같으면 연산 전에 거절되며, 출력 객체의 기존 값 `7`이 남는다.

## 시스템 및 CPU 관점

CPU 명령이 signed 덧셈의 범위를 넘어선 값에 대해 특정 비트 패턴을 만들더라도, C 컴파일러는 정의된 실행만 고려해 식을 바꿀 수 있다. 합을 계산한 뒤 결과를 검사하면 이미 늦다. 경계 검사를 먼저 수행하는 함수에서 입력과 결과를 검증한다.

## 실습 및 해설

1. **거절 경계를 성공 경계로 옮긴다.** `cp examples/c/18.c "$lab_dir/checked-lab.c"`로 사본을 만든다. `show_read(items, count, count);`에서 마지막 인자만 `count - 1`로 바꾼다. 위 빌드 명령에서 소스 경로를 사본으로 바꿔 실행한다. 마지막 줄은 `read[1]: ok, result=8`이다. 배열에서 허용되는 최대 인덱스는 원소 수보다 하나 작다.
2. **빈 범위에서 첫 인덱스를 거절한다.** 위 사본의 마지막 호출을 `show_read(items, 0, 0);`으로 바꾼 뒤 다시 실행한다. 마지막 줄은 `read[0]: rejected, result=7`이다. 빈 범위는 원소가 없고 출력 객체의 값은 그대로다.

## 참고 자료

- [C17 투표 초안 N2176 §3.4, §6.5 문단 5, §6.5.2.1, §6.5.6](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 정의되지 않은 동작과 최적화

### 동작 모델

1. 연산이 허용되는 입력 범위를 정한다.
2. 검사식 자체가 안전하도록 조건과 평가 순서를 설계한다.
3. 검사에 통과한 경로에서만 연산하고 결과를 기록한다. 거절 경로에서는 반환 상태를 통해 실패를 전달한다.

### 독립 컴파일러 실험

다음 두 함수를 `"$lab_dir/greater.c"`에 저장한다. 실행 파일은 만들지 않고 최적화된 어셈블리만 생성한다. `greater`에 `INT_MAX`를 전달하면 `x + 1`이 표현 범위를 벗어나므로 이 입력으로 호출하면 안 된다.

```c
int greater(int x) {
    return x + 1 > x;
}

int greater_unsigned(unsigned int x) {
    return x + 1u > x;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -O2 -S \
  "$lab_dir/greater.c" -o "$lab_dir/greater.s"
```

`greater`에서 덧셈이 정의되는 모든 입력에 대해 비교 결과는 1이다. 따라서 컴파일러는 비교를 상수 반환으로 바꿀 수 있다. 반면 `greater_unsigned`의 덧셈은 `UINT_MAX`에서 0으로 래핑해 비교 결과가 0이고, 나머지 입력에서는 1이다. 두 함수에서 상수 반환과 입력 검사가 어떻게 나타나는지 살펴본다. 구체적인 명령은 컴파일러와 대상 CPU에 따라 달라진다. [C17 투표 초안 N2176 §6.5 문단 5, §6.2.5 문단 9](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

Linux GCC에서 새니타이저를 켜고 원본의 정상 입력과 거절 입력을 실행한다. 출력이 기대출력과 같으면 마지막 명령은 아무것도 출력하지 않는다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -g -O2 \
  -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie \
  examples/c/18.c -o "$lab_dir/checked-sanitized"
"$lab_dir/checked-sanitized" > "$lab_dir/checked.txt"
diff -u examples/c/expected/18.txt "$lab_dir/checked.txt"
```

### CPU 실행 및 성능 분석

새니타이저는 계측된 연산 중 실제로 실행된 경로를 검사한다. 이 실험은 경계 입력이 지정된 결과 또는 거절 경로를 선택하는지 확인한다. 아직 실행하지 않은 입력에 대해서도 검사식이 안전한지는 경계식과 조건의 단락 평가를 검토해 판단한다.

### 난이도별 실습 및 해설

**나눗셈에 같은 계약 적용하기.** `0`으로 나누는 경우와 결과를 `int`로 표현할 수 없는 경우를 먼저 거절한다. 다음 코드에서 각 입력의 성공 여부와 결과를 예측한 뒤 `"$lab_dir/divide.c"`로 저장한다.

```c
#include <limits.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

static bool checked_divide(int left, int right, int *result) {
    if (right == 0 || (right == -1 && left < -INT_MAX)) {
        return false;
    }
    *result = left / right;
    return true;
}

int main(void) {
    int result = 7;
    if (checked_divide(42, 0, &result) || result != 7) {
        return EXIT_FAILURE;
    }
    puts("zero divisor: rejected");

    if (!checked_divide(INT_MIN, 1, &result) || result != INT_MIN) {
        return EXIT_FAILURE;
    }
    puts("min divided by one: INT_MIN");

    const bool symmetric_range = INT_MIN == -INT_MAX;
    bool accepted = checked_divide(INT_MIN, -1, &result);
    if (accepted != symmetric_range ||
        result != (symmetric_range ? INT_MAX : INT_MIN)) {
        return EXIT_FAILURE;
    }
    puts("min divided by minus one: range check passed");
    return EXIT_SUCCESS;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic "$lab_dir/divide.c" -o "$lab_dir/divide"
"$lab_dir/divide"
```

```text
zero divisor: rejected
min divided by one: INT_MIN
min divided by minus one: range check passed
```

`INT_MIN / 1`은 항상 표현할 수 있다. `-1`로 나눌 때 `left < -INT_MAX`이면 몫이 `INT_MAX`를 넘어 거절된다. C17은 양·음 범위가 대칭인 표현도 허용하므로, 실습은 그 경우의 계산 성공도 검증하고 마지막 줄에 검사 통과만 기록한다.

나머지 연산 `left % right`에도 같은 검사가 필요하다. 제수가 0이거나 몫을 결과 타입으로 표현할 수 없으면 `/`와 `%` 모두 UB다. 예를 들어 `INT_MIN < -INT_MAX`인 구현에서는 `INT_MIN % -1`의 수학적 나머지가 0이어도 계산할 수 없다. [C17 투표 초안 N2176 §6.5.5 문단 5~6](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

### 참고 자료

- [C17 투표 초안 N2176 §6.2.6.2, §6.5.5, §6.5.13, §6.5.14](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
