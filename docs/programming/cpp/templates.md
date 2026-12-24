# 18. 템플릿

[17. 다형성](polymorphism.md)에서는 기반 클래스 참조를 통해 가상 함수를 호출했다. 참조가 어느 파생 객체에 연결되어 있는지에 따라 실행할 구현이 정해졌다. 이번에는 출처가 다른 알림 두 건의 번호를 문자열로 묶는다. 공통 기반 클래스가 없는 알림에도 같은 함수 정의를 적용하고, 호출에 쓰인 인수의 정적 타입으로 템플릿 인수를 정한다. [N4861 [class.virtual]](https://timsong-cpp.github.io/cppwp/n4861/class.virtual) · [N4861 [temp.deduct.call]](https://timsong-cpp.github.io/cppwp/n4861/temp.deduct.call)

## 학습 목표

- 함수 템플릿의 `T`를 두 인수에서 어떻게 추론하는지 설명하고, 필요한 경우 템플릿 인수를 명시한다.
- 함수 템플릿과 클래스 템플릿에서 구체적인 특수화가 필요해지는 지점을 찾는다.
- 같은 `T`의 추론이 충돌하는 호출과, 추론이 끝난 뒤 본문의 연산이 실패하는 호출을 구분한다.

## 핵심 개념

### 하나의 정의로 두 종류의 알림 다루기

`template <typename T>`의 `T`는 타입 매개변수다. `NoticePair<T>`는 `T` 타입의 알림 두 건을 값으로 보관하는 클래스 템플릿이다. 예제에서 `NoticePair<Notice>`와 `NoticePair<ImportedNotice>`는 서로 다른 클래스 타입이다. 객체를 정의하는 데 완전한 클래스 타입이 필요하므로 각 타입에 해당하는 클래스 템플릿 특수화가 암시적으로 인스턴스화된다. [N4861 [temp.class]](https://timsong-cpp.github.io/cppwp/n4861/temp.class) · [N4861 [temp.inst]](https://timsong-cpp.github.io/cppwp/n4861/temp.inst)

`format_pair(const T& first, const T& second)`는 알림을 읽기 전용 참조로 받아 `id()`를 호출하고 번호를 문자열로 바꾼다. 두 인수가 `Notice`이면 `T`는 `Notice`, 둘 다 `ImportedNotice`이면 `ImportedNotice`다. 예제의 `const` 객체도 `const T&`에 바인딩되며, 이 경우 `const`는 매개변수에 이미 있으므로 `T`에 포함되지 않는다. 두 호출에서 각 특수화의 함수 정의가 필요해지며, 컴파일러는 `T`가 정해진 본문에서 각 `id()` 호출과 문자열 변환을 검사한다. 두 알림 타입 사이에 상속 관계가 없어도 각 타입에서 그 연산이 성립한다. [N4861 [temp.deduct.call]](https://timsong-cpp.github.io/cppwp/n4861/temp.deduct.call) · [N4861 [temp.inst]](https://timsong-cpp.github.io/cppwp/n4861/temp.inst)

### 두 인수가 같은 `T`를 공유할 때

| 호출 | 컴파일러가 확인하는 것 | 결과 |
|---|---|---|
| `format_pair(local.first, local.second)` | 양쪽에서 `T = Notice`를 얻는다. | `format_pair<Notice>`를 호출한다. |
| `format_pair(imported.first, imported.second)` | 양쪽에서 `T = ImportedNotice`를 얻는다. | `format_pair<ImportedNotice>`를 호출한다. |
| `format_pair(local.first, urgent)` | 첫 인수는 `Notice`, 두 번째 인수는 `PriorityNotice`를 제시한다. | 같은 `T`에 대한 추론이 충돌한다. |
| `format_pair<Notice>(local.first, urgent)` | `T`가 `Notice`로 정해졌으므로 두 인수를 `const Notice&`에 바인딩할 수 있는지 확인한다. | 두 번째 참조는 `urgent`의 기반 클래스 부분에 바인딩되며 번호 12를 읽는다. |

컴파일러는 이 혼합 호출에서 두 추론 결과를 공통 기반 타입으로 합치지 않는다. 명시 지정은 타입을 먼저 정하고 그에 맞게 인수를 전달하는 방법이다. 예를 들어 `format_pair<Notice>(local.first, imported.first)`에는 `ImportedNotice`를 `const Notice&`에 바인딩할 변환이 없으므로, 명시 지정만으로 호출이 성립하지 않는다. [N4861 [temp.deduct.call]](https://timsong-cpp.github.io/cppwp/n4861/temp.deduct.call) · [N4861 [temp.arg.explicit]](https://timsong-cpp.github.io/cppwp/n4861/temp.arg.explicit) · [N4861 [dcl.init.ref]](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.ref)

## 실행 예제

출처별로 어떤 `T`가 사용되는지 짚어 보고, 마지막 호출에서 어느 객체의 번호가 찍힐지 예측한다.

```cpp
--8<-- "examples/cpp/18.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/18.cpp -o /tmp/karn-cpp18
/tmp/karn-cpp18
```

예상 출력

```text
--8<-- "examples/cpp/expected/18.txt"
```

## 심화 교재

### 추론 성공과 본문 인스턴스화

본문의 `first.id()`에서 멤버를 찾으려면 `T`가 정해져야 한다. 아래 실습의 `DraftNotice` 두 건을 전달하면 두 인수에서 같은 `T`를 얻지만, 그 타입에는 `id()`가 없어서 선택된 특수화의 함수 본문에서 오류가 발생한다. 추론 충돌에는 두 인수의 타입을, 본문 오류에는 그 타입에서 사용할 수 있는 연산을 확인한다. [N4861 [temp.dep]](https://timsong-cpp.github.io/cppwp/n4861/temp.dep) · [N4861 [temp.inst]](https://timsong-cpp.github.io/cppwp/n4861/temp.inst)

### 특수화와 실행 파일의 크기

타입이 정해지면 컴파일러는 각 특수화에서 호출할 `id()`를 알 수 있다. 최적화에 따라 그 호출을 인라인하거나 출력에 쓸 문자열의 일부를 미리 계산할 수 있다. 특수화가 많으면 컴파일 시간이나 코드 크기가 늘 수 있지만, 특수화 수만으로 실행 파일에 남는 함수나 명령의 수를 셀 수는 없다. 타깃 컴파일러에서 `-O0`과 `-O2`로 각각 빌드해 출력이 같은지 확인하고, 필요하다면 `-S`로 생성된 어셈블리를 비교한다. [N4861 [temp.inst]](https://timsong-cpp.github.io/cppwp/n4861/temp.inst) · [N4861 [intro.abstract]](https://timsong-cpp.github.io/cppwp/n4861/intro.abstract)

## 실습 및 해설

실습마다 원본 예제를 별도 파일에 복사한다. 컴파일 실패를 다루는 실습은 다음 명령으로 사본만 검사한다. 진단의 표현과 표시 위치는 컴파일러에 따라 달라진다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -fsyntax-only /tmp/karn-cpp18-fail.cpp
```

??? question "초급. 알림 두 건의 타입이 달라지면?"
    `/tmp/karn-cpp18-fail.cpp`의 마지막 출력에서 `format_pair<Notice>(local.first, urgent)`를 `format_pair(local.first, urgent)`로 바꾼다. 실패하는 이유를 설명하고 명시 지정을 복원해 실행한다.

    ??? success "해설"
        첫 인수에서 추론한 `Notice`와 둘째 인수에서 추론한 `PriorityNotice`가 충돌한다. `<Notice>`를 복원하면 둘째 참조를 `urgent`의 기반 클래스 부분에 연결할 수 있어 다시 `explicit: 7, 12`가 출력된다.

??? question "중급. 두 인수의 타입을 맞추면 본문도 성립할까?"
    새 `/tmp/karn-cpp18-fail.cpp` 사본에서 `main` 바로 앞에 아래 타입을 추가한다. 다음 호출을 `main` 마지막에 넣고 사본을 컴파일한다.

    ```cpp
    struct DraftNotice {};
    ```

    ```cpp
    std::cout << format_pair(DraftNotice{}, DraftNotice{}) << '\n';
    ```

    ??? success "해설"
        두 인수에서 모두 `T = DraftNotice`를 얻는다. 선택된 함수 본문에서 `first.id()`와 `second.id()`를 검사할 때 사용할 멤버가 없다. 19강에서도 이 타입을 전달해 진단의 원인을 비교한다.

??? question "고급. 같은 T와 독립적으로 추론되는 auto 비교하기"
    새 사본에서 함수의 `template <typename T>` 줄을 지우고 시그니처를 아래처럼 바꾼다. `main` 마지막의 명시 호출을 `format_pair(local.first, imported.first)`로 바꾸고, 앞의 출력 라벨을 `mixed: `로 수정한다. 더 이상 사용하지 않는 `const PriorityNotice urgent{{12}, 1};` 줄을 지우고 실행한다.

    ```cpp
    std::string format_pair(const auto& first, const auto& second) {
        return std::to_string(first.id()) + ", " + std::to_string(second.id());
    }
    ```

    ??? success "해설"
        C++20의 축약 함수 템플릿에서 두 `auto`는 각각 독립된 타입 매개변수에 대응한다. 첫 인수는 `Notice`이고 둘째는 `ImportedNotice`여도 각 타입에서 `id()`가 성립해 `mixed: 7, 21`이 출력된다. 두 인수의 타입을 하나로 묶고 싶다면 원래처럼 같은 `T`를 쓴다. [N4861 [dcl.fct]](https://timsong-cpp.github.io/cppwp/n4861/dcl.fct)

## 확인 퀴즈

??? question "Q1. NoticePair<Notice>와 NoticePair<ImportedNotice>는 같은 타입인가?"
    각 객체의 두 멤버가 어떤 타입인지 확인하자.

    ??? success "정답과 해설"
        두 객체의 멤버 타입이 각각 `Notice`와 `ImportedNotice`로 달라지며, 둘은 서로 다른 클래스 템플릿 특수화다.

??? question "Q2. format_pair(local.first, urgent)에서 왜 Notice를 자동으로 고르지 않는가?"
    각 `const T&`에 대응하는 인수를 하나씩 살펴보자.

    ??? success "정답과 해설"
        첫 인수는 `Notice`를, 둘째는 `PriorityNotice`를 추론한다. 하나의 `T`에 서로 다른 결과가 나와 추론이 실패한다. `<Notice>`를 명시하면 추론 대신 이미 정해진 참조 타입에 인수를 바인딩할 수 있는지 확인한다.

??? question "Q3. DraftNotice를 두 번 전달한 호출은 왜 실패하는가?"
    먼저 `T`를 정한 뒤 함수 본문의 두 호출을 확인하자.

    ??? success "정답과 해설"
        `T`는 `DraftNotice`로 정해진다. 그 타입으로 함수 본문을 검사하면 `id()`를 찾을 수 없다.

??? question "Q4. 두 종류의 T로 호출하면 실행 파일에 함수가 꼭 두 개 남는가?"
    컴파일러가 호출을 인라인할 경우를 생각해 보자.

    ??? success "정답과 해설"
        두 특수화가 사용되어도 인라인 등으로 실행 파일에 별도 함수가 남지 않을 수 있다. 특수화는 언어 차원의 개념이고, 기계어와 심벌의 배치는 컴파일러와 링커의 결과다.

[19. Concepts](concepts.md)에서는 같은 알림 함수의 선언에 `id()` 요구사항을 적고, 호출이 어떤 단계에서 거절되는지 비교한다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 원문](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [temp.deduct.call] — 함수 호출에서의 템플릿 인수 추론](https://timsong-cpp.github.io/cppwp/n4861/temp.deduct.call)
- [N4861 [temp.arg.explicit] — 명시적 템플릿 인수](https://timsong-cpp.github.io/cppwp/n4861/temp.arg.explicit)
- [N4861 [temp.inst] — 암시적 인스턴스화](https://timsong-cpp.github.io/cppwp/n4861/temp.inst)
