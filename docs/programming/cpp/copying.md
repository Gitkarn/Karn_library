# 13. 복사

[12. RAII](raii.md)에서는 파일을 잠시 빌려 쓰는 쪽과 파일을 닫는 소유자를 구분했다. 이번에는 점수 목록을 복사해 원본을 그대로 두고 편집해 보자. 파일을 가리키는 주소만 복사하는 경우에도 독립적인 자원이 생기는지 비교한다.

## 학습 목표

- 선언과 대입을 읽고 복사 생성자와 복사 대입 중 어느 연산이 호출되는지 예측한다.
- 값 전달과 참조 전달의 차이, 값 목록과 빌린 포인터 목록의 복사 결과를 출력으로 확인한다.
- 멤버가 가진 복사·정리 규칙을 이용해 값 타입과 배타적 소유 타입을 설계한다.

## 핵심 개념

### 새 객체를 만드는가, 기존 객체를 바꾸는가?

왼쪽 이름이 이 줄에서 **처음 선언되는지** 확인하자. 클래스에서 복사 생성자는 원본으로 새 객체를 초기화하고, 복사 대입 연산자는 이미 만들어진 객체의 값을 바꾼다. `Trace` 예제의 생성자는 `const Trace&`로 원본을 받고, 대입 연산자는 관례대로 대입 대상인 `*this`를 참조로 반환한다. [N4861 [dcl.init]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init) · [N4861 [dcl.init.list]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.list) · [N4861 [class.copy.ctor]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.ctor) · [N4861 [class.copy.assign]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.assign)

| 코드 | 예제에서 일어나는 일 |
|---|---|
| `Trace b = a;` | 새 `b`를 복사 초기화한다. |
| `Trace c{a};` | 새 `c`를 직접 리스트 초기화한다. 이 예제에서는 같은 복사 생성자를 호출한다. |
| `c = a;` | 이미 존재하는 `c`에 복사 대입한다. |
| `by_value(a);` | 이름 있는 객체 `a`를 나타내는 식(lvalue)으로 새 매개변수를 복사 초기화한다. |
| `by_reference(a);` | `const Trace&` 매개변수를 기존 `a`에 연결한다. 함수 안에서 이 참조를 통해 `a`를 읽을 수 있다. |

함수 본문에 들어갈 때 값 매개변수는 이미 초기화되어 있다. 따라서 값 전달에서는 생성자 로그 뒤에 본문 로그가 나오고, 참조 전달에서는 본문 로그만 나온다. [N4861 [expr.call]](https://timsong-cpp.github.io/cppwp/n4861/expr.call) · [N4861 [dcl.init.ref]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.ref)

### 값 복사와 빌린 주소 복사

`Scores`의 기본 복사는 멤버인 `std::vector<int>`의 복사를 사용한다. 두 벡터가 각각 자신의 정수 원소를 관리하므로 복사본의 원소를 바꿔도 원본은 그대로다. 클래스의 기본 복사 생성과 대입은 각 기초 클래스와 비정적 데이터 멤버에 해당 복사 연산을 적용한다. [N4861 [class.copy.ctor]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.ctor) · [N4861 [class.copy.assign]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.assign) · [N4861 [container.requirements.general]](https://timsong-cpp.github.io/cppwp/n4861/container.requirements.general)

`std::vector<int*>`도 각자 자신의 원소 칸을 가진다. 그 칸에 저장된 값은 주소다. 복사 직후 두 목록의 첫 원소는 같은 정수 `first`를 가리킨다. `*aliases[0] = 30;`은 그 정수를 바꾸므로 어느 목록을 통해 읽어도 30이다. `aliases[0] = &second;`는 복사본의 주소 칸만 바꾼다. 두 정수는 두 벡터보다 먼저 선언되어 마지막으로 읽을 때까지 살아 있다. [N4861 [basic.compound]](https://timsong-cpp.github.io/cppwp/n4861/basic.compound) · [N4861 [expr.unary.op]](https://timsong-cpp.github.io/cppwp/n4861/expr.unary.op)

### 소유권과 Rule of Zero

원시 포인터로 자원을 직접 소유하는 클래스를 기본 방식으로 복사하면 포인터의 주소 값도 복사된다. 두 객체가 그 주소로 같은 자원을 정리하려 들 수 있다. [12강 RAII](raii.md)의 `Session`과 이 강의의 `Exclusive`는 배타적 소유를 위해 복사 생성과 복사 대입이 삭제된 `std::unique_ptr`을 멤버로 둔다. 따라서 `Exclusive`의 기본 복사 연산도 삭제된다. 예제의 `static_assert`는 컴파일 시점에 `Scores`와 `Exclusive`의 복사 생성·대입 가능 여부를 각각 확인한다. [N4861 [class.copy.ctor]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.ctor) · [N4861 [class.copy.assign]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.assign) · [N4861 [unique.ptr.single]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single)

원하는 복사·이동·정리 동작을 이미 제공하는 멤버를 골라, 클래스에서 그 연산을 직접 작성할 필요를 줄이는 설계 지침이 **Rule of Zero**다. `Scores`는 값 목록을 복사할 수 있고 `Exclusive`는 배타적 소유를 지킨다. 둘 다 복사·이동 생성자, 복사·이동 대입 연산자, 소멸자를 직접 선언할 필요가 없다. [C++ Core Guidelines C.20](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#Rc-zero)

## 실행 예제

먼저 표를 보고 각 제목 아래에 **어떤 로그가 몇 줄** 나올지 적는다. 마지막 세 줄에서는 어느 값이 그대로 남는지 예측한 뒤 실행 결과와 비교한다. `Trace`는 호출을 보여 주는 빈 타입이고, 실제 값 복사는 `Scores`로 관찰한다.

```cpp
--8<-- "examples/cpp/13.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/13.cpp -o /tmp/karn-cpp13
/tmp/karn-cpp13
```

예상 출력

```text
--8<-- "examples/cpp/expected/13.txt"
```

## 심화 교재

### 반환에서 복사 로그가 없는 이유

`return Trace{};`의 `Trace{}`는 반환 타입과 같은 타입의 순수 우측값(prvalue)이다. C++20에서는 이 식으로 함수의 결과 객체를 직접 초기화한다. `Trace result = make_trace();`에서 그 객체는 `result`이므로 기본 생성자 로그가 한 번 나온다. [N4861 [stmt.return]](https://timsong-cpp.github.io/cppwp/n4861/stmt.return) · [N4861 [dcl.init]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init)

함수 안에 지역 객체 `Trace local;`을 두고 `return local;`을 쓰면 조건을 만족할 때 컴파일러가 그 지역 객체를 결과 객체에 직접 만들 수 있다. 이것이 **NRVO**(Named Return Value Optimization)이며 선택적이다. 이 예제의 `Trace`에는 이동 생성자가 없으므로, 그 버전에서 NRVO가 적용되지 않으면 복사 생성자가 호출된다. 본 예제의 고정 출력에는 선택적 NRVO를 쓰는 반환이 없다. [N4861 [class.copy.elision]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.elision)

### 시스템 및 CPU 관점

벡터 복사 생성의 복잡도는 원소 수에 비례한다. 복사 대입은 기존 저장 공간을 재사용할 수도 있다. 할당 횟수와 어떤 CPU 명령을 쓰는지는 이 예제의 출력으로 판단할 수 없다. `-O2`를 추가해 다시 빌드하고 결과를 비교하면, 두 실행에서 같은 생성·대입 로그와 값이 나오는 것을 확인할 수 있다. [N4861 [container.requirements.general]](https://timsong-cpp.github.io/cppwp/n4861/container.requirements.general) · [N4861 [intro.abstract]](https://timsong-cpp.github.io/cppwp/n4861/intro.abstract)

## 실습 및 해설

실습마다 원본 예제에서 다시 시작한다. 고급 실습의 코드는 별도 파일에서 실행한다.

??? question "초급. 복사 대입 뒤에 복사본 편집하기"
    `copy.values[0] = 9;` 직전에 `Scores assigned{{7}}; assigned = original; assigned.values[0] = 8;`을 넣는다. `values:` 줄 다음에 `original.values[0]`, `assigned.values[0]`, `assigned.values[1]`을 공백으로 구분해 출력한다. 두 줄의 숫자를 먼저 예측한다.

    ??? success "해설"
        기존 줄의 `1 9`에 이어 `1 8 2`가 나온다. 대입으로 `assigned`의 목록이 `{1, 2}`가 되었고, 그 뒤의 편집은 `assigned`의 첫 원소에만 적용된다.

??? question "중급. 빌린 주소를 먼저 바꾸기"
    `aliases[0] = &second;`를 `*aliases[0] = 30;` 바로 위로 옮긴다. 두 포인터 관련 출력 줄에서 어떤 숫자가 나오는지 예측한다.

    ??? success "해설"
        두 줄 모두 `10 30`을 출력한다. 주소 칸을 먼저 바꿨으므로 복사본을 통해 쓴 30은 `second`에 들어가고 `first`는 10을 유지한다.

??? question "고급. 자기 대입과 복사 실패 뒤 값 보존 확인하기"
    아래 함수는 원본을 임시 벡터에 복사한 뒤 성공하면 대상과 교환한다. 두 번째 호출에서 `Score`의 복사 생성자가 일부러 예외를 던진다. 각 호출 뒤 대상의 첫 값이 직전과 같은지 직접 비교해 보자.

    ```cpp
    #include <iostream>
    #include <stdexcept>
    #include <vector>

    struct Score {
        int value;
        bool fail;

        Score(int number, bool should_fail) : value{number}, fail{should_fail} {}
        Score(const Score& source) : value{source.value}, fail{source.fail} {
            if (fail) {
                throw std::runtime_error{"copy failed"};
            }
        }
    };

    void replace(std::vector<Score>& target, const std::vector<Score>& source) {
        auto copy = source;
        target.swap(copy);
    }

    int main() {
        std::vector<Score> target;
        target.emplace_back(7, false);
        std::vector<Score> source;
        source.emplace_back(9, true);

        const int before = target.front().value;
        replace(target, target);
        std::cout << std::boolalpha << "self: " << (target.front().value == before) << '\n';
        try {
            replace(target, source);
        } catch (const std::runtime_error& error) {
            std::cout << error.what() << '\n';
        }
        std::cout << "after failure: " << (target.front().value == before) << '\n';
    }
    ```

    ??? success "해설"
        `self: true`, `copy failed`, `after failure: true` 순으로 출력한다. 자기 대입에 해당하는 첫 호출에서도 교환 전에 원래 값을 복사한다. 두 번째 호출은 임시 벡터의 복사 생성에서 실패해 `swap`에 도달하지 않는다. 기본 할당자를 쓰는 이 벡터의 `swap`은 예외를 던지지 않는다. 이처럼 실패할 수 있는 작업부터 끝내면 복사 실패 후 대상의 값을 보존할 수 있다. 이 실습에서는 값 보존을 확인하며, 성공한 교환 뒤 예전에 얻은 참조가 계속 유효하다고 가정하지 않는다. [N4861 [vector.capacity]](https://timsong-cpp.github.io/cppwp/n4861/vector.capacity) · [C++ Core Guidelines C.62](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#Rc-copy-self)

## 확인 퀴즈

??? question "Q1. Trace b = a;와 c = a;에서 각각 어떤 연산이 호출되는가?"
    왼쪽 이름이 새로 선언되는지를 확인하자.

    ??? success "정답과 해설"
        첫 줄은 새 객체 `b`를 만드는 복사 생성이다. 둘째 줄은 이미 존재하는 `c`의 복사 대입이다.

??? question "Q2. by_value(a)와 by_reference(a) 중 복사 생성자 로그는 어디서 나오는가?"
    매개변수가 객체인지 참조인지부터 구분한다.

    ??? success "정답과 해설"
        `by_value(a)`에서만 나온다. 값 매개변수는 기존 객체 `a`로부터 새로 초기화된다. 참조 매개변수는 기존 `a`에 연결된다.

??? question "Q3. 빌린 포인터 벡터를 복사하면 정수도 두 개가 되는가?"
    복사된 원소의 타입을 확인하자.

    ??? success "정답과 해설"
        원소인 주소가 복사되어 두 칸에 같은 주소가 들어간다. 복사본을 역참조해 정수를 바꾸면 원본 목록에서도 달라진 정수가 보인다.

??? question "Q4. Exclusive에 복사 연산을 직접 선언한 적이 없는데 왜 복사할 수 없는가?"
    기본 복사 연산이 각 멤버에 하는 일을 떠올려 보자.

    ??? success "정답과 해설"
        기본 복사 연산에는 `std::unique_ptr` 멤버의 복사가 필요하다. 이 멤버의 복사 생성과 복사 대입이 모두 삭제되어 있으므로 `Exclusive`의 해당 연산도 삭제된다.

??? question "Q5. return Trace{};와 return local;은 모두 같은 이유로 복사 생성자 로그가 없는가?"
    반환식이 같은 타입의 prvalue인지, 이름 있는 지역 객체인지 구분한다.

    ??? success "정답과 해설"
        같은 타입의 `Trace{}`는 결과 객체를 직접 초기화한다. 이름 있는 `local`은 NRVO를 적용할 수 있는 경우에도 그 적용이 선택적이다. 이 `Trace`에서 적용되지 않으면 복사 로그가 나온다.

원본과 독립적인 편집본이 필요하면 값의 복사가 맞다. 원래 소유자의 정리 책임을 다른 객체가 이어받아야 한다면 [14. 이동](moving.md)에서 이동 생성과 이동 대입을 살펴보자.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 원문](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [class.copy.ctor] — 복사 생성자의 선언과 멤버별 동작](https://timsong-cpp.github.io/cppwp/n4861/class.copy.ctor)
- [N4861 [class.copy.assign] — 복사 대입의 선언과 멤버별 동작](https://timsong-cpp.github.io/cppwp/n4861/class.copy.assign)
- [N4861 [class.copy.elision] — 선택적 복사·이동 생략](https://timsong-cpp.github.io/cppwp/n4861/class.copy.elision)
- [C++ Core Guidelines C.20 — Rule of Zero 설계 지침](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#Rc-zero)
