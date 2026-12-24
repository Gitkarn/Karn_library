# 17. 다형성

[16. 상속](inheritance.md)에서 일반 알림을 값으로 받으면 긴급 알림이 잘리고, 참조로 받으면 긴급 알림의 동작이 유지되는 것을 확인했다. 이번에는 알림 종류를 파생 클래스가 정하도록 하고, 빌려 쓰는 호출과 정리 책임을 넘기는 코드를 함께 살펴본다.

## 학습 목표

- 기반 참조를 통한 가상 호출에서 정적 타입과 동적 타입을 구분한다.
- `override`로 `const` 같은 선언 불일치를 컴파일 타임에 찾는다.
- `unique_ptr<Notification>`으로 파생 객체를 소유하고 가상 소멸자로 안전하게 정리한다.
- 생성·소멸 중 가상 호출이 어느 클래스의 구현을 선택하는지 설명한다.

## 핵심 개념

### 같은 호출에서 서로 다른 구현 고르기

`deliver(const Notification& notice)` 안에서 식 `notice`의 정적 타입은 `const Notification`이다. 참조가 연결된 객체의 최종 파생 타입에 따라 가상 함수 `kind()`의 최종 재정의 함수(final overrider)가 정해진다. `deliver(routine)`에서는 `RoutineNotification::kind()`, `deliver(*owner)`에서는 `UrgentNotification::kind()`가 호출된다. 공통 번호를 읽는 `id()`는 비가상 함수이며 두 경우 모두 기반의 함수를 부른다. [N4861 [basic.lval]](https://timsong-cpp.github.io/cppwp/n4861/basic.lval) · [N4861 [class.virtual]](https://timsong-cpp.github.io/cppwp/n4861/class.virtual)

이번 예제의 `virtual const char* kind() const = 0;`은 순수 가상 함수 선언이다. `Notification`은 추상 클래스이므로 완전한 객체를 만들거나 값 매개변수로 전달할 수 없다. 이 제약으로 16강에서 본 값 잘림을 API 수준에서 막는다. 번호 상태와 공통 동작은 여전히 파생 객체의 기반 서브객체에 들어 있다. [N4861 [class.abstract]](https://timsong-cpp.github.io/cppwp/n4861/class.abstract)

### `override`로 재정의 확인하기

`const char* kind() const override`의 두 번째 `const`는 멤버 함수의 한정자다. 이를 빠뜨리면 기반의 `kind() const`를 재정의하지 않는다. `override`가 붙은 함수는 실제 재정의가 있어야 하므로 컴파일러가 해당 선언을 진단한다. 함수 이름과 매개변수 목록, 멤버 함수의 cv·참조 한정자를 함께 확인한다. [N4861 [class.virtual]](https://timsong-cpp.github.io/cppwp/n4861/class.virtual)

### 빌려 쓰기와 소유권 넘기기

| 코드 | 수명과 정리 책임 |
|---|---|
| `deliver(routine)` | 호출 중 지역 객체를 참조한다. 지역 객체는 `main`의 범위를 벗어날 때 소멸한다. |
| `std::unique_ptr<Notification> owner = std::move(urgent);` | 같은 긴급 알림의 단독 소유권이 기반 타입의 소유자로 이동한다. 이동한 원본은 비어 있다. |
| `deliver(*owner)` | 소유 중인 객체를 참조로 빌려준다. 이 호출에서 소유권 이동은 없다. |

이 예제에서 `owner`의 기본 삭제자는 `Notification*`에 단일 객체 `delete`를 적용한다. 기반의 공개 가상 소멸자 덕분에 파생 소멸자부터 실행되고 기반 소멸자까지 이어진다. 이 기본 삭제 경로에서 가상 소멸자 없이 타입이 다른 파생 객체를 삭제하면 정의되지 않은 동작이다. 빌린 참조는 소유자가 소멸하거나 객체를 정리하기 전에만 사용한다. [N4861 [unique.ptr.single.ctor]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.ctor) · [N4861 [unique.ptr.single.dtor]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.dtor) · [N4861 [unique.ptr.dltr.dflt]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.dltr.dflt) · [N4861 [expr.delete]](https://timsong-cpp.github.io/cppwp/n4861/expr.delete)

## 실행 예제

두 `deliver` 호출에서 종류를 예측하고, 안쪽 범위가 끝날 때 어느 소멸자가 어떤 순서로 호출되는지 확인한다.

```cpp
--8<-- "examples/cpp/17.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/17.cpp -o /tmp/karn-cpp17
/tmp/karn-cpp17
```

예상 출력

```text
--8<-- "examples/cpp/expected/17.txt"
```

## 심화 교재

### 생성·소멸 중의 가상 호출

생성자나 소멸자에서 직접 또는 간접으로 지금 생성·소멸 중인 객체의 가상 함수를 호출하면, 실행 중인 생성자·소멸자의 클래스에서 최종 재정의 함수를 고른다. 따라서 기반 생성자·소멸자에서 일반 가상 함수를 호출하면 아직 생성되지 않았거나 이미 소멸한 파생 부분의 재정의에 의존하지 않는다. 위 예제처럼 기반의 `kind()`가 순수 가상이라면 기반 생성자·소멸자에서 해당 순수 가상 함수를 가상 호출하면 정의되지 않은 동작이다. 아래 실습은 구현이 있는 별도의 가상 함수로 순서를 확인한다. [N4861 [class.cdtor]](https://timsong-cpp.github.io/cppwp/n4861/class.cdtor) · [N4861 [class.abstract]](https://timsong-cpp.github.io/cppwp/n4861/class.abstract)

### 호출 비용 읽기

일반적인 구현은 가상 함수 테이블을 거쳐 간접 호출한다. 컴파일러가 실제 대상 함수를 증명할 수 있으면 직접 호출로 바꾸거나 인라인할 수 있다(devirtualization). 위 예제의 지역 객체와 소유 포인터가 어떤 타입을 가리키는지는 컴파일러가 분석할 수 있으므로, 가상 함수가 있다는 사실만으로 간접 호출 횟수나 실행 비용을 계산할 수 없다. 표준은 선택되는 동작을 규정한다. [N4861 [class.virtual]](https://timsong-cpp.github.io/cppwp/n4861/class.virtual) · [N4861 [intro.execution]](https://timsong-cpp.github.io/cppwp/n4861/intro.execution)

## 실습 및 해설

초급·중급은 각각 원본 예제를 복사해 시작한다. 고급은 별도 파일에서 빌드한다.

??? question "초급. const 불일치를 진단하기"
    `UrgentNotification`의 `kind() const override`에서 뒤쪽 `const`만 지우고 같은 옵션으로 컴파일한다. 이 단계에서는 실행하지 않는다. 진단을 확인한 뒤 `const`를 복구하고 다시 빌드해 실행한다.

    ??? success "해설"
        기반의 `kind() const`가 재정의되지 않아 `override` 진단이 나온다. 컴파일러는 긴급 알림이 여전히 추상 클래스라는 진단도 낼 수 있다. `const`를 복구하면 `deliver 7 urgent`가 다시 출력된다.

??? question "중급. 소유자를 비워 정리 시점 앞당기기"
    `deliver(*owner);` 바로 뒤에 `owner.reset();`을 넣는다. 이어서 `std::cout << "owner empty: " << (owner == nullptr) << '\n';`을 추가한다. 앞에서 켠 `std::boolalpha`가 유지된다. 소멸 로그와 빈 상태 출력의 순서를 예측한다.

    ??? success "해설"
        `deliver 7 urgent` 직후 `- UrgentNotification`, `- Notification 7`, `owner empty: true` 순서로 출력된다. 범위를 벗어날 때 비어 있는 소유자는 알림을 다시 정리하지 않는다. 객체를 사용하는 호출은 `reset()` 전에 끝난다. [N4861 [unique.ptr.single.modifiers]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.modifiers)

??? question "고급. 생성·소멸 중 가상 호출 관찰하기"
    아래 코드를 별도 파일에 저장하고 실행 예제와 같은 옵션으로 빌드한다. 기반과 파생의 각 생성자·소멸자에서 어떤 문자열을 고르는지 적는다.

    ```cpp
    #include <iostream>

    struct Notification {
        Notification() { std::cout << "base ctor: " << stage() << '\n'; }
        virtual ~Notification() { std::cout << "base dtor: " << stage() << '\n'; }

        virtual const char* stage() const { return "base"; }
    };

    struct UrgentNotification : Notification {
        UrgentNotification() { std::cout << "derived ctor: " << stage() << '\n'; }
        ~UrgentNotification() override {
            std::cout << "derived dtor: " << stage() << '\n';
        }

        const char* stage() const override { return "derived"; }
    };

    int main() {
        UrgentNotification urgent;
        const Notification& notice = urgent;
        std::cout << "live: " << notice.stage() << '\n';
    }
    ```

    ??? success "해설"
        `base ctor: base`, `derived ctor: derived`, `live: derived`, `derived dtor: derived`, `base dtor: base` 순서다. 기반 생성자·소멸자 안에서는 기반 구현을 사용한다. 완전히 생성된 객체의 기반 참조에서는 파생 구현을 사용한다. [N4861 [class.cdtor]](https://timsong-cpp.github.io/cppwp/n4861/class.cdtor)

## 확인 퀴즈

??? question "Q1. deliver의 참조 매개변수는 두 호출에서 같은 타입인데 왜 출력이 다른가?"
    컴파일할 때 보이는 타입과 호출 시의 객체 타입을 구분하자.

    ??? success "정답과 해설"
        식의 정적 타입은 `const Notification`으로 같다. 가상 함수 `kind()`는 각 객체의 파생 클래스에서 최종 재정의된 구현을 실행한다.

??? question "Q2. owner의 타입이 unique_ptr<Notification>이면 어느 소멸자가 먼저 실행되는가?"
    기본 삭제자가 쓰는 포인터와 기반 소멸자의 선언을 확인하자.

    ??? success "정답과 해설"
        `UrgentNotification` 소멸자 본문이 먼저 실행되고 기반 소멸자가 뒤따른다. 기반에서 가상 소멸자를 선언했기 때문이다.

??? question "Q3. deliver(*owner)는 정리 책임도 함수에 넘기는가?"
    참조로 넘기는 식과 포인터를 이동하는 식을 비교하자.

    ??? success "정답과 해설"
        함수는 객체를 참조로 빌려 쓴다. 단독 소유권은 `owner`에 남아 있고, `owner`가 범위를 벗어나면 객체를 정리한다.

??? question "Q4. kind()에서 뒤쪽 const를 지우면 override는 무엇을 검사하는가?"
    반환형에 붙은 `const`와 멤버 함수에 붙은 `const`를 구분하자.

    ??? success "정답과 해설"
        멤버 함수의 `const`가 기반 선언과 맞지 않아 재정의가 성립하지 않는다. `override`가 이 불일치를 컴파일 오류로 드러낸다.

??? question "Q5. 고급 실습의 Notification 소멸자에서 stage()는 어떤 문자열을 반환하는가?"
    이때 실행 중인 소멸자가 어느 클래스에 속하는지 보자.

    ??? success "정답과 해설"
        기반 소멸자에서는 기반의 최종 재정의 함수를 사용하므로 `base`다. 완전히 생성된 긴급 알림에 대한 `live` 호출은 `derived`를 반환한다.

이번에는 실행 중 객체의 종류에 따라 구현을 선택했다. [18. 템플릿](templates.md)에서는 컴파일할 때 서로 다른 타입에 같은 함수나 클래스 정의를 적용하는 방법을 살펴본다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 원문](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [class.virtual] — 가상 함수와 재정의](https://timsong-cpp.github.io/cppwp/n4861/class.virtual)
- [N4861 [class.cdtor] — 생성·소멸 중 가상 호출](https://timsong-cpp.github.io/cppwp/n4861/class.cdtor)
- [N4861 [expr.delete] — 삭제식과 가상 소멸자](https://timsong-cpp.github.io/cppwp/n4861/expr.delete)
