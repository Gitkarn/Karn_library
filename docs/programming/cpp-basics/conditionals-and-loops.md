# 02. 조건문과 반복문

!!! abstract "이 강의의 핵심 한 줄"
    조건에 따라 흐름을 나누는 `if`/`else`·`switch`와, 컬렉션을 안전하게 순회하는 범위 기반 `for`, 횟수·조건 기반 `for`·`while`, 흐름을 제어하는 `break`·`continue`를 익힌다.

예상 소요 40분 · 선행 지식 01강 · 확인한 버전 C++20 (GCC 15.2 / Clang)

## 이번 강의의 목표

- `if`/`else if`/`else`와 논리 연산자(`&&`, `||`, `!`)의 단락 평가를 이해하고 조건 분기를 작성한다.
- `switch`에서 `break`의 역할과 의도적 fall-through(`[[fallthrough]]`) 및 타입 제약을 설명한다.
- 범위 기반 `for`(값 복사·`const auto&`·`auto&`)와 전통 `for`·`while`, `break`·`continue`를 상황에 맞게 선택한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```cpp
int x = 1, out = 0;
switch (x) {
    case 1: out += 10;
    case 2: out += 20; break;
    default: out += 100; break;
}
std::cout << out << '\n';
```

`out`은 `10`일까요, `30`일까요? `case 1:` 끝에 `break;`가 빠지면 어떤 일이 일어날까요? 아래 이론에서 확인해 보세요.

## 이론 1. `if`/`else`와 `switch`

`if`는 조건식이 `true`일 때 블록을 실행합니다. 여러 조건을 차례로 검사할 때는 `else if`와 `else`를 이어 붙입니다. 논리 연산자 `&&`(그리고)와 `||`(또는)는 **단락 평가(short-circuit)**를 수행해, 왼쪽만으로 결과가 확정되면 오른쪽 식을 평가하지 않습니다.

```cpp
if (count > 0 && total / count >= 60) {
    std::cout << "합격\n";
}
```

값 하나를 여러 정수·문자 상수와 비교할 때는 `switch`가 읽기 좋습니다. 각 `case` 끝에 `break;`를 쓰지 않으면 다음 `case`로 실행이 이어지는 **fall-through**가 일어납니다. 의도적인 fall-through라면 C++17부터 도입된 `[[fallthrough]];` 속성을 적어 경고를 막고 의도를 분명히 합니다.

!!! warning "흔한 오해"
    `switch` 조건에 `std::string`이나 `double`을 넣을 수 있다고 생각하기 쉽습니다. C++20 표준에서 `switch` 조건은 **정수형 또는 열거형(`enum`)**만 허용하므로, 문자열 비교에는 `if`/`else if`를 사용합니다. 또한 `if (x = 5)`처럼 `==` 대신 `=`를 쓰면 대입 결과가 조건이 되므로 `-Wall` 경고를 주의 깊게 보세요.

## 이론 2. 범위 기반 `for`와 전통 `for`·`while`

C++11부터 제공하는 **범위 기반 `for`(range-based for)**는 배열이나 `std::vector` 같은 컨테이너의 원소를 처음부터 끝까지 인덱스 실수 없이 순회합니다.

`<vector>`의 `std::vector`는 같은 타입의 값을 순서대로 담습니다. `std::vector<int> items = {1, 2, 3};`에 `items.push_back(4);`를 실행하면 맨 뒤에 `4`가 추가됩니다.

| 형태 | 동작 | 언제 쓰나 |
|---|---|---|
| `for (auto x : items)` | 원소를 **복사**해 사용 | `int` 등 작은 값만 읽을 때(원본 불변) |
| `for (const auto& x : items)` | 복사 없이 **읽기 전용 참조** | `std::string` 등 큰 원소를 읽을 때(기본 권장) |
| `for (auto& x : items)` | **수정 가능한 참조** | 순회하며 원본 원소를 바꿀 때 |

인덱스가 필요하거나 특정 횟수만큼 반복할 때는 전통 `for (int i = 0; i < n; ++i)`, 종료 조건만 있을 때는 `while (cond)`를 씁니다. `do { ... } while (cond);`는 본문을 최소 한 번 실행한 뒤 조건을 검사합니다.

!!! warning "흔한 오해"
    범위 기반 `for`는 순회할 위치를 나타내는 **반복자(iterator)**로 현재 원소와 끝 위치를 기억합니다. 순회 중 `std::vector`에 `push_back`을 하면 메모리가 그대로여도 이전 끝 반복자를 다시 쓸 수 없습니다. 원소를 지우는 `erase`도 삭제 위치부터 반복자를 무효화합니다. 무효화된 반복자로 계속 순회하면 **정의되지 않은 동작(UB)**이므로, 순회가 끝난 뒤 원소를 추가하거나 삭제하세요.

## 이론 3. `break`와 `continue`

- `break`: **가장 안쪽** 반복문(또는 `switch`)을 즉시 빠져나옵니다. 중첩 반복문에서 바깥 반복문까지 한 번에 나가지는 않습니다.
- `continue`: 현재 반복의 나머지 본문을 건너뛰고 **다음 반복**으로 넘어갑니다. `while`문에서 `continue`를 쓸 때는 조건을 바꾸는 갱신문을 건너뛰어 무한 루프에 빠지지 않도록 주의합니다.

!!! warning "흔한 오해"
    중첩 `for`문 안쪽에서 `break`를 쓰면 바깥 `for`문까지 한꺼번에 종료된다고 생각하기 쉽습니다. `break`는 **가장 안쪽** 반복문(또는 `switch`) 하나만 종료하므로, 바깥 반복문까지 멈추려면 상태 변수(`bool found = false;`)를 두거나 별도 함수로 분리해 `return`하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/cpp-basics-run-intro.md"

```bash
mkdir -p target
c++ -Wall -Wextra -std=c++20 examples/cpp-basics/conditionals-and-loops/demo.cpp -o target/demo
./target/demo
```

```cpp
--8<-- "examples/cpp-basics/conditionals-and-loops/demo.cpp"
```

실행 결과입니다.

```text
--8<-- "examples/cpp-basics/conditionals-and-loops/demo.expected"
```

확인할 것: `999`를 만나면 `break`로 반복이 멈춰 뒤의 `100`은 처리되지 않습니다. `-1`은 `continue`로 건너뛰고, `case 10:`은 `[[fallthrough]];`로 `case 9:`와 같은 `'A'` 등급을 공유합니다.

## 직접 해 보기

기온 목록 `temps`에서 유효한 측정값만 집계하는 프로그램을 완성해 봅니다. `-999`를 만나면 반복을 중단(`break`)하고, 음수 기온은 건너뜁니다(`continue`). 유효 측정 건수, 25도 이상인 날의 수, 그리고 전통 `for`문으로 구한 `1`부터 `valid_count`까지의 합을 출력하세요.

```cpp
--8<-- "examples/cpp-basics/conditionals-and-loops/practice_starter.cpp"
```

1. `for (const auto& t : temps)` 안에서 `t == -999`이면 `break`, `t < 0`이면 `continue`를 실행합니다.
2. 유효한 값마다 `++valid_count`를 하고, `t >= 25`이면 `++hot_count`를 늘립니다.
3. `for (int i = 1; i <= valid_count; ++i)`로 합 `sum_idx`를 구해 출력합니다.

??? success "예시 답안"
    ```cpp
    --8<-- "examples/cpp-basics/conditionals-and-loops/practice_solution.cpp"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/cpp-basics/conditionals-and-loops/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 01강에서 `std::cin >>` 직후 `std::getline`을 호출할 때 빈 문자열이 읽히는 문제를 어떻게 해결했나요?"
    ??? success "정답과 해설"
        `std::getline(std::cin >> std::ws, line)`처럼 `std::ws`로 버퍼에 남은 줄바꿈(`'\n'`)과 선행 공백을 건너뛴 뒤 한 줄을 읽습니다.

??? question "Q2. `x = 1`일 때 `case 1: out += 10;` 뒤에 `break;` 없이 `case 2: out += 20; break;`가 이어지면 `out`은 얼마가 되나요?"
    A) `10`  B) `20`  C) `30`  D) `130`

    ??? success "정답과 해설"
        **C**. `break;`가 없으므로 `case 1` 실행 후 `case 2`로 fall-through되어 `10 + 20 = 30`이 됩니다. 의도한 동작이라면 `[[fallthrough]];`를 명시합니다.

??? question "Q3. `std::vector<int> nums = {1, 2, 3};`의 각 원소를 10배로 바꾸려면 어떤 범위 기반 `for`를 써야 하나요?"
    A) `for (auto v : nums)`  B) `for (const auto& v : nums)`  C) `for (auto& v : nums)`  D) 모두 동일하다

    ??? success "정답과 해설"
        **C**. `auto v`는 복사본만 바꾸어 원본이 변하지 않고, `const auto& v`는 수정할 수 없습니다. 원본을 수정하려면 `auto& v`를 사용합니다.

??? question "Q4. `for (int i = 1; i <= 5; ++i)`에서 `i == 2`일 때 `continue`, `i == 4`일 때 `break`하고 나머지 `i`를 모두 더하면 합계는 얼마인가요?"
    A) `4`  B) `6`  C) `8`  D) `15`

    ??? success "정답과 해설"
        **A**. `i = 1`이 더해지고, `i = 2`는 건너뛰며, `i = 3`이 더해진 뒤 `i = 4`에서 반복이 즉시 종료되므로 `1 + 3 = 4`입니다.

??? question "Q5. 범위 기반 `for`로 `std::vector`를 순회하는 도중에 `push_back`으로 원소를 추가하면 왜 위험한가요?"
    ??? success "정답과 해설"
        메모리가 재할당되면 모든 반복자가 무효화되고, 재할당이 없어도 반복문이 처음 기억한 끝 반복자는 무효화됩니다. 그 반복자를 사용해 순회하면 **정의되지 않은 동작(UB)**입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `&&`와 `||`는 왼쪽만으로 결과가 정해지면 오른쪽을 평가하지 않는 단락 평가를 수행한다.
    2. `switch`는 정수·열거형만 허용하며, 각 `case` 끝에 `break;`를 쓰거나 의도적 fall-through에 `[[fallthrough]];`를 표시한다.
    3. 범위 기반 `for`는 읽기 전용일 때 `const auto&`, 원본을 바꿀 때 `auto&`를 사용한다.
    4. 범위 기반 `for` 순회 중 `std::vector`의 원소를 추가·삭제하면 반복자가 무효화될 수 있으며, 무효화된 반복자를 사용하면 UB다.
    5. `break`는 가장 안쪽 반복문/`switch`를 종료하고, `continue`는 현재 반복만 건너뛴다.

!!! failure "가장 흔한 실수 3가지"
    - `switch`에서 `break;`를 실수로 빠뜨려 원치 않는 fall-through를 일으킨다.
    - `for (auto x : vec)`로 값을 바꿨다고 착각하지만 실제로는 복사본만 수정된다.
    - 범위 기반 `for` 도중에 `push_back`/`erase`로 컨테이너 크기를 변경한다.

다음 강의: [03. 함수와 참조 기초](functions-and-references.md)

## 더 읽기

- [cppreference: `switch` 문](https://en.cppreference.com/w/cpp/language/switch)
- [cppreference: 범위 기반 `for` 문 (Range-based for)](https://en.cppreference.com/w/cpp/language/range-for)
- [cppreference: `[[fallthrough]]` 속성](https://en.cppreference.com/w/cpp/language/attributes/fallthrough)
