# 14. 이동

[13. 복사](copying.md)에서는 원본을 유지하면서 독립적인 값을 만들었다. 이번에는 [12. RAII](raii.md)의 파일처럼 소유자가 하나인 자원의 정리 책임을 다른 객체로 넘겨 보자. 점수 목록처럼 복사 가능한 값도 원본을 더 이상 그대로 보존할 필요가 없으면 이동을 선택할 수 있다.

## 학습 목표

- `std::move`로 식을 변환하는 줄과 이동 생성·대입으로 실제 값이나 소유권을 넘기는 줄을 구분한다.
- 이름 있는 `T&&` 변수와 `const` 객체에서 복사와 이동 중 어느 연산을 호출하는지 예측한다.
- 이동한 원본에 어떤 연산을 해도 되는지 타입의 계약에서 확인하고, `noexcept`가 예외 안전성에 미치는 영향을 설명한다.

## 핵심 개념

### `std::move`와 실제 이동 연산

`std::move(source)`는 **기존 객체를 가리키는 식을 xvalue로 바꾸는 캐스트**다. xvalue는 우측값(rvalue)의 한 종류로, 다른 코드가 이 객체의 자원을 재사용할 수 있음을 나타낸다. `std::move`를 호출하는 것만으로는 새 객체가 생기거나 기존 객체가 비워지지 않는다. 그 결과를 새 객체의 초기화나 기존 객체의 대입에 넘기면, 그때 선택된 생성자나 대입 연산자가 실제 동작을 수행한다. [N4861 [forward]](https://timsong-cpp.github.io/cppwp/n4861/forward) · [N4861 [basic.lval]](https://timsong-cpp.github.io/cppwp/n4861/basic.lval)

| 코드 | 예제에서 일어나는 일 |
|---|---|
| `Trace&& named = std::move(source);` | `named`를 기존 `source`에 연결한다. 생성자와 대입 연산자는 호출되지 않는다. |
| `Trace copied = named;` | 이름 `named`를 그대로 쓰면 lvalue이므로 복사 생성자를 호출한다. |
| `Trace moved = std::move(named);` | 새 `moved`를 선언하며 초기화하므로 이동 생성자 `Trace(Trace&&)`를 호출한다. |
| `copied = std::move(moved);` | 이미 있는 `copied`에 대입하므로 이동 대입 연산자 `operator=(Trace&&)`를 호출한다. |

`T&&`는 참조를 선언할 때 쓰는 타입이다. 참조에 이름을 붙이면 그 이름을 읽는 식은 lvalue다. 이동 생성자의 매개변수 `source`도 이름을 읽으면 lvalue인 예다. 멤버에 다시 이동 연산을 요청하려면 그 멤버를 `std::move(source.member)`처럼 넘긴다. 예제에서는 정수 값을 받아 오고 원본에 `-1`을 기록하기 위해 `std::exchange`를 쓴다. `operator=`는 대상 객체를 가리키는 `*this`를 참조로 반환한다. [N4861 [basic.lval]](https://timsong-cpp.github.io/cppwp/n4861/basic.lval) · [N4861 [class.copy.ctor]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.ctor) · [N4861 [class.copy.assign]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.assign) · [N4861 [utility.exchange]](https://timsong-cpp.github.io/cppwp/n4861/utility.exchange)

### `const` 객체에 `std::move`를 쓰면?

`const Trace fixed{9};`에 `std::move(fixed)`를 쓰면 결과는 `const Trace&&`를 반환하는 호출 식이다. `const`가 유지되므로 이 결과는 원본을 수정할 수 있는 `Trace&&` 매개변수에 연결할 수 없다. 예제에는 `const Trace&`를 받는 복사 연산이 있으므로 복사 생성과 복사 대입이 호출된다. 복사가 삭제된 `std::unique_ptr<int>`를 `const` 객체에서 같은 방식으로 초기화하려 하면 컴파일에 실패한다. [N4861 [forward]](https://timsong-cpp.github.io/cppwp/n4861/forward) · [N4861 [dcl.init.ref]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.ref) · [N4861 [over.ics.rank]](https://timsong-cpp.github.io/cppwp/n4861/over.ics.rank) · [N4861 [unique.ptr.single]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single)

### 이동한 원본을 어디까지 사용할 수 있는가?

이 예제처럼 살아 있는 객체에서 다른 객체로 이동한 뒤에도 원본의 수명은 계속된다. 원본을 어떻게 다시 쓸 수 있는지는 타입과 연산의 계약을 확인한다.

- **표준 라이브러리의 일반 보장.** 별도 규정이 없으면 이동한 원본은 유효하지만 구체적인 값은 지정되지 않는다. 예를 들어 이동한 `std::vector<int>`를 소멸시키거나 `clear()`로 비운 뒤 다시 채울 수 있다. `empty()`는 바로 호출할 수 있고, `front()`는 `empty()`가 `false`인 경우에 호출할 수 있다. 원본의 이동 직후 크기나 원소를 고정 출력으로 예측하지 않는다. [N4861 [lib.types.movedfrom]](https://timsong-cpp.github.io/cppwp/n4861/lib.types.movedfrom) · [N4861 [defns.valid]](https://timsong-cpp.github.io/cppwp/n4861/defns.valid)
- **타입의 별도 보장.** `std::unique_ptr<int>`의 이동 생성 후 원본의 `get()`은 `nullptr`이다. 예제의 서로 다른 두 포인터 사이 이동 대입에서도 원본은 비고, 대상은 기존 소유 자원인 `99`를 정리한 뒤 `42`의 소유권을 이어받는다. [N4861 [unique.ptr.single.ctor]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.ctor) · [N4861 [unique.ptr.single.asgn]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.asgn)
- **사용자 정의 타입의 계약.** 이 `Trace`는 이동이 성공하면 서로 다른 원본 객체의 `value`에 `-1`을 남기도록 작성했다. 다른 클래스의 이동 후에 어떤 값이 남고 어떤 멤버를 호출할 수 있는지는 해당 클래스가 제공하는 계약에 달려 있다. 13강의 Rule of Zero처럼 소유 멤버에 이동과 정리를 맡기더라도, 여러 멤버 사이에 유지해야 할 조건이 있다면 클래스 전체의 이동 결과를 확인한다. [N4861 [class.copy.ctor]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.ctor) · [N4861 [class.copy.assign]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.assign)

## 실행 예제

먼저 `after binding`에 나온 값과 다음 네 블록의 생성·대입 로그를 예측한다. 마지막 세 줄에서는 어떤 결과를 타입이 보장하고 어떤 결과를 코드가 재설정하는지 확인한다.

```cpp
--8<-- "examples/cpp/14.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/14.cpp -o /tmp/karn-cpp14
/tmp/karn-cpp14
```

예상 출력

```text
--8<-- "examples/cpp/expected/14.txt"
```

## 심화 교재

### `noexcept`와 벡터의 재할당

이동 생성자 선언에 붙이는 `noexcept`는 예외가 함수 밖으로 전파되지 않는다는 약속이다. 실제 예외가 밖으로 나가려 하면 `std::terminate`가 호출된다. `std::move` 자체는 `noexcept`인 캐스트이며, 그 결과를 사용해 호출한 이동 생성자가 예외를 던질 수 있는지는 별개의 문제다. [N4861 [except.spec]](https://timsong-cpp.github.io/cppwp/n4861/except.spec) · [N4861 [except.terminate]](https://timsong-cpp.github.io/cppwp/n4861/except.terminate) · [N4861 [forward]](https://timsong-cpp.github.io/cppwp/n4861/forward)

벡터가 저장 공간을 늘리면 새 공간에 원소를 생성해야 한다. 원본을 바꾸는 이동이 중간에 실패하면 일부 원소만 이동한 상태가 될 수 있다. 이때 복사가 가능하면 원본을 보존하는 복사를 선택해 예외 안전성을 지킬 수 있고, 이동 생성이 예외를 던지지 않으면 그 위험 없이 이동할 수 있다. `std::move_if_noexcept(x)`는 이 선택에 쓸 수 있는 도구다. 예외 없이 이동 생성할 수 있다는 조건을 만족하지 않고 복사 생성이 가능하면 `const T&`, 그 외에는 `T&&`를 반환한다. 호출 자체는 참조를 반환하며 생성은 그 참조를 사용하는 곳에서 일어난다. [N4861 [forward]](https://timsong-cpp.github.io/cppwp/n4861/forward) · [N4861 [vector.capacity]](https://timsong-cpp.github.io/cppwp/n4861/vector.capacity)

`vector::reserve`는 예외가 발생하면 일반적으로 호출 전 상태를 보존한다. 단, 그 벡터에 복사 삽입할 수 없는 원소 타입의 이동 생성자가 예외를 던진 경우에는 호출 전 상태가 보존된다는 보장이 없다. 표준은 이 예외 보장과 재할당 조건을 규정한다. 구체적인 복사·이동 호출 횟수는 아래 실습에서 사용하는 구현에서 관찰한다. [N4861 [vector.capacity]](https://timsong-cpp.github.io/cppwp/n4861/vector.capacity)

### 반환과 시스템 비용

13강에서 본 `return local;`은 조건이 맞으면 NRVO로 복사·이동을 생략할 수 있다. 이 강의의 `Trace` 같은 지역 객체는 그 경우에 NRVO가 적용되지 않으면 이동 생성자를 호출할 수 있다. `return std::move(local);`로 바꾸면 반환식이 지역 객체의 이름이라는 NRVO 조건을 잃는다. 예제의 고정 로그는 선택적인 NRVO에 기대지 않는다. [N4861 [class.copy.elision]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.elision)

정수를 소유한 `unique_ptr`의 이동은 새 정수를 복사해 만들지 않고 기존 정수의 소유권을 넘긴다. 이동 대입에는 대상이 이미 갖고 있던 자원을 정리하는 비용도 있다. 클래스가 멤버를 하나씩 이동하거나 컨테이너가 원소를 하나씩 새 저장 공간에 생성할 수도 있으므로, `std::move`가 보인다는 이유만으로 연산 시간을 판단할 수 없다. [N4861 [unique.ptr.single.ctor]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.ctor) · [N4861 [unique.ptr.single.asgn]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.asgn) · [N4861 [vector.capacity]](https://timsong-cpp.github.io/cppwp/n4861/vector.capacity)

## 실습 및 해설

초급·중급은 각각 원본 예제에서 시작한다. 고급 코드는 별도 파일에서 실행한다.

??? question "초급. 이름 있는 참조에서 바로 이동 대입하기"
    `copied = std::move(moved);`를 `copied = std::move(named);`로 바꾼다. 직전에 `named`가 가리키는 객체의 값이 무엇인지 적고, 대입 뒤의 로그와 `copied.value`, `moved.value`를 예측한다.

    ??? success "해설"
        `named`는 여전히 원래의 `source`를 가리킨다. 앞의 이동 생성에서 `source.value`는 `-1`이 되었다. 따라서 이 대입에서도 `move assignment`가 나오지만 `copied.value`는 `-1`을 받는다. 이번 대입에서 `moved`는 사용하지 않아 7이므로 바로 다음 줄은 `values: -1 7`이다.

??? question "중급. 빈 소유자에 새 자원 주기"
    두 번째 `unique_ptr` 출력 뒤에 `next = std::make_unique<int>(55);`를 넣는다. `std::cout << "owners after reuse: " << *last << ' ' << *next << '\n';`을 이어서 넣고, 어느 포인터가 어떤 정수를 소유하는지 예측한다.

    ??? success "해설"
        `owners after reuse: 42 55`가 나온다. `last`가 이동으로 얻은 42를 계속 소유하고, 빈 상태였던 `next`가 새로 만든 55를 소유한다. 두 포인터가 각각 정수를 소유한 뒤에 역참조한다.

??? question "고급. 재할당에서 복사와 이동 관찰하기"
    다음 코드를 별도 파일에 저장하고 실행 예제와 같은 옵션으로 빌드한다. `static_assert` 세 줄을 읽고 `std::move_if_noexcept`의 반환형을 예측한다. `reserve` 호출에서 두 타입의 복사·이동 횟수를 비교하고, 재할당 뒤의 원소 값을 확인한다. `Sample<false>`의 이동 생성자는 예외를 던질 수 있다고 선언되어 있지만, 이 실습에서는 실제로 예외를 던지지 않는다.

    ```cpp
    #include <iostream>
    #include <type_traits>
    #include <utility>
    #include <vector>

    template<bool Nothrow, bool Copyable = true>
    struct Sample {
        static inline int copies = 0;
        static inline int moves = 0;
        int value;

        explicit Sample(int number) : value{number} {}

        Sample(const Sample& source) requires Copyable : value{source.value} {
            ++copies;
        }

        Sample(Sample&& source) noexcept(Nothrow)
            : value{std::exchange(source.value, -1)} {
            ++moves;
        }
    };

    using Fast = Sample<true>;
    using MayThrow = Sample<false>;
    using MoveOnly = Sample<false, false>;

    static_assert(std::is_same_v<
        decltype(std::move_if_noexcept(std::declval<Fast&>())), Fast&&>);
    static_assert(std::is_same_v<
        decltype(std::move_if_noexcept(std::declval<MayThrow&>())), const MayThrow&>);
    static_assert(std::is_same_v<
        decltype(std::move_if_noexcept(std::declval<MoveOnly&>())), MoveOnly&&>);

    template<class T>
    void observe(const char* label) {
        std::vector<T> values;
        values.emplace_back(7);
        T::copies = 0;
        T::moves = 0;
        values.reserve(values.capacity() + 1);
        std::cout << label << " copies=" << T::copies << " moves=" << T::moves
                  << " value=" << values.front().value << '\n';
    }

    int main() {
        observe<Fast>("noexcept move:");
        observe<MayThrow>("potentially throwing move:");
    }
    ```

    ??? success "해설"
        복사할 수 있는 두 타입 중 `Fast`는 `Fast&&`, `MayThrow`는 `const MayThrow&`가 된다. 복사할 수 없는 `MoveOnly`는 `MoveOnly&&`가 된다. `reserve` 요청이 현재 용량보다 크므로 두 경우 모두 재할당이 일어나며, 성공 뒤 원소 값은 7이다. 예를 들어 GCC의 libstdc++에서는 이 코드에서 `Fast`의 로그가 `copies=0 moves=1`, `MayThrow`는 `copies=1 moves=0`이다. 이 횟수는 실행한 라이브러리의 관찰값으로 기록한다. [N4861 [forward]](https://timsong-cpp.github.io/cppwp/n4861/forward) · [N4861 [vector.capacity]](https://timsong-cpp.github.io/cppwp/n4861/vector.capacity)

## 확인 퀴즈

??? question "Q1. Trace&& named = std::move(source);에서 이동 생성자가 호출되는가?"
    이 선언에서 새로 만들어지는 이름의 타입을 확인하자.

    ??? success "정답과 해설"
        호출되지 않는다. `named`는 `source`를 가리키는 참조다. 이후 `Trace copied = named;`는 이름 있는 참조의 식이 lvalue여서 복사 생성자를 호출한다.

??? question "Q2. Trace moved = std::move(named);와 copied = std::move(moved);는 각각 어떤 이동 연산인가?"
    왼쪽 이름이 이 줄에서 처음 선언되는지 확인하자.

    ??? success "정답과 해설"
        첫 줄은 새 `moved`를 만드는 이동 생성이고, 둘째 줄은 이미 있는 `copied`를 바꾸는 이동 대입이다.

??? question "Q3. 이동 생성 후 원본 vector와 unique_ptr은 모두 비어 있어야 하는가?"
    표준 라이브러리의 일반 규칙과 타입별 추가 보장을 떠올려 보자.

    ??? success "정답과 해설"
        이 예제에서 `unique_ptr` 원본은 `nullptr`임이 보장된다. `vector` 원본은 유효하지만 값은 지정되지 않으므로 비어 있다고 가정할 수 없다. `empty()`로 현재 상태를 확인할 수 있고, `clear()`로 비워 다시 채울 수 있다.

??? question "Q4. const Trace fixed{9};를 만들고 Trace copy = std::move(fixed);를 쓰면 어떤 로그가 나오는가?"
    `std::move(fixed)`의 반환형과 생성자 매개변수 타입을 비교하자.

    ??? success "정답과 해설"
        `copy constructor`가 나온다. 반환형이 `const Trace&&`이므로 `Trace&&`에는 연결할 수 없다. 이 예제에서는 `const Trace&`에 연결되어 복사 생성자를 호출한다.

??? question "Q5. noexcept인 이동 생성자 밖으로 예외가 나가려 하면 어떻게 되는가?"
    `noexcept`가 함수에 어떤 약속을 추가하는지 떠올려 보자.

    ??? success "정답과 해설"
        `std::terminate`가 호출된다. 함수 내부에서 예외를 처리해 밖으로 전파하지 않는 것은 가능하다.

이동으로 정리 책임을 넘길 수 있게 되었으니, [15. 스마트 포인터](smart-pointers.md)에서 소유자가 하나일 때와 여럿일 때를 각각 어떤 타입으로 표현하는지 살펴보자.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 원문](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [forward] — std::move와 std::move_if_noexcept](https://timsong-cpp.github.io/cppwp/n4861/forward)
- [N4861 [lib.types.movedfrom] — 표준 라이브러리 타입의 이동 후 상태](https://timsong-cpp.github.io/cppwp/n4861/lib.types.movedfrom)
- [N4861 [unique.ptr.single] — 단일 객체를 소유하는 unique_ptr](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single)
- [N4861 [vector.capacity] — reserve와 예외 안전성](https://timsong-cpp.github.io/cppwp/n4861/vector.capacity)
