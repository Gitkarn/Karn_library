# 07. 파일 입출력, 예외, 스마트 포인터 맛보기

!!! abstract "이 강의의 핵심 한 줄"
    파일 스트림(`std::ofstream`/`std::ifstream`), 예외(`try`/`catch`), 스마트 포인터(`std::unique_ptr`)는 모두 RAII 원칙으로 자원과 오류를 안전하게 다룬다.

예상 소요 45분 · 선행 지식 06강 · 확인한 버전 C++20 (GCC 15.2 / Clang)

## 이번 강의의 목표

- `std::ofstream`과 `std::ifstream`으로 파일을 쓰고 읽으며, 스트림 상태 검사와 RAII 자동 닫기를 적용한다.
- `throw`와 `try`/`catch (const std::exception&)`로 오류를 안전하게 처리한다.
- `std::make_unique`로 `std::unique_ptr`을 만들고, 복사 불가·`std::move` 이동 소유권 규칙을 설명한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```cpp
auto p = std::make_unique<int>(7);
auto q = std::move(p);
std::cout << (p == nullptr) << ' ' << *q << '\n';
```

`std::move(p)` 이후 `p == nullptr`는 `1`(참)일까요 `0`(거짓)일까요? `std::unique_ptr`의 단독 소유권 규칙을 떠올리며 예측한 뒤 아래 이론에서 확인해 보세요.

## 이론 1. 파일 입출력 (`<fstream>`)과 RAII

C++에서 파일 쓰기는 `std::ofstream`, 읽기는 `std::ifstream`을 사용합니다(`std::cout`·`std::cin`과 같은 `<<`, `std::getline` 인터페이스를 공유합니다).

- **열기 확인**: 파일이 없거나 권한이 없으면 스트림이 실패 상태가 되므로, 사용 전 `if (!out)` 또는 `if (!in)`으로 확인합니다.
- **자동 닫기(RAII)**: 파일 스트림 객체는 스코프 `{ ... }`를 벗어날 때 소멸자가 자동으로 파일을 닫아 줍니다. 예외가 발생해도 파일 핸들이 새지 않습니다.
- **줄 단위 읽기**: `while (std::getline(in, line))`은 EOF나 오류에 도달하면 자연스럽게 종료합니다.

!!! warning "흔한 오해"
    `while (!in.eof())`로 파일 끝까지 읽는 패턴을 쓰면 마지막 줄이 두 번 처리되거나 빈 값이 읽히는 버그가 생깁니다. `eof()`는 **읽기 시도가 실패한 뒤**에야 참이 되므로, 항상 `while (std::getline(in, line))`처럼 읽기 표현식 자체를 조건으로 쓰세요.

## 이론 2. 예외 처리 (`try` / `catch`)

복구할 수 없는 오류나 전제 조건 위반을 알릴 때 `<stdexcept>`의 표준 예외(`std::invalid_argument`, `std::runtime_error` 등)를 `throw`로 던지고, 호출 측에서 `try`/`catch`로 잡습니다.

```cpp
try {
    int r = divide(10, 0);
    std::cout << r << '\n';
} catch (const std::exception& e) {
    std::cout << "caught: " << e.what() << '\n';
}
```

예외는 반드시 **`const std::exception&`처럼 `const` 참조로 잡아야** 합니다. 값으로 잡으면(`catch (std::exception e)`) 파생 예외 타입 정보가 잘리는 **객체 슬라이싱(object slicing)**이 일어나고 불필요한 복사가 발생합니다.

!!! warning "흔한 오해"
    예외는 C++의 모든 오류 상황에서 무조건 써야 한다고 생각하기 쉽습니다. 흔히 일어나는 입력 검증이나 탐색 실패(예: `std::find`가 `end()` 반환)는 반환값이나 `std::optional`로 표현하는 편이 낫고, 예외는 정상 흐름을 계속할 수 없는 예외적 오류에 사용합니다.

## 이론 3. 스마트 포인터 (`std::unique_ptr`) 맛보기

동적 메모리(`new`/`delete`)를 직접 다루면 해제 누락(메모리 누수)이나 이중 해제(double free) 버그가 생기기 쉽습니다. 현대 C++에서는 `<memory>`의 **`std::unique_ptr`**과 **`std::make_unique`**로 단일 소유권을 표현합니다.

- `auto p = std::make_unique<int>(42);`는 힙에 `int`를 만들고 `p`가 스코프를 벗어날 때 자동으로 해제합니다.
- `std::unique_ptr`은 **복사가 금지**되어 있습니다(`auto q = p;`는 컴파일 오류). 두 포인터가 같은 메모리를 이중 해제하는 사고를 컴파일 시점에 막기 위해서입니다.
- 소유권을 다른 변수로 넘기려면 `<utility>`의 **`std::move`**를 사용합니다(`auto q = std::move(p);`). 이동 후 원래 포인터 `p`는 `nullptr`이 됩니다.

!!! warning "흔한 오해"
    `std::move(p)`가 메모리의 데이터를 실제로 복사하거나 이동시킨다고 생각하기 쉽습니다. `std::move`는 객체를 이동 가능 상태(rvalue)로 캐스팅할 뿐이며, `std::unique_ptr`의 이동 생성자가 내부 포인터 주소만 넘기고 원래 포인터를 `nullptr`로 비웁니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/cpp-basics-run-intro.md"

```bash
mkdir -p target
c++ -Wall -Wextra -std=c++20 examples/cpp-basics/files-exceptions-and-smart-pointers/demo.cpp -o target/demo
./target/demo
```

```cpp
--8<-- "examples/cpp-basics/files-exceptions-and-smart-pointers/demo.cpp"
```

실행 결과입니다.

```text
--8<-- "examples/cpp-basics/files-exceptions-and-smart-pointers/demo.expected"
```

확인할 것: 임시 파일은 `std::filesystem::temp_directory_path()`에 만들고 `std::filesystem::remove(path)`로 정리합니다. `divide(10, 0)`에서 던진 `std::invalid_argument`를 `const std::exception&`로 잡고, `std::unique_ptr`을 `std::move`로 옮긴 뒤 `p == nullptr`임을 확인합니다.

## 직접 해 보기

임시 파일 입출력, 예외 처리, `std::unique_ptr` 소유권 이동을 한 프로그램에서 연습합니다.

```cpp
--8<-- "examples/cpp-basics/files-exceptions-and-smart-pointers/practice_starter.cpp"
```

1. `std::ofstream`으로 임시 파일에 `"hello"`를 쓰고, `std::ifstream`으로 읽어 출력한 뒤 `std::filesystem::remove`로 삭제합니다.
2. 음수 입력 시 `std::runtime_error`를 던지는 함수를 호출하고 `catch (const std::exception& e)`로 메시지를 출력합니다.
3. `std::make_unique<std::string>("smart")`를 만들고 `std::move`로 소유권을 옮긴 뒤 결과를 출력합니다.

??? success "예시 답안"
    ```cpp
    --8<-- "examples/cpp-basics/files-exceptions-and-smart-pointers/practice_solution.cpp"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/cpp-basics/files-exceptions-and-smart-pointers/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 06강에서 지역 변수를 `[&]`로 캡처한 람다를 함수 밖으로 반환하면 어떤 문제가 생기나요?"
    ??? success "정답과 해설"
        지역 변수의 수명이 끝나 매달린 참조(dangling reference)가 되며, 호출 시 정의되지 않은 동작(UB)이 발생합니다.

??? question "Q2. `std::ifstream`으로 파일의 모든 줄을 안전하게 읽는 관용적 반복문은?"
    A) `while (!in.eof()) { std::getline(in, line); }`  B) `while (std::getline(in, line))`  C) `for (int i = 0; i < in.size(); ++i)`  D) `while (in != nullptr)`

    ??? success "정답과 해설"
        **B**. `std::getline`의 반환 스트림을 조건으로 쓰면 읽기 성공 시에만 본문이 실행됩니다.

??? question "Q3. `catch` 블록에서 표준 예외를 `const std::exception&`로 잡는 이유는?"
    A) 값으로 잡으면 컴파일 오류가 나기 때문에  B) 객체 슬라이싱과 불필요한 복사를 막기 위해  C) 예외 메시지를 수정하기 위해  D) `std::move`를 호출하기 위해

    ??? success "정답과 해설"
        **B**. 값으로 잡으면 파생 예외의 정보가 잘리는 객체 슬라이싱이 발생하므로 항상 `const` 참조로 잡습니다.

??? question "Q4. `auto p = std::make_unique<int>(7);` 이후 `auto q = p;`를 작성하면 어떻게 되나요?"
    A) `p`와 `q`가 같은 메모리를 공유한다  B) 새 `int`가 복사 생성된다  C) 컴파일 오류가 발생한다  D) 런타임 예외가 발생한다

    ??? success "정답과 해설"
        **C**. `std::unique_ptr`은 단독 소유권을 보장하기 위해 복사 생성·복사 대입이 삭제되어 있습니다. 소유권 이전에는 `std::move`를 써야 합니다.

??? question "Q5. `std::ofstream` 객체를 별도의 `close()` 호출 없이 블록 `{ ... }` 안에서 쓰면 파일은 언제 닫히나요?"
    ??? success "정답과 해설"
        블록을 빠져나갈 때 `std::ofstream`의 소멸자가 호출되면서 자동으로 닫힙니다(RAII).

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `std::ofstream`/`std::ifstream`은 열기 성공 여부를 확인하고, RAII로 스코프 종료 시 자동 닫기를 활용한다.
    2. 파일 읽기는 `while (!in.eof())` 대신 `while (std::getline(in, line))`을 쓴다.
    3. 예외는 `catch (const std::exception& e)`처럼 `const` 참조로 잡아 슬라이싱과 복사를 피한다.
    4. 동적 객체는 `new`/`delete` 대신 `std::make_unique`와 `std::unique_ptr`로 관리한다.
    5. `std::unique_ptr`은 복사할 수 없고 `std::move`로만 소유권을 이전하며, 이동된 원본은 `nullptr`이 된다.

!!! failure "가장 흔한 실수 3가지"
    - `while (!in.eof())`를 써서 파일의 마지막 줄을 중복 처리한다.
    - `catch (std::exception e)`처럼 값으로 예외를 잡아 파생 타입 정보를 잃는다.
    - `std::unique_ptr`을 `std::move`로 옮긴 뒤 `nullptr`이 된 원래 포인터를 역참조한다.

## 더 읽기

00~07강으로 현대 C++20의 핵심 문법과 표준 라이브러리 기초를 모두 마쳤습니다. 이제 객체 수명, RAII, 복사·이동 시맨틱, 스마트 포인터 심화, 템플릿, Concepts, Ranges, 동시성까지 다루는 기존 **C++ (심화)** 시리즈로 자연스럽게 이어서 학습할 수 있습니다.

- [C++ (심화) 시리즈 개요](../cpp/index.md)
- [12. RAII (C++ 심화)](../cpp/raii.md) · [15. 스마트 포인터 (C++ 심화)](../cpp/smart-pointers.md) · [24. 예외 (C++ 심화)](../cpp/exceptions.md)
- [C++ 입문 개요로 돌아가기](index.md)
