# 03. 함수와 참조 기초

!!! abstract "이 강의의 핵심 한 줄"
    함수의 매개변수는 목적에 따라 값(`T`), 수정용 참조(`T&`), 읽기 전용 참조(`const T&`)로 나누어 전달하고, 기본 인자와 함수 오버로딩으로 호출을 간결하게 만든다.

예상 소요 40분 · 선행 지식 02강 · 확인한 버전 C++20 (GCC 15.2 / Clang)

## 이번 강의의 목표

- 값 전달(`T`), 참조 전달(`T&`), 상수 참조 전달(`const T&`)의 차이를 설명하고 상황에 맞게 선택한다.
- 기본 인자(default argument)를 오른쪽 매개변수부터 지정하는 규칙을 적용한다.
- 함수 오버로딩의 기본 원리와 반환 타입만 다른 오버로딩이 불가한 이유를 설명한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```cpp
void add_val(int x) { x += 10; }
void add_ref(int& x) { x += 10; }
int score = 70;
add_val(score);
std::cout << score << ' ';
add_ref(score);
std::cout << score << '\n';
```

출력되는 두 숫자는 각각 무엇일까요? `add_val`과 `add_ref`의 `&` 하나 차이가 어떤 결과를 만들지 예측한 뒤 아래 이론에서 확인해 보세요.

## 이론 1. 값 전달(`T`) vs 참조 전달(`T&`, `const T&`)

C++에서 **참조(reference)**는 기존 변수에 붙이는 또 하나의 이름(별칭)입니다. 선언할 때 반드시 초기화해야 하며, 한 번 바인딩된 참조는 다른 변수를 가리키도록 바꿀 수 없습니다.

| 전달 방식 | 문법 예시 | 동작 | 권장 용도 |
|---|---|---|---|
| 값 전달 | `void f(int x)` | 인자를 **복사**해 전달 | `int`·`double` 등 작은 기본 타입 |
| 참조 전달 | `void f(int& x)` | 원본 변수를 **직접 참조** | 함수가 호출자의 변수를 수정해야 할 때 |
| `const` 참조 | `void f(const std::string& s)` | 복사 없이 **읽기 전용 참조** | `std::string`·`std::vector` 등 큰 객체를 읽을 때 |

`int&` 같은 비-`const` 참조는 임시 값이나 리터럴(`add_ref(10)`)에 바인딩할 수 없습니다. 반면 `const T&`는 임시 객체와 리터럴에도 바인딩할 수 있어 읽기 전용 매개변수의 표준 선택입니다.

!!! warning "흔한 오해"
    함수 안에서 만든 지역 변수를 `int&`로 반환하면 효율적이라고 생각하기 쉽습니다. 함수가 끝나면 지역 변수는 소멸하므로 이를 가리키는 참조는 **매달린 참조(dangling reference)**가 되며, 읽거나 쓰면 **정의되지 않은 동작(UB)**입니다. 지역 계산 결과는 값으로 반환하세요.

## 이론 2. 기본 인자(Default Arguments)

매개변수에 기본값을 적어 두면 호출할 때 해당 인자를 생략할 수 있습니다.

```cpp
std::string make_badge(const std::string& name, int stars = 1);
```

`make_badge("Mina")`는 `stars`를 `1`로 채워 호출하고, `make_badge("Mina", 3)`은 `3`을 전달합니다. 기본 인자는 반드시 **오른쪽 끝 매개변수부터** 연속해서 지정해야 합니다(`void f(int a = 1, int b)`는 컴파일 오류). 또한 함수 선언과 정의를 나눌 때는 **선언에만** 기본 인자를 적고 정의에는 반복하지 않습니다.

!!! warning "흔한 오해"
    선언과 정의 양쪽에 같은 기본 인자를 적어 두면 더 안전하다고 생각하기 쉽습니다. C++20 표준에서는 같은 스코프에서 기본 인자를 중복 지정하면 컴파일 오류가 발생하므로, 헤더(선언)에만 한 번 적으세요.

## 이론 3. 함수 오버로딩(Overloading) 맛보기

C++에서는 **매개변수의 개수나 타입이 다르면** 같은 이름의 함수를 여러 개 정의할 수 있습니다. 컴파일러가 호출 시점의 인자 타입과 개수를 보고 알맞은 함수를 선택합니다.

```cpp
int area(int side) { return side * side; }
int area(int width, int height) { return width * height; }
```

!!! warning "흔한 오해"
    반환 타입만 다르게 함수를 오버로딩할 수 있다고 생각하기 쉽습니다. C++20 표준에서는 **반환 타입만 다른 오버로딩은 컴파일 오류**입니다(`int f(); double f();` 불가). 또한 `void g(int); void g(double);`에 `g(3.5L)`이나 `g(1L)`처럼 여러 후보로 암시적 변환이 동등하게 가능한 인자를 넘기면 **모호한 호출(ambiguous call)** 오류가 발생합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

`make_badge`는 양수 `stars`를 `<cstddef>`의 `std::size_t`로 변환합니다. 크기나 원소 개수에 쓰이는 부호 없는 정수 타입입니다.

--8<-- "snippets/lesson/cpp-basics-run-intro.md"

```bash
mkdir -p target
c++ -Wall -Wextra -std=c++20 examples/cpp-basics/functions-and-references/demo.cpp -o target/demo
./target/demo
```

```cpp
--8<-- "examples/cpp-basics/functions-and-references/demo.cpp"
```

실행 결과입니다.

```text
--8<-- "examples/cpp-basics/functions-and-references/demo.expected"
```

확인할 것: `add_bonus_by_value`는 복사본만 바꿔 `score`가 `70`으로 유지되지만, `add_bonus_by_ref`는 원본을 `80`으로 바꿉니다. `show`는 인자 타입에 따라 `int`·`double`·`const std::string&` 버전이 자동 선택됩니다.

## 직접 해 보기

세 가지 함수를 완성해 봅니다: 제자리 범위 보정 `clamp_in_place(int& value, int low, int high)`, 기본 인자를 쓰는 `repeat_tag(const std::string& text, int times = 2)`, 그리고 오버로딩된 `area(int side)`와 `area(int width, int height)`.

```cpp
--8<-- "examples/cpp-basics/functions-and-references/practice_starter.cpp"
```

1. `clamp_in_place`에서 `value < low`이면 `value = low`, `value > high`이면 `value = high`로 원본을 수정합니다.
2. `repeat_tag`에서 `const std::string& text`를 복사 없이 받아 `times`번 `[text]`를 공백으로 이어 반환합니다.
3. `area(int side)`와 `area(int width, int height)`를 정의하고 `main`에서 호출해 결과를 출력합니다.

??? success "예시 답안"
    ```cpp
    --8<-- "examples/cpp-basics/functions-and-references/practice_solution.cpp"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/cpp-basics/functions-and-references/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 02강에서 `std::vector<std::string>`의 원소를 수정하지 않고 읽기만 할 때 가장 권장되는 범위 기반 `for` 형태는 무엇인가요?"
    ??? success "정답과 해설"
        `for (const auto& s : items)`입니다. 문자열을 불필요하게 복사하지 않으면서 원본이 실수로 수정되는 것도 막아 줍니다.

??? question "Q2. 큰 `std::string`을 함수로 넘겨 내용만 읽고 싶을 때 가장 적절한 매개변수 선언은?"
    A) `std::string s`  B) `std::string& s`  C) `const std::string& s`  D) `int s`

    ??? success "정답과 해설"
        **C**. `const std::string&`는 문자열을 복사하지 않고 읽기 전용으로 참조하며, 문자열 리터럴 같은 임시 객체도 받을 수 있습니다.

??? question "Q3. 다음 중 C++20에서 올바른 함수 오버로딩 쌍은 어느 것인가요?"
    A) `int f(int); double f(int);`  B) `int f(int); int f(double);`  C) `void f(int a = 1, int b);`  D) 모두 올바르다

    ??? success "정답과 해설"
        **B**. 매개변수 타입(`int` vs `double`)이 다르므로 올바른 오버로딩입니다. A는 반환 타입만 달라 컴파일 오류이고, C는 기본 인자가 오른쪽 끝부터 지정되지 않아 오류입니다.

??? question "Q4. `void inc(int& x) { ++x; }`를 `inc(10);`처럼 리터럴로 호출하면 어떻게 되나요?"
    A) `11`이 반환된다  B) 정상 실행되지만 아무 일도 없다  C) 컴파일 오류  D) 런타임 오류

    ??? success "정답과 해설"
        **C**. 비-`const` 참조(`int&`)는 임시 값이나 리터럴(`10`)에 바인딩할 수 없으므로 컴파일 오류가 발생합니다.

??? question "Q5. 함수 내부의 지역 변수를 `int&`로 반환하면 왜 안 되나요?"
    ??? success "정답과 해설"
        함수가 반환되는 순간 지역 변수의 수명이 끝나므로, 반환된 참조는 이미 파괴된 메모리를 가리키는 매달린 참조(dangling reference)가 되어 사용 시 **정의되지 않은 동작(UB)**을 일으킵니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 작은 기본 타입은 값(`T`), 원본 수정은 참조(`T&`), 큰 객체 읽기는 상수 참조(`const T&`)로 전달한다.
    2. 참조는 선언 시 반드시 초기화해야 하며 다른 변수로 다시 바인딩할 수 없다.
    3. 기본 인자는 오른쪽 끝 매개변수부터 지정하고, 선언과 정의가 나뉘면 선언에만 적는다.
    4. 함수 오버로딩은 매개변수의 개수나 타입으로 구분하며, 반환 타입만 다른 오버로딩은 불가하다.
    5. 지역 변수의 참조를 반환하면 매달린 참조(UB)가 되므로 값으로 반환한다.

!!! failure "가장 흔한 실수 3가지"
    - 원본을 바꾸려는데 `&`를 빠뜨려 값 전달로 복사본만 수정한다.
    - 큰 `std::string`/`std::vector`를 습관적으로 값 전달해 불필요한 복사를 만든다.
    - 반환 타입만 다른 오버로딩을 시도하거나 지역 변수의 참조를 반환한다.

다음 강의: [04. `std::vector`와 표준 컨테이너 첫걸음](vectors-and-containers.md)

## 더 읽기

값 카테고리, 오버로드 해석 순위, 우측값 참조는 핵심 언어 단계에서 이어서 학습합니다.

- [2단계 03. 함수](../cpp/functions.md) · [2단계 04. 오버로딩](../cpp/overloading.md) · [2단계 05. 참조](../cpp/references.md)
- [cppreference: 참조 선언 (Reference declaration)](https://en.cppreference.com/w/cpp/language/reference)
- [cppreference: 기본 인자 (Default arguments)](https://en.cppreference.com/w/cpp/language/default_arguments)
- [cppreference: 함수 오버로딩 (Function overloading)](https://en.cppreference.com/w/cpp/language/overload_resolution)
