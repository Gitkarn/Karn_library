# 04. 배열과 문자열 기초

!!! abstract "이 강의의 핵심 한 줄"
    C 배열은 같은 자료형 원소를 메모리에 연속 배치하며 0번 인덱스부터 접근한다. 문자열은 끝을 `'\0'`(널 문자)로 표시하는 `char` 배열이며, `strcmp`와 `snprintf`처럼 경계를 지키는 함수를 써야 안전하다.

예상 소요 40분 · 선행 지식 03강 · 확인한 버전 C17 (GCC 15.2 / Clang)

## 이번 강의의 목표

- 고정 크기 배열을 선언·초기화하고 `sizeof`로 원소 개수를 구해 반복문으로 순회한다.
- 유효 인덱스 범위(`0` ~ `N - 1`) 밖 접근이 **정의되지 않은 동작(UB)**임을 설명한다.
- 널 종료 문자열(`'\0'`)의 구조를 이해하고 `strlen`, `strcmp`, `snprintf`를 안전하게 사용한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```c
#include <stdio.h>
#include <string.h>
int main(void) {
    char word[] = "Hi";
    printf("%zu %zu\n", strlen(word), sizeof(word));
    return 0;
}
```

`strlen(word)`와 `sizeof(word)`는 같은 숫자를 출력할까요, 다른 숫자를 출력할까요? 아래 이론에서 확인해 보세요.

## 이론 1. 배열 선언, 인덱스, 경계 밖 접근 UB

**배열(array)**은 같은 자료형 값 여러 개를 메모리에 연속으로 저장합니다. `int scores[4] = {80, 90, 75, 95};`처럼 원소 개수를 대괄호에 적어 선언하며, 인덱스는 **`0`부터 `개수 - 1`**까지입니다.

배열 자체에 `sizeof`를 적용하면 전체 바이트 크기가 나오므로, 같은 스코프의 배열 객체에 한해 `sizeof(scores) / sizeof(scores[0])`로 원소 개수를 구할 수 있습니다. (단, 배열이 함수 매개변수로 전달되면 첫 원소를 가리키는 포인터로 변환되므로 함수 안에서는 이 식으로 길이를 구할 수 없습니다.)

C는 실행 시점에 배열 경계를 자동으로 검사하지 않습니다. `scores[4]`나 `scores[-1]`처럼 범위를 벗어난 인덱스에 읽거나 쓰면 **정의되지 않은 동작(UB)**이며, 컴파일러가 오류를 내지 않더라도 프로그램이 충돌하거나 다른 변수가 손상될 수 있습니다.

!!! warning "흔한 오해"
    `int a[4]`의 마지막 원소가 `a[4]`라고 착각하기 쉽습니다. 인덱스는 `0`부터 시작하므로 유효 범위는 `a[0]`~`a[3]`이고, `a[4]` 접근은 즉시 UB입니다.

## 이론 2. 널 종료 문자열(`'\0'`)

C에는 별도의 내장 문자열 타입이 없고, 끝에 **널 문자 `'\0'`(값 0)**가 붙은 `char` 배열을 문자열로 다룹니다.

```c
char word[] = "Hi";   /* 실제로는 {'H', 'i', '\0'} — 3바이트 */
```

- `strlen(word)`(`<string.h>`)는 `'\0'` **앞까지의 문자 수**를 반환하므로 `2`입니다.
- `sizeof(word)`는 `'\0'`까지 포함한 **배열 전체 바이트 수**이므로 `3`입니다.

널 문자 `'\0'`가 없는 `char` 배열을 `printf("%s", ...)`나 `strlen`에 넘기면, 메모리에서 우연히 `0`을 만날 때까지 계속 읽어 **UB**가 됩니다.

!!! warning "흔한 오해"
    `if (word == "Hi")`처럼 `==`로 문자열 내용을 비교할 수 있다고 생각하기 쉽습니다. C에서 배열 이름이나 문자열 리터럴의 `==`는 내용이 아니라 **메모리 주소**를 비교합니다. 내용 비교는 반드시 `strcmp(a, b) == 0`을 써야 합니다.

## 이론 3. `<string.h>`와 `snprintf`의 안전한 사용

표준 라이브러리에서 자주 쓰는 문자열 함수는 다음과 같습니다.

- **`strlen(s)`**: `'\0'`을 제외한 길이를 `size_t`로 반환합니다.
- **`strcmp(a, b)`**: 두 문자열이 같으면 `0`, 사전순으로 `a`가 앞이면 음수, 뒤면 양수를 반환합니다.
- **`snprintf(buf, sizeof(buf), fmt, ...)`**(`<stdio.h>`): `buf` 크기를 넘지 않도록 최대 `sizeof(buf) - 1`바이트만 쓰고, `sizeof(buf) > 0`이면 끝에 항상 `'\0'`을 붙입니다. 반환값은 버퍼가 충분했을 때 기록될 문자 수(널 제외, 오류 시 음수)이므로 `written >= 0 && (size_t)written < sizeof(buf)`로 잘림 여부를 확인할 수 있습니다.

크기 제한이 없는 `strcpy`나 C11에서 삭제된 `gets`는 버퍼 오버플로를 일으키기 쉬우므로 입문 단계부터 `snprintf`처럼 버퍼 크기를 명시하는 함수를 쓰는 습관이 안전합니다.

!!! warning "흔한 오해"
    `snprintf`의 반환값이 "실제로 버퍼에 기록된 바이트 수"라고 생각하기 쉽습니다. 실제로는 버퍼가 충분했을 때 기록될 길이(널 제외)를 반환하므로, 반환값이 `sizeof(buf)` 이상이면 문자열이 잘렸다는 뜻입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/c-basics-run-intro.md"

```bash
mkdir -p target
cc -Wall -Wextra -std=c17 examples/c-basics/arrays-and-strings/demo.c -o target/demo
./target/demo
```

```c
--8<-- "examples/c-basics/arrays-and-strings/demo.c"
```

실행 결과입니다.

```text
--8<-- "examples/c-basics/arrays-and-strings/demo.expected"
```

확인할 것: `"Hello"`의 `strlen`은 `5`, `sizeof`는 `'\0'`을 포함한 `6`이며, `snprintf`로 고정 크기 버퍼 `buf[16]`에 안전하게 문자열을 조합했습니다.

## 직접 해 보기

배열 `values[5]`에서 최댓값을 찾고, `snprintf`로 `"item=25"` 문자열을 만들어 출력합니다. 목표 출력은 `최댓값: 25`, `메시지: item=25`입니다.

```c
--8<-- "examples/c-basics/arrays-and-strings/practice_starter.c"
```

1. `int max_val = values[0];`으로 초기화하고 `i = 1`부터 `count - 1`까지 순회하며 최댓값을 갱신합니다.
2. `char msg[20];`에 `snprintf(msg, sizeof(msg), "item=%d", max_val)`을 호출합니다.
3. 반환값이 `0` 이상이고 `sizeof(msg)` 미만인지 확인한 뒤 `printf("메시지: %s\n", msg);`로 출력합니다.

??? success "예시 답안"
    ```c
    --8<-- "examples/c-basics/arrays-and-strings/practice_solution.c"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/c-basics/arrays-and-strings/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 03강에서 일반 함수의 정의(본문)를 헤더(`.h`)에 넣고 여러 `.c` 파일에서 `#include`하면 어떤 오류가 생기나요?"
    ??? success "정답과 해설"
        링크 단계에서 같은 함수가 여러 번 정의되었다는 중복 정의(multiple definition) 오류가 발생합니다.

??? question "Q2. `int a[5] = {1, 2, 3, 4, 5};`에서 유효한 인덱스 범위는?"
    A) `1` ~ `5`  B) `0` ~ `4`  C) `0` ~ `5`  D) `-1` ~ `4`

    ??? success "정답과 해설"
        **B**. C 배열은 `0`부터 시작하므로 크기 `5`인 배열의 유효 인덱스는 `0`~`4`이며, `a[5]` 접근은 UB입니다.

??? question "Q3. `char s[] = "C17";`일 때 `strlen(s)`와 `sizeof(s)`의 값은?"
    A) `3`, `3`  B) `4`, `4`  C) `3`, `4`  D) `4`, `3`

    ??? success "정답과 해설"
        **C**. `strlen`은 `'\0'`을 제외한 글자 수(`3`)를, `sizeof`는 `'\0'`을 포함한 배열 전체 크기(`4`)를 돌려줍니다.

??? question "Q4. 두 문자열 `s1`, `s2`의 내용이 같은지 비교하는 올바른 C 표현식은?"
    A) `s1 == s2`  B) `strcmp(s1, s2) == 0`  C) `strcmp(s1, s2) == 1`  D) `strlen(s1) == strlen(s2)`

    ??? success "정답과 해설"
        **B**. `==`는 주소를 비교하고, `strcmp`는 두 문자열이 완전히 같을 때 `0`을 반환합니다.

??? question "Q5. `char buf[16];`에 안전하게 문자열을 기록할 때 `strcpy` 대신 `snprintf(buf, sizeof(buf), ...)`를 권장하는 이유는?"
    ??? success "정답과 해설"
        `snprintf`는 버퍼 크기(`sizeof(buf)`)를 인자로 받아 범위를 넘지 않게 쓰고 끝에 `'\0'`을 보장하며, 반환값으로 문자열이 잘렸는지도 확인할 수 있기 때문입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 크기 `N`인 배열의 유효 인덱스는 `0`~`N - 1`이며, 범위 밖 접근은 UB다.
    2. 같은 스코프의 배열 객체에서는 `sizeof(arr) / sizeof(arr[0])`로 원소 수를 구한다.
    3. C 문자열은 `'\0'`으로 끝나는 `char` 배열이며 `sizeof`는 `'\0'`까지 포함한다.
    4. 문자열 내용 비교는 `==`가 아니라 `strcmp(a, b) == 0`을 사용한다.
    5. 버퍼에 문자열을 쓸 때는 `snprintf(buf, sizeof(buf), ...)`로 크기를 제한하고 반환값을 확인한다.

!!! failure "가장 흔한 실수 3가지"
    - `for (size_t i = 0; i <= count; i++)`처럼 `<=`를 써서 경계 밖(`arr[count]`)에 접근한다.
    - `char buf[5]`에 `"Hello"`(널 포함 6바이트)를 넣어 널 문자 공간이 모자라게 만든다.
    - `if (name == "Alice")`처럼 `==`로 문자열 내용을 비교하려 한다.

다음 강의: [05. 포인터 첫걸음](pointers-basics.md)

## 더 읽기

- [cppreference: C 배열 선언](https://en.cppreference.com/w/c/language/array)
- [cppreference: 널 종료 바이트 문자열 (`<string.h>`)](https://en.cppreference.com/w/c/string/byte)
- [cppreference: `snprintf`](https://en.cppreference.com/w/c/io/fprintf)
