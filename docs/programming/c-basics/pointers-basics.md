# 05. 포인터 첫걸음

!!! abstract "이 강의의 핵심 한 줄"
    포인터 변수는 주소를 저장한다. `&`로 주소를 얻고 `*`로 대상에 접근한다. 역참조하려면 포인터가 수명이 끝나지 않은 올바른 타입의 객체를 가리켜야 한다.

예상 소요 40분 · 선행 지식 04강 · 확인한 버전 C17 (GCC 15.2 / Clang)

## 이번 강의의 목표

- 주소 연산자(`&`)와 역참조 연산자(`*`)로 포인터를 선언하고 가리키는 값을 읽거나 바꾼다.
- 가리킬 대상이 없는 포인터를 `NULL`로 초기화하고, 역참조 전에 `NULL`일 가능성을 확인한다.
- 함수에 변수의 주소를 넘겨 호출 쪽 변수를 수정하고, 배열과 포인터의 차이를 구분한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```c
#include <stdio.h>
int main(void) {
    int x = 10;
    int *p = &x;
    *p = 25;
    printf("%d\n", x);
    return 0;
}
```

`printf`는 `10`을 출력할까요, `25`를 출력할까요? 아래 이론에서 확인해 보세요.

## 이론 1. 주소 연산자 `&`와 역참조 연산자 `*`

변수가 저장되는 메모리 위치를 **주소(address)**로 나타냅니다. 포인터 변수에는 주소를 담을 수 있습니다.

```c
int x = 10;
int *p = &x;   /* &x: 변수 x의 주소. p는 "int를 가리키는 포인터" */
*p = 25;       /* *p: p가 가리키는 대상(x)에 25를 저장 */
```

- `int *p`는 `int`를 가리키는 포인터를 선언합니다.
- `*p`는 `p`가 가리키는 객체에 접근합니다. 이 연산을 **역참조(dereference)**라고 합니다. `*p = 25;`로 `x`가 `25`로 바뀝니다.

!!! warning "흔한 오해"
    `int* a, b;`에서 `a`는 `int *`이고 `b`는 `int`입니다. `*`는 선언하는 이름마다 붙습니다. `int *a;`처럼 한 줄에 하나씩 선언하면 구분하기 쉽습니다.

## 이론 2. `NULL` 포인터와 안전한 역참조

가리킬 대상이 정해졌으면 그 주소로 초기화합니다. 아직 대상이 없으면 **`NULL`**로 초기화합니다. `<stddef.h>`, `<stdio.h>` 등에 정의된 `NULL`을 포인터에 대입하면 어떤 객체도 가리키지 않는 널 포인터가 됩니다.

```c
int *maybe = NULL;
if (maybe != NULL) {
    printf("%d\n", *maybe);
}
```

!!! warning "흔한 오해"
    `NULL`을 검사하면 어떤 포인터든 안전하다고 생각하기 쉽습니다. 함수 안에서 `int *p;`로 선언하고 값을 대입하기 전에는 `p != NULL` 검사에서도 초기화되지 않은 값을 읽어 **정의되지 않은 동작(UB)**이 발생합니다. `NULL`을 역참조해도 UB입니다. 대상 객체의 수명이 끝나면 그 객체를 가리키던 포인터 값은 불확정이 되므로, 그 값으로 널 검사를 하지 않습니다.

## 이론 3. 함수에 주소를 넘겨 값 바꾸기

03강에서 C 함수는 인자를 값으로 복사해 받는(pass-by-value) 규칙을 배웠습니다. 호출 쪽 변수를 함수 안에서 바꾸려면, 변수 값 대신 **변수의 주소**를 넘깁니다.

```c
static void swap_ints(int *a, int *b) {
    if (a == NULL || b == NULL) {
        return;
    }
    int temp = *a;
    *a = *b;
    *b = temp;
}
```

파일 범위 함수의 `static`은 내부 연결을 부여합니다. `swap_ints`라는 이름은 현재 번역 단위(헤더 등을 포함해 전처리한 소스)에서만 이 함수를 가리킵니다.

복사한 주소를 `*a`, `*b`로 역참조해 호출 쪽 변수(`left`, `right`)의 값을 바꿉니다.

!!! warning "흔한 오해"
    포인터를 넘기면 C가 참조 전달(pass-by-reference)로 바뀐다고 생각하기 쉽습니다. 실제로는 주소 값 자체가 복사되어 전달되므로, 함수 안에서 `a = NULL;`처럼 포인터 변수 자체를 바꿔도 호출 쪽의 포인터는 바뀌지 않습니다.

## 이론 4. 배열과 포인터는 같지 않다

배열 이름은 대부분의 표현식에서 첫 번째 원소를 가리키는 포인터로 자동 변환(**배열 붕괴, array-to-pointer decay**)됩니다. 그래서 `int *first = nums;`처럼 쓸 수 있고 `*first`는 `nums[0]`, `*(first + 1)`은 `nums[1]`과 같습니다.

하지만 **배열과 포인터는 같은 타입이 아닙니다**. C17 표준에서 배열은 다음 경우에 포인터로 붕괴하지 않습니다.

- `sizeof(nums)`: 포인터 크기(`sizeof(int *)`)가 아니라 배열 전체 바이트 크기(`원소 수 * sizeof(int)`)를 돌려줍니다.
- `&nums`: `int *`가 아니라 "배열 전체를 가리키는 포인터"(`int (*)[3]`)가 됩니다.
- 문자열 리터럴로 `char` 배열을 초기화할 때도 포인터로 붕괴하지 않습니다.

포인터 연산 규칙, `const` 포인터, 이중 포인터, `void *` 등 더 깊은 주제는 [2단계 07. 포인터](../c/pointers.md)에서 이어서 다룹니다.

!!! warning "흔한 오해"
    "배열은 곧 포인터다"라고 외워 두면 함수 매개변수로 받은 `int *p`에 `sizeof(p) / sizeof(p[0])`을 써서 길이를 구하려다 틀리게 됩니다. 배열을 함수에 넘길 때는 원소 개수(`size_t count`)도 함께 전달해야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/c-basics-run-intro.md"

```bash
mkdir -p target
cc -Wall -Wextra -std=c17 examples/c-basics/pointers-basics/demo.c -o target/demo
./target/demo
```

```c
--8<-- "examples/c-basics/pointers-basics/demo.c"
```

실행 결과입니다.

```text
--8<-- "examples/c-basics/pointers-basics/demo.expected"
```

확인할 것: `swap_ints(&left, &right)` 호출 뒤 `left`와 `right`의 값이 바뀌었고, `first`는 `nums`의 첫 원소 주소를 받아 `*(first + 1)`로 둘째 원소에 접근했습니다.

## 직접 해 보기

포인터 매개변수를 사용해 점수를 더하는 `add_bonus(int *score, int bonus)`와 두 수의 최솟값·최댓값을 함께 돌려주는 `min_max(int a, int b, int *out_min, int *out_max)`를 작성합니다. 목표 출력은 `점수: 85`, `최소: 9, 최대: 18`입니다.

```c
--8<-- "examples/c-basics/pointers-basics/practice_starter.c"
```

1. `add_bonus`에서 `score == NULL`이면 바로 `return;`하고, 아니면 `*score += bonus;`를 실행합니다.
2. `min_max`에서 `out_min == NULL || out_max == NULL`이면 바로 `return;`하고, 작은 값을 `*out_min`, 큰 값을 `*out_max`에 저장합니다.
3. `main`에서 `add_bonus(&score, 15);`와 `min_max(18, 9, &lo, &hi);`를 호출해 결과를 출력합니다.

??? success "예시 답안"
    ```c
    --8<-- "examples/c-basics/pointers-basics/practice_solution.c"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/c-basics/pointers-basics/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 04강에서 `char s[] = "Hi";`일 때 `strlen(s)`가 `2`인데 `sizeof(s)`가 `3`인 이유는?"
    ??? success "정답과 해설"
        문자열 끝에 자동으로 붙는 널 문자 `'\0'`은 `strlen`에는 포함되지 않지만 `sizeof`가 재는 배열 전체 크기에는 포함되기 때문입니다.

??? question "Q2. `int v = 5; int *p = &v; *p = 12;`를 실행한 뒤 `v`의 값은?"
    A) `5`  B) `12`  C) `0`  D) 컴파일 오류

    ??? success "정답과 해설"
        **B**. `p`가 `v`의 주소를 가리키므로 `*p = 12;`는 `v`의 값을 `12`로 바꿉니다.

??? question "Q3. `int *p = NULL;` 상태에서 `*p`를 읽으면 어떤 일이 벌어지나요?"
    A) `0`이 안전하게 반환된다  B) 컴파일러가 자동으로 건너뛴다  C) 정의되지 않은 동작(UB)이다  D) `p`에 새 메모리가 자동 할당된다

    ??? success "정답과 해설"
        **C**. `NULL` 포인터 역참조는 C 표준에서 정의되지 않은 동작(UB)이므로 역참조 전 `p != NULL` 검사가 필요합니다.

??? question "Q4. `int a[4] = {1, 2, 3, 4}; int *p = a;`에서 `sizeof(a)`와 `sizeof(p)`에 대한 설명으로 맞는 것은?"
    A) 항상 같다  B) `sizeof(a)`는 배열 전체 크기(`4 * sizeof(int)`), `sizeof(p)`는 포인터 크기(`sizeof(int *)`)다  C) `sizeof(a)`는 항상 `4`다  D) `sizeof(p)`는 `16`이다

    ??? success "정답과 해설"
        **B**. 배열은 `sizeof`의 피연산자일 때 포인터로 붕괴하지 않으므로 배열 전체 바이트 크기를 돌려줍니다.

??? question "Q5. 함수가 호출 쪽 변수 두 개에 결과를 함께 돌려주고 싶을 때 포인터 매개변수를 어떻게 활용하나요?"
    ??? success "정답과 해설"
        호출 쪽에서 결과 변수의 주소(`&lo`, `&hi`)를 넘기고, 함수는 `NULL` 여부를 확인한 뒤 `*out_min = ...; *out_max = ...;`처럼 역참조해 값을 기록합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `&x`는 변수 `x`의 주소를 얻고, `*p`는 포인터 `p`가 가리키는 대상에 접근한다.
    2. 당장 가리킬 대상이 없는 포인터는 `NULL`로 초기화하고 역참조 전에 `NULL`을 검사한다.
    3. 함수에 주소를 넘기면 역참조를 통해 호출 쪽 변수를 수정하거나 여러 결과를 돌려줄 수 있다.
    4. 배열은 대부분의 표현식에서 첫 원소 포인터로 붕괴하지만, `sizeof`·단항 `&`·문자열 리터럴 초기화에서는 붕괴하지 않는다.
    5. 포인터 심화 주제는 [2단계 07. 포인터](../c/pointers.md)에서 이어서 학습할 수 있다.

!!! failure "가장 흔한 실수 3가지"
    - 초기화하지 않은 포인터를 비교에 사용하거나 `NULL` 포인터를 역참조한다.
    - 함수에 `swap_ints(left, right)`처럼 주소(`&`) 대신 값 자체를 넘겨 컴파일 오류를 만든다.
    - "배열은 포인터와 완전히 같다"고 오해해 함수 매개변수 포인터에 `sizeof`로 배열 길이를 구하려 한다.

다음 강의: [06. 구조체와 파일 입출력](structs-and-files.md)

## 더 읽기

- [2단계 07. 포인터](../c/pointers.md)
- [cppreference: 포인터 선언](https://en.cppreference.com/w/c/language/pointer)
- [cppreference: `NULL`](https://en.cppreference.com/w/c/types/NULL)
