# 15. 스마트 포인터

[14. 이동](moving.md)에서 `std::move`를 써서 한 소유자가 가진 정리 책임을 다른 소유자에게 넘겼다. 이번에는 초안을 발행하는 프로그램에서 언제 단독 소유를 넘기고, 언제 여러 곳에서 수명을 함께 유지하며, 언제 살아 있는 객체만 잠시 열어 볼지 결정한다. 자원 획득과 예외 때의 정리 순서는 [12. RAII](raii.md)에서 확인할 수 있다.

## 학습 목표

- `std::unique_ptr<T>`를 값으로 받아 소유권을 넘기는 함수와 `const T&`로 객체를 빌리는 함수를 구분한다.
- `std::shared_ptr<T>`를 복사하거나 비웠을 때 마지막 소유자가 언제 사라지는지 추적한다.
- `std::weak_ptr<T>::lock()`의 성공·실패를 처리하고, 순환하는 관계에서 어느 방향을 비소유로 둘지 설명한다.

## 핵심 개념

### 초안을 빌려 보기와 소유권 넘기기

| 함수 호출 | 함수가 받는 것 | 객체의 수명 |
|---|---|---|
| `preview(*draft)` | 읽기용 `const Document&` | 호출자가 소유권을 유지한다. 예제의 함수는 호출 중에만 참조를 사용한다. |
| `publish(std::move(draft))` | 값으로 받는 `std::unique_ptr<Document>` | 이동 생성이 호출자의 소유권을 함수 매개변수로 넘기고, 호출자의 `draft`는 빈다. |
| `Published{std::move(draft)}` (함수 안) | 매개변수의 단독 소유권 | 같은 `Document`의 정리 책임이 새 공유 소유 그룹으로 옮겨 간다. 함수가 반환한 뒤 발행 목록이 소유권을 갖는다. |

`std::make_unique<Document>("guide")`는 초안을 만들고 첫 소유자를 반환한다. `unique_ptr`의 복사 생성자는 삭제되어 있으므로 단독 소유자를 복사할 수 없다. 예제의 `static_assert`들은 단독 소유자의 복사가 불가능하고, `unique_ptr`에서 `shared_ptr`로는 이동해 초기화할 수 있으며, 반대 방향의 생성은 지원되지 않음을 컴파일할 때 확인한다. [N4861 [unique.ptr.single]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single) · [N4861 [unique.ptr.single.ctor]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.ctor) · [N4861 [util.smartptr.shared.const]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared.const)

호출 중 객체가 반드시 필요하면 예제처럼 `const Document&`로 받는다. 객체가 없을 수도 있는 호출이라면 `const Document*`로 받아 널을 검사할 수 있다. `draft.get()`으로 얻은 주소나 `*draft`로 얻은 참조는 객체의 수명을 연장하지 않는다. 소유자가 객체를 정리한 뒤까지 보관해 사용하면 안 된다. [N4861 [unique.ptr.single.observers]](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single.observers) · [N4861 [basic.life]](https://timsong-cpp.github.io/cppwp/n4861/basic.life)

### 발행 목록, 독자, 북마크의 수명

`auto reader = catalog;`는 문서 한 부를 더 만드는 대신 같은 문서의 공유 소유자 하나를 추가한다. 그 뒤 만든 `bookmark`는 관찰자이므로 소유자 수는 여전히 2다. 목록에서 `catalog.reset()`을 해도 `reader`가 남아 있어서 문서는 살아 있다. [N4861 [util.smartptr.shared.const]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared.const) · [N4861 [util.smartptr.shared.dest]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared.dest) · [N4861 [util.smartptr.weak]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.weak)

`if (auto open = bookmark.lock())`의 첫 호출은 성공한다. 반환된 `open`이 공유 소유권을 가지므로 그 블록 안에서 `reader.reset()`을 호출해도 문서를 읽을 수 있다. 블록 끝에서 마지막 소유자 `open`이 파괴되면 문서가 소멸한다. 같은 북마크로 다시 `lock()`을 호출하면 빈 `shared_ptr`이 돌아오고 `else`가 실행된다. [N4861 [util.smartptr.shared.dest]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared.dest) · [N4861 [util.smartptr.weak.obs]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.weak.obs)

### 폴더의 어느 방향을 비소유로 둘까?

부모 폴더는 자식 폴더를 보관하므로 `child`를 `shared_ptr`로 둔다. 이 예제에서는 탐색 중인 코드도 지역 변수 `child`로 자식 폴더를 별도로 소유한다. 반대로 자식에서 부모를 찾아가는 링크는 탐색에만 쓰고, 자식이 열려 있다는 이유로 부모까지 계속 남겨 둘 필요는 없다. 따라서 `parent`는 `weak_ptr`로 두고 접근 시 `lock()`으로 확인한다.

양방향을 모두 공유 소유로 만들면, 지역 소유자가 모두 사라져도 두 폴더가 상대의 마지막 소유자로 남는 순환이 생긴다. 각 소멸자가 시작할 수 없어 멤버도 정리되지 않는다. 예제에서는 자식의 역방향 링크가 부모의 수명을 늘리지 않으므로, `root.reset()`에서 부모가 먼저 소멸하고 `child.reset()`에서 자식이 소멸한다. 마지막 줄 `folders destroyed: 2`로 두 소멸을 확인한다. [N4861 [util.smartptr.shared.dest]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared.dest) · [N4861 [util.smartptr.weak.obs]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.weak.obs)

## 실행 예제

`reader.reset()`과 `open`의 블록 끝 중 어느 쪽에서 문서가 소멸할지, `root.reset()` 후 어느 폴더에 계속 접근할 수 있을지 예측한다.

```cpp
--8<-- "examples/cpp/15.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/15.cpp -o /tmp/karn-cpp15
/tmp/karn-cpp15
```

예상 출력

```text
--8<-- "examples/cpp/expected/15.txt"
```

## 심화 교재

### 공유의 단위와 구현 비용

기존 소유자와 공유하려면 `shared_ptr`를 복사하거나 `weak_ptr::lock()`의 결과를 받는다. 이미 관리 중인 주소를 `get()`으로 꺼내어 다른 `shared_ptr`의 원시 포인터 생성자에 전달하면 독립된 소유 그룹이 생긴다. 두 그룹이 각자 같은 객체를 정리하게 되므로 한 주소의 소유권을 이렇게 다시 등록하면 안 된다. [N4861 [util.smartptr.shared.const]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared.const) · [N4861 [util.smartptr.shared.dest]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared.dest)

일반적인 구현은 소유자 수와 관찰에 필요한 정보를 제어 블록에 보관한다. `std::make_shared`는 보통 객체와 제어 블록을 한 번에 할당하며, 표준 초안은 최대 한 번의 할당을 권고한다. 함께 할당하는 구현에서는 마지막 공유 소유자가 사라질 때 객체의 소멸자가 실행되어도, 관찰자가 남아 있으면 함께 할당한 메모리의 반환은 늦어질 수 있다. 공유 소유자를 복사하거나 없앨 때 참조 카운트를 갱신하는 비용도 있으므로, 호출 중에만 사용하는 참조까지 공유 소유자로 만들 필요는 없다. [N4861 [util.smartptr.shared.create]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared.create) · [N4861 [util.smartptr.shared]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared)

### 수명 확인과 동시 접근

`lock()`은 객체가 아직 살아 있는지 확인하고 공유 소유권을 얻는 과정을 원자적으로 처리한다. 여러 스레드에서는 `expired()`가 `false`였어도 확인 다음 줄에 마지막 소유자가 사라질 수 있다. 접근 여부는 `lock()`이 반환한 포인터로 판단하고, 사용하는 동안 그 포인터를 유지한다. 단일 스레드 예제의 `use_count()`는 수명을 추적하는 로그에 쓰인다. 여러 스레드에서 `use_count() == 1`은 독점 접근이나 접근 간 순서를 보장하지 않는다. 공유 포인터가 객체를 살려 두는 것과 객체의 멤버를 동시에 안전하게 읽고 쓰는 것은 별개다. 공유 상태를 수정한다면 뮤텍스 같은 별도의 동기화가 필요하다. [N4861 [util.smartptr.weak.obs]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.weak.obs) · [N4861 [util.smartptr.shared.obs]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared.obs) · [N4861 [util.smartptr.shared]](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared)

## 실습 및 해설

각 실습은 원본 예제의 사본에서 시작하고, 위와 같은 옵션으로 빌드한다.

??? question "초급. 초안을 포인터로 빌리기"
    `preview(*draft);`를 `if (const Document* borrowed = draft.get()) { preview(*borrowed); }`로 바꾼다. 같은 조건문을 `auto catalog = publish(std::move(draft));` 바로 뒤에도 넣는다. `preview: guide`가 몇 번 나오는지 예측한다.

    ??? success "해설"
        한 번 나온다. 이동 전에는 `get()`이 문서 주소를 반환하고 조건문 안에서만 빌려 읽는다. 이동 후 `draft.get()`은 널이다. 문서는 계속 `catalog`가 소유하므로, 두 번째 조건문을 건너뛰는 것은 문서가 소멸했다는 뜻이 아니다.

??? question "중급. 독자가 북마크 두 번째 열기까지 남아 있게 하기"
    첫 `lock()` 블록 안의 `reader.reset();`을 두 번째 `if`·`else` 전체가 끝난 바로 다음 줄로 옮긴다. 두 번째 열기의 결과와 문서 소멸 로그의 위치를 예측한다.

    ??? success "해설"
        첫 `open`이 사라진 뒤에도 `reader`가 남아 있으므로 두 번째 `lock()`도 성공한다. `open from bookmark: guide`가 두 번 나오고, 두 번째 블록 이후의 `reader.reset()`에서 `destroy document: guide`가 출력된다. `bookmark expired`는 나오지 않는다.

??? question "고급. 양방향 공유를 관찰하고 종료 전에 끊기"
    `Folder::parent`를 `std::shared_ptr<Folder>`로 바꾸고, 폴더를 다루는 함수의 `child->parent.lock()` 두 곳을 모두 `child->parent`로 바꾼다. 출력 문구 `parent expired for: `도 `parent link empty for: `로 바꾼다. 다음 세 줄을 `root.reset();` 바로 앞에 **함께** 넣고, 마지막 소멸 횟수까지 확인한다.

    ```cpp
    std::cout << "root owners before break: " << root.use_count() << '\n';
    child->parent.reset();
    std::cout << "root owners after break: " << root.use_count() << '\n';
    ```

    ??? success "해설"
        `root`와 `child->parent`가 같은 부모를 소유하므로 처음에는 2다. 첫 `if`의 지역 변수 `parent`는 이미 파괴되었다. `child->parent.reset()`으로 역방향 링크를 끊으면 1이 되고, 그다음 `root.reset()`에서 부모가 소멸한다. `parent link empty for: notes`는 역방향 링크를 직접 비운 결과다. 마지막에는 자식도 소멸해 `folders destroyed: 2`가 출력된다.

## 확인 퀴즈

??? question "Q1. preview(*draft)와 publish(std::move(draft)) 뒤 초안 소유자는 각각 누구인가?"
    각 함수가 받는 매개변수 타입을 확인하자.

    ??? success "정답과 해설"
        미리 보기 뒤에는 호출자의 `draft`가 계속 소유한다. 발행 함수는 값 매개변수로 소유권을 인수한 뒤 공유 포인터로 넘기므로, 반환 후에는 `catalog`가 소유하고 호출자의 `draft`는 비어 있다.

??? question "Q2. 발행 예제에서 reader.reset() 직후에도 open->title을 읽을 수 있는 이유는?"
    성공한 `lock()`이 반환한 포인터의 타입을 확인하자.

    ??? success "정답과 해설"
        `open`은 공유 소유자다. `reader`를 비운 뒤에도 `open`이 문서를 소유하며, 블록을 벗어날 때 마지막 소유자가 사라져 문서가 소멸한다.

??? question "Q3. expired()가 false라면 다음 줄의 lock()도 반드시 성공하는가?"
    두 호출 사이에 다른 스레드가 무엇을 할 수 있을지 생각해 보자.

    ??? success "정답과 해설"
        다른 스레드가 그사이 마지막 소유자를 없앨 수 있으므로 `lock()`이 비어 있을 수 있다. 한 번의 `lock()`으로 공유 소유권을 얻고 반환값을 검사한 뒤, 그 결과가 살아 있는 동안 객체를 사용한다.

??? question "Q4. 역방향 링크에 weak_ptr를 고른 이유는?"
    자식을 열어 둔 상태에서 루트를 닫는 경우를 생각해 보자.

    ??? success "정답과 해설"
        부모가 자식을 보관하지만, 자식은 탐색을 위해 부모를 가리킬 뿐이다. 역방향을 비소유 링크로 두면 자식이 열려 있어도 마지막 부모 소유자가 사라질 때 부모가 정리된다.

??? question "Q5. 공유 문서를 받으려면 catalog를 복사할까, catalog.get()으로 새 소유자를 만들까?"
    원시 주소와 공유 소유 그룹을 구분하자.

    ??? success "정답과 해설"
        `catalog`를 복사한다. 복사본이 같은 소유 그룹에 참가한다. 원시 포인터로 새 `shared_ptr`를 만들면 독립 소유 그룹이 생겨 같은 문서를 두 그룹이 각각 정리하려 한다.

이 강의의 부모·자식 폴더는 별개 객체이고 스마트 포인터로 연결된다. [16. 상속](inheritance.md)에서는 파생 객체 안에 기반 클래스 부분이 있을 때, 파생 객체를 기반 클래스의 참조로 어떻게 다룰 수 있는지 살펴본다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861 원문](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [unique.ptr.single] — 단독 소유 포인터의 연산](https://timsong-cpp.github.io/cppwp/n4861/unique.ptr.single)
- [N4861 [util.smartptr.shared] — 공유 소유와 객체 소멸](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.shared)
- [N4861 [util.smartptr.weak.obs] — 약한 참조와 lock()](https://timsong-cpp.github.io/cppwp/n4861/util.smartptr.weak.obs)
