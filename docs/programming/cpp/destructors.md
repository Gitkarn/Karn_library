# 11. 소멸자

다운로드 요청을 만들다 오류가 나면 먼저 열어 둔 연결은 누가 닫을까? 연결과 요청을 모두 준비한 뒤 `return`할 때와, 생성자가 도중에 예외를 던질 때를 비교해 보자.

## 학습 목표

정상 반환, 생성 실패, 생성이 끝난 뒤의 예외에서 **어디까지 초기화가 완료되었는지**를 근거로 어떤 소멸자가 어떤 순서로 호출되는지 예측한다.

## 핵심 개념

요청을 정리하는 동안 연결이 필요하다면, 연결을 먼저 준비하고 마지막에 닫아야 한다. [10강 생성자](constructors.md)의 `Reading` 예제처럼 비정적 멤버는 클래스에 선언한 순서로 초기화된다. 예제에서 `connection`을 `request` 앞에 선언하면 파괴할 때는 요청부터 정리하므로 그동안 연결이 살아 있다.

### 동작 원리

- **정상 반환.** `return`으로 블록을 벗어나면 그 블록에서 생성이 끝난 자동 저장 기간 객체가 생성 완료의 역순으로 파괴된다. `Download`는 먼저 `~Download()` 본문을 실행하고, 이어서 멤버 `request`, `connection`을 파괴한다. 기반 클래스가 있는 일반 클래스에서도 소멸자 본문 뒤에 멤버가 먼저 파괴되며, 그 뒤에 기반 클래스 서브객체가 초기화의 역순으로 파괴된다. [N4861 [stmt.jump]](https://timsong-cpp.github.io/cppwp/n4861/stmt.jump) · [N4861 [class.dtor]](https://timsong-cpp.github.io/cppwp/n4861/class.dtor)
- **생성자 본문에서 실패.** 이 예제의 생성자는 다른 생성자에게 위임하지 않는다. 생성자 본문이 예외로 끝나면 `Download` 자체의 소멸자 본문은 실행되지 않는다. 이미 초기화를 마친 멤버는 생성 완료의 역순인 `request`, `connection` 순으로 파괴된다. 이 정리는 예외 처리기인 `catch`에 도달하기 전에 일어난다. [N4861 [class.base.init]](https://timsong-cpp.github.io/cppwp/n4861/class.base.init) · [N4861 [except.ctor]](https://timsong-cpp.github.io/cppwp/n4861/except.ctor)
- **생성이 끝난 뒤 예외.** 아래 중급 실습처럼 `Download`의 생성이 끝난 다음 작업에서 예외가 나면, `catch`로 이동하는 동안 완성된 `download`가 파괴된다. `finish download`, `release request`, `release connection` 순서는 정상 반환에서와 같다. [N4861 [except.ctor]](https://timsong-cpp.github.io/cppwp/n4861/except.ctor)

## 실행 예제

`Trace`는 연결과 요청의 준비·정리를 로그로 보여주는 객체다. 실제 네트워크에 접속하지 않는다. 먼저 `run(false)`와 `run(true)`에서 `finish download`가 각각 출력될지 예측해 보자.

```cpp
--8<-- "examples/cpp/11.cpp"
```

저장소 루트에서 C++20으로 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror examples/cpp/11.cpp -o /tmp/karn-cpp11
/tmp/karn-cpp11
```

예상 출력

```text
--8<-- "examples/cpp/expected/11.txt"
```

`finish download`는 전체 객체가 완성된 정상 경로에만 나온다. 두 경로 모두 멤버 둘의 생성은 끝났으므로 `release request`가 `release connection`보다 앞선다.

## 흔한 오해

- **“객체 하나를 정리하려면 소멸자를 직접 호출하면 된다.”** 이 예제의 지역 객체에는 블록을 벗어날 때 자동 호출이 적용된다. `download.~Download()`를 직접 호출한 뒤 같은 자리에 객체를 다시 생성하지 않고 블록을 벗어나면 이미 수명이 끝난 객체의 소멸자가 또 호출되어 정의되지 않은 동작이 된다. [N4861 [basic.life]](https://timsong-cpp.github.io/cppwp/n4861/basic.life) · [N4861 [class.dtor]](https://timsong-cpp.github.io/cppwp/n4861/class.dtor)
- **“가상 소멸자가 없으면 기반 클래스 포인터로 삭제할 때 기반 클래스만 정리된다.”** 실제 객체가 파생 타입이고 일반적인 단일 객체 `delete base_ptr;`로 삭제하는 경우, 접근 가능한 가상 소멸자(예: `public: virtual ~Base() = default;`)가 있으면 파생 객체부터 파괴된다. 이 조건에서 가상 소멸자를 빼면 정의되지 않은 동작이다. 여기서는 C++20의 특수한 `destroying operator delete`를 사용하지 않는 경우를 다룬다. [N4861 [expr.delete]](https://timsong-cpp.github.io/cppwp/n4861/expr.delete)
- **“소멸자에서 던진 예외도 바깥 `catch`에서 잡으면 된다.”** 예외가 `noexcept` 소멸자 밖으로 나가거나, 이미 예외로 스택 풀기 중인 객체를 파괴하다 소멸자 밖으로 또 예외가 나가면 `std::terminate`가 호출된다. 예외 명세를 생략한 소멸자도 기반 클래스나 멤버의 소멸자에 따라 `noexcept`가 적용될 수 있다. 호출자가 정리 실패를 처리해야 한다면 명시적으로 호출하는 `close()` 같은 함수로 실패를 보고할 수 있다. [N4861 [except.spec]](https://timsong-cpp.github.io/cppwp/n4861/except.spec) · [N4861 [except.terminate]](https://timsong-cpp.github.io/cppwp/n4861/except.terminate)

## 심화 교재

### 시스템 및 CPU 관점

일반적인 `delete` 표현식은 객체를 파괴한 뒤 할당 해제 함수를 호출한다. 컴파일러는 소멸자 코드를 호출 위치에 펼치는 등 구현 방식을 선택할 수 있으며, 이 예제에서 관찰할 수 있는 출력 순서를 보존해야 한다. [N4861 [expr.delete]](https://timsong-cpp.github.io/cppwp/n4861/expr.delete) · [N4861 [intro.abstract]](https://timsong-cpp.github.io/cppwp/n4861/intro.abstract)

### 독립 컴파일러 실험

같은 예제를 `-O0`과 `-O2`로 빌드하고 두 실행 로그를 비교한다. 특히 생성 실패 경로에서 두 멤버가 정리된 뒤 `caught`가 나오는지 확인한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -O0 examples/cpp/11.cpp -o /tmp/karn-cpp11-O0
c++ -std=c++20 -Wall -Wextra -Werror -O2 examples/cpp/11.cpp -o /tmp/karn-cpp11-O2
/tmp/karn-cpp11-O0 > /tmp/karn-cpp11-O0.txt
/tmp/karn-cpp11-O2 > /tmp/karn-cpp11-O2.txt
diff -u /tmp/karn-cpp11-O0.txt /tmp/karn-cpp11-O2.txt
```

두 로그가 같으면 `diff`는 아무것도 출력하지 않는다. 생성된 코드를 보고 싶다면 각 빌드 명령에서 `-o` 뒤의 출력 이름을 `.s`로 끝나게 바꾸고 `-S`를 추가한다. 어셈블리에서 소멸자 함수 호출이 보이는지는 컴파일러와 최적화에 따라 달라진다.

## 실습 및 해설

예제 사본을 만들고 원본에서 출발해 각 문제를 따로 풀어 본다. 실행하기 전에 `release`와 `finish download`가 어느 순서로 찍힐지 적는다.

??? question "초급. 멤버 선언 순서 바꾸기"
    `Download`에서 `request` 선언을 `connection` 위로 옮긴다. 정상 경로의 `acquire`와 `release` 순서는 어떻게 바뀔까?

    ??? success "해설"
        `acquire request`가 먼저 나오고, 정리에서는 `release connection`이 먼저 나온다. 요청 정리에 연결이 필요하다면 원래 선언 순서를 사용해야 한다.

??? question "중급. 생성이 끝난 뒤 예외 던지기"
    `run`의 `Download download{fail};`을 `Download download{false};`로 바꾼다. 바로 다음 줄에 `if (fail) { throw std::runtime_error{"download failed"}; }`를 넣는다. 실패 경로에서 새로 보이는 로그는 무엇일까?

    ??? success "해설"
        `ready`가 먼저 나오고 예외가 발생한다. 이제 `Download`가 완성되어 있으므로 스택을 풀면서 `finish download`, `release request`, `release connection` 순으로 출력한 뒤 `caught`가 나온다.

??? question "고급. 두 번째 멤버 생성에서 실패시키기"
    `Trace` 생성자에 두 번째 매개변수 `bool fail = false`를 추가하고, 참이면 `acquire` 출력 전에 `std::runtime_error`를 던지게 한다. `Download`의 생성자 시그니처 뒤에 멤버 초기화 리스트 `: request{"request", fail}`을 붙이고, 생성자 본문의 기존 `if (fail)` 블록을 지운다. 실패 경로에서 어느 객체가 정리될까?

    ??? success "해설"
        `connection`만 생성이 완료된다. 실패 경로의 머리말 다음에 `acquire connection`, `release connection`, `caught`가 나온다. `request` 자신의 소멸자와 `Download`의 소멸자는 둘 다 호출되지 않는다.

## 확인 퀴즈

??? question "Q1. 정상 경로에서 return 다음에 어떤 로그가 순서대로 나오는가?"
    ??? success "정답과 해설"
        `finish download`, `release request`, `release connection` 순이다. 완성된 지역 객체의 소멸자 본문이 먼저 실행되고, 멤버들은 선언 순서의 역순으로 파괴된다.

??? question "Q2. 생성자 본문에서 실패했을 때 caught 직전에는 무엇이 정리되는가?"
    ??? success "정답과 해설"
        `release request`, `release connection`이 순서대로 나온다. 멤버 둘의 초기화는 이미 끝났다. 위임하지 않는 `Download` 생성자는 완료되지 않았으므로 `finish download`는 나오지 않는다.

??? question "Q3. 중급 실습에서 생성이 끝난 뒤 던지면 catch에 들어가기 전 무엇이 달라지는가?"
    ??? success "정답과 해설"
        `ready`가 출력된 뒤 예외가 난다. 완성된 `download`를 스택 풀기에서 파괴하므로 `finish download`, `release request`, `release connection` 다음에 `caught`가 나온다.

??? question "Q4. 기반 클래스 포인터로 파생 객체 하나를 삭제할 때 가상 소멸자는 어떤 역할을 하는가?"
    ??? success "정답과 해설"
        일반적인 단일 객체 `delete`에서 기반 클래스에 접근 가능한 가상 소멸자가 있으면 파생 객체부터 파괴된다. 이 조건에서 가상 소멸자가 없으면 동작이 정의되지 않는다. 이 퀴즈는 `destroying operator delete`를 사용하는 경우를 다루지 않는다.

`Trace`는 언제 정리되는지를 보여준다. [12. RAII](raii.md)에서는 이 수명 규칙을 이용해 실제 자원을 소유 객체에 맡기고, 정상 반환과 예외 양쪽에서 같은 정리 동작을 사용한다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 문서 목록](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/#mailing2020-04)
- [C++ 공개 초안 [class.dtor] — 소멸자 호출과 멤버·기반 클래스 파괴 순서](https://timsong-cpp.github.io/cppwp/n4861/class.dtor)
- [C++ 공개 초안 [except.ctor] — 스택 풀기와 초기화 도중의 파괴](https://timsong-cpp.github.io/cppwp/n4861/except.ctor)
- [C++ 공개 초안 [expr.delete] — 단일 객체 파괴와 저장 공간 해제](https://timsong-cpp.github.io/cppwp/n4861/expr.delete)
- [C++ 공개 초안 [unique.ptr.single.dtor] — `unique_ptr`이 소유 자원을 정리하는 시점](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.dtor)
