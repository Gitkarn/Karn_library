# 05. 클래스와 객체 기초

!!! abstract "이 강의의 핵심 한 줄"
    데이터와 동작을 하나의 타입으로 묶고, 생성자·멤버 초기화 리스트·`const` 멤버 함수·접근 제어(`private`/`public`)로 객체의 불변식(invariant)을 지킨다.

예상 소요 45분 · 선행 지식 04강 · 확인한 버전 C++20 (GCC 15.2 / Clang)

## 이번 강의의 목표

- C++에서 `struct`와 `class`의 기본 접근 제어 차이를 설명한다.
- 생성자와 멤버 초기화 리스트를 작성하고, 멤버가 **선언 순서**대로 초기화되는 규칙을 적용한다.
- `const` 멤버 함수와 `private`/`public` 캡슐화로 잘못된 객체 상태를 막는다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```cpp
class Box {
    int width = 10;
public:
    int get_width() { return width; }
};
void show(const Box& b) {
    std::cout << b.get_width() << '\n';
}
```

위 코드는 컴파일될까요, 오류가 날까요? `show`의 매개변수 `const Box& b`와 `get_width()`의 선언을 비교해 예측한 뒤 아래 이론에서 확인해 보세요.

## 이론 1. `struct` vs `class` 기본 접근 제어

C++에서 `struct`와 `class`는 생성자, 멤버 함수, 접근 지정자(`public`/`private`/`protected`), 상속을 모두 똑같이 지원합니다. 문법적으로 다른 점은 **기본 접근 제어**와 **기본 상속 접근 지정**뿐입니다.

| 키워드 | 기본 멤버 접근 제어 | 관례적 용도 |
|---|---|---|
| `struct` | `public` | 불변식 없는 단순 데이터 묶음 (`Point`, 설정값) |
| `class` | `private` | 내부 상태를 숨기고 불변식을 지켜야 하는 객체 (`BankAccount`) |

!!! warning "흔한 오해"
    C++의 `struct`는 C처럼 데이터만 담을 수 있고 생성자나 멤버 함수를 못 넣는다고 생각하기 쉽습니다. C++에서는 `struct`와 `class` 모두 동일한 기능을 지원하며, 차이는 기본 접근 제어(`public` vs `private`)뿐입니다.

## 이론 2. 생성자와 멤버 초기화 리스트

**생성자(constructor)**는 객체가 만들어질 때 자동으로 호출되어 멤버를 유효한 초기 상태로 준비합니다. 생성자 본문(`{ ... }`)에서 대입하는 대신 **멤버 초기화 리스트(`: member_(value)`)**를 사용하면 멤버가 기본 초기화된 뒤 다시 대입되는 낭비를 피할 수 있습니다. 특히 `const` 멤버와 참조 멤버는 반드시 멤버 초기화 리스트(또는 기본 멤버 초기화)로 초기화해야 합니다.

`std::move`를 쓰는 파일에는 `<utility>`를 포함합니다. 아래의 `std::move(owner)`는 값으로 받은 문자열 `owner`를 이동할 수 있게 표시하며, 그 문자열로 `owner_`를 이동 생성합니다.

```cpp
class BankAccount {
public:
    BankAccount(std::string owner, int init)
        : owner_(std::move(owner)), balance_(init >= 0 ? init : 0) {}
private:
    std::string owner_;
    int balance_;
};
```

인자 하나로 호출할 수 있는 생성자에 `explicit`을 붙이면 그 인자로부터 객체가 암시적으로 만들어지는 일을 막을 수 있습니다. `explicit Score(int value)`를 선언했다면 `Score score{10};`처럼 직접 초기화합니다.

!!! warning "흔한 오해"
    멤버 초기화 리스트에 적은 순서대로 멤버가 초기화된다고 생각하기 쉽습니다. C++20 표준에서는 초기화 리스트의 순서와 무관하게 **클래스 본문에 멤버가 선언된 순서대로** 초기화됩니다. 한 멤버가 다른 멤버에 의존할 때 선언 순서와 다르게 적으면 초기화되지 않은 값을 읽는 버그(UB)가 생기므로 항상 선언 순서와 일치시키세요(`-Wall`의 `-Wreorder` 경고가 이를 잡아 줍니다).

## 이론 3. 캡슐화와 `const` 멤버 함수

**캡슐화(encapsulation)**는 데이터 멤버를 `private`으로 숨기고 `public` 멤버 함수를 통해서만 상태를 변경하도록 제한하는 설계입니다. 예를 들어 `BankAccount::balance_`를 `private`으로 두면 외부에서 `acc.balance_ = -5000;`처럼 음수 잔액을 만드는 일을 원천 차단할 수 있습니다.

객체의 상태를 바꾸지 않는 읽기 전용 멤버 함수에는 매개변수 목록 뒤에 `const`를 붙입니다(`int balance() const`).

- `const` 객체나 `const T&` 참조에서는 **`const` 멤버 함수만** 호출할 수 있습니다.
- `const` 멤버 함수 안에서는 `mutable`이 아닌 멤버 변수를 수정할 수 없습니다.

!!! warning "흔한 오해"
    읽기만 하는 멤버 함수에 `const`를 생략해도 문제없다고 생각하기 쉽습니다. `const`가 빠지면 `void print(const BankAccount& acc)`처럼 03강에서 배운 `const T&` 매개변수로 객체를 받았을 때 그 함수를 호출할 수 없어 컴파일 오류가 발생합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/cpp-basics-run-intro.md"

```bash
mkdir -p target
c++ -Wall -Wextra -std=c++20 examples/cpp-basics/classes-and-objects/demo.cpp -o target/demo
./target/demo
```

```cpp
--8<-- "examples/cpp-basics/classes-and-objects/demo.cpp"
```

실행 결과입니다.

```text
--8<-- "examples/cpp-basics/classes-and-objects/demo.expected"
```

확인할 것: `Point`는 `struct`이므로 `p.x`, `p.y`에 바로 접근할 수 있고, `BankAccount`는 잔액 초과 출금(`2000`)을 거부하며 `const BankAccount&` 매개변수에서 `owner()`·`balance()` `const` 멤버 함수를 호출합니다.

## 직접 해 보기

제목(`title_`)과 페이지 수(`pages_`)를 캡슐화하는 `Book` 클래스를 작성해 봅니다.

```cpp
--8<-- "examples/cpp-basics/classes-and-objects/practice_starter.cpp"
```

1. `title_`과 `pages_`를 `private` 멤버로 선언하고, 멤버 초기화 리스트로 초기화하는 생성자를 작성합니다(`pages < 1`이면 `1`로 보정).
2. `delta > 0`일 때만 `pages_`를 늘리는 `add_pages(int delta)`를 구현합니다.
3. `title()`과 `pages()`를 `const` 멤버 함수로 작성하고 `const Book&`를 받는 함수에서 출력합니다.

??? success "예시 답안"
    ```cpp
    --8<-- "examples/cpp-basics/classes-and-objects/practice_solution.cpp"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/cpp-basics/classes-and-objects/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 04강에서 `std::map`에 키가 있는지 확인하면서 새 항목을 삽입하지 않으려면 어떤 멤버 함수를 쓰나요?"
    ??? success "정답과 해설"
        C++20의 `contains(key)`(또는 `find(key)`)를 사용합니다. `operator[]`는 없는 키를 기본값으로 삽입합니다.

??? question "Q2. C++에서 `struct`와 `class`의 문법적 차이로 올바른 것은?"
    A) `struct`는 생성자를 가질 수 없다  B) `struct`는 멤버 함수를 가질 수 없다  C) 기본 접근 제어가 `struct`는 `public`, `class`는 `private`이다  D) `struct`는 상속할 수 없다

    ??? success "정답과 해설"
        **C**. C++에서 `struct`와 `class`는 기본 멤버 접근 제어와 기본 상속 접근 지정(`public` vs `private`)만 다릅니다.

??? question "Q3. 멤버 초기화 리스트에서 멤버들이 실제로 초기화되는 순서는?"
    A) 초기화 리스트에 적은 순서  B) 클래스 정의에 멤버가 선언된 순서  C) 알파벳 순서  D) 컴파일러가 임의로 결정

    ??? success "정답과 해설"
        **B**. C++20 표준에 따라 항상 클래스 정의에 멤버가 선언된 순서대로 초기화됩니다.

??? question "Q4. `void show(const Box& b)` 안에서 `b.get_width()`를 호출했는데 컴파일 오류가 났습니다. 가장 흔한 원인은?"
    A) `Box`가 `struct`가 아니라서  B) `get_width()`에 `const` 한정자가 빠져 있어서  C) `b`가 값 전달이 아니라서  D) `std::cout`을 써서

    ??? success "정답과 해설"
        **B**. `const` 객체나 `const T&` 참조에서는 `const` 멤버 함수만 호출할 수 있습니다.

??? question "Q5. `BankAccount`의 `balance_`를 `public` 대신 `private`으로 두는 이유는 무엇인가요?"
    ??? success "정답과 해설"
        외부에서 음수 잔액 대입 등 잘못된 상태로 직접 바꾸는 것을 막고, `deposit`/`withdraw` 같은 검증된 인터페이스로만 변경되도록 불변식을 지키기 위해서입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `struct`는 기본 `public`, `class`는 기본 `private`이며 그 외 문법 기능은 같다.
    2. 생성자에서는 멤버 초기화 리스트를 우선 사용하고, 초기화 순서는 클래스의 멤버 선언 순서를 따른다.
    3. 상태를 바꾸지 않는 멤버 함수에는 `const`를 붙여 `const T&`에서도 호출 가능하게 만든다.
    4. 데이터 멤버는 `private`으로 숨기고 `public` 메서드로 불변식을 검증한다(캡슐화).
    5. 인자 하나로 호출할 수 있는 생성자에는 `explicit`을 붙여 의도치 않은 암시적 변환을 막는다.

!!! failure "가장 흔한 실수 3가지"
    - 읽기 전용 멤버 함수에 `const`를 빠뜨려 `const T&` 매개변수에서 호출 오류를 낸다.
    - 멤버 초기화 리스트를 선언 순서와 다르게 적어 초기화되지 않은 멤버를 참조한다.
    - 모든 멤버 변수를 `public`으로 열어 두어 객체 불변식이 깨지게 만든다.

다음 강의: [06. 표준 알고리즘과 람다 맛보기](algorithms-and-lambdas.md)

## 더 읽기

클래스 설계와 생성자 선언은 객체·자원 단계에서 이어서 학습합니다.

- [3단계 09. 클래스](../cpp/classes.md) · [3단계 10. 생성자](../cpp/constructors.md)
- [cppreference: 클래스 (Classes)](https://en.cppreference.com/w/cpp/language/classes)
- [cppreference: 생성자와 멤버 초기화 리스트](https://en.cppreference.com/w/cpp/language/constructor)
