# 16. 상속

[15. 스마트 포인터](smart-pointers.md)에서 자원을 누가 정리하는지 타입으로 표현했다. 이번에는 일반 알림을 받는 코드에 긴급 알림도 전달할 수 있도록 관계를 표현한다. 알림을 값으로 복사했을 때와 참조로 넘겼을 때 어떤 정보가 남는지 확인한 뒤, 17강에서는 알림의 소유권도 함께 넘겨 보자.

[15. 스마트 포인터](smart-pointers.md)에서는 별개 객체를 연결하고 수명을 관리했다. 이번에는 파생 클래스의 객체에 기반 클래스 부분이 포함될 때 두 타입이 어떤 관계를 맺는지 살펴본다.

## 학습 목표

- 기반 타입의 계약을 만족하는 경우에 public 상속을 쓰고, 구현을 이루는 부품은 멤버로 구성한다.
- 기반 서브객체와 멤버의 생성·소멸 순서를 로그로 예측한다.
- 기반 타입으로 값 복사할 때의 잘림과 기반 참조를 통한 가상 호출을 구분한다.

## 핵심 개념

### 상속과 구성 선택하기

`class UrgentNotification : public Notification`은 긴급 알림을 일반 알림이 필요한 곳에 전달할 수 있게 한다. 예제의 공통 계약은 알림 번호를 읽고 종류를 확인할 수 있다는 것이다. 긴급 알림도 이 계약을 지킨다. 언어는 접근 가능하고 모호하지 않은 기반으로의 포인터 변환과 참조 결합을 허용한다. 실제로 대체해서 써도 계약이 유지되는지는 클래스 설계자가 판단한다. [N4861 [class.derived]](https://timsong-cpp.github.io/cppwp/n4861/class.derived) · [N4861 [conv.ptr]](https://timsong-cpp.github.io/cppwp/n4861/conv.ptr) · [N4861 [dcl.init.ref]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.ref)

| 관계 | 예제의 선택 | 판단 기준 |
|---|---|---|
| 긴급 알림은 알림의 한 종류다 | `UrgentNotification : public Notification` | 알림을 받는 곳에서 같은 계약으로 사용할 수 있다. |
| 긴급 알림은 머리말과 본문 처리 단계를 갖는다 | `DeliveryStep header_`, `DeliveryStep body_` | 두 단계는 긴급 알림을 구성하는 부품이다. 멤버로 두면 수명이 알림에 묶인다. |

클래스가 다른 클래스의 기능을 사용하기만 한다면 멤버로 보관하거나 호출에 필요한 동안 참조를 넘기는 방법부터 고려한다. 예를 들어 알림을 전달하는 발송기가 알림을 받는 자리에 들어갈 이유는 없다. 발송기와 알림 사이에는 사용 관계가 있다.

### 생성과 소멸 순서 읽기

예제는 가상 기반 클래스가 없는 단일 상속이다. `UrgentNotification urgent{7};`에서 `Notification` 기반 서브객체를 먼저 초기화한다. 이어서 `header_`, `body_`를 **클래스 안의 멤버 선언 순서**대로 초기화한 뒤 파생 생성자 본문을 실행한다. 초기화 목록도 선언 순서와 맞춰 읽기 쉽게 쓴다. [N4861 [class.base.init]](https://timsong-cpp.github.io/cppwp/n4861/class.base.init)

`urgent`가 범위를 벗어나면 파생 소멸자 본문이 먼저 실행된다. 멤버는 생성의 역순인 `body_`, `header_` 순서로 소멸하고, 마지막에 기반 소멸자 본문이 실행된다. 중간에 보이는 별도의 `- Notification 7`은 값 매개변수의 소멸 로그다. [N4861 [class.dtor]](https://timsong-cpp.github.io/cppwp/n4861/class.dtor)

### 값 잘림과 참조

| 호출 | 함수 안에서 사용하는 객체 | 호출 결과 |
|---|---|---|
| `show_by_value(urgent)` | `urgent`의 기반 부분을 복사해 만든 새 `Notification` | `value: 7 normal` |
| `show_by_reference(urgent)` | 원래 `urgent` 안의 기반 서브객체를 가리키는 `const Notification&` | `reference: 7 urgent` |

값 매개변수의 완전한 객체 타입은 `Notification`이다. 기반 서브객체의 번호는 복사되고 두 처리 단계와 긴급 알림의 동작은 새 객체에 들어가지 않는다. 이를 값 잘림(object slicing)이라고 한다. 참조 매개변수는 객체를 복사하지 않는다. 원래 객체가 살아 있는 동안 참조로 호출하면 `virtual`인 `kind()`가 파생 클래스의 구현을 선택한다. [N4861 [class.copy.ctor]](https://timsong-cpp.github.io/cppwp/n4861/class.copy.ctor) · [N4861 [dcl.init.ref]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.ref) · [N4861 [class.virtual]](https://timsong-cpp.github.io/cppwp/n4861/class.virtual)

## 실행 예제

생성 로그 네 줄과 마지막 소멸 로그 네 줄을 짝지어 보자. 중간의 `copy Notification`과 `- Notification`이 어느 객체에 해당하는지도 확인한다.

```cpp
--8<-- "examples/cpp/16.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/16.cpp -o /tmp/karn-cpp16
/tmp/karn-cpp16
```

예상 출력

```text
--8<-- "examples/cpp/expected/16.txt"
```

## 심화 교재

### 초기화 의존성과 객체 배치

먼저 초기화되는 기반이나 멤버에만 뒤쪽 초기화가 의존하도록 선언을 배치한다. 가상 기반까지 사용하는 계층에서는 최종 파생 클래스의 생성자가 가상 기반을 먼저 초기화한다. 이어서 직접 기반을 기반 클래스 목록 순서대로 초기화하고, 멤버와 생성자 본문이 뒤따른다. [N4861 [class.base.init]](https://timsong-cpp.github.io/cppwp/n4861/class.base.init)

로그로 확인한 순서는 초기화·소멸 규칙이다. 객체 안에서 기반 서브객체가 놓이는 위치나 포인터 변환 시 주소를 얼마나 조정하는지는 구현에 따라 달라질 수 있다. 기반 참조와 포인터는 언어의 변환을 사용해 얻는다. [N4861 [class.derived]](https://timsong-cpp.github.io/cppwp/n4861/class.derived) · [N4861 [conv.ptr]](https://timsong-cpp.github.io/cppwp/n4861/conv.ptr)

## 실습 및 해설

각 단계는 원본 예제의 복사본에서 시작한다.

??? question "초급. 멤버 선언 순서 바꾸기"
    `body_` 선언을 `header_`보다 위로 옮긴다. 생성자의 초기화 목록에서도 `body_{"body"}`가 `header_{"header"}`보다 먼저 오도록 맞춘다. 네 줄씩의 생성·소멸 순서를 다시 예측하고 실행한다.

    ??? success "해설"
        생성 로그는 `+ Notification 7`, `+ body`, `+ header`, `+ UrgentNotification` 순서다. 마지막 소멸 로그는 `- UrgentNotification`, `- header`, `- body`, `- Notification 7` 순서다. 두 출력 블록의 멤버 순서가 함께 바뀐다.

??? question "중급. 값 매개변수를 참조로 바꾸기"
    `show_by_value`의 이름을 `show_first`로 바꾸고 매개변수를 `const Notification& notice`로 바꾼다. 함수 안의 출력 접두어를 `first: `로 바꾸고 `main`에서 `show_first(urgent)`를 호출한다. 원본 출력에서 어떤 줄이 사라지는가?

    ??? success "해설"
        별도 객체가 생기지 않아 `copy Notification 7`과 그 복사본의 `- Notification 7`이 사라진다. 호출 로그는 `first: 7 urgent`가 된다. 두 호출 모두 같은 긴급 알림의 기반 부분에 참조를 연결한다.

??? question "고급. 발송 담당을 멤버로 구성하기"
    `main` 위에 아래 클래스를 추가한다. 원래 두 호출을 `Outbox outbox; outbox.send(urgent);`로 바꾼다. 발송함이 알림을 복사하는지, 마지막에 무엇이 먼저 소멸하는지 예측한다.

    ```cpp
    class Outbox {
    public:
        void send(const Notification& notice) const {
            show_by_reference(notice);
        }

    private:
        DeliveryStep route_{"route"};
    };
    ```

    ??? success "해설"
        발송함은 전달 경로를 값 멤버로 갖고, 알림은 호출 중에만 참조한다. `+ route` 뒤에 `reference: 7 urgent`가 나오며 복사 로그는 없다. `outbox`가 `urgent`보다 나중에 선언되었으므로 `leave main` 다음에 `- route`가 나오고 이어서 긴급 알림이 소멸한다.

## 확인 퀴즈

??? question "Q1. 알림과 발송함 중 어느 클래스 관계에 public 상속이 적합한가?"
    각각을 일반 알림을 받는 함수에 넘겨도 되는지 생각해 보자.

    ??? success "정답과 해설"
        긴급 알림은 알림의 계약을 지키므로 public 상속이 적합하다. 발송함은 전달 경로를 멤버로 가지고 알림을 인자로 받아 사용한다.

??? question "Q2. 초기화 목록에서 멤버 순서만 바꾸면 실제 초기화 순서도 바뀌는가?"
    초기화 목록과 멤버 선언의 역할을 비교하자.

    ??? success "정답과 해설"
        멤버 선언이 실제 순서를 정한다. 목록의 순서가 선언과 어긋나면 컴파일러가 순서 관련 경고를 낼 수 있다.

??? question "Q3. 값 전달과 참조 전달 모두 번호 7을 출력하는데 왜 종류는 다른가?"
    두 함수가 같은 완전한 객체를 사용하는지 확인하자.

    ??? success "정답과 해설"
        값 전달은 번호를 복사해 별도의 일반 알림을 만들므로 `normal`이다. 참조 전달은 원래 긴급 알림의 기반 부분에 연결되므로 가상 호출이 `urgent`를 반환한다.

??? question "Q4. 값 복사본이 소멸하면 긴급 알림의 header도 소멸하는가?"
    복사본의 완전한 객체 타입을 확인하자.

    ??? success "정답과 해설"
        복사본은 `Notification` 객체여서 `header_`를 갖지 않는다. 원본의 `header_`는 `urgent`가 소멸할 때 정리된다.

??? question "Q5. 긴급 알림의 소멸자 본문이 끝난 직후 무엇을 정리하는가?"
    생성 로그에서 마지막에 초기화된 멤버를 찾아보자.

    ??? success "정답과 해설"
        `body_`를 먼저 소멸시킨 뒤 `header_`를 소멸시킨다. 기반 `Notification`은 두 멤버 뒤에 소멸한다.

[17. 다형성](polymorphism.md)에서는 알림 종류의 구현을 각 파생 클래스에 맡긴다. 같은 참조로 여러 종류를 처리하고 `unique_ptr`로 소유권도 넘겨 보자.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 원문](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [class.base.init] — 기반과 멤버 초기화](https://timsong-cpp.github.io/cppwp/n4861/class.base.init)
- [N4861 [class.dtor] — 소멸 순서](https://timsong-cpp.github.io/cppwp/n4861/class.dtor)
- [N4861 [stmt.dcl] — 지역 변수의 소멸](https://timsong-cpp.github.io/cppwp/n4861/stmt.dcl)
