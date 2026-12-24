# 05. 함수

## 학습 목표

- 호출 전에 함수 원형을 선언하고, 반환 타입과 매개변수 타입이 일치하는 정의를 작성한다.
- 값을 넘기는 함수의 반환값과 포인터를 넘기는 함수가 남기는 변경을 출력에서 구분한다.
- 포인터로 대상에 쓰는 동작과 호출자의 포인터 변수를 다른 대상으로 돌리는 동작에 필요한 매개변수를 설명한다.

## 핵심 개념

함수 원형 `static int capped_value(int value, int maximum);`은 호출부에 반환 타입과 매개변수 타입을 알린다. 함수 정의는 같은 타입을 사용하고 본문을 제공한다. 여기서 `static`은 두 함수 이름을 이 번역 단위 안에서만 연결한다.

함수를 호출하면 인자의 값이 매개변수에 전달된다. `score`를 넘기면 `value`에 정수 값이 들어가고, `&score`를 넘기면 `target`에 주소 값이 들어간다. `value`에 대입하는 코드는 함수 안의 복사본을 바꾼다. `*target`에 대입하는 코드는 복사한 주소로 찾아간 호출자 객체를 바꾼다.

| 함수 | 받는 값 | 반환 및 변경 계약 |
|---|---|---|
| `capped_value` | 정수 값과 상한 | 두 값 중 작은 값을 `int`로 반환한다. 호출자 객체에는 쓰지 않는다. |
| `cap_at` | `NULL` 또는 읽고 쓸 수 있는 살아 있는 `int` 객체의 주소와 상한 | `NULL`이면 `false`를 반환하고 아무것도 읽거나 쓰지 않는다. 그 외에 상한을 적용해 `*target`에 저장하고 `true`를 반환한다. 값이 이미 상한 이하인 호출도 성공이다. |

`cap_at`에서 검사하는 조건은 널 여부다. 널이 아닌 주소를 넘길 때 그 주소가 유효한 객체를 가리킨다는 전제는 호출자가 지킨다.

## 실행 예제

`score`가 `9`이고 상한이 `6`이다. 값으로 받은 함수가 반환한 직후와 포인터로 받은 함수가 반환한 직후, 각각 `score`가 무엇일지 먼저 적어 보자.

```c
--8<-- "examples/c/05.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic -Wstrict-prototypes examples/c/05.c -o "$lab_dir/functions"
"$lab_dir/functions"
```

예상 출력

```text
--8<-- "examples/c/expected/05.txt"
```

첫 호출의 `6`은 `result`에 저장되어 `score`는 그대로 `9`다. 두 번째 호출은 `*target`에 값을 써서 `score`가 `6`이 되고 `ok`라는 상태를 돌려준다. 세 번째 호출은 역참조에 앞서 `NULL`을 거절한다. 반환 상태와 호출 후의 값을 같은 줄에 찍더라도, 예제처럼 호출을 별도 문장으로 완료한 뒤 값을 읽는다.

## 시스템 및 CPU 관점

소스의 원형과 정의가 호환되어야 다른 함수가 같은 방식으로 호출할 수 있다. 레지스터나 스택에서 인자와 반환값을 어디에 둘지는 대상 ABI가 정한다. 예를 들어 AAPCS64에서는 이 예제와 같은 정수·포인터 인자를 보통 범용 인자 레지스터로 전달한다. 최적화가 함수 본문을 호출 위치에 펼쳐도 위 로그에서 볼 수 있는 전달·반환 동작은 유지된다.

## 실습 및 해설

1. **성공과 값 변경을 구분한다.** `cp examples/c/05.c "$lab_dir/functions-lab.c"`로 복사한다. `maximum = 6`을 `maximum = 12`로 바꾼다. 두 함수의 반환값과 호출 뒤의 `score`를 먼저 예측한다. 위 명령에서 소스 경로를 `"$lab_dir/functions-lab.c"`로 바꿔 컴파일하고 실행한다. `by value`에서 반환값과 `score`는 둘 다 `9`다. `by pointer`에서 상태는 `ok`이고 `score`는 여전히 `9`다. `ok`는 상한 적용 요청의 성공을 나타낸다.
2. **반환값을 호출자 객체에 반영한다.** 사본을 원본으로 되돌리고 `int result = capped_value(score, maximum);` 직후에 `score = result;`를 한 줄 추가한 뒤 다시 실행한다. 이제 `by value: return=6 score=6`이다. 이때 `score`를 바꾸는 곳은 호출자의 대입문이다.

## 참고 자료

- [C17 투표 초안 N2176 §6.2.2, §6.5.2.2, §6.7.6.3, §6.8.6.4, §6.9.1](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 함수와 ABI

### 동작 모델

1. 호출부에서 인자 `score` 또는 `&score`를 평가하고, 원형에 따라 매개변수로 전달한다.
2. `capped_value`는 자신의 `value`를 비교한다. `cap_at`은 복사한 주소가 널인지 확인하고, 유효한 대상이 있는 경우 그 위치에 계산 결과를 저장한다.
3. `return`으로 넘기는 정수 또는 성공 상태는 호출자가 받는다. `*target`을 통해 수행한 저장은 함수가 반환된 뒤에도 호출자에게 보인다.

### 독립 컴파일러 실험

원본에서 최적화 수준만 바꾼 두 실행 파일을 만든다. 반환값과 호출자 객체의 값이 같은 순서로 출력되는지 비교한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -Wstrict-prototypes -O0 examples/c/05.c -o "$lab_dir/functions-O0"
cc -std=c17 -Wall -Wextra -Werror -pedantic -Wstrict-prototypes -O2 examples/c/05.c -o "$lab_dir/functions-O2"
"$lab_dir/functions-O0" > "$lab_dir/functions-O0.txt"
"$lab_dir/functions-O2" > "$lab_dir/functions-O2.txt"
diff -u examples/c/expected/05.txt "$lab_dir/functions-O0.txt"
diff -u "$lab_dir/functions-O0.txt" "$lab_dir/functions-O2.txt"
```

### CPU 실행 및 성능 분석

짧은 함수의 호출 명령이 최적화 과정에서 사라질 수 있다. `cap_at`의 대상이 이후 읽힌다면 컴파일러는 그 대입에 따른 관찰 가능한 결과를 보존한다. 함수 호출이 어떤 기계 명령으로 구현되는지는 위 출력의 계약에 포함되지 않는다.

### 난이도별 실습 및 해설

**포인터 변수 자체를 바꾸기.** 아래 코드에서 두 호출 전후의 `*slot`을 예측하고 `"$lab_dir/retarget.c"`에 저장한다. 두 함수에 넘기는 인자 `slot`과 `&slot`의 타입을 각각 적어 보자.

```c
#include <stdio.h>

static int read_other(int *target, int *other) {
    target = other;
    return *target;
}

static void retarget(int **slot, int *other) {
    *slot = other;
}

int main(void) {
    int first = 9;
    int second = 4;
    int *slot = &first;

    int read = read_other(slot, &second);
    printf("local pointer: read=%d caller=%d\n", read, *slot);

    retarget(&slot, &second);
    printf("caller pointer: caller=%d first=%d second=%d\n", *slot, first, second);
    return 0;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -Wstrict-prototypes "$lab_dir/retarget.c" -o "$lab_dir/retarget"
"$lab_dir/retarget"
```

```text
local pointer: read=4 caller=9
caller pointer: caller=4 first=9 second=4
```

`read_other`에 `int *` 값인 `slot`을 전달하면 `target`만 `second`로 돌릴 수 있다. `retarget`에는 `int **` 값인 `&slot`을 전달하므로 `*slot = other`가 호출자의 포인터 변수에 저장한다. `first`와 `second`의 값 자체는 두 호출을 모두 마쳐도 그대로다.

### 참고 자료

- [AAPCS64 인자 전달과 결과 반환 규칙](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
