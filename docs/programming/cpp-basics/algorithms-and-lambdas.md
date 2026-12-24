# 06. 표준 알고리즘과 람다 맛보기

!!! abstract "이 강의의 핵심 한 줄"
    `<algorithm>`의 `std::sort`·`std::find`·`std::count_if`와 람다 표현식을 조합하면, 직접 반복문을 짜지 않고도 의도가 분명한 코드를 작성할 수 있다.

예상 소요 45분 · 선행 지식 05강 · 확인한 버전 C++20 (GCC 15.2 / Clang)

## 이번 강의의 목표

- `std::sort`, `std::find`, `std::count_if`에 반복자 구간 `[begin, end)`를 전달해 사용한다.
- 람다 표현식의 기본 문법(`[캡처](매개변수) { 본문 }`)과 비교자·조건자(predicate) 작성을 익힌다.
- 값 캡처(`[x]`, `[=]`)와 참조 캡처(`[&x]`, `[&]`)의 차이, 그리고 참조 캡처의 수명 주의사항을 설명한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```cpp
int x = 10;
auto by_val = [x]() { return x; };
auto by_ref = [&x]() { return x; };
x = 25;
std::cout << by_val() << ' ' << by_ref() << '\n';
```

위 코드는 어떤 두 숫자를 출력할까요? `x`가 `25`로 바뀐 시점이 람다 **생성 이후**라는 점에 주목해 예측한 뒤 아래 이론에서 확인해 보세요.

## 이론 1. `<algorithm>`의 핵심 함수 세 가지

표준 라이브러리 `<algorithm>`은 컨테이너 자체가 아니라 **반복자 구간 `[first, last)`**을 받아 동작합니다. 덕분에 `std::vector`, `std::array` 등 여러 컨테이너에 같은 함수를 쓸 수 있습니다.

| 함수 | 역할 | 반환값 |
|---|---|---|
| `std::sort(first, last [, comp])` | 구간을 정렬(기본 오름차순 `<`) | `void` |
| `std::find(first, last, value)` | `value`와 같은 첫 원소 탐색 | 찾은 반복자 또는 `last` |
| `std::count_if(first, last, pred)` | 조건자 `pred(elem)`가 참인 원소 수 | `difference_type`(정수) |

`std::find`가 원소를 찾지 못하면 끝 반복자(`v.end()`)를 반환하므로, 역참조(`*it`) 전에 반드시 `if (it != v.end())`로 확인해야 합니다.

!!! warning "흔한 오해"
    `std::sort`의 사용자 정의 비교자에서 `<=`나 `>=`를 써도 된다고 생각하기 쉽습니다. C++20 표준은 비교자가 **엄격한 약한 순서(strict weak ordering)**를 만족할 것을 요구하므로, 같은 값 `a`에 대해 `comp(a, a)`는 반드시 `false`여야 합니다. `<=`나 `>=`를 쓰면 정의되지 않은 동작(UB)이 발생하므로 항상 `<` 또는 `>`를 사용하세요.

## 이론 2. 람다 표현식 기초

**람다(lambda)**는 이름 없이 그 자리에서 바로 만들어 전달하는 함수 객체입니다. 기본 형태는 `[캡처](매개변수) { 본문 }`입니다.

```cpp
// 내림차순 비교자 람다
std::sort(scores.begin(), scores.end(),
          [](int a, int b) { return a > b; });
```

반환 타입은 본문의 `return` 문에서 자동으로 추론되며, 필요하면 `-> 반환타입`으로 명시할 수 있습니다. 람다를 변수에 저장할 때는 각 람다가 고유한 익명 타입을 가지므로 `auto`로 받습니다.

!!! warning "흔한 오해"
    람다를 변수에 저장하려면 항상 `std::function`을 써야 한다고 생각하기 쉽습니다. `std::function`은 타입 소거 비용이 들므로, 같은 스코프에서 바로 쓰거나 템플릿 알고리즘에 넘길 때는 `auto`로 받는 편이 빠르고 간결합니다.

## 이론 3. 캡처 `[=]`/`[&]`와 참조 수명 주의

람다 바깥의 지역 변수를 본문에서 쓰려면 대괄호 `[]` 안에 **캡처(capture)**를 지정합니다.

- **값 캡처 (`[x]`, `[=]`)**: 람다가 **만들어지는 시점**의 값을 복사해 보관합니다. 이후 바깥 변수가 바뀌어도 람다 안의 복사본은 변하지 않습니다.
- **참조 캡처 (`[&x]`, `[&]`)**: 바깥 변수의 참조를 보관합니다. 람다 안에서 바깥 변수의 최신 값을 읽거나 수정할 수 있습니다.

실무와 입문 단계 모두에서 `[=]`나 `[&]`로 주변 변수를 통째로 캡처하기보다 `[cutoff]`, `[&total]`처럼 **필요한 변수만 명시적으로 캡처**하는 편이 의도가 명확하고 버그를 줄입니다.

!!! warning "흔한 오해"
    참조 캡처(`[&]` 또는 `[&x]`)를 쓴 람다를 함수 밖으로 반환하거나 스레드·콜백에 오래 저장해도 안전하다고 생각하기 쉽습니다. 원래 지역 변수의 수명이 끝나면 람다 안의 참조는 **매달린 참조(dangling reference)**가 되어 호출 시 정의되지 않은 동작(UB)을 일으킵니다. 람다가 현재 스코프를 벗어나 살아남아야 한다면 반드시 **값 캡처**를 사용하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/cpp-basics-run-intro.md"

```bash
mkdir -p target
c++ -Wall -Wextra -std=c++20 examples/cpp-basics/algorithms-and-lambdas/demo.cpp -o target/demo
./target/demo
```

```cpp
--8<-- "examples/cpp-basics/algorithms-and-lambdas/demo.cpp"
```

실행 결과입니다.

```text
--8<-- "examples/cpp-basics/algorithms-and-lambdas/demo.expected"
```

확인할 것: `std::sort`에 `[](int a, int b) { return a > b; }`를 넘겨 내림차순 정렬하고, `std::count_if`에는 `[cutoff]` 값 캡처를, `std::for_each`에는 `[&total]` 참조 캡처를 현재 스코프 안에서 안전하게 사용합니다.

## 직접 해 보기

상품 가격 목록 `prices`를 표준 알고리즘과 람다로 처리해 봅니다.

```cpp
--8<-- "examples/cpp-basics/algorithms-and-lambdas/practice_starter.cpp"
```

1. `std::sort`와 람다 비교자(`>`)로 `prices`를 내림차순 정렬합니다.
2. `std::count_if`와 `[limit]` 값 캡처로 `limit` 이상인 가격의 개수를 구합니다.
3. `std::find`로 `1800`을 찾아 `it != prices.end()` 여부로 존재를 출력합니다.

??? success "예시 답안"
    ```cpp
    --8<-- "examples/cpp-basics/algorithms-and-lambdas/practice_solution.cpp"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/cpp-basics/algorithms-and-lambdas/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 05강에서 `const T&` 매개변수로 받은 객체에서 호출할 수 있는 멤버 함수의 조건은?"
    ??? success "정답과 해설"
        매개변수 목록 뒤에 `const` 한정자가 붙은 `const` 멤버 함수만 호출할 수 있습니다.

??? question "Q2. `std::sort`의 비교자 람다로 올바른 것은?"
    A) `[](int a, int b) { return a <= b; }`  B) `[](int a, int b) { return a >= b; }`  C) `[](int a, int b) { return a > b; }`  D) `[](int a, int b) { return a == b; }`

    ??? success "정답과 해설"
        **C**. `std::sort`는 엄격한 약한 순서를 요구하므로 `comp(a, a)`가 항상 `false`여야 합니다. `<=`, `>=`, `==`는 이 조건을 어겨 UB가 됩니다.

??? question "Q3. `std::find(v.begin(), v.end(), 99)`가 `99`를 찾지 못했을 때 반환하는 값은?"
    A) `nullptr`  B) `-1`  C) `v.begin()`  D) `v.end()`

    ??? success "정답과 해설"
        **D**. 탐색 실패 시 구간의 끝 반복자 `v.end()`를 반환하므로, 역참조 전에 `it != v.end()`를 확인해야 합니다.

??? question "Q4. '먼저 예측해 보기' 코드(`x = 10` 후 `by_val`, `by_ref` 생성, 이후 `x = 25`)의 출력은?"
    A) `10 10`  B) `10 25`  C) `25 10`  D) `25 25`

    ??? success "정답과 해설"
        **B**. 값 캡처 `[x]`는 생성 시점 값 `10`을 복사하고, 참조 캡처 `[&x]`는 변경된 `x`의 값 `25`를 읽습니다.

??? question "Q5. 함수 안에서 지역 변수를 `[&]`로 캡처한 람다를 반환하면 왜 위험한가요?"
    ??? success "정답과 해설"
        함수가 반환되면 지역 변수의 수명이 끝나므로, 람다 내부의 참조가 매달린 참조(dangling reference)가 되어 호출 시 정의되지 않은 동작(UB)이 발생합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `<algorithm>` 함수는 반복자 구간 `[begin, end)`를 받아 다양한 컨테이너에서 재사용할 수 있다.
    2. `std::sort` 비교자는 엄격한 약한 순서(`comp(a, a) == false`)를 지켜 `<` 또는 `>`만 사용한다.
    3. `std::find` 결과는 역참조 전에 반드시 `it != v.end()`로 확인한다.
    4. `[x]`/`[=]`는 생성 시점의 값 복사, `[&x]`/`[&]`는 바깥 변수 참조다.
    5. 참조 캡처 람다가 참조 대상보다 오래 살면 UB이므로, 스코프를 벗어나는 람다는 값 캡처를 쓴다.

!!! failure "가장 흔한 실수 3가지"
    - `std::sort` 비교자에 `<=`나 `>=`를 적어 엄격한 약한 순서 위반(UB)을 만든다.
    - `std::find` 반환값을 `v.end()`와 비교하지 않고 바로 `*it`로 역참조한다.
    - 지역 변수를 `[&]`로 캡처한 람다를 함수 밖으로 반환해 매달린 참조를 만든다.

다음 강의: [07. 파일 입출력, 예외, 스마트 포인터 맛보기](files-exceptions-and-smart-pointers.md)

## 더 읽기

템플릿·표준 라이브러리 단계에서는 알고리즘의 복잡도, 람다의 클로저 타입·`mutable`·제네릭 람다, 범위를 받는 알고리즘과 뷰를 이어서 학습합니다.

- [4단계 22. 알고리즘](../cpp/algorithms.md) · [4단계 23. 람다](../cpp/lambdas.md) · [4단계 25. Ranges](../cpp/ranges.md)
- [cppreference: Algorithms library](https://en.cppreference.com/w/cpp/algorithm)
- [cppreference: Lambda expressions](https://en.cppreference.com/w/cpp/language/lambda)
