# 19. Concepts

[18. 템플릿](templates.md)에서 알림 두 건의 번호를 묶는 `format_pair`를 만들었다. `id()`가 없는 두 알림을 전달해도 같은 `T`를 추론할 수 있었고, 이후 함수 본문을 검사하다 실패했다. 이번에는 호출에 필요한 연산을 선언에 적는다. 번호만 제공하는 알림과 채널명까지 제공하는 알림에 각각 어떤 오버로드가 선택되는지도 확인한다.

## 학습 목표

- `concept`로 요구사항에 이름을 붙이고, `requires` 식과 `requires` 절을 구분한다.
- 동일한 알림 예제로 추론 실패, 함수 본문 오류, 제약 위반을 구분한다.
- 공통 제약을 재사용하는 두 오버로드 중 어떤 함수가 선택되는지 설명하고, 타입 검사로 확인할 수 있는 범위를 말한다.

## 핵심 개념

### `requires` 식으로 필요한 연산 검사하기

`NumberedNotice<T>`는 `const T&`에서 `notice.id()`를 호출할 수 있고 그 식의 타입이 정확히 `int`여야 한다는 제약에 이름을 붙인다. 복합 요구사항 `{ notice.id() } -> std::same_as<int>;`에서 `->` 뒤는 개념 검사다. 이 형태는 `std::same_as<decltype((notice.id())), int>`를 검사하므로, `short`나 `const int&`를 반환해도 제약을 만족하지 않는다. `notice.id();`라는 단순 요구사항만 쓰면 식이 유효한지만 검사한다. [N4861 [expr.prim.req]](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.req) · [N4861 [concept.same]](https://timsong-cpp.github.io/cppwp/n4861/concept.same)

`requires(const T& notice) { ... }`는 `bool` 값을 갖는 **requires 식**이다. `notice`는 검사에 쓸 이름이며, 객체를 만들거나 `id()`를 실행하지 않는다. 이 예제에서 `id()`가 없는 타입을 대입하면 식은 `false`가 된다. [N4861 [expr.prim.req]](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.req)

### 함수 선언의 제약과 오버로드

`template <typename T> requires NumberedNotice<T>`에서 `requires NumberedNotice<T>`는 함수 템플릿에 제약을 붙이는 **requires 절**이다. 이 예제에서는 `template <NumberedNotice T>`로도 같은 제약을 붙일 수 있다. `LabeledNotice<T>`는 `NumberedNotice<T>`를 재사용하고, `channel()`이 `std::string_view`를 반환한다는 요구사항을 더한다. [N4861 [temp.param]](https://timsong-cpp.github.io/cppwp/n4861/temp.param) · [N4861 [temp.constr.decl]](https://timsong-cpp.github.io/cppwp/n4861/temp.constr.decl)

| 두 인수의 타입 | 만족하는 개념 | 선택되는 오버로드 |
|---|---|---|
| `Notice` | `NumberedNotice` | 번호만 출력한다. |
| `ImportedNotice` | `NumberedNotice` | 공통 기반 없이 같은 번호 출력 함수를 사용한다. |
| `PriorityNotice` | `NumberedNotice`, `LabeledNotice` | 둘 다 호출 가능하다. 매개변수 형태가 같고 `LabeledNotice`가 기존 제약을 포함해 요구사항을 더하므로 채널명도 포함하는 오버로드가 선택된다. |
| `DraftNotice` (실습) | 충족하는 개념 없음 | 제약을 만족하는 오버로드가 없다. |

함수 호출에서 연관 제약을 만족해야 후보가 호출 가능하다. 여기서 `LabeledNotice`가 더 강한 제약으로 인식되는 데에는 동일한 `NumberedNotice`를 재사용한다는 점이 중요하다. 같은 검사를 별도의 requires 식에 복사해도 컴파일러가 두 제약을 같은 것으로 취급한다고 가정할 수 없다. [N4861 [over.match.viable]](https://timsong-cpp.github.io/cppwp/n4861/over.match.viable) · [N4861 [temp.constr.order]](https://timsong-cpp.github.io/cppwp/n4861/temp.constr.order)

## 실행 예제

각 `static_assert`가 어떤 타입의 요구사항을 확인하는지 읽고, 어느 줄에 채널명이 붙을지 예측한다.

```cpp
--8<-- "examples/cpp/19.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/19.cpp -o /tmp/karn-cpp19
/tmp/karn-cpp19
```

예상 출력

```text
--8<-- "examples/cpp/expected/19.txt"
```

## 심화 교재

### 진단에서 확인할 세 단계

| 상황 | 확인할 지점 |
|---|---|
| `format_pair(Notice{7}, ImportedNotice{21})` | 두 매개변수가 공유하는 `T`에 서로 다른 추론 결과가 나왔다. 각 타입이 개별적으로 `NumberedNotice`를 만족해도 혼합 호출의 추론은 성립하지 않는다. |
| 18강의 비제약 함수에 `DraftNotice` 두 건 전달 | `T`를 정하고 일치하는 함수를 선택한다. 해당 특수화의 본문에서 `id()`가 필요해 오류가 발생한다. |
| 19강의 제약 함수에 `DraftNotice` 두 건 전달 | `T`를 정할 수 있지만 제약 검사에서 `id()` 요구사항을 만족하지 못한다. 이 호출에 선택되는 함수가 없다. |

컴파일러가 보여 주는 문구, 위치, 후보 목록의 길이는 구현과 옵션에 따라 달라진다. 진단을 읽을 때 호출에 쓰인 타입, 만족하지 못한 요구사항, 본문에서 실패한 연산 중 어느 정보가 원인을 설명하는지 찾는다. 제약을 만족하는 타입도 본문이 요구사항에 적지 않은 추가 연산을 사용하면 인스턴스화 중에 실패할 수 있다. [N4861 [temp.deduct]](https://timsong-cpp.github.io/cppwp/n4861/temp.deduct) · [N4861 [temp.inst]](https://timsong-cpp.github.io/cppwp/n4861/temp.inst)

### 컴파일러가 검사하는 문법과 프로그램이 약속하는 의미

`NumberedNotice`는 호출 가능 여부와 반환 타입을 검사한다. 번호는 양수여야 한다거나 서로 다른 알림의 번호는 중복되면 안 된다는 업무 규칙은 이 요구사항에 들어 있지 않다. 실제 번호는 데이터를 만들거나 입력을 받을 때 검증한다. C++ 표준 라이브러리의 일부 개념도 유효한 식과 타입에 더해 연산 결과가 지켜야 할 의미를 설명한다. [N4861 [expr.prim.req]](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.req) · [N4861 [concepts.equality]](https://timsong-cpp.github.io/cppwp/n4861/concepts.equality)

제약은 컴파일할 때 오버로드를 고르는 데 쓰인다. 이 예제에서 실행할 때 수행하는 일은 선택된 본문의 멤버 호출, 문자열 변환과 결합, 그리고 출력이다. `requires` 식의 결과를 확인하기 위해 실행 중에 멤버 함수를 호출하거나 분기하지 않는다. [N4861 [expr.prim.req]](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.req) · [N4861 [over.match.viable]](https://timsong-cpp.github.io/cppwp/n4861/over.match.viable)

## 실습 및 해설

실습마다 원본 예제의 사본에서 시작한다. 컴파일 실패를 예측한 사본은 다음 명령으로 각각 검사한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -fsyntax-only /tmp/karn-cpp19-fail.cpp
```

??? question "초급. id()가 없는 알림과 반환 타입이 다른 알림"
    `main` 바로 앞에 두 타입을 추가한다. `DraftNotice` 두 건으로 호출하는 사본과 `ShortNotice` 두 건으로 호출하는 사본을 각각 만든다. 각 사본에서 아래 호출 두 줄 중 하나만 `main`에 추가해 컴파일한다.

    ```cpp
    struct DraftNotice {};
    struct ShortNotice {
        short id() const { return 7; }
    };
    ```

    ```cpp
    std::cout << format_pair(DraftNotice{}, DraftNotice{}) << '\n';
    std::cout << format_pair(ShortNotice{}, ShortNotice{}) << '\n';
    ```

    ??? success "해설"
        두 호출 모두 제약을 만족하는 오버로드가 없다. `DraftNotice`에서는 멤버 호출 자체가 성립하지 않고, `ShortNotice`에서는 호출이 성립하지만 `short`가 `std::same_as<int>`를 만족하지 않는다. `ShortNotice` 사본에서 `NumberedNotice`의 요구사항을 `notice.id();`로 바꿔 빌드하면 `std::to_string`에 전달할 때 `short`가 `int`로 승격되어 마지막에 `7, 7`이 출력된다.

??? question "중급. 가장 작은 알림 타입으로 요구사항과 업무 규칙 확인하기"
    `main` 바로 앞에 아래 타입과 검사를 추가한다. 이어서 `main` 마지막에서 실제로 두 건을 넘겨 호출한다. 번호가 양수여야 한다면 어느 시점에 확인해야 할까?

    ```cpp
    struct UnassignedNotice {
        int id() const { return 0; }
    };

    static_assert(NumberedNotice<UnassignedNotice>);
    ```

    ```cpp
    std::cout << format_pair(UnassignedNotice{}, UnassignedNotice{}) << '\n';
    ```

    ??? success "해설"
        필드나 기반 클래스가 없어도 `const` 객체의 `id()`가 `int`를 반환하므로 `static_assert`가 통과한다. 실제 호출은 번호만 다루는 특수화를 사용해 `0, 0`을 출력한다. 양수 여부는 실제 값을 알 수 있는 생성이나 입력 처리 단계 등에서 검사한다.

??? question "고급. 명시한 타입이 바뀌면 어떤 오버로드를 고를까?"
    세 번째 출력 바로 뒤에 다음 호출을 추가한 후 두 줄을 비교한다.

    ```cpp
    std::cout << format_pair<Notice>(
        PriorityNotice{{12}, 1}, PriorityNotice{{15}, 2}) << '\n';
    ```

    ??? success "해설"
        원래 호출의 `T`는 `PriorityNotice`이므로 채널명과 번호를 출력한다. 추가한 호출은 두 인수를 `const Notice&`에 바인딩한다. `T = Notice`에는 `channel()`이 없으므로 번호만 다루는 오버로드가 선택되어 `12, 15`가 출력된다.

## 확인 퀴즈

??? question "Q1. requires 식과 requires 절은 각각 어떤 일을 하는가?"
    `NumberedNotice` 정의와 첫 번째 `format_pair` 선언을 비교하자.

    ??? success "정답과 해설"
        requires 식은 요구사항의 유효성을 검사해 `bool` 값을 만든다. requires 절은 선언에 제약을 붙여 호출 후보가 이를 만족해야 한다고 지정한다.

??? question "Q2. id()가 short를 반환하면 NumberedNotice를 만족하는가?"
    단순 요구사항과 화살표가 있는 복합 요구사항을 비교하자.

    ??? success "정답과 해설"
        `short`는 이 예제의 `std::same_as<int>`를 만족하지 않는다. `id()` 호출의 유효성만 확인하는 단순 요구사항이라면 통과한다.

??? question "Q3. PriorityNotice 두 건에는 왜 채널명도 출력되는가?"
    두 오버로드의 제약이 어떤 관계인지 살펴보자.

    ??? success "정답과 해설"
        두 오버로드의 제약을 모두 만족한다. 같은 매개변수 형태에서 `LabeledNotice`가 `NumberedNotice`를 포함하고 요구사항을 더하므로 채널명까지 다루는 오버로드가 선택된다.

??? question "Q4. DraftNotice 두 건을 전달하면 18강과 19강에서 각각 어디서 실패하는가?"
    같은 `T`를 추론할 수 있는지부터 확인하자.

    ??? success "정답과 해설"
        두 강의 모두 `T`는 `DraftNotice`로 정할 수 있다. 18강에서는 선택된 템플릿의 본문에서 `id()` 호출이 실패한다. 19강에서는 그 연산을 요구하는 제약을 만족하지 못해 호출할 오버로드가 없다.

??? question "Q5. 제약 검사를 통과하면 번호가 1 이상임도 보장되는가?"
    requires 식 안에서 실제 객체의 번호를 읽는지 살펴보자.

    ??? success "정답과 해설"
        제약은 `const T&`에서 호출이 가능하고 반환 타입이 `int`인지 확인한다. 실습의 `UnassignedNotice`처럼 0을 반환하는 타입도 통과하므로, 값에 대한 규칙은 별도로 처리한다.

지금까지는 알림 두 건을 묶었다. [20. STL 컨테이너](stl-containers.md)에서는 `std::vector<Notice>`처럼 원소 타입을 정해 여러 알림을 저장하고, 삽입과 접근 방식에 따라 컨테이너를 선택하는 법을 살펴본다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 원문](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [expr.prim.req] — requires 식과 요구사항](https://timsong-cpp.github.io/cppwp/n4861/expr.prim.req)
- [N4861 [temp.constr] — 템플릿 제약](https://timsong-cpp.github.io/cppwp/n4861/temp.constr)
- [N4861 [temp.constr.order] — 제약에 따른 순서](https://timsong-cpp.github.io/cppwp/n4861/temp.constr.order)
