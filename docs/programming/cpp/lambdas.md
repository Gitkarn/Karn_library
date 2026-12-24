# 23. 람다

[22강 알고리즘](algorithms.md)의 작업 목록 A(2), B(1), C(2), D(3)을 다시 사용한다. 정렬·검색·제거의 범위와 반환 규칙은 그대로 적용한다. 이번에는 조건을 람다로 작성하고, 검색할 우선순위를 런타임에 바꿔 본다.

## 학습 목표

- 캡처 목록, 매개변수, 본문을 구분하고 일반 비교 함수를 람다로 바꾼다.
- 값과 참조 캡처에서 원본을 바꾼 뒤 어떤 값이 읽히는지 예측한다.
- 지역 값을 담아 반환하는 클로저를 만들고 참조 사용 시 대상의 수명을 확인한다.
- `mutable` 값 캡처를 사용한 클로저의 상태와 그 복사본의 상태를 구분한다.

## 핵심 개념

### 호출할 수 있는 객체 만들기

람다 식 `[캡처 목록](매개변수) { 본문 }`을 평가하면 클로저(closure) 객체가 생긴다. 객체 이름 뒤에 괄호를 붙여 일반 함수처럼 호출할 수 있다. 예제의 `[](const Task& left, const Task& right) { return left.priority < right.priority; }`는 바깥의 지역 상태가 필요 없어 캡처 목록이 비어 있다. `left`와 `right`는 각 호출이 넘겨주는 매개변수다. 비교 기준은 22강의 `by_priority`와 같다.

### 스냅샷 만들기와 현재 값 읽기

| 캡처 | 생성할 때 일어나는 일 | `target = 4` 이후 |
| --- | --- | --- |
| `[target]` | 현재 정수 값 `2`를 클로저 안에 복사한다. | 저장된 `2`를 사용해 A를 찾는다. |
| `[&target]` | 바깥 지역 변수 `target`을 참조한다. | 살아 있는 변수의 현재 값 `4`를 읽고 끝 반복자를 얻는다. |

참조 캡처에서 중요한 것은 클로저가 참조를 사용하는 시점의 대상 수명이다. 여기서는 검색 호출이 `target`의 범위 안에서 끝난다. 지역 변수의 수명이 끝난 뒤 그 변수를 읽는 클로저 호출은 정의되지 않은 동작을 일으킨다.

### 함수에서 조건을 반환하기

`make_below(2)`는 `threshold`의 값 복사본을 담은 클로저를 반환한다. 함수가 끝나 매개변수 `threshold`가 사라져도 클로저가 보관한 정수는 사용할 수 있다. 따라서 `remove_if`에서 우선순위 `2` 미만인 B를 골라낸다. 다른 기준이 필요하면 `make_below(3)`처럼 정수를 바꿔 호출한다.

포인터처럼 대상을 가리키는 값을 복사하면 클로저에는 포인터 값이 들어간다. 그 포인터가 가리키는 대상의 수명은 별도로 관리해야 한다. 이 예제는 정수를 직접 복사하므로 그런 의존이 없다.

## 실행 예제

정렬 결과를 22강과 비교하고, 두 검색의 조건이 각각 어느 값을 사용하는지 표시한다.

```cpp
--8<-- "examples/cpp/23.cpp"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/23.cpp -o "$lab_dir/lambdas"
"$lab_dir/lambdas"
```

```text
--8<-- "examples/cpp/expected/23.txt"
```

## 시스템 및 CPU 관점

각 람다 식에는 고유한 이름 없는 클로저 타입이 있다. 값으로 캡처한 정수는 클로저의 데이터 멤버에 저장된다. 참조 캡처의 구체적 저장 방식과 클로저의 크기는 구현에 따라 달라질 수 있다. 비교나 검색에 넘긴 클로저의 호출은 컴파일러가 인라인할 수 있다. 호출의 형태만으로 실제 명령 수나 실행 시간을 계산할 수 없다. [N4861 [expr.prim.lambda.closure]](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.lambda.closure) · [N4861 [expr.prim.lambda.capture]](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.lambda.capture)

## 심화 교재

기본적으로 람다의 호출 연산자는 `const`다. 매개변수 목록 뒤에 `mutable`을 붙이면 값 캡처의 복사본을 호출 중에 고칠 수 있다. 클로저를 명시적으로 복사하면, 이 예제처럼 정수 멤버를 가진 경우 복사 시점의 값을 보관하는 별도 객체가 생긴다. 표준 알고리즘은 함수 객체를 복사할 수 있다. 따라서 비교나 검색의 조건을 클로저 내부의 호출 횟수에 의존시키면 결과를 신뢰할 수 없다. 호출 횟수와 개별 복사본의 상태를 관찰하려면 아래처럼 직접 호출한다. [N4861 [algorithms.requirements]](https://timsong-cpp.github.io/cppwp/n4861/algorithms.requirements)

## 실습 및 해설

각 실습은 독립적으로 실행한다. 사본과 새 파일의 빌드에는 위와 같은 컴파일 옵션을 쓴다.

??? question "초급. 원본 변경을 보는 조건 고르기"
    `cp examples/cpp/23.cpp "$lab_dir/target.cpp"`로 사본을 만든다. `target = 4;`를 `target = 3;`으로 바꾸고 두 검색을 비교한다.

    ??? success "해설"
        `snapshot: A`는 그대로고 `current: D`가 된다. 값 캡처는 생성할 때의 2를, 참조 캡처는 검색할 때의 3을 사용한다. 두 검색 모두 `target`의 수명 안에서 실행된다.

??? question "중급. 반환한 조건 재사용하기"
    `cp examples/cpp/23.cpp "$lab_dir/filter.cpp"`로 사본을 만든다. `below_two`의 이름을 두 사용 위치에서 `below_three`로 바꾸고 `make_below(3)`을 호출한다. 검색 단계와 삭제 단계의 출력을 예측한다.

    ??? success "해설"
        검색은 이전과 같다. 반환된 조건은 3을 보관해 B, A, C를 제거 대상으로 고른다. `after remove_if: size=4 kept=1`에 이어 `after erase: size=1 ids: D`가 나온다. 조건 호출은 `make_below`가 끝난 뒤에 일어나도 유효하다.

??? question "고급. mutable 클로저의 상태 복사하기"
    아래를 `"$lab_dir/closure.cpp"`에 저장해 빌드한다. `next`를 한 번 호출한 시점에 `copy`를 만든다. 두 클로저를 각각 호출하고 바깥 정수의 값도 확인한다.

    ```cpp
    #include <iostream>

    int main() {
        int threshold = 2;
        auto next = [threshold]() mutable { return ++threshold; };
        std::cout << "next: " << next() << '\n';
        auto copy = next;
        std::cout << "next: " << next() << '\n';
        std::cout << "next: " << next() << '\n';
        std::cout << "copy: " << copy() << '\n';
        std::cout << "outer: " << threshold << '\n';
    }
    ```

    ??? success "해설"
        `next: 3`, `next: 4`, `next: 5`, `copy: 4`, `outer: 2` 순서다. `copy`가 만들어질 때의 내부 값은 3이다. 이후 두 객체의 정수는 각각 바뀐다. 원본 `threshold`는 2를 유지한다.

## 확인 퀴즈

??? question "Q1. 정렬 람다의 []가 비어 있어도 우선순위를 읽을 수 있는 이유는?"
    ??? success "정답과 해설"
        정렬이 호출할 때 두 `Task`를 매개변수로 전달한다. 우선순위는 각 인자의 멤버에 들어 있다.

??? question "Q2. target을 1로 변경하면 두 검색에서 어떤 작업을 찾는가?"
    ??? success "정답과 해설"
        값 캡처는 priority 2인 A를 찾는다. 참조 캡처는 현재 값 1을 읽어 B를 찾는다.

??? question "Q3. make_below가 threshold를 참조 캡처한 채 반환하면 어떤 문제가 생기는가?"
    ??? success "정답과 해설"
        함수가 반환할 때 매개변수의 수명이 끝난다. 이후 그 참조를 읽으면 정의되지 않은 동작이다. 반환 뒤에도 정수 기준이 필요하므로 예제는 값을 캡처한다.

??? question "Q4. 고급 실습에서 값 캡처를 그대로 두고 mutable을 지우면?"
    ??? success "정답과 해설"
        호출 연산자가 `const`가 되어 `++threshold`로 클로저 내부의 캡처 멤버를 바꿀 수 없다. 컴파일 오류가 발생한다.

??? question "Q5. 상태를 바꾸는 클로저를 알고리즘에 넘기면 원본 클로저가 호출 횟수를 기록하는가?"
    ??? success "정답과 해설"
        알고리즘이 받은 함수 객체와 알고리즘 안의 복사본이 각각 상태를 가질 수 있다. 원본 클로저의 값이나 특정 복사본의 호출 횟수에 의존할 수 없다.

[24. 예외 (초안)](exceptions.md)에서는 함수가 실패를 예외로 알릴 때 호출부가 어떻게 처리하는지 살펴본다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 원문](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [expr.prim.lambda.closure] — 클로저 타입과 호출 연산자](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.lambda.closure)
- [N4861 [expr.prim.lambda.capture] — 값·참조 캡처와 수명](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.lambda.capture)
- [N4861 [basic.life] — 객체 수명](https://timsong-cpp.github.io/cppwp/n4861/basic.life)
- [N4861 [algorithms.requirements] — 알고리즘의 함수 객체 요구 사항](https://timsong-cpp.github.io/cppwp/n4861/algorithms.requirements)
