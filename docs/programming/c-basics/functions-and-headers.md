# 03. 함수와 프로그램 나누기

!!! abstract "이 강의의 핵심 한 줄"
    C 함수는 인자를 값으로 복사해 받으며(pass-by-value), 호출 전에 함수 선언(프로토타입)이 필요하다. 프로그램이 커지면 선언은 헤더(`.h`), 정의는 소스(`.c`)로 나누어 함께 컴파일한다.

예상 소요 40분 · 선행 지식 02강 · 확인한 버전 C17 (GCC 15.2 / Clang)

## 이번 강의의 목표

- 반환형, 함수 이름, 매개변수 목록을 갖춘 함수를 정의하고 `return`으로 결과를 돌려준다.
- 매개변수 **값 전달(pass-by-value)** 때문에 함수 안의 수정이 호출 쪽 변수에 영향을 주지 않음을 설명한다.
- 함수 선언(프로토타입)과 정의를 구분하고, 헤더(`.h`)와 소스(`.c`) 분리 기초를 적용한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```c
#include <stdio.h>
void try_double(int x) { x = x * 2; }
int main(void) {
    int n = 10;
    try_double(n);
    printf("%d\n", n);
    return 0;
}
```

`printf`는 `20`을 출력할까요, `10`을 출력할까요? 아래 이론에서 확인해 보세요.

## 이론 1. 함수 정의, 반환값, 매개변수 값 전달

**함수**는 특정 작업을 이름으로 묶어 재사용하는 코드 블록입니다. `반환형 이름(매개변수 목록) { 본문 }` 형식으로 정의하며, 반환할 값이 없으면 반환형을 `void`로 적습니다.

C17에서 매개변수가 없는 함수는 `int main(void)`처럼 **`(void)`**를 명시하는 것이 정확합니다(`int f()`는 C17에서 "매개변수 정보를 지정하지 않음"을 뜻합니다).

C에서 함수 인자는 **값으로 전달(pass-by-value)**됩니다. `try_double(n)`을 호출하면 `n`의 값 `10`이 복사되어 매개변수 `x`에 들어가므로, 함수 안에서 `x`를 바꿔도 호출 쪽 `n`은 그대로 `10`입니다. 호출 쪽 변수를 직접 바꾸려면 추후 배울 포인터를 넘겨야 합니다.

!!! warning "흔한 오해"
    반환형이 `void`가 아닌 함수에서 `return` 없이 끝나면 자동으로 `0`이 반환된다고 생각하기 쉽습니다. `main` 함수만 예외적으로 `return 0;` 생략이 허용되며(C99 이후), 다른 비-`void` 함수의 반환값을 호출자가 사용하면 **정의되지 않은 동작(UB)**입니다.

## 이론 2. 함수 선언(프로토타입)과 정의

C 컴파일러는 소스를 위에서 아래로 읽습니다. `main` 아래에 정의된 함수를 `main` 안에서 호출하려면, 호출보다 위에 **함수 선언(프로토타입)**을 적어 반환형과 매개변수 타입을 미리 알려 주어야 합니다.

```c
int clamp(int value, int min_val, int max_val);  /* 선언(프로토타입): 세미콜론으로 끝남 */
```

프로토타입이 있으면 컴파일러가 인자 개수와 자료형이 맞는지 컴파일 시점에 검사해 줍니다.

!!! warning "흔한 오해"
    함수 선언과 함수 정의의 매개변수 타입이나 반환형이 달라도 괜찮다고 생각하기 쉽습니다. 둘이 일치하지 않으면 컴파일 오류가 나거나 잘못된 호출 규약으로 이어집니다.

## 이론 3. 헤더(`.h`)와 소스(`.c`) 파일 분리 기초

함수가 늘어나면 여러 `.c` 파일에서 같은 함수를 공유해야 합니다. 이때 **선언은 헤더 파일(`.h`)**, **정의는 소스 파일(`.c`)**에 둡니다.

```c
--8<-- "examples/c-basics/functions-and-headers/calc.h"
```

- **헤더 가드(`#ifndef CALC_H` ... `#endif`)**: 같은 헤더가 여러 번 `#include`되어도 중복 선언을 막습니다.
- **`#include <stdio.h>` vs `#include "calc.h"`**: `<...>`는 시스템 헤더 경로에서 찾고, `"..."`는 현재 파일 주변 등 사용자 경로를 먼저 찾습니다.
- **여러 `.c` 파일 컴파일**: `calc.c`에 구현을 분리하고 `main.c`에서 호출할 때는 두 소스를 함께 넘겨 컴파일·링크합니다.

```bash
cc -Wall -Wextra -std=c17 main.c calc.c -o target/app
```

!!! warning "흔한 오해"
    일반 함수의 정의(본문)를 헤더(`.h`)에 넣고 여러 `.c` 파일에서 `#include`하면, 링크 단계에서 **중복 정의(multiple definition)** 오류가 발생합니다. 헤더에는 선언만 두는 것이 기본 원칙입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/c-basics-run-intro.md"

아래 예제는 `calc.h`를 `#include "calc.h"`로 불러와 함수 선언을 공유하고, 한 파일로 바로 실행해 볼 수 있게 구현을 `main` 아래에 두었습니다.

```bash
mkdir -p target
cc -Wall -Wextra -std=c17 examples/c-basics/functions-and-headers/demo.c -o target/demo
./target/demo
```

```c
--8<-- "examples/c-basics/functions-and-headers/demo.c"
```

실행 결과입니다.

```text
--8<-- "examples/c-basics/functions-and-headers/demo.expected"
```

확인할 것: `try_double(n)` 안에서 `x`는 `20`이 되지만, 값 전달이므로 `main`의 `n`은 여전히 `10`입니다.

## 직접 해 보기

두 정수 중 큰 값을 돌려주는 `max_of_two(int a, int b)`와 짝수면 `1`, 홀수면 `0`을 돌려주는 `is_even(int n)`을 작성합니다. 목표 출력은 `최댓값: 12`, `12 짝수 여부: 1`, `7 짝수 여부: 0`입니다.

```c
--8<-- "examples/c-basics/functions-and-headers/practice_starter.c"
```

1. `main` 위에 `int max_of_two(int a, int b);`와 `int is_even(int n);` 프로토타입을 선언합니다.
2. `main` 안에서 `max_of_two(7, 12)`, `is_even(12)`, `is_even(7)`을 호출해 출력합니다.
3. `main` 아래에 두 함수의 정의를 작성합니다.

??? success "예시 답안"
    ```c
    --8<-- "examples/c-basics/functions-and-headers/practice_solution.c"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/c-basics/functions-and-headers/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 02강에서 `switch`의 `case` 끝에 `break;`를 쓰지 않으면 어떤 일이 벌어지나요?"
    ??? success "정답과 해설"
        일치한 `case`를 실행한 뒤 다음 `case`의 코드까지 이어서 실행되는 fall-through가 발생합니다.

??? question "Q2. `void inc(int x) { x++; }`를 정의하고 `int a = 5; inc(a);`를 실행한 뒤 `a`의 값은?"
    A) `6`  B) `5`  C) `0`  D) 컴파일 오류

    ??? success "정답과 해설"
        **B**. C는 매개변수를 값으로 복사해 전달(pass-by-value)하므로 `x`를 증가시켜도 호출 쪽 `a`는 `5`로 유지됩니다.

??? question "Q3. C17에서 매개변수가 없는 함수를 정확하게 선언하는 표기는?"
    A) `int get_count(void);`  B) `int get_count(null);`  C) `int get_count(0);`  D) `void get_count;()`

    ??? success "정답과 해설"
        **A**. C17에서는 `(void)`를 적어야 "매개변수가 0개"라는 프로토타입이 됩니다.

??? question "Q4. 헤더 파일(`.h`)에 `#ifndef ... #define ... #endif`를 넣는 주된 이유는?"
    A) 실행 속도를 높이기 위해  B) 같은 헤더가 여러 번 포함될 때 중복 선언을 막기 위해  C) `printf`를 자동 포함하기 위해  D) 경고 옵션을 끄기 위해

    ??? success "정답과 해설"
        **B**. 헤더 가드는 하나의 번역 단위에서 같은 헤더가 여러 번 `#include`되더라도 내용이 한 번만 처리되게 합니다.

??? question "Q5. `main.c`와 `calc.c` 두 소스 파일을 하나로 묶어 실행 파일 `app`을 만드는 기본 컴파일 명령은?"
    ??? success "정답과 해설"
        `cc -Wall -Wextra -std=c17 main.c calc.c -o app`처럼 두 `.c` 파일을 함께 넘겨 컴파일하고 링크합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 함수는 반환형·이름·매개변수 목록으로 정의하며, 매개변수가 없으면 C17에서는 `(void)`를 쓴다.
    2. C의 매개변수 전달은 값 전달(pass-by-value)이므로 호출 쪽 변수의 원본은 바뀌지 않는다.
    3. 호출보다 아래에 정의된 함수는 위에 프로토타입(선언)을 적어야 한다.
    4. 선언은 헤더(`.h`)에 헤더 가드와 함께 두고, 정의는 소스(`.c`)에 둔다.
    5. 여러 `.c` 파일로 나눈 프로그램은 모든 `.c` 파일을 함께 컴파일·링크해 실행 파일을 만든다.

!!! failure "가장 흔한 실수 3가지"
    - 함수 안에서 매개변수를 바꾸면 호출 쪽 변수도 바뀔 것이라 기대한다.
    - 일반 함수 정의를 헤더(`.h`)에 넣어 여러 `.c` 파일 링크 시 중복 정의 오류를 만든다.
    - 비-`void` 함수의 일부 분기에서 `return`을 빠뜨린다.

다음 강의: [04. 배열과 문자열 기초](arrays-and-strings.md)

## 더 읽기

- [cppreference: C 함수 선언과 정의](https://en.cppreference.com/w/c/language/function_declaration)
- [cppreference: `#include` 전처리기 지시자](https://en.cppreference.com/w/c/preprocessor/include)
- [cppreference: 조건부 포함과 헤더 가드](https://en.cppreference.com/w/c/preprocessor/conditional)
