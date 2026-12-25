# 09. 클래스

[08강 객체 수명](object-lifetime.md)에서는 객체가 초기화되고 파괴되는 시점을 살펴봤다. 이번에는 클래스의 상태와 연산을 인터페이스로 묶는다.

## 학습 목표

- 클래스가 상태와 그 상태를 변경하는 연산을 어떻게 묶는지 설명한다.
- 공개 함수만 사용해 카운터의 범위를 지키고 경계에서 실패 상태를 읽는다.
- 두 객체의 상태를 비교하고 `const` 멤버 함수로 관찰한다.

## 핵심 개념

클래스는 어떤 값을 상태로 저장하고 어떤 연산을 허용할지 정한다. 클래스 이름이 타입이고, 그 타입으로 선언한 `first`와 `second`는 각각의 상태를 가진 객체다.

`Counter`의 `count_`는 `public:` 앞에 있어 클래스 외부에서 직접 접근할 수 없다. `increment()`는 범위 `0`부터 `limit_`까지를 유지한다. 객체가 이용 가능한 상태에서 항상 지켜야 하는 조건을 **불변식**이라고 한다. `get() const`는 관찰용 공개 함수다. `const`는 그 함수를 호출한 객체의 일반 멤버를 그 함수를 통해 변경하는 것을 제한한다. 프로그램 전체의 부작용까지 금지하는 표시로 쓰이지는 않는다.

`count_`는 객체마다 따로 저장하는 비정적 데이터 멤버다. `static constexpr unsigned limit_ = 2;`는 `Counter` 클래스에 속한 상수로, `first`와 `second`가 같은 한도를 공유한다. `constexpr`로 선언한 한도는 상수식에 사용할 수 있다.

## 실행 예제

첫 번째 카운터를 세 번 증가시키고 나서 두 번째 카운터를 읽는다. 몇 번째 요청이 거절되고 두 카운터에 어떤 값이 남는지 예측한다.

```cpp
--8<-- "examples/cpp/09.cpp"
```

저장소 루트에서 빌드·실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -Wall -Wextra -Werror -pedantic examples/cpp/09.cpp -o "$lab_dir/classes"
"$lab_dir/classes"
```

```text
--8<-- "examples/cpp/expected/09.txt"
```

첫 두 요청은 `1`과 `2`에 도달한다. 세 번째는 증가 전에 검사에서 막혀 `2`가 유지된다. `first`를 바꿔도 `second`는 `0`이다.

## 시스템 및 CPU 관점

`first.increment()`에서는 `first`가 연산의 대상이다. 멤버 함수 안에서 `this`는 그 객체의 주소를 가리킨다. 보통 같은 멤버 함수의 기계어를 여러 객체가 사용한다. `private`은 컴파일러가 검사하는 접근 규칙이다.

## 실습 및 해설

아래 실습은 원본을 `cp examples/cpp/09.cpp "$lab_dir/classes-lab.cpp"`로 복사해 진행한다. 사본을 실행 예제 명령으로 빌드할 때 소스 경로를 바꾼다.

## 참고 자료

- [N4861 [class.access] — 멤버 접근 제어](https://timsong-cpp.github.io/cppwp/n4861/class.access) · [N4861 [class.this] — 현재 객체](https://timsong-cpp.github.io/cppwp/n4861/class.this) · [N4861 [class.static.data] — 정적 데이터 멤버](https://timsong-cpp.github.io/cppwp/n4861/class.static.data)

## 심화 교재: 클래스와 불변식

상속을 쓰지 않는 이 강의에서 `class`와 `struct`를 구분할 때 먼저 볼 것은 멤버의 기본 접근이다. `class`에서는 `private`, `struct`에서는 `public`이다. 기본 상속 접근과 객체 배치는 앞의 예제에 필요하지 않으며 [16강 상속](inheritance.md)과 해당 ABI 규약에서 이어서 살펴볼 수 있다.

```mermaid
flowchart LR
    A["공개 함수에 요청"] --> B{"증가할 수 있는가?"}
    B -->|예| C["상태 갱신"]
    B -->|아니오| D["상태 유지와 실패 반환"]
```

### 독립 컴파일러 실험

#### 실험 1

`read(const Counter&)`가 호출하는 getter를 포함한 원본을 최적화 수준별로 실행한다. 출력이 일치하는지 확인한다.

```bash
for opt in O0 O2; do
  c++ -std=c++20 -Wall -Wextra -Werror -pedantic "-$opt" examples/cpp/09.cpp -o "$lab_dir/classes-$opt"
  "$lab_dir/classes-$opt" > "$lab_dir/classes-$opt.txt"
done
diff -u "$lab_dir/classes-O0.txt" "$lab_dir/classes-O2.txt"
```

#### 실험 2

접근 검사만 관찰할 별도 사본을 만든다. 아래 명령은 헬퍼 함수의 공개 getter 호출을 비공개 멤버 접근으로 바꿔 진단을 재현한다. 원본 실행 파일과 분리해 구문 검사만 한다.

```bash
sed 's/return counter.get();/return counter.count_;/' \
  examples/cpp/09.cpp > "$lab_dir/access-error.cpp"
LC_ALL=C c++ -std=c++20 -Wall -Wextra -Werror -pedantic \
  -fsyntax-only "$lab_dir/access-error.cpp"
```

`read`는 클래스 외부의 함수이므로 `count_`에 직접 접근할 수 없다. 공개 `get()`을 호출하면 된다.

### 난이도별 실습 및 해설

??? question "초급. 두 번째 객체만 한 번 바꾸기"
    사본의 마지막 출력 바로 앞에 `try_increment(second);`를 추가하고 실행한다.

    ??? success "해설"
        `incremented: 1`이 추가되고 마지막 출력은 `second: 1`이 된다. 첫 번째 객체를 다루는 앞선 출력은 그대로다.

??? question "중급. 한도를 시작값과 같게 하기"
    사본을 원본으로 되돌리고 `limit_ = 2`를 `limit_ = 0`으로 바꾼다. 세 번의 응답을 예측한다.

    ??? success "해설"
        세 번 모두 `limit reached: 0`이다. 시작값 `0`에서 이미 한도에 도달했고 실패한 요청은 값을 바꾸지 않는다.

??? question "고급. 한도에 도달하기 직전에서 시작하기"
    원본 사본의 `count_ = 0`만 `count_ = 1`로 바꾼다. 첫 번째 카운터가 어느 요청에서 한도에 도달하는지 확인한다.

    ??? success "해설"
        첫 요청에서 `incremented: 2`가 나오고 나머지는 `limit reached: 2`다. 두 번째 객체는 자체 시작값 `1`을 갖는다.

### 어셈블리 재현 방법

같은 코드를 호스트 어셈블리로 생성해 `read`의 getter 호출 또는 대상 값 읽기를 찾는다. 어느 명령이 남는지는 대상과 최적화에 따라 달라진다.

```bash
for opt in O0 O2; do
  c++ -std=c++20 -Wall -Wextra -Werror -pedantic "-$opt" -S \
    examples/cpp/09.cpp -o "$lab_dir/classes-$opt.s"
done
```

- [N4861 [class.mfct.non-static] — 비정적 멤버 함수](https://timsong-cpp.github.io/cppwp/n4861/class.mfct.non-static)

## 확인 퀴즈

??? question "Q1. count_를 private으로 두면 호출자는 어떻게 값을 읽는가?"
    ??? success "정답과 해설"
        공개 멤버 함수 `get()`을 호출한다. 클래스는 외부에 제공할 작업을 정할 수 있다.

??? question "Q2. 한도에서 increment는 무엇을 반환하는가?"
    ??? success "정답과 해설"
        `false`를 반환하고 저장된 개수는 그대로 둔다.

??? question "Q3. first를 증가시키면 second의 값도 바뀌는가?"
    ??? success "정답과 해설"
        각 객체는 자신의 `count_`를 갖고 클래스 상수 `limit_`를 공유한다. `first`에 대한 호출은 `first`의 `count_`만 바꾼다.

??? question "Q4. this는 예제에서 무엇을 가리키는가?"
    ??? success "정답과 해설"
        멤버 함수가 호출된 객체다. `first.increment()`에서는 `first`를 가리킨다.

[10강 생성자](constructors.md)에서는 객체마다 시작값을 인자로 정한다.
