# 05. 참조

[04강 오버로딩](overloading.md)에서는 인자의 타입으로 호출할 함수를 골랐다. 이번에는 참조가 어떤 객체에 결합하는지와 그 객체의 수명을 살펴본다.

## 학습 목표

- 참조 초기화와 참조를 통한 대입을 구분한다.
- `const&`로 기존 객체의 새 값을 관찰한다.
- 임시 객체의 수명이 연장되는 선언과 대상이 먼저 사라지는 경우를 구분한다.

## 핵심 개념

[03강 함수](functions.md)에서 참조 매개변수가 호출자의 객체에 결합하는 것을 봤다. `int& alias = first;`는 `alias`를 `first`의 다른 이름으로 만든다. 이후 `alias = second;`는 `second`의 **값**을 `first`에 쓰는 대입이다. 결합한 대상은 계속 `first`다.

`const int& view = first;`로 읽더라도 원래 객체가 불변이 되는 것은 아니다. `first`를 통해 값을 바꾸면 `view`에서도 새 값이 보인다. 참조를 사용하려면 대상 객체가 계속 살아 있어야 한다.

식 `first`는 이미 존재하는 객체를 가리키는 lvalue이고, `make_score()`는 `int` 값을 반환하는 prvalue다. 이 예제에서는 `int&`와 `const int&` 모두 `first`에 결합할 수 있다. `make_score()`에는 `const int&`를 써서 결과로 만들어진 임시 객체에 결합할 수 있다. 수정 가능한 lvalue에 결합하는 `int&`로는 이 임시 객체에 결합할 수 없다.

## 실행 예제

`alias = second` 뒤에 `second`만 바꾸면 `alias`는 무엇을 읽을까? `first`를 바꾼 뒤 `view`에 보이는 값도 예측한다.

```cpp
--8<-- "examples/cpp/05.cpp"
```

저장소 루트에서 빌드·실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/05.cpp -o "$lab_dir/references"
"$lab_dir/references"
```

```text
--8<-- "examples/cpp/expected/05.txt"
```

첫 대입은 `first`에 `2`를 쓴다. `second`가 `4`가 돼도 `alias`는 `first`를 읽는다. `view`도 `first`를 읽으므로 `6`이 보인다. 마지막 선언에서 `make_score()`는 값을 반환하고, 그 결과로 만들어진 임시 객체의 수명은 직접 결합한 지역 참조 `temporary`의 수명까지 연장된다.

## 시스템 및 CPU 관점

C++는 참조가 별도의 저장 공간을 차지하도록 요구하지 않는다. ABI는 참조 매개변수를 주소로 전달할 수 있다. 컴파일러는 여러 참조가 같은 객체를 가리킬 가능성을 고려하거나, 관계가 분명하면 별도의 주소 저장을 생략할 수도 있다.

## 실습 및 해설

아래 세 실습은 각각 원본에서 시작한다. `cp examples/cpp/05.cpp "$lab_dir/references-lab.cpp"`로 복사한 뒤, 실행 예제 명령의 소스를 사본으로 바꿔 실행한다.

## 참고 자료

- [N4861 [dcl.ref] — 참조 선언](https://timsong-cpp.github.io/cppwp/n4861/dcl.ref)
- [N4861 [dcl.init.ref] — 결합과 대입](https://timsong-cpp.github.io/cppwp/n4861/dcl.init.ref)

## 심화 교재: 참조와 값 범주

### 동작 모델

```mermaid
flowchart LR
    A["참조 초기화"] --> B["대상에 결합"]
    B --> C["대상이 살아 있는 동안"]
    C --> D["대상 읽기 또는 허용된 쓰기"]
```

### 독립 컴파일러 실험

#### 실험 1

최적화 수준만 바꿔 출력이 같은지 확인한다.

```bash
for opt in O0 O2; do
  c++ -std=c++20 -Wall -Wextra -Werror -pedantic "-$opt" examples/cpp/05.cpp -o "$lab_dir/references-$opt"
  "$lab_dir/references-$opt" > "$lab_dir/references-$opt.txt"
done
diff -u "$lab_dir/references-O0.txt" "$lab_dir/references-O2.txt"
```

#### 실험 2

호스트 어셈블리를 생성하고 출력에 쓰는 값 중 상수로 남은 것이 있는지 찾아본다.

```bash
c++ -std=c++20 -Wall -Wextra -Werror -pedantic -O2 -S examples/cpp/05.cpp -o "$lab_dir/references.s"
```

### CPU 실행 및 성능 분석

이 예제의 값은 고정되어 있어 최적화기가 여러 계산을 상수로 치환할 수 있다. 참조를 위한 주소나 별도 명령이 보이는지는 구현에 따라 달라진다.

### 난이도별 실습 및 해설

??? question "초급. 대입 전에 읽어 보기"
    `alias = second;` 바로 전에 다음 줄을 추가한다. 앞뒤에서 `alias`가 읽을 값을 예측하고 실행한다.

    ```cpp
    std::cout << "before assignment: " << alias << '\n';
    ```

    ??? success "해설"
        추가 출력은 `before assignment: 1`이다. 대입 뒤에는 같은 객체 `first`에 값 `2`가 들어간다.

??? question "중급. 처음부터 둘째 객체에 결합하기"
    `int& alias = first;`를 `int& alias = second;`로 바꾼다. 첫 두 줄을 예측하고 실행한다.

    ??? success "해설"
        첫 줄은 `assigned: first=1 second=2`이고 둘째 줄은 `after second changes: alias=4 second=4`다. 초기화에서 `alias`의 대상이 이미 `second`로 정해졌다.

??? question "고급. 반환값을 별도 객체에 저장한 뒤 결합하기"
    마지막 지역 참조 선언을 아래 두 줄로 바꾼다. 같은 출력이 나오는 이유를 설명한다.

    ```cpp
    const int saved = make_score();
    const int& temporary = saved;
    ```

    ??? success "해설"
        마지막 줄은 계속 `direct binding: 9`다. 이번에는 지역 객체 `saved`에 결합하며 그 객체는 출력 시점까지 살아 있다. 지역 객체의 참조를 함수 밖으로 반환하는 경우에는 그 객체의 수명이 끝난다. 또한 함수의 참조 매개변수에 결합한 임시를 그대로 참조로 돌려받아도 그 임시의 수명이 새로 연장되지는 않는다.

### 참고 자료

- [N4861 [class.temporary] — 임시 객체의 수명](https://timsong-cpp.github.io/cppwp/n4861/class.temporary) · [N4861 [basic.life] — 객체의 수명](https://timsong-cpp.github.io/cppwp/n4861/basic.life)
- [04강 오버로딩](overloading.md)에서 호출 후보 선택을 복습한다. [06강 포인터](pointers.md)에서 주소를 다시 저장하는 경우를 비교한다.
- [08강 객체 수명](object-lifetime.md)에서 임시 객체가 파괴되는 시점을 확인한다.
- [14강 이동](moving.md)에서 xvalue와 `std::move`를 다룬다.

## 확인 퀴즈

??? question "Q1. alias에 값을 대입하면 결합 대상도 바뀌는가?"
    ??? success "정답과 해설"
        초기 결합은 유지된다. 대입은 결합한 객체의 값을 바꾼다.

??? question "Q2. const 참조는 원래 객체가 바뀌는 것을 막는가?"
    ??? success "정답과 해설"
        그 참조를 통한 쓰기를 제한한다. 다른 이름으로 원래 객체를 바꾸면 참조로도 새 값이 읽힌다.

??? question "Q3. make_score가 반환하는 것은 값인가 참조인가?"
    ??? success "정답과 해설"
        반환 타입이 `int`이므로 값이다. 예제의 지역 참조는 결과로 만들어진 임시 객체에 결합한다.

??? question "Q4. 수명이 끝난 지역 객체의 참조로 값을 읽을 수 있는가?"
    ??? success "정답과 해설"
        그 객체는 이미 사라졌으므로 읽지 않는다. 호출 뒤에도 값이 필요하면 이 예제처럼 값으로 반환할 수 있다.
