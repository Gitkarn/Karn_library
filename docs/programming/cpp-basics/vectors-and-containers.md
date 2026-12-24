# 04. std::vector와 표준 컨테이너 첫걸음

!!! abstract "이 강의의 핵심 한 줄"
    크기가 변하는 목록은 `std::vector`, 컴파일 시점 고정 크기는 `std::array`, 키-값 매핑은 `std::map`을 쓰고, `[]`와 `.at()`의 경계 검사·삽입 동작 차이를 구분한다.

예상 소요 45분 · 선행 지식 03강 · 확인한 버전 C++20 (GCC 15.2 / Clang)

## 이번 강의의 목표

- `std::vector`, `std::array`, `std::map`의 용도와 기본 연산(`push_back`, `size`, `contains`)을 구분해 사용한다.
- `[]`와 `.at()`의 경계 검사 차이(`UB` vs `std::out_of_range`)를 설명한다.
- `std::vector::push_back`의 재할당 무효화와 `std::map::operator[]`의 기본 삽입 동작을 피해 안전하게 코드를 작성한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```cpp
std::map<std::string, int> stock = {{"apple", 3}};
int n = stock["orange"];
std::cout << stock.size() << ' ' << n << '\n';
```

`"orange"`는 `stock`에 없는 키입니다. `stock.size()`는 `1`일까요 `2`일까요? `n`에는 어떤 값이 들어갈지 예측한 뒤 아래 이론에서 확인해 보세요.

## 이론 1. `std::vector`와 `std::array`

C++에서 여러 값을 모아 둘 때는 C 스타일 원시 배열(`int a[3]`)보다 표준 컨테이너를 우선합니다.

| 컨테이너 | 헤더 | 크기 결정 시점 | 주요 특징 |
|---|---|---|---|
| `std::vector<T>` | `<vector>` | 실행 중(동적) | `push_back`으로 뒤에 추가, `size()`로 현재 원소 수 확인 |
| `std::array<T, N>` | `<array>` | 컴파일 시점(고정) | 크기 `N` 변경 불가, 포인터로 암시적 붕괴(decay)하지 않음 |

`std::vector`는 원소를 연속 메모리에 저장하며, `push_back` 호출 시 현재 용량(`capacity()`)이 가득 차면 더 큰 메모리를 새로 할당해 원소를 옮깁니다.

!!! warning "흔한 오해"
    `std::vector` 원소의 참조(`int& r = v[0];`)나 반복자를 잡아 둔 뒤 `push_back`을 호출해도 계속 안전하다고 생각하기 쉽습니다. C++20 표준에서는 `push_back` 중 **재할당이 발생하면 기존 원소에 대한 참조·포인터·반복자가 모두 무효화**되며, 무효화된 참조를 사용하면 정의되지 않은 동작(UB)입니다.

## 이론 2. `[]` vs `.at()` 경계 검사

`std::vector`와 `std::array` 모두 인덱스 접근을 위해 `[]`와 `.at()` 두 가지를 제공합니다.

- `v[i]`: 경계 검사를 하지 않습니다. `i >= v.size()`이면 **정의되지 않은 동작(UB)**입니다.
- `v.at(i)`: `i >= v.size()`인지 검사하고, 범위를 벗어나면 `std::out_of_range` 예외를 던집니다.

예외는 실행 도중 오류를 알리는 값입니다. `try` 블록에서 호출한 함수가 예외를 던지면, 그 블록의 나머지 문장을 건너뛰고 타입이 맞는 `catch` 블록에서 처리합니다. `v.at(i)`의 범위 오류는 `catch (const std::out_of_range&)`로 잡을 수 있습니다. 예외 타입은 `<stdexcept>`에 선언되어 있으며, 예외 처리는 07강에서 다시 다룹니다.

성능이 매우 중요한 내부 루프가 아니라면 학습 단계나 외부 입력 인덱스 처리에서는 `.at()`을 쓰거나 `i < v.size()`를 먼저 확인하는 편이 안전합니다.

!!! warning "흔한 오해"
    `v[v.size()]`처럼 범위를 벗어난 인덱스로 접근해도 `0`이나 예외가 나올 것이라고 생각하기 쉽습니다. `operator[]`는 경계 검사를 하지 않으므로 즉시 **정의되지 않은 동작(UB)**이며, 실행할 때마다 우연히 통과하거나 충돌할 수 있습니다.

## 이론 3. `std::map` 기초와 `[]`의 함정

`std::map<Key, Value>`(`<map>`)는 키를 오름차순으로 정렬해 저장하는 연관 컨테이너입니다. 원소가 `N`개일 때 키로 탐색·삽입·삭제하는 시간 복잡도는 `O(log N)`입니다.

- `m.contains(key)` (C++20): 키 존재 여부를 `bool`로 확인하며 컨테이너를 수정하지 않습니다.
- `m.at(key)`: 키가 있으면 값을 참조로 반환하고, 없으면 `std::out_of_range` 예외를 던집니다.
- `m[key]`: 키가 있으면 그 값을 반환하고, **없으면 값 타입의 기본값(`int`는 `0`, `std::string`은 `""`)으로 새 항목을 삽입**한 뒤 참조를 반환합니다.

!!! warning "흔한 오해"
    `std::map`에서 `m["orange"]`로 읽기만 해도 컨테이너 크기가 바뀌지 않는다고 생각하기 쉽습니다. `operator[]`는 없는 키를 조회하는 순간 기본값 항목을 자동 삽입하므로, `const std::map`에서는 `[]`를 호출할 수 없고 읽기 전용 조회에는 `contains()`와 `at()` 또는 `find()`를 사용해야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/cpp-basics-run-intro.md"

```bash
mkdir -p target
c++ -Wall -Wextra -std=c++20 examples/cpp-basics/vectors-and-containers/demo.cpp -o target/demo
./target/demo
```

```cpp
--8<-- "examples/cpp-basics/vectors-and-containers/demo.cpp"
```

실행 결과입니다.

```text
--8<-- "examples/cpp-basics/vectors-and-containers/demo.expected"
```

확인할 것: `scores.at(10)`은 `std::out_of_range` 예외로 안전하게 잡히고, `stock["orange"]`를 읽은 직후 `stock.size()`가 `3`에서 `4`로 늘어납니다.

## 직접 해 보기

`std::vector`, `std::array`, `std::map`을 한 번씩 사용해 크기·합계·안전 조회를 구현해 봅니다.

```cpp
--8<-- "examples/cpp-basics/vectors-and-containers/practice_starter.cpp"
```

1. `nums`에 `10`, `20`, `30`을 `push_back`으로 추가하고 `size()`와 합계를 출력합니다.
2. `fixed.at(1)`의 값을 출력합니다.
3. `versions.contains("python")` 결과를 출력하고, `versions.at("cpp")`와 최종 `versions.size()`를 출력합니다.

??? success "예시 답안"
    ```cpp
    --8<-- "examples/cpp-basics/vectors-and-containers/practice_solution.cpp"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/cpp-basics/vectors-and-containers/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 03강에서 큰 `std::vector<int>`를 함수에 전달해 합계만 계산할 때 가장 권장되는 매개변수 형태는?"
    ??? success "정답과 해설"
        `const std::vector<int>&`입니다. 벡터 전체를 복사하지 않으면서 원본 수정도 방지합니다.

??? question "Q2. 크기가 3인 `std::vector<int> v = {1, 2, 3};`에서 `v.at(5)`를 호출하면 어떻게 되나요?"
    A) `0`을 반환한다  B) 마지막 원소 `3`을 반환한다  C) `std::out_of_range` 예외가 발생한다  D) 컴파일 오류가 발생한다

    ??? success "정답과 해설"
        **C**. `.at()`은 런타임 경계 검사를 수행해 범위를 벗어나면 `std::out_of_range` 예외를 던집니다. 반면 `v[5]`는 경계 검사 없이 정의되지 않은 동작(UB)입니다.

??? question "Q3. `std::array<int, 3>`과 `std::vector<int>`의 차이로 올바른 것은?"
    A) `std::array`는 `push_back`으로 크기를 늘릴 수 있다  B) `std::array`는 크기가 컴파일 시점에 고정된다  C) `std::vector`는 `.size()`를 제공하지 않는다  D) 둘 다 키-값 쌍을 저장한다

    ??? success "정답과 해설"
        **B**. `std::array<T, N>`은 크기 `N`이 컴파일 시점에 고정되므로 `push_back`이 없고, 둘 다 `.size()`를 제공합니다.

??? question "Q4. `std::map<std::string, int> m = {{"a", 1}};`에서 `int x = m["b"];` 실행 직후 `m.size()`와 `x`는?"
    A) `size == 1, x == 0`  B) `size == 2, x == 0`  C) 예외 발생  D) 컴파일 오류

    ??? success "정답과 해설"
        **B**. `std::map::operator[]`는 키 `"b"`가 없으면 기본값 `0`을 삽입하고 그 참조를 반환하므로 크기가 `2`가 됩니다.

??? question "Q5. `std::vector` 원소의 참조를 저장한 뒤 `push_back`을 호출하면 왜 위험할 수 있나요?"
    ??? success "정답과 해설"
        `push_back` 시 현재 용량(`capacity()`)이 부족하면 새 메모리로 재할당이 일어나 기존 원소의 참조·포인터·반복자가 모두 무효화되기 때문입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 동적 크기는 `std::vector`, 컴파일 시점 고정 크기는 `std::array`, 정렬된 키-값 매핑은 `std::map`을 쓴다.
    2. `[]`는 경계 검사가 없어 범위 밖 접근이 UB이고, `.at()`은 `std::out_of_range` 예외를 던진다.
    3. `std::vector::push_back`은 재할당 시 기존 참조·포인터·반복자를 무효화할 수 있다.
    4. `std::map::operator[]`는 없는 키를 조회하면 기본값 항목을 자동 삽입한다.
    5. `std::map`에서 삽입 없이 확인하려면 C++20의 `contains()`와 `at()`(또는 `find()`)을 사용한다.

!!! failure "가장 흔한 실수 3가지"
    - `v[v.size()]`처럼 마지막 유효 인덱스(`size() - 1`)를 넘어 `[]`로 접근해 UB를 만든다.
    - `std::map`에서 키 존재 확인을 `if (m[k] != 0)`으로 작성해 없는 키를 불필요하게 삽입한다.
    - `std::vector` 원소 참조를 잡아 둔 상태에서 `push_back`을 호출한 뒤 그 참조를 계속 사용한다.

다음 강의: [05. 클래스와 객체 기초](classes-and-objects.md)

## 더 읽기

표준 컨테이너의 자료구조와 반복자 무효화 규칙은 템플릿·표준 라이브러리 단계에서 살펴봅니다.

- [4단계 20. STL 컨테이너 (초안)](../cpp/stl-containers.md)
- [cppreference: `std::vector`](https://en.cppreference.com/w/cpp/container/vector)
- [cppreference: `std::array`](https://en.cppreference.com/w/cpp/container/array)
- [cppreference: `std::map`](https://en.cppreference.com/w/cpp/container/map)
