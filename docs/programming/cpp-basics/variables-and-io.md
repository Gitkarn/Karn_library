# 01. 변수, auto, 문자열과 입출력

!!! abstract "이 강의의 핵심 한 줄"
    C++에서는 `int`, `double`, `std::string`으로 값을 다루고 초기값이 분명할 때 `auto`로 타입을 추론한다. `std::cin >>`으로 숫자를 읽은 뒤 `std::getline`으로 한 줄 문자열을 읽을 때는 남은 줄바꿈(`\n`)을 `std::ws`로 비워야 한다.

예상 소요 35분 · 선행 지식 00강 · 확인한 버전 C++20 (GCC 15.2 / Clang)

## 이번 강의의 목표

- `int`, `double`, `std::string` 변수를 선언·초기화하고, 정수 나눗셈과 실수 나눗셈의 차이를 설명한다.
- `auto` 키워드가 컴파일 시점에 타입을 추론하는 규칙과 주의점을 설명한다.
- `std::cin >>`과 `std::getline`을 함께 쓸 때 발생하는 개행 잔류 문제를 `std::ws`로 해결하고 입력 실패를 검사한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```cpp
#include <iostream>
int main() {
    int a = 7, b = 2;
    auto c = 7.0 / b;
    std::cout << (a / b) << '\n';
    std::cout << c << '\n';
    return 0;
}
```

두 출력은 각각 무엇이 될까요? `auto c`의 타입은 무엇으로 결정될까요? 아래 이론에서 확인해 보세요.

## 이론 1. 기본 자료형(`int`, `double`)과 `std::string`

C++ 변수는 선언할 때 어떤 종류의 값을 담을지 타입을 정합니다. 입문에서 가장 자주 쓰는 세 가지 타입입니다.

| 타입 | 담는 값 | 예시 | 참고 |
|---|---|---|---|
| `int` | 정수 | `int count = 3;` | C++20 표준 최소 16비트(-32768~32767 이상), 현대 64비트 PC는 보통 32비트 |
| `double` | 부동소수(실수) | `double price = 12.5;` | 소수점 계산의 기본 선택 |
| `std::string` | 가변 길이 문자열 | `std::string name = "Tea";` | `<string>` 헤더 필요, 큰따옴표 사용 |

정수 둘을 나누면 소수 이하가 버려져 정수 몫만 남습니다(`7 / 2`는 `3`). 실수 몫이 필요하면 피연산자 중 하나를 `double`로 둡니다(`7.0 / 2`는 `3.5`).

함수 안의 `int`·`double` 지역 변수는 초기화하지 않으면 미정 값이 들어가며, 이를 읽으면 **정의되지 않은 동작(UB)**입니다. `std::string`은 빈 문자열(`""`)로 자동 초기화되지만, 모든 변수는 선언 시 초기화하는 편이 안전합니다.

!!! warning "흔한 오해"
    `int`가 어떤 환경에서나 항상 32비트라고 생각하기 쉽습니다. C++ 표준은 최소 너비(16비트 이상)만 보장하므로, 정확한 비트 수가 필요할 때는 `<cstdint>`의 `std::int32_t` 같은 고정 너비 정수형을 씁니다.

## 이론 2. `auto` 타입 추론

`auto`는 초기값을 보고 **컴파일 시점**에 타입을 결정합니다. 동적 타입이 아니라 정적 타입을 컴파일러가 대신 적어 줍니다.

```cpp
auto count = 42;       // int
auto ratio = 3.5;      // double
auto total = 3 * 12.5; // double
```

`auto`에는 초기값이 필요합니다(`auto x;`는 오류). `const int limit = 10;`의 `const`는 대입을 막고, `int& alias = count;`의 `&`는 `count`의 별명을 만듭니다. `auto copy = limit;`은 수정 가능한 복사본, `const auto& view = count;`는 읽기 전용 참조입니다.

!!! warning "흔한 오해"
    `auto s = "Hello";`는 `std::string`이 아니라 `const char*`로 추론됩니다. `std::string`이 필요하면 `std::string s = "Hello";`처럼 타입을 명시하세요.

## 이론 3. `std::cin`, `std::getline`과 흔한 실수

`<iostream>`의 `std::cin >> x`는 앞 공백을 건너뛰고 토큰 하나를 읽습니다. 공백에서 멈추므로 `"Green Tea"`처럼 공백이 든 한 줄은 `<string>`의 `std::getline(std::cin, line)`으로 읽습니다.

입문자가 자주 겪는 함정은 **`std::cin >>` 직후 `std::getline`을 부르는 경우**입니다.

1. `std::cin >> count;`는 숫자만 읽고, 엔터(`'\n'`)는 입력 버퍼에 **그대로 남깁니다**.
2. 이어서 `std::getline(std::cin, item);`을 부르면 버퍼의 `'\n'`을 바로 만나 **빈 문자열 `""`**을 읽고 끝납니다.
3. 해결책은 `std::getline(std::cin >> std::ws, item)`으로 앞선 공백·줄바꿈을 비운 뒤 읽는 것입니다(줄 앞 공백을 보존해야 하면 `std::cin.ignore(...)` 사용).

숫자 대신 `abc`가 들어오면 스트림이 실패 상태가 되므로 `if (!(std::cin >> count >> unit_price))`로 꼭 검사합니다. 소수 자릿수 고정은 `<iomanip>`의 `std::fixed << std::setprecision(2)`을 씁니다.

!!! warning "흔한 오해"
    `std::cin >> x`가 실패해도 기본 설정에서는 예외가 나지 않고 스트림만 실패 상태가 되어 이후 입력이 무시됩니다. 반드시 `if (!(std::cin >> x))`로 검사하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/cpp-basics-run-intro.md"

macOS·Linux 셸(bash, zsh)에서는 `<`로 `.stdin` 파일을 넘길 수 있습니다(PowerShell은 `Get-Content ... | .\target\demo.exe`). 파일 입력은 화면에 글자가 찍히지 않아 프롬프트 뒤에 바로 다음 출력이 이어집니다.

```bash
mkdir -p target
c++ -Wall -Wextra -std=c++20 examples/cpp-basics/variables-and-io/demo.cpp -o target/demo
./target/demo < examples/cpp-basics/variables-and-io/demo.stdin
```

```cpp
--8<-- "examples/cpp-basics/variables-and-io/demo.cpp"
```

입력 파일(`demo.stdin`)은 첫 줄 `3 12.5`, 둘째 줄 `Green Tea`입니다. 실행 결과입니다.

```text
--8<-- "examples/cpp-basics/variables-and-io/demo.expected"
```

확인할 것: `std::cin >>` 뒤에 남은 `'\n'`을 `std::ws`가 건너뛰어 `Green Tea` 한 줄을 공백 포함 그대로 읽습니다. `auto total = count * unit_price;`는 `double`로 추론됩니다.

## 직접 해 보기

**독서 기록과 읽기 속도**를 계산하는 프로그램을 완성해 봅니다. 뼈대의 `TODO`를 채우세요. 입력 `120 2.5`와 `Modern C++ Guide`에 대한 목표 출력은 `도서: Modern C++ Guide (120쪽, 2.5시간)`과 `읽기 속도: 48.00쪽/시간`입니다. `(void)pages;` 등은 미사용 변수 경고를 막기 위한 줄이므로 구현 후 지웁니다.

```cpp
--8<-- "examples/cpp-basics/variables-and-io/practice_starter.cpp"
```

1. `if (!(std::cin >> pages >> hours))`로 숫자를 읽고 실패하면 `return 1;`로 종료합니다.
2. `if (!std::getline(std::cin >> std::ws, title))`로 공백이 포함된 제목 한 줄을 읽습니다.
3. `auto rate = pages / hours;`를 계산해 `std::fixed`와 `std::setprecision`으로 출력합니다.

??? success "예시 답안"
    ```cpp
    --8<-- "examples/cpp-basics/variables-and-io/practice_solution.cpp"
    ```

    `120 2.5`와 `Modern C++ Guide`를 입력했을 때의 실행 결과입니다.

    ```text
    --8<-- "examples/cpp-basics/variables-and-io/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 00강에서 배운 `-Wall -Wextra -std=c++20` 옵션을 붙이면 어떤 점이 좋은가요?"
    ??? success "정답과 해설"
        C++20 표준으로 컴파일을 고정하면서, 초기화하지 않은 변수나 쓰지 않는 변수 같은 흔한 실수를 컴파일 단계에서 경고로 미리 잡아 줍니다.

??? question "Q2. `int a = 7; std::cout << (a / 2);`의 출력은 무엇일까요?"
    A) `3`  B) `3.5`  C) `4`  D) 컴파일 오류

    ??? success "정답과 해설"
        **A**. `a`와 `2`가 모두 `int`이므로 정수 나눗셈이 수행되어 소수 부분이 버려진 `3`이 출력됩니다.

??? question "Q3. `auto x = 42; auto y = 3.5;`에서 `x`와 `y`의 타입으로 맞는 것은?"
    A) 둘 다 `double`  B) `x`는 `int`, `y`는 `double`  C) 실행 시점에 바뀐다  D) 컴파일 오류

    ??? success "정답과 해설"
        **B**. `auto`는 컴파일 시점에 초기값의 타입을 추론하므로 정수 리터럴 `42`는 `int`, 부동소수 리터럴 `3.5`는 `double`이 됩니다.

??? question "Q4. 입력이 `42\nHello World\n`일 때 `std::cin >> n; std::getline(std::cin, line);`을 실행하면 `line`에는 무엇이 저장될까요?"
    A) `"Hello World"`  B) `""` (빈 문자열)  C) `"42"`  D) `"\n"`

    ??? success "정답과 해설"
        **B**. `std::cin >> n`이 `'\n'`을 버퍼에 남겨 두어 `std::getline`이 빈 문자열을 읽고 끝납니다. `std::getline(std::cin >> std::ws, line)`으로 해결합니다.

??? question "Q5. `std::cin >> v`에 사용자가 `abc`를 입력했을 때 `if (!(std::cin >> v))`는 참일까요, 거짓일까요?"
    ??? success "정답과 해설"
        **참(`true`)**입니다. 정수로 변환할 수 없는 입력이 오면 `std::cin`이 실패 상태가 되어 불리언 평가 시 `false`가 되므로, `!`를 붙인 조건이 참이 됩니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 기본 타입은 정수 `int`, 실수 `double`, 문자열 `std::string`이며 변수는 선언 시 초기화한다.
    2. 정수 둘의 나눗셈(`7 / 2`)은 몫만 남기고, `double`이 섞이면(`7.0 / 2`) 실수로 계산된다.
    3. `auto`는 초기값으로 컴파일 시점에 타입을 추론하며, 문자열 리터럴은 `const char*`가 됨에 주의한다.
    4. `std::cin >>` 뒤에 `std::getline`을 쓸 때는 `std::cin >> std::ws`로 남은 줄바꿈을 비운다.
    5. `if (!(std::cin >> x))`로 입력 성공 여부를 확인해 잘못된 입력을 걸러 낸다.

!!! failure "가장 흔한 실수 3가지"
    - `std::cin >>` 뒤에 바로 `std::getline`을 불러 빈 문자열을 읽는다.
    - `auto s = "Hello";`가 `std::string`이라고 착각한다.
    - 초기화하지 않은 `int`/`double` 지역 변수를 읽거나 입력 실패를 검사하지 않는다.

다음 강의: [02. 조건문과 반복문 (C++)](conditionals-and-loops.md)

## 더 읽기

- [cppreference: C++ 기본 타입 (Fundamental types)](https://en.cppreference.com/w/cpp/language/types)
- [cppreference: `auto` 타입 추론](https://en.cppreference.com/w/cpp/language/auto)
- [cppreference: `std::getline`과 `std::ws`](https://en.cppreference.com/w/cpp/string/basic_string/getline)
